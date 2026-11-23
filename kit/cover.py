"""Reel cover (1080x1920) from a rendered still: blurs + dims the frame, adds a big title + channel icon.
Tip: pick a still with no text on it (e.g. just before the first text card) for the cleanest cover.
Instagram's profile grid crops covers to the centre 3:4 (1080x1440), so the title stays inside y 300-1600.

usage: python cover.py still.jpg "Title line one|line two" channel_id out.jpg [--kit ..] [--accent-word Softmax]
"""
import json, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
ap = argparse.ArgumentParser()
ap.add_argument('still'); ap.add_argument('title'); ap.add_argument('channel'); ap.add_argument('out')
ap.add_argument('--kit', default='.'); ap.add_argument('--accent-word', default='')
a = ap.parse_args()
CH = json.load(open(f'{a.kit}/channels.json'))[a.channel]
W, H = 1080, 1920
im = Image.open(a.still).convert('RGB').resize((W, H))
im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(16))).enhance(0.40).convert('RGBA')   # soft background: no competing text
d = ImageDraw.Draw(im)
deva = any('ऀ' <= ch <= 'ॿ' for ch in a.title)
F = f'{a.kit}/kit/fonts/'
def load(name, size): return ImageFont.truetype(F + name, size)
acc = tuple(int(CH['accent'][i:i + 2], 16) for i in (1, 3, 5))
lines = a.title.split('|')
isd = lambda ch: '\u0900' <= ch <= '\u097F'
def fonts(size): return load('NotoSansDevanagari-Bold.ttf', size), load('Inter-Bold.otf', size)
def runs(word):  # split into (text, is_devanagari) runs so punctuation uses Inter
    out = []
    for ch in word:
        k = isd(ch)
        if out and out[-1][1] == k: out[-1][0] += ch
        else: out.append([ch, k])
    return out
def width(text, fd, fl): return sum(d.textlength(r, font=fd if k else fl) for r, k in runs(text))
size = 120; fd, fl = fonts(size)
while any(width(l, fd, fl) > W - 140 for l in lines) and size > 60:
    size -= 6; fd, fl = fonts(size)
lh = int(size * 1.25); y = 960 - lh * len(lines) // 2
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
for l in lines:
    x = (W - width(l, fd, fl)) / 2
    for word in l.split(' '):
        col = acc if a.accent_word and a.accent_word.lower() in word.lower() else (255, 255, 255)
        for r, k in runs(word):
            f = fd if k else fl
            if col == acc: gd.text((x, y), r, font=f, fill=acc + (255,))
            d.text((x, y), r, font=f, fill=col + (255,)); x += d.textlength(r, font=f)
        x += d.textlength(' ', font=fl)
    y += lh
im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(18)))
iy = 960 - lh * len(lines) // 2 - 260          # icon sits above the title, inside the grid-safe area
icon = Image.open(f"{a.kit}/{CH['icon']}").convert('RGBA').resize((180, 180), Image.LANCZOS)
ring = Image.new('RGBA', (192, 192), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, 191, 191), outline=acc + (255,), width=5)
im.alpha_composite(icon, (W // 2 - 90, iy)); im.alpha_composite(ring, (W // 2 - 96, iy - 6))
im.convert('RGB').save(a.out, quality=92)
print('wrote', a.out)
