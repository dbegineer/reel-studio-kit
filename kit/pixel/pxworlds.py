"""Extra game worlds for the pixel engine (all original art, genre-inspired only):
  jungle()  - run-and-gun jungle side-scroller (layered parallax, palms, waterfall, rock ledge + bridge)
  City      - top-down open city with a following camera, cars, parks, river, minimap
  blocky()  - isometric blocky building world (studded baseplate, block platforms, blocky bot)
  arena()   - side-view fighting stage (sunset skyline, crowd, wooden floor, big fighters)
Each draws on a pxlib.Frame (90x160 grid, scaled 12x)."""
import math, random                                       # layout and animation
from functools import lru_cache                            # cache pre-rendered strips/maps
from PIL import Image, ImageDraw
from pxlib import C, GW, GH, S, step, sprite_img, bot_art, clamp

C.update(dict(                                            # extra colours for these worlds
    sky_a=(255, 200, 150), sky_b=(255, 228, 196), sun=(255, 170, 90),
    jungle_d=(26, 74, 52), jungle=(40, 118, 74), leaf=(78, 176, 98), leaf_l=(140, 214, 120),
    bark=(118, 78, 48), dirt=(150, 100, 60), dirt_d=(110, 70, 42), rock=(120, 112, 104), water=(80, 186, 226),
    asphalt=(64, 66, 76), lane=(236, 220, 120), sidewalk=(196, 194, 202), park=(118, 188, 104), tree=(56, 140, 72),
    roof1=(170, 160, 190), roof2=(214, 150, 120), roof3=(150, 170, 180), river=(90, 160, 220),
    base=(140, 196, 120), base_d=(104, 160, 90), sky_blue=(176, 220, 255), neon_red=(255, 60, 80),
    dusk1=(60, 40, 110), dusk2=(170, 80, 120), dusk3=(255, 150, 110), wood=(176, 112, 64), wood_d=(130, 80, 44),
    crowd=(40, 30, 70)))


def _rgba(name):
    return C[name] + (255,)


# ---------------- JUNGLE (run-and-gun genre) ----------------
@lru_cache(maxsize=4)
def jungle_layers(seed=1):
    """Wide strips: sky, mountains, back canopy, palms, ground. Width 4 screens so they can scroll."""
    rnd = random.Random(seed); LW = GW * 4
    sky = Image.new('RGBA', (GW, GH), _rgba('sky_b')); d = ImageDraw.Draw(sky)
    for y in range(0, 70):                                 # warm sky bands with a dither line
        d.line([(0, y), (GW, y)], fill=_rgba('sky_a' if y < 35 or (y == 35 and False) else 'sky_b'))
    for x in range(0, GW, 2):
        d.point((x, 35), fill=_rgba('sky_a'))
    d.ellipse([58, 18, 76, 36], fill=_rgba('sun'), outline=_rgba('ink'))
    mts = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); d = ImageDraw.Draw(mts)
    for x0 in range(-20, LW, 34):                          # violet mountain range
        h = rnd.randrange(26, 40)
        d.polygon([(x0, 92), (x0 + 22, 92 - h), (x0 + 44, 92)], fill=_rgba('violet_l'), outline=_rgba('ink'))
    back = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); d = ImageDraw.Draw(back)
    for x in range(LW):                                    # dark canopy with a bumpy top
        top = 78 + int(5 * math.sin(x / 5) + 3 * math.sin(x / 2.3))
        d.line([(x, top), (x, 130)], fill=_rgba('jungle_d'))
        d.point((x, top), fill=_rgba('ink'))
    for x in range(8, LW, 40):                             # waterfalls
        d.rectangle([x, 70, x + 6, 130], fill=_rgba('water'))
    palms = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); d = ImageDraw.Draw(palms)
    for x in range(10, LW, rnd.choice([26, 30, 34])):      # palm trees: curved trunk + fronds
        h = rnd.randrange(30, 44); base = 124
        for i in range(h):
            cx = x + int(3 * math.sin(i / h * 2))
            d.rectangle([cx, base - i, cx + 2, base - i], fill=_rgba('bark' if i % 4 else 'dirt_d'))
        tx, ty = x + int(3 * math.sin(2)), base - h
        for ang in (-2.6, -2.0, -1.2, -0.5, 0.2):           # fronds
            for r in range(1, 12):
                px_, py_ = tx + 1 + math.cos(ang) * r, ty + math.sin(ang) * r * 0.6 + (r * r) * 0.05
                d.rectangle([px_, py_, px_ + 1, py_ + 1], fill=_rgba('leaf' if r % 3 else 'leaf_l'))
        d.ellipse([tx - 1, ty - 1, tx + 3, ty + 2], fill=_rgba('dirt_d'))
    ground = Image.new('RGBA', (LW, GH), (0, 0, 0, 0)); d = ImageDraw.Draw(ground)
    gy = 128
    for x0 in range(0, LW, 60):                            # rock ledges with a plank bridge across each gap
        d.rectangle([x0, gy, x0 + 46, GH], fill=_rgba('dirt'))
        d.rectangle([x0, gy, x0 + 46, gy + 3], fill=_rgba('leaf'))
        d.line([(x0, gy), (x0 + 46, gy)], fill=_rgba('ink'))
        for _ in range(10):                                # rocks in the dirt
            rx, ry = x0 + rnd.randrange(0, 44), rnd.randrange(gy + 6, GH - 3)
            d.rectangle([rx, ry, rx + 2, ry + 1], fill=_rgba('rock'))
        d.rectangle([x0 + 46, gy + 6, x0 + 60, GH], fill=_rgba('water'))      # river under the bridge
        for bx in range(x0 + 46, x0 + 60, 3):
            d.rectangle([bx, gy, bx + 2, gy + 2], fill=_rgba('wood'), outline=_rgba('ink'))
    return sky, mts, back, palms, ground


