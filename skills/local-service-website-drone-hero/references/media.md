# Photos and video

The house style is photo-led: a slow aerial video in the homepage hero, three full-width photo bands, and landscape photos on every card. This file covers asking for media, the routes for getting it, how to reach the same quality as the original site, and how to make the drone video.

## Contents

- Ask first
- The four routes (none is required)
- The shot list
- What makes a photo good enough
- Prompts that produced the original images
- Preparing photos for the site
- The drone hero video
- Honesty about generated media

## Ask first

Before building anything, ask the person for photos **and videos**. Real ones of their own work, place and people do more than anything else. Ask in one message, and say exactly what would help:

- their logo;
- finished jobs, the wider the better, plus close-ups of detail work;
- before-and-after pairs;
- the team, the vehicles, the premises;
- **any video**, especially drone footage of a job or the area, or a walk-through;
- photos customers sent with reviews (with permission).

Then offer the routes below for whatever is missing, as a choice. Use AskUserQuestion with these options when it is available:

1. **I'll send my own** (best; attach them here).
2. **Use free stock photos for now** (no cost, no account).
3. **Generate them** with an image generator connected to this chat.
4. **A mix:** mine where I have them, the rest filled in.

Most people land on the mix. Whatever they choose, tell them which pictures on the site are theirs, which are stock and which are generated.

## The four routes (none is required)

**Their own photos and video.** Phone photos are fine if they are sharp, level and taken in good light. Ask for the originals, not screenshots or images saved from social media (those are small and compressed). If they have nothing wide enough for a band, suggest the retake tips under "What makes a photo good enough".

