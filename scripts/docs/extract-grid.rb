#!/usr/bin/env ruby
# frozen_string_literal: true

# Builds the document reader's data for the archive's "grid" pages: a short
# document whose index is a grid of scan links, sometimes with a brief
# contents list that points into the grid (wog69, wog72, solex, so42, ba4).
#
#   ruby scripts/docs/extract-grid.rb wog69          # write src/_data/docs/wog69.yml
#   ruby scripts/docs/extract-grid.rb wog69 --check  # compare with the original only
#
# Kept word for word from src/_docs_originals/<name>.html: the title, the
# intro paragraphs, the credits, the other boxes (archive downloads, a list
# of sections) and every scan in grid order with its label. A brief
# contents list becomes the reader's chapters: each entry starts at the
# scan its anchor (#p5, #q11) sits on. Entries that point back to an
# earlier scan (solex's "Operating Faults, p 35" links #q25) are listed as
# printed but don't start a chapter. Nothing is reworded here.

require "cgi"
require "yaml"

Encoding.default_external = Encoding::UTF_8
ROOT = File.expand_path("../..", __dir__)

def text(html) = CGI.unescapeHTML(html.to_s.gsub(/<[^>]+>/, "")).gsub(/\s+/, " ").strip
def slug_of(file) = File.basename(file, File.extname(file))

name = ARGV.first or abort "usage: extract-grid.rb NAME [--check]"
src_rel = "src/_docs_originals/#{name}.html"
src = File.read(File.join(ROOT, src_rel))
title = YAML.safe_load(src[/\A---\n(.*?)\n---\n/m, 1])["title"]
body = src.sub(/\A---\n.*?\n---\n/m, "")
fieldsets = body.scan(%r{<fieldset>.*?</fieldset>}m)
problems = []

first = fieldsets.shift
intro = first.scan(%r{<p>(.*?)</p>}m).map { |(p)| p.gsub(/\s+/, " ").strip }
credits = first.scan(%r{<li(?: class="[^"]*")?>(.*?)</li>}m).map { |(li)| text(li) }.reject { |l| l == "CREDITS" }.map do |c|
  if c.include?(":")
    who, role = c.split(":", 2).map(&:strip)
    { "name" => who, "roles" => role.split(",").map(&:strip) }
  else
    { "line" => c } # "Matt Roberds PNG conversion": kept as written
  end
end

grid_box = fieldsets.find { |f| f.include?("<table") } or abort "#{name}: no grid"
brief_box = fieldsets.find { |f| f != grid_box && f =~ %r{<a href="#} }
boxes = (fieldsets - [grid_box, brief_box]).map do |f|
  { "legend" => text(f[%r{<legend>(.*?)</legend>}m, 1]),
    "paragraphs" => f.scan(%r{<p>(.*?)</p>}m).map { |(p)| p.gsub(/\s+/, " ").strip },
    "lines" => f.scan(%r{<li>(?!\s*<a)(.*?)</li>}m).map { |(l)| text(l) },
    "links" => f.scan(%r{<li>\s*<a href="([^"#][^"]*)">(.*?)</a>\s*</li>}m).map { |h, l| { "file" => h, "label" => text(l) } } }
end
# a grid box can carry a list too (so42's "Sections" list above its grid)
# (and ba4's download link sits in its grid box)
grid_lines = grid_box.scan(%r{<li>(?!\s*<a)(.*?)</li>}m).map { |(l)| text(l) }
grid_links = grid_box.scan(%r{<li>\s*<a href="([^"#][^"]*)">(.*?)</a>\s*</li>}m).map { |h, l| { "file" => h, "label" => text(l) } }
if grid_lines.any? || grid_links.any?
  boxes << { "legend" => text(grid_box[%r{<legend>(.*?)</legend>}m, 1]), "paragraphs" => [], "lines" => grid_lines, "links" => grid_links }
end

# every scan, in grid order, with the anchor of its cell
cells = grid_box.scan(%r{<td([^>]*)>(.*?)</td>}m)
scans = cells.filter_map do |attrs, inner|
  file = inner[/href="([^"]+)"/, 1] or next
  { "file" => file, "slug" => slug_of(file), "label" => text(inner), "anchor" => attrs[/id="([^"]+)"/, 1] }
end
problems << "slugs not unique" unless scans.map { |s| s["slug"] }.uniq.size == scans.size

# chapters from the brief contents (nested lists become sub-entries)
brief = []
if brief_box
  brief_box.scan(%r{<li>\s*<a href="#([^"]+)">(.*?)</a>}m).each do |anchor, label|
    at = scans.index { |s| s["anchor"] == anchor }
    problems << "brief contents points to ##{anchor}, which no scan has" unless at
    brief << { "anchor" => anchor, "title" => text(label), "at" => at }
  end
end
chapters = []
brief.each do |b|
  next unless b["at"]
  next if chapters.any? && b["at"] <= chapters.last["at"] # an earlier scan: listed, but no new chapter
  chapters << b
end

group = { "id" => "all", "anchor" => "pages", "title" => text(grid_box[%r{<legend>(.*?)</legend>}m, 1]), "sections" => [] }
pages = scans.each_with_index.map do |s, i|
  ch = chapters.reverse.find { |c| c["at"] <= i }
  { "file" => s["file"], "slug" => s["slug"], "label" => s["label"], "group" => "all",
    "section" => ch && "c-#{ch['anchor']}", "kind" => "",
    "description" => ch ? "#{ch['title']} (page #{s['label']})" : "Page #{s['label']}" }
end
chapters.each { |c| group["sections"] << { "anchor" => "c-#{c['anchor']}", "title" => c["title"] } }
group.delete("sections") if group["sections"].empty?

# --- checks against the original ---------------------------------------------
linked = body.scan(%r{href="(#{Regexp.escape(name)}/[^"]+)"}).flatten
problems << "scans: #{linked.size} linked in the original, #{pages.size} here" unless linked == pages.map { |p| p["file"] }
intro.each { |p| problems << "intro paragraph not in the original" unless body.gsub(/\s+/, " ").include?(p) }
old_anchors = body.scan(/id="([^"]+)"/).flatten
problems << "anchors not kept: #{old_anchors - scans.map { |s| s['anchor'] }.compact}" if (old_anchors - scans.map { |s| s["anchor"] }.compact).any?
if problems.any?
  warn problems.map { |m| "#{name}: problem: #{m}" }
  exit 1
end
puts "#{name}: OK (#{pages.size} scans, #{brief.size} brief-contents entries, #{chapters.size} chapters, #{credits.size} credits, #{boxes.size} other boxes)"
exit 0 if ARGV.include?("--check")

doc = { "name" => name, "generator" => "grid", "title" => title, "source" => src_rel, "kind_label" => nil, "aliases" => [],
        "intro" => intro, "credits" => credits, "boxes" => boxes, "quick_anchors" => [],
        "brief" => brief.map { |b| { "anchor" => b["anchor"], "title" => b["title"], "slug" => b["at"] && scans[b["at"]]["slug"] } },
        "grid_anchors" => scans.filter_map { |s| s["anchor"] && { "anchor" => s["anchor"], "slug" => s["slug"] } },
        "groups" => [group], "pages" => pages }
File.write(File.join(ROOT, "src/_data/docs/#{name}.yml"),
           "# Generated by scripts/docs/extract-grid.rb from #{src_rel}.\n# Don't edit by hand: rerun the script.\n" + doc.to_yaml(line_width: -1))
puts "wrote src/_data/docs/#{name}.yml"
