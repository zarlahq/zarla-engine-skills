# Build, mock up, check and hand over

## Start from the house-style files

1. Make the site folder and copy the design in:

   ```
   mkdir -p site/css site/js site/images site/video
   cp assets/house-style/css/site.css site/css/
   cp assets/house-style/js/site.js  site/js/
   ```

2. If the person chose other colours, recolour now: `python3 scripts/retheme.py site/css/site.css --dark "#…" --accent "#…"`.
3. Read the example page for each page type you are about to build (`assets/house-style/example-pages/`). Keep its section order, markup and class names; replace every word, number, link, photo and piece of structured data with this business's own.

## Build with a small generator, not by hand

A site of ten or more pages stays consistent only if the shared parts are written once. Write a small Python generator:

- **`lib.py`**: the business facts (name, phone, areas, hours, token) in one place; a `PAGES` table of slug → title, blurb, thumbnail; and one helper per shared block, each returning the example pages' markup: `head()`, `header(active)`, `hero()`, `quote_form()`, `section()`, `split()`, `checks()`, `steps()`, `gallery()`, `feature()`, `faq_section()` with its FAQ JSON-LD, `related()`, `closing()`, `footer()`. An `img()` helper reads each photo's real size for `width` and `height`.
- **`pagecopy.py`**: for every page, its form title, submit text, button labels, preselected service and closing heading. This is how each page gets its own wording.
- **One builder per page type**, and a `build.py` that writes every page into `site/`.

A change is then one edit and a rebuild. Keep `site.css` as the single stylesheet; add any new rules at the end, grouped by component. Keep the generator's source: Zarla can store it with the site (`has_source` on `request_site_upload`) so a later conversation can pick the work up.

For a one- or two-page site, edit copies of the example pages directly.

## The service-area map

```
python3 scripts/styled_map.py --bbox W N E S --out site/images/service-area-map.jpg \
    --land "#1B3050" --water "#0A1423" --roads "#B95A26" \
    --place "Ballard,47.6687,-122.3846" --place "Bellevue,47.6101,-122.2015"
```

It draws the map in the site's colours from OpenStreetMap and writes a JSON file with each place's left/top percentage. Overlay the pins as in `example-pages/service-areas.html`: area pages get an accent pin that links to the page, other towns a quiet dot, the home city a label. The dot sits on the coordinate; use the `.left` variant where labels would collide. If the site was recoloured, pass the new dark, darker and accent colours. Screenshot the map at desktop and phone widths and nudge any overlapping labels. Credit "Map data © OpenStreetMap contributors" under it. If the workspace can't reach the map tiles, say so and draw a simple SVG area diagram in the palette instead.

## Mockups first

Nothing is built out or uploaded until the person has seen it and said yes. The order:

1. **Homepage, desktop.** Say in one line the look you went for.
2. **Homepage, phone (390px).** The stylesheet already redesigns it; check it and show it.
3. **One inner page** as the template, usually the most valuable service page.
4. **The rest**, desktop only, in labelled groups (Services, Options, Guides, Areas).

Any go-ahead is a yes. A change asked for along with a go-ahead is made without re-showing the step. If they ask for everything at once, say once that you can show the homepage first, then do as they choose.

**Where to show a mockup.** Use whichever this chat has, in this order:

- **The design canvas** (the Design artifact type): build the page with the generator, then convert it, so what they approve is the same code that goes live.
  1. Create a Design artifact for the project, or reuse theirs.
  2. Upload `site.css` and every image used as assets. Keep a JSON map of file name → asset URL.
  3. `python3 scripts/to_canvas.py --site site --pages index <slug> … --assets assets.json --css-url <css asset URL> --out project/ --measure`
  4. Add the boards to `project/canvas.json`: desktop boards 1440 wide stepping 1520 across, the phone board 390 wide, each height as measured, a title above each group. Publish as a patch.
  5. **Before every republish**, list the artboards and compare each with your copy. If one differs, the person edited it on the canvas: read it, carry their change into your copy, and ask whether to make the same change on the real site.
- **A Zarla preview link**, when there is no canvas: send the homepage alone as the first version and share the preview link.
- **Screenshots**, when there is neither: `scripts/check_site.py --shots` makes full-page images at each width; send those.

## Check before showing or sending anything

```
python3 scripts/check_site.py site/ --widths 1440 820 390 --shots shots/
```

It loads every page at each width and reports: repeated photos, tall photos, broken images, missing alt text, sideways overflow, a header that wraps, pages without exactly one `<h1>`, missing or duplicate titles and descriptions, links to pages that don't exist, **words left over from the skill's example site**, and unfilled placeholders. Fix everything it reports. If an example word is genuinely right for this business (a roofer, or a business in Seattle), pass it with `--allow`.

Then, by eye:

- Look at the screenshots of every page you changed, at 1440 and 390.
- Check the header at 1000, 1024 and 1199 wide.
- Test the menu: a click opens a dropdown and it stays open when the mouse leaves; a second click closes it; hovering opens nothing; on a phone a tap opens the accordion and a link inside navigates.
- Step through the form: step 1 → step 2 → back.
- Watch the hero video through once: readable headline at the brightest moment, no jump at the loop.
- **Topic review:** read every page asking "does each claim, badge, strip, price and FAQ fit this page's subject and this business?"

## Send it to Zarla

Follow "Sending the site for a preview" in `zarla-engine.md`. Zip `*.html css js images video` (not the source photos). After each send: share the preview link, pass on Zarla's search advice, refresh the canvas boards.

## Hand-over checklist (before every go-live)

Keep a running list from the first mockup and show it now. Nothing on it should surprise them.

**Facts to confirm** (each one as it appears on the site): business name, phone, email, address or service area, hours, licence or registration number, years in business, rating and review count, certifications, warranty terms, financing partner and terms, the current offer and its end date, prices.

**Placeholders to replace:**

- every "Sample review" (replace with real reviews, used with permission, or remove the section);
- every generated or stock photo and video, listed by page;
- any invented example text you wrote to fill a section, such as process steps or "signs you need it" lists: ask them to read these for accuracy.

**Then:** the go-live link (see `zarla-engine.md`), and one or two suggestions for the next round: more service or area pages from the research, real project photos, a reviews page, search checks once live.
