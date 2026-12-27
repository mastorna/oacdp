#!/usr/bin/env ruby
# frozen_string_literal: true

# Builds the "History of this part" data for Illustration 32 (Hydraulic
# brakes) from three parts books and the Progressive Refinements:
#
#   ruby scripts/parts/history.rb          # writes src/_data/parts/vw-tpl-1963-08/ill32-history.json
#   ruby scripts/parts/history.rb --check  # only checks; exits 1 on a problem
#
# Inputs (all text, in the repo):
#   src/_data/parts/vw-tpl-1963-08/ill32.yml      the August 1963 book, with positions
#   src/_data/parts/older/vw-tpl-5867-g6.yml      the 1958-1967 book, Main Group 6
#   src/_data/parts/older/vw-tpr-5054-g6.yml      the 1950-1954 book, Bildtafel 20
#   data/parts/history/ill32-links.yml            links that need a judgment
#   data/refinements/type2-brakes.yml             Type 2 brakes refinements
#   data/refinements/type2-month-end.yml          month-end chassis numbers
#
# Nothing is filled in from memory: every version, range, date and note
# comes from one of these files, with the page it was read from.

require "json"
require "yaml"

Encoding.default_external = Encoding::UTF_8
ROOT = File.expand_path("../..", __dir__)
def load(rel) = YAML.load_file(File.join(ROOT, rel))
OUT = File.join(ROOT, "src/_data/parts/vw-tpl-1963-08/ill32-history.json")
MONTHS = %w[January February March April May June July August September October November December].freeze

ill32 = load("src/_data/parts/vw-tpl-1963-08/ill32.yml")
b5867 = load("src/_data/parts/older/vw-tpl-5867-g6.yml")
b5054 = load("src/_data/parts/older/vw-tpr-5054-g6.yml")
links = load("data/parts/history/ill32-links.yml")
refs = load("data/refinements/type2-brakes.yml")["entries"]
month_end = load("data/refinements/type2-month-end.yml")["months"]
problems = []

# --- chassis numbers --------------------------------------------------------
# The same rule as the parts pages: "20-NNN NNN" and 6/7-digit serials are one
# ascending sequence. 9-digit numbers (August 1964 on) are kept as printed and
# placed only by the month-end table.
def seq_of(printed)
  t = printed.to_s.gsub(/\([^)]*\)/, "").gsub(/[oO](?=\d)|(?<=\d)[oO]/, "0").delete(" ").tr("–—", "--")
  return Regexp.last_match(1).to_i if t =~ /\A20-?(\d{6})\z/
  return t.to_i if t =~ /\A\d{6,7}\z/
  nil
end

def nine_of(printed)
  t = printed.to_s.gsub(/\([^)]*\)/, "").delete(" ")
  t =~ /\A(\d{9})\z/ ? Regexp.last_match(1).to_i : nil
end

# month-end table: [[year, month, seq or nine], ...] in book order
ends = month_end.filter_map do |r|
  c = r["chassis"].to_s.sub(/\A\*\s*/, "")
  v = seq_of(c) || nine_of(c)
  v && [r["year"], MONTHS.index(r["month"]) + 1, v, nine_of(c) ? :nine : :seq]
end
# "about <month> <year>": the first month whose last chassis number is at or
# above this one. Only where the month-end table covers the number.
approx = lambda do |printed|
  s = seq_of(printed)
  n = nine_of(printed)
  kind = s ? :seq : (n ? :nine : nil)
  v = s || n
  next nil unless v
  series = ends.select { |e| e[3] == kind && (kind == :seq || e[2].to_s[0, 3] == v.to_s[0, 3]) }
  next nil if series.empty? || v < (kind == :seq ? series.first[2] - (series[1][2] - series.first[2]) : 0)
  hit = series.find { |e| e[2] >= v }
  next nil unless hit
  "#{MONTHS[hit[1] - 1][0, 3]} #{hit[0]}"
end
first_month = ends.first

# --- versions from the 1963 book ---------------------------------------------
positions = ill32["positions"].to_h { |p| [p["id"], { "id" => p["id"], "label" => p["label"], "versions" => {}, "notes" => [], "refinements" => [] }] }
ranges_of = lambda do |r|
  (r["chassis_ranges"] || [{ "chassis_from" => r["chassis_from"], "chassis_to" => r["chassis_to"] }]).map do |cr|
    f = cr["chassis_from"] || cr["from"]
    t = cr["chassis_to"] || cr["to"]
    { "f" => f && f["printed"], "t" => t && t["printed"], "fs" => f && seq_of(f["printed"]), "ts" => t && seq_of(t["printed"]),
      "f9" => f && nine_of(f["printed"]) }
  end.reject { |x| x.values.compact.empty? }
end

