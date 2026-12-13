"""EP5 · L1-3 All 7 stop reasons · QUIZ SHOW (lightning round).
Facts: "Stop reasons and fallback" quick reference (7 values, when each occurs, what to do); "Refusals and fallback"."""
from pxlib import Frame, cta, clamp, back, ease, step, C, chip_word, line, title_card, transitions

NAME = 'ep05_seven_stop_reasons'
SPEED = 1.15
LINES = [
    ('h0', 'Claude can stop for seven different reasons. Most apps handle only one.', 'Claude can stop for 7 different reasons. Most apps handle only one.'),
    ('b1', 'Lightning round. Why did Claude stop?'),
    ('s1', 'End turn: it finished. Use the answer.', 'end_turn: it finished. Use the answer.'),
    ('s2', 'Max tokens: it hit your limit. Raise it, or continue.', 'max_tokens: it hit your limit. Raise it, or continue.'),
    ('s3', 'Stop sequence: it hit one of your stop words. Check which one.', 'stop_sequence: it hit one of your stop words. Check which one.'),
    ('s4', 'Tool use: it wants a tool. Run it, and send back the result.', 'tool_use: it wants a tool. Run it, and send back the result.'),
    ('s5', 'Pause turn: a server tool loop hit its limit. Send the content back to continue.', 'pause_turn: a server-tool loop hit its limit. Send the content back to continue.'),
    ('s6', 'Refusal: it declined. Read the stop details, and retry on a fallback model.', 'refusal: it declined. Read stop_details, and retry on a fallback model.'),
    ('s7', 'Model context window exceeded: the context window filled up. Treat the answer as cut off.',
     'model_context_window_exceeded: the context filled up. Treat the answer as cut off.'),
    ('b9', 'Seven out of seven? Your app is production ready. Comment your score.', '7 out of 7? Your app is production-ready. Comment your score.'),
    ('c1', 'Learning, gamified. Come learn with us.'),
]
REASONS = [('end_turn', 'FINISHED', 'USE THE ANSWER'), ('max_tokens', 'HIT YOUR LIMIT', 'RAISE IT / CONTINUE'),
           ('stop_sequence', 'HIT A STOP WORD', 'CHECK WHICH ONE'), ('tool_use', 'WANTS A TOOL', 'RUN IT, SEND RESULT'),
           ('pause_turn', 'SERVER-TOOL LIMIT', 'SEND CONTENT BACK'), ('refusal', 'DECLINED', 'RETRY ON FALLBACK'),
           ('model_context_window_exceeded', 'CONTEXT FULL', 'TREAT AS CUT OFF')]
COLS = ['green', 'orange', 'violet', 'cyan', 'gold', 'bug', 'violet_d']


def stage(f, t, happy=False):
    """Quiz-show stage: podium with the bot host, spotlights on the paper."""
    f.world(seed=50, hills=False)
    f.box(6, 110, 26, 128, 'violet'); f.p.rectangle([8, 112, 24, 114], fill=C['orange'])
    f.bot(10, 93, t, 'happy' if happy else 'idle')


def score(f, n):                                               # score dots: one per reason answered
    for k in range(7):
        f.rect(240 + k * 90, 440, 300 + k * 90, 500, COLS[k] if k < n else 'white', 'ink', 5)


def draw(f, t, T):
    cur = T.cur(t); lt = T.lt(cur, t); L = T.dur(cur)
    if cur == 'h0':
        stage(f, t)
        title_card(f, [('CLAUDE CAN', 56, ()), ('STOP FOR', 56, ()), ('7 REASONS', 84, ('7',))], y=360)
        chip_word(f, 'MOST APPS HANDLE 1', 540, 760, fill='white', color='bug', size=32)
    elif cur == 'b1':
        stage(f, t, True)
        s = back(lt / 0.4)
        f.text('LIGHTNING', 540, 520 - int(40 * (1 - s)), 80, 'orange', shadow=True)
        f.text('ROUND', 540, 640, 80, 'violet', shadow=True)
        f.text('WHY DID CLAUDE STOP?', 540, 800, 32)
    elif cur.startswith('s'):
        k = int(cur[1]) - 1
        stage(f, t, lt > 0.9)
        score(f, k + (1 if lt > 0.9 else 0))
        key, when, do = REASONS[k]
        f.text(f'{k + 1} / 7', 540, 540, 28, 'dim')
        size = 44 if len(key) < 16 else 26                       # the long one gets a smaller font
        flip = clamp(lt / 0.35)                                  # card flips in (scale x)
        def card(d, flip=flip, key=key, k=k, size=size):
            w = int(470 * flip)
            d.rectangle([540 - w + 10, 600 + 10, 540 + w + 10, 760 + 10], fill=C['ink'])
            d.rectangle([540 - w, 600, 540 + w, 760], fill=C[COLS[k]], outline=C['ink'], width=8)
        f.calls.append(card)
        if flip >= 1:
            f.text(key, 540, 680 - size // 2, size, 'white')
            f.panel(110, 820, 970, 1080)
            f.text(when, 540, 860, 34, 'ink')
            if lt > 0.9:
                f.text('> ' + do, 540, 960, 30, 'orange')
        f.bar(110, 1050, 970, 1090, 1 - clamp(lt / max(1, L)), 'violet')    # countdown timer bar
    elif cur == 'b9':
        stage(f, t, True)
        score(f, 7)
        s = back(lt / 0.4)
        f.text('7 / 7', 540, 600 - int(40 * (1 - s)), 120, 'orange', shadow=True)
        f.text('PRODUCTION READY', 540, 790, 40, 'violet')
        if int(t * 3) % 2 == 0:
            chip_word(f, 'COMMENT YOUR SCORE', 540, 920, fill='gold', size=30)
    else:
        cta(f, lt, 'STOP REASONS', 'STREAMING')
    if cur not in ('h0', 'c1'):
        f.say(T.text[cur], lt, L)
    transitions(f, t, T, skip=('s2', 's3', 's4', 's5', 's6', 's7'))


def SFX(T):
    ev = [(T.start('b1'), 'hit')]
    ev += [(T.start(f's{k}'), 'select') for k in range(1, 8)] + [(T.start(f's{k}') + 0.9, 'coin') for k in range(1, 8)]
    ev += [(T.start('b9'), 'powerup'), (T.start('c1'), 'clear')]
    return ev
