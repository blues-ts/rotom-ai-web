// Light/dark toggle. Light is the default; a tiny inline script in each page's
// <head> applies a saved "dark" choice before first paint, so there's no flash.
(function () {
  var root = document.documentElement;
  var meta = document.querySelector('meta[name="theme-color"]');
  var btns = document.querySelectorAll(".theme-toggle");
  function sync() {
    var dark = root.getAttribute("data-theme") === "dark";
    for (var i = 0; i < btns.length; i++) btns[i].setAttribute("aria-pressed", dark ? "true" : "false");
    if (meta) meta.setAttribute("content", dark ? meta.getAttribute("data-dark") : meta.getAttribute("data-light"));
  }
  function toggle() {
    var dark = root.getAttribute("data-theme") !== "dark";
    if (dark) root.setAttribute("data-theme", "dark"); else root.removeAttribute("data-theme");
    try { localStorage.setItem("theme", dark ? "dark" : "light"); } catch (e) {}
    sync();
  }
  for (var i = 0; i < btns.length; i++) btns[i].addEventListener("click", toggle);
  sync();
})();
