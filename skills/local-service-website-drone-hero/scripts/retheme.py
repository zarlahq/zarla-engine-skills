#!/usr/bin/env python3
"""Recolour the house-style stylesheet when the person wants a palette other than the default.

The default palette is deep navy + burnt orange on white. Every colour in site.css derives from
three anchors, so give new anchors and this rewrites the :root variables, the hard-coded hex
values and the rgba() shadows/overlays that are tints of them.

Usage:
  python3 retheme.py css/site.css --dark "#16302B" --accent "#C08A2E" [--out css/site.css]
  python3 retheme.py css/site.css --show          # print the current palette

--dark    replaces navy  (#12223A): header, footer, overlays, body text. Keep it dark:
          white text sits on it, so it needs a contrast ratio of at least 7:1 with white.
--accent  replaces orange (#B95A26): buttons, labels, highlights. White button text sits on it,
          so it needs at least 4.5:1 with white; the script warns when it does not.
The lighter/darker steps of each are derived the same way the originals were.
"""
import argparse, colorsys, re, sys

NAVY, ORANGE = "#12223A", "#B95A26"
# original colour -> (anchor, lightness multiplier, saturation multiplier) reproduced from the house style
DERIVED = {
    "#12223A": "dark", "#0B1626": "dark", "#1B3050": "dark", "#0A1423": "dark", "#2E4670": "dark",
    "#4B5B70": "dark", "#8C9AAE": "dark", "#B9C4D3": "dark", "#C9D3E0": "dark", "#D5DCE6": "dark",
    "#DCE3EC": "dark", "#E3E8EF": "dark", "#E6ECF3": "dark", "#F3F5F8": "dark",
    "#B95A26": "accent", "#9E4A1C": "accent", "#A84F1F": "accent", "#8A3F17": "accent",
    "#C9652A": "accent", "#F0924F": "accent", "#FFE2CF": "accent", "#FFF1E8": "accent",
}
RGBA = {(11, 22, 38): "#0B1626", (18, 34, 58): "#12223A", (4, 10, 20): "#040A14",
        (185, 90, 38): "#B95A26", (240, 146, 79): "#F0924F", (201, 211, 224): "#C9D3E0"}
DERIVED["#040A14"] = "dark"


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hx(t):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in t)


def hls(h):
    r, g, b = (v / 255 for v in rgb(h)); return colorsys.rgb_to_hls(r, g, b)


def shift(orig, old_anchor, new_anchor):
    """Move `orig` the way old_anchor moved to new_anchor: rotate the hue by the same amount,
    scale the saturation, and keep the original's lightness offset from its anchor."""
    if old_anchor.upper() == new_anchor.upper():
        return orig.upper()
    oh, ol, os_ = hls(orig); ah, al, as_ = hls(old_anchor); nh, nl, ns = hls(new_anchor)
    nh = (oh + nh - ah) % 1.0
    l = ol + (nl - al) * (1 - abs(ol - al))          # light tints stay light, dark steps stay dark
    s = os_ * (ns / as_) if as_ else ns
    r, g, b = colorsys.hls_to_rgb(nh, max(0, min(1, l)), max(0, min(1, s)))
    return hx((r * 255, g * 255, b * 255))


def lum(h):
    def f(v):
        v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = rgb(h); return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("css"); ap.add_argument("--dark"); ap.add_argument("--accent")
    ap.add_argument("--out"); ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    css = open(a.css, encoding="utf-8").read()
    if a.show:
        print(re.search(r":root\{[^}]*\}", css).group(0)); return
    new = {"dark": (a.dark or NAVY).upper(), "accent": (a.accent or ORANGE).upper()}
    old = {"dark": NAVY, "accent": ORANGE}
    mapping = {o: shift(o, old[k], new[k]) for o, k in DERIVED.items()}
    mapping[NAVY], mapping[ORANGE] = new["dark"], new["accent"]
    out = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: mapping.get(m.group(0).upper(), m.group(0)), css)

    def rg(m):
        t = tuple(int(x) for x in m.group(1).split(","))
        return "rgba(%d,%d,%d" % rgb(mapping[RGBA[t]]) if t in RGBA else m.group(0)
    out = re.sub(r"rgba\((\d+,\d+,\d+)", rg, out)
    open(a.out or a.css, "w", encoding="utf-8").write(out)
    print("dark  ", NAVY, "->", new["dark"], " contrast with white %.1f:1" % contrast(new["dark"], "#FFFFFF"))
    print("accent", ORANGE, "->", new["accent"], " contrast with white %.1f:1" % contrast(new["accent"], "#FFFFFF"))
    if contrast(new["dark"], "#FFFFFF") < 7: print("WARNING: --dark is too light for white text on headers, overlays and the footer.")
    if contrast(new["accent"], "#FFFFFF") < 4.5: print("WARNING: --accent is too light for white button text; pick a deeper shade.")
    txt = mapping["#A84F1F"]
    if contrast(txt, "#FFFFFF") < 4.5: print(f"WARNING: accent text colour {txt} on white is under 4.5:1; darken --accent.")
    print("Also update the same colours anywhere they are written inline in the pages (logo SVG, map colours).")


if __name__ == "__main__":
    main()
