require "yaml"; require "json"
read=Dir["data/parts/vw-tpl-1963-08/page-readings/p*.yml"].map{|f|f[/p(\d+)/,1].to_i} 
rows=Dir["data/parts/vw-tpl-1963-08/catalog/*.yml"].sort.reject{|f|f=~/ill32\.yml/}.flat_map{|f| YAML.unsafe_load_file(f)["rows"].reject{|r|r["hidden"]}}
rows=rows.select{|r|Dir.exist?("data")&&File.exist?("data/parts/vw-tpl-1963-08/page-readings/p#{format('%03d',r["pdf_page"])}.yml")}
s=rows.sort_by{|r|r["id"]}.shuffle(random: Random.new(20261231)).first(150)
w,wo=s.partition{|r|r["bbox_px"]}
warn "pool #{rows.size}, with place #{w.size}, without #{wo.size}"
File.write("/home/claude/work/c6/final-rows.json",JSON.generate(w.sort_by{|r|[r["pdf_page"],r["row_order"]]}))
File.write("/home/claude/work/c6/final-noplace.json",JSON.generate(wo))
vis=rows.group_by{|r|r["pdf_page"]}
wo.each{|r| puts [r["pdf_page"],"row #{vis[r["pdf_page"]].sort_by{|x|x["row_order"]}.index(r)+1} of #{vis[r["pdf_page"]].size}"].join(" ")}
