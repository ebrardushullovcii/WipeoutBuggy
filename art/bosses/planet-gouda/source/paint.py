"""Flat artwork for Planet Gouda: fur strokes, the spacesuit, the badge, cheese and the signs. Needs Pillow and NumPy. python paint.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, random
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
NAVY, CREAM, ORANGE, TEAL, GOLD, WHITE = '#1b3354', '#fff0d2', '#ff7a1a', '#10aeb0', '#ffae1f', '#f6f4ee'
font = lambda n: ImageFont.truetype(FONT, n)
def save(im, n): im.save(os.path.join(OUT, n + '.png')); print(n, im.size)


def fur(n=1024):
    """Tufts of three short strokes, hanging down. Repeats on all sides. Alpha says how strong, dark and light tufts alternate."""
    r = random.Random(4); im = Image.new('RGBA', (n, n), (90, 110, 160, 0)); step = n / 7
    for j in range(7):
        for i in range(7):
            cx = (i + (.5 if j % 2 else 0) + r.uniform(-.22, .22)) * step; cy = (j + r.uniform(-.2, .2)) * step; k = r.uniform(.8, 1.2); light = r.random() < .42; col = (222, 232, 250) if light else (70, 84, 128); tilt = r.uniform(-.25, .25)
            for ox in (-n, 0, n):
                for oy in (-n, 0, n):
                    d = ImageDraw.Draw(im)
                    for q, (dx, ln) in enumerate(((-.2, .5), (0, .72), (.2, .46))):
                        L = ln * step * k; x, y = cx + ox + dx * step, cy + oy + abs(dx) * step * .5
                        if x < -step or x > n + step or y < -step * 1.4 or y > n + step: continue
                        pts = []; back = []
                        for t in range(9):
                            t /= 8; w = step * .052 * sin(pi * min(1, .12 + t * .88)) ** .8; px = x + (dx * .9 + tilt) * L * t * t; py = y + L * t; pts.append((px - w, py)); back.append((px + w, py))
                        d.polygon(pts + back[::-1], fill=col + (150 if light else 175,))
    save(im.filter(ImageFilter.GaussianBlur(1)), 'fur')


def suit(w=4096, h=1024):
    """Laid round the vest: u from her right front edge round the back to the left one, v from the hem up. Orange stripes, seams, stitches, patches."""
    im = Image.new('RGB', (w, h), WHITE); d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(16):      # quilted panels with a little shade of their own
        for j in range(4):
            c = 246 - r.randrange(10); d.rectangle((i * w / 16, j * h / 4, (i + 1) * w / 16, (j + 1) * h / 4), fill=(c, c - 1, c - 6))
    for i in range(17): x = i * w / 16; d.line((x, 0, x, h), fill='#c9ccd3', width=9); [d.line((x + s * 14, y, x + s * 14, y + 16), fill='#aeb4c0', width=5) for s in (-1, 1) for y in range(6, h, 30)]
    for j in range(1, 4): y = j * h / 4; d.line((0, y, w, y), fill='#c9ccd3', width=9); [d.line((x, y + s * 14, x + 16, y + s * 14), fill='#aeb4c0', width=5) for s in (-1, 1) for x in range(6, w, 30)]
    for y0, y1 in ((h * .80, h * .885), (h * .915, h * .945)): d.rectangle((0, y0, w, y1), fill=ORANGE); d.line((0, y0, w, y0), fill='#c9510a', width=6); d.line((0, y1, w, y1), fill='#c9510a', width=6)      # near the hem
    d.rectangle((0, h * .055, w, h * .125), fill=ORANGE); d.line((0, h * .125, w, h * .125), fill='#c9510a', width=6)
    for x in (w * .27, w * .73):      # down the flanks
        for a, b in ((-64, -22), (22, 64)): d.rectangle((x + a, h * .125, x + b, h * .80), fill=ORANGE)
    f = font(66)
    for x, t, c in ((w * .335, 'ONE SIZE', NAVY), (w * .335, '', NAVY)): d.text((x, h * .42), t, font=f, fill=c)
    d.text((w * .335, h * .50), 'FITS ALL', font=f, fill=NAVY); d.line((w * .33, h * .555, w * .447, h * .49), fill='#e0341c', width=16); d.line((w * .33, h * .49, w * .447, h * .555), fill='#e0341c', width=16)
    for x, y, c, a in ((w * .60, h * .34, TEAL, .2), (w * .17, h * .62, GOLD, -.3), (w * .84, h * .58, TEAL, .1)):      # patches somebody sewed on
        s = 92; q = [(x + s * cos(a + pi / 4 + k * pi / 2) * 1.2, y + s * sin(a + pi / 4 + k * pi / 2)) for k in range(4)]; d.polygon(q, fill=c); [d.line((q[k][0] + (q[k - 1][0] - q[k][0]) * t / 8 - 9, q[k][1] + (q[k - 1][1] - q[k][1]) * t / 8 - 9, q[k][0] + (q[k - 1][0] - q[k][0]) * t / 8 + 9, q[k][1] + (q[k - 1][1] - q[k][1]) * t / 8 + 9), fill=NAVY, width=7) for k in range(4) for t in range(1, 8)]
    save(im, 'suit')


def badge(n=1024):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    d.ellipse((8, 8, n - 8, n - 8), fill=GOLD); d.ellipse((44, 44, n - 44, n - 44), fill=NAVY); d.ellipse((190, 190, n - 190, n - 190), fill='#0d1b33', outline=GOLD, width=12)
    r = random.Random(2)
    for _ in range(26):
        a, q = r.uniform(0, tau), r.uniform(0, 280); x, y = c + cos(a) * q, c + sin(a) * q; s = r.choice((4, 6, 9)); d.ellipse((x - s, y - s, x + s, y + s), fill=CREAM)
    d.pieslice((c - 215, c - 200, c + 215, c + 230), 25, 335, fill='#ffd34a', outline='#c98411', width=12)      # the moon with a bite out of it
    for x, y, s in ((-90, -80, 44), (-20, 70, 54), (-130, 60, 28), (20, -110, 26), (-40, -10, 22)): d.ellipse((c + x - s, c + y - s, c + x + s, c + y + s), fill='#e09a1c')
    d.line((c - 300, c + 190, c + 60, c + 20, c + 290, c - 210), fill=ORANGE, width=26, joint='curve'); d.polygon([(c + 330, c - 262), (c + 214, c - 220), (c + 290, c - 130)], fill=WHITE)
    def arc(txt, rad, mid, size, flip):
        f = font(size); L = [f.getlength(t) * 1.06 for t in txt]; tot = sum(L); a = -tot / 2
        for t, l in zip(txt, L):
            e = (a + l / 2) / rad; a += l; g = Image.new('RGBA', (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(g).text((130, 130), t, font=f, fill=CREAM, anchor='mm')
            th = mid + (e if not flip else -e); x, y = c + sin(th) * rad, c - cos(th) * rad; g = g.rotate(-degrees(th) + (180 if flip else 0), resample=Image.BICUBIC); im.alpha_composite(g, (int(x - 130), int(y - 130)))
    arc('CHEESE 1', 392, 0, 140, False); arc('BRING SNACKS', 392, pi, 84, True); save(im, 'badge')


def cheese(n=1024):
    """Repeats. Yellow with darker holes and a few shiny drops."""
    r = random.Random(8); im = Image.new('RGB', (n, n), '#ffc83a'); d = ImageDraw.Draw(im); spots = []
    while len(spots) < 26:
        x, y, s = r.uniform(0, n), r.uniform(0, n), r.choice((22, 30, 44, 62, 84))
        if all(min(abs(x - a), n - abs(x - a)) ** 2 + min(abs(y - b), n - abs(y - b)) ** 2 > (s + t + 26) ** 2 for a, b, t in spots): spots.append((x, y, s))
    for x, y, s in spots:
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): X, Y = x + ox, y + oy; d.ellipse((X - s * 1.12, Y - s * 1.12, X + s * 1.12, Y + s * 1.12), fill='#ffe07a'); d.ellipse((X - s, Y - s, X + s, Y + s), fill='#dd9018'); d.ellipse((X - s * .86, Y - s * .7, X + s * .86, Y + s * .95), fill='#ee a426'.replace(' ', ''))
    save(im, 'cheese')


def flag():
    w, h = 768, 512; im = Image.new('RGB', (w, h), ORANGE); d = ImageDraw.Draw(im); d.rectangle((22, 22, w - 22, h - 22), outline=CREAM, width=14); f = font(150); d.text((w / 2, h * .33), 'MINE', font=f, fill=CREAM, anchor='mm', stroke_width=8, stroke_fill=NAVY); d.text((w / 2, h * .7), 'ALL OF IT', font=font(88), fill=NAVY, anchor='mm'); save(im, 'flag')


def label():
    """The round label on the cheese wheel."""
    n = 768; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; d.ellipse((6, 6, n - 6, n - 6), fill='#c8261c'); d.ellipse((34, 34, n - 34, n - 34), outline=GOLD, width=14); d.text((c, c - 95), 'MOON', font=font(150), fill=CREAM, anchor='mm'); d.text((c, c + 40), 'OLD', font=font(120), fill=GOLD, anchor='mm'); d.text((c, c + 160), '4.5 BILLION YEARS', font=font(48), fill=CREAM, anchor='mm'); save(im, 'label')


def gauge():
    """The gauge on her backpack: how hungry."""
    n = 512; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; d.ellipse((4, 4, n - 4, n - 4), fill=NAVY); d.ellipse((26, 26, n - 26, n - 26), fill=CREAM)
    for a0, a1, k in ((150, 230, TEAL), (230, 310, GOLD), (310, 390, '#e0341c')): d.arc((58, 58, n - 58, n - 58), a0, a1, fill=k, width=44)
    f = font(50); d.text((c, c + 74), 'HUNGRY', font=f, fill=NAVY, anchor='mm'); d.text((c, c + 130), 'ALWAYS', font=font(38), fill='#e0341c', anchor='mm'); a = radians(20); d.line((c, c, c + cos(a) * 165, c + sin(a) * 165), fill=NAVY, width=18); d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=NAVY); save(im, 'gauge')


def meter():
    """The window of the parking meter."""
    w, h = 512, 384; im = Image.new('RGBA', (w, h), CREAM); d = ImageDraw.Draw(im); d.rectangle((0, 0, w - 1, h - 1), outline=NAVY, width=18); d.text((w / 2, 100), 'EXPIRED', font=font(88), fill='#e0341c', anchor='mm'); d.rectangle((60, 165, w - 60, 178), fill=NAVY); d.text((w / 2, 232), 'IN 1969', font=font(66), fill=NAVY, anchor='mm'); d.text((w / 2, 316), '1 COIN = 1 ORBIT', font=font(35), fill=TEAL, anchor='mm'); save(im, 'meter')
def popcorn():
    """Goes round the bucket once: stripes with a sign on two sides."""
    w, h = 1024, 512; im = Image.new('RGB', (w, h), CREAM); d = ImageDraw.Draw(im)
    for i in range(8): d.rectangle((i * 128, 0, i * 128 + 63, h), fill='#e0341c')
    d.rectangle((0, 0, w, 26), fill=GOLD); d.rectangle((0, h - 26, w, h), fill=GOLD)
    for x in (256, 768): d.ellipse((x - 165, 130, x + 165, 400), fill=NAVY, outline=GOLD, width=14); d.text((x, 235), 'MOON', font=font(74), fill=CREAM, anchor='mm'); d.text((x, 312), 'CORN', font=font(74), fill=GOLD, anchor='mm')
    save(im, 'popcorn')
def solar():
    w, h = 512, 256; im = Image.new('RGB', (w, h), '#1d4fa3'); d = ImageDraw.Draw(im)
    for i in range(6):
        for j in range(3): x, y = i * w / 6, j * h / 3; d.rectangle((x + 5, y + 5, x + w / 6 - 5, y + h / 3 - 5), fill=('#2f6fd0', '#2763be', '#3a80dd')[(i * 2 + j) % 3]); d.polygon([(x + 8, y + h / 3 - 8), (x + 8, y + 40), (x + 50, y + 8), (x + 70, y + 8)], fill='#5b9bea')
    d.rectangle((0, 0, w - 1, h - 1), outline='#dfe6ee', width=8); save(im, 'solar')
def board():
    w, h = 256, 768; im = Image.new('RGB', (w, h), CREAM); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h), fill=ORANGE); d.rectangle((70, 0, w - 70, h), fill=CREAM); d.rectangle((108, 0, w - 108, h), fill=TEAL); [d.polygon([(0, y), (w, y - 90), (w, y - 50), (0, y + 40)], fill=NAVY) for y in (250, 340)]
    d.ellipse((44, 430, w - 44, 598), fill=GOLD, outline=NAVY, width=10); d.text((w / 2, 512), 'OOPS', font=font(48), fill=NAVY, anchor='mm'); save(im, 'board')


for f in (fur, suit, badge, cheese, flag, label, gauge, meter, popcorn, solar, board): f()
