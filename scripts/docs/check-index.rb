#!/usr/bin/env ruby
# frozen_string_literal: true

# Checks a document reader data file (src/_data/docs/<name>.yml) against the
# original index page it came from (src/_docs_originals/<name>.html), so the
# reader can never drop, add or change a page without it showing up here.
#
#   ruby scripts/docs/check-index.rb damage
#
# Checks: every scan linked anywhere in the original is a page in the data,
# and nothing else is; the quick and full indexes agree; each page's label,
# "applies to" and description match the original row exactly; every old
# anchor (#quick, #full, #q1, #f8a, ...) is kept; titles, intro and credits
# match. Exits non-zero on any difference.

require "yaml"
require "cgi"

name = ARGV[0] or abort "usage: check-index.rb NAME"
root = File.expand_path("../..", __dir__)
html = File.read(File.join(root, "src/_docs_originals/#{name}.html"))
data = YAML.load_file(File.join(root, "src/_data/docs/#{name}.yml"))
txt = ->(s) { CGI.unescapeHTML(s.to_s.gsub(/<[^>]+>/, "")).gsub(/\s+/, " ").strip }
errors = []

dir = data["pages"].first["file"].split("/").first
linked = html.scan(%r{href="(#{Regexp.escape(dir)}/[^"]+)"}).flatten
files = data["pages"].map { |p| p["file"] }
errors << "duplicate pages in data: #{files.tally.select { |_, n| n > 1 }.keys}" if files.uniq.size != files.size
missing = linked.uniq - files
extra = files - linked.uniq
errors << "scans linked in the original but missing from the data: #{missing}" if missing.any?
errors << "pages in the data not linked in the original: #{extra}" if extra.any?

quick = html[%r{<legend id="quick">.*?</fieldset>}m].scan(%r{href="(#{Regexp.escape(dir)}/[^"]+)"}).flatten
full = html[%r{<legend id="full">.*?</fieldset>}m].scan(%r{href="(#{Regexp.escape(dir)}/[^"]+)"}).flatten
errors << "quick index lists #{(quick - full).size} scans the full index doesn't: #{quick - full}" if (quick - full).any?
errors << "full index lists #{(full - quick).size} scans the quick index doesn't: #{full - quick}" if (full - quick).any?
errors << "full index order differs from the data" if full != files

rows = html.scan(%r{<td class="pageIndex"><a href="([^"]+)">(.*?)</a></td>\s*<td class="pageType">(.*?)</td>\s*<td class="pageDesc">(.*?)</td>}m)
errors << "#{rows.size} full-index rows, #{files.size} pages in the data" if rows.size != files.size
by_file = data["pages"].to_h { |p| [p["file"], p] }
rows.each do |file, label, applies, desc|
  p = by_file[file] or next
  { "label" => label, "applies" => applies, "description" => desc }.each do |k, v|
    errors << "#{file} #{k}: original #{txt[v].inspect}, data #{p[k].inspect}" if txt[v] != p[k]
  end
end

anchors = html.scan(/id="([^"]+)"/).flatten
kept = %w[quick full] + data["groups"].flat_map { |g| [g["anchor"], g["quick_anchor"]] + (g["sections"] || []).map { |s| s["anchor"] } }
errors << "anchors in the original not kept: #{anchors - kept}" if (anchors - kept).any?

errors << "title differs" unless html.include?("title: #{data['title']}")
data["intro"].each { |para| errors << "intro paragraph not found in the original: #{para[0, 60]}..." unless html.gsub(/\s+/, " ").include?(para) }
data["credits"].each { |c| errors << "credit not found: #{c['name']}" unless txt[html].include?("#{c['name']}: #{c['roles'].join(', ')}") }

if errors.empty?
  puts "#{name}: OK (#{files.size} pages, #{data['groups'].size} groups, #{kept.size} anchors, #{data['credits'].size} credits match the original)"
else
  puts errors.map { |e| "#{name}: #{e}" }
  exit 1
end
