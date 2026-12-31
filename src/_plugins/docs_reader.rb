# frozen_string_literal: true

# Document reader for the archive's scanned documents (claude/plans/
# document-viewer-plan.md). For every data file src/_data/docs/<name>.yml
# (made by scripts/docs/extract-index.rb from the original index page in
# src/_docs_originals/) it makes:
#
#   <name>.html           the document's home page, at the old URL: header,
#                         original intro and credits, downloads, and the
#                         contents in the original's structure, searchable;
#   <name>-p/<slug>.html  one reader page per scan, with previous/next.
#
# Page images: `docs_images_bases` (per document, e.g. tools: <url>), then
# `docs_images_base` (a URL holding <name>/<slug>.webp, e.g. a
# separate free Vercel project) or `docs_images_dir` (a local folder of
# <name>/<slug>.webp, copied into the build for local preview). Without
# either, the reader shows the original scan from the archive's own folder
# (damage/01-002.png), as on oacdp.org, where the scans sit next to the site. Original scans
# and archives always link to `scans_base_url` (oacdp.org), as before.
module DocsReader
  class Page < Jekyll::Page
    def initialize(site, dir, name, data)
      @site = site
      @base = site.source
      @dir = dir
      @name = name
      process(name)
      @content = ""
      @data = data
    end
  end

  class Copied < Jekyll::StaticFile
    def initialize(site, src, dest_rel)
      super(site, File.dirname(src), "", File.basename(src))
      @src = src
      @dest_rel = dest_rel
    end

    def path = @src
    def destination(dest) = File.join(dest, @dest_rel)
  end

  # A build that can't show a document's page images (e.g. a preview with no
  # image host for it) keeps the original index page instead of the reader.
  module KeepOriginal
    def keep_original(site, name, doc)
      src = File.join(site.source, doc["source"].sub(%r{\Asrc/}, ""))
      text = File.read(src)
      front = YAML.safe_load(text[/\A---\n(.*?)\n---\n/m, 1] || "") || {}
      pg = Page.new(site, "", "#{name}.html", { "layout" => "default" }.merge(front))
      pg.content = text.sub(/\A---\n.*?\n---\n/m, "")
      site.pages << pg
    end
  end

  class Generator < Jekyll::Generator
    include KeepOriginal
    safe true
    priority :normal

    def generate(site)
      docs = site.data["docs"] || {}
      base = site.config["docs_images_base"]
      local = site.config["docs_images_dir"]
      origin = site.config["scans_base_url"] || ""
      origin = "#{origin}/" unless origin.empty? || origin.end_with?("/")
      bases = site.config["docs_images_bases"] || {}
      skip = site.config["docs_skip"] || []
      docs.each do |name, doc|
        if skip.include?(name)
          keep_original(site, name, doc)
          next
        end
        base = bases[name] || site.config["docs_images_base"]
        listed = doc["pages"]
        # rows without a scan stay on the home page only; a scan listed twice
        # (the end of one group and the start of the next) gets one reader page
        pages = listed.select { |p| p["file"] && !p["repeat"] }
        groups = doc["groups"]
        sizes = {}
        img_dir = local && File.join(local, name)
        if img_dir && File.exist?(File.join(img_dir, "sizes.json"))
          sizes = JSON.parse(File.read(File.join(img_dir, "sizes.json")))
        end
        img_for = lambda do |slug|
          if base then "#{base.chomp("/")}/#{name}/#{slug}.webp"
          elsif img_dir && File.exist?(File.join(img_dir, "#{slug}.webp")) then "../#{name}-img/#{slug}.webp"
          # the archive's own scan: next to the site on oacdp.org, or at
          # docs_images_origin (e.g. http://www.oacdp.org/ for a local build)
          else "#{site.config['docs_images_origin'] || '../'}#{pages.find { |x| x['slug'] == slug }['file']}"
          end
        end
        by_group = pages.group_by { |p| p["group"] }
        listed_by_group = listed.group_by { |p| p["group"] }
        total = pages.size
        pages.each_with_index do |p, i|
          g = groups.find { |x| x["id"] == p["group"] }
          sec = p["section"] && g["sections"]&.find { |s| s["anchor"] == p["section"] }
          # within a group split into sections (Body: damage, paint, sealing),
          # the page strip and the count follow the section
          gp = by_group[p["group"]]
          gp = gp.select { |x| x["section"] == p["section"] } if sec
          gi = gp.index(p)
          w, h = sizes[p["slug"]] || [nil, nil]
          orig_img = !base && !(img_dir && File.exist?(File.join(img_dir, "#{p['slug']}.webp")))
          data = {
            "layout" => "site", "nav" => "library", "doc_page" => true,
            "title" => "#{p['description'].empty? ? "Page #{p['label']}" : p['description']} · #{doc['title']}",
            "scripts" => ["../assets/doc-reader.js"], "root" => "../",
            "doc" => { "name" => name, "title" => doc["title"] },
            "pg" => p, "group" => g, "section" => sec,
            "prev" => i.positive? ? pages[i - 1] : nil, "next" => pages[i + 1],
            "index" => i + 1, "total" => total, "group_index" => gi + 1, "group_total" => gp.size,
            "group_pages" => gp, "img" => img_for.call(p["slug"]), "img_w" => w, "img_h" => h, "img_original" => orig_img,
            "original" => "#{origin}#{p['file']}", "downloads" => [g["download"], *g["more_downloads"]].compact.map { |d| { "url" => "#{origin}#{d['file']}", "label" => d["label"] } },
            "kind_label" => doc["kind_label"], "disclaimer" => doc["disclaimer"]
          }
          pg = Page.new(site, "#{name}-p", "#{p['slug']}.html", data)
          pg.content = "{% include doc-page.html %}"
          site.pages << pg
        end
        home = site.pages.find { |x| x.url == "/#{name}.html" }
        # a book of tools has its own home page: one entry per tool
        home_include = doc["tools"] ? "doc-home-tools.html" : "doc-home.html"
        home_data = {
          "layout" => "site", "nav" => "library", "title" => doc["title"], "doc_home" => true,
          "scripts" => ["assets/doc-reader.js"], "doc" => doc,
          "origin" => origin, "pages_by_group" => listed_by_group, "scan_count" => pages.size
        }
        if home
          home.data.merge!(home_data)
          home.content = "{% include #{home_include} %}"
        else
          hp = Page.new(site, "", "#{name}.html", home_data)
          hp.content = "{% include #{home_include} %}"
          site.pages << hp
        end
        # the first viewer, for Main Group 6 only, is folded into this reader:
        # its addresses (5867g6-305.html) open the same scan here
        old_viewer = site.collections["scans#{name.delete_suffix('part')}g6"]
        if old_viewer
          slugs = pages.map { |p| p["slug"] }
          moved, kept = old_viewer.docs.partition { |d| slugs.include?(d.basename_without_ext) }
          old_viewer.docs.replace(kept)
          moved.each do |d|
            ap = Page.new(site, "", File.basename(d.url), { "layout" => nil, "target" => "#{name}-p/#{d.basename_without_ext}.html", "doc_title" => doc["title"], "sitemap" => false })
            ap.content = "{% include doc-alias.html %}"
            site.pages << ap
          end
        end
        # old URLs that were copies of this page now send the visitor here,
        # keeping the part after # (an anchor on the old page)
        (doc["aliases"] || []).each do |a|
          old = site.pages.find { |x| x.url == "/#{a}.html" }
          site.pages.delete(old) if old
          ap = Page.new(site, "", "#{a}.html", { "layout" => nil, "target" => "#{name}.html", "doc_title" => doc["title"], "sitemap" => false })
          ap.content = "{% include doc-alias.html %}"
          site.pages << ap
        end
        next unless img_dir && !base && File.directory?(img_dir)

        Dir[File.join(img_dir, "*.webp")].sort.each do |f|
          site.static_files << Copied.new(site, f, File.join("#{name}-img", File.basename(f)))
        end
      end
    end
  end
end
