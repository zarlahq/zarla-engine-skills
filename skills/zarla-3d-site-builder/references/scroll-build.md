# Building the scroll site

## Start from the starter

Copy `$SKILL/assets/starter/` (index.html, thank-you.html, css/site.css, js/scroll-film.js) into a work folder, such as `site/`. It's a working skeleton with two film sections, a story section, services, an enquiry form, a visit section, a thank-you page, a motion switch and a motion-off layout. Every piece of placeholder copy is wrapped in `[[double brackets]]`, and the Zarla lines carry `SITE_TOKEN`. `check_site.py` refuses a page that still has either. Remove the sections this business doesn't need, such as the form for a café that chose none, and restyle everything for the brand. Keep the mechanics:

- `js/scroll-film.js` draws the films. Plain JavaScript, no libraries. Don't add a smooth-scroll library (Lenis and similar). In a past build, one made the live site hard to scroll on Zarla even though it felt fine in a preview, and it had to come out.
- The head script that adds the `motion` class. Visitors who ask their device for reduced motion get a calm page with one still per film. Turning motion off is also a manual switch.
- Every word as HTML text. Search engines and AI assistants read text, not canvas pixels.

## Pack each approved film

```
python3 $SKILL/scripts/pack_frames.py raw/hero.mp4 --name hero --site site --share
python3 $SKILL/scripts/pack_frames.py raw/brew.mp4 --name brew --site site --keys "0:0,0.2:0.3,0.5:0.48,1:1"
```

This writes sprite sheets (4 desktop frames or 8 phone frames per WebP), a tiny low-res copy of every frame (drawn at once while sharp sheets load), a poster, a still, and the film's entry in `js/films.js`. `--share` also makes `images/share.jpg` for link previews from that film's still. It prints the exact width and height to put on the `<img>` tags, and the size and file count of the whole folder. Film names are lower-case letters and digits only (`hero`, `brew`, `car2`), and must match the section's `data-film`.

| Option | Use |
|---|---|
| `--frames 120` | Desktop frames kept. About 12 per second of film is smooth. Fewer means smaller. |
| `--mobile crop` | Phones get a tall 3:5 crop. Set `--focus 0.3` (0 is left, 1 is right) to keep the subject in it. |
| `--mobile band` | Phones see the whole wide frame across the screen. Use it when a crop would cut the subject, such as a car side-on or a wide building. Pair it with `data-fit-m="band"`. |
| `--mobile none` | One set of frames everywhere. Smallest, but phones crop the centre. |
| `--keys` | `progress:position` pairs, from `0:0` to `1:1`. Give the slow, beautiful part more scroll and rush the dull part. |
| `--quality 62` | Smaller files when the site is over budget. |
| `--still-at 0.6` | Which moment becomes the motion-off still (default: the last frame). |
| `--share` | Also write `images/share.jpg` (1200 by 630) from the still. Use it on the cover film. |

**Budget:** Zarla takes 50 MB per zip and 10 MB per file. Aim for under 40 MB. Three or four films usually come to 20 to 30 MB. If it's over, lower `--quality` or `--frames` and re-pack. Re-packing replaces that film's files.

## Section markup

Each film is a `<section class="film ch" data-film="NAME">` with a `.film-sticky` holding the poster, still, canvas and captions (see the starter). Attributes:

- `data-cover`: the first film. It loads first and drives the loader.
- `data-bg="#hex"`: the colour behind the frames and the feathered edges. Match the film's own edges.
- `data-expand`: the section grows from a rounded card to full screen as it arrives. Good between films.
- `data-fit-d` and `data-fit-m`: `cover` (default, fills the screen with a slow push-in), `band`, `float-right` (desktop: film on the right, text on the left), `float-top` (phone: film above the text).
- Captions: any element with `data-range="0.2,0.55"` shows between those points of the section's scroll (0 to 1). Time each caption to what the film shows at that moment.
- `data-fadeout="0.05"`: fades an element out over the first 5% (scroll hints).
- `data-nav-dark` on any dark section turns the nav to its light style while it's under the nav.
- `.film-meter`: optional progress line for the section.

**Section height** sets how long the film lasts: roughly 100vh of scrolling per 2 to 3 seconds of film. A 10-second cover film is about 450 to 550vh. Set it per section in CSS under `.motion`.

Set each `<img>` width and height to the sizes `pack_frames.py` prints. Give stills and posters real alt text that describes the frame.

## Design

Zarla's design notes (from `create_uploaded_site` or `get_site_status`) set the bar: an agency-made look for this one business, one thing leading on each screen, a few colours, two typefaces at most, generous space, and phones designed again, not shrunk. On top of that:

- Text over film needs contrast. Use a scrim, or place captions where the film is calm.
- Keep the plain sections between films short and strong. They give the eye a rest and carry the words search needs.
- Save fonts into `fonts/` as WOFF2 with `@font-face`. Don't load them from another website. The npm registry is reachable from most workspaces: `npm pack @fontsource/dm-sans` (any Google font, lower-case with dashes) downloads a `.tgz`. Unpack it with `tar -xzf fontsource-*.tgz`, then copy just the weights you use from `package/files/` (for example `dm-sans-latin-400-normal.woff2`).
- Favicon: a small PNG from the logo.

## Inner pages

Films belong on the home page. Service and area pages start from `service.html` in the starter, in the same design, and follow `site-pages.md`. Each page gets its own title, description and `<h1>`, Zarla's visit-counting line, and the form with its own `source_page`. Keep every page at the top level of `site/`, so the relative links to `css/`, `js/` and `media/` work.

## Check before showing the person

```
python3 $SKILL/scripts/preview_check.py site review/preview
```

It scrolls the site down and back up on a desktop, a phone and with motion off. It reports whether every film runs forward and backward, which captions appeared, and any errors or missing files, and saves `preview-sheet.jpg`. Locally, `/api/site.js` answers 404: Zarla serves that file, so it's expected. Look at the sheet. Then show the person the site itself, in Claude, as a live preview they can scroll (an artifact or the app's HTML preview). Fall back to the screenshots only when no preview is available. Get their yes before pushing it to Zarla. In a preview the films can load more slowly than on Zarla, so the scrolling feel gets a second check on the test address.

If Playwright isn't available, run `check_site.py` on the folder, and ask the person to scroll the test address on their own computer and phone after the upload.