**Free stock.** Pexels and Unsplash allow business use without payment or credit. Search for the exact subject plus the light ("metal roof blue hour", "kitchen remodel warm light"). Use only what you have looked at. Never show a recognisable stock person as the business's staff or customer, never use a photo with another company's name or vehicle in it, and never use stock as a "recent project" (it isn't theirs). When the site goes to Zarla, follow the photo steps Zarla returns (they name the one image host to allow and how to size photos). Pexels also has free video, including aerial clips of many towns.

**An image generator.** Check silently which generators this chat has. Higgsfield is one that works well for this and is what the original site used, but it is not required: any connected generator, or one the person uses elsewhere and uploads from, is fine. If none is connected and they want one, look for a connector (SearchMcpRegistry, then SuggestConnectors, when those tools exist) and let them choose. Before any paid generation, check the cost and their balance, say what the batch will use, and report what it used afterwards. Use the prompts in this file.

**Hiring it out.** A local photographer or drone pilot for one golden-hour session covers the hero video, the bands and a dozen project photos at once. Mention it once for businesses whose work photographs well; it is usually the best long-term answer, and stock or generated media can hold the place until then.

## The shot list

This is every picture the house-style site needs. Turn it into a list for this business's trade and tick off what they supply.

**Homepage**

| Slot | Shape | What it shows |
|---|---|---|
| Hero video + poster | 16:9 | Slow aerial or gliding shot of the business's best finished work |
| Intent tiles × 4 | 4:3 | One picture per customer situation ("it's leaking", "I need a new one", "something's damaged", "not sure") |
| Band: at a glance | 21:9 | Wide view of the place they serve, with a recognisable landmark, dramatic light |
| Service cards × 6 | 4:3 | One per service, showing that service being done or just finished |
| Either/or split | 4:3 | Before/after or good-vs-bad comparison |
| Band: the details | 21:9 | Macro close-up of the craft, where quality shows |
| Review portraits × 3 | 4:5 | A customer in front of the finished job (real, with permission) |
| Projects × 3 | 4:3 | Finished jobs in three different areas |
| Band: closing | 21:9 | The finished result at blue hour with warm lights on |

**Each service page:** hero (16:9), intro split (4:3), 2–3 recent projects (4:3). **Each type/option page:** hero, four option photos (4:3) showing exactly that type in different styles or colours, one wide feature photo (16:9), one close-up. **Cost guide and financing:** hero, two split photos, one wide. **Service areas:** the styled map (made by `scripts/styled_map.py`), one photo per neighborhood. **Neighborhood pages:** a hero and a detail photo that could only be that place.

Reuse nothing within a page. Reusing a photo across pages is fine for heroes and thumbnails.

**The same list for other trades.** Keep the roles, change the subject:

| Role | Outdoor trades (roofing, landscaping, paving, pools, solar, painting, fencing) | Indoor trades (plumbing, HVAC, electrical, remodeling, cleaning) | Premises businesses (dental, salon, clinic, studio, garage) |
|---|---|---|---|
| Hero video | Drone orbit of a finished job | Slow glide through a finished room, or drone over the service area | Slow push-in through the front door or across the main room |
| At-a-glance band | Aerial of the town at golden hour | Same | Street view of the premises in its neighborhood |
| Details band | Macro of materials and joins | Macro of pipework, wiring, tile lines, a clean install | Macro of tools, products, finished work |
| Closing band | The finished property at blue hour | A warm, lit, finished room at dusk | The premises at dusk, lights on, welcoming |

## What makes a photo good enough

- **Light:** golden hour through broken cloud, blue hour with warm windows, or soft overcast for close-ups. Wet surfaces after rain add highlights. Avoid noon sun and flash.
- **A quiet area for words:** bands and heroes carry text, so the photo needs a naturally darker, calmer third (sky, shade, pavement). Compose with the subject on the right third and calm space on the left.
- **Contrast in the picture itself:** warm subject against a cool, dark surround. That is where "nice contrast" comes from; overlays only finish the job.
- **Wide enough:** at least 2000px across for bands and heroes, 1200px for cards.
- **True:** the photo shows exactly what the caption and page say. A "matte black metal roof" card shows a matte black metal roof.
- **Clean:** level horizon, no clutter, no other company's signs or vehicles, no faces of people who haven't agreed.

Retake tips for their own photos: stand further back and shoot landscape; go at sunrise, sunset or just after; turn the interior and porch lights on; wipe the lens; take five and send the best.

## Prompts that produced the original images

The pattern, in this order:

> Photorealistic **[shot type]** of **[exact subject, with materials and colours]** in **[place cues: architecture, trees, landmarks, weather]**, **[light]**, **[composition]**. **[Look]**, natural colors. No people, no text, no logos.

Swap the bracketed parts for the business. These are the original site's prompts with its specifics turned into slots (the hero-still and portrait prompts follow the same pattern):

- **At-a-glance band (21:9, high quality, 2k):** "Photorealistic wide aerial panorama over a [city] residential neighborhood of [local house styles] with [subject], looking toward the downtown skyline and [landmark], with [mountain/coast] in the distance. Late golden-hour light breaking through clouds after rain, wet rooftops catching soft highlights, tall evergreen trees between houses. Calm, premium, cinematic real-estate drone photography, natural colors, no text, no logos, no people."
- **Details band (21:9, high, 2k):** "Photorealistic macro close-up of [the craft: materials, joins, fixings named precisely]. Fresh rain droplets beaded on the surface, shallow depth of field, soft overcast light, moody premium product-photography look. No people, no text, no logos."
- **Closing band (21:9, high, 2k):** "Photorealistic blue-hour exterior photograph of a beautiful [local house style] home with [the finished work], warm golden light glowing from every window, porch lights on, light drizzle and wet street reflections, tall trees silhouetted against a deep blue sky. Elegant, high-end architectural photography, wide composition with the house on the right third and calm dark sky on the left. No people, no text, no logos."
- **Service cards (4:3, medium quality):** "Photorealistic [drone photo / close-up] of [the service in progress or just finished, described concretely: what is half done, what is neatly stacked, what was replaced], tidy job site, overcast soft light. No people visible, no text, no logos."
- **Hero still for the video (16:9, high):** "Photorealistic aerial drone photograph, from just above roofline height, of a [house style] home with [the finished work in sharp detail], [surroundings], soft overcast light with a little sun breaking through. No people, no text."
- **Review portraits (4:5, medium):** "Photorealistic candid portrait of a [homeowner description] standing [on the porch / in the garden / at the front door] of their [house style] home, relaxed and smiling, soft natural light, shallow depth of field." These are placeholders only; see "Honesty".

Settings that mattered: bands at **21:9, high quality, 2k**; cards at **4:3, medium quality** (cheaper, and they are shown small); a batch of up to eight at a time. Name the exact material, colour and house style in every prompt, and name the local trees, weather and landmarks so the pictures look like the business's own area. End every prompt with "No people, no text, no logos" unless a person is the subject, because generated text and logos come out garbled.

Review every batch on a contact sheet before using any of it. Regenerate anything with warped geometry, impossible construction, melted text, or a subject that doesn't match its caption. A tradesperson will spot a wrongly built detail at once, so ask the person to look too.

## Preparing photos for the site

Rename the sources by role (`hero-…`, `band-…`, `wide-…`, `portrait-…`, anything else is a 4:3 card), then:

```
python3 scripts/prep_images.py sources/ site/images/ --sheet contact-sheet.jpg
```

It crops each to its shape, saves progressive JPEGs at quality 78, flags anything too small or over 350 KB, and writes the contact sheet. Name files by subject (`metal-black.jpg`, `band-town-panorama.jpg`) so repeats are easy to spot. Every `<img>` gets real `width`, `height` and `alt`, and `loading="lazy"` below the first screen. Aim for under about 1 MB of photos on a page.

## The drone hero video

The homepage hero is a silent, slow aerial shot of the business's best work, about 30 seconds, that plays forward then backward so it never jumps. Offer to help make one for every business; fall back to a still hero (same layout, `.hero-video` replaced by an `<img class="hero-video">`) when they would rather not.

### Route 1: their own footage (best)

If they have a drone, or know someone who does, give them this brief:

- **Move:** one slow, continuous orbit around the finished job, or a slow straight glide toward it. No panning back and forth, no zoom.
- **Speed:** slower than feels natural. A quarter turn in 15–20 seconds.
- **Height:** just above the top of the subject, tilted slightly down, so the work fills the frame and the surroundings show.
- **Framing:** keep the subject centred or slightly right, since the headline sits on the left.
- **Length:** 30–60 seconds of clean movement. Start recording before the move and stop after.
- **Light:** golden hour or bright overcast. Not noon.
- **Settings:** 4K or 1080p, 24 or 30 frames a second, landscape. On an iPhone or DJI app, choose "Most Compatible" / H.264 when exporting.
- **Rules:** they follow their local drone rules and get the property owner's permission. Leave that to them; just mention it.

No drone? The same brief works with a phone on a gimbal for a slow walk-up or walk-through, which suits indoor trades and premises.

### Route 2: generated from a still

This is how the original was made, and it works with any image-to-video model the chat has (Higgsfield offers several; others are fine).

1. Make or choose the **hero still** (16:9): an aerial view of the finished work from just above its height. A real drone photo of theirs is ideal; otherwise generate one with the hero prompt above. Show it to the person before spending on video.
2. Check the cost and which video models their plan covers. 720p is enough behind a headline and costs far less than 1080p.
3. Animate the still with an orbit prompt, no audio:

   > "Smooth, stabilized drone shot slowly orbiting around the [subject], arcing to the **right** about 60 degrees at a steady, slow speed, keeping the [finished work] centered and in sharp focus the whole time. The camera stays just above [roofline / tree height] so [the details that matter] remain clearly visible. One continuous shot, no cuts, no zoom jumps, gentle parallax on the trees, soft overcast light. The [subject] stays exactly as it is. No people, no text, silent."

4. **To reach 30 seconds cheaply**, generate a second clip from the **same still** with the same prompt arcing to the **left**. Played backward and joined to the first, it becomes one long sweep through the shared frame. In the original this cost about half of the generator's own "extend video" option.
5. Look at stills from each clip before joining: the subject must not morph, and the two clips must match in colour and scale.

For indoor or premises businesses, swap the move: "slow, smooth gimbal glide forward through the finished [room], steady height, no cuts".

### Route 3: stock aerial footage

A free aerial clip of their own town at golden hour (Pexels video) works as a hero when the trade's work isn't visible from outside. Check that the clip really is their town and has no other business as its subject.

### Turning clips into the web loop

```
# one clip
python3 scripts/hero_loop.py orbit.mp4 --out site/video
# a continuation clip that starts on the first clip's last frame
python3 scripts/hero_loop.py part1.mp4 part2.mp4 --out site/video --seconds 30
# two clips from the same still, arcing right and left (route 2, step 4)
python3 scripts/hero_loop.py right.mp4 left.mp4 --same-start --out site/video --seconds 30
```

It writes `hero-loop.mp4` (forward-then-backward, silent, H.264, ready for the page), `hero-master.mp4` (one-way, higher quality, for their social posts and ads) and `hero-poster.jpg`. `--seconds` stretches the join with motion interpolation; keep the stretch under about 1.5×. Keep the loop under about 6 MB (Zarla's limit is 10 MB a clip): raise `--crf` or drop to 720p if needed. Pull a few stills either side of each join and look at them before using the file.

On the page (as in `example-pages/index.html`):

```html
<video class="hero-video" src="/video/hero-loop.mp4" poster="/images/hero-poster.jpg"
       autoplay muted loop playsinline preload="auto" aria-hidden="true"></video>
<div class="hero-fade" aria-hidden="true"></div>
```

Then set `object-position` on `.hero-video` so the subject sits right of the headline, and check the headline against the brightest moment of the clip. If it is hard to read there, deepen the text shadow slightly; do not add a dark panel (see "Taste decisions" in `house-style.md`). Give a changed clip a new file name so browsers don't keep showing the old one.

Save the loop, the master and the poster where the person can get them (send the files, or write them to their folder), since the master is useful to them beyond the site.

## Honesty about generated media

- Tell the person which images and clips are generated, and list them again at hand-over as things to replace with real work.
- Never present a generated or stock person as a real customer or team member. Placeholder reviews carry a visible "Sample review" tag, are credited by place rather than an invented name, and come off the site before it goes live unless real ones replace them.
- Never label generated or stock images as the business's own completed projects. Until real project photos arrive, caption them as examples of the service ("Standing-seam metal roof"), not as jobs ("Our Ballard install").
- Don't generate images of real, named people or of another company's branding.
