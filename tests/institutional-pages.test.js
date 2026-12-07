import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const pages = [
  "a-propos.html",
  "methodologie.html",
  "confidentialite.html",
  "mentions-legales.html",
  "contact.html",
];

test("institutional pages are published with French and Arabic content", () => {
  for (const page of pages) {
    const html = readFileSync(new URL(`../public/${page}`, import.meta.url), "utf8");
    assert.match(html, /data-language="fr"/, page);
    assert.match(html, /data-language="ar"/, page);
    assert.match(html, /institutional\.css/, page);
    assert.match(html, /institutional\.js/, page);
    assert.match(html, /data-language-toggle/, page);
  }
});

test("institutional navigation and contact route are real local or repository destinations", () => {
  for (const page of pages) {
    const html = readFileSync(new URL(`../public/${page}`, import.meta.url), "utf8");
    for (const target of pages) assert.ok(html.includes(`href="/${target}"`), `${page} links to ${target}`);
  }
  const contact = readFileSync(new URL("../public/contact.html", import.meta.url), "utf8");
  assert.ok(contact.includes("https://github.com/KINGINTHENORTH988888/KITN/issues"));
});
