"""Pixel game engine for learnAIwidAragorn videos (original art, light theme).
Pixel art lives on a 90x160 grid that is scaled 12x to 1080x1920; text is drawn at full size on top.
Instagram safe area: keep key text between y=220 and y=1500 (the app's UI covers the bottom of the screen)."""
import math, os, random                                 # animation maths, font path, background layout
from functools import lru_cache                          # cache fonts and pre-rendered layers
from PIL import Image, ImageDraw, ImageFont             # all drawing

GW, GH, S = 90, 160, 12                                 # grid size and scale factor
W, H = GW * S, GH * S                                   # final frame size 1080x1920
HERE = os.path.dirname(os.path.abspath(__file__))       # this folder (fonts live here)
FONT = os.path.join(HERE, 'PressStart2P.woff')          # Press Start 2P, SIL Open Font License

C = dict(                                               # palette: warm paper, ink outlines, violet + orange
    paper=(250, 248, 243), dot=(226, 222, 212), ink=(26, 24, 30), grey=(200, 198, 206),
    orange=(217, 119, 87), orange_l=(240, 170, 140), violet=(139, 124, 255), violet_d=(96, 80, 200),
    violet_l=(226, 222, 255), gold=(255, 200, 60), white=(255, 255, 255), screen=(30, 32, 52),
    eye=(79, 214, 255), metal=(150, 156, 190), legs=(60, 60, 90), bug=(230, 70, 90), bugd=(160, 40, 60),
    green=(40, 170, 90), cyan=(110, 210, 235), dim=(120, 118, 130))

# ---------- sprites (string maps; '.' = empty) ----------
BOT_HEAD = ["......t......", "......l......", "..WWWWWWWWW..", ".WWkkkkkkkWW.", ".WkkckkkckkW.", ".WkkckkkckkW.",
            ".WkkkkkkkkkW.", ".WkkkcccckkW.", ".WWkkkkkkkWW.", "..WWWWWWWWW.."]
BOT_BODY = ["..gVVVVVVVg..", ".gVVVoooVVVg.", ".g.VVVoVVV.g.", "...VVVVVVV..."]
LEGS = {'stand': ["...dd...dd...", "..ddd...ddd.."], 'walk1': ["..dd....dd...", ".ddd.....dd.."],
        'walk2': ["...dd....dd..", "...ddd...ddd."], 'jump': ["..dd.....dd..", ".dd.......dd."]}
ARMS_UP = ["g.VVVVVVVVV.g", "g.VVVoooVVV.g", "...VVVoVVV...", "...VVVVVVV..."]
BLINK = [".WkkkkkkkkkW.", ".WkcccckcccW."]             # closed eyes (rows 4-5)
HAPPY = [".WkckkkkkckW.", ".WckkkkkkkcW."]             # ^ ^ eyes
BUG = ["..k....k..", "...k..k...", "..BBBBBB..", ".BBkBBkBB.", "BBBBBBBBBB", "BbBbBBbBbB", ".BBBBBBBB.", "k.k....k.k"]
CLOUD = ["....WWWW......", "..WWWWWWWW.WW.", ".WWWWWWWWWWWWW", "WWWWWWWWWWWWWW", ".WWWWWWWWWWWW."]
SPR_C = {'t': 'orange', 'l': 'ink', 'W': 'white', 'k': 'screen', 'c': 'eye', 'V': 'violet', 'o': 'orange',
         'g': 'metal', 'd': 'legs', 'B': 'bug', 'b': 'bugd'}


def bot_art(pose='stand', blink=False, happy=False, arms_up=False):
    """Assemble the bot from head, body and legs for one animation frame."""
    head = list(BOT_HEAD)
    if blink:
        head[4:6] = BLINK
    if happy:
        head[4:6] = HAPPY; head[7] = ".WkkcccccckW."
    body = ARMS_UP if arms_up else BOT_BODY
    return head + body + LEGS[pose]


@lru_cache(maxsize=512)
def sprite_img(art, body='violet', core='orange', flip=False, outline=True, k=1):
    """Render a sprite (tuple of rows) to a small RGBA image with a 1-px ink outline; cached."""
    rows = [r[::-1] for r in art] if flip else list(art)
    w, h = len(rows[0]) * k + 2, len(rows) * k + 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cmap = dict(SPR_C, V=body, o=core, t=core)
    cells = [(i, j, ch) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.']
    if outline:                                       # ink around every filled cell
        for i, j, _ in cells:
            d.rectangle([i * k, j * k, i * k + k + 1, j * k + k + 1], fill=C['ink'] + (255,))
    for i, j, ch in cells:
        d.rectangle([i * k + 1, j * k + 1, i * k + k, j * k + k], fill=C[cmap[ch]] + (255,))
    return im


@lru_cache(maxsize=64)
def font(size):                                        # cached pixel font
    return ImageFont.truetype(FONT, size)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):                                           # smooth in/out
    x = clamp(x); return x * x * (3 - 2 * x)


