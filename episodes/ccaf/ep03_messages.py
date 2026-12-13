"""EP3 · L1-1 Messages and roles · OBSTACLE COURSE in a blocky isometric world (blocky building-game genre, original art).
Facts: "Using the Messages API" (stateless, send the full history each request); Message Batches reference (consecutive same-role turns are combined)."""
import math                                                       # hop arcs
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions
import pxworlds as W                                              # blocky iso world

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
OX, OY = 40, 96                                                     # iso origin of the baseplate (grid)
TOWERS = [(1, 6, 1, 'orange'), (2, 4, 2, 'violet'), (4, 3, 4, 'cyan'), (6, 1, 6, 'gold')]   # (i, j, height, colour) checkpoints
KILL = [(5, 6), (6, 6), (7, 5)]                                     # red kill bricks
TURNS = [('user', 'violet'), ('assistant', 'orange'), ('user', 'violet'), ('assistant', 'orange')]


def course(f, t, towers=True):
    """Studded baseplate, kill bricks and the four checkpoint towers (numbered)."""
    W.baseplate(f, OX, OY, n=8, t=t)
    for (i, j) in KILL:
        W.cube(f, OX, OY, i, j, 1, 'neon_red')
    if towers:
        for n, (i, j, h, col) in enumerate(TOWERS):
            for k in range(1, h + 1):
                W.cube(f, OX, OY, i, j, k, col)
            x, y = W.iso(OX, OY, i, j, h + 1)
            f.text(str(n + 1), int(x * 12), int((y + 6) * 12) - 10, 20, 'white')


def backpack(f, n, x0=40, y0=460):
    """Panel listing the messages the bot carries (grows with n), top-left so towers stay visible."""
    f.panel(x0, y0, x0 + 430, y0 + 120 + max(1, n) * 86)
    f.text('BACKPACK', x0 + 215, y0 + 30, 26, 'orange')
    for k in range(n):
        role, col = TURNS[k % 4]
        chip_word(f, role, x0 + 215, y0 + 110 + k * 86, fill=col, color='white', size=24)


def bot_on(f, t, a, b, p):
    """Blocky bot hopping from tower a to tower b (p 0..1)."""
    i = a[0] + (b[0] - a[0]) * p; j = a[1] + (b[1] - a[1]) * p; k = a[2] + 1 + (b[2] - a[2]) * p
    W.blocky_bot(f, OX, OY, i, j, k, t, jump=10 * math.sin(math.pi * p))


def hop(f, t, lt, L):
    seg = L / 4; n = min(3, int(lt / seg)); p = clamp((lt - n * seg) / 0.45)
    a = TOWERS[max(0, n - 1)] if n else (0, 7, 0, None)
    bot_on(f, t, a, TOWERS[n], p)
    return n + 1


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':
        course(f, t)
        bot_on(f, t, (0, 7, 0), (0, 7, 0), 0)
        title_card(f, [('CLAUDE', 72, ()), ('FORGETS YOU', 64, ('FORGETS',)), ('AFTER EVERY', 52, ()), ('MESSAGE', 52, ())], y=330)
        chip_word(f, 'MEMORY: 0', 540, 900, fill='white', color='bug', size=32)
        if int(t * 2) % 2 == 0:
            f.text('?', 600, 1230, 56, 'orange')
    elif cur == 'b1':
        course(f, t)
        bot_on(f, t, TOWERS[0], TOWERS[0], 0)
        f.text("CLAUDE: NO MEMORY", 540, 470, 34, 'bug')
        f.text('YOUR APP: REMEMBERS', 540, 540, 34, 'green')
        f.panel(160, 640, 920, 1120)
        f.text('YOUR APP', 540, 680, 28, 'orange')
        for k in range(min(4, int(lt * 2) + 1)):
            chip_word(f, TURNS[k][0], 540, 780 + k * 86, fill=TURNS[k][1], color='white', size=24)
    elif cur == 'b2':
        course(f, t)
        bot_on(f, t, TOWERS[1], TOWERS[1], 0)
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
        backpack(f, hop(f, t, lt, L))
    elif cur == 'b4':
        course(f, t)
        bot_on(f, t, TOWERS[3], TOWERS[3], 0)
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
        course(f, t)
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
        bot_on(f, t, TOWERS[3], TOWERS[3], 0)
        g = clamp(lt / 1.6)
        for k in range(4):                                         # messages fall into the pit
            role, col = TURNS[k]
            chip_word(f, role, 255, int(570 + k * 86 + 900 * g * g * (1 + 0.2 * k)), fill=col, color='white', size=24)
        if lt > 1.4:
            chip_word(f, 'MEMORY: 0', 540, 520, fill='white', color='bug', size=40)
    else:
        cta(f, lt, 'MESSAGES', 'TOKEN COSTS', bg=lambda f, lt: (course(f, lt), bot_on(f, lt, TOWERS[3], TOWERS[3], 0)))
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('b4', 'b6'))


def SFX(T):
    seg = T.dur('b3') / 4
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b5', 'c1')]
    ev += [(T.start('b3') + k * seg, 'jump') for k in range(4)] + [(T.start('b3') + k * seg + 0.45, 'coin') for k in range(4)]
    ev += [(T.start('b2') + 0.3, 'hit'), (T.start('b4') + T.dur('b4') * 0.45 + 1.0, 'select'), (T.start('b6') + 0.2, 'wrong'), (T.start('c1'), 'clear')]
    return ev
