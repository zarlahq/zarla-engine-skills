# The finished website

Turn the approved design into the real site and send it to the **same** Zarla site, so the client's link now shows the finished thing.

## Before you build

- Read the current designs from the canvas (or wherever the designer has been editing) and `get_site_status`. Its answer carries `site_services`: Zarla's form code with this site's own token in it, its visit-counting line, and notes on forms, visit counting, search and privacy. Read the notes; they're the current rules.
- Work from the files you built or from `get_site_files`. Never send a page saved from the preview link: it carries the badge Zarla adds, and the version is sent back.
- Settle what's still open: the contact email, phone, hours, service area, any license number, and any fact the client hasn't confirmed.
- If two designs disagree (a different question on two forms, an old headline), ask which is right.

## Build

1. **Take out the mockup bar** and the options that weren't chosen. If you send only the changed files, name any mockup page still on the site in `remove_paths`, or it stays on the site and in its sitemap. The approved home page is `index.html`; other pages get short lower-case names such as `services.html`.
2. **Link everything:** menu, logo, buttons, footer, and links to a section of a page. Phone numbers are `tel:` links and emails are `mailto:` links.
3. **Connect the form** with Zarla's recipe. Keep its address, method and hidden fields as given, and add the hidden `form_name` field the notes describe. Name the fields in plain words, because the client sees those names. Take out any script that stopped the form from sending in the mockup.
4. **Add a thank-you page** in the same design and name it in the form, as the notes describe. Keep its wording short and make no promise the client hasn't made, such as how soon they'll reply. Keep it out of search.
5. **Add Zarla's visit-counting line** to every page, exactly as given, the thank-you page included. Without it Zarla counts no visits, and a form's messages aren't counted as leads in its Analytics.
6. **Give every page** a title and description of its own, one main heading, and alt text on photos. If the designer removed a visible title, keep one for screen readers and search.
7. **Business details** as text on the page, written the same way everywhere, and as structured data on the home page. Use only facts from the client. Write no web address of the site into the pages, because it isn't settled yet.
8. **Photos:** load the first one at once and the rest as people scroll, with a smaller copy for phones.

## Check and send

1. `python3 scripts/check_site.py FOLDER` and fix what it finds.
2. Open every page on desktop and phone. Use the menu, sliders and links. If you can't open pages the way a browser does, say so, and ask the designer to try these on the preview link.
3. Upload it as in `mockups.md`, part 6. If the answer has search advice, put it right and send again.
4. Open the pages on the preview link.

Don't send the form yourself. Each send is a real message in the client's dashboard, and may email someone.

## Tell the designer

- What was added that wasn't in the design, with any new wording quoted.
- That the link now shows the finished site to everyone who has it, the client included, and that it has no comment or approve buttons.
- Where form messages go. Zarla sends them to the notification address set for the site, or to the account owner's email if none is set. They change it in Zarla while signed in; you can't.
- To send one test message, and where to see it: in the site's dashboard in Zarla, which works without Claude or ChatGPT.
