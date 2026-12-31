#!/usr/bin/env ruby
# Put complete page readings into the parts catalog.
#
# merge-page-readings.py (December 2026) took only keys and part numbers from a
# page reading. This script takes the whole line: key, part number,
# description, the lines under it, quantity and type/model. It lines the
# reading up with the page's rows in printed order, adds lines the catalog
# lacks, hides machine rows that are no line on the page, and marks a row for
# checking only where the reading says it is in doubt.
#
# Safe to run again: the same readings give the same catalog.
#
#   ruby scripts/parts/apply-full-readings.rb READINGS_DIR CATALOG_DIR [--report FILE] PAGE...
#   PAGE: PDF page numbers, or "all" for every reading in the folder
require "json"
require_relative "lib/parts"
require_relative "lib/rows"

rep_path = (i = ARGV.index("--report")) && ARGV.slice!(i, 2).last
rd, dir, *want = ARGV
abort "usage: apply-full-readings.rb READINGS_DIR CATALOG_DIR PAGE... | all" unless rd && dir && want.any?
files = Dir[File.join(rd, "p*.yml")].sort
files.select! { |f| want.include?(File.basename(f)[/\d+/].to_i.to_s) } unless want == ["all"]

cats = Dir[File.join(dir, "*.yml")].sort.to_h { |f| [File.basename(f, ".yml"), Parts.load(f)] }
$report = []

def keys_of(text)
  k = text.to_s.strip
  return [nil, nil, []] if k.empty? || k.match?(/\A[–—-]\z/)
  out = k.split("/").map do |p|
    m = p.strip.match(/\A([A-E])?\s*(\d{1,3})\z/) or raise ArgumentError, "key #{k.inspect} not understood"
    [m[1] ? "#{m[1]} #{m[2].to_i}" : m[2].to_i, m[1]]
  end
  [out[0][0], out[0][1], out.drop(1).map { |x| x[0].to_s }]
end

# "Washer –" + "Distributor": the name goes on in the next line. So do lines
# that only finish it: "(standard size)", "DIN 84 galvanized", "and rear lid".
LIMIT = /\A(?:\(?(?:from|up to|only|use|see|for|make)\b|M ?\d|\d{3}\b|\d{1,2}\/\d\d|N ?\d|[*]|.*\b(?:Chassis|Engine|Axle) No)/
def name_and_lines(desc, more)
  d = desc.to_s.strip
  rest = more.map(&:strip).reject(&:empty?)
  # "Clamp half up to Chassis No. 20 – 117 901": a limit printed on the name line
  if (m = d.match(/\A(\S.*?)\s+((?:from|up to) (?:Chassis|Engine) No\. .+)\z/)) && !m[1].match?(/\(|[–-]\z/)
    d = m[1]
    rest.unshift(m[2])
  end
  while (l = rest.first)
    goes_on = d.match?(/[–,-]\z/) || (!l.match?(LIMIT) && l.match?(/\A(?:DIN\b|galvanized|(?:chromium|zinc|cadmium|nickel) plated|high polish|and\b|with\b|\([^)]*\)\z)/))
    break if !goes_on || l.match?(/(?:Chassis|Engine|Axle) No/)
    d = "#{d} #{rest.shift}"
  end
  [d.sub(/\s*[–-]\z/, ""), rest]
end

# Some readings note a quantity, type or date in the line it is printed on:
# "up to Engine No. 627 578 [qty: 1] [type: 42 bhp]", "466 silver beige [date: 3/55 – 7/65]".
def untag(line)
  qty = [line["qty"].to_s]
  tms = [line["type_model"].to_s]
  more = (line["more"] || []).map do |l|
    q = l[/\[qty: ?([^\]]*)\]/, 1]
    t = l[/\[type(?:_model)?: ?([^\]]*)\]/, 1]
    d = l[/\[date: ?([^\]]*)\]/, 1]
    qty << q if q
    tms << t if t
    [d, l.gsub(/\s*\[[a-z_]+[: ][^\]]*\]/, "").strip].compact.join(" ")
  end
  line.merge("qty" => qty.reject(&:empty?).join(" | "), "type_model" => tms.reject(&:empty?).join(" | "), "more" => more)
