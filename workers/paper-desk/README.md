# Paper Desk server

Cloudflare Worker + one SQLite Durable Object behind the site's Paper Desk (`#desk`).

- **Prices:** CME Globex ES and GC (continuous front month, `ES.v.0` / `GC.v.0`) from Databento's
  historical API, 1-second and 1-minute bars, held 15 minutes behind real time (`DELAY_MIN`).
  All visitors share one cached feed, so Databento is called about every 2 seconds per market
  while someone is watching, never once per visitor.
- **Timeframes:** the site builds 1m-1W candles from 1-second bars plus `/history` (1-minute for 3 days,
  hourly for 30 days, daily for 2 years; hourly and daily load only when someone opens those timeframes).
  1000-tick bars come from Databento `trades`, fetched only while someone is on that timeframe.
- **Fills are decided here, not in the browser:** market orders fill at the last price, stops at the
  stop (or the bar's open if price gaps through), targets at the target; if one 1-second bar touches
  both, the stop counts. $5 per contract round trip. One position per market per player, 1-10 contracts.
- **Accounts:** a trader name and a random token kept in the visitor's browser (only its SHA-256 is
  stored). $50,000 start, resettable. Max 5 new names per IP per day.
- **Leaderboard:** realized P&L for the current trading day (6 PM to 5 PM ET) and week.

## Deploy

The `Paper Desk server` GitHub Action deploys on every change here. It needs three repository secrets:
`CLOUDFLARE_API_TOKEN` (template "Edit Cloudflare Workers"), `CLOUDFLARE_ACCOUNT_ID`, and the existing
`DATABENTO_API_KEY`. It writes the Worker's address to `paper.json` on the `data` branch, which the site reads.

## Run locally

```
npx wrangler@4 dev
```
with a `.dev.vars` file (not committed) holding `DATABENTO_API_KEY=...`, plus `DEV=1` to allow
`http://localhost` origins. `FORCE_OPEN=1` (only with `DEV=1`) skips the market-hours check.
On the site, set `localStorage.ttgPaperApi = 'http://127.0.0.1:8787'` to point the desk at it.
