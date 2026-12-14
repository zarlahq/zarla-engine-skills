#!/usr/bin/env python3
"""Render a styled, on-brand service-area map from OpenStreetMap tiles.

Not a plain embed: water, land and major roads are recoloured to the site's palette,
and a JSON file gives the % position of each place so HTML pins can sit on top.

Usage:
  python3 styled_map.py --bbox W N E S --out images/service-area-map.jpg \
      --land "#1B3050" --water "#0A1423" --roads "#B95A26" \
      --place "Ballard,47.6687,-122.3846" --place "Bellevue,47.6101,-122.2015"

Writes the map (JPEG) and <out>.json with {"places":[{"name","lat","lon","left","top"}]}.
Use left/top as CSS percentages on absolutely positioned pins (markup: assets/house-style/example-pages/service-areas.html).

Rules: OSM tiles are free for light use only. Keep zoom 11-12 (a few dozen tiles),
send a User-Agent, cache tiles (--cache), and credit "Map data © OpenStreetMap contributors"
on the page. If tile.openstreetmap.org can't be reached from your workspace, say so and
fall back to a simple SVG area diagram in the same palette.
"""
import argparse, io, json, math, os, time, urllib.request
from PIL import Image, ImageFilter, ImageChops

UA = "LocalBusinessSiteBuilder/1.0 (styled service-area map; light use)"


def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def fetch(z, x, y, cache):
    path = os.path.join(cache, f"{z}_{x}_{y}.png")
    if os.path.exists(path):
        return Image.open(path).convert("RGB")
    req = urllib.request.Request(f"https://tile.openstreetmap.org/{z}/{x}/{y}.png", headers={"User-Agent": UA})
    data = urllib.request.urlopen(req, timeout=30).read()
    os.makedirs(cache, exist_ok=True)
    open(path, "wb").write(data)
    time.sleep(0.15)  # be polite
    return Image.open(io.BytesIO(data)).convert("RGB")


def color_mask(img, rgb, tol):
    """White where a pixel is within tol of rgb (per channel)."""
    r, g, b = img.split()
    out = None
    for ch, v in zip((r, g, b), rgb):
        m = ch.point(lambda p, v=v: 255 if abs(p - v) <= tol else 0)
        out = m if out is None else ImageChops.multiply(out, m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bbox", nargs=4, type=float, metavar=("W", "N", "E", "S"), required=True)
    ap.add_argument("--zoom", type=int, default=12)
    ap.add_argument("--out", required=True)
    ap.add_argument("--land", default="#1B3050")
    ap.add_argument("--water", default="#0A1423")
    ap.add_argument("--roads", default="#B95A26")
    ap.add_argument("--road-opacity", type=float, default=0.42)
    ap.add_argument("--shore", default="#2A4468", help="thin highlight along the shoreline")
    ap.add_argument("--width", type=int, default=1680, help="output width in px")
    ap.add_argument("--cache", default="/tmp/osm-tiles")
    ap.add_argument("--place", action="append", default=[], help="Name,lat,lon (repeatable)")
    a = ap.parse_args()
    W, N, E, S = a.bbox; z = a.zoom
    fx0, fy0 = tile_xy(N, W, z); fx1, fy1 = tile_xy(S, E, z)
    tx0, ty0, tx1, ty1 = int(fx0), int(fy0), int(fx1), int(fy1)
    count = (tx1 - tx0 + 1) * (ty1 - ty0 + 1)
    if count > 120:
        raise SystemExit(f"{count} tiles is too many for light use; lower --zoom or shrink --bbox")
    raw = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            raw.paste(fetch(z, x, y, a.cache), ((x - tx0) * 256, (y - ty0) * 256))
    crop = (round((fx0 - tx0) * 256), round((fy0 - ty0) * 256), round((fx1 - tx0) * 256), round((fy1 - ty0) * 256))
    raw = raw.crop(crop)

    # Water: OSM carto water colour. Close small gaps (ferry lines, labels) so water reads as one shape.
    water = color_mask(raw, (170, 211, 223), 14)
    water = water.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    water = water.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))  # drop specks
    # Major roads: motorway and trunk colours in OSM carto.
    roads = ImageChops.lighter(color_mask(raw, (232, 146, 162), 26), color_mask(raw, (249, 178, 156), 22))
    roads = ImageChops.multiply(roads, ImageChops.invert(water))
    roads = roads.filter(ImageFilter.MaxFilter(3))
    # Shoreline: edge of the water mask.
    shore = ImageChops.subtract(water.filter(ImageFilter.MaxFilter(5)), water)

    out = Image.new("RGB", raw.size, hex_rgb(a.land))
    out.paste(Image.new("RGB", raw.size, hex_rgb(a.water)), mask=water)
    out.paste(Image.new("RGB", raw.size, hex_rgb(a.shore)), mask=shore.point(lambda p: int(p * 0.8)))
    out.paste(Image.new("RGB", raw.size, hex_rgb(a.roads)), mask=roads.point(lambda p: int(p * a.road_opacity)))
    h = round(out.height * a.width / out.width)
    out = out.resize((a.width, h), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out, "JPEG", quality=82, optimize=True, progressive=True)

    places = []
    for p in a.place:
        name, lat, lon = p.rsplit(",", 2); lat, lon = float(lat), float(lon)
        x, y = tile_xy(lat, lon, z)
        places.append({"name": name, "lat": lat, "lon": lon,
                       "left": round((x - fx0) / (fx1 - fx0) * 100, 2), "top": round((y - fy0) / (fy1 - fy0) * 100, 2)})
    meta = {"image": os.path.basename(a.out), "width": a.width, "height": h, "bbox": [W, N, E, S], "zoom": z,
            "places": places, "credit": "Map data © OpenStreetMap contributors (https://www.openstreetmap.org/copyright)"}
    json.dump(meta, open(os.path.splitext(a.out)[0] + ".json", "w"), indent=1)
    print(f"wrote {a.out} ({a.width}x{h}, {count} tiles) and pin positions for {len(places)} places")


if __name__ == "__main__":
    main()
