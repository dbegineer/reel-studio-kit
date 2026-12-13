"""EP2 · L0-2 Your first API call · PLATFORMER. Facts: Create a Message API reference; streaming example (id, content, model, stop_reason, usage)."""
import math                                                     # jump arcs
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'ep02_first_api_call'
SPEED = 1.12
LINES = [
    ('h0', 'Your first Claude A.P.I. call needs just three things.', 'Your first Claude API call needs just 3 things.'),
    ('b1', 'Level one: collect the model. Which brain answers you? Claude opus five five.', 'Level 1: collect the model. Which brain answers you? claude-opus-5-5.'),
    ('b2', 'Level two: collect max tokens. How long can the answer get?', 'Level 2: collect max_tokens. How long can the answer get?'),
    ('b3', "Level three: collect messages. What you're actually asking.", "Level 3: collect messages. What you're actually asking."),
    ('b4', "Hit send, and the response chest opens. But what's inside?"),
    ('b5', "Content: the answer. Stop reason: why Claude stopped. Usage: input and output tokens. That's your bill.",
     "content: the answer. stop_reason: why Claude stopped. usage: input and output tokens. That's your bill."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
ITEMS = ['model', 'max_tokens', 'messages']
CODE = ['client.messages.create(', '  model="claude-opus-5-5",', '  max_tokens=1024,', '  messages=[{"role": "user",', '    "content": "Hi, Claude"}]', ')']
SHOW = {'b1': 2, 'b2': 3, 'b3': 5, 'b4': 6, 'b5': 6}            # code lines visible per scene


def slots(f, have):                                              # HUD: three item slots
    for k, it in enumerate(ITEMS):
        x = 200 + k * 340
        chip_word(f, it, x, 470, fill='gold' if k < have else 'white', color='ink' if k < have else 'dim', size=22, pad=14)


def code(f, n, hi=None):                                         # dark code screen
    f.rect(60, 540, 1020, 900, 'screen', 'ink', 8)
    for i, ln in enumerate(CODE[:n]):
        f.text(ln, 90, 570 + i * 52, 24, 'gold' if i == hi else 'white', center=False)


def collect(f, t, lt, k):
    """Walk in, jump, bump the block, a labelled coin pops up and flies to its slot."""
    walk = lt < 0.8
    f.world(scroll=(t if walk else T0[0]) * 12, seed=20 + k)
    f.chip(38, 82)                                                 # block just above the bot's jump peak
    jp = clamp((lt - 0.8) / 0.5)
    y = 112 - 22 * math.sin(math.pi * jp) if 0 < jp < 1 else 112
    f.bot(38, y, t, 'walk' if walk else ('jump' if 0 < jp < 1 else 'idle'))
    cp = clamp((lt - 1.05) / 0.8)                                  # labelled coin pops out and flies up to its slot (full res, on top)
    if 0 < cp < 1:
        x = 44 * 12 + (200 + k * 340 - 44 * 12) * ease(cp); y = 950 - 480 * ease(cp)
        chip_word(f, ITEMS[k], int(x), int(y), fill='gold', size=26, pad=14)


T0 = [0.0]                                                       # scroll freeze helper


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    T0[0] = T.start(cur) + 0.8
    if cur == 'h0':
        f.world(scroll=t * 12, seed=19)
        f.bot(-14 + min(t, 1.3) * 30, 112, t, 'walk' if t < 1.3 else 'idle')
        title_card(f, [('YOUR FIRST', 60, ()), ('API CALL', 84, ('API',)), ('NEEDS 3 THINGS', 52, ('3',))], y=360)
        for k in range(3):
            f.coin(26 + k * 14, 70, t + k * 0.2)
    elif cur in ('b1', 'b2', 'b3'):
        k = int(cur[1]) - 1
        collect(f, t, lt, k)
        slots(f, k + (1 if lt > 1.85 else 0))
        code(f, SHOW[cur] if lt > 1.85 else SHOW.get('b' + str(k), 1), hi=SHOW[cur] - 1 if lt > 1.85 else None)
    elif cur == 'b4':
        f.world(scroll=(T.start('b4') + min(lt, 1.2)) * 12, seed=23)
        f.terminal(60, 112)
        f.bot(30 + min(lt, 1.2) * 12, 112, t, 'walk' if lt < 1.2 else 'happy')
        slots(f, 3); code(f, 6)
        f.box(44, 98, 58, 110, 'gold'); f.p.rectangle([44, 103, 58, 104], fill=C['orange'])   # the response chest
        if lt > 1.4 and int(t * 4) % 2 == 0:
            f.text('SEND >', 540, 960, 40, 'orange', shadow=True)
    elif cur == 'b5':
        f.world(seed=23)
        f.terminal(60, 112); f.bot(44, 112, t, 'happy')
        f.text('RESPONSE', 540, 450, 48, 'orange', shadow=True)
        parts = [('content', 'THE ANSWER', 'violet', 0.0), ('stop_reason', 'WHY IT STOPPED', 'cyan', 0.3), ('usage', 'TOKENS = YOUR BILL', 'orange', 0.62)]
        for k, (key, what, col, frac) in enumerate(parts):
            if lt > L * frac:
                a = back((lt - L * frac) / 0.3)
                y = 590 + k * 190 - int(30 * (1 - a))
                chip_word(f, key, 330, y, fill=col, color='white', size=34, pad=22)
                f.text(what, 600, y - 16, 28, center=False)
    else:
        cta(f, lt, 'API CALLS', 'WHY CLAUDE FORGETS')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('b5',))


def SFX(T):
    ev = []
    for i in ('b1', 'b2', 'b3'):
        ev += [(T.start(i) + 0.8, 'jump'), (T.start(i) + 1.05, 'coin'), (T.start(i) + 1.85, 'select')]
    ev += [(T.start('b4') + 1.4, 'powerup')]
    ev += [(T.start('b5') + T.dur('b5') * f_, 'select') for f_ in (0, 0.3, 0.62)]
    ev += [(T.start('c1'), 'clear')]
    return ev
