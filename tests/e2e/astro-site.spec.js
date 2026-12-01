import { test, expect } from "@playwright/test";

const pages = ["/", "/veille", "/bibliotheque", "/concours-opportunites", "/favoris"];

test("les métadonnées sociales et le favicon sont servis par la build Astro", async ({ page, request }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste volontairement inchangée ; vérifier les métadonnées sur la build Astro de la branche.");
  await page.goto("/");
  await expect(page.locator('meta[property="og:site_name"]')).toHaveAttribute("content", "KITN");
  await expect(page.locator('meta[name="twitter:card"]')).toHaveAttribute("content", "summary");
  await expect(page.locator('link[rel="icon"]')).toHaveAttribute("href", "/favicon.svg");
  const favicon = await request.get("/favicon.svg");
  expect(favicon.status()).toBe(200);
  expect(await favicon.text()).toContain("#174b3a");
});

test("le lien d'évitement Astro fonctionne au clavier", async ({ page }) => {
  test.skip(Boolean(process.env.KITN_BASE_URL), "La production reste volontairement inchangée ; vérifier le lien d'évitement sur la build Astro de la branche.");
  await page.goto("/");
  const skip = page.locator(".skip-link");
  await page.keyboard.press("Tab");
  await expect(skip).toBeFocused();
  await expect(skip).toHaveAttribute("href", "#main-content");
  await page.keyboard.press("Enter");
  await expect(page.locator("#main-content")).toBeFocused();
});

test("les cinq pages publiques Astro répondent et affichent un contenu principal", async ({ page }) => {
  const pageErrors = [];
  page.on("pageerror", error => pageErrors.push(error.message));

  for (const path of pages) {
    const response = await page.goto(path);
    expect(response, path + " doit répondre").not.toBeNull();
    expect(response.status(), path + " doit répondre en HTTP 200").toBe(200);
    await expect(page.locator("main")).toBeVisible();
    await expect(page.locator("main")).not.toBeEmpty();
    await expect(page.locator("h1").first()).toBeVisible();
  }

  expect(pageErrors, "aucune exception JavaScript non gérée").toEqual([]);
});

test("les dates futures signalées à vérifier ne sont pas publiées dans les catalogues", async ({ page }) => {
  const anomalousTitles = [
    "Chapter 2. Between Portuguese Expansionism and Muslim Morocco",
    "Data on rare earth element leaching from Moroccan phosphate tailings"
  ];

  for (const path of ["/", "/veille", "/bibliotheque"]) {
    await page.goto(path);
    const body = page.locator("body");
    for (const title of anomalousTitles) {
      await expect(body).not.toContainText(title);
    }
  }
});

test("le changement de langue adapte la navigation et la direction", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "fr");
  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("nav")).toContainText("المكتبة");
});

test("la version Astro reste utilisable sur les écrans mobiles étroits et standards", async ({ page }) => {
  for (const width of [360, 390]) {
    await page.setViewportSize({ width, height: 844 });
    await page.goto("/");
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow, "pas de débordement horizontal à " + width + "px").toBe(false);
  }
});

test("les contenus visibles respectent la langue active", async ({ page }) => {
  for (const path of ["/", "/veille", "/bibliotheque"]) {
    await page.goto(path);
    const mismatches = await page.locator("[data-content-lang]:visible").evaluateAll((nodes) =>
      nodes
        .filter((node) => node.getAttribute("data-content-lang") !== "fr")
        .map((node) => node.getAttribute("data-content-lang"))
    );
    expect(mismatches, path + " ne doit pas mélanger les langues en français").toEqual([]);
  }

  await page.locator("#lang-toggle").click();
  for (const path of ["/", "/veille", "/bibliotheque"]) {
    await page.goto(path);
    const mismatches = await page.locator("[data-content-lang]:visible").evaluateAll((nodes) =>
      nodes
        .filter((node) => node.getAttribute("data-content-lang") !== "ar")
        .map((node) => node.getAttribute("data-content-lang"))
    );
    expect(mismatches, path + " ne doit pas mélanger les langues en arabe").toEqual([]);
  }
});


test("les avis officiels incomplets restent visibles, détaillés et clairement signalés", async ({ page }) => {
  await page.goto("/concours-opportunites");
  const cards = page.locator("[data-competition-card]");
  await expect(cards).toHaveCount(24);
  const first = cards.first();
  await expect(first.locator(".match-badge")).toContainText("À vérifier");
  await expect(page.locator('[data-competition-card][data-status="a_verifier"]')).toHaveCount(24);
  await expect(first.locator(".competition-administration")).not.toBeEmpty();
  await expect(first.locator(".competition-fields")).toContainText("Nombre de postes");
  await expect(first.locator(".competition-fields")).toContainText("Date limite");
  await expect(first.locator(".competition-fields")).toContainText("Non extrait — consulter l'avis officiel");
  await expect(first.locator('a[href*="emploi-public.ma"]')).toHaveCount(2);
  await expect(page.locator(".competition-source-health")).toHaveCount(0);
  await expect(page.locator(".competition-data-warning")).toContainText("24 avis officiels");

  await page.locator('[data-filter="a_verifier"]').click();
  await expect(page.locator("[data-competition-card]:visible")).toHaveCount(24);
  await page.locator('[data-filter="all"]').click();

  await page.locator("#competition-search").fill("Attaché de justice");
  await expect(cards.filter({ hasText: "Attaché de justice" }).first()).toBeVisible();
  await expect(cards.filter({ hasText: "Pharmacien" }).first()).toBeHidden();

  await page.locator("#lang-toggle").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(first.locator(".match-badge")).toContainText("يحتاج إلى التحقق");
  await expect(first.locator(".competition-fields")).toContainText("لم تُستخرج المعلومة");
});
