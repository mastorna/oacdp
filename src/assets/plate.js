/* Reads the text of an M-plate (the option plate behind the front passenger's seat,
   fitted from October 1958) as typed by the owner, in one line or several.
   Returns what it understood; anything it can't place goes in `unknown`, and
   `problems` says what is missing. It never guesses. No page access: also
   used by scripts/parts/test_plate.js.

     24 04 2                         day, month, year (the year was dropped in 1963)
     374 E33 025 139 168             options, in one or more rows
     UT 231 SK1049      935964       destination (may be missing), model, paint, chassis

   From the 1965 models on, the plate leaves out the first two digits of the
   chassis number (5162556 on a model 241 is 245 162 556), and the model has a
   fourth digit for the paint finish. */
(function (root) {
  "use strict";
  var MODELS = "211 213 214 215 216 221 223 224 225 228 231 233 234 235 237 238 241 244 251 261 263 264 265 267 268 271 273 274 281 285".split(" ");
  var MONTHS = { O: 10, "0": 10, N: 11, D: 12 };   // the stamped O looks like a zero, and many will type one
  // VW's own code for the 1500 engine, and the packages that TheSamba's list says include it
  var ENGINE = { "215": "code", "216": "code", "423": "package", "424": "package", "426": "package", "427": "package", "428": "perhaps" };
  var AUG63 = 1144282;                       // first chassis of the 1964 models

  function isModel(t) { return MODELS.indexOf(t.slice(0, 3)) !== -1 && /^\d{3,4}$/.test(t); }

  function read(text) {
    var out = { day: null, month: null, year: null, codes: [], groups: [], destination: null, model: null,
                paint: null, chassis: null, fullChassis: null, engine1500: "not listed", unknown: [], problems: [] };
    var t = String(text || "").toUpperCase().replace(/[–—]/g, "-").split(/[\s,;/]+/).filter(Boolean);
    if (!t.length) { out.problems.push("empty"); return out; }

    // chassis number: the last thing on the plate, perhaps typed in groups (1 096 270)
    var n = t.length, g = t.slice(-3).join(" ");
    if (/^\d \d{3} \d{3}$/.test(g)) { out.chassis = t.slice(-3).join(""); t = t.slice(0, -3); }
    else if (/^2\d\d \d{3} \d{3}$/.test(g) && n > 6 && !isModel(t[n - 3])) { out.chassis = t.slice(-3).join(""); t = t.slice(0, -3); }
    else if (/^(\d{7}|\d{9})$/.test(t[n - 1])) out.chassis = t.pop();
    else if (/^\d{6}$/.test(t[n - 1]) && !/^\d{4}$/.test(t[n - 2] || "")) out.chassis = t.pop();   // after a 4-digit model, six digits are the paint
    if (!out.chassis) out.problems.push("chassis");

    // date
    if (/^\d{1,2}$/.test(t[0] || "") && /^(\d{1,2}|[OND])$/.test(t[1] || "")) {
      var d = +t[0], m = MONTHS[t[1]] || +t[1];
      if (d >= 1 && d <= 31 && m >= 1 && m <= 12) {
        out.day = d; out.month = m; t = t.slice(2);
        if (/^\d$/.test(t[0] || "")) { var y = +t.shift(); out.year = (y >= 8 ? 1950 : 1960) + y; }
      }
    }
    if (!out.month) out.problems.push("date");

    // where the model stands: after the destination, or the last model number on the plate
    var at = -1, i;
    for (i = 0; i < t.length; i++) if (/^[A-Z]{2}$/.test(t[i]) && isModel(t[i + 1] || "")) { at = i + 1; out.destination = t[i]; break; }
    if (at < 0) for (i = t.length - 1; i >= 0; i--) if (/^\d{4}$/.test(t[i]) && isModel(t[i])) { at = i; break; }
    if (at < 0) for (i = t.length - 1; i >= 0; i--) if (isModel(t[i]) && !ENGINE[t[i]]) { at = i; break; }
    if (at >= 0) { out.model = t[at].slice(0, 3); out.paint = t.slice(at + 1).join(" ") || null; t = t.slice(0, out.destination ? at - 1 : at); }
    else out.problems.push("model");

    t.forEach(function (c) {
      if (/^\d{3}$/.test(c)) out.codes.push(c);
      else if (/^[A-Z]\d{2}$/.test(c)) out.groups.push(c);
      else out.unknown.push(c);
    });
    out.codes.forEach(function (c) {
      var e = ENGINE[c]; if (e && out.engine1500 !== "code" && !(e === "perhaps" && out.engine1500 === "package")) out.engine1500 = e;
    });

    if (out.chassis) {
      var s = out.chassis, late = s.length === 9 || (s.length === 7 && /^[567]/.test(s));
      if (s.length === 9) { out.fullChassis = s; s = s.slice(2); }
      else if (late && out.model) out.fullChassis = out.model.slice(0, 2) + s;
      if (!out.year && out.month) {
        if (late) out.year = 1960 + +s[0] - (out.month >= 8 ? 1 : 0);              // model year 1965 = August 1964 to July 1965
        else if (+s >= 1000000) out.year = +s < AUG63 || out.month >= 8 ? 1963 : 1964;
      }
      if (late || +s >= AUG63) out.engineByChassis = true;                         // the 1500 question no longer matters for the limits
    }
    return out;
  }
  root.OACDPPlate = { read: read };
  if (typeof module !== "undefined" && module.exports) module.exports = root.OACDPPlate;
})(typeof window !== "undefined" ? window : globalThis);
