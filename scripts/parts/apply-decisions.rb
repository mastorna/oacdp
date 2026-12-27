#!/usr/bin/env ruby
# Apply page decisions (page-decisions.yml, "pages" entries) to an existing
# page map and rebuild its illustrations list, without the machine readings
# that pagemap.rb needs. Use it after adding a decision; a later full run of
# pagemap.rb --decisions applies the same decisions in the same way.
#
#   ruby scripts/parts/apply-decisions.rb src/_data/parts/vw-tpl-1963-08/page-map.yml \
#        src/_data/parts/vw-tpl-1963-08/page-decisions.yml [DECISION_ID ...]
#
# With decision ids, only those decisions are applied. Ruby standard library only.

require_relative "lib/parts"
require_relative "lib/book"

map_path, dec_path, *only = ARGV
abort "usage: apply-decisions.rb PAGE_MAP DECISIONS [ID ...]" unless map_path && dec_path
DECIDABLE = %w[illustration printed_page page_type main_group].freeze

data = Parts.load(map_path)
map = data["pages"]
changed = []
titles = {}
sections = {}
notes = Hash.new { |h, k| h[k] = [] }
(Parts.load(dec_path)["decisions"] || []).each do |d|
  next if only.any? && !only.include?(d["id"])
  (d["illustration_titles"] || {}).each { |num, tt| titles[num.to_s] = [tt["title"], "decision #{d['id']}: #{tt['source']}"] }
  (d["illustration_notes"] || {}).each { |num, n| notes[num.to_s] << n.strip }
  (d["section_titles"] || {}).each { |g, tt| sections[g.to_s] = { "title" => tt["title"], "title_source" => "decision #{d['id']}: #{tt['source']}", "note" => tt["note"] }.compact }
  (d["pages"] || []).each do |dp|
    e = map.find { |p| p["pdf_page"] == dp["pdf_page"] } or abort "decision #{d['id']}: no PDF page #{dp['pdf_page']}"
    next if e["decision"] == d["id"] && DECIDABLE.all? { |f| !dp.key?(f) || e[f] == dp[f] }
    machine = e.slice(*DECIDABLE.select { |f| dp.key?(f) })
    DECIDABLE.each { |f| e[f] = dp[f] if dp.key?(f) }
    e["footer"] = dp["footer"] if dp["footer"]
    e["decision"] = d["id"]
    e["evidence"]["decision"] = "#{d['id']} (#{d['decided']}): machine had #{machine.map { |k, v| "#{k} #{v.inspect}" }.join(', ')}"
    other = map.find { |p| p["illustration"] == e["illustration"] && !p["decision"] && p["illustration_title"] }
    e["illustration_title"] = other && other["illustration_title"]
    e["main_group"] ||= e["printed_page"].to_s[/\A(ST|SP|S|L|\d)-/, 1]
    e["main_group_title"] = (e["main_group"] && Book::MAIN_GROUPS[e["main_group"]]) || e["main_group_title"]
    changed << e["pdf_page"]
  end
end

old = data["illustrations"].to_h { |i| [i["number"], i] }
data["illustrations"] = Book.illustrations(map.reject { |p| p["duplicate_of"] }).map do |i|
  footer_pages = map.select { |p| p.dig("footer", "illustration") == i["number"] && p["illustration"] != i["number"] }.map { |p| p["pdf_page"] }
  was = old[i["number"]] || {}
  # a decided page that now comes first has no title of its own: keep the illustration's title
  %w[title title_source].each { |f| i[f] = was[f] if i[f].nil? }
  i["title"], i["title_source"] = titles[i["number"]] if titles.key?(i["number"])
  i.merge("notes" => only.any? ? (was["notes"] || []) : notes[i["number"]], "footer_says_this_illustration" => footer_pages)
end
# titles for the list pages that belong to no illustration, per main group
data["section_titles"] = sections unless only.any?
Parts.dump(map_path, data)
puts "applied to PDF pages: #{changed.empty? ? 'none (already applied)' : changed.join(', ')}"
