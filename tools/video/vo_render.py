"""Re-render a video with the voice takes exported from toptickgorilla.com/studio/.

Usage: python3 vo_render.py vo-setup-02-YYYY-MM-DD.zip out.mp4 [captions.json]
All lines recorded: the takes become one continuous track (voice.py), with no music bed.
Some lines missing: those keep the AI voice (engine.render, needs the Piper voices).
captions.json (optional, when the speaker changed the words): one entry per line, each a list of
caption texts; every caption after the first is [text, seconds into the take when it is spoken].
"""
import copy, json, os, subprocess, sys, tempfile, zipfile
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, voice

def load_setup(vid):
    if vid == 'setup-02-volume':
        from orb_v3 import setup
        return setup
    kind, n = vid.split('-')
    if vid == 'setup-02':
        from orb_v2 import setup
        return setup
    if kind == 'setup':
        from setups import SETUPS
        return SETUPS[n]
    from learn import LEARN
    return LEARN['L' + n]

_J = {}
def _init(setup, T, chunks):
    segs = setup['segments']; shows, p = [], 0
    for g in segs: shows.append((p, g.get('show', p))); p = shows[-1][1]
    _J.update(v=engine.Video(setup), segs=segs, shows=shows, T=T, chunks=chunks)

def _frame(f):
    segs, T = _J['segs'], _J['T']; st, du, tot = T['starts'], T['durs'], T['total']; t = f / engine.FPS
    k = max([i for i in range(len(segs)) if st[i] <= t] or [-1])
    a, b = _J['shows'][max(k, 0)]; shown = a if k < 0 else a + (b - a) * min(1, (t - st[k]) / (du[k] * .8))
    notes = [(an, al) for i in range(k + 1) for an in segs[i].get('add', [])
             for al in [engine.ease((t - st[i] - an.get('at', 0) * du[i]) / .45)] if al > 0]
    gone = {key for i in range(k + 1) for key in segs[i].get('drop', [])}
    notes = [(a, al) for a, al in notes if a.get('id') not in gone]
    c = [x for s, x in _J['chunks'] if s - .05 <= t]; cap = c[-1] if c and t < st[-1] + du[-1] + .3 else ''
    return _J['v'].frame(t, shown, notes, cap, min(1, max(0, (t - (tot - voice.TAIL + .3)) / (voice.TAIL - .5)))).tobytes()

def render_own_voice(setup, takes, out, work, caps=None):
    T = voice.build(takes, work, f'{work}/voice.wav'); chunks = []
    for k, seg in enumerate(setup['segments']):
        for i, c in enumerate(caps[k] if caps else [seg['text']]):
            if i == 0: chunks.append((T['starts'][k], c)); continue
            at = next((p + max(0, c[1] - s) for s, e, p in T['maps'][k] if c[1] <= e), T['durs'][k])
            chunks.append((T['starts'][k] + at, c[0]))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{engine.W}x{engine.H}', '-r', str(engine.FPS),
                           '-i', '-', '-i', f'{work}/voice.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), _init, (setup, T, chunks)) as pool:
        for b in pool.imap(_frame, range(int(T['total'] * engine.FPS)), chunksize=8): ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg failed')
    return T['total']

def main(zpath, out, caps=None):
    work = tempfile.mkdtemp(prefix='vo-')
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            if '/' in n or n.startswith('.'): raise SystemExit(f'unexpected file in zip: {n}')
        z.extractall(work)
    man = json.load(open(os.path.join(work, 'manifest.json')))
    setup = copy.deepcopy(load_setup(man['video'])); segs = setup['segments']; setup['num'] = ''   # no post numbers on content
    if len(man['lines']) != len(segs): raise SystemExit('manifest does not match the video script')
    takes = {}
    for ln in man['lines']:
        seg = segs[ln['i']]
        if ln.get('edited'):
            seg['text'] = ln['text']; seg.pop('say', None)
        if ln.get('file'):
            takes[ln['i']] = os.path.join(work, ln['file'])
    print(f"{man['name']}: {len(takes)} of {len(segs)} lines in your voice; edited: {[l['i'] + 1 for l in man['lines'] if l.get('edited')]}")
    if len(takes) == len(segs):
        total = render_own_voice(setup, [takes[i] for i in range(len(segs))], out, work, json.load(open(caps)) if caps else None)
    else:
        total = engine.render(setup, out, takes)
    print(f'{total:.1f}s -> {out}')

if __name__ == '__main__':
    main(*sys.argv[1:4])
