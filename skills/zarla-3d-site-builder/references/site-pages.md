# The full site: pages built for search and enquiries

The films make people stop. The pages make them call, and make Google and AI assistants understand what the business does and where. Build from the site plan agreed in the research step.

## Pages

| Page | What it's for | Films? |
|---|---|---|
| Home (`index.html`) | Main keyword, the big first impression, every service linked, main CTA | Yes, the cover plus 1 to 3 more |
| One page per main service (`ceramic-coating.html`) | That service's keyword: what it is, who it's for, process, what's included, proof, FAQ, CTA | No: a strong still from a film or a real photo |
| Area pages (`charlotte-ceramic-coating.html`, kept at the top level like every page), only if the business really serves those places | The service plus the place, with true local detail | No |
| Contact (optional; the form can live on every page) and `thank-you.html` | Enquiries | No |

Start inner pages from `$SKILL/assets/starter/service.html`: the same design, real HTML text, Zarla's lines, and a form.

## Service pages

Each one gets its own `<title>` (service plus place), meta description and `<h1>`, with real words about that service: what's included, how it works, who it suits, rough timelines, and what makes this business different. Write only facts the person gave or confirmed. Where something is missing, ask in one batch of questions rather than inventing.

## Area pages: real or not at all

Zarla's notes are firm: never make pages that are copies with only the place name swapped. Search engines treat those as spam, and they can drag the whole site down. An area page earns its place with things true of that place: jobs done there, the neighbourhoods covered, local conditions that change the work (soil, climate, HOA rules, parking), travel times, a real project photo. If the person can't give two or three such facts for a town, list that town on the main page under "areas we serve" instead of giving it a page.

## FAQ

Ask the person which questions customers really ask and the true answer to each, and use what the competitor teardown showed people want to know. Write each as a heading that asks the question, with a short plain answer under it, on the page it belongs to. Never invent questions or answers. AI assistants and search engines quote pages that answer questions in plain words.

## Conversion

Use the paid teardown: the best advertisers have already tested what works.
- One main CTA, the same words site-wide (for example "Get a quote"), in the nav, after the cover film, mid-page and at the end.
- Phone as a `tel:` link, visible on phones. Directions as a Google Maps link for a place people visit.
- **WhatsApp:** if the business answers customers there, add a "WhatsApp us" button with Zarla's wa.me rules (number from the person, digits only, country code). Zarla counts taps on it.
- **Proof, real only:** reviews the person pastes in (shown as text with the reviewer's first name), real project photos, years in business, licences, guarantees. Never write a review, a rating, a client name or a number. If there's no proof yet, leave the section out.
- **Form:** as few fields as the business can work with, using the fields the teardown and the person agree on (see site-types.md for bookings).

## Structured data

Follow Zarla's notes over any competitor's: LocalBusiness JSON-LD on the home page with name, phone, address or areas served, and hours, and no ratings, reviews or site URL. Competitors' Review or AggregateRating schema is noted in the teardown but not copied: Zarla's rules don't allow it, and the stars it aims for rarely show for a business's own reviews.

## Linking

Every page links to home and to the main services (nav and footer). Each service page links to its related area pages and back. Each area page links to the services offered there. Use plain words for links ("ceramic coating in Charlotte"), never "click here".

## Building 20+ pages efficiently

Get the home page and one service page approved first (the mock-up steps). Then write the rest from that service page template in one pass, page by page, from the site plan and the person's answers. Run `check_site.py` once at the end, not after every page.

## Version 1, then improve

Version 1 goes to Zarla when it's complete and true, even while some details are still to come. Then the person adds more: client photos, reviews, FAQ answers, a WhatsApp number. Claude folds each batch in and sends only the changed files with `send_site_files` and `base_upload_id` (new photos go through a zip). Zarla takes at most 30 versions a day (100 on a paid plan), so batch the changes. Once the site is live and Zarla has its Search Console numbers, use them for every later improvement (after-launch.md).