def jungle(f, scroll=0.0, t=0.0, seed=1):
    """Draw the jungle at a scroll offset (grid px); waterfalls shimmer with t."""
    sky, mts, back, palms, ground = jungle_layers(seed)
    LW = GW * 4
    f.g.alpha_composite(sky)
    for layer, sp in ((mts, 0.15), (back, 0.35), (palms, 0.6), (ground, 1.0)):
        ox = int(scroll * sp) % (LW - GW)
        f.g.alpha_composite(layer.crop((ox, 0, ox + GW, GH)))
    for y in range(72, 128, 6):                            # moving white streaks on the waterfalls
        for x in range(0, GW):
            pass
    k = int(step(t) * 8) % 6
    ox = int(scroll * 0.35) % (LW - GW)
    for wx in range(8, LW, 40):
        sx = wx - ox
        if -6 < sx < GW:
            for y in range(70 + k, 128, 6):
                f.p.point((sx + 2, y), fill=C['white']); f.p.point((sx + 4, y + 3), fill=C['white'])


def explosion(f, x, y, p):
    """Pixel explosion burst (p 0..1) on the grid."""
    if not 0 <= p < 1:
        return
    r = 2 + 8 * p
    for i in range(10):
        a = i / 10 * 6.28
        px_, py_ = x + math.cos(a) * r, y + math.sin(a) * r * 0.8
        f.p.rectangle([px_, py_, px_ + 1, py_ + 1], fill=C['gold' if i % 2 else 'orange'])
    if p < 0.5:
        f.p.ellipse([x - r / 2, y - r / 2, x + r / 2, y + r / 2], fill=C['white'], outline=C['orange'])


