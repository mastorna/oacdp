require "yaml"; require "json"
map = YAML.load_file("src/_data/parts/vw-tpl-1963-08/page-map.yml")
tot_r = tot_m = 0; out = []
map["illustrations"].each do |i|
  slug = i["slug"]; f = "data/parts/vw-tpl-1963-08/catalog/#{slug}.yml"; next unless File.exist?(f)
  d = YAML.load_file(f)
  keys = d["rows"].map { |r| r["key"] && [r["key_prefix"], r["key"]].compact.join(" ").strip }.compact.uniq
  rings = []
  (i["drawing_pdf_pages"] || []).each { |n| j = "/home/claude/work/drawings/pdf-#{n}.json"; rings |= JSON.parse(File.read(j))["labels"].map { |l| l[0].to_s } if File.exist?(j) }
  miss = rings - keys
  nil_rows = d["rows"].count { |r| r["key"].nil? }
  tot_r += rings.size; tot_m += miss.size
  out << [i["number"], rings.size, miss.size, nil_rows, d["rows"].size, miss.sort_by { |k| [k[/\D+/] || "", k[/\d+/].to_i] }.join(" ")]
end
out.each { |o| puts o[0..4].join("\t") + "\t" + o[5][0, 120] }
puts "TOTAL rings #{tot_r}, rings without a row #{tot_m} (#{(100.0 * (tot_r - tot_m) / tot_r).round(1)}% covered)"
