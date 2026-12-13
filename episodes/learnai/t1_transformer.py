"""T1 · How a transformer works · PLATFORMER, 5 levels. Same approved VO as the original reel; new CTA line.
Example numbers are illustrative (scores chosen so softmax gives river about 62%, as in the original reel)."""
import math                                                   # beams, coin arcs
from pxlib import (Frame, cta, clamp, back, ease, step, sprite_img, bot_art, C, hud, chip_word, line, vbar,
                   title_card, transitions)

NAME = 't1_how_transformers_work'
SPEED = 1.07                                                  # same pace as the voices already recorded
LINES = [
    ('h0', 'Your A.I. never reads words. It only sees numbers.', 'Your AI never reads words. It only sees numbers.'),
    ('h1', "So how does it know what you mean, and guess your next word? Five steps. Stay for step four, it's the clever bit."),
    ('t1', 'Step one: tokenization. Your text is chopped into tokens. Whole words, or pieces, like token, and ization.'),
    ('t3', 'Each token gets an I.D., and becomes a vector: a long list of numbers for its meaning, plus its position.',
     'Each token gets an ID, and becomes a vector: a long list of numbers for its meaning, plus its position.'),
    ('b1', "But here's the problem. Is this a river bank, or a money bank? The numbers alone can't tell."),
    ('q1', 'Step two: every word gets three new roles. Learned weights, plus a bias, create a query, a key, and a value.'),
    ('q3', 'The query asks: what am I looking for?'),
    ('q4', "The key says: here's what I contain."),
    ('q5', 'And the value is what it passes on.'),
    ('b2', 'So how does bank find the word that matters?'),
    ('s1', "Step three: attention scores. Bank's query is compared with every key. Higher score, more relevant."),
    ('b3', 'But raw scores like three point one mean nothing yet.', 'But raw scores like 3.1 mean nothing yet.'),
    ('m1', 'Step four, the clever bit: softmax. It raises e to each score, so big ones stand out, then divides by the total, so everything adds up to one hundred percent.',
     'Step four, the clever bit: softmax. It raises e to each score, so big ones stand out, then divides by the total, so everything adds up to 100%.'),
    ('m3', "River gets sixty-two percent of bank's attention.", "River gets 62% of bank's attention."),
    ('b4', 'Now watch what bank does with that.'),
    ('o1', "It takes a mix of every word's value, weighted by those percentages. So now, bank means riverside, not money."),
    ('b5', "And here's the payoff."),
    ('n1', "Step five: the next token. After many layers, the last token's vector is scored against the whole vocabulary."),
    ('n3', "Softmax turns those scores into probabilities. The model picks one, adds it, and repeats. That's how chatbots like ChatGPT and Claude write."),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
GAP = {'*': 0.25}

WORDS = ['We', 'sat', 'by', 'the', 'river', 'bank']
XS = [115, 285, 455, 625, 795, 965]                           # word centres (full res)
SCORES = [0.4, 1.2, 0.8, 0.6, 3.1, 1.6]                       # illustrative raw attention scores
PCT = [4, 9, 6, 5, 62, 14]                                    # their softmax, rounded (sums to 100)
LVL = {'t1': (1, 'TOKENIZATION'), 't3': (1, 'TOKENIZATION'), 'b1': (1, 'TOKENIZATION'),
       'q1': (2, 'QUERY  KEY  VALUE'), 'q3': (2, 'QUERY  KEY  VALUE'), 'q4': (2, 'QUERY  KEY  VALUE'), 'q5': (2, 'QUERY  KEY  VALUE'), 'b2': (2, 'QUERY  KEY  VALUE'),
       's1': (3, 'ATTENTION SCORES'), 'b3': (3, 'ATTENTION SCORES'), 'm1': (4, 'SOFTMAX  (BOSS)'), 'm3': (4, 'SOFTMAX  (BOSS)'),
       'b4': (4, 'SOFTMAX  (BOSS)'), 'o1': (4, 'MIX THE VALUES'), 'b5': (4, 'MIX THE VALUES'), 'n1': (5, 'NEXT TOKEN'), 'n3': (5, 'NEXT TOKEN')}


def words_row(f, lt, y=640, hi=None, pop=True, fills=None):
    """The example sentence as word tiles; `hi` = index to highlight."""
    for k, w in enumerate(WORDS):
        a = back((lt - 0.12 * k) / 0.3) if pop else 1
        if a > 0.05:
            chip_word(f, w, XS[k], y - int(30 * (1 - a)), fill=(fills[k] if fills else ('violet_l' if k == hi else 'white')),
                      color='orange' if k == hi else 'ink', glow=(k == hi))


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    walk = cur in ('t1', 'q1', 's1', 'n1') and lt < 1.0          # the bot runs into each new level
    f.world(scroll=t * 10 if walk or cur in ('h0', 'h1') else T.start(cur) * 10, seed=3 + (LVL.get(cur, (0,))[0]), clouds=cur in ('h0', 'h1'))
    if cur != 'c1':
        f.bot(8 if cur != 'h0' else -14 + min(t, 1.3) * 30, 112, t, 'walk' if walk or (cur == 'h0' and t < 1.3) else 'idle')

    if cur == 'h0':                                            # hook: big title on frame 1, numbers rain down
        title_card(f, [('YOUR AI', 64, ()), ('NEVER', 84, ('NEVER',)), ('READS WORDS', 64, ('WORDS',))], y=380)
        for k in range(8):
            yy = (t * 220 + k * 137) % 520 + 760
            f.text(str((k * 37 + int(t * 3)) % 97 / 10), 120 + k * 120, int(yy), 26, 'violet')
    elif cur == 'h1':                                          # level map: 5 stops, number 4 starred
        f.text('5 LEVELS', 540, 470, 56, 'orange', shadow=True)
        pts = [(160, 1150), (330, 960), (540, 1060), (750, 860), (920, 700)]
        for k in range(4):
            line(f, *pts[k], *pts[k + 1], 'ink', 10, dash=30)
        for k, (x, y) in enumerate(pts):
            a = back((lt - 0.3 * k) / 0.3)
            if a > 0.05:
                chip_word(f, str(k + 1), x, y, fill='orange' if k == 3 else 'white', color='white' if k == 3 else 'ink', size=40, glow=(k == 3 and int(t * 4) % 2 == 0))
        if lt > 1.6:
            f.text('THE CLEVER BIT!', 750, 770, 24, 'orange')
    elif cur in ('t1', 't3', 'b1'):
        hud(f, *LVL[cur])
        if cur == 't1':                                        # bot bumps the blocks, words pop out as tokens
            for bx in (24, 37, 50, 63):
                f.chip(bx, 57)                                 # blocks just under the word row
            words_row(f, lt - 1.0, 600)
            if lt > 3.2:
                chip_word(f, 'tokenization', 540, 950, size=30)
                if lt > 4.2:
                    line(f, 540, 990, 400, 1090, 'ink', 6); line(f, 540, 990, 680, 1090, 'ink', 6)
                    chip_word(f, 'token', 400, 1140, fill='violet_l', size=30); chip_word(f, 'ization', 680, 1140, fill='violet_l', size=30)
        elif cur == 't3':                                      # token -> ID -> vector
            words_row(f, 9, 600, hi=5)
            if lt > 1.0:
                f.text('ID', 260, 760, 28, 'violet'); chip_word(f, '4521', 540, 775, size=30)
            if lt > 2.5:
                f.text('VECTOR', 260, 900, 28, 'violet')
                vec = ['0.12', '-0.80', '1.43', '-0.27', '0.95']
                for k, v in enumerate(vec[:1 + int((lt - 2.5) * 3)]):
                    chip_word(f, v, 470 + k * 135 - 135, 1000, size=22, pad=12)
                f.text('...768 NUMBERS', 600, 1070, 20, 'dim')
            if lt > 4.6:
                chip_word(f, '+ POSITION 6', 540, 1170, fill='orange', color='white', size=24)
            f.text('(EXAMPLE NUMBERS)', 540, 1260, 18, 'dim')
        else:                                                  # river bank or money bank?
            words_row(f, 9, 600, hi=5)
            f.panel(70, 760, 510, 1180, 'white'); f.panel(570, 760, 1010, 1180, 'white')
            f.text('RIVER', 290, 800, 36, 'cyan'); f.text('BANK', 290, 850, 36)
            f.text('MONEY', 790, 800, 36, 'gold'); f.text('BANK', 790, 850, 36)
            for k in range(4):                                 # little waves and coins as icons (full res, above the panels)
                y = 940 + k * 40
                line(f, 140, y, 440, y, 'cyan', 10, dash=24)
                f.calls.append(lambda d, k=k: d.ellipse([640 + k * 70, 960, 700 + k * 70, 1020], fill=C['gold'], outline=C['ink'], width=5))
            if int(t * 3) % 2 == 0:
                f.text('?', 540, 960, 96, 'orange', shadow=True)
    elif cur in ('q1', 'q3', 'q4', 'q5'):
        hud(f, *LVL[cur])
        f.text('bank', 540, 590, 40, 'orange', shadow=True)
        if cur == 'q1':
            f.panel(170, 680, 910, 800)
            f.text('WEIGHTS x WORD + BIAS', 540, 722, 28, accent=('WEIGHTS', 'BIAS'))
        boxes = [('Q', 'QUERY', 'cyan', 'WHAT AM I LOOKING FOR?'), ('K', 'KEY', 'violet', "HERE'S WHAT I CONTAIN"), ('V', 'VALUE', 'orange', 'WHAT I PASS ON')]
        for k, (s, name, col, said) in enumerate(boxes):
            a = back((lt - 2.0 - 0.4 * k) / 0.3) if cur == 'q1' else 1
            if a < 0.05:
                continue
            x = 220 + k * 320
            on = (cur == 'q3' and k == 0) or (cur == 'q4' and k == 1) or (cur == 'q5' and k == 2)
            chip_word(f, s, x, 930 - int(40 * (1 - a)), fill=col, color='white', size=72, pad=30, glow=on)
            f.text(name, x, 1050, 26)
            if on:
                f.panel(90, 1120, 990, 1260)
                f.text(said, 540, 1170, 30, 'ink', accent=tuple(said.split()[-1:]))
                f.bot(8, 112, t, 'happy')
    elif cur == 'b2':
        hud(f, *LVL[cur])
        words_row(f, 9, 760, hi=5)
        for k in range(5):                                     # bank looks left at each word in turn
            if int(lt * 4) % 5 == k:
                f.text('?', XS[k], 640, 48, 'orange')
    elif cur in ('s1', 'b3'):
        hud(f, *LVL[cur])
        words_row(f, 9, 600, hi=5)
        g = ease((lt - 1.2) / 2.0) if cur == 's1' else 1
        for k in range(5):                                     # beams from bank's query to every key
            if cur == 's1' and 0.6 < lt < 3.5 and int(t * 8) % 2 == 0:
                line(f, XS[5], 640, XS[k], 640, 'orange', 6, dash=20)
            vbar(f, XS[k], 1160, int(50 + 95 * SCORES[k] * g), 100, 'violet' if k != 4 else 'orange', value=f'{SCORES[k] * g:.1f}' if g > 0.05 else None)
        vbar(f, XS[5], 1160, int(50 + 95 * SCORES[5] * g), 100, 'violet', value=f'{SCORES[5] * g:.1f}' if g > 0.05 else None)
        if cur == 'b3':
            f.text('= ??? %', 540, 1220, 40, 'orange', shadow=True)
    elif cur in ('m1', 'm3', 'b4'):
        hud(f, *LVL[cur])
        words_row(f, 9, 600, hi=4 if cur != 'm1' else 5)
        g = ease((lt - 4.0) / 3.0) if cur == 'm1' else 1     # bars morph from raw scores to percentages
        if cur == 'm1':
            f.panel(110, 660, 970, 760)
            f.text('e^score / TOTAL', 540, 692, 34, accent=('e^score', 'TOTAL'))
            boss = sprite_img(tuple(bot_art('stand', arms_up=int(step(t) * 4) % 2 == 0)), body='bug', core='gold', k=2)
            f.g.alpha_composite(boss, (62, 99 + int(math.sin(t * 6) * 2)))   # the softmax "boss" bot
            f.text('BOSS: SOFTMAX', 840, 1130, 22, 'bug')
        for k in range(6):
            raw = 50 + 95 * SCORES[k]; pct = 20 + 5 * PCT[k]
            h = int(raw + (pct - raw) * g)
            vbar(f, XS[k], 1160, h, 100, 'orange' if k == 4 else 'violet', value=(f'{PCT[k]}%' if g > 0.6 else f'{SCORES[k]:.1f}'))
        if cur == 'm3':
            s = back(lt / 0.4)
            f.text('RIVER 62%', 540, 690 - int(40 * (1 - s)), 64, 'orange', shadow=True)
    elif cur in ('o1', 'b5'):
        hud(f, *LVL[cur])
        words_row(f, 9, 600, hi=5)
        g = ease((lt - 0.5) / 2.5) if cur == 'o1' else 1
        for k in range(5):                                     # value orbs (size = attention %) fly into bank
            x = XS[k] + (XS[5] - XS[k]) * g; y = 760 - math.sin(g * math.pi) * 120
            r = 10 + PCT[k] * 0.9
            f.calls.append(lambda d, x=x, y=y, r=r, k=k: d.ellipse([x - r, y - r, x + r, y + r], fill=C['orange' if k == 4 else 'violet'], outline=C['ink'], width=4))
        if (cur == 'o1' and lt > 3.6) or cur == 'b5':
            f.panel(140, 900, 940, 1180)
            f.text('bank =', 540, 950, 40)
            f.text('RIVERSIDE', 540, 1020, 56, 'cyan', shadow=True)
            f.text('not money', 540, 1110, 28, 'dim')
        if cur == 'b5':
            f.box(60, 110, 76, 126, 'gold'); f.p.rectangle([60, 116, 76, 118], fill=C['orange'])   # treasure chest
    elif cur in ('n1', 'n3'):
        hud(f, *LVL[cur])
        f.text('We sat by the river bank ...', 540, 590, 26)
        cands = [('and', 38), ('.', 27), (',', 14), ('watching', 9), ('...', 12)]   # illustrative
        g = ease((lt - 1.0) / 2.0) if cur == 'n1' else 1
        for k, (w, p) in enumerate(cands):
            y = 720 + k * 105
            chip_word(f, w, 230, y, size=26, fill='violet_l' if k == 0 and cur == 'n3' else 'white')
            if cur == 'n1':
                f.bar(380, y - 24, 380 + int(560 * g * p / 40), y + 24, 1, 'violet')
            else:
                f.bar(380, y - 24, 940, y + 24, p / 40 * min(1, lt / 1.2), 'orange' if k == 0 else 'violet')
                f.text(f'{p}%', 990, y - 12, 22)
        if cur == 'n3' and lt > 3.5:
            f.text('We sat by the river bank and', 540, 1290, 24, accent=('and',))
            if int(t * 2) % 2 == 0:
                f.text('REPEAT >', 540, 1350, 24, 'orange')
        f.text('(EXAMPLE)', 900, 650, 18, 'dim')
    else:
        cta(f, lt, 'TRANSFORMERS', 'MORE AI, DECODED')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('t3', 'b1', 'q3', 'q4', 'q5', 'b2', 'b3', 'm3', 'b4', 'b5', 'n3'))


def SFX(T):
    ev = []
    for i in ('t1', 'q1', 's1', 'm1', 'o1', 'n1'):
        ev += [(T.start(i) - 0.25, 'whoosh')]
    ev += [(T.start('t1') + 1.0 + 0.12 * k, 'coin') for k in range(6)]
    ev += [(T.start('q1') + 2.0 + 0.4 * k, 'powerup') for k in range(3)]
    ev += [(T.start(i), 'select') for i in ('q3', 'q4', 'q5', 't3')]
    ev += [(T.start('m1') + 0.2, 'hit'), (T.start('m3'), 'coin'), (T.start('m3') + 0.15, 'coin'), (T.start('b5'), 'powerup'),
           (T.start('c1'), 'clear')]
    return ev
