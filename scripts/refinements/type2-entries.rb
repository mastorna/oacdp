#!/usr/bin/env ruby
# frozen_string_literal: true

# Builds the Type 2 list of each section from the readings of both Progressive
# Refinements books (data/refinements/progref*-LNNN.yml, L = section letter),
# and checks every number against the book's own structure:
#
#   ruby scripts/refinements/type2-entries.rb [--ocr DIR] [SECTION ...]
#
# SECTION is a letter (b, h, v ...); without one, every section. Give --ocr
# only with sections whose second reading is in DIR.
#
# For each chassis number of each entry it decides the type, with its basis:
#   "20-NNN NNN"            Type 2 by its printed form (1950-1955)
#   "1-0NNN NNN"            Type 1 by its printed form
#   "0 NNN NNN"             Type 3 by its printed form (from 1961)
#   9 digits, 1../2../3..   type by its first digit (from August 1964)
#   any other number        Type 2 if it falls within the Type 2 month-end
#                           numbers (data/refinements/type2-month-end.yml)
#                           for its date, else not Type 2
# and flags, for a person to check: a Type 2 number outside the month-end
# numbers of its month (allowing a month either side, as dates are
# approximate); dates out of order with the chassis numbers on a page;
# and, with --ocr, any number that the second reading (Tesseract text
# files named <book>-<scan>-L/R.txt) doesn't show with the same digits.
#
# Numbers looked at again on the scan are listed in data/refinements/checked.yml.
#
# Writes data/refinements/type2-SECTION.yml (generated; don't edit) and
# prints a summary. Nothing here changes a reading: corrections are made in
# the reading files after looking at the scan.

require "yaml"

Encoding.default_external = Encoding::UTF_8

ROOT = File.expand_path("../..", __dir__)
# section letter => name of the list; add one here when its pages are read
SECTIONS = { "b" => "brakes", "h" => "rear-axle", "v" => "front-axle",
             "m" => "engine", "k" => "fuel", "e" => "electrical",
             "a" => "body", "r" => "frame", "g" => "general" }.freeze
MONTHS = %w[jan feb mar apr may jun jul aug sep oct nov dec].freeze

def month_of(date)
  d = date.downcase
  m = MONTHS.index { |x| d.include?(x) }
  y = d[/(\d{2})\s*\z/, 1] || d[/\b(19\d\d)\b/, 1]
  return [nil, nil] unless y
  y = y.to_i
  y += 1900 if y < 100
  [y, m && m + 1]
end

def digits(s)
  s.gsub(/\([^)]*\)/, " ").gsub(/(?<=\d)[oO]|[oO](?=\d)/, "0").gsub(/[^\d\-]/, "")
end

def kind(raw)
  t = raw.gsub(/\([^)]*\)/, "").gsub(/\[[^\]]*\]/, "").sub(/\A\s*(from|up to|Stand\.|Exp\.)\s*/i, "").strip
  t = t.gsub(/(?<=\d)[oO]|[oO](?=\d)/, "0")
  return [:t2, "printed as 20-NNN NNN", t] if t =~ /\A20-\d{3} \d{3}\z/
  return [:t1, "printed as 1-0NNN NNN", t] if t =~ /\A1-\d{4} \d{3}\z/
  return [:t3, "printed as 0 NNN NNN", t] if t =~ /\A0 \d{3} \d{3}\z/
  return [:"t#{t[0]}", "nine digits, first digit #{t[0]}", t] if t =~ /\A[123]\d{2} \d{3} \d{3}\z/
  [:number, nil, t]
end

def value(t) = t.delete("^0-9").to_i

month_end = YAML.load_file(File.join(ROOT, "data/refinements/type2-month-end.yml"))["months"]
END_BY = {}
month_end.each do |r|
  m = MONTHS.index(r["month"][0, 3].downcase) + 1
  END_BY[[r["year"], m]] = value(r["chassis"]) if r["chassis"] && r["chassis"] !~ /\*/
end

# The month-end numbers must rise month by month within a series.
month_end.each_cons(2) do |a, b|
  x, z = [a, b].map { |r| r["chassis"].to_s.delete("^0-9").to_i }
  next if x.zero? || z.zero? || (x > 100_000_000) != (z > 100_000_000) || x.to_s[0, 3] != z.to_s[0, 3] && x > 100_000_000
  warn "month-end numbers go down: #{a['year']} #{a['month']} #{a['chassis']} then #{b['year']} #{b['month']} #{b['chassis']}" if z <= x
end

def window(y, m)
  return nil unless y && m
  prev = [[y, m - 2], [y, m - 1]].map { |a, b| b < 1 ? [a - 1, b + 12] : [a, b] }
  nxt = m == 12 ? [y + 1, 1] : [y, m + 1]
  lo = END_BY[prev[0]] || END_BY[prev[1]]
  hi = END_BY[nxt] || END_BY[[y, m]]
  return nil unless lo && hi
  [lo, hi]
end

ocr_dir = (i = ARGV.index("--ocr")) && ARGV[i + 1]
ocr_for = lambda do |book, scan|
  next nil unless ocr_dir
  %w[L R S].map { |s| File.join(ocr_dir, "#{book}-#{scan}-#{s}.txt") }.select { |f| File.exist?(f) }
           .map { |f| File.read(f) }.join("\n").gsub(/(?<=\d)[oO]|[oO](?=\d)/, "0")
