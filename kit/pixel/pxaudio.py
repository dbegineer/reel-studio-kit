"""Chiptune score, game sound effects and the final mix (all synthesised here, nothing licensed)."""
import json, os, wave                                   # voice timing file, wav I/O
import numpy as np                                      # synthesis

SR = 44100                                              # output sample rate


def note_hz(n):                                         # MIDI note number -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def square(f, dur, duty=0.25, vol=0.3):                 # pulse wave with a short decay envelope
    t = np.arange(int(SR * dur)) / SR
    w = np.where((t * f) % 1.0 < duty, 1.0, -1.0)
    env = np.minimum(1, t / 0.005) * np.exp(-t * 3.0)
    return (w * env * vol).astype(np.float32)


def triangle(f, dur, vol=0.35):                         # soft bass
    t = np.arange(int(SR * dur)) / SR
    w = 2 * np.abs(2 * ((t * f) % 1.0) - 1) - 1
    env = np.minimum(1, t / 0.005) * np.minimum(1, (dur - t) / 0.02)
    return (w * env * vol).astype(np.float32)


def noise(dur, vol=0.15, decay=40):                     # hi-hat / hit
    t = np.arange(int(SR * dur)) / SR
    return (np.random.default_rng(7).uniform(-1, 1, len(t)) * np.exp(-t * decay) * vol).astype(np.float32)


def put(buf, x, at):                                    # add clip x into buf at time `at` (seconds)
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


def music(total, bpm=112, mood='bright'):
    """Looping 4-bar chiptune: triangle bass, pulse arpeggio, light hats. mood picks the chord set."""
    beat = 60 / bpm
    prog = {'bright': [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)],    # C Am F G
            'tense': [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]}[mood]  # Am F G E
    buf = np.zeros(int(SR * (total + 1)), np.float32)
    t, bar = 0.0, 0
    while t < total:
        ch = prog[bar % 4]
        for b in range(4):                              # one bar = 4 beats
            put(buf, triangle(note_hz(ch[0] - 24), beat * 0.9), t + b * beat)
            for s in range(2):                          # arpeggio in eighth notes
                n = ch[(b * 2 + s) % 3] + (12 if (b * 2 + s) % 4 == 3 else 0)
                put(buf, square(note_hz(n), beat * 0.45, duty=0.25, vol=0.10), t + b * beat + s * beat / 2)
            put(buf, noise(0.05, 0.05), t + b * beat + beat / 2)
        t += 4 * beat; bar += 1
    return buf[:int(SR * total)]


def sfx(name):
    """Game sound effects."""
    if name == 'coin':                                  # two quick high notes
        return np.concatenate([square(note_hz(83), 0.06, 0.5, 0.22), square(note_hz(88), 0.18, 0.5, 0.22)])
    if name == 'jump':                                  # rising sweep
        t = np.arange(int(SR * 0.18)) / SR; f = 300 + 900 * t / 0.18
        return (np.where((np.cumsum(f) / SR) % 1 < 0.5, 1, -1) * np.exp(-t * 6) * 0.18).astype(np.float32)
    if name == 'select':                                # short menu blip
        return square(note_hz(76), 0.07, 0.5, 0.18)
    if name == 'hit':                                   # thud + noise
        return noise(0.2, 0.35, 18) + triangle(note_hz(40), 0.2, 0.3)[:int(SR * 0.2)]
    if name == 'powerup':                               # rising arpeggio
        return np.concatenate([square(note_hz(n), 0.06, 0.25, 0.18) for n in (72, 76, 79, 84, 88)])
    if name == 'clear':                                 # level-clear jingle
        seq = [(72, .12), (76, .12), (79, .12), (84, .36), (79, .12), (84, .5)]
        return np.concatenate([square(note_hz(n), d, 0.5, 0.06) for n, d in seq])   # quiet: it plays under the CTA voice
    if name == 'wrong':                                 # low buzz
        return square(note_hz(45), 0.35, 0.5, 0.2)
    if name == 'whoosh':                                # transition swish
        t = np.arange(int(SR * 0.25)) / SR
        return (np.random.default_rng(3).uniform(-1, 1, len(t)) * np.sin(np.pi * t / 0.25) * 0.12).astype(np.float32)
    raise ValueError(name)


def load_wav(path):                                     # mono float32, resampled to SR
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    if sr != SR:                                        # linear resample is fine for speech
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    return x


def mix(total, voice_events, sfx_events, out_wav, mood='bright', music_db=-21):
    """voice_events: [(start, wav_path)]; sfx_events: [(time, name)]. Ducks the music under the voice."""
    vo = np.zeros(int(SR * (total + 1)), np.float32)
    for at, p in voice_events:
        put(vo, load_wav(p), at)
    mu = music(total + 1, mood=mood) * 10 ** (music_db / 20) / 0.15
    env = np.convolve((np.abs(vo) > 0.02).astype(np.float32), np.ones(int(SR * 0.25)) / (SR * 0.25), 'same')
    mu *= 1 - 0.55 * np.clip(env * 3, 0, 1)            # duck under speech
    fx = np.zeros_like(vo)
    for at, name in sfx_events:
        put(fx, sfx(name), at)
    fx *= 1 - 0.6 * np.clip(env * 3, 0, 1)            # effects dip under speech too, so the voice always wins
    out = vo * 1.0 + mu + fx * 0.8
    out = out[:int(SR * total)]
    out /= max(1.0, np.abs(out).max() / 0.95)           # avoid clipping
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