def back(x):                                           # overshoot pop-in
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def step(t, fps=12):                                   # quantise time: pixel animation runs at 12 fps
    return math.floor(t * fps) / fps


# ---------- background layers (cached wide strips that scroll) ----------
@lru_cache(maxsize=16)
def layers(seed=1, ground=True):
    """Return (paper, clouds, hills, ground) RGBA strips, 3x grid width so they can scroll."""
    rnd = random.Random(seed); LW = GW * 3
    paper = Image.new('RGBA', (GW, GH), C['paper'] + (255,)); pd = ImageDraw.Draw(paper)
    for y in range(3, GH, 6):
        for x in range(3, GW, 6):
            pd.point((x, y), C['dot'] + (255,))
    clouds = Image.new('RGBA', (LW, GH), (0, 0, 0, 0))
    for _ in range(6):                                 # outlined clouds spread over the strip
        clouds.alpha_composite(sprite_img(tuple(CLOUD), body='violet'), (rnd.randrange(0, LW - 16), rnd.randrange(88, 108)))
    hills = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); hd = ImageDraw.Draw(hills)
    gy = 128
    for x in range(LW):                                # stepped pale-violet hills with an ink edge
        hh = 6 + int(12 * abs(((x // 3) % 10) - 5) / 5)
        hd.line([(x, gy - hh), (x, gy)], fill=C['violet_l'] + (255,)); hd.point((x, gy - hh), fill=C['ink'] + (255,))
    gr = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); gd = ImageDraw.Draw(gr)
    if ground:
        for y in range(gy, GH, 8):                     # orange brick tiles with a tiny gold chip pin
            for x in range(-8 * ((y // 8) % 2), LW, 16):
                gd.rectangle([x, y, x + 15, y + 7], fill=C['orange'] + (255,), outline=C['ink'] + (255,))
                gd.line([(x + 1, y + 1), (x + 14, y + 1)], fill=C['orange_l'] + (255,))
                gd.point((x + 13, y + 5), fill=C['gold'] + (255,))
        gd.line([(0, gy), (LW, gy)], fill=C['ink'] + (255,))
    return paper, clouds, hills, gr


class Frame:
    """One video frame: pixel layer (g) at grid size plus full-size draw calls added in order."""

    def __init__(self):
        self.g = Image.new('RGBA', (GW, GH), C['paper'] + (255,))
        self.p = ImageDraw.Draw(self.g)
        self.calls = []                                # full-resolution drawing, run after upscaling
        self.shake = (0, 0)

    # --- pixel layer ---
    def world(self, scroll=0.0, seed=1, ground=True, hills=True, clouds=False):  # clouds off by default: they cross the content area
        """Paper + parallax clouds/hills + brick ground. scroll is in grid pixels (positive = walking right)."""
        paper, cl, hi, gr = layers(seed, ground)
        self.g.alpha_composite(paper)
        LW = GW * 3
        for layer, speed, on in ((cl, 0.2, clouds), (hi, 0.5, hills), (gr, 1.0, ground)):
            if on:
                ox = int(scroll * speed) % (LW - GW)
                self.g.alpha_composite(layer.crop((ox, 0, ox + GW, GH)))

    def paper(self):                                   # plain dot-grid page
        self.g.alpha_composite(layers(1, False)[0])

    def sprite(self, art, x, y, **kw):                 # paste a cached sprite at grid x, y
        self.g.alpha_composite(sprite_img(tuple(art), **kw), (int(round(x)) - 1, int(round(y)) - 1))

    def bot(self, x, y, t, mode='idle', body='violet', core='orange', flip=False):
        """Animated bot: idle bob + blink, walk cycle, jump pose, happy face. (x, y) = top-left on the grid."""
        st = step(t)
        blink = (st % 3.1) < 0.12
        if mode == 'walk':
            art = bot_art('walk1' if int(st * 6) % 2 else 'walk2', blink=blink); bob = int(st * 6) % 2
        elif mode == 'jump':
            art = bot_art('jump', arms_up=True); bob = 0
        elif mode == 'happy':
            art = bot_art('stand', happy=True, arms_up=int(st * 4) % 2 == 0); bob = int(st * 4) % 2
        else:
            art = bot_art('stand', blink=blink); bob = 1 if (st % 1.0) < 0.5 else 0
        self.sprite(art, x, y + bob, body=body, core=core, flip=flip)

    def box(self, x0, y0, x1, y1, fill):              # outlined rectangle on the grid
        self.p.rectangle([x0, y0, x1, y1], fill=C[fill], outline=C['ink'])

    def chip(self, x, y):                              # AI chip block (violet with orange pins)
        self.box(x, y, x + 11, y + 11, 'violet'); self.p.rectangle([x + 2, y + 2, x + 9, y + 9], fill=C['violet_d'])
        for k in (3, 6, 8):
            for pt in ((x + k, y + 1), (x + k, y + 10), (x + 1, y + k), (x + 10, y + k)):
                self.p.point(pt, fill=C['orange'])
        self.p.rectangle([x + 4, y + 4, x + 7, y + 7], fill=C['orange'])

    def coin(self, x, y, t=0.0):                       # spinning token coin (width changes with time)
        w = [3, 2, 1, 2][int(step(t) * 8) % 4]
        cx = x + 3
        self.p.rectangle([cx - w - 1, y - 1, cx + w + 1, y + 8], fill=C['ink'])
        self.p.rectangle([cx - w, y, cx + w, y + 7], fill=C['gold'])
        if w > 1:
            self.p.line([(cx - w + 1, y + 2), (cx - w + 1, y + 5)], fill=C['orange'])

    def terminal(self, x, y):                          # level goal: terminal portal
        self.box(x, y, x + 17, y + 15, 'violet'); self.box(x + 2, y + 2, x + 15, y + 12, 'screen')
        self.p.line([(x + 4, y + 5), (x + 6, y + 7), (x + 4, y + 9)], fill=C['eye'])
        self.p.line([(x + 8, y + 9), (x + 11, y + 9)], fill=C['orange'])

    def wipe(self, p):
        """Pixel transition: ink blocks sweep diagonally. p 0->1 covers, use 1-p to uncover."""
        p = clamp(p)
        for by in range(0, GH, 8):
            for bx in range(0, GW, 8):
                k = clamp(p * 1.6 - (bx + by) / (GW + GH) * 0.6)
                s = int(8 * k)
                if s > 0:
                    self.p.rectangle([bx + 4 - s // 2, by + 4 - s // 2, bx + 4 + (s - 1) // 2, by + 4 + (s - 1) // 2], fill=C['ink'])

    # --- full-resolution layer ---
    def text(self, s, x, y, size=32, color='ink', center=True, accent=(), shadow=False, alpha=1.0, acc_color='orange'):
        """Pixel-font text; words in `accent` get acc_color. x is the centre when center=True."""
        acc = {a.upper() for a in accent}

        def fn(d):
            f = font(size)
            cx = x - d.textlength(s, font=f) / 2 if center else x
            for word in s.split(' '):
                col = C[acc_color] if word.strip('.,!?:"\'').upper() in acc else C[color]
                if shadow:
                    d.text((cx + max(2, size // 10), y + max(2, size // 10)), word, font=f, fill=C['ink'])
                d.text((cx, y), word, font=f, fill=col)
                cx += d.textlength(word + ' ', font=f)
        self.calls.append(fn)

    def rect(self, x0, y0, x1, y1, fill='white', outline='ink', width=6):
        self.calls.append(lambda d: d.rectangle([x0, y0, x1, y1], fill=C[fill] if fill else None, outline=C[outline], width=width))

    def panel(self, x0, y0, x1, y1, fill='white'):     # game panel: drop shadow, ink border, orange inner line
        def fn(d):
            d.rectangle([x0 + 10, y0 + 10, x1 + 10, y1 + 10], fill=C['ink'])
            d.rectangle([x0, y0, x1, y1], fill=C[fill], outline=C['ink'], width=8)
            d.rectangle([x0 + 16, y0 + 16, x1 - 16, y1 - 16], outline=C['orange'], width=4)
        self.calls.append(fn)

    def say(self, s, lt, dur, y=200, size=32, accent=(), max_chars=28, lines_per_page=3, name=None):  # bigger text: readable on a phone
        """Dialog box that types the voiceover line in sync with the speech (pages for long lines)."""
        words, rows, cur = s.split(), [], ''
        for w_ in words:                               # wrap to max_chars per row
            if len(cur) + len(w_) + (1 if cur else 0) > max_chars:
                rows.append(cur); cur = w_
            else:
                cur = (cur + ' ' + w_).strip()
        rows.append(cur)
        pages = [rows[i:i + lines_per_page] for i in range(0, len(rows), lines_per_page)]
        lens = [sum(len(r) for r in pg) for pg in pages]; tot = sum(lens) or 1
        t0, pi = 0.0, 0
        for i, L in enumerate(lens):                   # find the page for this moment
            span = dur * L / tot
            if lt < t0 + span or i == len(lens) - 1:
                pi = i; break
            t0 += span
        span = dur * lens[pi] / tot
        shown = int(clamp((lt - t0) / max(0.01, span * 0.8)) * lens[pi]) + 1  # finish typing at 80% of the page time
        page, out, n = pages[pi], [], shown
        for r in page:                                 # reveal characters row by row
            out.append(r[:max(0, n)]); n -= len(r)
        h = lines_per_page * (size + 18) + 52
        self.panel(40, y, 1040, y + h)
        if name:                                       # speaker tag
            self.rect(70, y - 34, 70 + 24 * len(name) + 40, y + 10, 'orange', 'ink', 6)
            self.text(name, 90, y - 22, 24, 'white', center=False)
        for i, r in enumerate(out):
            self.text(r, 540, y + 36 + i * (size + 18), size, accent=accent)
        if shown >= lens[pi] and int(lt * 3) % 2 == 0:  # blinking "next" arrow when the page is done
            self.text('v', 990, y + h - 52, 24, 'orange')

    def bar(self, x0, y0, x1, y1, frac, color='violet'):  # progress / stat bar
        def fn(d):
            if x1 - x0 < 14:                           # too short to draw yet (bar still growing)
                return
            d.rectangle([x0, y0, x1, y1], fill=C['white'], outline=C['ink'], width=5)
            if frac > 0:
                d.rectangle([x0 + 6, y0 + 6, x0 + 6 + (x1 - x0 - 12) * clamp(frac), y1 - 6], fill=C[color])
        self.calls.append(fn)

    def image(self):
        """Compose the final RGB frame (upscale the pixel layer, then run the full-size calls)."""
        im = self.g.convert('RGB').resize((W, H), Image.NEAREST)
        d = ImageDraw.Draw(im)
        for fn in self.calls:
            fn(d)
        if self.shake != (0, 0):                       # screen shake on impacts
            sx, sy = self.shake
            im2 = Image.new('RGB', (W, H), C['ink']); im2.paste(im, (int(sx), int(sy))); im = im2
        return im


def cta(f, lt, skill, nxt, handle='@learnwitharagorn', bg=None):
    """Level-clear end card for learnAIwidAragorn. bg(f, lt) draws the episode's own world instead of the brick one."""
    if bg:
        bg(f, lt)
    else:
        f.world(seed=9, clouds=False)                  # no clouds behind the end-card text
        f.terminal(24, 112)
        f.bot(56, 112, lt, 'happy')
    a = back(lt / 0.5)
    if bg:                                                # busy worlds: a panel behind the title too
        f.panel(40, 260, 1040, 490)
    f.text('LEVEL CLEAR!', 540, 300 - int(60 * (1 - a)), 76, 'orange', shadow=True)
    if lt > 0.5:
        f.text('+1 SKILL: ' + skill, 540, 430, 32, 'violet')
    if lt > 0.9:
        f.panel(60, 540, 1020, 780)
        f.text('LEARNING,', 540, 590, 48)
        f.text('GAMIFIED', 540, 670, 56, 'orange')
    if lt > 1.3:
        if bg:                                            # busy worlds get a light panel behind the handle
            f.panel(60, 820, 1020, 1010)
        f.text('COME LEARN WITH US', 540, 850, 36)
        f.text(handle, 540, 930, 40, 'violet')
    if lt > 1.8 and int(lt * 2.5) % 2 == 0:
        f.text('NEXT LEVEL: ' + nxt + ' >', 540, 1110, 28, 'orange')


# ---------- shared scene pieces ----------
def hud(f, n, name, total=5, y=440):
    """Level banner under the top text box: LEVEL n/total + concept name + progress cells."""
    f.text(f'LEVEL {n}', 60, y, 28, 'orange', center=False)
    f.text(name, 60, y + 44, 22, 'violet', center=False)
    for k in range(total):
        x = 1020 - (total - k) * 60
        f.rect(x, y + 8, x + 44, y + 52, 'violet' if k < n else 'white', 'ink', 5)


def chip_word(f, s, cx, cy, fill='white', color='ink', size=26, pad=18, glow=False):
    """A word in a rounded pixel tile (full resolution), centred at (cx, cy)."""
    def fn(d):
        w = d.textlength(s, font=font(size))
        x0, y0, x1, y1 = cx - w / 2 - pad, cy - size / 2 - pad, cx + w / 2 + pad, cy + size / 2 + pad
        if glow:
            d.rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], fill=C['gold'])
        d.rectangle([x0 + 6, y0 + 6, x1 + 6, y1 + 6], fill=C['ink'])
        d.rectangle([x0, y0, x1, y1], fill=C[fill], outline=C['ink'], width=5)
        d.text((cx - w / 2, cy - size / 2), s, font=font(size), fill=C[color])
    f.calls.append(fn)


def line(f, x0, y0, x1, y1, color='orange', width=8, dash=0):
    """Straight (optionally dashed) line at full resolution."""
    def fn(d):
        if not dash:
            d.line([(x0, y0), (x1, y1)], fill=C[color], width=width); return
        L = max(1, math.hypot(x1 - x0, y1 - y0)); n = int(L // dash)
        for i in range(0, n, 2):
            a, b = i / n, min(1, (i + 1) / n)
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=C[color], width=width)
    f.calls.append(fn)


def vbar(f, cx, base, h, w=90, color='violet', label=None, value=None, size=22):
    """Vertical bar growing up from `base` (full res), with a label under it and a value on top."""
    def fn(d):
        d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=C[color], outline=C['ink'], width=5)
    f.calls.append(fn)
    if label:
        f.text(label, cx, base + 16, size)
    if value is not None:
        f.text(value, cx, base - h - 40, size, 'ink')


def title_card(f, rows, y=330, step_y=110):
    """Big shadowed hook title. rows = [(text, size, accent_words)]."""
    for i, (row, size, acc) in enumerate(rows):
        f.text(row, 540, y + i * step_y, size, shadow=True, accent=acc)


def transitions(f, t, T, skip=()):
    """Pixel wipe at every line change (except ids in skip)."""
    for i in T.ids[1:]:
        if i in skip:
            continue
        at = T.start(i)
        if at - 0.25 < t < at:
            f.wipe((t - (at - 0.25)) / 0.25)
        elif at <= t < at + 0.3:
            f.wipe(1 - (t - at) / 0.3)


def road(f, t, speed=60, x0=12, x1=78):
    """Top-down race road on the paper with scrolling lane dashes."""
    f.paper()
    f.p.rectangle([x0, 0, x1, 160], fill=C['grey']); f.p.line([(x0, 0), (x0, 160)], fill=C['ink']); f.p.line([(x1, 0), (x1, 160)], fill=C['ink'])
    off = int(t * speed) % 12
    mid = (x0 + x1) // 2
    for y in range(-12, 160, 12):
        f.p.line([(mid, y + off), (mid, y + off + 5)], fill=C['white'])


def kart(f, x, y, col, t, label=None, lab_y=None, k=2, moving=True):
    """Top-down kart drawn k x bigger. (x, y) = top-left on the grid."""
    y = y + (1 if moving and int(step(t) * 10) % 2 else 0)
    p = f.p
    R = lambda x0, y0, x1, y1, **kw: p.rectangle([x + x0 * k, y + y0 * k, x + x1 * k + k - 1, y + y1 * k + k - 1], **kw)
    for wx, wy in ((-1, 1), (9, 1), (-1, 9), (9, 9)):
        R(wx, wy, wx + 1, wy + 2, fill=C['ink'])
    R(0, 0, 9, 12, fill=C[col]); p.rectangle([x, y, x + 10 * k - 1, y + 13 * k - 1], outline=C['ink'])
    R(3, 3, 6, 5, fill=C['screen']); R(4, 3, 4, 3, fill=C['eye'])
    R(2, 9, 7, 9, fill=C['ink'])
    if moving and int(step(t) * 8) % 2 == 0:
        R(4, 14, 5, 15, fill=C['dim'])
    if label:
        chip_word(f, label, (x + 5 * k) * 12, (lab_y if lab_y is not None else (y - 4) * 12), size=24, pad=12)
