#!/usr/bin/env ruby
# frozen_string_literal: true

# Works out "History of this part" for the whole bus from the catalogs, the same
# way the site build does (src/_plugins/parts_history.rb), and writes what was
# not shown to data/parts/history/waiting.yml:
#
#   bundle exec ruby scripts/parts/history-report.rb              # counts and waiting.yml
#   bundle exec ruby scripts/parts/history-report.rb --sample 40 SEED  # random histories to check by eye

require "jekyll"
Encoding.default_external = Encoding::UTF_8
ROOT = File.expand_path("../..", __dir__)
require File.join(ROOT, "src/_plugins/parts_preview")
require File.join(ROOT, "src/_plugins/parts_history")

def self.sheets_of(dir, book)
  Dir[File.join(ROOT, dir, "*.yml")].sort.filter_map do |f|
    slug = File.basename(f, ".yml")
    next if slug == "ill32"
    rows = PartsPreview.load_yaml(f)["rows"].reject { |r| r["hidden"] }.map do |r|
      PartsPreview.row_for_page(r, :machine).merge("types" => r["types"])
    end
    { "slug" => slug, "sheet" => slug, "book" => book, "rows" => rows }
  end
end

links = PartsPreview.load_yaml(File.join(ROOT, "data/parts/history/links.yml"))
months = PartsHistory.months_from(File.join(ROOT, "data/refinements/type2-month-end.yml"))
res = PartsHistory.build(sheets_of("data/parts/vw-5054/catalog", "b") + sheets_of("data/parts/vw-tpl-1963-08/catalog", "l"), links, months, PartsPreview.load_yaml(File.join(ROOT, "data/parts/history/changes.yml")))
books = res["of"].keys.group_by { |id| res["rows"][id]["book"] }.transform_values(&:length)
both = res["all"].values.count { |h| h["versions"].flat_map { |v| v["s"].map { |s| s["b"] } }.uniq.length > 1 }
puts "#{res['all'].length} histories (#{both} in both books) on #{books['b']} rows of 1950-54 and #{books['l']} of 1963; links #{res['links']}"
puts "waiting: #{res['waiting'].map { |w| w['why'] }.tally.sort_by { |_, c| -c }.map { |k, c| "#{c} #{k}" }.join('; ')}"

show = ->(s) { "#{s['slug']} p.#{s['pg']} | #{s['pn']} | #{s['d']} | #{s['a']} | #{s['tm']}#{" | #{s['how']}" if s['how']}" }
if (i = ARGV.index("--sample"))
  res["all"].keys.sort_by { |k| k[1..].to_i }.sample(ARGV[i + 1].to_i, random: Random.new(ARGV[i + 2].to_i)).each do |k|
    puts "\n#{k}"
    res["all"][k]["versions"].each { |v| puts "  #{v['pn']} (#{v['from']}..#{v['to']})"; v["s"].each { |s| puts "      #{show.call(s)}" } }
  end
  exit
end

out = res["waiting"].map do |w|
  { "why" => w["why"], "rows" => w["rows"].map { |r| "#{r['id']}: #{r['pn']}, #{PartsHistory.one_line(r['r']['d'])}" } }
end
File.write(File.join(ROOT, "data/parts/history/waiting.yml"),
           "# Possible links between part versions that the site doesn't show, with the reason.\n" \
           "# Made by scripts/parts/history-report.rb; don't edit.\n#{out.to_yaml.sub(/\A---\n/, '')}")
puts "wrote data/parts/history/waiting.yml (#{out.length})"
