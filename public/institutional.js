(() => {
  const params = new URLSearchParams(location.search);
  let language = params.get("lang") === "ar" ? "ar" : params.get("lang") === "fr" ? "fr" : "fr";
  try { if (!params.has("lang") && localStorage.getItem("kitn_language") === "ar") language = "ar"; } catch {}
  const apply = () => {
    document.documentElement.lang = language;
    document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-language]").forEach((node) => {
      node.classList.toggle("is-hidden", node.dataset.language !== language);
    });
    document.querySelectorAll("[data-language-toggle]").forEach((button) => {
      button.textContent = language === "ar" ? "Français" : "العربية";
      button.setAttribute("aria-label", language === "ar" ? "Afficher en français" : "عرض الصفحة بالعربية");
    });
  };
  document.querySelectorAll("[data-language-toggle]").forEach((button) => button.addEventListener("click", () => {
    language = language === "ar" ? "fr" : "ar";
    try { localStorage.setItem("kitn_language", language); } catch {}
    const url = new URL(location.href);
    url.searchParams.set("lang", language);
    history.replaceState(null, "", url.pathname + url.search + url.hash);
    apply();
  }));
  apply();
})();