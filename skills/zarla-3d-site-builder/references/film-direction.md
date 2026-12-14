# Film direction: concepts, key frames, Higgsfield films, review

## What makes these sites land

Each film is **one continuous transformation**: a camera move plus something physically changing into something else. The visitor's scroll drives it, forward and back, so it feels like they're controlling a piece of film. The last frame lands on the business itself: the real room, the finished house, the product in hand. One strong cover film matters more than five average ones.

## Concepts that work

Pick for the trade and its real assets. Propose 2 or 3, recommend one for the cover, and say why.

- **Miniature becomes real:** an architectural or tabletop model on a desk; the camera pushes in and the model's materials become the real building in its landscape. Builders, architects, venues, hotels.
- **Box opens, world rises:** a branded box or package opens, a miniature of the shop rises out of it, and the camera dives through its window into the real interior. Cafés, shops, brands with packaging.
- **Exploded layers assemble:** floors, walls and roof (or a product's parts) float apart, then lock together while the camera orbits about 30 degrees. Scrolling back pulls it apart again. Builders, product brands.
- **Ingredient to product:** beans to espresso to latte art, flour to loaf, raw leather to finished bag. Food, drink, makers.
- **Same frame, different time:** the storefront at sunrise turning to blue hour with the lights on, in identical framing. Any place with a good frontage.
- **Cutaway push-in:** a dollhouse-style cutaway model; the camera pushes into one room until it becomes the real room. Interiors, clinics, studios.
- **Detail pull-back:** from a macro detail (a weld, a stitch, a leaf of latte art) back to the full scene. Craft trades, detailers.
- **Product orbit:** a slow 180 to 360 degree orbit of a hero product on a plain set. Product brands.

What AI films still do badly, so plan around it: faces and hands in close-up, any text, logos or signs it has to draw, crowds, fast camera whips, and anything that must stay exactly on-brand at small scale. Put words on the page as HTML, never in the film. When a real logo must appear (on a cup or a door), use the business's real photo as the reference image and check every frame of the result.

How many films: a home page usually has a cover film plus 1 to 3 more. Each film adds roughly 4 to 9 MB to the site and costs credits. Start with the cover. Add more only after the person has seen the first one working.

## Key frames first (cheap), films second (expensive)

For each film, make the **start frame** and the **end frame** as still images before any video:

1. Use Higgsfield image generation. For a real business, upload the owner's photos with `media_upload` (PUT the bytes to its `upload_url`, then `media_confirm`) and pass them as references, so the place, product and colours are really theirs. If that PUT is blocked, Higgsfield's `media_upload_widget` lets the person upload the photos themselves. Pick the model by its purpose with `models_explore`, or use `auto`.
2. 16:9, high resolution (2K when the model offers it), no text in the image. Make independent frames together with `generate_image_batch`.
3. Describe both frames with the same lens, light and time of day, except where the change is the point (sunrise to blue hour).
4. Plan the camera: for a push-in, frame the end shot about 10% tighter than the start, so the camera really travels. Ask for that framing in the end frame's prompt; or crop the image locally and upload the crop with `media_upload`. Keep the subject's position consistent between the two frames, or the film will slide it across the screen.
5. Show the options with one `show_generation_by_ids` call (Higgsfield's own viewer), or download them and make a contact sheet. Get the person's pick before any film is made. Note each approved frame's Higgsfield job ID: a finished image's job ID can be passed straight into the film as its start or end frame, with no download or re-upload. Download the approved frames themselves (from the URLs `jobs_wait` returns) for the mock-up.

Put these stills into the home page mock-up (as posters), so the person approves the look before credits go on films.

## Making a film

**Model:** pick an image-to-video model whose inputs include a start frame and an end frame. Check `models_explore` for the current list and media roles. Past builds used `seedance_2_5` with `mode` "omni_reference" (that model takes a start and end frame only in that mode), media roles `start_image` and `end_image`, `aspect_ratio` "16:9", `duration` 6 to 10, `generate_audio` false. Settings and names change, so trust `models_explore` over this note.

**Inputs:** `medias` takes the start and end frames as job IDs from the approved key-frame images, or as media IDs from `media_upload`. Never pass web addresses.

**Cost:** quote every film with `estimate_video_cost` first. It returns a `quote_ref`; passing `{"ref": "<quote_ref>"}` as the params generates exactly what was quoted. Tell the person the price, and spend only after they say yes. Don't choose free or unlimited generations for them: the tool asks when they apply. Resolution changes the price and the sharpness. 1080p looks crisp on large screens; 720p costs less and holds up on phones and laptops. Quote both if the person is unsure.

**Prompt shape** (adapt the words; keep the structure):

```
A single continuous cinematic shot. The first frame is the start image: [what is there].
The last frame is the end image: [what it becomes], in the same place in the frame.

0 to 3 s: [camera move begins] while [first part of the change].
3 to 7 s: [the change itself, described physically: what becomes what, from where to where].
7 to 10 s: [arrival], the camera eases into a calm hold.

[The thing that must not change] stays rigid and identical throughout: no bending, warping or
shifting. Locked exposure and white balance, [light direction and quality], minimal motion blur,
no flicker, no transparency or ghosting, no crossfade, no cuts, no people, no text, no logos.
```

Why each part is there: timed beats stop the model rushing the change into one second. "Physically becomes" plus "no crossfade, no transparency" stops the lazy dissolve. "Rigid" protects buildings and products from melting. "Locked exposure" prevents brightness flicker, which scrolling exposes frame by frame.

**Generating, waiting, downloading:** use `generate_video_batch`, even for one film. It returns job IDs, `jobs_wait` polls them (15 seconds at most a call; call again until all are finished), and its answer carries each result's URL. Then show the films with one `show_generation_by_ids` call. Save each with `curl -sS -o raw/NAME.mp4 "URL"`. If the host is blocked, see setup.md. A failed job says why: tell the person. After a timeout, never resubmit until you know the first one didn't go through, or they pay twice.

**Longer journeys** (more than one model's length): make the film in legs. Take the real last frame of leg A with `ffmpeg -v error -sseof -0.25 -i raw/legA.mp4 -update 1 -q:v 2 raw/legA-last.jpg`, upload it with `media_upload`, and use it as leg B's start frame. Check every seam with `python3 $SKILL/scripts/review_clip.py raw/legB.mp4 review/legB --after raw/legA.mp4`. Join the legs before packing: write `raw/list.txt` with one line per leg, in order (`file 'legA.mp4'`), then run `ffmpeg -v error -f concat -safe 0 -i raw/list.txt -c copy raw/NAME.mp4`. Re-encode with `-c:v libx264` if the legs differ in size or frame rate.

## Review every film before showing it

```
python3 $SKILL/scripts/review_clip.py raw/NAME.mp4 review/NAME
```

It flags cuts, sudden jumps, brightness dips (fades), flicker and frozen stretches, and writes a 12-frame sheet. Then **look at the sheet yourself** for what numbers can't catch: warping, melting edges, wrong details, invented text, a logo that changed. Show the person the sheet with a short verdict (what works, what falls short, your recommendation) and let them approve or redo it.

| You see | Likely fix in the next prompt |
|---|---|
| The change dissolves instead of transforming | Say what physically becomes what and where it starts. Add "no crossfade, no transparency". |
| Buildings or products bend | "geometry stays rigid and locked; only materials and surroundings change" |
| Brightness pumps | "locked exposure and white balance", and match the light in both key frames |
| The change happens in one second | Timed beats, and longer `duration` |
| It ends somewhere else | The end frame's composition is too far from what the motion implies. Make the frames closer, or split into legs |
| Hands or faces look wrong | Reframe to remove them, or crop them out of the end frame |

Redo only with the person's yes: each attempt costs credits.

## Keep a log

Write `generation-log.md` in the work folder: for each image and film, the prompt, the reference images, the model, the job ID, the cost and the verdict. It lets work resume in a new chat (after a network fix, for example) without paying twice.
