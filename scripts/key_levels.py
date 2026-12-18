"""Compute the dashboard's key levels for ES, NQ, GC and CL from Databento CME Globex data.

Data: Databento GLBX.MDP3, front-month continuous contracts by volume (ES.v.0, NQ.v.0, GC.v.0,
CL.v.0). Hourly bars give the day and week levels; 1-minute bars give the overnight range and
the volume POC. All times are New York (ET).

A futures trading day runs 6:00 PM ET (previous calendar day) to 5:00 PM ET; Friday evening and
the weekend count toward Monday.
  Prev Day High / Low / Close  last completed trading day (full Globex session)
  Prev Day POC                 price with the most volume in that session (from 1-minute bars)
  Overnight High / Low         current trading day from 6:00 PM to 9:30 AM ET
  Prev Week High / Low         last completed Monday-Friday trading week
  Week Open                    first price of the current trading week (Sunday 6:00 PM ET)

Usage: DATABENTO_API_KEY=... python3 scripts/key_levels.py path/to/levels.json
The file is rewritten only when a level changes. An instrument that fails keeps its previous
values; the script never exits with an error for a data problem.
"""
import datetime as dt
import json
import os
import sys
from collections import defaultdict
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
RTH_OPEN = dt.time(9, 30)
DATASET = "GLBX.MDP3"
HOURLY_DAYS = 17     # always covers the full previous week
MINUTE_DAYS = 5      # covers the previous session even on a Monday morning

# root: (tick size, volume-profile bin size)
INSTRUMENTS = {
    "ES": (0.25, 1.0),
    "NQ": (0.25, 5.0),
    "GC": (0.10, 1.0),
    "CL": (0.01, 0.05),
}


# ---------------------------------------------------------------- level math (pure functions)

def trading_date(t):
    """CME trading day a bar belongs to (sessions start at 6 PM ET the day before)."""
    d = t.date()
    if t.hour >= 18:
        d += dt.timedelta(days=1)
    return d


def current_trading_date(now):
    d = trading_date(now)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def week_key(d):
    return d.isocalendar()[:2]


def snap(x, tick):
    return None if x is None else round(round(x / tick) * tick, 2)


def volume_poc(bars, bin_size, tick):
    """Point of control: spread each bar's volume evenly across its high-low range."""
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
    return snap((max(profile, key=profile.get) + 0.5) * bin_size, tick)


def by_session(bars):
    out = defaultdict(list)
    for b in bars:
        out[trading_date(b["t"])].append(b)
    return out


def compute_levels(hourly, minute, tick, bin_size, now):
    """hourly / minute: lists of {"t": bar start (aware ET), "o","h","l","c","v"}, oldest first."""
    cur = current_trading_date(now)
    hd = by_session(hourly)
    prev_days = sorted(d for d in hd if d < cur)
    if not prev_days:
        raise ValueError("no completed session in the data")
    prev = prev_days[-1]
    pd_bars = hd[prev]

    md = by_session(minute)
    on_bars = [b for b in md.get(cur, []) if not (b["t"].date() == cur and b["t"].time() >= RTH_OPEN)]

    cur_week = week_key(cur)
    prev_weeks = sorted({week_key(d) for d in hd if week_key(d) < cur_week})
    pw_bars = [b for d, bs in hd.items() if prev_weeks and week_key(d) == prev_weeks[-1] for b in bs]
    cw_bars = sorted((b for d, bs in hd.items() if week_key(d) == cur_week for b in bs), key=lambda b: b["t"])

    return {
        "pdh": snap(max(b["h"] for b in pd_bars), tick),
        "pdl": snap(min(b["l"] for b in pd_bars), tick),
        "prev_close": snap(pd_bars[-1]["c"], tick),
        "poc": volume_poc(md.get(prev) or pd_bars, bin_size, tick),
        "onh": snap(max(b["h"] for b in on_bars), tick) if on_bars else None,
        "onl": snap(min(b["l"] for b in on_bars), tick) if on_bars else None,
        "pwh": snap(max(b["h"] for b in pw_bars), tick) if pw_bars else None,
        "pwl": snap(min(b["l"] for b in pw_bars), tick) if pw_bars else None,
        "week_open": snap(cw_bars[0]["o"], tick) if cw_bars else None,
        "prev_session": prev.isoformat(),
    }


# ---------------------------------------------------------------- Databento

def _bars(client, root, schema, start, end):
    store = client.timeseries.get_range(
        dataset=DATASET, symbols=[f"{root}.v.0"], stype_in="continuous",
        schema=schema, start=start, end=end,
    )
    df = store.to_df()
    bars = []
    for ts, row in df.iterrows():
        bars.append({
            "t": ts.to_pydatetime().astimezone(ET),
            "o": float(row["open"]), "h": float(row["high"]),
            "l": float(row["low"]), "c": float(row["close"]),
            "v": float(row["volume"]),
        })
    bars.sort(key=lambda b: b["t"])
    return bars


def available_end(client, now):
    """Latest time this account may request; Databento rejects requests past it."""
    try:
        rng = client.metadata.get_dataset_range(DATASET)
        end = dt.datetime.fromisoformat(str(rng["end"]).replace("Z", "+00:00"))
        return min(end, now.astimezone(UTC))
    except Exception as exc:
        print(f"::warning::Could not read dataset range ({exc}); using now")
        return now.astimezone(UTC)


def main(path):
    key = os.environ.get("DATABENTO_API_KEY")
    if not key:
        print("::notice::DATABENTO_API_KEY not set; skipping")
        return
    import databento as db

    client = db.Historical(key)
    now = dt.datetime.now(ET)
    end = available_end(client, now)
    # Levels are computed as of the latest data the account can see.
    as_of = end.astimezone(ET)

    try:
        with open(path) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}

    instruments = {}
    for root, (tick, bin_size) in INSTRUMENTS.items():
        try:
            hourly = _bars(client, root, "ohlcv-1h", end - dt.timedelta(days=HOURLY_DAYS), end)
            minute = _bars(client, root, "ohlcv-1m", end - dt.timedelta(days=MINUTE_DAYS), end)
            instruments[root] = compute_levels(hourly, minute, tick, bin_size, as_of)
        except Exception as exc:
            print(f"::warning::{root}: could not compute levels ({exc}); keeping previous values")
            if root in old.get("instruments", {}):
                instruments[root] = old["instruments"][root]

    if not instruments:
        print("::warning::No levels computed")
        return

    cur = current_trading_date(as_of)
    new = {
        "session": cur.isoformat(),
        "overnight_complete": as_of >= dt.datetime.combine(cur, RTH_OPEN, ET),
        "instruments": instruments,
    }
    if all(old.get(k) == v for k, v in new.items()):
        print("No level changed")
        return

    new["updated"] = now.isoformat(timespec="minutes")
    new["data_through"] = as_of.isoformat(timespec="minutes")
    new["source"] = "Databento CME Globex (GLBX.MDP3), front-month by volume"
    with open(path, "w") as f:
        json.dump(new, f, indent=2)
        f.write("\n")
    for root, lv in instruments.items():
        print(root, json.dumps(lv))


if __name__ == "__main__":
    main(sys.argv[1])
