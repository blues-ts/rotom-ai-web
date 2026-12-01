// Fade in app screenshots as they load.
// Only images that haven't loaded yet get hidden, so anything already on screen
// never flickers, and without JS every image simply shows as normal.
(function () {
  var imgs = document.querySelectorAll(".phone img");
  for (var i = 0; i < imgs.length; i++) {
    var img = imgs[i];
    if (img.complete && img.naturalWidth) continue;
    img.classList.add("fade-in");
    var show = function () { this.classList.add("is-loaded"); };
    img.addEventListener("load", show, { once: true });
    img.addEventListener("error", show, { once: true });
  }
})();
