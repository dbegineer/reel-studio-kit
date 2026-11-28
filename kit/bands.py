"""Audio bands for music-reactive visuals → bands.json (per video frame: 32-bin log spectrum, rms, bass; 0-100 ints).
usage: python bands.py song.mp3 bands.json --start 42 --dur 30 [--fps 24]
"""
import argparse, json, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--start', type=float, default=0); ap.add_argument('--dur', type=float); ap.add_argument('--fps', type=int, default=24)
a = ap.parse_args(); SR = 22050
cmd = ['ffmpeg', '-v', 'error', '-ss', str(a.start), '-i', a.src] + (['-t', str(a.dur)] if a.dur else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
hop = SR / a.fps; win = 2048; n = int(len(x) / hop)
edges = np.geomspace(40, 11000, 33); fq = np.fft.rfftfreq(win, 1 / SR)
idx = [np.where((fq >= edges[i]) & (fq < edges[i + 1]))[0] for i in range(32)]
spec, rms, bass = [], [], []
xp = np.pad(x, (win, win))
for i in range(n):
    c = int(i * hop) + win; seg = xp[c - win // 2: c + win // 2] * np.hanning(win)
    S = np.abs(np.fft.rfft(seg))
    spec.append([float(S[j].mean()) if len(j) else 0.0 for j in idx]); rms.append(float(np.sqrt((seg ** 2).mean()))); bass.append(float(S[(fq > 30) & (fq < 150)].sum()))
spec = np.log1p(np.array(spec)); spec = spec / (np.percentile(spec, 99, axis=0) + 1e-9)
def norm(v): v = np.array(v); v = v / (np.percentile(v, 98) + 1e-9); return v
rms, bass = norm(rms), norm(bass)
# smooth: fast attack, slow release (looks musical)
def smooth(v, rel=0.82):
    o = np.zeros_like(v); p = 0
    for i, s in enumerate(v): p = s if s > p else p * rel + s * (1 - rel); o[i] = p
    return o
spec = np.stack([smooth(spec[:, k], 0.7) for k in range(32)], 1); rms = smooth(rms, 0.9); bass = smooth(bass, 0.75)
q = lambda v: np.clip(np.round(v * 100), 0, 100).astype(int).tolist()
json.dump({'fps': a.fps, 'n': 32, 'rms': q(rms), 'bass': q(bass), 'spec': [q(r) for r in spec]}, open(a.out, 'w'), separators=(',', ':'))
print('wrote', a.out, n, 'frames')
