/* "For your bus": which version of a part the bus takes, in plain words, what to
   measure before buying, and the set that goes with it. The facts come from
   data/parts/guides/*.yml; whether a line fits comes from fit.js. This file only
   works out the answer; parts.js puts it on the page. Tested by
   scripts/parts/test_guide.js. */
(function (root) {
  "use strict";
  var F = root.OACDPFit || (typeof require !== "undefined" ? require("./fit.js") : null);

  // The kinds the bus can have left the factory with, by their anchor parts
  function builtWith(g, me) {
    if (!me || me.order === null) return [];
    var rows = g.kinds.map(function (k) { return k.anchor; });
    return g.kinds.filter(function (k, i) { return F.row(rows, i, me).cls !== "no"; });
  }

  // The same bus, as if it had been built with this kind: for what was really measured on it
  function as(g, kind, me) {
    var at = g.kinds.indexOf(kind), b = {}, k, lo = [0, 117902, 1144282][at], hi = [117901, 1144281, Infinity][at];
    for (k in me) b[k] = me[k];
    if (builtWith(g, me).length === 1 && builtWith(g, me)[0] === kind) return me;
    b.e15 = at === 2 ? "yes" : "no";
    b.codes = null; b.groups = [];
    if (at === 2) { if (b.order < 1041014) b.order = lo; }
    else b.order = Math.min(Math.max(b.order, lo), hi);
    return b;
  }

  function kindById(g, id) { return g.kinds.filter(function (k) { return k.id === id; })[0] || null; }

  // Brakes the bus wasn't built with: then its chassis number says nothing about the set
  function foreign(g, kind, me) { var b = builtWith(g, me); return b.length > 0 && b.indexOf(kind) < 0; }

  // The lines of one part that suit a bus; a line with a printed limit beats one without
  function suiting(rows, idx, me) {
    var hit = idx.map(function (i) { return { i: i, f: F.row(rows, i, me) }; }).filter(function (x) { return x.f && x.f.cls !== "no"; });
    var yes = hit.filter(function (x) { return x.f.cls === "yes"; }), firm = yes.filter(function (x) { return !/no limit/.test(x.f.msg); });
    return (firm.length ? firm : yes.length ? yes : hit).map(function (x) { return rows[x.i]; });
  }

  function itemOf(g, id) {
    return g.items.filter(function (it) { return g.kinds.some(function (k) { return (it[k.id] || []).some(function (r) { return r.id === id; }); }); })[0] || null;
  }
  // Does this line get the block?
  function covers(g, row) { return !!itemOf(g, row.id) || g.here && (g.positions || []).indexOf(row.pos) >= 0; }

  // What the bus takes in place of (or as) this line
  function takes(g, rows, i, kind, me) {
    var r = rows[i], it = itemOf(g, r.id), idx;
    if (it && foreign(g, kind, me)) return it[kind.id] || [];
    if (g.here && r.pos) {                    // the brakes drawing: every line of the same part
      idx = []; rows.forEach(function (x, j) { if (x.pos === r.pos && x.pn) idx.push(j); });
      return suiting(rows, idx, as(g, kind, me));
    }
    return it ? pick(it[kind.id] || [], as(g, kind, me)) : [];
  }
  // Of several candidates, leave out those that clearly don't suit, unless none would be left
  function pick(list, me) {
    if (list.length < 2 || !me || me.order === null) return list;
    var left = list.filter(function (r, i) { return F.row(list, i, me).cls !== "no"; });
    return left.length ? left : list;
  }

  /* g: the guide, rows: the page's lines, i: the chosen one, me: the bus or null,
     measured: the kind the owner measured, or "" */
  function answer(g, rows, i, me, measured) {
    var built = builtWith(g, me), m = kindById(g, measured), kinds = m ? [m] : built, r = rows[i];
    var out = { state: !me || me.order === null ? "nobus" : m ? "measured" : built.length === 1 ? "sure" : "measure",
                built: built, kinds: kinds, options: [] };
    if (out.state === "nobus") return out;
    out.options = kinds.map(function (k) {
      var t = takes(g, rows, i, k, me);
      return { kind: k, parts: t, self: t.some(function (x) { return x.id === r.id; }) };
    });
    out.swapped = !!m && foreign(g, m, me);
    return out;
  }

  // The whole set for one kind
  function set(g, kind, me) {
    var b = me && me.order !== null && !foreign(g, kind, me) ? as(g, kind, me) : null;
    return g.items.filter(function (it) { return (it[kind.id] || []).length; }).map(function (it) {
      return { label: it.label, parts: pick(it[kind.id], b), note: (it.notes || {})[kind.id] || "" };
    });
  }

  root.OACDPGuide = { answer: answer, set: set, covers: covers, builtWith: builtWith, as: as };
  if (typeof module !== "undefined" && module.exports) module.exports = root.OACDPGuide;
})(typeof window !== "undefined" ? window : globalThis);