end

def values(line)
  line = untag(line)
  key, prefix, also = keys_of(line["key"])
  d, rest = name_and_lines(line["description"], line["more"] || [])
  marker, pn = Parts.split_marker(line["part_no"])
  q = line["qty"].to_s.strip.split(%r{\s*[|;]\s*|\s+/\s+}).map { |x| x.match?(/\Ax\z/i) ? "×" : x }
  tm = line["type_model"].to_s.strip.split(%r{\s*\|\s*|\s+/\s+}).join("\n")
  { "key" => key, "key_prefix" => prefix, "also_keys" => also, "marker" => marker, "part_no" => pn.empty? ? nil : pn,
    "description" => d, "quantity" => q.length > 1 ? q : q.first, "applicability" => rest.empty? ? nil : rest.join("\n"),
    "applicability_inline" => false, "type_and_model" => tm.empty? ? nil : tm }
end

# `unsure` is the reader's note; `doubt: true` is set when a second look at high
# zoom could not settle it. Only then does the site say "Check against the page".
def doubt?(line)
  line["doubt"] == true
end

def like(a, b)
  a, b = a.to_s, b.to_s
  return 0.0 if a.empty? || b.empty?
  Parts.ratio(a, b)
end

# order-keeping pairing of the page's rows with the reading's lines
def pair(rows, vals)
  sim = lambda do |r, v|
    n = like(r["part_no_norm"], v["part_no"] && Parts.norm_part(v["part_no"]))
    d = like(r["description"].to_s.downcase[0, 30], v["description"].downcase[0, 30])
    s = v["part_no"] && !r["part_no_norm"].to_s.empty? ? 0.75 * n + 0.25 * d : 0.8 * d
    s >= 0.5 ? s - (r["hidden"] ? 0.3 : 0) : -1
  end
  s = Array.new(rows.length) { |i| Array.new(vals.length) { |j| sim.call(rows[i], vals[j]) } }
  t = Array.new(rows.length + 1) { Array.new(vals.length + 1, 0.0) }
  (rows.length - 1).downto(0) do |i|
    (vals.length - 1).downto(0) do |j|
      t[i][j] = [t[i + 1][j], t[i][j + 1], s[i][j].positive? ? s[i][j] + t[i + 1][j + 1] : -1].max
    end
  end
  out = {}
  i = j = 0
  while i < rows.length && j < vals.length
    if s[i][j].positive? && t[i][j] == s[i][j] + t[i + 1][j + 1] then out[j] = rows[i]; i += 1; j += 1
    elsif t[i][j] == t[i + 1][j] then i += 1
    else j += 1
    end
  end
  out
end

