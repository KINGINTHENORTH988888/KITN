export function enhanceHomepage(options) {
  const {
    lang = "fr", spaces = [], visuals = {}, descriptions = {}, featuredItems = [],
    resolveSpace = () => "veille", escapeHtml = (value) => String(value ?? ""),
    formatDocType = () => "", formatPole = () => ""
  } = options || {};
  const main = document.querySelector("#main-content");
  const hero = main?.querySelector(".hero");
  if (!main || !hero || main.querySelector("#home-search")) return;
  const isAr = lang === "ar";
  const t = (fr, ar) => isAr ? ar : fr;

  const search = document.createElement("section");
  search.className = "home-search section";
  search.id = "home-search";
  search.setAttribute("aria-label", t("Recherche globale", "بحث موحد"));
  search.innerHTML =
    '<div class="home-search-panel">' +
      '<div class="home-search-heading"><span class="mini-label">' + t("EXPLORER KITN", "استكشف KITN") + '</span>' +
      '<h2>' + t("Que souhaitez-vous explorer ?", "ما الذي ترغب في استكشافه؟") + '</h2>' +
      '<p>' + t("Une recherche transversale dans les données, la veille, les études, les documents et les concours.", "بحث موحد في البيانات والأخبار والدراسات والوثائق ومباريات التوظيف.") + '</p></div>' +
      '<label class="home-search-field"><span class="home-search-icon" aria-hidden="true">⌕</span>' +
      '<input type="search" id="search-input" placeholder="' + t("Rechercher une institution, un indicateur, un sujet…", "ابحث عن مؤسسة أو مؤشر أو موضوع أو مباراة…") + '" autocomplete="off" />' +
      '<span class="home-search-hint">' + t("Recherche directe", "بحث مباشر") + '</span></label>' +
      '<div class="home-search-suggestions" aria-label="' + t("Suggestions", "اقتراحات") + '">' +
        (isAr ? [["HCP","المندوبية السامية للتخطيط"],["Bank Al-Maghrib","بنك المغرب"],["CESE","المجلس الاقتصادي والاجتماعي"],["Concours","مباريات التوظيف"],["Politiques publiques","السياسات العمومية"]] : [["HCP","HCP"],["Bank Al-Maghrib","Bank Al-Maghrib"],["CESE","CESE"],["Concours","Concours"],["Politiques publiques","Politiques publiques"]]).map((item) =>
          '<button type="button" data-home-query="' + escapeHtml(item[0]) + '">' + escapeHtml(item[1]) + '</button>'
        ).join("") +
      '</div>' +
    '</div>' +
    '<div class="home-search-results" id="home-search-results">' +
      '<div class="home-search-results-heading"><span class="mini-label">' + t("RÉSULTATS", "نتائج البحث") + '</span><strong id="index-count"></strong></div>' +
      '<div id="active-pole-banner" class="pole-banner" style="display:none"></div>' +
      '<div id="results-grid" class="results-grid"></div>' +
    '</div>';
  hero.insertAdjacentElement("afterend", search);

  const searchInput = search.querySelector("#search-input");
  const results = search.querySelector("#home-search-results");
  if (searchInput) {
    searchInput.value = String(options.searchQuery || "");
    if (searchInput.value.trim()) results.classList.add("is-active");
    searchInput.addEventListener("input", () => results.classList.toggle("is-active", Boolean(searchInput.value.trim())));
  }
  search.querySelectorAll("[data-home-query]").forEach((button) => {
    button.addEventListener("click", () => {
      if (!searchInput) return;
      searchInput.value = button.getAttribute("data-home-query") || "";
      searchInput.dispatchEvent(new Event("input", { bubbles: true }));
      searchInput.focus();
    });
  });

  const spaceSection = main.querySelector(".home-spaces");
  if (spaceSection) {
    const order = ["chiffres", "veille", "science", "bibliotheque", "academy"];
    const cards = Array.from(spaceSection.querySelectorAll(".home-space-card"));
    cards.forEach((card) => {
      const id = card.getAttribute("data-space-id");
      const visual = visuals[id];
      if (!visual) return;
      const credit = document.createElement("small");
      credit.className = "home-space-credit";
      credit.textContent = t("Photo : ", "الصورة: ") + (visual.credit || "");
      card.appendChild(credit);
      card.setAttribute("aria-label", t("Explorer ", "استكشف ") + (spaces.find((item) => item.id === id)?.label || id));
      card.style.order = String(Math.max(0, order.indexOf(id)));
    });
    const grid = spaceSection.querySelector(".home-space-grid");
    if (grid) {
      const sorted = cards.sort((a,b) => order.indexOf(a.dataset.spaceId || a.getAttribute("data-space-id")) - order.indexOf(b.dataset.spaceId || b.getAttribute("data-space-id")));
      sorted.forEach((card) => grid.appendChild(card));
    }
  }

  const editorial = document.createElement("section");
  editorial.className = "section editorial-themes";
  editorial.innerHTML =
    '<div class="section-head"><div><span class="eyebrow">' + t("REGARDS ÉDITORIAUX", "زوايا القراءة") + '</span><h2>' + t("Lire le Maroc sous plusieurs angles", "قراءة المغرب من زوايا متعددة") + '</h2></div>' +
    '<p>' + t("Des regards transversaux pour relier actualité, données et recherche.", "محاور تربط الأخبار والبيانات والدراسات حول قضايا مترابطة.") + '</p></div>' +
    '<div class="editorial-theme-grid">' +
      '<button type="button" class="editorial-theme-card editorial-theme-card--economy" data-pole-shortcut="economie_finances_publiques"><span class="editorial-theme-number">01 / ÉCONOMIE</span><strong>' + t("Économie & finances publiques", "الاقتصاد والمالية العمومية") + '</strong><span>' + t("Indicateurs, budget et transformations économiques", "المؤشرات والميزانية والتحولات الاقتصادية") + '</span><i aria-hidden="true">↗</i></button>' +
      '<button type="button" class="editorial-theme-card editorial-theme-card--institutions" data-pole-shortcut="institutions_gouvernance"><span class="editorial-theme-number">02 / INSTITUTIONS</span><strong>' + t("Institutions & gouvernance", "المؤسسات والحكامة") + '</strong><span>' + t("Politiques publiques, réformes et action institutionnelle", "السياسات العمومية والإصلاحات والعمل المؤسساتي") + '</span><i aria-hidden="true">↗</i></button>' +
      '<button type="button" class="editorial-theme-card editorial-theme-card--research" data-pole-shortcut="recherche_scientifique"><span class="editorial-theme-number">03 / RECHERCHE</span><strong>' + t("Recherche & territoires", "البحث والمجالات الترابية") + '</strong><span>' + t("Études scientifiques et dynamiques territoriales", "الدراسات العلمية والتحولات المجالية") + '</span><i aria-hidden="true">↗</i></button>' +
    '</div>';
  const editorialGrid = editorial.querySelector(".editorial-theme-grid");
  if (editorialGrid) {
    const controls = document.createElement("div");
    controls.className = "editorial-carousel-controls";
    controls.innerHTML = '<button type="button" data-editorial-scroll="prev" aria-label="' + t("Faire défiler vers la gauche", "التمرير إلى اليسار") + '">←</button><button type="button" data-editorial-scroll="next" aria-label="' + t("Faire défiler vers la droite", "التمرير إلى اليمين") + '">→</button>';
    editorialGrid.insertAdjacentElement("beforebegin", controls);
    controls.querySelectorAll("[data-editorial-scroll]").forEach((button) => {
      button.addEventListener("click", () => {
        const direction = button.getAttribute("data-editorial-scroll") === "next" ? 1 : -1;
        editorialGrid.scrollBy({ left: direction * editorialGrid.clientWidth * (isAr ? -0.82 : 0.82), behavior: "smooth" });
      });
    });
  }
  if (spaceSection) spaceSection.insertAdjacentElement("afterend", editorial);
  else search.insertAdjacentElement("afterend", editorial);

  const guides = document.createElement("section");
  guides.className = "section home-guides";
  guides.innerHTML =
    '<div class="section-head"><div><span class="eyebrow">' + t("REPÈRES POUR EXPLORER", "دليل الاستخدام") + '</span><h2>' + t("Des repères pour aller plus loin", "ابدأ من الدليل المناسب") + '</h2></div>' +
    '<p>' + t("Quatre portes d’entrée pour mieux lire les sources, les données, les archives et les opportunités.", "أربع بوابات عملية لفهم المصادر والبيانات والموارد والفرص.") + '</p></div>' +
    '<div class="home-guide-grid">' +
      '<button type="button" class="home-guide-card" data-space-id="veille"><span>01</span><strong>' + t("Fiabilité & sources", "موثوقية المصادر") + '</strong><p>' + t("Comprendre la provenance, la vérification et la fraîcheur des informations.", "التحقق من المصدر وحداثة المعلومة.") + '</p><i>↗</i></button>' +
      '<button type="button" class="home-guide-card" data-space-id="chiffres"><span>02</span><strong>' + t("Données & indicateurs", "البيانات والمؤشرات") + '</strong><p>' + t("Lire les indicateurs, leurs unités et leurs périodes d’observation.", "قراءة المؤشرات ووحداتها وفتراتها المرجعية.") + '</p><i>↗</i></button>' +
      '<button type="button" class="home-guide-card" data-space-id="bibliotheque"><span>03</span><strong>' + t("Études & archives", "الدراسات والأرشيف") + '</strong><p>' + t("Retrouver rapports, études et documents de référence.", "العثور على التقارير والدراسات والوثائق المرجعية.") + '</p><i>↗</i></button>' +
      '<button type="button" class="home-guide-card" data-space-id="academy"><span>04</span><strong>' + t("Concours & échéances", "المباريات والآجال") + '</strong><p>' + t("Suivre les avis officiels, leurs conditions et leurs échéances.", "متابعة الإعلانات الرسمية وشروطها وآجالها.") + '</p><i>↗</i></button>' +
    '</div>';
  editorial.insertAdjacentElement("afterend", guides);

  const featuredGrid = main.querySelector(".home-featured-grid");
  if (featuredGrid) {
    const filterBar = document.createElement("div");
    filterBar.className = "home-featured-filters";
    filterBar.setAttribute("role", "group");
    filterBar.setAttribute("aria-label", t("Filtrer les contenus", "تصفية المحتويات"));
    const filters = [["all",t("Tout","الكل")],["chiffres",t("Chiffres","الأرقام")],["veille",t("Veille","الرصد")],["science",t("Recherche","البحث")],["bibliotheque",t("Bibliothèque","المكتبة")],["academy",t("Concours","المباريات")]];
    filterBar.innerHTML = filters.map((item,index) => '<button type="button" class="home-featured-filter' + (index===0?' is-active':'') + '" data-home-feature-filter="' + item[0] + '" aria-pressed="' + (index===0?'true':'false') + '">' + item[1] + '</button>').join("");
    featuredGrid.insertAdjacentElement("beforebegin", filterBar);
    const featuredCards = Array.from(featuredGrid.querySelectorAll(".home-featured-card"));
    featuredCards.forEach((card,index) => {
      const item = featuredItems[index] || {};
      const space = resolveSpace(item);
      card.dataset.space = space;
      const meta = card.querySelector(".mini-label");
      if (meta) {
        const row = document.createElement("div");
        row.className = "home-featured-meta";
        meta.replaceWith(row);
        row.appendChild(meta);
        if (item.date_publication) {
          const time = document.createElement("time");
          time.dateTime = String(item.date_publication);
          time.textContent = String(item.date_publication);
          row.appendChild(time);
        }
      }
      if (item.source_nom || item.source_name) {
        const source = document.createElement("p");
        source.className = "home-featured-source";
        source.textContent = item.source_nom || item.source_name;
        card.querySelector("h3")?.insertAdjacentElement("afterend", source);
      }
    });
    filterBar.querySelectorAll("[data-home-feature-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        const selected = button.getAttribute("data-home-feature-filter") || "all";
        filterBar.querySelectorAll("button").forEach((entry) => {
          const active = entry === button;
          entry.classList.toggle("is-active", active);
          entry.setAttribute("aria-pressed", String(active));
        });
        featuredCards.forEach((card) => {
          card.hidden = selected !== "all" && card.dataset.space !== selected;
        });
        let empty = featuredGrid.querySelector(".home-featured-empty");
        if (!featuredCards.some((card) => !card.hidden)) {
          if (!empty) {
            empty = document.createElement("p");
            empty.className = "home-featured-empty";
            empty.textContent = t("Aucun contenu disponible dans cette rubrique pour le moment.", "لا توجد مواد متاحة في هذا القسم حالياً.");
            featuredGrid.appendChild(empty);
          }
        } else if (empty) empty.remove();
      });
    });
  }

  const headerActions = document.querySelector(".topbar-actions");
  if (headerActions && !headerActions.querySelector("[data-home-search-jump]")) {
    const jump = document.createElement("button");
    jump.type = "button";
    jump.className = "lang home-search-jump";
    jump.setAttribute("data-home-search-jump", "true");
    jump.textContent = t("Recherche", "بحث");
    jump.addEventListener("click", () => document.querySelector("#home-search")?.scrollIntoView({ behavior: "smooth", block: "center" }));
    headerActions.insertBefore(jump, headerActions.firstChild);
  }
}