ill32["rows"].each do |r|
  pos = positions[r["position"]] or next
  v = (pos["versions"][r["part_no_norm"]] ||= { "pn" => r["part_no"], "pnn" => r["part_no_norm"], "d" => r["description"].to_s.tr("\n", " "), "sources" => [] })
  v["sources"] << { "book" => "1963", "printed" => "#{r['marker']}#{r['part_no']}", "d" => r["description"].to_s.tr("\n", " "), "page" => r["printed_page"], "pdf" => r["pdf_page"], "key" => r["key"], "row" => r["id"],
                    "a" => r["applicability"].to_s.tr("\n", " ").then { |a| a.empty? ? nil : a },
                    "ranges" => ranges_of.call(r), "tm" => r["type_and_model"], "q" => Array(r["quantity"]).join(" / "),
                    "status" => "Read by AI, not yet checked by a person" }
end

# --- the 1958-1967 book ---------------------------------------------------------
by_pnn = Hash.new { |h, k| h[k] = [] }
positions.each_value { |p| p["versions"].each { |pnn, v| by_pnn[pnn] << [p, v["sources"].map { |s| s["key"].to_s }] } }
b5867["rows"].each do |r|
  pnn = r["part_no_norm"]
  src = { "book" => "5867", "printed" => r["part_no"], "d" => r["description"], "scan" => r["scan"], "side" => r["side"], "key" => r["key"], "row" => r["id"], "a" => r["applicability"],
          "ranges" => ranges_of.call(r), "tm" => r["type_and_model"], "q" => r["quantity"],
          "status" => "Read by AI, not yet checked by a person" }
  cands = by_pnn[pnn]
  pos = (cands.find { |_, keys| keys.include?(r["key"].to_s) } || cands.first)&.first
  how = "same part number"
  if (l = links["older_links"].find { |x| x["row"] == r["id"] })
    pos = positions[l["position"]]
    how = l["evidence"]
    src["suggested"] = true
    pos["notes"] << "The 1958–1967 book prints #{r['part_no']} (#{r['description']}) for key #{r['key']}: #{l['evidence']}."
  end
  unless pos
    # same key and description as a row of the 1963 book, different number
    twin = ill32["rows"].find { |x| x["key"] && x["key"].to_s == r["key"].to_s && x["description"].to_s.tr("\n", " ").strip == r["description"].strip }
    pos = twin && positions[twin["position"]]
    if pos
      how = "same key (#{r['key']}) and description as #{twin['part_no']} in the August 1963 book, different number"
      src["suggested"] = true
      pos["notes"] << "The 1958–1967 book prints #{r['part_no']} where the August 1963 book prints #{twin['part_no']} (key #{r['key']}, same description)."
    end
  end
  unless pos
    problems << "1958-67 row #{r['id']} (#{r['part_no']} #{r['description']}) has no place on Illustration 32" unless r["scan"] == 309 && r["side"] == "L"
    next
  end
  v = (pos["versions"][pnn] ||= { "pn" => r["part_no"].delete("*"), "pnn" => pnn, "d" => r["description"], "sources" => [] })
  v["sources"] << src.merge("how" => how)
end

# --- the 1950-1954 book ---------------------------------------------------------
rows5054 = b5054["rows"].to_h { |r| [r["id"], r] }
links["older_links"].each do |l|
  next if l["row"].start_with?("5867-")
  r = rows5054[l["row"]] or (problems << "links: no 1950-54 row #{l['row']}") && next
  pos = positions[l["position"]] or (problems << "links: no position #{l['position']}") && next
  pnn = r["part_no_norm"]
  v = (pos["versions"][pnn] ||= { "pn" => r["part_no"], "pnn" => pnn, "d" => r["description"], "sources" => [] })
  v["sources"] << { "book" => "5054", "printed" => r["part_no"], "d" => r["description"], "scan" => r["scan"], "key" => r["key"], "row" => r["id"], "a" => r["applicability"],
                    "ranges" => ranges_of.call(r), "q" => r["quantity_grid"], "de" => r["description_de"],
                    "how" => l["evidence"], "suggested" => !l["evidence"].start_with?("same part number"),
                    "status" => "Read by AI, not yet checked by a person" }
end

# --- order the versions and date them --------------------------------------------
BOOK_ORDER = { "5054" => 0, "5867" => 1, "1963" => 2 }.freeze
positions.each_value do |p|
  vs = p["versions"].values
  vs.each do |v|
    rs = v["sources"].flat_map { |s| s["ranges"] }
    v["fs"] = rs.any? { |x| x["f"].nil? } ? nil : rs.map { |x| x["fs"] }.compact.min
    v["ts"] = rs.any? { |x| x["t"].nil? } ? nil : rs.map { |x| x["ts"] }.compact.max
    v["f9"] = rs.map { |x| x["f9"] }.compact.min
    v["only_5054"] = v["sources"].all? { |s| s["book"] == "5054" }
    # a version printed with an open start (or end) in any range has none
    v["about_from"] = rs.any? { |x| x["f"].nil? } ? nil : rs.map { |x| approx.call(x["f"]) }.compact.min_by { |a| a.split.reverse }
    v["about_to"] = rs.any? { |x| x["t"].nil? } ? nil : rs.map { |x| approx.call(x["t"]) }.compact.max_by { |a| a.split.reverse }
    v["before_table"] = rs.any? { |x| (x["ts"] && x["ts"] < first_month[2]) || (x["fs"] && x["fs"] < first_month[2]) }
    v["sources"].sort_by! { |s| BOOK_ORDER[s["book"]] }
  end
  # earliest first: the 1950-54 book's own versions, then by where the range starts
  vs.sort_by! do |v|
    start = v["fs"] || (v["f9"] && 9_000_000) || (v["ts"] ? 0 : 5_000_000)
    [v["only_5054"] && v["fs"].nil? && v["ts"].nil? ? 0 : 1, start, v["only_5054"] ? 0 : 1, v["ts"] || 99_999_999, v["pnn"]]
  end
  p["versions"] = vs
