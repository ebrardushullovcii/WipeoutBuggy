"""Draws the truck's decals. Plain Python with Pillow. The PNGs are committed, so only needed for new art."""
import os, math, random
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True)
TEAL, DEEP, CREAM, CORAL, YEL, NAVY = '#12b3b4', '#0c4f8c', '#fff0d2', '#ff5230', '#ffb21f', '#14233b'
SS = 2


def font(n, s): return face(n, int(s * SS))
def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def text(d, x, y, s, f, size, c, stroke=0, sc=None, anchor='mm'):
    d.text((x * SS, y * SS), s, c, font(f, size), anchor=anchor, stroke_width=int(stroke * SS), stroke_fill=sc)


def fit(im, box, s, f, c, stroke=0, sc=None, slant=0):
    """Text stretched to fill a box."""
    ft = face(f, 400); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 4)
    q = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 4, stroke_fill=sc)
    if slant: k = abs(slant) * q.height; q = q.transform((int(q.width + k), q.height), Image.AFFINE, (1, slant, -k if slant > 0 else 0, 0, 1, 0), Image.BICUBIC)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS); im.alpha_composite(q, (x0, y0))


def cat(P, n=14, closed=True):
    out = []; L = len(P)
    for i in range(L if closed else L - 1):
        a, b, c, d = [P[j % L] if closed else P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out


def roundel(im, cx, cy, r):
    d = ImageDraw.Draw(im)
    for k, c in ((1, NAVY), (.95, CREAM), (.86, CORAL), (.82, CREAM)): d.ellipse(S([(cx - r * k, cy - r * k), (cx + r * k, cy + r * k)]), c)
    fit(im, (cx - r * .60, cy - r * .56, cx + r * .60, cy + r * .28), '10', 'Anton', NAVY, slant=.0)
    fit(im, (cx - r * .42, cy + r * .37, cx + r * .42, cy + r * .60), 'TONS', 'Archivo Black', CORAL)


def splash_line(x0, x1, y, rnd, amp, step):
    """Jagged foam edge with round-tipped fingers of water."""
    P = [(x0, y)]; x = x0
    while x < x1:
        w = step * rnd.uniform(.7, 1.3); h = amp * rnd.uniform(.45, 1.1); lean = w * rnd.uniform(.1, .5)
        P += [(x + w * .28, y - h * .35), (x + w * .42 + lean, y - h), (x + w * .60 + lean, y - h * .96), (x + w * .62, y - h * .3), (x + w, y + amp * .12)]; x += w
    return P


def side(flip):
    # body side: 5.2 m x 1.5 m at 400 px per metre
    W, Hh = 2080, 600; im, d = new(W, Hh); rnd = random.Random(4)
    P = splash_line(-40, W + 60, 330, rnd, 105, 150)
    for off, c in ((-16, CREAM), (12, CORAL), (26, DEEP)):
        q = cat([(x, y + off) for x, y in P], 8, False) + [(W + 80, Hh + 60), (-60, Hh + 60)]; d.polygon(S(q), c)
    for i in range(46):
        x, y, r = rnd.uniform(0, W), rnd.uniform(130, 270), rnd.uniform(3, 11); d.ellipse(S([(x - r, y - r * 1.15), (x + r, y + r * 1.15)]), CREAM)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    cx = 1040 + (30 if not flip else -30); roundel(im, cx, 256, 84); save(im, 'side_r' if flip else 'side_l')


def top():
    # from above, front of the truck at the top, so it reads right for the player behind it: 3.1 x 5.4 m, 320 px per metre
    W, Hh = 992, 1728; im, d = new(W, Hh); c = W / 2; k = 320; Yy = lambda y: Hh / 2 + (y + .10) * k; Xx = lambda x: c - x * k
    box = lambda x0, x1, y0, y1, col: d.rectangle(S([(min(Xx(x0), Xx(x1)), Yy(y0)), (max(Xx(x0), Xx(x1)), Yy(y1))]), col)
    for s in (-1, 1):
        box(s * .30, s * .56, -2.9, -.4, CREAM); box(s * .24, s * .275, -2.9, -.4, CORAL)                 # hood stripes either side of the blower
        # splash that starts at the front corners and runs back over the fenders
        rnd = random.Random(8); q = [(s * .70, -2.9)]
        for x, y in ((.70, -2.20), (.76, -1.86), (.83, -2.06), (.90, -1.66), (.97, -1.62), (1.0, -1.98), (1.07, -2.04), (1.12, -1.74), (1.19, -1.70), (1.23, -2.04), (1.31, -2.10), (1.37, -1.88), (1.44, -1.86), (1.60, -2.1)): q.append((s * x, y))
        q += [(s * 1.7, -2.9)]
        for o, col in ((.055, CREAM), (.0, DEEP)): d.polygon(S(cat([(Xx(x), Yy(y + (o if y > -2.8 else 0))) for x, y in q], 10)), col)
        for i in range(9): x, y, r = s * rnd.uniform(.76, 1.4), rnd.uniform(-1.62, -1.25), rnd.uniform(3, 9); d.ellipse(S([(Xx(x) - r, Yy(y) - r * 1.3), (Xx(x) + r, Yy(y) + r * 1.3)]), CREAM)
        # bed rails
        box(s * .78, s * .84, .45, 2.6, CREAM); box(s * .865, s * .885, .45, 2.6, CORAL)
    save(im, 'top')


def nose():
    # the same splash across the front and the tail: 3.1 x .9 m
    W, Hh = 1240, 360; im, d = new(W, Hh); rnd = random.Random(12); P = splash_line(-60, W + 80, 235, rnd, 62, 104)
    for off, c in ((-12, CREAM), (9, CORAL), (18, DEEP)): d.polygon(S(cat([(x, y + off) for x, y in P], 8, False) + [(W + 90, Hh + 40), (-60, Hh + 40)]), c)
    save(im, 'nose')


def tailgate():
    im, d = new(1200, 420); d.rounded_rectangle(S([(8, 8), (1192, 412)]), 40 * SS, CREAM); d.rounded_rectangle(S([(22, 22), (1178, 398)]), 30 * SS, CORAL)
    fit(im, (62, 60, 1138, 268), 'CANNONBALL', 'Anton', CREAM, 6, NAVY)
    fit(im, (90, 306, 1110, 352), 'NO RUNNING  ·  NO DIVING  ·  NO MERCY', 'Archivo Black', CREAM); save(im, 'tailgate')


def weight():
    im, d = new(700, 600)
    fit(im, (70, 60, 430, 470), '10', 'Anton', CREAM); fit(im, (460, 170, 640, 470), 'T', 'Anton', CREAM); save(im, 'weight')


def skid():
    # read from in front and below: 1.1 m wide, 1.9 m long
    W, Hh = 880, 1520; im, d = new(W, Hh, CORAL)
    for i in range(-3, 16):
        for y0 in (0, Hh - 110):
            d.polygon(S([(i * 110, y0), (i * 110 + 55, y0), (i * 110 - 55, y0 + 110), (i * 110 - 110, y0 + 110)]), NAVY)
    d.rectangle(S([(0, 110), (W, 126)]), CREAM); d.rectangle(S([(0, Hh - 126), (W, Hh - 110)]), CREAM)
    fit(im, (60, 190, 820, 590), 'HEADS', 'Anton', CREAM, 6, NAVY); fit(im, (190, 660, 690, 1060), 'UP!', 'Anton', CREAM, 6, NAVY)
    r = 95
    for x in (250, 440, 630): d.ellipse(S([(x - r, 1230 - r), (x + r, 1230 + r)]), NAVY); d.ellipse(S([(x - r + 16, 1230 - r + 16), (x + r - 16, 1230 + r - 16)]), CREAM); fit(im, (x - 55, 1185, x + 55, 1278), '10', 'Anton', CORAL)
    save(im, 'skid')


def ring_text(im, s, r, c, size, start, f='Archivo Black', squeeze=1.0):
    ft = font(f, size); a = start; W = im.width / 2
    for ch in s:
        w = ft.getlength(ch) * squeeze; a += w / 2 / (r * SS)
        q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm')
        q = q.rotate(-math.degrees(a), Image.BICUBIC); x, y = W + r * SS * math.sin(a), W - r * SS * math.cos(a); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2))); a += w / 2 / (r * SS)
    return a


