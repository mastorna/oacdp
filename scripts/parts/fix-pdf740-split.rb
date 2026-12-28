#!/usr/bin/env ruby
# PDF 740 (page S-29) starts with the last lines of Illustration 62 (Driver's seat as
# swivel seat, keys 14-16) before Illustration 63 begins. The page is filed under 63;
# this moves those lines to 62, as read from the page by Claude. Run once after
# apply-page-readings.rb. Ruby standard library only.
require_relative "lib/parts"
require_relative "lib/rows"
dir = ARGV[0] || "data/parts/vw-tpl-1963-08/catalog"
p63 = File.join(dir, "ill63.yml"); d63 = Parts.load(p63)
%w[ill63-p740-01 ill63-p740-02 ill63-p740-03].each do |id|
  r = d63["rows"].find { |x| x["id"] == id } or abort id
  next if r["hidden"]
  r["hidden"] = "this line belongs to Illustration 62 (top of PDF 740, Driver's seat as swivel seat); read again there by Claude"
end
d63["positions"] = Rows.positions!(d63["rows"], "ill63"); Parts.dump(p63, d63)
p62 = File.join(dir, "ill62.yml"); d62 = Parts.load(p62)
base = d62["rows"].find { |x| x["pdf_page"] == 735 }
lines = [["14", "211 703 661", "Lower runner with ratchet (LHD)", "1"],
         [nil, "214 703 661", "Lower runner with ratchet (RHD)", "1"],
         ["15", "211 703 665", "Lower runner without ratchet (LHD)", "1"],
         [nil, "214 703 665", "Lower runner without ratchet (RHD)", "1"],
         ["16", nil, "no longer available", nil]]
abort "ill62 already has the PDF 740 lines" if d62["rows"].any? { |x| x["pdf_page"] == 740 }
lines.each_with_index do |(k, pn, desc, q), i|
  reading = { "key" => k || "–", "part_no" => pn.to_s, "description" => desc, "more" => [], "quantity" => q.to_s,
              "type_and_model" => "", "unsure" => "", "section" => "DRIVER'S SEAT AS SWIVEL SEAT, M 159, from Chassis No. 423 157 up to 1 528 271" }
  r = base.merge("id" => "ill62-S-29-c#{format('%02d', i + 1)}", "printed_page" => "S-29", "pdf_page" => 740, "row_order" => 0,
                 "key" => k && k.to_i, "key_prefix" => nil, "marker" => nil, "part_no" => pn, "part_no_norm" => nil,
                 "description" => desc, "quantity" => q, "applicability" => "M 159 from Chassis No. 423 157 up to 1 528 271",
                 "applicability_inline" => false, "chassis_from" => nil, "chassis_to" => nil, "chassis_ranges" => nil, "option_codes" => [],
                 "type_and_model" => nil, "position" => nil, "position_status" => "suggested", "bbox_px" => nil, "bbox_source" => nil,
                 "readings" => { "claude_page" => reading }, "disagreements" => [], "confidence" => "needs checking",
                 "confidence_reasons" => ["claude_page_only"], "status" => "unverified", "reviewed_by" => nil, "reviewed_at" => nil,
                 "corrections" => [], "source" => "claude_page",
                 "filed" => "top of PDF 740 belongs to Illustration 62 (Driver's seat as swivel seat)")
  r.delete("hidden"); r.delete("also_keys")
  Parts.derive!(r)
  d62["rows"] << r
end
d62["rows"].select { |r| r["pdf_page"] == 740 }.each_with_index { |r, i| r["row_order"] = i + 1 }
d62["rows"].sort_by! { |r| [r["pdf_page"], r["row_order"]] }
d62["positions"] = Rows.positions!(d62["rows"], "ill62"); Parts.dump(p62, d62)
puts "ok"
