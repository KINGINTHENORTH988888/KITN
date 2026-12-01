import { test, expect } from "@playwright/test";

const spaces = [
  { path: "/", heading: /Le Maroc en perspective|KITN|المغرب/i },
  { path: "/veille", heading: /veille|actualité|الأخبار/i },
  { path: "/etudes-recherche", heading: /recherche|études|الدراسات/i },
  { path: "/maroc-en-chiffres", heading: /chiffres|indicateurs|الأرقام/i },
  { path: "/concours-opportunites", heading: /concours|opportunités|مباريات/i },
  { path: "/bibliotheque", heading: /bibliothèque|documents|المكتبة/i }
];

test("les métadonnées sociales et le favicon sont servis par la build Vite", async ({ page, request }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste volontairement inchangée ; vérifier les métadonnées sur la build de la branche.");
  await page.goto("/");
  await expect(page.locator('meta[property="og:site_name"]')).toHaveAttribute("content", "KITN");
  await expect(page.locator('meta[name="twitter:card"]')).toHaveAttribute("content", "summary");
  await expect(page.locator('link[rel="icon"]')).toHaveAttribute("href", "/favicon.svg");
  const favicon = await request.get("/favicon.svg");
  expect(favicon.status()).toBe(200);
  expect(await favicon.text()).toContain("#174b3a");
});

test("le lien d'évitement Vite fonctionne au clavier", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste volontairement inchangée ; vérifier le lien d'évitement sur la build de la branche.");
  await page.goto("/");
  const skip = page.locator(".skip-link");
  await page.keyboard.press("Tab");
  await expect(skip).toBeFocused();
  await expect(skip).toHaveAttribute("href", "#main-content");
  await page.keyboard.press("Enter");
  await expect(page.locator("#main-content")).toBeFocused();
});

test("les six espaces publics chargent une interface utile", async ({ page }) => {
  const pageErrors = [];
  page.on("pageerror", error => pageErrors.push(error.message));

  for (const space of spaces) {
    const response = await page.goto(space.path);
    expect(response, space.path + " doit répondre").not.toBeNull();
    expect(response.status(), space.path + " doit répondre en HTTP 200").toBe(200);
    await expect(page.locator("#app")).not.toBeEmpty();
    await expect(page.locator("body")).toContainText(space.heading);
  }

  expect(pageErrors, "aucune exception JavaScript non gérée").toEqual([]);
});

test("la version française ne mélange pas les libellés de navigation arabes", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("#main-nav")).toContainText("Maroc en chiffres");
  await expect(page.locator("#main-nav")).toContainText("Bibliothèque");
  await expect(page.locator("#main-nav")).toContainText("Concours");
});

test("le site reste utilisable sur les écrans mobiles étroits et standards", async ({ page }) => {
  for (const width of [360, 390]) {
    await page.setViewportSize({ width, height: 844 });
    await page.goto("/");
    await expect(page.locator("#app")).toBeVisible();
    const heroHeading = page.locator("h1").first();
    await expect(heroHeading).toBeVisible();
    await expect(heroHeading).not.toBeEmpty();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow, "pas de débordement horizontal à " + width + "px").toBe(false);
  }
});

test("la navigation desktop tient sur une seule ligne sans recouvrement", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Contrôle de mise en page réservé au build de la branche.");
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");
  const links = page.locator("#main-nav > a.nav-link, #main-nav .nav-group-header > a.nav-link");
  await expect(links).toHaveCount(6);
  const rows = await links.evaluateAll(elements => elements.map(element => Math.round(element.getBoundingClientRect().top)));
  expect(Math.max(...rows) - Math.min(...rows), "tous les liens principaux doivent rester sur la même ligne").toBeLessThanOrEqual(2);
});