files.each do |f|
  reading = YAML.safe_load(File.read(f))
  n = reading["page"]
  here = cats.flat_map { |slug, c| c["rows"].select { |r| r["pdf_page"] == n }.map { |r| [slug, r] } }
  if here.empty?
    $report << { page: n, skip: "no rows of this page in the catalog" }
    next
  end
  slug_of = here.to_h { |slug, r| [r["id"], slug] }
  rows = here.map(&:last).sort_by { |r| [here.map(&:first).uniq.index(slug_of[r["id"]]), r["row_order"]] }
  lines = reading["rows"].reject { |l| l.key?("heading") }
  vals = lines.map { |l| values(l) }
  pairs = pair(rows, vals)
  main = here.map(&:first).tally.max_by(&:last).first
  slug = slug_of[(pairs.min_by(&:first) || [0, rows.first]).last["id"]] || main
  order = Hash.new { |h, k| h[k] = [] }
  lines.each_with_index do |line, j|
    v = vals[j]
    if (r = pairs[j])
      slug = slug_of[r["id"]]
      old = r.slice("key", "also_keys", "part_no", "quantity", "applicability", "type_and_model", "description", "hidden")
      machine = %w[pdf_text tesseract third].filter_map { |k| r.dig("readings", k) }
      $report << { page: n, id: r["id"], old: old, new: v.dup, machine: machine.map { |m| m.slice("key", "part_no", "quantity", "applicability", "type_and_model") }, unsure: line["unsure"].to_s }
    else
      base = rows.find { |x| slug_of[x["id"]] == slug } || rows.first
      id = format("%s-%s-r%02d", slug, base["printed_page"] || "p#{n}", j + 1)
      id = "#{id}x" while slug_of.key?(id) || cats.any? { |_, c| c["rows"].any? { |x| x["id"] == id } }
      r = { "id" => id, "edition" => base["edition"], "printed_page" => base["printed_page"], "pdf_page" => n, "row_order" => 0,
            "key" => nil, "key_prefix" => nil, "marker" => nil, "part_no" => nil, "part_no_norm" => nil, "description" => nil,
            "quantity" => nil, "applicability" => nil, "applicability_inline" => false, "chassis_from" => nil, "chassis_to" => nil,
            "chassis_ranges" => nil, "option_codes" => [], "type_and_model" => nil, "position" => nil,
            "position_status" => "suggested", "bbox_px" => nil, "bbox_source" => nil, "readings" => {}, "disagreements" => [],
            "confidence" => nil, "confidence_reasons" => [], "status" => "unverified", "reviewed_by" => nil, "reviewed_at" => nil,
            "corrections" => [], "main_group" => base["main_group"], "illustration" => base["illustration"],
            "cross_edition" => "not_available" }
      r["filed"] = base["filed"] if base.key?("filed")
      cats[slug]["rows"] << r
      slug_of[id] = slug
      $report << { page: n, id: id, added: v.dup, unsure: line["unsure"].to_s }
    end
    unless Parts::STATUSES.drop(1).include?(r["status"]) # a person's row is never changed
      v.each { |k, x| r[k] = x }
      r.delete("also_keys") if v["also_keys"].empty?
      r.delete("hidden")
      r["source"] = "claude_page"
      (r["readings"] ||= {})["claude_page"] = {
        "key" => line["key"], "part_no" => line["part_no"], "description" => line["description"], "more" => line["more"] || [],
        "quantity" => line["qty"], "type_and_model" => line["type_model"], "unsure" => line["unsure"].to_s
      }
      r["disagreements"] = []
      r["confidence"] = doubt?(line) ? "needs checking" : "readings agree"
      r["confidence_reasons"] = doubt?(line) ? ["page_reading_unsure"] : []
      Parts.derive!(r)
      r["part_no_norm"] = "" if r["part_no"].nil?
    end
    order[slug] << r
  end
  matched = order.values.flatten.map { |r| r["id"] }
  rows.reject { |r| matched.include?(r["id"]) }.each do |r|
    unless r["hidden"]
      r["hidden"] = "no such line on the page (page reading by Claude)"
      $report << { page: n, id: r["id"], hid: r.slice("key", "part_no", "description", "quantity") }
    end
    order[slug_of[r["id"]]] << r
  end
  order.each_value { |rs| rs.each_with_index { |r, k| r["row_order"] = k + 1 } }
end

cats.each do |slug, c|
  c["rows"].each { |r| Parts.derive!(r) if r["source"] != "claude_page" } # one rule for chassis limits everywhere
  c["rows"].sort_by! { |r| [r["pdf_page"], r["row_order"]] }
  c["positions"] = Rows.positions!(c["rows"], slug)
  ids = c["rows"].map { |r| r["id"] }
  abort "#{slug}: duplicate ids" if ids.uniq.length != ids.length
  Parts.dump(File.join(dir, "#{slug}.yml"), c)
end
File.write(rep_path, JSON.pretty_generate($report)) if rep_path
puts "#{files.length} pages: #{$report.count { |x| x[:new] }} rows read, #{$report.count { |x| x[:added] }} added, #{$report.count { |x| x[:hid] }} hidden, #{$report.count { |x| x[:skip] }} pages skipped"
