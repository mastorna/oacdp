/* Parts search over every book on the site (parts/search-index.json, made by
   src/_plugins/parts_search.rb). First the search itself, which has no page in it
   and is tested by scripts/parts/test_search.js; then the search page.
   Plain JavaScript, no dependencies. */
(function (root) {
  "use strict";

  /* ---- words --------------------------------------------------------------------- */
  // The two books translate the same German names differently. Each line: what one
  // book (or a visitor) says -> the word everything is compared as.
  var SAME = [
    [/\bstub axles?\b/g, "steering knuckle"], [/\btrack rods?\b/g, "tie rod"], [/\bgudgeon pins?\b/g, "piston pin"],
    [/\bfuel (?:cock|tap)s?\b/g, "fuel cock"], [/\bpetrol\b/g, "fuel"], [/\bsun ?roof\b/g, "sliding roof"],
    [/\bcarburett(?:o|e)r/g, "carburetor"], [/\bwindscreen/g, "windshield"], [/\bmoulding/g, "molding"],
    [/\b(?:trafficator|turn signal|blinker)/g, "indicator"], [/\bsilencer/g, "muffler"], [/\bspanner/g, "wrench"],
    [/\btyre/g, "tire"], [/\bcolour/g, "color"], [/\bgray\b/g, "grey"], [/\blustre\b/g, "luster"], [/\bweather ?strip/g, "weatherstrip"],
    [/\bhub ?cap/g, "hub cap"]
  ];
  function stem(w) {
    if (/\d/.test(w) || w.length < 4 || /(?:ss|us|is)$/.test(w)) return w;
    if (/ies$/.test(w)) return w.slice(0, -3) + "y";
    if (/(?:ch|sh|x|ss)es$/.test(w)) return w.slice(0, -2);
    return /s$/.test(w) ? w.slice(0, -1) : w;
  }
  function same(s) {
    s = String(s || "").toLowerCase().replace(/×/g, "x");
    SAME.forEach(function (p) { s = s.replace(p[0], p[1]); });
    return s;
  }
  function wordsOf(s) { return same(s).split(/[^a-z0-9]+/).filter(Boolean).map(stem); }
  function normPart(s) { return String(s || "").toUpperCase().replace(/[^0-9A-Z]/g, ""); }

  /* ---- index ---------------------------------------------------------------------- */
  function load(json) {
    var pages = json.pages.map(function (p) { return { slug: p[0], label: p[1], title: p[2], book: p[3] }; });
    var groups = {}, order = [];
    json.rows.forEach(function (a, i) {
      var pg = pages[a[3]];
      var r = { id: a[0], pn: a[1], d: a[2], page: pg, key: a[4], pp: a[5], doubt: a[6] === 1, buses: a[7], fit: a[8] || "", full: a[9] || [], book: pg.book };
      var n = normPart(r.pn), k = n || "row " + i;
      if (!groups[k]) { groups[k] = { n: n, pn: r.pn, rows: [], full: [] }; order.push(groups[k]); }
      var g = groups[k];
      g.rows.push(r);
      r.full.forEach(function (f) { if (g.full.indexOf(f) < 0) g.full.push(f); });
    });
    order.forEach(function (g) {
      g.buses = ["b", "l"].filter(function (b) { return g.rows.some(function (r) { return r.buses.indexOf(b) >= 0; }); });
      // one full number with this ending: found by it too. Several: only shown, never picked.
      g.alias = g.full.length === 1 ? normPart(g.full[0]) : null;
      var seen = {};
      g.names = g.rows.filter(function (r) { var d = same(r.d); if (seen[d]) return false; seen[d] = true; return true; })
        .map(function (r) { var w = wordsOf(r.d); return { w: w, s: w.join(" "), j: w.join("") }; });
    });
    return { groups: order };
  }

  /* ---- matching ------------------------------------------------------------------- */
  // 0 the number itself, 1 starts with it, 2 ends with it, 3 has it inside; -1 no
  function numberRank(n, q) {
    var at = n ? n.indexOf(q) : -1;
    return at < 0 ? -1 : n === q ? 0 : at === 0 ? 1 : at + q.length === n.length ? 2 : 3;
  }
  function byNumber(groups, q) {
    var out = [];
    groups.forEach(function (g) {
      var a = numberRank(g.n, q), b = g.alias ? numberRank(g.alias, q) : -1;
      if (b >= 0) b += 0.5; // after the numbers printed that way
      var rank = a < 0 ? b : b < 0 ? a : Math.min(a, b);
      if (rank >= 0) out.push({ g: g, rank: rank });
    });
    return out;
  }
  // every word of the query is in one name: as a word, as the start of one
  // ("seal" finds "sealing"), or written together ("hubcap", "weather strip")
  function nameRank(name, qw) {
    var loose = false;
    for (var i = 0; i < qw.length; i++) {
      var w = qw[i];
      if (name.w.indexOf(w) >= 0) continue;
      if (w.length >= 3 && name.w.some(function (x) { return x.indexOf(w) === 0; })) { loose = true; continue; }
      if (w.length >= 6 && name.j.indexOf(w) >= 0) { loose = true; continue; }
      var pair = (i > 0 && name.w.indexOf(qw[i - 1] + w) >= 0) || (i + 1 < qw.length && name.w.indexOf(w + qw[i + 1]) >= 0);
      if (!pair) return -1;
      loose = true;
    }
    var phrase = qw.join(" ");
    if (!loose && name.s === phrase) return 0;
    if (!loose && name.s.indexOf(phrase + " ") === 0) return 1;
    if (!loose) return (" " + name.s + " ").indexOf(" " + phrase + " ") >= 0 ? 2 : 3;
    return 4;
  }
  function byWords(groups, text) {
    var toks = same(text).split(/[^a-z0-9]+/).filter(Boolean), nums = [], qw = [];
    // "brake 211" : a run of digits among words is part of a number
    toks.forEach(function (t) { if (/^\d{3,}[a-z]?$/.test(t)) nums.push(t.toUpperCase()); else qw.push(stem(t)); });
    if (!qw.length) return [];
    var out = [];
    groups.forEach(function (g) {
      if (!nums.every(function (n) { return g.n.indexOf(n) >= 0; })) return;
      var best = -1;
      g.names.forEach(function (nm) { var r = nameRank(nm, qw); if (r >= 0 && (best < 0 || r < best)) best = r; });
      if (best >= 0) out.push({ g: g, rank: best });
    });
    return out;
  }
  function isNumber(text) {
    return (text.match(/\d/g) || []).length >= 3 && !(text.match(/[A-Za-z]{3,}/)) && !/[a-z]\s+[a-z]/i.test(text);
  }

  /* opts: bus "b" | "l" (only this bus), mine "b" | "l" (the saved bus: first).
     Returns { hits: [group], counts: { all, b, l }, note, tips: [query] }. */
  function search(index, text, opts) {
    opts = opts || {};
    text = String(text || "").trim();
    var res = { hits: [], counts: { all: 0, b: 0, l: 0 }, note: "", tips: [] };
    if (!normPart(text)) return res;
    var found, num = isNumber(text), q = normPart(text);
    if (num) {
      found = byNumber(index.groups, q);
      var m = q.match(/^(N?\d{5,9})[A-Z]{1,2}$/);
      if (!found.length && m) {
        found = byNumber(index.groups, m[1]);
        if (found.length) res.note = "No " + text.toUpperCase() + " in the books. These have the same digits with another letter, or none. The letter marks a different version of the part.";
      }
      if (!found.length) found = byWords(index.groups, text);
      if (!found.length) {
        var tail = q.match(/^\d{3}(\d{6})[A-Z]{0,2}$/);
        if (tail && byNumber(index.groups, tail[1]).length) res.tips.push(tail[1].replace(/(\d{3})(\d{3})/, "$1 $2"));
        else if (/^N?\d{6,}/.test(q)) { var six = q.slice(0, 6); if (byNumber(index.groups, six).length) res.tips.push(six); }
      }
    } else {
      found = byWords(index.groups, text);
      // other makers' numbers: "LM 51", "28 PICT"
      if (!found.length && q.length >= 3 && /\d/.test(q)) found = byNumber(index.groups, q);
      if (!found.length) {
        text.split(/\s+/).forEach(function (w) { if (w.length > 2 && w !== text && res.tips.indexOf(w) < 0 && byWords(index.groups, w).length) res.tips.push(w); });
      }
    }
    found.forEach(function (f) { res.counts.all++; f.g.buses.forEach(function (b) { res.counts[b]++; }); });
    if (opts.bus) found = found.filter(function (f) { return f.g.buses.indexOf(opts.bus) >= 0; });
    var mine = function (f) { return opts.mine && f.g.buses.indexOf(opts.mine) < 0 ? 1 : 0; };
    found.forEach(function (f, i) { f.i = i; });
    found.sort(function (a, b) {
      // the exact number typed stays on top, whatever bus it is for
      if (num && (a.rank === 0) !== (b.rank === 0)) return a.rank === 0 ? -1 : 1;
      return mine(a) - mine(b) || a.rank - b.rank || (num && a.g.n !== b.g.n ? (a.g.n < b.g.n ? -1 : 1) : a.i - b.i);
    });
    res.hits = found.map(function (f) { return f.g; });
    return res;
  }

  var api = { load: load, search: search, normPart: normPart, wordsOf: wordsOf };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }

  /* ---- the search page --------------------------------------------------------------- */
  var $ = function (id) { return document.getElementById(id); };
  var results = $("pp-results");
  if (!results) return;
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }
  var BUS = { b: "Barndoor (1950–55)", l: "1955–67" }, BOOK = { b: "1950–54 book", l: "August 1963 book" };
  var STEP = 50, PLACES = 5;
  var form = $("pp-search-form"), qIn = $("pp-q"), status = $("pp-search-status"), filter = $("pp-bus-filter"), mineMsg = $("pp-mine");
  var params = new URLSearchParams(location.search), index = null, shown = STEP, last = null;
  var bus = /^[bl]$/.test({ barndoor: "b", "1955": "l" }[params.get("bus")] || "") ? { barndoor: "b", "1955": "l" }[params.get("bus")] : "";
  qIn.value = params.get("q") || "";

  // which bus is saved: by its chassis number (from 20-117 902 on it is a 1955–67 bus)
  function savedBus() {
    var inp = $("pp-chassis"), t = (inp ? inp.value : "").replace(/\s/g, "").replace(/[–—]/g, "-");
    if (/^\d{9}$/.test(t)) return "l";
    var m = t.match(/^20-?(\d{6})$/) || t.match(/^(\d{6,7})$/);
    return m ? (parseInt(m[1], 10) <= 117901 ? "b" : "l") : "";
  }
  function hrefFor(q, b) { return "search.html?q=" + encodeURIComponent(q) + (b ? "&bus=" + (b === "b" ? "barndoor" : "1955") : ""); }
  function tag(b) { return el("span", "pp-bus-tag pp-bus-" + b, BUS[b]); }

  function place(r) {
    var li = el("li");
    var a = el("a", null, [r.page.label, r.page.title].filter(Boolean).join(": ") || "Parts list");
    a.href = r.page.slug + ".html#row-" + encodeURIComponent(r.id);
    li.appendChild(a);
    li.appendChild(document.createTextNode((r.key ? ", number " + r.key : "") + ", page " + r.pp));
    if (r.doubt) li.appendChild(el("span", "pp-check", "Check against the page"));
    if (r.fit) li.appendChild(el("span", "pp-place-fit", r.fit));
    return li;
  }
  function card(g) {
    var box = el("li", "pp-result"), rows = g.rows;
    if (bus) rows = rows.filter(function (r) { return r.buses.indexOf(bus) >= 0; });
    var head = el("div", "pp-result-head");
    head.appendChild(el("h2", "pp-result-pn pp-num", g.pn || "No part number"));
    g.buses.forEach(function (b) { head.appendChild(tag(b)); });
    box.appendChild(head);
    box.appendChild(el("p", "pp-result-d", rows[0].d || "(description not read)"));
    if (g.full.length) {
      var p = el("p", "pp-result-full");
      p.appendChild(document.createTextNode(g.full.length === 1 ? "Printed short in the 1950–54 book. Listed in the August 1963 book as "
        : "Printed short in the 1950–54 book. The August 1963 book has more than one number with this ending, and we can't tell which is this part: "));
      g.full.forEach(function (f, i) {
        if (i) p.appendChild(document.createTextNode(", "));
        var a = el("a", "pp-num", f); a.href = hrefFor(f); p.appendChild(a);
      });
      p.appendChild(document.createTextNode("."));
      box.appendChild(p);
    }
    ["b", "l"].forEach(function (bk) {
      var rs = rows.filter(function (r) { return r.book === bk; });
      if (!rs.length) return;
      box.appendChild(el("p", "pp-result-book", BOOK[bk] + (rs.length > 1 ? ", " + rs.length + " places" : "")));
      var ul = el("ul", "pp-places");
      rs.slice(0, PLACES).forEach(function (r) { ul.appendChild(place(r)); });
      box.appendChild(ul);
      if (rs.length > PLACES) {
        var more = el("details", "pp-more-places");
        more.appendChild(el("summary", null, "Show the other " + (rs.length - PLACES)));
        var u2 = el("ul", "pp-places");
        rs.slice(PLACES).forEach(function (r) { u2.appendChild(place(r)); });
        more.appendChild(u2);
        box.appendChild(more);
      }
    });
    return box;
  }
  function tips(res, q) {
    var box = el("div", "pp-card pp-none");
    if (bus && res.counts.all) {
      box.appendChild(el("p", null, "Nothing for " + BUS[bus] + ", but " + res.counts.all + " for the other bus."));
      var b = el("button", "pp-btn", "Show all results"); b.type = "button";
      b.addEventListener("click", function () { setBus(""); });
      box.appendChild(b);
      return box;
    }
    box.appendChild(el("p", null, "Nothing in the parts books matches “" + q + "”. Try:"));
    var ul = el("ul");
    res.tips.slice(0, 3).forEach(function (t) {
      var li = el("li", null, "searching for "), a = el("a", null, t); a.href = hrefFor(t); li.appendChild(a); ul.appendChild(li);
    });
    ul.appendChild(el("li", null, isNumber(q) ? "fewer digits, such as the last six, without the letter at the end" : "one word instead of several, or another name for the part"));
    var li = el("li", null, "finding it on a "), a = el("a", null, "drawing"); a.href = "index.html"; li.appendChild(a); ul.appendChild(li);
    box.appendChild(ul);
    return box;
  }
  function count(n) { return n.toLocaleString("en-US") + " part" + (n === 1 ? "" : "s"); }
  function run(keep) {
    if (!index) return;
    var q = qIn.value.trim(), mine = savedBus();
    if (!keep) shown = STEP;
    results.textContent = "";
    var old = $("pp-none"); if (old) old.remove();
    var btn = $("pp-more"); if (btn) btn.remove();
    mineMsg.hidden = true;
    if (!q) { if (filter) filter.hidden = true; status.textContent = "Type a part number or a name."; return; }
    var res = last = search(index, q, { bus: bus, mine: bus ? "" : mine });
    if (filter) {
      filter.hidden = !res.counts.all;
      filter.querySelectorAll("input").forEach(function (i) {
        i.checked = i.value === bus;
        i.parentNode.querySelector("[data-n]").textContent = res.counts[i.value || "all"].toLocaleString("en-US");
      });
    }
    if (!res.hits.length) {
      status.textContent = "No results.";
      var none = tips(res, q); none.id = "pp-none"; results.parentNode.insertBefore(none, results);
      return;
    }
    status.textContent = (res.note ? res.note + " " : "") + count(res.hits.length) + (bus ? " for " + BUS[bus] : "") + (res.hits.length > shown ? ", showing the first " + shown : "") + ".";
    if (mine && !bus && filter && res.counts.b && res.counts.l) {
      mineMsg.hidden = false;
      mineMsg.textContent = "Your bus is a " + (mine === "b" ? "Barndoor" : "1955–67 bus") + ", so its parts come first.";
    }
    res.hits.slice(0, shown).forEach(function (g) { results.appendChild(card(g)); });
    if (res.hits.length > shown) {
      var more = el("button", "pp-btn", "Show " + Math.min(STEP, res.hits.length - shown) + " more"); more.type = "button"; more.id = "pp-more";
      more.addEventListener("click", function () {
        var from = shown; shown += STEP; run(true);
        var next = results.children[from] && results.children[from].querySelector("a"); if (next) next.focus();
      });
      results.parentNode.insertBefore(more, results.nextSibling);
    }
  }
  function remember() { try { history.replaceState(null, "", hrefFor(qIn.value.trim(), bus)); } catch (e) { /* file:// or sandbox */ } }
  function setBus(b) { bus = b; remember(); run(); }

  form.addEventListener("submit", function (ev) { ev.preventDefault(); remember(); run(); });
  if (filter) filter.addEventListener("change", function (ev) { setBus(ev.target.value); });
  if ($("pp-chassis")) $("pp-chassis").addEventListener("input", function () { run(); });
  status.textContent = "Loading the parts…";
  fetch("search-index.json").then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { index = load(j); run(); })
    .catch(function () { status.textContent = "The search could not load. Check your connection and reload the page."; });
})(this);
