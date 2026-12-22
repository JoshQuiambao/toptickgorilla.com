// TopTickGorilla Paper Desk: delayed ES and Gold prices from Databento, paper accounts,
// server-side fills (stops and targets are decided here, never by the browser) and a leaderboard.
// One Durable Object ("desk") holds the feed buffer and the SQLite tables.

const DATASET = 'GLBX.MDP3';
export const SYMS = {
  ES: { root: 'ES', tick: 0.25, pv: 50, maxDist: 200 },
  GC: { root: 'GC', tick: 0.1, pv: 100, maxDist: 150 },
};
// 1-second bars are kept for 40 minutes; 1-minute history is refreshed every 5 minutes up to 30 minutes back,
// so the two always overlap and the chart has no gap.
const START = 50000, FEE = 5, MAXQ = 10, S1_WINDOW = 30 * 60e3, S1_KEEP = 40 * 60e3, DAY = 86400e3;
const WIPE = 1; // leaderboard wipe version
// longer history for the 15m-1W timeframes; hourly and daily bars are only fetched when someone asks for them
const HIST = { m1: { schema: 'ohlcv-1m', span: 3 * DAY, every: 60e3 }, h1: { schema: 'ohlcv-1h', span: 30 * DAY, every: 10 * 60e3 }, d1: { schema: 'ohlcv-1d', span: 730 * DAY, every: 60 * 60e3 } };
// older history, a chunk at a time, when someone scrolls the chart back (CME data on Databento starts in June 2010)
const BACK = { m1: 2 * DAY, h1: 60 * DAY, d1: 1100 * DAY }, DATA_START = Date.UTC(2010, 5, 7);
// 1000-tick bars are built from Databento trades, only while someone is watching that timeframe
const TICKS = 1000, TICK_KEEP = 150, TICK_BACK = 8 * 3600e3;

// ---------- time (US/Eastern) ----------
const etFmt = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hourCycle: 'h23', weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
export function et(ms) { const p = {}; for (const x of etFmt.formatToParts(new Date(ms))) p[x.type] = x.value; return { wd: WD.indexOf(p.weekday), h: +p.hour % 24, m: +p.minute, date: `${p.year}-${p.month}-${p.day}` }; }
// CME Globex: Sunday 6 PM to Friday 5 PM ET, with a daily break from 5 to 6 PM.
export function marketOpen(ms) { const e = et(ms); if (e.wd === 6) return false; if (e.wd === 5 && e.h >= 17) return false; if (e.wd === 0 && e.h < 18) return false; return e.h !== 17; }
// The session that opens at 6 PM belongs to the next calendar day.
export function tradeDay(ms) { return et(ms + 6 * 3600e3).date; }
export function tradeWeek(ms) { const d = tradeDay(ms), dt = new Date(d + 'T12:00:00Z'), wd = (dt.getUTCDay() + 6) % 7; dt.setUTCDate(dt.getUTCDate() - wd); return dt.toISOString().slice(0, 10); }

