export function enhanceHomepage(options) {
  const {
    lang = "fr", spaces = [], visuals = {}, featuredItems = [],
    resolveSpace = () => "veille"
  } = options || {};
  const main = document.querySelector("#main-content");
  const hero = main?.querySelector(".hero");
  if (!main || !hero || main.querySelector(".editorial-themes")) return;
  const isAr = lang === "ar";
  const t = (fr, ar) => isAr ? ar : fr;

  // Keep the search form and suggestions already wired to KITN's global search engine.
  // Only add a compact header shortcut; never create a second search input or result grid.
  const headerActions = document.querySelector(".topbar-actions");
  if (headerActions && !headerActions.querySelector("[data-home-search-jump]")) {
    const jump = document.createElement("button");
    jump.type = "button";
    jump.className = "lang home-search-jump";
    jump.setAttribute("data-home-search-jump", "true");
    jump.textContent = t("Recherche", "بحث");
    jump.addEventListener("click", () => document.querySelector("#home-search-form")?.scrollIntoView({ behavior: "smooth", block: "center" }));
    headerActions.insertBefore(jump, headerActions.firstChild);
  }

  const spaceSection = main.querySelector(".home-spaces");
  if (spaceSection) {
    const order = ["chiffres", "veille", "science", "bibliotheque", "academy"];
    const grid = spaceSection.querySelector(".home-space-grid");
    const cards = Array.from(spaceSection.querySelectorAll(".home-space-card"));
    cards.forEach((card) => {
      const id = card.getAttribute("data-space-id");
      const visual = visuals[id];
      const imageCredit = card.querySelector(".home-space-image-credit");
      const creditText = visual?.credit || imageCredit?.textContent || "";
      imageCredit?.remove();
      if (creditText && !card.querySelector(".home-space-credit")) {
        const credit = document.createElement("small");
        credit.className = "home-space-credit";
        credit.textContent = t("Photo : ", "الصورة: ") + creditText;
        card.appendChild(credit);
      }
      card.style.order = String(Math.max(0, order.indexOf(id)));
      card.setAttribute("aria-label", t("Explorer ", "استكشف ") + (spaces.find((item) => item.id === id)?.label || id));
    });
    if (grid) {
      cards.sort((a,b) => order.indexOf(a.getAttribute("data-space-id")) - order.indexOf(b.getAttribute("data-space-id")));
      cards.forEach((card) => grid.appendChild(card));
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
  else hero.insertAdjacentElement("afterend", editorial);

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
    featuredCards.forEach((card,index) => { card.dataset.space = resolveSpace(featuredItems[index] || {}); });
    filterBar.querySelectorAll("[data-home-feature-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        const selected = button.getAttribute("data-home-feature-filter") || "all";
        filterBar.querySelectorAll("button").forEach((entry) => {
          const active = entry === button;
          entry.classList.toggle("is-active", active);
          entry.setAttribute("aria-pressed", String(active));
        });
        featuredCards.forEach((card) => { card.hidden = selected !== "all" && card.dataset.space !== selected; });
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
}
