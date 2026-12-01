/**
 * Public display rules for official recruitment notices.
 * Missing qualification data is a review state, never a reason to hide an official notice.
 */
export function isPubliclyVisibleCompetition(item) {
  // Eligibility is a filter label, not a publication permission.
  // Every official notice stays discoverable, including incomplete or
  // out-of-profile notices; the UI must label its qualification status.
  return item?.source_id === "emploi_public_maroc"
    && item?.type_document === "concours";
}

export function getCompetitionDeadlineStatus(rawValue, referenceDate = new Date()) {
  const raw = String(rawValue || "").trim();
  if (!raw) return "unknown";
  let match = raw.match(/^(\d{4})-(\d{2})-(\d{2})(?:$|T)/);
  let year, month, day;
  if (match) {
    year = Number(match[1]); month = Number(match[2]); day = Number(match[3]);
  } else {
    match = raw.match(/^(\d{1,2})[\/. -](\d{1,2})[\/. -](\d{4})$/);
    if (!match) return "unknown";
    day = Number(match[1]); month = Number(match[2]); year = Number(match[3]);
  }
  const parsed = new Date(Date.UTC(year, month - 1, day));
  if (parsed.getUTCFullYear() !== year || parsed.getUTCMonth() !== month - 1 || parsed.getUTCDate() !== day) return "unknown";
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Africa/Casablanca", year: "numeric", month: "2-digit", day: "2-digit"
  }).formatToParts(referenceDate);
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  const today = [values.year, values.month, values.day].join("-");
  const deadline = [String(year).padStart(4, "0"), String(month).padStart(2, "0"), String(day).padStart(2, "0")].join("-");
  return deadline >= today ? "open" : "expired";
}

function readResumeField(text, label, nextLabels) {
  const next = nextLabels.join("|");
  const pattern = new RegExp(label + "\\s*:\\s*(.*?)(?=\\s*\\.?\\s*(?:" + next + ")\\s*:|$)", "i");
  return String(text || "").match(pattern)?.[1]?.trim().replace(/[.;\s]+$/, "") || "";
}

function toIsoFrenchDate(value) {
  const months = {
    janvier: 1, février: 2, fevrier: 2, mars: 3, avril: 4, mai: 5, juin: 6,
    juillet: 7, août: 8, aout: 8, septembre: 9, octobre: 10, novembre: 11,
    décembre: 12, decembre: 12
  };
  const match = String(value || "").toLocaleLowerCase("fr").match(/(\d{1,2})\s+([a-zéû]+)\s+(\d{4})/i);
  if (!match) return "";
  const month = months[match[2]];
  if (!month) return "";
  return [match[3], String(month).padStart(2, "0"), String(Number(match[1])).padStart(2, "0")].join("-");
}