def arc_len(s, r, size, f='Archivo Black'): return font(f, size).getlength(s) / (r * SS)


def sidewall():
    # 2 m across, 1200 px
    W = 1200; im, d = new(W, W); r = 412
    for k, s in enumerate(('THUD KING', 'THUD KING')):
        L = arc_len(s, r, 74); ring_text(im, s, r, CREAM, 74, k * math.pi - L / 2)
    for k in range(2):
        s = '10-TON FLOTATION'; L = arc_len(s, r, 30); ring_text(im, s, r, YEL, 30, math.pi / 2 + k * math.pi - L / 2)
    save(im, 'sidewall')


def emblem():
    # the truck's badge: a cannonball about to hit the water
    im, d = new(512, 512); c = 256; disc = lambda dr, r, col: dr.ellipse(S([(c - r, c - r), (c + r, c + r)]), col)
    disc(d, 252, NAVY); disc(d, 238, CREAM); m, md = new(512, 512); disc(md, 218, YEL); lay, ld = new(512, 512)
    for x, y0 in ((178, 60), (218, 30), (258, 20), (298, 34), (336, 66)): ld.line(S([(x, y0), (x, 190)]), CORAL, 15 * SS)                 # falling fast
    for a, L, w in ((-66, 188, 26), (-46, 214, 30), (46, 214, 30), (66, 188, 26)):
        q = math.radians(a); x, y = c + math.sin(q) * L, 402 - math.cos(q) * L; nx, ny = math.cos(q), math.sin(q); ld.polygon(S([(c + math.sin(q) * 70 - nx * w, 400 - ny * w), (x - nx * 10, y - ny * 10), (x + nx * 10, y + ny * 10), (c + math.sin(q) * 70 + nx * w, 400 + ny * w)]), CREAM); ld.ellipse(S([(x - 17, y - 17), (x + 17, y + 17)]), CREAM)
    ld.ellipse(S([(c - 104, 132), (c + 104, 340)]), NAVY); ld.arc(S([(c - 80, 156), (c + 80, 316)]), 190, 262, CREAM, 17 * SS)
    ld.polygon(S(cat([(10, 352), (80, 326), (150, 352), (205, 322), (256, 338), (307, 322), (362, 352), (432, 326), (502, 352)], 8, False) + [(512, 512), (0, 512)]), CREAM)
    ld.polygon(S(cat([(10, 376), (80, 350), (150, 376), (205, 346), (256, 362), (307, 346), (362, 376), (432, 350), (502, 376)], 8, False) + [(512, 512), (0, 512)]), TEAL)
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', lay.size, 0), m.getchannel('A'))); im.alpha_composite(m); im.alpha_composite(lay); save(im, 'emblem')


