# frozen_string_literal: true

# Scans and PDFs of the old document pages (5054part/, pdfs/, ...) are not in
# the repository: on oacdp.org they sit next to the built site (keep_files in
# _config.yml). A build elsewhere, such as the Vercel preview, has no copy, so
# its links to them would go nowhere. When `scans_base_url` is set (e.g. in a
# preview config), links into those folders point at that site instead.
# Without the setting nothing changes.
module ScanLinks
  SKIP = %w[.git .svn images].freeze

  def self.rewrite(html, base, folders)
    return html if folders.empty?
    re = %r{(\s(?:href|src)=")(?:\./)?((?:#{folders.map { |f| Regexp.escape(f) }.join('|')})/[^"]*)"}
    html.gsub(re) { "#{Regexp.last_match(1)}#{base}#{Regexp.last_match(2)}\"" }
  end
end

Jekyll::Hooks.register [:pages, :documents], :post_render do |item|
  base = item.site.config["scans_base_url"]
  next unless base && item.output_ext == ".html"
  base = base.end_with?("/") ? base : "#{base}/"
  folders = (item.site.config["keep_files"] || []) - ScanLinks::SKIP
  item.output = ScanLinks.rewrite(item.output, base, folders)
end
