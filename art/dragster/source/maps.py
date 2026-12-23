"""Draws the dragster's decals. Plain Python with Pillow and the game's own font. The PNGs are committed, so only needed for new art."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True); FONT = H + '/../../screens/fonts/BowlbyOne-Regular.ttf'
PINK, HOT, DEEP, CREAM, YEL, INK, TEAL = '#ff2d8d', '#ff5aa8', '#b3125e', '#fff0d2', '#ffb21f', '#17131d', '#17b8a6'
SS = 2


def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def word(s, c, stroke=0, sc=None):
    ft = ImageFont.truetype(FONT, 400); l, t, r, b = ft.getbbox(s, stroke_width=stroke); q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke, stroke_fill=sc); return q


def fit(im, box, s, c, stroke=0, sc=None, slant=0):
    """Text stretched to fill a box."""
    q = word(s, c, stroke, sc)
    if slant: k = abs(slant) * q.height; q = q.transform((int(q.width + k), q.height), Image.AFFINE, (1, slant, -k if slant > 0 else 0, 0, 1, 0), Image.BICUBIC)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS); im.alpha_composite(q, (x0, y0))


def cat(P, n=14, closed=True):
    out = []; L = len(P)
    for i in range(L if closed else L - 1):
        a, b, c, d = [P[j % L] if closed else P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out


def ring_text(im, s, r, c, size, start, up=True):
    """Text on a circle. up=False reads the right way round along the bottom."""
    ft = ImageFont.truetype(FONT, int(size * SS)); a = start; W = im.width / 2; cy = im.height / 2
    for ch in s:
        w = ft.getlength(ch); st = w / 2 / (r * SS); a += st if up else -st
        q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm')
        q = q.rotate(-math.degrees(a) + (0 if up else 180), Image.BICUBIC); x, y = W + r * SS * math.sin(a), cy - r * SS * math.cos(a); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2))); a += st if up else -st


def arc(s, r, size): return ImageFont.truetype(FONT, int(size * SS)).getlength(s) / (r * SS)


def watch(d, x, y, r, ring=YEL, face=CREAM, hand=PINK):
    """The badge: a stopwatch with one second on it."""
    k = r / 100
    d.rounded_rectangle(S([(x - 17 * k, y - 136 * k), (x + 17 * k, y - 92 * k)]), 6 * k * SS, INK); d.rounded_rectangle(S([(x - 30 * k, y - 146 * k), (x + 30 * k, y - 122 * k)]), 9 * k * SS, ring, INK, max(1, int(6 * k * SS)))
    d.ellipse(S([(x - r, y - r), (x + r, y + r)]), INK); d.ellipse(S([(x - r * .93, y - r * .93), (x + r * .93, y + r * .93)]), ring); d.ellipse(S([(x - r * .78, y - r * .78), (x + r * .78, y + r * .78)]), INK); d.ellipse(S([(x - r * .72, y - r * .72), (x + r * .72, y + r * .72)]), face)


def flames(d, w, h, x0, tips, c, base):
    """Hot-rod flames that lick back from the nose. tips: (x reach, y, thickness)."""
    pts = [(x0 - 200, base[0])]
    for i, (x, y, t) in enumerate(tips):
        pts += [(x * .45, y - t * .9), (x * .80, y - t * .55), (x, y), (x * .78, y + t * .30), (x * .50, y + t * .85)]
        if i < len(tips) - 1: n = tips[i + 1]; pts += [(min(x, n[0]) * .30, (y + t * .9 + n[1] - n[2] * .9) / 2)]
    pts += [(x0 - 200, base[1])]; d.polygon(S(cat(pts, 12)), c)


def side(flip):
    # 3.2 x .9 m, nose at the left. The car's right side gets the same picture turned around, with its own lettering
    W, Hh = 3200, 900; im, d = new(W, Hh)
    # black belly with a cream line, rising towards the tail
    edge = cat([(-100, 560), (400, 560), (1000, 592), (1700, 628), (2400, 640), (2900, 636), (3300, 610)], 20, False)
    d.polygon(S(edge + [(3300, 1000), (-100, 1000)]), INK); d.line(S(edge), CREAM, 14 * SS, joint='curve')
    T = [(1180, 372, 40), (1010, 432, 40), (1230, 500, 42), (900, 566, 34)]
    for g, c in ((16, INK), (0, YEL)): flames(d, W, Hh, 0, [(x + g * 1.6, y, t + g) for x, y, t in T], c, (310 - g, 640 + g))
    flames(d, W, Hh, 0, [(x * .72, y, t * .55) for x, y, t in T], CREAM, (340, 600))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); d = ImageDraw.Draw(im)
    x = (lambda a, b: (W - b, W - a)) if flip else (lambda a, b: (a, b))
    a, b = x(1290, 2700); mid = (a + b) / 2
    for dx, dy, c, st in ((9, 9, INK, 34), (0, 0, CREAM, 0)):
        fit(im, (a + dx - (18 if st else 0), 352 + dy - (16 if st else 0), b + dx + (18 if st else 0), 596 + dy + (16 if st else 0)), 'ONE SECOND', c, st, INK, .16)
    a, b = x(2755, 3075); watch(d, (a + b) / 2, 500, 118); fit(im, ((a + b) / 2 - 24, 444, (a + b) / 2 + 26, 556), '1', PINK, 0)
    save(im, 'side_r' if flip else 'side_l')


def top():
    # from above, .8 x 2.1 m, front at the top, read by the player behind the car
    im, d = new(800, 2100); half = [(0, 95), (500, 112), (1100, 190), (1600, 255), (2100, 300)]
    for g, c in ((26, CREAM), (12, PINK), (0, INK)): d.polygon(S([(400 - w - g, y) for y, w in half] + [(400 + w + g, y) for y, w in half[::-1]]), c)
    P = [(400, 250), (570, 700), (468, 676), (470, 1050), (330, 1050), (332, 676), (230, 700)]
    d.polygon(S([(400 + (x - 400) * 1.0, y) for x, y in P]), CREAM); d.line(S(P + P[:2]), INK, 16 * SS, joint='curve')
    fit(im, (205, 1110, 595, 1300), 'THAT', CREAM, 30, INK); fit(im, (215, 1320, 585, 1510), 'WAY', CREAM, 30, INK); save(im, 'top')


def emblem():
    im, d = new(512, 512); d.ellipse(S([(6, 6), (506, 506)]), INK); d.ellipse(S([(26, 26), (486, 486)]), PINK); watch(d, 256, 290, 150); fit(im, (222, 208, 292, 372), '1', PINK); save(im, 'emblem')


def plate():
    im, d = new(700, 300, CREAM); d.rounded_rectangle(S([(12, 12), (688, 288)]), 30 * SS, None, INK, 12 * SS); fit(im, (70, 54, 630, 246), 'BYE!', PINK, 0)
    for x in (42, 658): d.ellipse(S([(x - 11, 139), (x + 11, 161)]), INK)
    save(im, 'plate')


def sidewall():
    im, d = new(1400, 1400); R, s = 545, 158; w = arc('HOT SOLES', R, s); ring_text(im, 'HOT SOLES', R, CREAM, s, -w / 2); ring_text(im, 'HOT SOLES', R, CREAM, s, math.pi + w / 2, False)
    for m in (-1, 1): w = arc('GOES STRAIGHT', 552, 58); ring_text(im, 'GOES STRAIGHT', 552, YEL, 58, m * math.pi / 2 - w / 2)
    save(im, 'sidewall')


def gauges():
    for n, (a, b, c) in enumerate((('FAST', 'TOO', .30), ('GO', '1 SEC', .86))):
        im, d = new(256, 256); d.ellipse(S([(4, 4), (252, 252)]), INK)
        for i in range(11): t = math.radians(-225 + 27 * i); r = 116; q = 88 if i % 5 == 0 else 98; d.line(S([(128 + r * math.cos(t), 128 + r * math.sin(t)), (128 + q * math.cos(t), 128 + q * math.sin(t))]), PINK if i > 7 else CREAM, 6 * SS)
        t = math.radians(-225 + 270 * c); d.line(S([(128 - 18 * math.cos(t), 128 - 18 * math.sin(t)), (128 + 84 * math.cos(t), 128 + 84 * math.sin(t))]), YEL, 9 * SS); d.ellipse(S([(114, 114), (142, 142)]), YEL)
        fit(im, (88, 176, 168, 206), a, CREAM); save(im, 'gauge%d' % n)


def brake():
    # on the open umbrella, 2.2 m across, seen from behind the car
    im, d = new(1600, 1600); fit(im, (190, 630, 1410, 980), 'BRAKE', '#a50f55'); save(im, 'brake')


def ribbon():
    im, d = new(256, 256, PINK)
    for x, y in ((64, 64), (192, 192)): d.ellipse(S([(x - 30, y - 30), (x + 30, y + 30)]), CREAM)
    save(im, 'ribbon')


if __name__ == '__main__':
    side(0); side(1); top(); emblem(); plate(); sidewall(); gauges(); brake(); ribbon()
    names = ['side_l', 'side_r', 'top', 'emblem', 'plate', 'sidewall', 'gauge0', 'gauge1', 'brake', 'ribbon']; sh = Image.new('RGB', (1500, 1300), PINK); x = y = h = 0
    for n in names:
        i = Image.open(O + n + '.png'); k = min(1000 / i.width, 400 / i.height); i = i.resize((int(i.width * k), int(i.height * k)))
        if x + i.width > 1490: x = 0; y += h + 8; h = 0
        sh.paste(i, (x, y), i); x += i.width + 10; h = max(h, i.height)
    os.makedirs(H + '/../work', exist_ok=True); sh.save(H + '/../work/maps.png')
