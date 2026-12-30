"""Render a narrated candlestick explainer video for one Playbook setup.

usage: python3 engine.py <setup_id> <out.mp4>
Setups live in setups.py. Each has scripted candles and narration segments;
every segment reveals more candles and adds chart annotations while its line plays.
"""
import os, random, subprocess, sys, wave, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN_FX = ("aresample=44100,highpass=f=70,equalizer=f=180:t=q:w=1.1:g=1.5,equalizer=f=400:t=q:w=1.4:g=-1.5,"
            "equalizer=f=3000:t=q:w=1.2:g=1.5,deesser=i=0.4,acompressor=threshold=0.12:ratio=2.5:attack=12:release=160:makeup=1.5,"
            "aecho=0.88:0.5:28:0.06,loudnorm=I=-17:TP=-1.5:LRA=7")
PROFILES = {
    'deep_male': {'model': 'voice/en-us-ryan-high.onnx', 'args': ['--length-scale', '1.16', '--sentence-silence', '0.35'],
                  'fx': ("rubberband=pitch=0.86:formant=shifted,"
                         "equalizer=f=105:t=q:w=1.1:g=4,equalizer=f=320:t=q:w=1.4:g=-2.5,"
                         "equalizer=f=2800:t=q:w=1.6:g=-1.5,equalizer=f=8500:t=h:w=0.7:g=-6,deesser=i=0.5,"
                         "acompressor=threshold=0.12:ratio=3:attack=15:release=180:makeup=1.6,"
                         "aecho=0.85:0.6:38|71:0.10|0.06,loudnorm=I=-17:TP=-1.5:LRA=7")},
    # London storyteller: expressive delivery, unhurried pace, brightened and warmed for a book-narrator sound
    # London storyteller (first take): expressive delivery, unhurried pace, warmed and brightened
    'london_female': {'model': 'voice/gbf/en-gb-southern_english_female-low.onnx',
                      'args': ['--length-scale', '1.1', '--noise-scale', '0.8', '--noise-w', '0.95', '--sentence-silence', '0.3'],
                      'fx': ("aresample=44100,highpass=f=80,equalizer=f=220:t=q:w=1.2:g=2,equalizer=f=450:t=q:w=1.5:g=-2,"
                             "equalizer=f=3200:t=q:w=1.3:g=2.5,aexciter=amount=1.2:drive=6:blend=0:freq=4500:ceil=16000,deesser=i=0.4,"
                             "acompressor=threshold=0.12:ratio=2.6:attack=12:release=160:makeup=1.5,"
                             "aecho=0.85:0.55:32|58:0.09|0.05,loudnorm=I=-17:TP=-1.5:LRA=7")},
    'us_male': {'model': 'voice/en-us-ryan-high.onnx',
                'args': ['--length-scale', '1.08', '--noise-scale', '0.75', '--noise-w', '0.9', '--sentence-silence', '0.3'],
                'fx': CLEAN_FX},
    'us_male2': {'model': 'voice/libritts/en-us-libritts-high.onnx',
                 'args': ['-s', '704', '--length-scale', '1.05', '--noise-scale', '0.72', '--noise-w', '0.85', '--sentence-silence', '0.3'],
                 'fx': CLEAN_FX},
    'us_female': {'model': 'voice/libritts/en-us-libritts-high.onnx',
                  'args': ['-s', '748', '--length-scale', '1.05', '--noise-scale', '0.75', '--noise-w', '0.9', '--sentence-silence', '0.3'],
                  'fx': CLEAN_FX},
}
PROFILE = PROFILES['london_female']
W, H, S, FPS = 1280, 720, 2, 30
BG = (10, 7, 16); PANEL = (18, 13, 28); GRID = (34, 27, 52); LINE = (58, 46, 85)
UP = (192, 132, 252); DN = (249, 115, 22); TXT = (240, 234, 251); MUTED = (156, 147, 179)  # candles: purple bullish, orange bearish
GREEN = (0, 255, 136); RED = (255, 68, 102); ORANGE = (249, 115, 22); PURPLE = (192, 132, 252)
COLORS = {'orange': ORANGE, 'purple': PURPLE, 'green': GREEN, 'red': RED, 'white': TXT, 'muted': MUTED}

