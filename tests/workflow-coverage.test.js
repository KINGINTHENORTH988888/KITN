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

test("pull requests stay read-only and manual collection is isolated to main or the audit branch", () => {
  assert.ok(workflow.includes("permissions:"));
  assert.ok(workflow.includes("contents: read"));
  const validationStart = workflow.indexOf("  validate-pull-request:");
  const collectionStart = workflow.indexOf("  collect-and-update:");
  assert.ok(validationStart >= 0 && collectionStart > validationStart);
  const validationJob = workflow.slice(validationStart, collectionStart);
  const collectionJob = workflow.slice(collectionStart);
  assert.ok(validationJob.includes("github.event_name == 'workflow_dispatch'"));
  assert.ok(collectionJob.includes("github.event_name == 'schedule'"));
  assert.ok(collectionJob.includes("github.event_name == 'workflow_dispatch'"));
  assert.ok(collectionJob.includes("github.ref == 'refs/heads/main'"));
  assert.ok(collectionJob.includes("github.ref == 'refs/heads/audit/kitn-quality-review-2026-11'"));
  assert.ok(collectionJob.includes("github.event_name == 'push' && github.ref == 'refs/heads/main'"));
  assert.ok(!collectionJob.includes("pull_request"));
  assert.ok(collectionJob.includes("ref: ${{ github.ref_name }}"));
  assert.ok(collectionJob.includes('git push origin "HEAD:$branch"'));
});
test("audit pushes run integrated checks for frontend and test changes without collecting generated snapshots", () => {
  const pushBlock = workflow.match(/  push:\n([\s\S]*?)\n\n# Les vérifications/)?.[1] || "";
  assert.ok(pushBlock, "main workflow must define a push trigger");
  assert.ok(pushBlock.includes('"tests/**"'), "test changes must run integrated checks");
  assert.ok(pushBlock.includes('"web/**"'), "Astro page changes must run the Astro build");
  assert.doesNotMatch(pushBlock, /- "data\/\*\*"/);
  assert.doesNotMatch(pushBlock, /- "public\/data\/\*\*"/);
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
    "scripts/audit_statistics_semantics.py",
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

test("audit source-health preview is manual, isolated, read-only and artifact-only", () => {
  const preview = readFileSync(
    new URL("../.github/workflows/audit-source-health-preview.yml", import.meta.url),
    "utf8",
  );
  assert.match(preview, /  workflow_dispatch:/);
  assert.match(preview, /  push:/);
  assert.ok(preview.includes("- audit/kitn-quality-review-2026-11"));
  assert.ok(preview.includes("- .github/workflows/audit-source-health-preview.yml"));
  assert.ok(preview.includes("if: github.ref == 'refs/heads/audit/kitn-quality-review-2026-11'"));
  assert.match(preview, /permissions:\s+contents: read/);
  assert.match(preview, /git rev-parse HEAD/);
  assert.match(preview, /rm -f data\/sources-health\.json public\/data\/sources-health\.json/);
  assert.ok(
    preview.indexOf("rm -f data/sources-health.json") <
      preview.indexOf("python -m pipeline.run_pipeline"),
    "checked-out health snapshots must be removed before the isolated collection",
  );
  assert.match(preview, /python -m pipeline\.run_pipeline/);
  assert.match(preview, /scripts\/validate_sources_health\.py --strict/);
  assert.match(preview, /MAX_AGE_HOURS: \$\{\{ inputs\.max_age_hours \|\| '24' \}\}/);
  assert.match(preview, /--max-age-hours "\$MAX_AGE_HOURS"/);
  assert.doesNotMatch(preview, /--max-age-hours "\$\{\{ inputs\.max_age_hours/);
  assert.match(preview, /actions\/upload-artifact@v4/);
  assert.match(preview, /retention-days: 3/);
  assert.doesNotMatch(preview, /contents: write|secrets\./);
  assert.doesNotMatch(preview, /^\s*git (?:add|commit|push)\b/m);
  assert.doesNotMatch(preview, /^\s*(?:pull_request|schedule):/m);
});
