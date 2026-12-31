#!/usr/bin/env ruby
# Tests for "History of this part" (src/_plugins/parts_history.rb).
#   bundle exec ruby scripts/parts/test_history.rb
require "jekyll"
require_relative "../../src/_plugins/parts_preview"
require_relative "../../src/_plugins/parts_history"
require_relative "../../src/_plugins/refinements"

$fails = 0
$count = 0
def eq(name, got, want)
  $count += 1
  return if got == want
  $fails += 1
  warn "FAIL #{name}\n  got:  #{got.inspect}\n  want: #{want.inspect}"
end
H = PartsHistory
$n = 0
def part(pn, name, limit = nil, extra = {})
  { "id" => "r#{$n += 1}", "pn" => pn, "pnn" => pn.gsub(/[^0-9A-Za-z]/, "").upcase, "d" => name, "a" => limit, "q" => "1", "pp" => "1-1", "pdf" => 1 }.merge(extra)
end
LATER = { "slug" => "ill30", "sheet" => "ill30", "book" => "l" }.freeze
EARLY = { "slug" => "bt18", "sheet" => "bt18", "book" => "b" }.freeze
def link(later, early = [], extra = {})
  H.build([LATER.merge("rows" => later), EARLY.merge("rows" => early)], { "drawings" => { "bt18" => ["ill30"] } }.merge(extra), [[117_901, "Feb 1955"], [1_328_871, "Jul 1964"]])
end
def numbers(res, row) = (res["all"][res["of"][row["id"]]] || { "versions" => [] })["versions"].map { |v| v["pn"] }

# numbers
eq "20- number", H.order_of("20 – 117 901"), 117_901
eq "short 20- number", H.order_of("20 – 10 518"), 10_518
eq "9 digits come after 7", H.order_of("215 000 001") > H.order_of("1 328 871"), true
eq "the first 1965 bus follows the last 1964 one", H.after(1_328_871), H.order_of("215 000 001")
eq "the next model year", H.after(H.order_of("216 190 000")), H.order_of("217 000 001")
eq "model digits don't matter for the order", H.order_of("265 000 001"), H.order_of("215 000 001")
eq "from and up to", H.limits("from Chassis No. 20 – 117 902 up to 802 985").map { |l| [l[:f], l[:t]] }, [[117_902, 802_985]]
eq "a remark in brackets is no limit", H.limits("(use 211 817 507 A up to Chassis No. 20-117 901)"), []
eq "engine series are kept apart", H.hands_over?(H.limits("up to Engine No. 140 935")[0], H.limits("from Engine No. H 0 140 936")[0]), false
eq "a limit that can't be read", H.limits("from Chassis No. February 1967"), nil

# within the 1963 book
a = part("211 501 615", "Brake drum, rear", "up to Chassis No. 20 – 117 901")
b = part("211 501 617 A", "Brake drum, rear", "from Chassis No. 20 – 117 902")
r = link([b, a])
eq "one ends where the other begins: one part, earliest first", numbers(r, a), ["211 501 615", "211 501 617 A"]
eq "dates come from the month-end numbers", r["all"].values[0]["versions"].map { |v| [v["from"], v["to"]] }, [[nil, "Feb 1955"], ["Jul 1964", nil]]
eq "left and right are two parts", numbers(link([part("1", "Lever, left", "up to Chassis No. 20 – 117 901"), x = part("2", "Lever, right", "from Chassis No. 20 – 117 902")]), x), []
eq "right-hand drive is another part", numbers(link([part("1", "Pedal (LHD)", "up to Chassis No. 20 – 117 901"), x = part("2", "Pedal (RHD)", "from Chassis No. 20 – 117 902")]), x), []
eq "other models are another part", numbers(link([part("1", "Panel", "up to Chassis No. 20 – 117 901", "tm" => "261-264"), x = part("2", "Panel", "from Chassis No. 20 – 117 902", "tm" => "241, 244")]), x), []
eq "an option is another part", numbers(link([part("1", "Seat", "up to Chassis No. 20 – 117 901", "tm" => "M 80"), x = part("2", "Seat", "from Chassis No. 20 – 117 902")]), x), []
eq "two sizes for the same buses are not versions", numbers(link([x = part("211 501 131", "Gasket 0.20 mm – Tube", "from Chassis No. 1 000 001"), part("211 501 133", "Gasket 0.10 mm – Tube", "from Chassis No. 1 000 001"),
                                                                   part("211 501 129", "Gasket 0.30 mm – Tube", "up to Chassis No. 1 000 000")]), x), []
eq "same number but for the letter, with a gap", numbers(link([x = part("211 501 615", "Drum", "up to Chassis No. 20 – 117 901"), part("211 501 615 B", "Drum", "from Chassis No. 1 000 001")]), x), ["211 501 615", "211 501 615 B"]
eq "a gap and an unrelated number: no", numbers(link([x = part("211 501 615", "Drum", "up to Chassis No. 20 – 117 901"), part("211 501 999", "Drum", "from Chassis No. 1 000 001")]), x), []
eq "plain nuts are not versions of each other", numbers(link([x = part("N 11 008 3", "Nut, hex. M 8 DIN 934 galvanized", "up to Engine No. 3 399 999"), part("N 11 006 2", "Nut, hex. M 6 DIN 934 galvanized", "from Engine No. 3 400 000")]), x), []
eq "no limit printed on either: nothing to say", numbers(link([x = part("211 501 615", "Drum"), part("211 501 615 A", "Drum")]), x), []

