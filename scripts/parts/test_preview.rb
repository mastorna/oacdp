#!/usr/bin/env ruby
# Tests for the parts preview plugin's data shaping (src/_plugins/parts_preview.rb).
#   bundle exec ruby scripts/parts/test_preview.rb
# The page script's fit check (src/_parts_assets/parts.js) uses these fields;
# the browser checks in the notes folder exercise it end to end.

require "jekyll"
require_relative "../../src/_plugins/parts_preview"
require_relative "lib/parts"

$fails = 0
$count = 0
def eq(name, got, want)
  $count += 1
  return if got == want
  $fails += 1
  warn "FAIL #{name}\n  got:  #{got.inspect}\n  want: #{want.inspect}"
end

def row(appl, qty: "1", extra: {})
  r = { "id" => "x-1", "part_no" => "211 601 027 F", "part_no_norm" => "211601027F", "applicability" => appl,
        "quantity" => qty, "confidence" => "readings agree", "confidence_reasons" => [] }.merge(extra)
  Parts.derive!(r)
end

r = PartsPreview.row_for_page(row("up to Chassis No. 20 – 117 901"), :machine)
eq "to-range from a 20- serial", r["ranges"], [{ "f" => nil, "t" => 117_901 }]
eq "not flagged unparsed", r["unparsed"], false
eq "machine row labelled agree", r["conf"], "agree"

r = PartsPreview.row_for_page(row("up to Chassis No. 1 219 510\nfrom Chassis No. 1 219 511", qty: %w[5 5]), :ai)
eq "one range per printed line", r["ranges"].map { |x| [x["f"], x["t"]] }, [[nil, 1_219_510], [1_219_511, nil]]
eq "quantities joined", r["q"], "5 / 5"
eq "AI source labelled", r["conf"], "ai"
eq "AI row checked by a person", PartsPreview.row_for_page(row(nil, extra: { "status" => "verified" }), :ai)["conf"], "person"
eq "machine row corrected by a person", PartsPreview.row_for_page(row(nil, extra: { "status" => "corrected" }), :machine)["conf"], "person"
eq "suggested is not checked", PartsPreview.row_for_page(row(nil, extra: { "status" => "suggested" }), :ai)["conf"], "ai"

r = PartsPreview.row_for_page(row(nil, extra: { "source" => "claude_page", "also_keys" => ["A 48"] }), :machine)
eq "a row read from the page by Claude is labelled AI", r["conf"], "ai"
eq "a second printed key travels with the row", r["ak"], ["A 48"]

r = PartsPreview.row_for_page(row("up to Chassis No. 216 190 000"), :machine)
eq "9-digit chassis is flagged as not compared", r["unparsed"], true

eq "no misprint note", PartsPreview.row_for_page(row(nil), :machine).key?("mis"), false
eq "misprint note beside the printed number", PartsPreview.row_for_page(row(nil, extra: { "id" => "ill56a56-9-66-19", "part_no" => "221 255 255 B" }), :machine).values_at("pn", "mis"),
   ["221 255 255 B", "The part number is probably a misprint for 221\u00A0955\u00A0255\u00A0B."]
r = PartsPreview.row_for_page(row("up to Engine No. 3 399 999"), :machine)
eq "engine range flagged", [r["engine"], r["unparsed"], r["ranges"]], [true, false, [{ "f" => nil, "t" => nil }]]

r = PartsPreview.row_for_page(row("from Chassis No. 2O 1l7 9O2", extra: { "confidence" => "needs checking", "confidence_reasons" => ["bad_shape"] }), :machine)
eq "garbled chassis range is flagged", r["unparsed"], true
eq "needs checking carries reasons", [r["conf"], r["why"]], ["check", ["bad_shape"]]

r = PartsPreview.row_for_page(row(nil), :machine)
eq "no applicability: unbounded", [r["ranges"], r["unparsed"], r["engine"]], [[{ "f" => nil, "t" => nil }], false, false]

eq "json is safe inside a script tag", PartsPreview.json("a" => "</script>"), '{"a":"<\/script>"}'
eq "illustration labels sort by number", %w[22a 3 1+A1 22 10].sort_by { |x| PartsPreview.num_sort(x) }, %w[1+A1 3 10 22 22a]

# traced drawing (living drawing)
frame = { "rotate" => 90, "crop" => [260, 330, 3300, 1830], "scale" => 0.5 }
small = { "lines" => "M0 0 1 1Z", "parts" => { "5" => "M1 1 2 2Z", "1" => "M3 3 4 4Z" },
          "boxes" => { "5" => [10, 10, 20, 20], "1" => [0, 0, 100, 100] }, "labels" => [[1, 5.5, 6], [17, 7, 8], [17, 9, 10]] }
