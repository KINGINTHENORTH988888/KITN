import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const workflow = readFileSync(
  new URL("../.github/workflows/main.yml", import.meta.url),
  "utf8",
);
const pythonWorkflow = readFileSync(
  new URL("../.github/workflows/tests.yml", import.meta.url),
  "utf8",
);

test("pull requests validate source, code, documentation and published data changes", () => {
  const pullRequestBlock = workflow.match(/  pull_request:\n([\s\S]*?)\n  push:/)?.[1] || "";
  assert.ok(pullRequestBlock, "main workflow must define a pull_request trigger");
  for (const path of [
    '"pipeline/**"',
    '"scripts/**"',
    '"tests/**"',
    '"docs/**"',
    '"data/**"',
    '"public/data/**"',
  ]) {
    assert.ok(pullRequestBlock.includes(path), `main PR trigger must include ${path}`);
  }
});

test("the dedicated Python test workflow runs when scripts, tests or documentation change", () => {
  const pullRequestBlock = pythonWorkflow.match(/  pull_request:\n([\s\S]*?)\n  push:/)?.[1] || "";
  assert.ok(pullRequestBlock, "Python workflow must define a pull_request trigger");
  for (const path of ['"scripts/**"', '"tests/**"', '"docs/**"']) {
    assert.ok(pullRequestBlock.includes(path), `Python PR trigger must include ${path}`);
  }
  assert.match(pythonWorkflow, /python -m unittest discover -s tests -v/);
});

