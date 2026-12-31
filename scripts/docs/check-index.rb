#!/usr/bin/env ruby
# frozen_string_literal: true

# Checks a document reader data file (src/_data/docs/<name>.yml) against the
# original index page it came from (src/_docs_originals/<name>.html), so the
# reader can never drop, add or change a page without it showing up here.
#
#   ruby scripts/docs/check-index.rb damage     (or: --all)
#
# Checks: every scan linked anywhere in the original is a page in the data,
# and nothing else is; the quick and full indexes list the same scans; each
# full-index row's label, second column and description match exactly, in
# the same order, rows without a scan included; every old anchor is kept;
# title, intro, other boxes and credits match; downloads are the original's.
# Exits non-zero on any difference.

require "yaml"
require "cgi"

def check(name, root)
  html = File.read(File.join(root, "src/_docs_originals/#{name}.html")).gsub(%r{<td(\s[^>]*)?\s*/>}, "<td\\1></td>")
  data = YAML.load_file(File.join(root, "src/_data/docs/#{name}.yml"))
  txt = ->(s) { CGI.unescapeHTML(s.to_s.gsub(/<[^>]+>/, "")).gsub(/\s+/, " ").strip }
  flat = html.gsub(/\s+/, " ")
  errors = []

  scans = data["pages"].select { |p| p["file"] && !p["repeat"] }
  notes = []
  dirs = scans.map { |p| p["file"].split("/").first }.uniq
  pat = %r{href="((?:#{dirs.map { |d| Regexp.escape(d) }.join('|')})/[^"]+)"}
  linked = html.scan(pat).flatten.uniq
  files = scans.map { |p| p["file"] }
  # a corrected row's original link stays a known scan of the original
  files |= data["pages"].filter_map { |p| p["index_file"] }
  errors << "duplicate scans in data" if scans.map { |p| p["file"] }.uniq.size != scans.size
  errors << "scans linked in the original but missing from the data: #{linked - files}" if (linked - files).any?
  errors << "pages in the data not linked in the original: #{files - linked}" if (files - linked).any?
  fixes = data["pages"].count { |p| p["correction"] }
  notes << "#{fixes} rows use a recorded correction (data/docs/#{name}-corrections.yml)" if fixes.positive?

  quick = html[%r{<legend id="quick">.*?</fieldset>}m].scan(pat).flatten
  full = html[%r{<legend id="full">.*?</fieldset>}m]
  fullscans = full.scan(pat).flatten
  # a difference between the original's own two indexes is reported, not a failure
  notes << "the original's quick index lists scans its full index doesn't: #{quick - fullscans}" if (quick - fullscans).any?
  notes << "the original's full index lists scans its quick index doesn't: #{fullscans - quick}" if (fullscans - quick).any?

  rows = full.scan(%r{<tr>(.*?)</tr>}m).map { |(r)| r.scan(%r{<td[^>]*>(.*?)</td>}m).flatten }.reject(&:empty?)
  # rows added by a recorded correction (an older edition kept as a second page) aren't in the original
  listed = data["pages"].reject { |p| p["added"] }
  errors << "#{rows.size} full-index rows, #{listed.size} rows in the data" if rows.size != listed.size
  rows.zip(listed).each_with_index do |(cells, p), i|
    next unless p
    p = p.merge("file" => p["index_file"]) if p["index_file"] # corrected: compare with what the index links
    p = p.merge("label" => p["index_label"]) if p["index_label"]
    cells = [cells[0], "", cells[1]] if cells.size == 2
    want = { "file" => cells[0][/href="([^"]+)"/, 1], "label" => txt[cells[0]], "kind" => txt[cells[1]], "description" => txt[cells[2]] }
    want.each { |k, v| errors << "row #{i + 1} #{k}: original #{v.inspect}, data #{p[k].inspect}" if v != p[k] }
  end

  anchors = html.scan(/id="([^"]+)"/).flatten.uniq
  kept = %w[quick full] + data["quick_anchors"] + data["groups"].flat_map { |g| [g["anchor"]] + (g["sections"] || []).map { |s| s["anchor"] } }
  errors << "anchors in the original not kept: #{anchors - kept}" if (anchors - kept).any?

  errors << "title differs" unless html.include?("title: #{data['title']}")
  (data["intro"] + data["boxes"].flat_map { |b| b["paragraphs"] }).each do |para|
    errors << "paragraph not found in the original: #{para[0, 60]}..." unless flat.include?(para)
  end
  data["credits"].each do |c|
    want = c["line"] || "#{c['name']}: #{c['roles'].join(', ')}"
    errors << "credit not found: #{want}" unless txt[html].include?(want)
  end
  (data["disclaimer"] ? data["disclaimer"]["paragraphs"] : []).each do |para|
    errors << "disclaimer paragraph not found: #{para[0, 60]}" unless flat.include?(para)
  end
  errors << "the original's disclaimer is missing" if html.include?('class="disclaimer"') && !data["disclaimer"]
  data["groups"].each do |g|
    [g["download"], *g["more_downloads"]].compact.each do |d|
      errors << "download #{d['file']} not in the original" unless html.include?(%(href="#{d['file']}"))
    end
  end
  have = data["groups"].flat_map { |g| [g["download"], *g["more_downloads"]].compact.map { |d| d["file"] } }
  lost = html[%r{<legend id="quick">.*?</fieldset>}m].scan(%r{href="((?:pdfs|zips)/[^"]+)"}).flatten.uniq - have
  errors << "downloads in the original's quick index missing from the data: #{lost}" if lost.any?

  notes.each { |n| puts "#{name}: note: #{n}" }
  if errors.empty?
    puts "#{name}: OK (#{scans.size} scans, #{data["pages"].count { |p| !p["file"] }} listed without a scan, #{data["pages"].count { |p| p["repeat"] }} listed twice, #{data['groups'].size} groups, #{kept.uniq.size} anchors, #{data['credits'].size} credits match the original)"
    true
  else
    puts errors.map { |e| "#{name}: #{e}" }
    false
  end
end

root = File.expand_path("../..", __dir__)
names = ARGV == ["--all"] ? Dir[File.join(root, "src/_data/docs/*.yml")].map { |f| File.basename(f, ".yml") }.sort : ARGV
abort "usage: check-index.rb NAME... | --all" if names.empty?
# the Tools book has its own extractor, which checks itself against the original
ok = names.map do |n|
  if n == "tools"
    system("ruby", File.join(root, "scripts/docs/extract-tools.rb"), "--check")
  elsif YAML.load_file(File.join(root, "src/_data/docs/#{n}.yml"))["generator"] == "grid"
    system("ruby", File.join(root, "scripts/docs/extract-grid.rb"), n, "--check")
  else
    check(n, root)
  end
end.all?
exit(ok ? 0 : 1)
