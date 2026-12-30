// Theme switch: system preference by default, the visitor's choice remembered once made.
(function () {
  var root = document.documentElement;
  var system = window.matchMedia("(prefers-color-scheme: dark)");
  var buttons = document.querySelectorAll("[data-theme-toggle]");

  function active() {
    var chosen = root.getAttribute("data-theme");
    return chosen || (system.matches ? "dark" : "light");
  }
  function sync() {
    var theme = active();
    root.setAttribute("data-theme-active", theme);
    buttons.forEach(function (b) {
      b.setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
    });
  }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      var next = active() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      sync();
    });
  });
  system.addEventListener("change", sync);
  sync();
})();

// Phones: the nav folds behind a menu button. Escape, a tap outside, or leaving it with Tab closes it.
(function () {
  var header = document.querySelector(".site-header");
  var button = document.querySelector("[data-menu-toggle]");
  if (!header || !button) return;
  var small = window.matchMedia("(max-width: 760px)");

  function isOpen() { return button.getAttribute("aria-expanded") === "true"; }
  function set(open) {
    button.setAttribute("aria-expanded", String(open));
    if (open) header.setAttribute("data-menu-open", "");
    else header.removeAttribute("data-menu-open");
  }

  button.addEventListener("click", function () { set(!isOpen()); });
  header.querySelectorAll(".site-nav a").forEach(function (a) {
    a.addEventListener("click", function () { set(false); });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && isOpen()) { set(false); button.focus(); }
  });
  document.addEventListener("click", function (e) {
    if (isOpen() && !header.contains(e.target)) set(false);
  });
  header.addEventListener("focusout", function (e) {
    if (isOpen() && e.relatedTarget && !header.contains(e.relatedTarget)) set(false);
  });
  small.addEventListener("change", function () { if (!small.matches) set(false); });
})();

// Papers page: one dot per paper, drawn from the list itself, so adding a paper adds its dot.
// Solid dots are published papers and open dots are preprints, like methylated and unmethylated sites.
(function () {
  var holder = document.querySelector("[data-year-axis]");
  var groups = Array.prototype.slice.call(document.querySelectorAll("[data-year]"));
  if (!holder || !groups.length) return;
  var ns = "http://www.w3.org/2000/svg";
  function el(name, attrs, text) {
    var e = document.createElementNS(ns, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  var byYear = {}, total = 0, tallest = 0;
  groups.forEach(function (g) {
    var papers = Array.prototype.slice.call(g.querySelectorAll(".paper"));
    byYear[+g.getAttribute("data-year")] = papers;
    total += papers.length;
    tallest = Math.max(tallest, papers.length);
  });
  var years = Object.keys(byYear).map(Number), first = Math.min.apply(null, years), last = Math.max.apply(null, years);
  var W = 960, gap = 24, base = tallest * gap + 14, step = W / (last - first + 1);
  var hint = "Each dot is a paper. Open dots are preprints. Pick one to jump to it.";
  var svg = el("svg", { viewBox: "0 0 " + W + " " + (base + 34), role: "group", "aria-label": total + " papers from " + first + " to " + last + ", one dot each" });
  var title = document.createElement("p");
  title.className = "year-axis__title";
  title.textContent = hint;

  svg.appendChild(el("line", { "class": "base", x1: 0, y1: base, x2: W, y2: base }));
  for (var y = first; y <= last; y++) {
    var cx = step * (y - first) + step / 2, papers = byYear[y] || [];
    if (papers.length) svg.appendChild(el("line", { "class": "stem", x1: cx, y1: base, x2: cx, y2: base - papers.length * gap + 4 }));
    papers.forEach(function (p, i) {
      var name = p.querySelector(".paper__title").textContent.trim(), venue = p.querySelector(".paper__venue i").textContent;
      p.id = p.id || "p" + y + "-" + (papers.length - i);
      var a = el("a", { href: "#" + p.id, "aria-label": name + ", " + y, "class": /^Preprint/.test(venue) ? "preprint" : "published" });
      a.appendChild(el("circle", { cx: cx, cy: base - (papers.length - i) * gap + 4, r: 8 }));
      function show() { title.textContent = name + ". " + venue + ", " + p.closest("[data-year]").getAttribute("data-year"); }
      function hide() { title.textContent = hint; }
      a.addEventListener("mouseenter", show); a.addEventListener("focus", show);
      a.addEventListener("mouseleave", hide); a.addEventListener("blur", hide);
      svg.appendChild(a);
    });
    svg.appendChild(el("text", { x: cx, y: base + 26, "text-anchor": "middle", "class": (last - y) % 2 ? "yr-alt" : "yr" }, String(y)));
  }
  holder.appendChild(svg);
  holder.appendChild(title);
})();

// Papers page: an Altmetric attention score under each paper that has a DOI and has been mentioned
// somewhere. Altmetric's embed script draws its donut; we add the score as a label in the site's type.
(function () {
  if (!document.querySelector("[data-year-axis]")) return;
  var papers = document.querySelectorAll(".paper");
  papers.forEach(function (p) {
    var link = p.querySelector('.paper__title a[href^="https://doi.org/"]');
    var venue = p.querySelector(".paper__venue");
    if (!link || !venue) return;
    var badge = document.createElement("span");
    badge.className = "altmetric-embed paper__altmetric";
    badge.setAttribute("data-badge-type", "donut");
    badge.setAttribute("data-hide-no-mentions", "true");
    badge.setAttribute("data-link-target", "_blank");
    badge.setAttribute("data-doi", decodeURIComponent(link.getAttribute("href").replace("https://doi.org/", "")));
    venue.appendChild(badge);

    // When Altmetric fills the badge in, read the score from its image and label it.
    new MutationObserver(function (_, obs) {
      var a = badge.querySelector("a"), img = badge.querySelector("img");
      if (!a || !img) return;
      obs.disconnect();
      var score = (img.getAttribute("alt") || "").match(/(\d+)\s*$/);
      if (!score) return;
      var label = document.createElement("span");
      label.className = "paper__altmetric-label";
      label.textContent = "Altmetric " + Number(score[1]).toLocaleString("en-US");
      a.appendChild(label);
      a.setAttribute("aria-label", "Altmetric attention score " + score[1] + " (opens altmetric.com)");
    }).observe(badge, { childList: true, subtree: true });
  });

  var s = document.createElement("script");
  s.src = "https://d1bxh8uas1mnw7.cloudfront.net/assets/embed.js";
  s.async = true;
  document.body.appendChild(s);
})();