# ---------------- TOP-DOWN CITY (open-world genre) ----------------
class City:
    """A 3x3-screen city map with a camera that follows a point."""
    MW, MH = GW * 3, GH * 3
    ROADS_X = list(range(16, 270, 42))                     # vertical road centres (map grid): zoomed-out city
    ROADS_Y = list(range(20, 480, 46))                     # horizontal road centres

    @staticmethod
    @lru_cache(maxsize=2)
    def mapimg(seed=3):
        rnd = random.Random(seed)
        im = Image.new('RGBA', (City.MW, City.MH), _rgba('sidewalk')); d = ImageDraw.Draw(im)
        for x in City.ROADS_X:                             # roads with yellow centre dashes
            d.rectangle([x - 4, 0, x + 4, City.MH], fill=_rgba('asphalt'))
            for y in range(0, City.MH, 8):
                d.line([(x, y), (x, y + 3)], fill=_rgba('lane'))
        for y in City.ROADS_Y:
            d.rectangle([0, y - 4, City.MW, y + 4], fill=_rgba('asphalt'))
            for x in range(0, City.MW, 8):
                d.line([(x, y), (x + 3, y)], fill=_rgba('lane'))
        for x in City.ROADS_X:                             # zebra crossings at junctions
            for y in City.ROADS_Y:
                for k in range(-3, 4, 2):
                    d.line([(x + k, y - 7), (x + k, y - 6)], fill=_rgba('white'))
        d.rectangle([0, 248, City.MW, 260], fill=_rgba('river'))   # a river through the middle
        for x in range(0, City.MW, 6):
            d.point((x + (x // 6) % 3, 254), fill=_rgba('white'))
        for x in City.ROADS_X:                             # bridges keep roads over the river
            d.rectangle([x - 5, 246, x + 5, 262], fill=_rgba('asphalt'), outline=_rgba('ink'))
        xs = [0] + City.ROADS_X + [City.MW]; ys = [0] + City.ROADS_Y + [City.MH]
        for i in range(len(xs) - 1):                       # city blocks: buildings, parks
            for j in range(len(ys) - 1):
                x0, x1 = xs[i] + 6, xs[i + 1] - 6; y0, y1 = ys[j] + 6, ys[j + 1] - 6
                if x1 - x0 < 8 or y1 - y0 < 8 or (y0 < 262 and y1 > 246):
                    continue
                if rnd.random() < 0.22:                    # park with trees and a path
                    d.rectangle([x0, y0, x1, y1], fill=_rgba('park'), outline=_rgba('ink'))
                    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=_rgba('sidewalk'), width=2)
                    for _ in range(8):
                        tx, ty = rnd.randrange(x0 + 3, x1 - 3), rnd.randrange(y0 + 3, y1 - 3)
                        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=_rgba('tree'), outline=_rgba('ink'))
                    continue
                bx = x0                                    # 1-2 buildings per block with roof details
                while bx < x1 - 6:
                    bw = min(x1 - bx, rnd.randrange(12, 22))
                    col = rnd.choice(['roof1', 'roof2', 'roof3', 'violet_l', 'orange_l'])
                    d.rectangle([bx, y0, bx + bw - 2, y1], fill=_rgba(col), outline=_rgba('ink'))
                    d.rectangle([bx + 1, y0 + 1, bx + bw - 3, y0 + 2], fill=_rgba('white'))         # roof edge highlight
                    for _ in range(rnd.randrange(1, 4)):  # AC units / vents
                        ax, ay = rnd.randrange(bx + 3, max(bx + 4, bx + bw - 6)), rnd.randrange(y0 + 6, max(y0 + 7, y1 - 5))
                        d.rectangle([ax, ay, ax + 3, ay + 3], fill=_rgba('metal'), outline=_rgba('ink'))
                    bx += bw
        for _ in range(26):                                # parked cars along kerbs
            x = rnd.choice(City.ROADS_X) + rnd.choice([-3, 3]); y = rnd.randrange(0, City.MH)
            if 244 < y < 264:
                continue
            d.rectangle([x - 1, y, x + 1, y + 4], fill=_rgba(rnd.choice(['bug', 'cyan', 'gold', 'white'])), outline=_rgba('ink'))
        return im

    @staticmethod
    def view(f, cx, cy, seed=3):
        """Draw the map with the camera centred on (cx, cy) in map grid units. Returns the top-left offset."""
        ox = int(clamp(cx - GW / 2, 0, City.MW - GW)); oy = int(clamp(cy - GH / 2, 0, City.MH - GH))
        f.g.alpha_composite(City.mapimg(seed).crop((ox, oy, ox + GW, oy + GH)))
        return ox, oy

    @staticmethod
    def car(f, x, y, heading, col='violet'):
        """Top-down car at screen grid (x, y); heading in radians (0 = up). Drawn as a rotated small sprite."""
        im = Image.new('RGBA', (6, 9), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 5, 8], fill=_rgba(col), outline=_rgba('ink'))
        d.rectangle([1, 2, 4, 3], fill=_rgba('screen')); d.rectangle([1, 6, 4, 7], fill=_rgba('screen'))
        d.point((2, 0), fill=_rgba('gold')); d.point((3, 0), fill=_rgba('gold'))
        im = im.rotate(-math.degrees(heading), expand=True, resample=Image.NEAREST)
        f.g.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

    @staticmethod
    def minimap(f, mx, my, px, py, R=110, seed=3):
        """Round minimap (full res) at (mx, my) showing the player at map position (px, py)."""
        full = City.mapimg(seed)
        def fn(d):
            img = d._image
            win = full.crop((int(px - 70), int(py - 70), int(px + 70), int(py + 70))).resize((2 * R, 2 * R), Image.NEAREST)   # wider area than the screen
            mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
            img.paste(win.convert('RGB'), (mx - R, my - R), mask)
            d.ellipse([mx - R, my - R, mx + R, my + R], outline=C['ink'], width=10)
            d.polygon([(mx, my - 16), (mx - 11, my + 12), (mx + 11, my + 12)], fill=C['orange'], outline=C['ink'])
        f.calls.append(fn)


