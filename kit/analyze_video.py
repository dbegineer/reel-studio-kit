"""Analyze a sample video (a creator's own reel) → measurable style fingerprint + images for visual review.

Free and local (ffmpeg + numpy + PIL). It measures what can be measured; the model then *looks* at
hook.jpg / sheet.jpg to judge content, on-screen text, fonts, characters and hook type.

usage: python analyze_video.py sample.mp4 outdir/
outputs: outdir/report.json  outdir/hook.jpg (first 3 s, 7 frames)  outdir/sheet.jpg (whole video)  outdir/palette.png
"""
import json, subprocess, sys, os, re, numpy as np
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

# ── metadata ──
pr = json.loads(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate,channels', '-of', 'json', src]).stdout)
dur = float(pr['format']['duration'])
vs = next(s for s in pr['streams'] if s['codec_type'] == 'video')
W, H = vs['width'], vs['height']; n, d = vs['r_frame_rate'].split('/'); fps = float(n) / float(d)
has_audio = any(s['codec_type'] == 'audio' for s in pr['streams'])
rep = {'file': os.path.basename(src), 'duration_s': round(dur, 2), 'resolution': f'{W}x{H}', 'fps': round(fps, 2),
       'aspect': '9:16 vertical' if H > W * 1.6 else ('1:1' if abs(W - H) < 20 else ('16:9' if W > H else 'portrait')), 'has_audio': has_audio}

# ── frames: 4 per second, small ──
SW = 180; SH = int(SW * H / W) // 2 * 2
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=4,scale={SW}:{SH}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
F = np.frombuffer(p.stdout, np.uint8).reshape(-1, SH, SW, 3).astype(np.float32)

# content box (letterbox / pillarbox borders)
mx = F.max(0).max(2)
rows, cols = np.where(mx.max(1) > 24)[0], np.where(mx.max(0) > 24)[0]
box = [int(cols.min() * W / SW), int(rows.min() * H / SH), int((cols.max() + 1) * W / SW), int((rows.max() + 1) * H / SH)] if len(rows) else [0, 0, W, H]
area = (box[2] - box[0]) * (box[3] - box[1]) / (W * H)
rep['content_box'] = {'xyxy': box, 'fills_frame_pct': round(100 * area), 'note': 'has borders, content is inset' if area < 0.9 else 'full frame'}

# light / colour
gray = F.mean(3)
hsv = np.stack([np.asarray(Image.fromarray(f.astype(np.uint8)).convert('HSV')) for f in F[::4]]).astype(np.float32)
rep['look'] = {'brightness_0_255': round(float(gray.mean())), 'contrast_std': round(float(gray.std(axis=(1, 2)).mean())),
               'saturation_0_255': round(float(hsv[..., 1].mean())),
               'tone': 'dark' if gray.mean() < 70 else ('bright' if gray.mean() > 160 else 'mid'),
               'colour': 'near monochrome' if hsv[..., 1].mean() < 35 else ('vivid' if hsv[..., 1].mean() > 120 else 'moderate')}
# palette: k-means on pixels
px = F[::2, ::4, ::4].reshape(-1, 3); rng = np.random.default_rng(0); px = px[rng.choice(len(px), min(20000, len(px)), replace=False)]
C = px[rng.choice(len(px), 6, replace=False)]
for _ in range(12):
    lab = ((px[:, None] - C[None]) ** 2).sum(2).argmin(1)
    C = np.array([px[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(6)])
cnt = np.bincount(lab, minlength=6); order = cnt.argsort()[::-1]
rep['palette'] = [{'hex': '#%02X%02X%02X' % tuple(C[k].astype(int)), 'share_pct': round(100 * cnt[k] / cnt.sum())} for k in order]
sw = Image.new('RGB', (600, 80)); dr = ImageDraw.Draw(sw); x = 0
for k in order:
    w = int(600 * cnt[k] / cnt.sum()); dr.rectangle([x, 0, x + w, 80], fill=tuple(C[k].astype(int))); x += w
sw.save(f'{out}/palette.png')

# accent: the most saturated frequent hue
s, v, h = hsv[..., 1], hsv[..., 2], hsv[..., 0]
m = (s > 140) & (v > 120)
if m.mean() > 0.002:
    hh = h[m]; hist = np.histogram(hh, 36, (0, 256))[0]; b = hist.argmax(); sel = (hh >= b * 256 / 36) & (hh < (b + 1) * 256 / 36)
    rep['accent_guess'] = {'hue_bin_deg': int(b * 10), 'saturated_pixels_pct': round(100 * float(m.mean()), 1)}

# pacing: cuts + motion
sc = run(['ffmpeg', '-v', 'info', '-i', src, '-vf', 'scale=270:-2,select=gt(scene\\,0.32),showinfo', '-an', '-f', 'null', '-'])
cuts = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', sc.stderr)]
diff = np.abs(np.diff(gray, axis=0)).mean((1, 2))
rep['pacing'] = {'cuts': len(cuts), 'cut_times_s': [round(c, 2) for c in cuts[:40]],
                 'cuts_per_min': round(60 * len(cuts) / dur, 1), 'avg_shot_s': round(dur / (len(cuts) + 1), 2),
                 'motion_0_100': round(float(min(100, diff.mean() * 4)), 1),
                 'style': ('fast cuts' if len(cuts) / dur > 0.5 else 'moderate' if len(cuts) / dur > 0.15 else 'few cuts: continuous/animated or static') +
                          (', high motion' if diff.mean() > 8 else ', low motion' if diff.mean() < 2 else '')}
first_change = next((i / 4 for i, dv in enumerate(diff) if dv > 3), None)
rep['hook'] = {'first_visual_change_s': first_change, 'first_cut_s': cuts[0] if cuts else None}

# ── audio ──
if has_audio:
    lu = run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'ebur128', '-f', 'null', '-']).stderr
    I = re.findall(r'I:\s+(-?[0-9.]+) LUFS', lu)
    SR = 16000
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    hop = 160; env = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, 'same')[::hop])            # 100 Hz envelope
    env_db = 20 * np.log10(env + 1e-6)
    silence = float((env_db < env_db.max() - 40).mean())
    # syllable-rate modulation (3-7 Hz) vs beat-rate (1-3 Hz): speech has strong 3-7 Hz envelope energy
    e = env - env.mean(); spec = np.abs(np.fft.rfft(e * np.hanning(len(e)))); fq = np.fft.rfftfreq(len(e), 1 / 100)
    syl = spec[(fq >= 3) & (fq <= 7)].sum(); beat = spec[(fq >= 1) & (fq < 3)].sum()
    ratio = float(syl / (beat + 1e-9))
    voice = 'voiceover/speech likely' if ratio > 1.15 else ('music-led, speech possible' if ratio > 0.8 else 'music only likely')
    rep['audio'] = {'loudness_LUFS': float(I[-1]) if I else None, 'silence_pct': round(100 * silence), 'speech_vs_beat_modulation': round(ratio, 2),
                    'estimate': voice, 'note': 'heuristic; watch/listen to confirm. No transcript offline: for speech, use vidIQ watch on a public link.'}
    try:
        bpm = run([sys.executable, os.path.join(os.path.dirname(__file__), 'bpm.py'), src, '--end', str(min(dur, 40))])
        rep['audio']['tempo'] = json.loads(bpm.stdout)
    except Exception: pass

