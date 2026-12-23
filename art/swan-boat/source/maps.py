"""Draws the swan's lettering with Pillow and the game's own font. The PNGs are committed, so only needed for new art."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True); F = os.path.join(H, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
CREAM, CORAL, YEL, NAVY, TEAL, WHITE, RED = '#fff3dc', '#ff5a3c', '#ffb21f', '#14233b', '#0f8f88', '#fffaf0', '#d8301c'; SS = 2


def new(w, h, bg=(0, 0, 0, 0)): im = Image.new('RGBA', (w * SS, h * SS), bg); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, c, turn=0):
    """Text stretched to fill a box."""
    ft = ImageFont.truetype(F, 300); l, t, r, b = ft.getbbox(s); q = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if turn: q = q.rotate(turn, Image.BICUBIC, True)
    im.alpha_composite(q, (int((x0 + x1 - q.width) / 2), int((y0 + y1 - q.height) / 2)))


def worn(im, seed, n=60, k=1.0):
    """Scratches away bits of the paint, so it looks like a rental."""
    ran = random.Random(seed); a = im.getchannel('A'); d = ImageDraw.Draw(a)
    for _ in range(n):
        x, y, r = ran.uniform(0, im.width), ran.uniform(0, im.height), ran.uniform(2, 11) * SS * k
        d.polygon([(x + math.cos(t) * r * ran.uniform(.35, 1), y + math.sin(t) * r * ran.uniform(.35, 1)) for t in [i * math.tau / 8 for i in range(8)]], 0)
    for _ in range(n // 6): x, y, t, l = ran.uniform(0, im.width), ran.uniform(0, im.height), ran.uniform(-.4, .4), ran.uniform(20, 90) * SS * k; d.line([(x, y), (x + math.cos(t) * l, y + math.sin(t) * l)], 0, int(1.6 * SS))
    im.putalpha(a); return im


def notaduck(): im, d = new(1600, 270); fit(im, (10, 14, 1590, 256), 'NOT A DUCK', CREAM); save(worn(im, 3, 70), 'notaduck')


def returnby():
    im, d = new(520, 400); d.rounded_rectangle([0, 0, 520 * SS - 1, 400 * SS - 1], 44 * SS, NAVY); d.rounded_rectangle([12 * SS, 12 * SS, 508 * SS, 388 * SS], 34 * SS, YEL)
    fit(im, (50, 42, 470, 128), 'RETURN BY', NAVY); fit(im, (50, 156, 470, 352), '5 PM', RED); save(worn(im, 5, 26, .8), 'returnby')


def due():
    """The board behind the tail. Planks, a painted edge, and a date that has been a while."""
    im, d = new(1200, 720, CREAM); ran = random.Random(9)
    for i in range(4):
        y = i * 180; d.rectangle([0, y * SS, 1200 * SS, (y + 180) * SS], ['#fbeccb', '#f6e3bd', '#fdf0d3', '#f4dfb6'][i])
        for _ in range(26): x, yy, l = ran.uniform(0, 1200), y + ran.uniform(12, 168), ran.uniform(60, 340); d.line([(x * SS, yy * SS), ((x + l) * SS, (yy + ran.uniform(-5, 5)) * SS)], '#e6cd9c', 2 * SS)
        d.line([(0, y * SS), (1200 * SS, y * SS)], '#a97f4b', 7 * SS)
    d.rounded_rectangle([20 * SS, 20 * SS, 1180 * SS, 700 * SS], 50 * SS, None, CORAL, 16 * SS)
    fit(im, (110, 78, 1090, 268), 'DUE BACK', NAVY); fit(im, (110, 312, 1090, 640), '1987', RED); save(im, 'due')


def norefunds(): im, d = new(1100, 170); fit(im, (8, 10, 1092, 160), 'NO REFUNDS', CREAM); save(worn(im, 8, 34, .8), 'norefunds')


def feed():
    im, d = new(700, 300); d.rounded_rectangle([0, 0, 700 * SS - 1, 300 * SS - 1], 36 * SS, RED); d.rounded_rectangle([12 * SS, 12 * SS, 688 * SS, 288 * SS], 28 * SS, CREAM)
    fit(im, (48, 40, 652, 132), 'DO NOT FEED', RED); fit(im, (48, 164, 652, 256), 'THE DRIVER', NAVY); save(im, 'feed')


def timer():
    """An egg timer that gave up. Nearly all of the dial is red."""
    im, d = new(512, 512); c = 256 * SS; e = lambda r, k: d.ellipse([c - r * SS, c - r * SS, c + r * SS, c + r * SS], k); e(255, NAVY); e(240, CREAM); d.pieslice([c - 222 * SS, c - 222 * SS, c + 222 * SS, c + 222 * SS], -62, 250, CORAL); e(128, CREAM)
    for i in range(36): t = math.radians(i * 10); r = 200 if i % 3 else 178; d.line([(c + math.cos(t) * r * SS, c + math.sin(t) * r * SS), (c + math.cos(t) * 224 * SS, c + math.sin(t) * 224 * SS)], NAVY, (4 if i % 3 else 9) * SS)
    fit(im, (150, 268, 362, 318), 'OVERDUE', RED); t = math.radians(232); d.line([(c, c), (c + math.cos(t) * 196 * SS, c + math.sin(t) * 196 * SS)], NAVY, 17 * SS); e(26, NAVY); e(11, YEL); save(im, 'timer')


def sidewall():
    """The little wheels say what they do."""
    im, d = new(512, 512); ft = ImageFont.truetype(F, 50 * SS); W = im.width / 2; r = 208 * SS
    for k in range(3):
        a = math.tau * k / 3; s = 'SQUEAK'; w = [ft.getlength(ch) / r for ch in s]; a -= sum(w) / 2
        for ch, q in zip(s, w):
            a += q / 2; t = Image.new('RGBA', (120 * SS,) * 2, (0, 0, 0, 0)); ImageDraw.Draw(t).text((60 * SS, 60 * SS), ch, CREAM, ft, anchor='mm'); t = t.rotate(-math.degrees(a), Image.BICUBIC); im.alpha_composite(t, (int(W + r * math.sin(a) - 60 * SS), int(W - r * math.cos(a) - 60 * SS))); a += q / 2
    save(im, 'sidewall')




def number(): im, d = new(460, 400); fit(im, (10, 10, 450, 390), '13', TEAL); save(worn(im, 12, 22), 'number')


def plumes():
    """Feathers drawn on by hand, by somebody who was paid per boat."""
    im, d = new(1200, 720); ran = random.Random(21)
    for j in range(4):
        n = 7 - j % 2
        for i in range(n):
            x, y = 600 + (i - (n - 1) / 2) * 168, 130 + j * 150; w, h = 62 + ran.uniform(-6, 6), 74 + ran.uniform(-8, 8); q = [(x + math.sin(t) * w, y + math.cos(t) * h) for t in [math.radians(a) for a in range(-104, 105, 8)]]; k = len(q)
            if (abs(x - 600) / 640) ** 2 + ((y - 360) / 400) ** 2 > 1: continue
            for a in range(k - 1): r = (3 + 8 * math.sin(math.pi * (a + .5) / k)) * SS; d.line([(q[a][0] * SS, q[a][1] * SS), (q[a + 1][0] * SS, q[a + 1][1] * SS)], '#e9c897', int(r)); d.ellipse([q[a][0] * SS - r / 2, q[a][1] * SS - r / 2, q[a][0] * SS + r / 2, q[a][1] * SS + r / 2], '#e9c897')
            d.line([(x * SS, (y - 30) * SS), (x * SS, (y + 34) * SS)], '#e9c897', 6 * SS)
    save(worn(im, 6, 50), 'plumes')


for f in (plumes, number, notaduck, returnby, due, norefunds, feed, timer, sidewall): f()
ims = [Image.open(O + n + '.png').convert('RGBA') for n in ('notaduck', 'due', 'returnby', 'norefunds', 'feed', 'timer', 'sidewall')]
if os.environ.get('SHEET'):
    q = Image.new('RGBA', (1640, 1500), '#5a8a88'); x = y = m = 0
    for i in ims:
        if x + i.width > 1640: x, y, m = 0, y + m + 10, 0
        q.alpha_composite(i, (x, y)); x += i.width + 10; m = max(m, i.height)
    q.convert('RGB').save(os.environ['SHEET'])
