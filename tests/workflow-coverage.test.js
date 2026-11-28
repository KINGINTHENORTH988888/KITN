import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const workflow = readFileSync(
  new URL("../.github/workflows/main.yml", import.meta.url),
  "utf8",
);

test("pull requests validate source and published data changes", () => {
  const pullRequestBlock = workflow.match(/  pull_request:\n([\s\S]*?)\n  push:/)?.[1] || "";
  assert.ok(pullRequestBlock, "main workflow must define a pull_request trigger");
  assert.match(pullRequestBlock, /- "data\/\*\*"/);
  assert.match(pullRequestBlock, /- "public\/data\/\*\*"/);
});

test("generated data pushes do not recursively trigger another collection", () => {
  const pushBlock = workflow.match(/  push:\n([\s\S]*?)\n\n# Les vérifications/)?.[1] || "";
  assert.ok(pushBlock, "main workflow must define a push trigger");
  assert.doesNotMatch(pushBlock, /- "data\/\*\*"/);
  assert.doesNotMatch(pushBlock, /- "public\/data\/\*\*"/);
});
