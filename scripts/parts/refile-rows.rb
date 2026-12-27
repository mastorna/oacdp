#!/usr/bin/env ruby
# Move catalog rows to the file of the illustration (or main group) that the
# page map now gives their PDF page, after a page decision changed it. Rows,
# their page entries and their positions move as they are: nothing is read
# again, so person and AI corrections are kept. Moved rows and positions get
# ids of their new file; printed page numbers follow the page map.
#
#   ruby scripts/parts/refile-rows.rb src/_data/parts/vw-tpl-1963-08/page-map.yml \
#        data/parts/vw-tpl-1963-08/catalog [--dry-run]
#
# Ruby standard library only.

require "yaml"
require_relative "lib/parts"
require_relative "lib/book"

map_path, dir, flag = ARGV
abort "usage: refile-rows.rb PAGE_MAP CATALOG_DIR [--dry-run]" unless map_path && dir && File.directory?(dir)
dry = flag == "--dry-run"
pages = Parts.load(map_path)["pages"].to_h { |p| [p["pdf_page"], p] }

def target_slug(p)
  p["illustration"] ? Book.slug(p["illustration"]) : "ill-unknown-#{(p['main_group'] || 'x').downcase}"
end

files = Dir[File.join(dir, "*.yml")].sort.to_h { |f| [File.basename(f, ".yml"), Parts.load(f)] }
template = files.values.first
moves = Hash.new { |h, k| h[k] = [] }
renumbered = []

files.each do |slug, data|
  data["rows"].each do |r|
    p = pages[r["pdf_page"]] or next
    if p["printed_page"] && r["printed_page"] != p["printed_page"]
      renumbered << "#{r['id']}: #{r['printed_page'].inspect} -> #{p['printed_page']}"
      r["printed_page"] = p["printed_page"]
    end
    # a row read from a page shared by two illustrations stays where it was put
    # (see fix-pdf740-split.rb)
    next if r["filed"]
    to = target_slug(p)
    moves[[slug, to]] << r unless to == slug
  end
  data["pages"].each { |pe| pp = pages[pe["pdf_page"]]; pe["printed_page"] = pp["printed_page"] if pp && pp["printed_page"] }
end

changed = renumbered.empty? ? [] : files.keys
moves.each do |(from, to), rows|
  src = files[from]
  dst = files[to] ||= begin
    p = pages[rows.first["pdf_page"]]
    { "edition" => template["edition"], "illustration" => { "number" => p["illustration"], "slug" => to, "title" => nil,
      "main_group" => p["main_group"], "drawing" => nil, "lists" => { "pdf_pages" => [] } },
      "conventions" => template["conventions"], "pages" => [], "callouts" => [], "positions" => [], "rows" => [] }
  end
  nums = rows.map { |r| r["pdf_page"] }.uniq
  rename = ->(id) { id&.sub(/\A#{Regexp.escape(from)}-/, "#{to}-") }
  pos_ids = rows.map { |r| r["position"] }.compact.uniq
  pos_ids.each do |pid|
    next if dst["positions"].any? { |x| x["id"] == rename.(pid) }
    old = src["positions"].find { |x| x["id"] == pid }
    dst["positions"] << old.merge("id" => rename.(pid)) if old
  end
  rows.each do |r|
    src["rows"].delete(r)
    r["id"] = rename.(r["id"])
    r["position"] = rename.(r["position"])
    r["illustration"] = pages[r["pdf_page"]]["illustration"]
    r["main_group"] = pages[r["pdf_page"]]["main_group"]
    dst["rows"] << r
  end
  src["positions"].reject! { |x| pos_ids.include?(x["id"]) && src["rows"].none? { |r| r["position"] == x["id"] } }
  moved_pages = src["pages"].select { |pe| nums.include?(pe["pdf_page"]) }
  src["pages"] -= moved_pages
  dst["pages"] += moved_pages
  src["illustration"]["lists"]["pdf_pages"] -= nums
  dst["illustration"]["lists"]["pdf_pages"] = (dst["illustration"]["lists"]["pdf_pages"] + nums).uniq.sort
  dst["pages"].sort_by! { |pe| pe["pdf_page"] }
  dst["rows"].sort_by!.with_index { |r, i| [r["pdf_page"], r["row_order"] || 0, i] }
  ids = dst["rows"].map { |r| r["id"] }
  abort "#{to}: duplicate row ids after the move: #{ids.tally.select { |_, n| n > 1 }.keys.first(5).join(', ')}" if ids.uniq.length != ids.length
  puts "#{from} -> #{to}: PDF #{nums.join(', ')} (#{rows.length} rows)"
  changed |= [from, to]
end
renumbered.each { |l| puts "printed page: #{l}" }
puts "nothing to move" if changed.empty?
exit if dry

changed.each do |slug|
  data = files[slug]
  path = File.join(dir, "#{slug}.yml")
  if data["rows"].empty? && slug.start_with?("ill-unknown-")
    File.delete(path) if File.exist?(path)
    puts "removed #{path} (no rows left)"
    next
  end
  Parts.dump(path, data)
end
