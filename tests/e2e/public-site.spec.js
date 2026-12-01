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
  await expect(page.locator("nav")).toContainText("Maroc en chiffres");
  await expect(page.locator("nav")).toContainText("Bibliothèque");
  await expect(page.locator("nav")).toContainText("Concours");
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
});

test("le pied de page propose des pages d'information réelles et bilingues", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste sur la version précédente tant que la PR n'est pas validée.");
  await page.goto("/");
  for (const section of ["mission", "methodologie", "conditions", "mentions", "confidentialite", "cookies", "contact"]) {
    const link = page.locator(`.footer a[href="/pages/informations.html#${section}"]`);
    await expect(link, "lien de pied de page " + section).toBeVisible();
    await expect(link).toHaveAttribute("href", `/pages/informations.html#${section}`);
  }

  const response = await page.goto("/pages/informations.html#methodologie");
  expect(response?.status()).toBe(200);
  await expect(page.locator("#methodologie")).toBeVisible();
  await expect(page.locator("#mentions")).toContainText("KITN");
  await page.locator("#lang").click();
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.locator("#methodologie h2")).toContainText("المنهجية");
});

test("les fichiers SEO décrivent uniquement les espaces publics KITN", async ({ request }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "Le sitemap de la branche n'est pas encore publié en production.");
  const robots = await request.get("/robots.txt");
  expect(robots.status()).toBe(200);
  await expect(robots.text()).resolves.toContain("Sitemap: https://kitn.pages.dev/sitemap.xml");

  const sitemap = await request.get("/sitemap.xml");
  expect(sitemap.status()).toBe(200);
  const xml = await sitemap.text();
  for (const path of ["/", "/veille", "/etudes-recherche", "/maroc-en-chiffres", "/bibliotheque", "/concours-opportunites", "/pages/informations.html"]) {
    expect(xml).toContain("https://kitn.pages.dev" + path);
  }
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
