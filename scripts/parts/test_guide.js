// Tests for src/assets/guide.js against a built site:
//   node scripts/parts/test_guide.js BUILT_SITE/parts
"use strict";
const fs = require("fs"), path = require("path");
require("../../src/assets/plate.js");
const F = require("../../src/assets/fit.js"), G = require("../../src/assets/guide.js");
const dir = process.argv[2]; if (!dir) { console.log("usage: test_guide.js BUILT_SITE/parts"); process.exit(2); }
const page = (s) => JSON.parse(/id="pp-data"[^>]*>([\s\S]*?)<\/script>/.exec(fs.readFileSync(path.join(dir, s + ".html"), "utf8"))[1]);
const P = { ill32: page("ill32"), ill28: page("ill28"), ill30: page("ill30"), ill33: page("ill33") }, g = P.ill32.guide;
// plates with the last digits of the chassis number changed
const BUS = {
  deluxe63: F.bus({ plate: "08 04\n378 081 082 139\nUT 251 MGR PW\n1096200" }), kombi59: F.bus({ plate: "06 11 9\n372 D23 139 166 181 544\nFR 231 SK 693 532400" }),
  package428: F.bus({ plate: "02 5\n428 207\nUF 2653 WHITE 1108500" }), m216: F.bus({ plate: "24 4\n367 056 139 216\n2313 523622 1290400" }), kombi67: F.bus({ plate: "01 8\n156 175 240\nPA 2312 523538 7003400" }),
  early1500: F.bus({ plate: "12 03 3\n424 139\nUT 231 BLAU 1080000" }), chassis63: F.bus({ chassis: "1 096 200" }), bus56: F.bus({ chassis: "180 000", model: "221" }), barndoor: F.bus({ chassis: "20-080 000", model: "221" })
};
let n = 0, bad = 0;
function is(what, got, want) { n++; if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; console.log("FAIL", what, JSON.stringify(got), "wanted", JSON.stringify(want)); } }
const at = (s, pn) => P[s].rows.findIndex((r) => r.pn === pn);
const ask = (s, pn, b, m) => { const a = G.answer(P[s].guide, P[s].rows, at(s, pn), BUS[b] || null, m || ""); return [a.state].concat(a.options.map((o) => o.parts.map((x) => x.pn).join(" / "))); };

is("kinds built with", Object.keys(BUS).map((b) => G.builtWith(g, BUS[b]).map((k) => k.id).join("+")), ["middle", "middle", "middle+late", "late", "late", "late", "middle+late", "middle", "early"]);
is("1963 De Luxe, A", ask("ill32", "211 609 139 A", "deluxe63"), ["sure", "211 609 139 A"]);
is("1963 De Luxe, B: takes A", ask("ill32", "211 609 139 B", "deluxe63"), ["sure", "211 609 139 A"]);
is("package 428: both, by size", ask("ill32", "211 609 139 A", "package428"), ["measure", "211 609 139 A", "211 609 139 B"]);
is("package 428, 55 mm measured", ask("ill32", "211 609 139 A", "package428", "late"), ["measured", "211 609 139 B"]);
is("1959 with later brakes fitted", ask("ill32", "211 609 237 B", "kombi59", "late"), ["measured", "211 609 237 C"]);
is("1967 with early brakes fitted", ask("ill32", "211 609 237 C", "kombi67", "middle"), ["measured", "211 609 237 B"]);
is("swapped brakes: both rear drums, the shaft decides", ask("ill30", "211 501 615 A", "kombi59", "late"), ["measured", "211 501 615 D / 211 501 615 E"]);
is("swapped brakes: every cable", ask("ill32", "211 609 701 F", "kombi67", "middle"), ["measured", "211 609 701 B / 211 609 701 C / 211 609 701 E"]);
is("could have had either, had neither", G.answer(g, P.ill32.rows, 0, BUS.package428, "early").swapped, true);
is("no bus", ask("ill32", "211 609 139 A", "none"), ["nobus"]);
is("handbrake cable by chassis number", [ask("ill32", "211 609 701 F", "kombi59")[1], ask("ill32", "211 609 701 F", "deluxe63")[1], ask("ill32", "211 609 701 B", "bus56")[1]], ["211 609 701 C", "211 609 701 E", "211 609 701 B"]);
is("no retaining pin on the middle kind", ask("ill32", "211 609 279", "deluxe63"), ["sure", ""]);
is("Barndoor shoes", ask("ill32", "211 609 237 B", "barndoor"), ["sure", "211 609 237 A"]);
is("rear drum, early 1500", ask("ill30", "211 501 615 A", "early1500"), ["sure", "211 501 615 D"]);
is("rear drum, 1967", ask("ill30", "211 501 615 A", "kombi67"), ["sure", "211 501 615 E"]);
is("front wheel cylinder", ask("ill33", "211 611 069 C", "kombi59"), ["sure", "211 611 069"]);
is("front drum", ask("ill28", "211 405 615 B", "deluxe63"), ["sure", "211 405 615 A"]);
is("covers", [G.covers(P.ill30.guide, P.ill30.rows[at("ill30", "211 501 615 A")]), G.covers(P.ill30.guide, P.ill30.rows[0]), G.covers(g, P.ill32.rows[at("ill32", "211 601 139")])], [true, false, false]);
// every part of a bus's set has to fit it by the rules, or depend on something it names
Object.keys(BUS).forEach((b) => G.builtWith(g, BUS[b]).forEach((k) => {
  if (G.builtWith(g, BUS[b]).length > 1) return;
  const set = G.set(g, k, BUS[b]);
  set.forEach((it) => { is(`${b}: one ${it.label}`, it.parts.length, 1); is(`${b}: ${it.label} ${it.parts[0].pn} suits it`, F.row(P[it.parts[0].slug].rows, P[it.parts[0].slug].rows.findIndex((r) => r.id === it.parts[0].id), BUS[b]).cls !== "no", true); });
}));
// each line of the brakes drawing that fits a bus is what the block recommends
Object.keys(BUS).forEach((b) => P.ill32.rows.forEach((r, i) => {
  if (!G.covers(g, r) || G.builtWith(g, BUS[b]).length !== 1) return;
  const f = F.row(P.ill32.rows, i, BUS[b]), a = G.answer(g, P.ill32.rows, i, BUS[b], "");
  if (f.cls === "yes" && !/no limit/.test(f.msg)) is(`${b}: ${r.pn} fits and is recommended`, a.options[0].self, true);
  if (f.cls === "no") is(`${b}: ${r.pn} doesn't fit and isn't recommended`, a.options[0].self, false);
}));
console.log(`${n - bad}/${n} passed`); process.exit(bad ? 1 : 0);
