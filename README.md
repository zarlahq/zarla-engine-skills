<p align="center">
  <a href="https://www.zarla.com/engine?utm_source=github&utm_medium=skills-repo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/zarla-wordmark-dark.png" />
      <img src="assets/zarla-wordmark.png" alt="Zarla" width="160" />
    </picture>
  </a>
</p>

# Zarla Engine Skills

**Free Claude Skills for building websites that don't look AI-made.**

A skill teaches Claude one thing a good web designer knows: a way of building, a look, a layout. Add a skill once and Claude uses it whenever you ask for that kind of website.

Made by the team behind [Zarla Engine](https://www.zarla.com/engine?utm_source=github&utm_medium=skills-repo), which puts a website you made in Claude live.

## The skills

### Zarla 3D Site Builder

![The first screen of an example website for a made-up architecture studio: a model of a hillside house on a table](assets/zarla-3d-site-builder.jpg)
<sub>An example site for a made-up architecture studio. The model house turns into the real one as you scroll.</sub>

[`zarla-3d-site-builder`](skills/zarla-3d-site-builder/SKILL.md) builds a whole business website in one Claude chat, with films that play frame by frame as the visitor scrolls. Claude looks at who shows up for the business's main search, plans the pages, shows you desktop and phone mock-ups, makes the films, builds the site, and sends it to Zarla when you say "push it to Zarla".

You need two connectors in Claude: Zarla Engine, and Higgsfield for the films (or bring films you already have). Claude's Free plan allows one custom connector, and this skill uses two. Claude checks all of this at the start and tells you how to fix anything missing.

### Nano Banana 3D website

![The first screen of an example product page for a made-up cycling helmet brand: a black carbon helmet in front of the brand name in huge letters](assets/nano-banana-3d-website.jpg)
<sub>APEX AERO, an example page for a made-up helmet brand. The helmet comes apart into its layers as you scroll.</sub>

[`nano-banana-3d-website`](skills/nano-banana-3d-website/SKILL.md) builds a 3D scroll page for one product. You make five product pictures and a short teardown clip in Google's Gemini with the prompts the skill gives you. Claude cuts the clip into see-through frames and builds a page where the product comes apart as the visitor scrolls, with the brand name behind it. The exact prompts from the helmet build are included.

You need a Gemini account that can make images and video, and Python and ffmpeg where Claude runs, for the frame-cutting tool. With the Zarla Engine connector, Claude puts the page on a private preview link and the pre-order form's enquiries reach you. Any other static host works too.

### Local service website with a drone hero

![The first screen of an example website for a made-up roofing company: an aerial view of a house with a new roof, a headline and a free inspection form](assets/local-service-website-drone-hero.jpg)
<sub>Seattle Ridge Roofing, an example site for a made-up roofing company. The aerial video behind the headline plays slowly as the page opens.</sub>

[`local-service-website-drone-hero`](skills/local-service-website-drone-hero/SKILL.md) takes a local service business (a roofer, plumber, landscaper, cleaner, dentist or salon) from nothing to a finished website, one step at a time: competitor research, the look, a page plan, photos and video, mock-ups on desktop and phone, the build, then a private preview. The home page opens on a slow aerial video, and every page has full-width photos. It comes with the stylesheet and eight example pages from a site built for a made-up roofing company.

It works best with the Zarla Engine connector, which gives Claude search data for the research and the private preview link. Without it, Claude researches in a browser and hands you the files.

### Website SEO toolkit

![A sample report with made-up numbers: a dark title block that reads "15 links. Go after 4." above a list of websites to go for](assets/website-seo-toolkit.jpg)
<sub>A sample report with made-up numbers. The skill can make one like it for each step, big enough to read on a phone.</sub>

[`website-seo-toolkit`](skills/website-seo-toolkit/SKILL.md) runs a search (SEO) check-up for a business website that is on Zarla Engine, in an order where each step builds on the one before. It finds what customers search for, picks one service, and shows who is above you for it, how your links compare, which links are worth going after, who ChatGPT and Google's AI name, and where to be listed. Then it compares your page with the pages above it, asks for the owner's facts, and shows an improved page as a mock-up. It also finds services with no page yet and runs a technical audit.

You need the Zarla Engine connector, with the site on Zarla: the search numbers come from it, and changes go to a private preview first. Nothing on the site changes until you say yes, and only you can put it live. The skill reports real numbers and never promises a ranking. Its page checks need Python where Claude runs.

### Zarla Engine designer walkthrough

![A home page mock-up for a landscape design business under a yellow MOCKUP bar that reads 1 of 3, with a numbered comment pin on a button and a comment box open](assets/zarla-engine-designer-walkthrough.jpg)
<sub>What your client sees on the mock-up link: three options to flip through, and a comment being pinned on a button.</sub>

[`zarla-engine-designer-walkthrough`](skills/zarla-engine-designer-walkthrough/SKILL.md) walks a web designer through one of their own client projects in a Claude chat, one step at a time. Claude reads the client's brief and photos, turns your Figma files, screenshots or websites you like into two or three home page mock-ups, and puts them on one link for you to send. Anyone who has the link can open it with no account, pin comments on the page, send photos and choose one. Claude reads the feedback back, makes the changes you agree to, and sends the next round to the same link for approval. Then it builds the finished site with a working contact form, and gets the handover ready so your client has their own login.

You need the Zarla Engine connector, and the Figma connector only for Figma links. Free to test, build, and preview. You only pay if a site goes live. Nothing reaches your client's link until you say so, and only a signed-in person can send the invite or put the site live. Its page checker needs Python where Claude runs.

### Editorial luxury website

![The first screen of an example website for a made-up interior designer: a bright living room with a curved sofa and an open stair](assets/editorial-luxury-website.jpg)
<sub>Hollis Reed Interiors, an example site for a made-up interior designer. This skill is the style it was built in.</sub>

[`editorial-luxury-website`](skills/editorial-luxury-website/SKILL.md) designs a site like a print magazine: white background, edge-to-edge photos that touch, thin serif capitals, slow reveals. For interior designers, architects, builders, boutique hotels, florists and salons. It needs no connector, and the site it makes runs wherever you host it.

## Install

### Claude (web or desktop app)

1. Download the skill's zip from the [latest release](../../releases/latest). Keep it zipped.
2. In Claude, open **Customize**, then **Skills**. Press **+**, then **Create skill**, then **Upload a skill**, and choose the zip.
3. Switch the skill on.

Skills need **Code execution and file creation** switched on (Settings, then Capabilities). On a Team or Enterprise plan, an organization owner may need to allow skills first.

To add all the skills without downloading anything: open **Customize**, then **Plugins**, press **Add**, then **Add marketplace**, and enter `zarlahq/zarla-engine-skills`.

### Claude Code

```
/plugin marketplace add zarlahq/zarla-engine-skills
/plugin install website-skills@zarla-engine
```

Or copy a folder from [`skills/`](skills) into `~/.claude/skills/`.

### Other AI coding tools

```
npx skills add zarlahq/zarla-engine-skills
```

Each skill is one folder with a plain `SKILL.md` inside, in the open [Agent Skills](https://agentskills.io) format.

## Try it

Start a new chat and ask in your own words.

- "Use the Zarla 3D Site Builder skill. Build a 3D scroll website for [business], a [what they do] in [town]. The main search is "[what customers type]"."
- "Use the Nano Banana 3D website skill. Build a 3D scroll page for [product], by [brand]. It should come apart into [3 or 4 parts]."
- "Build a website for my roofing company in [town]. Start with the competitor research."
- "My [trade] website is on Zarla Engine and needs to start showing up on Google. Use the Website SEO toolkit skill: what do people in [town] search for when they need a [trade]?"
- "I'm a web designer with a new client. Use the Zarla Engine designer walkthrough skill to take me from their brief to mock-ups I can send them."
- "Design a website for an interior design studio in Denver. Quiet and editorial."
- "Here are 12 photos of my florist shop. Show me a home page mock-up first."

Claude shows you mock-ups first, and builds or changes the rest once you say yes.

## Put it live with Zarla Engine

Build your site in Claude. Put it live on Zarla.

1. Connect. Add Zarla Engine to Claude.
2. Send. Ask Claude to send your site for a private test.
3. Go live. Sign in to Zarla and press Go live.

[Zarla Engine](https://www.zarla.com/engine?utm_source=github&utm_medium=skills-repo) gives the site hosting, your own domain with HTTPS, contact forms that email you each enquiry, and visit counts. Free to test, build, and preview your website. You only pay if you choose to go live.

## Licence

[MIT](LICENSE): use the skills, change them and share them, in personal and client work. The Zarla name and logo are not part of the licence.

Claude is a trademark of Anthropic. ChatGPT is a trademark of OpenAI. Figma is a trademark of Figma, Inc. This repository is made by Zarla and is not affiliated with or endorsed by Anthropic, Figma, Google, OpenAI or Higgsfield.

The Website SEO toolkit includes the Inter and Barlow Condensed fonts for its reports. They stay under the SIL Open Font License, and their licence files sit beside them in the skill.

Questions: hello@zarla.com