function hasMeaningfulCompetitionValue(value) {
  const normalized = String(value || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().replace(/[^a-z0-9\u0600-\u06FF]+/g, " ").trim();
  const missingValues = new Set([
    "n a", "na", "nd", "nc", "non renseigne", "non precise", "non communique",
    "non disponible", "a confirmer", "a definir", "inconnu", "inconnue",
    "غير محدد", "غير متوفر", "غير مذكور", "غير معروف", "لم يحدد"
  ]);
  return Boolean(normalized) && !missingValues.has(normalized);
}

function inferCompetitionCategories(item, grade, administration) {
  const roleText = (String(item?.titre_original || "") + " " + String(grade || "") + " " + String(administration || ""))
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const categories = [];
  if (/administrateur.*(2e|2eme|deuxieme).*grade.*echelle 11|administrateur.*echelle 11/.test(roleText)) {
    categories.push("administrateur_echelle_11");
  }
  if (/institut royal de l'administration territoriale|\birat\b|المعهد الملكي للادارة الترابية/.test(roleText)) {
    categories.push("irat");
  }
  if (/commissaire.*dgsn|direction generale de la surete nationale|المديرية العامة للامن الوطني/.test(roleText)) {
    categories.push("commissaire_dgsn");
  }
  if (!categories.length && /administrateur|متصرف/.test(roleText)) categories.push("administrateur_autre");
  return categories;
}

export function getCompetitionDisplayNotices(items) {
  const official = Array.isArray(items)
    ? items.filter((item) => item?.source_id === "emploi_public_maroc" && item?.type_document === "concours")
    : [];
  return official.map((item) => {
    const raw = item.concours && typeof item.concours === "object" ? item.concours : {};
    const summary = item.resume || "";
    const labels = [
      "Administration organisatrice", "Grade", "Nombre de postes", "Délai de dépôt",
      "Date du concours", "Code du concours", "Diplôme demandé", "Spécialité",
      "Conditions", "Âge maximum"
    ];
    const administration = raw.administration || readResumeField(summary, "Administration organisatrice", labels.filter((x) => x !== "Administration organisatrice"));
    const grade = raw.grade || readResumeField(summary, "Grade", labels.filter((x) => x !== "Grade"));
    const posts = raw.posts ?? readResumeField(summary, "Nombre de postes", labels.filter((x) => x !== "Nombre de postes"));
    const deadline = raw.deadline || readResumeField(summary, "Délai de dépôt", labels.filter((x) => x !== "Délai de dépôt"));
    const examDate = raw.exam_date || readResumeField(summary, "Date du concours", labels.filter((x) => x !== "Date du concours"));
    const code = raw.code || readResumeField(summary, "Code du concours", labels.filter((x) => x !== "Code du concours"));
    const diploma = raw.diploma || readResumeField(summary, "Diplôme demandé", labels.filter((x) => x !== "Diplôme demandé"));
    const specialty = raw.specialty || readResumeField(summary, "Spécialité", labels.filter((x) => x !== "Spécialité"))
      || (String(item.titre_original || "").match(/Spécialité\s*:\s*(.+)$/i)?.[1] || "");
    const conditions = raw.conditions || readResumeField(summary, "Conditions", labels.filter((x) => x !== "Conditions"));
    const age = raw.age || readResumeField(summary, "Âge maximum", labels.filter((x) => x !== "Âge maximum"));
    const rawMatching = raw.matching && typeof raw.matching === "object" ? raw.matching : {};
    const categories = Array.isArray(rawMatching.categories) && rawMatching.categories.length
      ? rawMatching.categories
      : inferCompetitionCategories(item, grade, administration);
    const qualificationIncomplete = !hasMeaningfulCompetitionValue(administration)
      || !hasMeaningfulCompetitionValue(grade)
      || !hasMeaningfulCompetitionValue(diploma)
      || !hasMeaningfulCompetitionValue(specialty);
    const knownStatus = ["correspondance_forte", "hors_profil", "a_verifier"].includes(rawMatching.status);
    const matching = qualificationIncomplete
      ? {
          ...rawMatching,
          status: "a_verifier",
          reasons: [
            ...(Array.isArray(rawMatching.reasons) ? rawMatching.reasons : []),
            "Des informations essentielles (grade, administration, diplôme ou spécialité) sont absentes ou non extraites ; vérification manuelle nécessaire."
          ],
          categories
        }
      : knownStatus
        ? rawMatching
        : {
            ...rawMatching,
            status: "a_verifier",
            reasons: ["Les critères détaillés d'éligibilité n'ont pas été entièrement extraits ; vérifiez l'avis officiel."],
            categories
          };
    const deadlineDate = raw.deadline_date || toIsoFrenchDate(deadline);
    return {
      ...item,
      concours: {
        ...raw, administration, grade, posts, deadline, deadline_date: deadlineDate,
        exam_date: examDate, code, diploma, specialty, conditions, age,
        matching: { categories, reasons: [], ...matching, categories, eligibility_certified: false },
        detail_url: raw.detail_url || item.url_publication || "",
        document_url: raw.document_url || item.pdf_direct || ""
      }
    };
  });
}
