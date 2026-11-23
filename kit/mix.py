"""Soundtrack for a reel → one WAV at ~-14 LUFS (Instagram).

Three beds (pick one):
  --track song.mp3 [--track-start 12.5]   the channel's own music (SmoothSaint-Mystic, Strings of Life originals)
  --synth (default)                       soft tuned marimba/pad score that builds per section (explainers)
  --silent                                no bed (SmoothSaint: commercial songs are added in the Instagram app)
Voice: --voices voices/  (wav per line id, timed by timing.json). The bed is ducked under speech.
Foley: events.json from lemo-opuscar core/render/events.mjs (types: key snap cell row score soft land flow whoosh slab pred crt cta).

usage: python mix.py --timing timing.json --events events.json --out mix.wav [--voices voices] [--track f --track-start s | --silent]
       [--cta-at 104.1]  (a breath of silence just before the CTA card)
"""
import json, argparse, numpy as np, soundfile as sf, subprocess, tempfile, os
from scipy.signal import resample_poly
ap = argparse.ArgumentParser()
ap.add_argument('--timing', required=True); ap.add_argument('--events'); ap.add_argument('--out', required=True)
ap.add_argument('--voices'); ap.add_argument('--track'); ap.add_argument('--track-start', type=float, default=0.0)
ap.add_argument('--silent', action='store_true'); ap.add_argument('--cta-at', type=float)
ap.add_argument('--bpm', type=float, default=96)
a = ap.parse_args()

SR = 48000
TMJ = json.load(open(a.timing)); TM = TMJ['lines']; DUR = TMJ['dur']
EV = json.load(open(a.events))['ev'] if a.events else []
N = int(DUR * SR) + SR
bed = np.zeros((N, 2)); fx = np.zeros((N, 2))
rng = np.random.default_rng(7)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, t, x, pan=0.0, g=1.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i] * g; l, r = np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))
    buf[i:i + len(x), 0] += x * l; buf[i:i + len(x), 1] += x * r
def marimba(m, d=1.0, v=1.0):
    t = tt(d); f = hz(m)
    x = np.sin(2*np.pi*f*t)*np.exp(-t*4.5) + .35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*14) + .12*np.sin(2*np.pi*f*9.8*t)*np.exp(-t*30)
    return x * np.minimum(1, t / .003) * v
def bell(m, d=2.0, v=1.0):
    t = tt(d); f = hz(m)
    x = np.sin(2*np.pi*f*t)*np.exp(-t*1.6) + .4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3) + .2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*6)
    return x * np.minimum(1, t / .004) * v
def tick(d=.03):
    t = tt(d); return np.convolve(rng.standard_normal(len(t)), np.ones(6)/6, 'same') * np.exp(-t*180)
def whoosh(d=.45, v=1.0):
    t = tt(d); return np.convolve(rng.standard_normal(len(t)), np.ones(30)/30, 'same') * np.sin(np.pi*t/d)**2 * v
def drop(f0=180, f1=60, d=.4):
    t = tt(d); f = f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*7)
def pad(ms, d, fi=1.0, fo=1.0):
    t = tt(d); x = sum(np.sin(2*np.pi*hz(m)*(1+det/100)*t + rng.random()*6) for m in ms for det in (-.15, .15))
    return x / (2*len(ms)) * np.minimum(1, t/fi) * np.minimum(1, (d-t)/fo)
PENT = [62, 64, 66, 69, 71, 74, 76, 78, 81]

# sections in order of first appearance
secs = []
for l in TM.values():
    if not secs or secs[-1][0] != l['sec']: secs.append([l['sec'], l['s'] - 0.4, l['e']])
    else: secs[-1][2] = l['e']
for i in range(len(secs) - 1): secs[i][2] = secs[i + 1][1]
cta_at = a.cta_at if a.cta_at else (next((s[1] for s in secs if s[0] == 'cta'), DUR))

