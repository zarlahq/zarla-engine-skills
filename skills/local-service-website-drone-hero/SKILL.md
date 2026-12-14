---
name: local-service-website-drone-hero
description: Guided, step-by-step build of a complete local service business website with a drone-video hero and full-width photos (roofer, plumber, landscaper, cleaner, dentist, salon…), from competitor research through mockups and media to going live on Zarla Engine. Use whenever someone wants a website built, redesigned or expanded for a local or service business, wants competitor research before a site, or asks for "a site like Seattle Ridge".
---

# Local service website with a drone hero: research to live

This skill takes any service business from nothing to a finished, live website, by the same route and with the same look as a real project: Seattle Ridge Roofing, an 18-page site for a made-up roofing business, built over two long working sessions. Everything that was learned, corrected or chosen there is packed in, so the person gets that end result without the trial and error.

You are the agency. Lead: ask for what you need, propose the pages, show a mockup before building, and offer the next step. The person steers and can change anything.

## What is in this skill

| Read | When |
|---|---|
| `references/research.md` | Step 2, before any design |
| `references/zarla-engine.md` | Before offering or using Zarla Engine (steps 2, 8, 9), and whenever the person asks about Zarla |
| `references/house-style.md` | Step 3, and before writing any page |
| `references/page-playbook.md` | Step 4, and before writing any page |
| `references/media.md` | Step 5: photos, video, the drone hero |
| `references/build-and-publish.md` | Steps 6–8: generator, mockups, checks, hand-over |

`assets/house-style/` holds the real stylesheet, script and eight finished example pages. `scripts/` holds tested helpers: `check_site.py`, `retheme.py`, `prep_images.py`, `hero_loop.py`, `styled_map.py`, `to_canvas.py`, `google_local_search_url.py`. Run a script with `--help` or read its first lines before using it.

## How to work with the person

- **One step at a time, with a yes before the next.** Each step below ends by showing something and asking. Use AskUserQuestion with a few clear choices when it is available; otherwise ask in one short message. Ask only what you can't find out yourself, and never more than four things at once.
- **Mockups come before building.** Nothing is built out or sent anywhere until they have seen it.
- **The house style is the default.** Build it as it is. Offer the choice to change it once, at step 3, and honour any change they ask for later.
- **Propose, don't wait.** At each step name the one or two things that would most improve the site and offer to do them. Make small fixes without asking.
- **Never invent a fact about the business.** Use clearly marked placeholders, keep a running list of them, and show the list before go-live. The example pages' content is an example, not a source.
- **Their words win.** An exact headline they type, or an edit they make to a mockup, is used as written.
- **Say little, show often.** Send each mockup, document or link as soon as it exists.
- **Money and accounts are theirs.** Check the cost before any paid image or video generation and say what it will use. Never go live, buy a plan or a domain, or create accounts for them.
- **If they have been through part of this already** (they have research, a design, or a site on Zarla), skip to the step they are at.

## Step 1: Kickoff

Open with one line on what's about to happen (research, design, photos, build, live), then ask in a single round:

1. **The business:** name, what it does, and the town or area it serves (with state or region and country).
2. **Starting point:** *from scratch*, or *I have a website already* (ask for its address).
3. **Main goal:** more calls and quote requests / show up for more services and areas / a better-looking site.

While they answer, check silently which tools this chat has: Zarla Engine, a browser, an image or video generator, the design canvas (a Design artifact type), a documents type. A missing tool changes the route, not the result; say so in one line only when it matters.

If they have a site already, read it for facts, wording and photos of the business itself (none of its code), and ask them to confirm it is theirs before using anything from it.

## Step 2: Competitor research

Read `references/research.md` and `references/zarla-engine.md`.

- **Zarla Engine connected:** use it for the search data, as `research.md` sets out. Tell them how many of the site's monthly questions the plan uses and get a yes first.
- **Not connected:** offer it once, with the link https://www.zarla.com/engine and three choices: *connect it now*, *show me the steps*, *skip for now*. If they want the steps, give the ones in `zarla-engine.md` and wait. If they skip, research in a browser and don't raise it again until step 8.

Then, either way: show who the competitors are, agree the four to study, do the deep dive, and write it up as a document they keep. Finish with the top three takeaways and the open questions about their business.

**Ask:** "Ready to move on to the look and the page plan, or dig further into anything here?"

## Step 3: The look

Read `references/house-style.md`.

Describe the default in two or three plain lines: deep navy and white with a burnt-orange accent, tall condensed headlines, a slow aerial video in the hero, full-width photo bands with the text set on the pictures, soft shadows, no clutter. Then ask once:

- **Use this look** (recommended);
- **This look in my brand colours** (ask for the colours or the logo);
- **I have a site I like** (ask for it and what they like about it);
- **Something different** (ask them to describe it).