test("PR and review branches cannot collect or commit generated snapshots", () => {
  assert.match(workflow, /permissions:\n  contents: read/);
  const validationJob = workflow.match(/  validate-pull-request:\n([\s\S]*?)\n    runs-on:/)?.[1] || "";
  assert.match(validationJob, /github\.event_name == 'workflow_dispatch'/);
  const collectionJob = workflow.match(/  collect-and-update:\n([\s\S]*)$/)?.[1] || "";
  assert.ok(collectionJob, "collection job must be present");
  assert.ok(collectionJob.includes("github.event_name == 'schedule'"));
  assert.ok(collectionJob.includes("github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'"));
  assert.ok(collectionJob.includes("github.event_name == 'push' && github.ref == 'refs/heads/main'"));
  const collectionCondition = collectionJob.match(/^\s*if:\s*(.*)$/m)?.[1] || "";
  assert.doesNotMatch(collectionCondition, /refs\/heads\/audit\//);
  assert.ok(
    collectionJob.includes("if: github.ref == 'refs/heads/audit/kitn-reconciled-main-2026-11-29'"),
    "the review branch may upload an isolated artifact but must not collect or push snapshots",
  );
  assert.doesNotMatch(collectionCondition, /pull_request/);
});

test("audit pushes run integrated checks for frontend and test changes without collecting generated snapshots", () => {
  const pushBlock = workflow.match(/  push:\n([\s\S]*?)\n\n# Les vérifications/)?.[1] || "";
  assert.ok(pushBlock, "main workflow must define a push trigger");
  assert.ok(pushBlock.includes('"tests/**"'), "test changes must run integrated checks");
  assert.ok(pushBlock.includes('"web/**"'), "Astro page changes must run the Astro build");
  assert.doesNotMatch(pushBlock, /- "data\/\*\*"/);
  assert.doesNotMatch(pushBlock, /- "public\/data\/\*\*"/);
});

test("scheduled data snapshots are published through a protected-branch pull request", () => {
  const collectionJob = workflow.slice(workflow.indexOf("  collect-and-update:"));
  assert.ok(collectionJob.includes("pull-requests: write"));
  assert.ok(collectionJob.includes("automation/kitn-data-refresh"));
  assert.ok(collectionJob.includes("gh pr create"));
  assert.ok(collectionJob.includes("gh pr edit"));
  assert.ok(collectionJob.includes("git push --force-with-lease"));
  assert.doesNotMatch(collectionJob, /git push origin "HEAD:\\$branch"/);
});

test("generated data pushes do not recursively trigger another collection", () => {
  const pushBlock = workflow.match(/  push:\n([\s\S]*?)\n\n# Les vérifications/)?.[1] || "";
  assert.ok(pushBlock, "main workflow must define a push trigger");
  assert.doesNotMatch(pushBlock, /- "data\/\*\*"/);
  assert.doesNotMatch(pushBlock, /- "public\/data\/\*\*"/);
});



test("the full PR workflow runs every publication validator and frontend build", () => {
  for (const command of [
    "scripts/validate_sources_health.py",
    "scripts/validate_statistics_data.py",
    "scripts/validate_regional_statistics.py",
    "scripts/validate_search_index.py",
    "npm run test:frontend",
    "npm run build",
    "npm --prefix web run build",
  ]) {
    assert.ok(workflow.includes(command), `main workflow must run ${command}`);
  }
});

test("HCP live validation supports both pull requests and manual dispatch", () => {
  const liveWorkflow = readFileSync(
    new URL("../.github/workflows/hcp-live-validation.yml", import.meta.url),
    "utf8",
  );
  assert.match(liveWorkflow, /  workflow_dispatch:/);
  assert.match(liveWorkflow, /github\.event_name == 'workflow_dispatch'/);
  assert.match(liveWorkflow, /ref: \$\{\{ github\.head_ref \|\| github\.ref_name \}\}/);
});

test("HCP regional validator writes preview files only when explicitly requested", () => {
  const liveWorkflow = readFileSync(
    new URL("../.github/workflows/hcp-live-validation.yml", import.meta.url),
    "utf8",
  );
  assert.match(workflow, /python scripts\/validate_hcp_emo_regional_live\.py\n/);
  assert.match(liveWorkflow, /python scripts\/validate_hcp_emo_regional_live\.py --write/);
});

test("full source-health audit runs only on the review PR in a read-only temporary runner", () => {
  const marker = "  audit-source-health-preview:";
  const start = workflow.indexOf(marker);
  assert.ok(start >= 0, "isolated source-health audit job must exist");
  const end = workflow.indexOf("  firecrawl-institutional-preview:", start);
  const previewJob = workflow.slice(start, end >= 0 ? end : undefined);
  for (const expected of [
    "github.event_name == 'pull_request'",
    "github.event.pull_request.head.ref == 'fix/p0-stabilisation-post-main-2026-12-06'",
    "github.event.pull_request.head.repo.full_name == github.repository",
    "permissions:",
    "contents: read",
    "github.event.pull_request.head.sha",
    "git rev-parse HEAD",
    "rm -f data/index/sources-health.json public/data/index/sources-health.json",
    "python -m pipeline.run_pipeline",
    'KITN_VEILLE_BOT_MAX_ITEMS_PER_FEED: "5"',
    'KITN_VEILLE_BOT_ENRICH_HTML: "0"',
    'source.get("type") == "openalex"',
    'source["enabled"] = False',
    "Restore original source configuration after preview",
    "scripts/validate_sources_health.py --strict --max-age-hours 24",
    "actions/upload-artifact@v4",
    "retention-days: 3",
  ]) {
    assert.ok(previewJob.includes(expected), `isolated audit job must include ${expected}`);
  }
  assert.ok(
    previewJob.indexOf("rm -f data/index/sources-health.json") <
      previewJob.indexOf("python -m pipeline.run_pipeline"),
    "the isolated pipeline must not reuse stale health snapshots",
  );
  assert.ok(!previewJob.includes("contents: write"));
  assert.ok(
    previewJob.indexOf("Validate sanitized export against the fresh pipeline report") <
      previewJob.indexOf("Restore original source configuration after preview"),
    "the temporary source configuration must remain in place until health validation completes",
  );
  assert.doesNotMatch(
    previewJob,
    /secrets[.]|KITN_OPS_TOKEN|KITN-ops/,
    "the PR-controlled preview must never receive secrets or write to the private ops repository",
  );
  assert.ok(
    !previewJob.split("\n").some((line) => /echo.*OPENALEX_API_KEY/.test(line)),
    "the audit must never print the OpenAlex key",
  );
  assert.ok(
    !previewJob.split("\n").some((line) => /^\s*git (?:add|commit|push)\b/.test(line)),
    "the isolated audit must never write generated data back to Git",
  );
});


test("source-health diagnostics use the configured private path and are not exposed as public artifacts", () => {
  const gitignore = readFileSync(new URL("../.gitignore", import.meta.url), "utf8");
  assert.ok(gitignore.includes("data/index/sources-health.json"));
  assert.ok(workflow.includes("path: data/index/sources-health.json"));
  assert.ok(workflow.includes("if: always() && github.event.repository.private"));
  assert.ok(workflow.includes('Path("data/index/sources-health.json")'));
});
