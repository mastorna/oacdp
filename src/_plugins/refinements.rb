# frozen_string_literal: true

require "yaml"

# "What VW changed" (changes.html): the Type 2 entries of both Progressive
# Refinements books, from data/refinements/type2-SECTION.yml (made by
# scripts/refinements/type2-entries.rb). PartsHistory calls it at the end of the
# build, so that an entry can open the part it was matched to in
# data/parts/history/changes.yml. A change there that no entry backs up (page,
# chassis number and date) stops the build.
module Refinements
  SECTIONS = [["engine", "Engine, clutch and heating"], ["fuel", "Fuel system"], ["brakes", "Brakes and wheels"], ["front-axle", "Front axle and steering"], ["rear-axle", "Rear axle and transmission"],
              ["electrical", "Electrical system"], ["body", "Body and interior"], ["frame", "Frame, pedals and cables"],
              ["general", "Model years, numbers and tools"]].freeze
  MONTHS = %w[January February March April May June July August September October November December].freeze
  module_function

  def date_of(text)
    m = text.to_s.match(/\A(?:([\do]{1,2})\s+)?([A-Za-z]+)\.?\s*(?:19)?(\d\d)\z/) or raise "refinements: date #{text.inspect}"
    month = MONTHS.index { |x| x.downcase.start_with?(m[2].downcase[0, 3]) } or raise "refinements: month in #{text.inspect}"
    [1900 + m[3].to_i, month, m[1].to_s.tr("o", "0").to_i]
  end

  def say(date)
    y, m, d = date
    [d.zero? ? nil : d, MONTHS[m], y].compact.join(" ")
  end

  def digits(chassis) = chassis.to_s.sub(/\A20-/, "").gsub(/\([^)]*\)|\[[^\]]*\]/, "").delete("^0-9")

  def numbers(entry)
    entry["type2"].map do |n|
      raw = n["normalised"] || n["chassis"].to_s.sub(/\A(?:from|up to) /, "")
      extra = n["chassis"].to_s.scan(/\(([^)]*)\)/).flatten.join(", ")
      short = raw.include?("[")
      num = raw.sub(/ ?\[.*\]/, "").gsub(/ ?\([^)]*\)/, "").strip
      { "date" => n["date"].to_s.split(" or ").map { |d| date_of(d) }.min, "num" => num.empty? ? nil : num, "short" => short || nil, "extra" => only(extra.empty? ? nil : extra),
        "to" => n["chassis"].to_s.start_with?("up to") || nil, "order" => short || num.empty? ? nil : PartsHistory.order_of(num) }
    end
  end

  # what the book prints in brackets after a chassis number, in words
  def only(extra)
    case extra
    when nil, "2/all", "all VW-Transp." then nil
    when "VW-Microbus" then "Micro Bus"
    when /1t/i then "1-ton buses"
    when "2/1500" then "1500 engine"
    when "2/1200" then "1200 engine"
    when %r{\A2/} then "¾-ton buses"
    when "211500" then "1500 engine"
    when "211200" then "1200 engine"
    when /\AM[ -]?(\d+)\z/ then "option M #{Regexp.last_match(1)}"
    when /\A\d[\d, \-]*\z/ then "models #{extra}"
    else extra
    end
  end

  # words that say a change was not on every bus
  PARTLY = /ambulance|fire truck|\btypes? 2[1-7]|micro[- ]?bus|kombi|de luxe|seater|\bM[ -]\d{1,3}\b|sliding (?:roof|door)|hinged window|divided seat|all designs|domestic|germany only|\(export\)|load compartment|loading compartment|load platform|wing[ -]?door|rear (?:door|flap|loading|window|view window|panel door)|ventilator|roof lining|headlining|delivery van|\b[LR]HD\b|number of|intermittent|alternat|service part|spare part|M-equipment|\d,000|vehicles|exchange|passenger cars only|pick ?up|\bUSA\b|countries|% of production|\d 000 engines|optional|for export|\bM 173\b/i.freeze

  def entries(dir)
    SECTIONS.flat_map do |id, title|
      YAML.safe_load_file(File.join(dir, "type2-#{id}.yml"))["entries"].map do |e|
        nums = numbers(e)
        range = nums.any? { |n| n["to"] }
        partly = [e["heading"], *e["text"]].join(" ").match?(PARTLY)
        every = both(nums, partly) || nums.reject { |n| n["extra"] || partly }.filter_map { |n| n["order"] }.min
        first = nums.filter_map { |n| n["order"] }.min
        { "id" => e["id"], "sec" => id, "section" => title, "heading" => e["heading"], "text" => e["text"].reject { |t| t == e["heading"] }, "note" => e["note"], "same" => e["same_as"],
          "page" => e["page"], "link" => "#{e['book']}-p/#{e['scan']}.html", "nums" => nums, "from" => first, "every" => every, "to" => range ? nums.map { |n| n["order"] }.compact.max : nil,
          "sort" => nums.map { |n| n["date"] }.min, "year" => nums.map { |n| n["date"] }.min[0], "when" => said(nums, range) }.compact
      end
    end
  end

  # Two engines or two payloads, each with its own number: between them every
  # bus, so from the later number on, every bus has it.
  def both(nums, partly)
    pairs = [["1200 engine", "1500 engine"], ["1-ton buses", "¾-ton buses"]]
    return if partly || !pairs.include?(nums.map { |n| n["extra"].to_s }.sort)
    nums.map { |n| n["order"] }.compact.max
  end

  # a number that doesn't break at the end of a line
  def firm(num) = num.tr(" ", "\u00a0").sub("-", "\u2011")

  # "1 March 1955, from chassis 20-117 902"
  def said(nums, range)
    return ["#{say(nums[0]['date'])}, chassis #{firm(nums[0]['num'])} to #{firm(nums[1]['num'])}"] if range && nums.length == 2
    nums.map do |n|
      next say(n["date"]) unless n["num"]
      "#{say(n['date'])}, from chassis #{firm(n['num'])}#{' (the book leaves the rest out)' if n['short']}#{" (#{n['extra']})" if n['extra']}"
    end
  end

  # each change in changes.yml, with the entry it comes from and the part it is on
  def match(all, changes, rows)
    by = all.group_by { |e| e["page"] }
    bad = []
    changes.each do |c|
      c["versions"].each do |pn, v|
        row = c["rows"].filter_map { |r| rows[[r[0], r[1]]] if r[1] == pn }.last
        v["changes"].each do |x|
          at = x["chassis"] ? x : v["since"]
          raise "changes.yml: #{pn}, #{x['what']}: no date or chassis number" unless at
          hits = (by[x["page"]] || []).select do |e|
            e["nums"].any? { |n| digits(n["num"]) == digits(at["chassis"]) && say(n["date"]) == at["date"] }
          end
          bad << "#{pn}, #{x['what']}: nothing on page #{x['page']} for #{at['date']}, #{at['chassis']}" if hits.empty?
          next unless hits.length == 1 && row
          (hits[0]["parts"] ||= []) << { "pn" => pn, "href" => "parts/#{row}" }
        end
      end
    end
    raise "changes.yml: #{bad.join("\n  ")}" if bad.any?
    all.each { |e| e["parts"]&.uniq! }
  end

  def add(site, repo, changes, rows)
    dir = File.join(repo, "data/refinements")
    return unless File.exist?(File.join(dir, "type2-rear-axle.yml"))
    # VW printed some changes in two sections; the page shows each once
    all = match(entries(dir), changes, rows).reject { |e| e["same"] }
    all.each_with_index { |e, i| e["n"] = i }
    all.sort_by! { |e| [e["sort"], e["from"] || 0, e["n"]] }
    years = all.group_by { |e| e["year"] }.map { |y, es| { "year" => y, "entries" => es } }
    site.data["refinements"] = { "total" => all.length, "years" => years, "sections" => SECTIONS.map { |id, t| { "id" => id, "title" => t, "count" => all.count { |e| e["sec"] == id } } } }
    Jekyll.logger.info "What VW changed:", "#{all.length} entries, #{all.count { |e| e['parts'] }} with a part"
  end
end
