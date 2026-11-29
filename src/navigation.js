export function getSpaceNavigationTarget(space, paths) {
  const routeMap = paths && typeof paths === "object" ? paths : {};
  const normalizedSpace = Object.hasOwn(routeMap, space) ? space : "all";
  return {
    space: normalizedSpace,
    path: typeof routeMap[normalizedSpace] === "string" ? routeMap[normalizedSpace] : "/",
  };
}

export function getThemePoleFilterState(poles, label) {
  return {
    selectedPolesFilter: Array.isArray(poles) ? poles : [],
    activePoleLabel: typeof label === "string" ? label : "",
    selectedSinglePoleFilter: "",
  };
}

const STATISTICS_CATEGORIES = new Set([
  "all",
  "economie_finances_publiques",
  "societe_developpement_humain",
  "unclassified",
]);

export function getStatisticsNavigationState(search = "") {
  const params = new URLSearchParams(typeof search === "string" ? search : "");
  const requestedCategory = params.get("category");
  return {
    category: STATISTICS_CATEGORIES.has(requestedCategory) ? requestedCategory : "all",
    view: params.get("view") === "regional" ? "regional" : "national",
  };
}

export function buildStatisticsNavigationUrl(path, state = {}) {
  const safePath = typeof path === "string" && path.startsWith("/") ? path : "/";
  const params = new URLSearchParams();
  const category = STATISTICS_CATEGORIES.has(state.category) ? state.category : "all";
  const view = state.view === "regional" ? "regional" : "national";
  if (category !== "all") params.set("category", category);
  if (view === "regional") params.set("view", view);
  const query = params.toString();
  return query ? safePath + "?" + query : safePath;
}