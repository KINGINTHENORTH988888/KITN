function escape(value, escapeHtml) {
  return escapeHtml(value == null ? "" : String(value));
}

function number(value, lang) {
  return Number(value || 0).toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA");
}

function renderCard(dossier, ctx) {
  const lang = ctx.lang;
  const counts = ctx.getCounts(dossier);
  return '<a class="dossier-card" href="' + dossier.path + '" data-dossier-route="' + dossier.path + '">' +
    '<span class="dossier-card-number">' + dossier.number + ' <i>· KITN</i></span>' +
    '<span class="dossier-card-eyebrow">' + escape(dossier.eyebrow[lang] || dossier.eyebrow.fr, ctx.escapeHtml) + '</span>' +
    '<strong>' + escape(dossier.title[lang] || dossier.title.fr, ctx.escapeHtml) + '</strong>' +
    '<p>' + escape(dossier.deck[lang] || dossier.deck.fr, ctx.escapeHtml) + '</p>' +
    '<span class="dossier-card-meta">' + number(counts.total, lang) + ' ' + (lang === "ar" ? "موارد مرتبطة" : "ressources reliées") + ' <b>↗</b></span></a>';
}

export function renderDossiersIndex(ctx) {
  const isAr = ctx.lang === "ar";
  return '<section class="dossier-page dossier-index-page">' +
    '<header class="dossier-index-hero"><span class="dossier-eyebrow">KITN / ' + (isAr ? "ملفات موضوعاتية" : "DOSSIERS THÉMATIQUES") + '</span>' +
    '<h1>' + (isAr ? "من المعلومة إلى الفهم." : "Relier les faits pour comprendre les enjeux.") + '</h1>' +
    '<p>' + (isAr ? "ملفات مستقلة تجمع المؤشرات والأخبار والأبحاث والتقارير حول قضايا استراتيجية بالمغرب. يحتفظ كل مورد بمصدره الأصلي." : "Des dossiers indépendants qui rapprochent indicateurs, veille, recherche et rapports autour des grands enjeux du Maroc. Chaque ressource conserve sa source et sa fiche d’origine.") + '</p></header>' +
    '<div class="dossier-index-grid">' + ctx.dossiers.map((dossier) => renderCard(dossier, ctx)).join("") + '</div>' +
    '<p class="dossier-method-note">' + (isAr ? "تُبنى الروابط انطلاقاً من الفهرس الحالي. ولا تعني الصلة الموضوعية التحقق من جميع استنتاجات المصدر." : "Les rapprochements sont calculés à partir des notices actuellement indexées. Un lien thématique ne vaut pas validation des conclusions de la source.") + '</p></section>';
}

function renderResource(item, ctx) {
  const isAr = ctx.lang === "ar";
  const summary = ctx.getEditorialSummary(item, ctx.lang);
  const labels = {
    chiffres: isAr ? "بيانات وإحصاءات" : "Maroc en chiffres",
    veille: isAr ? "رصد" : "Veille",
    science: isAr ? "دراسات وبحث" : "Études & recherche",
    bibliotheque: isAr ? "مكتبة" : "Bibliothèque",
    academy: isAr ? "أكاديمية" : "KITN Academy"
  };
  const key = ctx.getItemKey(item);
  const url = "/publication/" + encodeURIComponent(key);
  const validationStatus = item.statut_validation || "";
  const statusLabel = validationStatus === "a_verifier"
    ? (isAr ? "قيد التحقق" : "À vérifier")
    : validationStatus === "archive"
      ? (isAr ? "مؤرشف" : "Archivé")
      : "";
  return '<article class="dossier-resource"><div class="dossier-resource-meta"><span class="dossier-resource-space">' + escape(labels[ctx.resolveItemSpace(item)] || "", ctx.escapeHtml) + '</span>' +
    (statusLabel ? '<span class="dossier-resource-status is-' + validationStatus + '">' + escape(statusLabel, ctx.escapeHtml) + '</span>' : '') +
    '<time>' + escape(item.date_publication || (isAr ? "تاريخ غير محدد" : "Date non renseignée"), ctx.escapeHtml) + '</time></div>' +
    '<h3><a href="' + url + '">' + escape(item.titre_original || (isAr ? "مورد بدون عنوان" : "Ressource sans titre"), ctx.escapeHtml) + '</a></h3>' +
    '<p>' + escape(item.source_nom || item.revue_ou_institution || "", ctx.escapeHtml) + '</p>' +
    (summary.text ? '<div class="dossier-resource-summary">' + escape(summary.text.slice(0, 260) + (summary.text.length > 260 ? "…" : ""), ctx.escapeHtml) + '</div>' : '') +
    '<a class="dossier-resource-open" href="' + url + '">' + (isAr ? "فتح البطاقة" : "Ouvrir la fiche") + ' ↗</a></article>';
}

