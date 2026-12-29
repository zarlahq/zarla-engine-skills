# Connecting Zarla Engine

Give only the part for the app they're using. Buttons get renamed, so if they can't find one, ask what they see and work from that. Current help: zarla.com/engine/connect.

The address, for any app that asks for it:

```
https://www.zarla.com/api/engine/mcp
```

It's different from Zarla's other connector address, so if they already have a "Zarla" connector but no Zarla Engine tools, they still need this one.

## Claude (web and desktop app)

1. Open **zarla.com/engine/claude**. It opens Claude with everything filled in.
2. Press **Continue**, then **Confirm and add** (it may just say **Add**).
3. Press **Connect**. Until then it shows as not connected.
4. Sign in to Zarla, or create a free account, and press **Allow access**.

By hand: in Claude, open **Customize**, then **Connectors**, add a custom connector, name it "Zarla Engine" and paste the address above. Then do steps 2 to 4.

- The free Claude plan allows one custom connector, so they may need to remove another.
- On a Team or Enterprise plan, an organization owner has to add it.

## ChatGPT

On a computer, at chatgpt.com or in ChatGPT's desktop app. Not the phone app.

1. Open **zarla.com/engine** and press **Connect to ChatGPT** for the current steps. By hand: in ChatGPT, open **Plugins**, press **+ (Add)**, then **Add custom MCP server**. Name it "Zarla Engine" and paste the address above in **Server URL**.
2. Tick **I understand and want to continue**, press **Create as a plugin**, then **Continue to Zarla Engine**. Sign in to Zarla and press **Allow access**.
3. In the desktop app, quit ChatGPT and open it again. Start a new chat, type **@Zarla Engine**, and ask from there.

This was checked on ChatGPT Pro, and other plans may differ. In a Business or Enterprise workspace, an admin may need to add it or let them add it. If the option isn't there, send them to the help page.

## Claude Code

```
claude mcp add --transport http zarla-engine --scope user https://www.zarla.com/api/engine/mcp
```

Then type `/mcp`, choose zarla-engine, and sign in from the browser.

## Can photos be uploaded?

A site with photos goes up as one zip, sent to an upload address that Zarla gives. Some apps block that until it's allowed.

- **Claude:** open **Settings**, then **Capabilities**. Make sure internet use while creating files is on. Under **Allowed websites**, press **Manage** and add the address Zarla names (`uploads.zarla.com` at the time of writing). In an organization, the owner does this.
- **ChatGPT:** if Zarla Engine offers a tool named `send_site_zip`, the zip is handed to it as a file and nothing needs allowing.
- **If it can't be allowed:** pages and small files can still go with `send_site_files`, but photos can't. Tell the designer before they've spent time on designs. The simplest way round it is to do the project in an app that can upload.

You only find out for sure when an upload is tried. If one is refused in step 5, come back here. Use the address Zarla names in that answer, and nothing wider.

## Figma (only for Figma links)

They need the Figma connector as well. In Claude, it's in the connector directory: find Figma, press **Connect** and sign in. If they'd rather not, a full-page screenshot of the design works too.

## When it still doesn't work

- **The tools don't show up:** start a new chat. In ChatGPT, quit and reopen it first.
- **It says connected, but their site is missing:** they're probably signed in to a different Zarla account.
- **The sign-in window closed early:** press **Connect** again.
