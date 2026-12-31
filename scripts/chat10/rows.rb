Encoding.default_external = "UTF-8"
# rows.rb SLUG... : key, number, name, applicability of the parts lines, with their history
require "json"
ARGV.each do |s|
  h=File.read("/home/claude/work/site-local/parts/#{s}.html"); j=h[/<script[^>]*type="application\/json"[^>]*>(.*?)<\/script>/m,1]; d=JSON.parse(j)
  puts "== #{s} #{h[/<h1[^>]*>(.*?)<\/h1>/m,1].to_s.gsub(/<[^>]+>/,'').strip}"
  d["rows"].each{|r| puts [r["key"],r["pn"],r["d"].to_s.gsub(/\s+/,' ')[0,80],r["q"],r["tm"].to_s.gsub(/\s+/,' ')[0,50],r["a"].to_s.gsub(/\s+/,' ')[0,110],r["hist"]].join(" | ")}
end
