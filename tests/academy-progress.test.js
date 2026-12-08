import test from "node:test";
import assert from "node:assert/strict";
import { getAcademyProgressSummary, mergeAcademyProgress, normalizeAcademyProgress, parseAcademyProgressStorage } from "../src/academy-progress.js";

test("keeps valid answers for each Academy track and question", () => {
  assert.deepEqual(normalizeAcademyProgress({ "general-knowledge:0": 2, "public-service:4": 1, "administrateur:12": 3 }), {
    "general-knowledge:0": 2, "public-service:4": 1, "administrateur:12": 3
  });
});

test("rejects malformed keys and invalid answer values", () => {
  assert.deepEqual(normalizeAcademyProgress({
    "general-knowledge:0": 1, "general-knowledge:-1": 2, "general-knowledge:2": "1", "general-knowledge:3": -1, "general-knowledge:4": 10, "not a key": 0
  }), { "general-knowledge:0": 1 });
});

test("returns an empty progress object for malformed storage", () => {
  assert.deepEqual(normalizeAcademyProgress(null), {});
  assert.deepEqual(normalizeAcademyProgress([]), {});
  assert.deepEqual(normalizeAcademyProgress("invalid"), {});
});

test("summarizes answered, correct, completed and overall progress across tracks", () => {
  const tracks = [
    { id: "general-knowledge", label: "Connaissances générales", questions: [{ answer: 1, options: ["a", "b", "c"] }, { answer: 0, options: ["a", "b", "c"] }] },
    { id: "public-service", label: "Service public", questions: [{ answer: 2, options: ["a", "b", "c"] }] },
    { id: "admin", label: "Administration", answer: 1, options: ["a", "b"] }
  ];
  const summary = getAcademyProgressSummary(tracks, {
    "general-knowledge:0": 1, "general-knowledge:1": 2, "public-service:0": 2, "admin:0": 0
  });
  assert.equal(summary.answered, 4);
  assert.equal(summary.correct, 2);
  assert.equal(summary.total, 4);
  assert.equal(summary.percent, 100);
  assert.equal(summary.completedTracks, 3);
  assert.deepEqual(summary.tracks.map(({ id, answered, correct, completed }) => ({ id, answered, correct, completed })), [
    { id: "general-knowledge", answered: 2, correct: 1, completed: true },
    { id: "public-service", answered: 1, correct: 1, completed: true },
    { id: "admin", answered: 1, correct: 0, completed: true }
  ]);
});

test("summary ignores locally stored answers outside the current question options", () => {
  const tracks = [{ id: "general-knowledge", questions: [{ answer: 1, options: ["a", "b"] }] }];
  const summary = getAcademyProgressSummary(tracks, {
    "general-knowledge:0": 9,
    "general-knowledge:1": 0,
    "unknown:0": 1
  });
  assert.equal(summary.answered, 0);
  assert.equal(summary.correct, 0);
  assert.equal(summary.percent, 0);
});

test("ignores answers that do not belong to a track question", () => {
  const summary = getAcademyProgressSummary([{ id: "general-knowledge", questions: [{ answer: 0 }] }], {
    "general-knowledge:4": 0, "unknown:0": 1
  });
  assert.equal(summary.answered, 0);
  assert.equal(summary.correct, 0);
  assert.equal(summary.percent, 0);
  assert.equal(summary.completedTracks, 0);
});

test("imports only answers that belong to known questions and valid options", () => {
  const tracks = [
    { id: "general-knowledge", questions: [{ options: ["a", "b"] }, { options: ["a", "b", "c"] }] },
    { id: "public-service", options: ["a", "b"] },
    { id: "other", options: ["a", "b"] }
  ];
  assert.deepEqual(mergeAcademyProgress({ "general-knowledge:0": 0 }, {
    "general-knowledge:0": 1,
    "general-knowledge:1": 2,
    "general-knowledge:2": 0,
    "public-service:0": 1,
    "unknown:0": 0,
    "other:0": 9
  }, tracks), { "general-knowledge:0": 1, "general-knowledge:1": 2, "public-service:0": 1 });
});

test("merging a backup preserves existing answers missing from the imported file", () => {
  const tracks = [{ id: "general-knowledge", questions: [{ options: ["a", "b"] }, { options: ["a", "b"] }] }];
  assert.deepEqual(mergeAcademyProgress({ "general-knowledge:0": 1, "general-knowledge:1": 0 }, {
    "general-knowledge:0": 0
  }, tracks), { "general-knowledge:0": 0, "general-knowledge:1": 0 });
});

test("parses stored progress and validates it against the current course catalogue", () => {
  const tracks = [{ id: "general-knowledge", questions: [{ options: ["a", "b"] }] }];
  assert.deepEqual(parseAcademyProgressStorage(
    JSON.stringify({ "general-knowledge:0": 1, "general-knowledge:1": 0, "unknown:0": 1, "general-knowledge:0:extra": 0 }),
    tracks
  ), { "general-knowledge:0": 1 });
});

test("malformed or unavailable Academy storage safely starts with empty progress", () => {
  const tracks = [{ id: "general-knowledge", questions: [{ options: ["a", "b"] }] }];
  assert.deepEqual(parseAcademyProgressStorage("{broken", tracks), {});
  assert.deepEqual(parseAcademyProgressStorage(null, tracks), {});
  assert.deepEqual(parseAcademyProgressStorage("", tracks), {});
});

test("keeps structurally valid answers until the asynchronously loaded catalogue can validate them", () => {
  const stored = JSON.stringify({ "general-knowledge:0": 1, "general-knowledge:4": 2, "unknown:0": 0 });
  const beforeCatalogue = parseAcademyProgressStorage(stored);
  assert.deepEqual(beforeCatalogue, { "general-knowledge:0": 1, "general-knowledge:4": 2, "unknown:0": 0 });

  const loadedCatalogue = [{
    id: "general-knowledge",
    questions: [
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b", "c"] }
    ]
  }];
  assert.deepEqual(normalizeAcademyProgress(beforeCatalogue, loadedCatalogue), {
    "general-knowledge:0": 1,
    "general-knowledge:4": 2
  });
});

test("preserves imported answers until the asynchronously loaded catalogue can validate them", () => {
  const backup = { "general-knowledge:0": 1, "general-knowledge:4": 2, "unknown:0": 0 };
  const importedBeforeLoad = mergeAcademyProgress({}, backup, null);
  assert.deepEqual(importedBeforeLoad, backup);

  const loadedCatalogue = [{
    id: "general-knowledge",
    questions: [
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b"] },
      { options: ["a", "b", "c"] }
    ]
  }];
  assert.deepEqual(normalizeAcademyProgress(importedBeforeLoad, loadedCatalogue), {
    "general-knowledge:0": 1,
    "general-knowledge:4": 2
  });
});
