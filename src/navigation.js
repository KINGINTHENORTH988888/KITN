export function getSpaceNavigationTarget(space, paths) {
  const routeMap = paths && typeof paths === "object" ? paths : {};
  const normalizedSpace = Object.hasOwn(routeMap, space) ? space : "all";
  return {
    space: normalizedSpace,
    path: typeof routeMap[normalizedSpace] === "string" ? routeMap[normalizedSpace] : "/",
  };
}