# ── images for the model to look at ──
def grab(t, w=270):
    x0, y0, x1, y1 = box; crop = f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0},' if area < 0.9 else ''   # drop black borders
    q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'{crop}scale={w}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    import io; return Image.open(io.BytesIO(q)).convert('RGB') if q else None
def tile(ts, cols, w, path, label=True):
    ims = [(t, grab(t, w)) for t in ts]; ims = [(t, i) for t, i in ims if i]
    if not ims: return
    h = ims[0][1].height; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w, rows * h), (20, 20, 20)); dr = ImageDraw.Draw(sheet)
    for k, (t, im) in enumerate(ims):
        x, y = (k % cols) * w, (k // cols) * h; sheet.paste(im, (x, y))
        if label: dr.rectangle([x, y, x + 56, y + 18], fill=(0, 0, 0)); dr.text((x + 4, y + 3), f'{t:.1f}s', fill=(255, 255, 0))
    sheet.save(path, quality=88)
tile([0, 0.5, 1, 1.5, 2, 2.5, 3], 7, 220, f'{out}/hook.jpg')
step = max(1.0, dur / 24); tile(list(np.arange(0, dur - 0.1, step))[:24], 8, 180, f'{out}/sheet.jpg')

json.dump(rep, open(f'{out}/report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