end
found = lambda do |t, text|
  pat = t.split(/[\s]/).map { |g| Regexp.escape(g) }.join('\s*')
  text.match?(/(?<![\d\-])#{pat}(?!\d)/)
end

checked = YAML.load_file(File.join(ROOT, "data/refinements/checked.yml"))["checked"]
             .to_h { |c| [[c["scan"], c["number"]], c] }

wanted = ARGV.select { |a| SECTIONS.key?(a) }
SECTIONS.each do |letter, section|
next if wanted.any? && !wanted.include?(letter)
out = []
stats = Hash.new(0)
Dir[File.join(ROOT, "data/refinements/progref*-#{letter}[0-9]*.yml")].sort.each do |f|
  r = YAML.load_file(f)
  text = ocr_for.call(r["book"], r["scan"])
  r["entries"].each_with_index do |e, i|
    dates = e["date"].split(";").map(&:strip)
    nums = e["chassis"]
    picked = e["type2"] ? [{ "chassis" => nums[0], "date" => dates[0], "type" => "Type 2", "basis" => e["type2"] }.compact] : []
    flags = []
    nums = [] if e["type2"]
    nums.each_with_index do |raw, j|
      # When a cell prints fewer dates than numbers, the book doesn't say
      # which date goes with which number, so any of them may.
      cand = dates.size == nums.size ? [dates[j]] : dates
      date = cand.join(" or ")
      k, basis, t = kind(raw)
      fits = lambda do |n|
        ws = cand.map { |d| window(*month_of(d)) }.compact
        next nil if ws.empty?
        ws.any? { |w| n.between?(*w) }
      end
      if k == :number
        f = fits.call(value(t))
        if f
          k = :t2
          basis = "within the Type 2 month-end numbers for #{date}"
        elsif f == false
          basis = "outside the Type 2 month-end numbers for #{date}"
        else
          basis = "no Type 2 month-end numbers for #{date} (N 2/1, 1949-53, is not in the archive)"
        end
      elsif k == :t2 && t.start_with?("20-")
        # "20-" numbers count on in the same series as the N pages
        flags << "#{raw}: outside the Type 2 month-end numbers for #{date}" if fits.call(value(t.sub(/\A20-/, ""))) == false
      elsif k == :t2 && t.start_with?("21")
        # the N pages list the 21x (bus) series only; 22x-26x are other Type 2 models
        flags << "#{raw}: outside the Type 2 month-end numbers for #{date}" if fits.call(value(t)) == false
      end
      ocr = text && found.call(t, text)
      if text && !ocr && !e["ditto"]
        c = checked[["#{r['book']}/#{r['scan']}", raw]]
        if c
          ocr = "no; looked at again: #{c['outcome']} (#{c['why']})"
        else
          flags << "#{raw}: the second reading (Tesseract) doesn't show these digits"
        end
      end
      stats[k] += 1 unless e["ditto"]
      picked << { "chassis" => raw, "normalised" => t, "date" => date, "type" => k.to_s.sub("t", "Type ").sub("number", "not Type 2"), "basis" => basis, "ocr_agrees" => ocr }
    end
    if text && !e["ditto"]
      (e["units"] || []).each do |u|
        n = u.gsub(/\([^)]*\)/, "").sub(/\A\s*[A-Za-z.]+\s+(?=\d)/, "").strip
        next unless n =~ /\d/
        next if found.call(n.gsub(/(?<=\d)[oO]|[oO](?=\d)/, "0"), text)
        c = checked[["#{r['book']}/#{r['scan']}", u]]
        flags << "unit #{u}: the second reading (Tesseract) doesn't show these digits" unless c
      end
    end
    t2 = picked.select { |p| p["type"] == "Type 2" }
    next if t2.empty?
    out << { "id" => "#{r['book']}-#{r['scan']}-#{i + 1}", "book" => r["book"], "scan" => r["scan"], "page" => e["page"],
             "ditto" => e["ditto"] || false, "heading" => e["heading"], "text" => e["text"], "units" => e["units"],
             "type2" => t2, "all_numbers" => picked.size, "note" => e["note"], "same_as" => e["same_as"], "flags" => flags.empty? ? nil : flags }.compact
  end
end

File.write(File.join(ROOT, "data/refinements/type2-#{section}.yml"),
           "# Generated by scripts/refinements/type2-entries.rb from data/refinements/progref*-#{letter}*.yml and type2-month-end.yml.\n" \
           "# Type 2 entries of the #{section.tr('-', ' ')} sections of both Progressive Refinements books, with how each was judged Type 2.\n" \
           "# Read by Claude (AI); not yet checked by a person. Don't edit: fix the readings and rerun.\n" +
           { "entries" => out }.to_yaml(line_width: -1))
flagged = out.count { |e| e["flags"] }
puts "#{section}: #{out.size} Type 2 entries (#{out.count { |e| !e['ditto'] }} with their own date), #{flagged} with something to check"
puts "chassis numbers by type: #{stats.sort.map { |k, v| "#{k}=#{v}" }.join(', ')}"
out.select { |e| e["flags"] }.each { |e| puts "  #{e['id']} (#{e['page']}, #{e['heading']}): #{e['flags'].join('; ')}" }
end
