// Search tests on a built index: node scripts/parts/test_search.js BUILT_SITE/parts/search-index.json
// (needs a build with both books)
"use strict";
var S = require("../../src/_parts_assets/search.js"), fs = require("fs"), path = require("path");
var file = process.argv[2];
if (!file) { console.error("usage: test_search.js BUILT_SITE/parts/search-index.json"); process.exit(1); }
var json = JSON.parse(fs.readFileSync(file, "utf8")), ix = S.load(json), n = 0, bad = 0;
function ok(name, pass, got) { n++; if (!pass) { bad++; console.error("FAIL " + name, got === undefined ? "" : JSON.stringify(got)); } }
var find = function (q, o) { return S.search(ix, q, o); };
var pns = function (r) { return r.hits.map(function (g) { return g.pn; }); };
var books = function (g) { return ["b", "l"].filter(function (b) { return g.rows.some(function (r) { return r.book === b; }); }).join(""); };

// every result opens a row that is on the page it links to
var dir = path.dirname(file), html = {}, lost = json.rows.filter(function (r) {
  var slug = json.pages[r[3]][0];
  html[slug] = html[slug] || fs.readFileSync(path.join(dir, slug + ".html"), "utf8");
  return html[slug].indexOf('id="row-' + r[0] + '"') < 0;
});
ok("every row is on its page", lost.length === 0, lost.slice(0, 3));

var r = find("211 601 139");
ok("number in both books: one result, both buses", r.hits.length === 1 && books(r.hits[0]) === "bl" && r.hits[0].buses.join("") === "bl", pns(r));
var both = ix.groups.filter(function (g) { return g.n && books(g) === "bl"; });
ok("all numbers in both books appear once", both.length > 70 && both.every(function (g) { return find(g.pn).hits.filter(function (h) { return h.n === g.n; }).length === 1; }), both.length);
r = find("211 501 615 A");
ok("number in one book: only its bus", r.hits.length === 1 && r.hits[0].buses.join("") === "l", pns(r));
["211501615a", "211.501.615.A", "211-501-615-a", " 211 501 615 A "].forEach(function (q) { ok("spelling " + q, pns(find(q)).join() === "211 501 615 A", pns(find(q))); });
ok("letter that isn't in the books: says so", find("211 501 615 Z").note !== "" && find("211 501 615 Z").hits.length > 1);
r = find("601 131"); ok("short number found, with its one full number", r.hits[0].pn === "601 131" && r.hits[0].full.join() === "111 601 131", pns(r));
r = find("111 601 131"); ok("short number also found by the full one, after it", pns(r).join() === "111 601 131,601 131", pns(r));
var several = ix.groups.filter(function (g) { return g.full.length > 1; }), one = ix.groups.filter(function (g) { return g.full.length === 1; });
ok("short numbers with several candidates: listed, none picked", several.length > 30 && several.every(function (g) {
  return g.alias === null && g.full.every(function (f) { return find(f).hits.indexOf(g) < 0; });
}), several.length);
ok("short numbers with one candidate: found by it", one.length > 100 && one.every(function (g) { return find(g.full[0]).hits.indexOf(g) >= 0; }), one.length);
r = find("n 10 325"); ok("standard part: one result per number", r.hits.length === 2 && r.hits.every(function (g) { return g.n.indexOf("N10325") === 0; }), pns(r));
r = find("N 11 008 3"); ok("standard part: every place it is used", r.hits.length === 1 && r.hits[0].rows.length > 40, r.hits[0] && r.hits[0].rows.length);
ok("part of a number", find("501 615").hits.length >= 4);
ok("brake drum: drums first", /^Brake drum/.test(find("brake drum").hits[0].rows[0].d));
[["brake drum", "brake drums"], ["hub cap", "hubcaps"], ["windscreen", "windshield"], ["trafficator", "indicators"], ["track rod", "tie rods"],
 ["fuel cock", "fuel tap"], ["gudgeon pin", "piston pin"], ["silencer", "muffler"], ["weather strip", "weatherstrips"], ["carburettor", "Carburetor"]].forEach(function (p) {
  var a = find(p[0]), b = find(p[1]);
  ok(p.join(" = "), a.counts.all > 0 && a.counts.all === b.counts.all && a.counts.b > 0 && a.counts.l > 0, [a.counts, b.counts]);
});
r = find("brake drum", { mine: "b" });
ok("saved Barndoor: its results first, the others still there", r.hits[0].buses.indexOf("b") >= 0 && r.hits.length === r.counts.all && r.hits[r.hits.length - 1].buses.indexOf("b") < 0, pns(r));
r = find("111 601 131", { mine: "b" }); ok("the exact number stays on top", r.hits[0].pn === "111 601 131", pns(r));
r = find("brake drum", { bus: "b" }); ok("filter", r.hits.length === r.counts.b && r.counts.l > 0);
ok("another maker's number", find("LM 51").hits.length > 0 && find("28 PICT").hits.length > 0);
r = find("999 601 131"); ok("nothing found: a shorter number to try", r.hits.length === 0 && r.tips.join() === "601 131", r.tips);
r = find("brake zzz"); ok("nothing found: a word to try", r.hits.length === 0 && r.tips.join() === "brake", r.tips);
r = find("flux capacitor"); ok("nothing at all", r.hits.length === 0 && r.tips.length === 0);
["", " ", "–", "(", "\\", "<b>"].forEach(function (q) { find(q); });
ok("one bus only: said in the result", find("214 415 049 A").hits[0].rows[0].fit.indexOf("214-274") >= 0 && json.rows.some(function (x) { return x[8] === "Micro Bus De Luxe (24) only"; }));
console.log((n - bad) + "/" + n + " passed, " + json.rows.length + " rows");
process.exit(bad ? 1 : 0);
