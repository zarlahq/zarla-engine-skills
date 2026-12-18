# The 14 tools and the full run

Contents: the chain · questions and limits · choosing the searches · 1 What customers search for · 2 Who ranks · 3 Authority · 4 Backlink finder · 5 Check the links · 6 Who AI assistants name · 7 Where to be listed · 8 Compare your page · 9 Improve that page · 10 Missing services and new pages · 11 Audit · 12 Fixes · 13 Preview and go live · 14 Search Console · The full run

## The chain: what each tool passes on

Each tool uses what the one before it found. Carry the service, the rivals and the numbered gaps forward, rather than running each tool on a fresh search.

| Tool | Passes on |
|---|---|
| 1 What customers search for | The list to choose one service from |
| 2 Who ranks above you | The local rivals, and the pages above ours |
| 3 Website authority | How far behind on links we are, beside each rival's place |
| 4 Backlink finder | The rivals' links, sorted |
| 5 Check the links | The pages to open, and what to check on each |
| 6 Who AI assistants name | The sites the assistants cited: more places to be listed |
| 7 Where to be listed | The listings to set up, in order |
| 8 Compare your page | Numbered gaps, what to keep, and the questions for the owner |
| 9 Improve that page | A mockup with the same numbers, built on the owner's facts |
| 10 Missing services and new pages | The next services to work on: back to tool 2 for each |
| 11 Technical SEO audit | Numbered findings across the whole site |
| 12 Fix the audit findings | The approved fixes, before and after |
| 13 Preview and go live | The sent copy, which the next change builds on |
| 14 Google Search Console | Real clicks and positions to compare later |

Tools 1 to 10 follow one service at a time. Tools 11 and 12 cover the whole site, so they normally come once the first service is on the preview. Tool 13 comes after each approved page or set of fixes, and tool 14 once the site is live.

## Zarla questions and limits

Tools 1 to 4, 6, 7 and 10 use the site's monthly search questions. The rest use none.

| Tool | Zarla call | Uses |
|---|---|---|
| 1 | `check_search_numbers` | 1 for up to 10 searches: put them all in one call |
| 2 | `check_search_ranking` | 1 for each search |
| 3 | `check_website_authority_score` | 1 for each set of up to 6 websites, or each search |
| 4 | `find_linking_websites` | 1 for each search |
| 6 | `ask_ai_assistants` | 1 for each question |
| 7 | `find_places_to_be_listed` | 1 for each search |
| 10 | `check_search_numbers` | 1 for a fresh set of up to 10 services |

- Check `get_search_overview` first. It shows what is left and any saved answer. A recent saved answer can be used again for free: give its date. The same question asked again within a day is free too.
- Never put today's date on an older number. If the person asks you not to mention dates, leave the date off rather than change it.
- Link lookups and search-number lookups also have a small limit of their own each month. If one is reached, report what the tool says and carry on with something else.
- When a person picks tools, say how many questions the pick will use. Beyond that, ask before using more.
- Use the same place in every call, so results can be compared. Always pass `country`. One area: add `town`, plus `region` if the name is shared. Whole state: add `region` and no town. Whole country or online: country alone. Read the place back from the answer, and if the tool offers a list of places, choose the one that matches the business or ask.
- The calls describe their own current rules. If they differ from this file, follow the calls.

## Choosing the searches

Use the words a customer types, such as "emergency plumber", not the trade's own terms. For search numbers (tools 1 and 10), pass services plain, without the town. For ranking and link searches, the words may carry the town as a customer would type it, or not: choose one form and keep to it, and pass the place either way. Tool 1 shows which wording is searched most, which is why it comes first. A search with few or no monthly numbers is a weak one to judge the business by.

## 1. What customers search for

*Typical ask:* "What do people in [town] actually search for when they need a [trade]?"

Pass ten searches in one call, mixing two kinds:
- **Ways of finding a business:** "[trade]s near me", "[trade] [town]", "[trade] company [town]".
- **The main services,** from the site's menu and what the person told you, as plain services without the town's name. Add close wordings customers use, such as "roof cleaning" beside "moss removal".

Then, for each search, name our best page for it. Check this by reading the pages, because the tool reads only titles and file names, and its match can be wrong as well as incomplete. Searches for finding a business belong to the home page. Check too whether the page's visible words use the winning wording, not only its title.

Finish by choosing the service to work on first. Choose by demand, by whether the business really does that work, and by how ready to buy those searchers are: someone with a problem to fix today is worth more than someone comparing materials. If you don't know whether the business does the work, ask. In the full run, take the sensible reading and say so.

Searches are not visits or customers. *Report:* `bars` by monthly searches, then where to focus first.

## 2. Who ranks above you

*Typical ask:* "Who are my competitors for [service], searched from [town], and where do we stand?"