def marker(f, x, y, t, col='gold'):
    """Pulsing mission marker (grid), like a beacon on the road."""
    r = 3 + (int(step(t) * 6) % 3)
    f.p.ellipse([x - r, y - r, x + r, y + r], outline=C['ink'], fill=C[col])
    f.p.line([(x, y - r - 8), (x, y - r - 2)], fill=C[col], width=2)


# ---------------- BLOCKY ISOMETRIC WORLD (blocky building-game genre) ----------------
def iso(ox, oy, i, j, k, a=6):
    """Map grid cell (i, j, height k) to screen grid coordinates (top corner of the cube)."""
    return ox + (i - j) * a, oy + (i + j) * a / 2 - k * a


def cube(f, ox, oy, i, j, k, col, a=6, stud=True):
    """One isometric block with lit top, mid and dark sides, ink edges, and a stud on top."""
    x, y = iso(ox, oy, i, j, k, a)
    top = [(x, y), (x + a, y + a / 2), (x, y + a), (x - a, y + a / 2)]
    left = [(x - a, y + a / 2), (x, y + a), (x, y + 2 * a), (x - a, y + 1.5 * a)]
    right = [(x + a, y + a / 2), (x, y + a), (x, y + 2 * a), (x + a, y + 1.5 * a)]
    base = C[col]
    shade = lambda m: tuple(int(c * m) for c in base)
    f.p.polygon(left, fill=shade(0.78), outline=C['ink'])
    f.p.polygon(right, fill=shade(0.6), outline=C['ink'])
    f.p.polygon(top, fill=base, outline=C['ink'])
    if stud:
        f.p.ellipse([x - 1.5, y + a / 2 - 1.5, x + 1.5, y + a / 2 + 0.5], fill=shade(1.15) if max(base) < 220 else base, outline=shade(0.6))


def baseplate(f, ox, oy, n=9, a=6, t=0.0):
    """Studded green baseplate (flat isometric diamond) on a light-blue sky."""
    f.p.rectangle([0, 0, GW, GH], fill=C['sky_blue'])
    for c_ in range(3):                                    # blocky clouds, kept above the text box
        cx = (c_ * 37 + t * 3) % 110 - 10; cy = 4 + c_ * 4
        f.p.rectangle([cx, cy, cx + 14, cy + 4], fill=C['white'], outline=C['ink'])
    for i in range(n):
        for j in range(n):
            x, y = iso(ox, oy, i, j, 0, a)
            top = [(x, y), (x + a, y + a / 2), (x, y + a), (x - a, y + a / 2)]
            f.p.polygon(top, fill=C['base'] if (i + j) % 2 else C['base_d'], outline=C['base_d'])
            f.p.point((x, y + a / 2), fill=C['white'])


