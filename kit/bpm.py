"""Estimate tempo (BPM) and first-beat offset of a song section, numpy only.
usage: python bpm.py song.mp3 --start 42 --end 72   → prints {"bpm": 128.0, "beat_offset": 0.21}
"""
import argparse, subprocess, json, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--start', type=float, default=0); ap.add_argument('--end', type=float)
a = ap.parse_args(); SR = 22050
cmd = ['ffmpeg', '-v', 'error', '-ss', str(a.start), '-i', a.src] + (['-t', str(a.end - a.start)] if a.end else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
hop, win = 512, 2048
fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop] * np.hanning(win)
S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)))
flux = np.maximum(0, np.diff(S, axis=0)).sum(1); flux = (flux - flux.mean()) / (flux.std() + 1e-9)
fps = SR / hop
ac = np.correlate(flux, flux, 'full')[len(flux) - 1:]
lags = np.arange(len(ac)); bpms = 60 * fps / np.maximum(lags, 1)
ok = (bpms >= 70) & (bpms <= 180)
lag = lags[ok][np.argmax(ac[ok])]; bpm = 60 * fps / lag
# refine: comb-filter search over bpm (±3, 0.05 steps) and phase (sub-frame), on a smoothed onset curve
env = np.convolve(np.maximum(flux, 0), np.hanning(5), 'same')
fi = np.arange(len(env))
def score(b, ph):
    per = fps * 60 / b; pos = np.arange(ph, len(env) - 1, per)
    return np.interp(pos, fi, env).sum() / max(1, len(pos))
best = (-1, bpm, 0.0)
for b in np.arange(bpm - 3, bpm + 3, 0.05):
    per = fps * 60 / b
    for ph in np.arange(0, per, 0.25):
        v = score(b, ph)
        if v > best[0]: best = (v, b, ph)
_, bpm, ph = best
print(json.dumps({'bpm': round(float(bpm), 2), 'beat_offset': round(float(ph / fps + win / 2 / SR + hop / SR), 3)}))