# between the books
e = part("501 615", "Brake drum, rear")
r = link([a, b], [e])
eq "a short number with the same name", numbers(r, a), ["501 615", "211 501 615", "211 501 617 A"]
eq "the evidence is shown, not as a suggestion", r["all"].values[0]["versions"][0]["s"][0].values_at("how", "sug"), [H::HOW["letter"], nil]
eq "same digits, another part: no link", numbers(link([x = part("111 105 213", "Woodruff key – Timing gear")], [part("105 213 a", "Bush – Flywheel bolt")]), x), []
eq "a nut is not the cylinder head it holds", numbers(link([x = part("211 101 353", "Cylinder head")], [part("101 353", "Nut – Cylinder head")]), x), []
eq "nor a gasket the cylinder it seals", numbers(link([x = part("111 101 311", "Cylinder 77 mm dia.")], [part("101 311", "Gasket between cylinder and cylinder head")]), x), []
eq "another engine's part without a limit stays out", numbers(link([x = part("211 129 023", "Carburetor", "up to Engine No. H 0 183 372", "tm" => "44 bhp"), part("211 129 027", "Carburetor", "from Engine No. H 0 183 373", "tm" => "44 bhp"),
                                                                    part("141 129 023 K", "Carburetor", nil, "tm" => "34 bhp")]), x), ["211 129 023", "211 129 027"]
r = link([x = part("211 501 631", "Oil deflector – Brake drum")], [y = part("211 501 345", "Oil deflector – Brake drum")])
eq "only the name matches: suggested", [numbers(r, x), r["all"].values[0]["versions"][0]["s"][0]["sug"]], [["211 501 345", "211 501 631"], true]
eq "a general name waits", link([x = part("211 501 631", "Circlip")], [part("211 501 345", "Circlip")]).values_at("of", "waiting").map(&:length), [0, 1]
eq "a name that fits two parts waits", link([part("211 501 631", "Oil deflector"), part("211 501 777", "Oil deflector")], [part("211 501 345", "Oil deflector")]).values_at("of", "waiting").map(&:length), [0, 1]
eq "held back by hand", link([part("211 501 631", "Oil deflector – Brake drum")], [part("211 501 345", "Oil deflector – Brake drum")], "hold_back" => [{ "part" => "211 501 345", "why" => "x" }])["of"], {}
r = link([part("211 501 615", "Drum", "from Chassis No. 20 – 117 902")], [x = part("501 615", "Drum, from chassis No. 20–041 712")])
eq "a 1950-54 part never claims a later bus", r["all"].values[0]["versions"][0]["r"], [[41_712, 117_901]]

# what changed (changes.yml)
b0, b1, b2 = part("211 501 615", "Drum", "up to Chassis No. 20 – 117 901"), part("211 501 615 D", "Drum", "up to Chassis No. 1 144 281", "tm" => "M 216"), part("211 501 615 A", "Drum", "from Chassis No. 20 – 117 902")
tale = [{ "part" => "Drum", "rows" => [["ill30", "211 501 615"], ["ill30", "211 501 615 A"], ["ill30", "211 501 615 D"]], "versions" => { "211 501 615 A" => { "changes" => [{ "what" => "Hub" }] } } }]
r = H.build([LATER.merge("rows" => [b0, b1, b2]), EARLY.merge("rows" => [])], { "drawings" => {} }, [], tale)
eq "an option part joins, in the order given", numbers(r, b1), ["211 501 615", "211 501 615 A", "211 501 615 D"]
eq "every number has the same history", [b0, b1, b2].map { |x| r["of"][x["id"]] }.uniq.length, 1
eq "the change is on its number, the option on its own", r["all"].values[0]["versions"].map { |v| [v["chg"] && 1, v["opt"]] }, [[nil, nil], [1, nil], [nil, "M 216"]]
eq "a number that isn't in the book stops the build", (H.build([LATER.merge("rows" => [b0])], { "drawings" => {} }, [], tale) && nil rescue :stopped), :stopped

one = [{ "part" => "Drum", "rows" => [["ill30", "211 501 615", "from*"]], "versions" => {} }]
c0, c1 = part("211 501 615", "Drum", "from Chassis No. 20 – 117 902"), part("211 501 615 A", "Drum", "up to Chassis No. 20 – 117 901")
r = H.build([LATER.merge("rows" => [c0, c1]), EARLY.merge("rows" => [])], { "drawings" => {} }, [], one)
eq "an entry shows just its own rows, even one", numbers(r, c0), ["211 501 615"]
R = Refinements
eq "book dates", [R.say(R.date_of("22 May 50")), R.say(R.date_of("Febr. 50")), R.say(R.date_of("2o Apr. 50"))], ["22 May 1950", "February 1950", "20 April 1950"]
eq "the same chassis number, printed differently", ["20-117 902", "1 144 303 (2/1t)"].map { |x| R.digits(x) }, %w[117902 1144303]
eq "brackets in words", ["2/1t", "M216", "2/all", "221-223, 241-251"].map { |x| R.only(x) }, ["1-ton buses", "option M 216", nil, "models 221-223, 241-251"]

# full numbers for the short ones
ends = H.endings([part("111 601 131", "Spring – Hub cap"), part("113 129 131", "Choke shaft"), part("111 209 159", "Nut, hex. – Fuel tap")])
eq "full number, same part", H.later_numbers("601 131", "Spring – Hub cap", ends).keys, ["111 601 131"]
eq "full number, another part", H.later_numbers("129 131", "Return spring – Choke", ends).keys, []
eq "full number, translated differently", H.later_numbers("209 159", "Nut, hex. – Fuel cock", ends, "209 159" => "111 209 159").keys, ["111 209 159"]
eq "a letter is a different number", H.later_numbers("601 131 a", "Spring – Hub cap", ends).keys, []

puts "#{$count - $fails}/#{$count} passed"
exit($fails.zero? ? 0 : 1)
