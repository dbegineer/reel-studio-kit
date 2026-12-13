"""EP1 · L0-1 Which Claude model? · CHARACTER SELECT. Facts: platform.claude.com models overview + choosing-a-model (Dec 2026)."""
from pxlib import Frame, cta, clamp, back, ease, step, sprite_img, bot_art, C   # engine helpers

NAME = 'ep01_which_model'
SPEED = 1.12                                            # a little quicker: keeps the video near 45 s
LINES = [
    ('h0', 'Picking the biggest A.I. model is a rookie mistake.'),
    ('b1', 'Choose your fighter. Four Claude models, four different jobs.'),
    ('b2', 'Haiku five point five: the fastest. Built for high-volume work, like classification and routing.',
     'Haiku 5.5: the fastest. Built for high-volume work, like classification and routing.'),
    ('b3', 'Sonnet five point five: the best mix of speed and smarts.', 'Sonnet 5.5: the best mix of speed and smarts.'),
    ('b4', 'Opus five point five: long-running agentic coding. Not sure? Anthropic says, start here.',
     'Opus 5.5: long-running agentic coding. Not sure? Anthropic says: start here.'),
    ('b5', 'Fable five point two: the most capable, for the hardest reasoning. And the priciest.',
     'Fable 5.2: the most capable, for the hardest reasoning. And the priciest.'),
    ('b6', 'So which one checks a hundred thousand test results every night? Haiku. High volume, simple task.',
     'So which one checks 100,000 test results every night? Haiku. High volume, simple task.'),
    ('b7', 'Pro tip: before switching models, try tuning the effort setting.'),
    ('c1', 'Follow us. Next level: your first A.P.I. call.', 'Follow us. Next level: your first API call.'),
]
GAP = {'*': 0.3, 'h0': 0.4}

# fighters: name, body colour, core colour, speed, smarts, cost (bars out of 5), tagline, price
FIGHTERS = [
    ('HAIKU 5.5', 'cyan', 'gold', 5, 2, 1, ['FASTEST', 'HIGH-VOLUME WORK'], 'FROM $0.10 / M INPUT'),
    ('SONNET 5.5', 'violet', 'orange', 4, 3, 2, ['SPEED + SMARTS', 'BEST MIX'], '$2 / M INPUT'),
    ('OPUS 5.5', 'orange', 'violet', 3, 4, 3, ['AGENTIC CODING', 'NOT SURE? START HERE'], '$4 / M INPUT'),
    ('FABLE 5.2', 'gold', 'violet', 3, 5, 4, ['MOST CAPABLE', 'HARDEST REASONING'], '$8 / M INPUT'),
]
CARDS = [(60, 560, 520, 900), (560, 560, 1020, 900), (60, 930, 520, 1270), (560, 930, 1020, 1270)]  # 2 x 2 grid


def transition(f, t, at):                              # pixel wipe around a scene change
    if at - 0.25 < t < at:
        f.wipe((t - (at - 0.25)) / 0.25)
    elif at <= t < at + 0.3:
        f.wipe(1 - (t - at) / 0.3)


