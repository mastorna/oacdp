# encoding: utf-8
require "json"
d=JSON.parse(File.read("src/_data/parts/vw-tpl-1963-08/ill32-history.json", encoding: "utf-8"))
ARGV.each{|id| p=d["positions"][id]; puts "== #{p["label"]}"; p["versions"].each{|v| puts "  #{v["pn"]} | #{v["d"]} | #{v["about_from"]} - #{v["about_to"]} | "+v["sources"].map{|s| s["book"]+":"+(s["a"]||"-")+(s["how"] ? " ["+s["how"][0,50]+"]":"")}.join("; ")}; p["refinements"].each{|r| puts "  R #{r["dates"].join("/")} #{r["chassis"].join(",")} #{r["heading"]} about=#{r["about"]} same=#{r["same_chassis"]}"}; puts p["notes"]}
