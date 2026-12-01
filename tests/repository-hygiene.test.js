import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const rootHtml = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const astroLayout = readFileSync(new URL("../web/src/layouts/BaseLayout.astro", import.meta.url), "utf8");
const ignore = readFileSync(new URL("../.gitignore", import.meta.url), "utf8");
const rootCss = readFileSync(new URL("../src/style.css", import.meta.url), "utf8");
const rootFavicon = readFileSync(new URL("../public/favicon.svg", import.meta.url), "utf8");
const astroFavicon = readFileSync(new URL("../web/public/favicon.svg", import.meta.url), "utf8");
const rootHeaders = readFileSync(new URL("../public/_headers", import.meta.url), "utf8");
const astroHeaders = readFileSync(new URL("../web/public/_headers", import.meta.url), "utf8");

test("Vite entry point exposes browser, favicon and social-sharing metadata", () => {
  for (const token of [
    'name="description"',
    'property="og:title"',
    'property="og:description"',
    'property="og:site_name"',
    'property="og:url"',
    'name="twitter:card"',
    'name="theme-color"',
    'rel="icon"',
  ]) assert.ok(rootHtml.includes(token), `missing root metadata: ${token}`);
});

test("Astro pages expose page-specific Open Graph and Twitter metadata", () => {
  for (const token of [
    'property="og:title" content={`${title} | KITN`}',
    'property="og:description" content={description}',
    'name="twitter:card"',
    'name="theme-color"',
    'rel="icon"',
  ]) assert.ok(astroLayout.includes(token), `missing Astro metadata: ${token}`);
});

test("Vite and Astro publish the same branded favicon asset", () => {
  assert.equal(astroFavicon, rootFavicon, "both builds must ship the same favicon");
  assert.match(rootFavicon, /fill="#174b3a"/);
});

test("Vite and Astro ship Cloudflare security and cache headers with their own builds", () => {
  for (const [name, headers, assetPattern] of [
    ["Vite", rootHeaders, "/assets/*"],
    ["Astro", astroHeaders, "/_astro/*"],
  ]) {
    for (const token of [
      "X-Content-Type-Options: nosniff",
      "Referrer-Policy: strict-origin-when-cross-origin",
      "X-Frame-Options: DENY",
      "Permissions-Policy: camera=(), microphone=(), geolocation=()",
      "Strict-Transport-Security: max-age=31536000",
      "Cache-Control: public, max-age=0, must-revalidate",
      assetPattern,
      "Cache-Control: public, max-age=31536000, immutable",
      "/data/*",
      "Cache-Control: public, max-age=300, stale-while-revalidate=600",
    ]) assert.ok(headers.includes(token), `${name} Cloudflare headers missing: ${token}`);
  }
});

test("cover visuals validate HTTP(S) URLs and escape every URL-bearing HTML attribute", () => {
  const main = readFileSync(new URL("../src/main.js", import.meta.url), "utf8");
  assert.match(main, /const imageUrl = isSafeHttpUrl\(visual\.src\) \? escapeHtml\(visual\.src\) : ""/);
  assert.match(main, /const creditUrl = isSafeHttpUrl\(visual\.url\) \? escapeHtml\(visual\.url\) : ""/);
  assert.match(main, /const licenseUrl = isSafeHttpUrl\(visual\.licenseUrl\) \? escapeHtml\(visual\.licenseUrl\) : ""/);
  assert.ok(main.includes('src="${imageUrl}"'));
  assert.ok(main.includes('href="${creditUrl}"'));
  assert.ok(main.includes('href="${licenseUrl}"'));
  assert.match(main, /target="_blank" rel="noopener noreferrer"/);
});

test("global reduced-motion preferences suppress long animations and smooth scrolling", () => {
  assert.match(rootCss, /@media\s*\(prefers-reduced-motion:\s*reduce\)/);
  assert.match(rootCss, /animation-duration:\s*\.01ms\s*!important/);
  assert.match(rootCss, /transition-duration:\s*\.01ms\s*!important/);
  assert.match(rootCss, /scroll-behavior:\s*auto\s*!important/);
});

test("interactive controls retain a visible keyboard focus indicator", () => {
  assert.match(rootCss, /:where\(a, button, input, select, textarea, summary, \[tabindex\]\):focus-visible/);
  assert.match(rootCss, /outline:\s*3px solid #d8a35e/);
});

test("Astro pages preserve keyboard focus, skip navigation and reduced-motion preferences", () => {
  assert.match(astroLayout, /@media\s*\(prefers-reduced-motion:\s*reduce\)/);
  assert.match(astroLayout, /\.main-nav a:focus-visible/);
  assert.match(astroLayout, /\.lang-btn:focus-visible/);
  assert.match(astroLayout, /class="skip-link" href="#main-content"/);
  assert.match(astroLayout, /id="main-content" class="site-main" tabindex="-1"/);
});

test("Python bytecode and cache folders are ignored and never committed", () => {
  assert.match(ignore, /__pycache__\//);
  assert.match(ignore, /\*\.py\[cod\]/);
  const tracked = execFileSync("git", ["ls-files", "-z"], { encoding: "utf8" })
    .split("\0")
    .filter(Boolean);
  const artifacts = tracked.filter((file) => /(^|\/)__pycache__(\/|$)|\.py[co]$/.test(file));
  assert.deepEqual(artifacts, [], `compiled Python artifacts must not be tracked: ${artifacts.join(", ")}`);
});
