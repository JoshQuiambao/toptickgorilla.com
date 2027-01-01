# Playbook / Library video pipeline

Renders the setup and lesson videos in `videos/` (1280x720, 30 fps): candles drawn with Pillow,
narration from Piper TTS or from your own recorded takes, encoded with ffmpeg.

## Requirements
- Python 3.11+, `pip install pillow piper-tts`
- ffmpeg (with rubberband) on the PATH
- Piper voice models in `tools/video/voice/` (not committed, about 1 GB). From the
  `rhasspy/piper-voices` collection:
  - `voice/gbf/en-gb-southern_english_female-low.onnx` (+ `.onnx.json`): the `london_female` narrator
  - `voice/en-us-ryan-high.onnx` (+ `.onnx.json`): `deep_male`, `us_male`
  - `voice/libritts/en-us-libritts-high.onnx` (+ `.onnx.json`): `us_male2`, `us_female`

## Files
- `engine.py`: chart, annotations, captions, audio mix and `render(setup, out, takes=None)`
- `setups.py`, `orb_v2.py`: Playbook setup scripts (`orb_v2.py` is the current 8AM ORB, setup-02)
- `orb_v3.py`: the 8AM ORB with volume on the break and the pullback (studio id `setup-02-volume`; a setup with a `volume` list gets volume bars)
- `learn.py`, `learn2.py`: Library lesson scripts
- `timings.py`: prints where each narration line sits in a render (used for the studio page)
- `voice.py`: turns recorded lines into one clean, continuous voice track
- `vo_render.py`: re-renders a video from a VO Studio export

## Lesson animations (`anim/`): what the site uses now
Every setup and lesson video except the 8AM ORB is drawn by `anim/lesson.html`, in the same style as the ORB video.
- `anim/specs.py`: headline per line, lower pane (volume, a second market, account tiles, checklist, big number), clocks, arrows
- `anim/timing.json`: when each line and word is spoken; `anim/build.py` turns it all into `lessons.js`
- `node anim/render.js <out dir> <audio dir> setup-03 learn-10 ...` writes the video and its thumbnail
  (needs Playwright with Chromium, and ffmpeg). The audio dir holds `<id>.mp4` or `<id>.wav`.

- `anim/story.html` is Dead Cat Bounce: a 4h chart that dives into its own 15m candles. Plain it is the 9:16 story on a 130 BPM grid; `?wide&id=setup-01` is the 16:9 website version. `window.SFX` lists every hit for the sound mix.
- `anim/sweep.html` is Liquidity Sweep, built the same way: an hourly chart made from 15m candles, which the camera dives into. Plain for the story, `?wide` for the website.

`engine.py` still makes the AI narration and an older-looking chart; do not put its video output on the site.

## Your own voice (VO Studio)
1. Open `https://toptickgorilla.com/studio/` in Safari or Chrome (not inside Instagram),
   record each line, then **Download takes**. You get `vo-setup-02-YYYY-MM-DD.zip`:
   `manifest.json` (line text, edits, take file names) plus one audio file per recorded line.
2. `python3 tools/video/vo_render.py vo-setup-02-....zip videos/setup-02.mp4 [captions.json]`
   - All lines recorded: voice isolated, tone and level matched between lines, long pauses shortened,
     mastered as one track with no music bed. Needs `pip install numpy scipy soundfile` and the
     DeepFilterNet binary (set `DEEP_FILTER` to its path).
   - Some lines missing: those keep the AI voice (needs the Piper models).
   - Scenes follow the length of each take. If the words were changed while recording, pass `captions.json`
     (format in `vo_render.py`) so the captions match.
3. Make the thumbnail: frame scaled to 640 wide, cropped to 640x285, saved as `videos/setup-02.jpg`.

**Note:** the current `videos/setup-02.mp4` was not made with these scripts. It is the widescreen cut of the 8AM ORB
reel (one real 15-minute candle beside a 1-minute chart, Josh's own voice). Running `vo_render.py` for setup-02 would
put the older chart back.

Candles follow the site convention: purple bullish, orange bearish.

When a video on the site switches to your own voice, keep the AI cut as `videos/<id>-ai.mp4` and point
the studio at it: the studio's line timings and "Hear AI line" belong to the AI cut.

Then add the video to `studio/done.json` (`"<studio id>": { "on": "YYYY-MM-DD", "video": "../videos/<id>.mp4" }`).
The studio's progress board reads that file, so it marks the video done as soon as the change is live.
