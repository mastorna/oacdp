// Tests for src/assets/plate.js: node scripts/parts/test_plate.js
// The plates are real ones, with the last digits of the chassis number changed.
"use strict";
const { read } = require("../../src/assets/plate.js");
let bad = 0, n = 0;
function is(what, got, want) { n++; if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; console.log("FAIL", what, JSON.stringify(got), "wanted", JSON.stringify(want)); } }
const pick = (a) => [[a.day, a.month, a.year].join("."), a.codes.length, a.groups.join(), a.destination, a.model, a.paint, a.chassis, a.fullChassis, a.engine1500, a.unknown.length + a.problems.length];
[
  ["De Luxe, no year on the plate", "08 04\n378 081 082 139\nUT 251 MGR PW\n1096200", ["8.4.1963", 4, "", "UT", "251", "MGR PW", "1096200", null, "not listed", 0]],
  ["Kombi 1962, letter code", "24 04 2\n374 E33 025 139 168 181\nUT 231 SK1049   935900", ["24.4.1962", 5, "E33", "UT", "231", "SK1049", "935900", null, "not listed", 0]],
  ["Kombi Feb 1963", "23 02 3\n374 G22 025 139 168\nUT 231 BLAU 1077400", ["23.2.1963", 4, "G22", "UT", "231", "BLAU", "1077400", null, "not listed", 0]],
  ["Seven-seater, 1965 model built in 1964", "07 9\n429 081 114 119 798\nUX 2852 454483 5022300", ["7.9.1964", 5, "", "UX", "285", "454483", "5022300", "285022300", "not listed", 0]],
  ["No destination", "10 5\n430 025 050 119 543\n2252 121783 5154700", ["10.5.1965", 5, "", null, "225", "121783", "5154700", "225154700", "not listed", 0]],
  ["Two rows of options", "08 6\n121 156 168 175\n010 056 075 081 106 113\nAR 2412 381783 5162500", ["8.6.1965", 10, "", "AR", "241", "381783", "5162500", "245162500", "not listed", 0]],
  ["12 volt Kombi", "20 4\n620 621\n374 025 056 119 181 191\n2312 523643 5139800", ["20.4.1965", 8, "", null, "231", "523643", "5139800", "235139800", "not listed", 0]],
  ["1967 model built in August 1966", "01 8\n156 175 240\n363 B42 024 056 080 108\nPA 2312 523538 7003400", ["1.8.1966", 8, "B42", "PA", "231", "523538", "7003400", "237003400", "not listed", 0]],
  ["M 216", "24 4\n367 056 139 216\n2313 523622 1290400", ["24.4.1964", 4, "", null, "231", "523622", "1290400", null, "code", 0]],
  ["Kombi Nov 1959, paint in two parts", "06 11 9\n372 D23 139 166 181 544\nFR 231 SK 693 532400", ["6.11.1959", 5, "D23", "FR", "231", "SK 693", "532400", null, "not listed", 0]],
  ["Double cab May 1963, package 428", "02 5\n428 207\nUF 2653 WHITE 1108500", ["2.5.1963", 2, "", "UF", "265", "WHITE", "1108500", null, "perhaps", 0]],
  ["De Luxe October 1963, O typed as a zero", "22 0\n425 025 114\nUN 2413 454475 1188000", ["22.10.1963", 3, "", "UN", "241", "454475", "1188000", null, "not listed", 0]],
  ["Double cab, 1966 model built in November 1965", "03 N\n428 002 043 156\nUS 2652 131383 6053300", ["3.11.1965", 4, "", "US", "265", "131383", "6053300", "266053300", "perhaps", 0]],
].forEach(([what, text, want]) => { is(what, pick(read(text)), want); is(what + ", typed in one line", pick(read(text.replace(/\n/g, " "))), want); is(what + ", small letters", pick(read(text.toLowerCase())), want); });
// made up: no real plate for these yet
is("package with the 1500 engine", read("12 03 3\n424 139\nUT 231 BLAU 1080000").engine1500, "package");
is("428 only perhaps", read("12 03 3\n428 139\nUT 231 BLAU 1080000").engine1500, "perhaps");
is("month letter", read("12 N\n139\n2312 523643 6050000").month + " " + read("12 N\n139\n2312 523643 6050000").year, "11 1965");
is("chassis in groups", read("08 04 378 UT 251 MGR PW 1 096 200").chassis, "1096200");
is("chassis left out: paint isn't taken for it", [read("20 4\n620\n2312 523643").chassis, read("20 4\n620\n2312 523643").problems], [null, ["chassis"]]);
is("nothing typed", read("  ").problems, ["empty"]);
is("nonsense is reported, not guessed", [read("hello").model, read("hello").chassis, read("hello").problems], [null, null, ["chassis", "date", "model"]]);
console.log(`${n - bad}/${n} passed`); process.exit(bad ? 1 : 0);