test("les liens de navigation principaux ouvrent réellement les rubriques", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Le smoke test production vérifie uniquement la version publiée ; la navigation de la branche est testée sur le build local.");
  await page.goto("/");
  for (const [label, path] of [
    ["Veille", "/veille"],
    ["Études & recherche", "/etudes-recherche"],
    ["Maroc en chiffres", "/maroc-en-chiffres"],
    ["Concours", "/concours-opportunites"],
    ["Bibliothèque", "/bibliotheque"]
  ]) {
    const link = page.locator(`#main-nav a[href="${path}"]`).first();
    await expect(link, "lien de navigation visible : " + label).toBeVisible();
    await link.click();
    await expect(page).toHaveURL(new RegExp(path.replaceAll("/", "\\/") + "$"));
    await expect(page.locator("#app")).not.toBeEmpty();
  }
  await page.goto("/");
  await expect(page.locator(".home-search-strip")).toBeVisible();
  await expect(page.locator("#home-search-form")).toBeVisible();
  await expect(page.locator(".hero #home-search-form")).toHaveCount(0);
  await expect(page.locator(".home-search-suggestion")).toHaveCount(5);
  await expect(page.locator("#search-input")).toHaveAttribute("placeholder", "Rechercher par titre, mot-clé ou institution…");
  const hcp = page.locator('.home-search-suggestion[data-search-suggestion="HCP"]');
  await hcp.click();
  await expect(hcp).toHaveAttribute("aria-pressed", "true");
  await expect(hcp).toHaveClass(/is-active/);
  await expect(page.locator("#search-input")).toHaveValue("HCP");
  await expect(page.locator("#home-search-results")).toBeVisible();
  await page.locator("#search-input").fill("budget");
  await expect(hcp).toHaveAttribute("aria-pressed", "false");
});