def select_screen(f, t, lt, picked=None, cursor=None):
    f.world(seed=4, hills=False, clouds=False)
    f.text('CHOOSE YOUR FIGHTER', 540, 470, 44, 'violet', shadow=True)
    for k, (x0, y0, x1, y1) in enumerate(CARDS):
        a = back((lt - 0.25 * k) / 0.35)                # staggered pop-in
        if a <= 0.02:
            continue
        name, body, core = FIGHTERS[k][:3]
        gx0, gy0, gx1, gy1 = x0 // 12, y0 // 12, x1 // 12, y1 // 12          # card on the pixel layer
        f.box(gx0 + 1, gy0 + 1, gx1 + 1, gy1 + 1, 'ink')                    # drop shadow
        f.box(gx0, gy0, gx1, gy1, 'violet_l' if k == picked else 'white')
        cx = (x0 + x1) // 2 // 12 - 6; cy = 50 if y0 < 900 else 81
        f.bot(cx, cy - int(6 * (1 - a)), t, 'happy' if k == picked else 'idle', body=body, core=core)
        f.text(name, (x0 + x1) // 2, y1 - 80, 30, 'orange' if k == picked else 'ink')
    if cursor is not None and int(t * 6) % 2 == 0:     # blinking selection frame
        x0, y0, x1, y1 = CARDS[cursor]
        f.rect(x0 - 14, y0 - 14, x1 + 14, y1 + 14, None, 'orange', 10)
        f.text('P1', x0 + 10, y0 - 50, 28, 'orange', center=False)


def profile(f, t, lt, k):
    name, body, core, sp, sm, co, tag, price = FIGHTERS[k]
    f.world(seed=6, hills=False, clouds=False)
    a = back(lt / 0.4)
    f.text(name, 540, 480 - int(40 * (1 - a)), 64, 'orange', shadow=True)
    big = sprite_img(tuple(bot_art('stand', happy=lt > 0.6, arms_up=int(step(t) * 3) % 2 == 0 and lt > 0.6)), body=body, core=core, k=2)
    f.g.alpha_composite(big, (8, 52 + (1 if int(step(t) * 2) % 2 else 0)))
    for i, (lab, v, col) in enumerate((('SPEED', sp, 'cyan'), ('SMARTS', sm, 'violet'), ('COST', co, 'orange'))):
        f.text(lab, 560, 640 + i * 130, 28, center=False)
        f.bar(560, 680 + i * 130, 1020, 730 + i * 130, ease((lt - 0.3 - 0.15 * i) / 0.6) * v / 5, col)
    f.panel(80, 1060, 1000, 1290)
    f.text(tag[0], 540, 1100, 36, 'violet'); f.text(tag[1], 540, 1160, 28)
    f.text(price, 540, 1220, 24, 'orange')


def mission(f, t, lt, L):
    f.world(seed=7, hills=False, clouds=False)
    f.text('MISSION', 540, 470, 48, 'orange', shadow=True)
    f.panel(80, 560, 1000, 800)
    f.text('100,000 TEST', 540, 610, 44); f.text('RESULTS', 540, 670, 44); f.text('EVERY NIGHT', 540, 730, 36, 'violet')
    pick = L * 0.62                                     # "Haiku" is said at about 62% of this line
    for k in range(4):                                  # four mini fighters in a row
        name, body, core = FIGHTERS[k][:3]
        win = lt > pick and k == 0
        f.bot(6 + k * 21, 78, t, 'happy' if win else 'idle', body=body, core=core)
        f.text(name.split()[0], (12.5 + k * 21) * 12, 1180, 20, 'orange' if win else 'ink')
    cur = 0 if lt > pick else int(lt * 3) % 4         # cursor scans, then locks on Haiku
    if int(t * 6) % 2 == 0 or lt > pick:
        x = (6 + cur * 21) * 12
        f.rect(x - 30, 900, x + 186, 1220, None, 'orange', 10)
    if lt > pick:
        s = back((lt - pick) / 0.3)
        f.text('SELECTED!', 540, 1290 - int(30 * (1 - s)), 56, 'orange', shadow=True)
        for i in range(6):                              # coin burst around the winner
            ang = i / 6 * 6.28; r = 6 + 18 * clamp((lt - pick) / 0.5)
            import math
            f.coin(9 + math.cos(ang) * r, 70 + math.sin(ang) * r * 0.5, t)


def effort(f, t, lt):
    import math
    f.world(seed=8)
    f.text('PRO TIP', 540, 470, 56, 'orange', shadow=True)
    f.panel(140, 560, 940, 1000)
    sweep = 0.5 + 0.45 * math.sin(lt * 2.2)            # needle sweeps low <-> high
    def dial(d):                                        # gauge drawn at full size
        cx, cy, r = 540, 920, 280
        d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=C['violet_l'], outline=C['ink'], width=8)
        ang = math.pi * (1 + sweep)
        d.line([(cx, cy), (cx + math.cos(ang) * (r - 40), cy + math.sin(ang) * (r - 40))], fill=C['orange'], width=16)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=C['ink'])
    f.calls.append(dial)
    f.text('LOW', 290, 940, 24); f.text('HIGH', 790, 940, 24)
    f.text('EFFORT', 540, 600, 40, 'violet')
    f.text('TUNE EFFORT', 540, 1060, 40, accent=('EFFORT',)); f.text('BEFORE SWITCHING MODEL', 540, 1120, 26)
    f.bot(38, 112, t, 'happy')


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':                                     # hook: big title on frame 1
        f.world(scroll=t * 14, seed=2)
        f.bot(-14 + min(t, 1.4) * 30, 112, t, 'walk' if t < 1.4 else 'idle')
        for i, (row, acc) in enumerate((('PICKING THE', ()), ('BIGGEST', ('BIGGEST',)), ('MODEL IS A', ()), ('ROOKIE', ()), ('MISTAKE', ('MISTAKE',)))):
            f.text(row, 540, 330 + i * 112, 72 if acc else 60, shadow=True, accent=acc)
        if t > 1.6:
            f.text('?', 600, 1230, 64, 'orange')
    elif cur == 'b1':
        select_screen(f, t, lt)
    elif cur in ('b2', 'b3', 'b4', 'b5'):
        k = 'b2 b3 b4 b5'.split().index(cur)
        if lt < 0.6:
            select_screen(f, t, 9, picked=None, cursor=k)  # cursor moves to the card first
        else:
            profile(f, t, lt - 0.6, k)
    elif cur == 'b6':
        mission(f, t, lt, L)
    elif cur == 'b7':
        effort(f, t, lt)
    else:
        cta(f, lt, 'MODEL CHOICE', 'FIRST API CALL')
    if cur not in ('h0', 'c1'):                         # voiceover subtitles in a game text box (top, IG-safe)
        f.say(T.text[cur], lt, L, y=200, size=28, max_chars=32)
    for i in T.ids[1:]:                                 # pixel wipe at each scene change
        transition(f, t, T.start(i))


def SFX(T):
    ev = [(T.start('b1') - 0.25, 'whoosh')] + [(T.start('b1') + 0.25 * k, 'select') for k in range(4)]
    for i in ('b2', 'b3', 'b4', 'b5'):
        ev += [(T.start(i) - 0.25, 'whoosh'), (T.start(i) + 0.1, 'select'), (T.start(i) + 0.7, 'powerup')]
    pick = T.start('b6') + T.dur('b6') * 0.62
    ev += [(T.start('b6') + k / 3, 'select') for k in range(int(T.dur('b6') * 0.62 * 3))]
    ev += [(pick, 'coin'), (pick + 0.15, 'coin'), (T.start('b7') - 0.25, 'whoosh'), (T.start('c1'), 'clear')]
    return ev
