#!/usr/bin/env ruby
# Apply key corrections from a key-column re-read to the catalog.
#
# The first machine readings of the parts lists often missed the Key No.
# column: copier speckle sits right beside it. A second reading of just that
# column (scripts/parts/reread-keys.py) was checked against the order of keys
# in VW's lists and against the drawings' numbered rings, and the doubtful
# cases were looked at on the page. This writes the result:
#
#   ruby scripts/parts/apply-key-reread.rb data/parts/vw-tpl-1963-08/key-reread.yml \
#        data/parts/vw-tpl-1963-08/catalog
#
# Each corrected row keeps its other readings; the key-column reading is added
# as readings.key_column, and the row stays a machine reading (status
# unverified). Positions are worked out again for the
# files that changed. Ruby standard library only.

require "yaml"
require_relative "lib/parts"
require_relative "lib/rows"

list_path, dir = ARGV
abort "usage: apply-key-reread.rb KEY_REREAD_YML CATALOG_DIR" unless list_path && dir && File.directory?(dir)
fixes = Parts.load(list_path)["rows"].to_h { |f| [f["id"], f] }

changed = 0
Dir[File.join(dir, "*.yml")].sort.each do |path|
  data = Parts.load(path)
  hit = false
  data["rows"].each do |r|
    f = fixes[r["id"]] or next
    key = f["key"]
    prefix = key.to_s[/\A([A-E]) /, 1]
    value = key.nil? ? nil : (prefix ? key : Integer(key))
    resplit = f["resplit"] && (m = r["part_no"].to_s.match(/\A(\d{1,3}) (\d{3} \d{3})\z/)) && m[1] == key.to_s &&
              (d = r["description"].to_s.match(/\A(\d{3}(?: [A-Z])?)\s+(.*)\z/m))
    next if r["key"] == value && r["key_prefix"] == prefix && !resplit
    if resplit
      # the first reading put the key in front of the part number and the part
      # number's last group in front of the description: "106 221 841" + "631 H Handle"
      r["readings"]["key_column"] ||= {}
      r["part_no"] = "#{m[2]} #{d[1]}"
      r["part_no_norm"] = r["part_no"].delete(" ")
      r["description"] = d[2]
      r["readings"]["key_column"]["part_no_resplit"] = true
    end
    (r["readings"] ||= {})["key_column"] = { "key" => value, "key_prefix" => prefix, "conf" => f["conf"],
                                              "cell_px" => f["cell"], "part_no_resplit" => r.dig("readings", "key_column", "part_no_resplit") }.compact
    r["key"] = value
    r["key_prefix"] = prefix
    hit = true
    changed += 1
  end
  next unless hit
  slug = File.basename(path, ".yml")
  data["positions"] = Rows.positions!(data["rows"], slug)
  Parts.dump(path, data)
end
missing = fixes.keys - Dir[File.join(dir, "*.yml")].flat_map { |p| Parts.load(p)["rows"].map { |r| r["id"] } }
warn "#{missing.size} corrections name rows that no longer exist: #{missing.first(5).join(', ')}" if missing.any?
puts "#{changed} rows changed"
