"""EP10 · Smarter architecture, not bigger · OPEN-WORLD CITY, top-down (missions genre, original art).
Facts: choosing-a-model ("Tuning effort is often a better lever than switching models"); Claude Code security guidance
(review runs as a separate Claude call with a fresh context, not the same instance grading itself).
The per-file pass pattern is exam strategy from Aragon's CCA-F diagnostic review."""
import math                                                     # routes and headings
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions
import pxworlds as W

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
RX, RY = W.City.ROADS_X, W.City.ROADS_Y
ROUTE = [(RX[1], RY[8]), (RX[1], RY[6]), (RX[2], RY[6]), (RX[2], RY[4]), (RX[3], RY[4]), (RX[3], RY[6]), (RX[4], RY[6]), (RX[4], RY[3])]
HQ = (RX[4], RY[3])                                             # where results are combined
FILES = [(RX[1], RY[7]), (RX[2], RY[6] - 20), (RX[2] + 20, RY[4]), (RX[3], RY[5]), (RX[4] - 20, RY[6])]   # file pickups on the route


def along(path, p):
    """(x, y, heading) at fraction p along a polyline of map points."""
    segs = list(zip(path, path[1:])); lens = [math.dist(a, b) for a, b in segs]; d = clamp(p) * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L or (a, b) == segs[-1]:
            q = d / L if L else 0
            return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, math.atan2(b[0] - a[0], -(b[1] - a[1]))
        d -= L
    return path[-1][0], path[-1][1], 0.0


def scene(f, t, x, y, heading, col='violet', big=False, files_done=0, hq=False, mini=True):
    """Camera on the car; file pickups and the HQ marker; minimap."""
    ox, oy = W.City.view(f, x, y)
    for k, (fx, fy) in enumerate(FILES):
        if k >= files_done:
            W.marker(f, fx - ox, fy - oy, t + k * 0.2)
    if hq:
        W.marker(f, HQ[0] - ox, HQ[1] - oy, t, 'orange')
    W.City.car(f, x - ox, y - oy, heading, col)
    if big:                                                      # the "bigger model" truck: a long trailer behind the car
        f.box(int(x - ox) - 4, int(y - oy) + 6, int(x - ox) + 4, int(y - oy) + 18, 'orange')
    if mini:
        W.City.minimap(f, 900, 600, x, y)
    return ox, oy


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':
        x, y, h = along([(RX[2], RY[9]), (RX[2], RY[6])], t / 6)
        scene(f, t, x, y, h, 'orange', big=True, mini=False)
        f.panel(80, 430, 1000, 860)
        title_card(f, [('BIGGER MODEL?', 52, ('BIGGER',)), ('OFTEN', 64, ()), ('THE TRAP', 80, ('TRAP',))], y=470, step_y=120)
    elif cur == 'b1':
        p = clamp(lt / (L * 0.6))
        x, y, h = along([(RX[2], RY[8]), (RX[2], RY[6] + 14)], p)
        ox, oy = scene(f, t, x, y, h, 'orange', big=True)
        for k in range(5):                                       # road-closed barrier across the road
            f.p.rectangle([RX[2] - ox - 5 + k * 2, RY[6] + 8 - oy, RX[2] - ox - 4 + k * 2, RY[6] + 10 - oy], fill=C['bug' if k % 2 else 'white'])
        chip_word(f, 'MISSION: REVIEW 50 FILES', 400, 480, fill='gold', size=26, pad=16)
        chip_word(f, 'BIGGER MODEL', int((x - ox) * 12), int((y - oy) * 12) + 260, fill='orange', color='white', size=20, pad=10)
        if p >= 1:
            f.shake = (10 * math.sin(t * 50), 0) if lt < L * 0.6 + 0.3 else (0, 0)
            chip_word(f, 'DEAD END', 400, 620, fill='bug', color='white', size=44, pad=20)
    elif cur == 'b2':
        p = clamp((lt - 0.3) / (L * 0.85))
        x, y, h = along(ROUTE, p)
        done = sum(1 for k in range(5) if p > (k + 1) / 6)
        scene(f, t, x, y, h, 'violet', files_done=done, hq=True)
        chip_word(f, f'FILES {min(50, done * 10):02d} / 50', 400, 480, fill='white', size=30, pad=16)
        chip_word(f, 'ONE PASS PER FILE', 400, 580, fill='violet', color='white', size=24, pad=12)
        if p > 0.95:
            chip_word(f, 'COMBINE AT HQ', 540, 760, fill='orange', color='white', size=30, pad=16)
    elif cur == 'b3':
        p = clamp((lt - 0.4) / (L * 0.7))
        x, y, h = along([(RX[5], RY[1]), (RX[5], RY[3]), (RX[4], RY[3])], p)
        scene(f, t, x, y, h, 'green', files_done=5, hq=True)
        f.panel(60, 440, 700, 650)
        f.text('NEW SESSION', 380, 480, 30, 'green'); f.text('FRESH CONTEXT', 380, 550, 30)
        if lt > L * 0.6:
            chip_word(f, 'NOT GRADING ITS OWN WORK', 540, 760, fill='white', color='violet', size=24, pad=12)
    elif cur == 'b4':
        sweep = 0.5 + 0.45 * math.sin(lt * 2)
        x, y, h = along(ROUTE, (lt * (0.02 + 0.06 * sweep)) % 1)
        scene(f, t, x, y, h, 'violet', files_done=5, hq=True)
        f.panel(60, 440, 700, 860)
        f.text('BEFORE A NEW MODEL', 380, 480, 22, 'dim'); f.text('TUNE EFFORT', 380, 530, 40, 'orange')
        def dial(d, sweep=sweep):
            cx, cy, r = 380, 820, 180
            d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=C['violet_l'], outline=C['ink'], width=8)
            a = math.pi * (1 + sweep)
            d.line([(cx, cy), (cx + math.cos(a) * (r - 30), cy + math.sin(a) * (r - 30))], fill=C['orange'], width=14)
        f.calls.append(dial)
    elif cur == 'b5':
        x, y, h = along(ROUTE, (lt * 0.08) % 1)
        scene(f, t, x, y, h, 'violet', files_done=5, hq=True, mini=False)
        f.panel(80, 450, 1000, 820)
        f.text('PLAN THE ROUTE', 540, 520, 48, 'violet', shadow=True)
        if lt > L * 0.45:
            f.text("DON'T JUST BUY", 540, 640, 32); f.text('A BIGGER ENGINE', 540, 700, 32, 'orange')
    else:
        def bg(f, lt):
            x, y, h = along(ROUTE, 1.0); scene(f, lt, x, y, h, 'violet', files_done=5, hq=True, mini=False)
        cta(f, lt, 'SMART ARCHITECTURE', 'SEASON 2', bg=bg)
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b4', 'b5')]
    ev += [(T.start('b1') + T.dur('b1') * 0.6, 'hit'), (T.start('b1') + T.dur('b1') * 0.6 + 0.1, 'wrong')]
    ev += [(T.start('b2') + 0.3 + T.dur('b2') * 0.85 * (k + 1) / 6, 'coin') for k in range(5)]
    ev += [(T.start('b3') + 0.4, 'powerup'), (T.start('c1'), 'clear')]
    return ev
