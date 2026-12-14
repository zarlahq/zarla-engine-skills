# Page playbook

Which pages a service business needs, what goes on each, and the rules that kept the original site's pages full instead of thin. The markup for every section is in `assets/house-style/example-pages/`; this file says what to build and why. Adapt the words to the trade and keep the structure.

## The usual set of pages

Propose this list, shaped by the research, and let the person cut or add:

| Page | Example file to start from | Why it earns its place |
|---|---|---|
| Homepage | `index.html` | Ranks for "[trade] [city]"; sends every kind of visitor to the right page or the form |
| One page per main service | `roof-replacement.html` | People search for the service, not the company. Each needs real words of its own. |
| One page per type or option customers compare (materials, styles, plans, packages) | `metal-roofing.html` | Catches comparison searches and helps people choose |
| Cost or pricing guide | `roof-replacement-cost-seattle.html` | "How much does X cost in [city]" is among the most searched questions in any trade |
| Financing or offers, if they have them | `financing.html` | Removes the biggest objection on high-ticket work |
| Service areas, with a styled map | `service-areas.html` | Shows coverage and links every area page |
| Neighborhood or city pages | `ballard-roofing.html` | Ranks for "[service] [place]". Only worth it when each is truly different. |
| Thank-you | `thank-you.html` | Where the form lands; confirms and sets expectations |

Suggest more when the research supports them: an emergency page, an insurance or claims guide, a warranty page, a reviews page, a maintenance plan, a pre-sale inspection page, more areas.

A sensible first build is the homepage, the three to six services with the most searches, one or two option pages, the cost guide, service areas and the thank-you page. Offer the rest as the next round.

Present the plan as a short table: page, the searches it targets, why it's there. Group it the way the menu will.

## What goes on each page

Every inner page shares one frame: announcement bar, header with dropdown nav, breadcrumbs, **photo hero** with a page-specific quote card on the right, the body sections below, three related pages, the closing photo band, footer, and the sticky call bar on phones.

| Page | Body sections, in order |
|---|---|
| **Homepage** | Video hero with the two-step quote card; four intent tiles ("What's going on with your …?"); at-a-glance photo band with six stats; services grid linking to every service page; either/or split that helps the customer self-diagnose; details photo band; four-step process; review slider; recent projects by area, with area chips; offer and financing; FAQ; closing photo band |
| **Service** | Intro split (photo, copy, the page's own button); what's included (checklist); signs you need it; process steps; cost card with the published range; trust strip; recent projects; FAQ; related |
| **Type / option** | Overview with cost card; **options gallery** (four captioned photos of exactly that type); pros and cons; **full-width feature photo**; "good fit if…" checklist; trust strip specific to the type; FAQ; compare other types |
| **Cost guide** | Full-width band; price table by type with the published range; cost factors; fine-print split with a photo; "how to compare quotes" split with a photo; FAQ |
| **Financing** | Split with photo and the offer card; how it works; full-width band; trust strip; FAQ |
| **Service areas** | Styled map with pins; one combined "neighborhoods and cities we serve" section; related services |
| **Neighborhood** | Intro split with a photo unique to the place; the problems local properties have; recent work there; related services |
| **Thank-you** | Short confirmation, what happens next, the phone number. `noindex`. |

## Rules from the original build

Each of these was a correction the client made. Apply them from the start.

**Heroes**

- Every page has a photo (or video) hero. Never a plain colour block.
- Homepage: video with soft text shadows and no dark panel. Inner pages: a photo under one **even** navy layer. Never a left-to-right gradient behind inner-hero text.
- The same hero style on every inner page.

**Photos**

- Photos in the page flow are landscape: 4:3 for cards, splits and galleries; 16:9 or wider for bands. Tall photos look wrong on desktop and waste space on phones. (The review-slider portrait is the one exception.)
- No photo appears twice on a page. Related-page thumbnails count.
- Option pages show several photos of that exact option, in a captioned gallery, plus at least one full-width photo of it.
- Thin pages (guides, financing) get split photos and a full-width band so they don't read as walls of text.

**Navigation**

- Group pages under dropdowns (Services, Areas, Financing…). Single destinations (Reviews, FAQ) stay plain links.
- Dropdowns open on **click or tap only**, never on hover. The top-level label is a `<button>`; the links inside are plain `<a href>` in the HTML so search engines can follow them. Esc or a click outside closes the panel.
- On phones the nav is a drawer and the dropdowns are accordions, with a full-width action button at the bottom.
- The header fits on **one line** at every desktop width from 981 to 1440px. Check 1000, 1024, 1199 and 1440. Long service names or more than five top-level items will break it: shorten the labels.

**Calls to action and forms**

- Each page's form title, submit button, header button, closing button and phone call bar use that page's own words: "Price a New Metal Roof", "Get My Drain Cleared Today", "Book a Free Inspection in Ballard". Preselect that page's service in the form.
- The form is two steps: first what they need (radio cards) and ZIP or postcode, then name, phone and optional email. Asking the easy question first is what gets it started.
- One local phone number everywhere, as a `tel:` link, written the same way on every page.

**Service areas**

- A custom map in the site's palette with clickable pins, not a default embed. Make it with `scripts/styled_map.py` (see `build-and-publish.md`) and credit OpenStreetMap on the page.
- Neighborhoods and nearby cities sit in **one** combined section: neighborhood cards with small photos on the left, a navy panel of cities on the right.
- Each area page must be genuinely different: the streets, the kinds of property, the local conditions and problems. Never the same page with the name swapped. If there isn't enough to say about a place, list it on the service areas page and don't give it a page.

**Copy and claims**

- Every claim, badge, strip and FAQ must fit the page's subject. Review page by page: a warranty that covers one product must not appear on another product's page.
- Publish only real price ranges, from sources the person has seen, at the range they chose.
- Write only what the person has told you about the business. Ask for the questions customers really ask and the true answers; write each as a question heading with a short answer, once, on the page it belongs to.

## Search basics for every page

- A unique `<title>` naming the service and the place, and a meta description written like an ad. No two pages share either.
- One `<h1>` saying plainly what the page offers and where. H2s phrased the way people search.
- All words and links in the HTML itself, not drawn by script.
- Structured data, facts the person gave only:
  - homepage: the most specific `LocalBusiness` subtype for the trade (`RoofingContractor`, `Plumber`, `Electrician`, `HVACBusiness`, `Dentist`, `HairSalon`…; plain `LocalBusiness` if none fits) with name, phone, areas served, hours and a service catalogue, plus `FAQPage`;
  - service and option pages: `Service` and `FAQPage`;
  - inner pages: `BreadcrumbList`;
  - no rating or review markup, and no site address in it.
- Internal links use clean addresses (`/roof-repair`, not `/roof-repair.html`).
- The research's "combination nobody has" (see `research.md`) is the checklist: a headline naming the service and the city, complete schema, one local number, real local detail.
