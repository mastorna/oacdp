#!/usr/bin/env ruby
# frozen_string_literal: true

# Builds the document reader's data for "Workshop Equipment for Local
# Manufacture" (the Tools book): src/_data/docs/tools.yml.
#
#   ruby scripts/docs/extract-tools.rb          # write the data file
#   ruby scripts/docs/extract-tools.rb --check  # compare with the original only
#
# The original index (src/_docs_originals/tools.html, unchanged) is a grid:
# one row per tool, its number and links to its scans. It gives the
# structure, word for word: intro, credits, the three boxes, every scan and
# download. Each tool's name, work area, edition and Types come from the
# book itself, read from its pages (data/tools/):
#   list-1967.yml    the "List of Drawings for Local Manufacture", Sept. 1967
#   first-pages.yml  the first page of tools that list doesn't name
# A tool with neither keeps only its number. Nothing is reworded here.

require "cgi"
require "yaml"

Encoding.default_external = Encoding::UTF_8
ROOT = File.expand_path("../..", __dir__)
SRC = File.join(ROOT, "src/_docs_originals/tools.html")
OUT = File.join(ROOT, "src/_data/docs/tools.yml")

def text(html) = CGI.unescapeHTML(html.to_s.gsub(/<[^>]+>/, "")).gsub(/\s+/, " ").strip
def norm(number) = number.to_s.delete(" ").upcase
def slug_of(file) = File.basename(file, File.extname(file))

src = File.read(SRC)
front = src[/\A---\n(.*?)\n---\n/m, 1] or abort "tools: no front matter"
title = YAML.safe_load(front)["title"]
body = src.sub(/\A---\n.*?\n---\n/m, "")
fieldsets = body.scan(%r{<fieldset>.*?</fieldset>}m)
abort "tools: expected 3 boxes, found #{fieldsets.size}" unless fieldsets.size == 3

