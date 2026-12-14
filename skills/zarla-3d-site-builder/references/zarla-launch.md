# Pushing the site to Zarla

Everything here runs from the Claude chat through the Zarla Engine connector: the person never has to download or upload a file.

Zarla's own tool answers carry notes and recipes that are newer than this file. Read them every time, and when they disagree with this file, follow Zarla.

## 1. Create the site and get its recipes (start of the build)

- **New site:** call `create_uploaded_site` with the business name once, **before the pages are finished**. It counts toward the account's site limit, so don't make test sites. The answer has the `site_id`, the site's `public_token`, `site_services` (the form recipe, the visit-counting line, and notes on design, search, forms and privacy) and photo steps. Read the notes in full.
- **Existing site:** `get_site_status` gives the same recipes and notes. Before changing a site whose files you didn't send in this chat, get its current files with `get_site_files` and work from those.

Never copy a token or recipe from another site, from an example or from this skill: a token from another site sends this site's enquiries and visits to that one.

## 2. Put the recipes into the pages

- Replace the starter's visit-counting line (the one with `SITE_TOKEN`) with the exact `visit_counting_recipe`, in the `<head>` of every page, the thank-you page included. Keep it exactly as given: no `type="module"`, same path.
- Build the form from `form_recipe`. Keep `action="/api/leads"`, `method="post"` and the three hidden fields (`public_token`, `source_page`, `visitor_id`). Set `source_page` to the page's path and leave `visitor_id` empty. Use the names `name`, `email`, `phone`, `service` and `message` for those things. Add the business's own questions with plain names, which the owner sees as labels (`project-type` shows as "Project type"). No file inputs, no spam-trap fields, no script that sends the form, and never ask for passwords or card details.
- Add a hidden `thank_you_page` field (for example `/thank-you.html`). Make that page in the site's design, with `<meta name="robots" content="noindex">` and the visit-counting line. Anyone can open it, so put nothing private on it.
- No form on the site? Leave the form and thank-you page out. Visit counting and tap tracking still work.

## 3. Search basics on a 3D site

3D sites usually fail search because the words live in images or canvas. This build keeps every word in HTML. From Zarla's notes:

- Every page gets its own `<title>` (what the page offers and where), a meta description, one `<h1>`, and the viewport line.
- The business's name, phone (as a `tel:` link), address or area served, and hours appear as text, written the same way everywhere and the same as on its map listing.
- The home page gets LocalBusiness JSON-LD with only facts the person gave and the page shows: no ratings, no reviews, no site URL.
- No test address in any file, no canonical link, no `robots.txt` or `sitemap.xml` (Zarla adds both at go-live), and no robots line except on the thank-you page.

## 4. Check and zip

```
python3 $SKILL/scripts/check_site.py site --zip site.zip
```

Fix every ERROR. Fix the WARNINGS or tell the person why they stay. The zip is written only when there are no errors, with `index.html` at its top. Starter placeholder text left on a page counts as an error.

## 5. Send it

A site with films is too large for `send_site_files` (about 4 MB a call), so it goes as one zip:

1. `request_site_upload` with the `site_id`. Read the whole answer: `upload_url`, the method, the exact headers, `upload_id`, `upload_host` and `if_blocked`.
2. Send the zip in **one** request, with exactly that method and those headers:
   `curl -sS -X PUT -H "<header 1>" -H "<header 2>" ... --data-binary @site.zip "<upload_url>" -w "\nHTTP %{http_code}\n"`
   The link works once and expires after 15 minutes. If curl can't connect, the upload host is blocked: tell the person what `if_blocked` says (setup.md has the steps). Don't try other routes.
3. `finalize_site_upload` with the `site_id` and `upload_id`. The result is **passed**, **refused** (the findings say what to fix; fix it and send a new version) or **held** (a person at Zarla will look at it).

For a small later change, such as text, a page or a style sheet, use `send_site_files` with `base_upload_id` and only the changed files. Zarla keeps every film frame. Never send a whole site without its media unless the person wants it gone, and never send back a page fetched from the test address: it carries Zarla's badge. Zarla takes at most 30 versions a day (100 on a paid plan), so batch fixes.

## 6. Check it on the test address

- `get_site_status` gives the test address (`preview_link`) and any `search_advice`. Tell the person what the advice says and fix it in the next version, unless they say to leave it.
- Scroll the test address: `python3 $SKILL/scripts/preview_check.py "<test address>" review/live`. If the workspace can't reach it, ask the person to scroll it on their computer and phone instead. Scrolling can feel different on the real host than in a local preview, which is why it gets checked here.
- `check_page_readiness`: tell the person its `to_fix` and `check_these_yourself`. A clean answer means nothing on Zarla's list needs fixing. Never call that "ready for Google" or promise a ranking.

## 7. Test the form once

Send one test enquiry only. Zarla quietly drops more than 5 sends a minute from one address, and the visitor still sees the thank-you page. Either the person sends it, or you send one with their OK, clearly marked: name "Test entry", message "Test from the build, please ignore". Check that it lands on the thank-you page and appears in `list_leads` for the site (pass the person's timezone). The connector can't delete an enquiry, so tell the person they can delete the test one in Zarla Contacts.

## 8. Hand it over

Report in a few lines: the test address, what was checked (desktop, phone, motion off, form, page readiness), what's still open (hours, phone or logo to confirm), and the site's size.

- **Going live:** give the person the `go_live_page` address (from `finalize_site_upload` or `get_site_status`). They press Go live on Zarla themselves, and Zarla asks them to pick a plan first if the site has none. Never open that page or press anything on it yourself.
- **Their own domain:** once live, `get_site_status` gives `own_domain_page`, where they connect a domain they own or find a new one. Don't comment on availability or price.
- **Client handoff:** for a designer building for a client, call `prepare_site_handover` with the client's email (one the person typed in this chat) and `who: "their_business"`. For someone helping build it, use `"working_with_me"`. It returns a `hand_over_page` where the person checks the details and presses Send invite themselves. Nothing is sent until they do.
- **Badge:** Zarla adds a small "Runs on Zarla" badge to served pages. On a paid plan the person can switch it off in Zarla's site settings. Don't hide, restyle or copy it.
- **Later:** offer once to put open items (confirm hours, add the logo) on the site's to-do list with `add_task`.
