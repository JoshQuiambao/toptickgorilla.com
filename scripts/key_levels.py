"""Compute daily key levels for ES, NQ, GC and CL futures and write them to a JSON file.

Data: Yahoo Finance front-month continuous futures (ES=F, NQ=F, GC=F, CL=F), 15-minute bars
for ranges and 5-minute bars for the volume profile. All times are New York (ET).

A futures trading day runs 6:00 PM ET (previous calendar day) to 5:00 PM ET.
  Prev Day High/Low/Close  the last completed trading day (full Globex session)
  Prev Day POC             price with the most volume in that session (estimated from 5-minute bars)
  Overnight High/Low       the current trading day from 6:00 PM to 9:30 AM ET
  Prev Week High/Low       the last completed Monday-Friday trading week
  Week Open                the first price of the current trading week (Sunday 6:00 PM ET)

Usage: python3 scripts/key_levels.py path/to/levels.json
The file is rewritten only when a level changes. If a symbol can't be fetched, its previous
values are kept and a warning is printed; the script never exits with an error for that.
"""
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from collections import defaultdict
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# symbol: (Yahoo ticker, tick size, volume-profile bin size)
SYMBOLS = {
    "ES": ("ES=F", 0.25, 1.0),
    "NQ": ("NQ=F", 0.25, 5.0),
    "GC": ("GC=F", 0.10, 1.0),
    "CL": ("CL=F", 0.01, 0.05),
}
RTH_OPEN = dt.time(9, 30)


class Yahoo:
    """Minimal Yahoo Finance client: a cookie + crumb session, retries on rate limits."""

    def __init__(self):
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
        self.opener.addheaders = [("User-Agent", UA), ("Accept", "*/*"), ("Accept-Language", "en-US,en;q=0.9")]
        self.crumb = None
        try:
            self.opener.open("https://fc.yahoo.com", timeout=20)
        except urllib.error.HTTPError:
            pass  # fc.yahoo.com answers 404 but still sets the session cookie
        except Exception as exc:
            print(f"cookie request failed: {exc}")
        try:
            self.crumb = self.opener.open("https://query2.finance.yahoo.com/v1/test/getcrumb", timeout=20).read().decode().strip()
        except Exception as exc:
            print(f"crumb request failed: {exc}")

    def chart(self, ticker, interval, rng):
        params = {"interval": interval, "range": rng, "includePrePost": "true"}
        if self.crumb:
            params["crumb"] = self.crumb
        last = None
        for attempt in range(4):
            host = "query2" if attempt % 2 == 0 else "query1"
            url = f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ticker)}?{urllib.parse.urlencode(params)}"
            try:
                with self.opener.open(url, timeout=30) as res:
                    return json.load(res)["chart"]["result"][0]
            except urllib.error.HTTPError as exc:
                last = exc
                if exc.code not in (429, 500, 502, 503):
                    raise
                time.sleep(3 * (attempt + 1))
        raise last


YAHOO = None


def fetch(ticker, interval, rng):
    global YAHOO
    if YAHOO is None:
        YAHOO = Yahoo()
    result = YAHOO.chart(ticker, interval, rng)
    time.sleep(1)
    quote = result["indicators"]["quote"][0]
    bars = []
    for i, ts in enumerate(result.get("timestamp") or []):
        o, h, l, c = (quote[k][i] for k in ("open", "high", "low", "close"))
        if None in (o, h, l, c):
            continue
        bars.append({"t": dt.datetime.fromtimestamp(ts, ET), "o": o, "h": h, "l": l, "c": c,
                     "v": quote["volume"][i] or 0})
    return bars


def trading_date(t):
    """CME trading day a timestamp belongs to (sessions start at 6 PM ET the day before)."""
    d = t.date()
    if t.hour >= 18:
        d += dt.timedelta(days=1)
    return d


def current_trading_date(now):
    d = trading_date(now)
    while d.weekday() >= 5:  # Friday evening / weekend belong to Monday's session
        d += dt.timedelta(days=1)
    return d


