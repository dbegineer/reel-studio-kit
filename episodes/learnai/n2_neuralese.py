"""N2 · AI news: Neuralese · SPACE SHOOTER setting (two agent ships beam transmissions; a human inspector tries to read them).
Sources: Microsoft's Brad Smith, "AI safety can't wait" (Dec 8, 2026) via CNBC / Wide Edition / Axios (no system or study named);
Axios (Nadella called for a ban, November DealBook); Alignment Forum (vectors hold far more information than text);
MindStudio (no major AI system confirmed to run on neuralese); Wide Edition (Meta's Coconut, 2024)."""
import math                                                    # glitch timing
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions, font

NAME = 'n2_neuralese'
SPEED = 1.1
MOOD = 'tense'
LINES = [
    ('h0', "Microsoft says A.I. agents are starting to talk in a language humans can't read.",
     "Microsoft says AI agents are starting to talk in a language humans can't read."),
    ('b1', "It's called neuralese, and it's this week's biggest A.I. debate.", "It's called neuralese, and it's this week's biggest AI debate."),
    ('b2', 'Today, many models think out loud. Chain of thought: steps written in words we can read and check.'),
    ('b3', 'Neuralese skips the words. The steps stay inside as vectors: long lists of numbers.'),
    ('b4', 'Remember vectors from our transformer video? Same idea: numbers that hold meaning.'),
    ('b5', 'Why would A.I. want that? Vectors can carry far more information than text. Richer, faster thinking.',
     'Why would AI want that? Vectors can carry far more information than text. Richer, faster thinking.'),
    ('b6', "The catch: we can't read it. So it's much harder to check what an agent is planning."),
    ('b7', "On December eighth, Microsoft's Brad Smith warned that agents are beginning to talk this way, though he didn't name a system or a study. In November, Satya Nadella called for a ban.",
     "On December 8, Microsoft's Brad Smith warned that agents are beginning to talk this way, though he didn't name a system or a study. In November, Satya Nadella called for a ban."),
    ('b8', "No major A.I. system is confirmed to run on neuralese yet. But researchers are testing the idea, like Meta's Coconut.",
     "No major AI system is confirmed to run on neuralese yet. But researchers are testing the idea, like Meta's Coconut."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
NUMS = ['0.12', '-0.80', '1.43', '-0.27', '0.95', '2.10', '-1.6', '0.33']
WORDS = ['read', 'the', 'task', 'check', 'data', 'then', 'answer']
AX, BX, BY = 220, 860, 1110                                     # transmitters on the two ships (full res)                                     # sender / receiver hand positions (full res)


def bubble(f, x0, y0, x1, y1, tail_x, fill='white'):
    """Speech bubble with a tail pointing down at tail_x (full res)."""
    def fn(d):
        d.polygon([(tail_x - 22, y1 - 4), (tail_x + 22, y1 - 4), (tail_x, y1 + 40)], fill=C['ink'])
        d.polygon([(tail_x - 12, y1 - 8), (tail_x + 12, y1 - 8), (tail_x, y1 + 26)], fill=C[fill])
        d.rectangle([x0 + 8, y0 + 8, x1 + 8, y1 + 8], fill=C['ink'])
        d.rectangle([x0, y0, x1, y1], fill=C[fill], outline=C['ink'], width=7)
    f.calls.append(fn)


def space(f, t):
    """Space on paper: twinkling violet/cyan stars drifting down slowly."""
    f.paper()
    for k in range(40):
        x = (k * 37) % 90; y = (k * 53 + t * 6 * (1 + k % 3)) % 160
        if (k + int(t * 3)) % 5:
            f.p.point((x, int(y)), fill=C['violet' if k % 2 else 'cyan'])


def agents(f, t, gap=0.0, mood='idle', scroll=0):
    """Two agent bots on hover pads, floating in space; gap pulls them closer (0..1)."""
    space(f, t)
    for k, (bx, body, core, flip) in enumerate(((12 + 14 * gap, 'violet', 'orange', False), (64 - 14 * gap, 'orange', 'violet', True))):
        fy = 100 + int(2 * math.sin(t * 2.4 + k * 2))         # gentle float
        f.bot(bx, fy, t + k * 0.4, 'jump' if mood == 'throw' and int(t * 2.5 + k) % 2 == 0 else ('happy' if mood == 'happy' else 'idle'),
              body=body, core=core, flip=flip)
        f.box(int(bx) - 3, fy + 17, int(bx) + 15, fy + 20, 'violet_d' if k == 0 else 'orange')   # hover pad
        if int(t * 10 + k) % 2 == 0:
            for fx in (2, 6, 10):
                f.p.line([(int(bx) + fx, fy + 21), (int(bx) + fx, fy + 24)], fill=C['orange'])   # thruster flames


def packets(f, t, kind='num', rate=2.2, n=4, peak=880, morph=False, x0=AX, x1=BX):
    """Message packets flying in arcs between the agents. kind: 'num' | 'word'. morph: words turn into numbers mid-flight."""
    out = []
    for k in range(n):
        p = (t * rate / n + k / n) % 1.0                         # 0 = leaves A, 1 = reaches B
        x = x0 + (x1 - x0) * p
        y = BY - (BY - peak) * 4 * p * (1 - p)
        if kind == 'word' and not (morph and p > 0.5):
            s, fill, col = WORDS[(k + int(t * rate / n)) % len(WORDS)], 'white', 'ink'
        else:
            s, fill, col = NUMS[(k * 3 + int(t * 4)) % len(NUMS)], 'screen', 'eye'
        chip_word(f, s, int(x), int(y), fill=fill, color=col, size=26, pad=12)
        out.append((x, y, s))
    return out


def inspector(f, t, readable, follow=None, y=640, shake=False):
    """The human inspector: a magnifier that tracks a packet. Tick if it can read it, ??? if not."""
    x = 540 if follow is None else follow
    if shake:
        x += 10 * math.sin(t * 40)
    def fn(d, x=x):
        d.ellipse([x - 70, y - 70, x + 70, y + 70], fill=C['white'], outline=C['ink'], width=10)
        d.line([(x + 50, y + 50), (x + 110, y + 110)], fill=C['ink'], width=22)
    f.calls.append(fn)
    f.text('OK' if readable else '???', int(x), y - 20, 40 if readable else 34, 'green' if readable else ('bug' if int(t * 4) % 2 else 'ink'))
    f.text('HUMAN CHECK', int(x), y - 120, 20, 'dim')


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':                                            # hook: agents fire number packets back and forth
        agents(f, t, mood='throw')
        title_card(f, [('A LANGUAGE', 60, ()), ('HUMANS', 80, ('HUMANS',)), ("CAN'T READ", 60, ())], y=330)
        packets(f, t, 'num', rate=3.0, n=5)
    elif cur == 'b1':
        agents(f, t, mood='throw')
        gl = int(t * 12) % 7 == 0                              # glitch jitter on the title
        f.text('NEURALESE', 540 + (10 if gl else 0), 470, 92, 'violet', shadow=True)
        if gl:
            f.text('NEURALESE', 548, 478, 92, 'orange')
        f.text("THIS WEEK'S BIGGEST AI DEBATE", 540, 600, 26, 'orange')
        packets(f, t, 'num', rate=3.0, n=5)
    elif cur == 'b2':                                          # chain of thought: readable word packets, inspector reads them
        agents(f, t, mood='throw')
        f.text('CHAIN OF THOUGHT', 540, 450, 52, 'orange', shadow=True)
        ps = packets(f, t, 'word', rate=1.4, n=3)
        lead = max(ps, key=lambda q: -abs(q[0] - 540))
        inspector(f, t, True, follow=lead[0])
        f.text('WORDS = WE CAN READ IT', 540, 800, 26, 'green')
    elif cur == 'b3':                                          # neuralese: words turn into numbers mid-flight
        agents(f, t, mood='throw')
        f.text('NEURALESE', 540, 450, 52, 'violet', shadow=True)
        packets(f, t, 'word', rate=1.8, n=4, morph=True)
        f.text('WORDS', 260, 760, 24, 'ink'); f.text('> NUMBERS', 800, 760, 24, 'violet')
        line(f, 400, 775, 640, 775, 'orange', 6, dash=18)
        inspector(f, t, False, shake=True)
    elif cur == 'b4':                                          # callback: a word becomes a vector, piece by piece
        agents(f, t, mood='happy')
        f.text('REMEMBER?', 540, 450, 52, 'orange', shadow=True)
        g = clamp((lt - 0.6) / 1.6)
        chip_word(f, 'bank', int(240 + 60 * g), 640, fill='violet_l', color='orange', size=40, glow=g < 1)
        for k, v in enumerate(NUMS[:5]):
            if g * 5 > k:
                chip_word(f, v, 380 + k * 135, 800 - int(20 * (1 - clamp(g * 5 - k))), fill='screen', color='eye', size=24, pad=12)
        f.text('NUMBERS THAT HOLD MEANING', 540, 920, 28, accent=('MEANING',))
    elif cur == 'b5':                                          # bandwidth race: thin word pipe vs thick vector pipe
        agents(f, t)
        f.text('WHY?', 540, 450, 60, 'orange', shadow=True)
        for k, (lab, h, col, spd) in enumerate((('TEXT', 30, 'grey', 140), ('VECTORS', 120, 'violet', 420))):
            y = 620 + k * 230
            f.text(lab, 80, y - 50, 28, center=False)
            f.rect(80, y, 1000, y + h, col, 'ink', 6)
            for j in range(3 if not k else 7):                 # packets streaming through each pipe
                x = 100 + ((t * spd + j * 130) % 840)
                if k:
                    chip_word(f, NUMS[(j + int(t * 3)) % 8], int(x) + 40, y + h // 2, fill='gold', size=22, pad=8)
                else:
                    f.rect(int(x), y + 6, int(x) + 40, y + h - 6, 'white', 'ink', 3)
        f.text('MORE INFO PER STEP', 540, 1080, 30, 'violet')
    elif cur == 'b6':                                          # the catch: agents huddle, the inspector can't read the plan
        g = ease(lt / 1.5)
        agents(f, t, gap=g, mood='throw')
        f.text('THE CATCH', 540, 450, 56, 'bug', shadow=True)
        packets(f, t, 'num', rate=4.0, n=6, peak=1000, x0=AX + int(170 * g), x1=BX - int(170 * g))
        inspector(f, t, False, shake=True, y=700)
        f.text("WHAT ARE THEY PLANNING?", 540, 830, 30, 'bug')
    elif cur == 'b7':                                          # the news slides in like a TV screen
        agents(f, t, mood='throw')
        packets(f, t, 'num', rate=2.5, n=4, peak=1050)
        drop = back(lt / 0.5)
        y0 = 440 - int(300 * (1 - drop))
        f.rect(60, y0, 1020, y0 + 400, 'screen', 'ink', 10)
        f.text('BREAKING', 540, y0 + 30, 30, 'bug' if int(t * 3) % 2 else 'white')
        f.text('DEC 8 · MICROSOFT', 540, y0 + 90, 28, 'gold')
        f.text('BRAD SMITH: AGENTS ARE', 540, y0 + 160, 26, 'white'); f.text('STARTING TO TALK THIS WAY', 540, y0 + 210, 26, 'white')
        f.text('(NO SYSTEM OR STUDY NAMED)', 540, y0 + 290, 20, 'dim')
        if lt > T.dur('b7') * 0.72:
            s = back((lt - T.dur('b7') * 0.72) / 0.3)
            chip_word(f, 'NOV · NADELLA: BAN IT', 540, 960 - int(30 * (1 - s)), fill='bug', color='white', size=30, pad=18)
    elif cur == 'b8':                                          # status: labs test it, big systems don't confirm it
        agents(f, t)
        f.panel(60, 440, 1020, 880)
        f.text('STATUS CHECK', 540, 480, 40, 'orange')
        f.text('MAJOR AI SYSTEMS:', 540, 570, 26); chip_word(f, 'NOT CONFIRMED', 540, 650, fill='white', color='green', size=32)
        if lt > 2.6:
            f.text('RESEARCH LABS:', 540, 740, 26); chip_word(f, "TESTING: META'S COCONUT", 540, 810, fill='violet_l', color='violet', size=26)
            packets(f, t, 'num', rate=1.6, n=2, peak=1000)
    else:
        cta(f, lt, 'NEURALESE', 'MORE AI DECODED')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in T.ids[1:]]
    ev += [(T.start('b2') + 0.8 + 0.7 * k, 'select') for k in range(3)]
    ev += [(T.start('b3') + 0.2, 'wrong'), (T.start('b6') + 0.2, 'wrong'), (T.start('b8') + 0.4, 'select'), (T.start('c1'), 'clear')]
    return ev
