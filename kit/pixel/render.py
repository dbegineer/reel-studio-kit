"""Render a pixel-game episode: voice (Kokoro) -> timeline -> frames -> chiptune mix -> mp4.
usage: python render.py episode.py out_dir [--opuscar /path/to/lemo-opuscar] [--preview 0-6] [--stills 1,5,9]
An episode file defines LINES = [(id, text), ...], draw(f, t, T), and optionally SFX(T), MOOD, GAP, TAIL."""
import argparse, importlib.util, json, os, subprocess, sys   # CLI, episode loading, tools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pxlib, pxaudio                                        # engine + audio

ap = argparse.ArgumentParser()
ap.add_argument('episode'); ap.add_argument('out')
ap.add_argument('--opuscar', default='/home/claude/lemomo-ai/lemo-opuscar')  # where the Kokoro voice tool lives
ap.add_argument('--voices', default=None)                    # reuse an existing voices folder
ap.add_argument('--preview', default=None)                   # "a-b" seconds: render only that span
ap.add_argument('--stills', default=None)                    # comma list of times: save PNG stills only
ap.add_argument('--fps', type=int, default=30)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

spec = importlib.util.spec_from_file_location('ep', a.episode); ep = importlib.util.module_from_spec(spec); spec.loader.exec_module(ep)

# 1. voice: synthesise only lines whose text changed
vdir = a.voices or os.path.join(a.out, 'voices'); os.makedirs(vdir, exist_ok=True)
LS = dict({'c1': 1.0}, **getattr(ep, 'LINE_SPEED', {}))     # CTA line slower and clearer unless the episode says otherwise
lines = [{'id': i, 'text': t, 'voice': getattr(ep, 'VOICE', 'am_michael'), 'speed': LS.get(i, getattr(ep, 'SPEED', 1.07))} for i, t, *_ in ep.LINES]
prev = os.path.join(vdir, 'lines.json')
old = {l['id']: (l['text'], l.get('speed'), l.get('voice')) for l in json.load(open(prev))} if os.path.exists(prev) else {}  # re-voice when text, speed or voice changes
todo = [l for l in lines if old.get(l['id']) != (l['text'], l['speed'], l['voice']) or not os.path.exists(os.path.join(vdir, l['id'] + '.wav'))]
if todo:
    json.dump(todo, open(os.path.join(a.out, 'todo.json'), 'w'))
    tmp = os.path.join(a.out, 'tts_tmp'); os.makedirs(tmp, exist_ok=True)
    py = os.path.join(a.opuscar, '.venv', 'bin', 'python')
    subprocess.run([py, os.path.join(a.opuscar, 'core/tts/tts.py'), os.path.join(a.out, 'todo.json'), tmp], check=True)
    dur_new = json.load(open(os.path.join(tmp, 'dur.json')))
    for l in todo:
        os.replace(os.path.join(tmp, l['id'] + '.wav'), os.path.join(vdir, l['id'] + '.wav'))
    durp = os.path.join(vdir, 'dur.json'); dur = json.load(open(durp)) if os.path.exists(durp) else {}
    dur.update(dur_new); json.dump(dur, open(durp, 'w'), indent=1)
json.dump(lines, open(prev, 'w'), indent=1)
dur = json.load(open(os.path.join(vdir, 'dur.json')))


# 2. timeline: lines back to back with a small gap
class Timeline:
    def __init__(self, ids, dur, gap, lead, tail):
        self.s, self.e, t = {}, {}, lead
        for i in ids:
            self.s[i] = t; self.e[i] = t + dur[i]; t = self.e[i] + gap.get(i, gap.get('*', 0.25))
            nxt = ids[ids.index(i) + 1] if ids.index(i) + 1 < len(ids) else None
            if nxt == 'c1':
                t += 0.7                                             # room for the level-clear jingle before the CTA voice
        self.total = t + tail; self.ids = ids

    def start(self, i): return self.s[i]
    def end(self, i): return self.e[i]
    def dur(self, i): return self.e[i] - self.s[i]
    def vis(self, i): return self.s[i] - (0.75 if i == 'c1' else 0.0)   # the end card appears with the jingle, before the CTA voice
    def lt(self, i, t): return t - self.vis(i)                # local time inside scene i

    def cur(self, t):                                         # line active at t (the last one started)
        c = self.ids[0]
        for i in self.ids:
            if t >= self.vis(i) - 0.05:
                c = i
        return c


ids = [l[0] for l in ep.LINES]
T = Timeline(ids, dur, getattr(ep, 'GAP', {'*': 0.25}), getattr(ep, 'LEAD', 0.3), getattr(ep, 'TAIL', 1.8))
T.text = {l[0]: (l[2] if len(l) > 2 else l[1]) for l in ep.LINES}  # on-screen text
print(f'total {T.total:.1f}s')

# 3. frames
if a.stills:
    for ts in a.stills.split(','):
        f = pxlib.Frame(); ep.draw(f, float(ts), T); f.image().save(os.path.join(a.out, f'still_{float(ts):05.1f}.png'))
    sys.exit(0)
t0, t1 = (0.0, T.total) if not a.preview else map(float, a.preview.split('-'))
video = os.path.join(a.out, 'video.mp4')
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{pxlib.W}x{pxlib.H}', '-r', str(a.fps), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', video], stdin=subprocess.PIPE)
n = int((t1 - t0) * a.fps)
for k in range(n):
    t = t0 + k / a.fps
    f = pxlib.Frame(); ep.draw(f, t, T)
    ff.stdin.write(f.image().tobytes())
ff.stdin.close(); ff.wait()

# 4. audio + mux
voice = [(T.start(i), os.path.join(vdir, i + '.wav')) for i in ids]
fx = ep.SFX(T) if hasattr(ep, 'SFX') else []
if 'c1' in T.s:                                              # jingle always plays in the pause before the CTA voice
    fx = [(T.start('c1') - 0.75, n) if n == 'clear' else (at, n) for at, n in fx]
wav = os.path.join(a.out, 'mix.wav')
pxaudio.mix(T.total, voice, fx, wav, mood=getattr(ep, 'MOOD', 'bright'))
final = os.path.join(a.out, getattr(ep, 'NAME', 'episode') + '.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-ss', str(t0), '-t', str(t1 - t0), '-i', wav,
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest', '-movflags', '+faststart', final], check=True)
print(final)
