/* Does a part fit this bus? One set of rules for every parts page ("Your bus").
   It reads what VW printed beside the part (chassis numbers, models, option codes,
   engines) and answers Fits, Not for your bus or Depends, with the reason.
   What isn't known never becomes a yes or a no. No page access: also used by
   scripts/parts/test_fit.js.

   Where the facts come from:
   - 30 bhp from chassis 20-069 409, 34 bhp from 614 456: Progressive Refinements
     1940-61, pages M 19 and M 41.
   - The 1500 as an option (M 216, M 215) from 1 041 014 and the last 1200 at
     215 036 650: August 1963 parts list, Illustration 1; Refinements 1962-68, page M 207.
   - 12 volt (M 620) on every bus from 217 000 001: August 1963 parts list, drawings 53-56.
   - What the packages contain: TheSamba's M-code list (made by enthusiasts, not VW).
     VW's books don't say. Only facts are used, none of its text. */
(function (root) {
  "use strict";
  var YES = 1, NO = 0, MAYBE = -1;
  var MY = 1e7;                               // nine-digit numbers sort after all the older ones, by model year
  var FIRST_30 = 69409, FIRST_34 = 614456, FIRST_1500 = 1041014, LAST_1200 = 5 * MY + 36650, FIRST_12V = 7 * MY + 1, LAST_BARNDOOR = 117901;
  var HAS_1500 = ["423", "424", "426", "427"], PERHAPS_1500 = ["428", "420", "421", "422", "429"];
  var P361 = ["168", "181", "192", "199"];
  var PACKAGES = {                            // codes a package is said to contain; `all` when the list gives the whole of it
    "360": { has: ["164", "176"] }, "361": { has: P361, all: true },
    "362": { has: ["20", "24", "25", "90", "176"], perhaps: ["620"] },
    "364": { has: ["56", "94", "121", "240"] },
    "367": { has: P361.concat(["20", "24", "90", "142", "175"]), all: true },
    "369": { has: P361.concat(["20", "24", "113", "132", "142", "175"]), all: true },
    "430": { has: ["20", "24", "25", "90", "175"], perhaps: ["620", "621"] }
  };
  var SEVEN = { "251": "241", "281": "221", "285": "225" };   // the seven-seat versions
  var RHD = ["214", "216", "224", "228", "234", "238", "244", "264", "268", "274"];

  function squash(s) { return String(s == null ? "" : s).replace(/[–—~]/g, "-").replace(/\u00a0/g, " "); }

  /* A chassis number's place in the order the buses were built (as in parts_history.rb).
     Takes 20-117 902, 1 144 282, 215 036 651 and the plate's short form 5036651. */
  function order(s) {
    var t = squash(s).replace(/[\s.]/g, ""), m;
    if ((m = /^20-(\d{4,6})$/.exec(t)) || (m = /^20(\d{6})$/.exec(t))) return +m[1];
    if ((m = /^(?:2[1-8])?([5-8])(\d{6})$/.exec(t))) return m[1] * MY + +m[2];
    if (/^\d{4,7}$/.test(t) && +t < 2000000) return +t;
    return null;
  }

  /* What is known about the saved bus. `b`: { chassis, model, plate, e15 }; `plate` is the
     plate's text, e15 the owner's answer about the factory 1500 engine ("yes" / "no"). */
  function bus(b) {
    b = b || {};
    var p = b.plate && root.OACDPPlate ? root.OACDPPlate.read(b.plate) : null;
    if (p && !p.codes.length && !p.groups.length && !p.model) p = null;
    var model = /^\d{3}$/.test(b.model || "") ? b.model : (!b.model && p ? p.model : null);
    return { order: order(b.chassis || (p && p.chassis)), model: model, other: b.model === "other",
             codes: p ? p.codes.map(function (c) { return String(+c); }) : null, groups: p ? p.groups : [], e15: b.e15 || "" };
  }

  // Could it have either engine? Then the owner can settle it. (From 215 036 651 every bus had the 1500.)
  function engine1500(B) {
    if (B.order !== null && B.order < FIRST_1500) return NO;
    if (B.order !== null && B.order > LAST_1200) return YES;
    if (B.codes) {
      var has = function (list) { return list.some(function (c) { return B.codes.indexOf(c) >= 0; }); };
      if (has(["215", "216"].concat(HAS_1500))) return YES;
      if (!B.e15) return has(PERHAPS_1500) ? MAYBE : NO;
    }
    return B.e15 === "yes" ? YES : B.e15 === "no" ? NO : MAYBE;
  }
  function askEngine(B) {
    if (B.order === null || B.order < FIRST_1500 || B.order > LAST_1200) return false;
    return engine1500({ order: B.order, codes: B.codes, e15: "" }) === MAYBE;
  }

  // ---- one condition each: { v, why } ------------------------------------------------
  function code(c, B) {
    c = String(+c);
    var name = "M " + c, e;
    if (c === "215" || c === "216") {
      e = engine1500(B);
      if (e === NO) return { v: NO, why: "It is for buses built with the 1500 engine (" + name + ")" + (B.order !== null && B.order < FIRST_1500 ? ", which came later than your bus." : B.codes ? "; your plate shows no code for it." : ".") };
      if (e === MAYBE) return { v: MAYBE, why: "It is for buses built with the 1500 engine (" + name + ").", ask: true };
      if (B.codes && B.codes.indexOf(c) >= 0 || B.order !== null && B.order > LAST_1200) return { v: YES, why: "Your bus was built with the 1500 engine." };
      // the other of the two codes: M 215 (1-ton payload) is its own option
      if (c === "215") return B.codes && B.codes.indexOf("216") >= 0 || /^2[2478]|^251/.test(B.model || "") ? { v: NO, why: "It is for the 1500 with the 1-ton payload (M 215)." }
        : { v: MAYBE, why: "It is for the 1500 with the 1-ton payload (M 215)." };
      if (B.codes && B.codes.indexOf("215") >= 0) return { v: MAYBE, why: "VW lists it for M 216. Your plate shows M 215, the 1500 with the 1-ton payload, which this page doesn't mention." };
      return { v: YES, why: "Your bus was built with the 1500 engine." };
    }
    if (c === "620" && B.order !== null && B.order >= FIRST_12V) return { v: YES, why: "Your bus has 12 volts as standard." };
    if (!B.codes) return { v: MAYBE, why: "It is only for buses built with option " + name + ". Look for " + ("00" + c).slice(-3) + " on the M-plate." };
    if (B.codes.indexOf(c) >= 0) return { v: YES, why: "Your plate shows option " + name + "." };
    var pack = null, maybe = B.groups[0] || null;
    B.codes.forEach(function (x) {
      var k = PACKAGES[x];
      if (k && k.has.indexOf(c) >= 0) pack = x;
      else if (/^(3[67]\d|4[23]\d)$/.test(x) && !(k && k.all && !(k.perhaps || []).length)) maybe = maybe && /^\d/.test(maybe) ? maybe : x;
    });
    if (pack) return { v: YES, why: "Package " + pack + " on your plate is said to include option " + name + "." };
    if (maybe) return { v: MAYBE, why: "It is only for buses with option " + name + ". That isn't on your plate, but " + (/^\d/.test(maybe) ? "package " : "the code ") + maybe + " may include it." };
    return { v: NO, why: "It is only for buses with option " + name + ", which isn't on your plate." };
  }

  function models(text, B, ctx) {
    var list = [], m, re = /\b(2\d\d)(?:\s*-\s*(2\d\d))?\b/g;
    // Odd numbers are left-hand drive, even ones right-hand. "211-273" runs over the left-hand
    // models only and "214-274" over the right-hand ones: so printed beside all 220 lines of the
    // 1963 book that also say (LHD) or (RHD). "211-274" is every model. (215-221 is the doors.)
    while ((m = re.exec(text))) list.push([+m[1], +(m[2] || m[1]), m[2] && m[1] % 2 === m[2] % 2 && m[1] !== "215" ? m[1] % 2 : null]);
    function inList(x) { return list.some(function (r) { return +x >= r[0] && +x <= r[1] && (r[2] === null || x % 2 === r[2]); }); }
    var said = "models " + text.replace(/^Types?\s*/, "").replace(/\s*,\s*/g, ", ").replace(/\s+/g, " ").trim().replace(/-/g, "–");
    if (list.length === 1 && list[0][2] !== null) said += " (" + (list[0][2] ? "left" : "right") + "-hand drive)";
    if (!/[,–]/.test(said)) said = said.replace("models", "model");
    if (!B.model) return { v: MAYBE, why: "VW lists it only for " + said + "." + (B.other ? "" : " Add your model to settle it.") };
    if (inList(B.model)) return { v: YES, why: "VW lists it for your model, " + B.model + "." };
    var base = SEVEN[B.model];
    if (base && inList(base)) return ctx && ctx.seven ? { v: MAYBE, why: "VW lists it for the " + base + ", and also lists one for the seven-seat " + B.model + "." }
      : { v: YES, why: "VW lists it for the " + base + "; your " + B.model + " is the seven-seat version of it." };
    return { v: NO, why: "VW lists it only for " + said + ". Yours is a " + B.model + "." };
  }

  function engine(text, B) {
    var t = /1\.2/.test(text) ? ["34", "30", "25"] : /1\.5/.test(text) ? ["42", "44"] : text.match(/\b(25|30|34|42|44)\b/g) || [];
    var mine = B.order === null ? null : B.order < FIRST_30 ? ["25"] : B.order < FIRST_34 ? ["30"] : B.order < FIRST_1500 ? ["34"] : null, e = engine1500(B), both;
    if (B.order !== null && !mine) mine = e === YES ? ["42", "44"] : e === NO ? ["34"] : ["34", "42", "44"];
    var label = /1\.[25]/.test(text) ? (/1\.5/.test(text) ? "1500" : "1200") + " engine" : t.join(", ").replace(/, (\d+)$/, " or $1") + " bhp engine";
    if (!mine) return { v: MAYBE, why: "It is for the " + label + "." };
    both = mine.filter(function (x) { return t.indexOf(x) >= 0; });
    if (both.length === mine.length) return { v: YES, why: "It suits the engine your bus was built with." };
    if (!both.length) return { v: NO, why: "It is for the " + label + ". Your bus was built with the " + (mine[0] === "42" ? "1500" : mine.length > 1 ? "34 bhp or the 1500" : mine[0] + " bhp") + " engine. Check which one it has now." };
    return { v: MAYBE, why: "It is for the " + label + ".", ask: e === MAYBE && B.order >= FIRST_1500 };
  }

  function all(list) {
    var no = list.filter(function (x) { return x.v === NO; })[0]; if (no) return no;
    var maybe = list.filter(function (x) { return x.v === MAYBE; });
    if (maybe.length) return { v: MAYBE, why: maybe.map(function (x) { return x.why; }).filter(function (w, i, a) { return a.indexOf(w) === i; }).join(" "), ask: maybe.some(function (x) { return x.ask; }) };
    return { v: YES, why: list.map(function (x) { return x.why; }).filter(Boolean).pop() || "" };
  }
  function any(list) {
    return list.filter(function (x) { return x.v === YES; })[0] || list.filter(function (x) { return x.v === MAYBE; })[0] || list[0];
  }
  // "and" or "or"? Where the print doesn't say, both have to agree.
  function either(list) {
    var a = all(list), o = any(list);
    return a.v === o.v ? a : { v: MAYBE, why: (list.filter(function (x) { return x.v !== YES; })[0] || a).why, ask: a.ask };
  }

  // One printed line of "Type and model": "M 24: 211-268", "241, 244", "30-, 34 bhp", "M 215, M 216: 44 bhp"
  function typeLine(line, B, ctx) {
    var t = squash(line).replace(/\bM (2[1-8]\d)-(2\d\d)/g, "M $1-$2").trim();
    if (!t) return { v: YES, why: "" };
    // two statements on one line: "M 215: 211-216 M 216: 211-274"
    var two = t.split(/\s(?=M ?\d{2,3} ?:)/);
    if (two.length > 1 && /:/.test(two[0])) return any(two.map(function (x) { return typeLine(x, B, ctx); }));
    var parts = [], ambiguous = false, rest = t, m = /^((?:M ?\d{2,3}(?:\s*,\s*)?)+)\s*:\s*(.*)$/.exec(t);
    function codesOf(s) { return any((s.match(/M ?\d{2,3}/g) || []).map(function (c) { return code(c.replace(/\D/g, ""), B); })); }
    if (m) { parts.push(codesOf(m[1])); rest = m[2]; if (/^M ?\d/.test(rest)) return all(parts.concat(typeLine(rest, B, ctx))); }
    if (!rest) return all(parts);
    if (/M ?\d{2,3}\s*\/\s*(?:M ?)?\d/.test(rest) && !/\/\s*2[1-8]\d\b(?!\d)/.test(rest.replace(/\/\s*21[56]\b/, "/M"))) {
      // "M 92/M 215, M 216": option 92 on a bus with either engine code
      var s = rest.split("/"), eng = /21[56]/.test(s[1]);
      var sides = [codesOf(s[0]), codesOf(s[1].replace(/^\s*(\d{3})/, "M $1"))];
      parts.push(eng ? all(sides) : either(sides));
      var also = rest.replace(/M ?\d{2,3}|\/\s*\d{3}/g, " ");           // "213, 214 M 221/M 222"
      if (/\b2[1-8]\d\b/.test(also)) parts.push(models(also.replace(/[,;\s]+$/, "").trim(), B, ctx));
      return all(parts);
    }
    var bhp = /bhp|PS\b|Engine/i.test(rest), cs = rest.match(/M ?\d{2,3}/g), noCodes = rest.replace(/M ?\d{2,3}/g, " ");
    var mods = !bhp && /\b2[1-8]\d\b/.test(noCodes) ? noCodes.replace(/[\/;,\s]+$/, "").replace(/^[\/;,\s]+/, "") : "";
    var bits = [];
    if (cs) { bits.push(codesOf(rest)); ambiguous = /M ?\d{2,3}\s*,\s*2|\d\s*,\s*M ?\d/.test(rest); }   // "M 152, 271-274"; but "M 150/271" and "211 M 222" mean both
    if (mods) bits.push(models(mods, B, ctx));
    if (bhp) bits.push(engine(noCodes, B));
    if (!bits.length) return parts.length ? all(parts) : { v: MAYBE, why: "See “Type and model” on the page." };
    return all(parts.concat(bits.length > 1 && ambiguous ? either(bits) : all(bits)));
  }

  // ---- limits ------------------------------------------------------------------------
  var NUM = "(20\\s*-\\s*\\d{1,3} ?\\d{3}|\\d{1,3}(?: \\d{3})+|\\d{4,9})";
  var FROM = new RegExp("\\bfrom Chassis(?: No\\.?)? ?" + NUM, "i"), TO = new RegExp("\\bup to (?:Chassis(?: No\\.?)? ?)?" + NUM, "i");
  function bare(text) { return squash(text).replace(/\([^()]*\)/g, " ").replace(/\([^()]*$/, " "); }
  function limitLines(row) {
    var lines = bare(row.a).split(/[\n;]/).map(function (s) { return s.trim(); });
    return lines.filter(function (l) { return /Chassis/i.test(l) && !/\buse\b|required|Engine No|Axle No/i.test(l); });
  }
  function limits(line) {
    var f = FROM.exec(line), t = TO.exec(line);
    return { f: f ? order(f[1]) : null, t: t ? order(t[1]) : null, bad: !(f || t) || (f && order(f[1]) === null) || (t && order(t[1]) === null) };
  }
  function limitLine(line, B) {
    var L = limits(line), cs = (/^((?:M ?\d{2,3}(?:\s*,\s*)?)+)\s+and\s+from/i.exec(line) || [])[1], r;
    if (L.bad) return { v: MAYBE, why: "The printed limit can't be compared with a chassis number. Check it on the page." };
    if (B.order === null) return { v: MAYBE, why: "Add your chassis number to compare it with the printed limit." };
    r = (L.f === null || B.order >= L.f) && (L.t === null || B.order <= L.t);
    if (r) return { v: YES, why: "Your chassis number is inside the printed limit." };
    // "M 216 and from Chassis No. 1 144 282": with the option before that number, every bus after it
    if (cs && B.order < L.f) return any(cs.match(/M ?\d{2,3}/g).map(function (c) { return code(c.replace(/\D/g, ""), B); }));
    return { v: NO, why: "Your chassis number is outside the printed limit." };
  }

  function market(row) {
    var m = /\bfor (USA|Germany|Italy|France|Austria|Belgium|home market) only/i.exec(squash(row.d) + " " + squash(row.a)) ||
            /\bonly for (USA|Germany|Italy)/i.exec(squash(row.d));
    return m ? { v: MAYBE, why: "VW lists it only for buses sold in " + (m[1] === "USA" ? "the USA" : /home/i.test(m[1]) ? "Germany" : m[1]) + "." } : null;
  }
  function steering(row, B) {
    var t = squash(row.d) + " " + squash(row.a), l = /\(LHD\)/.test(t), r = /\(RHD\)/.test(t);
    if (l === r) return null;
    if (!B.model) return { v: MAYBE, why: "It is for " + (l ? "left" : "right") + "-hand drive." };
    return (RHD.indexOf(B.model) >= 0) === r ? { v: YES, why: "" } : { v: NO, why: "It is for " + (l ? "left" : "right") + "-hand drive. Yours, a " + B.model + ", is " + (l ? "right" : "left") + "-hand drive." };
  }
  function byNumber(row) {                     // limits by a number that "Your bus" doesn't ask for
    var t = bare(row.a), w = /\b(Engine|Rear Axle|Front Axle|Steering gear) (?:No\b|\d)/i.exec(t);
    if (w) return { v: MAYBE, short: "Check: by " + w[1].toLowerCase() + " number", why: "VW gives its limit by " + w[1].toLowerCase() + " number. Compare yours with the range printed here." };
    if (/^\s*(?:for|for use with) (?:distributor|headlamp|steering gear|molding|shock absorber|windshield wiper motor|battery|combination)|^\s*Distributors |^\s*Starting motors |^\s*Carburetor \d/im.test(t)) return { v: MAYBE, why: "It depends on the unit named here. Check which one your bus has." };
    return null;
  }
  function dated(row) {                        // "8/58 - 2/61", with or without a colour
    return /(^|\n)\s*\d{1,2}\/\d\d\s*-/.test(bare(row.a)) ? { v: MAYBE, why: "VW gives dates" + (/\d\s*-[^\n]*[a-z]{3}/.test(bare(row.a)) ? " and colours" : "") + " instead of chassis numbers. Compare them with your build date." } : null;
  }

  function lines(s) { return String(s || "").split(/[\n;]/).map(function (x) { return x.trim(); }).filter(Boolean); }

  // What the row's own print says, before looking at its neighbours
  function alone(row, B, ctx) {
    var types = lines(String(row.tm || "").replace(/,\s*\n\s*/g, ", ")), lim = limitLines(row), T, C, main;
    T = types.map(function (x) { return typeLine(x, B, ctx); });
    C = lim.map(function (x) { return limitLine(x, B); });
    if (T.length > 1 && T.length === C.length) main = any(T.map(function (x, i) { return all([C[i], x]); }));   // printed side by side
    else if (T.length > 1 && C.length > 1) { main = all([any(C), any(T)]); if (main.v === YES && (all(T).v !== YES || all(C).v !== YES) && all(T).v !== YES) main = { v: MAYBE, why: "The page prints several models and limits for it. Check which belong together." }; }
    else main = all([C.length ? any(C) : { v: YES, why: "" }, T.length ? any(T) : { v: YES, why: "" }]);
    var extra = [market(row), steering(row, B), byNumber(row), lim.length ? null : dated(row)].filter(Boolean), num = extra.filter(function (x) { return x.short; })[0];
    var r = all([main].concat(extra));
    return { v: r.v, why: r.why, ask: r.ask, limited: lim.length > 0, typed: types.length > 0, short: num && r.v === MAYBE && main.v === YES ? num.short : null };
  }

  function nameOf(row) { return squash(row.d).toLowerCase().replace(/\([^()]*\)/g, "").replace(/[^a-z0-9]+/g, " ").trim(); }
  function optionsOf(row) {
    var m = [], re = /\bM ?(\d{2,3})\b/g, x, t = squash(row.tm) + "\n" + limitLines(row).join("\n");
    while ((x = re.exec(t))) if (m.indexOf(x[1]) < 0) m.push(x[1]);
    return m;
  }

  // Each line's neighbours with the same name and an option code, worked out once per page
  var last = null, near = null;
  function neighbours(rows) {
    if (last === rows) return near;
    var byName = {};
    rows.forEach(function (x, j) {
      if (x.types || !x.pn) return;
      var n = nameOf(x), g = byName[n] || (byName[n] = { opts: [], seven: false });
      if (optionsOf(x).length) g.opts.push(j);
      if (/\b2(51|8[15])\b/.test(x.tm || "")) g.seven = true;
    });
    last = rows; near = rows.map(function (x) { return byName[nameOf(x)] || { opts: [], seven: false }; });
    return near;
  }

  /* The answer for rows[i]: { cls: yes | no | dep, msg, why, ask } or null when no bus is given. */
  function row(rows, i, B) {
    var r = rows[i], ctx, a, j, o, t;
    if (!B || B.order === null) return null;
    if (r.types) return barndoor(r, B);
    ctx = neighbours(rows)[i];
    a = alone(r, B, ctx);
    if (a.v !== NO && !optionsOf(r).length && !/^\*?N \d/.test(r.pn || "")) {
      var ends = limitLines(r).map(function (l) { return limits(l).t; }).filter(function (x) { return x !== null; });
      for (j = 0; j < ctx.opts.length; j++) {
        o = rows[ctx.opts[j]];
        if (o.pn === r.pn) continue;
        // "... up to 1 144 281" beside "M 216 and from 1 144 282": the option's buses changed earlier
        t = limitLines(o).filter(function (l) { return /^M ?\d.*\band from/i.test(l) && ends.indexOf(limits(l).f - 1) >= 0; })[0];
        if (t) {
          var c = any((t.match(/^.*?\band/i)[0].match(/M ?\d{2,3}/g)).map(function (x) { return code(x.replace(/\D/g, ""), B); }));
          if (c.v === YES) return answer({ v: NO, why: "Buses like yours took the next version, " + o.pn + ". " + c.why }, a);
          if (c.v === MAYBE) return answer({ v: MAYBE, ask: c.ask, why: "It fits unless your bus was built with the " + (/21[56]/.test(t) ? "1500 engine" : "option VW names") + ". Then it takes " + o.pn + "." }, a);
        } else if (a.v === YES && /21[56]/.test(optionsOf(o).join()) && alone(o, B, ctx).v === MAYBE && alone(o, B, ctx).ask) {
          // "211 501 615 D, M 216, up to 1 144 281" beside 615 A with the same limit
          return answer({ v: MAYBE, ask: true, why: "It fits unless your bus was built with the 1500 engine. Then it takes " + o.pn + "." }, a);
        } else if (a.v === YES && any(optionsOf(o).map(function (x) { return code(x, B); })).v === YES && alone(o, B, ctx).v === YES) {
          return answer({ v: MAYBE, why: "Your bus seems to have option M " + optionsOf(o).join(" or M ") + ", which has its own part: " + o.pn + "." }, a);
        }
      }
    }
    return answer(a, a);
  }
  function answer(x, a) {
    if (x.v === NO) return { cls: "no", msg: "Not for your bus", why: x.why };
    if (x.v === MAYBE) return { cls: "dep", msg: x.short || "Depends", why: x.why, ask: !!x.ask };
    return { cls: "yes", msg: a.limited || a.typed ? "Fits your bus" : "Fits (no limit printed)", why: x.why };
  }

  // The 1950-54 book says how many each type takes: "Micro Bus (22): 1; Kombi (23): 1"
  function barndoor(r, B) {
    if (B.order > LAST_BARNDOOR) return { cls: "dep", msg: "Barndoor part", why: "This book is for buses up to chassis 20-117 901. Yours is later." };
    if (/^all types$/.test(r.types)) return { cls: "yes", msg: "Fits all types", why: "VW lists it for every 1950–54 type. Check the page for remarks." };
    var fam = B.model && { "25": "24", "28": "22" }[B.model.slice(0, 2)] || (B.model || "").slice(0, 2), types = r.types.match(/\((\d\d)\)/g);
    if (!fam || !types) return { cls: "info", msg: "By type: see the part", why: "" };
    return types.indexOf("(" + fam + ")") >= 0 ? { cls: "yes", msg: "Fits your bus", why: "VW lists it for your type." } : { cls: "no", msg: "Not for your bus", why: "VW lists it only for other types." };
  }

  root.OACDPFit = { order: order, bus: bus, row: row, askEngine: askEngine, engine1500: engine1500, LAST_BARNDOOR: LAST_BARNDOOR };
  if (typeof module !== "undefined" && module.exports) module.exports = root.OACDPFit;
})(typeof window !== "undefined" ? window : globalThis);
