"""EP4 · L1-2 Tokens and compounding cost · FALLING BLOCKS.
Facts: models overview (priced per million input and output tokens); "Using the Messages API" (stateless: full history every request);
Agent SDK "How the agent loop works" (everything accumulates; repeated prefix is prompt cached, reducing cost and latency).
Token counts on screen are illustrative."""
import math                                                         # drop easing
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'ep04_tokens_and_cost'
SPEED = 1.12
LINES = [
    ('h0', "Your tenth message costs way more than your first. Here's why.", "Your 10th message costs way more than your first. Here's why."),
    ('b1', 'Claude reads in tokens: small chunks of text. You pay for every token in, and every token out.'),
    ('b2', 'Message one: a small block drops in.', 'Message 1: a small block drops in.'),
    ('b3', 'But the A.P.I. is stateless, so message two sends message one again. The stack grows.',
     'But the API is stateless, so message 2 sends message 1 again. The stack grows.'),
    ('b4', "By message ten, you're paying for the whole tower, every single turn.", "By message 10, you're paying for the whole tower, every single turn."),
    ('b5', 'Hit the top, and the context window is full.'),
    ('b6', 'The fix: keep your history lean, and let prompt caching cut the cost of the parts that repeat.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
WELL = (6, 42, 56, 128)                                             # x0, y0 (window top), x1, y1 on the grid
ROWW = [34, 46, 28, 40, 50, 30, 44, 36, 48, 26, 42, 38]            # block widths
TOK = [120, 200, 90, 160, 220, 110, 180, 140, 210, 100, 170, 150]  # illustrative tokens per message
COLS = ['violet', 'orange', 'gold', 'cyan']


def well(f, n, t, drop=None, flash=False, cached=0, full=False, box=WELL):
    """Playfield with n settled rows; `drop` = 0..1 progress of row n falling in."""
    x0, y0, x1, y1 = box
    f.box(x0 - 1, y0, x1 + 1, y1, 'white')
    f.p.line([(x0, y0 + 1), (x1, y0 + 1)], fill=C['bug'])              # context-window limit line
    for k in range(n + (1 if drop is not None else 0)):
        ry = y1 - 7 * (k + 1)
        if k == n:                                                   # the falling row
            ry = int(y0 + (ry - y0) * ease(drop))
        w = ROWW[k % len(ROWW)]
        col = 'white' if (flash and k < n and int(t * 8) % 2 == 0) else COLS[k % 4]
        f.box(x0 + 1, ry, x0 + 1 + w, ry + 6, col)
        if k < cached:                                               # cached rows get a gold edge
            f.p.rectangle([x0 + 1, ry, x0 + 1 + w, ry + 6], outline=C['gold'])
    if full and int(t * 4) % 2 == 0:
        f.p.rectangle([x0 - 1, y0, x1 + 1, y1], outline=C['bug'])


def meter(f, turn, inp, label='INPUT THIS TURN'):
    """Right-hand counter panel."""
    f.panel(720, 520, 1040, 900)
    f.text('TURN', 880, 560, 24, 'violet'); f.text(str(turn), 880, 610, 56)
    f.text('INPUT', 880, 720, 22, 'violet'); f.text(f'{inp:,}', 880, 770, 40, 'orange')
    f.text('TOKENS', 880, 830, 18, 'dim')


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    f.paper()
    if cur == 'h0':
        title_card(f, [('YOUR 10TH', 64, ('10TH',)), ('MESSAGE', 64, ()), ('COSTS WAY', 52, ()), ('MORE', 84, ('MORE',))], y=330)
        well(f, min(7, int(t * 3)), t, box=(17, 74, 73, 128))   # smaller well under the title
    elif cur == 'b1':
        f.text('TOKENS', 540, 470, 64, 'orange', shadow=True)
        toks = ['Hel', 'lo', ' Clau', 'de', ',', ' how', ' are', ' you', '?']
        for k, s in enumerate(toks):
            if lt > 0.3 + 0.18 * k:
                chip_word(f, s.strip() or '_', 130 + (k % 5) * 205, 640 + (k // 5) * 120, fill=COLS[k % 4], color='white', size=30)
        if lt > L * 0.55:
            chip_word(f, '$ PER TOKEN IN', 300, 960, fill='white', color='violet', size=26)
        if lt > L * 0.75:
            chip_word(f, '$ PER TOKEN OUT', 780, 960, fill='white', color='orange', size=26)
        f.bot(38, 112, t, 'idle')
    elif cur == 'b2':
        well(f, 0, t, drop=clamp((lt - 0.3) / 0.8)); meter(f, 1, TOK[0])
    elif cur == 'b3':
        well(f, 1, t, drop=clamp((lt - L * 0.45) / 0.8), flash=lt < L * 0.45)
        meter(f, 2, sum(TOK[:2]) if lt > L * 0.45 else TOK[0])
        if lt < L * 0.45:
            f.text('RE-SENT', 360, 1300, 30, 'bug')
    elif cur == 'b4':
        n = min(9, 1 + int(lt / (L * 0.8) * 8))                    # fast-forward to turn 10
        sub = (lt / (L * 0.8) * 8) % 1 if n < 9 else 1
        well(f, n, t, drop=sub if n < 10 else None, flash=sub < 0.3)
        meter(f, n + 1, sum(TOK[:n + 1]))
        if lt > L * 0.8:
            f.text('WHOLE TOWER', 360, 1300, 30, 'bug')
    elif cur == 'b5':
        well(f, 12, t, full=True); meter(f, 12, sum(TOK))
        s = back(lt / 0.4)
        chip_word(f, 'CONTEXT FULL!', 540, 470 - int(30 * (1 - s)), fill='bug', color='white', size=44, pad=22)
    elif cur == 'b6':
        lean = ease((lt - 0.5) / 1.2)                              # middle rows clear out
        n = int(12 - 6 * lean)
        well(f, n, t, cached=(3 if lt > L * 0.5 else 0))
        f.panel(720, 520, 1040, 960)
        f.text('FIX', 880, 560, 36, 'orange')
        f.text('1 LEAN', 880, 660, 26); f.text('HISTORY', 880, 700, 22)
        if lt > L * 0.5:
            f.text('2 CACHE', 880, 790, 26, 'gold'); f.text('REPEATS', 880, 830, 22)
    else:
        cta(f, lt, 'TOKEN MATH', 'STOP REASONS')
    if cur in ('b2', 'b3', 'b4', 'b5', 'b6'):
        f.text('(EXAMPLE NUMBERS)', 880, 1000 if cur != 'b6' else 1040, 16, 'dim')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('b3', 'b4', 'b5'))


def SFX(T):
    ev = [(T.start('b2') + 1.1, 'hit'), (T.start('b3') + T.dur('b3') * 0.45 + 0.8, 'hit'), (T.start('b5') + 0.1, 'wrong'),
          (T.start('b6') + T.dur('b6') * 0.5, 'powerup'), (T.start('c1'), 'clear')]
    ev += [(T.start('b1') + 0.3 + 0.18 * k, 'select') for k in range(9)]
    ev += [(T.start('b4') + T.dur('b4') * 0.8 * k / 8, 'select') for k in range(8)]
    return ev