Run `check_search_ranking` for the chosen service, not only for the business's main search. A second search, for the next-best wording or service, needs the person's yes. Report:
- where the site is, or that it isn't in the first 30. If some results couldn't be read, say how many, since ours could be one of them
- **the local rivals:** businesses that do this work here, in the results, on the map or both. These are the names the next tools use
- **everything else above us:** guides, articles, lists of businesses, videos and sites that sell leads. They rank above us, but they aren't rivals. Say that this split is your reading of their titles
- who leads the map, kept apart from the results because they are different lists
- what our own page for this service already has, in a line or two. The full comparison is tool 8

If the answer says Google's AI answer is still being read, ask the same search again after a minute. It is counted once.

Places move from one look to the next. Say "about" and give the date. *Report:* `rank` for the local rivals, `rank` for the top of the map, then a third `rank` for what else sits above us.

## 3. Website authority

*Typical ask:* "Why are those two companies ranking ahead of us? Compare our website's authority with theirs."

Pass `websites`: this site and the local rivals from tool 2, up to six in all. Run it on a search only when tool 2 hasn't been run and the person doesn't want it first: ask which service if none has been chosen, and leave the list of places out of the report, saying why. Give the score first and the number of linking sites as a detail.

Set each score beside that site's ranking place from tool 2. If a higher score ranks lower, say so, and look for the reason on the pages: links explain part of a gap, never all of it. Before saying that a rival has no page for a service, look through its menu or search its site for one. A home page alone isn't enough to say so.

Say each time that the score measures links only, isn't Google's, and can only be compared within one answer. "No links found yet" means no record, so write that, not zero. *Report:* `bars` with `max` 100 and this site marked `us`, then `rank` with each rival's place.

## 4. Backlink finder

*Typical ask:* "Who links to the businesses above us? Which of those links could we realistically get?"

Run `find_linking_websites` for the chosen service, with the same words and place as tool 2. It reads the first few businesses' own sites that rank above this one, and says which. Match those names to the rivals from tool 2, and say plainly if a rival you named isn't among them. A rival that is only on the map is never read. Work with the businesses it did read: they rank for this search too. Lookups are limited each month, so don't spend another one trying to reach a single rival.

**Read before you sort.** Open the linking page Zarla gives for each website, the highest-scored ten at least, then sort into three groups, and say the sorting is your reading:
- **Go for:** you read the page, and the business could honestly be there too. Look for directories with a free basic listing, awards and contests the business could enter, makers' "find a contractor" pages, suppliers, and local or trade groups. Several links can come from one source, such as a contest win that two sites wrote about, so say when one piece of work could earn more than one.
- **Look first:** could be real, but something needs checking that only the person can decide or that you couldn't see. Every website you couldn't open goes here, marked "not opened". A trade group with dues goes here too: worth joining only for the membership, never for the link.
- **Skip:** the page shows a reason. It charges for the link, asks for a link or badge back, belongs to another country or trade, or lists businesses that don't look real.

Sort on what Zarla's answer says about a website and on what you read on its page. Don't sort a website by its name alone: a row that Zarla doesn't describe, and that you haven't opened, says nothing for or against it.

Put websites that link to several rivals first. Say how many linking websites are named out of the total Zarla counts. A website that links to a rival hasn't agreed to link to this business, and a link doesn't promise a higher place. *Report:* "N links. Go after N" as the headline, then one `rank` section for each group, with each website's authority score as the number.

## 5. Check the links

*Typical asks:* "Show me the pages for the ones you recommend." "Show me the ones I need to look at first."

This is two short answers, given when asked or straight after tool 4 in the full run. Use the exact page addresses from Zarla's answer, and say which ones you couldn't open.

1. **The go-for pages.** For each: the link, and one line on what to look for, so the person can check it alone. For example, the rival's entry and its link to their website, or how to enter or ask to be listed.
2. **The look-first pages.** For each: the link, and the one thing to check. Use web search and page fetches to read its home page and its add-a-listing page. Don't sign up or submit anything. Check:
   - Is it real, with real businesses and a way to contact the people behind it?
   - Is the basic listing free? Look for a price, a trial, or a card asked for at sign-up.
   - Does it require a link or badge back? That is a link swap: skip the badge, or the site.
   - Is it safe to visit? Look for wrong-address redirects, fake virus warnings, forced downloads, or reports of scams.

End with the quick test for saying no: it charges for the link, wants a link or badge in return, or lists businesses that don't look real.

Give each look-first site a verdict ("join", "join, no extras" or "skip"), one reason, and the link to the right page. If a page couldn't be read, mark it "not opened". This is a look at public pages, not a security scan. *Report:* `rank` with a `label` for each verdict, or `findings`.

## 6. Who AI assistants name

*Typical ask:* "If someone asks ChatGPT or Google's AI for a [trade] in [town], who do they name, and which sites do they cite?"