def _font(name, size, wght=None, opsz=None):
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', name), int(size * S))
    if wght is not None:
        try:
            f.set_variation_by_axes([opsz, wght] if opsz is not None else [wght])
        except Exception:
            pass
    return f

F_TITLE = _font('Anton-Regular.ttf', 46)
F_NUM = _font('JetBrainsMono.ttf', 16, 500)
F_TAG = _font('JetBrainsMono.ttf', 13, 600)
F_AX = _font('JetBrainsMono.ttf', 13, 400)
F_LBL = _font('JetBrainsMono.ttf', 15, 700)
F_CAP = _font('DMSans.ttf', 27, 500, 14)
F_MARK = _font('Anton-Regular.ttf', 22)
F_BRAND = _font('Anton-Regular.ttf', 20)

def build(start, legs, seed=7):
    """legs: (count, target_close, noise). Candles walk toward each target."""
    rnd = random.Random(seed); out = []; p = start
    for n, target, noise in legs:
        for k in range(n):
            step = (target - p) / (n - k)
            o = p; c = p + step + rnd.gauss(0, noise)
            h = max(o, c) + abs(rnd.gauss(0, noise * .55)); l = min(o, c) - abs(rnd.gauss(0, noise * .55))
            out.append([o, h, l, c]); p = c
    return out

# ---------- narration ----------
def tts(text, path, prof):
    subprocess.run([sys.executable, '-m', 'piper', '-m', os.path.join(HERE, prof['model']), '-f', path] + prof['args'],
                   input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate(), w.getparams()

# ---------- drawing ----------
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def mix(c, a, bg=PANEL):
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))

def dashed(d, x1, y, x2, col, w=2, on=14, off=10):
    x = x1
    while x < x2:
        d.line([(x, y), (min(x + on, x2), y)], fill=col, width=w); x += on + off

def text_box(d, xy, text, font, fg, bg, pad=(10, 5), anchor='lm'):
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=font, anchor=anchor)
    px, py = pad[0] * S, pad[1] * S
    d.rounded_rectangle([l - px, t - py, r + px, b + py], radius=5 * S, fill=bg)
    d.text((x, y), text, font=font, fill=fg, anchor=anchor)
    return r + px

