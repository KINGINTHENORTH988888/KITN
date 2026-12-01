import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const headersPath = path.join(process.cwd(), "public", "_headers");
const content = fs.readFileSync(headersPath, "utf8");

function blockFor(pattern) {
  const lines = content.split(/\r?\n/);
  const start = lines.findIndex((line) => line.trim() === pattern);
  assert.notEqual(start, -1, `missing Cloudflare Pages header rule: ${pattern}`);
  const values = [];
  for (let index = start + 1; index < lines.length; index += 1) {
    const line = lines[index];
    if (line.trim() && !/^\s/.test(line)) break;
    if (line.trim()) values.push(line.trim());
  }
  return values;
}

test("sets safe baseline browser security headers", () => {
  const values = blockFor("/*").join("\n").toLowerCase();
  for (const header of [
    "x-content-type-options: nosniff",
    "referrer-policy: strict-origin-when-cross-origin",
    "x-frame-options: deny",
    "permissions-policy: camera=(), microphone=(), geolocation=()",
    "strict-transport-security: max-age=31536000"
  ]) assert.ok(values.includes(header), `missing security header: ${header}`);
});

test("keeps HTML revalidatable and data snapshots briefly cached", () => {
  assert.ok(blockFor("/").some((value) => value === "Cache-Control: public, max-age=0, must-revalidate"));
  assert.ok(blockFor("/index.html").some((value) => value === "Cache-Control: public, max-age=0, must-revalidate"));
  assert.ok(blockFor("/data/*").some((value) => value === "Cache-Control: public, max-age=300, stale-while-revalidate=600"));
});

test("only immutable-caches fingerprinted Vite assets", () => {
  assert.ok(blockFor("/assets/*").some((value) => value === "Cache-Control: public, max-age=31536000, immutable"));
});
