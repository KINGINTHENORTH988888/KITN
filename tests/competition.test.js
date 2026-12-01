import test from "node:test";
import assert from "node:assert/strict";
import { getCompetitionDeadlineStatus, getCompetitionDisplayNotices, isPubliclyVisibleCompetition } from "../src/competition.js";

const sampleNotice = {
  id: "test-official-notice",
  source_id: "emploi_public_maroc",
  type_document: "concours",
  titre_original: "Administrateur 2ème grade - echelle 11",
  date_publication: "2026-11-27",
  url_publication: "https://www.emploi-public.ma/fr/concours/details/test",
  pdf_direct: "https://www.emploi-public.ma/fr/concours/download/test",
  resume: "Concours de recrutement de la fonction publique au Maroc. Administration organisatrice: Ministère de l'Intérieur. Grade: Administrateur 2ème grade - echelle 11. Nombre de postes: 12. Délai de dépôt: 18 Décembre 2026 - 16:30. Date du concours: 29 Janvier 2027. Code du concours: ABC."
};

test("keeps official recruitment notices visible when nested qualification data is missing", () => {
  const notices = getCompetitionDisplayNotices([sampleNotice]);
  assert.equal(notices.length, 1);
  assert.equal(notices[0].concours.matching.status, "a_verifier");
  assert.equal(notices[0].concours.detail_url, sampleNotice.url_publication);
  assert.equal(notices[0].concours.document_url, sampleNotice.pdf_direct);
});

test("extracts core recruitment fields from the normalized public summary", () => {
  const [notice] = getCompetitionDisplayNotices([sampleNotice]);
  assert.equal(notice.concours.administration, "Ministère de l'Intérieur");
  assert.equal(notice.concours.grade, "Administrateur 2ème grade - echelle 11");
  assert.equal(notice.concours.posts, "12");
  assert.equal(notice.concours.deadline, "18 Décembre 2026 - 16:30");
  assert.equal(notice.concours.deadline_date, "2026-12-18");
  assert.equal(notice.concours.exam_date, "29 Janvier 2027");
  assert.equal(notice.concours.code, "ABC");
});

test("categorizes the role without certifying candidate eligibility", () => {
  const [notice] = getCompetitionDisplayNotices([sampleNotice]);
  assert.deepEqual(notice.concours.matching.categories, ["administrateur_echelle_11"]);
  assert.equal(notice.concours.matching.status, "a_verifier");
});

test("classifies competition deadlines against the Morocco local date", () => {
  const referenceDate = new Date("2026-11-30T12:00:00Z");
  assert.equal(getCompetitionDeadlineStatus("2026-12-18", referenceDate), "open");
  assert.equal(getCompetitionDeadlineStatus("2026-11-29", referenceDate), "expired");
  assert.equal(getCompetitionDeadlineStatus("2026-02-31", referenceDate), "unknown");
});

// Regression coverage for the public recruitment data contract.


test("keeps every official competition notice visible regardless of eligibility classification", () => {
  const uncertain = { ...sampleNotice, concours: { matching: { status: "a_verifier" } } };
  const outsideReference = { ...sampleNotice, concours: { matching: { status: "hors_profil" } } };
  const noMatchingMetadata = { ...sampleNotice };
  assert.equal(isPubliclyVisibleCompetition(uncertain), true);
  assert.equal(isPubliclyVisibleCompetition(outsideReference), true);
  assert.equal(isPubliclyVisibleCompetition(noMatchingMetadata), true);
  assert.equal(isPubliclyVisibleCompetition({ ...sampleNotice, source_id: "other_source" }), false);
  assert.equal(isPubliclyVisibleCompetition({ ...sampleNotice, type_document: "article_presse" }), false);
});


test("overrides an eligibility classification when essential official fields are missing", () => {
  const falselyStrong = {
    ...sampleNotice,
    concours: {
      administration: "Ministère de l'Intérieur",
      grade: "Administrateur 2ème grade - echelle 11",
      diploma: "",
      specialty: "Marketing",
      matching: { status: "correspondance_forte", categories: ["administrateur_echelle_11"] }
    }
  };
  const falselyOutside = {
    ...sampleNotice,
    titre_original: "Administrateur 2ème grade - echelle 11",
    resume: "Concours de recrutement. Administration organisatrice: Ministère de l'Intérieur. Grade: Administrateur 2ème grade - echelle 11. Nombre de postes: 12.",
    concours: {
      administration: "Ministère de l'Intérieur",
      grade: "Administrateur 2ème grade - echelle 11",
      diploma: "Master",
      specialty: "",
      matching: { status: "hors_profil", categories: ["administrateur_echelle_11"] }
    }
  };
  assert.equal(getCompetitionDisplayNotices([falselyStrong])[0].concours.matching.status, "a_verifier");
  assert.equal(getCompetitionDisplayNotices([falselyOutside])[0].concours.matching.status, "a_verifier");
});


test("treats placeholder qualification values as missing metadata", () => {
  const notice = {
    ...sampleNotice,
    titre_original: "Administrateur 2ème grade - echelle 11",
    resume: "Administration organisatrice : Ministère de l'Intérieur. Grade : Administrateur 2ème grade - echelle 11.",
    concours: {
      administration: "Ministère de l'Intérieur",
      grade: "Administrateur 2ème grade - echelle 11",
      diploma: "Non renseigné",
      specialty: "-",
      matching: { status: "correspondance_forte", categories: ["administrateur_echelle_11"] }
    }
  };
  assert.equal(getCompetitionDisplayNotices([notice])[0].concours.matching.status, "a_verifier");
});


test("never exposes an eligibility certification flag from stale source metadata", () => {
  const notice = {
    ...sampleNotice,
    concours: {
      administration: "Ministère de l'Intérieur",
      grade: "Administrateur 2ème grade - echelle 11",
      diploma: "Master",
      specialty: "Marketing",
      matching: {
        status: "correspondance_forte",
        categories: ["administrateur_echelle_11"],
        eligibility_certified: true
      }
    }
  };
  const result = getCompetitionDisplayNotices([notice])[0].concours.matching;
  assert.equal(result.status, "correspondance_forte");
  assert.equal(result.eligibility_certified, false);
});