test("l’accueil minimaliste conserve les publications réelles et réduit les cartes", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Contrôle éditorial réservé à la build de la branche ; la production reste inchangée jusqu’à validation de la PR.");
  await page.goto("/");
  await expect(page.locator(".home-space-card")).toHaveCount(0);
  await expect(page.locator(".hero-chapters button")).toHaveCount(3);
  expect(await page.locator(".editorial-theme-card").count()).toBeGreaterThan(0);
  expect(await page.locator(".editorial-theme-card").count()).toBeLessThanOrEqual(5);
  await expect(page.locator(".home-featured-card")).toHaveCount(3);
  await expect(page.locator(".home-featured-meta").first()).toBeVisible();
  await expect(page.locator(".home-featured-foot").first()).toBeVisible();
  await expect(page.locator(".home-featured-tags")).toHaveCount(0);
  const dates = await page.locator(".home-featured-card time").allTextContents();
  expect(dates.every(date => date.trim() && !/Date non précisée|Date à vérifier/.test(date))).toBe(true);
  const summaries = await page.locator(".home-featured-card > p").allTextContents();
  expect(summaries.every(summary => summary.trim().length > 0)).toBe(true);
  expect(summaries.every(summary => !/\\.{2,}$/.test(summary.trim()))).toBe(true);
  await expect(page.locator(".home-featured-card").first().locator("p").first()).toHaveText("Le président du CESE a rendu visite au président de la Chambre des représentants le 26 novembre 2026.");
  await expect(page.locator(".home-featured-all")).toBeVisible();
  await expect(page.locator(".dossier-card-content p, .dossier-meta, .dossier-photo-credit")).toHaveCount(0);
  const archTitles = await page.locator(".dossier-card-content h3").allTextContents();
  const approvedArchTitles = ["L’actualité à comprendre", "Les chiffres du Maroc", "Études & perspectives", "Les ressources de référence", "Concours & opportunités"];
  expect(archTitles.every(title => approvedArchTitles.includes(title))).toBe(true);
  expect(new Set(archTitles).size).toBe(archTitles.length);
  expect(archTitles.every(title => title.trim().length > 0 && !/…|\\.{3}$/.test(title))).toBe(true);
  const archTrack = page.locator(".editorial-theme-grid");
  const archFrame = await archTrack.evaluate(el => {
    const frame = el.getBoundingClientRect();
    const visible = [...el.querySelectorAll(".editorial-theme-card")].filter(card => {
      const rect = card.getBoundingClientRect();
      return rect.right > frame.left + 2 && rect.left < frame.right - 2;
    });
    return { frameLeft: frame.left, frameRight: frame.right, visible: visible.map(card => {
      const rect = card.getBoundingClientRect();
      return { left: rect.left, right: rect.right };
    }) };
  });
  expect(archFrame.visible.length).toBeGreaterThan(0);
  if (await page.evaluate(() => window.innerWidth > 900)) expect(archFrame.visible.length).toBe(3);
  expect(archFrame.visible.every(card => card.left >= archFrame.frameLeft - 1 && card.right <= archFrame.frameRight + 1)).toBe(true);
  const archTitleStyle = await page.locator(".dossier-card-content h3").first().evaluate(el => {
    const style = getComputedStyle(el);
    return { wordBreak: style.wordBreak, overflowWrap: style.overflowWrap, hyphens: style.hyphens };
  });
  expect(archTitleStyle).toEqual({ wordBreak: "normal", overflowWrap: "normal", hyphens: "none" });
  const categoryStyle = await page.locator(".dossier-category").first().evaluate(el => {
    const style = getComputedStyle(el);
    return { wordBreak: style.wordBreak, overflowWrap: style.overflowWrap, hyphens: style.hyphens, textOverflow: style.textOverflow };
  });
  expect(categoryStyle).toEqual({ wordBreak: "normal", overflowWrap: "normal", hyphens: "none", textOverflow: "clip" });
  const featuredCards = page.locator(".home-featured-card");
  for (let i = 0; i < await featuredCards.count(); i++) {
    const card = featuredCards.nth(i);
    const footer = card.locator(".home-featured-foot");
    await expect(footer.locator(".home-featured-source")).toBeVisible();
    await expect(footer.locator(".link-btn")).toBeVisible();
    const positions = await footer.evaluate(el => {
      const source = el.querySelector(".home-featured-source").getBoundingClientRect();
      const action = el.querySelector(".link-btn").getBoundingClientRect();
      return { sourceLeft: source.left, actionRight: action.right, footerLeft: el.getBoundingClientRect().left, footerRight: el.getBoundingClientRect().right };
    });
    expect(positions.sourceLeft).toBeGreaterThanOrEqual(positions.footerLeft - 1);
    expect(positions.actionRight).toBeLessThanOrEqual(positions.footerRight + 1);
  }
  const featuredStyles = await featuredCards.evaluateAll(cards => cards.map(card => {
    const style = getComputedStyle(card);
    return { borderColor: style.borderTopColor, borderWidth: style.borderTopWidth, background: style.backgroundColor };
  }));
  expect(new Set(featuredStyles.map(style => JSON.stringify(style))).size).toBe(1);
  const firstCard = featuredCards.first();
  await page.mouse.move(0, 0);
  const neutralCardStyles = await featuredCards.evaluateAll(cards => cards.map(card => {
    const style = getComputedStyle(card);
    return { borderColor: style.borderTopColor, borderWidth: style.borderTopWidth, background: style.backgroundColor, boxShadow: style.boxShadow, transform: style.transform };
  }));
  expect(new Set(neutralCardStyles.map(style => JSON.stringify(style))).size).toBe(1);
  const finalSummaries = await page.locator(".home-featured-card > p").allTextContents();
  expect(finalSummaries.every(summary => !/à M\.$/.test(summary.trim()))).toBe(true);
  const footerMark = page.locator(".footer-brand .brand-mark");
  await expect(footerMark).toHaveText("K");
  await expect(page.locator(".footer-brand-name")).toHaveText("KITN");
  await expect(page.locator(".footer-brand-name")).toBeVisible();
  await expect(footerMark).toHaveCSS("background-color", "rgb(20, 54, 43)");
  await expect(page.locator(".footer-brand .footer-independent, .footer-brand > button, .footer-brand > a:not(.brand), .footer-brand > span:not(.brand-mark)")).toHaveCount(0);
  const footerMarkSize = await footerMark.evaluate(el => ({ width: Math.round(el.getBoundingClientRect().width), height: Math.round(el.getBoundingClientRect().height) }));
  expect(footerMarkSize).toEqual({ width: 37, height: 37 });
  await expect(page.locator(".footer-independent")).toHaveCount(0);
  const headerMark = page.locator(".topbar .brand-mark");
  const headerMarkSize = await headerMark.evaluate(el => ({ width: Math.round(el.getBoundingClientRect().width), height: Math.round(el.getBoundingClientRect().height) }));
  expect(footerMarkSize).toEqual(headerMarkSize);
});

