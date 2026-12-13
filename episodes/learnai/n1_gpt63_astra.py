"""N1 · AI news: GPT-6.3 Astra (Dec 11, 2026) · RACING.
Sources: OpenAI launch page; The New Stack; AI Weekly (24 h persistent mode, 7 of 9 benchmarks, Fable 5.2 leads 2);
Crypto Briefing (Artificial Analysis index: 2nd, 1 point behind Fable 5.2); TestingCatalog / Digitbin ($8 / $40 unchanged)."""
import math                                                    # kart wobble
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'n1_gpt63_astra'
SPEED = 1.1
MOOD = 'tense'
LINES = [
    ('h0', "OpenAI's new model can work on one task for twenty-four hours straight.", "OpenAI's new model can work on one task for 24 hours straight."),
    ('b1', 'Breaking: on December eleventh, OpenAI launched G.P.T. six point three Astra, its new flagship model.',
     'Breaking: on December 11, OpenAI launched GPT-6.3 Astra, its new flagship model.'),
    ('b2', 'New engine parts: it can now see and hear, with native audio and video understanding.'),
    ('b3', 'And a persistent mode that runs a single request for up to twenty-four hours.', 'And a persistent mode that runs a single request for up to 24 hours.'),
    ('b4', "The race: OpenAI's own chart puts it first on seven of nine benchmarks. Claude Fable five point two leads the other two.",
     "The race: OpenAI's own chart puts it first on 7 of 9 benchmarks. Claude Fable 5.2 leads the other two."),
    ('b5', "But on the independent Artificial Analysis Intelligence Index, it's second, one point behind Fable five point two.",
     "But on the independent Artificial Analysis Intelligence Index, it's second: one point behind Fable 5.2."),
    ('b6', 'Price unchanged: eight dollars in, forty out, per million tokens.', 'Price unchanged: $8 in, $40 out, per million tokens.'),
    ('b7', "So who's leading? Depends on your track. Test it on your own work."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
KARTS = [('ASTRA', 'gold'), ('FABLE 5.2', 'orange'), ('GEMINI 4 NEON', 'cyan')]


def track(f, t, speed=60):
    """Top-down road on the paper with scrolling lane dashes."""
    f.paper()
    f.p.rectangle([12, 0, 78, 160], fill=C['grey']); f.p.line([(12, 0), (12, 160)], fill=C['ink']); f.p.line([(78, 0), (78, 160)], fill=C['ink'])
    off = int(t * speed) % 12
    for y in range(-12, 160, 12):                               # dashes move down = karts move up
        for x in (34, 56):
            f.p.line([(x, y + off), (x, y + off + 5)], fill=C['white'])


def kart(f, x, y, col, t, label=None, lab_y=None, k=2):
    """Top-down kart drawn k x bigger: body, wheels, windscreen, exhaust puffs. (x, y) = top-left on the grid."""
    y = y + (1 if int(step(t) * 10) % 2 else 0)
    p = f.p
    R = lambda x0, y0, x1, y1, **kw: p.rectangle([x + x0 * k, y + y0 * k, x + x1 * k + k - 1, y + y1 * k + k - 1], **kw)
    for wx, wy in ((-1, 1), (9, 1), (-1, 9), (9, 9)):
        R(wx, wy, wx + 1, wy + 2, fill=C['ink'])                          # wheels
    R(0, 0, 9, 12, fill=C['ink']); R(0, 0, 9, 12, fill=C[col]); p.rectangle([x, y, x + 10 * k - 1, y + 13 * k - 1], outline=C['ink'])
    R(3, 3, 6, 5, fill=C['screen']); R(4, 3, 4, 3, fill=C['eye'])            # windscreen with a glint
    R(2, 9, 7, 9, fill=C['ink'])                                           # spoiler line
    if int(step(t) * 8) % 2 == 0:
        R(4, 14, 5, 15, fill=C['dim'])                                     # exhaust puff
    if label:
        chip_word(f, label, (x + 5 * k) * 12, (lab_y if lab_y is not None else (y - 4) * 12), size=24, pad=12)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    track(f, t)
    if cur == 'h0':                                             # hook: 24-hour clock + a kart racing up
        f.text('ONE TASK', 540, 360, 64, shadow=True)
        f.text('24 HOURS', 540, 470, 96, 'orange', shadow=True)
        f.text('STRAIGHT', 540, 610, 64, shadow=True)
        hh = int(t * 9) % 24
        chip_word(f, f'{hh:02d}:{int(t * 120) % 60:02d}', 540, 800, fill='white', size=48)
        kart(f, 35, 112 - min(t, 2) * 10, 'gold', t)
    elif cur == 'b1':
        if int(t * 4) % 2 == 0:
            chip_word(f, 'BREAKING', 540, 480, fill='bug', color='white', size=48, pad=22)
        f.panel(120, 580, 960, 820)
        f.text('GPT-6.3 ASTRA', 540, 630, 48, 'orange'); f.text('OPENAI  ·  DEC 11', 540, 720, 28, 'dim')
        kart(f, 35, 130 - ease(lt / 1.5) * 34, 'gold', t, 'ASTRA')
    elif cur == 'b2':
        f.text('PIT STOP', 540, 470, 56, 'orange', shadow=True)
        for k, (s, col) in enumerate((('AUDIO', 'violet'), ('VIDEO', 'cyan'))):
            a = back((lt - 0.8 - 0.6 * k) / 0.3)
            if a > 0.05:
                chip_word(f, '+ ' + s, 300 + k * 480, 640 - int(30 * (1 - a)), fill=col, color='white', size=40, pad=24)
        f.text('NATIVE UNDERSTANDING', 540, 780, 28)
        kart(f, 35, 96, 'gold', t, 'ASTRA')
    elif cur == 'b3':
        f.text('PERSISTENT MODE', 540, 470, 48, 'orange', shadow=True)
        g = ease((lt - 0.6) / 2.4)
        f.text('FUEL', 140, 600, 28, center=False)
        f.bar(140, 650, 940, 730, g, 'orange')
        f.text(f'{int(24 * g)}H', 540, 760, 48, 'ink')
        f.text('ONE REQUEST, UP TO 24 HOURS', 540, 860, 26)
        kart(f, 35, 96, 'gold', t, 'ASTRA')
    elif cur in ('b4', 'b5'):
        indep = cur == 'b5'
        f.panel(70, 440, 1010, 900)
        f.text("OPENAI'S CHART" if not indep else 'INDEPENDENT INDEX', 540, 480, 34, 'orange')
        rows = [('ASTRA', '7 / 9 WINS'), ('FABLE 5.2', '2 / 9 WINS')] if not indep else [('1  FABLE 5.2', 'TOP'), ('2  ASTRA', '-1 POINT')]
        for k, (a_, b_) in enumerate(rows):
            if lt > 0.6 + 0.8 * k:
                f.text(a_, 130, 600 + k * 110, 34, center=False); f.text(b_, 950 - len(b_) * 34, 600 + k * 110, 34, 'violet', center=False)
        if indep:
            f.text('ARTIFICIAL ANALYSIS', 540, 830, 22, 'dim')
        g = ease(lt / 2.0)
        lead, second = (('gold', 'orange') if not indep else ('orange', 'gold'))
        names = (('ASTRA', 'FABLE 5.2') if not indep else ('FABLE 5.2', 'ASTRA'))
        kart(f, 16, 96 - 10 * g, lead, t, names[0], lab_y=1060)       # leader pulls ahead
        kart(f, 52, 100, second, t + 0.3, names[1], lab_y=1060)
    elif cur == 'b6':
        f.text('PRICE TAG', 540, 470, 56, 'orange', shadow=True)
        f.panel(160, 580, 920, 900)
        f.text('$8 IN', 540, 630, 56); f.text('$40 OUT', 540, 720, 56, 'violet')
        f.text('PER MILLION TOKENS', 540, 820, 24, 'dim')
        if lt > 1.2:
            chip_word(f, 'UNCHANGED', 540, 980, fill='green', color='white', size=36)
        kart(f, 35, 96, 'gold', t, 'ASTRA')
    elif cur == 'b7':
        f.text("WHO'S LEADING?", 540, 470, 52, 'orange', shadow=True)
        f.panel(140, 580, 940, 860)
        f.text('DEPENDS ON', 540, 630, 40); f.text('YOUR TRACK', 540, 700, 48, 'violet')
        f.text('TEST ON YOUR OWN WORK', 540, 790, 24)
        for k, (n, col) in enumerate(KARTS):
            kart(f, 14 + k * 22, 100 + int(math.sin(t * 3 + k) * 2), col, t + k * 0.2, n.split()[0], lab_y=1110)
    else:
        cta(f, lt, 'AI NEWS', "NEXT WEEK'S RACE")
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in T.ids[1:]]
    ev += [(T.start('b1'), 'hit'), (T.start('b2') + 0.8, 'powerup'), (T.start('b2') + 1.4, 'powerup'),
           (T.start('b3') + 0.6, 'select'), (T.start('b6') + 1.2, 'coin'), (T.start('c1'), 'clear')]
    return ev
