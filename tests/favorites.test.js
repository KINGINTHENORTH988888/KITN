import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { getFavoriteStorageKey, hasFavorite, normalizeFavoriteEntries, removeFavorite } from "../src/favorites.js";

const mainSource = await readFile(new URL("../src/main.js", import.meta.url), "utf8");
const favoritesPage = await readFile(new URL("../web/src/pages/favoris.astro", import.meta.url), "utf8");
const fichePage = await readFile(new URL("../web/src/pages/fiche.astro", import.meta.url), "utf8");

test("favorite keys match the main interface canonical id format", () => {
  assert.equal(getFavoriteStorageKey("ABC-123"), "id:abc-123");
  assert.equal(getFavoriteStorageKey("  abc-123  "), "id:abc-123");
  assert.equal(getFavoriteStorageKey(""), "");
  assert.equal(getFavoriteStorageKey(null), "");
});

test("favorite lookup supports canonical and legacy raw ids", () => {
  assert.equal(hasFavorite(["id:abc-123"], "ABC-123"), true);
  assert.equal(hasFavorite(["abc-123"], "abc-123"), true);
  assert.equal(hasFavorite(["id:other"], "abc-123"), false);
  assert.equal(hasFavorite(null, "abc-123"), false);
});

test("favorite removal clears canonical and legacy forms without touching other entries", () => {
  assert.deepEqual(
    removeFavorite(["id:abc-123", "abc-123", "id:other"], "ABC-123"),
    ["id:other"]
  );
  assert.deepEqual(removeFavorite(null, "abc-123"), []);
  assert.deepEqual(removeFavorite(["ABC-123", "id:abc-123", "id:other"], "abc-123"), ["id:other"]);
  assert.deepEqual(normalizeFavoriteEntries(["ABC-123", "id:abc-123"], ["id:other", "id:OTHER"]), ["id:abc-123", "id:other"]);
});

test("main interface stores favorites using the canonical shared id key", () => {
  assert.ok(mainSource.includes('import { getFavoriteStorageKey, hasFavorite, normalizeFavoriteEntries, removeFavorite } from "./favorites.js";'));
  assert.match(mainSource, /getFavoriteStorageKey\(item\?\.id\) \|\| getItemKey\(item\)/);
  assert.match(mainSource, /hasFavorite\(favorites, item\?\.id\)/);
  assert.match(mainSource, /removeFavorite\(favorites, item\.id\)/);
  assert.match(mainSource, /hasFavorite\(favorites, item\?\.id\).*getItemKey/s);
});

test("Astro favorites page recognizes canonical keys and removes legacy keys", () => {
  assert.match(favoritesPage, /kitn_favorites_v1/);
  assert.match(favoritesPage, /function getFavoriteKey\(id\)/);
  assert.match(favoritesPage, /hasFavorite\(favIds, item\.id\)/);
  assert.match(favoritesPage, /removeFavorite\(getFavs\(\), id\)/);
});

test("Astro fiche page displays and toggles canonical favorites with legacy compatibility", () => {
  assert.match(fichePage, /kitn_favorites_v1/);
  assert.match(fichePage, /hasFavorite\(getFavs\(\), item\.id\)/);
  assert.match(fichePage, /if \(key\) favs\.add\(key\)/);
  assert.match(fichePage, /function removeFavorite\(favorites, id\)/);
  assert.match(fichePage, /favorites\.delete\(entry\)/);
});
