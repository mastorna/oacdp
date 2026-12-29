/* Document reader (src/_includes/doc-home.html and doc-page.html).
   Home page: filters the contents as you type.
   Reader page: zoom (buttons, + and -, wheel, pinch), drag to move,
   arrow keys and swipe for the previous or next page, full screen.
   Everything here is an extra: the pages work without it. */
(function () {
  "use strict";

  // ---- home page: search the contents ----
  var q = document.getElementById("dr-q");
  if (q) {
    var find = q.closest(".dr-find");
    find.hidden = false;
    var items = Array.prototype.slice.call(document.querySelectorAll(".dr-list li"));
    var groups = Array.prototype.slice.call(document.querySelectorAll(".dr-group"));
    var count = find.querySelector(".dr-count");
    var none = document.querySelector(".dr-none");
    // Tools book: filter by Type 2 and by work area
    var filters = document.querySelector(".dt-filters");
    var t2 = document.getElementById("dt-type2");
    var area = "";
    if (filters) {
      filters.hidden = false;
      t2.addEventListener("change", function () { run(); });
      Array.prototype.forEach.call(filters.querySelectorAll(".dt-area"), function (b) {
        b.addEventListener("click", function () {
          area = b.getAttribute("data-area");
          Array.prototype.forEach.call(filters.querySelectorAll(".dt-area"), function (x) { x.setAttribute("aria-pressed", String(x === b)); });
          run();
        });
      });
    }
    var unit = find.getAttribute("data-unit") || "pages";
    var counted = unit === "tools"; // count tools, not the front-matter pages
    var total = counted ? items.filter(function (li) { return li.classList.contains("dt-tool"); }).length : items.length;
    var run = function () {
      var words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      var filtering = words.length || (t2 && t2.checked) || area;
      items.forEach(function (li) {
        var t = li.getAttribute("data-text");
        var ok = words.every(function (w) { return t.indexOf(w) !== -1; });
        if (ok && t2 && t2.checked) { var ty = li.getAttribute("data-types") || ""; ok = ty === "all" || (" " + ty + " ").indexOf(" 2 ") !== -1; }
        if (ok && area) { var ar = li.getAttribute("data-areas") || ""; ok = ar !== "all" && ar.split("|").indexOf(area) !== -1; }
        li.hidden = !ok;
        if (ok && (!counted || li.classList.contains("dt-tool"))) shown++;
      });
      groups.forEach(function (g) {
        var any = g.querySelector(".dr-list li:not([hidden])");
        g.hidden = !any;
        Array.prototype.forEach.call(g.querySelectorAll(".dr-sec"), function (h) {
          var list = h.nextElementSibling;
          h.hidden = !(list && list.querySelector("li:not([hidden])"));
        });
      });
      count.textContent = filtering ? shown + " of " + total + " " + unit : "";
      none.hidden = !(filtering && shown === 0);
    };
    q.addEventListener("input", run);
    if (location.hash.indexOf("#q=") === 0) { q.value = decodeURIComponent(location.hash.slice(3)); run(); }
    if (location.hash === "#type2" && t2) { t2.checked = true; run(); }
    return;
  }

  // ---- reader page ----
  var stage = document.querySelector(".dr-stage");
  var img = stage && stage.querySelector(".dr-img");
  var figure = document.querySelector(".dr-figure");
  var go = function (rel) {
    var a = document.querySelector('a[data-key="' + rel + '"]');
    if (a) location.href = a.href;
  };
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target.tagName;
    if (t === "INPUT" || t === "TEXTAREA") return;
    if (e.key === "ArrowLeft") { go("prev"); e.preventDefault(); }
    else if (e.key === "ArrowRight") { go("next"); e.preventDefault(); }
    else if (img && (e.key === "+" || e.key === "=")) { zoomBy(1.25); e.preventDefault(); }
    else if (img && e.key === "-") { zoomBy(0.8); e.preventDefault(); }
    else if (img && e.key === "0") { fit(); e.preventDefault(); }
  });
  if (!img) return;

  var tools = figure.querySelector(".dr-tools");
  tools.hidden = false;
  stage.classList.add("dr-live");
  var s = 1, x = 0, y = 0, minS = 0.2;
  var nat = function () { return { w: img.naturalWidth || img.width, h: img.naturalHeight || img.height }; };
  var apply = function () {
    var r = stage.getBoundingClientRect(), n = nat();
    var w = n.w * s, h = n.h * s;
    // keep the page on screen: centred across, at the top when it fits
    x = w <= r.width ? (r.width - w) / 2 : Math.min(0, Math.max(r.width - w, x));
    y = h <= r.height ? 0 : Math.min(0, Math.max(r.height - h, y));
    img.style.transform = "translate(" + x + "px," + y + "px) scale(" + s + ")";
  };
  var fit = function () {
    var r = stage.getBoundingClientRect(), n = nat();
    s = Math.min(r.width / n.w, r.height / n.h); minS = s * 0.8; x = 0; y = 0; apply();
  };
  var width = function () {
    var r = stage.getBoundingClientRect(), n = nat();
    s = r.width / n.w; x = 0; y = 0; apply();
  };
  var zoomAt = function (f, cx, cy) {
    var ns = Math.max(minS, Math.min(4, s * f));
    x = cx - (cx - x) * (ns / s); y = cy - (cy - y) * (ns / s); s = ns; apply();
  };
  var zoomBy = function (f) { var r = stage.getBoundingClientRect(); zoomAt(f, r.width / 2, r.height / 2); };
  var read = function () {
    // reading size: the page as wide as the frame, up to about a printed
    // page's width on a desktop, so the text is readable straight away
    var r = stage.getBoundingClientRect(), n = nat();
    s = Math.min(r.width, n.w > n.h ? 2000 : 980) / n.w; minS = Math.min(s, r.height / n.h) * 0.8; x = 0; y = 0; apply();
  };
  // on a phone a two-page scan as wide as the screen is too small to read:
  // there the Read button shows the left page, then the right page
  var readBtn = tools.querySelector('[data-z="read"]'), side = "";
  var spread = function () { var n = nat(); return stage.getBoundingClientRect().width < 600 && n.w > 1.3 * n.h; };
  var label = function () { readBtn.textContent = !spread() ? "Read" : side === "left" ? "Read right" : "Read left"; };
  var readPage = function () {
    if (!spread()) { side = ""; read(); label(); return; }
    side = side === "left" ? "right" : "left";
    s = 2 * stage.getBoundingClientRect().width / nat().w;
    x = side === "left" ? 0 : -Infinity; y = 0; apply(); label();
  };
  var start = function () { read(); label(); };
  if (img.complete) start(); else img.addEventListener("load", start);
  window.addEventListener("resize", function () { apply(); label(); });

  tools.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    var z = b.getAttribute("data-z");
    if (z === "in") zoomBy(1.25);
    else if (z === "out") zoomBy(0.8);
    else if (z === "fit") { side = ""; fit(); label(); }
    else if (z === "read") readPage();
    else if (z === "width") width();
    else if (z === "full") {
      var on = figure.classList.toggle("dr-full");
      b.setAttribute("aria-pressed", on ? "true" : "false");
      b.textContent = on ? "Close full screen" : "Full screen";
      document.body.classList.toggle("dr-noscroll", on);
      setTimeout(function () { side = ""; fit(); label(); }, 0);
    }
  });
  stage.addEventListener("wheel", function (e) {
    var r = stage.getBoundingClientRect(), n = nat();
    if (e.ctrlKey || e.metaKey) {
      // a trackpad pinch arrives as ctrl + wheel
      e.preventDefault();
      zoomAt(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX - r.left, e.clientY - r.top);
      return;
    }
    // otherwise the wheel scrolls the page image; at its top or bottom the
    // browser page scrolls on as usual
    var h = n.h * s, before = y;
    if (h <= r.height) return;
    y -= e.deltaY; x -= e.deltaX; apply();
    if (y !== before) e.preventDefault();
  }, { passive: false });

  // drag, pinch and swipe with pointer events
  var pts = {}, last = null, pinch = null, swipe = null;
  stage.addEventListener("pointerdown", function (e) {
    stage.setPointerCapture(e.pointerId);
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    last = { x: e.clientX, y: e.clientY };
    swipe = { x: e.clientX, y: e.clientY, t: Date.now(), ox: x };
  });
  stage.addEventListener("pointermove", function (e) {
    if (!pts[e.pointerId]) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pts);
    if (ids.length === 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      var d = Math.hypot(a.x - b.x, a.y - b.y), r = stage.getBoundingClientRect();
      if (pinch) zoomAt(d / pinch, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      pinch = d; swipe = null;
    } else if (last) {
      x += e.clientX - last.x; y += e.clientY - last.y; apply();
      last = { x: e.clientX, y: e.clientY };
    }
  });
  var end = function (e) {
    delete pts[e.pointerId];
    if (Object.keys(pts).length < 2) pinch = null;
    if (swipe && e.type === "pointerup") {
      var dx = e.clientX - swipe.x, dy = e.clientY - swipe.y;
      // a quick sideways flick that didn't move the page (it fits) turns it
      if (Math.abs(dx) > 70 && Math.abs(dx) > 2 * Math.abs(dy) && Date.now() - swipe.t < 600 && Math.abs(x - swipe.ox) < 2) go(dx < 0 ? "next" : "prev");
    }
    if (!Object.keys(pts).length) { last = null; swipe = null; }
  };
  stage.addEventListener("pointerup", end);
  stage.addEventListener("pointercancel", end);
})();
