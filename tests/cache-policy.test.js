import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const appSource = readFileSync(new URL("../src/main.js", import.meta.url), "utf8");
const headers = readFileSync(new URL("../public/_headers", import.meta.url), "utf8");

test("mutable public JSON requests use the configured HTTP cache", () => {
  assert.doesNotMatch(appSource, /cache:\s*["']no-store["']/);
  for (const path of ["statistics.json", "regional-statistics.json", "sources-health.json", "index/search-index.json"]) {
    assert.ok(appSource.includes(\`fetch("/data/\${path}")\`), \`missing cached request for \${path}\`);
  }
});

test("Cloudflare Pages applies a bounded cache lifetime to public data", () => {
  assert.match(headers, /\/data\/\*\s+Cache-Control: public, max-age=300, s-maxage=300, stale-while-revalidate=60/);
});
