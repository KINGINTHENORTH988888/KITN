import test from "node:test";
import assert from "node:assert/strict";
import { buildStatisticsNavigationUrl, getSpaceNavigationTarget, getStatisticsNavigationState, getThemePoleFilterState } from "../src/navigation.js";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../src/main.js", import.meta.url), "utf8");
const styles = await readFile(new URL("../src/style.css", import.meta.url), "utf8");
const htmlShell = await readFile(new URL("../index.html", import.meta.url), "utf8");
const searchSource = await readFile(new URL("../src/search.js", import.meta.url), "utf8");
const dossierSource = await readFile(new URL("../src/dossiers.js", import.meta.url), "utf8");
const dossierViewSource = await readFile(new URL("../src/dossier-view.js", import.meta.url), "utf8");
const knowledgeSource = await readFile(new URL("../src/knowledge-connections.js", import.meta.url), "utf8");
const astroLayoutSource = await readFile(new URL("../web/src/layouts/BaseLayout.astro", import.meta.url), "utf8");
const redirectsSource = await readFile(new URL("../web/public/_redirects", import.meta.url), "utf8");
const productionRedirectsSource = await readFile(new URL("../public/_redirects", import.meta.url), "utf8");
const headersSource = await readFile(new URL("../public/_headers", import.meta.url), "utf8");
const robotsSource = await readFile(new URL("../public/robots.txt", import.meta.url), "utf8");
const sitemapSource = await readFile(new URL("../public/sitemap.xml", import.meta.url), "utf8");
const publishedIndex = JSON.parse(await readFile(new URL("../public/data/index/search-index.json", import.meta.url), "utf8"));
const spacesMatch = source.match(/const SPACES = \{([\s\S]*?)\n\};/);

test("competition monitoring is retired from public navigation and active indexing", () => {
  assert.doesNotMatch(source, /renderCompetitionNotices|data-competition-search|data-competition-filter|Concours & opportunités/);
  assert.match(source, /item\?\.source_id === "emploi_public_maroc".*?item\?\.concours/);
  assert.doesNotMatch(astroLayoutSource, /concours-opportunites|navAcademy/);
  assert.match(redirectsSource, /^\/concours-opportunites \/veille 301$/m);
  assert.doesNotMatch(productionRedirectsSource, /^\/academy\/? \/bibliotheque 301$/m);
});

