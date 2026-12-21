import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
from orb_v2 import setup
GAP, LEAD, TAIL = .45, .6, 2.2
prof = engine.PROFILES[setup.get('narrator', 'london_female')]
t = LEAD; segs = []
with tempfile.TemporaryDirectory() as d:
    for k, s in enumerate(setup['segments']):
        dur, _ = engine.tts(s.get('say', s['text']), f'{d}/{k}.wav', prof)
        segs.append({'i': k, 'text': s['text'], 'start': round(t, 3), 'dur': round(dur, 3)}); t += dur + GAP
out = {'id': 'setup-02', 'name': setup['name'], 'video': '../videos/setup-02.mp4', 'gap': GAP, 'total': round(t + TAIL, 2), 'segments': segs}
json.dump(out, open('orb_timings.json', 'w'), indent=1); print(out['total']); [print(s['i'], s['start'], s['dur'], s['text'][:50]) for s in segs]
