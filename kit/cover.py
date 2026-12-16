"""Reel cover (1080x1920) from a rendered still: blurs + dims the frame, adds a big title + channel icon.
Tip: pick a still with no text on it (e.g. just before the first text card) for the cleanest cover.
Instagram's profile grid crops covers to the centre 3:4 (1080x1440), so the title stays inside y 300-1600.

usage: python cover.py still.jpg "Title line one|line two" channel_id out.jpg [--kit ..] [--accent-word Softmax] [--size 1080x1920|1280x720]
       --size 1280x720 makes a YouTube thumbnail (keep it to 2-4 big words; the duration badge sits bottom-right)
"""
import json, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
ap = argparse.ArgumentParser()
ap.add_argument('still'); ap.add_argument('title'); ap.add_argument('channel'); ap.add_argument('out')
ap.add_argument('--kit', default='.'); ap.add_argument('--accent-word', default=''); ap.add_argument('--size', default='1080x1920')
ap.add_argument('--blur', type=float, default=None)    # real photos/footage: 0-3 keeps the moment visible
ap.add_argument('--dim', type=float, default=None)     # brightness factor 0-1 (default 0.40 vertical)
ap.add_argument('--accent2', action='store_true')      # use the channel's light accent (matches accent_color: accent2)
ap.add_argument('--font', default='Inter-Bold.otf')    # any file in kit/fonts (woff2 works), e.g. caveat-latin-700-normal.woff2
ap.add_argument('--ink', action='store_true')          # dark text on a soft light band: bright, airy photos (matches spec.text_dark)
a = ap.parse_args()
CH = json.load(open(f'{a.kit}/channels.json'))[a.channel]
W, H = map(int, a.size.split('x')); VERT = H > W
im = Image.open(a.still).convert('RGB').resize((W, H))
bl = a.blur if a.blur is not None else (16 if VERT else 6); dm = a.dim if a.dim is not None else (0.40 if VERT else 0.55)
im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(bl)) if bl > 0 else im).enhance(dm).convert('RGBA')   # soft background: no competing text
d = ImageDraw.Draw(im)
deva = any('ऀ' <= ch <= 'ॿ' for ch in a.title)
F = f'{a.kit}/kit/fonts/'
def load(name, size): return ImageFont.truetype(F + name, size)
ac = CH.get('accent2') if a.accent2 and CH.get('accent2') else CH['accent']   # light accent when asked
acc = tuple(int(ac[i:i + 2], 16) for i in (1, 3, 5))
lines = a.title.split('|')
isd = lambda ch: '\u0900' <= ch <= '\u097F'
def fonts(size): return load('NotoSansDevanagari-Bold.ttf', size), load(a.font, size)
def runs(word):  # split into (text, is_devanagari) runs so punctuation uses Inter
    out = []
    for ch in word:
        k = isd(ch)
        if out and out[-1][1] == k: out[-1][0] += ch
        else: out.append([ch, k])
    return out
def width(text, fd, fl): return sum(d.textlength(r, font=fd if k else fl) for r, k in runs(text))
size = 120 if VERT else 118; fd, fl = fonts(size)
while any(width(l, fd, fl) > W - (140 if VERT else 200) for l in lines) and size > 50:
    size -= 6; fd, fl = fonts(size)
lh = int(size * 1.25); y = (960 if VERT else H // 2 + 50) - lh * len(lines) // 2
ink = (26, 20, 32) if a.ink else (255, 255, 255)                     # text colour
if a.ink:                                                            # soft white band behind the title, faded at the edges
    band = Image.new('L', (1, H), 0); cy, hh = y + lh * len(lines) // 2, lh * len(lines) // 2 + 160
    for yy in range(max(0, cy - hh), min(H, cy + hh)): band.putpixel((0, yy), int(150 * max(0, 1 - abs(yy - cy) / hh) ** 0.6))
    im = Image.composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), im, band.resize((W, H)))
    d = ImageDraw.Draw(im)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
for l in lines:
    x = (W - width(l, fd, fl)) / 2
    for word in l.split(' '):
        col = acc if a.accent_word and a.accent_word.lower() in word.lower() else ink
        for r, k in runs(word):
            f = fd if k else fl
            if col == acc: gd.text((x, y), r, font=f, fill=acc + (255,))
            d.text((x, y), r, font=f, fill=col + (255,)); x += d.textlength(r, font=f)
        x += d.textlength(' ', font=fl)
    y += lh
im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(18)))
S = 180 if VERT else 120
iy = (960 if VERT else H // 2 + 50) - lh * len(lines) // 2 - S - (80 if VERT else 40)   # icon sits above the title
icon = Image.open(f"{a.kit}/{CH['icon']}").convert('RGBA').resize((S, S), Image.LANCZOS)
ring = Image.new('RGBA', (S + 12, S + 12), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, S + 11, S + 11), outline=acc + (255,), width=5)
im.alpha_composite(icon, (W // 2 - S // 2, iy)); im.alpha_composite(ring, (W // 2 - S // 2 - 6, iy - 6))
im.convert('RGB').save(a.out, quality=92)
print('wrote', a.out)
