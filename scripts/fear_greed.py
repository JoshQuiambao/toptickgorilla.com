"""Fetch CNN's Fear & Greed index and write it to a JSON file when the score moves.

Usage: python3 scripts/fear_greed.py path/to/fear-greed.json
Exits 0 even when CNN can't be reached, so a temporary outage doesn't fail the workflow.
"""
import json
import sys
import urllib.request

URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://edition.cnn.com/",
    "Origin": "https://edition.cnn.com",
}


def main(path):
    try:
        req = urllib.request.Request(URL, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as res:
            fg = json.load(res)["fear_and_greed"]
    except Exception as exc:  # network error, blocked, or format change
        print(f"::warning::Could not fetch Fear & Greed from CNN: {exc}")
        return

    def num(key):
        v = fg.get(key)
        return round(float(v), 1) if v is not None else None

    new = {
        "score": num("score"),
        "rating": fg.get("rating"),
        "timestamp": fg.get("timestamp"),
        "previous_close": num("previous_close"),
        "previous_1_week": num("previous_1_week"),
        "previous_1_month": num("previous_1_month"),
        "previous_1_year": num("previous_1_year"),
        "source": "CNN Business Fear & Greed Index",
    }
    if new["score"] is None:
        print("::warning::CNN response had no score")
        return

    try:
        with open(path) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}

    moved = (old.get("score") is None
             or round(old["score"]) != round(new["score"])
             or old.get("rating") != new["rating"])
    if not moved:
        print(f"No move: still {round(new['score'])} ({new['rating']})")
        return

    with open(path, "w") as f:
        json.dump(new, f, indent=2)
        f.write("\n")
    print(f"Moved to {round(new['score'])} ({new['rating']})")


if __name__ == "__main__":
    main(sys.argv[1])
