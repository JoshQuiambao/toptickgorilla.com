"""Did the 8AM ORB trigger today? Runs the site's 8AM ORB rules on real CME data for ES and NQ.

Rules (the same ones the Playbook, the Clanker replay and the Field Guide teach):
  Range    the 8:00-8:15 AM ET 15-minute candle: its high, its low and its middle
  Break    a 1-minute bar trades above the high (long) or below the low (short), from 8:15 on
  Entry    after the break, the first retest of the middle at or after the 9:30 AM bell, filled at the middle
  Stop     one tick past the far side of the 15-minute candle's wick
  Target   2R
  No trade if both sides of the range break before an entry, or nothing fills by 11:00 AM
  Flat     any open trade is closed at 11:00 AM (the bot's trading window)
When a 1-minute bar touches both the stop and the target, the stop is assumed to come first.

Data: Databento GLBX.MDP3, front month by volume (ES.v.0, NQ.v.0), 1-minute bars.
Usage: DATABENTO_API_KEY=... python3 scripts/orb_daily.py path/to/orb.json
The file keeps the last KEEP sessions per symbol. A data problem never fails the run.
"""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
DATASET = "GLBX.MDP3"
SYMBOLS = {"ES": (0.25, 50.0), "NQ": (0.25, 20.0)}   # tick size, $ per point
KEEP = 30            # sessions kept per symbol
BACKFILL_DAYS = 45   # calendar days fetched when history is short
RANGE_START, RANGE_END = dt.time(8, 0), dt.time(8, 15)
BELL, CLOSE = dt.time(9, 30), dt.time(11, 0)
CHART_START = dt.time(7, 30)


def snap(x, tick):
    return round(round(x / tick) * tick, 2)


def hm(t):
    return f"{t.hour}:{t.minute:02d}"


def five_minute(bars, end):
    """5-minute candles from CHART_START up to `end` for the chart."""
    out = {}
    for b in bars:
        if not (CHART_START <= b["t"].time() < end):
            continue
        k = b["t"].replace(minute=b["t"].minute - b["t"].minute % 5, second=0, microsecond=0)
        c = out.get(k)
        if c is None:
            out[k] = [k, b["o"], b["h"], b["l"], b["c"]]
        else:
            c[2] = max(c[2], b["h"]); c[3] = min(c[3], b["l"]); c[4] = b["c"]
    return [[hm(k), o, h, l, c] for k, o, h, l, c in sorted(out.values(), key=lambda v: v[0])]


