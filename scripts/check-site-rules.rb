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
# Exits non-zero on any break.

root = ARGV[0] or abort "usage: check-site-rules.rb BUILT_SITE_FOLDER"
STORY = %w[how-built.html thanks.html].freeze
OLD = %w[classic.html].freeze
WORDS = {
  "preview bar or wording" => /class="[^"]*(?:preview-?(?:bar|banner)|banner-preview)[^"]*"|\bpreview (?:build|version|site|only)\b|this is a preview|work in progress/i,
  "\"About this data\" box" => /about this data/i
}.freeze
MACHINE = /\bAI\b|\bClaude\b|\bOCR\b|\bTesseract\b|(?i:read(?:ing)?s? by (?:a )?machine|machine[- ]read)/

files = Dir[File.join(root, "**/*.html")].sort
abort "no pages in #{root}" if files.empty?
breaks = Hash.new { |h, k| h[k] = [] }
footers = Hash.new { |h, k| h[k] = [] }
files.each do |f|
  name = f.delete_prefix("#{root.chomp('/')}/")
  html = File.read(f, encoding: "utf-8")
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
end
usual = footers.max_by { |_, v| v.size }
footers.each { |k, v| breaks["a different footer"].concat(v) unless k == usual[0] }
breaks.reject! { |_, v| v.empty? }
breaks.each { |what, v| puts "#{what}: #{v.size} pages, e.g. #{v.first(5).join(', ')}" }
puts breaks.empty? ? "OK: #{files.size} pages, one shared footer, no banners or labels" : "FAILED"
exit(breaks.empty? ? 0 : 1)
