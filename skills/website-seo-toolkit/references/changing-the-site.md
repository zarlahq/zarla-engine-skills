# Changing the site

"Get the current files" is also for the audit, which only reads them. Everything after it waits until the person has seen the findings and approved specific fixes or pages. Two separate approvals apply: fixes, before you make them, and mockups, before you upload them.

Contents: get the files · fixing · writing pages · internal links · send to the preview · go live

## Get the current files

Always work from the newest version that passed, even if you sent one earlier: someone else may have sent one since. `get_site_status` gives its id.

1. Call `get_site_files` and follow `continue_with` until it is complete. If it says Zarla keeps the site's source, change that instead (`get_site_source`).
2. Pictures, fonts and video are listed, not included. Fetch the ones you need from the same path at the preview link. Never fetch a page that way to send back: Zarla adds a badge as it serves it. A page fetched from the preview is fine for *viewing*, such as a marked-up copy, once the badge is taken out and its size matches Zarla's list.
3. Keep an untouched copy of the folder for before and after views.
4. Once a version has been sent and has passed, that sent copy is the new starting point. Build the next page or fix on it, not on the older one.

Read the notes that come with `get_site_status` before changing pages. They hold the current rules for forms, visit counting, thank-you pages, structured data, file types and sizes, and they can change. Follow them over this file.

## Fixing

- Fix the cause once. One shared style usually fixes the same fault on every page.
- Make only the fixes the person approved, and change only what each one covers. Offer other improvements, don't slip them in.
- Ask for facts you need, such as opening hours, then use them word for word everywhere: page, footer and structured data.
- Titles: service and town first, business name last, up to about 60 characters. Descriptions: one or two plain sentences, up to about 155. No two pages share either.
- One main heading per page, naming the service and place in natural words.
- Structured data may only say what the page shows. FAQ data must match the visible questions and answers exactly.
- Heavy video: keep the desktop clip, and add a smaller clip for phones plus a still picture. Check the new file is really smaller. Give a changed clip a new file name, or visitors can keep seeing the old one.
- Don't remove or hide anything the person wants to keep. If they say to leave a finding, leave it and don't raise it again.

## Writing a new or better page

A mockup is a copy in the chat. Keep it in its own folder, apart from anything being sent, until the person approves uploading it.

Get the facts first. If the page was compared with the pages above it (tool 8), ask the questions that comparison ended with. Otherwise ask, in one message: what exactly do you offer and do you do it on its own; materials, sizes or options; how long it takes; warranty; what customers ask most. Use their answers and what is already on the site. Mark any general guidance you add (such as "when to choose the larger size") and ask them to confirm it.

Before showing the page, check every figure on it against the owner's words, and take out any detail you filled in by assumption.

Then:
1. Copy the site's own design: same header, footer, form, section styles and type. It should look as if it had always been there.
2. Cover what it is, the options, how the job goes, answers to the real questions, and a clear next step. Write for customers. Don't repeat the search phrase over and over.
3. Don't make copies of one page with only the town changed.
4. For pictures, use the business's own first, and look at them before using them. If none shows the job the page describes, use the closest, label it on the page as a similar one, tell the person, and ask for real ones. Otherwise follow the photo steps in Zarla's notes. Made images need the person's yes when they cost credits, must match the site's style, and must never be presented as the business's real work.
5. Add the page to the menu and footer, and give it its own form name settings as the notes describe.
6. Show each page in the chat as a marked-up mockup with the status "Mockup only, not uploaded." Keep the numbers from the comparison, so gap 3 is change 3, and number any further changes after them. Once they have reviewed them, offer to upload all or some to the preview. Wait for that yes.

## Internal links

A new page needs links from related pages. Put them where a reader would want them: in a sentence about that service, or a related-services card. Keep them out of bulleted and numbered lists unless the other items are links too, because a single linked item looks out of place. A few good links are enough. List every link you add, with its page and wording, so the person can refuse any.

## Send to the preview

1. Check that everything in the folder was approved: compare it with the untouched copy, and take out any change that wasn't.
2. Run `scripts/audit_site.py` and `scripts/check_phone.py` on the untouched copy and on the changed folder. Fix only what the change added. Older faults wait for the audit and the person's yes.
3. Check that the newest version is still the one you started from.
4. Send it: changed text files with `send_site_files` and `base_upload_id`, or a zip of the whole site, pictures included, with `request_site_upload` then `finalize_site_upload`. Use the link, method and headers exactly as given. When every file of the site is in hand, one zip is easier than sending a long page as text: make it with `zip -rD`, so folders aren't added as entries, and check that its file count matches Zarla's.
5. If it is refused, fix what it says and send again. Report anything under `search_advice`.
6. Run `scripts/check_preview.py SITE_FOLDER PREVIEW_LINK`, where the network allows it, to confirm the preview shows what you sent. Otherwise say that you couldn't.

Anyone with the preview link can open it, so tell the person to share it with care.

## Go live

Only the signed-in owner can do this. Give them the `go_live_page` address with a short list of what to look at first, such as a video on a real phone or the form. Afterwards, `get_site_status` shows whether the live version is the one you sent.

A permanent domain matters for search, because links and history build up on one address. If the site has none, say so once and give `own_domain_page`. Don't say what a domain costs or whether a name is free.
