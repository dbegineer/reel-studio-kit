"""Voice timeline: lines.json (+ voices/dur.json from tts) → timing.json.

lines.json: [{"id": "h0", "text": "...", "sec": "hook", "voice": "am_michael", "speed": 1.07}, ...]
Lines in the same "sec" get a short gap, a new section a longer one (room for a transition).
For music-only reels with no voice, pass --no-voice and give each line a "dur" (seconds on screen).

usage: python timing.py lines.json voices/dur.json timing.json [--start 0.5] [--gap 0.32] [--sec-gap 0.75] [--tail 1.4]
       python timing.py lines.json - timing.json --no-voice
"""
import json, sys, argparse
ap = argparse.ArgumentParser()
ap.add_argument('lines'); ap.add_argument('dur'); ap.add_argument('out')
ap.add_argument('--start', type=float, default=0.5); ap.add_argument('--gap', type=float, default=0.32)
ap.add_argument('--sec-gap', type=float, default=0.75); ap.add_argument('--tail', type=float, default=1.4)
ap.add_argument('--no-voice', action='store_true')
a = ap.parse_args()
L = json.load(open(a.lines))
D = {} if a.no_voice else json.load(open(a.dur))
t, prev, T = a.start, None, {}
for l in L:
    i, sec = l['id'], l.get('sec', 'main')
    if prev is not None: t += a.gap if sec == prev else a.sec_gap
    d = l['dur'] if a.no_voice else D[i]
    T[i] = {'s': round(t, 3), 'd': d, 'e': round(t + d, 3), 'text': l['text'], 'sec': sec}
    t += d; prev = sec
out = {'lines': T, 'dur': round(t + a.tail, 2)}
json.dump(out, open(a.out, 'w'), indent=1, ensure_ascii=False)
for k, v in T.items(): print(f"{k:6s} {v['s']:7.2f} → {v['e']:7.2f}  [{v['sec']}]")
print('DUR', out['dur'])
