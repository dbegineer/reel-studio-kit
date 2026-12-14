"""EP3 · L1-1 Messages and roles · OBSTACLE COURSE (blocky-world genre).
Facts: "Using the Messages API" (stateless, send the full history each request); Message Batches reference (consecutive same-role turns are combined)."""
import math                                                       # hop arcs
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'ep03_messages_and_roles'
SPEED = 1.12
LINES = [
    ('h0', 'Claude forgets you after every single message.'),
    ('b1', "So how does it remember your chat? It doesn't. Your app does."),
    ('b2', 'The Messages A.P.I. is stateless. Every request sends the full conversation again.', 'The Messages API is stateless. Every request sends the full conversation again.'),
    ('b3', 'At each checkpoint, the bot carries a bigger backpack: user, assistant, user, assistant.'),
    ('b4', "Turns alternate. Send two user messages in a row, and they're combined into one turn."),
    ('b5', 'And the system prompt? It sits on top, outside the messages list.'),
    ('b6', 'Drop the backpack, and Claude starts from zero.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
PLATS = [(2, 130), (24, 122), (46, 114), (68, 106)]                 # checkpoint platforms (grid x, top y): low and wide, under the panels
TURNS = [('user', 'violet'), ('assistant', 'orange'), ('user', 'violet'), ('assistant', 'orange')]


def course(f, t):
    """Paper sky, floating block platforms with numbered flags, a bug pit at the bottom."""
    f.paper()
    for x in range(0, 90, 6):
        f.p.polygon([(x, 152), (x + 3, 146), (x + 6, 152)], fill=C['bug'])
    f.p.rectangle([0, 152, 90, 160], fill=C['bug']); f.p.line([(0, 152), (90, 152)], fill=C['ink'])
    for k, (x, y) in enumerate(PLATS):
        for b in range(3):
            f.box(x + b * 6, y, x + b * 6 + 5, y + 5, 'orange' if b % 2 else 'violet')
        f.p.line([(x + 15, y - 10), (x + 15, y)], fill=C['ink'])          # flag pole + flag
        f.box(x + 16, y - 10, x + 20, y - 7, 'gold')
        f.text(str(k + 1), (x + 18) * 12, (y - 9) * 12 - 34, 20)


def backpack(f, n, x0=600, y0=460, merged=False):
    """Panel listing the messages the bot carries (grows with n)."""
    f.panel(x0, y0, 1030, y0 + 120 + max(1, n) * 86)
    f.text('BACKPACK', (x0 + 1030) // 2, y0 + 30, 26, 'orange')
    for k in range(n):
        role, col = TURNS[k % 4]
        chip_word(f, role, (x0 + 1030) // 2, y0 + 110 + k * 86, fill=col, color='white', size=24)


def hop_pos(lt, L):
    """Bot position hopping from checkpoint to checkpoint across the line."""
    seg = L / 4; i = min(3, int(lt / seg)); p = clamp((lt - i * seg) / 0.45)
    a = PLATS[max(0, i - 1)] if i > 0 else (PLATS[0][0] - 4, PLATS[0][1])
    b = PLATS[i]
    x = a[0] + 2 + (b[0] - a[0]) * p; y = a[1] - 16 + (b[1] - a[1]) * p - 10 * math.sin(math.pi * p)
    return x, y, i + 1, 0 < p < 1


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':
        f.world(scroll=t * 6, seed=30)
        f.bot(38, 112, t, 'idle')
        title_card(f, [('CLAUDE', 72, ()), ('FORGETS YOU', 64, ('FORGETS',)), ('AFTER EVERY', 52, ()), ('MESSAGE', 52, ())], y=330)
        chip_word(f, 'MEMORY: 0', 540, 900, fill='white', color='bug', size=32)
        if int(t * 2) % 2 == 0:
            f.text('?', 600, 1230, 56, 'orange')
    elif cur == 'b1':
        f.world(seed=31)
        f.bot(10, 112, t, 'idle'); f.terminal(64, 112)
        f.text("CLAUDE: NO MEMORY", 540, 470, 34, 'bug')
        f.text('YOUR APP: REMEMBERS', 540, 540, 34, 'green')
        f.panel(160, 640, 920, 1120)
        f.text('YOUR APP', 540, 680, 28, 'orange')
        for k in range(min(4, int(lt * 2) + 1)):
            chip_word(f, TURNS[k][0], 540, 780 + k * 86, fill=TURNS[k][1], color='white', size=24)
    elif cur == 'b2':
        f.world(seed=32)
        f.terminal(8, 112); f.bot(64, 112, t, 'idle')
        if lt > 0.3:
            chip_word(f, 'STATELESS', 540, 480, fill='bug', color='white', size=44, pad=22)
        for k in range(3):                                         # each request carries the whole history again
            if lt > 1.0 + 0.9 * k:
                y = 640 + k * 190
                f.text(f'REQUEST {k + 1}', 120, y, 26, center=False)
                for j in range(2 * k + 1):
                    chip_word(f, ('U', 'A')[j % 2], 470 + j * 90, y + 70, fill=TURNS[j % 2][1], color='white', size=24, pad=14)
    elif cur == 'b3':
        course(f, t)
        x, y, n, air = hop_pos(lt, L)
        f.bot(x, y, t, 'jump' if air else 'idle')
        backpack(f, n)
    elif cur == 'b4':
        course(f, t)
        f.bot(PLATS[3][0] + 2, PLATS[3][1] - 16, t, 'idle')
        f.panel(60, 450, 1020, 900)
        f.text('TURNS ALTERNATE', 540, 490, 34, 'orange')
        for j in range(4):
            chip_word(f, TURNS[j][0], 175 + j * 245, 600, fill=TURNS[j][1], color='white', size=22, pad=12)
        g = ease((lt - L * 0.45) / 1.0)                            # two user turns slide together
        if lt > L * 0.35:
            chip_word(f, 'user', 330 + 120 * g, 760, fill='violet', color='white', size=22)
            chip_word(f, 'user', 750 - 120 * g, 760, fill='violet', color='white', size=22)
            if g >= 1:
                chip_word(f, '= ONE TURN', 540, 840, fill='gold', size=24)
    elif cur == 'b5':
        f.world(seed=35)
        f.bot(38, 112, t, 'happy')
        f.rect(60, 450, 1020, 1060, 'screen', 'ink', 8)
        f.text('system="You are a', 90, 490, 26, 'gold', center=False); f.text('  helpful QA expert."', 90, 540, 26, 'gold', center=False)
        f.text('messages=[', 90, 620, 26, 'white', center=False)
        for k in range(4):
            f.text(f'  {{"role": "{TURNS[k][0]}", ...}},', 90, 680 + k * 56, 24, 'white', center=False)
        f.text(']', 90, 910, 26, 'white', center=False)
        if lt > 1.2:
            f.text('< ON TOP, OUTSIDE', 560, 1000, 24, 'orange', center=False)
    elif cur == 'b6':
        course(f, t)
        f.bot(PLATS[3][0] + 2, PLATS[3][1] - 16, t, 'idle')
        g = clamp(lt / 1.6)
        for k in range(4):                                         # messages fall into the pit
            role, col = TURNS[k]
            chip_word(f, role, 820, int(560 + k * 86 + 900 * g * g * (1 + 0.2 * k)), fill=col, color='white', size=24)
        if lt > 1.4:
            chip_word(f, 'MEMORY: 0', 540, 520, fill='white', color='bug', size=40)
    else:
        cta(f, lt, 'MESSAGES', 'TOKEN COSTS')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('b4', 'b6'))


def SFX(T):
    seg = T.dur('b3') / 4
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b5', 'c1')]
    ev += [(T.start('b3') + k * seg, 'jump') for k in range(4)] + [(T.start('b3') + k * seg + 0.45, 'coin') for k in range(4)]
    ev += [(T.start('b2') + 0.3, 'hit'), (T.start('b4') + T.dur('b4') * 0.45 + 1.0, 'select'), (T.start('b6') + 0.2, 'wrong'), (T.start('c1'), 'clear')]
    return ev
