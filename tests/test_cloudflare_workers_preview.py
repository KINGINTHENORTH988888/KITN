import contextlib
import io
import os
import sys
import unittest
from unittest.mock import patch

from scripts import cloudflare_workers_preview as preview


class CloudflareWorkersPreviewTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "CLOUDFLARE_API_TOKEN": "test-user-token",
            "CLOUDFLARE_ACCOUNT_ID": "account-123",
            "CLOUDFLARE_WORKER_TAG": "worker-tag-456",
        })
        self.env.start()
        self.addCleanup(self.env.stop)

    def run_main(self, *args):
        argv = patch.object(sys, "argv", ["cloudflare_workers_preview.py", *args])
        argv.start()
        self.addCleanup(argv.stop)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = preview.main()
        return code, output.getvalue()

    def test_worker_tag_is_discovered_from_worker_name(self):
        current = {
            "previews_enabled": True,
            "previews_base_config": {"deploy_command": "npx wrangler preview"},
            "production_settings": {"deploy_command": "npx wrangler deploy"},
        }
        with patch.dict(os.environ, {"CLOUDFLARE_WORKER_TAG": ""}):
            with patch.object(
                preview,
                "api_request",
                side_effect=[[{"id": "kitn", "tag": "discovered-tag"}], current],
            ) as request:
                code, output = self.run_main()

        self.assertEqual(code, 0)
        self.assertEqual(request.call_count, 2)
        self.assertTrue(request.call_args_list[0].args[0].endswith("/workers/scripts"))
        self.assertIn("discovered-tag", output)

    def test_default_mode_is_read_only(self):
        current = {
            "previews_enabled": True,
            "previews_base_config": {"deploy_command": "npx wrangler preview"},
            "production_settings": {"deploy_command": "npx wrangler deploy"},
        }
        with patch.object(preview, "api_request", return_value=current) as request:
            code, output = self.run_main()

        self.assertEqual(code, 0)
        request.assert_called_once()
        self.assertEqual(request.call_args.args[1], "test-user-token")
        self.assertIn("READ-ONLY CHECK", output)
        self.assertIn("No change made", output)

    def test_apply_patches_preview_only_and_verifies_production(self):
        before = {
            "previews_enabled": True,
            "previews_base_config": {"deploy_command": "npx wrangler preview"},
            "production_settings": {
                "build_command": "npm run build",
                "deploy_command": "npx wrangler deploy",
                "root_directory": "/",
                "build_token_uuid": "build-token-id",
            },
        }
        after = {
            "previews_enabled": True,
            "previews_base_config": {
                "deploy_command": preview.EXPECTED_PREVIEW_COMMAND,
            },
            "production_settings": dict(before["production_settings"]),
        }
        with patch.object(preview, "api_request", side_effect=[before, {}, after]) as request:
            code, output = self.run_main("--apply")

        self.assertEqual(code, 0)
        self.assertEqual(request.call_count, 3)
        patch_call = request.call_args_list[1]
        self.assertEqual(patch_call.args[0].split("?", 1)[0], request.call_args_list[0].args[0])
        self.assertIn("patch_existing_previews=true", patch_call.args[0])
        self.assertEqual(patch_call.kwargs["method"], "PATCH")
        self.assertEqual(
            patch_call.kwargs["payload"],
            {"previews_base_config": {"deploy_command": preview.EXPECTED_PREVIEW_COMMAND}},
        )
        self.assertIn("production build/deploy settings are unchanged", output)

    def test_disabled_previews_stop_without_mutation(self):
        current = {
            "previews_enabled": False,
            "previews_base_config": {},
            "production_settings": {"deploy_command": "npx wrangler deploy"},
        }
        with patch.object(preview, "api_request", return_value=current) as request:
            code, _ = self.run_main("--apply")

        self.assertEqual(code, 3)
        request.assert_called_once()


if __name__ == "__main__":
    unittest.main()
