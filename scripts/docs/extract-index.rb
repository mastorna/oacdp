#!/usr/bin/env ruby
# frozen_string_literal: true

# Reads one of the archive's old document index pages (kept unchanged under
# src/_docs_originals/) and writes its structure as data for the document
# reader: src/_data/docs/<name>.yml.
#
#   ruby scripts/docs/extract-index.rb damage
#   ruby scripts/docs/extract-index.rb progref4061 --aliases progref,progref61
#
# What it keeps, word for word: the title, the intro paragraphs (with their
# links), any other boxes before the indexes (a dedication), the credits,
# every heading of the full index (groups, sub-sections and in-table
# anchors) with its anchor, and for every row its scan file (or none, for a
# page the archive doesn't have), the second column and the description.
# The quick index's anchors and each group's download (section archive or
# PDF) are kept too, so old links (damage.html#q1, progref4061.html#fp)
# still land somewhere. Nothing is reworded or corrected here.
#
# --aliases names other old URLs that are copies of this page; the reader
# turns them into pages that send the visitor to this one.
#
# Only the Ruby standard library is used: the old pages are hand-written,
# regular HTML, read here with patterns. Anything the patterns don't
# recognise stops the run with the line it couldn't read.

require "yaml"
require "cgi"

module DocIndex
  # What the second column of the full index means, where the original page
  # says so. Damage Numbers: "the second column indicates what models each
  # page applies to". Elsewhere it is the kind of page (table, Special).
  KIND_LABEL = { "damage" => "applies to", "ebersp" => "Types" }.freeze

  module_function

  def text(html)
    CGI.unescapeHTML(html.to_s.gsub(/<[^>]+>/, "")).gsub(/\s+/, " ").strip
  end

  def squash(html) = html.gsub(/\s+/, " ").strip

  def box(fieldset)
    legend = text(fieldset[%r{<legend[^>]*>(.*?)</legend>}m, 1])
    # a safety disclaimer (ebersp) is kept apart, with its heading, so the
    # reader can show it as prominently as the original does
    fieldset = fieldset.sub(%r{<div class="disclaimer">.*?</div>}m, "")
    paras = fieldset.scan(%r{<p>(.*?)</p>}m).map { |(p)| squash(p) }
    lis = fieldset.scan(%r{<li(?: class="[^"]*")?>(.*?)</li>}m).map { |(li)| text(li) }
    lis.reject! { |l| l == "CREDITS" }
    links = fieldset.scan(%r{<li>\s*<a href="([^"]+)">(.*?)</a>\s*</li>}m).map { |f, l| { "file" => f, "label" => text(l) } }
    lis -= links.map { |l| l["label"] }
    { "legend" => legend, "paragraphs" => paras, "lines" => lis, "links" => links }
  end

  def disclaimer(fieldset)
    d = fieldset[%r{<div class="disclaimer">(.*?)</div>}m, 1] or return nil
    { "title" => text(d[%r{<h3>(.*?)</h3>}m, 1]), "paragraphs" => d.scan(%r{<p>(.*?)</p>}m).map { |(p)| squash(p) } }
  end

  def parse(src, name, aliases: [])
    front = src[/\A---\n(.*?)\n---\n/m, 1] or abort "#{name}: no front matter"
    title = YAML.safe_load(front)["title"]
    # an empty cell is sometimes written <td /> (type1part)
    body = src.sub(/\A---\n.*?\n---\n/m, "").gsub(%r{<td(\s[^>]*)?\s*/>}, "<td\\1></td>")
    fieldsets = body.scan(%r{<fieldset>.*?</fieldset>}m)
    idx = fieldsets.index { |f| f.include?("<legend>Indexes</legend>") } or abort "#{name}: no Indexes box"
    first = box(fieldsets[0])
    credits = first["lines"].map do |c|
      next { "line" => c } unless c.include?(":") # "Karl von Salzen (RIP) Provider": kept as written
      who, role = c.split(":", 2).map(&:strip)
      { "name" => who, "roles" => role.to_s.split(",").map(&:strip) }
    end
    extras = fieldsets[1...idx].map { |f| box(f) }

    # titles of anchors, from the Indexes box (e.g. #fp "Production Figures")
    names = fieldsets[idx].scan(%r{<a href="#([^"]+)">(.*?)</a>}m).to_h { |a, t| [a, text(t)] }

    quick = body[%r{<legend id="quick">.*?</fieldset>}m] or abort "#{name}: no quick index"
    full = body[%r{<legend id="full">.*?</fieldset>}m] or abort "#{name}: no full index"

    corr_file = File.expand_path("../../data/docs/#{name}-corrections.yml", __dir__)
    corr = File.exist?(corr_file) ? YAML.load_file(corr_file) : {}
    moved = corr["downloads"] || {}
    downloads = {}
    quick.scan(%r{<h3 id="(q[^"]*)">(.*?)</h3>(.*?)(?=<h3|</fieldset>)}m).each do |id, _h, rest|
      ul = rest[%r{\A\s*<ul>(.*?)</ul>}m, 1]
      next unless ul
      # a group can list several files (5867part: colours, supplements ... under
      # Main Group 1); links to web pages aren't downloads
      files = ul.scan(%r{<a href="([^"]+)">(.*?)</a>}m).reject { |href, _| href.end_with?(".html") }
      files.each do |href, label|
        key = moved[href] || id.sub(/\Aq/, "")
        list = (downloads[key] ||= [])
        list << { "file" => href, "label" => text(label) } unless list.any? { |d| d["file"] == href }
      end
    end
    quick_ids = quick.scan(/id="([^"]+)"/).flatten.uniq

    groups = []
    pages = []
    cur = nil
    sub = nil
    full.scan(%r{<h([34])(?: id="([^"]+)")?>(.*?)</h\1>|<tr>(.*?)</tr>}m).each do |lvl, id, head, row|
      if lvl == "3"
        # a heading without an anchor (ebersp: "Cover Page and Index") gets an id of its own
        key = id ? id.sub(/\Af/, "") : "front"
        id ||= "ffront"
        cur = { "id" => key, "anchor" => id, "quick_anchor" => "q#{key}", "title" => text(head),
                "download" => downloads[key]&.first, "more_downloads" => downloads[key]&.drop(1), "sections" => [] }
        groups << cur
        sub = nil
      elsif lvl == "4"
        abort "#{name}: sub-heading #{id} before any group" unless cur
        sub = { "anchor" => id, "title" => text(head) }
        cur["sections"] << sub
      elsif row
        abort "#{name}: table row before any group" unless cur
        cells = row.scan(%r{<td([^>]*)>(.*?)</td>}m)
        next if cells.empty?
        # a row may have no second column (ebersp's cover pages)
        abort "#{name}: row with #{cells.size} cells: #{text(row)}" unless [2, 3].include?(cells.size)
        cells.insert(1, ["", ""]) if cells.size == 2
        first_attrs, first_cell = cells[0]
        if (anchor = first_attrs[/id="([^"]+)"/, 1])
          # an anchor inside a table starts a section (e.g. #fp)
          sub = { "anchor" => anchor, "title" => names[anchor] || text(first_cell) }
          cur["sections"] << sub
        end
        file = first_cell[%r{<a href="([^"]+)"}, 1]
        label = text(first_cell)
        entry = { "label" => label, "group" => cur["id"], "section" => sub && sub["anchor"],
                  "kind" => text(cells[1][1]), "description" => text(cells[2][1]) }
        if file
          entry = { "file" => file, "slug" => File.basename(file, ".*") }.merge(entry)
        else
          entry["missing"] = true # listed in the original, but the archive has no scan
        end
        pages << entry
      end
    end
    groups.each { |g| g.delete("sections") if g["sections"].empty? }
    groups.each { |g| g.delete("download") unless g["download"] }
    groups.each { |g| g.delete("more_downloads") if g["more_downloads"].nil? || g["more_downloads"].empty? }
    # Corrections where the index links the wrong scan, settled on the scans
    # themselves (data/docs/<name>-corrections.yml). The original's link is
    # kept in index_file, so the reader can say the index differed.
    unless corr.empty?
      # the right scan under the wrong page label: the label printed on the scan replaces it
      (corr["labels"] || []).each do |c|
        row = pages.find { |p| p["label"] == c["label"] && p["file"] == c["index_file"] && !p["index_label"] } or abort "#{name}: label #{c['label']}: no row links #{c['index_file']}"
        row.merge!("label" => c["printed"], "index_label" => c["label"], "correction" => c["evidence"])
      end
      (corr["corrections"] || []).each do |c|
        row = pages.find { |p| p["label"] == c["label"] && p["file"] == c["index_file"] } or abort "#{name}: correction #{c['label']}: no row links #{c['index_file']}"
        row.merge!("file" => c["file"], "slug" => File.basename(c["file"], ".*"), "index_file" => c["index_file"], "correction" => c["evidence"])
      end
      (corr["editions"] || []).each do |c|
        i = pages.index { |p| p["label"] == c["label"] && p["file"] == c["index_file"] } or abort "#{name}: edition #{c['label']}: no row links #{c['index_file']}"
        row = pages[i]
        older = row.merge("file" => c["index_file"], "slug" => File.basename(c["index_file"], ".*"), "added" => true,
                          "description" => "#{row['description']} (older edition)", "correction" => c["evidence"])
        row.merge!("file" => c["file"], "slug" => File.basename(c["file"], ".*"), "index_file" => c["index_file"], "correction" => c["evidence"])
        pages.insert(i + 1, older)
      end
      # listed and linked, but the archive has no such file: a row without a scan
      (corr["no_scan"] || []).each do |c|
        row = pages.find { |p| p["label"] == c["label"] && p["file"] == c["index_file"] } or abort "#{name}: no_scan #{c['label']}: no row links #{c['index_file']}"
        row.delete("file")
        row.delete("slug")
        row.merge!("missing" => true, "index_file" => c["index_file"], "correction" => c["evidence"])
      end
    end
    # A scan of two facing pages can end one group and start the next, so the
    # original lists it twice (5867part: 021, 185 ...). The later row is kept
    # in the contents and opens the same reader page.
    seen = {}
    pages.each do |p|
      next unless p["slug"]
      p["repeat"] = true if seen[p["slug"]]
      seen[p["slug"]] = true
    end

    { "name" => name, "title" => title, "source" => "src/_docs_originals/#{name}.html",
      "kind_label" => KIND_LABEL[name], "aliases" => aliases, "intro" => first["paragraphs"], "disclaimer" => disclaimer(fieldsets[0]),
      "credits" => credits, "boxes" => extras, "quick_anchors" => quick_ids,
      "groups" => groups, "pages" => pages }
  end
end

if $PROGRAM_NAME == __FILE__
  name = ARGV[0] or abort "usage: extract-index.rb NAME [--aliases a,b]"
  aliases = (i = ARGV.index("--aliases")) ? ARGV[i + 1].to_s.split(",") : []
  root = File.expand_path("../..", __dir__)
  src = File.read(File.join(root, "src/_docs_originals/#{name}.html"))
  data = DocIndex.parse(src, name, aliases: aliases)
  out = File.join(root, "src/_data/docs/#{name}.yml")
  File.write(out, "# Generated by scripts/docs/extract-index.rb from #{data['source']}.\n" \
                  "# Don't edit by hand: rerun the script. scripts/docs/check-index.rb compares it with the original.\n" +
                  data.to_yaml(line_width: -1))
  scans = data["pages"].count { |p| p["file"] }
  puts "#{out}: #{data['groups'].size} groups, #{scans} scans, #{data['pages'].size - scans} listed without a scan, #{data['credits'].size} credits"
end