test("l’accueil expose un carrousel en arche, trois chapitres et quatre repères minimalistes", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Contrôle visuel réservé à la prévisualisation de la branche.");
  await page.goto("/");
  await expect(page.locator(".hero-chapters button")).toHaveCount(3);
  await expect(page.locator(".home-space-card")).toHaveCount(0);
  await expect(page.locator(".home-guide-item")).toHaveCount(4);
  await expect(page.locator(".home-featured-filters")).toHaveCount(0);
  await expect(page.locator(".home-search-suggestion")).toHaveCount(5);
  expect(await page.locator(".editorial-theme-card").count()).toBeGreaterThan(0);
  const chapterTwo = page.locator('.hero-chapters button[data-hero-chapter="1"]');
  await chapterTwo.click();
  await expect(chapterTwo).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".hero h1")).toContainText("Lire les chiffres");
  await expect(page.locator(".hero-photo img")).toHaveAttribute("alt", /Atlas/);
  await expect(page.locator(".hero-photo figcaption a")).toHaveAttribute("href", /pexels.com/);
  const carouselControls = page.locator(".editorial-carousel-controls");
  const carouselNext = carouselControls.locator('[data-editorial-scroll="next"]');
  const carouselCount = carouselControls.locator(".editorial-carousel-count");
  await expect(carouselControls).toBeVisible();
  await expect(carouselCount).toHaveText(/^01 \/ 0[2-5]$/);
  await expect(carouselNext).toBeEnabled();
  await carouselNext.click();
  await expect.poll(() => carouselCount.innerText()).toBe("02 / " + (await page.locator(".editorial-theme-card").count()).toString().padStart(2, "0"));
  await expect(carouselControls.locator('[data-editorial-scroll="prev"]')).toBeEnabled();
  const pageText = await page.locator("main").innerText();
  expect(pageText).not.toMatch(/Résumé éditorial concis|Photographie du Maroc|Nouvelle section visuelle|Date non précisée|Date à vérifier/);
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
});

test("les sept rubriques institutionnelles disposent chacune de leur propre page", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.goto("/");
  const pages = [
    ["/a-propos/", "Notre identité"],
    ["/confidentialite/", "Consultation du site"],
    ["/cookies/", "Cookies"],
    ["/conditions-utilisation/", "Objet et acceptation"],
    ["/mentions-legales/", "Éditeur et statut"],
    ["/sources-methodologie/", "Sélection des ressources"],
    ["/contact/", "Écrire à KITN"]
  ];
  for (const [path, heading] of pages) {
    const response = await page.goto(path);
    expect(response?.status(), path + " doit répondre").toBe(200);
    await expect(page.locator("main h1")).toBeVisible();
    await expect(page.locator("main")).toContainText(heading);
    await expect(page.locator("main")).not.toContainText("Ouvrir une suggestion ou un signalement sur GitHub");
    await expect(page.locator(".side-links a")).toHaveCount(7);
  }
  await page.goto("/pages/informations.html#cookies");
  await expect(page).toHaveURL(/\/cookies\/$/);
  await expect(page.locator("main h1")).toContainText("Cookies");
  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.locator("main h1")).toContainText("ملفات تعريف الارتباط");
});

test("les pages institutionnelles restent sans débordement en mobile et en arabe", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.setViewportSize({ width: 360, height: 800 });
  for (const path of ["/a-propos/", "/confidentialite/", "/cookies/", "/conditions-utilisation/", "/mentions-legales/", "/sources-methodologie/", "/contact/"]) {
    await page.goto(path);
    const frenchOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(frenchOverflow, path + " : aucun débordement en français").toBe(false);
    await page.locator("#lang-toggle").click();
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    const overflowDetails = await page.evaluate(() => {
      const items = [...document.querySelectorAll("body *")].map((el) => {
        const rect = el.getBoundingClientRect();
        return {
          tag: el.tagName, id: el.id, className: typeof el.className === "string" ? el.className : "",
          text: (el.textContent || "").trim().slice(0, 70),
          left: Math.round(rect.left), right: Math.round(rect.right),
          width: Math.round(rect.width), scrollWidth: el.scrollWidth, clientWidth: el.clientWidth
        };
      }).filter((item) => item.right > window.innerWidth + 1 || item.left < -1 || item.scrollWidth > item.clientWidth + 1);
      return { viewport: window.innerWidth, document: document.documentElement.scrollWidth, items: items.slice(0, 15) };
    });
    const arabicOverflow = overflowDetails.document > overflowDetails.viewport + 1;
    if (arabicOverflow) console.log("KITN Arabic mobile overflow " + path + ": " + JSON.stringify(overflowDetails));
    expect(arabicOverflow, path + " : aucun débordement en arabe").toBe(false);
    await page.locator("#lang-toggle").click();
    await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  }
});

