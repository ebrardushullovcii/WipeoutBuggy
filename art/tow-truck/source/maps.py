"""Draws the truck's decals. Plain Python with Pillow and Windows fonts (Impact, Arial Black). The PNGs are committed, so only needed for new art."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True)
FD = os.environ.get('FONTS', os.path.join(os.environ.get('WINDIR', ''), 'Fonts')) + '/'; IMP, BLK = 'impact.ttf', 'ariblk.ttf'
BLUE, DEEP, CREAM, CORAL, YEL, NAVY, BROWN = '#2b55d6', '#16307f', '#fff0d2', '#ff5230', '#ffb21f', '#14233b', '#8a4a26'
SS = 2


def font(n, s): return ImageFont.truetype(FD + n, int(s * SS))
def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, f, c, stroke=0, sc=None, slant=0):
    """Text stretched to fill a box."""
    ft = ImageFont.truetype(FD + f, 400); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 4)
    q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 4, stroke_fill=sc)
    if slant: k = abs(slant) * q.height; q = q.transform((int(q.width + k), q.height), Image.AFFINE, (1, slant, -k if slant > 0 else 0, 0, 1, 0), Image.BICUBIC)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS); im.alpha_composite(q, (x0, y0))


def cat(P, n=14, closed=True):
    out = []; L = len(P)
    for i in range(L if closed else L - 1):
        a, b, c, d = [P[j % L] if closed else P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out


def ring_text(im, s, r, c, size, start, f=BLK, up=True, cy=None):
    """Text on a circle. up=False reads the right way round along the bottom."""
    ft = font(f, size); a = start; W = im.width / 2; cy = im.height / 2 if cy is None else cy * SS
    for ch in s:
        w = ft.getlength(ch); st = w / 2 / (r * SS); a += st if up else -st
        q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm')
        q = q.rotate(-math.degrees(a) + (0 if up else 180), Image.BICUBIC); x, y = W + r * SS * math.sin(a), cy - r * SS * math.cos(a); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2))); a += st if up else -st


def arc_len(s, r, size, f=BLK): return font(f, size).getlength(s) / (r * SS)


def hound(d, x, y, k, c, eye, flip=1, collar=CORAL):
    """A dachshund in full gallop, seen from the side. Nose at +x."""
    P = lambda q: S([(x + flip * a * k, y + b * k) for a, b in q])
    d.polygon(P(cat([(-150, -26), (-100, -44), (0, -40), (95, -48), (128, -78), (150, -112), (182, -124), (206, -108), (262, -92), (274, -78), (258, -66), (206, -64), (176, -56), (150, -20), (126, 16), (80, 26), (-40, 20), (-110, 28), (-152, 12)], 8)), c)
    for q in ([(96, 6), (150, 20), (186, 52), (206, 50), (208, 64), (172, 68), (138, 40), (88, 32)], [(80, 8), (112, 40), (124, 70), (146, 72), (144, 84), (108, 82), (88, 48), (62, 22)], [(-120, 6), (-166, 34), (-196, 40), (-206, 54), (-160, 56), (-116, 34)], [(-104, 10), (-130, 46), (-162, 68), (-166, 82), (-126, 74), (-92, 34)]): d.polygon(P(cat(q, 6)), c)
    d.line(P(cat([(-146, -18), (-184, -44), (-206, -86), (-200, -120)], 8, False)), c, int(13 * k * SS), joint='curve'); d.ellipse(P([(-207, -127), (-193, -113)]) if flip > 0 else P([(-193, -127), (-207, -113)]), c)
    d.polygon(P(cat([(148, -112), (166, -96), (158, -52), (132, -30), (112, -46), (120, -84)], 8)), eye if collar is None else BROWN if c != BROWN else NAVY)                  # the ear
    e = P([(190, -104), (202, -92)]); d.ellipse([min(e[0][0], e[1][0]), e[0][1], max(e[0][0], e[1][0]), e[1][1]], eye)
    if collar: d.line(P([(112, -66), (140, -24)]), collar, int(13 * k * SS))


def paw(d, x, y, r, c):
    d.polygon(S(cat([(x, y - r * .20), (x + r * .42, y + r * .22), (x + r * .52, y + r * .62), (x + r * .20, y + r * .74), (x, y + r * .64), (x - r * .20, y + r * .74), (x - r * .52, y + r * .62), (x - r * .42, y + r * .22)], 10)), c)
    for a, b, w, h in ((-.66, -.10, .20, .27), (-.25, -.52, .21, .29), (.25, -.52, .21, .29), (.66, -.10, .20, .27)): d.ellipse(S([(x + (a - w) * r, y + (b - h) * r), (x + (a + w) * r, y + (b + h) * r)]), c)


def bone(d, x, y, l, r, c):
    d.rectangle(S([(x - l, y - r * .55), (x + l, y + r * .55)]), c)
    for s in (-1, 1):
        for t in (-1, 1): d.ellipse(S([(x + s * l - r, y + t * r * .72 - r), (x + s * l + r, y + t * r * .72 + r)]), c)


def hanging(d, x, y, k, c):
    """The road sign: a surfer hanging from the hook by the shorts."""
    w = int(15 * k * SS); L = lambda *p, q=w: (d.line(S([(x + a * k, y + b * k) for a, b in p]), c, q, joint='curve'), [d.ellipse([a - q / 2, b - q / 2, a + q / 2, b + q / 2], c) for a, b in S([(x + a * k, y + b * k) for a, b in p])])
    L((0, -150), (0, -96), q=int(9 * k * SS)); d.arc(S([(x - 30 * k, y - 100 * k), (x + 30 * k, y - 40 * k)]), -80, 190, c, int(13 * k * SS))
    d.polygon(S([(x + a * k, y + b * k) for a, b in ((0, -48), (34, -8), (44, 26), (8, 34), (0, 16), (-8, 34), (-44, 26), (-34, -8))]), c)       # shorts
    L((-24, 24), (-50, 62), (-44, 104), q=int(19 * k * SS)); L((24, 24), (12, 70), (26, 112), q=int(19 * k * SS))
    L((30, -4), (76, 26), q=int(30 * k * SS)); L((72, 22), (58, 74), (70, 108)); L((78, 30), (104, 66), (128, 80)); d.ellipse(S([(x + 78 * k, y + 22 * k), (x + 130 * k, y + 74 * k)]), c)


def chevrons(im, box, a, b, w):
    x0, y0, x1, y1 = [v * SS for v in box]; q, d = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), a), None; d = ImageDraw.Draw(q); h = y1 - y0; x = -h * 2
    while x < q.width + h: d.polygon([(x, h), (x + h, 0), (x + h + w * SS, 0), (x + w * SS, h)], b); x += 2 * w * SS
    im.alpha_composite(q, (int(x0), int(y0)))


def door():
    im, d = new(1000, 720); cy = 360; e = lambda k, c: d.ellipse(S([(500 - 490 * k, cy - 350 * k), (500 + 490 * k, cy + 350 * k)]), c)
    e(1, NAVY); e(.965, CREAM); e(.90, NAVY); e(.885, CREAM)
    fit(im, (205, 112, 795, 268), 'LOST & HOUND', IMP, CORAL, 5, NAVY); hound(d, 470, 432, .98, BROWN, CREAM); fit(im, (270, 536, 730, 596), 'BEACH TOWING', BLK, NAVY); save(im, 'door')


def prints():
    # from above, 3.3 x 5.2 m, front at the top: he walked through the wet paint of the new fender and went home over the rest
    W, Hh = 1056, 1664; im, d = new(W, Hh); path = cat([(.62, -1.78), (.30, -1.52), (.0, -1.38), (-.40, -1.36), (-.80, -1.42), (-1.08, -1.24), (-1.14, -.90), (-1.12, -.5), (-1.1, .2), (-1.16, .92), (-1.30, 1.22), (-1.12, 1.58), (-.92, 1.84), (-.66, 1.98)], 24, False); L = 0; last = path[0]; n = 0
    for (x0, y0), (x, y) in zip(path, path[1:]):
        L += math.hypot(x - x0, y - y0)
        if L < .20: continue
        L = 0; n += 1; a = math.atan2(-(x - x0), -(y - y0)); s = .062 * (1 if n % 2 else -1); q = Image.new('RGBA', (120 * SS, 120 * SS), (0, 0, 0, 0)); paw(ImageDraw.Draw(q), 60, 62, 34, YEL); q = q.rotate(-math.degrees(math.atan2(-(x - x0), -(y - y0))), Image.BICUBIC)
        px, py = W / 2 - (x + math.cos(a) * s) * 320, Hh / 2 + (y - math.sin(a) * s) * 320; im.alpha_composite(q, (max(0, int((px - 60) * SS)), max(0, int((py - 60) * SS))))
    save(im, 'prints')


def roof():
    # read from behind and above
    im, d = new(1000, 700); fit(im, (120, 150, 880, 560), 'TOW', IMP, CORAL, 8, NAVY); bone(d, 500, 632, 220, 26, NAVY); save(im, 'roof')


def hood():
    im, d = new(500, 1300)
    for s in (-1, 1): d.rectangle(S([(250 + s * 105 - 44, 0), (250 + s * 105 + 44, 1300)]), CREAM); d.rectangle(S([(250 + s * 172 - 7, 0), (250 + s * 172 + 7, 1300)]), YEL)
    save(im, 'hood')


def board():
    # the counter at the tail, 1.2 x .34 m. The chain hangs in front of the gap in the middle. The numbers are separate
    im, d = new(1200, 340, NAVY); d.rounded_rectangle(S([(10, 10), (1190, 330)]), 26 * SS, None, CREAM, 8 * SS)
    fit(im, (46, 50, 500, 142), 'SURFERS', IMP, CREAM); fit(im, (46, 164, 500, 292), 'TOWED', IMP, YEL); d.rounded_rectangle(S([(680, 28), (1160, 312)]), 20 * SS, '#0b1322'); save(im, 'board')


def digits():
    # one strip, 0 to 9. The game shifts the picture by a tenth per digit
    im, d = new(1800, 256, CREAM)
    for i in range(10): x = 180 * i; d.rectangle(S([(x, 0), (x + 180, 256)]), CREAM); fit(im, (x + (62 if i == 1 else 32), 26, x + (118 if i == 1 else 148), 230), str(i), IMP, NAVY); d.line(S([(x, 128), (x + 180, 128)]), '#c9b48e', 3 * SS)
    save(im, 'digits')


def tailgate():
    # a road sign without its picture: the real hook hangs in front of the ring
    im, d = new(1200, 420); d.rounded_rectangle(S([(6, 6), (1194, 414)]), 34 * SS, NAVY); d.rounded_rectangle(S([(20, 20), (1180, 400)]), 26 * SS, YEL); chevrons(im, (34, 34, 1166, 386), YEL, NAVY, 52)
    d.rounded_rectangle(S([(34, 104), (1166, 316)]), 14 * SS, CREAM); d.ellipse(S([(398, 8), (802, 412)]), CORAL); d.ellipse(S([(434, 44), (766, 376)]), CREAM)
    fit(im, (58, 126, 372, 294), 'TOW', IMP, CORAL, 5, NAVY); fit(im, (822, 126, 1146, 294), 'AWAY', IMP, CORAL, 5, NAVY); save(im, 'tailgate')


def tag():
    im, d = new(512, 512); c = 256
    for r, col in ((252, NAVY), (236, YEL), (206, '#ffcf62')): d.ellipse(S([(c - r, c - r), (c + r, c + r)]), col)
    fit(im, (84, 150, 428, 300), 'FETCH', IMP, NAVY); bone(d, 256, 362, 74, 24, CORAL); paw(d, 256, 100, 40, NAVY); save(im, 'tag')


def emblem():
    im, d = new(512, 512); c = 256
    for r, col in ((252, NAVY), (238, CREAM), (214, CORAL)): d.ellipse(S([(c - r, c - r), (c + r, c + r)]), col)
    paw(d, 256, 250, 168, CREAM); save(im, 'emblem')


def plate():
    im, d = new(600, 260); d.rounded_rectangle(S([(2, 2), (598, 258)]), 26 * SS, NAVY); d.rounded_rectangle(S([(12, 12), (588, 248)]), 20 * SS, CREAM); d.rectangle(S([(12, 34), (588, 78)]), CORAL)
    fit(im, (120, 42, 480, 70), 'BEACH PATROL · K-9', BLK, CREAM); fit(im, (40, 98, 560, 226), 'GOOD BOY', IMP, NAVY); save(im, 'plate')


def sidewall():
    W = 1200; im, d = new(W, W)
    for k in range(2):
        s = 'TUG-O-WAR'; r = 424; L = arc_len(s, r, 78); ring_text(im, s, r, CREAM, 78, k * math.pi - L / 2)
        s = 'NEVER LETS GO'; L = arc_len(s, r, 34); ring_text(im, s, r, YEL, 34, math.pi / 2 + k * math.pi - L / 2)
    save(im, 'sidewall')


def gauges():
    for i, (lab, a) in enumerate((('TUG', 118), ('KM/H', -50), ('TREATS', -118), ('NAPS', 60))):
        im, d = new(256, 256); c = 128; d.ellipse(S([(8, 8), (248, 248)]), CREAM); d.ellipse(S([(20, 20), (236, 236)]), NAVY)
        for k in range(11): t = math.radians(-130 + 26 * k); r0 = 78 if k % 2 else 68; d.line(S([(c + math.sin(t) * r0, 128 - math.cos(t) * r0), (c + math.sin(t) * 98, 128 - math.cos(t) * 98)]), CORAL if k > 7 else CREAM, 7 * SS)
        t = math.radians(a); d.line(S([(c, 128), (c + math.sin(t) * 82, 128 - math.cos(t) * 82)]), YEL, 11 * SS); d.ellipse(S([(c - 15, 113), (c + 15, 143)]), YEL); d.text((c * SS, 190 * SS), lab, CREAM, font(BLK, 30), anchor='mm'); save(im, 'gauge%d' % i)


def mat():
    im, d = new(700, 500, '#b8874f'); rnd = random.Random(3)
    for i in range(5000): x, y = rnd.uniform(0, 700), rnd.uniform(0, 500); d.line(S([(x, y), (x + rnd.uniform(-5, 5), y + 11)]), rnd.choice(('#c99a60', '#a37440', '#b38148')), 2 * SS)
    d.rectangle(S([(22, 22), (678, 478)]), None, NAVY, 14 * SS); fit(im, (90, 80, 610, 200), 'WIPE YOUR', IMP, NAVY); fit(im, (90, 226, 440, 414), 'PAWS', IMP, NAVY); paw(d, 535, 320, 92, CORAL); save(im, 'mat')


def ticket():
    im, d = new(300, 420, CREAM); d.rectangle(S([(0, 0), (300, 90)]), CORAL); fit(im, (30, 20, 270, 72), 'PARKING', IMP, CREAM); fit(im, (30, 112, 270, 172), 'TICKET', IMP, NAVY)
    for i in range(4): d.line(S([(34, 210 + 34 * i), (266 - 40 * (i % 2), 210 + 34 * i)]), NAVY, 7 * SS)
    paw(d, 214, 360, 44, CORAL); save(im, 'ticket')


def shorts():
    im, d = new(512, 512, CORAL); rnd = random.Random(5)
    for i in range(6):
        for j in range(6):
            x, y = 45 + i * 88 + (44 if j % 2 else 0), 40 + j * 88
            for k in range(5): a = math.tau * k / 5 + i; d.ellipse(S([(x + math.cos(a) * 17 - 13, y + math.sin(a) * 17 - 13), (x + math.cos(a) * 17 + 13, y + math.sin(a) * 17 + 13)]), CREAM)
            d.ellipse(S([(x - 8, y - 8), (x + 8, y + 8)]), YEL)
    save(im, 'shorts')


if __name__ == '__main__':
    door(); prints(); roof(); hood(); board(); digits(); tailgate(); tag(); emblem(); plate(); sidewall(); gauges(); mat(); ticket(); shorts()
    names = ['door', 'prints', 'roof', 'hood', 'board', 'digits', 'tailgate', 'tag', 'emblem', 'plate', 'sidewall', 'gauge2', 'mat', 'ticket', 'shorts']
    sh = Image.new('RGB', (1500, 1180), '#7f8fb0'); x = y = h = 0
    for n in names:
        i = Image.open(O + n + '.png'); k = min(360 / i.width, 260 / i.height); i = i.resize((int(i.width * k), int(i.height * k)))
        if x + i.width > 1490: x = 0; y += h + 8; h = 0
        sh.paste(i, (x, y), i); x += i.width + 10; h = max(h, i.height)
    os.makedirs(H + '/../work', exist_ok=True); sh.save(H + '/../work/maps.png')
