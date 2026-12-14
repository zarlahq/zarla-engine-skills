# The house style

This is the look of the finished site this skill was built from. It is the **default for every business**. The person can change any part of it; until they do, build exactly this. The real stylesheet, script and eight finished pages are in `assets/house-style/`, so start from those files instead of rewriting the look from this description.

## Contents

- What is in `assets/house-style/`
- The look in one paragraph
- Palette
- Type
- Photos: full-width, with contrast
- Components and where to find them
- Taste decisions (what was tried and rejected)
- Phone layout
- When the person wants a different style

## What is in `assets/house-style/`

| File | Use |
|---|---|
| `css/site.css` | The whole design. Copy it to the new site unchanged, then recolour only if asked. |
| `js/site.js` | Menu drawer, click-to-open dropdowns, two-step form, review slider, swipe hints, muted hero video. Copy unchanged. |
| `example-pages/index.html` | Homepage: video hero, intent tiles, three photo bands, services, process, review slider, projects, financing, FAQ, closing band. |
| `example-pages/roof-replacement.html` | A main **service** page. The template for every service. |
| `example-pages/metal-roofing.html` | A **type / option** page: options gallery, pros and cons, full-width feature photo, trust strip. |
| `example-pages/roof-replacement-cost-seattle.html` | A **cost guide**. |
| `example-pages/financing.html` | A **financing / offer** page. |
| `example-pages/service-areas.html` | **Service areas**: styled map with pins, combined neighborhoods and cities section. |
| `example-pages/ballard-roofing.html` | A **neighborhood / city** page. |
| `example-pages/thank-you.html` | The form's thank-you page. |

The example pages are a roofing company in Seattle. They are there for their **structure, class names and section order**. Every word, number, name, photo path, review and price in them belongs to that example and must be replaced with this business's own. Nothing from them may reach another business's site: `scripts/check_site.py` fails the build while any of it remains. The form token in them is the placeholder `ZARLA_PUBLIC_TOKEN`; each site gets its own from Zarla.

Photos and the video are not bundled. Every site gets its own (see `media.md`).

## The look in one paragraph

Confident and high-end for a trade: deep navy and white with one warm accent, tall condensed headlines, and photography doing most of the work. The homepage opens on a full-screen slow aerial video with the headline straight on the footage and a white quote card to the right. Sections alternate between calm white space and **full-width photo bands** with text set on the picture. Cards have soft shadows instead of outlines. There is no decorative linework anywhere.

## Palette

| Token | Value | Used for |
|---|---|---|
| `--navy` | `#12223A` | Header, footer, dark sections, body text |
| `--navy-deep` | `#0B1626` | Overlays, financing section, band backgrounds |
| `--navy-mid` | `#1B3050` | Map land, panels on navy |
| `--orange` | `#B95A26` | Primary buttons, announcement bar, pills, the offer card |
| `--orange-dark` | `#9E4A1C` | Button hover |
| `--orange-light` | `#F0924F` | Labels, stars and links **on dark** backgrounds and photos |
| `--orange-text` | `#A84F1F` | Labels and links **on white** (dark enough to read) |
| `--muted` | `#4B5B70` | Secondary text on white |
| `--on-dark` | `#C9D3E0` | Secondary text on navy |
| `--line` | `#D5DCE6` | Form field borders only |
| white | `#FFFFFF` | Page background; `#F3F5F8` for the alternate section tint |

Rules that keep it looking expensive:

- Three colour families only: navy, white, burnt orange. No greys with a brown or beige cast, no second accent.
- Orange is for the thing to press and the thing to notice. If everything is orange, nothing is.
- Overlays, shadows and gradients are tints of navy (`rgba(11,22,38,…)`), never black.
- The palette came from the photography: navy from a blue-hour sky, orange from warm window light. When recolouring, take the two anchors from the business's own best photo the same way.

## Type

- **Headlines:** Barlow Condensed 700 (also 500/600 for the logo line). Tight line height (.98 to 1.05). Sizes: hero h1 72px, band h2 64px, section h2 52px, card h3 26–30px.
- **Body:** Inter 400/500/600, 16px, line height 1.55. Lead paragraphs 18px in `--muted`.
- **Eyebrows:** 13px Inter 600, uppercase, letter-spacing .14em, orange. One above almost every heading.
- Loaded from Google Fonts with `preconnect`, as in the example pages' `<head>`.
- Numbers that carry weight (stats, prices, step numbers 01–04) are set large in Barlow Condensed, in orange.

