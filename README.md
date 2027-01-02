# OACDP: Obsolete Air Cooled Documentation Project

1. About
1. Dependencies
1. Building
1. Viewing
1. Developing
1. License

## About:

The Obsolete Air Cooled Documentation Project is focused on providing access to
hard to find, out of print resources for air cooled automobile enthusiasts.  This 
repository is the source for building the site.  It uses Jekyll, a ruby
static site generator.  (It originally used webgen 0.5.10, which no longer
runs on current Ruby; see docs/decisions/0001-move-build-to-jekyll.md.)

## Dependencies


  + [Ruby](https://www.ruby-lang.org) 3.x (tested with 3.4) and [Bundler](https://bundler.io)
  + [Jekyll](https://jekyllrb.com) 4.x (installed by Bundler from the Gemfile)
  + [GNU tar w/ bzip2 support](http://www.gnu.org/software/tar/)
  + [the oacdp overlay](http://oacdp/mirroring.html)
  + [git](http://git-scm.com)

## Building

First fetch the oacdp source:

	git clone https://github.com/elliottjohnson/oacdp.git oacdp
	cd oacdp

Install Jekyll and its dependencies (once):

	bundle install

Then use Jekyll to render the site from src/ into out/:

	bundle exec jekyll build

Then extract the overlay to install the content (the scanned documents
are not kept in git):

	tar -xvvjpf /the/path/to/your/oacdp-overlay.tar.bz2

The overlay folders inside out/ (5054part/, pdfs/, zips/, ...) are listed
under `keep_files` in _config.yml, so rebuilding does not delete them.

## Viewing

Use a web browser to open the "oacdp/out/index.html" file.  I've used only 
relative url's within the site to keep things locally viewable.

Or run a local preview server, which rebuilds when files in src/ change:

	bundle exec jekyll serve --host 0.0.0.0 --port 4000

and browse to http://localhost:4000/index.html.  In a GitHub Codespace,
open the PORTS tab and click the globe icon next to port 4000.

## Library reader

Each scanned document has a data file in `src/_data/docs/`, made from its
original index page in `src/_docs_originals/`. The build turns it into the
document's contents page and one reader page per scan
(`src/_plugins/docs_reader.rb`).

	ruby scripts/docs/extract-index.rb NAME      (index page to data file)
	ruby scripts/docs/check-index.rb --all       (compare the two)
	python3 scripts/docs/section-scans.py ...    (scans out of the section PDFs)
	python3 scripts/docs/web-images.py ...       (web copies of the scans)

Corrections to an index, with the reason for each, are in
`data/docs/NAME-corrections.yml`; the original index is never changed.

The first viewer, for Main Group 6 of the 1958-67 Type 2 manual only
(`5867g6-305.html` ... `5867g6-335.html`), is folded into this reader. Its
addresses open the same scans there. Its own pages are only built when
5867part is listed in `docs_skip`.

Before publishing, check the built site against the standing rules (one
shared footer; no preview bars, data boxes or machine-reading notes):

	ruby scripts/check-site-rules.rb BUILT_SITE_FOLDER

"Where to buy parts" (`suppliers.html`) is made from one file,
`src/_data/suppliers.yml`. Its comments say how to add or change a shop.

## Parts data

Verified parts lists, one data file per illustration, in
`src/_data/parts/<edition>/`. The first is Illustration 32 (Hydraulic
brakes) of the VW Transporter Parts List 1960-1967, August 1963 edition:
`src/_data/parts/vw-tpl-1963-08/ill32.yml`. It is not shown on the site yet.

Each list row records its edition, printed and PDF page, the part number as
printed (any leading mark such as `*` kept in its own `marker` field), the
description, quantity and applicability text verbatim, the parsed chassis
range, option codes as printed, three independent readings (the PDF's text
layer, tesseract, and an AI reading), and its review status. A person
confirms or corrects every row; nothing is "verified" until they do.

The data file holds text and numbers only. The page images it was read from
stay outside the repository (never commit scans, crops or PDFs).

Check a data file (add `--final` once everything has been reviewed):

	ruby scripts/check-parts.rb src/_data/parts/vw-tpl-1963-08/ill32.yml
	ruby scripts/parts/test_parts.rb

Review it in the local, dev-only review tool (never published; it lives in
`dev/`, outside `src/`). The images folder must be outside the repository:

	bundle exec ruby dev/review/server.rb \
	  --data src/_data/parts/vw-tpl-1963-08/ill32.yml \
	  --images /path/outside/repo/with/page-NNN.png \
	  --reviewer yourname

then open http://127.0.0.1:4001/ (in a Codespace: the PORTS tab, port 4001).

To re-run the extraction, first make the page images and the two machine
readings in a folder outside the repository, then run `extract.rb`. Rows
that were already reviewed are kept as they are:

	pdfimages -png -f 341 -l 349 ORIGINAL.pdf WORK/p     # then rename to page-341.png ...
	pdftotext -tsv -f N -l N ORIGINAL.pdf WORK/raw/pdftext-N.tsv
	tesseract WORK/page-N.png WORK/raw/tess-N --dpi 300 --psm 4 tsv
	ruby scripts/parts/extract.rb --pdf ORIGINAL.pdf --work WORK \
	  --reading READING.yml --out src/_data/parts/vw-tpl-1963-08/ill32.yml

### Whole-book machine catalog (smoke test)

The whole August 1963 book can be machine-read into the same row format
using the machine readings (no AI or person reading). The YAML files, the
source of truth, are committed in `data/parts/vw-tpl-1963-08/catalog/`
(outside `src/`, so the site build doesn't load them), with the page map
(`src/_data/parts/vw-tpl-1963-08/page-map.yml`) and the person's decisions
(`page-decisions.yml`). The SQLite file is
rebuilt from them and is not committed; nor are page images or raw OCR. Every row is `unverified` and labelled `readings agree` or
`needs checking`.

	scripts/parts/run-readings.sh ORIGINAL.pdf WORK              # images + both readings, restartable (~25 min)
	ruby scripts/parts/footer-readings.rb --pdf ORIGINAL.pdf --work WORK   # cleaned footer strips, 3rd reading (~13 min)
	scripts/parts/third-reading.sh WORK 1 752                    # tie-breaking reading of the lists, enlarged pages (~10 min)
	ruby scripts/parts/pagemap.rb --pdf ORIGINAL.pdf --work WORK --out src/_data/parts/vw-tpl-1963-08/page-map.yml \
	  --decisions src/_data/parts/vw-tpl-1963-08/page-decisions.yml
	ruby scripts/parts/cross-edition.rb --scans out/5867part --work WORK --out WORK/parts-5867.txt
	ruby scripts/parts/catalog.rb --pdf ORIGINAL.pdf --work WORK \
	  --page-map src/_data/parts/vw-tpl-1963-08/page-map.yml --out data/parts/vw-tpl-1963-08/catalog --cross-edition WORK/parts-5867.txt
	ruby scripts/check-parts.rb --catalog data/parts/vw-tpl-1963-08/catalog
	ruby scripts/parts/build-db.rb --yaml data/parts/vw-tpl-1963-08/catalog --page-map src/_data/parts/vw-tpl-1963-08/page-map.yml --out OUT
	ruby scripts/parts/smoke-report.rb --yaml data/parts/vw-tpl-1963-08/catalog --page-map src/_data/parts/vw-tpl-1963-08/page-map.yml \
	  --work WORK --report OUT/report.md --spot-yml src/_data/parts/vw-tpl-1963-08/spot-check-50.yml \
	  --spot-md OUT/spot-check.md [--sample AI-READING.yml ...]

`catalog.db` is built with the `sqlite3` command, so no gem is needed.

How a row's values are chosen. The two main readings (the PDF's text layer
and tesseract) are compared field by field. Where they differ, the third
reading (`third-reading.sh`: tesseract on the page enlarged 1.5 times)
breaks the tie: two of three readings agreeing on a value make it the
row's value (reason `third_reading_decided`). A part number the readings
disagree on is also taken when exactly one of the candidates is read alike
by every reader on another row of the book (`part_no_confirmed_elsewhere`).
Descriptions are chosen word by word: a word both readers use often across
the book is a word of the book; a misread word (stray marks, accents
tesseract adds, one wrong letter where the readings disagree) is replaced
by the matching word of the book or of another reading. Every value still
comes from a reading of the page; nothing is typed in.

### Library page images

The document readers (`src/_plugins/docs_reader.rb`) show web copies of the
scans, which are not in this repository. `scripts/docs/web-images.py` makes
them from the archive's own files, without cropping, cleaning or resizing:

	# needs python3 with pillow and pyyaml, plus pdfimages (poppler)
	python3 scripts/docs/web-images.py ba4 FOLDER_OF_SCANS OUT
	python3 scripts/docs/web-images.py wog69 wog69.pdf OUT
	python3 scripts/docs/web-images.py so42 so42.pdf OUT --pairs   # two images per scan

Host `OUT/<name>/` anywhere that serves https and point the build at it, per
document, with `docs_images_bases`; `docs_images_dir: OUT` gives the build the
image sizes. A document listed in `docs_skip` keeps its original index page.

### Parts catalog and the new site shell

Since December 2026 the site has a new home page (`src/index.html`), a
Library of every document (`src/library.html`, listed in
`src/_data/library.yml`) and a Your bus page (`src/your-bus.html`, saved
only in the visitor's browser). The old home page is kept at
`classic.html`. These pages use `src/_layouts/site.html`; the older
document pages keep `default.html`.

The parts catalog (`src/_plugins/parts_preview.rb`) is part of every build.
It reads the whole-book YAML from `data/` (committed, text only) and two
things kept **outside git**, set under `parts_preview_paths` in
`_config.yml`:

* `work_dir`: the page images (`page-NNN.png`);
* `hero_dir`: the folder with the home page gallery's pictures (their rights
  are not yet confirmed, so they stay out of the repository). The order, alt
  texts and captions are in `src/_data/hero.yml`; to add a picture, put it in
  the folder and add an entry there.

When any of them is missing the site still builds; the pages just go
without that part. To try the build with other folders, layer a small
config file over `_config.yml` that sets new paths.

* `drawings_dir`: the traced "living drawings", one JSON per drawing page.

"Your bus" answers, on every part: the rules are in `src/assets/fit.js` and the
M-plate reader in `src/assets/plate.js`. Neither touches the page, so both are
tested with Node: `node scripts/parts/test_fit.js` and
`node scripts/parts/test_plate.js`. Run them after any change to the rules.

"For your bus" on the brake parts (which version, what to measure, the matching
set) comes from `data/parts/guides/brakes.yml`. `src/_plugins/part_guides.rb`
joins it to the parts lines and stops the build when a part number isn't found;
`src/assets/guide.js` works out the answer. Test it on a built site:
`node scripts/parts/test_guide.js _site/parts`. Another part group needs its own
file there and a line in `HOME` in the plugin.

The parts search (`parts/search.html`) covers every parts book in the build.
Its index, `parts/search-index.json`, is made by `src/_plugins/parts_search.rb`
from the rows of the finished parts pages, so there is nothing to rebuild by
hand after the data changes. The search itself is
`src/_parts_assets/search.js`. Test both with

	bundle exec ruby scripts/parts/test_search.rb
	node scripts/parts/test_search.js BUILT_SITE/parts/search-index.json

(Node is needed only for the second test, not to build the site.)

#### Traced drawings

Every illustration with a readable drawing page gets an interactive drawing
like Illustration 32's: traced lines that stay sharp when zoomed, the
original scan one click away, and a ring on each callout number linked to
the parts list. Rings and part shapes are placed by machine
(`scripts/parts/trace_drawing.py`) and the pages say so; Illustration 32
keeps its hand-tuned drawing (`src/_data/parts/vw-tpl-1963-08/ill32-drawing.json`).

	# needs python3 with numpy, pillow, scipy, scikit-image, pyyaml, plus tesseract and pdfimages
	python3 -I scripts/parts/trace_all.py --pdf "August 1963 VW Transporter Parts List 1960-1967.pdf" \
	    --out ../oacdp-notes/data-catalog/drawings

It clears the dark grain along the page edges, learns the book's digit
shapes and finds each callout number on each drawing page: numbers that are
keys in that illustration's parts list, and clearly printed numbers the
machine-read list is missing (their rings say so). From each number it
follows the leader line, in a straight line, to the outline it ends on, and
colours that part by flooding along the ink from there; where several
leaders end on one outline, each key takes the ink nearest its own leader. `report.json` in the output folder lists, per page, how many of
the list's keys were found. A full run takes about 30 minutes; add
`--reuse-turns` to rerun faster with the page turns already found.

For a local preview with problem reports saved:

	scripts/parts/preview.sh          # build and serve http://127.0.0.1:4002/parts/
	scripts/parts/preview.sh --build  # build only
	ruby scripts/parts/test_parts.rb
	bundle exec ruby scripts/parts/test_preview.rb

Each illustration page has "Report a problem" buttons (for a part and for
the page). Under the preview server (`scripts/parts/preview-server.rb`,
127.0.0.1 only) reports are saved to
`data/parts/vw-tpl-1963-08/qa-reports.jsonl`; set your name with
`PP_REVIEWER=yourname`. On a static host the same buttons offer a
prefilled GitHub issue instead.

While the new site is a preview, set `noindex: true` in a layered config
to add a "noindex, nofollow" tag to the new pages.

A build outside oacdp.org (such as the preview) has none of the scan and PDF
folders listed under `keep_files`. Set `scans_base_url: http://oacdp.org/` in
a layered config and the old document pages' links into those folders point
at oacdp.org instead (`src/_plugins/scan_links.rb`).

## Deploying

If you wish to deploy from source you can execute the publish.sh
script found in the scripts/ directory in the root of your checkout.
Make sure you supply a writeable, webviewable directory on your
local machine.

	scripts/publish.sh /path/to/a/writable/webdir/oacdp      

## Developing

I highly recommend setting up a github account, but it's not a requirement. 
[Email](http://oacdp.org/contact.html) if you are interested in commiting.

## License

The work being done is under the GNUv3.0 license.  See the file LICENSE in
the base of this repository for more information.

