"""EP7 · L2-1 System prompts · RPG CLASS SELECT.
Facts: "Prompting best practices" (setting a role in the system prompt focuses behavior and tone);
"Giving Claude a role with a system prompt" (role in the system parameter, task instructions in the user turn). Answers shown are illustrative."""
from pxlib import Frame, cta, clamp, back, ease, step, sprite_img, bot_art, C, chip_word, line, title_card, transitions

NAME = 'ep07_system_prompts'
SPEED = 1.12
LINES = [
    ('h0', 'One line turns Claude from generic into an expert.'),
    ('b1', 'Your bot starts as a generic adventurer. Level one.', 'Your bot starts as a generic adventurer. Level 1.'),
    ('b2', 'Equip a class with the system parameter. You are a senior Q.A. engineer.', 'Equip a class with the system parameter: "You are a senior QA engineer."'),
    ('b3', "Setting a role focuses Claude's behaviour and tone for your use case."),
    ('b4', 'Keep the role in the system prompt, and put the task itself in the user message.'),
    ('b5', 'Same question, new class. Sharper answers, the right vocabulary.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]


def hero(f, t, equipped, x=8, y=50):
    """Big bot: grey generic before the role, violet with an orange core after."""
    big = sprite_img(tuple(bot_art('stand', happy=equipped, arms_up=equipped and int(step(t) * 3) % 2 == 0)),
                     body='violet' if equipped else 'grey', core='orange' if equipped else 'dim', k=2)
    f.g.alpha_composite(big, (x, y + (1 if int(step(t) * 2) % 2 else 0)))


def stats(f, lt, lvl, vals, x0=560, y0=600):
    f.text(f'LV {lvl}', x0, y0 - 70, 44, 'orange', center=False)
    for i, (lab, v, col) in enumerate(zip(('FOCUS', 'TONE', 'DOMAIN'), vals, ('cyan', 'violet', 'orange'))):
        f.text(lab, x0, y0 + i * 120, 26, center=False)
        f.bar(x0, y0 + 40 + i * 120, 1020, y0 + 90 + i * 120, v, col)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    f.world(seed=70, hills=False)
    if cur == 'h0':
        title_card(f, [('ONE LINE', 72, ('ONE',)), ('TURNS CLAUDE', 56, ()), ('INTO AN', 56, ()), ('EXPERT', 84, ('EXPERT',))], y=330)
        f.bot(38, 112, t, 'happy' if t > 1.5 else 'idle', body='violet' if t > 1.5 else 'grey', core='orange')
    elif cur == 'b1':
        f.text('CHOOSE YOUR CLASS', 540, 450, 40, 'violet', shadow=True)
        hero(f, t, False)
        stats(f, lt, 1, (0.2, 0.2, 0.15))
        f.text('GENERIC ADVENTURER', 290, 1080, 22, 'dim')
    elif cur == 'b2':
        f.text('EQUIP A CLASS', 540, 450, 40, 'violet', shadow=True)
        g = ease((lt - 0.8) / 1.0)
        on = g >= 1
        hero(f, t, on)
        stats(f, lt, 30 if on else 1, (0.9, 0.85, 0.95) if on else (0.2, 0.2, 0.15))
        sx, sy = 540, 1180                                       # the system scroll flies into the hero
        x = int(sx + (250 - sx) * g); y = int(sy + (800 - sy) * g)
        if not on:
            chip_word(f, 'system="You are a senior QA engineer."', x, y, fill='gold', size=20, pad=12)
        else:
            chip_word(f, 'CLASS: SENIOR QA ENGINEER', 540, 1180, fill='violet', color='white', size=26, pad=14)
    elif cur == 'b3':
        f.text('ROLE = FOCUS', 540, 450, 44, 'orange', shadow=True)
        hero(f, t, True)
        stats(f, lt, 30, (0.9, 0.85, 0.95))
        f.text('BEHAVIOUR + TONE', 540, 1180, 30, 'violet')
    elif cur == 'b4':                                            # two equipment slots
        f.text('LOADOUT', 540, 450, 52, 'orange', shadow=True)
        for k, (slot, item, col) in enumerate((('SYSTEM SLOT', 'ROLE: senior QA engineer', 'violet'), ('USER SLOT', 'TASK: test the login page', 'cyan'))):
            if lt > 0.5 + L * 0.4 * k:
                y = 580 + k * 260
                f.panel(80, y, 1000, y + 200)
                f.text(slot, 540, y + 36, 28, col)
                a = back((lt - 0.5 - L * 0.4 * k) / 0.3)
                chip_word(f, item, 540, y + 130 - int(20 * (1 - a)), fill='white', size=24)
        f.bot(38, 112, t, 'idle', body='violet')
    elif cur == 'b5':                                            # same question, two classes
        f.text('SAME QUESTION', 540, 450, 44, 'orange', shadow=True)
        chip_word(f, '"How do I test the login page?"', 540, 560, fill='white', size=22)
        f.panel(40, 640, 520, 1100); f.panel(560, 640, 1040, 1100)
        f.text('GENERIC', 280, 670, 26, 'dim'); f.text('QA EXPERT', 800, 670, 26, 'violet')
        for i, s in enumerate(['Try logging in', 'and check it', 'works.']):
            f.text(s, 280, 760 + i * 50, 22)
        for i, s in enumerate(['Boundary values', 'Wrong password x5', 'SQL injection', 'Session timeout']):
            if lt > 0.8 + 0.4 * i:
                f.text('> ' + s, 800, 760 + i * 70, 22, 'ink')
        f.text('(EXAMPLE ANSWERS)', 540, 1130, 18, 'dim')
    else:
        cta(f, lt, 'SYSTEM PROMPTS', 'PROMPTS VS HOOKS')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('b3',))


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b4', 'b5')]
    ev += [(T.start('b2') + 1.8, 'powerup'), (T.start('b4') + 0.5, 'select'), (T.start('b4') + 0.5 + T.dur('b4') * 0.4, 'select')]
    ev += [(T.start('b5') + 0.8 + 0.4 * i, 'coin') for i in range(4)] + [(T.start('c1'), 'clear')]
    return ev
