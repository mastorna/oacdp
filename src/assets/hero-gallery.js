/* Home page gallery. Each visit starts on a different picture from the last one
   seen, then the pictures change slowly. Only the picture being shown is loaded.
   The list comes from _data/hero.yml, through the page. */
(function () {
  "use strict";
  var KEY = "oacdp-hero", WAIT = 8000;
  var fig = document.getElementById("st-hero-pic"), list = document.getElementById("st-hero-list");
  if (!fig || !list) return;
  var pics = JSON.parse(list.textContent), frame = fig.querySelector(".st-hero-frame");
  var caption = fig.querySelector("figcaption"), text = caption.querySelector("span");
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var at, shown = null, timer = null, playing = !still, hover = false, turn = 0;

  function lastSeen() {
    try { return pics.findIndex(function (p) { return p.src === window.localStorage.getItem(KEY); }); } catch (e) { return -1; }
  }

  function show(i) {
    var n = at = (i + pics.length) % pics.length, p = pics[n], mine = ++turn, img = new Image(), first = !shown;
    window.clearTimeout(timer);
    img.width = p.width; img.height = p.height; img.alt = p.alt;
    if (first) { shown = img; text.textContent = p.caption; frame.appendChild(img); }
    img.onload = function () {
      if (mine !== turn) return;            // a later click has overtaken this one
      if (!first) {
        var old = shown;
        shown = img; text.textContent = p.caption;
        img.className = "is-out"; frame.appendChild(img);
        void img.offsetWidth;               // start from invisible, so that it fades
        img.className = ""; old.className = "is-out"; old.alt = "";
        window.setTimeout(function () { old.remove(); }, still ? 0 : 1500);
      }
      try { window.localStorage.setItem(KEY, p.src); } catch (e) { /* not saved */ }
      wait();
    };
    img.onerror = function () { if (mine === turn) wait(); };
    img.src = p.src;
  }
  function wait() {
    window.clearTimeout(timer);
    if (playing && !hover && !document.hidden && pics.length > 1) timer = window.setTimeout(function () { show(at + 1); }, WAIT);
  }

  var seen = lastSeen();
  show(seen < 0 ? Math.floor(Math.random() * pics.length) : seen + 1);
  if (pics.length < 2) return;

  var ctl = document.createElement("div"); ctl.className = "st-hero-ctl";
  ctl.setAttribute("role", "group"); ctl.setAttribute("aria-label", "Pictures");
  function button(label, path, fn) {
    var b = document.createElement("button"); b.type = "button"; b.addEventListener("click", fn);
    b.draw = function (l, d) { b.setAttribute("aria-label", l); b.title = l; b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '"/></svg>'; };
    b.draw(label, path); ctl.appendChild(b); return b;
  }
  // read the caption out only when the visitor changes the picture, not when it changes by itself
  function step(by) { caption.setAttribute("aria-live", "polite"); show(at + by); }
  var PAUSE = "M9 6v12M15 6v12", PLAY = "M8 5.5v13l10.5-6.5z";
  button("Previous picture", "M15 5l-7 7 7 7", function () { step(-1); });
  if (!still) var toggle = button("Pause the pictures", PAUSE, function () {
    playing = !playing;
    if (playing) { caption.removeAttribute("aria-live"); toggle.draw("Pause the pictures", PAUSE); } else toggle.draw("Play the pictures", PLAY);
    wait();
  });
  button("Next picture", "M9 5l7 7-7 7", function () { step(1); });
  fig.querySelector(".st-hero-foot").appendChild(ctl);

  frame.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") { hover = true; wait(); } });
  frame.addEventListener("pointerleave", function () { hover = false; wait(); });
  document.addEventListener("visibilitychange", wait);
})();