Write one question the way a customer would ask it, with the town in it and without the business's name, such as "Who is the best dentist in Leeds?" Pass the business name and phone. The answer takes a minute or two: call again with exactly the same words to read it.

Show the two assistants side by side: every business each named, and every site each cited. Mark the ones that appear in both, because those cited sites are the best places to be listed, and tool 7 uses them. Being named isn't a ranking or a recommendation, and answers change from one person to the next: say who was named, never that an assistant recommends a business or doesn't. *Report:* `columns` for names, then `columns` for sources.

## 7. Where to be listed

*Typical ask:* "Where should my business be listed?"

Run tool 6 first if both are wanted, because this one also uses the sites that AI assistants cited: it reads the saved answer by itself. Pass the business's main search, the top "find a business" wording from tool 1, with the same place. Give the list in the tool's order. Start with the basics that fit the business, such as Google Business Profile, Apple Maps and Bing Places. A business that only sells online can't have a map listing.

Give the person one block to copy: exact name, phone, address or area served, hours and website, matching the site word for word. Offer once to put the first three on the site's to-do list with `add_task`. In the full run, leave that offer for the report. *Report:* a `rank` list in the tool's order, with a line on why each matters.

## 8. Compare your page with the pages above you

*Typical ask:* "I want to improve my [service] page to compete with the sites ranking above me. What do they have that my page doesn't?"

No Zarla questions. Read the service pages of the sites from tool 2, and the person's own page. Zarla gives front addresses, so find each site's page for this service. If you can't find the exact one that ranks, read the closest and say so. If none of their pages can be read, say so and ask the person to name or paste them: never compare from memory.

List what they answer and ours doesn't, most important first, at most eight, each with who covers it. Look for: local proof, how the job goes, time, lifespan, types and options, weather or other local conditions, comparison with the alternative, upkeep, warranty, and questions answered. Then say what our page does better and should keep, and any line of ours that a rival's page calls into question.

Finish with the facts you need from the owner, one question for each gap that needs one. Take ideas about what to cover, never words, pictures or figures. Length isn't the goal: answers are.

If the service has no page yet, there is nothing of ours to compare. List what the leading pages cover, and the owner's questions, and go to tool 9.

*Report:* a `rank` list of the numbered gaps with who covers each, then the person's live page with the same numbers marked on it (`mark_page.py`, giving each note its gap number as `n`). A gap is something the page lacks, so point its note at the heading or section it would sit under. A comparison with no numbers in it still gets a report.

## 9. Improve that page

*Typical ask:* "Here's what the owner told me: [materials and options, steps and timing, warranty, finished jobs]."

Nothing is written until the owner's facts arrive. Then follow "Writing a new or better page" in `changing-the-site.md` and show the page as a marked-up mockup in the chat, labeled as a mockup that hasn't been uploaded.

- **Keep the gap numbers.** Gap 3 from tool 8 is change 3 here. New changes continue from the next number.
- **Check every figure on the page against the owner's words.** Take out any detail you filled in by assumption.
- **Look at the photos before using them.** If none shows the real job, use the closest, label it on the page as a similar one, tell the person, and ask for real ones.
- **List the general advice you added,** so the owner can confirm it, and anything already on the page that the new facts call into question.

Change it until the person is happy. Then ask whether to send it to the preview now or wait for the owner to confirm the added advice and send real photos. A yes to the mockup is not a yes to uploading it.

## 10. Missing services and new pages

*Typical ask:* "Besides the [service] page, what other services do people in [town] search for the most, and which ones don't we have pages for yet?"

This normally comes after the first page is on the preview, and it starts the next round.

1. **Find the gaps.** Run `check_search_numbers` on a fresh set of ten services, not the ones already checked. Search the text of every page on the site for each one, because the tool's match reads only titles and file names. Sort each service into: no page and not offered, only mentioned, a section on another page, partly covered, has a page.
2. **Recommend.** Put first what the business already offers. Improving a page that already covers a service is often better than adding one that competes with it, so say for each whether it would be a new page or a better version of an existing one, and why. For services the site doesn't mention, ask whether they do the work. Leave out the ones too small to matter, and say so.
3. **Carry on.** For each service the person chooses, go back to tool 2 and follow the chain again: who ranks, then authority and links if the rivals are new ones, the rivals' pages, the owner's facts, a mockup, then the preview. Send only approved pages, with the menu and internal links they need, and list those links.

*Report:* `bars` by monthly searches, with the services that have no page of their own in the second color, then a `rank` list of what to build, in order.

## 11. Technical SEO audit

*Typical ask:* "Run a full technical SEO audit. What needs fixing?"

It covers the whole site, so it normally comes once the first service is on the preview, or whenever the person asks for it. Use both checks, because each sees things the other can't:
1. `check_page_readiness`, then go through its `check_these_yourself` list.
2. Your own crawl of the newest files (how to get them: `changing-the-site.md`):

