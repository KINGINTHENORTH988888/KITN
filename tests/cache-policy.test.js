import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";

const appSource = readFileSync(new URL("../src/main.js", import.meta.url), "utf8");
const headers = readFileSync(new URL("../public/_headers", import.meta.url), "utf8");

test("mutable public JSON requests use the configured HTTP cache", () => {
  assert.doesNotMatch(appSource, /cache:\s*["']no-store["']/);
  for (const path of ["statistics.json", "regional-statistics.json", "index/search-index.json"]) {
    assert.ok(appSource.includes('fetch("/data/' + path + '")'), "missing cached request for " + path);
  }
});

test("Cloudflare Pages applies a bounded cache lifetime to public data", () => {
  assert.match(headers, /\/data\/\*\s+Cache-Control: public, max-age=300, s-maxage=300, stale-while-revalidate=60/);
});

const gitignore = readFileSync(new URL("../.gitignore", import.meta.url), "utf8");
const workflow = readFileSync(new URL("../.github/workflows/main.yml", import.meta.url), "utf8");

test("source-health diagnostics are generated internally and not committed or published", () => {
  assert.match(gitignore, /^data\/sources-health\.json$/m);
  assert.doesNotMatch(workflow, /git add --[^\n]*data\/sources-health\.json/);
  assert.equal(existsSync(new URL("../public/data/sources-health.json", import.meta.url)), false);
});

test("source-health diagnostics are explicitly non-cacheable and non-indexable", () => {
  assert.match(
    headers,
    /\/data\/sources-health\.json\s+Cache-Control: no-store\s+X-Robots-Tag: noindex, nofollow, noarchive/,
  );
});
