"""Downloads movie posters into images/movies (and hero/phase images).

1. Get a free API key from https://www.omdbapi.com/apikey.aspx
2. Run:  python fetch_posters.py YOUR_KEY
"""
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("Usage: python fetch_posters.py YOUR_OMDB_KEY")
key = sys.argv[1]
root = Path(__file__).parent
movies_dir = root / "images" / "movies"
movies_dir.mkdir(parents=True, exist_ok=True)

card = re.compile(r'images/movies/([a-z0-9-]+)\.jpg".*?<h2>(.*?)</h2>\s*<span class="movie-year">(\d{4})', re.S)
for page in sorted(root.glob("phase*.html")):
    for slug, title, year in card.findall(page.read_text(encoding="utf-8")):
        title = unescape(title)
        url = "https://www.omdbapi.com/?" + urllib.parse.urlencode({"apikey": key, "t": title, "y": year})
        try:
            data = json.load(urllib.request.urlopen(url, timeout=20))
            poster = data.get("Poster")
            if not poster or poster == "N/A":
                print(f"NO POSTER  {title} ({year})")
                continue
            urllib.request.urlretrieve(poster, movies_dir / f"{slug}.jpg")
            print(f"OK  {title} ({year})  IMDb {data.get('imdbRating')}")
        except Exception as e:
            print(f"FAILED  {title} ({year}): {e}")

# Hero and phase card images reuse one poster each
extra = {
    "images/hero/hero.jpg": "avengers-endgame",
    "images/phases/phase1.jpg": "the-avengers",
    "images/phases/phase2.jpg": "avengers-age-of-ultron",
    "images/phases/phase3.jpg": "avengers-infinity-war",
    "images/phases/phase4.jpg": "spider-man-no-way-home",
    "images/phases/phase5.jpg": "the-fantastic-four-first-steps",
}
for dest, slug in extra.items():
    src = movies_dir / f"{slug}.jpg"
    if src.exists():
        (root / dest).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, root / dest)
print("Done. Open index.html")
