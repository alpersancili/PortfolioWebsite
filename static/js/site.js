(function () {
  var root = document.documentElement;

  var themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) themeBtn.addEventListener("click", function () {
    var dark = root.classList.toggle("dark");
    try { localStorage.setItem("theme", dark ? "dark" : "light"); } catch (e) {}
  });

  var menuBtn = document.getElementById("menu-toggle");
  var links = document.getElementById("nav-links");
  if (menuBtn && links) menuBtn.addEventListener("click", function () {
    var open = links.classList.toggle("menu-open");
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
  });

  // Gallery lightbox: Esc closes, arrow keys navigate.
  var lb = document.getElementById("lightbox");
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-gallery] [data-full]"));
  if (!lb || !items.length) return;
  var img = lb.querySelector("img"), cap = lb.querySelector("figcaption"), idx = 0, opener = null;

  function show(i) {
    idx = (i + items.length) % items.length;
    img.src = items[idx].dataset.full;
    img.alt = items[idx].dataset.caption || "";
    cap.textContent = items[idx].dataset.caption || "";
  }
  function open(i) {
    opener = items[i]; show(i);
    lb.classList.remove("hidden"); lb.classList.add("flex");
    lb.querySelector("[data-lb=close]").focus();
  }
  function close() {
    lb.classList.add("hidden"); lb.classList.remove("flex");
    if (opener) opener.focus();
  }
  items.forEach(function (el, i) { el.addEventListener("click", function () { open(i); }); });
  lb.addEventListener("click", function (e) {
    var a = e.target.dataset && e.target.dataset.lb;
    if (a === "close" || e.target === lb) close();
    else if (a === "prev") show(idx - 1);
    else if (a === "next") show(idx + 1);
  });
  document.addEventListener("keydown", function (e) {
    if (lb.classList.contains("hidden")) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowLeft") show(idx - 1);
    else if (e.key === "ArrowRight") show(idx + 1);
  });
})();
