# frozen_string_literal: true

# "For your bus" on a part (src/assets/guide.js): joins each guide in
# data/parts/guides/*.yml to the parts lines it names and adds it to the pages
# that hold them. Stops the build when a line isn't found, so a renumbered or
# hidden line can't leave a wrong or empty answer behind.
require_relative "parts_history"

module PartGuides
  KEEP = %w[id pn mk d q a tm pos].freeze
  # the drawing whose lines all belong to one guide; elsewhere only the named lines do
  HOME = { "brakes" => "ill32" }.freeze
  module_function

  def line(pages, slug, number, guide)
    page = pages[slug] or raise "#{guide}: no page #{slug}"
    hits = page.data["rows"].select { |r| r["pn"] == number }
    raise "#{guide}: #{number} is on #{slug} #{hits.length} times, not once" unless hits.length == 1
    hits[0].slice(*KEEP).compact.merge("slug" => slug)
  end

  def join(guide, pages, name)
    g = guide.dup
    kinds = g["kinds"].map { |k| k["id"] }
    g["kinds"] = g["kinds"].map { |k| k.merge("anchor" => line(pages, *k["anchor"], name)) }
    g["items"] = g["items"].map { |it| it.to_h { |k, v| [k, kinds.include?(k) ? v.map { |slug, pn| line(pages, slug, pn, name) } : v] } }
    known = pages[HOME.fetch(g["id"])].data["rows"].filter_map { |r| r["pos"] }
    gone = (g["positions"] || []) - known
    raise "#{name}: no part #{gone.join(', ')}" if gone.any?
    g
  end

  class Generator < Jekyll::Generator
    safe true
    priority :lowest

    def generate(site)
      return unless site.config["parts_preview"]
      pages = site.pages.select { |p| p.data["parts_kind"] == "illustration" && p.data["era"] != "barndoor" && p.data["rows"]&.any? }
                  .to_h { |p| [p.data["ill"]["slug"], p] }
      Dir[File.expand_path("../../data/parts/guides/*.yml", __dir__)].sort.each do |f|
        g = PartGuides.join(PartsPreview.load_yaml(f), pages, File.basename(f))
        slugs = [HOME.fetch(g["id"])] | g["items"].flat_map { |it| g["kinds"].flat_map { |k| (it[k["id"]] || []).map { |r| r["slug"] } } }
        slugs.each do |s|
          js = JSON.parse(pages[s].data["parts_json"])
          js["guide"] = g.merge("here" => s == HOME[g["id"]])
          pages[s].data["parts_json"] = PartsPreview.json(js)
        end
        Jekyll.logger.info "Part guides:", "#{g['id']} on #{slugs.join(', ')}"
      end
    end
  end
end
