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
      scans = path.call("scans_dir")
      drawings = path.call("drawings_dir")
      book = PartsPreview.load_yaml(File.join(book_dir, "book.yml"))
      edition = book["edition"]
      parts_home = site.pages.find { |p| p.dir.sub(%r{/\z}, "") == "/parts" && p.name == "index.html" }
      # the Barndoor book has main groups 1–9 and 0 (its standard parts and SP sets are an addendum)
      groups = ((parts_home&.data || {})["groups"] || []).select { |g| g["id"].to_s.match?(/\A\d\z/) }

      size_of = {}
      page_info = lambda do |n|
        f = File.join(scans, format("page-%03d.jpg", n))
        raise "Barndoor scan missing: #{f}" unless File.exist?(f)
        size_of[n] ||= jpeg_size(f)
        { "pdf" => n, "label" => n.to_s, "type" => nil, "w" => size_of[n][0], "h" => size_of[n][1], "img" => format("scans/bd-%03d.jpg", n) }
      end

      summaries = []
      book["illustrations"].each do |i|
        data = PartsPreview.load_yaml(File.join(book_dir, "catalog", "#{i['slug']}.yml"))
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
        traced = i["drawing_pages"].filter_map do |n|
          f = File.join(drawings, format("pdf-%03d.json", n))
          next unless File.exist?(f)
          j = JSON.parse(File.read(f))
          dp = page_info.call(n)
          { "json" => j, "frame" => j["frame"], "img_w" => j["img_px"][0], "img_h" => j["img_px"][1],
            "scan" => { "img" => dp["img"], "pdf" => n, "label" => dp["label"] } }
        end
        living = traced.empty? ? nil : PartsPreview.drawing_for(traced)
        if living
          keys = rows.map { |r| r["key"].to_s }.to_set
          living["labels"].each { |l| l["row"] = keys.include?(l["k"]) }
        end
        summary = { "slug" => i["slug"], "number" => i["number"], "title" => i["title"], "group" => i["group"],
                    "group_title" => groups.find { |g| g["id"] == i["group"] }&.dig("title"),
                    "rows" => rows.length, "drawings" => i["drawing_pages"].length, "lists" => i["list_pages"].length,
                    "source" => "machine", "living" => living && "tuned",
                    "rings" => living ? living["labels"].map { |l| l["k"] }.uniq.length : 0, "shapes" => living ? living["parts"].length : 0 }
        summaries << summary
        later = i["later"] && site.pages.find { |p| p.dir.sub(%r{/\z}, "") == "/parts" && p.name == "#{i['later']['slug']}.html" }
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{i['slug']}.html")
        pg.data.merge!(
          "layout" => "parts", "parts_kind" => "illustration", "title" => "Bildtafel #{i['number']}: #{i['title']} (Barndoor)",
          "era" => "barndoor", "home_url" => "barndoor.html", "ill_word" => "Bildtafel",
          "ill" => summary, "rows" => rows, "stage_pages" => stage_pages, "markers" => [], "drawing" => living,
          "notes" => [], "footer_pages" => [], "positions" => {}, "groups" => groups, "edition" => edition,
          "other_era" => later && { "href" => "#{i['later']['slug']}.html", "text" => "The same job on a 1955–67 bus: Illustration #{i['later']['number']}" },
          "parts_json" => PartsPreview.json("rows" => rows, "pages" => stage_pages, "markers" => [], "positions" => {},
                                            "source" => "machine", "drawing" => living && living["js"], "era" => "barndoor",
                                            "book" => book["short"], "book_pages" => "barndoor-pages.json")
        )
        site.pages << pg
        # and back from the 1963 page
        if later
          later.data["other_era"] = { "href" => "#{i['slug']}.html", "text" => "The same job on a Barndoor (1950–55): Bildtafel #{i['number']}" }
        end
      end

      home = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "barndoor.html")
      home.data.merge!(
        "layout" => "parts", "parts_kind" => "barndoor_home", "title" => "Barndoor parts (1950–55)", "era" => "barndoor",
        "home_url" => "barndoor.html", "groups" => groups, "edition" => edition, "book" => book,
        "toc" => groups.map { |g| { "id" => g["id"], "title" => g["title"], "ills" => summaries.select { |s| s["group"] == g["id"] } } }
      )
      site.pages << home

      all = book["groups"].flat_map { |g| (g["pages"][0]..g["pages"][1]).to_a }.select { |n| File.exist?(File.join(scans, format("page-%03d.jpg", n))) }
      bp = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "barndoor-pages.json")
      bp.content = JSON.generate(all.map { |n| { "pdf" => n, "label" => n.to_s, "img" => format("scans/bd-%03d.jpg", n) } })
      bp.data["layout"] = nil
      site.pages << bp
      all.each do |n|
        site.static_files << PartsPreview::CopiedFile.new(site, File.join(scans, format("page-%03d.jpg", n)), format("parts/scans/bd-%03d.jpg", n))
      end
      # The Parts page becomes the two-bus chooser; the 1963 book's home moves to
      # bus-1955-67.html, and every 1963 page's group links follow it.
      later_home = "bus-1955-67.html"
      if parts_home
        shelf = Jekyll::PageWithoutAFile.new(site, site.source, "parts", later_home)
        shelf.data.merge!(parts_home.data.merge("eras" => true, "title" => "1955–1967 parts", "later_home" => later_home))
        site.pages << shelf
        parts_home.data.replace("layout" => "parts", "parts_kind" => "eras", "title" => "Parts", "later_home" => later_home,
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
      Jekyll.logger.info "Barndoor preview:", "#{summaries.length} Bildtafeln, #{all.length} pages"
    end

    # width and height from a JPEG's SOF marker (no image library needed)
    def jpeg_size(f)
      File.open(f, "rb") do |io|
        raise "#{f}: not a JPEG" unless io.read(2) == "\xFF\xD8".b
        loop do
          marker = io.read(2) or raise "#{f}: no size found"
          len = io.read(2).unpack1("n")
          if (0xC0..0xCF).cover?(marker.bytes[1]) && ![0xC4, 0xC8, 0xCC].include?(marker.bytes[1])
            h, w = io.read(5).unpack("xnn")
            return [w, h]
          end
          io.seek(len - 2, IO::SEEK_CUR)
        end
      end
    end
  end
end
