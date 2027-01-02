// Tests for src/assets/fit.js: node scripts/parts/test_fit.js
// Real plates with the last digits of the chassis number changed, except those marked
// "made up"; the lines are as printed in VW's August 1963 parts list.
"use strict";
require("../../src/assets/plate.js");
const F = require("../../src/assets/fit.js");
const PLATES = {
  "deluxe 4/63": "08 04\n378 081 082 139\nUT 251 MGR PW\n1096200",
  "kombi 11/59": "06 11 9\n372 D23 139 166 181 544\nFR 231 SK 693 532400",
  "kombi 4/62": "24 04 2\n374 E33 025 139 168 181\nUT 231 SK1049 935900",
  "double cab 5/63, 428": "02 5\n428 207\nUF 2653 WHITE 1108500",
  "kombi 4/64, M 216": "24 4\n367 056 139 216\n2313 523622 1290400",
  "micro bus 9/64": "07 9\n429 081 114 119 798\nUX 2852 454483 5022300",
  "kombi 4/65, 12 volt": "20 4\n620 621\n374 025 056 119 181 191\n2312 523643 5139800",
  "kombi 8/66": "01 8\n156 175 240\n363 B42 024 056 080 108\nPA 2312 523538 7003400",
  "1500 package 3/63 (made up)": "12 03 3\n424 139\nUT 231 BLAU 1080000"
};
const BUS = {};
Object.keys(PLATES).forEach((k) => { BUS[k] = F.bus({ plate: PLATES[k] }); });
BUS["4/63, chassis only"] = F.bus({ chassis: "1 096 200" });
BUS["4/63, owner says 1500"] = F.bus({ chassis: "1 096 200", model: "221", e15: "yes" });
BUS["4/63, owner says 1200"] = F.bus({ chassis: "1 096 200", model: "221", e15: "no" });
BUS["5/63, 428, owner says 1200"] = F.bus({ plate: PLATES["double cab 5/63, 428"], e15: "no" });
BUS["barndoor micro bus"] = F.bus({ chassis: "20-050 000", model: "221" });
BUS["1957, no plate"] = F.bus({ chassis: "243 800", model: "241" });

let n = 0, bad = 0;
function is(what, got, want) { n++; if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; console.log("FAIL", what, "-", JSON.stringify(got), "wanted", JSON.stringify(want)); } }
const row = (pn, a, tm, d) => ({ pn: pn, a: a || "", tm: tm || null, d: d || "Part" });
function expect(what, rows, i, want) { Object.keys(want).forEach((k) => { if (!BUS[k]) throw new Error(k); const r = F.row(rows, i, BUS[k]); is(what + " / " + k, r && r.cls, want[k]); }); }

// the front left back plate, page 6-6
const PLATE = [row("211 609 139", "up to Chassis No. 20 – 117 901", null, "Back plate – Front brake, left"),
  row("211 609 139 A", "from Chassis No. 20 – 117 902 up to 1 144 281", null, "Back plate – Front brake, left"),
  row("211 609 139 B", "M 216 and from Chassis No. 1 144 282", null, "Back plate – Front brake, left")];
expect("139 A", PLATE, 1, { "deluxe 4/63": "yes", "kombi 11/59": "yes", "kombi 4/62": "yes", "double cab 5/63, 428": "dep", "1500 package 3/63 (made up)": "no", "kombi 4/64, M 216": "no",
  "micro bus 9/64": "no", "kombi 8/66": "no", "4/63, chassis only": "dep", "4/63, owner says 1500": "no", "4/63, owner says 1200": "yes", "5/63, 428, owner says 1200": "yes", "1957, no plate": "yes", "barndoor micro bus": "no" });
expect("139 B", PLATE, 2, { "deluxe 4/63": "no", "kombi 11/59": "no", "kombi 4/62": "no", "double cab 5/63, 428": "dep", "1500 package 3/63 (made up)": "yes", "kombi 4/64, M 216": "yes",
  "micro bus 9/64": "yes", "kombi 8/66": "yes", "4/63, chassis only": "dep", "4/63, owner says 1500": "yes", "4/63, owner says 1200": "no", "5/63, 428, owner says 1200": "no", "1957, no plate": "no" });
expect("139", PLATE, 0, { "barndoor micro bus": "yes", "deluxe 4/63": "no" });
is("the reason names the next version", /211 609 139 B/.test(F.row(PLATE, 1, BUS["1500 package 3/63 (made up)"]).why), true);
is("asks about the engine", [F.askEngine(BUS["double cab 5/63, 428"]), F.askEngine(BUS["deluxe 4/63"]), F.askEngine(BUS["4/63, chassis only"]), F.askEngine(BUS["kombi 11/59"]), F.askEngine(BUS["micro bus 9/64"])], [true, false, true, false, true]);

