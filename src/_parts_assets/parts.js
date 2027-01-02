/* Parts preview: drawing stage (drag, zoom, rotate, page tabs, key markers),
   part selection and card, chassis fit ("Your bus"), lightbox. Search: search.js.
   Plain JavaScript, no dependencies. Pages list their parts without it. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }
  function store(k, v) {
    try { if (v === undefined) return window.localStorage.getItem(k); window.localStorage.setItem(k, v); } catch (e) { return null; }
    return null;
  }

  /* ---- does a part fit? The rules are in src/assets/fit.js, for all pages ---------- */
  var F = window.OACDPFit;
  function parseChassis(s) {
    if (!String(s || "").trim()) return { empty: true };
    var n = F.order(s);
    return n === null ? { bad: true } : { seq: n };
  }
  var me = null;                              // what is known about the bus shown (F.bus)
  function fitAt(i) { return me ? F.row(data.rows, i, me) : null; }

  var data = null;
  var dataEl = $("pp-data");
  if (dataEl) { try { data = JSON.parse(dataEl.textContent); } catch (e) { data = null; } }
  var chassis = null;

  /* ---- "Your bus" band --------------------------------------------------------- */
  var chassisIn = $("pp-chassis"), chassisMsg = $("pp-chassis-msg");
  function setBadge(node, f, empty) {
    node.className = "pp-fit pp-fit-" + (f ? f.cls : "none");
    node.textContent = f ? f.msg : (empty || "–");
  }
  // The saved bus counts while the field still shows its chassis number; another
  // number typed over it is a bus we know nothing else about.
  function savedBus() {
    var G = window.OACDPGarage, b = G && G.active(), n = b && b.chassis ? F.order(b.chassis) : null;
    return n !== null && chassisIn && F.order(chassisIn.value) === n ? b : null;
  }
  function applyChassis() {
    var c = parseChassis(chassisIn ? chassisIn.value : ""), b = savedBus();
    chassis = c;
    me = c.seq === undefined ? null : F.bus(b ? { chassis: chassisIn.value, model: b.model, plate: b.plate, e15: b.e15 } : { chassis: chassisIn.value, e15: typed15 });
    if (chassisMsg) {
      if (c.empty) setBadge(chassisMsg, { cls: "info", msg: "Enter a chassis number to see which parts fit" });
      else if (c.bad) setBadge(chassisMsg, { cls: "info", msg: "Use 20-NNN NNN, or a number with 6, 7 or 9 digits" });
      else setBadge(chassisMsg, { cls: "yes", msg: "Showing fit for " + (b ? (b.name || "your bus") + (me.model ? ", model " + me.model : "") + ", chassis " : "chassis ") + chassisIn.value.trim() });
      // Barndoors run up to chassis 20-117 901; from 20-117 902 the book is the 1955–67 one
      var barndoor = c.seq !== undefined && c.seq <= 117901, era = (data && data.era) || (document.body.getAttribute("data-era") || "");
      if (c.seq !== undefined && era && (barndoor ? era !== "barndoor" : era === "barndoor")) {
        chassisMsg.className = "pp-fit pp-fit-info";
        chassisMsg.textContent = barndoor ? "That's a Barndoor chassis (up to 20-117 901). " : "That chassis is a 1955–67 bus (from 20-117 902). ";
        var go = document.createElement("a");
        go.href = barndoor ? "barndoor.html" : (document.body.getAttribute("data-later-home") || "index.html");
        go.textContent = barndoor ? "See Barndoor parts" : "See 1955–67 parts";
        chassisMsg.appendChild(go);
      } else if (era === "barndoor" && c.seq !== undefined) {
        if (!me.model) setBadge(chassisMsg, { cls: "info", msg: "Barndoor parts are listed by type (Delivery Van, Micro Bus …), shown on each part" });
      }
    }
    askBand(b);
    if (data) {
      var rows = document.querySelectorAll(".pp-row[data-i]");
      for (var i = 0; i < rows.length; i++) {
        var badge = rows[i].querySelector("[data-fit]");
        if (badge) setBadge(badge, fitAt(+rows[i].getAttribute("data-i")));
      }
      if (selected !== null) renderCard(selected);
    }
  }
  /* What is still missing to answer "Depends": the model, or whether it was built with the 1500 */
  var typed15 = "", askBox = $("pp-ask");
  function askBand(b) {
    if (!askBox) return;
    askBox.textContent = "";
    var later = document.body.getAttribute("data-era") !== "barndoor", ask = me && later && F.askEngine(me), noModel = me && !me.model && !me.other;
    askBox.hidden = !ask && !noModel;
    if (ask) {
      var q = el("div", "pp-ask-q"), ans = b ? b.e15 || "" : typed15;
      q.setAttribute("role", "group"); q.setAttribute("aria-label", "Was your bus built with the 1500 engine?");
      q.appendChild(el("span", null, "Did it leave the factory with the 1500 engine? VW built both then."));
      [["yes", "Yes"], ["no", "No"], ["", "Don't know"]].forEach(function (o) {
        var btn = el("button", "pp-ask-btn", o[1]); btn.type = "button"; btn.setAttribute("aria-pressed", ans === o[0] ? "true" : "false");
        btn.addEventListener("click", function () {
          if (b) { var G = window.OACDPGarage, g = G.load(); g.buses.forEach(function (x) { if (x.id === b.id) x.e15 = o[0]; }); G.save(g); } else typed15 = o[0];
          applyChassis();
          var again = askBox.querySelectorAll(".pp-ask-btn")[["yes", "no", ""].indexOf(o[0])]; if (again) again.focus();
        });
        q.appendChild(btn);
      });
      askBox.appendChild(q);
    }
    if (noModel) {
      var p = el("p", "pp-ask-more"), a = el("a", null, b ? "Add the model or M-plate to " + (b.name || "your bus") : "Save your bus with its model or M-plate");
      a.href = "../your-bus.html" + (b ? "#edit-" + b.id : ""); p.appendChild(a); p.appendChild(document.createTextNode(" for more exact answers."));
      askBox.appendChild(p);
    }
  }
  if (chassisIn) {
    var saved = store("pp-chassis");
    // the active bus from "Your bus" (src/assets/garage.js) wins when it has a chassis number
    var bus = window.OACDPGarage && window.OACDPGarage.active();
    if (bus && bus.chassis) saved = bus.chassis;
    if (saved) chassisIn.value = saved;
    chassisIn.addEventListener("input", function () { typed15 = ""; typedKind = ""; store("pp-chassis", chassisIn.value); applyChassis(); });
  }

  /* ---- illustration page: stage --------------------------------------------------- */
  var stage = $("pp-stage"), cam = $("pp-cam"), img = $("pp-stage-img"), markersBox = $("pp-markers");
  var view = { s: 1, tx: 0, ty: 0, rot: 0, page: 0 };
  var rotBox = null;
  var selected = null;

  function pageOf(i) { return data.pages[i]; }
  function boxSize() {
    var p = pageOf(view.page);
    return view.rot % 180 === 0 ? { w: p.w, h: p.h } : { w: p.h, h: p.w };
  }
  function applyView(anim) {
    var p = pageOf(view.page);
    cam.classList.toggle("pp-anim", !!anim);
    cam.style.width = p.w + "px";
    cam.style.height = p.h + "px";
    var r = view.rot, rt = "";
    if (r === 90) rt = "translate(" + p.h + "px,0) rotate(90deg)";
    else if (r === 180) rt = "translate(" + p.w + "px," + p.h + "px) rotate(180deg)";
    else if (r === 270) rt = "translate(0," + p.w + "px) rotate(270deg)";
    rotBox.style.transform = rt;
    cam.style.transform = "translate(" + view.tx + "px," + view.ty + "px) scale(" + view.s + ")";
  }
  function fit(anim) {
    var b = boxSize(), W = stage.clientWidth, H = stage.clientHeight;
    view.s = Math.min(W / b.w, H / b.h) * 0.96;
    view.tx = (W - b.w * view.s) / 2;
    view.ty = (H - b.h * view.s) / 2;
    applyView(anim);
  }
  function zoomAt(f, cx, cy, anim) {
    var ns = Math.max(0.05, Math.min(4, view.s * f));
    view.tx = cx - (cx - view.tx) * (ns / view.s);
    view.ty = cy - (cy - view.ty) * (ns / view.s);
    view.s = ns;
    applyView(anim);
  }
  // page coordinates (fractions of the unrotated page) -> stage pixels
  function toStage(fx, fy) {
    var p = pageOf(view.page), x = fx * p.w, y = fy * p.h, X, Y;
    if (view.rot === 0) { X = x; Y = y; }
    else if (view.rot === 90) { X = p.h - y; Y = x; }
    else if (view.rot === 180) { X = p.w - x; Y = p.h - y; }
    else { X = y; Y = p.w - x; }
    return { x: view.tx + X * view.s, y: view.ty + Y * view.s };
  }
  function focusOn(fx, fy) {
    var ns = Math.max(view.s, Math.min(stage.clientWidth / 900, 1.2));
    view.s = ns;
    var pt = toStage(fx, fy);
    view.tx += stage.clientWidth / 2 - pt.x;
    view.ty += stage.clientHeight / 2 - pt.y;
    applyView(true);
  }
  function drawMarkers() {
    markersBox.textContent = "";
    var p = pageOf(view.page);
    (data.markers || []).forEach(function (m) {
      if (m.pdf !== p.pdf) return;
      var b = el("button", "pp-marker");
      b.type = "button";
      b.style.left = (m.x * 100) + "%";
      b.style.top = (m.y * 100) + "%";
      b.setAttribute("aria-label", "Key " + m.key + " on the drawing");
      b.setAttribute("data-key", m.key);
      b.addEventListener("click", function (ev) {
        ev.stopPropagation();
        for (var i = 0; i < data.rows.length; i++) if (String(data.rows[i].key) === String(m.key)) { select(i, true); return; }
      });
      markersBox.appendChild(b);
    });
    highlightMarkers();
  }
  function highlightMarkers() {
    var key = selected !== null ? String(data.rows[selected].key) : null;
    var ms = markersBox.querySelectorAll(".pp-marker");
    for (var i = 0; i < ms.length; i++) ms[i].classList.toggle("pp-on", key !== null && ms[i].getAttribute("data-key") === key);
  }
  function showPage(i, keepView) {
    view.page = i;
    var p = pageOf(i);
    img.src = p.img;
    img.width = p.w;
    img.height = p.h;
    img.alt = "Page " + p.label + " of the parts list";
    var tabs = document.querySelectorAll(".pp-tab[data-page]");
    for (var t = 0; t < tabs.length; t++) {
      var on = +tabs[t].getAttribute("data-page") === i;
      tabs[t].classList.toggle("pp-on", on);
      tabs[t].setAttribute("aria-pressed", String(on));
    }
    var cap = $("pp-stage-cap");
    if (cap) cap.textContent = (p.type === "drawing" ? "Drawing" : "Parts list") + ", PDF page " + p.pdf + (p.fold_out ? " (fold-out)" : "");
    if (selected === null) { $("pp-chip-k").textContent = data.pages.length + (data.pages.length > 1 ? " pages" : " page"); $("pp-chip-t").textContent = "Page " + p.label; }
    if (!keepView) { view.rot = 0; }
    drawMarkers();
    fit(false);
  }

  if (stage && data && data.pages.length) {
    rotBox = el("div", "pp-rot");
    rotBox.style.position = "absolute";
    rotBox.style.left = "0";
    rotBox.style.top = "0";
    rotBox.style.transformOrigin = "0 0";
    cam.insertBefore(rotBox, img);
    rotBox.appendChild(img);
    rotBox.appendChild(markersBox);

    var drag = null;
    stage.addEventListener("pointerdown", function (ev) {
      if (ev.target.closest("button")) return;
      drag = { x: ev.clientX, y: ev.clientY, tx: view.tx, ty: view.ty };
      stage.classList.add("pp-dragging");
      stage.setPointerCapture(ev.pointerId);
    });
    stage.addEventListener("pointermove", function (ev) {
      if (!drag) return;
      view.tx = drag.tx + ev.clientX - drag.x;
      view.ty = drag.ty + ev.clientY - drag.y;
      applyView(false);
    });
    var endDrag = function () { drag = null; stage.classList.remove("pp-dragging"); };
    stage.addEventListener("pointerup", endDrag);
    stage.addEventListener("pointercancel", endDrag);
    stage.addEventListener("wheel", function (ev) {
      ev.preventDefault();
      var r = stage.getBoundingClientRect();
      zoomAt(ev.deltaY < 0 ? 1.15 : 1 / 1.15, ev.clientX - r.left, ev.clientY - r.top, false);
    }, { passive: false });
    stage.addEventListener("keydown", function (ev) {
      var W = stage.clientWidth / 2, H = stage.clientHeight / 2;
      if (ev.key === "+" || ev.key === "=") { zoomAt(1.3, W, H, true); ev.preventDefault(); }
      else if (ev.key === "-") { zoomAt(1 / 1.3, W, H, true); ev.preventDefault(); }
      else if (ev.key === "0") { fit(true); ev.preventDefault(); }
      else if (ev.key.indexOf("Arrow") === 0) {
        var d = 60;
        if (ev.key === "ArrowLeft") view.tx += d; if (ev.key === "ArrowRight") view.tx -= d;
        if (ev.key === "ArrowUp") view.ty += d; if (ev.key === "ArrowDown") view.ty -= d;
        applyView(false); ev.preventDefault();
      }
    });
    stage.querySelectorAll("[data-act]").forEach(function (b) {
      b.addEventListener("click", function () {
        var act = b.getAttribute("data-act"), W = stage.clientWidth / 2, H = stage.clientHeight / 2;
        if (act === "zoomin") zoomAt(1.3, W, H, true);
        else if (act === "zoomout") zoomAt(1 / 1.3, W, H, true);
        else if (act === "fit") fit(true);
        else if (act === "rotate") { view.rot = (view.rot + 90) % 360; fit(true); }
      });
    });
    document.querySelectorAll(".pp-tab[data-page]").forEach(function (t) {
      t.addEventListener("click", function () { showPage(+t.getAttribute("data-page")); });
    });
    window.addEventListener("resize", function () { fit(false); });
    if (img.complete) showPage(0); else img.addEventListener("load", function once() { img.removeEventListener("load", once); showPage(0); });
  }

  /* ---- living drawing (guide Part 3) ----------------------------------------------
     One camera <g> in the drawing's user space (data.drawing.vw x vh):
     translate(centre) scale(s) translate(-cx, -cy). Zoom 1x-6x, clamped so the
     drawing never leaves the frame. The rows below are the keyboard route in. */
  var drawing = null;
  var dstage = $("pp-dstage");
  if (dstage && data && data.drawing) drawing = initDrawing(dstage, data.drawing);

  function rowForKey(k) {
    for (var i = 0; i < data.rows.length; i++) if (String(data.rows[i].key) === String(k)) return i;
    // a row printed with two keys ("35/A 22") answers to its second key too
    for (var j = 0; j < data.rows.length; j++) if ((data.rows[j].ak || []).map(String).indexOf(String(k)) >= 0) return j;
    return -1;
  }
  function initDrawing(st, D) {
    var svg = $("pp-dsvg"), cam = $("pp-dcam"), tip = $("pp-dtip");
    // An illustration can have several drawings (two printings of a fold-out, or a
    // drawing and its A-drawing). They sit side by side in one space; the view
    // shows one at a time: OX is where the current one starts, VW x VH its size.
    var P = (D.pages && D.pages.length) ? D.pages : [{ x: 0, w: D.vw, h: D.vh, pdf: D.pdf }];
    var cur = 0, OX = P[0].x, VW = P[0].w, VH = P[0].h;
    var pageAt = function (x) { for (var i = P.length - 1; i >= 0; i--) if (x >= P[i].x) return i; return 0; };
    var tipK = tip.querySelector(".pp-dtip-k"), tipT = tip.querySelector(".pp-dtip-t"), tipR = tip.querySelector("rect");
    var mq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
    var c = { s: 1, cx: OX + VW / 2, cy: VH / 2 };
    var hoverKey = null, hoverEl = null, selKey = null, pts = {}, moved = 0, dragging = false;
    var parts = st.querySelectorAll(".pp-dpart"), rings = st.querySelectorAll(".pp-dring");
    // every key lights up: its own shape if it has one, else its leader line and where it meets the part
    var leaders = st.querySelectorAll(".pp-dleader"), endsEl = st.querySelectorAll(".pp-dend");
    var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
    // a key printed on more than one drawing: the one in view first
    var labelOf = function (k) {
      var first = null;
      for (var i = 0; i < D.labels.length; i++) {
        if (String(D.labels[i][0]) !== String(k)) continue;
        if (pageAt(D.labels[i][1]) === cur) return D.labels[i];
        if (!first) first = D.labels[i];
      }
      return first;
    };
    var nameOf = function (k) { var i = rowForKey(k); return i < 0 ? "" : (data.rows[i].d || "(description not read)"); };

    function apply(anim) {
      cam.classList.toggle("pp-anim", !!anim && !(mq && mq.matches));
      cam.style.transform = "translate(" + (OX + VW / 2) + "px," + VH / 2 + "px) scale(" + c.s.toFixed(4) + ") translate(" +
        (-c.cx).toFixed(2) + "px," + (-c.cy).toFixed(2) + "px)";
      placeTip();
    }
    function setCam(s, cx, cy, anim) {
      s = clamp(s, 1, 6);
      var hw = VW / (2 * s), hh = VH / (2 * s);
      c.s = s;
      c.cx = s === 1 ? OX + VW / 2 : clamp(cx, OX + hw, OX + VW - hw);
      c.cy = s === 1 ? VH / 2 : clamp(cy, hh, VH - hh);
      apply(anim);
    }
    // client pixels -> position in the (unzoomed) viewBox, and user units per pixel
    function toView(x, y) {
      var r = svg.getBoundingClientRect();
      return { ux: OX + (x - r.left) / r.width * VW, uy: (y - r.top) / r.height * VH, k: VW / r.width };
    }
    function zoomAt(f, x, y) {
      var mx = OX + VW / 2, s2 = clamp(c.s * f, 1, 6), u = x == null ? { ux: mx, uy: VH / 2 } : toView(x, y);
      var px = c.cx + (u.ux - mx) / c.s, py = c.cy + (u.uy - VH / 2) / c.s; // drawing point under the pointer
      setCam(s2, px - (u.ux - mx) / s2, py - (u.uy - VH / 2) / s2, x == null);
    }
    function fly(k) {
      var b = D.boxes[String(k)], cx, cy, bw, bh;
      // the key's place on the drawing in view, else go to the drawing that has it
      var lk = labelOf(k);
      var at = lk ? lk[1] : b ? b[0] : null;
      if (at !== null && pageAt(at) !== cur) showPage(pageAt(at), false);
      // its shape on the drawing in view (a key can have one on each drawing)
      var pb = (D.pboxes && D.pboxes[String(k)]) || (b ? [b] : []);
      b = null;
      for (var q = 0; q < pb.length; q++) if (pageAt(pb[q][0]) === cur) { b = pb[q]; break; }
      if (b) { cx = (b[0] + b[2]) / 2; cy = (b[1] + b[3]) / 2; bw = b[2] - b[0]; bh = b[3] - b[1]; }
      else if (D.ends && D.ends[String(k)]) {
        // no own shape: the callout and the end of its leader line, both in view
        var es = D.ends[String(k)], e = es[0];
        for (var q2 = 0; q2 < es.length; q2++) if (pageAt(es[q2][0]) === cur) { e = es[q2]; break; }
        var l2 = labelOf(k) || [k, e[0], e[1]];
        cx = (e[0] + l2[1]) / 2; cy = (e[1] + l2[2]) / 2;
        bw = Math.max(260, Math.abs(e[0] - l2[1]) + 120); bh = Math.max(200, Math.abs(e[1] - l2[2]) + 120);
      }
      else {
        var l = labelOf(k);
        if (!l) return;
        cx = l[1]; cy = l[2] + 60; bw = 280; bh = 220; // no own shape: the area by its callout
      }
      setCam(Math.max(Math.min(VW / (bw * 1.6), VH / (bh * 1.6), 3.5), 1.4), cx, cy, true);
    }
    function paint() {
      var h = dragging ? null : hoverKey;
      svg.classList.toggle("pp-hovering", h !== null);
      var mark = function (list) {
        for (var i = 0; i < list.length; i++) {
          var k = list[i].getAttribute("data-key");
          list[i].classList.toggle("pp-sel", k === selKey);
          list[i].classList.toggle("pp-hov", k === h);
        }
      };
      mark(parts); mark(rings); mark(leaders); mark(endsEl);
      placeTip();
    }
    function placeTip() {
      var h = dragging ? null : hoverKey;
      var at = null;
      if (h !== null) {
        if (hoverEl && hoverEl.classList.contains("pp-dring")) at = [+hoverEl.getAttribute("cx"), +hoverEl.getAttribute("cy")];
        else { var l = labelOf(h); if (l) at = [l[1], l[2]]; }
      }
      if (!at) { tip.classList.remove("pp-on"); return; }
      var name = nameOf(h);
      if (name.length > 34) name = name.slice(0, 33) + "…";
      tipK.textContent = h;
      tipT.textContent = name;
      var tw = 0;
      try { tw = tipT.getComputedTextLength(); } catch (e) { tw = 0; }
      var w = Math.round(44 + (tw || name.length * 8.6) + 16), inv = 1 / c.s;
      tipR.setAttribute("width", w);
      var tx = at[0] + 24 * inv;
      if (tx + w * inv > c.cx + VW / (2 * c.s)) tx = at[0] - (24 + w) * inv; // flip left near the edge
      tip.setAttribute("transform", "translate(" + tx.toFixed(1) + " " + at[1].toFixed(1) + ") scale(" + inv.toFixed(4) + ")");
      tip.classList.add("pp-on");
    }
    function setHover(k, elx) {
      k = k === null || k === undefined ? null : String(k);
      if (k === hoverKey && elx === hoverEl) return;
      hoverKey = k; hoverEl = elx || null;
      paint();
    }

    // pointer: drag (capture only after 6px so clicks still work), pinch, hover
    st.addEventListener("pointerdown", function (ev) {
      if (ev.target.closest("button")) return;
      pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY, x0: ev.clientX, y0: ev.clientY };
      if (Object.keys(pts).length === 1) moved = 0;
    });
    st.addEventListener("pointermove", function (ev) {
      var p = pts[ev.pointerId];
      if (!p) return;
      var ids = Object.keys(pts);
      if (ids.length === 1) {
        if (!p.cap && Math.abs(ev.clientX - p.x0) + Math.abs(ev.clientY - p.y0) > 6) {
          p.cap = true; moved = 7; dragging = true;
          st.classList.add("pp-dragging");
          try { st.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ }
          paint();
        }
        if (p.cap) {
          var u = toView(ev.clientX, ev.clientY);
          setCam(c.s, c.cx - (ev.clientX - p.x) * u.k / c.s, c.cy - (ev.clientY - p.y) * u.k / c.s, false);
        }
        p.x = ev.clientX; p.y = ev.clientY;
      } else if (ids.length === 2) {
        var o = pts[ids[0] === String(ev.pointerId) ? ids[1] : ids[0]];
        var d0 = Math.hypot(p.x - o.x, p.y - o.y), d1 = Math.hypot(ev.clientX - o.x, ev.clientY - o.y);
        p.x = ev.clientX; p.y = ev.clientY;
        moved = 7; dragging = true;
        if (d0 > 0) zoomAt(d1 / d0, (ev.clientX + o.x) / 2, (ev.clientY + o.y) / 2);
      }
    });
    var up = function (ev) {
      delete pts[ev.pointerId];
      if (!Object.keys(pts).length && dragging) { dragging = false; st.classList.remove("pp-dragging"); paint(); }
    };
    st.addEventListener("pointerup", up);
    st.addEventListener("pointercancel", up);
    st.addEventListener("wheel", function (ev) {
      ev.preventDefault();
      zoomAt(Math.exp(-ev.deltaY * (ev.deltaMode === 1 ? 0.05 : 0.0022)), ev.clientX, ev.clientY);
    }, { passive: false });
    svg.addEventListener("click", function (ev) {
      if (moved > 6) return; // that was a drag
      var t = ev.target.closest && ev.target.closest("[data-key]");
      if (!t) return;
      // rings can overlap where numbers are printed close together: a tap on
      // a ring picks the ring whose centre is nearest the tap, not the one drawn last
      if (t.classList.contains("pp-dring") && svg.getScreenCTM) {
        var m = svg.getScreenCTM().inverse(), pt = svg.createSVGPoint();
        pt.x = ev.clientX; pt.y = ev.clientY; pt = pt.matrixTransform(m);
        var best = null, bd = Infinity;
        Array.prototype.forEach.call(rings, function (r) {
          var dx = +r.getAttribute("cx") - pt.x, dy = +r.getAttribute("cy") - pt.y, rr = +r.getAttribute("r") || 0, dd = dx * dx + dy * dy;
          if (dd <= rr * rr * 1.2 && dd < bd) { bd = dd; best = r; }
        });
        if (best) t = best;
      }
      var k = t.getAttribute("data-key"), i = rowForKey(k);
      if (i >= 0) { select(i, true); return; }
      // a key on the drawing that the machine-read list is missing: light it up and say so
      setHover(k, t);
      var chip = $("pp-dchip");
      if (chip) {
        chip.hidden = false; $("pp-chip-k").textContent = k; $("pp-chip-pn").textContent = "";
        var gap = t.getAttribute("data-gap");
        $("pp-chip-t").textContent = gap === "not_listed" ? "The book's list has no line for this number"
          : gap ? "Its list page is not in this scan of the book" : "Not in the parts list yet";
      }
    });
    svg.addEventListener("pointerover", function (ev) {
      if (ev.pointerType === "touch") return; // touch: tap selects, no hover
      var t = ev.target.closest && ev.target.closest(".pp-dhit, .pp-dring");
      setHover(t ? t.getAttribute("data-key") : null, t);
    });
    svg.addEventListener("pointerleave", function () { setHover(null); });

    st.addEventListener("keydown", function (ev) {
      if (ev.target !== st) return;
      if (ev.key === "+" || ev.key === "=") { zoomAt(1.5); ev.preventDefault(); }
      else if (ev.key === "-") { zoomAt(1 / 1.5); ev.preventDefault(); }
      else if (ev.key === "0") { setCam(1, OX + VW / 2, VH / 2, true); ev.preventDefault(); }
      else if (ev.key.indexOf("Arrow") === 0) {
        var d = 60 * toView(0, 0).k / c.s;
        setCam(c.s, c.cx + (ev.key === "ArrowRight" ? d : ev.key === "ArrowLeft" ? -d : 0),
          c.cy + (ev.key === "ArrowDown" ? d : ev.key === "ArrowUp" ? -d : 0), false);
        ev.preventDefault();
      }
    });
    st.querySelectorAll("[data-dact]").forEach(function (b) {
      b.addEventListener("click", function () {
        var a = b.getAttribute("data-dact");
        if (a === "zoomin") zoomAt(1.5);
        else if (a === "zoomout") zoomAt(1 / 1.5);
        else if (a === "full") setFull(!st.classList.contains("pp-full"));
        else setCam(1, OX + VW / 2, VH / 2, true);
      });
    });

    // Full screen: the browser's own where it has one (not iPhone), else the drawing fills the window
    var fullBtn = st.querySelector('[data-dact="full"]');
    function markFull(on) {
      st.classList.toggle("pp-full", on);
      document.documentElement.classList.toggle("pp-noscroll", on);
      if (fullBtn) { fullBtn.setAttribute("aria-pressed", String(on)); fullBtn.setAttribute("aria-label", on ? "Leave full screen" : "Full screen"); }
      placeTip();
    }
    function setFull(on) {
      var fs = document.fullscreenElement || document.webkitFullscreenElement;
      if (on) {
        markFull(true);
        var req = st.requestFullscreen || st.webkitRequestFullscreen;
        if (req) { try { var pr = req.call(st); if (pr && pr.catch) pr.catch(function () {}); } catch (e) { /* the window view stays */ } }
      } else {
        if (fs) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
        markFull(false);
      }
    }
    ["fullscreenchange", "webkitfullscreenchange"].forEach(function (evn) {
      document.addEventListener(evn, function () { if (!(document.fullscreenElement || document.webkitFullscreenElement) && st.classList.contains("pp-full")) markFull(false); });
    });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && st.classList.contains("pp-full")) setFull(false); });

    // Traced / Original: crossfade in the same camera, so zoom and position stay
    var segs = st.querySelectorAll("[data-view]"), cap = $("pp-stage-cap"), capTraced = cap ? cap.textContent : "";
    function setView(v) {
      svg.classList.toggle("pp-show-scan", v === "scan");
      for (var i = 0; i < segs.length; i++) segs[i].setAttribute("aria-pressed", String(segs[i].getAttribute("data-view") === v));
      if (cap) {
        var pdf = P[cur].pdf || D.pdf, pg = pageImg(pdf);
        cap.textContent = v === "scan" ? "Original page " + pg.label + (pg.label.indexOf("PDF") === 0 ? "" : " (PDF " + pdf + ")") + ", turned upright. Same position and zoom as the tracing." : capTraced;
      }
    }
    for (var si = 0; si < segs.length; si++) segs[si].addEventListener("click", function () { setView(this.getAttribute("data-view")); });

    // one drawing at a time: the view box covers only the current drawing
    var pbtns = st.querySelectorAll("[data-dpage]");
    function showPage(i, anim) {
      cur = i; OX = P[i].x; VW = P[i].w; VH = P[i].h;
      svg.setAttribute("viewBox", OX + " 0 " + VW + " " + VH);
      svg.style.aspectRatio = VW + " / " + VH;
      for (var b = 0; b < pbtns.length; b++) pbtns[b].setAttribute("aria-pressed", String(+pbtns[b].getAttribute("data-dpage") === i));
      if (svg.classList.contains("pp-show-scan")) setView("scan"); // caption names the page in view
      setCam(1, OX + VW / 2, VH / 2, anim);
    }
    for (var pb = 0; pb < pbtns.length; pb++) pbtns[pb].addEventListener("click", function () { showPage(+this.getAttribute("data-dpage"), false); });
    if (P.length > 1) { $("pp-dpages").hidden = false; showPage(0, false); }

    svg.classList.add("pp-live");
    $("pp-dbar").hidden = false;
    $("pp-dchip").hidden = false;
    $("pp-chip-k").textContent = "Illustration";
    $("pp-chip-t").textContent = "Pick a part on the drawing or in the list";
    apply(false);
    return {
      select: function (k, doFly) { selKey = k === null || k === undefined ? null : String(k); paint(); if (doFly && selKey !== null) fly(selKey); },
      hover: setHover,
      has: function (k) { return !!labelOf(k) || !!D.boxes[String(k)]; },
      showScan: function (pdf) {
        for (var i = 0; i < P.length; i++) if (P[i].pdf === pdf && i !== cur) showPage(i, false);
        setView("scan");
      }
    };
  }

  /* ---- part card ------------------------------------------------------------------ */
  // Only a row still in doubt says so. Who checked a row stays in the data.
  var DOUBT = { part_no_differs: "the part number", bad_shape: "the part number", qty_differs: "the quantity", applicability_differs: "the chassis or engine range" };
  function confText(r) {
    if (r.conf !== "check") return "Check the original page before ordering.";
    var what = (r.why || []).map(function (w) { return DOUBT[w]; }).filter(function (w, i, all) { return w && all.indexOf(w) === i; });
    return "This line is hard to read or printed unusually. Check it against the page before ordering" + (what.length ? ", above all " + what.join(" and ") : "") + ".";
  }
  function pageImg(pdf) {
    for (var i = 0; i < data.pages.length; i++) if (data.pages[i].pdf === pdf) return data.pages[i];
    return { img: "scans/page-" + ("00" + pdf).slice(-3) + ".png", label: "PDF " + pdf, pdf: pdf };
  }
  function renderCard(i) {
    var r = data.rows[i];
    $("pp-part-empty").hidden = true;
    $("pp-part-body").hidden = false;
    var onDrawing = drawing ? drawing.has(r.key) : !!(data.markers && data.markers.length);
    $("pp-part-k").textContent = r.key !== null && r.key !== undefined ? "Key " + r.key + (onDrawing ? " on the drawing" : "") : "No key number";
    $("pp-part-d").textContent = r.d || "(description not read)";
    $("pp-part-pn").textContent = (r.mk || "") + (r.pn || "");
    var badges = $("pp-part-badges");
    badges.textContent = "";
    var f = fitAt(i), why = $("pp-part-why");
    why.textContent = f ? f.why : ""; why.hidden = !(f && f.why);
    if (f) { var fb = el("span"); setBadge(fb, f); badges.appendChild(fb); }
    renderGuide(i);
    (r.oc || []).forEach(function (o) { badges.appendChild(el("span", "pp-fit pp-fit-info", "Option " + o)); });
    if (r.conf === "check") badges.appendChild(el("span", "pp-conf pp-conf-check", "Check against the page"));
    $("pp-part-q").textContent = r.q || "–";
    $("pp-part-tm").textContent = r.tm || "–";
    $("pp-part-a").textContent = r.a || "No limit printed";
    $("pp-part-mis").textContent = r.mis || "";
    $("pp-part-mis").hidden = !r.mis;
    // only where the groups were checked by hand (the brakes): the machine's groups mix different parts
    var vars = data.rows.map(function (x, j) { return [x, j]; }).filter(function (xj) { return data.history && r.pos && xj[0].pos === r.pos && xj[1] !== i; });
    var vl = $("pp-part-varlist");
    vl.textContent = "";
    vars.forEach(function (xj) {
      var x = xj[0], row = el("div", "pp-var"), left = el("div");
      var b = el("button", "pp-var-pn pp-num", (x.mk || "") + x.pn);
      b.type = "button";
      b.addEventListener("click", function () { select(xj[1], true); });
      left.appendChild(b);
      left.appendChild(el("div", "pp-muted", (x.d || "") + (x.a ? ". " + x.a.replace(/\n/g, "; ") : "")));
      row.appendChild(left);
      var vf = fitAt(xj[1]);
      if (vf) { var vb = el("span"); setBadge(vb, vf); row.appendChild(vb); }
      vl.appendChild(row);
    });
    $("pp-part-vars").hidden = vars.length === 0;
    var pg = pageImg(r.pdf);
    $("pp-part-img").src = pg.img;
    $("pp-part-img").alt = "Page " + (r.pp || "PDF " + r.pdf);
    $("pp-part-src").textContent = data.book ? "Source: page " + (r.pp || r.pdf) + ", " + data.book
      : "Source: page " + (r.pp || "PDF " + r.pdf) + " (PDF " + r.pdf + "), August 1963 parts list";
    $("pp-part-conf").textContent = confText(r);
    $("pp-chip-k").textContent = r.key !== null && r.key !== undefined ? "Key " + r.key : "No key";
    $("pp-chip-t").textContent = r.d || "(description not read)";
    $("pp-chip-pn").textContent = (r.mk || "") + (r.pn || "");
    renderHistory(r);
  }

  /* ---- "For your bus" (brakes so far): the answer comes from src/assets/guide.js ------ */
  var typedKind = "", guideOpen = { set: false, kinds: false };
  function measured() { var b = savedBus(); return b ? (b.brk || "") : typedKind; }
  function setMeasured(id) {
    var b = savedBus();
    if (!b) { typedKind = id; return; }
    var G = window.OACDPGarage, g = G.load();
    g.buses.forEach(function (x) { if (x.id === b.id) x.brk = id; });
    G.save(g);
  }
  function partRef(r) {                       // a part number that opens its line, here or on another drawing
    var j = rowIn([r.id]), a;
    if (j >= 0) { a = el("button", "pp-var-pn pp-num", r.pn); a.type = "button"; a.addEventListener("click", function () { select(j, true); }); }
    else { a = el("a", "pp-var-pn pp-num", r.pn); a.href = r.slug + ".html#row-" + r.id; }
    return a;
  }
  function say(p, parts) { parts.forEach(function (x) { p.appendChild(typeof x === "string" ? document.createTextNode(x) : x); }); return p; }
  function list(nodes, last) { var out = []; nodes.forEach(function (n, i) { if (i) out.push(i === nodes.length - 1 ? " " + last + " " : ", "); out.push(n); }); return out; }
  function fold(key, title) {
    var d = el("details", "pp-guide-more"); d.open = guideOpen[key]; d.appendChild(el("summary", null, title));
    d.addEventListener("toggle", function () { guideOpen[key] = d.open; });
    return d;
  }
  function renderGuide(i) {
    var box = $("pp-guide"), g = data.guide, r = data.rows[i], GD = window.OACDPGuide;
    if (!box) return;
    box.textContent = ""; box.hidden = !(g && GD.covers(g, r));
    if (box.hidden) return;
    var b = savedBus(), bus = b && b.name ? b.name : "Your bus", inText = b && b.name ? b.name : "your bus";
    var A = GD.answer(g, data.rows, i, me, measured()), name = r.d.split("\n")[0].replace(/,$/, ""), head = el("p", "pp-guide-head"), text = el("p"), k = A.kinds[0], size = g.measure.sizes;
    function mm(x) { return size[x.id] + "\u00a0mm"; }
    box.appendChild(el("h3", null, A.state === "nobus" ? "Which one does your bus take?" : "For " + inText));
    box.appendChild(head); box.appendChild(text);
    if (A.state === "nobus") {
      head.textContent = "VW fitted three kinds of brakes to the split-window bus, and the parts don’t mix.";
      text.textContent = "Add your chassis number at the top of the page for a plain answer, or measure what’s on the bus now.";
    } else if (A.state === "measure") {
      head.textContent = "Measure before you buy this one.";
      say(text, [(b && b.plate ? "Your plate doesn’t settle it. " : "The chassis number alone doesn’t settle it. ") + bus + " was built while VW fitted both " + A.kinds.map(function (x) { return x.name; }).join(" and ") + ". A ruler tells them apart:"]);
      var ul = el("ul", "pp-guide-opts");
      A.options.forEach(function (o) {
        ul.appendChild(say(el("li"), [el("b", null, mm(o.kind) + " lining: ")].concat(o.parts.length ? list(o.parts.map(partRef), "or") : ["no part of this name"])));
      });
      box.appendChild(ul);
    } else {
      var o = A.options[0], others = o.parts.filter(function (x) { return x.id !== r.id; });
      if (o.self) head.textContent = A.state === "measured" ? "Yes, this is the one for the brakes you measured." : "Yes, this is the one.";
      else if (o.parts.length) say(head, [A.state === "measured" ? "For the brakes you measured, buy " : bus + " takes "].concat(list(o.parts.map(partRef), "or"), [" instead."]));
      else head.textContent = "VW lists no part of this name for " + k.name + ".";
      text.textContent = A.state === "measured" ? "You measured a " + mm(k) + " " + g.measure.what + ". That means " + k.name + ": " + k.about + "." +
          (A.swapped ? " " + bus + " left the factory with " + A.built.map(function (x) { return x.name; }).join(" or ") + ", so someone has changed them. Buy to match what’s on it now, and check all four wheels." : "") :
        bus + " was built with " + k.name + ": " + k.about + ".";
      if (o.self && others.length) box.appendChild(say(el("p"), ["VW also lists "].concat(list(others.map(partRef), "and"), [". Compare the descriptions: they differ in make or size."])));
    }

    // what was measured on the bus outranks what the factory fitted
    if (A.state === "measured" && $("pp-part-badges").firstChild) {
      setBadge($("pp-part-badges").firstChild, A.options[0].self ? { cls: "yes", msg: "Fits what you measured" } : { cls: "no", msg: "Not for what you measured" });
      $("pp-part-why").hidden = true;
    }

    // the ruler
    var m = el("div", "pp-guide-measure");
    m.appendChild(el("h4", null, A.state === "sure" ? "Check before you buy" : "How to measure"));
    say(m.appendChild(el("p")), [g.measure.how + (A.state === "sure" ? " " + mm(k) + " means the original brakes are still there. Anything else, and someone has fitted other brakes." : "")]);
    var q = el("div", "pp-guide-sizes"); q.setAttribute("role", "group"); q.setAttribute("aria-label", "What did you measure?");
    q.appendChild(el("span", null, "I measured"));
    g.kinds.forEach(function (x) {
      var on = measured() === x.id, btn = el("button", "pp-guide-size pp-num", mm(x)); btn.type = "button"; btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.addEventListener("click", function () { setMeasured(on ? "" : x.id); renderCard(i); var f = $("pp-guide").querySelectorAll(".pp-guide-size")[g.kinds.indexOf(x)]; if (f) f.focus(); });
      q.appendChild(btn);
    });
    m.appendChild(q); box.appendChild(m);

    // the set that goes with it
    var which = k || kindOf(g, measured());
    if (which && A.state !== "measure") {
      var s = GD.set(g, which, me), d = fold("set", "The whole set: " + which.name), dl = el("ul", "pp-guide-set");
      d.appendChild(el("p", null, "VW fitted these together. Go by the part numbers and don’t mix in parts from another kind."));
      s.forEach(function (it) {
        var li = el("li"); li.appendChild(el("b", null, it.label));
        it.parts.forEach(function (x) {
          var line = el("div"); line.appendChild(partRef(x));
          line.appendChild(el("span", "pp-muted", " × " + x.q + (it.parts.length > 1 && x.a ? ", " + x.a.replace(/\n/g, "; ") : ""))); li.appendChild(line);
        });
        if (it.note) li.appendChild(el("div", "pp-muted", it.note));
        dl.appendChild(li);
      });
      d.appendChild(dl); box.appendChild(d);
    }

    // all three side by side, and where it comes from
    var t = fold("kinds", "How to tell the three kinds apart"), tb = el("table", "pp-guide-table"), tr = el("tr");
    ["", "Front lining", "Rear lining", "Drum, inside"].forEach(function (x) { var th = el("th", null, x); th.scope = "col"; tr.appendChild(th); });
    tb.appendChild(tr);
    g.kinds.forEach(function (x) {
      var row = el("tr", A.kinds.indexOf(x) >= 0 && A.state !== "nobus" ? "pp-guide-mine" : ""), th = el("th"); th.scope = "row";
      th.appendChild(el("span", null, x.name.charAt(0).toUpperCase() + x.name.slice(1))); th.appendChild(el("span", "pp-muted", x.when)); row.appendChild(th);
      [x.sizes.front, x.sizes.rear, x.sizes.drum].forEach(function (v) { row.appendChild(el("td", "pp-num", v.replace(" ", "\u00a0"))); });
      tb.appendChild(row);
    });
    t.appendChild(tb);
    g.kinds.forEach(function (x) { if (x.came) say(t.appendChild(el("p")), [x.came.text + " ("].concat(x.came.pages.map(function (p, n) { var a = el("a", null, "pg " + p[0].replace(" ", "")); a.href = "../" + p[1]; return n ? say(el("span"), [", ", a]) : a; }), [")"])); });
    if (which && which.wear) t.appendChild(el("p", null, (which.wear.lining ? "VW’s wear limits for " + which.name + ": lining " + which.wear.lining + " thick, drum " + which.wear.drum + " across the inside." : which.wear.drum)));
    var src = el("a", null, "Without Guesswork 1969, page " + g.measure.page); src.href = "../" + g.measure.link;
    say(t.appendChild(el("p", "pp-muted")), ["Sizes and wear limits: ", src, ". Part numbers: August 1963 parts list."]);
    box.appendChild(t);
    box.appendChild(el("p", "pp-guide-care", g.care));
  }
  function kindOf(g, id) { return g.kinds.filter(function (x) { return x.id === id; })[0] || null; }

  /* ---- "History of this part". Two kinds of data: the brakes (Illustration 32 and
     Bildtafel 20) from scripts/parts/history.rb, with VW's Progressive Refinements;
     every other drawing from src/_plugins/parts_history.rb (data.hist). ---- */
  var BOOKS = { "5054": "1950–54 book", "5867": "1958–67 book", "1963": "August 1963 book" };
  // A version that is a line on this page gets that line's own answer
  function lineFit(j) {
    var f = fitAt(j);
    return f && (f.cls === "no" ? null : f.cls === "yes" && /no limit/.test(f.msg) ? { cls: "info", msg: "No chassis limit printed" } : f);
  }
  function histFit(v, c) {
    if (!c || c.seq === undefined) return null;
    var rs = [];
    v.sources.forEach(function (s) { (s.ranges || []).forEach(function (x) { rs.push(x); }); });
    var bounded = rs.filter(function (x) { return x.fs !== null && x.fs !== undefined || x.ts !== null && x.ts !== undefined; });
    if (v.only_5054 && !bounded.length) return null; // its "when" line says so
    if (rs.some(function (x) { return x.f9; }) && !bounded.length) return { cls: "info", msg: "Check the printed range" };
    if (!bounded.length) return { cls: "info", msg: "No chassis limit printed" };
    var ok = bounded.some(function (x) {
      var f = x.fs === undefined ? null : x.fs, t = x.ts === undefined ? null : x.ts;
      return (f === null || c.seq >= f) && (t === null || c.seq <= t);
    });
    return ok ? { cls: "yes", msg: "Fits your bus" } : null;
  }
  function srcLink(s, books) {
    var label, a;
    // a row on the other book's page (Illustration 32 and Bildtafel 20 share one history)
    if (s.href && s.href.split(".")[0] !== pageSlug) {
      a = el("a", "pp-hist-src", BOOKS[s.book] + ", page " + (s.page || s.scan));
      a.href = s.href;
      return a;
    }
    if (s.href && s.book === "5054") return pageBtn(BOOKS[s.book] + ", page " + s.scan, s.scan, String(s.scan));
    if (s.book === "1963") {
      a = el("button", "pp-linkbtn pp-hist-src", BOOKS[s.book] + ", page " + s.page);
      a.type = "button";
      a.addEventListener("click", function () { openPageBox(s.pdf, s.page); });
      return a;
    }
    label = BOOKS[s.book] + (s.book === "5867" ? ", scan " + s.scan + (s.side === "L" ? " left" : s.side === "R" ? " right" : "") : ", page " + s.scan);
    a = el("a", "pp-hist-src", label);
    var tpl = books[s.book] && books[s.book].link;
    a.href = /^https?:/.test(tpl) ? tpl.replace("%d", s.scan) : "../" + tpl.replace("%d", s.scan);
    return a;
  }
  function aboutText(from, to) {
    return " (" + (from && to ? "about " + from + " to " + to : from ? "from about " + from : "until about " + to) + ")";
  }
  var pageSlug = (location.pathname.split("/").pop() || "").replace(/\.html$/, "");
  function pageBtn(label, pdf, name) {
    var a = el("button", "pp-linkbtn pp-hist-src", label);
    a.type = "button";
    a.addEventListener("click", function () { openPageBox(pdf, name); });
    return a;
  }
  // Does a version's printed chassis limit include this bus? r: [[from, to], ...] in
  // the order the buses were built; nothing is said without a printed limit.
  function hist2Fit(v, c) {
    if (!c || c.seq === undefined) return null;
    // an option part didn't exist before VW introduced it
    var start = v.opt && v.chg && v.chg.since ? +v.chg.since.chassis.replace(/\D/g, "") : 0;
    if (start && c.seq < start) return null;
    if (v.r && v.opt) return v.r.some(function (x) { return (x[0] === null || c.seq >= x[0]) && (x[1] === null || c.seq <= x[1]); }) ? { cls: "info", msg: "Only with option " + v.opt } : null;
    if (v.r) return v.r.some(function (x) { return (x[0] === null || c.seq >= x[0]) && (x[1] === null || c.seq <= x[1]); }) ? { cls: "yes", msg: "Fits your bus" } : null;
    if (v.eng) return { cls: "info", msg: "Check: by engine number" };
    return v.barn ? null : { cls: "info", msg: "No chassis limit printed" };
  }
  // "What changed": from VW's Progressive Refinements (data/parts/history/changes.yml)
  function firm(n) { return n.replace(/ /g, "\u00a0").replace("-", "\u2011"); } // stays on one line
  function changesBlock(c) {
    var box = el("div", "pp-chg"), ul = el("ul");
    box.appendChild(el("p", "pp-chg-h", "What changed"));
    if (c.since) box.appendChild(el("p", "pp-chg-when pp-num", c.since.date + ", from chassis " + firm(c.since.chassis)));
    if (c.note) box.appendChild(el("p", "pp-chg-note", c.note));
    c.changes.forEach(function (x) {
      var li = el("li");
      if (x.what) li.appendChild(el("b", null, x.what + ": "));
      li.appendChild(document.createTextNode(x.now + (x.was ? ", was " + x.was : "") + " "));
      if (x.date) li.appendChild(el("span", "pp-chg-date pp-num", x.date + ", from chassis " + firm(x.chassis) + " "));
      var a = el("a", "pp-chg-src", "(pg " + x.page.replace(" ", "") + ")");
      a.href = "../" + x.link;
      a.setAttribute("aria-label", "pg " + x.page.replace(" ", "") + ", Progressive Refinements");
      li.appendChild(a);
      ul.appendChild(li);
    });
    box.appendChild(ul);
    if (c.check) { var k = el("p", "pp-chg-check"); k.appendChild(el("b", null, "Check first: ")); k.appendChild(document.createTextNode(c.check)); box.appendChild(k); }
    return box;
  }
  function rowIn(ids) { for (var j = 0; j < data.rows.length; j++) if (ids.indexOf(data.rows[j].id) >= 0) return j; return -1; }
  function renderHist2(r, H, box) {
    box.hidden = false;
    var c = chassis && chassis.seq !== undefined ? chassis : null, vs = H.versions;
    var fits = c ? vs.filter(function (v) { var j = rowIn(v.s.map(function (s) { return s.id; })), f = j >= 0 && data.era !== "barndoor" ? lineFit(j) : hist2Fit(v, c); return f && f.cls === "yes"; }).length : 0;
    $("pp-hist-intro").textContent = (vs.length === 1 ? (H.told ? "The parts list gives one number for this part. " : "VW kept the same number in both books. ") : "The numbers VW's parts books list for this part. Where a limit is printed, the earliest comes first. ") +
      (vs.length === 1 ? "" : c ? (fits === 1 ? "The one whose printed limit includes your chassis number is marked." : fits ? "Those whose printed limits include your chassis number are marked." :
        "No printed limit includes your chassis number, so the books don't say which one fits.") :
        "");
    $("pp-hist-addbus").hidden = !!c || vs.length === 1;
    $("pp-hist-foot").textContent = $("pp-hist-foot").getAttribute(H.told ? "data-told" : "data-books");
    $("pp-hist-notes").textContent = "";
    var list = $("pp-hist-list");
    list.textContent = "";
    vs.forEach(function (v) {
      var li = el("li", "pp-hist-v"), head = el("div", "pp-hist-head"), here = -1, away = null, pn;
      var ids = v.s.map(function (s) { return s.id; }), mine = ids.indexOf(r.id) >= 0;
      for (var j = 0; j < data.rows.length; j++) if (ids.indexOf(data.rows[j].id) >= 0) { here = j; break; }
      if (here < 0) away = v.s[0];
      if (mine) pn = el("span", "pp-var-pn pp-num", v.pn);
      else if (here >= 0) { pn = el("button", "pp-var-pn pp-num", v.pn); pn.type = "button"; pn.addEventListener("click", function () { select(here, true); }); }
      else { pn = el("a", "pp-var-pn pp-num", v.pn); pn.href = away.slug + ".html#row-" + away.id; }
      head.appendChild(pn);
      head.appendChild(el("span", "pp-hist-d", v.d || ""));
      if (mine) head.appendChild(el("span", "pp-fit pp-fit-info", "This row"));
      var f = here >= 0 && data.era !== "barndoor" ? c && lineFit(here) : hist2Fit(v, c);
      if (f) { var fb = el("span"); setBadge(fb, f); head.appendChild(fb); }
      if (f && f.cls === "yes") li.classList.add("pp-hist-fits");
      li.appendChild(head);
      var said = [], tms = [];
      v.s.forEach(function (s) {
        if (s.a && said.indexOf(s.a) < 0) said.push(s.a);
        var t = s.tm && (s.b === "b" ? s.tm + " only" : /^2\d\d/.test(s.tm) ? "Models " + s.tm : s.tm);
        if (t && tms.indexOf(t) < 0) tms.push(t);
      });
      var when = said.length ? said.join(" · ") : v.barn ? "In the 1950–54 book, no limit printed" : "No limit printed";
      if (v.from || v.to) when += aboutText(v.from, v.to);
      li.appendChild(el("div", "pp-hist-when pp-num", when));
      if (tms.length) li.appendChild(el("div", "pp-hist-when pp-num", tms.join(" · ")));
      if (v.chg) li.appendChild(changesBlock(v.chg));
      var srcs = el("div", "pp-hist-srcs"), notes = [], seen = [];
      v.s.forEach(function (s) {
        var label = (s.b === "b" ? BOOKS["5054"] : BOOKS["1963"]) + ", page " + s.pg, a;
        if (seen.indexOf(label) < 0) {
          seen.push(label);
          if ((s.b === "b") === (data.era === "barndoor")) a = pageBtn(label, s.pdf, s.pg);
          else { a = el("a", "pp-hist-src", label); a.href = s.slug + ".html#row-" + s.id; }
          srcs.appendChild(a);
        }
        var note = [];
        if (s.pn.replace(/\s/g, "").toUpperCase() !== v.pn.replace(/\s/g, "").toUpperCase()) note.push(s.pn);
        if (s.d && s.d !== v.d && s.b !== v.s[v.s.length - 1].b) note.push(s.d);
        if (note.length) notes.push(["pp-hist-as", "Printed there: " + note.join(", ")]);
        if (s.how) notes.push(["pp-hist-sugg", s.sug ? "Suggested link, not verified: " + s.how : s.how]);
      });
      notes.forEach(function (n) { srcs.appendChild(el("span", n[0], n[1])); });
      li.appendChild(srcs);
      list.appendChild(li);
    });
  }
  function renderHistory(r) {
    var box = $("pp-hist");
    if (!box) return;
    if (r.hist && data.hist && data.hist[r.hist]) { renderHist2(r, data.hist[r.hist], box); return; }
    var H = data.history, P = H && r.pos ? H.positions[r.pos] : null;
    if (!P || !P.versions.length) { box.hidden = true; return; }
    box.hidden = false;
    var c = chassis && chassis.seq !== undefined ? chassis : null;
    var intro = $("pp-hist-intro"), add = $("pp-hist-addbus");
    var fits = c ? P.versions.filter(function (v) {
      for (var j = 0; j < data.rows.length; j++) if (data.rows[j].pnn === v.pnn && data.rows[j].pos === r.pos) break;
      var f = j < data.rows.length && data.era !== "barndoor" ? lineFit(j) : histFit(v, c); return f && f.cls === "yes";
    }) : [];
    if (c) {
      intro.textContent = "Every version listed for this place on the bus, earliest first. " +
        (fits.length ? "The one whose printed range includes your chassis number is marked." :
          "None has a printed range that includes your chassis number, so the books don't say which one fits.");
      add.hidden = true;
    } else {
      intro.textContent = "Every version listed for this place on the bus, earliest first, with the changes VW recorded in between.";
      add.hidden = false;
    }
    var list = $("pp-hist-list");
    list.textContent = "";
    P.versions.forEach(function (v) {
      var li = el("li", "pp-hist-v");
      var head = el("div", "pp-hist-head");
      var here = -1;
      for (var j = 0; j < data.rows.length; j++) if (data.rows[j].pnn === v.pnn && data.rows[j].pos === r.pos) { here = j; break; }
      var pn;
      if (here >= 0) { pn = el("button", "pp-var-pn pp-num", v.pn); pn.type = "button"; pn.addEventListener("click", function () { select(here, true); }); }
      else pn = el("span", "pp-var-pn pp-num", v.pn);
      head.appendChild(pn);
      head.appendChild(el("span", "pp-hist-d", v.d || ""));
      if (r.pnn === v.pnn) head.appendChild(el("span", "pp-fit pp-fit-info", "This row"));
      var f = here >= 0 && data.era !== "barndoor" ? c && lineFit(here) : histFit(v, c);
      if (f) { var fb = el("span"); setBadge(fb, f); head.appendChild(fb); }
      if (f && f.cls === "yes") li.classList.add("pp-hist-fits");
      li.appendChild(head);
      // when: the range as printed, then the approximate dates
      var printed = [];
      v.sources.forEach(function (s) { if (s.a && printed.indexOf(s.a) < 0) printed.push(s.a); });
      var when = printed.length ? printed.join(" · ") : (v.only_5054 ? "In the 1950–54 book (no chassis range printed)" : "No chassis limit printed");
      if (v.about_from || v.about_to) when += aboutText(v.about_from, v.about_to);
      else if (v.before_table) when += " (before 1954: no month-end numbers for 1949–53)";
      li.appendChild(el("div", "pp-hist-when pp-num", when));
      var srcs = el("div", "pp-hist-srcs");
      v.sources.forEach(function (s) {
        srcs.appendChild(srcLink(s, H.books));
        var asP = [];
        if (s.printed && s.printed.replace(/\s/g, "").toUpperCase() !== v.pn.replace(/\s/g, "").toUpperCase()) asP.push(s.printed);
        if (s.d && s.d !== v.d) asP.push(s.d);
        if (asP.length) srcs.appendChild(el("span", "pp-hist-as", "Printed there: " + asP.join(", ")));
        if (s.suggested) srcs.appendChild(el("span", "pp-hist-sugg", "Suggested link, not verified: " + s.how));
        else if (s.how && s.how !== "same part number") srcs.appendChild(el("span", "pp-hist-sugg", s.how));
      });
      li.appendChild(srcs);
      list.appendChild(li);
    });
    var notes = $("pp-hist-notes");
    notes.textContent = "";
    (P.notes || []).forEach(function (n) { notes.appendChild(el("li", "pp-muted", n)); });
    var rw = $("pp-hist-refwrap");
    if (rw) rw.hidden = true;
    var vItems = list.querySelectorAll(".pp-hist-v");
    P.refinements.forEach(function (e) {
      var li = el("li", "pp-hist-ref");
      var top = el("div", "pp-hist-head");
      top.appendChild(el("span", "pp-hist-tag", "Refinement"));
      top.appendChild(el("span", "pp-num pp-hist-date", e.dates.join(" / ") + " · chassis " + e.chassis.join(", ") + (e.about ? " (about " + e.about + ")" : "")));
      li.appendChild(top);
      li.appendChild(el("div", "pp-hist-rh", e.heading));
      (e.text || []).forEach(function (t) { li.appendChild(el("div", "pp-hist-rt", t)); });
      var meta = el("div", "pp-hist-srcs");
      var a = el("a", "pp-hist-src", e.book + ", page " + e.page);
      a.href = "../" + e.link;
      meta.appendChild(a);
      if ((e.ends && e.ends.length) || (e.starts && e.starts.length)) {
        var parts = [];
        if (e.ends && e.ends.length) parts.push(e.ends.join(", ") + " end" + (e.ends.length === 1 ? "s" : ""));
        if (e.starts && e.starts.length) parts.push(e.starts.join(", ") + " start" + (e.starts.length === 1 ? "s" : ""));
        meta.appendChild(el("span", "pp-hist-same", "At this chassis number the parts books say " + parts.join(" and ") + "."));
      }
      meta.appendChild(el("span", "pp-hist-sugg", "Suggested link, not verified: " + e.evidence));
      if (c && e.seqs && e.seqs.length) {
        var before = e.seqs.filter(function (x) { return x <= c.seq; }).length;
        meta.appendChild(el("span", "pp-fit pp-fit-info", before === e.seqs.length ? "Before your bus" : before === 0 ? "After your bus" :
          "Your bus is between this entry's chassis numbers"));
      }
      li.appendChild(meta);
      // placed by chassis number: before the first version that starts at or after it
      var at = null;
      if (e.seq) for (var q = 0; q < P.versions.length; q++) { var fs = P.versions[q].fs; if (fs !== null && fs !== undefined && fs >= e.seq) { at = vItems[q]; break; } }
      if (at) list.insertBefore(li, at); else list.appendChild(li);
    });
  }
  var addBus = $("pp-hist-addbus");
  if (addBus) addBus.addEventListener("click", function () {
    var inp = $("pp-chassis");
    if (inp) { inp.scrollIntoView({ block: "center" }); inp.focus(); }
  });
  function select(i, focusDrawing) {
    selected = i;
    var rows = document.querySelectorAll(".pp-row[data-i]");
    for (var k = 0; k < rows.length; k++) {
      var on = +rows[k].getAttribute("data-i") === i;
      rows[k].classList.toggle("pp-on", on);
      rows[k].setAttribute("aria-pressed", String(on));
    }
    renderCard(i);
    // bring the row into view inside the parts list (the list scrolls on its own,
    // so the drawing stays where it is)
    var rowOn = document.querySelector('.pp-row[data-i="' + i + '"]'), box = rowOn && rowOn.closest(".pp-table-scroll");
    if (box && box.scrollHeight > box.clientHeight) {
      var rb = rowOn.getBoundingClientRect(), bb = box.getBoundingClientRect();
      if (rb.top < bb.top + 40 || rb.bottom > bb.bottom) box.scrollTo({ top: box.scrollTop + (rb.top - bb.top) - box.clientHeight / 2 + rb.height / 2, behavior: "smooth" });
    } else if (rowOn && focusDrawing === true && rowOn.getBoundingClientRect().bottom < 0) {
      rowOn.scrollIntoView({ block: "nearest" });
    }
    var r = data.rows[i];
    try { history.replaceState(null, "", "#row-" + r.id); } catch (e) { /* file:// or sandbox */ }
    if (drawing) drawing.select(r.key, focusDrawing);
    if (stage && focusDrawing) {
      var m = (data.markers || []).filter(function (x) { return String(x.key) === String(r.key); })[0];
      if (m) {
        for (var p = 0; p < data.pages.length; p++) if (data.pages[p].pdf === m.pdf && p !== view.page) { showPage(p, true); break; }
        highlightMarkers();
        focusOn(m.x, m.y);
      } else { highlightMarkers(); }
    }
  }
  if (data) {
    document.querySelectorAll(".pp-row[data-i]").forEach(function (b) {
      b.addEventListener("click", function () { select(+b.getAttribute("data-i"), true); });
      if (drawing) {
        // hovering or focusing a row does the same in the drawing
        var on = function () { drawing.hover(data.rows[+b.getAttribute("data-i")].key); };
        var off = function () { drawing.hover(null); };
        b.addEventListener("mouseenter", on);
        b.addEventListener("mouseleave", off);
        b.addEventListener("focus", on);
        b.addEventListener("blur", off);
      }
    });
    var h = decodeURIComponent((location.hash || "").replace(/^#row-/, ""));
    if (h) for (var i = 0; i < data.rows.length; i++) if (data.rows[i].id === h) {
      select(i, true);
      var rowEl = document.getElementById("row-" + h);
      if (rowEl) rowEl.scrollIntoView({ block: "center" });
      break;
    }
  }

  /* ---- lightbox ------------------------------------------------------------------- */
  var lb = $("pp-lightbox"), lastFocus = null;
  // the pages to step through: every scanned page of the book (book-pages.json),
  // or this illustration's own pages when that list can't be loaded
  var book = null, lbPdf = null;
  function bookPages() {
    if (book) return Promise.resolve(book);
    return fetch(data.book_pages || "book-pages.json").then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { book = j; return book; })
      .catch(function () { book = data.pages.slice().sort(function (a, b) { return a.pdf - b.pdf; }); return book; });
  }
  function navState() {
    var prev = $("pp-lightbox-prev"), next = $("pp-lightbox-next");
    if (!prev) return;
    var at = book ? book.findIndex(function (p) { return p.pdf === lbPdf; }) : -1;
    prev.disabled = !(at > 0); next.disabled = !(at >= 0 && at < book.length - 1);
  }
  function showPageBox(pg) {
    lbPdf = pg.pdf;
    var inner = lb.querySelector(".pp-lightbox-in"); if (inner) inner.scrollTop = 0;
    $("pp-lightbox-img").src = pg.img;
    $("pp-lightbox-img").alt = "Original page " + pg.label;
    $("pp-lightbox-t").textContent = data.book ? "Page " + pg.label + ", " + data.book
      : "Page " + pg.label + " (PDF " + pg.pdf + "), August 1963 parts list";
    navState();
  }
  function stepPage(d) {
    bookPages().then(function (b) {
      var at = b.findIndex(function (p) { return p.pdf === lbPdf; });
      if (at < 0 || !b[at + d]) return;
      showPageBox(b[at + d]);
    });
  }
  function openPageBox(pdf, label) {
    var pg = pageImg(pdf);
    showPageBox({ pdf: pdf, img: pg.img, label: label });
    lastFocus = document.activeElement;
    lb.hidden = false;
    $("pp-lightbox-close").focus();
    bookPages().then(navState);
  }
  function openLightbox() {
    if (selected === null || !lb) return;
    var r = data.rows[selected];
    openPageBox(r.pdf, r.pp || "PDF " + r.pdf);
  }
  if (lb && drawing) {
    // page links under the drawing: the drawing's own page shows the scan in
    // place; list pages open in the lightbox. Without JS they open the PNG.
    document.querySelectorAll("a.pp-tab[data-pdf]").forEach(function (a) {
      a.addEventListener("click", function (ev) {
        var pdf = +a.getAttribute("data-pdf");
        ev.preventDefault();
        if ((data.drawing.pdfs || [data.drawing.pdf]).indexOf(pdf) !== -1) drawing.showScan(pdf);
        else openPageBox(pdf, pageImg(pdf).label);
      });
    });
  }
  function closeLightbox() { if (!lb || lb.hidden) return; lb.hidden = true; if (lastFocus) lastFocus.focus(); }
  if (lb) {
    $("pp-part-thumb").addEventListener("click", openLightbox);
    $("pp-part-open").addEventListener("click", openLightbox);
    $("pp-lightbox-close").addEventListener("click", closeLightbox);
    lb.addEventListener("click", function (ev) { if (ev.target === lb) closeLightbox(); });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") closeLightbox();
      if (lb.hidden) return;
      if (ev.key === "ArrowLeft") stepPage(-1);
      if (ev.key === "ArrowRight") stepPage(1);
    });
    if ($("pp-lightbox-prev")) {
      $("pp-lightbox-prev").addEventListener("click", function () { stepPage(-1); });
      $("pp-lightbox-next").addEventListener("click", function () { stepPage(1); });
      // swipe on a phone
      var sx = null;
      $("pp-lightbox-img").addEventListener("touchstart", function (ev) { sx = ev.touches.length === 1 ? ev.touches[0].clientX : null; }, { passive: true });
      $("pp-lightbox-img").addEventListener("touchend", function (ev) {
        if (sx === null) return;
        var dx = ev.changedTouches[0].clientX - sx; sx = null;
        if (Math.abs(dx) > 50) stepPage(dx < 0 ? 1 : -1);
      });
    }
  }

  /* ---- "report a problem" (needs scripts/parts/preview-server.rb) ------------------- */
  var rep = $("pp-report");
  if (rep && data) {
    var slug = rep.getAttribute("data-illustration"), token = null, scope = "row", lastFocusR = null;
    var reported = {}; // row id -> count
    var getToken = function () {
      if (token) return Promise.resolve(token);
      return fetch("/api/token", { cache: "no-store" }).then(function (r) {
        if (!r.ok) throw new Error("no server");
        return r.json();
      }).then(function (j) { token = j.token; return token; });
    };
    var markReported = function () {
      document.querySelectorAll(".pp-row[data-i]").forEach(function (b) {
        var r = data.rows[+b.getAttribute("data-i")], old = b.querySelector(".pp-reported");
        if (old) old.remove();
        if (reported[r.id]) b.querySelector(".pp-c-d").appendChild(el("span", "pp-reported", "Reported"));
      });
      var n = Object.keys(reported).reduce(function (a, k) { return a + reported[k]; }, 0); // rows + "__page"
      var cnt = $("pp-report-count");
      if (cnt) cnt.textContent = n ? n + " report" + (n > 1 ? "s" : "") + " on this page so far" : "";
      if (selected !== null) {
        var rid = data.rows[selected].id, note = $("pp-row-reported");
        note.hidden = !reported[rid];
        note.textContent = reported[rid] ? "You reported this part (" + reported[rid] + ")" : "";
      }
    };
    fetch("/api/reports?illustration=" + encodeURIComponent(slug), { cache: "no-store" }).then(function (r) {
      return r.ok ? r.json() : { reports: [] };
    }).then(function (j) {
      (j.reports || []).forEach(function (x) { var k = x.row_id || "__page"; reported[k] = (reported[k] || 0) + 1; });
      markReported();
    }).catch(function () { /* plain static server: no reports */ });

    var openReport = function (sc) {
      scope = sc;
      $("pp-report-row-choices").hidden = sc !== "row";
      $("pp-report-row-choices").disabled = sc !== "row";
      $("pp-report-page-choices").hidden = sc !== "page";
      $("pp-report-page-choices").disabled = sc !== "page";
      rep.querySelectorAll("input[name=problem]").forEach(function (i) { i.checked = false; });
      $("pp-report-note").value = "";
      $("pp-report-status").textContent = "";
      var p = pageOf(view.page);
      if (sc === "row") {
        var r = data.rows[selected];
        $("pp-report-h").textContent = "Report a problem with this part";
        $("pp-report-what").textContent = ((r.mk || "") + (r.pn || "(no part number)")) + ", " + (r.d || "") + " (page " + (r.pp || "PDF " + r.pdf) + ")";
      } else {
        $("pp-report-h").textContent = "Report a problem with this page";
        $("pp-report-what").textContent = "Page " + p.label + " (PDF " + p.pdf + ") of " + document.querySelector("h1").textContent;
      }
      lastFocusR = document.activeElement;
      rep.hidden = false;
      rep.querySelector("input[name=problem]:not(:disabled)").focus();
    };
    var closeReport = function () { if (rep.hidden) return; rep.hidden = true; if (lastFocusR) lastFocusR.focus(); };
    $("pp-report-row").addEventListener("click", function () { if (selected !== null) openReport("row"); });
    $("pp-report-page").addEventListener("click", function () { openReport("page"); });
    $("pp-report-close").addEventListener("click", closeReport);
    rep.addEventListener("click", function (ev) { if (ev.target === rep) closeReport(); });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") closeReport(); });
    $("pp-report-form").addEventListener("submit", function (ev) {
      ev.preventDefault();
      var choice = rep.querySelector("input[name=problem]:checked:not(:disabled)");
      var st = $("pp-report-status");
      if (!choice) { st.textContent = "Pick what's wrong first."; return; }
      var p = pageOf(view.page), body = { scope: scope, problem: choice.value, illustration: slug,
        illustration_number: rep.getAttribute("data-number"), note: $("pp-report-note").value };
      if (scope === "row") {
        var r = data.rows[selected];
        body.row_id = r.id; body.part_no = (r.mk || "") + (r.pn || ""); body.pdf_page = r.pdf; body.printed_page = r.pp;
      } else { body.pdf_page = p.pdf; body.printed_page = p.label; }
      st.textContent = "Saving…";
      getToken().then(function (t) {
        return fetch("/api/report", { method: "POST", headers: { "Content-Type": "application/json", "X-Report-Token": t }, body: JSON.stringify(body) });
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "not saved"); return j; }); })
        .then(function () {
          if (scope === "row") reported[body.row_id] = (reported[body.row_id] || 0) + 1;
          else reported.__page = (reported.__page || 0) + 1;
          markReported();
          st.textContent = "Saved. Thank you.";
          setTimeout(closeReport, 900);
        }).catch(function () {
          // no local report server (a static host such as Vercel): offer a prefilled GitHub issue instead
          var title = "Parts: " + (scope === "row" ? body.part_no + " " : "") + body.problem + " (" + document.querySelector("h1").textContent + ")";
          var text = "Page: " + (body.printed_page || "") + " (PDF " + body.pdf_page + ")\nIllustration: " + slug +
            (body.row_id ? "\nRow: " + body.row_id + " " + body.part_no : "") + "\nProblem: " + body.problem + "\n\n" + (body.note || "");
          var a = el("a", null, "Send it as a GitHub issue");
          a.href = "https://github.com/mastorna/oacdp/issues/new?title=" + encodeURIComponent(title) + "&body=" + encodeURIComponent(text);
          a.target = "_blank"; a.rel = "noopener";
          st.textContent = "This site can't save reports directly yet. ";
          st.appendChild(a);
        });
    });
    var origRender = renderCard;
    renderCard = function (i) { origRender(i); markReported(); };
  }

  if (chassisIn) applyChassis();
})();