if a.track:
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.track_start), '-i', a.track, '-t', str(DUR), '-ac', '2', '-ar', str(SR), tmp], check=True)
    x, _ = sf.read(tmp); os.remove(tmp)
    x = x[:N]; fi, fo = int(.05 * SR), int(1.5 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    bed[:len(x)] += x
elif not a.silent:
    BEAT = 60 / a.bpm
    add(bed, 0, pad([38, 45], cta_at - .1, fi=1.5, fo=.3), g=.22)
    if len(secs) > 2: add(bed, secs[2][1], pad([50, 57, 62], cta_at - secs[2][1] - .1, fi=2, fo=.3), g=.10)
    add(bed, cta_at + .25, pad([50, 57, 62, 66, 69], max(.5, DUR - cta_at - .25), fi=.3, fo=1.2), g=.16)
    pattern = [0, 3, 2, 4, 1, 3, 5, 2]
    for si, (name, s0, s1) in enumerate(secs):
        if name == 'cta': continue
        nv = min(5, 1 + si // 2 + (1 if si else 0)); t, k = max(0, s0), 0
        while t < s1 - .05:
            for v in range(nv):
                if (k + v * 3) % 8 in (0, 3, 6) or (v == 0 and k % 2 == 0):
                    m = PENT[(pattern[(k + v) % 8] + v * 2) % 9] - (12 if v == 0 else 0)
                    add(bed, t, marimba(m, .9), pan=(v - nv / 2) * .12, g=.22 if v == 0 else .14)
            t += BEAT / 2; k += 1

for e in EV:
    t, ty, i = e['t'], e['type'], e.get('i', 0)
    if ty == 'key': add(fx, t, tick(), g=.35)
    elif ty == 'snap': add(fx, t, bell(PENT[i % 9] + 12, .5), g=.10)
    elif ty == 'cell': add(fx, t, marimba(PENT[i % 9] + 12, .4), g=.12)
    elif ty == 'row': add(fx, t, marimba([50, 57, 62, 45][i % 4], 1.2), g=.35)
    elif ty == 'score': add(fx, t + .25, tick(.02), g=.4); add(fx, t + .35, bell(PENT[i % 9] + 12, .3), g=.08)
    elif ty == 'soft': [add(fx, t + j * .05, bell(m, 1.4), g=.07) for j, m in enumerate([74, 78, 81, 86])]
    elif ty == 'land': add(fx, t, drop(), g=.45); add(fx, t, bell(69, 1.8), g=.12)
    elif ty == 'flow': add(fx, t, whoosh(.5, .15 + .6 * e.get('w', 20) / 62), g=.5)
    elif ty == 'whoosh': add(fx, t, whoosh(.4), g=.35)
    elif ty == 'slab': add(fx, t, drop(120, 50, .25), g=.35)
    elif ty == 'pred': [add(fx, t + j * .02, bell(m, 2.2), g=.10) for j, m in enumerate([62, 66, 69, 74, 78])]
    elif ty == 'crt': add(fx, t, drop(900, 120, .15), g=.2)
    elif ty == 'cta': [add(fx, t + j * .04, bell(m, 3.0), g=.09) for j, m in enumerate([62, 69, 74, 78, 81])]
    elif ty == 'pulse': add(fx, t, drop(90, 45, .5), g=.5)                                    # beat thump (mood reels)

vo = np.zeros(N)
if a.voices:
    for k, l in TM.items():
        p = os.path.join(a.voices, f'{k}.wav')
        if not os.path.exists(p): continue
        x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
        x = resample_poly(x, SR, sr); i = int(l['s'] * SR); vo[i:i + len(x)] += x[: N - i]
mix = bed * (1.0 if a.track else .9) + fx
if np.abs(vo).max() > 0:
    pk = np.abs(vo).max(); vo = np.tanh(vo / pk * 2.2) / np.tanh(2.2)
    act = np.abs(vo) > .02; vo *= 10 ** (-15 / 20) / np.sqrt(np.mean(vo[act] ** 2))
    env = np.convolve(np.abs(vo), np.ones(int(.15 * SR)) / (.15 * SR), 'same')
    duck = 1 - .55 * np.clip(env / (env.max() * .25), 0, 1)
    mix *= 10 ** (-27 / 20) / (np.sqrt(np.mean(mix ** 2)) + 1e-9)
    mix = mix * duck[:, None] + vo[:, None] * .98
if not a.track and cta_at < DUR:
    i0, i1 = int((cta_at - .1) * SR), int((cta_at + .2) * SR); mix[i0:i1] *= np.linspace(1, 0, i1 - i0)[:, None] ** 2
mix = mix[: int(DUR * SR)]
if np.abs(mix).max() > 0:
    fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix *= 10 ** (-16 / 20) / (np.sqrt(np.mean(mix ** 2)) + 1e-9)
    lim = 10 ** (-1 / 20); mix = np.clip(np.tanh(mix / lim) * lim, -lim, lim)
sf.write(a.out, mix.astype(np.float32), SR)
print('wrote', a.out, f'{DUR:.1f}s')
