# frozen_string_literal: true

require "json"
require "set"
require "yaml"

# "History of this part" for the whole bus, worked out while the site is built
# from the rows of the parts pages themselves (like parts_search.rb), so it can
# only point at a row that is on a page. Illustration 32 (brakes) keeps its own
# history, checked by hand (scripts/parts/history.rb); Bildtafel 20 borrows it.
#
# Two rows are versions of one part only when the books say so:
#   next     the same name on the same illustration, and one row's printed limit
#            ends where the other's begins ("up to 20-117 901", "from 20-117 902")
#   letter   the same name and the same number apart from its first three digits
#            and its letter (211 703 021, 211 703 021 A), with limits that don't
#            overlap
#   same     the same part number in both books, on matching drawings
#   short    a 1950-54 number printed without its first three digits that has one
#            full match in the 1963 book
#   name     a pair in data/parts/history/links.yml, each looked at by itself;
#            shown as "Suggested link, not verified"
# Left and right, LHD and RHD, option codes and printed models keep parts apart.
# Whatever nearly matches goes to data/parts/history/waiting.yml (made by
# scripts/parts/history-report.rb) and is not shown.
module PartsHistory
  MONTHS = %w[January February March April May June July August September October November December].freeze
  LAST_SERIAL = 1_328_871 # July 1964; the next bus is 2x5 000 001
  LAST_BARNDOOR = 117_901
  YEAR = 10_000_000       # 9-digit numbers: the third digit is the model year
  YEAR_END = 190_000      # "up to 216 190 000": the end of a model year
  RHD = %w[214 216 224 228 234 238 244 264 268 274].freeze
  LHD = %w[211 213 215 221 223 225 231 233 235 237 241 251 261 263 265 267 271 273 281 285].freeze
  TYPE_FAMILY = { "Delivery Van" => "21", "Micro Bus" => "22", "Kombi" => "23", "Micro Bus De Luxe" => "24", "Pick up" => "26", "Ambulance" => "27" }.freeze
  SIDE = /\b(left|right|front|rear|upper|lower|inner|outer|center|middle|top|bottom|intermediate|centre|short|long|small|large|driver's|passenger's)\b/.freeze
  NUM = /\d[\d ]*\d|\d/.freeze
  module_function

  # --- numbers -------------------------------------------------------------
  # A chassis number's place in the order they were built, or nil.
  def order_of(printed)
    t = printed.to_s.delete(" ").tr("–—~", "---")
    return Regexp.last_match(1).to_i if t =~ /\A20-(\d{4,6})\z/
    return t.to_i if t =~ /\A\d{4,7}\z/ && t.to_i <= 1_400_000
    return Regexp.last_match(1).to_i * YEAR + Regexp.last_match(2).to_i if t =~ /\A2[1-8]([5-8])(\d{6})\z/
    nil
  end

  def after(order)
    return 5 * YEAR + 1 if order == LAST_SERIAL
    return (order / YEAR + 1) * YEAR + 1 if order > YEAR && order % YEAR == YEAR_END
    order + 1
  end

  LIMIT = /(?<w>from|up to)\s+(?:(?<kind>chassis|engine)\s+No\.?\s*)?(?<n>(?:H\s*)?(?:20\s*[–—~-]\s*)?\d[\d ]*\d)/i.freeze

  # The limits a line prints: [{ kind:, f:, t:, fp:, tp: }], f and t in building
  # order for chassis numbers and as text for engine numbers (their series don't
  # follow each other). Text in brackets is about another part, so it is left out
  # unless the whole line is the limit. nil when a limit can't be read.
  def limits(text)
    out = []
    text.to_s.each_line do |line|
      # "M 216 and from Chassis No. 1 144 282": buses with that option, and every bus
      # from there on. Read as "from"; the panel shows the whole line as printed.
      line = line.gsub(/\([^)]*\)?/, " ")
      next if line.lstrip.start_with?("use ", "the part", "see ")
      kind = nil
      cur = nil
      line.scan(LIMIT) do
        m = Regexp.last_match
        kind = m[:kind].downcase if m[:kind]
        next unless kind
        up = m[:w].downcase == "up to"
        n = m[:n].gsub(/\s+/, " ").strip
        v = kind == "chassis" ? order_of(n) : engine_of(n)
        return nil if v.nil?
        if up && cur && cur[:t].nil? && cur[:kind] == kind
          cur[:t] = v
          cur[:tp] = n
        else
          cur = { kind: kind, f: up ? nil : v, t: up ? v : nil, fp: up ? nil : n, tp: up ? n : nil }
          out << cur
        end
      end
      return nil if cur.nil? && line =~ /\b(?:chassis|engine) no/i
    end
    out
  end

  def engine_of(printed)
    t = printed.delete(" ").tr("–—~", "---").upcase
    m = t.match(/\A(H|20-)?(\d+)\z/) or return nil
    [m[1].to_s == "H" ? "H" : "", m[2].to_i]
  end

  # one limit ends where the other begins
  def hands_over?(a, b)
    return false unless a[:kind] == b[:kind] && a[:t] && b[:f]
    return a[:t][0] == b[:f][0] && [a[:t][1], a[:t][1] + 1].include?(b[:f][1]) if a[:kind] == "engine"
    [a[:t], after(a[:t])].include?(b[:f])
  end

  # the two limits share more than the changeover number itself
  def overlap?(a, b)
    return true unless a[:kind] == b[:kind]
    if a[:kind] == "engine"
      return false if hands_over?(a, b) || hands_over?(b, a)
      lo, hi = [[a, b], [b, a]].find { |x, y| x[:t] && y[:f] && x[:t][0] == y[:f][0] && x[:t][1] < y[:f][1] }
      return !(lo && hi)
    end
    inf = 9 * YEAR
    [a[:f] || 0, b[:f] || 0].max < [a[:t] || inf, b[:t] || inf].min
  end

  # --- names ---------------------------------------------------------------
  def plain(text)
    text.to_s.tr("’", "'").gsub(/\s+/, " ").gsub(/[–—]/, "-").strip.downcase
  end

  # the name without sizes and part numbers: "cable - starter (length 830 mm)" -> "cable - starter"
  def base_name(desc)
    t = plain(desc)
    t = t.sub(/,? ?(?:from|up to) chassis no.*\z/, "")
    t = t.gsub(/\([^)]*\)?/, " ").gsub(/\b\d{3} \d{3} \d{3}(?: [a-z](?:\/[a-z])*)?\b/, " ")
    t = t.gsub(/\b(?:am|m|b|a|c)? ?\d[\d.,×x\/]*(?: ?(?:mm|v|w|dia\.?|cm|kg))?(?=\W|\z)/, " ").gsub(/\b(?:mm|dia\.?|i\.d\.|o\.d\.|length|lhd|rhd)(?=\W|\z)/, " ")
    t.gsub(/[^a-z']+/, " ").strip
  end

  # what is printed in brackets, without sizes: it keeps parts apart
  def remarks(desc)
    plain(desc).scan(/\(([^)]*)\)?/).flatten.map { |x| x.gsub(/\b[lr]hd\b/, "").strip }.reject { |x| x.empty? || x =~ /\d ?(?:mm|v|w|kg|cm)\b|\blength\b|\bdia/ }.sort
  end

  def core(pn)
    m = pn.to_s.match(/\A(?:\d{3} )?(\d{3} \d{3})(?: ?[A-Za-z]{1,2})?\z/)
    m && m[1]
  end

  # --- which buses a row is for ---------------------------------------------
  def models_of(tm)
    codes = Set.new
    tm.to_s.gsub(/\bM ?\d+/, " ").scan(/\b(2[1-8]\d)(?:\s*[-–—]\s*(2[1-8]\d))?\b/) do |a, b|
      if b
        all = (RHD + LHD).select { |c| c.between?(a, b) }
        all &= RHD if RHD.include?(a) && RHD.include?(b)
        all &= LHD if b == "273" || (LHD.include?(a) && b == "271")
        codes.merge(all)
      else
        codes << a
      end
    end
    codes
  end

  def row(r, page)
    d = r["d"].to_s
    a = r["a"].to_s
    barn = page["book"] == "b"
    text = barn ? "#{d}\n#{a.lines.grep_v(/\A(?:Fits|Listed)/).join}" : a
    tm = r["tm"].to_s
    hand = "#{d} #{a.lines.first unless barn}"[/\b[LR]HD\b/]
    models = barn ? nil : models_of(tm)
    if models && hand
      models = models.empty? ? nil : models & (hand == "RHD" ? RHD : LHD)
      models = nil if models && models.empty?
    end
    fams = if barn
             t = r["types"].to_s
             t == "all types" || t.empty? ? nil : t.split(";").filter_map { |x| TYPE_FAMILY[x.sub(/\(.*/, "").strip] }.to_set
           end
    models = nil if models&.empty?
    { "id" => r["id"], "r" => r, "page" => page, "book" => page["book"], "pn" => r["pn"].to_s, "pnn" => r["pnn"].to_s.upcase, "core" => core(r["pn"]),
      "base" => base_name(d), "side" => plain(d).scan(SIDE).flatten.sort, "rem" => remarks(d), "hand" => hand, "models" => models, "fams" => fams,
      "opts" => tm.scan(/\bM ?(\d+)\b/).flatten.uniq.sort,
      "bhp" => tm.scan(/\d\d(?=-?,? ?(?:\d\d-?,? ?)*bhp)/).to_set, "liter" => tm.scan(/\d\.\d(?= Liter)/).to_set, "limits" => limits(text) }
  end

  # Nothing printed keeps the two apart: hand, model, option code, engine.
  def compatible?(a, b)
    return false if a["hand"] && b["hand"] && a["hand"] != b["hand"]
    return false if (a["hand"] == "RHD") != (b["hand"] == "RHD") && a["book"] != b["book"]
    return false unless a["opts"] == b["opts"]
    return false if a["models"] && b["models"] && (a["models"] & b["models"]).empty?
    fa, fb = [a, b].map { |x| x["fams"] || x["models"]&.map { |c| c[0, 2] }&.to_set }
    return false if fa && fb && (fa & fb).empty?
    return false if a["liter"].any? && b["liter"].any? && (a["liter"] & b["liter"]).empty?
    true
  end

  def same_name?(a, b)
    !a["base"].empty? && a["base"] == b["base"] && a["side"] == b["side"] && a["rem"] == b["rem"]
  end

  def clear_limits?(a, b)
    return false if a["limits"].nil? || b["limits"].nil?
    a["limits"].none? { |x| b["limits"].any? { |y| overlap?(x, y) } }
  end

  def next?(a, b)
    return false if a["limits"].nil? || b["limits"].nil?
    a["limits"].any? { |x| b["limits"].any? { |y| hands_over?(x, y) || hands_over?(y, x) } } && clear_limits?(a, b)
  end

  # Why b is a version of the same part as a, or nil. Both from one book.
  def within(a, b)
    return nil if a["pnn"] == b["pnn"] || !same_name?(a, b) || !compatible?(a, b)
    return nil if a["limits"].nil? || b["limits"].nil? || (a["limits"].empty? && b["limits"].empty?)
    return "next" if next?(a, b) && !plain_hardware?(a, b)
    return nil unless a["core"] && a["core"] == b["core"]
    # one has a limit and the other prints none: the pair is listed together, but
    # only the limit that is printed is shown
    one_open = a["limits"].empty? || b["limits"].empty?
    return "letter" if one_open ? (a["limits"] + b["limits"]).all? { |l| l[:f].nil? } : clear_limits?(a, b)
    nil
  end

  # "Nut, hex. M 8" and "Nut, hex. M 6" on one drawing: standard parts whose name
  # doesn't say where they go
  def plain_hardware?(a, b)
    a["core"].nil? && b["core"].nil? && (words(a["r"]["d"]) - GENERIC - %w[galvanized din]).empty?
  end

  # b from the 1950-54 book, l from the 1963 book, on matching drawings. The last
  # six digits alone prove nothing across the books (105 213 is a bush in one and
  # a woodruff key in the other), so the name has to agree as well.
  def across(b, l, same_part = {})
    return nil unless b["core"] && b["core"] == l["core"] && compatible?(b, l)
    return nil unless same_part[b["pn"]] == l["pn"] || (b["side"] == l["side"] && names_agree?(b["r"]["d"], l["r"]["d"]))
    b["pnn"] == l["pnn"] ? "same" : "letter"
  end

  WORDS = { "carburettor" => "carburetor", "excentric" => "eccentric", "intake" => "inlet", "lockwasher" => "lock washer", "moulding" => "molding" }.freeze
  FILLER = %w[for the of with and on to in a no].freeze
  def words(text)
    t = base_name(text)
    WORDS.each { |x, y| t = t.gsub(x, y) }
    (t.split - FILLER).map { |w| w.sub(/s\z/, "") }.to_set
  end

  # What the part is: "gasket" for "Gasket between cylinder and cylinder head",
  # "tube" for "Oil return tube - Valve push rod", "head" for "Cylinder head".
  def thing(desc)
    first = plain(desc).split(/ - | (?:for|between|with|without|under|in|at|to|on|from|and) |,|\(/).first.to_s
    t = base_name(first)
    WORDS.each { |x, y| t = t.gsub(x, y) }
    t = t.gsub(SIDE, " ")
    t.split.last&.sub(/s\z/, "")
  end

  # "Gasket - Fuel tank filler cap" and "Gasket (cork) - Fuel tank filler cap";
  # not "Nut - Cylinder head" and "Cylinder head": what the part is (before the
  # dash) has to agree, and one name must not add anything the other contradicts.
  def names_agree?(a, b)
    return false unless thing(a) && thing(a) == thing(b)
    ha, hb = [a, b].map { |x| words(plain(x).split(/ - | for /).first.to_s) }
    wa, wb = [a, b].map { |x| words(x) }
    (ha.subset?(hb) || hb.subset?(ha)) && (wa.subset?(wb) || wb.subset?(wa))
  end

  # "601 131" in the 1950-54 book: the full numbers in the 1963 book that end the
  # same way, letter included, and are the same part by name. `ends` is endings().
  def later_numbers(part_no, desc, ends, same_part = {})
    m = part_no.to_s.match(/\A(\d{3} \d{3})(?: ?([A-Za-z]))?\z/) or return {}
    side = plain(desc).scan(SIDE).flatten.sort
    (ends["#{m[1]}#{m[2].to_s.upcase}"] || {}).select do |pn, uses|
      same_part[part_no] == pn || uses.any? { |u| plain(u["d"]).scan(SIDE).flatten.sort == side && names_agree?(desc, u["d"]) }
    end
  end

  # full 1963 numbers by their last six digits and letter: { "601 131" => { "111 601 131" => [rows] } }
  def endings(rows)
    rows.each_with_object({}) do |r, h|
      m = r["pn"].to_s.match(/\A\d{3} (\d{3} \d{3})(?: ?([A-Z]))?\z/) or next
      ((h["#{m[1]}#{m[2]}"] ||= {})[r["pn"]] ||= []) << r
    end
  end

  # the line under a 1950-54 part whose full number the 1963 book prints
  def add_full_numbers(pages, same_part)
    ends = endings(pages.reject { |p| p.data["era"] == "barndoor" }.flat_map { |p| p.data["rows"] })
    pages.select { |p| p.data["era"] == "barndoor" }.sum do |p|
      n = p.data["rows"].count do |r|
        hit = later_numbers(r["pn"], r["d"], ends, same_part)
        next unless hit.length == 1
        pn, uses = hit.first
        r["a"] = [r["a"], "Listed in the August 1963 book as #{pn} (page #{uses.first['pp'] || "PDF #{uses.first['pdf']}"})"].compact.join("\n")
      end
      p.data["parts_json"] = PartsPreview.json(JSON.parse(p.data["parts_json"]).merge("rows" => p.data["rows"])) if n.positive?
      n
    end
  end

  # rows joined by links, directly or through each other
  def components(rows, links)
    parent = rows.to_h { |r| [r["id"], r["id"]] }
    find = ->(x) { x = parent[x] while parent[x] != x; x }
    links.each { |a, b| parent[find.call(a["id"])] = find.call(b["id"]) }
    rows.group_by { |r| find.call(r["id"]) }.values
  end

  # --- links between the two books by name alone ------------------------------
  # Names that say what a thing is but not which one.
  GENERIC = %w[circlip boot grommet spring washer rubber union nut clamp half strap seat retaining plate reinforcement screw hex head fillister
               countersunk raised shoulder escutcheon hinge pin thrust threaded ball cushion nipple bush bolt sleeve bearing cover lock ring lockring
               stud key split rivet gasket cap clip bracket].to_set.freeze

  def sizes(desc)
    plain(desc).tr(",", ".").scan(/\d+(?:\.\d+)?(?=\s*(?:mm|x|×|v\b|w\b))/).map { |v| v.sub(/\.0+\z/, "") }.sort
  end

  def named_alike?(b, l)
    b["side"] == l["side"] && b["hand"].to_s == l["hand"].to_s && words(b["r"]["d"]) == words(l["r"]["d"]) && compatible?(b, l)
  end

  # The 1950-54 rows of one Bildtafel whose number leads nowhere in the 1963 book,
  # against the rows of the matching drawings. Shown only when the name points at
  # one part in each book, isn't a generic one, and sizes and quantity agree.
  # Returns [[b, l], ...] and [[b, [l, ...], reason], ...].
  def by_name(brows, lrows, linked, bcomp, lcomp, held)
    shown = []
    waiting = []
    done = Set.new
    lrows = lrows.select { |l| l["core"] }
    brows = brows.select { |b| b["core"] }
    brows.each do |b|
      next if linked.include?(b["id"]) || done.include?(b["id"])
      cands = lrows.select { |l| named_alike?(b, l) }
      next if cands.empty?
      mates = brows.select { |o| named_alike?(b, o) }
      done.merge(mates.map { |m| m["id"] })
      why = if (h = mates.map { |m| held[m["pn"]] }.compact.first) then h
            elsif mates.any? { |m| linked.include?(m["id"]) } then "another row with this name is already linked by its number"
            elsif cands.map { |l| lcomp[l["id"]] }.uniq.length > 1 then "the name fits more than one part in the 1963 book"
            elsif mates.map { |m| bcomp[m["id"]] }.uniq.length > 1 then "the name fits more than one part in the 1950-54 book"
            elsif words(b["r"]["d"]).subset?(GENERIC) then "a general name"
            elsif mates.any? { |m| (s = sizes(m["r"]["d"])).any? && cands.none? { |l| (t = sizes(l["r"]["d"])).empty? || t == s } } then "the sizes differ"
            elsif !quantity_agrees?(mates, cands) then "the quantities differ"
            end
      if why
        waiting << [b, cands, why]
      else
        mates.each { |m| cands.each { |l| shown << [m, l] } }
      end
    end
    [shown, waiting]
  end

  def quantity_agrees?(mates, cands)
    later = cands.flat_map { |l| l["r"]["q"].to_s.split(" / ") }
    mates.any? { |m| (q = m["r"]["q"].to_s) !~ /\A\d+\z/ || later.include?(q) || later.any? { |v| v !~ /\A\d+\z/ } }
  end

  # --- histories ---------------------------------------------------------------
  # `sheets`: [{ "slug", "book" ("b"/"l"), "sheet", "label", "rows" }], where
  # sheet is the illustration a row was printed on ("ill1a1" for 1 and A1).
  # Returns { "of" => { row id => history id }, "all" => { id => history },
  # "waiting" => [...], "links" => counts }.
  def build(sheets, links, months, changes = [])
    rows = {}
    sheets.each do |s|
      s["rows"].each do |r|
        rows[r["id"]] ||= row(r, s) # a two-key row is on two pages; one is enough
      end
    end
    by_sheet = sheets.to_h { |x| [x["sheet"], []] }
    rows.each_value { |r| by_sheet[r["page"]["sheet"]] << r }
    waiting = []
    pairs = by_sheet.values.flat_map { |rs| rs.combination(2).filter_map { |a, b| (w = within(a, b)) && [a, b, w] } }
    root = ->(ps) { components(rows.values, ps).each_with_object({}) { |c, h| c.each { |r| h[r["id"]] = c.first["id"] } } }
    comp = root.call(pairs)
    held = (links["hold_back"] || []).to_h { |h| [h["part"], h["why"]] }
    cross = {}
    same = links["same_part"] || {}
    links["drawings"].each do |bt, ills|
      lrows = ills.flat_map { |i| by_sheet[i] || raise("links.yml: no illustration #{i}") }
      brows = by_sheet[bt] or raise("links.yml: no Bildtafel #{bt}")
      brows.each { |b| lrows.each { |l| (w = across(b, l, same)) && cross[[b["id"], l["id"]]] = w } }
      linked = cross.keys.map(&:first).to_set
      shown, wait = by_name(brows, lrows, linked, comp, comp, held)
      shown.each { |b, l| cross[[b["id"], l["id"]]] = "name" }
      waiting.concat(wait.map { |b, ls, why| { "why" => why, "rows" => [b] + ls } })
    end
    pairs += cross.map { |(b, l), w| [rows[b], rows[l], w] }
    story = {} # row id => its entry in changes.yml
    changes.each do |c|
      found = c["rows"].flat_map do |slug, pn, text|
        hit = rows.values.select { |r| r["page"]["sheet"] == slug && r["pn"] == pn && (text.nil? || one_line("#{r['r']['d']} #{r['r']['tm']} #{r['r']['a']}").include?(text.delete_suffix("*"))) }
        raise "changes.yml: #{hit.length} rows for #{[pn, text].compact.join(', ')} on #{slug}, expected 1" unless hit.length == 1 || (text.to_s.end_with?("*") && hit.any?)
        raise "changes.yml: #{pn} on #{slug} is in two entries" if hit.any? { |r| story[r["id"]] }
        hit.each { |r| story[r["id"]] = c }
      end
      unknown = c["versions"].keys - c["rows"].map { |x| x[1] }
      raise "changes.yml: #{unknown.join(', ')} not among the rows of #{c['part']}" if unknown.any?
      found.each_cons(2) { |a, b| pairs << [a, b, "changes.yml"] }
    end
    of = {}
    all = {}
    ids = {}
    components(rows.values, pairs).each do |c|
      next if c.length < 2 && !story[c.first["id"]]
      clash = nil
      c.each do |r|
        # an entry in changes.yml is made by hand and complete: just its own rows
        told = story[r["id"]]
        set = told ? c.select { |m| told.equal?(story[m["id"]]) } : c.select { |m| m.equal?(r) || (!story[m["id"]] && compatible?(r, m) && !other_engine?(r, m)) }
        next if !told && set.map { |m| m["pnn"] }.uniq.length < 2 && set.map { |m| m["book"] }.uniq.length < 2
        if !told && (pair = clash_in(set))
          clash ||= pair
          next
        end
        key = set.map { |m| m["id"] }.sort
        id = ids[key]
        unless id
          id = ids[key] = "h#{ids.length + 1}"
          all[id] = history(set, cross, months)
          tell(all[id], story[r["id"]]) if story[r["id"]]
        end
        of[r["id"]] = id
      end
      waiting << { "why" => "two versions with limits that overlap", "rows" => clash } if clash
    end
    { "of" => of, "all" => all, "waiting" => waiting, "links" => pairs.map(&:last).tally, "rows" => rows, "pairs" => pairs }
  end

  # adds "What changed" to a history, and puts its numbers in the order given there
  def tell(hist, entry)
    order = entry["rows"].map { |x| x[1] }
    hist["versions"].sort_by!.with_index { |v, i| [order.index(v["pn"]) || order.length, i] }
    hist["versions"].each { |v| (c = entry["versions"][v["pn"]]) && v["chg"] = c }
    hist["told"] = true
  end

  # both print an engine output, none in common, and no limits that say one
  # followed the other
  def other_engine?(a, b)
    a["bhp"].any? && b["bhp"].any? && (a["bhp"] & b["bhp"]).empty? &&
      ((a["limits"] || []).empty? || (b["limits"] || []).empty? || !clear_limits?(a, b))
  end

  # two different 1963 numbers for the same buses at the same time: not versions
  def clash_in(set)
    set.select { |m| m["book"] == "l" }.combination(2).find do |a, b|
      a["pnn"] != b["pnn"] && a["limits"] && b["limits"] && a["limits"].any? && b["limits"].any? && compatible?(a, b) && !clear_limits?(a, b) &&
        !(a["bhp"].any? && b["bhp"].any? && (a["bhp"] & b["bhp"]).empty?)
    end
  end

  def history(set, cross, months)
    later = set.select { |m| m["book"] == "l" }
    versions = set.group_by { |m| m["pnn"] }.values.map do |ms|
      ms = ms.sort_by { |m| [m["book"] == "b" ? 0 : 1, m["id"]] }
      lims = ms.map { |m| m["limits"] || [] }
      open_ended = lims.any?(&:empty?)
      # the 1950-54 book prints few limits, so its silence says nothing where the
      # 1963 book prints one for the same number
      lims = lims.zip(ms).reject { |l, m| l.empty? && m["book"] == "b" }.map(&:first) if ms.any? { |m| m["book"] == "l" }
      flat = lims.flatten
      open_ended = lims.any?(&:empty?)
      ch = open_ended ? [] : flat.select { |l| l[:kind] == "chassis" }
      v = { "pn" => ms.last["pn"], "pnn" => ms.last["r"]["pnn"], "d" => PartsHistory.one_line(ms.last["r"]["d"]),
            "barn" => ms.all? { |m| m["book"] == "b" }, "opt" => (o = ms.map { |m| m["opts"] }.reduce(:&)).any? ? o.map { |x| "M #{x}" }.join(", ") : nil,
            "eng" => flat.any? { |l| l[:kind] == "engine" },
            # the 1950-54 book says nothing about later buses: "from 20-041 712" ends with it
            "r" => ch.map { |l| [l[:f], l[:t] || (LAST_BARNDOOR if ms.all? { |m| m["book"] == "b" })] }.uniq,
            "s" => ms.map { |m| source(m, later, cross, set) } }
      v["from"], v["to"] = dates(ch, months)
      v["sort"] = sort_key(ms, flat, open_ended)
      v
    end
    versions.sort_by! { |v| v["sort"] }
    versions.each { |v| v.delete("sort") }
    versions.each { |v| v.delete_if { |_, x| x.nil? || x == false || x == [] } }
    { "versions" => versions }
  end

  def one_line(text)
    text.to_s.gsub(/\s+/, " ").strip
  end

  HOW = { "letter" => "Same name, and the same number apart from its first digits or letter",
          "name" => "same name on the matching drawing; the number is different" }.freeze

  def source(m, later, cross, set)
    r = m["r"]
    barn = m["book"] == "b"
    a = r["a"].to_s.lines.map { |l| one_line(l) }
    a = a.grep_v(/\A(?:Fits|Listed)/) if barn
    a = a.grep(/\b(?:chassis|engine) no|\A\(?(?:up to|from|for)\b|\bonly\b/i).first(4)
    s = { "id" => r["id"], "b" => m["book"], "slug" => m["page"]["slug"], "pg" => r["pp"] || r["pdf"].to_s, "pdf" => r["pdf"], "pn" => m["pn"], "d" => one_line(r["d"]),
          "a" => a.join("; "), "tm" => barn ? fits_short(r["types"]) : one_line(r["tm"]) }
    if barn
      kinds = later.filter_map { |l| cross[[m["id"], l["id"]]] }.uniq
      # linked through another 1950-54 row of the same part ("29", "29 a")
      kinds = set.select { |o| o["book"] == "b" }.flat_map { |o| later.filter_map { |l| cross[[o["id"], l["id"]]] } }.uniq if kinds.empty?
      kind = %w[same letter name].find { |k| kinds.include?(k) }
      s["how"] = HOW[kind] if HOW[kind]
      s["sug"] = true if kind == "name"
    end
    s.delete_if { |_, x| x.nil? || x == "" }
  end

  def fits_short(types)
    t = types.to_s
    return nil if t.empty? || t == "all types"
    names = t.split(";").map { |x| x.sub(/[:(].*/, "").strip }
    names.length >= 5 ? nil : names.join(", ")
  end

  # Earliest first: the 1950-54 book's own numbers, then by where the limit starts.
  # A 1963 number with no limit goes last, as its neighbour's limit has ended.
  def sort_key(ms, flat, open_ended)
    barn = ms.all? { |m| m["book"] == "b" }
    late = ms.all? { |m| m["bhp"].any? && m["bhp"].map(&:to_i).min >= 42 } # the 1500
    at = ->(l, v) { v && (l[:kind] == "chassis" ? v : engine_rank(v, late)) }
    first = flat.map { |l| at.call(l, l[:f]) || (late ? 4 * YEAR : -1) }.min
    last = flat.map { |l| at.call(l, l[:t]) || 9 * YEAR }.max
    first = barn ? -1 : 9 * YEAR if open_ended || first.nil?
    [barn ? 0 : 1, first, last || 9 * YEAR, ms.first["pnn"]]
  end

  # The 1500's own series starts again at 0 000 001, after the 1200's 3 400 000 on;
  # H numbers came last.
  def engine_rank(num, late)
    (num[0] == "H" ? 5 * YEAR : (late ? 4 * YEAR : 0)) + num[1]
  end

  # "about Mar 1955" for each end, from VW's month-end chassis numbers
  def dates(ranges, months)
    return [nil, nil] if ranges.empty?
    f = ranges.any? { |l| l[:f].nil? } ? nil : ranges.map { |l| l[:f] }.min
    t = ranges.any? { |l| l[:t].nil? } ? nil : ranges.map { |l| l[:t] }.max
    [f, t].map { |v| v && month_of(v, months) }
  end

  def month_of(order, months)
    return nil if months.empty? || order < months.first[0]
    hit = months.find { |last, _| last >= order }
    return nil unless hit
    # a nine-digit number has to fall in its own model year
    return nil if order > YEAR && hit[0] / YEAR != order / YEAR
    hit[1]
  end

  def months_from(file)
    YAML.safe_load_file(file, permitted_classes: [Date])["months"].filter_map do |r|
      v = order_of(r["chassis"].to_s.sub(/\A\*\s*/, ""))
      v && [v, "#{r['month'][0, 3]} #{r['year']}"]
    end.sort_by(&:first)
  end

  class Generator < Jekyll::Generator
    safe true
    priority :lowest # after PartsPreview and BarndoorPreview

    def generate(site)
      return unless site.config["parts_preview"]
      repo = File.expand_path("..", site.source)
      file = File.join(repo, "data/parts/history/links.yml")
      pages = site.pages.select { |p| p.data["parts_kind"] == "illustration" && p.data["rows"]&.any? }
      return unless File.exist?(file) && pages.any? { |p| p.data["era"] == "barndoor" }
      links = PartsPreview.load_yaml(file)
      full = PartsHistory.add_full_numbers(pages, links["same_part"])
      own = pages.select { |p| %w[ill32 bt20].include?(p.data["ill"]["slug"]) }
      changes = PartsPreview.load_yaml(File.join(repo, "data/parts/history/changes.yml"))
      res = PartsHistory.build(PartsHistory.sheets(pages - own), links, PartsHistory.months_from(File.join(repo, "data/refinements/type2-month-end.yml")), changes)
      PartsHistory.attach(pages - own, res)
      Refinements.add(site, repo, changes, res["rows"].values.to_h { |r| [[r["page"]["sheet"], r["pn"]], "#{r['page']['slug']}.html#row-#{r['id']}"] })
      brakes = PartsHistory.share_brakes(*%w[ill32 bt20].map { |s| own.find { |p| p.data["ill"]["slug"] == s } })
      # for the homepage: lines whose part has more than one number
      several = lambda do |p, r|
        next res["all"][r["hist"]]["versions"].length > 1 if r["hist"]
        own.include?(p) && r["pos"] && (JSON.parse(p.data["parts_json"]).dig("history", "positions", r["pos"], "versions") || []).length > 1
      end
      lines = pages.flat_map { |p| p.data["rows"].select { |r| several.call(p, r) }.map { |r| r["id"] } }.uniq.length
      drum = pages.find { |p| p.data["ill"]["slug"] == "ill30" }&.data&.fetch("rows")&.find { |r| r["pn"] == "211 501 615 A" && r["hist"] }
      example = "parts/#{drum ? "ill30.html#row-#{drum['id']}" : 'index.html'}"
      site.data["parts_history"] = { "text" => lines.to_s.gsub(/(?<=\d)(?=(\d{3})+\z)/, ","), "example" => example }
      Jekyll.logger.info "Parts history:", "#{res['all'].length} histories on #{res['of'].length} rows; links #{res['links']}; #{res['waiting'].length} waiting; " \
                                          "#{brakes} rows of Bildtafel 20 share the brakes history; #{full} short numbers with their full one"
    end
  end

  # Illustration 32's history, made by hand, reaches back to Bildtafel 20: show it
  # there too, and let each page's versions open the other page's row.
  def share_brakes(later, early)
    js = later && JSON.parse(later.data["parts_json"])
    return 0 unless early && js["history"]
    hist = js["history"]
    find = ->(s) { early.data["rows"].find { |r| r["pdf"] == s["scan"] && r["key"].to_s == s["key"].to_s && r["pnn"].to_s.casecmp?(s["printed"].to_s.gsub(/[^0-9A-Za-z]/, "")) } }
    n = 0
    hist["positions"].each_value do |pos|
      pos["versions"].flat_map { |v| v["sources"] }.each do |s|
        s["href"] = "ill32.html#row-#{s['row']}" if s["book"] == "1963"
        next unless s["book"] == "5054" && (r = find.call(s))
        s["href"] = "bt20.html#row-#{r['id']}"
        s["row"] = r["id"]
        r["pos"] = pos["id"]
        n += 1
      end
    end
    later.data["parts_json"] = PartsPreview.json(js)
    ej = JSON.parse(early.data["parts_json"])
    used = early.data["rows"].filter_map { |r| r["pos"] }.uniq
    ej["rows"] = early.data["rows"]
    ej["history"] = hist.merge("positions" => hist["positions"].slice(*used))
    early.data["parts_json"] = PartsPreview.json(ej)
    n
  end

  def sheets(pages)
    pages.map do |p|
      ill = p.data["ill"]
      { "slug" => ill["slug"], "book" => p.data["era"] == "barndoor" ? "b" : "l", "rows" => p.data["rows"],
        "sheet" => ill["part_of"] ? "ill#{ill['part_of'].downcase.gsub(/[^0-9a-z]/, '')}" : ill["slug"] }
    end
  end

  def attach(pages, res)
    pages.each do |p|
      ids = p.data["rows"].filter_map { |r| (h = res["of"][r["id"]]) && r["hist"] = h }.uniq
      next if ids.empty?
      js = JSON.parse(p.data["parts_json"])
      js["rows"] = p.data["rows"]
      js["hist"] = res["all"].slice(*ids)
      p.data["parts_json"] = PartsPreview.json(js)
    end
  end
end