class Video:
    def __init__(self, setup):
        self.s = setup; self.c = setup['candles']; n = len(self.c)
        ys = [v for k in self.c for v in (k[1], k[2])]
        for seg in setup['segments']:
            for a in seg.get('add', []):
                for key in ('y', 'y1', 'y2'):
                    if key in a: ys.append(a[key])
        lo, hi = min(ys), max(ys); pad = (hi - lo) * .08
        self.lo, self.hi = lo - pad, hi + pad
        self.x0, self.x1, self.y0, self.y1 = 60 * S, 1130 * S, 138 * S, 560 * S
        self.slot = (self.x1 - self.x0) / n
        self.vol = setup.get('volume')   # optional: one number per candle, drawn as bars under the chart
        if self.vol:
            assert len(self.vol) == n, 'one volume per candle'
            self.y1, self.v0, self.v1 = 440 * S, 462 * S, 556 * S

    def X(self, i): return self.x0 + (i + .5) * self.slot
    def Y(self, p): return self.y0 + (self.hi - p) / (self.hi - self.lo) * (self.y1 - self.y0)

    def VY(self, v): return self.v1 - v / (max(self.vol) * 1.12) * (self.v1 - self.v0)

    def volume(self, d, shown, notes):
        d.line([(self.x0, self.v0 - 8 * S), (self.x1, self.v0 - 8 * S)], fill=LINE, width=S)
        d.text((1222 * S, self.v0 + 6 * S), 'VOLUME', font=F_AX, fill=MUTED, anchor='rm')
        bw = self.slot * .62; full = int(shown); part = shown - full
        for i in range(min(len(self.c), full + (1 if part > 0 else 0))):
            v = self.vol[i] * (ease(part) if i == full else 1); x = self.X(i)
            col = mix(UP if self.c[i][3] >= self.c[i][0] else DN, .75)
            d.rectangle([x - bw / 2, min(self.VY(v), self.v1 - 2 * S), x + bw / 2, self.v1], fill=col)
        for a, al in notes:
            if a['type'] == 'ghost':      # what-if bars: outlined volumes over the real ones
                col = mix(COLORS[a.get('color', 'red')], al)
                for k, v in enumerate(a['v']):
                    x = self.X(a['i1'] + k); d.rectangle([x - bw / 2, self.VY(v * ease(al)), x + bw / 2, self.v1], outline=col, width=2 * S)

    def frame(self, t, shown, notes, caption, outro):
        im = Image.new('RGB', (W * S, H * S), BG); d = ImageDraw.Draw(im)
        s = self.s
        # header
        if s['num']: d.text((60 * S, 34 * S), '// ' + s['num'], font=F_NUM, fill=ORANGE, anchor='lm')
        d.text((60 * S, 76 * S), s['name'].upper(), font=F_TITLE, fill=TXT, anchor='lm')
        x = 60 * S
        for tag in s['tags']:
            x = text_box(d, (x + 10 * S, 116 * S), tag, F_TAG, MUTED, PANEL, pad=(8, 4)) + 6 * S
        # chart panel + grid + price axis
        d.rounded_rectangle([40 * S, 132 * S, 1240 * S, 570 * S], radius=12 * S, fill=PANEL)
        rng = self.hi - self.lo; step = next(x for x in (0.0005, 0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 2.5, 5, 10, 20, 25, 50, 100, 250, 500, 1000, 2000, 2500, 5000) if rng / x <= 6)
        p = (int(self.lo / step) + 1) * step
        while p < self.hi:
            y = self.Y(p)
            d.line([(self.x0, y), (self.x1, y)], fill=GRID, width=S)
            d.text((1222 * S, y), self.s.get('prefix', '') + f"{p:,.{self.s.get('dec', 2)}f}", font=F_AX, fill=MUTED, anchor='rm'); p += step
        # annotations under candles (zones, boxes)
        for a, al in notes:
            if a['type'] in ('zone', 'box'):
                col = COLORS[a.get('color', 'orange')]
                xa = self.x0 if a.get('i1') is None else self.X(a['i1']) - self.slot * .5
                xb = self.x1 if a.get('i2') is None else self.X(a['i2']) + self.slot * .5
                ya, yb = self.Y(a['y2']), self.Y(a['y1'])
                d.rectangle([xa, ya, xb, yb], fill=mix(col, .16 * al))
                if a['type'] == 'box':
                    d.rectangle([xa, ya, xb, yb], outline=mix(col, .9 * al), width=2 * S)
        if self.vol: self.volume(d, shown, notes)
        # candles
        full = int(shown); part = shown - full
        for i in range(min(len(self.c), full + (1 if part > 0 else 0))):
            o, h, l, c = self.c[i]
            if i == full:   # forming candle
                f = ease(part); c = o + (c - o) * f
                h = max(o, c) + (h - max(o, self.c[i][3])) * f; l = min(o, c) - (min(o, self.c[i][3]) - l) * f
            col = UP if c >= o else DN; x = self.X(i)
            d.line([(x, self.Y(h)), (x, self.Y(l))], fill=col, width=2 * S)
            bw = self.slot * .62; top, bot = self.Y(max(o, c)), self.Y(min(o, c))
            d.rectangle([x - bw / 2, top, x + bw / 2, max(bot, top + 2 * S)], fill=col)
        if 0 < shown:
            last = self.c[min(len(self.c) - 1, full if part > 0 else full - 1)]
            lp = last[3] if not (part > 0 and full < len(self.c)) else self.c[full][0] + (self.c[full][3] - self.c[full][0]) * ease(part)
            y = self.Y(lp); dashed(d, self.x0, y, self.x1, mix(TXT, .35), S, 6, 8)
        # annotations over candles
        for a, al in notes:
            if a['type'] in ('zone', 'box') and a.get('label'):
                col = COLORS[a.get('color', 'orange')]
                xb = self.x1 if a.get('i2') is None else self.X(a['i2']) + self.slot * .5
                xa = self.x0 if a.get('i1') is None else self.X(a['i1']) - self.slot * .5
                pos = a.get('lpos', 'right')
                y = self.Y(a['y2']) - 14 * S if a.get('above', True) else self.Y(a['y1']) + 14 * S
                if pos == 'right': text_box(d, (xb - 8 * S, y), a['label'], F_LBL, BG, mix(col, al, PANEL), anchor='rm')
                else: text_box(d, (xa + 8 * S, y), a['label'], F_LBL, BG, mix(col, al, PANEL), anchor='lm')
        last_badge = next((a for a, al in reversed(notes) if a['type'] == 'badge'), None)
        for a, al in notes:
            col = COLORS[a.get('color', 'orange')]
            if a['type'] == 'line':
                y = self.Y(a['y']); xa = self.x0 if a.get('i1') is None else self.X(a['i1'])
                xb = self.x0 + (self.x1 - self.x0) * 1.0
                xb = xa + (xb - xa) * ease(al)
                dashed(d, xa, y, xb, mix(col, al), 2 * S) if a.get('dash', True) else d.line([(xa, y), (xb, y)], fill=mix(col, al), width=2 * S)
                if al > .3:
                    text_box(d, (self.x1 - 8 * S, y), a['label'], F_LBL, BG, mix(col, al, BG), anchor='rm')
            elif a['type'] == 'tag':
                x = self.X(a['i']); y = self.Y(a['y']); up = a.get('dir', 'down') == 'up'
                ty = y + (46 if up else -46) * S
                d.line([(x, ty + (-14 if up else 14) * S), (x, y + (-6 if up else 6) * S)], fill=mix(col, al), width=2 * S)
                tip = y + (-4 if up else 4) * S; s6 = 7 * S
                d.polygon([(x, tip), (x - s6, tip + (s6 if up else -s6) * 1.3), (x + s6, tip + (s6 if up else -s6) * 1.3)], fill=mix(col, al))
                text_box(d, (x, ty), a['text'], F_LBL, BG, mix(col, al, BG), anchor='mm')
            elif a['type'] == 'vol':      # label over the volume bars i1..i2
                xa, xb = self.X(a['i1']) - self.slot / 2, self.X(a['i2']) + self.slot / 2
                y = self.VY(a.get('v') or max(self.vol[a['i1']:a['i2'] + 1])) - 7 * S
                d.line([(xa, y), (xb, y)], fill=mix(col, al), width=2 * S)
                text_box(d, ((xa + xb) / 2, y - 15 * S), a['text'], F_LBL, BG, mix(col, al, BG), anchor='mm')
            elif a['type'] == 'mark':
                x = self.X(a['i']); y = self.Y(a['y'])
                d.text((x, y), a['text'], font=F_MARK, fill=mix(col, al), anchor='mm')
            elif a['type'] == 'badge':
                if a is not last_badge: continue
                text_box(d, (1220 * S, 76 * S), a['text'], F_LBL, BG, mix(col, al, BG), pad=(12, 7), anchor='rm')
        # caption
        if caption:
            lines = textwrap.wrap(caption, 62)
            if len(lines) > 1: lines = textwrap.wrap(caption, max(30, len(caption) // 2 + 6))[:2]
            for k, ln in enumerate(lines):
                d.text((640 * S, (612 + k * 36 - (len(lines) - 1) * 18) * S), ln, font=F_CAP, fill=TXT, anchor='mm')
        d.text((1240 * S, 700 * S), 'TOPTICKGORILLA', font=F_BRAND, fill=mix(ORANGE, .9, BG), anchor='rm')
        d.text((40 * S, 700 * S), 'Educational only · not financial advice', font=F_TAG, fill=MUTED, anchor='lm')
        if outro > 0:
            ov = Image.new('RGB', im.size, BG); im = Image.blend(im, ov, ease(outro) * .85); d = ImageDraw.Draw(im)
            if outro > .5:
                a = ease((outro - .5) * 2)
                d.text((640 * S, 330 * S), s['name'].upper(), font=_font('Anton-Regular.ttf', 64), fill=mix(TXT, a, BG), anchor='mm')
                d.text((640 * S, 400 * S), 'TOPTICKGORILLA.COM', font=F_LBL, fill=mix(ORANGE, a, BG), anchor='mm')
        return im.resize((W, H), Image.LANCZOS)

# Real human takes: trim silence at both ends, clean the low end and room noise, even out the level.
HUMAN_FX = ("highpass=f=75,afftdn=nr=12:nf=-50,"
            "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,"
            "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,"
            "equalizer=f=200:t=q:w=1.2:g=1,equalizer=f=450:t=q:w=1.4:g=-1.5,equalizer=f=3500:t=q:w=1.3:g=1.5,"
            "deesser=i=0.4,acompressor=threshold=0.1:ratio=3:attack=10:release=150:makeup=1.6,loudnorm=I=-17:TP=-1.5:LRA=7")
SEG_FMT = ['-ac', '1', '-ar', '44100', '-sample_fmt', 's16']

def _dur(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate(), w.getparams()

def render(setup, out, takes=None):
    """takes: {segment index: path to a recorded take (any format ffmpeg reads)}. Other lines use the AI voice."""
    takes = takes or {}
    tmp = out + '.parts'; os.makedirs(tmp, exist_ok=True)
    segs = setup['segments']; GAP, LEAD, TAIL = .45, .6, 2.2
    prof = PROFILES[setup.get('narrator', 'london_female')]
    starts, durs, params = [], [], None
    t = LEAD
    for k, seg in enumerate(segs):
        fx_out = f'{tmp}/{k}_fx.wav'
        if k in takes:
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', takes[k], '-af', HUMAN_FX] + SEG_FMT + [fx_out], check=True)
        else:
            tts(seg.get('say', seg['text']), f'{tmp}/{k}.wav', prof)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{tmp}/{k}.wav', '-af', prof['fx']] + SEG_FMT + [fx_out], check=True)
        dur, params = _dur(fx_out)
        starts.append(t); durs.append(dur); t += dur + GAP
    total = t + TAIL
    # voice track: each processed line placed at its start
    rate = params.framerate
    with wave.open(f'{tmp}/voice_fx.wav', 'wb') as w:
        w.setparams(params); cur = 0
        for k in range(len(segs)):
            gap = int(round((starts[k] - cur) * rate)); w.writeframes(b'\x00\x00' * gap)
            with wave.open(f'{tmp}/{k}_fx.wav') as r: data = r.readframes(r.getnframes())
            w.writeframes(data); cur = starts[k] + durs[k]
        w.writeframes(b'\x00\x00' * int((total - cur) * rate))
    # Soft ambient bed under the voice: a low A-minor pad, slowly breathing, faded in and out
    bed = ("aevalsrc='0.30*sin(2*PI*55*t)+0.22*sin(2*PI*110*t)+0.14*sin(2*PI*130.81*t)+0.12*sin(2*PI*164.81*t)+0.05*sin(2*PI*220*t)"
           f"':s=44100:d={total:.2f},tremolo=f=0.12:d=0.35,lowpass=f=900,volume=0.2,"
           f"afade=t=in:d=2.5,afade=t=out:st={max(0, total - 3):.2f}:d=3")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{tmp}/voice_fx.wav', '-f', 'lavfi', '-i', bed,
                    '-filter_complex', '[1:a]volume=1[b];[0:a][b]amix=inputs=2:duration=longest:normalize=0[m]', '-map', '[m]',
                    '-ar', '44100', f'{tmp}/mix.wav'], check=True)
    v = Video(setup)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', f'{tmp}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    prev_show = 0
    shows = []
    for seg in segs:
        shows.append((prev_show, seg.get('show', prev_show))); prev_show = shows[-1][1]
    for f in range(int(total * FPS)):
        t = f / FPS
        k = max([i for i in range(len(segs)) if starts[i] <= t] or [-1])
        if k < 0:
            shown = shows[0][0]
        else:
            a, b = shows[k]; span = max(durs[k] * .8, .01)
            shown = a + (b - a) * min(1, (t - starts[k]) / span)
        notes = []
        for i in range(k + 1):
            for an in segs[i].get('add', []):
                al = ease((t - starts[i] - an.get('at', 0) * durs[i]) / .45)
                if al > 0: notes.append((an, al))
        for i in range(k + 1):
            for key in segs[i].get('drop', []):
                notes = [(a, al) for a, al in notes if a.get('id') != key]
        cap = segs[k]['text'] if k >= 0 and t < starts[k] + durs[k] + GAP else ''
        outro = max(0, (t - (total - TAIL + .3)) / (TAIL - .5))
        ff.stdin.write(v.frame(t, shown, notes, cap, min(1, outro)).tobytes())
    ff.stdin.close(); ff.wait()
    return total

if __name__ == '__main__':
    sys.path.insert(0, HERE)
    from setups import SETUPS
    sid, out = sys.argv[1], sys.argv[2]
    print(f'{sid}: {render(SETUPS[sid], out):.1f}s -> {out}')