def blocky_bot(f, ox, oy, i, j, k, t, a=6, body='violet', jump=0.0):
    """A blocky bot: violet body cube + white head cube with a screen face (iso)."""
    x, y = iso(ox, oy, i, j, k, a); y -= jump
    def box3(x, y, w, h, col):                            # simple iso box: front + side + top
        base = C[col]
        sh = lambda m: tuple(int(c * m) for c in base)
        f.p.polygon([(x - w, y), (x, y + w / 2), (x, y + w / 2 + h), (x - w, y + h)], fill=sh(0.8), outline=C['ink'])
        f.p.polygon([(x + w, y), (x, y + w / 2), (x, y + w / 2 + h), (x + w, y + h)], fill=sh(0.62), outline=C['ink'])
        f.p.polygon([(x, y - w / 2), (x + w, y), (x, y + w / 2), (x - w, y)], fill=base, outline=C['ink'])
    box3(x, y - 4, 4, 6, body)                            # body
    box3(x, y - 13, 5, 7, 'white')                         # head
    f.p.rectangle([x - 4, y - 11, x - 1, y - 7], fill=C['screen'])    # screen face on the left side
    if int(step(t) * 3) % 3:
        f.p.point((x - 3, y - 10), fill=C['eye']); f.p.point((x - 2, y - 10), fill=C['eye'])
    f.p.line([(x, y - 21), (x, y - 18)], fill=C['ink']); f.p.point((x, y - 22), fill=C['orange'])   # antenna


# ---------------- FIGHTING ARENA (versus fighter genre) ----------------
@lru_cache(maxsize=2)
def arena_bg(seed=4):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (GW, GH), _rgba('dusk1')); d = ImageDraw.Draw(im)
    for y in range(0, 110):                               # dusk sky in three bands with dither lines
        band = 'dusk1' if y < 40 else ('dusk2' if y < 75 else 'dusk3')
        d.line([(0, y), (GW, y)], fill=_rgba(band))
    for yb in (40, 75):
        for x in range(0, GW, 2):
            d.point((x, yb), fill=_rgba('dusk1' if yb == 40 else 'dusk2'))
    d.ellipse([34, 66, 56, 88], fill=_rgba('sun'))        # setting sun
    for x0 in range(0, GW, 8):                            # skyline silhouettes with lit windows
        h = rnd.randrange(10, 30)
        d.rectangle([x0, 96 - h, x0 + 7, 96], fill=_rgba('crowd'))
        for _ in range(3):
            wx, wy = x0 + rnd.randrange(1, 6), rnd.randrange(96 - h + 2, 94)
            d.point((wx, wy), fill=_rgba('gold'))
    d.rectangle([0, 96, GW, 112], fill=_rgba('crowd'))   # crowd band behind the rail
    d.rectangle([0, 110, GW, 113], fill=_rgba('wood_d'), outline=_rgba('ink'))   # rail
    for y in range(113, GH):                              # wooden stage floor with perspective lines
        d.line([(0, y), (GW, y)], fill=_rgba('wood' if (y // 4) % 2 else 'wood_d'))
    for x in range(-40, GW + 40, 12):
        d.line([(GW / 2 + (x - GW / 2) * 0.4, 113), (x, GH)], fill=_rgba('wood_d'))
    return im


def arena(f, t):
    """Stage background + a bobbing crowd."""
    f.g.alpha_composite(arena_bg())
    for k in range(22):                                   # crowd heads bob to the beat
        x = 2 + k * 4; y = 100 + (1 if (int(step(t) * 4) + k) % 2 else 0)
        f.p.rectangle([x, y, x + 2, y + 2], fill=C['dusk2' if k % 3 else 'violet'])


def fighter(f, x, y, t, body='violet', core='orange', flip=False, pose='idle', k=3):
    """Big fighter bot (k x scale). pose: idle | punch | hit | win."""
    art = bot_art('stand', happy=(pose == 'win'), arms_up=(pose in ('punch', 'win')), blink=(pose == 'hit'))
    bob = 0 if pose != 'idle' else (1 if int(step(t) * 3) % 2 else 0)
    im = sprite_img(tuple(art), body=body, core=core, flip=flip, k=k)
    f.g.alpha_composite(im, (int(x), int(y) + bob))


def spark(f, x, y, p):
    """Hit spark: a star burst (grid)."""
    if not 0 <= p < 1:
        return
    r = 3 + 7 * p
    for a in range(8):
        ang = a / 8 * 6.28
        f.p.line([(x, y), (x + math.cos(ang) * r, y + math.sin(ang) * r)], fill=C['gold' if a % 2 else 'white'], width=2)
