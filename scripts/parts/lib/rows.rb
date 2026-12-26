# Machine-only list rows: the two readings of a page matched to each other,
# one value chosen per field, and the confidence rule. Used by catalog.rb.
# Ruby standard library only.

require_relative "parts"
require_relative "readings"
require_relative "book"

module Rows
  NORM_SHAPES = [/\A\d{9}[A-Z]{0,2}\z/, /\AN\d{6}\z/].freeze
  COL = 95 # half-width of the quantity column, px (as in Readings.qty_from)

  module_function

  def norm_shape_ok?(norm)
    NORM_SHAPES.any? { |re| re.match?(norm.to_s) }
  end

  # The book's usual spacing for a recognised shape, else nil.
  def canonical(norm)
    if (m = norm.to_s.match(/\A(\d{3})(\d{3})(\d{3})([A-Z]{1,2})?\z/))
      [m[1], m[2], m[3], m[4]].compact.join(" ")
    elsif (m = norm.to_s.match(/\AN(\d{2})(\d{3})(\d)\z/))
      "N #{m[1]} #{m[2]} #{m[3]}"
    end
  end

  # Lines that belong to the list body: below the column header, without
  # all-capital sub-headings ("PISTONS") that would otherwise be read as
  # continuation text of the row above.
  def body_lines(lines, h)
    hdr = lines.select { |l| l[:y0] < h * 0.25 && l[:text].match?(/Part\s*No|Descrip|Quan/i) }
    top = hdr.any? ? hdr.map { |l| l[:y1] }.max : h * 0.06
    lines.reject do |l|
      t = l[:text]
      l[:y1] <= top + 5 ||
        (t !~ /\d/ && t !~ /[a-z]/ && t.scan(/[A-Z]/).length >= 4)
    end
  end

  def words_text(ws)
    ws.map(&:first).join(" ").strip
  end

  # Description: the text after the key and part number, up to the dot leaders.
  def description(text, part_no)
    toks = text.split(/\s+/)
    target = part_no.to_s.gsub(/[^0-9A-Za-z]/, "")
    idx = 0
    unless target.empty?
      acc = +""
      toks.each_with_index do |t, i|
        acc << t.gsub(/[^0-9A-Za-z]/, "")
        if acc.end_with?(target)
          idx = i + 1
          break
        end
      end
    end
    d = toks[idx..].to_a.join(" ")
    d = d.sub(/\s*(?:[.·•,'‘’:;~_…]\s*){3,}.*\z/m, "")
    d = d.sub(/(?:\s+(?:\d{1,2}|[xX×]))+\W*\z/, "")
    d.strip.empty? ? nil : d.strip
  end

  # The key as printed, from the text before the part number: 35, "A 66",
  # "B 23", "A 18/36". Returns [key, prefix]; key is an Integer for a plain
  # key (as in ill32.yml), a String when it carries a drawing letter or "/".
  def key_as_printed(text, parsed_key)
    t = text.gsub(/(?<!\d)(\d{1,2})[-–—](\d{3})/, '\\1 \\2')
    toks = t.split(/\s+/)
    start = toks.index { |x| x =~ Readings::PART_START } || 0
    pre = toks[0...start].join(" ").gsub(%r{[^A-Za-z0-9/ ]}, " ").squeeze(" ").strip
    m = pre.match(%r{(?:(?<![A-Za-z])([A-D])\s*)?(\d{1,3}(?:\s*/\s*\d{1,3})?)\z})
    return [parsed_key&.to_i, nil] unless m
    num = m[2].gsub(/\s+/, "")
    return ["#{m[1]} #{num}", m[1]] if m[1]
    return [nil, nil] if num.include?("/")   # "8/64" in the key column is a date, not a key
    [num.to_i, nil]
  end

  # Lines that need a person: colour codes with date ranges ("8/63 – 7/64 395
  # ice blue – 81") or bare colour lines ("395 ice blue"). Kept verbatim.
  COLOUR_DATE_RE = %r{\b\d{1,2}/\d{2}\s*[-–—~]|^\W{0,2}\d{3}\s+[a-z]{3,}}

  # a colour/date line that must stay with the row above, not start a row
  COLOUR_START_RE = %r{\A\W{0,2}(?:\d{1,2}/\d{2}\s*[-–—~]|\d{3}\s+[a-z]{3,})}

  # A drawing letter on a key ("A 66") is kept only when the page's
  # illustration label has that drawing ("1+A1" has A); otherwise it is
  # speckle read as a letter and only the number is kept.
  def check_prefix!(r, ill)
    return r unless r && r["key_prefix"] && ill
    return r if ill.include?("+#{r['key_prefix']}")
    num = r["key"].to_s.sub(/\A[A-D]\s*/, "")
    r["key"] = num.include?("/") ? num : num.to_i
    r["key_prefix"] = nil
    r
  end

  INLINE_RE = /\s*\b((?:up\s+to|from)\s+(?:Chassis|Engine|Gearbox|Transmission)\b.*)\z/i

  def fields(it, colx)
    p = Readings.parse_item(it[:text])
    first, *cont = it[:lines]
    left = first[:words].select { |_t, _c, xc| xc < colx - COL }
    right = first[:words].select { |_t, _c, xc| xc > colx + COL }
    desc = description(words_text(left), p["part_no"])
    inline = nil
    if desc && (m = desc.match(INLINE_RE))
      inline = m[1].strip
      desc = desc.sub(INLINE_RE, "").strip
      desc = nil if desc.empty?
    end
    appl_lines = cont.map { |l| words_text(l[:words].select { |_t, _c, xc| xc < colx - COL }) }.reject(&:empty?)
    tm_lines = [words_text(right), *cont.map { |l| words_text(l[:words].select { |_t, _c, xc| xc > colx + COL }) }].reject(&:empty?)
    appl = inline || (appl_lines.empty? ? nil : appl_lines.join("\n"))
    key, prefix = key_as_printed(it[:text], p["key"])
    {
      "key" => key, "key_prefix" => prefix, "marker" => p["marker"], "part_no" => p["part_no"],
      "description" => desc, "quantity" => Readings.qty_from(it, colx),
      "applicability" => appl, "applicability_inline" => !inline.nil?,
      "type_and_model" => tm_lines.empty? ? nil : tm_lines.join("\n"),
      "text" => it[:text], "continuation" => it[:cont].empty? ? nil : it[:cont],
      "min_conf" => it[:min_conf]&.round
    }
  end

  def qty_s(q)
    q.nil? ? nil : Array(q).join("/")
  end

  # The confidence rule. Returns [label, reasons].
  # A third reading (tesseract on an enlarged copy of the page) breaks ties:
  # where the two main readings differ on a field and the third reads it the
  # same as one of them, two of the three independent readings agree, and that
  # value is used. Returns [label, reasons, votes] with votes = {field => value}.
  def confidence3(pdf, tess, third)
    label, reasons = confidence(pdf, tess)
    return [label, reasons, {}] if third.nil? || label == "readings agree"
    if pdf.nil? || tess.nil?
      # one main reading and the third: they agree if they read the same
      # well-shaped part number, quantity and key
      one = pdf || tess
      l2, r2 = confidence(one, third)
      return [label, reasons, {}] unless l2 == "readings agree"
      return ["readings agree", ["two_of_three_readings"], {}]
    end
    # a number of another maker (Bosch "LM 51 LKM 51") that all three
    # readings read exactly alike: its unusual shape is no sign of a misreading
    a3 = [pdf, tess, third].map { |r| r["part_no"].to_s.gsub(/\s+/, " ").strip }
    if reasons == ["bad_shape"] && a3.uniq.length == 1 && a3.first.gsub(/\W/, "").length >= 5
      return ["readings agree", ["all_three_readings_alike"], {}]
    end
    votes = {}
    left = reasons.dup
    a, b, c = [pdf, tess, third].map { |r| Parts.norm_part(r["part_no"]) }
    if left.include?("part_no_differs") || left.include?("bad_shape")
      win = [a, b].find { |x| x == c && norm_shape_ok?(x) }
      if win
        votes["part_no"] = win == a ? pdf["part_no"] : tess["part_no"]
        left -= %w[part_no_differs bad_shape]
      end
    end
    if left.include?("qty_differs") && qty_s(third["quantity"]) && [qty_s(pdf["quantity"]), qty_s(tess["quantity"])].include?(qty_s(third["quantity"]))
      votes["quantity"] = third["quantity"]
      left -= ["qty_differs"]
    end
    if left.include?("key_differs") && third["key"] && [pdf["key"], tess["key"]].include?(third["key"])
      votes["key"] = third["key"]
      left -= ["key_differs"]
    end
    if left.include?("marker_differs") && [pdf["marker"].nil?, tess["marker"].nil?].include?(third["marker"].nil?)
      votes["marker"] = third["marker"]
      left -= ["marker_differs"]
    end
    if left.include?("applicability_differs")
      dc = Readings.digits(third["applicability"])
      if dc && [Readings.digits(pdf["applicability"]), Readings.digits(tess["applicability"])].include?(dc)
        votes["applicability"] = third["applicability"]
        left -= ["applicability_differs"]
      end
    end
    return [label, reasons, {}] if left.length == reasons.length
    [left.empty? ? "readings agree" : "needs checking", left + ["third_reading_decided"], votes]
  end

  def confidence(pdf, tess)
    reasons = []
    if pdf.nil? || tess.nil?
      reasons << (pdf ? "only_text_layer" : "only_tesseract")
      one = pdf || tess
      reasons << "bad_shape" unless norm_shape_ok?(Parts.norm_part(one["part_no"]))
      return ["needs checking", reasons]
    end
    a, b = Parts.norm_part(pdf["part_no"]), Parts.norm_part(tess["part_no"])
    reasons << "part_no_differs" if a != b
    reasons << "bad_shape" unless norm_shape_ok?(a) && (a == b || norm_shape_ok?(b))
    reasons << "marker_differs" if pdf["marker"].nil? != tess["marker"].nil?
    reasons << "key_differs" if pdf["key"] && tess["key"] && pdf["key"] != tess["key"]
    qa, qb = qty_s(pdf["quantity"]), qty_s(tess["quantity"])
    reasons << "qty_differs" if qa && qb && qa != qb
    da, db = Readings.digits(pdf["applicability"]), Readings.digits(tess["applicability"])
    reasons << "applicability_differs" if da && db && da != db
    [reasons.empty? ? "readings agree" : "needs checking", reasons]
  end

  # Match the two readings' items in page order; unmatched items of either
  # reading become rows of their own.
  def merge(pdf_items, tess_items)
    idx = Parts.align(pdf_items.map { |i| Parts.squash(i[:text]) }, tess_items.map { |i| Parts.squash(i[:text]) })
    used = {}
    pairs = pdf_items.each_with_index.map do |it, i|
      j = idx[i]
      used[j] = true if j
      [it, j && tess_items[j]]
    end
    tess_items.each_with_index { |it, j| pairs << [nil, it] unless used[j] }
    pairs.sort_by { |a, b| (a || b)[:box][1] }
  end

  def for_page(page, tess_lines, pdf_lines, w, h, slug, third_lines = nil)
    readers = { "pdf_text" => pdf_lines, "tesseract" => tess_lines }
    readers["third"] = third_lines if third_lines
    colx = readers.transform_values { |ls| Readings.qty_column_x(ls) }
    items = readers.to_h do |name, ls|
      cx = colx[name]
      # continuation lines that look like items: "Type and model" text only
      # (all words right of the description), or applicability text near the start
      not_item = lambda do |l|
        l[:words].all? { |_t, _c, xc| xc > cx - COL } ||
          l[:text].match?(COLOUR_START_RE) ||
          l[:text].match?(/\A\W*(?:\S\W+)?(?:up\s?to|from|Chassis\s+No|Engine\s+No)\b/i) ||
          # the end of a chassis or engine number wrapped onto its own line ("117 902")
          l[:text].strip.match?(/\A[-–—~.,:;\s]*\d{1,3}(?:\s+\d{3})+[\s.,;:)]*\z/)
      end
      [name, Readings.items_for(body_lines(ls, h), h, not_item: not_item)]
    end
    # row ids use the printed page, or "pNNN" (PDF page) when it is unknown or not unique
    printed = page["_id_page"] || page["printed_page"] || "p#{page['pdf_page']}"
    # the third reading's items, matched to the tesseract reading's items by their text
    third_of = {}
    if items["third"]
      %w[tesseract pdf_text].each do |name|
        tl = items[name]
        idx3 = Parts.align(tl.map { |i| Parts.squash(i[:text]) }, items["third"].map { |i| Parts.squash(i[:text]) })
        tl.each_with_index { |it, i| third_of[it.object_id] = items["third"][idx3[i]] if idx3[i] }
      end
    end
    merge(items["pdf_text"], items["tesseract"]).each_with_index.map do |(pi, ti), n|
      rd = { "pdf_text" => pi && fields(pi, colx["pdf_text"]), "tesseract" => ti && fields(ti, colx["tesseract"]) }
      t3 = (ti && third_of[ti.object_id]) || (pi && third_of[pi.object_id])
      th = t3 && fields(t3, colx["third"])
      rd["third"] = th if th
      rd.each_value { |x| check_prefix!(x, page["illustration"]) }
      label, reasons, votes = confidence3(rd["pdf_text"], rd["tesseract"], th)
      # layouts the machine does not parse yet: kept verbatim, always checked by a person
      extra = []
      extra << "sp_set_layout" if page["layout"] == "sp_set"
      extra << "colour_date_lines" if rd.values.compact.any? { |x| x["applicability"].to_s.match?(COLOUR_DATE_RE) }
      reasons += extra
      label = "needs checking" if extra.any?
      ok = ->(r) { r && norm_shape_ok?(Parts.norm_part(r["part_no"])) }
      primary, other = if ok.call(rd["pdf_text"]) || !ok.call(rd["tesseract"])
                         [rd["pdf_text"] || rd["tesseract"], rd["pdf_text"] && rd["tesseract"]]
                       else
                         [rd["tesseract"], rd["pdf_text"]]
                       end
      pick = ->(f) { primary[f].nil? && other ? other[f] : primary[f] }
      norm = Parts.norm_part(primary["part_no"])
      src = ti || pi
      bx = src[:box]
      row = {
        "id" => format("%s-%s-%02d", slug, printed, n + 1),
        "edition" => Book::EDITION, "printed_page" => page["printed_page"], "pdf_page" => page["pdf_page"],
        "row_order" => n + 1, "key" => pick.call("key"), "key_prefix" => pick.call("key_prefix"), "marker" => primary["marker"],
        "part_no" => canonical(norm) || primary["part_no"], "part_no_norm" => norm,
        "description" => pick.call("description"), "quantity" => pick.call("quantity"),
        "applicability" => pick.call("applicability"), "applicability_inline" => primary["applicability_inline"],
        "chassis_from" => nil, "chassis_to" => nil, "chassis_ranges" => nil, "option_codes" => [],
        "type_and_model" => pick.call("type_and_model"),
        "position" => nil, "position_status" => "suggested",
        "bbox_px" => [[bx[0] - 30, 0].max, [bx[1] - 25, 0].max, [w - 120, bx[2] + 40].max.clamp(0, w), [bx[3] + 25, h].min].map(&:round),
        "bbox_source" => ti ? "tesseract" : "pdf_text",
        "readings" => rd, "disagreements" => disagreement_fields(reasons),
        "confidence" => label, "confidence_reasons" => reasons,
        "status" => "unverified", "reviewed_by" => nil, "reviewed_at" => nil, "corrections" => []
      }
      votes.each do |f, v|
        if f == "part_no"
          row["part_no_norm"] = Parts.norm_part(v)
          row["part_no"] = canonical(row["part_no_norm"]) || v
        else
          row[f] = v
        end
      end
      row["quantity"] = row["quantity"].map(&:to_s) if row["quantity"].is_a?(Array)
      Parts.derive!(row)
      row
    end
  end

  # Field names the review tool highlights, from the confidence reasons.
  REASON_FIELD = { "part_no_differs" => "part_no", "bad_shape" => "part_no", "marker_differs" => "marker",
                   "key_differs" => "key", "qty_differs" => "quantity", "applicability_differs" => "applicability" }.freeze

  def disagreement_fields(reasons)
    reasons.filter_map { |r| REASON_FIELD[r] }.uniq
  end

  # Suggested positions: each keyed row starts one; rows below without a key join it.
  def positions!(rows, slug)
    out = {}
    current = nil
    rows.each do |r|
      if r["key"]
        current = "#{slug}-k#{r['key'].to_s.gsub(/[^0-9A-Za-z]/, '')}".downcase
        out[current] ||= { "id" => current, "label" => "Key #{r['key']}", "key" => r["key"], "status" => "suggested" }
      end
      r["position"] = current
    end
    out.values
  end
end

# Choosing a row's description from its readings, word by word.
#
# The book's descriptions repeat a small vocabulary ("Bolt, hex. head",
# "Brake line from master cylinder to T-piece"). A word that the readings of
# the whole book use again and again is a word of the book; a word read once
# ("cylinde'r") is usually a misreading. For each row, each reading's words
# are tidied (stray marks inside a word, accents tesseract adds, "=" read for
# "-") where the tidied word is a word of the book, a word still unknown is
# replaced by the other readings' word at the same place when that one is
# known, and the reading with the most known words is used. Nothing is
# invented: every word comes from one of the readings.
module Desc
  module_function

  ACCENTS = { "é" => "e", "è" => "e", "ê" => "e", "ë" => "e", "á" => "a", "à" => "a", "â" => "a", "ä" => "a",
              "í" => "i", "ì" => "i", "î" => "i", "ï" => "i", "ó" => "o", "ò" => "o", "ô" => "o", "ö" => "o",
              "ú" => "u", "ù" => "u", "û" => "u", "ü" => "u", "—" => "-", "–" => "-", "=" => "-" }.freeze

  def key(w)
    w.downcase.gsub(/\A[^a-z0-9]+|[^a-z0-9]+\z/, "")
  end

  # words of the book: read by both kinds of reader (the text layer and
  # tesseract), so a reader's own habit ("eee" for leader dots) is not one
  def vocab(pdf_descriptions, tess_descriptions)
    count = lambda do |ds|
      c = Hash.new(0)
      ds.compact.each { |d| d.split.each { |w| k = key(w); c[k] += 1 unless k.empty? } }
      c
    end
    a, b = count.call(pdf_descriptions), count.call(tess_descriptions)
    v = Hash.new(0)
    a.each { |k, n| m = [n, b[k]].min; v[k] = m if m.positive? }
    v
  end

  def known?(w, v, min)
    k = key(w)
    return true if k.empty? || k.match?(/\A[\d.,x\/-]+\z/)
    # a lone capital is a suffix or size letter ("211 609 701 E", "6 V");
    # a lone small letter is a word of the book only if it is common ("x")
    return true if k.length == 1 && w.match?(/\A[^a-z]*[A-Z][^a-z]*\z/)
    v[k] >= (k.length == 1 ? min * 25 : min)
  end

  def one_edit?(a, b)
    return false if (a.length - b.length).abs > 1 || a == b
    if a.length == b.length
      a.chars.zip(b.chars).count { |x, y| x != y } == 1
    else
      s, l = [a, b].sort_by(&:length)
      (0..s.length).any? { |i| l[0...i] + l[i + 1..] == s }
    end
  end

  # a misread word one letter away from a common word of the book ("plece")
  def near_word(k, v)
    return nil if k.length < 4 || !k.match?(/\A[a-z-]+\z/) || v[k] > 2
    @common ||= {}
    common = (@common[v.object_id] ||= v.select { |w, c| c >= 20 && w.length >= 3 && w.match?(/\A[a-z-]+\z/) }.keys)
    c = common.select { |w| one_edit?(k, w) }
    c.length == 1 ? c.first : nil
  end

  def recase(word, core_old, core_new)
    core_new = core_new.capitalize if core_old[0] =~ /[A-Z]/
    core_new = core_new.upcase if core_old.length > 1 && core_old == core_old.upcase
    word.sub(core_old, core_new)
  end

  # the word tidied, if the tidied form is a word of the book
  def tidy(w, v, min, others = [])
    w = w.sub(/\A['`’:;,]+(?=[A-Za-z])/, "")
    return w if known?(w, v, min)
    cands = [w.gsub(/[ÉéèêëáàâäíìîïóòôöúùûüÜÖÄ—–=]/) { |c| ACCENTS[c.downcase] || c },
             w.gsub(/(?<=[a-z])['`’,:;](?=[a-z])/i, ""),
             w.gsub(/[ÉéèêëáàâäíìîïóòôöúùûüÜÖÄ—–=]/) { |c| ACCENTS[c.downcase] || c }.gsub(/(?<=[a-z])['`’,:;](?=[a-z])/i, "")]
    found = cands.find { |c| c != w && known?(c, v, min) }
    return found if found
    core = w[/[A-Za-z][A-Za-z-]*[A-Za-z]/]
    # only where the readings disagree on the word: a rare word that every
    # reading has ("plane") is the book's own
    return w if others.include?(key(w))
    nw = core && near_word(core.downcase, v)
    nw ? recase(w, core, nw) : w
  end

  def score(words, v, min)
    return -99 if words.empty?
    # stray marks between words (":", "..") count against a reading
    marks = words[0...-1].count { |w| key(w).empty? && !w.match?(/\A[-–—+&\/]\z/) }
    known = words.count { |w| known?(w, v, min) && !key(w).empty? }
    unknown = words.count { |w| !known?(w, v, min) }
    known - unknown - 0.3 * marks
  end

  # leader dots read as letters or numbers ("ccc cece", "6.0.00") and stray
  # marks at either end of a description
  def trim(words, v, min)
    junk = ->(w) { k = key(w); k.empty? || w.match?(/\A[\d.]*\.[\d.]*\.[\d.]*\z/) || (w.match?(/\A[«»•·.,:;ceonrt]*(?:ee|cc|oo|«)[«»•·.,:;ceonrt]*\z/) && !known?(w, v, min)) }
    words = words.drop_while { |w| key(w).empty? && !w.match?(/\A\d/) }
    words = words[0...-1] while words.length > 1 && junk.call(words.last) && !words.last.match?(/\A[)\]]\z/)
    words
  end

  # best description from the readings' descriptions (first = the usual choice)
  def best(cands, v, min: 4)
    all = cands.compact
    cands = all.uniq
    return nil if cands.empty?
    keysets = cands.map { |d| d.split.map { |w| key(w) } }
    fixed = cands.each_with_index.map do |d, i|
      others = keysets.each_with_index.reject { |_k, j| j == i }.flat_map(&:first)
      # readings that all read the same words: those words are the book's own
      others = keysets[i] if cands.length == 1 && all.length > 1
      d.split.map { |w| tidy(w, v, min, others) }
    end
    # an unknown word: the other readings' known word at the same place
    fixed = fixed.each_with_index.map do |ws, i|
      others = fixed.each_with_index.reject { |_o, j| j == i }.map(&:first)
      maps = others.map { |o| [o, Parts.align(ws.map { |x| key(x) }, o.map { |x| key(x) }, min: 0.5)] }
      ws.each_with_index.map do |w, k|
        next w if known?(w, v, min)
        # only a word spelled much the same: a misreading, not a different word
        maps.filter_map { |o, m| m[k] && o[m[k]] }.find do |a|
          known?(a, v, min) && !key(a).empty? && (key(a).length - key(w).length).abs <= 2 && Parts.ratio(key(a), key(w)) >= 0.6
        end || w
      end
    end
    fixed = fixed.map { |ws| trim(ws, v, min) }
    # the usual choice (first), repaired, unless it still has an unknown word
    # and another reading of about the same length has none of them
    first = fixed.first
    unknown = ->(ws) { ws.count { |w| !known?(w, v, min) } }
    return first.join(" ") if unknown.call(first).zero?
    alts = fixed.drop(1).select { |ws| ws.length <= first.length * 1.5 + 2 && unknown.call(ws) < unknown.call(first) && score(ws, v, min) >= score(first, v, min) }
    (alts.max_by { |ws| score(ws, v, min) } || first).join(" ")
  end
end