def run_session(bars, tick, point_value, data_through=None):
    """Apply the rules to one session's 1-minute bars (ET, sorted). Returns a dict for the page."""
    day = bars[0]["t"].date()
    rng = [b for b in bars if RANGE_START <= b["t"].time() < RANGE_END]
    res = {"date": day.isoformat()}
    complete = data_through is None or data_through.time() >= CLOSE or data_through.date() > day
    if not complete and data_through.time() < RANGE_END:
        res.update(status="building", note="The 8:00-8:15 range is still forming.")
        res["bars"] = five_minute(bars, CLOSE)
        return res
    if not rng:
        return None
    H, L = max(b["h"] for b in rng), min(b["l"] for b in rng)
    mid = snap((H + L) / 2, tick)
    res.update(high=H, low=L, mid=mid, range_pts=round(H - L, 2))

    broke = {}          # "high"/"low" -> time
    side = None
    trade = None
    end_t = CLOSE
    for b in bars:
        t = b["t"].time()
        if t < RANGE_END:
            continue
        if t >= CLOSE:
            break
        if trade is None:
            if b["h"] > H and "high" not in broke:
                broke["high"] = b["t"]
            if b["l"] < L and "low" not in broke:
                broke["low"] = b["t"]
            if len(broke) == 2:
                first = min(broke, key=broke.get)
                res.update(status="no_trade", dir=("LONG" if first == "high" else "SHORT"),
                           break_t=hm(broke[first]),
                           note=f"Broke the {first} at {hm(broke[first])}, then the "
                                f"{'low' if first == 'high' else 'high'} at "
                                f"{hm(broke['low' if first == 'high' else 'high'])} before any entry. "
                                "Both sides broke: no trade.")
                end_t = min(CLOSE, (b["t"] + dt.timedelta(minutes=30)).time()) if t < dt.time(10, 30) else CLOSE
                break
            if side is None and broke:
                side = next(iter(broke))
                continue                       # the retest has to come after the break bar
            if side and t >= BELL and b["l"] <= mid <= b["h"]:
                long = side == "high"
                stop = snap(L - tick, tick) if long else snap(H + tick, tick)
                risk = abs(mid - stop)
                target = snap(mid + 2 * risk if long else mid - 2 * risk, tick)
                trade = {"long": long, "entry_t": b["t"], "stop": stop, "target": target, "risk": risk}
                res.update(dir="LONG" if long else "SHORT", break_t=hm(broke[side]), entry=mid,
                           entry_t=hm(b["t"]), stop=stop, target=target, risk_pts=round(risk, 2))
                if (b["l"] <= stop) if long else (b["h"] >= stop):
                    res.update(status="loss", exit=stop, exit_t=hm(b["t"]))
                    break
                continue
        else:
            long = trade["long"]
            if (b["l"] <= trade["stop"]) if long else (b["h"] >= trade["stop"]):
                res.update(status="loss", exit=trade["stop"], exit_t=hm(b["t"]))
                break
            if (b["h"] >= trade["target"]) if long else (b["l"] <= trade["target"]):
                res.update(status="win", exit=trade["target"], exit_t=hm(b["t"]))
                break
            res["last"] = b["c"]

    if "status" not in res:
        last = [b for b in bars if RANGE_END <= b["t"].time() < CLOSE]
        if not complete:
            if trade:
                res["status"] = "live"
            elif side:
                res.update(status="broke", dir="LONG" if side == "high" else "SHORT", break_t=hm(broke[side]))
            else:
                res["status"] = "waiting"
        elif trade and last:
            res.update(status="flat", exit=last[-1]["c"], exit_t="11:00")
        elif side:
            res.update(status="no_trade", dir="LONG" if side == "high" else "SHORT", break_t=hm(broke[side]),
                       note=f"Broke the {side} at {hm(broke[side])} but never retested the middle "
                            "after the 9:30 bell before 11:00. No trade.")
        else:
            res.update(status="no_trade", note="Never broke the range before 11:00. No trade.")

    if "exit" in res and "entry" in res:
        pts = (res["exit"] - res["entry"]) * (1 if res["dir"] == "LONG" else -1)
        res["pts"] = round(pts, 2)
        res["r"] = round(pts / res["risk_pts"], 2) if res["risk_pts"] else 0
        res["usd_1"] = round(pts * point_value, 2)
    if "note" not in res:
        res["note"] = describe(res)
    if res["status"] in ("win", "loss"):
        h, m = map(int, res["exit_t"].split(":"))
        end_t = min(CLOSE, (dt.datetime.combine(day, dt.time(h, m)) + dt.timedelta(minutes=30)).time())
    res["bars"] = five_minute(bars, end_t)
    return res


def describe(r):
    s = r["status"]
    if s == "waiting":
        return f"Range set: {r['low']:g} to {r['high']:g}, middle {r['mid']:g}. Waiting for a break."
    edge = "high" if r.get("dir") == "LONG" else "low"
    if s == "broke":
        return (f"Broke the {edge} at {r['break_t']}. Waiting for a retest of the middle "
                f"({r['mid']:g}) at or after the 9:30 bell.")
    head = (f"Broke the {edge} at {r['break_t']}, retested the middle after the bell and filled "
            f"{r['dir'].lower()} at {r['entry']:g} ({r['entry_t']}).")
    if s == "live":
        return head + f" In the trade: stop {r['stop']:g}, target {r['target']:g}."
    if s == "win":
        return head + f" Target hit at {r['exit_t']}: +2R."
    if s == "loss":
        return head + f" Stopped out at {r['exit_t']}: -1R."
    if s == "flat":
        return head + f" Closed at 11:00 at {r['exit']:g}."
    return ""


