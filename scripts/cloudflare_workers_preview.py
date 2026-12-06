#!/usr/bin/env python3
"""Safely inspect or update only KITN's Cloudflare Workers Preview command.

Required environment:
  CLOUDFLARE_API_TOKEN   User-owned Cloudflare API token (not account-owned)
  CLOUDFLARE_ACCOUNT_ID  Cloudflare account ID
  CLOUDFLARE_WORKER_NAME Worker name (defaults to "kitn"); used to discover its tag
  CLOUDFLARE_WORKER_TAG  Optional explicit Workers Builds tag (takes precedence)

Default mode is read-only. Pass --apply to update the Preview command only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_BASE = "https://api.cloudflare.com/client/v4"
EXPECTED_PREVIEW_COMMAND = "npx wrangler preview --config web/wrangler.jsonc"
PRODUCTION_KEYS = ("build_command", "deploy_command", "root_directory", "build_token_uuid")


class CloudflareAPIError(RuntimeError):
    pass


def api_request(url: str, token: str, method: str = "GET", payload: dict | None = None) -> Any:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "KITN-cloudflare-preview-config/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise CloudflareAPIError(f"Cloudflare API returned HTTP {exc.code}: {detail[:1200]}") from exc
    except urllib.error.URLError as exc:
        raise CloudflareAPIError(f"Cloudflare API connection failed: {exc.reason}") from exc

    try:
        result = json.loads(body)
    except json.JSONDecodeError as exc:
        raise CloudflareAPIError("Cloudflare returned a non-JSON response.") from exc
    if not result.get("success"):
        errors = result.get("errors") or []
        raise CloudflareAPIError(f"Cloudflare API rejected the request: {json.dumps(errors, ensure_ascii=False)}")
    return result.get("result") or {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply the Preview-command correction. Without this flag, perform a read-only check.",
    )
    args = parser.parse_args()

    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    worker_tag = os.environ.get("CLOUDFLARE_WORKER_TAG", "").strip()
    worker_name = os.environ.get("CLOUDFLARE_WORKER_NAME", "kitn").strip() or "kitn"
    missing = [
        name for name, value in (
            ("CLOUDFLARE_API_TOKEN", token),
            ("CLOUDFLARE_ACCOUNT_ID", account_id),
        ) if not value
    ]
    if missing:
        print("Missing required environment variable(s): " + ", ".join(missing), file=sys.stderr)
        return 2

    account_path = f"{API_BASE}/accounts/{urllib.parse.quote(account_id, safe='')}"
    if not worker_tag:
        scripts = api_request(f"{account_path}/workers/scripts", token)
        matches = [item for item in scripts if item.get("id") == worker_name]
        if len(matches) != 1 or not matches[0].get("tag"):
            raise CloudflareAPIError(
                f"Could not uniquely discover the Cloudflare tag for Worker {worker_name!r}. "
                "Set CLOUDFLARE_WORKER_TAG explicitly after checking the Worker in Cloudflare."
            )
        worker_tag = matches[0]["tag"]
        print(f"Discovered Worker tag for {worker_name!r}: {worker_tag}")

    encoded_tag = urllib.parse.quote(worker_tag, safe="")
    endpoint = f"{account_path}/builds/workers/{encoded_tag}"
    before = api_request(endpoint, token)

    previews_enabled = before.get("previews_enabled")
    preview_settings = before.get("previews_base_config") or {}
    production_settings = before.get("production_settings") or {}
    current_command = preview_settings.get("deploy_command")

    print("Worker tag:", worker_tag)
    print("Preview builds enabled:", previews_enabled)
    print("Current Preview command:", current_command or "(not set / Cloudflare default)")
    print("Target Preview command:", EXPECTED_PREVIEW_COMMAND)
    print("Production deploy command (unchanged):", production_settings.get("deploy_command") or "(not returned)")
    print("Mode:", "APPLY" if args.apply else "READ-ONLY CHECK")

    if previews_enabled is False:
        print("STOP: Cloudflare reports that Preview builds are disabled. No change was made.", file=sys.stderr)
        return 3

    if current_command == EXPECTED_PREVIEW_COMMAND:
        print("OK: the Preview command is already configured as expected.")
        return 0

    if not args.apply:
        print("No change made. Re-run with --apply when you are ready to update Preview settings.")
        return 0

    # PATCH only this nested field. Do not send production_settings, build_command,
    # root_directory, or any other Worker/runtime configuration.
    patch_url = endpoint + "?patch_existing_previews=true"
    api_request(
        patch_url,
        token,
        method="PATCH",
        payload={"previews_base_config": {"deploy_command": EXPECTED_PREVIEW_COMMAND}},
    )
    after = api_request(endpoint, token)
    after_preview = (after.get("previews_base_config") or {}).get("deploy_command")
    after_production = after.get("production_settings") or {}

    if after_preview != EXPECTED_PREVIEW_COMMAND:
        raise CloudflareAPIError(
            "PATCH completed but the follow-up GET did not confirm the expected Preview command. "
            f"Observed: {after_preview!r}"
        )

    changed_production = [
        key for key in PRODUCTION_KEYS
        if production_settings.get(key) != after_production.get(key)
    ]
    if changed_production:
        raise CloudflareAPIError(
            "Preview command was updated, but production settings differ on read-back for: "
            + ", ".join(changed_production)
            + ". Stop and inspect Cloudflare before any further action."
        )

    print("SUCCESS: Preview command updated and verified by a follow-up GET.")
    print("SUCCESS: production build/deploy settings are unchanged.")
    print("Existing Preview configurations were included in the PATCH.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CloudflareAPIError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
