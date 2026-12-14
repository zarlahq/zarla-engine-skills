# Setup: what the person needs, and how to fix what is missing

Check all of this before spending anything. Tell the person plainly what is missing and the exact step to fix it. Settings labels in Claude and in these services change over time: if a label below doesn't match, describe what to look for rather than insisting on the wording.

## 1. Three accounts

- **Claude**, with code execution turned on (the setting is usually called "Code execution and file creation", under Settings > Capabilities). That turns on Claude's code workspace, the sandbox inside the chat where Claude writes the site and cuts films into frames. Without it this skill can't build the site.
- **Higgsfield**, with credits or free generations. Films cost credits. Check the balance with Higgsfield's balance tool.
- **Zarla**, for hosting, forms, visit counting and handing the site over. A site can be built and checked on its private test address before any plan is chosen. Zarla asks for a plan when the person goes live.

## 2. Two connectors

Look at your own tool list. Higgsfield's tools have names like `generate_video`, `generate_image`, `media_upload`, `balance`. Zarla's have names like `create_uploaded_site`, `request_site_upload`, `get_site_status`. If either set is missing, give the person these steps:

**In Claude (web or desktop):** Customize > Connectors > Add > Add custom connector.
- Zarla: name `Zarla Engine`, URL `https://www.zarla.com/api/engine/mcp`. Continue, sign in to Zarla, approve.
- Higgsfield: name `Higgsfield`, URL `https://mcp.higgsfield.ai/mcp`. Continue, sign in to Higgsfield, approve.
Then start a new chat so the tools load.

**In Claude Code:**
```
claude mcp add zarla-engine --transport http "https://www.zarla.com/api/engine/mcp"
claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp
```
Then run `/mcp` to sign in to each.

**Plan note:** Claude's help page says Claude's Free plan allows one custom connector. This build needs two, so a paid Claude plan is the practical minimum. Say this once, without pushing.

## 3. Network access from the workspace

The chat's workspace only reaches addresses its settings allow. The build needs these:

| What | Host | When |
|---|---|---|
| Sending the finished site to Zarla | `uploads.zarla.com`, or whatever `upload_host` Zarla's `request_site_upload` names | at launch |
| Downloading finished films | the host in the film's download URL (in past builds, a `*.cloudfront.net` host) | after each film |
| Sending the person's photos to Higgsfield as references | the host in `media_upload`'s `upload_url` (if blocked, Higgsfield's `media_upload_widget` lets the person upload them instead) | before key frames |
| Scrolling the finished site from the workspace (optional) | the site's test address | after upload |

Research reads competitors' pages with the web fetch tool, which isn't limited by these settings. Seeing who runs Google ads needs a browser tool (Claude in Chrome or the built-in browser) or a screenshot from the person; see competitor-research.md.
| Free stock photos, only if used | `images.pexels.com` | build |

Run `bash $SKILL/scripts/net_check.sh` at the start (it checks Zarla's upload host and Pexels). Once you have a Higgsfield URL, run it again with that URL as an argument. Download URLs and upload URLs come from the tools' own answers: never guess a host.

If something is blocked, ask the person to add exactly those host names to the allowed domains for code execution (Settings > Capabilities; on Team and Enterprise plans an owner changes it under Organization settings). Choosing "all domains" also works, but it is broader than needed: tell them the narrow option first. Changes often apply only to **new** chats. Tell them to open a new chat, ask for this skill again and say where things stand. Before they go, write a short hand-off note into the chat with what is approved so far: the brief, the concept, the Zarla `site_id` if one exists, and every Higgsfield job ID. A new chat starts with an empty workspace, but approved films can be downloaded again from their job IDs without paying twice.

Claude Code on the person's own computer normally has open network access, so this step usually doesn't apply there.

## 4. Tools in the workspace

- `ffmpeg`: run `ffmpeg -version`. If it's missing, `pip install imageio-ffmpeg --break-system-packages`. The scripts find either one.
- Pillow and numpy: `python3 -c "import PIL, numpy"`. If missing: `pip install pillow numpy --break-system-packages`.
- Playwright (optional, for `preview_check.py`): `pip install playwright --break-system-packages && python3 -m playwright install chromium`. If that can't be installed, ask the person to scroll the preview themselves.

## 5. If the person can't fix something

- **No Higgsfield, or no credits:** the skill builds from films the person already has (see "Already have films?" in SKILL.md). Any clip that is one smooth, continuous shot works: one made earlier in Higgsfield's own app, another AI video tool, or a gimbal or drone push-in. Say plainly that the result depends on that footage. Quotes from `estimate_video_cost` still work with no credits, if the person wants to know what new films would cost.
- **No Zarla Engine connector:** build the site and hand over the zip, and say Zarla's forms, visit counting and test address need the connector. Don't fake Zarla's recipes.
- **Upload host blocked and the person can't change settings:** small text-only changes can go through `send_site_files`, which is limited to about 4 MB per send. A site with films can't. Say so plainly.