intro_box = fieldsets[0]
intro = intro_box.scan(%r{<p>(.*?)</p>}m).map { |(p)| p.gsub(/\s+/, " ").strip }
credits = intro_box.scan(%r{<li(?: class="[^"]*")?>(.*?)</li>}m).map { |(li)| text(li) }.reject { |l| l == "CREDITS" }.map do |c|
  # "Alex Kuchta Provider", "Matt Roberds HTML and indexing": a first and
  # last name, then the role as written
  w = c.split
  { "name" => w.first(2).join(" "), "roles" => [w.drop(2).join(" ")] }
end

list = YAML.load_file(File.join(ROOT, "data/tools/list-1967.yml"))["rows"]
LIST_SCANS = list.map { |r| r["scan"] }.uniq.sort
firsts = YAML.load_file(File.join(ROOT, "data/tools/first-pages.yml"))["tools"]
by_number = list.group_by { |r| norm(r["number"]) }

groups = []
tools = []
pages = []
problems = []
fieldsets[1..].each_with_index do |fs, gi|
  legend = text(fs[%r{<legend>(.*?)</legend>}m, 1])
  gid = %w[c 700][gi]
  downloads = fs.scan(%r{<a href="(pdfs/[^"]+)">(.*?)</a>}m).map { |f, l| { "file" => f, "label" => text(l) } }
  # the 600s box has an extra heading "Tools 600-699" inside the Covers box in the original
  group = { "id" => gid, "anchor" => "g#{gid}", "title" => legend, "downloads" => downloads, "sections" => [] }
  groups << group
  if gid == "c"
    # covers and contents: a plain grid of cells
    covers = fs[%r{\A.*?(?=<h3>|</fieldset>)}m]
    covers.scan(%r{<a href="(tools/[^"]+)">(.*?)</a>}m).each do |file, label|
      n = text(label)
      # scans 04-07 hold the book's List of Drawings (September 1967)
      desc = if LIST_SCANS.include?(slug_of(file)) then "List of Drawings for Local Manufacture (September 1967), page #{LIST_SCANS.index(slug_of(file)) + 1} of #{LIST_SCANS.size}"
             elsif n =~ /\A\d+\z/ then "Page #{n} of the front matter"
             else n
             end
      pages << { "file" => file, "slug" => slug_of(file), "label" => n, "group" => gid, "section" => nil, "kind" => "", "description" => desc }
    end
    # the 600s are in the same box after "<h3>Tools 600-699</h3>"
    rest = fs[%r{<h3>(.*?)</h3>(.*)}m, 2]
    next unless rest

    sub = { "id" => "600", "anchor" => "g600", "title" => text(fs[%r{<h3>(.*?)</h3>}m, 1]),
            "downloads" => rest.scan(%r{<a href="(pdfs/[^"]+)">(.*?)</a>}m).map { |f, l| { "file" => f, "label" => text(l) } }, "sections" => [] }
    group["downloads"] = downloads.reject { |d| sub["downloads"].include?(d) }
    groups << sub
    fs = rest
    gid = "600"
    group = sub
  end
  fs.scan(%r{<tr>(.*?)</tr>}m).each do |(tr)|
    cells = tr.scan(%r{<td[^>]*>(.*?)</td>}m).map(&:first)
    number = text(cells.first)
    next unless number.start_with?("VW")

    files = cells.drop(1).filter_map { |c| c[/href="([^"]+)"/, 1] }
    labels = cells.drop(1).filter_map { |c| c =~ /href=/ ? text(c) : nil }
    printed = number.sub(/\AVW/, "VW ")
    listed = by_number[norm(number)] || []
    first = firsts.find { |f| norm(f["number"]).start_with?(norm(number)) && f["scan"] == slug_of(files.first.to_s) }
    t = { "id" => slug_of(files.first.to_s).sub(/-1\z/, ""), "number" => printed }
    if listed.any?
      t["name"] = listed.first["name"]
      t["name_source"] = "list"
      t["areas"] = listed.map { |r| r["group"] }.uniq
      t["edition"] = listed.first["edition"]
      t["types"] = listed.map { |r| r["types"] }.flatten.uniq.sort_by { |x| %w[1 2 3 122 124 126].index(x) }
      t["list_page"] = listed.first["scan"]
      problems << "#{printed}: the list prints different Types in different groups" if listed.map { |r| r["types"] }.uniq.size > 1
      t["types_note"] = "The list prints different Types for this tool in different groups: " + listed.map { |r| "#{r['group']}: #{r['types'].join(', ')}" }.join("; ") if listed.map { |r| r["types"] }.uniq.size > 1
    elsif first
      t["name"] = first["name"]
      t["name_source"] = "first page"
      t["number_printed"] = first["number"] if norm(first["number"]) != norm(number)
      t["types"] = first["types"] if first["types"]
      t["note"] = first["note"] if first["note"]
    else
      problems << "#{printed}: no name in the list or on its first page"
    end
    t["pages"] = files.map { |f| slug_of(f) }
    tools << t
    group["sections"] << { "anchor" => t["id"], "title" => [t["number"], t["name"]].compact.join(" — ") }
    files.each_with_index do |f, i|
      pages << { "file" => f, "slug" => slug_of(f), "label" => labels[i], "group" => gid, "section" => t["id"], "kind" => "",
                 "description" => "#{[t['number'], t['name']].compact.join(' ')}, page #{labels[i]} of #{files.size}" }
    end
  end
end

# tools the 1967 list names that have no scans in the archive
scanned = tools.map { |t| norm(t["number"]) }
unscanned = list.reject { |r| scanned.include?(norm(r["number"])) }.group_by { |r| norm(r["number"]) }.map do |_, rs|
  r = rs.first
  { "number" => r["number"], "name" => r["name"], "areas" => rs.map { |x| x["group"] }.uniq, "edition" => r["edition"],
    "types" => rs.map { |x| x["types"] }.flatten.uniq, "list_page" => r["scan"] }
end

# --- checks against the original ---------------------------------------------
orig_files = body.scan(%r{href="(tools/[^"]+)"}).flatten
problems << "scans: #{orig_files.size} in the original, #{pages.size} here" unless orig_files == pages.map { |p| p["file"] }
orig_pdfs = body.scan(%r{href="(pdfs/[^"]+)"}).flatten
our_pdfs = groups.flat_map { |g| g["downloads"].map { |d| d["file"] } }
problems << "downloads differ: #{orig_pdfs - our_pdfs} / #{our_pdfs - orig_pdfs}" unless orig_pdfs.sort == our_pdfs.sort
problems << "slugs not unique" unless pages.map { |p| p["slug"] }.uniq.size == pages.size
if problems.any?
  warn problems.map { |m| "problem: #{m}" }
  # differing Types between groups are reported, not fatal
  exit 1 if problems.any? { |m| !m.include?("different Types") }
end
puts "tools: #{pages.size} scans, #{tools.size} tools (#{tools.count { |t| t['name_source'] == 'list' }} named by the 1967 list, " \
     "#{tools.count { |t| t['name_source'] == 'first page' }} by their first page), #{unscanned.size} listed without scans, " \
     "#{tools.count { |t| (t['types'] || []).include?('2') }} for Type 2"
exit 0 if ARGV.include?("--check")

doc = {
  "name" => "tools", "title" => title, "source" => "src/_docs_originals/tools.html", "home" => "tools",
  "aliases" => [], "intro" => intro, "credits" => credits, "boxes" => [], "quick_anchors" => [],
  "groups" => groups, "pages" => pages, "tools" => tools, "unscanned" => unscanned,
  "list" => { "title" => "List of Drawings for Local Manufacture", "as_at" => "September 1967", "first_scan" => LIST_SCANS.first, "pages" => LIST_SCANS, "areas" => list.map { |r| r["group"] }.uniq },
  "types" => %w[1 2 3 122 124 126]
}
File.write(OUT, "# Generated by scripts/docs/extract-tools.rb from src/_docs_originals/tools.html and data/tools/.\n" \
                "# Don't edit by hand: rerun the script.\n" + doc.to_yaml(line_width: -1))
puts "wrote #{OUT.sub("#{ROOT}/", '')}"