def plate():
    im, d = new(600, 260); d.rounded_rectangle(S([(2, 2), (598, 258)]), 26 * SS, NAVY); d.rounded_rectangle(S([(12, 12), (588, 248)]), 20 * SS, CREAM); d.rectangle(S([(12, 34), (588, 74)]), TEAL)
    text(d, 300, 54, 'DEEP END  ·  3 M', 'Archivo Black', 27, CREAM); fit(im, (50, 96, 550, 224), 'KA-THUD', 'Anton', NAVY); save(im, 'plate')


def gauges():
    im, d = new(1024, 256)
    for i, (lab, a) in enumerate((('OUCH', 130), ('KM/H', -60), ('TONS', 100), ('SNACKS', -100))):
        c = 128 + 256 * i; d.ellipse(S([(c - 120, 8), (c + 120, 248)]), CREAM); d.ellipse(S([(c - 108, 20), (c + 108, 236)]), NAVY)
        for k in range(11):
            t = math.radians(-130 + 26 * k); r0 = 78 if k % 2 else 68
            d.line(S([(c + math.sin(t) * r0, 128 - math.cos(t) * r0), (c + math.sin(t) * 98, 128 - math.cos(t) * 98)]), CORAL if k > 7 else CREAM, 7 * SS)
        t = math.radians(a); d.line(S([(c, 128), (c + math.sin(t) * 82, 128 - math.cos(t) * 82)]), YEL, 11 * SS); d.ellipse(S([(c - 15, 113), (c + 15, 143)]), YEL); text(d, c, 188, lab, 'Archivo Black', 30, CREAM)
    save(im, 'gauges')
    for i in range(4): Image.open(O + 'gauges.png').crop((256 * i, 0, 256 * i + 256, 256)).save(O + 'gauge%d.png' % i)


side(0); side(1); top(); nose(); tailgate(); weight(); skid(); sidewall(); emblem(); plate(); gauges()
