#!/usr/bin/env ruby
# Apply the plan made by merge-page-readings.py to the parts catalog: rows the
# page readings changed or added (source: claude_page) replace or join the
# file's rows, and every row takes its new place on its page. Positions are
# worked out again. Keeps the catalog's YAML format. Ruby standard library only.
#
#   ruby scripts/parts/apply-page-readings.rb /path/to/merge-plan.json data/parts/vw-tpl-1963-08/catalog
require "json"
require_relative "lib/parts"
require_relative "lib/rows"

plan_path, dir = ARGV
abort "usage: apply-page-readings.rb PLAN_JSON CATALOG_DIR" unless plan_path && dir
plan = JSON.parse(File.read(plan_path))
plan.each do |slug, (changed, order)|
  path = File.join(dir, "#{slug}.yml")
  data = Parts.load(path)
  by_id = data["rows"].to_h { |r| [r["id"], r] }
  changed.each do |c|
    if (r = by_id[c["id"]])
      # a key read as a dash on the page clears the machine's key, so nil is copied too
      %w[key key_prefix].each { |k| r[k] = c[k] if c.key?(k) }
      %w[also_keys part_no part_no_norm source hidden].each { |k| r[k] = c[k] if c.key?(k) && !c[k].nil? }
      (r["readings"] ||= {})["claude_page"] = c.dig("readings", "claude_page") if c.dig("readings", "claude_page")
      r["part_no_norm"] = Parts.norm_part(r["part_no"]) if c.key?("part_no")
    else
      Parts.derive!(c)  # part_no_norm, chassis range and option codes from the printed lines
      data["rows"] << c
      by_id[c["id"]] = c
    end
  end
  order.each { |id, o| by_id[id]["row_order"] = o if by_id[id] }
  data["rows"].sort_by! { |r| [r["pdf_page"], r["row_order"]] }
  ids = data["rows"].map { |r| r["id"] }
  abort "#{slug}: duplicate ids" if ids.uniq.size != ids.size
  data["positions"] = Rows.positions!(data["rows"], slug)
  Parts.dump(path, data)
  puts "#{slug}: #{changed.size} rows changed or added"
end