# ---------------------------------------------------------------- Databento

def fetch(client, root, start, end):
    store = client.timeseries.get_range(dataset=DATASET, symbols=[f"{root}.v.0"], stype_in="continuous",
                                        schema="ohlcv-1m", start=start, end=end)
    bars = []
    for ts, row in store.to_df().iterrows():
        t = ts.to_pydatetime().astimezone(ET)
        if CHART_START <= t.time() < CLOSE and t.weekday() < 5:
            bars.append({"t": t, "o": float(row["open"]), "h": float(row["high"]),
                         "l": float(row["low"]), "c": float(row["close"])})
    bars.sort(key=lambda b: b["t"])
    return bars


def available_end(client, now):
    try:
        rng = client.metadata.get_dataset_range(DATASET)
        end = dt.datetime.fromisoformat(str(rng["end"]).replace("Z", "+00:00"))
        return min(end, now.astimezone(UTC))
    except Exception as exc:
        print(f"::warning::Could not read dataset range ({exc}); using now")
        return now.astimezone(UTC)


def by_day(bars):
    days = {}
    for b in bars:
        days.setdefault(b["t"].date(), []).append(b)
    return days


def summary(days):
    done = [d for d in days if d["status"] in ("win", "loss", "flat")]
    wins = sum(d["status"] == "win" for d in done)
    return {"sessions": len([d for d in days if d["status"] not in ("building", "waiting", "broke", "live")]),
            "trades": len(done), "wins": wins, "losses": sum(d["status"] == "loss" for d in done),
            "net_r": round(sum(d.get("r", 0) for d in done), 2)}


def main(path):
    key = os.environ.get("DATABENTO_API_KEY")
    if not key:
        print("::notice::DATABENTO_API_KEY not set; skipping")
        return
    import databento as db

    client = db.Historical(key)
    now = dt.datetime.now(ET)
    end = available_end(client, now)
    through = end.astimezone(ET)
    try:
        with open(path) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}

    out = {}
    for root, (tick, pv) in SYMBOLS.items():
        hist = {d["date"]: d for d in old.get("symbols", {}).get(root, {}).get("days", [])}
        settled = [d for d in hist.values() if d["status"] not in ("building", "waiting", "broke", "live")]
        back = BACKFILL_DAYS if len(settled) < 15 else 4
        try:
            bars = fetch(client, root, end - dt.timedelta(days=back), end)
            for day, bs in by_day(bars).items():
                r = run_session(bs, tick, pv, through if day == through.date() else None)
                if r:
                    hist[r["date"]] = r
        except Exception as exc:
            print(f"::warning::{root}: could not update ({exc}); keeping previous sessions")
        days = sorted(hist.values(), key=lambda d: d["date"], reverse=True)[:KEEP]
        if days:
            out[root] = {"tick": tick, "point_value": pv, "summary": summary(days), "days": days}

    if not out:
        print("::warning::No sessions computed")
        return
    new = {"symbols": out}
    if old.get("symbols") == out:
        print("No change")
        return
    new["updated"] = now.isoformat(timespec="minutes")
    new["data_through"] = through.isoformat(timespec="minutes")
    new["source"] = "Databento CME Globex (GLBX.MDP3), front month by volume, 1-minute bars"
    with open(path, "w") as f:
        json.dump(new, f, separators=(",", ":"))
        f.write("\n")
    for root, v in out.items():
        d = v["days"][0]
        print(root, d["date"], d["status"], d.get("note", ""))


if __name__ == "__main__":
    main(sys.argv[1])