end

# --- refinements -----------------------------------------------------------------
ref_by_id = refs.to_h { |e| [e["id"], e] }
reader = ->(e) { "#{e['book']}-p/#{e['scan']}.html" }
links["refinement_links"].each do |l|
  e = ref_by_id[l["refinement"]] or (problems << "links: no refinement #{l['refinement']}") && next
  l["positions"].each do |pid|
    pos = positions[pid] or (problems << "links: no position #{pid}") && next
    nums = e["type2"].map { |t| t["chassis"] }
    seqs = nums.map { |c| seq_of(c) }.compact
    nines = nums.map { |c| nine_of(c) }.compact
    rs_of = ->(v) { v["sources"].flat_map { |s| s["ranges"] } }
    starts = pos["versions"].select { |v| rs_of.call(v).any? { |x| seqs.include?(x["fs"]) || (x["f9"] && nines.include?(x["f9"])) } }
    ends_ = pos["versions"].select { |v| rs_of.call(v).any? { |x| x["ts"] && seqs.include?(x["ts"] + 1) } }
    pos["refinements"] << {
      "id" => e["id"], "book" => e["book"] == "progref4061" ? "Progressive Refinements 1949–1961" : "Progressive Refinements 1962–1968",
      "page" => e["page"], "link" => reader.call(e),
      "dates" => e["type2"].map { |t| t["date"] }.uniq, "chassis" => nums, "seq" => seqs.min, "seqs" => seqs, "nine" => nines.min,
      "about" => nums.map { |c| approx.call(c) }.compact.first,
      "heading" => e["heading"], "text" => e["text"],
      "units" => e["all_numbers"] == e["type2"].size ? e["units"] : nil,
      "evidence" => l["evidence"], "suggested" => true, "ends" => ends_.map { |v| v["pn"] }, "starts" => starts.map { |v| v["pn"] },
      "status" => "Read by AI, not yet checked by a person"
    }
  end
end
positions.each_value do |p|
  p["refinements"].sort_by! { |r| [r["seq"] || (r["nine"] ? 9_000_000 : 0), r["nine"] || 0] }
  p["notes"].uniq!
end

# --- checks ----------------------------------------------------------------------
positions.each_value do |p|
  p["versions"].each do |v|
    problems << "#{p['id']}: #{v['pn']} has no source" if v["sources"].empty?
    v["sources"].each { |s| problems << "#{p['id']}: #{v['pn']} source without a page" unless s["page"] || s["scan"] }
  end
end
links["older_links"].map { |l| l["row"] }.tally.each { |k, c| problems << "links: #{k} listed #{c} times" if c > 1 }

if problems.any?
  warn problems.map { |m| "problem: #{m}" }
  exit 1
end
summary = positions.values.map { |p| [p["versions"].size, p["refinements"].size] }
puts "#{positions.size} positions, #{summary.sum(&:first)} versions, #{summary.sum(&:last)} refinement notes; " \
     "#{positions.values.count { |p| p['versions'].any? { |v| v['sources'].any? { |s| s['book'] == '5054' } } }} positions reach back to the 1950-54 book"
exit 0 if ARGV.include?("--check")

out = {
  "about" => "Generated by scripts/parts/history.rb; don't edit. Read by Claude (AI) from the scans; not yet checked by a person.",
  "books" => {
    "1963" => { "title" => "VW Transporter Parts List 1960–1967 (August 1963)" },
    "5867" => { "title" => "Type 2 Parts Manual (1958–1967)", "link" => "5867g6-%d.html" },
    "5054" => { "title" => "Type II Parts Reference 1950–1954", "link" => "http://www.oacdp.org/5054part/%d.png", "note" => "Bildtafel 20; quantities are printed per model type and year, not by chassis number" }
  },
  "month_end" => { "first" => "#{MONTHS[first_month[1] - 1]} #{first_month[0]}", "source" => "Progressive Refinements N pages (N 2/2 – 2/3, N 2/201 – 2/203); N 2/1, for 1949–1953, is not in the archive" },
  "positions" => positions
}
File.write(OUT, JSON.pretty_generate(out) + "\n")
puts "wrote #{OUT.sub("#{ROOT}/", '')}"
