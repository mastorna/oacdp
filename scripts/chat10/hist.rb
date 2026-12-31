Encoding.default_external="UTF-8"; require "json"
seen={}
ARGV.each{|s| h=File.read("/home/claude/work/site-local/parts/#{s}.html"); d=JSON.parse(h[/<script[^>]*type="application\/json"[^>]*>(.*?)<\/script>/m,1]); (d["hist"]||{}).each{|id,x| next if seen[id]; seen[id]=1; puts "#{id}: "+x["versions"].flat_map{|v| v["s"].map{|q| "#{q['slug']} #{q['pn']}"}}.join(" ; ")+"  << "+x["versions"][0]["d"][0,50]}}
