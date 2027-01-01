# frozen_string_literal: true

# The parts search index, parts/search-index.json. It is made from the rows of
# the parts pages themselves, after every shelf is built, so a result can only
# point at a row that is on the page it links to. One index covers every book
# the build has (the August 1963 list, and the 1950–54 list when the build has
# the Barndoor shelf). The page script is src/_parts_assets/search.js.
#
#   pages: [slug, label, title, book]          book: "b" 1950–54, "l" August 1963
#   rows:  [id, part no., description, page index, key, printed page,
#           doubtful (1/0), buses, fit, full numbers in the 1963 book]
#
# Trailing empty fields are left out. `buses` is which bus the printed line is
# for: "b" Barndoor (up to chassis 20-117 901), "l" 1955–67, "bl" both. The
# 1963 book also lists parts that end at 20-117 901: those are "b".
require_relative "parts_history"

module PartsSearch
  LAST_BARNDOOR = 117_901
  MODEL = /(?<!M )(?<!M)\b2[1-8]\d\b/ # not the option code "M 220"
  module_function

  def buses(row, book)
    return "b" if book == "b"
    bounded = (row["ranges"] || []).reject { |r| r["f"].nil? && r["t"].nil? }
    return misread_limit?(row["a"]) ? "b" : "l" if bounded.empty?
    early = bounded.any? { |r| r["t"] && r["t"] <= LAST_BARNDOOR }
    late = bounded.any? { |r| r["t"].nil? || r["t"] > LAST_BARNDOOR }
    "#{'b' if early}#{'l' if late}"
  end

  # "up lo Chassis No. 20 ~ 117 901": the words around it are misread, so no range
  # was worked out, but the last Barndoor number is the only limit on the line.
  def misread_limit?(text)
    t = text.to_s
    t.match?(/117\D{0,2}901\b/) && t.match?(/\bup\b/i) && !t.match?(/\b(?:from|use)\b|117\D{0,2}902/i)
  end

  # The bus a line's "Type and model" is limited to, in words, only when every
  # model number it prints belongs to one bus: "241,244" -> "Micro Bus De Luxe".
  def family_of(text, models)
    codes = text.scan(MODEL)
    return nil if codes.empty?
    fams = codes.map { |c| models.find { |f| f["models"].any? { |m| m["code"] == c } }&.dig("family") }.uniq
    fams.length == 1 ? fams.first : nil
  end

  def one_line(text)
    text.to_s.gsub(/\s+/, " ").strip
  end

  # What the printed line says it fits, as printed. Nothing is worked out from
  # the part number: "241 ..." says which model a part was first made for, not
  # which it fits.
  def fit(row, book, models)
    if book == "b"
      types = one_line(row["types"])
      return "" if types.empty?
      return "All types in the 1950–54 book" if types == "all types"
      names = types.split(";").map { |t| t.sub(/:.*/, "").strip }
      return names.length == 1 ? "#{names[0]} only" : names.join(", ")
    end
    out = []
    # leader dots and stray marks the reading left before the model numbers
    tm = one_line(row["tm"]).sub(/\A[\s.:~—–-]*(?:\d\s+)?(?=(?:2\d\d|M ?\d|\d\d-?,? ))/, "")
    if tm.match?(MODEL)
      fam = family_of(tm, models)
      out << "Models #{tm}#{" (#{fam})" if fam}"
    elsif tm.match?(/bhp|\bM ?\d{2,3}\b/)
      out << tm
    end
    out.concat(row["a"].to_s.lines.map { |l| one_line(l) }.grep(/\b(?:Chassis|Engine) No/i).first(2))
    out.join("; ")
  end

  # the scan of every traced drawing; one shared by two pages comes twice
  def pages_with_drawing(site)
    site.pages.select { |p| p.data["parts_kind"] == "illustration" && p.data["drawing"] }.flat_map { |p| p.data["drawing"]["scans"].map { |s| s["img"] } }
  end

  # A number printed short in the 1950–54 book carries the full 1963 numbers with
  # the same ending that are the same part by name (parts_history.rb).
  def index(pages, models, same_part = {})
    full = PartsHistory.endings(pages.reject { |p| p["book"] == "b" }.flat_map { |p| p["rows"] })
    rows = pages.each_with_index.flat_map do |p, i|
      p["rows"].map do |r|
        nums = p["book"] == "b" ? PartsHistory.later_numbers(r["pn"], r["d"], full, same_part).keys.sort : []
        a = [r["id"], r["pn"].to_s, one_line(r["d"]), i, r["key"].to_s, r["pp"] || "PDF #{r['pdf']}",
             r["conf"] == "check" ? 1 : 0, buses(r, p["book"]), fit(r, p["book"], models), nums]
        a.pop while a.last.respond_to?(:empty?) && a.last.empty?
        a
      end
    end
    { "pages" => pages.map { |p| [p["slug"], p["label"], p["title"].to_s, p["book"]] }, "rows" => rows }
  end

  class Generator < Jekyll::Generator
    safe true
    priority :lowest # after PartsPreview and BarndoorPreview

    def generate(site)
      return unless site.config["parts_preview"]
      pages = site.pages.select { |p| p.data["parts_kind"] == "illustration" && p.data["rows"]&.any? }.map do |p|
        ill = p.data["ill"]
        label = ill["number"] ? "#{p.data['ill_word'] || 'Illustration'} #{ill['number']}" : ""
        { "slug" => ill["slug"], "label" => label, "title" => ill["title"], "rows" => p.data["rows"],
          "book" => p.data["era"] == "barndoor" ? "b" : "l" }
      end
      # a misprint note whose line is gone would silently disappear
      here = pages.flat_map { |p| p["rows"].map { |r| r["id"] } }.to_h { |id| [id, true] }
      lost = PartsPreview.misprints.keys.reject { |id| here[id] || (id.start_with?("bt") && pages.none? { |p| p["book"] == "b" }) }
      raise "data/parts/misprints.yml: no such line on the site: #{lost.join(', ')}" if lost.any?
      links = File.expand_path("../data/parts/history/links.yml", site.source)
      idx = PartsSearch.index(pages, site.data["models"] || [], File.exist?(links) ? PartsPreview.load_yaml(links)["same_part"] : {})
      pg = Jekyll::PageWithoutAFile.new(site, site.source, "parts", "search-index.json")
      pg.content = JSON.generate(idx)
      pg.data["layout"] = nil
      pg.data["render_with_liquid"] = false
      site.pages << pg
      # for the homepage: printed lines (a line with two keys is on two pages but
      # counts once), traced drawings, and whether both books are here
      if (totals = site.data["parts_totals"])
        lines = pages.flat_map { |p| p["rows"].map { |r| r["id"] } }.uniq.length
        totals["all_rows"] = lines.to_s.gsub(/(?<=\d)(?=(\d{3})+\z)/, ",")
        totals["drawings"] = PartsSearch.pages_with_drawing(site).uniq.length
      end
      search = site.pages.find { |p| p.data["parts_kind"] == "search" }
      if search && pages.any? { |p| p["book"] == "b" }
        search.data["both_books"] = true
        search.data["edition"] = "VW Type 2 parts lists, 1950–1967"
      end
      Jekyll.logger.info "Parts search:", "#{idx['rows'].length} rows, #{pages.length} pages, #{(pg.content.bytesize / 1024.0).round} KB"
    end
  end
end
