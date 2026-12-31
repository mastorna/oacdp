# frozen_string_literal: true

# Barndoor shelf (demo): the 1950–54 Spare Parts List next to the August 1963
# book. Runs only when the build config has a `barndoor` section:
#
#   barndoor:
#     book_dir: data/parts/vw-5054          # book.yml, catalog/, page-readings/
#     scans_dir: /home/claude/work/bd-scans  # page-NNN.jpg (not in git)
#     drawings_dir: /home/claude/work/bd-drawings  # pdf-NNN.json traced drawings
#
# Makes parts/barndoor.html (the shelf), one page per Bildtafel, and
# parts/barndoor-pages.json for the page viewer; links each Bildtafel and its
# 1963 counterpart both ways. Plan: claude/plans/type2-1950-67-plan.md.
module BarndoorPreview
  class Generator < Jekyll::Generator
    safe true
    priority :low # after PartsPreview, whose pages it links to

    def generate(site)
      cfg = site.config["barndoor"] or return
      return unless site.config["parts_preview"]
      repo = File.expand_path("..", site.source)
      path = ->(k) { File.expand_path(cfg.fetch(k), repo) }
      book_dir = path.call("book_dir")
      scans = path.call("scans_dir")  # page-KEY.png, the cleaned web copies
      drawings = path.call("drawings_dir")
      book = PartsPreview.load_yaml(File.join(book_dir, "book.yml"))
      edition = book["edition"]
      parts_home = site.pages.find { |p| p.dir.sub(%r{/\z}, "") == "/parts" && p.name == "index.html" }
      # The same group menu as the 1955–67 shelf. The Barndoor book has main groups
      # 1–9 and 0; its standard parts and SP sets are one addendum; it has no
      # lacquers (L) or special models (S) sections.
      groups = ((parts_home&.data || {})["groups"] || []).map do |g|
        case g["id"].to_s
        when /\A\d\z/ then g
        when "ST", "SP" then g.merge("href" => "bd-addendum.html")
        else g.merge("absent" => "Not in the 1950–54 book")
        end
      end

      listing = PartsPreview.load_yaml(File.join(book_dir, "pages.yml"))
      bpages = listing["pages"]
      by_n = bpages.to_h { |p| [p["pdf"], p] }
      ext = cfg["scan_ext"] || "png"
      img_of = ->(p) { "#{cfg['scans_base'] || 'scans/'}bd-#{p['key']}.#{ext}" }
      page_info = lambda do |n|
        p = by_n.fetch(n) { raise "Barndoor page #{n} not in pages.yml" }
        { "pdf" => n, "label" => p["label"], "type" => p["type"] == "diagram" ? "drawing" : p["type"], "w" => p["w"], "h" => p["h"], "img" => img_of.call(p) }
      end
      fixes = book["title_fixes"] || {}
      later_of = book["later"] || {}

      summaries = []
      listing["illustrations"].each do |i|
        i = i.merge("title" => fixes[i["number"]] || i["title"])
        cat = File.join(book_dir, "catalog", "#{i['slug']}.yml")
        data = File.exist?(cat) ? PartsPreview.load_yaml(cat) : { "rows" => [] }
        rows = data["rows"].map do |r|
          pr = PartsPreview.row_for_page(r, :machine)
          # read line by line from the page; only a doubtful reading gets a tag
          pr["conf"] = r["unsure"] ? "check" : "ai"
          pr["why"] = r["unsure"] ? ["claude_page_unsure"] : []
          pr["types"] = r["types"]
          pr["ranges"] = [{ "f" => nil, "t" => nil }]
          pr["unparsed"] = false
          pr["engine"] = false
          pr
        end
        stage_pages = (i["drawing_pages"] + i["list_pages"]).map { |n| page_info.call(n) }
        traced = rows.empty? ? [] : i["drawing_pages"].filter_map do |n|
          f = File.join(drawings, format("pdf-%03d.json", n))
          next unless File.exist?(f)
          j = JSON.parse(File.read(f))
          dp = page_info.call(n)
          raise "#{f}: traced from #{j['img_px'].inspect}, pages.yml says #{[dp['w'], dp['h']].inspect}" unless j["img_px"] == [dp["w"], dp["h"]]
          { "json" => j, "frame" => j["frame"], "img_w" => dp["w"], "img_h" => dp["h"],
            "scan" => { "img" => dp["img"], "pdf" => n, "label" => dp["label"] } }
        end
        living = traced.empty? ? nil : PartsPreview.drawing_for(traced)
        if living
          keys = rows.map { |r| r["key"].to_s }.to_set
          gap = (book["not_in_scan"] || {})[i["number"]] || {}
          living["labels"].each do |l|
            l["row"] = keys.include?(l["k"])
            l["gap"] = "missing_page" if !l["row"] && gap["keys"]&.include?(l["k"])
          end
        end
        summary = { "slug" => i["slug"], "number" => i["number"], "title" => i["title"], "group" => i["group"],
                    "group_title" => groups.find { |g| g["id"] == i["group"] }&.dig("title"),
                    "rows" => rows.length, "drawings" => i["drawing_pages"].length, "lists" => i["list_pages"].length,
                    "source" => "machine", "living" => living && "tuned",
                    "rings" => living ? living["labels"].map { |l| l["k"] }.uniq.length : 0, "shapes" => living ? living["parts"].length : 0 }
        summaries << summary
        lt = later_of[i["number"]]
        later = lt && site.pages.find { |p| p.dir.sub(%r{/\z}, "") == "/parts" && p.name == "#{lt['slug']}.html" }
        gap_note = ((book["not_in_scan"] || {})[i["number"]] || {})["note"]
        notes = rows.empty? ? ["The parts list of this Bildtafel hasn't been read into the site yet. Its pages are here to read: use the page tabs or open a page."] : [(book["notes"] || {})[i["number"]], gap_note].compact
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{i['slug']}.html")
        pg.data.merge!(
          "layout" => "parts", "parts_kind" => "illustration", "title" => "Bildtafel #{i['number']}: #{i['title']} (Barndoor)",
          "era" => "barndoor", "home_url" => "barndoor.html", "ill_word" => "Bildtafel",
          "ill" => summary, "rows" => rows, "stage_pages" => stage_pages, "markers" => [], "drawing" => living,
          "notes" => notes, "footer_pages" => [], "positions" => {}, "groups" => groups, "edition" => edition,
          "other_era" => later && { "href" => "#{lt['slug']}.html", "text" => "The same job on a 1955–67 bus: Illustration #{lt['number']}" },
          "parts_json" => PartsPreview.json("rows" => rows, "pages" => stage_pages, "markers" => [], "positions" => {},
                                            "source" => "machine", "drawing" => living && living["js"], "era" => "barndoor",
                                            "book" => book["short"], "book_pages" => "barndoor-pages.json")
        )
        site.pages << pg
        later.data["other_era"] = { "href" => "#{i['slug']}.html", "text" => "The same job on a Barndoor (1950–55): Bildtafel #{i['number']}" } if later
      end

      # pages outside the Bildtafeln: the front pages and the standard parts / SP sets addendum
      extra = { "front" => ["bd-front", "Front pages: types covered, ordering parts, groups"],
                "addendum" => ["bd-addendum", "Addendum: standard parts and SP sets"] }
      extra_links = []
      extra.each do |grp, (slug, title)|
        ps = bpages.select { |p| p["group"] == grp }
        next if ps.empty?
        stage = ps.map { |p| page_info.call(p["pdf"]) }
        sm = { "slug" => slug, "number" => nil, "title" => title, "group" => nil, "rows" => 0, "drawings" => 0, "lists" => ps.length, "source" => "machine" }
        extra_links << sm
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{slug}.html")
        pg.data.merge!("layout" => "parts", "parts_kind" => "illustration", "title" => "#{title} (Barndoor)", "era" => "barndoor",
                       "home_url" => "barndoor.html", "ill" => sm, "rows" => [], "stage_pages" => stage, "markers" => [], "notes" => [],
                       "footer_pages" => [], "positions" => {}, "groups" => groups, "edition" => edition,
                       "parts_json" => PartsPreview.json("rows" => [], "pages" => stage, "markers" => [], "positions" => {}, "source" => "machine",
                                                         "era" => "barndoor", "book" => book["short"], "book_pages" => "barndoor-pages.json"))
        site.pages << pg
      end

      home = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "barndoor.html")
      home.data.merge!(
        "layout" => "parts", "parts_kind" => "barndoor_home", "title" => "Barndoor parts (1950–55)", "era" => "barndoor",
        "home_url" => "barndoor.html", "groups" => groups, "edition" => edition, "book" => book,
        "toc" => groups.reject { |g| g["href"] || g["absent"] }.map { |g| { "id" => g["id"], "title" => g["title"], "ills" => summaries.select { |s| s["group"] == g["id"] } } },
        "extra" => extra_links
      )
      site.pages << home

      bp = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "barndoor-pages.json")
      bp.content = JSON.generate(bpages.map { |p| { "pdf" => p["pdf"], "label" => p["label"], "img" => img_of.call(p) } })
      bp.data["layout"] = nil
      site.pages << bp
      unless cfg["scans_base"]
        bpages.each do |p|
          f = File.join(scans, "page-#{p['key']}.#{ext}")
          raise "Barndoor scan missing: #{f}" unless File.exist?(f)
          site.static_files << PartsPreview::CopiedFile.new(site, f, "parts/scans/bd-#{p['key']}.#{ext}")
        end
      end
      # The Parts page becomes the two-bus chooser; the 1963 book's home moves to
      # bus-1955-67.html, and every 1963 page's group links follow it.
      later_home = "bus-1955-67.html"
      if parts_home
        shelf = Jekyll::PageWithoutAFile.new(site, site.source, "parts", later_home)
        shelf.data.merge!(parts_home.data.merge("eras" => true, "title" => "1955–1967 parts", "later_home" => later_home))
        site.pages << shelf
        # each bus's main groups, listed under its card: only groups its shelf has a section for
        links = lambda do |toc, page|
          toc.select { |g| g["ills"].any? || g["unmatched"]&.any? }.map { |g| { "id" => g["id"], "title" => g["title"], "href" => "#{page}#g-#{g['id']}" } }
        end
        addendum = extra_links.any? { |e| e["slug"] == "bd-addendum" } ? groups.select { |g| g["href"] }.map { |g| g.slice("id", "title", "href") } : []
        era_groups = { "barndoor" => links.call(home.data["toc"], "barndoor.html") + addendum, "later" => links.call(shelf.data["toc"], later_home) }
        # the homepage's 1955–67 links skip the chooser
        site.data["parts_later_home"] = later_home
        parts_home.data.replace("layout" => "parts", "parts_kind" => "eras", "title" => "Parts", "later_home" => later_home, "era_groups" => era_groups,
                                "groups" => parts_home.data["groups"], "edition" => "VW Type 2 parts lists, 1950–1967")
      end
      site.pages.each do |p|
        next unless p.data["layout"] == "parts" && p.dir.sub(%r{/\z}, "") == "/parts"
        p.data["later_home"] = later_home
        p.data["home_url"] ||= later_home unless p.data["era"] == "barndoor"
      end
      imgs = cfg["era_images"] || {}
      %w[barndoor later].each do |k|
        f = imgs[k] && File.expand_path(imgs[k], repo)
        raise "barndoor.era_images.#{k}: #{f.inspect} not found" unless f && File.exist?(f)
        site.static_files << PartsPreview::CopiedFile.new(site, f, "parts/assets/era-#{k}#{File.extname(f)}")
      end
      Jekyll.logger.info "Barndoor preview:", "#{summaries.length} Bildtafeln, #{bpages.length} pages"
    end
  end
end
