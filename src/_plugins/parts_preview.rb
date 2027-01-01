# Parts preview (local only). Does NOTHING unless the site config has
# `parts_preview: true`, which only _config.preview.yml sets, so the normal
# site build is unchanged.
#
# In preview mode it builds, from data outside the repository:
#   parts/index.html          table of contents (main groups -> illustrations)
#   parts/<slug>.html         one page per illustration (e.g. parts/ill32.html)
#   parts/unmatched-<g>.html  list pages not yet matched to an illustration
#   parts/search.html         part-number and name search (index: parts_search.rb)
#   parts/assets/*            CSS/JS from src/_parts_assets/
#   parts/scans/page-NNN.png  the scan images used (copied into the output only)
#
# Build:  scripts/parts/preview.sh   (see _config.preview.yml)
# Every value shown is an unverified machine (or AI) reading.

require "json"
require "set"
require "yaml"
require "date"

module PartsPreview
  # A file copied from anywhere into the output at a chosen path.
  class CopiedFile < Jekyll::StaticFile
    def initialize(site, src_path, dest_rel)
      @src_path = src_path
      @dest_rel = dest_rel
      super(site, site.source, File.dirname(dest_rel), File.basename(dest_rel))
    end

    def path
      @src_path
    end

    def destination(dest)
      File.join(dest, @dest_rel)
    end
  end

  module_function

  def load_yaml(path)
    YAML.safe_load_file(path, permitted_classes: [Date, Time], aliases: false)
  end

  # Safe to put inside <script type="application/json">.
  def json(obj)
    JSON.generate(obj).gsub("</", "<\\/")
  end

  def num_sort(label)
    m = label.to_s.match(/\A(\d+)(.*)\z/)
    m ? [m[1].to_i, m[2]] : [9999, label.to_s]
  end

  def seq_of(v)
    v.is_a?(Hash) ? v["seq"] : nil
  end

  # Where a row's values come from. Only "check" shows on the page ("Check
  # against the page"); a settled row shows nothing.
  #   person = confirmed or corrected by a person (status verified or corrected)
  #   agree  = the readings agree
  #   check  = still in doubt
  #   ai     = read line by line from the page image by Claude
  CHECKED = %w[verified corrected].freeze

  def conf_of(r, source)
    return "person" if CHECKED.include?(r["status"])
    return "check" if Array(r["confidence_reasons"]).include?("page_reading_unsure")
    return "ai" if source == :ai || r["source"] == "claude_page"
    r["confidence"] == "readings agree" ? "agree" : "check"
  end

  # Notes on probable misprints in VW's books, by row id. The value VW printed stays.
  def misprints
    @misprints ||= load_yaml(File.expand_path("../../data/parts/misprints.yml", __dir__)).fetch("notes")
      # a part number stays on one line
      .transform_values { |t| t.gsub(/(?<=\d) (?=\d|[A-Z]\b)/, "\u00A0") }
  end

  # The compact row the page script uses (and Liquid renders without JS).
  def row_for_page(r, source)
    ranges = if r["chassis_ranges"]
               r["chassis_ranges"].map { |cr| { "f" => seq_of(cr["chassis_from"]), "t" => seq_of(cr["chassis_to"]), "q" => cr["quantity"], "txt" => cr["text"] } }
             else
               [{ "f" => seq_of(r["chassis_from"]), "t" => seq_of(r["chassis_to"]) }]
             end
    appl = r["applicability"].to_s
    {
      "id" => r["id"], "key" => r["key"], "kp" => r["key_prefix"], "mk" => r["marker"],
      "pn" => r["part_no"], "pnn" => r["part_no_norm"], "d" => r["description"],
      "q" => r["quantity"].is_a?(Array) ? r["quantity"].join(" / ") : r["quantity"].to_s,
      "a" => r["applicability"], "tm" => r["type_and_model"], "oc" => r["option_codes"] || [],
      "pos" => r["position"], "pdf" => r["pdf_page"], "pp" => r["printed_page"],
      # a row printed with two keys ("35/A 22") also answers to the second one
      "ak" => r["also_keys"],
      "src" => r["source"],
      "ranges" => ranges,
      # printed ranges the machine could not turn into numbers (9-digit, garbled)
      "unparsed" => (appl.match?(/Chassis/i) && ranges.all? { |x| x["f"].nil? && x["t"].nil? }) ||
                    [r["chassis_from"], r["chassis_to"]].compact.any? { |v| v["seq"].nil? },
      "engine" => appl.match?(/Engine\s*No/i),
      "conf" => PartsPreview.conf_of(r, source),
      "why" => r["confidence_reasons"] || [],
      "mis" => misprints[r["id"]]
    }.tap { |h| h.delete("mis") if h["mis"].nil? }
  end

  # A traced drawing ("living drawing", docs/design/living-drawings-and-design-guide.md).
  # `pages` is a list of { "json" =>, "frame" =>, "img_w" =>, "img_h" =>, "scan" => } hashes,
  # one per traced page; pages of one illustration (fold-outs) sit side by side.
  # `json` = { "lines" => path, "parts" => { key => path }, "boxes" => { key => [x0,y0,x1,y1] },
  #            "labels" => [[key, x, y], ...] } in that page's user space.
  # `frame` says how that space was cut from the page image: turned `rotate`
  # degrees clockwise (0, 90 or 270), cropped to [x0, y0, x1, y1] (turned
  # pixels), scaled by `scale`. Returns what the page needs, including the SVG
  # transform that puts each unturned scan in the same space. Raises on bad
  # data so a broken file stops the build instead of reaching the page.
  PATH_RE = /\A[MLHVCSQTAZmlhvcsqtaz0-9 .,\-]*\z/.freeze
  KEY_RE = /\A(?:\d{1,3}|[A-C] \d{1,3})\z/.freeze
  GAP = 40

  def shift_path(d, dx)
    return d if dx.zero?
    d.gsub(/(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/) { "#{(Regexp.last_match(1).to_f + dx).round(1)} #{Regexp.last_match(2)}" }
  end

  def scan_matrix(rot, x0, y0, sc, img_w, img_h, dx)
    m = case rot
        when 0 then [sc, 0, 0, sc, -x0 * sc + dx, -y0 * sc]
        when 90 then [0, sc, -sc, 0, (img_h - x0) * sc + dx, -y0 * sc]
        when 270 then [0, -sc, sc, 0, -x0 * sc + dx, (img_w - y0) * sc]
        else raise ArgumentError, "turn must be 0, 90 or 270 degrees"
        end
    "matrix(#{m.map { |v| v == v.to_i ? v.to_i : v.round(3) }.join(' ')})"
  end

  # The letter a key carries ("A 5" -> "A", 5 -> ""): which drawing of a
  # combined illustration ("1+A1") it belongs to.
  def sub_of(key)
    key.to_s[/\A([A-C]) \d/, 1] || ""
  end

  def drawing_for(pages, keep: nil)
    raise ArgumentError, "no pages" if pages.empty?
    num = ->(v) { v.is_a?(Numeric) ? v : raise(ArgumentError, "not a number: #{v.inspect}") }
    path = ->(d) { d.is_a?(String) && d.match?(PATH_RE) ? d : raise(ArgumentError, "unexpected characters in path data") }
    key = ->(k) { k.to_s.match?(KEY_RE) ? k.to_s : raise(ArgumentError, "unexpected key #{k.inspect}") }
    dx = 0
    vh = 0
    lines = []
    parts = {}
    boxes = {}
    pboxes = {}
    labels = []
    scans = []
    leaders = {}
    ends = {}
    pages.each do |pg|
      fr = pg.fetch("frame")
      x0, y0, x1, y1 = fr.fetch("crop").map(&num)
      sc = num.call(fr.fetch("scale"))
      rot = fr.fetch("rotate")
      tw, th = rot.zero? ? [pg["img_w"], pg["img_h"]] : [pg["img_h"], pg["img_w"]]
      raise ArgumentError, "crop is outside the turned page" unless x1 <= tw && y1 <= th
      w = ((x1 - x0) * sc).round
      h = ((y1 - y0) * sc).round
      j = pg.fetch("json")
      if keep
        # the other drawing's parts stay as plain lines
        other = j.fetch("parts").reject { |k, _| keep.call(k) }.values.join
        j = j.merge("lines" => j.fetch("lines") + other, "parts" => j.fetch("parts").select { |k, _| keep.call(k) }, "boxes" => j.fetch("boxes").select { |k, _| keep.call(k) },
                    "labels" => j.fetch("labels").select { |k, _, _| keep.call(k) },
                    "leaders" => (j["leaders"] || {}).select { |k, _| keep.call(k) }, "ends" => (j["ends"] || {}).select { |k, _| keep.call(k) })
      end
      lines << shift_path(path.call(j.fetch("lines")), dx)
      j.fetch("parts").each { |k, d| (parts[key.call(k)] ||= +"") << shift_path(path.call(d), dx) }
      j.fetch("boxes").each do |k, b|
        b = b.map(&num)
        nb = [b[0] + dx, b[1], b[2] + dx, b[3]]
        (pboxes[key.call(k)] ||= []) << nb
        o = boxes[key.call(k)]
        boxes[key.call(k)] = o ? [[o[0], nb[0]].min, [o[1], nb[1]].min, [o[2], nb[2]].max, [o[3], nb[3]].max] : nb
      end
      j.fetch("labels").each { |k, x, y| labels << [key.call(k), (num.call(x) + dx).round(1), num.call(y)] }
      (j["leaders"] || {}).each { |k, d| (leaders[key.call(k)] ||= +"") << shift_path(path.call(d), dx) }
      (j["ends"] || {}).each { |k, pts| (ends[key.call(k)] ||= []).concat(pts.map { |x, y| [(num.call(x) + dx).round(1), num.call(y)] }) }
      scans << pg.fetch("scan").merge("w" => pg["img_w"], "h" => pg["img_h"],
                                      "matrix" => scan_matrix(rot, x0, y0, sc, pg["img_w"], pg["img_h"], dx),
                                      "x" => dx, "cw" => w, "ch" => h)
      dx += w + GAP
      vh = [vh, h].max
    end
    vw = dx - GAP
    raise ArgumentError, "parts and boxes have different keys" unless parts.keys.sort == boxes.keys.sort
    # small boxes last, so they sit on top of big ones and stay clickable
    # one hit area per drawing: a key on two drawings must not cover the space between them
    hits = pboxes.flat_map { |k, bs| bs.map { |(bx0, by0, bx1, by1)| { "k" => k, "x" => bx0, "y" => by0, "w" => bx1 - bx0, "h" => by1 - by0 } } }
                .sort_by { |hh| [-(hh["w"] * hh["h"]), hh["k"]] }
    {
      "vw" => vw, "vh" => vh, "lines" => lines.join, "parts" => parts.map { |k, d| { "k" => k, "d" => d } }, "hits" => hits,
      "labels" => labels.map { |k, x, y| { "k" => k, "x" => x, "y" => y } },
      "leaders" => leaders.map { |k, d| { "k" => k, "d" => d } },
      "ends" => ends.flat_map { |k, pts| pts.map { |x, y| { "k" => k, "x" => x, "y" => y } } },
      "scan" => scans.first, "scans" => scans,
      # for the page script (no path data)
      "js" => { "vw" => vw, "vh" => vh, "boxes" => boxes, "pboxes" => pboxes, "labels" => labels, "ends" => ends, "pdf" => scans.first["pdf"], "pdfs" => scans.map { |s| s["pdf"] },
                # each traced page is a drawing of its own: the page shows one at a time
                "pages" => scans.map { |s| { "pdf" => s["pdf"], "label" => s["label"], "x" => s["x"], "w" => s["cw"], "h" => s["ch"] } } }
    }
  end

  class Generator < Jekyll::Generator
    safe true
    priority :high

    def generate(site)
      return unless site.config["parts_preview"]
      cfg = site.config["parts_preview_paths"] || {}
      repo = File.expand_path("..", site.source)
      path = ->(k) { File.expand_path(cfg.fetch(k), repo) }
      pm = PartsPreview.load_yaml(path.call("page_map"))
      yaml_dir = path.call("yaml_dir")
      work = path.call("work_dir")
      ill32 = PartsPreview.load_yaml(path.call("ill32"))
      ill32_drawing = cfg["ill32_drawing"] && JSON.parse(File.read(path.call("ill32_drawing")))
      # "History of this part" for Illustration 32 (scripts/parts/history.rb)
      hist_file = File.expand_path(cfg["ill32_history"] || "src/_data/parts/vw-tpl-1963-08/ill32-history.json", repo)
      ill32_history = File.exist?(hist_file) ? JSON.parse(File.read(hist_file, encoding: "utf-8")) : nil
      drawings_dir = cfg["drawings_dir"] && File.directory?(path.call("drawings_dir")) ? path.call("drawings_dir") : nil
      pages = pm["pages"].to_h { |p| [p["pdf_page"], p] }
      groups = pm["main_groups"]
      # keys whose list page this scan of the book does not have (checked on the pages)
      nis_file = File.expand_path(cfg["not_in_scan"] || "data/parts/vw-tpl-1963-08/not-in-scan.yml", repo)
      not_in_scan = File.exist?(nis_file) ? (PartsPreview.load_yaml(nis_file)["illustrations"] || {}) : {}
      edition = "VW Transporter Parts List 1960–1967 (August 1963)"

      used_scans = {}
      scan_url = lambda do |n|
        used_scans[n] = true
        # scans_base: load the page images from a site that already hosts them (keeps an upload small)
        format("#{cfg['scans_base'] || 'scans/'}page-%03d.png", n)
      end
      page_info = lambda do |n|
        p = pages[n]
        # a drawing that prints no page number (PDF 106, the Illustration 7 fold-out) is named for what it is
        unnumbered = p["page_type"] == "drawing" ? (p["fold_out"] ? "Fold-out drawing" : "Drawing") : "PDF #{n}"
        { "pdf" => n, "label" => p["printed_page"] || unnumbered, "type" => p["page_type"],
          "fold_out" => p["fold_out"], "w" => p["image_px"][0], "h" => p["image_px"][1],
          "img" => scan_url.call(n) }
      end

      ills = pm["illustrations"].sort_by { |i| [groups.index { |g| g["id"] == i["main_group"] } || 99, PartsPreview.num_sort(i["number"])] }
      # A combined illustration ("1+A1", "5+A5+B5"): the book prints one list
      # for it but a drawing for each part, with the keys of the A drawing
      # lettered ("A 5"). Each part gets its own page with its own drawing and
      # the list rows of its keys; the combined page lists the parts.
      slug_for = ->(num) { "ill#{num.downcase.gsub(/[^0-9a-z]/, '')}" }
      taken = ills.map { |i| i["slug"] }
      choosers = []
      ills = ills.flat_map do |i|
        nums = i["number"].to_s.split("+").map(&:strip)
        next [i] if nums.length < 2 || nums.any? { |num| taken.include?(slug_for.call(num)) }
        pres = nums.map { |num| num[/\A[A-C]/] || "" }
        # each drawing page goes to the parts whose keys it carries (3 or more)
        pages_of = Hash.new { |h, k| h[k] = [] }
        i["drawing_pdf_pages"].each do |n|
          f = drawings_dir && File.join(drawings_dir, format("pdf-%03d.json", n))
          next unless f && File.exist?(f)
          j = JSON.parse(File.read(f))
          next unless j["slug"] == i["slug"]
          j["labels"].map { |k, _, _| PartsPreview.sub_of(k) }.tally.each { |pre, c| pages_of[pre] << n if c >= 3 && pres.include?(pre) }
        end
        choosers << { "ill" => i, "parts" => nums.map { |num| { "number" => num, "slug" => slug_for.call(num) } } }
        nums.each_with_index.map do |num, idx|
          i.merge("number" => num, "slug" => slug_for.call(num), "drawing_pdf_pages" => pages_of[pres[idx]],
                  "_combined" => i, "_prefix" => pres[idx])
        end
      end

      summaries = []
      ills.each do |i|
        slug = i["slug"]
        ai = i["number"] == "32"
        file = File.join(yaml_dir, "#{i['_combined'] ? i['_combined']['slug'] : slug}.yml")
        data = ai ? ill32 : (File.exist?(file) ? PartsPreview.load_yaml(file) : { "rows" => [], "positions" => [] })
        # rows a page reading found are not lines of the page (a description's
        # second line read as a row) stay in the data but not on the site
        src_rows = data["rows"].reject { |r| r["hidden"] }
        if i["_combined"]
          # rows without a key belong with the keyed row above them
          # a row printed with two keys ("35/A 22") belongs to both drawings, and so
          # do the unkeyed rows under it
          cur = [""]
          src_rows = src_rows.select do |r|
            cur = ([r["key"]] + (r["also_keys"] || [])).map { |k| PartsPreview.sub_of(k) } if r["key"]
            cur.include?(i["_prefix"])
          end
        end
        rows = src_rows.map { |r| PartsPreview.row_for_page(r, ai ? :ai : :machine) }
        if i["_combined"]
          # on this drawing's page a two-key row goes by this drawing's key ("A 48"),
          # its other printed key shown beside it
          rows.each do |r|
            next if r["key"].nil? || PartsPreview.sub_of(r["key"]) == i["_prefix"]
            mine = (r["ak"] || []).find { |k| PartsPreview.sub_of(k) == i["_prefix"] }
            next unless mine
            r["ak"] = [r["key"].to_s] + (r["ak"] - [mine])
            r["key"] = mine
          end
        end
        positions = (data["positions"] || []).to_h { |p| [p["id"], p["label"]] }
        # Illustration 32 (ai): the drawing with callouts is PDF 341
        drawing = ai ? [ill32.dig("illustration", "drawing", "pdf_page")] | i["drawing_pdf_pages"] : i["drawing_pdf_pages"]
        stage_pages = (drawing + i["list_pdf_pages"]).uniq.select { |n| pages[n] }.map { |n| page_info.call(n) }
        markers = ai ? (ill32["callouts"] || []).map { |c| { "key" => c["key"], "x" => c["page_frac"][0], "y" => c["page_frac"][1], "pdf" => ill32.dig("illustration", "drawing", "pdf_page") } } : []
        # Illustration 32 also has a traced drawing: it replaces the scan stage
        # (the scan stays as a layer of it), and its rings replace the markers.
        living = nil
        living_source = nil
        if ai && ill32_drawing
          dp = page_info.call(ill32.dig("illustration", "drawing", "pdf_page"))
          living = PartsPreview.drawing_for([{ "json" => ill32_drawing, "frame" => cfg.fetch("ill32_drawing_frame"),
                                               "img_w" => dp["w"], "img_h" => dp["h"],
                                               "scan" => { "img" => dp["img"], "pdf" => dp["pdf"], "label" => dp["label"] } }])
          living_source = "hand"
        elsif drawings_dir
          traced = i["drawing_pdf_pages"].filter_map do |n|
            f = File.join(drawings_dir, format("pdf-%03d.json", n))
            next unless File.exist?(f) && pages[n]
            j = JSON.parse(File.read(f))
            next unless j["slug"] == (i["_combined"] ? i["_combined"]["slug"] : slug)
            dp = page_info.call(n)
            # the tracing was made from the PDF's embedded image; the page map records the same size
            raise "#{f}: traced from a #{j['img_px'].join('x')} image, page map says #{dp['w']}x#{dp['h']}" unless j["img_px"] == [dp["w"], dp["h"]]
            { "json" => j, "frame" => j["frame"], "img_w" => dp["w"], "img_h" => dp["h"],
              "scan" => { "img" => dp["img"], "pdf" => dp["pdf"], "label" => dp["label"] } }
          end
          unless traced.empty?
            keep = i["_combined"] && ->(k) { PartsPreview.sub_of(k) == i["_prefix"] }
            living = PartsPreview.drawing_for(traced, keep: keep)
            living_source = traced.any? { |pg| pg["json"].dig("stats", "hand_tuned") } ? "tuned" : "machine"
          end
        end
        markers = [] if living
        if living
          # a ring whose key has no row: the machine reading of the list missed it
          row_keys = rows.flat_map { |r| [r["key"].to_s] + (r["ak"] || []).map(&:to_s) }.to_set
          # keys whose list page is not in this scan (not-in-scan.yml): say so instead of "not read"
          gap = (not_in_scan[i["number"]] || {})
          living["labels"].each do |l|
            l["row"] = row_keys.include?(l["k"])
            next if l["row"]
            l["gap"] = "missing_page" if gap["keys"]&.include?(l["k"])
            l["gap"] = "not_listed" if gap["not_listed"]&.include?(l["k"])
          end
        end
        group = groups.find { |g| g["id"] == i["main_group"] }
        agree = rows.count { |r| r["conf"] == "agree" }
        summary = {
          "slug" => slug, "number" => i["number"], "title" => i["title"], "title_source" => i["title_source"], "group" => i["main_group"],
          "group_title" => group && group["title"], "rows" => rows.length, "agree" => agree,
          "drawings" => drawing.length, "lists" => i["list_pdf_pages"].length,
          "fold_out" => i["fold_out_drawing"], "source" => ai ? "ai" : "machine",
          "living" => living_source, "rings" => living ? living["labels"].map { |l| l["k"] }.uniq.length : 0,
          "shapes" => living ? living["parts"].length : 0,
          "part_of" => i["_combined"] && i["_combined"]["number"]
        }
        summaries << summary
        footer_pages = (i["footer_says_this_illustration"] || []).map do |n|
          p = pages[n]
          { "pdf" => n, "label" => p["printed_page"] || "PDF #{n}", "filed_under" => p["illustration"], "filed_slug" => p["illustration"] && "ill#{p['illustration'].downcase.gsub(/[^0-9a-z]/, '')}" }
        end
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{slug}.html")
        pg.data.merge!(
          "layout" => "parts", "parts_kind" => "illustration", "title" => "Illustration #{i['number']}: #{i['title'] || 'untitled'}",
          "ill" => summary, "rows" => rows, "stage_pages" => stage_pages, "markers" => markers, "drawing" => living,
          "notes" => i["notes"] || [], "footer_pages" => footer_pages,
          "positions" => positions, "groups" => groups, "edition" => edition,
          "parts_json" => PartsPreview.json("rows" => rows, "pages" => stage_pages, "markers" => markers, "positions" => positions,
                                            "source" => summary["source"], "drawing" => living && living["js"],
                                            "history" => ai ? ill32_history : nil)
        )
        site.pages << pg
      end

      # the combined illustrations' own pages: which drawing to open
      choosers.each do |c|
        i = c["ill"]
        group = groups.find { |g| g["id"] == i["main_group"] }
        parts = c["parts"].map { |pt| pt.merge(summaries.find { |s| s["slug"] == pt["slug"] }&.slice("rows", "rings", "shapes", "living") || {}) }
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{i['slug']}.html")
        pg.data.merge!("layout" => "parts", "parts_kind" => "chooser", "title" => "Illustration #{i['number']}: #{i['title'] || 'untitled'}",
                       "ill" => { "slug" => i["slug"], "number" => i["number"], "title" => i["title"], "group" => i["main_group"], "group_title" => group && group["title"] },
                       "parts_list" => parts, "groups" => groups, "edition" => edition)
        site.pages << pg
      end

      # list pages not yet matched to an illustration, per main group
      unmatched = []
      Dir[File.join(yaml_dir, "ill-unknown-*.yml")].sort.each do |f|
        data = PartsPreview.load_yaml(f)
        g = File.basename(f, ".yml").sub("ill-unknown-", "").upcase
        g = nil if g == "X"
        # as above: rows a page reading found are not lines of the page stay off the site
        rows = data["rows"].reject { |r| r["hidden"] }.map { |r| PartsPreview.row_for_page(r, :machine) }
        next if data["rows"].empty? # a page of scans only (S) keeps its address
        slug = "unmatched-#{(g || 'x').downcase}"
        # every list page of the group outside an illustration, read or not, in book order
        listed = pm["pages"].select { |p| p["illustration"].nil? && p["page_type"] == "parts_list" && !p["duplicate_of"] && p["main_group"] == g }.map { |p| p["pdf_page"] }
        stage_pages = (rows.map { |r| r["pdf"] } | listed).sort.map { |n| page_info.call(n) }
        # the same printed page twice (two revisions, as L-3 and L-4): name each by its stamp
        stage_pages.group_by { |sp| sp["label"] }.each_value do |same|
          next if same.length < 2
          same.each { |sp| st = pages[sp["pdf"]]["revision_stamp"]; sp["label"] = "#{sp['label']} (#{st ? st.sub(/\ATyp 2\s*/, '') : "PDF #{sp['pdf']}"})" }
        end
        group = groups.find { |gg| gg["id"] == g }
        # the title the pages print (page-decisions.yml section_titles), or a plain fallback
        section = (pm["section_titles"] || {})[g] || {}
        summary = { "slug" => slug, "number" => nil, "title" => section["title"] || "Pages not yet matched to an illustration", "group" => g,
                    "badge" => section["title"].to_s.include?("SP Sets") ? "SP" : (section["title"] ? g : "?"),
                    "title_source" => section["title_source"],
                    "group_title" => group && group["title"], "rows" => rows.length, "agree" => rows.count { |r| r["conf"] == "agree" },
                    "drawings" => 0, "lists" => stage_pages.length, "source" => "machine" }
        unmatched << summary
        pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "#{slug}.html")
        pg.data.merge!(
          "layout" => "parts", "parts_kind" => "illustration",
          "title" => section["title"] ? "#{group ? "Main group #{g}: " : ''}#{section['title']}" : "#{group ? "Main group #{g}" : 'Unknown group'}: pages not yet matched",
          "ill" => summary, "rows" => rows, "stage_pages" => stage_pages, "markers" => [], "notes" => [section["note"]].compact, "footer_pages" => [],
          "positions" => {}, "groups" => groups, "edition" => edition,
          "parts_json" => PartsPreview.json("rows" => rows, "pages" => stage_pages, "markers" => [], "positions" => {}, "source" => "machine")
        )
        site.pages << pg
      end

      home = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "index.html")
      home.data.merge!(
        "layout" => "parts", "parts_kind" => "home", "title" => "Parts", "groups" => groups, "edition" => edition,
        "toc" => groups.map { |g| { "id" => g["id"], "title" => g["title"], "ills" => summaries.select { |s| s["group"] == g["id"] }, "unmatched" => unmatched.select { |u| u["group"] == g["id"] } } },
        "totals" => { "ills" => summaries.length, "rows" => (summaries + unmatched).sum { |s| s["rows"] }, "agree" => (summaries + unmatched).sum { |s| s["agree"] } },
        "unmatched_nogroup" => unmatched.select { |u| u["group"].nil? }
      )
      site.pages << home

      search = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "search.html")
      search.data.merge!("layout" => "parts", "parts_kind" => "search", "title" => "Search parts", "groups" => groups, "edition" => edition)
      site.pages << search

      # front-end files and the scans used: output only
      Dir[File.join(site.source, "_parts_assets", "*")].each do |f|
        site.static_files << CopiedFile.new(site, f, File.join("parts", "assets", File.basename(f)))
      end
      # homepage data: one entry per main group, totals, and the gallery pictures (kept out of git)
      site.data["parts_groups"] = groups.map do |g|
        s = summaries.select { |x| x["group"] == g["id"] }
        { "id" => g["id"], "title" => g["title"], "ills" => s.length, "rows" => s.sum { |x| x["rows"] } }
      end.select { |g| g["ills"].positive? && g["id"] =~ /\A\d\z/ }.sort_by { |g| g["id"] == "0" ? 10 : g["id"].to_i }
      totals = { "rows" => (summaries + unmatched).sum { |s| s["rows"] }.to_s.reverse.scan(/\d{1,3}/).join(",").reverse }
      # the gallery's texts are in _data/hero.yml; only pictures that are really there are shown
      hero_dir = cfg["hero_dir"] && File.expand_path(cfg["hero_dir"], repo)
      site.data["hero_shown"] = (site.data["hero"] || []).filter_map do |h|
        file = hero_dir && File.join(hero_dir, h["file"])
        next unless file && File.exist?(file)
        site.static_files << CopiedFile.new(site, file, "assets/hero/#{h["file"]}")
        h.slice("width", "height", "alt", "caption").merge("src" => "assets/hero/#{h["file"]}")
      end
      site.data["parts_totals"] = totals
      book = []
      used_scans.keys.sort.each do |n|
        src = File.join(work, format("page-%03d.png", n))
        next unless File.exist?(src)
        site.static_files << CopiedFile.new(site, src, File.join("parts", format("scans/page-%03d.png", n))) unless cfg["scans_base"]
        book << { "pdf" => n, "label" => pages.dig(n, "printed_page") || "PDF #{n}", "img" => scan_url.call(n) }
      end
      # every page with a scan, in book order: the page viewer steps through them
      bp = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "book-pages.json")
      bp.content = JSON.generate(book)
      bp.data["layout"] = nil
      site.pages << bp
      Jekyll.logger.info "Parts preview:", "#{summaries.length} illustrations, #{unmatched.length} unmatched groups, #{used_scans.length} scans"
    end
  end
end