// models
expect("Pick-up part", [row("261 1", "", "261-264")], 0, { "deluxe 4/63": "no", "kombi 4/62": "no", "double cab 5/63, 428": "no", "4/63, chassis only": "dep" });
expect("double cab part", [row("265 1", "", "265, 267, 268")], 0, { "double cab 5/63, 428": "yes", "kombi 4/62": "no" });
expect("De Luxe part, seven-seat bus", [row("241 1", "", "241, 244")], 0, { "deluxe 4/63": "yes", "kombi 4/62": "no", "1957, no plate": "yes" });
expect("model range", [row("211 1", "", "211–244, 271–274")], 0, { "kombi 4/62": "yes", "double cab 5/63, 428": "no", "deluxe 4/63": "yes" });
expect("seven-seat bench", [row("281 1", "", "251, 281, 285")], 0, { "deluxe 4/63": "yes", "micro bus 9/64": "yes", "kombi 4/62": "no" });
expect("right-hand drive", [row("214 1", "", "214-274", "Lever (RHD)")], 0, { "deluxe 4/63": "no", "4/63, chassis only": "dep" });
BUS["right-hand drive kombi"] = F.bus({ chassis: "1 290 400", model: "234" });
expect("214-274 is right-hand drive", [row("N 11 006 2", "", "214-274", "Nut, hex.")], 0, { "deluxe 4/63": "no", "kombi 4/62": "no", "right-hand drive kombi": "yes" });
expect("211-273 is left-hand drive", [row("N 12 416 1", "", "211-273", "Lockring")], 0, { "deluxe 4/63": "yes", "kombi 4/62": "yes", "right-hand drive kombi": "no" });
expect("211-274 is every model", [row("1", "", "211-274")], 0, { "deluxe 4/63": "yes", "right-hand drive kombi": "yes" });
expect("model and either option", [row("1", "", "213, 214 M 221/M 222")], 0, { "deluxe 4/63": "no", "double cab 5/63, 428": "no" });
// options
expect("M 620 and later", [row("1", "M 620 and from Chassis No. 217 000 001")], 0, { "kombi 4/65, 12 volt": "yes", "kombi 8/66": "yes", "4/63, chassis only": "dep", "deluxe 4/63": "dep" });
expect("option on the plate", [row("1", "", "M 81")], 0, { "deluxe 4/63": "yes", "4/63, chassis only": "dep" });
expect("option in a package", [row("1", "", "M 175, M 176")], 0, { "kombi 4/64, M 216": "yes", "kombi 8/66": "yes", "deluxe 4/63": "dep" });
expect("option and model", [row("1", "", "M 145: 211")], 0, { "deluxe 4/63": "no", "kombi 8/66": "no" });
expect("M 215 is not M 216", [row("1", "M 215 and from Chassis No. 215 036 651")], 0, { "kombi 8/66": "yes", "deluxe 4/63": "no", "micro bus 9/64": "dep" });
// printed side by side: each model line has its own limit
const AXLE = [row("211 400 035 P", "up to Chassis No. 1 144 281\nfrom Chassis No. 1 144 282", "M 215, M 216\n211-273", "Front axle assy. (LHD)")];
expect("front axle, two lines", AXLE, 0, { "deluxe 4/63": "no", "1500 package 3/63 (made up)": "yes", "kombi 4/64, M 216": "yes", "kombi 8/66": "yes", "kombi 11/59": "no" });
// engines
expect("34 bhp", [row("1", "", "34 bhp")], 0, { "deluxe 4/63": "yes", "kombi 11/59": "no", "kombi 4/64, M 216": "no", "micro bus 9/64": "dep", "kombi 8/66": "no" });
expect("30 and 34 bhp", [row("1", "", "30-, 34 bhp")], 0, { "deluxe 4/63": "yes", "kombi 11/59": "yes", "1957, no plate": "yes" });
expect("1500", [row("1", "", "Engine – 1.5 Liter")], 0, { "deluxe 4/63": "no", "1500 package 3/63 (made up)": "yes", "kombi 8/66": "yes" });
expect("engine number", [row("1", "from Engine No. 5 000 001")], 0, { "deluxe 4/63": "dep" });
// chassis numbers from the 1965 models on
expect("nine digits, up to", [row("1", "up to Chassis No. 215 026 861")], 0, { "micro bus 9/64": "yes", "kombi 4/65, 12 volt": "no", "deluxe 4/63": "yes", "kombi 8/66": "no" });
expect("nine digits, second range", [row("1", "up to Chassis No. 614 455\nfrom Chassis No. 215 098 337")], 0, { "kombi 4/65, 12 volt": "yes", "kombi 11/59": "yes", "deluxe 4/63": "no" });
is("one order for every form", ["20-117 901", "20-4501", "117902", "1 144 282", "5 022 332", "215 036 651", "285022332"].map(F.order), [117901, 4501, 117902, 1144282, 50022332, 50036651, 50022332]);
is("not a chassis number", ["", "abc", "12", "3 500 000"].map(F.order), [null, null, null, null]);
// a rear drum with its own 1500-engine line beside it: 211 501 615 A and D
const DRUM = [row("1", "up to Chassis No. 1 144 281", ""), row("2", "up to Chassis No. 1 144 281", "M 216")];
expect("drum beside an M 216 drum", DRUM, 0, { "deluxe 4/63": "yes", "kombi 11/59": "yes" });
is("same, 1500 not known: it asks", (({ cls, ask }) => [cls, ask])(F.row(DRUM, 0, F.bus({ chassis: "1 096 200", model: "221" }))), ["dep", true]);
// limits it must not guess about
expect("a month instead of a number", [row("1", "from Chassis No. October 1966")], 0, { "deluxe 4/63": "dep" });
expect("dates only", [row("1", "8/63 – 7/64")], 0, { "deluxe 4/63": "dep" });
expect("remarks in brackets are no limit", [row("1", "(use 211 813 175 B up to Chassis No. 614 455)")], 0, { "kombi 8/66": "yes" });
// the 1950-54 book
expect("Barndoor types", [{ pn: "1", types: "Micro Bus (22): 1; Kombi (23): 1", d: "x" }, { pn: "2", types: "Pick up (26): 1", d: "y" }], 0, { "barndoor micro bus": "yes", "deluxe 4/63": "dep" });
expect("Barndoor, other type", [{ pn: "2", types: "Pick up (26): 1", d: "y" }], 0, { "barndoor micro bus": "no" });
is("no bus, no answer", F.row(PLATE, 1, F.bus({})), null);
console.log(`${n - bad}/${n} passed`); process.exit(bad ? 1 : 0);
