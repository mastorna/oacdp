#!/usr/bin/env ruby
# Tests for the search index (src/_plugins/parts_search.rb).
#   bundle exec ruby scripts/parts/test_search.rb
require "jekyll"
require_relative "../../src/_plugins/parts_search"

$fails = 0
$count = 0
def eq(name, got, want)
  $count += 1
  return if got == want
  $fails += 1
  warn "FAIL #{name}\n  got:  #{got.inspect}\n  want: #{want.inspect}"
end
M = YAML.safe_load_file(File.expand_path("../../src/_data/models.yml", __dir__))
def row(pn, extra = {})
  { "id" => "x", "pn" => pn, "d" => "Part", "key" => 1, "pp" => "6-5", "pdf" => 342, "conf" => "agree", "ranges" => [{ "f" => nil, "t" => nil }] }.merge(extra)
end
rng = ->(f, t) { { "ranges" => [{ "f" => f, "t" => t }] } }

eq "1963 line without a limit is a 1955–67 part", PartsSearch.buses(row("1"), "l"), "l"
eq "1963 line ending at 20-117 901 is a Barndoor part", PartsSearch.buses(row("1", rng.call(nil, 117_901)), "l"), "b"
eq "1963 line from 20-117 902", PartsSearch.buses(row("1", rng.call(117_902, nil)), "l"), "l"
eq "the same line for both buses", PartsSearch.buses(row("1", "ranges" => [{ "f" => nil, "t" => 117_901 }, { "f" => 117_902, "t" => nil }]), "l"), "bl"
eq "1950–54 book is Barndoor", PartsSearch.buses(row("1"), "b"), "b"
eq "a misread \"up to\" still ends at the last Barndoor", PartsSearch.buses(row("1", "a" => "up lo Chassis No. 20 ~ 117 901"), "l"), "b"
eq "a \"use ...\" remark is no limit", PartsSearch.buses(row("1", "a" => "(use 211 817 507 A up to Chassis No. 20-117 901)"), "l"), "l"

fit = ->(x, b = "l") { PartsSearch.fit(row("1", x), b, M) }
eq "models of one bus are named", fit.call("tm" => "241,244"), "Models 241,244 (Micro Bus De Luxe)"
eq "a range across buses is as printed", fit.call("tm" => "211-244"), "Models 211-244"
eq "leader dots before the models are dropped", fit.call("tm" => ". . . 1 261-264"), "Models 261-264 (Pick-up)"
eq "an option code is not a model", fit.call("tm" => "M 220"), "M 220"
eq "noise is not a fit", fit.call("tm" => "~"), ""
eq "chassis line as printed", fit.call("a" => "from Chassis No. 1 144 282\nzinc plated"), "from Chassis No. 1 144 282"
eq "Barndoor: one type only", fit.call({ "types" => "Micro Bus De Luxe (24): 2" }, "b"), "Micro Bus De Luxe (24) only"
eq "Barndoor: some types", fit.call({ "types" => "Micro Bus (22): 1; Kombi (23): 1" }, "b"), "Micro Bus (22), Kombi (23)"

later = [row("111 601 131"), row("113 609 209"), row("211 609 209"), row("211 501 615 A")]
early = [row("601 131"), row("609 209"), row("501 615"), row("211 601 021")]
idx = PartsSearch.index([{ "slug" => "ill32", "label" => "Illustration 32", "title" => "Brakes", "book" => "l", "rows" => later },
                         { "slug" => "bt20", "label" => "Bildtafel 20", "title" => "Brakes", "book" => "b", "rows" => early }], M)
full = idx["rows"].last(4).map { |r| r[9] }
eq "one full number with this ending", full[0], ["111 601 131"]
eq "several full numbers: all of them", full[1], ["113 609 209", "211 609 209"]
eq "a letter suffix is a different number", full[2], nil
eq "a full number has no candidates", full[3], nil

puts "#{$count - $fails}/#{$count} passed"
exit($fails.zero? ? 0 : 1)
