const SPACE_ORDER = ["chiffres", "veille", "science", "bibliotheque", "academy"];
const SPACE_LABELS = {
  fr: { chiffres: "Maroc en chiffres", veille: "Actualité & veille", science: "Études & recherche", bibliotheque: "Bibliothèque", academy: "Concours & opportunités" },
  ar: { chiffres: "المغرب بالأرقام", veille: "الأخبار والرصد", science: "الدراسات والبحث", bibliotheque: "المكتبة", academy: "المباريات والفرص" }
};
const GUIDE_ICONS = {
  source: '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M20 5 33 10v9c0 8-5.5 13-13 16C12.5 32 7 27 7 19v-9l13-5Z"/><path d="m14 20 4 4 8-9"/></svg>',
  data: '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M7 33V7M7 33h27"/><path d="M12 27v-8h5v8M21 27V11h5v16M30 27v-12h4v12"/></svg>',
  archive: '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M6 12h28v22H6zM4 6h32v6H4z"/><path d="M15 19h10M15 24h10"/></svg>',
  calendar: '<svg viewBox="0 0 40 40" aria-hidden="true"><rect x="6" y="9" width="28" height="25" rx="2"/><path d="M13 5v8M27 5v8M6 16h28M13 23h5M23 23h5M13 28h5"/></svg>'
};
const dateLabel = (raw, lang) => {
  const value = String(raw || "").trim();
  const locale = lang === "ar" ? "ar-MA" : "fr-MA";
  if (/^\d{4}-\d{2}-\d{2}/.test(value)) {
    const date = new Date(value.slice(0, 10) + "T12:00:00Z");
    if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== value.slice(0, 10)) return "";
    return new Intl.DateTimeFormat(locale, { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(date);
  }
  const month = value.match(/^(\d{4})-(\d{2})$/);
  if (month && Number(month[2]) >= 1 && Number(month[2]) <= 12) {
    const date = new Date(Number(month[1]), Number(month[2]) - 1, 1, 12);
    return new Intl.DateTimeFormat(locale, { month: "short", year: "numeric" }).format(date);
  }
  return /^\d{4}$/.test(value) ? value : "";
};
const shortText = (value, limit = 170) => {
  const text = String(value || "").replace(/\s+/g, " ").trim();
  if (text.length <= limit) return text;
  const cut = text.slice(0, limit - 1);
  const boundary = cut.lastIndexOf(" ");
  return (boundary > limit - 38 ? cut.slice(0, boundary) : cut).replace(/[\s.,;:!?…-]+$/u, "") + "…";
};
const itemSource = (item) => String(item?.source_nom || item?.revue_ou_institution || "").trim();
const itemDate = (item, lang) => dateLabel(item?.date_publication, lang);

export function enhanceHomepage(options) {
  const { lang = "fr", spaces = [], visuals = {}, featuredItems = [], resolveSpace = () => "veille", formatDocType = (value) => value || "", formatPole = (value) => value || "" } = options || {};
  const main = document.querySelector("#main-content");
  const hero = main?.querySelector(".hero");
  if (!main || !hero || main.querySelector(".editorial-themes")) return;
  const isAr = lang === "ar";
  const t = (fr, ar) => isAr ? ar : fr;
  const labelFor = (space) => SPACE_LABELS[lang]?.[space] || spaces.find((entry) => entry.id === space)?.label || "";

  // Remove the older dashboard-like hub and generic theme tiles from the landing page.
  main.querySelector("#portal-hub")?.remove();
  main.querySelector("#themes")?.remove();

  // Search remains the real KITN global search. This section only gives it a better frame.
  const searchForm = main.querySelector("#home-search-form");
  if (searchForm) {
    searchForm.setAttribute("aria-label", t("Recherche dans KITN", "البحث في KITN"));
    const label = searchForm.querySelector("label");
    if (label) label.textContent = t("Rechercher dans KITN", "ابحث في KITN");
    const input = searchForm.querySelector("#search-input");
    if (input) input.setAttribute("placeholder", t("Rechercher par titre, mot-clé ou institution…", "ابحث حسب العنوان أو الكلمة المفتاحية أو المؤسسة…"));
    const submit = searchForm.querySelector("button[type=submit]");
    if (submit) submit.textContent = t("Rechercher ↗", "بحث ↗");
  }
  const headerActions = document.querySelector(".topbar-actions");
  if (headerActions && !headerActions.querySelector("[data-home-search-jump]")) {
    const jump = document.createElement("button");
    jump.type = "button";
    jump.className = "lang home-search-jump";
    jump.dataset.homeSearchJump = "true";
    jump.textContent = t("Recherche", "بحث");
    jump.addEventListener("click", () => searchForm?.scrollIntoView({ behavior: "smooth", block: "center" }));
    headerActions.insertBefore(jump, headerActions.firstChild);
  }

  // The hero keeps its real Bab Boujloud photograph and source credit; chapter links are functional.
  if (!hero.querySelector(".hero-chapters")) {
    const chapters = document.createElement("nav");
    chapters.className = "hero-chapters";
    chapters.setAttribute("aria-label", t("Explorer les espaces KITN", "استكشف فضاءات KITN"));
    chapters.innerHTML = SPACE_ORDER.map((space, index) =>
      '<button type="button" data-space-id="' + space + '" class="' + (index === 0 ? "is-current" : "") + '"><span>0' + (index + 1) + '</span>' + labelFor(space) + '</button>'
    ).join("");
    chapters.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => {
      chapters.querySelectorAll("button").forEach((entry) => entry.classList.toggle("is-current", entry === button));
    }));
    hero.appendChild(chapters);
  }

  // Five image-led spaces: shared image ratio, visible credit below the image, aligned action.
  const spaceSection = main.querySelector(".home-spaces");
  if (spaceSection) {
    const grid = spaceSection.querySelector(".home-space-grid");
    const cards = Array.from(spaceSection.querySelectorAll(".home-space-card"));
    cards.sort((a, b) => SPACE_ORDER.indexOf(a.dataset.spaceId) - SPACE_ORDER.indexOf(b.dataset.spaceId));
    cards.forEach((card, index) => {
      const id = card.dataset.spaceId;
      const visual = visuals[id];
      card.style.order = String(index);
      const image = card.querySelector(".home-space-image");
      const credit = card.querySelector(".home-space-image-credit");
      if (credit) {
        const caption = document.createElement("small");
        caption.className = "home-space-credit";
        caption.textContent = credit.textContent.trim();
        credit.remove();
        image?.insertAdjacentElement("afterend", caption);
      }
      if (image) image.setAttribute("aria-label", visual?.altFr || labelFor(id));
      const title = card.querySelector("strong");
      const description = card.querySelector("p");
      const action = card.querySelector(":scope > span:last-child");
      if (title) title.textContent = labelFor(id);
      if (description) description.textContent = shortText(description.textContent, 132);
      if (action) action.className = "home-space-action";
      card.setAttribute("aria-label", t("Explorer ", "استكشف ") + labelFor(id));
    });
    cards.forEach((card) => grid?.appendChild(card));
    const heading = spaceSection.querySelector(".section-head h2");
    const intro = spaceSection.querySelector(".section-head p");
    if (heading) heading.textContent = t("Cinq espaces pour comprendre le Maroc", "خمسة فضاءات لفهم المغرب");
    if (intro) intro.textContent = t("Des données à la veille, des études aux ressources et aux opportunités publiques.", "من البيانات إلى الرصد، ومن الدراسات إلى الوثائق وفرص التوظيف العمومي.");
  }

  // Editorial dossier cards are generated exclusively from actual indexed publications.
  const uniqueBySpace = [];
  const seen = new Set();
  for (const item of featuredItems) {
    const space = resolveSpace(item);
    if (!SPACE_ORDER.includes(space) || seen.has(space) || !String(item?.titre_original || "").trim()) continue;
    seen.add(space);
    uniqueBySpace.push({ item, space });
    if (uniqueBySpace.length === 3) break;
  }
  const dossier = document.createElement("section");
  dossier.className = "section editorial-themes";
  dossier.innerHTML =
    '<div class="section-head"><div><span class="eyebrow">' + t("DOSSIERS & PUBLICATIONS", "ملفات ومنشورات") + '</span><h2>' + t("Des lectures pour prendre du recul", "قراءات لفهم أعمق") + '</h2></div><p>' + t("Une sélection issue des ressources réellement référencées dans KITN.", "مختارات من الموارد المنشورة والمفهرسة فعلياً في KITN.") + '</p></div>';
  const dossierTrack = document.createElement("div");
  dossierTrack.className = "editorial-theme-grid";
  uniqueBySpace.forEach(({ item, space }, index) => {
    const card = document.createElement("article");
    card.className = "editorial-theme-card editorial-theme-card--" + space;
    const visual = visuals[space] || visuals.veille;
    if (visual?.src) card.style.setProperty("--dossier-image", 'url("' + visual.src.replace(/["\\]/g, "") + '")');
    const top = document.createElement("div"); top.className = "dossier-card-top";
    const category = document.createElement("span"); category.className = "dossier-category"; category.textContent = labelFor(space);
    const number = document.createElement("span"); number.className = "dossier-number"; number.textContent = "0" + (index + 1);
    top.append(category, number);
    const content = document.createElement("div"); content.className = "dossier-card-content";
    const title = document.createElement("h3"); title.textContent = shortText(item.titre_original, 100);
    content.appendChild(title);
    const summaryText = shortText(item.resume, 150);
    if (summaryText) { const summary = document.createElement("p"); summary.textContent = summaryText; content.appendChild(summary); }
    const photoCredit = document.createElement("small");
    photoCredit.className = "dossier-photo-credit";
    if (visual?.credit) photoCredit.textContent = t("Photo : ", "الصورة: ") + visual.credit;
    const metadata = document.createElement("div"); metadata.className = "dossier-meta";
    const source = itemSource(item);
    if (source) { const sourceEl = document.createElement("span"); sourceEl.textContent = source; metadata.appendChild(sourceEl); }
    const date = itemDate(item, lang);
    if (date) { const dateEl = document.createElement("time"); dateEl.dateTime = String(item.date_publication).slice(0,10); dateEl.textContent = date; metadata.appendChild(dateEl); }
    const action = document.createElement("button"); action.type = "button"; action.className = "dossier-open"; action.dataset.openHomeItem = options.getKey?.(item) || item.id || item.titre_original; action.textContent = t("Ouvrir le dossier →", "فتح الملف ←");
    if (photoCredit.textContent) content.appendChild(photoCredit);
    content.append(metadata, action);
    card.append(top, content);
    dossierTrack.appendChild(card);
  });
  if (uniqueBySpace.length) {
    dossier.appendChild(dossierTrack);
    const controls = document.createElement("div"); controls.className = "editorial-carousel-controls";
    controls.innerHTML = '<button type="button" data-editorial-scroll="prev" aria-label="' + t("Précédent", "السابق") + '">←</button><button type="button" data-editorial-scroll="next" aria-label="' + t("Suivant", "التالي") + '">→</button>';
    dossier.querySelector(".section-head").appendChild(controls);
    controls.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => {
      dossierTrack.scrollBy({ left: (button.dataset.editorialScroll === "next" ? 1 : -1) * dossierTrack.clientWidth * (isAr ? -0.82 : 0.82), behavior: "smooth" });
    }));
    spaceSection?.insertAdjacentElement("afterend", dossier);
  }

  // The selection grid uses real item metadata: no fabricated date, institution or filler summary.
  const featuredGrid = main.querySelector(".home-featured-grid");
  if (featuredGrid) {
    const cards = Array.from(featuredGrid.querySelectorAll(".home-featured-card"));
    cards.forEach((card, index) => {
      const item = featuredItems[index];
      if (!item) return;
      const space = resolveSpace(item);
      card.dataset.space = space;
      const oldLabel = card.querySelector(".mini-label");
      oldLabel?.remove();
      const meta = document.createElement("div"); meta.className = "home-featured-meta";
      const category = document.createElement("span"); category.className = "featured-category"; category.textContent = labelFor(space);
      meta.appendChild(category);
      const date = itemDate(item, lang);
      if (date) { const time = document.createElement("time"); time.dateTime = String(item.date_publication).slice(0,10); time.textContent = date; meta.appendChild(time); }
      card.prepend(meta);
      const paragraph = card.querySelector("p");
      if (paragraph && !paragraph.textContent.trim()) paragraph.remove();
      const source = itemSource(item);
      const type = formatDocType(item.type_document);
      const pole = formatPole(item.pole);
      const tags = [type, item.doi ? "DOI " + shortText(item.doi, 25) : "", pole && pole !== labelFor(space) ? pole : ""].filter(Boolean).slice(0,2);
      const footer = document.createElement("div"); footer.className = "home-featured-foot home-featured-footer";
      const sourceEl = document.createElement("span"); sourceEl.className = "home-featured-source"; sourceEl.textContent = source;
      const action = card.querySelector(".link-btn");
      const footerMeta = document.createElement("div"); footerMeta.className = "home-featured-tags";
      tags.forEach((tag) => { const chip = document.createElement("span"); chip.textContent = tag; footerMeta.appendChild(chip); });
      if (source) footer.appendChild(sourceEl);
      if (action) footer.appendChild(action);
      if (!source && !action) footer.appendChild(footerMeta);
      card.appendChild(footer);
      if (tags.length) card.insertBefore(footerMeta, footer);
      const heading = card.querySelector("h3");
      if (heading) heading.textContent = shortText(item.titre_original, 118);
      if (paragraph) paragraph.textContent = shortText(item.resume, 190);
    });
    const filterBar = document.createElement("div");
    filterBar.className = "home-featured-filters";
    filterBar.setAttribute("role", "group");
    filterBar.setAttribute("aria-label", t("Filtrer les contenus", "تصفية المحتويات"));
    const filters = [["all",t("Tout","الكل")],["chiffres",labelFor("chiffres")],["veille",t("Veille","الرصد")],["science",labelFor("science")],["bibliotheque",labelFor("bibliotheque")],["academy",t("Concours","المباريات")]];
    filterBar.innerHTML = filters.map((item, index) => '<button type="button" class="home-featured-filter' + (index === 0 ? ' is-active' : '') + '" data-home-feature-filter="' + item[0] + '" aria-pressed="' + (index === 0 ? 'true' : 'false') + '">' + item[1] + '</button>').join("");
    featuredGrid.insertAdjacentElement("beforebegin", filterBar);
    filterBar.querySelectorAll("[data-home-feature-filter]").forEach((button) => button.addEventListener("click", () => {
      const selected = button.dataset.homeFeatureFilter || "all";
      filterBar.querySelectorAll("button").forEach((entry) => {
        const active = entry === button; entry.classList.toggle("is-active", active); entry.setAttribute("aria-pressed", String(active));
      });
      cards.forEach((card) => { card.hidden = selected !== "all" && card.dataset.space !== selected; });
      let empty = featuredGrid.querySelector(".home-featured-empty");
      if (!cards.some((card) => !card.hidden)) {
        if (!empty) { empty = document.createElement("p"); empty.className = "home-featured-empty"; empty.textContent = t("Aucune publication dans cette rubrique pour le moment.", "لا توجد منشورات في هذا القسم حالياً."); featuredGrid.appendChild(empty); }
      } else empty?.remove();
    }));
  }

  // Four practical guides with lightweight line icons, placed after the publication selection.
  const guides = document.createElement("section");
  guides.className = "section home-guides";
  guides.innerHTML = '<div class="section-head"><div><span class="eyebrow">' + t("BIEN UTILISER KITN", "استخدام KITN") + '</span><h2>' + t("Des repères pour mieux lire l’information", "إرشادات لفهم المعلومات") + '</h2></div><p>' + t("Sources, séries statistiques, index documentaire et règles de veille : les clés pour explorer avec méthode.", "المصادر والسلاسل الإحصائية والفهرس الوثائقي وقواعد الرصد.") + '</p></div><div class="home-guide-grid"></div>';
  const guideItems = [
    ["source",t("Fiabilité & sources","الموثوقية والمصادر"),t("Identifier l’origine d’une information, sa date et son niveau de vérification.","تحديد مصدر المعلومة وتاريخها ومستوى التحقق منها."),t("Voir la charte →","اقرأ الميثاق ←"),"/sources-methodologie/"],
    ["data",t("Données & indicateurs","البيانات والمؤشرات"),t("Lire une série avec son unité, sa période et son organisme producteur.","قراءة السلاسل بوحداتها وفتراتها والجهة المنتجة لها."),t("Comprendre les séries →","فهم السلاسل ←"),"/maroc-en-chiffres/"],
    ["archive",t("Études & archives","الدراسات والأرشيف"),t("Retrouver les rapports, études et documents conservés dans l’index.","العثور على التقارير والدراسات والوثائق في الفهرس."),t("Explorer l’index →","استكشف الفهرس ←"),"/bibliotheque/"],
    ["calendar",t("Concours & échéances","المباريات والآجال"),t("Consulter les avis officiels et vérifier les conditions auprès de l’organisateur.","الاطلاع على الإعلانات الرسمية والتحقق من الشروط لدى الجهة المنظمة."),t("Règles de veille →","قواعد الرصد ←"),"/concours-opportunites/"]
  ];
  const guideGrid = guides.querySelector(".home-guide-grid");
  guideItems.forEach(([icon,title,desc,link,href]) => {
    const article = document.createElement("article"); article.className = "home-guide-card";
    const iconBox = document.createElement("span"); iconBox.className = "home-guide-icon"; iconBox.innerHTML = GUIDE_ICONS[icon];
    const h = document.createElement("h3"); h.textContent = title;
    const p = document.createElement("p"); p.textContent = desc;
    const a = document.createElement("a"); a.href = href; a.textContent = link;
    article.append(iconBox,h,p,a); guideGrid.appendChild(article);
  });
  const discovery = main.querySelector(".home-discovery");
  if (discovery) discovery.insertAdjacentElement("afterend", guides);
  else main.appendChild(guides);
}