pg = ->(j, fr = frame, scan = { "img" => "scans/page-341.png", "pdf" => 341, "label" => "6-4" }) { { "json" => j, "frame" => fr, "img_w" => 2542, "img_h" => 3534, "scan" => scan } }
dw = PartsPreview.drawing_for([pg.call(small)])
eq "drawing size from the crop", [dw["vw"], dw["vh"]], [1520, 750]
eq "big hit boxes first, small ones on top", dw["hits"].map { |h| h["k"] }, %w[1 5]
eq "every label kept, repeats too", dw["labels"].map { |l| l["k"] }, %w[1 17 17]
eq "scan placed by turning, cropping and halving", dw["scan"]["matrix"], "matrix(0 0.5 -0.5 0 1637 -165)"
# the matrix sends the unrotated page's crop corner (330, 3534-260) to (0, 0)
a, b, c, d, e, f = dw["scan"]["matrix"][/\((.*)\)/, 1].split.map(&:to_f)
eq "crop corner lands at the origin", [a * 330 + c * 3274 + e, b * 330 + d * 3274 + f], [0.0, 0.0]
eq "script data has no path strings", dw["js"].keys.sort, %w[boxes ends labels pages pboxes pdf pdfs vh vw]
# other turns: each sends its crop corner to (0, 0)
{ 0 => [[100, 200], [100, 200]], 270 => [[3534 - 330 - 1, 260], [3534 - 330 - 1, 260]] }.each do |rot, _|
  m = PartsPreview.scan_matrix(rot, 100, 200, 0.5, 2542, 3534, 0)
  a, b, c, d, e, f = m[/\((.*)\)/, 1].split.map(&:to_f)
  # turned point (100, 200) back to the unturned page: 0 -> (100, 200); 270 -> (img_w - 200, 100)
  x, y = rot.zero? ? [100, 200] : [2542 - 200, 100]
  eq "turn #{rot}: crop corner lands at the origin", [a * x + c * y + e, b * x + d * y + f], [0.0, 0.0]
end
two = PartsPreview.drawing_for([pg.call(small), pg.call(small.merge("labels" => [["A 3", 1, 2]]), frame, { "img" => "b.png", "pdf" => 342, "label" => "6-5" })])
eq "two pages side by side", [two["vw"], two["vh"], two["scans"].length], [1520 * 2 + 40, 750, 2]
eq "second page's labels shifted right", two["labels"].last, { "k" => "A 3", "x" => 1561.0, "y" => 2 }
eq "second page's paths shifted right", PartsPreview.shift_path("M1 1 2 2Z", 1560), "M1561.0 1 1562.0 2Z"
eq "letter keys allowed", two["js"]["pdfs"], [341, 342]
eq "each drawing's place in the shared space, for one-at-a-time viewing", two["js"]["pages"].map { |p| [p["pdf"], p["x"], p["w"], p["h"]] }, [[341, 0, 1520, 750], [342, 1560, 1520, 750]]
eq "a key on both drawings keeps one hit area on each, not one across both", two["hits"].select { |h| h["k"] == "1" }.map { |h| [h["x"], h["w"]] }, [[0, 100], [1560, 100]]
eq "and one shape box on each", two["js"]["pboxes"]["1"], [[0, 0, 100, 100], [1560, 0, 1660, 100]]
lead = small.merge("leaders" => { "1" => "M5 5 6 6Z" }, "ends" => { "1" => [[6, 6]] })
ld = PartsPreview.drawing_for([pg.call(small), pg.call(lead, frame, { "img" => "b.png", "pdf" => 342, "label" => "6-5" })])
eq "leader lines kept per key and shifted with their page", ld["leaders"], [{ "k" => "1", "d" => "M1565.0 5 1566.0 6Z" }]
eq "leader ends shifted with their page", ld["js"]["ends"], { "1" => [[1566.0, 6]] }
bad = small.merge("lines" => "M0 0\"/><script>")
eq "unexpected characters in a path stop the build", (begin; PartsPreview.drawing_for([pg.call(bad)]); :no_error; rescue ArgumentError; :raised; end), :raised
eq "a part without a box stops the build", (begin; PartsPreview.drawing_for([pg.call(small.merge("boxes" => { "5" => [1, 1, 2, 2] }))]); :no_error; rescue ArgumentError; :raised; end), :raised
eq "an odd key stops the build", (begin; PartsPreview.drawing_for([pg.call(small.merge("labels" => [["7<b>", 1, 1]]))]); :no_error; rescue ArgumentError; :raised; end), :raised
real = JSON.parse(File.read(File.expand_path("../../src/_data/parts/vw-tpl-1963-08/ill32-drawing.json", __dir__)))
rd = PartsPreview.drawing_for([pg.call(real)])
eq "Illustration 32 drawing: 11 shapes, 34 callouts", [rd["parts"].length, rd["labels"].length], [11, 34]

puts "#{$count - $fails}/#{$count} passed"
exit($fails.zero? ? 0 : 1)
