require "yaml"
gaps={"ill1a1"=>%w[42 43 66 67 A54 A55],"ill23"=>%w[41],"ill29"=>%w[45 46],"ill31"=>%w[24],"ill42"=>%w[4 5 9],"ill44"=>%w[13],"ill47a47"=>%w[9],"ill49"=>%w[15],"ill51"=>%w[41 81],"ill52"=>%w[59],"ill56a56"=>%w[31],"ill62"=>%w[14 15],"ill33a33"=>%w[A18],"ill61"=>%w[5]}
gaps.each{|f,ks| p="data/parts/vw-tpl-1963-08/catalog/#{f}.yml"; d=YAML.load_file(p) rescue (puts "no #{f}"; next)
 rows=d["rows"].reject{|r| r["hidden"]}
 ks.each{|k| pre=k[/^[A-Z]/]||""; n=k[/\d+/].to_i
  near=rows.select{|r| kk=r["key"].to_s.gsub(" ",""); kk=~/^#{pre}(\d+)$/ && ($1.to_i-n).abs<=1}
  puts "#{f} #{k}: "+near.map{|r| "#{r["key"]}@#{r["pdf_page"]} #{r["part_no"]}"}.join("; ")}}