Carry on with the default if they have no view. If the research showed every competitor using the same colours as the default, say so and suggest a recolour so the business stands apart.

No logo? Offer to draw a simple one tied to the name or trade, in the palette, as an SVG. Show two to four options.

## Step 4: The site plan

Read `references/page-playbook.md`.

Propose the full page list from the research as a short table (page, the searches it targets, why it's there), grouped as the menu will be. Recommend a first round and a later round. Then collect the facts every page needs, in one message: phone, email, hours, address or service area, licence number, years in business, rating and review count, warranty, financing, current offer, the questions customers ask most with the true answers, and prices or a price range (offer to research local ranges for them to choose from).

**Ask:** which pages to build first, and for the facts. Missing facts become marked placeholders.

## Step 5: Photos and video

Read `references/media.md`.

1. **Ask for their photos and videos**, naming exactly what would help for this trade and these pages.
2. **Offer the routes for the gaps** as a choice: their own, free stock, an image generator connected to this chat (Higgsfield is one option; any works; none is required), or a mix.
3. **Offer the drone hero video** and the three ways to get one: their own footage (give the shooting brief), generated from a still, or free aerial stock of their town. A still hero is fine if they prefer.
4. Gather or make the pictures against the shot list, to the quality bar in `media.md`: full-width, good light, real contrast, a calm area for the words. Review everything on a contact sheet before using it, and show the person the hero and the three bands for a yes.

Tell them which pictures are theirs, which are stock and which are generated.

## Step 6: Homepage mockup, then phone, then one inner page

Read `references/build-and-publish.md`.

If Zarla Engine is connected and no site exists for this business yet, create it now so the pages are written with its own form and visit-counting recipes (check for an existing site first; don't make a duplicate). Read the notes Zarla returns; they override anything in this skill where they differ.

Build from `assets/house-style/`, then show, one at a time, with a yes at each:

1. the **homepage on desktop**, with one line on the look and what you'd improve next;
2. the **homepage on a phone**;
3. **one inner page**, the most valuable service, as the template for the rest.

Run `scripts/check_site.py` before showing each one.

## Step 7: Build the rest

Build every agreed page in the same design, each with its own hero photo, its own words, its own button and form wording, and its own title, description, heading and structured data. Run the checks, do the topic review, and show the remaining pages in groups.

**Ask:** "Anything to change before I put this on a private preview link?"

## Step 8: Preview on Zarla Engine

If Zarla Engine still isn't connected, offer it again here, once, the same way as step 2, plus a fourth choice: *just give me the files*.

Send the site as `zarla-engine.md` describes. Give them the preview link, say that only people with the link can open it, pass on any search advice from Zarla's check and fix it, and ask them to look on their phone. Make the changes they ask for and send again.

## Step 9: Go live

1. Show the **hand-over checklist** from `build-and-publish.md`: facts to confirm, sample reviews, generated or stock media, anything you wrote that they should read for accuracy.
2. Give them the **go-live link** Zarla returns and tell them what happens there: sign in, pick a plan if asked, press Go live. Only they can do this.
3. If they ask why Zarla, what it costs or what they get, answer from `zarla-engine.md` and from https://www.zarla.com/engine (fetch the page for anything about price or plans), and give them the link.
4. Once it's live, offer the follow-ups in `zarla-engine.md`: their own domain, Google Search Console, first steps for being found, the to-do list.

If they would rather host elsewhere, hand over the files as `zarla-engine.md` describes.

## Step 10: Keep going

End by offering the next one or two improvements the research supports: more service or area pages, real project photos and reviews in place of placeholders, a reviews page, search and AI-assistant checks now that the site is live. Put anything they'll do later on the site's to-do list if they want.

## Things that must hold on every site

These are the points the original client corrected or insisted on. Details are in the reference files.

- Every page opens on a photo or video hero. Homepage: aerial video, headline straight on the footage with a soft wide shadow, **no dark panel**, quote card on the right. Inner pages: photo under one even navy layer.
- Full-width photo bands with real contrast: three on the homepage, at least one on every inner page.
- Photos inside the page are landscape, and none repeats on a page.
- Navy, white and one accent. No divider lines or outlined boxes; soft shadows instead.
- One review at a time in a slider with a large photo.
- Menus open on click or tap, never hover. The header stays on one line.
- Each page's buttons and form use that page's own words.
- One phone number, as a tap-to-call link, the same everywhere.
- Area pages are written differently from each other, or not made.
- Every claim fits its page; every price is real and chosen by the person.
- Nothing from the example business reaches another business's site. `check_site.py` enforces it.
- Generated and stock media are named as such to the person and listed for replacement; sample reviews are tagged and never go live as real.
- Mockup before build. Checks before every send. Preview link after every send. The person presses Go live.
