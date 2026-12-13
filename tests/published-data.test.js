import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";

const regional = JSON.parse(
  readFileSync(new URL("../data/regional-statistics.json", import.meta.url), "utf8"),
);
const regionalPublic = JSON.parse(
  readFileSync(new URL("../public/data/regional-statistics.json", import.meta.url), "utf8"),
);
const statistics = JSON.parse(
  readFileSync(new URL("../data/statistics.json", import.meta.url), "utf8"),
);
const statisticsPublic = JSON.parse(
  readFileSync(new URL("../public/data/statistics.json", import.meta.url), "utf8"),
);
const searchIndex = JSON.parse(
  readFileSync(new URL("../data/index/search-index.json", import.meta.url), "utf8"),
);
const searchIndexPublic = JSON.parse(
  readFileSync(new URL("../public/data/index/search-index.json", import.meta.url), "utf8"),
);
function periodKey(value) {
  const quarter = String(value || "").match(/^T([1-4])\/(\d{4})$/);
  if (quarter) return Number(quarter[2]) * 10 + Number(quarter[1]);
  const year = String(value || "").match(/^(\d{4})$/);
  return year ? Number(year[1]) * 10 : Number.NaN;
}

test("national statistics preserve unique identities, provenance and coherent histories", () => {
  const indicators = statistics.indicators || [];
  assert.equal(indicators.length, statistics.indicator_count);
  const ids = indicators.map((item) => item.id);
  const codes = indicators.map((item) => item.indicator_code);
  assert.ok(ids.every(Boolean), "every national indicator needs an ID");
  assert.ok(codes.every(Boolean), "every national indicator needs a stable code");
  assert.equal(new Set(ids).size, ids.length, "national indicator IDs must be unique");
  assert.equal(new Set(codes).size, codes.length, "national indicator codes must be unique");

  for (const item of indicators) {
    assert.ok(item.label_fr, `${item.id} needs a French label`);
    assert.ok(item.unit_fr, `${item.id} needs a French unit`);
    assert.ok(item.source_name, `${item.id} needs a source name`);
    assert.match(item.source_url || "", /^https:\/\//, `${item.id} needs an HTTPS source URL`);
    assert.ok(Array.isArray(item.history) && item.history.length > 0, `${item.id} needs a non-empty history`);

    const periods = item.history.map((point) => String(point?.year ?? ""));
    assert.ok(periods.every(Boolean), `${item.id} has a missing history period`);
    assert.equal(new Set(periods).size, periods.length, `${item.id} has duplicate history periods`);

    for (const point of item.history) {
      assert.ok(
        point.value === null || (typeof point.value === "number" && Number.isFinite(point.value)),
        `${item.id} values must be finite numbers or explicit nulls`,
      );
    }

    const latest = item.history[item.history.length - 1];
    assert.ok(item.latest, `${item.id} needs a latest observation`);
    assert.equal(item.latest.year, latest.year, `${item.id} latest period must match its last history point`);
    assert.equal(item.latest.value, latest.value, `${item.id} latest value must match its last history point`);

    if (item.previous && item.history.length > 1) {
      const previous = item.history[item.history.length - 2];
      assert.equal(item.previous.year, previous.year, `${item.id} previous period must match its penultimate history point`);
      assert.equal(item.previous.value, previous.value, `${item.id} previous value must match its penultimate history point`);
    }
  }
});

test("published regional dataset has the expected complete series inventory", () => {
  assert.equal(regional.series.length, regional.series_count);
  // The PR validation snapshot may run before the live HCP social-data
  // workflow has committed its 108-series update. Both published states
  // are valid; the full branch dataset contains 342 series.
  assert.ok(
    [234, 342].includes(regional.series_count),
    `unexpected regional series count: ${regional.series_count}`,
  );

  const ids = regional.series.map((item) => item.id);
  assert.ok(ids.every(Boolean), "every regional series needs a stable ID");
  assert.equal(new Set(ids).size, ids.length, "series IDs must be unique");

  const seriesKeys = regional.series.map((item) => item.series_key);
  assert.ok(seriesKeys.every(Boolean), "every regional series needs a stable series_key");
  assert.equal(new Set(seriesKeys).size, seriesKeys.length, "regional series keys must be unique");

  const counts = new Map();
  for (const item of regional.series) {
    counts.set(item.indicator_code, (counts.get(item.indicator_code) || 0) + 1);
  }

  const emo = [...counts.entries()].filter(([code]) => code.startsWith("HCP_EMO_"));
  const social = [...counts.entries()].filter(([code]) => code.startsWith("HCP_SOCIAL_"));
  assert.equal(emo.length, 6, "six EMO indicators should be published");
  assert.ok(emo.every(([, count]) => count === 39), "each EMO indicator covers 13 geographies and 3 scopes");
  const socialCount = social.reduce((sum, [, count]) => sum + count, 0);
  assert.ok(
    [0, 108].includes(socialCount),
    `social series must be absent in the pre-publication snapshot or complete (108), got ${socialCount}`,
  );
  assert.equal(regional.series_count, 234 + socialCount);

  const regionalGeographies = new Set(
    regional.series
      .filter((item) => item.geography_level === "region")
      .map((item) => item.geography_code),
  );
  assert.equal(regionalGeographies.size, 12, "social and regional series should cover the 12 regions");
});

test("regional series preserve source, chronology and explicit missing values", () => {
  for (const item of regional.series) {
    assert.ok(item.id, "every series needs a stable ID");
    assert.ok(item.indicator_code, "every series needs an indicator code");
    assert.ok(item.source_name, `${item.id} needs a source name`);
    assert.match(item.source_url || "", /^https:\/\//, `${item.id} needs an HTTPS source URL`);

    const history = item.history || [];
    const keys = history.map((point) => periodKey(point.year));
    assert.ok(keys.every(Number.isFinite), `${item.id} has an unsupported period label`);
    assert.ok(
      keys.every((key, index) => index === 0 || key > keys[index - 1]),
      `${item.id} history periods must be strictly chronological and unique`,
    );

    if (item.latest) {
      assert.ok(history.length > 0, `${item.id} has a latest value without history`);
      const last = history[history.length - 1];
      assert.equal(item.latest.year, last.year, `${item.id} latest period must match its last history point`);
      assert.equal(item.latest.value, last.value, `${item.id} latest value must match its last history point`);
    }

    for (const point of history) {
      assert.ok(
        point.value === null || (typeof point.value === "number" && Number.isFinite(point.value)),
        `${item.id} values must be finite numbers or explicit nulls`,
      );
    }
  }
});










test("published data mirrors are synchronized with the frontend copies", () => {
  assert.deepEqual(regionalPublic, regional, "regional data in public/ must match the source dataset");
  assert.deepEqual(statisticsPublic, statistics, "national statistics in public/ must match the source dataset");
  assert.deepEqual(searchIndexPublic, searchIndex, "document index in public/ must match the source index");
});

test("document index only omits external URLs for explicitly manual contributions", () => {
  for (const item of searchIndex.items || []) {
    if (!item.url_publication) {
      assert.equal(item.source_id, "manual_studio", `${item.id} may omit its URL only when it is a manual KITN contribution`);
      assert.equal(item.origine, "manuel", `${item.id} must identify its manual origin`);
      assert.equal(item.doi || null, null, `${item.id} must not imply a DOI when no source URL exists`);
      assert.equal(item.pdf_direct || null, null, `${item.id} must not imply a PDF when no source URL exists`);
      continue;
    }

    assert.ok(["http:", "https:"].includes(new URL(item.url_publication).protocol), `${item.id} must use an HTTP(S) publication URL`);
    if (item.pdf_direct) {
      assert.ok(["http:", "https:"].includes(new URL(item.pdf_direct).protocol), `${item.id} must use an HTTP(S) PDF URL`);
    }
  }
});


test("Belkadi HAL record uses the publisher title, publication year and DOI", () => {
  const item = (searchIndex.items || []).find((entry) => entry.id === "kitn_9149d92afaf9b7c3");
  assert.ok(item, "Belkadi record should remain in the scientific index");
  assert.equal(item.titre_original, "L’enseignement pour les sourds au Maroc : langue(s), surdité et représentation(s)");
  assert.equal(item.langue_originale, "fr");
  assert.equal(item.date_publication, "2023");
  assert.equal(item.doi, "10.4000/remmm.20453");
  assert.equal(item.doi_statut, "valide");
  assert.equal(item.nature_document, "article_revue");
});

test("IRES solar and wind report uses its verified 2020 publication year", () => {
  const item = (searchIndex.items || []).find((entry) => entry.id === "kitn_909786c8a6373ced");
  assert.ok(item, "IRES report should remain in the documentary index");
  assert.equal(item.date_publication, "2020");
  assert.equal(item.date, "2020");
  assert.equal(item.date_statut, "date_confirmee");
  assert.equal(item.verification_bibliographique?.statut, "verifiee");
});

test("French summaries have explicit language and translation-review status", () => {
  const items = searchIndex.items || [];
  const allowedStatuses = new Set(["verifiee", "a_verifier", "absente", "original_fr"]);
  const verifiedTranslations = items.filter((item) => item.resume_traduction_statut === "verifiee");
  const translationCandidates = items.filter(
    (item) => item.langue_originale === "en" && String(item.resume_fr || "").trim(),
  );
  const frenchSignals = [
    " le ", " la ", " les ", " des ", " du ", " au ", " aux ",
    " politique ", " gouvernance ", " économie ", " maroc ", " sécurité ", " rapport ",
  ];
  const englishSignals = [
    " the ", " and ", " of ", " in ", " for ", " to ", " with ",
    " policy ", " economic ", " morocco ", " security ", " analysis ",
  ];
  assert.ok(translationCandidates.length >= 166, "the 166 priority French translation candidates should remain available after correcting one HAL record language");

  for (const item of items) {
    assert.ok(
      allowedStatuses.has(item.resume_traduction_statut),
      `${item.id} needs an explicit French-summary status`,
    );
    const resumeFr = String(item.resume_fr || "").trim();
    assert.equal(
      /[\u0600-\u06FF]/u.test(resumeFr),
      false,
      `${item.id} must not place Arabic source text in resume_fr`,
    );
    if (item.resume_traduction_statut === "absente") {
      assert.equal(resumeFr, "", `${item.id} cannot have a French summary marked absent`);
    }
    if (item.resume_traduction_statut === "original_fr") {
      assert.equal(item.langue_originale, "fr", `${item.id} original French text must come from a French source`);
    }
  }

  for (const item of translationCandidates) {
    const summary = ` ${String(item.resume_fr).toLowerCase()} `;
    const frHits = frenchSignals.filter((signal) => summary.includes(signal)).length;
    const enHits = englishSignals.filter((signal) => summary.includes(signal)).length;
    assert.ok(frHits > enHits, `${item.id} resume_fr must contain French text, not its English source text`);
    assert.equal(Boolean(item.date_anomalie), false, `${item.id} must not have an anomalous date`);
    assert.ok(String(item.resume_fr).trim().length >= 100, `${item.id} needs a substantive French summary`);
    assert.ok(
      ["a_verifier", "verifiee"].includes(item.resume_traduction_statut),
      `${item.id} translation must be awaiting or have completed editorial review`,
    );
  }

  for (const item of verifiedTranslations) {
    assert.equal(item.langue_originale, "en", `${item.id} verified translation must belong to an English-language publication`);
    assert.equal(item.statut_validation, "valide", `${item.id} must be editorially validated`);
    assert.equal(Boolean(item.date_anomalie), false, `${item.id} must not have an anomalous date`);
    assert.ok(String(item.resume_fr).trim().length >= 100, `${item.id} needs a substantive French summary`);
  }
});

test("document index preserves stable identity and flags future-dated records for review", () => {
  const items = searchIndex.items || [];
  assert.equal(searchIndex.total, items.length, "document index total must match the actual item count");

  const ids = items.map((item) => item.id);
  assert.ok(ids.every(Boolean), "every indexed document needs a stable ID");
  assert.equal(new Set(ids).size, ids.length, "document IDs must be unique");

  for (const item of items) {
    assert.ok(item.titre_original, `${item.id} needs a title`);
    assert.ok(item.source_nom, `${item.id} needs a source name`);
    assert.ok(
      ["valide", "a_verifier", "archive"].includes(item.statut_validation),
      `${item.id} has an unsupported validation status`,
    );
    if (item.date_anomalie || item.date_statut === "date_future_a_verifier") {
      assert.equal(
        item.statut_validation,
        "a_verifier",
        `${item.id} has an anomalous date and must not be presented as validated`,
      );
    }
  }
});

test("legacy Academy course catalogue remains archived but is no longer a public asset", () => {
  assert.equal(existsSync(new URL("../data/academy/academy.json", import.meta.url)), true);
  assert.equal(existsSync(new URL("../public/data/academy/academy.json", import.meta.url)), false);
});