## Photos: full-width, with contrast

This is what people notice first, so hold to it.

**Full-width bands.** At least three on the homepage and one on every inner page. The picture runs edge to edge, 540–680px tall on desktop, with the heading set on it.

| Band | Class | Picture | Text sits |
|---|---|---|---|
| At a glance | `.band.panorama` | Wide view of the place the business serves, dramatic sky | Bottom, over a navy fade; six big orange stats straight on the photo |
| The details | `.band.detail` | Macro close-up of the craft | Left, over a left-to-right navy fade |
| Closing | `.band.closing` | The finished result at blue hour, warm lights on | Left, with both buttons |
| Feature (inner pages) | `.feature` | Wide shot of exactly this page's subject | Bottom left |

**Contrast comes from the picture first, the overlay second.** Choose or generate photos that have a naturally dark, quiet area where the words will go (sky at dusk, a shaded wall, wet pavement) and a bright, warm subject elsewhere. Then the overlay can stay light and the photo still looks like a photo. A flat, evenly lit midday photo needs so much darkening that it turns to mud; replace it instead.

**Light that works:** golden hour breaking through cloud, blue hour with warm windows, soft overcast for close-ups, wet surfaces catching highlights. **Light that doesn't:** harsh noon sun, blown-out skies, flash.

**Shapes.** Bands 21:9. Heroes and wide features 16:9. Everything inside the page (cards, splits, galleries, projects, thumbnails) 4:3 landscape. The only tall photos are the review-slider portraits (4:5). `scripts/prep_images.py` cuts each to shape.

**No photo twice on a page**, and every caption must describe what the photo really shows.

## Components and where to find them

Open the example page and copy the block. Class names in brackets.

- **Announcement bar** (`.announce`): one line, the current offer. Orange.
- **Header** (`.site-header`): logo left, nav with click-to-open dropdowns (`.nav-item.has-drop`, `.nav-toggle`, `.nav-drop`), phone button and primary button right. One line at every desktop width.
- **Homepage hero** (`.hero` + `.hero-video`): see "Taste decisions".
- **Inner hero** (`.hero.inner` + `.hero-img` + `.hero-shade`): photo with one even navy layer at 72% (78% on phones), breadcrumbs, eyebrow, h1, sub line, two buttons, proof line, quote card on the right.
- **Quote card** (`.quote`): white card, two steps. Step 1: what they need (radio cards) and ZIP or postcode. Step 2: name, phone, optional email.
- **Intent tiles** (`.intent-grid`, `.intent`): four photo cards under "What's going on with your …?", each with an orange pill, a heading in the customer's words and an orange link. Tapping one preselects the service in the form.
- **Service cards** (`.card`, `.card-body`): photo on top, name, one line, "Learn more →". Six fits best.
- **Either/or split** (`.split`): a before/after or comparison photo beside a numbered list that helps the customer self-diagnose.
- **Process** (`.steps-grid`, `.step`): four cards with big orange 01–04.
- **Review slider** (`.reviews`, `.slide`): navy section, **one review at a time**: portrait left with a job tag, big quote mark, stars, a one-sentence headline quote, a short story, who and where. Arrows, dots and an "01 / 03" counter.
- **Projects** (`.project-grid`, `.project`): photo cards with the place and the job written on the image over a navy fade.
- **Area chips** (`.areas`): navy pills.
- **Offer** (`.financing` + `.offer`): navy section with a solid orange gradient card holding the offer and a white button.
- **FAQ** (`.faq`): heading on the left, separate white cards on the right, each with a round orange "+".
- **Trust strip** (`.strip`): solid orange bar with three short facts, on inner pages.
- **Options gallery** (`.gallery`), **cost card** (`.cost-wrap`, `.price-card`), **checklists** (`.checks`, `.signs`), **type cards** (`.mat-grid`, `.mat`), **related pages** (`.rel-grid`, `.rel`): inner pages.
- **Area map** (`.area-map`, `.pin`) and **neighborhoods + cities** (`.hood-row`, city panel): service areas page.
- **Footer** (`.site-footer`): navy, logo and facts left, four link columns.
- **Phone call bar** (`.mobile-bar`): sticky Call / primary action along the bottom on phones.