```bash
python3 scripts/audit_site.py SITE_FOLDER --json audit.json
python3 scripts/check_phone.py SITE_FOLDER --shots phone
```

Then **open the pages and look**, on a phone and a computer. Scripts miss what a person sees at once: a heading whose words run together, old wording that contradicts a newer page, a placeholder phone number, text over a busy photo, a table cut off on phones. For a live site, also check that `/robots.txt` and `/sitemap.xml` load and list the pages.

Check each script finding on the page before reporting it. Length limits for titles are guides, a carousel is meant to scroll sideways, and small links inside a sentence are fine.

Report findings numbered, most important first, in two groups: what only the person or owner can do, and what you can fix. Each gets the page, what is wrong, why it matters, and the fix. Finish with what passed, and say what you couldn't check. *Report:* `findings` with screenshots, then a dark `text` section for what passed.

## 12. Fix the audit findings

Only after the person has seen the audit and said which numbers to fix. If there is no audit yet, run tool 11 and report it first. Ask for any missing facts in the same message as the approval.

Then follow `changing-the-site.md`: make the approved fixes and nothing else, send them to the preview, and show `changes`, before and after, with the audit's numbers. List what was left alone. If fixing one thing would mean changing something they didn't approve, ask.

## 13. Preview and go live

*Typical ask:* "Looks good, send it to Zarla."

Comes after each approved page or set of fixes, not once at the end. Send only approved fixes and approved pages. Follow "Send to the preview" and "Go live" in `changing-the-site.md`. Keep the copy you sent as the starting point for the next change.

## 14. Google Search Console

Call `get_google_search_summary`.
- **Not connected:** the site must be live first. Give the person the page address from the answer, and say that an owner signs in there with the Google account that should own the numbers. For a client's site, suggest the client's account. Zarla sends the sitemap itself. If a permanent domain is coming soon, suggest connecting that first. If they say no, leave it.
- **Connected:** report clicks, times shown and average position against the 28 days before, with `get_google_searches` and `get_google_pages`. Say which day the numbers run to. A new site can show nothing for a while.

Keep the first ranking result as the starting point, so later checks have something to compare with. *Report:* `stats` for clicks, times shown and average position, then a `table` of the top searches and pages.

## The full run

It follows the chain for one service, then turns to the rest of the site. The research is read-only: it changes no site files and sends nothing.

Before it starts, settle the business details, the reports choice and the folder if they want them saved, and say what it uses: **about 6 Zarla questions** for the first service, 1 more for the missing-services check, and up to 3 for each further service (ranking, authority and links).

If fewer are left, say so up front, use them in this order, and reuse saved answers: search numbers, ranking, backlinks, AI, listings, authority.

### Round one: no input needed

1. **Search demand** (tool 1). Choose the service from the result, and say which and why.
2. **Who ranks** (tool 2) for that service. Note the local rivals and the pages above ours.
3. **Authority** (tool 3) for this site and those rivals.
4. **Backlinks** (tool 4) for the same service. One lookup only.
5. **Check the links** (tool 5): list the go-for pages with what to look for, and check the look-first ones, the best 10 at most.
6. **AI** (tool 6). Carry on with other work while the answer is prepared.
7. **Where to be listed** (tool 7).
8. **Page comparison** (tool 8), for the chosen service.

With "one for each part", send each report as it is finished. If a step fails, note it and go on to the next.

### The report

Finish round one with one message:
- the bold one-line result
- where the business stands for this service: ranking, authority, links, AI
- **Your turn:** at most five jobs only they can do, in order, each with its link, such as Google Business Profile, the first three listings, the links to go for
- **What your page is missing:** the numbered gaps from tool 8
- **What I need from the owner:** the questions, in one list
- anything assumed or not checked, and Zarla questions used and left

Say plainly that nothing on the site has changed. The owner's facts are the first thing the full run needs from a person.

### After the facts arrive

1. **The page** (tool 9): build the mockup with the gap numbers, and show it in the chat.
2. **The preview** (tool 13): after a yes, send it, check it, and give the preview link with what to look at first. Going live is theirs.
3. **The rest of the site:** missing services (tool 10, steps 1 and 2), then the audit (tool 11). Report both, then ask two things: which pages to mock up, and which fixes to make. These two need nothing from the owner. So if the person says they are going off to get the facts, offer in that reply to run both in the meantime.
4. **Approved fixes** (tools 12 and 13) and **approved pages** (tool 10, step 3), one service at a time, each built on the copy last sent.
5. **Search Console** (tool 14): say whether it is connected.

If they approve nothing, leave the site as it is and don't press. The report still stands by itself.

Offer once to repeat the ranking check on a schedule, if the session can do that, so progress can be compared.
