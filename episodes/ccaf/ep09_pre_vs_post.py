"""EP9 · PreToolUse vs PostToolUse · VS FIGHT on a sunset stage (versus fighting-game genre, original art).
Facts: Hooks reference lifecycle table (PreToolUse: before a tool call executes, can block it; PostToolUse: after a tool call succeeds);
hooks guide examples (block edits to protected files with PreToolUse; format with prettier after Edit|Write with PostToolUse)."""
import math                                                     # punch motion
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions, BUG, sprite_img
import pxworlds as W                                            # fighting stage + big fighters

NAME = 'ep09_pretooluse_vs_posttooluse'
SPEED = 1.12
LINES = [
    ('h0', 'Pick the wrong hook, and the damage is already done.'),
    ('b1', 'In this corner: pre tool use. It fires before a tool call runs, and it can block it.',
     'In this corner: PreToolUse. It fires before a tool call runs, and it can block it.'),
    ('b2', 'In that corner: post tool use. It fires after the tool call succeeds.', 'In that corner: PostToolUse. It fires after the tool call succeeds.'),
    ('b3', 'Round one: stop R M, dash R F, before it runs. Winner: pre tool use.', 'Round 1: stop rm -rf before it runs. Winner: PreToolUse.'),
    ('b4', 'Round two: auto-format a file after Claude edits it. Winner: post tool use.', 'Round 2: auto-format a file after Claude edits it. Winner: PostToolUse.'),
    ('b5', 'The rule: to prevent, go pre. To react, or clean up, go post.', 'The rule: to prevent, go Pre. To react or clean up, go Post.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]


POSE = {'idle': 'idle', 'happy': 'win', 'jump': 'punch', 'hit': 'hit'}


def arena(f, t, pre_hp=1.0, post_hp=1.0, timer=None, lunge=(0, 0), moods=('idle', 'idle')):
    """Sunset fighting stage + HUD + two big fighters. lunge = grid px each fighter steps forward."""
    W.arena(f, t)
    W.fighter(f, 2 + lunge[0], 106, t, body='violet', core='orange', pose=POSE.get(moods[0], 'idle'))
    W.fighter(f, 49 - lunge[1], 106, t + 0.3, body='orange', core='violet', flip=True, pose=POSE.get(moods[1], 'idle'))
    for side, (x0, name, col, hp) in enumerate(((40, 'PRE', 'violet', pre_hp), (580, 'POST', 'orange', post_hp))):
        f.bar(x0, 450, x0 + 460, 500, hp, col)
        chip_word(f, name, 100 if side == 0 else 980, 545, fill='white', color=col, size=24, pad=8)   # labels readable on the dusk sky
    if timer is not None:
        chip_word(f, f'{int(timer):02d}', 540, 475, fill='white', size=30, pad=12)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    clock = 99 - t * 1.5
    if cur == 'h0':
        arena(f, t, timer=clock, moods=('idle', 'idle'))
        f.panel(70, 590, 1010, 1080)                              # readable over the dusk skyline
        title_card(f, [('WRONG HOOK?', 60, ()), ('DAMAGE', 84, ('DAMAGE',)), ('ALREADY DONE', 52, ())], y=620)
        f.text('PRE  VS  POST', 540, 1000, 44, 'violet', shadow=True, accent=('VS',))
    elif cur in ('b1', 'b2'):
        pre = cur == 'b1'
        arena(f, t, timer=clock, moods=('happy', 'idle') if pre else ('idle', 'happy'))
        s = back(lt / 0.4)
        x = 300 if pre else 780
        f.panel(x - 260, 600, x + 260, 1060)
        f.text('PreToolUse' if pre else 'PostToolUse', x, 650 - int(30 * (1 - s)), 34, 'violet' if pre else 'orange')
        f.text('FIRES:', x, 760, 24, 'dim'); f.text('BEFORE THE TOOL' if pre else 'AFTER SUCCESS', x, 810, 26)
        if lt > L * 0.55:
            f.text('CAN BLOCK IT?', x, 900, 24, 'dim')
            f.text('YES' if pre else 'TOO LATE: IT RAN', x, 950, 30 if pre else 24, 'green' if pre else 'bug')
        chip_word(f, 'VS', 780 if pre else 300, 830, fill='gold', size=96, pad=26)   # big VS on the empty side
    elif cur == 'b3':                                            # round 1: Pre knocks out rm -rf before it runs
        hit = L * 0.45
        lunge = (int(14 * math.sin(math.pi * clamp((lt - hit + 0.25) / 0.5))), 0)
        arena(f, t, post_hp=1.0, timer=clock, lunge=lunge, moods=('jump' if abs(lt - hit) < 0.25 else ('happy' if lt > hit else 'idle'), 'idle'))
        chip_word(f, 'ROUND 1', 540, 620, fill='white', size=48, pad=22)
        if lt < hit:
            bx = 46 - (lt / hit) * 6
            f.g.alpha_composite(sprite_img(tuple(BUG), k=2), (int(bx), 126))   # the dangerous command, bigger
            chip_word(f, 'rm -rf', int((bx + 10) * 12), 1460, fill='white', color='bug', size=24, pad=10)
        else:
            W.spark(f, 44, 128, clamp((lt - hit) / 0.35))
            f.shake = (12 * math.sin(t * 60), 0) if lt < hit + 0.25 else (0, 0)
            chip_word(f, 'BLOCKED!', 540, 780, fill='green', color='white', size=44, pad=20)
            if lt > hit + 0.6:
                chip_word(f, 'WINNER: PRE', 540, 900, fill='violet', color='white', size=40, pad=18)
    elif cur == 'b4':                                            # round 2: Post cleans up the edited file
        fix = L * 0.5
        arena(f, t, timer=clock, moods=('idle', 'jump' if abs(lt - fix) < 0.3 else ('happy' if lt > fix else 'idle')))
        chip_word(f, 'ROUND 2', 540, 620, fill='white', size=48, pad=22)
        f.rect(330, 720, 750, 1060, 'white', 'ink', 6)
        f.text('app.js', 540, 740, 24, 'dim')
        tidy = lt > fix
        rows = ['function a(){', '  return 1;', '}'] if tidy else ['function  a( ){', 'return  1 ;}', '']
        for i, r in enumerate(rows):
            f.text(r, 360 if tidy else 380, 800 + i * 60, 24, 'ink', center=False)
        if tidy:
            chip_word(f, 'FORMATTED', 540, 1120, fill='green', color='white', size=30)
            if lt > fix + 0.6:
                chip_word(f, 'WINNER: POST', 540, 1200, fill='orange', color='white', size=36, pad=16)
        else:
            chip_word(f, 'CLAUDE EDITED IT', 540, 1120, fill='white', size=24)
    elif cur == 'b5':
        arena(f, t, moods=('happy', 'happy'))
        f.panel(60, 600, 1020, 1060)
        f.text('THE RULE', 540, 640, 36, 'ink')
        f.text('PREVENT', 300, 760, 36, 'violet'); f.text('> PRE', 760, 760, 36, 'violet')
        if lt > L * 0.45:
            f.text('REACT /', 300, 880, 32, 'orange'); f.text('CLEAN UP', 300, 930, 32, 'orange'); f.text('> POST', 760, 900, 36, 'orange')
    else:
        cta(f, lt, 'HOOK TIMING', 'SMARTER, NOT BIGGER', bg=lambda f, lt: arena(f, lt, moods=('happy', 'happy')))
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T)


def SFX(T):
    ev = [(T.start(i) - 0.25, 'whoosh') for i in ('b1', 'b2', 'b3', 'b4', 'b5')]
    ev += [(T.start('b1') + 0.1, 'select'), (T.start('b2') + 0.1, 'select')]
    ev += [(T.start('b3') + T.dur('b3') * 0.45, 'hit'), (T.start('b3') + T.dur('b3') * 0.45 + 0.6, 'coin')]
    ev += [(T.start('b4') + T.dur('b4') * 0.5, 'powerup'), (T.start('b4') + T.dur('b4') * 0.5 + 0.6, 'coin'), (T.start('c1'), 'clear')]
    return ev
