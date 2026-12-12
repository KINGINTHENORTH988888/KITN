export const VEILLE_DOMAINS_7 = [
  {
    id: "institutions_gouvernance",
    labelFr: "Institutions et gouvernance",
    labelAr: "المؤسسات والحكامة",
    description: "Réformes institutionnelles, décisions gouvernementales, textes législatifs et dialogue social.",
  },
  {
    id: "economie_finances_publiques",
    labelFr: "Économie et finances publiques",
    labelAr: "الاقتصاد والمالية العمومية",
    description: "Croissance, loi de finances, fiscalité, politique monétaire, dette et échanges extérieurs.",
  },
  {
    id: "administration_territoriale",
    labelFr: "Administration territoriale et développement régional",
    labelAr: "الإدارة الترابية والتنمية الجهوية",
    description: "Régionalisation avancée, collectivités territoriales, gouvernance locale et projets territoriaux.",
  },
  {
    id: "emploi_travail",
    labelFr: "Emploi et travail",
    labelAr: "التشغيل والشغل",
    description: "Marché du travail, recrutement public, concours, formation professionnelle et rémunérations.",
  },
  {
    id: "interieur_securite",
    labelFr: "Intérieur et sécurité",
    labelAr: "الداخلية والأمن",
    description: "Administration intérieure, sécurité publique, protection civile et gestion des crises.",
  },
  {
    id: "relations_internationales_diplomatie",
    labelFr: "Relations internationales et diplomatie",
    labelAr: "العلاقات الدولية والدبلوماسية",
    description: "Diplomatie marocaine, accords bilatéraux, coopération régionale/internationale et MRE.",
  },
  {
    id: "societe_developpement_humain",
    labelFr: "Société et développement humain",
    labelAr: "المجتمع والتنمية البشرية",
    description: "Éducation, enseignement supérieur, santé, protection sociale, démographie et habitat.",
  },
];

const WORKFLOW_LABELS = {
  a_verifier: { fr: "À vérifier", ar: "قيد التحقق" },
  verifiee: { fr: "Vérifiée", ar: "تم التحقق" },
  publiee: { fr: "Publiée", ar: "منشورة" },
};