export function renderDossierPage(ctx) {
  const isAr = ctx.lang === "ar";
  if (ctx.activeDossierId === "index") return renderDossiersIndex(ctx);
  const dossier = ctx.dossiers.find((entry) => entry.id === ctx.activeDossierId);
  if (!dossier) return renderDossiersIndex(ctx);
  const counts = ctx.getCounts(dossier);
  const resources = ctx.getMatches(dossier).slice().sort((a, b) => String(b.date_publication || "").localeCompare(String(a.date_publication || "")));
  const indicators = ctx.getIndicators(dossier);
  const groups = [
    { id: "chiffres", title: isAr ? "البيانات والمنشورات الإحصائية" : "Données & publications statistiques" },
    { id: "veille", title: isAr ? "الرصد والمستجدات" : "Veille & évolutions" },
    { id: "science", title: isAr ? "الأبحاث والدراسات" : "Études & recherche" },
    { id: "bibliotheque", title: isAr ? "التقارير والوثائق" : "Rapports & documents" },
    { id: "academy", title: isAr ? "موارد للتعلم" : "Ressources pédagogiques" }
  ];
  const groupMarkup = groups.map((group) => {
    const matches = resources.filter((item) => ctx.resolveItemSpace(item) === group.id);
    if (!matches.length) return "";
    return '<section class="dossier-resource-section"><div class="dossier-section-heading"><span>' + escape(group.title, ctx.escapeHtml) + '</span><strong>' + number(matches.length, ctx.lang) + '</strong></div>' +
      '<div class="dossier-resource-list">' + matches.map((item) => renderResource(item, ctx)).join("") + '</div></section>';
  }).join("");
  const indicatorMarkup = indicators.length ? '<div class="dossier-indicator-grid">' + indicators.slice(0, 8).map((indicator) => {
    const label = isAr ? (ctx.getLocalizedStatisticField(indicator, "label", "ar") || indicator.label_fr || indicator.indicator_code) : (indicator.label_fr || indicator.label_ar || indicator.indicator_code);
    const unit = isAr ? (ctx.getLocalizedStatisticField(indicator, "unit", "ar") || indicator.unit_fr || "") : (indicator.unit_fr || indicator.unit_ar || "");
    const latest = indicator.latest && indicator.latest.value !== null && indicator.latest.value !== undefined
      ? ctx.formatStatisticValue(indicator, indicator.latest.value)
      : (isAr ? "غير متاح" : "Non disponible");
    return '<button type="button" class="dossier-indicator" data-space-id="chiffres" data-stat-search-code="' + escape(indicator.indicator_code || "", ctx.escapeHtml) + '">' +
      '<span>' + escape(indicator.latest && indicator.latest.year || "", ctx.escapeHtml) + '</span><strong>' + escape(latest, ctx.escapeHtml) + ' ' + escape(unit, ctx.escapeHtml) + '</strong>' +
      '<em>' + escape(label, ctx.escapeHtml) + '</em><small>' + escape(indicator.source_name || "", ctx.escapeHtml) + '</small></button>';
  }).join("") + '</div>' : '<p class="dossier-empty-note">' + (ctx.statisticsLoading ? (isAr ? "جارٍ تحميل المؤشرات..." : "Chargement des indicateurs…") : (isAr ? "لا توجد مؤشرات محددة لهذا الملف في الفهرس الحالي." : "Aucun indicateur spécifiquement rattaché à ce dossier dans le catalogue actuel.")) + '</p>';
  const regionalMarkup = ctx.regionalStatisticsLoading ? '<p class="dossier-empty-note">' + (isAr ? "جارٍ تحميل السلاسل الجهوية..." : "Chargement des séries régionales…") + '</p>' : counts.regional ? '<div class="dossier-regional-note"><div><strong>' + number(counts.regional, ctx.lang) + '</strong><span>' + (isAr ? "سلسلة جهوية مرتبطة" : "séries régionales liées") + '</span></div>' +
    '<a href="/maroc-en-chiffres/regions" data-space-id="chiffres" data-editorial-route="/maroc-en-chiffres/regions">' + (isAr ? "استكشاف المقارنة الجهوية" : "Explorer les comparaisons régionales") + ' ↗</a></div>' : "";
  const related = ctx.dossiers.filter((entry) => entry.id !== dossier.id).slice(0, 3);
  return '<article class="dossier-page"><nav class="dossier-breadcrumb" aria-label="' + (isAr ? "مسار التنقل" : "Fil d’Ariane") + '">' +
    '<a href="/dossiers" data-dossier-route="/dossiers">' + (isAr ? "الملفات الموضوعاتية" : "Dossiers thématiques") + '</a><span> / </span><span>' + escape(dossier.title[ctx.lang] || dossier.title.fr, ctx.escapeHtml) + '</span></nav>' +
    '<header class="dossier-hero"><span class="dossier-eyebrow">KITN / ' + escape(dossier.eyebrow[ctx.lang] || dossier.eyebrow.fr, ctx.escapeHtml) + '</span><span class="dossier-number">' + dossier.number + '</span>' +
    '<h1>' + escape(dossier.title[ctx.lang] || dossier.title.fr, ctx.escapeHtml) + '</h1><p>' + escape(dossier.deck[ctx.lang] || dossier.deck.fr, ctx.escapeHtml) + '</p>' +
    '<div class="dossier-stats"><div><strong>' + number(counts.total, ctx.lang) + '</strong><span>' + (isAr ? "موارد وثائقية" : "ressources documentaires") + '</span></div>' +
    '<div><strong>' + (ctx.statisticsLoading ? '…' : number(counts.statistics, ctx.lang)) + '</strong><span>' + (isAr ? "مؤشرات مرتبطة" : "indicateurs liés") + '</span></div>' +
    '<div><strong>' + (ctx.regionalStatisticsLoading ? '…' : number(counts.regional, ctx.lang)) + '</strong><span>' + (isAr ? "سلاسل جهوية" : "séries régionales") + '</span></div></div></header>' +
    '<section class="dossier-reading"><div><span class="dossier-section-kicker">' + (isAr ? "زاوية القراءة" : "SYNTHÈSE DE LECTURE · KITN") + '</span><h2>' + (isAr ? "ما الذي ينبغي ربطه؟" : "Lire les dimensions ensemble.") + '</h2></div>' +
    '<div><p>' + escape(dossier.synthesis[ctx.lang] || dossier.synthesis.fr, ctx.escapeHtml) + '</p><blockquote>' + escape(dossier.question[ctx.lang] || dossier.question.fr, ctx.escapeHtml) + '</blockquote></div></section>' +
    '<section class="dossier-statistics"><div class="dossier-section-heading"><span>' + (isAr ? "مؤشرات وبيانات" : "INDICATEURS & DONNÉES") + '</span><a href="/maroc-en-chiffres" data-space-id="chiffres">' + (isAr ? "كل البيانات" : "Toutes les données") + ' ↗</a></div>' + indicatorMarkup + regionalMarkup + '</section>' +
    '<section class="dossier-resources"><div class="dossier-section-heading"><span>' + (isAr ? "مصادر ووثائق مرتبطة" : "SOURCES & DOCUMENTS ASSOCIÉS") + '</span><span>' + (isAr ? "حسب الفهرس الحالي" : "SELON L’INDEX ACTUEL") + '</span></div>' +
    (groupMarkup || '<p class="dossier-empty-note">' + (isAr ? "لا توجد موارد وثائقية مرتبطة حالياً." : "Aucune ressource documentaire reliée pour le moment.") + '</p>') + '</section>' +
    '<section class="dossier-related"><div class="dossier-section-heading"><span>' + (isAr ? "ملفات أخرى" : "POURSUIVRE L’EXPLORATION") + '</span><a href="/dossiers" data-dossier-route="/dossiers">' + (isAr ? "كل الملفات" : "Tous les dossiers") + ' ↗</a></div>' +
    '<div class="dossier-related-grid">' + related.map((entry) => renderCard(entry, ctx)).join("") + '</div></section>' +
    '<p class="dossier-method-note">' + (isAr ? "المحتويات المعروضة مأخوذة من الفهرس الحالي وقد تتغير مع تحديث قاعدة KITN. الروابط الموضوعاتية إرشادية ولا تمثل تقييماً شاملاً للموضوع." : "Les contenus affichés proviennent de l’index actuel et peuvent évoluer lors de ses mises à jour. Les rapprochements thématiques sont indicatifs : ils ne constituent ni une validation des sources ni une évaluation exhaustive du sujet.") + '</p></article>';
}
