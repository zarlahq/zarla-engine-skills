# Mockups: bringing designs in and sending them out

Contents: 1. Where the designer sees them · 2. From Figma · 3. From an image · 4. From inspiration · 5. What makes a mockup ready · 6. One mockup link · 7. A changed round

## 1. Where the designer sees them

They need to see each design before the client does.

- **Claude, with a design canvas:** make one canvas for the client. Give each design its own page on it, named "Home page design 1" and so on, holding a desktop artboard (about 1440 wide) and a phone artboard (390 wide). Read the canvas type's own instructions first. An artboard can be limited in height; if a page is longer, carry on in a second artboard titled "(continued)" instead of cutting it off.
- **No canvas (ChatGPT, for example):** use whatever live preview the app has, one for each design. If there's none, build the page as a file they can open.

The canvas is theirs to edit. Always read its current version before you change something, and work from that. Restoring words they deleted by hand is the quickest way to lose their trust.

Build so the design can become a real page later: real text, links and buttons, one set of styles, and a phone layout that rearranges the page and doesn't just shrink it.

Leave room at the top. On the client's link, Zarla's mockup bar and a strip under it sit above the page (a little over 100 pixels on a computer; Zarla's steps give the sizes), so a sticky header has to start below them. Use fonts you can save into the site's folder. If you can't get a font's files, use one every device has and say so.

## 2. From Figma

1. Load any skill the Figma connector tells you to read before getting a design. Ask for the frame links (desktop, and phone if there is one).
2. Get the design's details and its picture. If the answer is only an outline, get the sections one by one.
3. Build it, using the picture as the target. Swap placeholder photos for the client's.
4. Put your version beside the picture and compare: spacing, sizes, line breaks, colors.
5. If there's no phone frame, design the phone layout in the same style and say that you did.

## 3. From an image

Works the same way, but an image hides things. Ask for the fonts by name, and about anything that moves or changes. Read colors from the image itself. If you can't name a font, ask; don't settle for a lookalike without saying so.

## 4. From inspiration

Ask what they like about each site: the layout, type, photos, movement or mood. Then look at the sites yourself if you can open them. If you can't, go by their description and say so.

- Take the direction and nothing else. No words, pictures, logos, icons or code from those sites, and nothing that could be mistaken for one of them.
- Tie the design to this client: their photos lead, and their brand colors and dislikes from the brief decide the rest.
- Write from the client's own words. Designers notice generic marketing lines at once. Short and plain, in the client's voice, beats clever.
- Say in one line what look you went for, so they can steer it. Expect several rounds, and change what they asked for without redesigning the rest.

## 5. What makes a mockup ready

Look at it on desktop and phone before you say it's done:

- No text cut off, overlapping, or left with a single word on its last line in a headline.
- No sideways scrolling at 360, 390, 768, 1024, 1440 and 1920 wide.
- Every photo loads, isn't stretched, and keeps its subject in view at each width.
- The phone menu opens and closes. Sliders move with their arrows and don't start by themselves unless asked.
- Text is easy to read against what's behind it (4.5 to 1 for normal text).
- Every fact matches the brief.

## 6. One mockup link

All options go on **one** new Zarla site. Never use a site that's live.

1. `create_uploaded_site` with the client's business name. Keep the `site_id` for the whole project. Its answer carries `mockups`: the bar to put on each page, and the steps. Follow those; they're more current than this page.
2. Make each design a plain web page: option 1 is `index.html`, then `option-2.html`, `option-3.html`.
   - Turn canvas or app code into ordinary HTML, CSS and a little script.
   - Save the photos and fonts in the site's folder, so nothing loads from another website. Shrink photos to about 1800 wide or less and save them as WebP. Full-size camera photos make the client's first impression a slow one.
   - Give each page its own title: the business's name and the option (for a design sent alone, the business's name and "home page design").
   - Point each option's own logo and menu at that option's page or its sections. A link to `/` lands on option 1.
3. Put Zarla's mockup bar on every page, exactly as given, changing only the count and the arrows. Zarla reads which option a page is from that count, so keep its form (`1 of 3`, `2 of 3`, `3 of 3`) and leave the bar's class as written. For a single design, leave out the switcher part and keep the word MOCKUP. A page's own sticky header has to start below the bar and the strip Zarla adds under it (Zarla's steps give its height).
4. Leave out the real form code and anything else meant for the finished site. Keep the form's look, but give it no `action` and none of Zarla's fields, so it sends nothing.
5. Run `python3 scripts/check_site.py FOLDER --mockup` and fix what it finds. Then open the pages and go through part 5 once more.
6. Send it: zip the folder's contents with `index.html` at the top of the zip, then `request_site_upload`, put the zip at the address it gives with exactly the headers it gives, then `finalize_site_upload`. For a small site with no photos, `send_site_files` does it in one call. If the app offers `send_site_zip` (ChatGPT may), hand it the zip as a file instead.
7. The answer is **passed**, **refused** (fix what it lists and send again) or **held** (a person at Zarla will look; tell the designer).
8. Open the preview link and check that the bar and its tools show and cover nothing important. Don't press Comment, Choose or Approve: those are the client's, and a test click would be recorded as real feedback. The tools are drawn by a script, so if you can't open pages the way a browser does, ask the designer to open the link and say what they see, with the same warning.

Don't give out the go-live page with mockups.

## 7. A changed round

Same site, same link. The new version replaces what the client sees.

- Send the chosen design alone as `index.html`, with the bar but without its switcher. Take the other options out of the folder. They stay on the designer's canvas.
- Check that the old options really leave the site. A new zip of the whole site leaves out whatever isn't in it. A send of only the changed files (`send_site_files` with `base_upload_id`) keeps every other file, so name `option-2.html` and the rest in `remove_paths`. An option left behind still shows to the client as an option.
- Read the designer's canvas and `get_design_feedback` again just before sending, in case either has changed.
- For extra pages, send each one with the bar, linked to each other through their own menus, so the client can comment on every page.
- After it passes, mark only the comments you dealt with as done.
