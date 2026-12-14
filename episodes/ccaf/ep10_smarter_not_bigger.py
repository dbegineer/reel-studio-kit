"""EP10 · Smarter architecture, not bigger · OPEN-WORLD CITY (missions genre).
Facts: choosing-a-model ("Tuning effort is often a better lever than switching models"); Claude Code security guidance
(review runs as a separate Claude call with a fresh context, not the same instance grading itself).
The per-file pass pattern is exam strategy from Aragon's CCA-F diagnostic review."""
import math, random                                             # routes, building colours
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'ep10_smarter_not_bigger'
SPEED = 1.12
LINES = [
    ('h0', "On the C.C.A. F exam, the bigger model answer is often the trap.", "On the CCA-F, the 'bigger model' answer is often the trap."),
    ('b1', 'Mission: review fifty files. First instinct: a bigger model and a bigger context. Dead end.',
     'Mission: review 50 files. First instinct: a bigger model and a bigger context. Dead end.'),
    ('b2', 'Smarter route: one focused pass per file, then one pass to combine the results.'),
    ('b3', "Need an honest review? Use a separate session with a fresh context, so the reviewer isn't grading its own work."),
    ('b4', 'And before switching models, try tuning the effort setting.'),
    ('b5', "Plan the route. Don't just buy a bigger engine."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
VX = [25, 55, 85]; HY = [29, 63, 97, 131]                       # road centre lines on the grid
BLD = [(x, y) for x in (3, 33, 63) for y in (5, 39, 73, 107)]    # building blocks (top-left)
HQ = (33, 107)                                                   # the "combine" HQ block


def city(f, t, done=0, hq=False):
    """Top-down city: roads, buildings with windows; `done` buildings get a green tick."""
    f.paper()
    for x in VX:
        f.p.rectangle([x - 3, 0, x + 3, 160], fill=C['grey'])
    for y in HY:
        f.p.rectangle([0, y - 3, 90, y + 3], fill=C['grey'])
    rnd = random.Random(5)
    for i, (bx, by) in enumerate(BLD):
        col = 'orange' if (bx, by) == HQ and hq else rnd.choice(['violet', 'violet_l', 'white', 'orange_l'])
        f.box(bx, by, bx + 18, by + 19, col)
        for wx in range(bx + 3, bx + 17, 4):
            for wy in range(by + 3, by + 17, 5):
                f.p.point((wx, wy), fill=C['screen'])
        if i < done and (bx, by) != HQ:
            f.p.line([(bx + 5, by + 10), (bx + 8, by + 13), (bx + 14, by + 6)], fill=C['green'], width=2)


def car(f, x, y, col, big=False):
    """Mini top-down car (big = the 'bigger model' truck)."""
    w, h = (10, 14) if big else (6, 9)                          # big enough to follow on a phone
    f.box(int(x) - w // 2, int(y) - h // 2, int(x) + w // 2, int(y) + h // 2, col)
    f.p.rectangle([int(x) - 1, int(y) - h // 2 + 1, int(x) + 1, int(y) - h // 2 + 2], fill=C['screen'])


def along(path, p):
    """Point at fraction p along a polyline of grid points."""
    segs = list(zip(path, path[1:])); lens = [math.dist(a, b) for a, b in segs]; d = p * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L:
            return a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L
        d -= L
    return path[-1]


ROUTE = [(25, 131), (25, 97), (25, 63), (25, 29), (55, 29), (55, 63), (55, 97), (85, 97), (85, 63), (85, 29), (85, 131), (55, 131)]


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':
        city(f, t)
        car(f, 55, 140 - min(t, 2) * 20, 'orange', big=True)
        f.panel(80, 430, 1000, 860)
        title_card(f, [('BIGGER MODEL?', 52, ('BIGGER',)), ('OFTEN', 64, ()), ('THE TRAP', 80, ('TRAP',))], y=470, step_y=120)
    elif cur == 'b1':
        city(f, t)
        chip_word(f, 'MISSION: REVIEW 50 FILES', 540, 470, fill='gold', size=30, pad=18)
        p = clamp(lt / (L * 0.6))
        x, y = along([(55, 150), (55, 97), (55, 75)], p)
        car(f, x, y, 'orange', big=True)
        chip_word(f, 'BIGGER MODEL', int(x * 12), int(y * 12) - 120, fill='orange', color='white', size=20, pad=10)
        for k in range(4):                                       # road-closed barrier
            f.p.rectangle([48 + k * 4, 68, 50 + k * 4, 70], fill=C['bug' if k % 2 else 'white'])
        if p >= 1:
            f.shake = (10 * math.sin(t * 50), 0) if lt < L * 0.6 + 0.3 else (0, 0)
            chip_word(f, 'DEAD END', 540, 600, fill='bug', color='white', size=44, pad=20)
    elif cur == 'b2':
        p = clamp((lt - 0.3) / (L * 0.8))
        done = int(p * 11)
        city(f, t, done=done, hq=p > 0.9)
        x, y = along(ROUTE, p)
        car(f, x, y, 'violet')
        chip_word(f, f'FILES {min(50, int(p * 50)):02d} / 50', 540, 470, fill='white', size=32, pad=16)
        chip_word(f, 'ONE PASS PER FILE', 540, 570, fill='violet', color='white', size=24, pad=12)
        if p > 0.9:
            chip_word(f, 'COMBINE', int((HQ[0] + 9) * 12), int((HQ[1] - 2) * 12), fill='orange', color='white', size=26, pad=12)
    elif cur == 'b3':
        city(f, t, done=11, hq=True)
        f.box(3, 5, 21, 24, 'green')                             # new-session garage
        chip_word(f, 'NEW SESSION', 150, 330 + 300, fill='green', color='white', size=20, pad=10)
        p = clamp((lt - 0.5) / (L * 0.7))
        x, y = along([(12, 29), (25, 29), (25, 63), (25, 97), (25, 131), (42, 131)], p)
        car(f, x, y, 'green')
        f.panel(380, 440, 1040, 640)
        f.text('REVIEWER:', 710, 480, 26, 'green'); f.text('FRESH CONTEXT', 710, 540, 30)
        if lt > L * 0.6:
            f.text("NOT GRADING ITS OWN WORK", 540, 720, 24, 'violet')
    elif cur == 'b4':
        city(f, t, done=11, hq=True)
        f.panel(160, 440, 920, 860)
        f.text('BEFORE A NEW MODEL', 540, 480, 26, 'dim')
        f.text('TUNE EFFORT', 540, 540, 44, 'orange')
        sweep = 0.5 + 0.45 * math.sin(lt * 2)
        def dial(d, sweep=sweep):
            cx, cy, r = 540, 820, 200
            d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=C['violet_l'], outline=C['ink'], width=8)
            a = math.pi * (1 + sweep)
            d.line([(cx, cy), (cx + math.cos(a) * (r - 30), cy + math.sin(a) * (r - 30))], fill=C['orange'], width=14)
        f.calls.append(dial)
        x, y = along(ROUTE, (t * (0.05 + 0.12 * sweep)) % 1)
        car(f, x, y, 'violet')
    elif cur == 'b5':
        city(f, t, done=11, hq=True)
        x, y = along(ROUTE, (t * 0.12) % 1); car(f, x, y, 'violet')
        x2, y2 = along(ROUTE[::-1], (t * 0.1) % 1); car(f, x2, y2, 'green')
        f.panel(80, 450, 1000, 820)
        f.text('PLAN THE ROUTE', 540, 520, 48, 'violet', shadow=True)
        if lt > L * 0.45:
            f.text("DON'T JUST BUY", 540, 640, 32); f.text('A BIGGER ENGINE', 540, 700, 32, 'orange')
    else:
        cta(f, lt, 'SMART ARCHITECTURE', 'SEASON 2')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b4', 'b5')]
    ev += [(T.start('b1') + T.dur('b1') * 0.6, 'hit'), (T.start('b1') + T.dur('b1') * 0.6 + 0.1, 'wrong')]
    ev += [(T.start('b2') + 0.3 + T.dur('b2') * 0.8 * k / 11, 'coin') for k in range(1, 12)]
    ev += [(T.start('b3') + 0.5, 'powerup'), (T.start('c1'), 'clear')]
    return ev
