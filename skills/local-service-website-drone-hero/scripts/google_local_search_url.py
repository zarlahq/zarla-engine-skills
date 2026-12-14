#!/usr/bin/env python3
"""Build a Google search URL that shows results as someone in a given place would see them.

Usage: python3 google_local_search_url.py "roof repair seattle" "Seattle,Washington,United States" [--gl us] [--hl en]

The place is Google's canonical name: "City,State or Region,Country" with no spaces after the commas.
Open the printed URL in a real browser (Claude in Chrome or the built-in browser).
"""
import argparse, base64, urllib.parse

KEY = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def uule(place):
    raw = place.encode("utf-8")
    if len(raw) >= len(KEY):
        raise SystemExit("Place name too long; shorten it.")
    return "w+CAIQICI" + KEY[len(raw)] + base64.b64encode(raw).decode().rstrip("=")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query"); ap.add_argument("place")
    ap.add_argument("--gl", default="us"); ap.add_argument("--hl", default="en")
    a = ap.parse_args()
    print(f"https://www.google.com/search?q={urllib.parse.quote_plus(a.query)}&gl={a.gl}&hl={a.hl}&uule={uule(a.place)}")


if __name__ == "__main__":
    main()
