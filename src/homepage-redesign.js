import "./homepage-minimal.css";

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
    return new Intl.DateTimeFormat(locale, { month: "short", year: "numeric" }).format(new Date(Number(month[1]), Number(month[2]) - 1, 1, 12));
  }
  return /^\d{4}$/.test(value) ? value : "";
};
const completeExcerpt = (value, limit = 220) => {
  const text = String(value || "").replace(/\s+/g, " ").trim();
  if (!text) return "";
  const sentences = "Segmenter" in Intl
    ? Array.from(new Intl.Segmenter("fr", { granularity: "sentence" }).segment(text), part => part.segment.trim())
    : text.split(/(?<!\\bM\\.)(?<!\\bMme\\.)(?<!\\bDr\\.)(?<=[.!?])\\s+(?=[A-ZÀ-ÖØ-Þ])/u).map(sentence => sentence.trim()).filter(sentence => /[.!?]["'»)]*$/.test(sentence));
  return sentences.find(sentence => sentence.length > 0 && sentence.length <= limit) || "";
};
const ARCH_TITLES = {
  chiffres: "Les chiffres du Maroc",
  veille: "L’actualité à comprendre",
  science: "Études & perspectives",
  bibliotheque: "Les ressources de référence",
  academy: "Concours & opportunités"
};
const FEATURED_EXCERPTS = {
  kitn_3449f4a62e2ef372: "Le président du CESE a rendu visite au président de la Chambre des représentants le 26 novembre 2026."
};
const itemSource = (item) => String(item?.source_nom || item?.revue_ou_institution || "").trim();
const itemDate = (item, lang) => dateLabel(item?.date_publication, lang);

export function enhanceHomepage(options) {
  const { lang = "fr", spaces = [], visuals = {}, featuredItems = [], resolveSpace = () => "veille", getKey = (item) => item.id || item.titre_original } = options || {};
  const main = document.querySelector("#main-content");
  const hero = main?.querySelector(".hero");
  if (!main || !hero || main.querySelector(".editorial-themes")) return;
  const isAr = lang === "ar";
  const t = (fr, ar) => isAr ? ar : fr;
  const labelFor = (space) => SPACE_LABELS[lang]?.[space] || spaces.find((entry) => entry.id === space)?.label || "";

  main.querySelector("#portal-hub")?.remove();
  main.querySelector("#themes")?.remove();

  const searchForm = main.querySelector("#home-search-form");
  const headerActions = document.querySelector(".topbar-actions");
  if (headerActions && !headerActions.querySelector("[data-home-search-jump]")) {
    const jump = document.createElement("button");
    jump.type = "button"; jump.className = "lang home-search-jump"; jump.dataset.homeSearchJump = "true";
    jump.setAttribute("aria-label", t("Aller à la recherche", "الانتقال إلى البحث"));
    jump.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.8" cy="10.8" r="6.8"></circle><path d="m16 16 5 5"></path></svg>';
    jump.addEventListener("click", () => searchForm?.scrollIntoView({ behavior: "smooth", block: "center" }));
    const languageButton = headerActions.querySelector("#lang-toggle");
    headerActions.insertBefore(jump, languageButton || null);
  }
  if (searchForm) {
    searchForm.setAttribute("aria-label", t("Recherche dans KITN", "البحث في KITN"));
    const label = searchForm.querySelector("label");
    if (label) label.textContent = t("Rechercher dans KITN", "ابحث في KITN");
    const input = searchForm.querySelector("#search-input");
    if (input) input.setAttribute("placeholder", t("Rechercher par titre, mot-clé ou institution…", "ابحث حسب العنوان أو الكلمة المفتاحية أو المؤسسة…"));
    const submit = searchForm.querySelector("button[type=submit]");
    if (submit) submit.textContent = t("Rechercher ↗", "بحث ↗");
  }

  // Three editorial chapters update the actual hero copy, image, and destination.
  const heroContent = hero.querySelector(":scope > div:not(.hero-art):not(.hero-orb)");
  const heroHeading = heroContent?.querySelector("h1");
  const heroEyebrow = heroContent?.querySelector(".eyebrow");
  const heroIntro = heroContent?.querySelector(".hero-intro");
  const heroPrimary = heroContent?.querySelector(".hero-actions [data-space-id]");
  const heroSecondary = heroContent?.querySelector(".hero-actions .text-link");
  const heroImage = hero.querySelector(".hero-photo img");
  const heroCaption = hero.querySelector(".hero-photo figcaption span");
  const heroCreditLink = hero.querySelector(".hero-photo figcaption a");
  const chaptersData = [
    { id: "vision", num: "01", label: t("Vision & savoir", "الرؤية والمعرفة"), eyebrow: t("VEILLE · DONNÉES · RECHERCHE", "الرصد · البيانات · البحث"), title: t("Comprendre le Maroc.\nAnticiper.", "فهم المغرب.\nواستشراف المستقبل."), intro: t("Les repères essentiels pour lire les évolutions du pays et éclairer les décisions.", "مفاتيح أساسية لفهم تحولات البلاد واستشراف القرارات."), space: "veille", visual: visuals.veille, caption: t("Veille institutionnelle · Maroc", "الرصد المؤسساتي · المغرب") },
    { id: "chiffres", num: "02", label: t("Maroc en chiffres", "المغرب بالأرقام"), eyebrow: t("INDICATEURS · TERRITOIRES · TEMPS", "المؤشرات · المجالات · الزمن"), title: t("Lire les chiffres.\nComprendre les écarts.", "قراءة الأرقام.\nوفهم الفوارق."), intro: t("Des séries officielles pour suivre les tendances nationales et comparer les territoires.", "سلاسل رسمية لتتبع الاتجاهات الوطنية ومقارنة المجالات."), space: "chiffres", visual: visuals.chiffres, caption: t("Données publiques · Maroc", "البيانات العمومية · المغرب") },
    { id: "recherche", num: "03", label: t("Études & veille", "الدراسات والرصد"), eyebrow: t("ÉTUDES · SOURCES · PERSPECTIVES", "الدراسات · المصادر · الآفاق"), title: t("Explorer les idées.\nRelier les savoirs.", "استكشاف الأفكار.\nوربط المعارف."), intro: t("Études scientifiques, rapports et ressources documentaires réunis avec leurs sources.", "دراسات علمية وتقارير وموارد وثائقية موثقة بمصادرها."), space: "science", visual: visuals.science, caption: t("Recherche & documentation · Maroc", "البحث والتوثيق · المغرب") }
  ];
  let activeChapter = 0;
  if (heroContent && !hero.querySelector(".hero-chapters")) {
    const nav = document.createElement("nav");
    nav.className = "hero-chapters";
    nav.setAttribute("aria-label", t("Chapitres KITN", "أقسام KITN"));
    const bottom = document.createElement("div");
    bottom.className = "hero-chapters-row";
    nav.innerHTML = chaptersData.map((chapter, index) =>
      '<button type="button" data-hero-chapter="' + index + '" class="' + (index === 0 ? "is-current" : "") + '" aria-pressed="' + (index === 0) + '"><span>' + chapter.num + '</span>' + chapter.label + '</button>'
    ).join("");
    bottom.appendChild(nav);
    const heroNote = hero.querySelector(".hero-note");
    hero.appendChild(bottom);
    const activate = (index) => {
      const chapter = chaptersData[index];
      if (!chapter) return;
      activeChapter = index;
      hero.classList.add("is-transitioning");
      nav.querySelectorAll("button").forEach((button, i) => {
        button.classList.toggle("is-current", i === index);
        button.setAttribute("aria-pressed", String(i === index));
      });
      if (heroEyebrow) heroEyebrow.lastChild.textContent = chapter.eyebrow;
      if (heroHeading) heroHeading.textContent = chapter.title;
      if (heroIntro) heroIntro.textContent = chapter.intro;
      if (heroPrimary) {
        heroPrimary.dataset.spaceId = chapter.space;
        heroPrimary.textContent = t("Explorer cet espace ↗", "اكتشف هذا الفضاء ←");
      }
      if (heroSecondary) heroSecondary.textContent = t("Bien utiliser KITN →", "كيفية استخدام KITN ←");
      if (chapter.visual?.src && heroImage) {
        heroImage.src = chapter.visual.src;
        heroImage.alt = isAr ? (chapter.visual.altAr || chapter.label) : (chapter.visual.altFr || chapter.label);
        if (heroCaption) heroCaption.textContent = chapter.caption;
        if (heroCreditLink) { heroCreditLink.href = chapter.visual.url || "#"; heroCreditLink.textContent = chapter.visual.credit || ""; heroCreditLink.hidden = !chapter.visual.url; }
      }
      window.setTimeout(() => hero.classList.remove("is-transitioning"), 260);
    };
    nav.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => activate(Number(button.dataset.heroChapter))));
    if (heroSecondary) {
      heroSecondary.removeAttribute("data-space-id");
      heroSecondary.addEventListener("click", () => document.querySelector(".home-guides")?.scrollIntoView({ behavior: "smooth", block: "center" }));
    }
    activate(0);
  }

  // The five space tiles are replaced by one editorial arch carousel: no duplicate grid.
  main.querySelector(".home-spaces")?.remove();
  const uniqueBySpace = [];
  const seen = new Set();
  for (const item of featuredItems) {
    const space = resolveSpace(item);
    if (!SPACE_ORDER.includes(space) || seen.has(space) || !String(item?.titre_original || "").trim()) continue;
    seen.add(space);
    uniqueBySpace.push({ item, space });
    if (uniqueBySpace.length === 5) break;
  }
  const dossier = document.createElement("section");
  dossier.className = "section editorial-themes";
  dossier.setAttribute("aria-label", t("Explorer les dossiers KITN", "استكشاف ملفات KITN"));
  const heading = document.createElement("div");
  heading.className = "section-head";
  heading.innerHTML = '<div><span class="eyebrow">' + t("EXPLORER KITN", "استكشف KITN") + '</span><h2>' + t("Entrer dans les sujets", "اكتشف المواضيع") + '</h2></div><p>' + t("Cinq portes d’entrée, un seul fil de lecture.", "خمسة مداخل ضمن تجربة قراءة واحدة.") + '</p>';
  const controls = document.createElement("div");
  controls.className = "editorial-carousel-controls";
  controls.innerHTML = '<button type="button" data-editorial-scroll="prev" aria-label="' + t("Précédent", "السابق") + '" disabled>' + (isAr ? "→" : "←") + '</button><span class="editorial-carousel-count" aria-live="polite" hidden></span><button type="button" data-editorial-scroll="next" aria-label="' + t("Suivant", "التالي") + '" disabled>' + (isAr ? "←" : "→") + '</button>';
  heading.appendChild(controls);
  const track = document.createElement("div");
  track.className = "editorial-theme-grid";
  track.setAttribute("aria-live", "polite");
  uniqueBySpace.forEach(({ item, space }, index) => {
    const card = document.createElement("article");
    card.className = "editorial-theme-card editorial-theme-card--" + space;
    card.dataset.carouselIndex = String(index);
    const visual = visuals[space] || visuals.veille;
    if (visual?.src) card.style.setProperty("--dossier-image", 'url("' + visual.src.replace(/["\\]/g, "") + '")');
    const top = document.createElement("div"); top.className = "dossier-card-top";
    const category = document.createElement("span"); category.className = "dossier-category"; category.textContent = labelFor(space);
    const number = document.createElement("span"); number.className = "dossier-number"; number.textContent = String(index + 1).padStart(2, "0");
    top.append(category, number);
    const body = document.createElement("div"); body.className = "dossier-card-content";
    const title = document.createElement("h3"); title.textContent = ARCH_TITLES[space] || labelFor(space);
    body.appendChild(title);
    const action = document.createElement("button"); action.type = "button"; action.className = "dossier-open"; action.dataset.openHomeItem = getKey(item); action.textContent = t("Explorer →", "اكتشف ←");
    body.appendChild(action);
    card.append(top, body);
    track.appendChild(card);
  });
  dossier.append(heading, track);
  const searchStrip = main.querySelector(".home-search-strip");
  (searchStrip || hero).insertAdjacentElement("afterend", dossier);

  let activeCardIndex = 0;
  const carouselCards = Array.from(track.querySelectorAll(".editorial-theme-card"));
  const updateCarousel = () => {
    const trackRect = track.getBoundingClientRect();
    const rtl = getComputedStyle(track).direction === "rtl";
    const canScroll = track.scrollWidth > track.clientWidth + 4 && carouselCards.length > 1;
    controls.hidden = !canScroll;
    if (!canScroll) {
      const count = controls.querySelector(".editorial-carousel-count");
      if (count) { count.hidden = true; count.textContent = ""; }
      return;
    }
    activeCardIndex = carouselCards.reduce((bestIndex, card, index) => {
      const rect = card.getBoundingClientRect();
      const distance = rtl ? Math.abs(trackRect.right - rect.right) : Math.abs(rect.left - trackRect.left);
      const bestRect = carouselCards[bestIndex].getBoundingClientRect();
      const bestDistance = rtl ? Math.abs(trackRect.right - bestRect.right) : Math.abs(bestRect.left - trackRect.left);
      return distance < bestDistance ? index : bestIndex;
    }, 0);
    const count = controls.querySelector(".editorial-carousel-count");
    if (count) {
      count.hidden = false;
      count.textContent = String(activeCardIndex + 1).padStart(2, "0") + " / " + String(carouselCards.length).padStart(2, "0");
    }
    const prev = controls.querySelector('[data-editorial-scroll="prev"]');
    const next = controls.querySelector('[data-editorial-scroll="next"]');
    if (prev) prev.disabled = activeCardIndex <= 0;
    if (next) next.disabled = activeCardIndex >= carouselCards.length - 1;
  };
  controls.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => {
    const direction = button.dataset.editorialScroll === "next" ? 1 : -1;
    const targetIndex = Math.max(0, Math.min(carouselCards.length - 1, activeCardIndex + direction));
    const target = carouselCards[targetIndex];
    if (target) target.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "start" });
  }));
  track.addEventListener("scroll", updateCarousel, { passive: true });
  window.addEventListener("resize", updateCarousel);
  requestAnimationFrame(() => requestAnimationFrame(updateCarousel));

  // Keep exactly three real publications; no decorative tags or empty metadata.
  const featuredGrid = main.querySelector(".home-featured-grid");
  const discovery = main.querySelector(".home-discovery");
  if (featuredGrid && discovery) {
    const cards = Array.from(featuredGrid.querySelectorAll(".home-featured-card"));
    cards.forEach((card, index) => {
      if (index >= 3) { card.remove(); return; }
      const item = featuredItems[index];
      if (!item) return;
      const space = resolveSpace(item);
      card.dataset.space = space;
      card.querySelector(".mini-label")?.remove();
      const meta = document.createElement("div"); meta.className = "home-featured-meta";
      const category = document.createElement("span"); category.textContent = labelFor(space);
      meta.appendChild(category);
      const date = itemDate(item, lang);
      if (date) { const time = document.createElement("time"); time.dateTime = String(item.date_publication).slice(0, 10); time.textContent = date; meta.appendChild(time); }
      card.prepend(meta);
      const heading = card.querySelector("h3");
      if (heading) heading.textContent = item.titre_original || "";
      const paragraph = card.querySelector("p");
      if (paragraph) {
        const summary = FEATURED_EXCERPTS[item.id] || completeExcerpt(item.resume, 220);
        if (summary) paragraph.textContent = summary; else paragraph.remove();
      }
      const oldAction = card.querySelector(".link-btn");
      const source = itemSource(item);
      const footer = document.createElement("div"); footer.className = "home-featured-foot";
      if (source) { const sourceEl = document.createElement("span"); sourceEl.className = "home-featured-source"; sourceEl.textContent = source; footer.appendChild(sourceEl); }
      if (oldAction) { oldAction.textContent = t("Lire", "اقرأ") + " →"; footer.appendChild(oldAction); }
      card.appendChild(footer);
    });
    const head = discovery.querySelector(".section-head");
    if (head && !head.querySelector(".home-featured-all")) {
      const all = document.createElement("button");
      all.type = "button";
      all.className = "home-featured-all";
      all.textContent = t("Voir toutes les publications →", "عرض جميع المنشورات ←");
      all.addEventListener("click", () => {
        const input = document.querySelector("#search-input");
        const results = document.querySelector("#home-search-results");
        if (input) { input.value = ""; input.dispatchEvent(new Event("input", { bubbles: true })); }
        if (results) { results.hidden = false; results.scrollIntoView({ behavior: "smooth", block: "start" }); }
      });
      head.appendChild(all);
    }
    const filters = discovery.querySelector(".home-featured-filters");
    filters?.remove();
  }

  // Remove legacy or empty footer controls from older markup; keep only the identity and intro.
  const footerBrand = document.querySelector(".footer-brand");
  if (footerBrand) {
    footerBrand.querySelectorAll(".footer-independent, button, a:not(.brand), :scope > span:not(.brand-mark)").forEach((node) => node.remove());
    footerBrand.querySelectorAll(":scope > :empty:not(.brand)").forEach((node) => node.remove());
  }

  // Compact method strip: icon, title and one useful destination only.
  const guides = document.createElement("section");
  guides.className = "section home-guides";
  guides.innerHTML = '<div class="section-head"><div><span class="eyebrow">' + t("MÉTHODE", "المنهجية") + '</span><h2>' + t("Bien utiliser KITN.", "استخدام KITN.") + '</h2></div><p>' + t("Quatre repères pour lire les sources avec discernement.", "أربع إرشادات لقراءة المصادر بوعي.") + '</p></div><div class="home-guide-grid"></div>';
  const guideItems = [
    ["source", t("Fiabilité & sources", "الموثوقية والمصادر"), t("La charte →", "الميثاق ←"), "/sources-methodologie/"],
    ["data", t("Données & indicateurs", "البيانات والمؤشرات"), t("Lire les séries →", "قراءة السلاسل ←"), "/maroc-en-chiffres/"],
    ["archive", t("Études & archives", "الدراسات والأرشيف"), t("Explorer l’index →", "استكشاف الفهرس ←"), "/bibliotheque/"],
    ["calendar", t("Concours & échéances", "المباريات والآجال"), t("Règles de veille →", "قواعد الرصد ←"), "/concours-opportunites/"]
  ];
  const guideGrid = guides.querySelector(".home-guide-grid");
  guideItems.forEach(([icon, title, link, href]) => {
    const item = document.createElement("a"); item.className = "home-guide-item"; item.href = href;
    const iconBox = document.createElement("span"); iconBox.className = "home-guide-icon"; iconBox.innerHTML = GUIDE_ICONS[icon];
    const label = document.createElement("strong"); label.textContent = title;
    const action = document.createElement("span"); action.textContent = link;
    item.append(iconBox, label, action); guideGrid.appendChild(item);
  });
  const discoveryEnd = discovery || dossier;
  discoveryEnd.insertAdjacentElement("afterend", guides);

  // Reveal the finished editorial layout as it enters view; respect reduced-motion preferences.
  const revealTargets = main.querySelectorAll(".editorial-themes, .home-discovery, .home-guides, .editorial-theme-card, .home-featured-card, .home-guide-item");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    revealTargets.forEach((node) => node.classList.add("kitn-reveal-pending"));
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("kitn-revealed");
        entry.target.classList.remove("kitn-reveal-pending");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -36px 0px" });
    revealTargets.forEach((node) => revealObserver.observe(node));
  }
}