def week_key(d):
    return d.isocalendar()[:2]


def poc(bars, bin_size, tick):
    """Volume point of control: spread each bar's volume evenly across its high-low range."""
    profile = defaultdict(float)
    for b in bars:
        if not b["v"]:
            continue
        lo, hi = int(b["l"] // bin_size), int(b["h"] // bin_size)
        share = b["v"] / (hi - lo + 1)
        for k in range(lo, hi + 1):
            profile[k] += share
    if not profile:
        return None
    best = max(profile, key=profile.get)
    return snap((best + 0.5) * bin_size, tick)


def snap(x, tick):
    if x is None:
        return None
    return round(round(x / tick) * tick, 2)


def levels_for(ticker, tick, bin_size, now):
    bars = fetch(ticker, "15m", "1mo")
    if not bars:
        raise ValueError("no bars returned")
    by_day = defaultdict(list)
    for b in bars:
        by_day[trading_date(b["t"])].append(b)

    cur = current_trading_date(now)
    prev_days = sorted(d for d in by_day if d < cur)
    if not prev_days:
        raise ValueError("no completed session in data")
    prev = prev_days[-1]
    pd_bars = by_day[prev]

    on_bars = [b for b in by_day.get(cur, [])
               if not (b["t"].date() == cur and b["t"].time() >= RTH_OPEN)]

    cur_week = week_key(cur)
    prev_weeks = sorted({week_key(d) for d in by_day if week_key(d) < cur_week})
    pw_bars = [b for d, bs in by_day.items() if prev_weeks and week_key(d) == prev_weeks[-1] for b in bs]
    cw_bars = sorted((b for d, bs in by_day.items() if week_key(d) == cur_week for b in bs),
                     key=lambda b: b["t"])

    # Volume profile from finer bars; fall back to 15-minute bars if 5-minute data is missing.
    try:
        fine = [b for b in fetch(ticker, "5m", "5d") if trading_date(b["t"]) == prev]
    except Exception:
        fine = []

    return {
        "pdh": snap(max(b["h"] for b in pd_bars), tick),
        "pdl": snap(min(b["l"] for b in pd_bars), tick),
        "prev_close": snap(pd_bars[-1]["c"], tick),
        "poc": poc(fine or pd_bars, bin_size, tick),
        "onh": snap(max(b["h"] for b in on_bars), tick) if on_bars else None,
        "onl": snap(min(b["l"] for b in on_bars), tick) if on_bars else None,
        "pwh": snap(max(b["h"] for b in pw_bars), tick) if pw_bars else None,
        "pwl": snap(min(b["l"] for b in pw_bars), tick) if pw_bars else None,
        "week_open": snap(cw_bars[0]["o"], tick) if cw_bars else None,
        "prev_session": prev.isoformat(),
    }


def main(path):
    now = dt.datetime.now(ET)
    try:
        with open(path) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    old_inst = old.get("instruments", {})

    cur = current_trading_date(now)
    instruments = {}
    for sym, (ticker, tick, bin_size) in SYMBOLS.items():
        try:
            instruments[sym] = levels_for(ticker, tick, bin_size, now)
        except Exception as exc:
            print(f"::warning::{sym}: could not compute levels ({exc}); keeping previous values")
            if sym in old_inst:
                instruments[sym] = old_inst[sym]

    if not instruments:
        print("::warning::No levels computed")
        return

    new = {
        "session": cur.isoformat(),
        "overnight_complete": now >= dt.datetime.combine(cur, RTH_OPEN, ET),
        "instruments": instruments,
    }
    if {k: old.get(k) for k in new} == new:
        print("No level changed")
        return

    new["updated"] = now.isoformat(timespec="minutes")
    new["source"] = "Yahoo Finance front-month futures (ES=F, NQ=F, GC=F, CL=F)"
    with open(path, "w") as f:
        json.dump(new, f, indent=2)
        f.write("\n")
    for sym, lv in instruments.items():
        print(sym, json.dumps(lv))


if __name__ == "__main__":
    main(sys.argv[1])
