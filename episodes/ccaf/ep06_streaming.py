"""EP6 · L1-4 Streaming · RACING. Facts: "Streaming messages" (stream: true, server-sent events, event types, SDK final-message helper)."""
import math                                                     # spinner angle
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions, road, kart

NAME = 'ep06_streaming'
SPEED = 1.12
LINES = [
    ('h0', "Claude types word by word. It's not just for show."),
    ('b1', 'Two karts, same answer. One waits for the full response. One streams.'),
    ('b2', 'Set stream to true, and the answer arrives as server-sent events.', 'Set "stream": true, and the answer arrives as server-sent events.'),
    ('b3', 'Message start. Then content block deltas, piece by piece. Then message stop.',
     'message_start. Then content_block_delta, piece by piece. Then message_stop.'),
    ('b4', 'The streaming kart shows words instantly. Your users stop staring at a spinner.'),
    ('b5', "And you don't lose the full answer. The S.D.K. stream helper collects everything into the final message.",
     "And you don't lose the full answer. The SDK stream helper collects everything into the final message."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
ANSWER = 'Tests passed: 42 of 42. No bugs found.'.split()


def spinner(f, cx, cy, t, r=40):
    """Loading spinner (full res)."""
    def fn(d):
        for k in range(8):
            a = t * 6 + k * math.pi / 4
            s = 6 + k * 1.5
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.rectangle([x - s, y - s, x + s, y + s], fill=C['ink'] if k > 5 else C['grey'])
    f.calls.append(fn)


def answer_box(f, x0, y0, x1, n, title, col):
    """Answer bubble showing the first n words."""
    f.panel(x0, y0, x1, y0 + 300)
    f.text(title, (x0 + x1) // 2, y0 + 28, 24, col)
    words, rows, cur = ANSWER[:n], [], ''
    for w in words:
        if len(cur) + len(w) > 12:
            rows.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    rows.append(cur)
    for i, r in enumerate(rows[:4]):
        f.text(r, (x0 + x1) // 2, y0 + 90 + i * 46, 24)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    road(f, t, speed=70)
    if cur == 'h0':
        title_card(f, [('CLAUDE TYPES', 60, ()), ('WORD BY', 72, ('WORD',)), ('WORD', 72, ('WORD',))], y=330)
        n = min(len(ANSWER), int(t * 4))
        f.panel(140, 720, 940, 900); f.text(' '.join(ANSWER[:n]) + ('_' if int(t * 4) % 2 else ''), 540, 790, 26)
        kart(f, 35, 110, 'violet', t)
    elif cur in ('b1', 'b4'):
        stream_n = min(len(ANSWER), int(lt * 3) + 1)
        answer_box(f, 40, 450, 520, 0, 'WAITS', 'bug')
        spinner(f, 280, 640, t)
        answer_box(f, 560, 450, 1040, stream_n, 'STREAMS', 'green')
        kart(f, 14, 110, 'grey', t, 'WAIT', lab_y=1250, moving=False)
        kart(f, 54, 110 - int(ease(lt / 2) * 30), 'violet', t, 'STREAM', lab_y=1250)
        if cur == 'b4' and lt > 1:
            f.text('WORDS INSTANTLY', 800, 800, 22, 'green'); f.text('STILL SPINNING', 280, 800, 22, 'bug')
    elif cur == 'b2':
        f.rect(140, 470, 940, 640, 'screen', 'ink', 8)
        f.text('"stream": true', 540, 535, 44, 'gold')
        if lt > 1.0:
            chip_word(f, 'SERVER-SENT EVENTS', 540, 740, fill='violet', color='white', size=32)
        kart(f, 35, 110 - int(ease((lt - 0.4) / 1.5) * 20), 'violet', t, 'STREAM', lab_y=1300)
        if int(t * 4) % 2 == 0:                                  # starter flag waves
            f.box(10, 96, 22, 104, 'white'); f.p.rectangle([10, 96, 13, 99], fill=C['ink']); f.p.rectangle([16, 96, 19, 99], fill=C['ink'])
            f.p.rectangle([13, 100, 16, 103], fill=C['ink']); f.p.rectangle([19, 100, 22, 103], fill=C['ink'])
    elif cur == 'b3':                                            # event signs pass as checkpoints; text pieces fly into the bubble
        evs = [('message_start', 0.0), ('content_block_delta', 0.25), ('content_block_delta', 0.45), ('content_block_delta', 0.62), ('message_stop', 0.82)]
        for k, (e, at) in enumerate(evs):
            if lt > L * at:
                chip_word(f, e, 540, 470 + k * 80, fill='white' if 'delta' not in e else 'violet_l', color='violet' if 'delta' in e else 'orange', size=24, pad=12)
        n = int(clamp((lt - L * 0.25) / (L * 0.6)) * len(ANSWER))
        answer_box(f, 160, 880, 920, n, 'ANSWER', 'violet')
        kart(f, 35, 118, 'violet', t)
    elif cur == 'b5':                                            # the SDK helper gathers all pieces into one message
        f.rect(100, 470, 980, 560, 'screen', 'ink', 8)
        f.text('stream.get_final_message()', 540, 500, 28, 'gold')
        g = ease((lt - 0.8) / 2.0)
        for k, w in enumerate(ANSWER):
            sx, sy = 140 + (k % 4) * 240, 660 + (k // 4) * 90
            tx, ty = 540, 1000
            chip_word(f, w, int(sx + (tx - sx) * g), int(sy + (ty - sy) * g), fill='violet_l', size=22, pad=10)
        if g >= 1:
            f.panel(100, 940, 980, 1080); f.text('FINAL MESSAGE', 540, 965, 26, 'orange'); f.text(' '.join(ANSWER[:4]) + ' ...', 540, 1015, 22)
        kart(f, 35, 118, 'violet', t)
    else:
        cta(f, lt, 'STREAMING', 'SYSTEM PROMPTS')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b4', 'b5')]
    ev += [(T.start('b3') + T.dur('b3') * a, 'select') for a in (0.0, 0.25, 0.45, 0.62, 0.82)]
    ev += [(T.start('b5') + 2.8, 'powerup'), (T.start('c1'), 'clear')]
    return ev
