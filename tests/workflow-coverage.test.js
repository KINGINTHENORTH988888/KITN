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

test("pull-request validation is read-only and never runs the collection job", () => {
  assert.match(workflow, /permissions:\n  contents: read/);
  const collectionJob = workflow.match(/  collect-and-update:\n([\s\S]*)$/)?.[1] || "";
  assert.ok(collectionJob, "collection job must be present");
  assert.match(collectionJob, /github\.event_name == 'schedule'/);
  assert.match(collectionJob, /github\.event_name == 'workflow_dispatch'/);
  assert.match(collectionJob, /github\.ref == 'refs\/heads\/main'/);
  assert.doesNotMatch(collectionJob, /pull_request/);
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
  assert.match(liveWorkflow, /github\\.event_name == 'workflow_dispatch'/);
  assert.match(liveWorkflow, /ref: \\$\\{\\{ github\\.head_ref \\|\\| github\\.ref_name \\}\\}/);
});

test("HCP regional validator writes preview files only when explicitly requested", () => {
  const liveWorkflow = readFileSync(
    new URL("../.github/workflows/hcp-live-validation.yml", import.meta.url),
    "utf8",
  );
  assert.match(workflow, /python scripts\/validate_hcp_emo_regional_live\.py\n/);
  assert.match(liveWorkflow, /python scripts\/validate_hcp_emo_regional_live\.py --write/);
});
