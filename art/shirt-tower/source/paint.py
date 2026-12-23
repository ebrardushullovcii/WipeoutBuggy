"""Paints Topps_Paint.png and Topps_ORM.png. Pillow and NumPy, letters in the game's own font.
python paint.py            the whole map
Same worn enamel recipe as the other towers. The tie-dye is only on shirts and flags."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, random, os
from math import *
from sheet import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = random.Random(13); np.random.seed(1313)
FONT = '../../screens/fonts/BowlbyOne-Regular.ttf'
HEX = dict(aqua='109d9e', orange='ff9324', red='f04b26', ivory='fff0c6', blue='203648', steel='9fb7b9', gold='f7ae24', wood='ab5830', ply='dcaa68', foam='ff7a1c', rub='141f2b',
           mouth='4a1226', card='c08a52', coat='b9854a', glow='fff0b8', pitch='4f9a3c', sand='e2bd84', iron='2c343d', rope='e4b977', water='45c0e6', white='f7f6ee', pink='f58f8a', lemon='ffd23c',
           bark='6d4126', beige='e6bd82', starch='bfe4ea', tongue='ee6a6e', turq='12b5bf', dyeo='ff861c', dyew='fff4dc', skin='e6bd82', belly='f8e2b4', dark='c98f55')
rgb = lambda n: tuple(int(HEX.get(n, n)[i:i + 2], 16) for i in (0, 2, 4))
C = lambda n: '#' + HEX.get(n, n)


def noise(w, h, W, H): return np.asarray(Image.fromarray(np.random.normal(size=(max(2, h), max(2, w))).astype('f')).resize((W, H), Image.Resampling.BICUBIC))


class Pen:
    def __init__(s, w, h, c):
        s.W, s.H = w, h; s.im = Image.new('RGB', (w, h), C(c)) if isinstance(c, str) else c; s.d = ImageDraw.Draw(s.im)
    def text(s, x, y, t, w, h, c, rot=0, edge=None, ew=0):
        'letters stretched into a box of w x h around x, y'
        f = ImageFont.truetype(FONT, 240); l, a, r, b = f.getbbox(t); m = Image.new('L', (r - l + 8, b - a + 8)); ImageDraw.Draw(m).text((4 - l, 4 - a), t, font=f, fill=255)
        m = m.resize((max(1, int(w)), max(1, int(h))), Image.Resampling.LANCZOS)
        if ew:
            q = Image.new('L', (m.width + 4 * ew, m.height + 4 * ew)); q.paste(m, (2 * ew, 2 * ew)); m = q
        if rot: m = m.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
        at = (int(x - m.width / 2), int(y - m.height / 2))
        if ew: e = m.filter(ImageFilter.MaxFilter(2 * ew + 1)); s.im.paste(C(edge), at, e)
        s.im.paste(C(c), at, m)
    def oval(s, x, y, r, c, ry=None): ry = ry or r; s.d.ellipse((x - r, y - ry, x + r, y + ry), C(c))
    def poly(s, p, c): s.d.polygon([tuple(q) for q in p], C(c))
    def rr(s, a, b, c, e, r, col, line=None, lw=0): s.d.rounded_rectangle((a, b, c, e), r, fill=C(col) if col else None, outline=C(line) if line else None, width=lw)
    def line(s, p, c, w): s.d.line([tuple(q) for q in p], C(c), int(w), joint='curve')
    def star(s, x, y, r, c, q=.47, a0=0): s.poly([(x + (r if i % 2 == 0 else r * q) * sin(pi * i / 5 + a0), y - (r if i % 2 == 0 else r * q) * cos(pi * i / 5 + a0)) for i in range(10)], c)


def tint(c, a): return tuple(max(0, min(255, int(v * (1 + a)))) for v in rgb(c))


def tiedye(W, H, cx, cy, sx=1., sy=1., arms=3, tw=1.5, unit=512., seed=0):
    'a spiral of turquoise, orange and white, the way it comes out of the rubber bands'
    st = np.random.get_state(); np.random.seed(77 + seed)
    y, x = np.mgrid[0:H, 0:W].astype('f'); x = (x - cx) * sx / unit; y = (y - cy) * sy / unit
    x += .012 * noise(W // 40, H // 40, W, H); y += .012 * noise(W // 40, H // 40, W, H)
    r = np.hypot(x, y); a = np.arctan2(y, x)
    s = arms * a / (2 * pi) + tw * np.log(r + .16) * 1.25 + .035 * noise(W // 90, H // 90, W, H) + .012 * noise(W // 12, H // 12, W, H)
    s = s % 1
    stops = [(0, 'turq'), (.30, 'turq'), (.355, 'dyew'), (.455, 'dyew'), (.51, 'dyeo'), (.82, 'dyeo'), (.875, 'dyew'), (.95, 'dyew'), (1., 'turq')]
    out = np.dstack([np.interp(s, [q for q, _ in stops], [rgb(c)[i] for _, c in stops]) for i in range(3)])
    # the folds: darker and lighter threads that run along the spiral
    fold = np.sin((arms * a / (2 * pi) + tw * np.log(r + .16) * 1.25) * 2 * pi * 6 + 2.2 * noise(W // 70, H // 70, W, H)); amount = np.clip(r * 1.6, 0, 1)
    mott = noise(W // 26, H // 26, W, H)
    out *= (1 + .075 * fold * amount + .055 * mott)[:, :, None]
    np.random.set_state(st); return np.clip(out, 0, 255)


def weave(a, k=1.):
    'cotton'
    H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]
    return a * (1 + k * (.022 * np.sin(x * 2 * pi / 5) * np.sin(y * 2 * pi / 5) + .018 * np.random.normal(size=(H, W))))[:, :, None]


img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
A = Image.new('RGB', (SIZE, SIZE)); ORM = Image.new('RGB', (SIZE, SIZE)); BUMPLESS = {}


def put(n, a, o):
    x, y, w, h = TILES[n]; A.paste(img(a), (x, y)); ORM.paste(img(o), (x, y))


def weather(a, name, rough, metal, amount=1., chips=1., wood=0., edgeless=False, base=(214, 178, 128)):
    H, W = a.shape[:2]; u = W / 512; v = H / 512; yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W)); xx = np.ones((H, 1)) * np.linspace(0, 1, W)
    n = noise(int(9 * u), int(9 * v), W, H); f = noise(int(40 * u), int(40 * v), W, H); g = noise(int(190 * u), int(190 * v), W, H); fi = np.random.normal(size=(H, W)); s = noise(int(110 * u), max(2, int(5 * v)), W, H)
    e = np.minimum(np.minimum(yy, 1 - yy) * H, np.minimum(xx, 1 - xx) * W) / 512; edge = np.exp(-e * 24) * (0 if edgeless else 1)
    m = .034 * n + .026 * f + .024 * g + .014 * fi + .022 * s + wood * (noise(int(150 * u), max(2, int(3 * v)), W, H) * .07 + noise(int(28 * u), 2, W, H) * .05)
    a = a * (1 + amount * (m - .16 * edge))[:, :, None]
    chip = np.clip((g * .46 + f * .4 + n * .15 + edge * .9 - 1.75) * 4, 0, 1) * chips * min(1, amount)
    a += (np.array(base) - a) * chip[:, :, None] * .8
    a += np.clip((s + f * .2 - 1) * .15, 0, .26)[:, :, None] * np.array([56, 55, 46]) * amount * chips
    return a, np.dstack([np.full((H, W), 255.), np.clip(rough + 12 * f + 7 * n + fi * 5 + 50 * chip, 20, 250), np.clip(metal * (1 - chip), 0, 255)])


arr = lambda p: np.asarray(p.im).astype('f')
soft = lambda c, W, H: np.dstack([np.full((H, W), 255.), np.full((H, W), c, 'f') + 6 * noise(60, 60, W, H), np.zeros((H, W))])

# ───────── his shirt, unrolled. The middle is the front, u once around him, v from hem to neck ─────────
x, y, W, H = TILES['shirt']
a = weave(tiedye(W, H, W / 2, H * .70, 1.0, 1.0, 3, 1.35, 560))
p = Pen(W, H, img(a))
p.text(W / 2, H * .46, 'TEAM TANK', 640, 168, 'blue', 0, 'dyew', 11)
p.text(0, H * .33, '13', 300, 300, 'blue', 0, 'dyew', 12); p.text(W, H * .33, '13', 300, 300, 'blue', 0, 'dyew', 12)
a = np.asarray(p.im).astype('f')
yy, xx = np.mgrid[0:H, 0:W]                             # it is far too tight: pull lines from the armholes and the hem
for cx in (W * .25, W * .75):
    d = np.hypot((xx - cx) / W * 2, (yy - H * .28) / H); an = np.arctan2(yy - H * .28, xx - cx); a *= (1 + .07 * np.sin(an * 22) * np.exp(-((d - .30) / .13) ** 2))[:, :, None]
a *= (1 - .16 * np.exp(-(H - yy) / 26.))[:, :, None]
for k, yl in ((9, H - 34), (9, H - 58)):                # seam stitches along the hem
    for i in range(0, W, 26): a[yl:yl + 4, i:i + 15] *= .62
put('shirt', a, soft(212, W, H))

# ───────── his skin, unrolled. The middle is the belly ─────────
x, y, W, H = TILES['skin']
yy, xx = np.mgrid[0:H, 0:W].astype('f'); u = (xx / W - .5) * 2; t = np.clip((np.abs(u + .012 * noise(30, 30, W, H)) - .20) / .12, 0, 1); t = t * t * (3 - 2 * t)
a = np.array(rgb('belly'))[None, None] * (1 - t)[..., None] + np.array(rgb('skin'))[None, None] * t[..., None]
b = np.clip((np.abs(u) - .62) / .3, 0, 1)[..., None]; a = a * (1 - b * .62) + np.array(rgb('dark'))[None, None] * b * .62
p = Pen(W, H, img(a))
for i in range(16):                                     # navy stripes that come round from his back and run out on his sides
    y0 = (i + .5) * H / 16
    for s in (-1, 1):
        L = R.uniform(.46, .60) if i % 2 else R.uniform(.34, .43); th = 21 if i % 2 else 15; q = []; q2 = []
        for j in range(25):
            f = j / 24; xw = W / 2 + s * (W / 2 - f * L * W / 2) ; w = th * (1 - f ** 2.2) ** .8 * (1 + .10 * sin(j * 1.9 + i)); yw = y0 + 9 * sin(f * 4 + i * 1.3) * f
            q.append((xw, yw - w)); q2.append((xw, yw + w))
        p.poly(q + q2[::-1], 'blue')
for _ in range(120):                                    # sand freckles
    fx = W / 2 + R.choice((-1, 1)) * R.uniform(.24, .42) * W; r_ = R.uniform(4, 10); p.oval(fx, R.uniform(0, H), r_, tuple_ := '%02x%02x%02x' % tint('dark', R.uniform(-.08, .1)), r_ * .8)
a = arr(p); a, o = weather(a, 'skin', 128, 0, .8, .35, 0, True, (250, 226, 180)); put('skin', a, o)

# ───────── his head. u once around, the middle is the face, v from chin to crown ─────────
x, y, W, H = TILES['head']
yy, xx = np.mgrid[0:H, 0:W].astype('f'); u = (xx / W - .5) * 2; vv = 1 - yy / H
a = np.ones((H, W, 3)) * np.array(rgb('skin'))
t = np.exp(-((u / .30) ** 2 + ((vv - .26) / .22) ** 2) ** 1.5)[..., None]; a = a * (1 - t) + np.array(rgb('belly')) * t
b = np.clip((np.abs(u) - .55) / .4, 0, 1)[..., None]; a = a * (1 - b * .6) + np.array(rgb('dark')) * b * .6
for s in (-1, 1):                                       # flushed cheeks: he has been shouting since breakfast
    t = np.exp(-(((u - s * .335) / .085) ** 2 + ((vv - .37) / .075) ** 2) ** 1.3)[..., None] * .72; a = a * (1 - t) + np.array(rgb('ff7a52')) * t
p = Pen(W, H, img(a))
for i, (v0, L, th) in enumerate(((.80, .40, 17), (.68, .30, 14), (.56, .36, 16), (.43, .27, 13), (.31, .33, 13))):
    for s in (-1, 1):
        q = []; q2 = []
        for j in range(21):
            f = j / 20; xw = W / 2 + s * (W / 2 - f * L * W / 2); w = th * (1 - f ** 2.2) ** .8; yw = H * (1 - v0) + 14 * f * f * (1 if i % 2 else -1); q.append((xw, yw - w)); q2.append((xw, yw + w))
        p.poly(q + q2[::-1], 'blue')
for s in (-1, 1):
    for k in range(7): r_ = R.uniform(4.5, 7.5); p.oval(W / 2 + s * W * R.uniform(.125, .215), H * (1 - R.uniform(.33, .43)), r_, 'c57f43', r_ * .8)
a, o = weather(arr(p), 'head', 122, 0, .7, .2, 0, True, (250, 226, 180)); put('head', a, o)

# ───────── a whole shirt laid flat (hanging shirts, the giant one, the sail) ─────────
x, y, W, H = TILES['sail']
p = Pen(W, H, img(weave(tiedye(W, H, W / 2, H * .56, 1, 1, 3, 1.35, 430, 3))))
p.text(W / 2, H * .30, 'TEAM TANK', 560, 128, 'blue', 0, 'dyew', 10); p.text(W / 2, H * .60, '1', 210, 330, 'blue', 0, 'dyew', 13)
a = arr(p); xx = np.mgrid[0:H, 0:W][1]; a *= (1 + .05 * np.sin(xx / W * 2 * pi * 5 + 1.2 * noise(4, 6, W, H)))[..., None]; put('sail', a, soft(212, W, H))

# ───────── the shirt a surfer wears: left half is the chest, right half the back ─────────
x, y, W, H = TILES['team']
a = np.concatenate([tiedye(W // 2, H, W / 4, H * .55, 2, 1, 3, 1.25, 560, 5), tiedye(W // 2, H, W / 4, H * .58, 2, 1, 3, 1.25, 560, 6)], 1)
p = Pen(W, H, img(weave(a)))
p.text(W * .25, H * .33, 'TANK', 300, 150, 'blue', 0, 'dyew', 11); p.text(W * .25, H * .60, '1', 110, 240, 'blue', 0, 'dyew', 12)
p.text(W * .75, H * .25, 'TEAM TANK', 400, 112, 'blue', 0, 'dyew', 10); p.text(W * .75, H * .62, '1', 210, 430, 'blue', 0, 'dyew', 16)
put('team', arr(p), soft(214, W, H))
x, y, W, H = TILES['dye']; put('dye', weave(tiedye(W, H, W / 2, H / 2, 1, 1, 3, 1.35, 300, 9)), soft(212, W, H))

# ───────── signs ─────────
def poster(n, c, line, lw=12, r=34, m=18):
    w, h = TILES[n][2:]; p = Pen(w, h, c)
    if line: p.rr(m, m, w - m, h - m, r, None, line, lw)
    return p
SIGN = {}
p = poster('plate', 'turq', 'ivory', 12, 40); p.text(256, 190, '13', 330, 210, 'ivory'); p.text(256, 382, 'TANK TOPPS', 400, 74, 'dyeo', 0, 'blue', 7)
for q in ((52, 52), (460, 52), (52, 460), (460, 460)): p.oval(*q, 12, 'gold'); p.oval(*q, 5, 'bark')
SIGN['plate'] = p
p = poster('free', 'ivory', 'red', 16, 30); p.text(256, 168, 'FREE', 380, 170, 'red', 4); p.text(256, 330, 'SHIRT!', 380, 126, 'blue', 4); p.text(256, 442, 'NO REFUNDS', 260, 38, 'blue', 0); SIGN['free'] = p
p = poster('nobody', 'blue', 'ivory', 10, 26)
for i, t in enumerate(('S', 'M', 'L')):
    xx_ = 118 + i * 138; p.rr(xx_ - 56, 62, xx_ + 56, 182, 18, 'ivory'); p.text(xx_, 122, t, 60, 78, 'blue'); p.line([(xx_ - 66, 178), (xx_ + 64, 64)], 'red', 11)
p.text(256, 262, 'ONE SIZE', 390, 84, 'orange'); p.text(256, 352, 'FITS', 190, 66, 'ivory'); p.text(256, 436, 'NOBODY', 390, 84, 'orange'); SIGN['nobody'] = p
p = poster('used', 'card', None)
for i in range(0, 512, 13): p.line([(i, 0), (i, 512)], 'b17d48', 4)
p.rr(40, 60, 472, 452, 20, 'ivory', 'red', 12); p.text(256, 160, 'GENTLY', 350, 104, 'blue', 2); p.text(256, 290, 'USED', 330, 122, 'red', -2); p.text(256, 398, 'MOSTLY AS A TOWEL', 340, 36, 'blue'); SIGN['used'] = p
# spray starch label: wraps once around the can
p = poster('can', 'water', None); p.d.rectangle((0, 0, 512, 60), C('blue')); p.d.rectangle((0, 452, 512, 512), C('blue')); p.d.rectangle((0, 60, 512, 76), C('ivory')); p.d.rectangle((0, 436, 512, 452), C('ivory'))
for ox in (0, 256):
    p.poly([(ox + 128 + (118 if k % 2 else 88) * cos(pi * k / 12), 256 + (166 if k % 2 else 128) * sin(pi * k / 12)) for k in range(24)], 'ivory')
    p.text(ox + 128, 178, 'EXTRA', 130, 44, 'blue'); p.text(ox + 128, 244, 'STARCH', 172, 62, 'red'); p.text(ox + 128, 306, 'STANDS UP', 128, 26, 'blue'); p.text(ox + 128, 340, 'BY ITSELF', 116, 26, 'blue')
SIGN['can'] = p
p = Pen(512, 512, 'ivory'); p.oval(256, 256, 256, 'blue'); p.oval(256, 256, 236, '0d8f9c')
for i in range(72):
    a_ = tau * i / 72 + R.uniform(-.02, .02); r0 = R.uniform(120, 150); r1 = R.uniform(196, 230); p.line([(256 + r0 * cos(a_), 256 + r0 * sin(a_)), (256 + r1 * cos(a_), 256 + r1 * sin(a_))], R.choice(['35d0cf', '1fb7bd', '7eeadf', '0b7f8d']), R.randint(5, 10))
p.d.ellipse((132, 132, 380, 380), outline=C('ffb13c'), width=20); p.oval(256, 256, 112, '0a1118'); SIGN['iris'] = p
p = poster('part', 'wood', 'gold', 14, 22, 14); p.text(256, 122, 'ALL TROPHIES', 390, 72, 'gold'); p.text(256, 222, 'ARE FOR', 220, 58, 'ivory'); p.text(256, 318, 'TAKING', 330, 86, 'gold'); p.text(256, 420, 'PART', 250, 86, 'gold'); SIGN['part'] = p
# the plan. Nobody has ever understood it, he least of all
p = Pen(1024, 512, '2f6b46'); p.rr(16, 16, 1008, 496, 16, None, 'dfeedd', 7); p.line([(512, 16), (512, 496)], 'dfeedd', 6); p.d.ellipse((432, 176, 592, 336), outline=C('dfeedd'), width=6)
for bx in (16, 868): p.d.rectangle((bx, 140, bx + 140, 372), outline=C('dfeedd'), width=6)
def chalk(pts, c, w=9, head=True):
    q = []
    for i in range(len(pts) - 1):
        a_, b_, c_, d_ = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(12):
            t = k / 12; q.append(tuple(.5 * (2 * b_[j] + (c_[j] - a_[j]) * t + (2 * a_[j] - 5 * b_[j] + 4 * c_[j] - d_[j]) * t * t + (3 * b_[j] - a_[j] - 3 * c_[j] + d_[j]) * t ** 3) + R.uniform(-1, 1) for j in (0, 1)))
    q.append(pts[-1]); p.line(q, c, w)
    if head:
        a_ = atan2(q[-1][1] - q[-5][1], q[-1][0] - q[-5][0])
        for da in (2.5, -2.5): p.line([q[-1], (q[-1][0] + 34 * cos(a_ + da), q[-1][1] + 34 * sin(a_ + da))], c, w)
def cross(x, y, c='ffd23c', r=17): p.line([(x - r, y - r), (x + r, y + r)], c, 9); p.line([(x - r, y + r), (x + r, y - r)], c, 9)
def nought(x, y, c='ffffff', r=19): p.d.ellipse((x - r, y - r, x + r, y + r), outline=C(c), width=8)
chalk([(180, 410), (260, 300), (180, 220), (110, 300), (210, 360), (330, 250), (300, 120), (410, 90)], 'ffd23c'); chalk([(620, 420), (700, 330), (640, 250), (740, 180), (860, 250), (760, 330), (690, 230), (820, 90)], 'ff8a5a')
chalk([(470, 420), (540, 380), (480, 330), (560, 290), (500, 250), (512, 170)], 'ffffff', 8)
for q in ((180, 440), (410, 60), (90, 90), (340, 330)): cross(*q)
for q in ((610, 450), (850, 60), (930, 430), (740, 90), (256, 70)): nought(*q)
p.text(905, 330, '?', 60, 100, 'ffd23c', -8); p.text(110, 170, 'LUNCH', 120, 34, 'ffffff', 6); p.text(790, 440, 'RUN', 130, 52, 'ffd23c', -4); p.text(330, 455, "OR DON'T", 180, 40, 'ff8a5a', 3); p.text(600, 80, 'ME', 76, 46, 'ffffff', 4); SIGN['tactics'] = p
p = Pen(1024, 512, 'rub'); p.rr(14, 14, 1010, 498, 22, None, 'gold', 12); p.text(512, 92, 'HOME GAME', 620, 88, 'glow')
p.text(270, 200, 'TEAM TANK', 340, 54, 'ivory'); p.text(770, 200, 'EVERYBODY', 340, 54, 'ivory')
for q, t in ((270, '99'), (770, '0')): p.rr(q - 150, 250, q + 150, 440, 16, '05090d', 'ivory', 6); p.text(q, 345, t, 210 if len(t) > 1 else 100, 140, 'ff7a2c')
p.oval(512, 315, 13, 'ff7a2c'); p.oval(512, 375, 13, 'ff7a2c'); SIGN['score'] = p
p = Pen(512, 256, 'ivory')                              # contract: a lot of very small letters
p.text(256, 34, 'CONTRACT', 240, 34, 'blue')
for j in range(11):
    x_ = 26
    while x_ < 470: w_ = R.randint(10, 42); p.d.rectangle((x_, 66 + j * 13, min(486, x_ + w_), 71 + j * 13), C('5d6d78')); x_ += w_ + 8
p.line([(300, 236), (330, 214), (344, 240), (372, 210), (392, 238), (450, 222)], 'red', 5); p.text(286, 226, 'X', 20, 22, 'red'); SIGN['contract'] = p
p = Pen(512, 256, 'lemon')                              # measuring tape
for i in range(16):
    x_ = i * 32; p.line([(x_ + 1, 0), (x_ + 1, 96 if i % 4 == 0 else 56)], 'blue', 7); p.line([(x_ + 1, 256), (x_ + 1, 256 - (96 if i % 4 == 0 else 56))], 'blue', 7)
for i, t in enumerate(('BIG', 'XL', 'WOW', 'XXL')): p.text(64 + i * 128, 128, t, 78, 50, 'red')
SIGN['tape'] = p
p = Pen(512, 256, 'blue'); p.text(256, 128, 'LOUDEST FAN', 470, 190, 'ivory'); SIGN['fan'] = p
p = Pen(512, 256, 'blue')
for i, t in enumerate('1234'): p.text(64 + i * 128, 128, t, 76, 150, 'ivory')
SIGN['numbers'] = p
p = Pen(512, 512, 'ivory')                              # striped knee socks
for i, c in enumerate(('blue', 'orange', 'blue', 'orange', 'blue')): p.d.rectangle((0, 26 + i * 100, 512, 26 + i * 100 + 52), C(c))
a = arr(p); yy, xx = np.mgrid[0:512, 0:512]; a *= (1 + .10 * np.sin(xx * 2 * pi / 16) + .03 * np.sin(yy * 2 * pi / 8))[..., None]; put('sock', a * (1 + .03 * noise(20, 20, 512, 512))[..., None], soft(220, 512, 512))
for n, p in SIGN.items():
    metal = 0; r_ = dict(iris=40, tactics=170, score=80, contract=200, tape=150, used=205, can=60).get(n, 105); a, o = weather(arr(p), n, r_, metal, .35 if n in ('iris', 'score', 'contract', 'tape') else .8, 0 if n in ('iris', 'contract', 'tape', 'score', 'used') else .7, 0, n in ('iris', 'can', 'tape', 'numbers', 'fan'))
    put(n, a, o)

# ───────── plain colours ─────────
ROUGH = dict(aqua=95, orange=95, red=90, ivory=105, blue=110, steel=83, gold=66, wood=180, ply=195, foam=215, rub=150, mouth=90, card=205, coat=225, glow=80, pitch=235, sand=230, iron=105, rope=225, water=70, white=60, pink=110, lemon=110, bark=190, beige=128, starch=60, tongue=70)
METAL = dict(steel=215, gold=205, iron=130)
for n, r_ in ROUGH.items():
    w, h = TILES[n][2:]; p = Pen(w, h, n)
    if n in ('wood', 'ply', 'bark'):
        for _ in range(70):
            x_ = R.uniform(0, w); f = R.random() * 8; a_ = R.uniform(2, 7); q = R.choice((-.16, -.10, .10, .16)); c = '%02x%02x%02x' % tint(n, q); p.line([(x_ + a_ * sin(yv / 97 + f) + 1.5 * sin(yv / 41 + f * 3), yv) for yv in range(-10, h + 20, 12)], c, R.randint(1, 4))
        for _ in range(3): x_, yv = R.uniform(40, w - 40), R.uniform(30, h - 30); p.oval(x_, yv, 12, '%02x%02x%02x' % tint(n, -.25), 18); p.oval(x_, yv, 6, '%02x%02x%02x' % tint(n, -.42), 10)
    a = arr(p); yy, xx = np.mgrid[0:h, 0:w]
    if n == 'card': a *= (1 + .05 * np.sin(xx * 2 * pi / 13))[..., None]
    if n == 'coat': a *= (1 + .05 * noise(w // 3, h // 3, w, h) + .035 * np.sin((xx + yy) * 2 * pi / 11) * np.sin((xx - yy) * 2 * pi / 11))[..., None]
    if n == 'pitch': a *= (1 + .07 * noise(w // 3, h // 5, w, h) + .06 * np.sign(np.sin(xx * 2 * pi / 128)))[..., None]
    if n == 'rope': a *= (1 + .13 * np.sin((xx + yy * 1.4) * 2 * pi / 26))[..., None]
    if n == 'foam': a *= (1 + .05 * noise(w // 2, h // 2, w, h))[..., None]
    if n == 'mouth': t = np.clip(yy / h, 0, 1)[..., None]; a = a * (.45 + .75 * t)
    if n == 'glow': put(n, a, soft(80, w, h)); continue
    cloth = n in ('foam', 'coat', 'rope', 'pitch', 'card', 'mouth', 'tongue', 'white', 'sand')
    a, o = weather(a, n, r_, METAL.get(n, 0), .55 if cloth else 1., 0 if cloth or n in ('beige', 'pink', 'gold', 'iron') else 1., .6 if n in ('wood', 'ply', 'bark') else 0, n in ('beige', 'pink', 'white', 'tongue', 'mouth'))
    put(n, a, o)
A.save('Topps_Paint.png'); ORM.resize((SIZE // 2, SIZE // 2), Image.Resampling.LANCZOS).save('Topps_ORM.png'); os.makedirs('../work', exist_ok=True); A.resize((1400, 1400)).save('../work/paint.jpg')
print('PAINTED', os.path.getsize('Topps_Paint.png') // 1000, 'kB')