## Taste decisions (what was tried and rejected)

These were each decided by looking at an alternative and turning it down. Follow them without re-testing.

**Hero**

- The homepage hero is a **slow aerial video**, about 30 seconds, playing forward then backward so it never jumps. A still poster shows while it loads.
- **No dark layer over the hero video.** A dark panel behind the text was tried and removed because it hid the footage. Readability comes from a **very soft, very wide shadow** behind the text instead (`text-shadow: 0 0 42px rgba(11,22,38,.64), 0 0 16px rgba(11,22,38,.3)` on the h1), nearly invisible but enough for white and orange type over bright sky. The outlined button gets the same treatment. Only a short fade sits along the bottom edge.
- The **quote form stays as a card on the right** of the hero. A slim bar along the bottom was tried and rejected.
- Position the video so the subject fills the right two-thirds and the left is calmer (`object-position`).
- Inner pages use a photo, not video, with one **even** navy layer. Never a left-to-right gradient behind inner-hero text.

**Colour and surfaces**

- Charcoal and beige were tried first and replaced entirely with navy, orange and white, including the logo.
- **No linework.** Divider rules, outlined cards, dashed offer borders and decorative lines were all removed. Cards separate by soft shadow (`0 20px 44px rgba(18,34,58,.18)`), sections by space or a background change.
- Stats sit **straight on the photo** in big orange numerals. A frosted glass box around them was removed.
- The offer is a **solid orange card on navy**, not a bordered box.
- FAQ items are separate cards with a round orange "+", not ruled lines.
- Process steps use big orange numbers, not a connecting line.

**Content**

- Reviews show **one at a time** in a slider with a large photo. Three boxes in a row was rejected.
- More pictures, bigger: project cards are tall with the caption on the image; every thin page gets split photos and a band.
- Each page's buttons and form use that page's own words ("Price My Metal Roof"), never a generic "Submit" or "Contact us".
- Sample reviews and AI faces carry a visible "Sample review" tag and are credited by place, not an invented name, until real ones replace them.

## Phone layout

The stylesheet already redesigns each section for phones; keep its behaviour:

- Hero: headline stays large (44px+), the quote card drops below the text, the video or poster stays.
- Intent tiles, projects and galleries become sideways-swipe rows with a "Swipe for more →" hint.
- Photo bands put the text **under** the picture on a navy block instead of on top of it.
- Services become compact rows; process becomes a numbered list.
- The menu becomes a drawer with accordion dropdowns and a full-width action button.
- A sticky Call / action bar sits along the bottom.

## When the person wants a different style

They are in charge of the look. Handle each kind of change at the smallest level that works:

- **Different colours, same design** (the common case: they have brand colours): run `scripts/retheme.py css/site.css --dark "#…" --accent "#…"`. It rewrites every navy and orange tint, shadow and overlay and warns if the accent is too light for white button text. Recolour the logo and the area map to match. Keep to one dark, one accent, white.
- **Different fonts:** swap the two families in the Google Fonts link and in `site.css`. Keep a condensed or strongly characterful face for headlines and a plain sans for body; check that the hero h1 still fits on three lines at 1440px and the header still fits on one line.
- **Lighter or calmer mood:** keep the structure, lower the photo band count on inner pages to one, use the `#F3F5F8` tint in place of navy sections.
- **A specific change they describe** (no video, form elsewhere, three reviews in a row): do what they ask. Mention once, in a line, if it reverses a decision listed above and why that decision was made, then do it anyway.
- **A site they like:** study its layout, spacing, type and mood only. Copy none of its words, images, logo or code. Say which parts of the house style you kept.
- **A completely different look:** keep everything else in the skill (research, page plan, media quality, checks, Zarla) and design fresh. Show the homepage mockup before going further.

Whatever changes, these stay: photo-led pages with full-width bands, readable text on every photo, one phone number, page-specific button wording, and the checks in `build-and-publish.md`.
