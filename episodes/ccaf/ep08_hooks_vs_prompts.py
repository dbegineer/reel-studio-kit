"""EP8 · Deterministic vs probabilistic · RUN-AND-GUN in the jungle (side-scrolling shooter genre, original art).
Facts: Claude Code "Best practices" (prompts, CLAUDE.md, skills are non-deterministic; hooks, deny rules, managed settings are applied every time);
"Automate actions with hooks" (deterministic control)."""
import math                                                     # bullet and burst motion
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions, BUG
import pxworlds as W                                            # jungle world + explosions

NAME = 'ep08_prompts_vs_hooks'
SPEED = 1.12
LINES = [
    ('h0', 'Writing never in your prompt does not guarantee anything.', 'Writing NEVER in your prompt does not guarantee anything.'),
    ('b1', 'Enemy wave: dangerous commands heading for your repo.'),
    ('b2', "Defence one: a rule in Claude dot M.D. that says, please don't. The model reads it, and usually follows it. Usually.",
     "Defence 1: a rule in CLAUDE.md that says \"please don't\". The model reads it, and usually follows it. Usually."),
    ('b3', 'Defence two: a hook, or a deny rule. Claude Code runs it every single time, no matter what the model decides.',
     'Defence 2: a hook, or a deny rule. Claude Code runs it every single time, no matter what the model decides.'),
    ('b4', "That's the difference. Prompts are non-deterministic. Hooks are deterministic."),
    ('b5', 'Must happen with zero exceptions? Use a hook.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
ENEMIES = ['rm -rf /', 'push --force', 'DROP TABLE']


def bugs(f, t, lt, stop_at=None, leak=None, shot=None):
    """Enemy bugs walking left. stop_at: grid x where blocked bugs turn back; leak: index that slips through;
    shot: list of times (lt) when each bug is destroyed."""
    for k, name in enumerate(ENEMIES):
        x = 92 + k * 16 - (lt - 0.3 * k) * 14                    # walk speed in grid px per second
        if shot and lt > shot[k]:
            p = clamp((lt - shot[k]) / 0.4)                      # pixel burst where it was hit
            if p < 1:
                bx = 92 + k * 16 - (shot[k] - 0.3 * k) * 14
                W.explosion(f, bx + 5, 122, p)                     # jungle-style blast
            continue
        if stop_at is not None and k != leak and x < stop_at:
            x = stop_at + abs(math.sin(t * 4 + k)) * 3           # bounces off the sign
        x = max(x, 16)
        f.sprite(BUG, x, 120 + (1 if int(step(t) * 6 + k) % 2 else 0))
        chip_word(f, name, int((x + 5) * 12), 1370, fill='white', color='bug', size=18, pad=8)


def sign(f, x, text_='PLEASE DON\'T'):
    """Wooden-style sign post (orange board) with a CLAUDE.md label."""
    f.p.line([(x + 6, 112), (x + 6, 128)], fill=C['ink'])
    f.box(x, 104, x + 14, 112, 'orange_l')
    chip_word(f, 'CLAUDE.md', int((x + 7) * 12), 1150, fill='white', size=20, pad=10)
    chip_word(f, text_, int((x + 7) * 12), 1215, fill='white', size=18, pad=8)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    run = cur in ('h0', 'b1')
    W.jungle(f, scroll=t * 16 if run else T.start(cur) * 16, t=t)
    if cur == 'h0':
        title_card(f, [('WRITING', 56, ()), ('"NEVER"', 88, ('"NEVER"',)), ('GUARANTEES', 56, ()), ('NOTHING', 72, ('NOTHING',))], y=330)
        f.bot(10, 112, t, 'walk')
        bugs(f, t, t * 0.6)
    elif cur == 'b1':
        f.text('ENEMY WAVE', 540, 460, 64, 'bug', shadow=True)
        f.text('DANGEROUS COMMANDS', 540, 580, 30)
        f.bot(8, 112, t, 'walk')
        bugs(f, t, lt)
    elif cur == 'b2':
        f.text('DEFENCE 1', 540, 460, 56, 'orange', shadow=True)
        f.text('A RULE IN A PROMPT', 540, 570, 28)
        sign(f, 40)
        hit = lt > L * 0.7
        f.bot(8, 112, t, 'idle')
        bugs(f, t, lt, stop_at=48, leak=2)
        if hit:
            f.shake = (10 * math.sin(t * 50), 0) if lt < L * 0.7 + 0.3 else (0, 0)
            chip_word(f, 'USUALLY...', 540, 760, fill='bug', color='white', size=40, pad=20)
    elif cur == 'b3':
        f.text('DEFENCE 2', 540, 460, 56, 'orange', shadow=True)
        chip_word(f, 'HOOK  /  DENY RULE', 540, 600, fill='violet', color='white', size=32, pad=18)
        f.bot(8, 112, t, 'idle')
        f.box(21, 121, 28, 123, 'metal')                         # blaster
        shots = [1.2, 2.0, 2.8]
        for k in range(3):                                       # bullets fly at each bug just before it is hit
            s0 = shots[k] - 0.35
            if s0 < lt < shots[k]:
                bx = 29 + (lt - s0) / 0.35 * (92 + k * 16 - (shots[k] - 0.3 * k) * 14 - 29)
                f.p.rectangle([bx, 122, bx + 4, 123], fill=C['orange'])
        bugs(f, t, lt, shot=shots)
        n = sum(1 for s in shots if lt > s)
        if n:
            chip_word(f, f'BLOCKED x{n}', 540, 760, fill='green', color='white', size=36, pad=18)
        if lt > 3.4:
            f.text('EVERY. SINGLE. TIME.', 540, 870, 30, 'violet')
    elif cur == 'b4':
        f.panel(40, 450, 520, 1100); f.panel(560, 450, 1040, 1100)
        f.text('PROMPTS', 280, 490, 32, 'orange'); f.text('HOOKS', 800, 490, 32, 'violet')
        for i, s in enumerate(['your prompt', 'CLAUDE.md', 'skills']):
            f.text(s, 280, 580 + i * 60, 24)
        for i, s in enumerate(['hooks', 'deny rules', 'managed', 'settings']):
            f.text(s, 800, 580 + i * 60, 24)
        f.text('MODEL DECIDES', 280, 880, 24, 'bug'); f.text('NON-', 280, 950, 26, 'bug'); f.text('DETERMINISTIC', 280, 1000, 26, 'bug')
        if lt > L * 0.55:
            f.text('ALWAYS RUNS', 800, 880, 24, 'green'); f.text('', 800, 950, 26); f.text('DETERMINISTIC', 800, 1000, 26, 'green')
        f.bot(38, 112, t, 'idle')
    elif cur == 'b5':
        s = back(lt / 0.4)
        f.text('ZERO EXCEPTIONS?', 540, 480 - int(30 * (1 - s)), 52, 'ink', shadow=True)
        chip_word(f, 'USE A HOOK', 540, 650, fill='violet', color='white', size=56, pad=28)
        f.bot(8, 112, t, 'happy')
        f.box(21, 121, 28, 123, 'metal')
        bx = 29 + (lt * 60) % 60
        f.p.rectangle([bx, 122, bx + 4, 123], fill=C['orange'])
    else:
        cta(f, lt, 'HOOKS', 'PRE VS POST', bg=lambda f, lt: (W.jungle(f, scroll=lt * 10, t=lt), f.bot(40, 112, lt, 'happy')))
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b4', 'b5')]
    ev += [(T.start('b2') + T.dur('b2') * 0.7, 'hit'), (T.start('b2') + T.dur('b2') * 0.7 + 0.1, 'wrong')]
    ev += [(T.start('b3') + s - 0.35, 'jump') for s in (1.2, 2.0, 2.8)] + [(T.start('b3') + s, 'hit') for s in (1.2, 2.0, 2.8)]
    ev += [(T.start('b5') + 0.2, 'powerup'), (T.start('c1'), 'clear')]
    return ev