test("la photo de Bab Boujloud affiche un état de repli si les deux sources échouent", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.route("https://images.pexels.com/**", (route) => route.abort());
  await page.route("https://upload.wikimedia.org/**", (route) => route.abort());
  await page.route("https://thumb.wikimedia.org/**", (route) => route.abort());
  await page.route("https://commons.wikimedia.org/wiki/Special:FilePath/**", (route) => route.abort());
  await page.goto("/");
  await expect(page.locator(".hero-photo")).toHaveClass(/is-image-fallback/);
  await expect(page.locator(".hero-photo img")).toBeHidden();
});

test("le formulaire KITN confirme uniquement un envoi accepté par le serveur", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.goto("/contact/");
  await expect(page.locator("#kitn-contact-form")).toBeVisible();
  await expect(page.locator('a[href*="github.com"]')).toHaveCount(0);
  await page.locator("#contact-email").fill("visiteur@example.com");
  await page.locator("#contact-reason").selectOption("suggestion");
  await page.locator("#contact-message").fill("Je propose une amélioration de la rubrique documentaire.");
  await page.route("**/api/contact", (route) => route.fulfill({
    status: 200, contentType: "application/json", body: JSON.stringify({ ok: true })
  }));
  await page.locator('#kitn-contact-form [type="submit"]').click();
  await expect(page.locator("#form-status")).toBeVisible();
  await expect(page.locator("#form-status")).toContainText("Votre message a bien été transmis");
  await expect(page.locator("#contact-message")).toHaveValue("");
});

test("le formulaire affiche une erreur si le serveur ne peut pas transmettre le message", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.goto("/contact/");
  await page.locator("#contact-email").fill("visiteur@example.com");
  await page.locator("#contact-reason").selectOption("error");
  await page.locator("#contact-message").fill("Je signale une anomalie sur une page de KITN.");
  await page.route("**/api/contact", (route) => route.fulfill({
    status: 503, contentType: "application/json",
    body: JSON.stringify({ message: "Le service de contact n’est pas encore configuré." })
  }));
  await page.locator('#kitn-contact-form [type="submit"]').click();
  await expect(page.locator("#form-status")).toBeVisible();
  await expect(page.locator("#form-status")).toHaveClass(/error/);
  await expect(page.locator("#contact-message")).toHaveValue("Je signale une anomalie sur une page de KITN.");
});

test("la photographie principale correspond au chapitre éditorial actif", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  await page.goto("/");
  const image = page.locator(".hero-photo img");
  await expect(image).toHaveAttribute("src", "https://images.pexels.com/photos/35839272/pexels-photo-35839272/free-photo-of-hassan-tower-in-rabat-morocco-with-architectural-details.jpeg?auto=compress&cs=tinysrgb&w=1200");
  await expect.poll(() => image.evaluate((node) => node.complete && node.naturalWidth > 0), { timeout: 20000 }).toBe(true);
});

test("les anciennes URL d’information redirigent vers la page thématique correspondante", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste inchangée jusqu’à validation de la PR.");
  const routes = [
    ["mission", "/a-propos/"], ["methodologie", "/sources-methodologie/"],
    ["conditions", "/conditions-utilisation/"], ["mentions", "/mentions-legales/"],
    ["confidentialite", "/confidentialite/"], ["cookies", "/cookies/"], ["contact", "/contact/"]
  ];
  for (const [fragment, target] of routes) {
    await page.goto("/pages/informations.html#" + fragment);
    await expect(page).toHaveURL(new RegExp(target.replaceAll("/", "\\/") + "$"));
  }
});

