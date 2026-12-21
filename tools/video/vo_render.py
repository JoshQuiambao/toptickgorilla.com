"""Re-render a Playbook video with the voice takes exported from toptickgorilla.com/studio/.

Usage: python3 vo_render.py vo-setup-02-YYYY-MM-DD.zip out/final/setup-02-vo.mp4
Lines with a take use it (cleaned up, silence trimmed); lines without one keep the AI voice.
Edited lines change the on-screen caption too.
"""
import copy, json, os, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine

def load_setup(vid):
    if vid == 'setup-02':
        from orb_v2 import setup
        return setup
    raise SystemExit(f'No script registered for {vid}')

def main(zpath, out):
    work = tempfile.mkdtemp(prefix='vo-')
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            if '/' in n or n.startswith('.'): raise SystemExit(f'unexpected file in zip: {n}')
        z.extractall(work)
    man = json.load(open(os.path.join(work, 'manifest.json')))
    setup = copy.deepcopy(load_setup(man['video']))
    segs = setup['segments']
    if len(man['lines']) != len(segs): raise SystemExit('manifest does not match the video script')
    takes = {}
    for ln in man['lines']:
        seg = segs[ln['i']]
        if ln.get('edited'):
            seg['text'] = ln['text']; seg.pop('say', None)
        if ln.get('file'):
            takes[ln['i']] = os.path.join(work, ln['file'])
    print(f"{man['name']}: {len(takes)} of {len(segs)} lines in your voice; edited: {[l['i'] + 1 for l in man['lines'] if l.get('edited')]}")
    total = engine.render(setup, out, takes)
    print(f'{total:.1f}s -> {out}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
