#!/usr/bin/env ruby
# frozen_string_literal: true

# Checks a built site against the maintainer's standing rules for every page,
# so a removed banner or label can't come back unnoticed. Run it before each
# deploy:
#
#   ruby scripts/check-site-rules.rb BUILT_SITE_FOLDER
#
#   1. Every page ends in the one shared site footer (src/_includes/site-footer.html),
#      the same on all pages. Except: classic.html, the archive's old home page
#      kept as it was, and pages that only send the visitor to another address.
#   2. No preview bar or preview wording.
#   3. No "About this data" box.
#   4. No notes about AI or machine reading, except on the pages that tell
#      that story (how-built.html) and credit it (thanks.html).
#      how-built.html says "machine learning" and names no product (1 Jan 2027).
#   5. No "Checked by a person" label (nor "not yet checked by a person"): only a
#      row still in doubt has one, "Check against the page". Looked for in the
#      page scripts too, which write part of the text.
#   6. No link to the old Links page (dropped 1 Jan 2027; its address leads to About).
# Exits non-zero on any break.

root = ARGV[0] or abort "usage: check-site-rules.rb BUILT_SITE_FOLDER"
STORY = %w[how-built.html thanks.html].freeze
OLD = %w[classic.html].freeze
PERSON = /checked by a person|a person has checked/i
WORDS = {
  "preview bar or wording" => /class="[^"]*(?:preview-?(?:bar|banner)|banner-preview)[^"]*"|\bpreview (?:build|version|site|only)\b|this is a preview|work in progress/i,
  "\"About this data\" box" => /about this data/i,
  "\"checked by a person\" label" => PERSON
}.freeze
MACHINE = /\bAI\b|\bClaude\b|\bOCR\b|\bTesseract\b|(?i:read(?:ing)?s? by (?:a )?machine|machine[- ]read)/

files = Dir[File.join(root, "**/*.html")].sort
abort "no pages in #{root}" if files.empty?
breaks = Hash.new { |h, k| h[k] = [] }
footers = Hash.new { |h, k| h[k] = [] }
files.each do |f|
  name = f.delete_prefix("#{root.chomp('/')}/")
  html = File.read(f, encoding: "utf-8")
  breaks["link to the dropped Links page"] << name if html.match?(%r{href="(?:\.\./)*links\.html"})
  next if html.include?('http-equiv="refresh"') || OLD.include?(name)

  found = html.scan(%r{<footer.*?</footer>}m)
  if found.size == 1
    footers[found[0].gsub(%r{(href|src)="(?:\.\./)*}, '\1="').gsub(/\s+/, " ")] << name
  else
    breaks["#{found.size} footers"] << name
  end
  body = html.gsub(%r{<(script|style)\b.*?</\1>|<!--.*?-->}m, " ")
  WORDS.each { |what, pat| breaks[what] << name if body.match?(pat) }
  breaks["AI or machine-reading note"] << name if !STORY.include?(name) && body.gsub(/<[^>]+>/, " ").match?(MACHINE)
  breaks["AI or product name on how-built.html"] << name if name == "how-built.html" && body.match?(/\bAI\b|\bClaude\b/)
end
Dir[File.join(root, "**/assets/*.js")].sort.each do |f|
  breaks["\"checked by a person\" label"] << f.delete_prefix("#{root.chomp('/')}/") if File.read(f, encoding: "utf-8").match?(PERSON)
end
usual = footers.max_by { |_, v| v.size }
footers.each { |k, v| breaks["a different footer"].concat(v) unless k == usual[0] }
breaks.reject! { |_, v| v.empty? }
breaks.each { |what, v| puts "#{what}: #{v.size} pages, e.g. #{v.first(5).join(', ')}" }
puts breaks.empty? ? "OK: #{files.size} pages, one shared footer, no banners or labels" : "FAILED"
exit(breaks.empty? ? 0 : 1)