test("public navigation exposes six spaces in French and Arabic", () => {
  assert.ok(spacesMatch, "SPACES configuration must exist");
  const spaces = spacesMatch[1];
  const french = spaces.match(/fr:\s*\[([\s\S]*?)\],\s*ar:/)?.[1] || "";
  const arabic = spaces.match(/ar:\s*\[([\s\S]*?)\]\s*$/)?.[1] || "";
  assert.equal((french.match(/\{ id:/g) || []).length, 6);
  assert.equal((arabic.match(/\{ id:/g) || []).length, 6);
  assert.match(french, /id: "academy", label: "KITN Academy"/);
  assert.match(arabic, /id: "academy", label: "أكاديمية KITN"/);
});

test("administration and local contribution tools are not public navigation spaces", () => {
  assert.ok(spacesMatch);
  assert.doesNotMatch(spacesMatch[1], /contribuer|Administration & contributions|الإدارة والمساهمات/);
});

test("legacy contribution-space sessions fall back to the public portal", () => {
  assert.match(source, /if \(activeSpace === "contribuer"\) activeSpace = "all";/);
});

test("header exposes the five dedicated spaces and useful dropdown shortcuts", () => {
  assert.match(source, /data-space-id="chiffres"/);
  assert.match(source, /data-space-id="veille"/);
  assert.match(source, /data-space-id="science"/);
  assert.match(source, /data-space-id="bibliotheque"/);
  assert.match(source, /href="\/academy" data-space-id="academy"/);
  assert.ok(source.includes('data-editorial-route="/maroc-en-chiffres/regions"'));
  assert.ok(source.includes('data-editorial-route="/veille/gouvernance"'));
});

test("homepage keeps the full research index out of the landing view and no longer renders recruitment notices", () => {
  assert.doesNotMatch(source, /renderCompetitionNotices|data-competition/);
  assert.ok(source.includes('renderSectionSafely("science-filters", () => activeSpace === "science" ? `'));
  assert.ok(source.includes('id="research">'));
  assert.ok(source.includes("home-featured-grid"));
});

test("dedicated spaces have clean URLs and browser history navigation", () => {
  assert.ok(source.includes('chiffres: "/maroc-en-chiffres"'));
  assert.ok(source.includes('science: "/etudes-recherche"'));
  assert.ok(source.includes('bibliotheque: "/bibliotheque"'));
  assert.ok(source.includes('academy: "/academy"'));
  assert.match(source, /window\.history\.pushState/);
  assert.match(source, /window\.addEventListener\("popstate"/);
  assert.match(source, /function getSpaceFromLocation\(\)/);
});

test("dedicated views do not repeat the full spaces navigation inside the page", () => {
  assert.ok(!source.includes('class="spaces-bar"'));
});

test("national statistics expose transparent counts before indicator detail", () => {
  assert.ok(source.includes("totalObservations"));
  assert.ok(source.includes("sourceCount"));
  assert.ok(source.includes("stats-overview"));
});

test("homepage provides direct access cards for the five non-home spaces plus Academy", () => {
  assert.ok(source.includes("home-space-grid"));
  assert.ok(source.includes('spaces.filter((sp) => !["all", "contribuer"].includes(sp.id))'));
  assert.ok(source.includes('data-space-id="chiffres"'));
  assert.ok(source.includes('{id:"academy",label:isAr ? "أكاديمية KITN" : "KITN Academy"}'));
});

test("homepage hero actions lead to useful KITN spaces rather than dead anchors", () => {
  assert.ok(source.includes('class="btn primary" data-space-id="chiffres"'));
  assert.ok(source.includes('class="text-link" data-space-id="veille"'));
  assert.ok(!source.includes('href="#method"'));
});

test("legacy dashboard sections are no longer displayed on the homepage", () => {
  assert.ok(styles.includes("#portal-hub, #themes { display: none; }"));
});

test("each dedicated space updates the browser document title", () => {
  assert.ok(source.includes("document.title = isNotFoundPage"));
  assert.match(source, /activeArticleItem\.titre_original \|\| "Publication"/);
  assert.ok(source.includes('${activeSpaceObj.label} | KITN'));
});

test("returning to the home space also restores the root URL through guarded navigation", () => {
  assert.match(source, /id="brand-home" data-space-id="all"/);
  assert.match(source, /id="back-portal-top" data-space-id="all"/);
  assert.match(source, /buildStatisticsNavigationUrl\(navigationPath, \{ category: statisticsCategory, view: statisticsView \}\)/);
  assert.match(source, /window\.history\.pushState\(\{ kitnSpace: activeSpace \}, "", navigationUrl\)/);
});

test("homepage and transversal search show loading or failure states instead of false zero counts", () => {
  assert.ok(source.includes("let indexLoading = true;"));
  assert.ok(source.includes("let indexLoadFailed = false;"));
  assert.ok(source.includes("indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable"));
  assert.ok(source.includes("if (!res.ok) throw new Error(`Search index request failed: ${res.status}`)"));
  assert.ok(source.includes('if (!Array.isArray(data?.items)) throw new Error("Search index payload is invalid")'));
  assert.ok(source.includes("indexLoading = false;"));
  assert.ok(source.includes("COPY[lang].indexLoading"));
});
test("homepage publication links open internal reading pages", () => {
  assert.ok(source.includes('"/publication/" + encodeURIComponent(key)'));
  assert.ok(source.includes("function renderArticlePage(item)"));
  assert.ok(source.includes('class="article-reading section"'));
});

test("publication pages preserve source references and respect reproduction rights", () => {
  assert.ok(source.includes("Le texte intégral ne sera reproduit que si les droits ou la licence de la source l'autorisent."));
  assert.ok(source.includes('Publication originale'));
  assert.ok(source.includes('Source et références'));
});

test("direct publication URLs are restored after the index loads and browser navigation", () => {
  assert.ok(source.includes("function getArticleIdFromLocation()"));
  assert.ok(source.includes('activeArticleId = getArticleIdFromLocation()'));
  assert.ok(source.includes('document.body.classList.toggle("is-article-view", Boolean(activeArticleItem))'));
});

test("national statistics make unclassified indicators discoverable instead of hiding them", () => {
  assert.ok(source.includes('id: "unclassified"'));
  assert.ok(source.includes('statisticsCategory === "unclassified"'));
  assert.ok(source.includes('isAr ? "غير مصنفة" : "À classer"'));
});

test("national statistics provide searchable indicators and visible result counts", () => {
  assert.ok(source.includes('data-stat-search'));
  assert.ok(source.includes('stats-results-meta'));
  assert.ok(source.includes('indicator.indicator_code'));
});

test("regional HCP dashboard displays territorial coverage and missing-value counts", () => {
  assert.ok(source.includes('class="regional-coverage"'));
  assert.ok(source.includes("model.latestAvailableCount"));
  assert.ok(source.includes("model.latestMissingCount"));
  assert.ok(source.includes("model.latestPeriod"));
});

test("regional HCP dashboard ranks only available regional observations for the latest period", () => {
  assert.ok(source.includes('class="regional-ranking"'));
  assert.ok(source.includes('row.geographyCode !== "MAR"'));
  assert.ok(source.includes("latestRanking"));
  assert.ok(source.includes("model.latestPeriod"));
});

test("Academy is a dedicated public space and pedagogical resources are routed there", () => {
  assert.match(source, /if \(t === "ressource_pedagogique"\) return "academy";/);
  assert.match(source, /function renderAcademyDirectory\(\)/);
  assert.match(source, /activeSpace === "academy" \? renderSectionSafely\("academy", renderAcademyDirectory\)/);
  assert.match(source, /academy: "\/academy"/);
});

test("monitoring space exposes thematic entry points with grounded indexed counts", () => {
  assert.match(source, /function renderWatchDashboard\(\)/);
  assert.match(source, /watchItems = indexItems\.filter\(\(item\) => matchesSpace\(item, "veille"\)/);
  assert.match(source, /data-pole-shortcut=/);
  assert.match(source, /Les volumes correspondent aux notices actuellement indexées/);
  assert.match(styles, /\.watch-topic-grid/);
});

test("library hub metrics are computed from available indexed documents", () => {
  assert.match(source, /function renderLibraryDirectory\(\)/);
  assert.match(source, /matchesSpace\(item, "bibliotheque"\)/);
  assert.match(source, /getLibraryQualitySummary\(docs\)/);
  assert.match(source, /libraryQuality\.needsReview/);
  assert.match(source, /library-recent-item/);
  assert.match(source, /Les portails institutionnels peuvent proposer/);
  assert.match(styles, /\.library-metrics/);
  assert.match(styles, /\.library-recent-list/);
});

test("global search overview exposes all content spaces and labels result context", () => {
  assert.match(source, /function renderGlobalSearchOverview\(\)/);
  assert.match(source, /EXPLORATION TRANSVERSALE/);
  assert.match(source, /matchesSpace\(item,space\.id\)/);
  assert.match(source, /activeSpace === "all" \? itemSpaceLabel/);
  assert.match(styles, /\.global-search-spaces/);
});

test("library source cards reflect the real indexed institutional and internal sources", () => {
  assert.match(source, /id:"cour_des_comptes_maroc"/);
  assert.match(source, /id:"cese_maroc"/);
  assert.match(source, /id:"ires_maroc"/);
  assert.match(source, /id:"hcp_maroc"/);
  assert.match(source, /id:"manual_studio"/);
  assert.match(source, /Source interne KITN/);
  assert.doesNotMatch(source, /id:"world_bank_maroc"/);
});

test("global search includes national statistical indicators and opens their dedicated view", () => {
  assert.match(source, /const globalStatisticWindow = getSearchResultWindow\(allGlobalStatisticMatches, 12\)/);
  assert.match(source, /const globalStatisticMatches = globalStatisticWindow\.items/);
  assert.match(source, /statisticsData\?\.indicators/);
  assert.match(source, /data-space-id="chiffres" data-stat-search-code=/);
  assert.match(source, /statisticsSearch = statSearchCode/);
  assert.match(source, /INDICATEURS STATISTIQUES/);
  assert.match(styles, /\.global-stat-results/);
  assert.match(styles, /\.global-stat-result/);
});

test("global statistic shortcuts use the guarded delegated navigation path", () => {
  assert.match(source, /data-space-id="chiffres" data-stat-search-code=/);
  assert.match(source, /const statSearchCode = btn\.getAttribute\("data-stat-search-code"\)/);
  assert.match(source, /statisticsPage = 1/);
  assert.match(source, /statisticsSearch = statSearchCode/);
  assert.match(source, /render\(\)[\s\S]*window\.history\.pushState/);
  assert.doesNotMatch(source, /querySelectorAll\("\[data-global-stat\]"\)/);
  const delegatedHandler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.doesNotMatch(delegatedHandler, /window\.history\.pushState\(\{ kitnSpace: "chiffres" \}/);
});

test("mobile navigation exposes its controlled region and restores keyboard focus", () => {
  assert.match(source, /id="menu-toggle" aria-expanded="\$\{mobileMenuOpen\}" aria-controls="main-nav"/);
  assert.match(source, /document\.getElementById\("menu-toggle"\)\?\.focus\(\)/);
});

test("mobile navigation stays in the header document flow", () => {
  const mobile = styles.match(/@media \(max-width: 820px\) \{([\s\S]*?)\n\}/)?.[1] || "";
  assert.match(mobile, /\.nav\s*\{[\s\S]*?position:\s*static/);
  assert.match(mobile, /\.nav\s*\{[\s\S]*?order:\s*3/);
  assert.match(mobile, /\.nav\.is-open\s*\{\s*display:\s*flex/);
});

test("search normalization ignores accents and combining diacritics", () => {
  assert.match(source, /import \{ matchesSearchQuery, normalizeSearchText(?:, getSearchResultWindow)? \} from "\.\/search\.js"/);
  assert.match(searchSource, /export function normalizeSearchText\(value\)/);
  assert.match(searchSource, /\.normalize\("NFD"\)/);
  assert.match(source, /matchesSearchQuery\(searchable, q\)/);
  assert.match(source, /normalizeSearchText\(statisticsSearch\)/);
});

test("mobile header wraps navigation onto a full-width row", () => {
  const mobile = styles.match(/@media \(max-width: 820px\) \{([\s\S]*?)\n\}/)?.[1] || "";
  assert.match(mobile, /\.topbar\s*\{[\s\S]*?flex-wrap:\s*wrap/);
  assert.match(mobile, /\.nav\s*\{[\s\S]*?flex:\s*0 0 100%/);
  assert.match(mobile, /\.nav\s*\{[\s\S]*?min-width:\s*0/);
});

test("public veille interface does not expose internal source-health diagnostics", () => {
  assert.doesNotMatch(source, /sources-health\.json/);
  assert.doesNotMatch(source, /sourceHealthData|sourceAttentionItems|watch-source-health/);

});

test("mobile top-level category buttons navigate immediately and submenus have separate controls", () => {
  for (const id of ["chiffres", "veille", "science"]) {
    assert.ok(source.includes(`data-space-id="${id}"`));
    assert.ok(source.includes(`data-submenu-toggle="${id}"`));
    assert.ok(source.includes(`aria-controls="nav-submenu-${id}"`));
  }
  const handler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.ok(handler.includes('event.target?.closest?.("[data-space-id], [data-jump-space], [data-dossier-route]")'));
  assert.match(handler, /activeSpace = jumpTarget\?\.space \|\| btn\.getAttribute\("data-space-id"\)/);
  assert.ok(!handler.includes("mobileSubmenu"));
  assert.ok(!handler.includes("window.matchMedia"));
  assert.match(source, /data-submenu-toggle/);
});

test("primary navigation announces the current page without mislabeling article detail as home", () => {
  assert.match(source, /data-space-id="all" \$\{activeSpace === "all" && !activeArticleItem \? 'aria-current="page"' : ""\}/);
  assert.match(source, /data-space-id="bibliotheque" \$\{activeSpace === "bibliotheque" \? 'aria-current="page"' : ""\}/);
  assert.doesNotMatch(source, /data-space-id="(?:chiffres|veille|science)" aria-haspopup="true"/);
  assert.match(source, /class="nav-submenu-toggle"[^>]*aria-expanded="\$\{mobileOpenSubmenu === "chiffres"\}" aria-controls="nav-submenu-chiffres"/);
});

test("Escape closes the mobile menu after its submenu has already been dismissed", () => {
  assert.match(source, /if \(focusedGroup && mobileOpenSubmenu\) \{/);
  assert.match(source, /if \(mobileMenuOpen\) \{[\s\S]*?mobileMenuOpen = false/);
  assert.match(source, /mobileOpenSubmenu = ""\;[\s\S]*?document\.getElementById\("menu-toggle"\)\?\.focus\(\)/);
});

test("outside-click dismissal closes navigation without rebuilding or losing the clicked page control", () => {
  const start = source.indexOf("// Dismiss the compact navigation");
  const end = source.indexOf("render();", start);
  const handler = source.slice(start, end);
  assert.ok(start >= 0 && end > start);
  assert.match(handler, /classList\.remove\("is-open"\)/);
  assert.match(handler, /setAttribute\("aria-expanded", "false"\)/);
  assert.doesNotMatch(handler, /render\(\)/);
});
test("navigation supports Escape dismissal with focus restoration and outside-click dismissal", () => {
  assert.match(source, /document\.addEventListener\("keydown", \(event\) => \{[\s\S]*?event\.key !== "Escape"/);
  assert.match(source, /document\.querySelector\('#main-nav \.nav-parent\[data-space-id="/);
  assert.match(source, /document\.getElementById\("menu-toggle"\)\?\.focus\(\)/);
  assert.match(source, /document\.addEventListener\("click", \(event\) => \{[\s\S]*?event\.target\?\.closest\?\.\("\.topbar"\)/);
});

test("mobile submenus stay collapsed until their parent is opened", () => {
  assert.ok(styles.includes(".nav-group:not(.is-open) .nav-dropdown { display: none; }"));
  assert.ok(styles.includes(".nav-group.is-open .nav-dropdown { display: grid; }"));
});

test("content grids cannot force horizontal overflow on narrow phones", () => {
  assert.match(styles, /\.results-grid\s*\{[^}]*minmax\(min\(100%, 290px\), 1fr\)/s);
  assert.match(styles, /\.theme-detail,[\s\S]*?grid-template-columns: repeat\(auto-fit, minmax\(min\(100%, 260px\), 1fr\)\)/);
  assert.ok(styles.includes("#app,") && styles.includes(".regional-stats-dashboard") && styles.includes("max-width: 100%"));
  assert.ok(styles.includes(".nav-link") && styles.includes("white-space: normal"));
});

test("statistical indicator cards wrap long bilingual labels on narrow mobile screens", () => {
  assert.match(styles, /\.stat-card-top\s*\{[^}]*flex-wrap:\s*wrap/s);
  assert.match(styles, /\.stat-card-top > span:first-child\s*\{[^}]*min-width:\s*0[^}]*overflow-wrap:\s*anywhere/s);
  assert.match(styles, /\.stat-card-top \.stat-year\s*\{[^}]*white-space:\s*normal/s);
  assert.match(styles, /\.stats-dashboard,[\s\S]*?\.stats-overview-card\s*\{[^}]*min-width:\s*0/s);
});

test("monitoring dashboard keeps the public veille page focused on editorial navigation", () => {
  assert.match(source, /function renderWatchDashboard\(\)/);
  assert.match(source, /watch-topic-grid/);
  assert.doesNotMatch(source, /sourceAttentionItems|watch-source-issues|sources-health\.json/);
});

test("homepage space cards explain the purpose of all five spaces in French and Arabic", () => {
  const descriptions = source.match(/const SPACE_DESCRIPTIONS = \{([\s\S]*?)\n\};/)?.[1] || "";
  const french = descriptions.match(/fr:\s*\{([\s\S]*?)\},\s*ar:/)?.[1] || "";
  const arabic = descriptions.match(/ar:\s*\{([\s\S]*?)\}\s*$/)?.[1] || "";
  for (const id of ["chiffres", "veille", "science", "bibliotheque"]) {
    assert.match(french, new RegExp(`${id}:`), `French description missing for ${id}`);
    assert.match(arabic, new RegExp(`${id}:`), `Arabic description missing for ${id}`);
  }
  assert.match(source, /SPACE_DESCRIPTIONS\[lang\]\[sp\.id\]/);
  assert.ok(source.includes('<p>${escapeHtml(SPACE_DESCRIPTIONS[lang][sp.id] || "")}</p>'));
  assert.match(styles, /\.home-space-card p\s*\{/);
});

test("all document search fields use accent-insensitive normalized matching", () => {
  assert.match(source, /import \{ matchesSearchQuery, normalizeSearchText(?:, getSearchResultWindow)? \} from "\.\/search\.js"/);
  assert.match(source, /return matchesSearchQuery\(searchable, q\);/);
  assert.match(source, /matchesSearchQuery\(authorsForFilter, authorQuery\)/);
  assert.match(source, /matchesSearchQuery\(disciplineText, disciplineQuery\)/);
});

test("legacy quiz progress controls are not loaded into the public interface", () => {
  assert.doesNotMatch(source, /data-academy-export|data-academy-import|kitn-academy-progress|data-quiz-reset|ACADEMY_PROGRESS_KEY/);
  assert.doesNotMatch(source, /getAcademyProgressSummary|mergeAcademyProgress/);
});
test("homepage uses the independently tested balanced discovery selector", () => {
  assert.match(source, /import \{ getHomeFeaturedItems(?:, getEditorialSummary)? \} from "\.\/home-discovery\.js"/);
  assert.match(source, /getHomeFeaturedItems\(visibleItems, \{ getSpace: resolveItemSpace, getKey: getItemKey, limit: 5 \}\)/);
  assert.match(source, /spaces\.find\(\(space\) => space\.id === resolveItemSpace\(item\)\)\?\.label/);
});

test("publication pages recommend related knowledge across KITN spaces", () => {
  assert.match(source, /function getRelatedKnowledgeItems\(item, limit = 3\)/);
  assert.match(source, /findRelatedKnowledgeItems\(indexItems, item/);
  assert.match(source, /const relatedItems = getRelatedKnowledgeItems\(item\)/);
  assert.match(source, /related-knowledge-grid/);
  assert.match(source, /data-open-home-item=/);
  assert.match(knowledgeSource, /candidateSpace !== sourceSpace/);
  assert.match(knowledgeSource, /crossSpace \? 8 : 0/);
  assert.match(knowledgeSource, /sharedTerms/);
  assert.match(knowledgeSource, /crossSpace/);
  assert.ok(source.includes("relatedItems.map(({ item: related, crossSpace, sharedTerms })"));
  assert.match(source, /Thèmes communs : /);
  assert.match(source, /sharedTerms\.slice\(0, 3\)\.join\(" · "\)/);
  assert.match(styles, /\.related-knowledge-grid\s*\{/);
  assert.match(styles, /\.related-knowledge-card\s*\{/);
});

test("global statistical indicator search uses accent-insensitive token matching", () => {
  assert.match(source, /return matchesSearchQuery\(searchable, globalQuery\)/);
  assert.match(source, /const globalQuery = normalizeSearchText\(searchQuery\)/);
});

test("document detail modal lets readers follow a related item into its full page", () => {
  const modal = source.slice(source.indexOf("function renderModal"), source.indexOf("function renderResults"));
  assert.match(modal, /const relatedItems = getRelatedKnowledgeItems\(item\)/);
  assert.match(modal, /relatedItems\.map\(\(\{ item: related, crossSpace, sharedTerms \}\)/);
  assert.match(modal, /data-related-item=/);
  assert.match(modal, /modal\.querySelectorAll\("\[data-related-item\]"\)/);
  assert.match(modal, /activeArticleId = key/);
  assert.match(modal, /aria-labelledby="notice-modal-title"/);
  assert.match(modal, /document\.getElementById\("close-modal"\)\?\.focus\(\)/);
  assert.match(modal, /event\.key === "Escape"/);
  assert.match(modal, /event\.key !== "Tab"/);
  assert.match(modal, /event\.shiftKey && \(document\.activeElement === first/);
  assert.match(modal, /document\.activeElement === last/);
  assert.match(modal, /modalReturnFocus\?\.isConnected/);
});

test("home space shortcuts update the canonical URL through guarded navigation", () => {
  const handler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.match(handler, /getSpaceNavigationTarget\(btn\.getAttribute\("data-jump-space"\), SPACE_PATHS\)/);
  assert.match(handler, /buildStatisticsNavigationUrl\(navigationPath, \{ category: statisticsCategory, view: statisticsView \}\)/);
  assert.match(handler, /window\.history\.pushState\(\{ kitnSpace: activeSpace \}, "", navigationUrl\)/);
  assert.match(handler, /activeArticleId = null/);
  assert.match(handler, /catch \(error\)/);
});

test("space navigation resolves known routes and safely rejects unknown keys", () => {
  const paths = { all: "/", chiffres: "/maroc-en-chiffres" };
  assert.deepEqual(getSpaceNavigationTarget("chiffres", paths), {
    space: "chiffres",
    path: "/maroc-en-chiffres",
  });
  assert.deepEqual(getSpaceNavigationTarget("toString", paths), {
    space: "all",
    path: "/",
  });
  assert.deepEqual(getSpaceNavigationTarget("unknown", paths), {
    space: "all",
    path: "/",
  });
  assert.deepEqual(getSpaceNavigationTarget("unknown", null), {
    space: "all",
    path: "/",
  });
});

test("theme filters replace a previous single-pole filter", () => {
  const state = getThemePoleFilterState(
    ["institutions_gouvernance", "economie_finances_publiques"],
    "Institutions & économie"
  );
  assert.deepEqual(state, {
    selectedPolesFilter: ["institutions_gouvernance", "economie_finances_publiques"],
    activePoleLabel: "Institutions & économie",
    selectedSinglePoleFilter: "",
  });
});

test("theme filter state safely normalizes invalid inputs", () => {
  assert.deepEqual(getThemePoleFilterState(null, null), {
    selectedPolesFilter: [],
    activePoleLabel: "",
    selectedSinglePoleFilter: "",
  });
});

test("applying a theme explicitly clears the single-pole selector", () => {
  const handler = source.slice(source.indexOf('document.getElementById("filter-by-theme")'), source.indexOf('document.querySelectorAll("[data-principle-idx]")'));
  assert.match(handler, /getThemePoleFilterState\(th\.poles, th\.title\)/);
  assert.match(handler, /selectedSinglePoleFilter = filterState\.selectedSinglePoleFilter/);
});

test("active theme filter label follows the selected interface language", () => {
  const handler = source.slice(source.indexOf('document.getElementById("lang-toggle")'), source.indexOf('document.getElementById("menu-toggle")'));
  assert.match(handler, /lang = lang === "fr" \? "ar" : "fr"/);
  assert.match(handler, /THEMES\[lang\]\.find/);
  assert.match(handler, /activePoleLabel = localizedTheme\.title/);
});

test("homepage space cards use editorial photography for all five destinations", () => {
  assert.match(source, /class="home-space-image"/);
  assert.match(source, /SPACE_VISUALS\[sp\.id\]/);
  assert.match(source, /home-space-image-index/);
  assert.match(styles, /\.home-space-image img/);
});

test("homepage and dedicated spaces do not inject repeated tourism videos", () => {
  assert.doesNotMatch(source, /youtube-nocookie\.com\/embed\//);
  assert.doesNotMatch(source, /home-video-grid|home-video-section|home-video-frame/);
  assert.doesNotMatch(styles, /\.home-video-grid|\.home-video-frame/);
});

test("homepage photo overlay remains explicit and public errors hide technical diagnostics", () => {
  assert.match(styles, /\.hero-art::after\s*\{/);
  assert.match(styles, /rgba\(4,17,13,\.92\)/);
  assert.doesNotMatch(source, /notice\.dataset\.errorName|notice\.dataset\.errorMessage/);
  assert.match(styles, /\.render-fallback\s*\{/);
});

test("homepage hero is a full-bleed visual feature with responsive overlays", () => {
  assert.match(styles, /\.hero\s*\{[\s\S]*?min-height:\s*min\(740px/);
  assert.match(styles, /\.hero-photo::after\s*\{[\s\S]*?linear-gradient/);
  assert.match(styles, /\.hero-photo img\s*\{[\s\S]*?object-fit:\s*cover/);
});

test("dedicated spaces use immersive image covers with localized titles and credited sources", () => {
  assert.match(source, /function renderSpaceVisual\(space\)/);
  assert.match(source, /class="space-cover space-cover--\$\{escapeHtml\(space\)\}"/);
  assert.match(source, /class="space-cover-image"/);
  assert.match(source, /class="space-cover-content"/);
  assert.match(source, /class="space-cover-credit"/);
  assert.match(source, /SPACE_DESCRIPTIONS\[lang\]\[space\]/);
  assert.match(source, /id="index-count"/);
});

test("render failures keep technical phases private", () => {
  assert.doesNotMatch(source, /window\.__KITN_RENDER_STAGE|notice\.dataset\.renderStage/);
  assert.match(source, /KITN history navigation render failed:/);
  assert.match(source, /KITN asynchronous render failed/);
});

test("navigation diagnostics wrap safely on narrow screens", () => {
  const block = styles.match(/\.navigation-error\s*\{([^}]*)\}/)?.[1] || "";
  assert.match(block, /overflow-wrap:\s*anywhere/);
  assert.match(block, /white-space:\s*normal/);
  assert.match(block, /line-height:\s*1\.55/);
});

test("navigation failures show safe public messages without internal diagnostics", () => {
  assert.doesNotMatch(source, /notice\.dataset\.diagnostic|Diagnostic : " \+ diagnostic|data-error-name|notice\.dataset\.errorName/);
  assert.match(source, /Impossible d'afficher cet espace\. Réessayez dans un instant\./);
});

test("asynchronous data loaders keep error details in logs, not in the public interface", () => {
  assert.match(source, /function renderSafelyAfterAsync\(context\)/);
  assert.doesNotMatch(source, /notice\.dataset\.asyncRenderContext|notice\.dataset\.diagnostic/);
  assert.doesNotMatch(source, /Diagnostic : " \+ diagnostic/);
  assert.match(source, /KITN asynchronous render failed/);
  for (const context of [
    "statistics-loading",
    "statistics-loaded",
    "regional-statistics-loading",
    "regional-statistics-loaded",
    "search-index-loaded"
  ]) assert.ok(source.includes('renderSafelyAfterAsync("' + context + '")'), context);
});

test("dedicated space renderers are isolated so a component failure cannot blank navigation", () => {
  assert.match(source, /function renderSectionSafely\(sectionName, renderer\)/);
  assert.match(source, /KITN section render failed \[\$\{sectionName\}\]/);
  for (const fragment of [
    'renderSectionSafely("cover"',
    'renderSectionSafely("statistics"',
    'renderSectionSafely("library"',
    'renderSectionSafely("watch"',
  ]) assert.ok(source.includes(fragment), fragment);
  assert.match(source, /KITN results render failed:/);
  assert.match(source, /KITN modal render failed:/);
});

test("failed navigation restores every state dimension changed by the delegated handler", () => {
  assert.match(source, /const previousNavigationState = \{/);
  for (const key of [
    "activeSpace", "activeArticleId", "statisticsView", "statisticsCategory",
    "statisticsPage", "selectedSinglePoleFilter", "selectedPolesFilter",
    "activePoleLabel", "mobileMenuOpen", "mobileOpenSubmenu"
  ]) {
    assert.ok(source.includes("previousNavigationState." + key), key);
  }
});

test("browser back and forward navigation rolls back safely when a route cannot render", () => {
  const start = source.indexOf('window.addEventListener("popstate", () => {');
  const end = source.indexOf('\n});', start);
  assert.ok(start >= 0 && end > start);
  const handler = source.slice(start, end);
  assert.match(handler, /try\s*\{[\s\S]*render\(\)/);
  assert.match(handler, /catch\s*\(error\)/);
  assert.match(handler, /const previousNavigation = lastSuccessfulNavigation/);
  assert.match(handler, /window\.history\.replaceState\(previousNavigation\.state, "", previousNavigation\.url\)/);
  assert.doesNotMatch(handler, /const previousHistoryState = window\.history\.state/);
  assert.doesNotMatch(handler, /const previousPath = SPACE_PATHS\[previousSpace\]/);
  assert.doesNotMatch(handler, /data-render-stage|dataset\.renderStage|Diagnostic :|تفاصيل تقنية/);
});

test("header section links use immediate SPA navigation without a document reload", () => {
  for (const [id, path] of [
    ["all", "/"],
    ["chiffres", "/maroc-en-chiffres"],
    ["veille", "/veille"],
    ["science", "/etudes-recherche"],
    ["bibliotheque", "/bibliotheque"],
  ]) {
    assert.ok(source.includes('href="' + path + '" data-space-id="' + id + '"'));
  }
  const handler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.ok(handler.includes("event.preventDefault()"));
  assert.ok(handler.includes('btn.tagName === "A" && btn.target'));
  assert.ok(!handler.includes('if (btn.tagName === "A") return'));
  assert.ok(handler.indexOf("render();") < handler.indexOf("window.history.pushState"));
});

test("article shortcut handlers validate targets and commit URLs only after rendering", () => {
  const relatedStart = source.indexOf('modal.querySelectorAll("[data-related-item]")');
  const relatedHandler = source.slice(
    relatedStart,
    source.indexOf('document.getElementById("close-modal")', relatedStart)
  );
  assert.match(relatedHandler, /indexItems\.some\(\(item\) => getItemKey\(item\) === key\)/);
  assert.ok(relatedHandler.indexOf("render();") < relatedHandler.indexOf("window.history.pushState"));

  const homeStart = source.indexOf('document.querySelectorAll("[data-open-home-item]")');
  const homeHandler = source.slice(
    homeStart,
    source.indexOf('document.querySelectorAll("[data-stat-view]")', homeStart)
  );
  assert.match(homeHandler, /indexItems\.some\(\(item\) => getItemKey\(item\) === key\)/);
  assert.ok(homeHandler.indexOf("render();") < homeHandler.indexOf("window.history.pushState"));
});

test("brand, back-to-portal and homepage jump cards share the guarded navigation path", () => {
  assert.match(source, /id="brand-home" data-space-id="all"/);
  assert.match(source, /id="back-portal-top" data-space-id="all"/);
  assert.ok(source.includes('closest?.("[data-space-id], [data-jump-space], [data-dossier-route]")'));
  assert.match(source, /getSpaceNavigationTarget\(btn\.getAttribute\("data-jump-space"\), SPACE_PATHS\)/);
  assert.match(source, /jumpTarget\?\.path \|\| SPACE_PATHS\[activeSpace\]/);
  assert.doesNotMatch(source, /querySelectorAll\("\[data-jump-space\]"\)/);
  assert.doesNotMatch(source, /getElementById\("brand-home"\)\?\.addEventListener/);
  assert.doesNotMatch(source, /getElementById\("back-portal-top"\)\?\.addEventListener/);
});

test("space navigation is delegated and renders before committing the URL", () => {
  const handler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.ok(handler.includes('event.target?.closest?.("[data-space-id], [data-jump-space], [data-dossier-route]")'));
  assert.match(handler, /event\.preventDefault\(\)/);
  assert.match(handler, /event\.metaKey \|\| event\.ctrlKey \|\| event\.shiftKey \|\| event\.altKey/);
  assert.match(handler, /activeSpace = jumpTarget\?\.space \|\| btn\.getAttribute\("data-space-id"\)/);
  assert.match(handler, /render\(\)[\s\S]*window\.history\.pushState/);
  assert.match(handler, /console\.error\("KITN navigation render failed:"/);
  assert.doesNotMatch(handler, /event\.button !== 0/);
  assert.doesNotMatch(source, /querySelectorAll\("\[data-space-id\]"\)/);
});

test("dedicated space covers adapt to narrow screens and respect reduced motion", () => {
  assert.match(styles, /\.space-cover\s*\{[\s\S]*?min-height:/);
  assert.match(styles, /@media\s*\(max-width:\s*820px\)[\s\S]*?\.space-cover/);
  assert.match(styles, /@media\s*\(max-width:\s*520px\)[\s\S]*?\.space-cover/);
  assert.match(styles, /prefers-reduced-motion:\s*reduce[\s\S]*?\.space-cover-image/);
});

test("document metadata label dictionaries exist for every public renderer", () => {
  for (const name of ["DOC_TYPES", "LANG_LABELS"]) {
    assert.ok(source.includes(`const ${name} = {`), `${name} must be defined before rendering`);
  }

  const docTypes = source.match(/const DOC_TYPES = \{([\s\S]*?)\n\};/)?.[1] || "";
  for (const type of [
    "article_presse",
    "publication_scientifique",
    "statistique",
    "rapport",
    "rapport_institutionnel",
    "document_juridique",
    "ressource_pedagogique"
  ]) {
    assert.ok(docTypes.includes(`${type}:`), `document type label missing: ${type}`);
  }
});

test("homepage metadata describes KITN without recruitment monitoring", () => {
  assert.doesNotMatch(htmlShell, /concours de recrutement|opportunités de recrutement/i);
});

test("popstate rollback restores the last successfully rendered entry, not the activated destination", () => {
  assert.match(source, /let lastSuccessfulNavigation = \{[\s\S]*?state: window\.history\.state,[\s\S]*?url: window\.location\.pathname/);
  assert.match(source, /const previousNavigation = lastSuccessfulNavigation/);
  assert.match(source, /window\.history\.replaceState\(previousNavigation\.state, "", previousNavigation\.url\)/);
  assert.match(source, /lastSuccessfulNavigation = \{[\s\S]*?state: window\.history\.state,[\s\S]*?url: window\.location\.pathname/);
  assert.doesNotMatch(source, /const previousHistoryState = window\.history\.state/);
});

test("successful article and space navigation refresh the rollback snapshot", () => {
  assert.equal((source.match(/lastSuccessfulNavigation = \{/g) || []).length, 6);
  assert.match(source, /window\.history\.pushState\(\{ kitnArticle: key \}[^\n]*\n\s*lastSuccessfulNavigation = \{/);
  assert.match(source, /window\.history\.pushState\(\{ kitnSpace: activeSpace \}[^\n]*\n\s*lastSuccessfulNavigation = \{/);
});

test("statistics navigation restores only valid category and view values from the URL", () => {
  assert.deepEqual(
    getStatisticsNavigationState("?category=economie_finances_publiques&view=regional"),
    { category: "economie_finances_publiques", view: "regional" }
  );
  assert.deepEqual(
    getStatisticsNavigationState("?category=unexpected&view=other"),
    { category: "all", view: "national" }
  );
});

test("statistics category and view shortcuts remain addressable after refresh", () => {
  assert.equal(
    buildStatisticsNavigationUrl("/maroc-en-chiffres", {
      category: "societe_developpement_humain",
      view: "national",
    }),
    "/maroc-en-chiffres?category=societe_developpement_humain"
  );
  assert.equal(
    buildStatisticsNavigationUrl("/maroc-en-chiffres", {
      category: "all",
      view: "regional",
    }),
    "/maroc-en-chiffres?view=regional"
  );
});
test("header statistics shortcuts switch to the intended view and clear stale filters", () => {
  const handler = source.slice(source.indexOf('document.addEventListener("click", (event) => {'), source.indexOf('render();\n// Legacy Academy'));
  assert.match(handler, /if \(activeSpace === "chiffres"\)/);
  assert.match(handler, /statisticsView = "national"/);
  assert.match(handler, /statisticsPriorityMode = "all"/);
  assert.match(handler, /statisticsSearch = ""/);
  assert.match(handler, /statisticsCategory = navigationState.category/);
});

test("application shell exposes a keyboard skip link and primary main landmark", () => {
  assert.match(source, /<a class="skip-link" href="#main-content">/);
  assert.match(source, /<main id="main-content" tabindex="-1">/);
  assert.match(source, /<\/main>\s*<footer class="footer">/);
  assert.match(styles, /\.skip-link:focus\s*\{/);
  assert.match(source, /document\.documentElement\.dir = lang === "ar" \? "rtl" : "ltr"/);
});

test("homepage total counts only active index entries after archived contests are excluded", () => {
  assert.match(source, /item\?\.source_id === "emploi_public_maroc".*?item\?\.concours/);
  const start = source.indexOf('<div class="principles-grid">');
  const end = source.indexOf('<div class="themes-grid">', start);
  const homeCounters = source.slice(start, end);
  assert.match(homeCounters, /visibleItems\.length\.toLocaleString/);
  assert.doesNotMatch(homeCounters, /publicVisibleItems/);
});

test("statistics category and view controls update the URL and browser history immediately", () => {
  assert.match(source, /function commitStatisticsNavigation\(\)/);
  assert.match(source, /buildStatisticsNavigationUrl\(SPACE_PATHS\.chiffres, \{/);
  assert.match(source, /window\.history\.pushState\(\{ kitnSpace: "chiffres" \}, "", navigationUrl\)/);
  assert.match(source, /lastSuccessfulNavigation = \{[\s\S]*?url: window\.location\.pathname \+ window\.location\.search/);
  const viewHandler = source.slice(source.indexOf('document.querySelectorAll("[data-stat-view]")'), source.indexOf('document.querySelector("[data-stat-retry]")'));
  const categoryHandler = source.slice(source.indexOf('document.querySelectorAll("[data-stat-category]")'), source.indexOf('document.querySelectorAll("[data-stat-range]")'));
  assert.match(viewHandler, /render\(\);[\s\S]*commitStatisticsNavigation\(\)/);
  assert.match(categoryHandler, /statisticsPriorityMode = statisticsCategory === "all" \? "core" : "all"/);
  assert.match(categoryHandler, /statisticsSearch = ""/);
  assert.match(categoryHandler, /render\(\);[\s\S]*commitStatisticsNavigation\(\)/);
});

test("public render failures never expose internal diagnostics", () => {
  assert.equal(source.includes("__KITN_RENDER_STAGE"), false);
  assert.equal(source.includes("dataset.diagnostic"), false);
  assert.equal(source.includes("dataset.errorMessage"), false);
  assert.equal(source.includes("dataset.errorName"), false);
  assert.equal(source.includes("Diagnostic :"), false);
  assert.equal(source.includes("تفاصيل تقنية"), false);
  assert.ok(source.includes("Les autres fonctions restent disponibles."));
});

test("production Vite public directory contains canonical SEO files and legacy redirects", () => {
  assert.ok(productionRedirectsSource.includes("/concours-opportunites /veille 301"));
  assert.ok(productionRedirectsSource.includes("/concours-opportunites/ /veille 301"));
  assert.equal(productionRedirectsSource.includes("/academy /bibliotheque 301"), false);
  assert.equal(productionRedirectsSource.includes("/academy/ /bibliotheque 301"), false);
  assert.ok(productionRedirectsSource.includes("/ar /?lang=ar 302"));
  assert.ok(productionRedirectsSource.includes("/ar/ /?lang=ar 302"));
  assert.ok(robotsSource.includes("User-agent: *"));
  assert.ok(robotsSource.includes("Sitemap: https://kitn.pages.dev/sitemap.xml"));
  for (const path of ["/", "/veille", "/etudes-recherche", "/maroc-en-chiffres", "/bibliotheque", "/academy"]) {
    assert.ok(sitemapSource.includes("https://kitn.pages.dev" + path), path);
  }
  assert.equal(sitemapSource.includes("<loc>https://kitn.pages.dev/concours-opportunites</loc>"), false);
  assert.equal(sitemapSource.includes("<loc>https://kitn.pages.dev/ar</loc>"), false);
  assert.equal(sitemapSource.includes("<loc>https://kitn.pages.dev/ar/</loc>"), false);
});

test("production pages expose canonical SEO metadata and baseline security headers", () => {
  assert.match(htmlShell, /<link rel="canonical" href="https:\/\/kitn\.pages\.dev\/"\s*\/>/);
  assert.match(source, /canonical\.href = new URL\(window\.location\.pathname, window\.location\.origin\)\.href/);
  assert.ok(source.includes("description.content = isNotFoundPage"));
  for (const header of [
    "Content-Security-Policy: default-src",
    "frame-ancestors 'none'",
    "Strict-Transport-Security: max-age=31536000",
    "X-Content-Type-Options: nosniff",
    "X-Frame-Options: DENY",
    "Referrer-Policy: strict-origin-when-cross-origin",
    "Permissions-Policy: camera=(), microphone=(), geolocation=()"
  ]) assert.ok(headersSource.includes(header), header);
});

test("Arabic entry route initializes and preserves the selected language", () => {
  assert.ok(source.includes("function getInitialLanguage()"));
  assert.ok(source.includes('new URLSearchParams(window.location.search).get("lang")'));
  assert.ok(source.includes('localStorage.setItem("kitn_language", "ar")'));
  assert.ok(source.includes('localStorage.getItem("kitn_language") === "ar"'));
  const handler = source.slice(source.indexOf('document.getElementById("lang-toggle")'), source.indexOf('document.getElementById("menu-toggle")'));
  assert.ok(handler.includes('localStorage.setItem("kitn_language", "ar")'));
  assert.ok(handler.includes('languageUrl.searchParams.set("lang", "ar")'));
  assert.ok(handler.includes('languageUrl.searchParams.delete("lang")'));
});

test("homepage document counters reconcile with the publicly visible catalogue", () => {
  const dateParts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Africa/Casablanca", year: "numeric", month: "2-digit", day: "2-digit"
  }).formatToParts(new Date());
  const dateValues = Object.fromEntries(dateParts.map((part) => [part.type, part.value]));
  const referenceDate = `${dateValues.year}-${dateValues.month}-${dateValues.day}`;
  const publicItems = publishedIndex.items.filter((item) =>
    item?.source_id !== "emploi_public_maroc" && item?.type_document !== "concours" && !item?.concours
  );
  const visibleItems = publicItems.filter((item) => {
    const date = String(item?.date_publication || "").slice(0, 10);
    const future = item?.date_anomalie === true || item?.date_statut === "date_future_a_verifier"
      || (/^\d{4}-\d{2}-\d{2}$/.test(date) && date > referenceDate);
    return !future;
  });
  const counts = Object.fromEntries(["science", "veille", "chiffres", "bibliotheque"].map((space) => [
    space,
    visibleItems.filter((item) => (item.espace || "veille") === space).length
  ]));
  assert.equal(Object.values(counts).reduce((sum, count) => sum + count, 0), visibleItems.length);
  assert.ok(source.includes('statScience: "Études & recherche"'));
  assert.ok(source.includes('statScience: "الدراسات والبحث"'));
});

test("public content controls omit internal confidence and raw JSON export tools", () => {
  assert.doesNotMatch(source, /id="conf-select"|id="export-json"|Toutes confiances|Toutes les confiances/);
});


test("editorial sub-rubrics have stable shareable URLs and resolve to their parent spaces", () => {
  assert.match(source, /const EDITORIAL_SUBROUTES = \{/);
  assert.match(source, /"\/maroc-en-chiffres\/regions": \{ space: "chiffres", view: "regional" \}/);
  assert.match(source, /"\/maroc-en-chiffres\/economie-finances": \{ space: "chiffres", category: "economie_finances_publiques" \}/);
  assert.match(source, /"\/veille\/gouvernance": \{ space: "veille", pole: "institutions_gouvernance" \}/);
  assert.match(source, /"\/veille\/securite-affaires-interieures": \{ space: "veille", pole: "securite_affaires_interieures" \}/);
  assert.match(source, /"\/etudes-recherche\/recherche-scientifique": \{ space: "science", pole: "recherche_scientifique" \}/);
  assert.match(source, /function applyEditorialSubroute\(pathname\)/);
  assert.match(source, /if \(EDITORIAL_SUBROUTES\[pathname\]\) return EDITORIAL_SUBROUTES\[pathname\]\.space/);
});

test("navigation exposes real links for implemented editorial sub-rubrics", () => {
  for (const route of [
    "/maroc-en-chiffres/regions",
    "/maroc-en-chiffres/economie-finances",
    "/veille/gouvernance",
    "/veille/securite-affaires-interieures",
    "/etudes-recherche/recherche-scientifique"
  ]) {
    assert.ok(source.includes('href="' + route + '"'));
    assert.ok(source.includes('data-editorial-route="' + route + '"'));
  }
  assert.match(styles, /\.nav-dropdown a/);
});


test("thematic dossiers are reachable from the main navigation and homepage", () => {
  assert.ok(source.includes("href=\"/dossiers\" data-dossier-route=\"/dossiers\""));
  assert.match(source, /observatory-dossiers/);
  assert.match(source, /renderDossierHomeCards\(\)/);
  assert.match(source, /data-dossier-route/);
  assert.match(source, /getDossierIdFromLocation/);
  assert.match(source, /activeDossierId = getDossierIdFromLocation\(\)/);
  assert.match(source, /renderDossierView\(buildDossierViewContext\(\)\)/);
});

test("dossier pages preserve source links and link statistical indicators to their source space", () => {
  assert.ok(dossierViewSource.includes("href=\"' + url"));
  assert.match(dossierViewSource, /data-stat-search-code=/);
  assert.match(dossierViewSource, /data-editorial-route="\/maroc-en-chiffres\/regions"/);
  assert.match(source, /matchDossiersQuery\(searchQuery\)/);
  assert.match(source, /dossierResultsHtml \+ documentResultsHtml/);
});

test("all public dossier routes are included in the sitemap", () => {
  for (const route of [
    "/dossiers",
    "/dossiers/marche-du-travail",
    "/dossiers/finances-publiques",
    "/dossiers/regionalisation-avancee",
    "/dossiers/gouvernance-territoriale",
    "/dossiers/securite-prevention"
  ]) {
    assert.ok(sitemapSource.includes("https://kitn.pages.dev" + route));
  }
  assert.match(dossierSource, /regionalisation-avancee/);
  assert.match(dossierSource, /finances-publiques/);
});


test("dossier page styling supports desktop, mobile and RTL reading", () => {
  assert.match(styles, /\.dossier-hero/);
  assert.match(styles, /@media \(max-width: 620px\)/);
  assert.match(styles, /html\[dir="rtl"\] \.dossier-reading/);
  assert.match(dossierViewSource, /dossier\.synthesis\[ctx\.lang\]/);
  assert.match(dossierViewSource, /dossier\.question\[ctx\.lang\]/);
});


test("all implemented statistics, monitoring, research and library subpages are shareable", () => {
  const routes = [
    "/maroc-en-chiffres/indicateurs-nationaux",
    "/maroc-en-chiffres/developpement-humain",
    "/veille/actualites-institutions",
    "/veille/relations-internationales",
    "/etudes-recherche/auteurs",
    "/etudes-recherche/disciplines",
    "/bibliotheque/rapports",
    "/bibliotheque/documents-institutionnels",
    "/bibliotheque/archives"
  ];
  for (const route of routes) {
    assert.ok(source.includes('href="' + route + '"'), route);
    assert.ok(source.includes('data-editorial-route="' + route + '"'), route);
    assert.ok(sitemapSource.includes("https://kitn.pages.dev" + route), route);
  }
  assert.match(source, /selectedTypeFilter = route\?\.type \|\| ""/);
  assert.match(source, /sortOrder = route\?\.sortOrder \|\| "newest"/);
});

test("author and research-domain directories are built from indexed publications", () => {
  assert.match(source, /function renderScienceDirectory\(directory\)/);
  assert.match(source, /data-author-filter=/);
  assert.match(source, /data-discipline-filter=/);
  assert.match(source, /scienceAuthorFilter = btn\.getAttribute\("data-author-filter"\)/);
  assert.match(source, /scienceDisciplineFilter = btn\.getAttribute\("data-discipline-filter"\)/);
  assert.match(styles, /\.science-directory-grid/);
  assert.match(styles, /@media \(max-width: 520px\)[\s\S]*?\.science-directory-grid/);
});

test("library has an accessible submenu with dedicated report and archive links", () => {
  assert.match(source, /data-submenu-toggle="bibliotheque"/);
  assert.match(source, /aria-controls="nav-submenu-bibliotheque"/);
  assert.match(source, /href="\/bibliotheque\/rapports"/);
  assert.match(source, /href="\/bibliotheque\/documents-institutionnels"/);
  assert.match(source, /href="\/bibliotheque\/archives"/);
});

test("library archive subroute filters archived validation records instead of sorting the whole library", () => {
  assert.match(source, /"\/bibliotheque\/archives": \{ space: "bibliotheque", validationStatus: "archive", sortOrder: "oldest" \}/);
  assert.match(source, /let selectedValidationStatusFilter = ""/);
  assert.match(source, /selectedValidationStatusFilter = route\?\.validationStatus \|\| ""/);
  assert.match(source, /if \(selectedValidationStatusFilter && item\.statut_validation !== selectedValidationStatusFilter\) return false/);
  assert.match(source, /selectedValidationStatusFilter !== "archive" && !matchesSpace\(item, activeSpace\)/);
  assert.match(source, /selectedTypeFilter, selectedValidationStatusFilter, selectedDocLangFilter/);
});

test("archive filtering resets when leaving the dedicated archive route", () => {
  assert.match(source, /selectedValidationStatusFilter = route\?\.validationStatus \|\| ""/);
  assert.match(source, /selectedValidationStatusFilter = ""/);
});

test("unknown public routes render a bilingual 404 instead of the homepage", () => {
  assert.match(source, /const isKnownPublicRoute = Object\.values\(SPACE_PATHS\)\.includes\(normalizedCurrentPath\)/);
  assert.match(source, /const isNotFoundPage = !isKnownPublicRoute/);
  assert.match(source, /Cette page n’existe pas\./);
  assert.match(source, /هذه الصفحة غير موجودة/);
  assert.match(source, /!isNotFoundPage && !isDedicatedSpace && !isDossierPage/);
  assert.match(source, /!isNotFoundPage && isDedicatedSpace && !isDossierPage/);
  assert.match(source, /is-not-found-view/);
  assert.match(styles, /\.not-found-page/);
});