const snap = (x, tick) => Math.round(Math.round(x / tick) * tick * 1e6) / 1e6;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const err = (msg, status = 400) => json({ error: msg }, status);
const POLLS = { members: { answers: ['yes', 'maybe', 'no'], prices: ['5', '10', '20', '30'] } };
async function sha256(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
const BAD = /(fuck|shit|cunt|nigg|fag|bitch|whore|slut|rape|nazi|hitler|retard|kike|spic|chink)/i;

// ---------- Databento (historical HTTP API, CSV) ----------
export function mergeBars(old, nb) { if (!nb.length) return old; const t0 = nb[0].t; let k = old.length; while (k > 0 && old[k - 1].t >= t0) k--; return old.slice(0, k).concat(nb); }
function pxNum(s) { const v = Number(s); return v > 1e7 ? v / 1e9 : v; }
function tsMs(s) { return /T/.test(s) ? Date.parse(s) : Number(BigInt(s) / 1000000n); }
export function parseCsv(txt) {
  const lines = txt.split('\n'); if (lines.length < 2) return [];
  const h = lines[0].trim().split(','), I = k => h.indexOf(k), it = I('ts_event'), io = I('open'), ih = I('high'), il = I('low'), ic = I('close'), iv = I('volume'), ip = I('price');
  const out = [];
  for (let i = 1; i < lines.length; i++) { const l = lines[i]; if (!l) continue; const c = l.split(',');
    if (ip >= 0) { out.push({ t: tsMs(c[it]), p: pxNum(c[ip]) }); continue; }
    out.push({ t: tsMs(c[it]), o: pxNum(c[io]), h: pxNum(c[ih]), l: pxNum(c[il]), c: pxNum(c[ic]), v: +c[iv] || 0 }); }
  out.sort((a, b) => a.t - b.t); return out;
}

export class Desk {
  constructor(state, env) {
    this.state = state; this.env = env; this.sql = state.storage.sql;
    this.delay = (env.DELAY_MIN !== undefined && isFinite(+env.DELAY_MIN) ? +env.DELAY_MIN : 15) * 60e3;
    this.feed = {}; for (const k in SYMS) this.feed[k] = { s1: [], s1End: 0, poll: 0, m1: [], m1At: 0, h1: [], h1At: 0, d1: [], d1At: 0, pending: null, tk: null, tkWant: 0 };
    this.avail = { end: 0, at: 0 }; this.lastOrder = new Map(); this.back = new Map();
    this.forceOpen = env.DEV === '1' && env.FORCE_OPEN === '1'; // local testing only
    this.sql.exec(`CREATE TABLE IF NOT EXISTS players(id TEXT PRIMARY KEY, token TEXT UNIQUE, name TEXT UNIQUE COLLATE NOCASE, created INTEGER, balance REAL, trades INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, resets INTEGER DEFAULT 0)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS positions(id INTEGER PRIMARY KEY AUTOINCREMENT, player TEXT, sym TEXT, side INTEGER, qty INTEGER, entry REAL, sl REAL, tp REAL, opened INTEGER, checked INTEGER, status TEXT, exit REAL, closed INTEGER, reason TEXT, pnl REAL, day TEXT, week TEXT)`);
    this.sql.exec(`CREATE INDEX IF NOT EXISTS pos_open ON positions(status, sym)`);
    this.sql.exec(`CREATE INDEX IF NOT EXISTS pos_player ON positions(player, id)`);
    this.sql.exec(`CREATE INDEX IF NOT EXISTS pos_day ON positions(day)`);
    this.sql.exec(`CREATE INDEX IF NOT EXISTS pos_week ON positions(week)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, player TEXT, sym TEXT, side INTEGER, qty INTEGER, type TEXT, price REAL, stop REAL, target REAL, created INTEGER, checked INTEGER, status TEXT, pos INTEGER)`);
    this.sql.exec(`CREATE INDEX IF NOT EXISTS ord_work ON orders(status, sym)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS regs(ip TEXT, day TEXT, n INTEGER, PRIMARY KEY(ip, day))`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS subs(email TEXT PRIMARY KEY COLLATE NOCASE, created INTEGER, src TEXT, country TEXT)`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS subips(ip TEXT, day TEXT, n INTEGER, PRIMARY KEY(ip, day))`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS votes(poll TEXT, voter TEXT, answer TEXT, price TEXT, country TEXT, created INTEGER, PRIMARY KEY(poll, voter))`);
    // One-time wipes: bump WIPE to clear the leaderboard (finished trades) and put every account back to the start.
    this.sql.exec(`CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v INTEGER)`);
    const wiped = this.sql.exec(`SELECT v FROM meta WHERE k='wipe'`).toArray();
    if ((wiped.length ? wiped[0].v : 0) < WIPE) {
      this.sql.exec(`DELETE FROM positions WHERE status='closed'`);
      this.sql.exec(`UPDATE players SET balance=?, trades=0, wins=0`, START);
      this.sql.exec(`INSERT OR REPLACE INTO meta(k, v) VALUES('wipe', ?)`, WIPE);
    }
  }

  async db(path, params, post) {
    const base = this.env.DB_BASE || 'https://hist.databento.com';
    const init = { headers: { Authorization: 'Basic ' + btoa(this.env.DATABENTO_API_KEY + ':') }, signal: AbortSignal.timeout(path.startsWith('metadata') ? 4000 : 9000) };
    let url = `${base}/v0/${path}`;
    if (post) { init.method = 'POST'; init.headers['Content-Type'] = 'application/x-www-form-urlencoded'; init.body = new URLSearchParams(params).toString(); }
    else url += '?' + new URLSearchParams(params);
    const r = await fetch(url, init);
    if (!r.ok) throw new Error(`${path} ${r.status} ${(await r.text()).slice(0, 200)}`);
    return r;
  }
  async bars(sym, schema, start, end) {
    if (end - start < 1000) return [];
    const r = await this.db('timeseries.get_range', { dataset: DATASET, symbols: SYMS[sym].root + '.v.0', stype_in: 'continuous', schema, start: new Date(start).toISOString(), end: new Date(end).toISOString(), encoding: 'csv', pretty_px: 'true', pretty_ts: 'false', map_symbols: 'false' }, true);
    return parseCsv(await r.text());
  }
  // The data clock: real time minus the delay, never past what Databento has published.
  async dataEnd() {
    const want = Date.now() - this.delay;
    // re-check every minute, or every 10 seconds while Databento's published end is what holds us back
    if (Date.now() - this.avail.at > (this.avail.end && this.avail.end < want ? 10e3 : 60e3)) {
      this.avail.at = Date.now();
      try { const j = await (await this.db('metadata.get_dataset_range', { dataset: DATASET })).json(); const e = Date.parse(j.end || (j.schema && j.schema['ohlcv-1s'] && j.schema['ohlcv-1s'].end)); if (e) this.avail = { end: e, at: Date.now() }; }
      catch (e) { this.avail.at = Date.now(); }
    }
    return this.avail.end ? Math.min(want, this.avail.end) : want;
  }

  isOpen(ms) { return this.forceOpen || marketOpen(ms); }
  fresh(sym, now) { const s = this.feed[sym].s1; return s.length && now - s[s.length - 1].t < 5 * 60e3; }
  last(sym) { const s = this.feed[sym].s1; return s.length ? s[s.length - 1].c : null; }

  ensure(sym) {
    const f = this.feed[sym];
    if (f.pending && Date.now() - f.pendingAt < 15000) return f.pending;
    const gap = this.isOpen(Date.now() - this.delay) ? 2000 : 60e3;
    if (Date.now() - f.poll < gap && f.s1End) return Promise.resolve();
    f.pendingAt = Date.now();
    f.pending = (async () => {
      try {
        const end = await this.dataEnd();
        let start = f.s1End;
        if (!start) {
          start = end - S1_WINDOW;
          // positions left open while the desk slept: walk them forward on 1-minute bars first
          const r = this.sql.exec(`SELECT MIN(m) m FROM (SELECT MIN(checked) m FROM positions WHERE status='open' AND sym=? UNION ALL SELECT MIN(checked) m FROM orders WHERE status='working' AND sym=?)`, sym, sym).one();
          if (r && r.m && r.m < start) { const ob = await this.bars(sym, 'ohlcv-1m', Math.max(r.m + 1, end - 3 * 86400e3), start); this.fillOrders(sym, ob); this.resolve(sym, ob, true); }
        }
        const nb = await this.bars(sym, 'ohlcv-1s', start, end);
        const lastT = f.s1.length ? f.s1[f.s1.length - 1].t : 0;
        for (const b of nb) if (b.t > lastT) f.s1.push(b);
        const cut = end - S1_KEEP; let k = 0; while (k < f.s1.length && f.s1[k].t < cut) k++; if (k) f.s1.splice(0, k);
        f.s1End = end; f.poll = Date.now();
        this.fillOrders(sym, nb); this.resolve(sym, nb, false);
        // 1-minute history reaches at least 30 minutes back from now, so it always overlaps the 40 minutes of 1-second bars
        if (Date.now() - f.m1At > HIST.m1.every) await this.hist(sym, 'm1', end - S1_WINDOW + 60e3);
        if (Date.now() - f.tkWant < 120e3) await this.ticks(sym, end); else f.tk = null;
      } catch (e) { f.poll = Date.now(); f.error = String(e.message || e); console.log('feed', sym, f.error); }
      finally { f.pending = null; }
    })();
    return f.pending;
  }

  // Keeps f[src] (m1, h1 or d1) filled for its span, fetching only what's new after the first load.
  async hist(sym, src, upto) {
    const f = this.feed[sym], H = HIST[src], arr = f[src], end = upto || await this.dataEnd();
    const from = arr.length ? arr[arr.length - 1].t : end - H.span;
    f[src + 'At'] = Date.now();
    const nb = await this.bars(sym, H.schema, from, end);
    const cut = end - H.span, m = mergeBars(arr, nb); let k = 0; while (k < m.length && m[k].t < cut) k++;
    f[src] = k ? m.slice(k) : m;
  }
  // 1000-tick bars: forward from where we started watching, and backward a chunk per poll to fill the chart.
  async ticks(sym, end) {
    const f = this.feed[sym];
    if (!f.tk || end - f.tk.end > 10 * 60e3) f.tk = { bars: [], cur: null, end: end - 2 * 60e3, back: end - 2 * 60e3, chunk: 3 * 60e3, bpart: null };
    const T = f.tk;
    for (const x of await this.bars(sym, 'trades', T.end, end)) {
      if (!T.cur) T.cur = { t: x.t, o: x.p, h: x.p, l: x.p, c: x.p, n: 0 };
      const c = T.cur; if (x.p > c.h) c.h = x.p; if (x.p < c.l) c.l = x.p; c.c = x.p; c.n++;
      if (c.n >= TICKS) { T.bars.push(c); T.cur = null; }
    }
    T.end = end;
    if (T.bars.length < TICK_KEEP && T.back > end - TICK_BACK) {
      const tr = await this.bars(sym, 'trades', T.back - T.chunk, T.back), older = [];
      for (let i = tr.length - 1; i >= 0; i--) { const x = tr[i];
        if (!T.bpart) T.bpart = { t: x.t, o: x.p, h: x.p, l: x.p, c: x.p, n: 0 };
        const b = T.bpart; if (x.p > b.h) b.h = x.p; if (x.p < b.l) b.l = x.p; b.o = x.p; b.t = x.t; b.n++;
        if (b.n >= TICKS) { older.unshift(b); T.bpart = null; } }
      T.bars = older.concat(T.bars); T.back -= T.chunk;
      // size the next chunk for roughly 3,000-8,000 trades: fast in quiet hours, light on CPU in busy ones
      T.chunk = tr.length > 8000 ? Math.max(60e3, T.chunk / 2) : tr.length < 3000 ? Math.min(60 * 60e3, T.chunk * 2) : T.chunk;
    }
    if (T.bars.length > TICK_KEEP) T.bars = T.bars.slice(-TICK_KEEP);
  }

  // Working limit and stop orders: a limit fills at its price (or better, if the bar opens past it); a stop fills at its price,
  // or at the open if price gaps through. The new position's stop and target are set from the fill.
  fillOrders(sym, bars) {
    if (!bars.length) return;
    const S = SYMS[sym], work = this.sql.exec(`SELECT * FROM orders WHERE status='working' AND sym=?`, sym).toArray();
    for (const o of work) {
      let done = false;
      for (const b of bars) {
        if (b.t <= o.checked) continue;
        const buy = o.side > 0, lim = o.type === 'limit';
        const hit = lim ? (buy ? b.l <= o.price : b.h >= o.price) : (buy ? b.h >= o.price : b.l <= o.price);
        if (!hit) continue;
        const px = lim ? (buy ? Math.min(o.price, b.o) : Math.max(o.price, b.o)) : (buy ? Math.max(o.price, b.o) : Math.min(o.price, b.o));
        if (this.sql.exec(`SELECT 1 FROM positions WHERE player=? AND sym=? AND status='open'`, o.player, sym).toArray().length) { this.sql.exec(`UPDATE orders SET status='cancelled', checked=? WHERE id=?`, b.t, o.id); done = true; break; }
        const sl = snap(px - o.side * o.stop, S.tick), tp = snap(px + o.side * o.target, S.tick);
        this.sql.exec(`INSERT INTO positions(player,sym,side,qty,entry,sl,tp,opened,checked,status) VALUES(?,?,?,?,?,?,?,?,?,'open')`, o.player, sym, o.side, o.qty, px, sl, tp, b.t, b.t);
        const pid = this.sql.exec(`SELECT last_insert_rowid() id`).one().id;
        this.sql.exec(`UPDATE orders SET status='filled', checked=?, pos=? WHERE id=?`, b.t, pid, o.id); done = true; break;
      }
      if (!done) this.sql.exec(`UPDATE orders SET checked=? WHERE id=?`, bars[bars.length - 1].t, o.id);
    }
  }
  // Walk open positions through new bars. If one bar touches both stop and target, the stop wins.
  resolve(sym, bars, coarse) {
    if (!bars.length) return;
    const open = this.sql.exec(`SELECT * FROM positions WHERE status='open' AND sym=?`, sym).toArray();
    for (const p of open) {
      let done = false;
      for (const b of bars) {
        if (b.t <= p.checked) continue;
        const hitS = p.side > 0 ? b.l <= p.sl : b.h >= p.sl, hitT = p.side > 0 ? b.h >= p.tp : b.l <= p.tp;
        if (hitS) { const gapPx = p.side > 0 ? Math.min(p.sl, b.o) : Math.max(p.sl, b.o); this.close(p, gapPx, b.t, 'sl'); done = true; break; }
        if (hitT) { this.close(p, p.tp, b.t, 'tp'); done = true; break; }
      }
      if (!done) this.sql.exec(`UPDATE positions SET checked=? WHERE id=?`, bars[bars.length - 1].t, p.id);
    }
  }
  close(p, px, t, reason) {
    const S = SYMS[p.sym], pnl = Math.round(((px - p.entry) * p.side * p.qty * S.pv - FEE * p.qty) * 100) / 100;
    this.sql.exec(`UPDATE positions SET status='closed', exit=?, closed=?, reason=?, pnl=?, day=?, week=?, checked=? WHERE id=? AND status='open'`, px, t, reason, pnl, tradeDay(t), tradeWeek(t), t, p.id);
    this.sql.exec(`UPDATE players SET balance=balance+?, trades=trades+1, wins=wins+? WHERE id=?`, pnl, pnl > 0 ? 1 : 0, p.player);
    return pnl;
  }

  async player(req) {
    const a = req.headers.get('authorization') || ''; const tok = a.startsWith('Bearer ') ? a.slice(7) : '';
    if (!/^[a-f0-9]{64}$/.test(tok)) return null;
    return this.sql.exec(`SELECT * FROM players WHERE token=?`, await sha256(tok)).toArray()[0] || null;
  }
  pos(row) { return { id: row.id, sym: row.sym, side: row.side, qty: row.qty, entry: row.entry, sl: row.sl, tp: row.tp, opened: row.opened, status: row.status, exit: row.exit, closed: row.closed, reason: row.reason, pnl: row.pnl }; }
  me(pl) {
    if (!pl) return null;
    const open = this.sql.exec(`SELECT * FROM positions WHERE player=? AND status='open'`, pl.id).toArray().map(r => this.pos(r));
    const recent = this.sql.exec(`SELECT * FROM positions WHERE player=? AND status='closed' ORDER BY id DESC LIMIT 15`, pl.id).toArray().map(r => this.pos(r));
    const orders = this.sql.exec(`SELECT * FROM orders WHERE player=? AND status='working' ORDER BY id`, pl.id).toArray().map(o => ({ id: o.id, sym: o.sym, side: o.side, qty: o.qty, type: o.type, price: o.price, stop: o.stop, target: o.target, created: o.created }));
    return { name: pl.name, balance: Math.round(pl.balance * 100) / 100, start: START, trades: pl.trades, wins: pl.wins, open, recent, orders };
  }

  pollResults(poll) {
    const rows = this.sql.exec(`SELECT answer, COUNT(*) n FROM votes WHERE poll=? GROUP BY answer`, poll).toArray(), out = { poll, total: 0, answers: {} };
    for (const a of POLLS[poll].answers) out.answers[a] = 0;
    for (const r of rows) { out.answers[r.answer] = r.n; out.total += r.n; }
    return out;
  }

  async fetch(req) {
    const url = new URL(req.url), path = url.pathname.replace(/\/+$/, '') || '/';
    let body = {}; if (req.method === 'POST') { try { body = await req.json(); } catch (e) { return err('Bad request'); } }
    try {
      if (path === '/feed') {
        const sym = url.searchParams.get('sym'); if (!SYMS[sym]) return err('Unknown symbol');
        if (!this.env.DATABENTO_API_KEY) return err('Feed not configured', 503);
        await this.ensure(sym);
        const pl = await this.player(req); if (pl) for (const k in SYMS) if (k !== sym && this.sql.exec(`SELECT 1 FROM positions WHERE player=? AND status='open' AND sym=? UNION ALL SELECT 1 FROM orders WHERE player=? AND status='working' AND sym=?`, pl.id, k, pl.id, k).toArray().length) await this.ensure(k);
        const f = this.feed[sym], since = +url.searchParams.get('since') || 0, now = f.s1End || (Date.now() - this.delay);
        const pack = b => [b.t, b.o, b.h, b.l, b.c, b.v];
        const out = { sym, now, delay: this.delay / 60e3, open: this.isOpen(now) && this.fresh(sym, now), last: this.last(sym), s1: f.s1.filter(b => b.t > since).map(pack) };
        if (!since) out.m1 = f.m1.slice(-240).map(pack);
        if (url.searchParams.has('tk')) { f.tkWant = Date.now(); const T = f.tk; out.tk = T ? { bars: T.bars.map(b => [b.t, b.o, b.h, b.l, b.c]), cur: T.cur ? [T.cur.t, T.cur.o, T.cur.h, T.cur.l, T.cur.c, T.cur.n] : null } : { bars: [], cur: null, warming: true }; }
        if (f.error && !f.s1.length) out.warn = 'feed';
        out.me = this.me(pl ? this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one() : null);
        return json(out);
      }
      if (path === '/history') {
        const sym = url.searchParams.get('sym'), src = url.searchParams.get('src'); if (!SYMS[sym] || !HIST[src]) return err('Bad request');
        if (!this.env.DATABENTO_API_KEY) return err('Feed not configured', 503);
        const before = +url.searchParams.get('before') || 0;
        if (before) {
          // one older chunk, cached so many people scrolling back costs one Databento call
          const to = Math.min(before, Date.now()), from = Math.max(DATA_START, to - BACK[src]);
          if (to <= DATA_START) return json({ sym, src, bars: [], done: true });
          const key = sym + ':' + src + ':' + Math.floor(to / (src === 'm1' ? 3600e3 : DAY));
          let bars = this.back.get(key);
          if (!bars) { bars = (await this.bars(sym, HIST[src].schema, from, to)).map(b => [b.t, b.o, b.h, b.l, b.c, b.v]); this.back.set(key, bars); if (this.back.size > 300) this.back.delete(this.back.keys().next().value); }
          return json({ sym, src, bars, from, done: from <= DATA_START });
        }
        const f = this.feed[sym];
        if (src === 'm1') await this.ensure(sym); else if (!f[src].length || Date.now() - f[src + 'At'] > HIST[src].every) await this.hist(sym, src);
        return json({ sym, src, bars: f[src].map(b => [b.t, b.o, b.h, b.l, b.c, b.v]) });
      }
      if (path === '/leaderboard') {
        const per = url.searchParams.get('period') === 'week' ? 'week' : 'day', now = Date.now() - this.delay, key = per === 'day' ? tradeDay(now) : tradeWeek(now);
        const rows = this.sql.exec(`SELECT p.name name, ROUND(SUM(x.pnl),2) pnl, COUNT(*) n, SUM(CASE WHEN x.pnl>0 THEN 1 ELSE 0 END) w, x.player pid FROM positions x JOIN players p ON p.id=x.player WHERE x.status='closed' AND x.${per}=? GROUP BY x.player ORDER BY pnl DESC`, key).toArray();
        const pl = await this.player(req); const mine = pl ? rows.findIndex(r => r.pid === pl.id) : -1;
        return json({ period: per, key, total: rows.length, top: rows.slice(0, 25).map((r, i) => ({ rank: i + 1, name: r.name, pnl: r.pnl, n: r.n, w: r.w, me: !!pl && r.pid === pl.id })), mine: mine >= 0 ? { rank: mine + 1, pnl: rows[mine].pnl, n: rows[mine].n } : null });
      }
      if (path === '/subscribe' && req.method === 'POST') {
        // email list: one address per row, kept on this server; export with /subscribers.csv
        const email = String(body.email || '').trim().toLowerCase().slice(0, 120), src = String(body.src || '').replace(/[^a-z0-9_-]/gi, '').slice(0, 24);
        if (body.hp) return json({ ok: true });
        if (!/^[^\s@,;"<>]+@[^\s@,;"<>]+\.[a-z]{2,}$/i.test(email)) return err('Add a valid email.');
        const ip = req.headers.get('cf-connecting-ip') || 'x', day = tradeDay(Date.now());
        const r = this.sql.exec(`SELECT n FROM subips WHERE ip=? AND day=?`, ip, day).toArray()[0];
        if (r && r.n >= 10) return err('Too many sign-ups from here today.', 429);
        this.sql.exec(`INSERT INTO subips(ip,day,n) VALUES(?,?,1) ON CONFLICT(ip,day) DO UPDATE SET n=n+1`, ip, day);
        this.sql.exec(`INSERT OR IGNORE INTO subs(email,created,src,country) VALUES(?,?,?,?)`, email, Date.now(), src, (req.headers.get('cf-ipcountry') || '').slice(0, 2));
        return json({ ok: true });
      }
      if (path === '/poll' && req.method === 'POST') {
        // one-question surveys: one vote per visitor (hashed IP), changeable, no personal data kept
        const poll = String(body.poll || ''), P = POLLS[poll]; if (!P) return err('Unknown poll');
        const answer = String(body.answer || ''), price = String(body.price || '');
        if (!P.answers.includes(answer)) return err('Pick an answer.');
        if (price && !P.prices.includes(price)) return err('Pick a price.');
        const voter = (await sha256(poll + ':' + (req.headers.get('cf-connecting-ip') || 'x'))).slice(0, 32);
        this.sql.exec(`INSERT INTO votes(poll,voter,answer,price,country,created) VALUES(?,?,?,?,?,?) ON CONFLICT(poll,voter) DO UPDATE SET answer=excluded.answer, price=excluded.price, created=excluded.created`, poll, voter, answer, price, (req.headers.get('cf-ipcountry') || '').slice(0, 2), Date.now());
        return json(this.pollResults(poll));
      }
      if (path === '/poll') { const poll = url.searchParams.get('poll') || ''; if (!POLLS[poll]) return err('Unknown poll'); return json(this.pollResults(poll)); }
      if (path === '/stats') {
        // private numbers review for the owner: same ADMIN_TOKEN as the email export
        const tok = this.env.ADMIN_TOKEN, auth = req.headers.get('authorization') || '', q = url.searchParams.get('key') || '';
        if (!tok || (auth !== 'Bearer ' + tok && q !== tok)) return err('Not found', 404);
        const one = (sql, ...a) => this.sql.exec(sql, ...a).toArray()[0] || {}, all = (sql, ...a) => this.sql.exec(sql, ...a).toArray();
        const wk = Date.now() - 7 * DAY;
        return json({
          email_list: { total: one(`SELECT COUNT(*) n FROM subs`).n, last_7_days: one(`SELECT COUNT(*) n FROM subs WHERE created>?`, wk).n,
            by_country: all(`SELECT country, COUNT(*) n FROM subs GROUP BY country ORDER BY n DESC LIMIT 20`), by_source: all(`SELECT src source, COUNT(*) n FROM subs GROUP BY src ORDER BY n DESC`) },
          paper_desk: { players: one(`SELECT COUNT(*) n FROM players`).n, new_last_7_days: one(`SELECT COUNT(*) n FROM players WHERE created>?`, wk).n,
            trades_closed: one(`SELECT COUNT(*) n FROM positions WHERE status='closed'`).n, trades_last_7_days: one(`SELECT COUNT(*) n FROM positions WHERE status='closed' AND closed>?`, wk).n,
            active_traders_last_7_days: one(`SELECT COUNT(DISTINCT player) n FROM positions WHERE opened>?`, wk).n },
          polls: Object.fromEntries(Object.keys(POLLS).map(k => [k, { ...this.pollResults(k), prices: all(`SELECT price, COUNT(*) n FROM votes WHERE poll=? AND price!='' GROUP BY price`, k), by_country: all(`SELECT country, answer, COUNT(*) n FROM votes WHERE poll=? GROUP BY country, answer ORDER BY n DESC LIMIT 30`, k) }])),
        });
      }
      if (path === '/subscribers.csv') {
        const tok = this.env.ADMIN_TOKEN, auth = req.headers.get('authorization') || '', q = url.searchParams.get('key') || '';
        if (!tok || (auth !== 'Bearer ' + tok && q !== tok)) return err('Not found', 404);
        const rows = this.sql.exec(`SELECT email, created, src, country FROM subs ORDER BY created`).toArray();
        const csv = 'email,joined_utc,source,country\n' + rows.map(r => [r.email, new Date(r.created).toISOString(), r.src, r.country].join(',')).join('\n') + '\n';
        return new Response(csv, { headers: { 'content-type': 'text/csv; charset=utf-8', 'content-disposition': 'attachment; filename="toptickgorilla-subscribers.csv"', 'cache-control': 'no-store' } });
      }
      if (path === '/register' && req.method === 'POST') {
        const name = String(body.name || '').trim();
        if (!/^[A-Za-z0-9_]{3,16}$/.test(name)) return err('Use 3 to 16 letters, numbers or _.');
        if (BAD.test(name)) return err('Pick a different name.');
        if (this.sql.exec(`SELECT 1 FROM players WHERE name=?`, name).toArray().length) return err('That name is taken.');
        const ip = req.headers.get('cf-connecting-ip') || 'x', day = tradeDay(Date.now());
        const r = this.sql.exec(`SELECT n FROM regs WHERE ip=? AND day=?`, ip, day).toArray()[0];
        if (r && r.n >= 5) return err('Too many new accounts from here today.', 429);
        this.sql.exec(`INSERT INTO regs(ip,day,n) VALUES(?,?,1) ON CONFLICT(ip,day) DO UPDATE SET n=n+1`, ip, day);
        const tok = [...crypto.getRandomValues(new Uint8Array(32))].map(x => x.toString(16).padStart(2, '0')).join('');
        const id = crypto.randomUUID();
        this.sql.exec(`INSERT INTO players(id,token,name,created,balance) VALUES(?,?,?,?,?)`, id, await sha256(tok), name, Date.now(), START);
        return json({ token: tok, name });
      }
      // everything below needs a player
      const pl = await this.player(req); if (!pl) return err('Sign in first', 401);
      if (path === '/me') return json({ me: this.me(pl) });
      if (req.method !== 'POST') return err('Not found', 404);
      const lo = this.lastOrder.get(pl.id) || 0; if (Date.now() - lo < 800) return err('Slow down a little.', 429); this.lastOrder.set(pl.id, Date.now());
      if (path === '/order') {
        const sym = body.sym, S = SYMS[sym]; if (!S) return err('Unknown symbol');
        const side = body.side === 'buy' ? 1 : body.side === 'sell' ? -1 : 0, qty = body.qty | 0, stop = +body.stop, target = +body.target, type = body.type === 'limit' || body.type === 'stop' ? body.type : 'market';
        if (!side) return err('Pick buy or sell.');
        if (qty < 1 || qty > MAXQ) return err(`Size is 1 to ${MAXQ} contracts.`);
        if (!(stop >= S.tick && stop <= S.maxDist && target >= S.tick && target <= S.maxDist)) return err('Stop and target must be between 1 tick and ' + S.maxDist + ' points away.');
        await this.ensure(sym); const now = this.feed[sym].s1End;
        if (!this.isOpen(now)) return err('The market is closed.');
        if (!this.fresh(sym, now)) return err('No live prices right now. Try again in a minute.', 503);
        if (this.sql.exec(`SELECT 1 FROM positions WHERE player=? AND sym=? AND status='open'`, pl.id, sym).toArray().length) return err('You already have a position in this market. Close it or let it play out.');
        if (this.sql.exec(`SELECT 1 FROM orders WHERE player=? AND sym=? AND status='working'`, pl.id, sym).toArray().length) return err('You have a working order in this market. Cancel it first.');
        if (type !== 'market') {
          const last = this.last(sym), price = snap(+body.price, S.tick);
          if (!isFinite(price) || price <= 0) return err('Enter a price.');
          if (Math.abs(price - last) > S.maxDist) return err('That price is too far from the market.');
          const above = price > last;
          if (type === 'limit' && (side > 0 ? price >= last : price <= last)) return err(side > 0 ? 'A buy limit goes below the price. Use a buy stop or a market order above it.' : 'A sell limit goes above the price. Use a sell stop or a market order below it.');
          if (type === 'stop' && (side > 0 ? !above : above)) return err(side > 0 ? 'A buy stop goes above the price.' : 'A sell stop goes below the price.');
          const t = this.feed[sym].s1[this.feed[sym].s1.length - 1].t;
          this.sql.exec(`INSERT INTO orders(player,sym,side,qty,type,price,stop,target,created,checked,status) VALUES(?,?,?,?,?,?,?,?,?,?,'working')`, pl.id, sym, side, qty, type, price, stop, target, t, t);
          const o = this.sql.exec(`SELECT * FROM orders WHERE id=last_insert_rowid()`).one();
          return json({ order: { id: o.id, sym, side, qty, type, price, stop, target, created: t }, me: this.me(this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one()) });
        }
        const px = this.last(sym), sl = snap(px - side * stop, S.tick), tp = snap(px + side * target, S.tick), t = this.feed[sym].s1[this.feed[sym].s1.length - 1].t;
        this.sql.exec(`INSERT INTO positions(player,sym,side,qty,entry,sl,tp,opened,checked,status) VALUES(?,?,?,?,?,?,?,?,?,'open')`, pl.id, sym, side, qty, px, sl, tp, t, t);
        const row = this.sql.exec(`SELECT * FROM positions WHERE id=last_insert_rowid()`).one();
        return json({ pos: this.pos(row), me: this.me(this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one()) });
      }
      if (path === '/cancel') {
        const o = this.sql.exec(`SELECT * FROM orders WHERE id=? AND player=?`, body.id | 0, pl.id).toArray()[0]; if (!o) return err('Order not found', 404);
        await this.ensure(o.sym);
        const cur = this.sql.exec(`SELECT status FROM orders WHERE id=?`, o.id).one().status;
        if (cur === 'working') this.sql.exec(`UPDATE orders SET status='cancelled' WHERE id=?`, o.id);
        return json({ status: cur === 'working' ? 'cancelled' : cur, me: this.me(this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one()) });
      }
      if (path === '/modify' || path === '/close') {
        let row = this.sql.exec(`SELECT * FROM positions WHERE id=? AND player=?`, body.id | 0, pl.id).toArray()[0]; if (!row) return err('Position not found', 404);
        await this.ensure(row.sym); row = this.sql.exec(`SELECT * FROM positions WHERE id=?`, row.id).one();
        const S = SYMS[row.sym], px = this.last(row.sym), now = this.feed[row.sym].s1End;
        const fresh = () => this.me(this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one());
        if (row.status !== 'open') return json({ pos: this.pos(row), me: fresh(), note: 'Already closed' });
        if (path === '/close') { if (!this.isOpen(now) || !this.fresh(row.sym, now)) return err('The market is closed. Your stop and target stay working.'); const t = this.feed[row.sym].s1[this.feed[row.sym].s1.length - 1].t; this.close(row, px, t, 'manual'); return json({ pos: this.pos(this.sql.exec(`SELECT * FROM positions WHERE id=?`, row.id).one()), me: fresh() }); }
        const sl = snap(+body.sl, S.tick), tp = snap(+body.tp, S.tick);
        if (!isFinite(sl) || !isFinite(tp)) return err('Bad prices');
        if (row.side > 0 ? !(sl < px && tp > px) : !(sl > px && tp < px)) return err('Stop and target must stay on their side of the price.');
        if (Math.abs(sl - px) > S.maxDist || Math.abs(tp - px) > S.maxDist) return err('Too far from the price.');
        this.sql.exec(`UPDATE positions SET sl=?, tp=? WHERE id=?`, sl, tp, row.id);
        return json({ pos: this.pos(this.sql.exec(`SELECT * FROM positions WHERE id=?`, row.id).one()), me: fresh() });
      }
      if (path === '/reset') {
        if (this.sql.exec(`SELECT 1 FROM positions WHERE player=? AND status='open'`, pl.id).toArray().length) return err('Close your open positions first.');
        this.sql.exec(`UPDATE orders SET status='cancelled' WHERE player=? AND status='working'`, pl.id);
        this.sql.exec(`UPDATE players SET balance=?, trades=0, wins=0, resets=resets+1 WHERE id=?`, START, pl.id);
        return json({ me: this.me(this.sql.exec(`SELECT * FROM players WHERE id=?`, pl.id).one()) });
      }
      return err('Not found', 404);
    } catch (e) { console.log('desk', e.stack || e); return err('Server error', 500); }
  }
}

export default {
  async fetch(req, env) {
    const origin = req.headers.get('origin') || '', allowed = (env.ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean);
    const ok = allowed.includes(origin) || (env.DEV === '1' && /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin));
    const cors = ok ? { 'access-control-allow-origin': origin, 'access-control-allow-headers': 'authorization, content-type', 'access-control-allow-methods': 'GET, POST, OPTIONS', 'access-control-max-age': '86400', vary: 'origin' } : {};
    if (req.method === 'OPTIONS') return new Response(null, { status: ok ? 204 : 403, headers: cors });
    const res = await env.DESK.get(env.DESK.idFromName('desk')).fetch(req);
    const out = new Response(res.body, res); for (const k in cors) out.headers.set(k, cors[k]); return out;
  },
};