test("le sitemap référence les pages institutionnelles indépendantes", async ({ request }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Le sitemap de la branche n'est pas encore publié en production.");
  const response = await request.get("/sitemap.xml");
  expect(response.status()).toBe(200);
  const xml = await response.text();
  for (const path of ["/", "/veille", "/etudes-recherche", "/maroc-en-chiffres", "/bibliotheque", "/concours-opportunites", "/a-propos/", "/confidentialite/", "/cookies/", "/conditions-utilisation/", "/mentions-legales/", "/sources-methodologie/", "/contact/"]) {
    expect(xml).toContain("https://kitn.pages.dev" + path);
  }
  expect(xml).not.toContain("/pages/informations.html");
});

test("les avis de concours incomplets restent visibles et sont signalés dans le frontend principal", async ({ page }) => {
  test.skip(
    process.env.KITN_BASE_URL === "https://kitn.pages.dev",
    "La production reste volontairement inchangée ; ce contrôle porte sur la build de la branche de travail."
  );
  await page.goto("/concours-opportunites");
  await expect(page.locator(".competition-data-warning")).toContainText("24 avis officiels");
  await expect(page.locator(".competition-card")).toHaveCount(24);
  await expect(page.locator(".competition-card .competition-status.is-review")).toHaveCount(24);
  await expect(page.locator(".competition-card .competition-fields").first()).toContainText("Non extrait — consulter l'avis officiel");
  await page.locator('[data-competition-filter="a_verifier"]').click();
  await expect(page.locator(".competition-card")).toHaveCount(24);
  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator(".competition-data-warning")).toContainText("إعلاناً رسمياً");
});

test("les six espaces restent lisibles en mobile à 360 px en français et en arabe", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.addInitScript(() => localStorage.clear());

  for (const space of spaces) {
    const response = await page.goto(space.path);
    expect(response?.status(), space.path + " doit répondre en mobile").toBe(200);
    await expect(page.locator("#app")).not.toBeEmpty();

    const frenchOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(frenchOverflow, space.path + " : aucun débordement horizontal en français").toBe(false);

    const menu = page.locator("#menu-toggle");
    await expect(menu).toBeVisible();
    await menu.click();
    await expect(menu).toHaveAttribute("aria-expanded", "true");
    await expect(page.locator("#main-nav")).toHaveClass(/is-open/);
    await menu.click();
    await expect(menu).toHaveAttribute("aria-expanded", "false");

    const language = page.locator("#lang-toggle");
    await language.click();
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    const arabicOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(arabicOverflow, space.path + " : aucun débordement horizontal en arabe").toBe(false);
    await expect(page.locator("#app")).not.toBeEmpty();
  }
});

test("la route de prévisualisation expose la nouvelle page d’accueil et ses contenus réels", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La prévisualisation est validée sur le build local de la branche, pas sur la production.");
  await page.goto("/preview/");
  await expect(page.locator(".hero-chapters button")).toHaveCount(3);
  await expect(page.locator(".editorial-theme-card").first()).toBeVisible();
  await expect(page.locator(".home-featured-card")).toHaveCount(3);
  await expect(page.locator(".home-guide-item")).toHaveCount(4);

  const chapter = page.locator('.hero-chapters button[data-hero-chapter="2"]');
  await chapter.click();
  await expect(chapter).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".hero h1")).toContainText("Explorer les idées");

  await page.locator("#search-input").fill("Bank Al-Maghrib");
  await page.locator('#home-search-form button[type="submit"]').click();
  await expect(page.locator("#home-search-results")).toBeVisible();

  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator(".home-guide-item")).toHaveCount(4);
  await page.setViewportSize({ width: 390, height: 844 });
  const menu = page.locator("#menu-toggle");
  await expect(menu).toBeVisible();
  await menu.click();
  await expect(menu).toHaveAttribute("aria-expanded", "true");
  await expect(page.locator("#main-nav")).toHaveClass(/is-open/);
  const horizontalOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  expect(horizontalOverflow, "La prévisualisation ne doit pas déborder horizontalement en RTL mobile").toBe(false);
});
