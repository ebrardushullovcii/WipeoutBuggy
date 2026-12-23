"""Paints the three pictures the chest carries: its escape plan, its sunscreen and its shorts. python maps.py   Needs Pillow."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
def font(px): return ImageFont.truetype(FONT, px)
def middle(d, x, y, t, px, col): d.text((x, y), t, font=font(px), fill=col, anchor='mm')

def escape():
    W, H = 768, 560; im = Image.new('RGB', (W, H), '#f1dcae'); d = ImageDraw.Draw(im); rng = random.Random(3)
    for _ in range(60): x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(10, 60); d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(('#efd8a6', '#f4e2b9', '#ecd3a0')))
    im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im); d.rectangle((10, 10, W - 11, H - 11), outline='#7a4a22', width=8); middle(d, W / 2, 72, 'ESCAPE PLAN', 78, '#b5161d')
    # step 1: legs. step 2: the island
    x, y = 120, 330; d.rounded_rectangle((x - 62, y - 50, x + 62, y + 30), 14, fill='#ffb21e', outline='#17335a', width=9); d.line((x - 60, y - 12, x + 60, y - 12), fill='#17335a', width=8)
    for s in (-1, 1): d.line((x + s * 28, y + 32, x + s * 34, y + 82, x + s * 34 + 24, y + 84), fill='#17335a', width=11, joint='curve')
    P = [(210 + 330 * t, 330 + 74 * math.sin(t * 9.5) - 34 * t) for t in [i / 15 for i in range(16)]]
    for a, b in list(zip(P, P[1:]))[::2]: d.line((*a, *b), fill='#b5161d', width=11)
    d.ellipse((548, 310, 726, 380), fill='#e0ac5c', outline='#7a4a22', width=6); d.line((650, 340, 640, 270, 652, 210), fill='#7a4a22', width=15, joint='curve')
    for a in (-160, -120, -60, -20, 25, 155): d.line((652, 208, 652 + 70 * math.cos(math.radians(a)), 208 + 46 * math.sin(math.radians(a)) + 10), fill='#3da34d', width=15)
    for s in (-1, 1): d.line((590 - 22 * s, 318, 590 + 22 * s, 362), fill='#b5161d', width=13)
    middle(d, 158, 470, '1. GROW LEGS', 30, '#17335a'); middle(d, 392, 470, '2. RUN', 30, '#17335a'); middle(d, 620, 470, '3. RETIRE', 30, '#17335a'); im.save(OUT + '/escape.png', optimize=True)

def sunscreen():
    im = Image.new('RGB', (320, 320), '#fff8ea'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 320, 86), fill='#ff7a22'); middle(d, 160, 44, 'SUNSCREEN', 42, '#fff8ea'); middle(d, 160, 172, 'SPF 1', 92, '#17335a'); middle(d, 160, 268, 'NOT FOR KNEES', 30, '#ef4236'); im.save(OUT + '/sunscreen.png', optimize=True)

def shorts():
    im = Image.new('RGB', (512, 384), '#12a7b5'); d = ImageDraw.Draw(im)
    for j in range(6):
        for i in range(8):
            x, y, r = 34 + i * 66 + 33 * (j % 2), 40 + j * 64, 12
            d.ellipse((x - 2 * r, y - r, x, y + r), fill='#ff5a4a'); d.ellipse((x, y - r, x + 2 * r, y + r), fill='#ff5a4a'); d.polygon([(x - 1.86 * r, y + r * .5), (x + 1.86 * r, y + r * .5), (x, y + 2.5 * r)], fill='#ff5a4a')
    im.save(OUT + '/shorts.png', optimize=True)
os.makedirs(OUT, exist_ok=True); escape(); sunscreen(); shorts()
