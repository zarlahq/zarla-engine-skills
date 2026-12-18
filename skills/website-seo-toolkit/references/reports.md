# Visual reports and saving

Contents: choosing what to make · report JSON · marked-up pages · screenshots · look before sending · saving

Make these only if the person said yes to visuals. If they chose one summary at the end, collect the numbers as you go and make one report. If they said no, put the same facts in the answer itself, in a small table where that helps.

## Which kind

| The answer is about | Make |
|---|---|
| Scores, positions, counts, lists | A visual report: `scripts/make_report.py` |
| A comparison with no numbers, such as what the pages above ours cover | A visual report too: a `rank` list of the numbered points, with who covers each |
| Audit findings across pages | A visual report with a `findings` section and screenshots |
| Changes across pages | A visual report with a `changes` section, before and after |
| One whole page, such as a new page or the home page | A marked-up copy: `scripts/mark_page.py` |

Scripts build self-contained HTML files. Show them in the side panel (with `SendUserFile` and `display: render`, where that exists). Name each file for what it shows and the business or search, such as `Who ranks - dentist leeds.html`, using only letters, numbers, spaces, dots, dashes and underscores.

## Report JSON

```bash
python3 scripts/make_report.py report.json "Who ranks - dentist leeds.html" --shots shots
```

Write the report like a poster: the headline is the finding ("Nobody on the map links to you yet"), not a topic ("Backlink analysis"). Each section makes one point, its heading states it, and words stay few.

The page always has the same shape: a dark title block with the finding as a big headline, then sections that alternate white and pale gray, then the source in a small footer. The script does the alternating. You choose the sections and their order.

```json
{
 "title": "Who ranks for dentist leeds",
 "kicker": "Google results from Leeds",
 "headline": "You aren't in the first 30 yet",
 "intro": "Three clinics lead the map.",
 "accent": "#0b7a75", "dark": "#12302f",
 "footer": "Zarla Engine, \"dentist leeds\" from Leeds, 15 December 2026. One look: places can move.",
 "sections": [ ]
}
```

Take `accent` and `dark` from the business's own site, so reports look like theirs: in its styles, the button color and the header or footer background are the usual two. Give each as a plain color such as `#1b2139`. If you can't tell, leave them out and the usual colors are used. `title` is the name on the browser tab, not words on the page; `lang` sets the page's language if it isn't English. `dark` sits behind white text and colors the headings, so pick a deep color. `accent` colors the bars and the labels. The footer is required: say where the numbers came from, the search, the place, and anything a reader could take wrongly. Put a date in it only for numbers checked that day. For a saved answer, give the day it was saved.

Section types. Each also takes `heading`, `note` and `"dark": true`.

| type | For | Content |
|---|---|---|
| `bars` | Comparing one number | `max` (100 for scores), `items`: `{"label","value","text","tag","navy":true,"us":true}`. The number sits right after its bar and `text` goes under it in gray. `navy` draws the bar in the dark color, for the group that needs attention, and `tag` puts a few words beside the number, such as "no page of its own" (on a phone it drops under the bar). `max` can be left out: the longest bar is then the largest value. `us` underlines this business. `"value": null` draws a dashed box with `text` inside it, such as "No links found yet", so nothing can be read as a value; `sub` adds a gray line under the box |
| `rank` | A list: who is first, websites with their scores, numbered gaps, an order to do things in | `items`: `{"title","text","n","label"}`. `n` is the big number at the left: it counts 1, 2, 3 unless you give one, such as a score or a place, and `"n": ""` leaves it out. `label` is one to three words at the right, such as "go for", "look first" or "skip" ("skip" shows in gray). On a phone it sits under the title |
| `stats` | One to three big numbers | `items`: `{"value","label"}` |
| `columns` | Two or more lists side by side | `columns`: `{"name","items":[],"bold":[]}`; bold the names that appear in both. An item can also be `{"title","text","bold":true}`, for a name with a line under it; `bold` underlines it |
| `table` | Several facts for each row | `head`, `rows` |
| `findings` | Audit results, numbered | `items`: `{"title","where","text","image","x","y","n"}`; `x` and `y` place the callout on the image, in percent. `image` is optional, and `alt` describes it |
| `changes` | Before and after, numbered | `items`: `{"title","where","text","before","after","images":true,"n"}`; leave `images` out to compare words |
| `text` | Short paragraphs, such as what passed | `paragraphs` |

Use only numbers a tool gave. Never put two different measures on one set of bars. If a list is too long to show whole, say how many are left out. When a list is sorted by your own reading, such as go for, look first and skip, say so in the footer.

Numbers run on across `findings` and `changes`. Set `n` to keep the audit's numbers in a later fixes report.

## Marked-up pages

```bash
python3 scripts/mark_page.py SITE_FOLDER /about notes.json "About - marked up.html" --shots shots
```

```json
{"label": "Updated page: About.", "status": "Mockup only, not uploaded.", "search_preview": true,
 "notes": [{"selector": "#pv-google", "text": "Search title now names the service and town"},
           {"selector": ".hero h1", "text": "Main heading now matches it"}]}
```

Notes count 1, 2, 3 unless you give a note its own `"n"`. Use `n` to keep numbers from an earlier list: gap 5 stays 5 even when gaps 2 to 4 aren't marked on this page. For something the page lacks, point the note at the heading or section it would sit under.

Each selector should match one visible element, best a heading, so the callout sits beside the change. Use an empty `notes` list to show a page as it is. The script says which callouts found no match, and when a video was replaced by its still picture.

If the page uses Google Fonts, the script downloads the same open fonts with `npm` so the copy looks right. Without `npm` or a network it says so, and a fallback font shows instead.

## Screenshots for findings and changes

```bash
python3 scripts/take_shots.py SITE_FOLDER jobs.json shots
```

```json
[{"name": "offer", "page": "/financing", "selector": ".offer", "width": 390, "height": 420}]
```

It prints `x` and `y` for the callout. For before and after, run the same jobs on both copies of the site into two folders. Use width 390 for phone problems and 1280 for computer ones.

## Look before sending

Open the `--shots` pictures and look. Check that nothing is cut off or overlapping, callouts sit on the right thing without covering it, and every number matches the tool's answer. The script prints "fits" for each picture, or "SCROLLS SIDEWAYS": if so, shorten the longest words or labels and build it again. Without Playwright there are no pictures, so say the report wasn't checked by eye.

## Saving to their device

Reports always appear in the chat. If the person also wants them saved:

1. **With tools that reach their computer** (names like `device_commit_files`, `device_request_folder_access`): ask which folder, or request one, then save into a subfolder named `[Business] SEO reports`. In the full run, ask for the folder at the very start, with the other questions.
2. **When you work directly on their computer:** save to that subfolder in the folder they choose.
3. **When neither is possible** (often on a phone or the web): say so straight away, and that each report can be downloaded from its card in the chat. If the desktop app would let you save, say that too.

Put the date in the file name when a report will be repeated, such as `Who ranks - dentist leeds - 2026-12-15.html`, so later runs can be compared. Never overwrite a file without asking. Only say a report is saved after the save worked, and say where it is.

If they chose to leave reports in the chat, don't write anything to their device or ask again.
