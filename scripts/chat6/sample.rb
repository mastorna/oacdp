# Draw N random shown rows (seeded) and write only where they are, never what they say.
require "yaml"; require "json"
seed, n, out = ARGV[0].to_i, ARGV[1].to_i, ARGV[2]
pm = YAML.unsafe_load_file("src/_data/parts/vw-tpl-1963-08/page-map.yml")["pages"].to_h{|p|[p["pdf_page"],p]}
rows = Dir["data/parts/vw-tpl-1963-08/catalog/*.yml"].sort.flat_map{|f| YAML.unsafe_load_file(f)["rows"].reject{|r|r["hidden"]}.map{|r| r.merge("_f"=>File.basename(f,".yml"))}}
s = rows.sort_by{|r|r["id"]}.shuffle(random: Random.new(seed)).first(n).sort_by{|r|[r["pdf_page"],r["row_order"]]}
File.write(out+"-rows.json", JSON.pretty_generate(s))
s.each_with_index{|r,i|
  w,h = pm[r["pdf_page"]]["image_px"]
  b = r["bbox_px"]
  vis = rows.select{|x|x["pdf_page"]==r["pdf_page"]}.sort_by{|x|x["row_order"]}
  puts [i+1, r["pdf_page"], "row #{vis.index{|x|x["id"]==r["id"]}+1}/#{vis.size}", b ? "y #{(b[1]*1.0/h).round(3)}-#{(b[3]*1.0/h).round(3)}" : "y none", "#{w}x#{h}"].join("\t")
}
warn s.map{|r|r["confidence"]}.tally.inspect, "pages #{s.map{|r|r["pdf_page"]}.uniq.size}", "no bbox #{s.count{|r|r["bbox_px"].nil?}}"