const PRIORITY_LABELS = {
  elevee: { fr: "Priorité élevée", ar: "أولوية قصوى" },
  moyenne: { fr: "Priorité moyenne", ar: "أولوية متوسطة" },
  faible: { fr: "Priorité faible", ar: "أولوية منخفضة" },
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function normalizeStatus(item) {
  const raw = String(item?.statut_workflow || item?.statut_validation || "a_verifier")
    .trim()
    .toLowerCase();
  if (raw === "publiee" || raw === "publié" || raw === "publie") return "publiee";
  if (raw === "verifiee" || raw === "vérifiée" || raw === "valide" || raw === "validé") return "verifiee";
  return "a_verifier";
}

function normalizePriority(item) {
  const raw = String(item?.priorite_veille || item?.niveau_pertinence || "moyenne")
    .trim()
    .toLowerCase();
  if (raw === "elevee" || raw === "élevée" || raw === "haute" || raw === "tres_elevee") return "elevee";
  if (raw === "faible" || raw === "basse") return "faible";
  return "moyenne";
}

function normalizeLang(item) {
  const raw = String(item?.langue_originale || item?.langue || "fr").trim().toLowerCase();
  return raw.startsWith("ar") ? "ar" : "fr";
}

function getTitle(item) {
  return item?.titre_original || item?.titre || item?.title || "Notice sans titre";
}

function getShortSummary(item) {
  return item?.resume_court || item?.resume_fr || item?.resume || "";
}

function getDetailedSummary(item) {
  return item?.resume_detaille || item?.texte_extrait || getShortSummary(item);
}

function getSourceName(item) {
  return item?.revue_ou_institution || item?.source_nom || item?.source_name || item?.source_id || "Source";
}

function getOriginalUrl(item) {
  return item?.url_publication || item?.url || "";
}

export function computeVeilleStats(items, activeSourcesCount = 0) {
  const veilleItems = (Array.isArray(items) ? items : []).filter(
    (it) => it && (it.espace === "veille" || it.type_document === "article_presse")
  );
  let verifiedCount = 0;
  let toVerifyCount = 0;
  let publishedCount = 0;
  const domainCounts = Object.fromEntries(VEILLE_DOMAINS_7.map((d) => [d.id, 0]));

  for (const it of veilleItems) {
    const st = normalizeStatus(it);
    if (st === "verifiee") verifiedCount += 1;
    else if (st === "publiee") publishedCount += 1;
    else toVerifyCount += 1;

    const pole = it.pole;
    if (pole && Object.prototype.hasOwnProperty.call(domainCounts, pole)) {
      domainCounts[pole] += 1;
    }
  }

  return {
    collectedCount: veilleItems.length,
    monitoredSourcesCount: activeSourcesCount,
    verifiedCount,
    toVerifyCount,
    publishedCount,
    domainCounts,
  };
}

export function filterAndSortVeilleItems(items, filters = {}) {
  const {
    query = "",
    domain = "",
    source = "",
    lang = "",
    dateFrom = "",
    dateTo = "",
    docType = "",
    priority = "",
    status = "",
    favoritesOnly = false,
    favoriteIds = [],
    sortBy = "recent",
  } = filters;

  const q = String(query || "").trim().toLowerCase();
  const favSet = new Set(Array.isArray(favoriteIds) ? favoriteIds : []);

  const filtered = (Array.isArray(items) ? items : []).filter((it) => {
    if (!it || (it.espace !== "veille" && it.type_document !== "article_presse")) return false;
    if (domain && it.pole !== domain && !(Array.isArray(it.poles_secondaires) && it.poles_secondaires.includes(domain))) {
      return false;
    }
    if (source && getSourceName(it).toLowerCase() !== String(source).toLowerCase()) {
      return false;
    }
    if (lang && normalizeLang(it) !== String(lang).toLowerCase()) {
      return false;
    }
    const pubDate = String(it.date_publication || "").slice(0, 10);
    if (dateFrom && (!pubDate || pubDate < dateFrom)) return false;
    if (dateTo && (!pubDate || pubDate > dateTo)) return false;
    if (docType && String(it.type_document || "").toLowerCase() !== String(docType).toLowerCase()) {
      return false;
    }
    if (priority && normalizePriority(it) !== String(priority).toLowerCase()) {
      return false;
    }
    if (status && normalizeStatus(it) !== String(status).toLowerCase()) {
      return false;
    }
    if (favoritesOnly && !favSet.has(it.id)) {
      return false;
    }
    if (q) {
      const haystack = [
        getTitle(it),
        getShortSummary(it),
        getDetailedSummary(it),
        getSourceName(it),
        ...(Array.isArray(it.mots_cles) ? it.mots_cles : []),
      ]
        .join(" ")
        .toLowerCase();
      if (!haystack.includes(q)) return false;
    }
    return true;
  });

  const priorityRank = { elevee: 3, moyenne: 2, faible: 1 };

  return filtered.sort((a, b) => {
    if (sortBy === "relevance") {
      const sa = Number(a.score_pertinence || 0);
      const sb = Number(b.score_pertinence || 0);
      if (sb !== sa) return sb - sa;
    } else if (sortBy === "official") {
      const oa = a.lien_maroc === "direct" && normalizePriority(a) === "elevee" ? 1 : 0;
      const ob = b.lien_maroc === "direct" && normalizePriority(b) === "elevee" ? 1 : 0;
      if (ob !== oa) return ob - oa;
    }
    const da = String(a.date_publication || "");
    const db = String(b.date_publication || "");
    return db.localeCompare(da);
  });
}

export function renderVeilleSection(container, payload = {}, options = {}) {
  if (!container) return;
  const items = Array.isArray(payload.items) ? payload.items : [];
  const activeSourcesCount = Number(payload.active_sources || 0);
  const updatedAt = payload.generated_at || "";
  const stats = computeVeilleStats(items, activeSourcesCount);

  const state = {
    query: "",
    domain: "",
    source: "",
    lang: "",
    dateFrom: "",
    dateTo: "",
    docType: "",
    priority: "",
    status: "",
    favoritesOnly: false,
    favoriteIds: Array.isArray(options.favoriteIds) ? [...options.favoriteIds] : [],
    sortBy: "recent",
    expandedIds: new Set(),
    activeDetailId: null,
    activeVerifyId: null,
  };

  const sourcesList = Array.from(
    new Set(
      items
        .filter((it) => it && (it.espace === "veille" || it.type_document === "article_presse"))
        .map((it) => getSourceName(it))
        .filter(Boolean)
    )
  ).sort((a, b) => a.localeCompare(b));

  const docTypesList = Array.from(
    new Set(
      items
        .filter((it) => it && (it.espace === "veille" || it.type_document === "article_presse"))
        .map((it) => it.type_document)
        .filter(Boolean)
    )
  ).sort();

  const render = () => {
    const visibleItems = filterAndSortVeilleItems(items, state);
    const activeDetailItem = visibleItems.find((x) => x.id === state.activeDetailId) || items.find((x) => x.id === state.activeDetailId) || null;
    const activeVerifyItem = visibleItems.find((x) => x.id === state.activeVerifyId) || items.find((x) => x.id === state.activeVerifyId) || null;

    container.innerHTML = `
      <section class="kitn-veille" aria-label="Actualité et veille stratégique">
        <header class="kitn-veille__header">
          <p class="kitn-veille__kicker">ACTUALITÉ &amp; VEILLE STRATÉGIQUE</p>
          <p class="kitn-veille__intro">
            Suivre les évolutions institutionnelles, comprendre les transformations économiques et sociales et anticiper les enjeux du Maroc.
          </p>
          <div class="kitn-veille__kpis">
            <div class="kitn-kpi"><strong>${stats.collectedCount}</strong><span>Publications collectées</span></div>
            <div class="kitn-kpi"><strong>${stats.monitoredSourcesCount}</strong><span>Sources surveillées</span></div>
            <div class="kitn-kpi"><strong>${stats.verifiedCount}</strong><span>Articles vérifiés</span></div>
            <div class="kitn-kpi"><strong>${stats.toVerifyCount}</strong><span>Articles à vérifier</span></div>
            <div class="kitn-kpi"><strong>${escapeHtml(updatedAt ? updatedAt.slice(0, 16).replace("T", " ") : "—")}</strong><span>Dernière actualisation</span></div>
          </div>
        </header>

        <section class="kitn-veille__domains" aria-label="Cartographie des 7 domaines">
          <div class="kitn-domains-grid">
            ${VEILLE_DOMAINS_7.map((dom) => {
              const count = stats.domainCounts[dom.id] || 0;
              const isSelected = state.domain === dom.id;
              return `
                <article class="kitn-domain-card ${isSelected ? "is-active" : ""}">
                  <h3>${escapeHtml(dom.labelFr)}</h3>
                  <p class="kitn-domain-card__ar" lang="ar" dir="rtl">${escapeHtml(dom.labelAr)}</p>
                  <p class="kitn-domain-card__desc">${escapeHtml(dom.description)}</p>
                  <div class="kitn-domain-card__footer">
                    <span>${count} publication${count > 1 ? "s" : ""}</span>
                    <button type="button" class="kitn-btn-link" data-action="select-domain" data-domain="${escapeHtml(dom.id)}">
                      ${isSelected ? "Réinitialiser le domaine" : "Explorer les notices"}
                    </button>
                  </div>
                </article>
              `;
            }).join("")}
          </div>
        </section>

        <section class="kitn-veille__filters" aria-label="Filtres de recherche">
          <input type="search" data-filter="query" value="${escapeHtml(state.query)}" placeholder="Rechercher par titre, résumé ou mot-clé..." />
          <select data-filter="domain">
            <option value="">Tous les domaines (7)</option>
            ${VEILLE_DOMAINS_7.map((d) => `<option value="${escapeHtml(d.id)}" ${state.domain === d.id ? "selected" : ""}>${escapeHtml(d.labelFr)}</option>`).join("")}
          </select>
          <select data-filter="source">
            <option value="">Toutes les sources</option>
            ${sourcesList.map((s) => `<option value="${escapeHtml(s)}" ${state.source === s ? "selected" : ""}>${escapeHtml(s)}</option>`).join("")}
          </select>
          <select data-filter="lang">
            <option value="">FR &amp; AR</option>
            <option value="fr" ${state.lang === "fr" ? "selected" : ""}>Français (FR)</option>
            <option value="ar" ${state.lang === "ar" ? "selected" : ""}>Arabe (AR)</option>
          </select>
          <select data-filter="docType">
            <option value="">Tous types de document</option>
            ${docTypesList.map((t) => `<option value="${escapeHtml(t)}" ${state.docType === t ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}
          </select>
          <select data-filter="priority">
            <option value="">Tous niveaux de pertinence</option>
            <option value="elevee" ${state.priority === "elevee" ? "selected" : ""}>Priorité élevée</option>
            <option value="moyenne" ${state.priority === "moyenne" ? "selected" : ""}>Priorité moyenne</option>
            <option value="faible" ${state.priority === "faible" ? "selected" : ""}>Priorité faible</option>
          </select>
          <select data-filter="status">
            <option value="">Tous statuts</option>
            <option value="a_verifier" ${state.status === "a_verifier" ? "selected" : ""}>À vérifier</option>
            <option value="verifiee" ${state.status === "verifiee" ? "selected" : ""}>Vérifiée</option>
            <option value="publiee" ${state.status === "publiee" ? "selected" : ""}>Publiée</option>
          </select>
          <input type="date" data-filter="dateFrom" value="${escapeHtml(state.dateFrom)}" aria-label="Date de début" />
          <input type="date" data-filter="dateTo" value="${escapeHtml(state.dateTo)}" aria-label="Date de fin" />
          <label class="kitn-checkbox">
            <input type="checkbox" data-filter="favoritesOnly" ${state.favoritesOnly ? "checked" : ""} />
            Favoris uniquement
          </label>
          <select data-filter="sortBy">
            <option value="recent" ${state.sortBy === "recent" ? "selected" : ""}>Tri : Plus récent</option>
            <option value="relevance" ${state.sortBy === "relevance" ? "selected" : ""}>Tri : Plus pertinent</option>
            <option value="official" ${state.sortBy === "official" ? "selected" : ""}>Tri : Source officielle en priorité</option>
          </select>
        </section>

        <section class="kitn-veille__list" aria-label="Notices de veille">
          ${visibleItems.length === 0
            ? `<p class="kitn-empty">Aucune notice ne correspond aux filtres sélectionnés.</p>`
            : visibleItems.map((item) => {
                const lang = normalizeLang(item);
                const dirAttr = lang === "ar" ? `lang="ar" dir="rtl"` : `lang="fr" dir="ltr"`;
                const statusKey = normalizeStatus(item);
                const prioKey = normalizePriority(item);
                const isExpanded = state.expandedIds.has(item.id);
                const isFav = state.favoriteIds.includes(item.id);
                const shortTxt = getShortSummary(item);
                const detailTxt = getDetailedSummary(item);
                const keywords = Array.isArray(item.mots_cles) ? item.mots_cles.slice(0, 6) : [];
                const linkedSources = Array.isArray(item.sources_liees) ? item.sources_liees : [];
                const originalUrl = getOriginalUrl(item);

                return `
                  <article class="kitn-notice-card" ${dirAttr} data-id="${escapeHtml(item.id)}">
                    <div class="kitn-notice-card__meta">
                      <span>${escapeHtml(item.date_publication || "Date non précisée")}</span>
                      <span>${escapeHtml(item.pole_label_fr || item.pole || "Institutions et gouvernance")}</span>
                      <span>${escapeHtml(getSourceName(item))}</span>
                      <span>${lang.toUpperCase()}</span>
                      <span>${escapeHtml(PRIORITY_LABELS[prioKey]?.fr || "Priorité moyenne")}</span>
                      <span class="kitn-status kitn-status--${escapeHtml(statusKey)}">${escapeHtml(WORKFLOW_LABELS[statusKey]?.fr || "À vérifier")}</span>
                      <button type="button" class="kitn-btn-fav" data-action="toggle-fav" data-id="${escapeHtml(item.id)}">${isFav ? "★ Favori" : "☆ Favori"}</button>
                    </div>

                    <h4 class="kitn-notice-card__title">
                      <button type="button" class="kitn-btn-link" data-action="open-detail" data-id="${escapeHtml(item.id)}">${escapeHtml(getTitle(item))}</button>
                    </h4>

                    <p class="kitn-notice-card__summary">${escapeHtml(isExpanded ? detailTxt : shortTxt)}</p>

                    ${detailTxt && detailTxt !== shortTxt
                      ? `<button type="button" class="kitn-btn-link" data-action="toggle-expand" data-id="${escapeHtml(item.id)}">${isExpanded ? "Réduire le résumé" : "Afficher la suite du résumé"}</button>`
                      : ""}

                    ${keywords.length > 0
                      ? `<div class="kitn-notice-card__tags">${keywords.map((kw) => `<span class="kitn-tag">${escapeHtml(kw)}</span>`).join("")}</div>`
                      : ""}

                    ${linkedSources.length > 1
                      ? `<p class="kitn-notice-card__dups">Sources regroupées (${linkedSources.length}) : ${linkedSources.map((s) => escapeHtml(s.source || "")).filter(Boolean).join(" · ")}</p>`
                      : ""}

                    <div class="kitn-notice-card__actions">
                      <button type="button" class="kitn-btn kitn-btn--verify" data-action="open-verify" data-id="${escapeHtml(item.id)}">Vérifier l'article</button>
                      ${originalUrl
                        ? `<a class="kitn-btn kitn-btn--consult" href="${escapeHtml(originalUrl)}" target="_blank" rel="noopener noreferrer">Consulter l'article</a>`
                        : `<span class="kitn-btn kitn-btn--disabled">Lien indisponible</span>`}
                      <button type="button" class="kitn-btn kitn-btn--ghost" data-action="open-detail" data-id="${escapeHtml(item.id)}">Fiche détaillée</button>
                    </div>
                  </article>
                `;
              }).join("")}
        </section>

        ${activeDetailItem ? renderDetailDrawer(activeDetailItem) : ""}
        ${activeVerifyItem ? renderVerifyPanel(activeVerifyItem) : ""}
      </section>
    `;

    bindEvents();
  };

  const renderDetailDrawer = (item) => {
    const facts = Array.isArray(item.faits_essentiels) ? item.faits_essentiels : [];
    const figures = Array.isArray(item.chiffres_cles) ? item.chiffres_cles : [];
    const institutions = Array.isArray(item.institutions_concernees) ? item.institutions_concernees : [];
    const secondary = Array.isArray(item.poles_secondaires) ? item.poles_secondaires : [];
    const similar = Array.isArray(item.sources_liees) ? item.sources_liees : [];
    const history = Array.isArray(item.historique_verification) ? item.historique_verification : [];

    return `
      <aside class="kitn-drawer" aria-label="Fiche détaillée de l'article">
        <div class="kitn-drawer__inner">
          <button type="button" class="kitn-btn kitn-btn--ghost" data-action="close-detail">Fermer</button>
          <h3>${escapeHtml(getTitle(item))}</h3>
          <p><strong>Source :</strong> ${escapeHtml(getSourceName(item))} — <strong>Date :</strong> ${escapeHtml(item.date_publication || "—")}</p>
          <p><strong>Résumé détaillé :</strong> ${escapeHtml(getDetailedSummary(item))}</p>
          ${facts.length > 0 ? `<div><strong>Faits essentiels :</strong><ul>${facts.map((f) => `<li>${escapeHtml(f)}</li>`).join("")}</ul></div>` : ""}
          ${figures.length > 0 ? `<p><strong>Chiffres clés :</strong> ${figures.map((c) => escapeHtml(c)).join(" · ")}</p>` : ""}
          ${institutions.length > 0 ? `<p><strong>Institutions concernées :</strong> ${institutions.map((i) => escapeHtml(i)).join(" · ")}</p>` : ""}
          ${secondary.length > 0 ? `<p><strong>Domaines secondaires :</strong> ${secondary.map((s) => escapeHtml(s)).join(" · ")}</p>` : ""}
          ${similar.length > 1 ? `<div><strong>Publications similaires :</strong><ul>${similar.map((s) => `<li>${escapeHtml(s.source || "")} — ${escapeHtml(s.date || "")}</li>`).join("")}</ul></div>` : ""}
          ${history.length > 0 ? `<div><strong>Historique de vérification :</strong><ul>${history.map((h) => `<li>${escapeHtml(h.date || "")} : ${escapeHtml(h.action || h.statut || "")}</li>`).join("")}</ul></div>` : ""}
          <div class="kitn-notice-card__actions">
            <button type="button" class="kitn-btn kitn-btn--verify" data-action="open-verify" data-id="${escapeHtml(item.id)}">Vérifier l'article</button>
            ${getOriginalUrl(item) ? `<a class="kitn-btn kitn-btn--consult" href="${escapeHtml(getOriginalUrl(item))}" target="_blank" rel="noopener noreferrer">Consulter l'article</a>` : ""}
          </div>
        </div>
      </aside>
    `;
  };

  const renderVerifyPanel = (item) => {
    const currentStatus = normalizeStatus(item);
    return `
      <aside class="kitn-modal" aria-label="Interface de vérification de l'article">
        <div class="kitn-modal__inner">
          <h3>Vérifier l'article</h3>
          <p><strong>Titre :</strong> ${escapeHtml(getTitle(item))}</p>
          <p><strong>Source :</strong> ${escapeHtml(getSourceName(item))} · <strong>Statut actuel :</strong> ${escapeHtml(WORKFLOW_LABELS[currentStatus]?.fr || "À vérifier")}</p>
          <p>${escapeHtml(getDetailedSummary(item) || "Contenu résumé indisponible.")}</p>
          <div class="kitn-notice-card__actions">
            <button type="button" class="kitn-btn kitn-btn--verify" data-action="confirm-verify" data-id="${escapeHtml(item.id)}">Marquer comme vérifié</button>
            <button type="button" class="kitn-btn kitn-btn--consult" data-action="confirm-publish" data-id="${escapeHtml(item.id)}">Valider et publier</button>
            <button type="button" class="kitn-btn kitn-btn--ghost" data-action="discard-item" data-id="${escapeHtml(item.id)}">Écarter</button>
            <button type="button" class="kitn-btn kitn-btn--ghost" data-action="close-verify">Fermer</button>
          </div>
        </div>
      </aside>
    `;
  };

  const updateWorkflowStatus = (itemId, nextStatus, discarded = false) => {
    const idx = items.findIndex((x) => x.id === itemId);
    if (idx === -1) return;
    const prevStatus = normalizeStatus(items[idx]);
    const nowIso = new Date().toISOString();
    const hist = Array.isArray(items[idx].historique_verification) ? [...items[idx].historique_verification] : [];
    hist.push({
      date: nowIso,
      statut_precedent: prevStatus,
      action: discarded ? "ecarte" : nextStatus,
    });
    items[idx] = {
      ...items[idx],
      statut_workflow: discarded ? "a_verifier" : nextStatus,
      statut_validation: discarded ? "archive" : nextStatus === "a_verifier" ? "a_verifier" : "valide",
      ecarte: discarded,
      historique_verification: hist,
    };
    state.activeVerifyId = null;
    if (typeof options.onStatusChange === "function") {
      options.onStatusChange(items[idx], { prevStatus, nextStatus, discarded });
    }
    render();
  };

  const bindEvents = () => {
    container.querySelectorAll("[data-filter]").forEach((el) => {
      const field = el.getAttribute("data-filter");
      const evt = el.type === "checkbox" || el.tagName === "SELECT" ? "change" : "input";
      el.addEventListener(evt, () => {
        state[field] = el.type === "checkbox" ? el.checked : el.value;
        render();
      });
    });

    container.querySelectorAll("[data-action]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const action = btn.getAttribute("data-action");
        const id = btn.getAttribute("data-id") || "";
        if (action === "select-domain") {
          const dom = btn.getAttribute("data-domain") || "";
          state.domain = state.domain === dom ? "" : dom;
          render();
        } else if (action === "toggle-expand") {
          if (state.expandedIds.has(id)) state.expandedIds.delete(id);
          else state.expandedIds.add(id);
          render();
        } else if (action === "toggle-fav") {
          if (state.favoriteIds.includes(id)) {
            state.favoriteIds = state.favoriteIds.filter((x) => x !== id);
          } else {
            state.favoriteIds.push(id);
          }
          if (typeof options.onFavoritesChange === "function") {
            options.onFavoritesChange([...state.favoriteIds]);
          }
          render();
        } else if (action === "open-detail") {
          state.activeDetailId = id;
          render();
        } else if (action === "close-detail") {
          state.activeDetailId = null;
          render();
        } else if (action === "open-verify") {
          state.activeVerifyId = id;
          render();
        } else if (action === "close-verify") {
          state.activeVerifyId = null;
          render();
        } else if (action === "confirm-verify") {
          updateWorkflowStatus(id, "verifiee", false);
        } else if (action === "confirm-publish") {
          updateWorkflowStatus(id, "publiee", false);
        } else if (action === "discard-item") {
          updateWorkflowStatus(id, "a_verifier", true);
        }
      });
    });
  };

  render();
}
