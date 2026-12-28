require "yaml"
dir = ARGV[0]
tot = ag = pn = 0
Dir[File.join(dir, "*.yml")].each do |f|
  d = YAML.load_file(f) rescue next
  (d["rows"] || []).each do |r|
    tot += 1
    ag += 1 if r["confidence"] == "readings agree"
    pn += 1 if r["part_no"]
  end
end
puts "rows #{tot}  agree #{ag} (#{(100.0 * ag / tot).round(1)}%)  with part number #{pn}"
