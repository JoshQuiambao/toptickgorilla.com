"""Turn separate recorded lines into one clean, continuous voice track.

Isolates the voice, matches every line to one reference tone and level, shortens long pauses, then masters
everything as a single track over a faint room tone so there are no cut-ins between lines.
Needs numpy, scipy, soundfile, ffmpeg and the DeepFilterNet binary (path in $DEEP_FILTER):
https://github.com/Rikorose/DeepFilterNet/releases/tag/v0.5.6
"""
import json, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt

SR = 48000
LEAD, GAP, TAIL, LONGEST_PAUSE = .5, .3, 2.2, .42
FC = np.array([110, 160, 230, 330, 470, 660, 940, 1330, 1880, 2660, 3760, 5300, 7500, 10000.])
# Target tone: the 8AM ORB recording after voice isolation, so every video sounds like the same mic (dB per FC band).
REF = np.array([-1.8, 0.2, 0.7, 1.5, 4.2, 0.4, -6.8, -13.4, -13.4, -19.5, -20.9, -18.0, -24.8, -33.1])
MASTER = ("highpass=f=78,equalizer=f=140:t=q:w=1:g=1.8,equalizer=f=380:t=q:w=1.1:g=-2.5,equalizer=f=900:t=q:w=1.3:g=-1,equalizer=f=3400:t=q:w=1:g=2.5,highshelf=f=7500:g=3,"
"acompressor=threshold=0.09:ratio=2.6:attack=12:release=140:makeup=1.5:knee=4,aexciter=amount=1.6:drive=5:blend=0:freq=6500:ceil=18000,deesser=i=0.35:m=0.5:f=0.5,"
"acompressor=threshold=0.25:ratio=2:attack=3:release=60:makeup=1.1,aecho=0.95:0.5:17|29|43|67:0.07|0.055|0.04|0.025")

def _env(a, w=.02):
    n = int(w * SR); return np.sqrt(np.convolve(a ** 2, np.ones(n) / n, 'same') + 1e-12)

def _spec(a, n=4096):
    F = np.abs(np.fft.rfft(np.stack([a[i:i + n] * np.hanning(n) for i in range(0, len(a) - n, n // 2)]), axis=1)) ** 2
    e = F.sum(1); F = F[e > np.percentile(e, 60)].mean(0); f = np.fft.rfftfreq(n, 1 / SR)
    return np.array([10 * np.log10(F[(f > c / 1.19) & (f < c * 1.19)].mean() + 1e-9) for c in FC])

def build(takes, work, out):
    """takes: recorded files in order. Writes `out` (wav). Returns starts, durs, total and, per line,
    maps of (take_start, take_end, position in line) so captions can follow the original take times."""
    raw, clean = f'{work}/raw48', f'{work}/clean'; os.makedirs(raw, exist_ok=True)
    names = [f'{k:02d}.wav' for k in range(len(takes))]
    for t, n in zip(takes, names):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', t, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', f'{raw}/{n}'], check=True)
    subprocess.run([os.environ.get('DEEP_FILTER', 'deep-filter'), '-D', '--pf', '-o', clean] + [f'{raw}/{n}' for n in names], check=True, stdout=subprocess.DEVNULL)
    X = [sosfiltfilt(butter(4, 80, 'hp', fs=SR, output='sos'), sf.read(f'{clean}/{n}')[0]) for n in names]
    S = np.array([_spec(a) for a in X]); S -= S[:, 2:7].mean(1, keepdims=True)
    fi, fo = int(.04 * SR), int(.14 * SR); lines, maps = [], []
    for k, a in enumerate(X):
        g = np.clip((REF - S[k]) * .8, np.where(FC < 350, -12, -6), 7); f = np.fft.rfftfreq(len(a), 1 / SR)
        a = np.fft.irfft(np.fft.rfft(a) * 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(FC), g, right=min(g[-1], 2)) / 20), len(a))
        e = _env(a); on = e > np.percentile(e, 92) * 10 ** (-34 / 20); t = np.flatnonzero(np.diff(np.r_[0, on, 0])); segs = []
        for s, x in zip(t[::2], t[1::2]):
            if x - s <= .06 * SR: continue
            if segs and s - segs[-1][1] < LONGEST_PAUSE * SR: segs[-1][1] = x
            else: segs.append([s, x])
        # a short blip right after the record button (mouse click, chair) is not speech
        if len(segs) > 1 and segs[0][0] < .2 * SR and segs[0][1] - segs[0][0] < .3 * SR: segs.pop(0)
        parts, mp, pos = [], [], 0
        for s, x in segs:
            s, x = max(0, s - int(.09 * SR)), min(len(a), x + int(.2 * SR)); p = a[s:x].copy()
            p[:fi] *= np.linspace(0, 1, fi) ** 2; p[-fo:] *= np.linspace(1, 0, fo) ** 2
            if parts: parts.append(np.zeros(int(.12 * SR))); pos += len(parts[-1])
            mp.append((s / SR, x / SR, pos / SR)); parts.append(p); pos += len(p)
        o = np.concatenate(parts); v = _env(o); v = v[v > np.percentile(v, 60)]
        lines.append(o * .09 / np.sqrt((v ** 2).mean())); maps.append(mp)
    pad = np.zeros(int(GAP * SR)); t = LEAD; starts, durs, tr = [], [], [np.zeros(int(LEAD * SR))]
    for o in lines:
        starts.append(t); durs.append(len(o) / SR); tr += [o, pad]; t += (len(o) + len(pad)) / SR
    V = np.concatenate(tr + [np.zeros(int(TAIL * SR))]); D = len(V) / SR
    sf.write(f'{work}/joined.wav', V, SR, subtype='FLOAT')
    ff = ['ffmpeg', '-y', '-loglevel', 'error']
    subprocess.run(ff + ['-i', f'{work}/joined.wav', '-af', MASTER, '-ar', str(SR), '-c:a', 'pcm_f32le', f'{work}/m1.wav'], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{work}/m1.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    gain = -15.5 - float(json.loads(r[r.rindex('{'):])['input_i'])
    subprocess.run(ff + ['-i', f'{work}/m1.wav', '-f', 'lavfi', '-i', f'anoisesrc=c=brown:r={SR}:a=0.012:d={D}', '-filter_complex',
        f'[0:a]volume={gain}dB[v];[1:a]highpass=f=90,lowpass=f=5000,volume=-16dB,afade=t=in:d=0.4,afade=t=out:st={D - 1.5}:d=1.5[r];'
        '[v][r]amix=inputs=2:normalize=0,alimiter=limit=0.84:attack=3:release=60:level=0', '-ar', str(SR), '-c:a', 'pcm_s16le', out], check=True)
    return {'starts': starts, 'durs': durs, 'maps': maps, 'total': D}
