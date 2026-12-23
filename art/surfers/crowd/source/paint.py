"""Draws the flat art for the five new looks and joins it with the approved surfer's own picture. Needs Pillow and NumPy. python paint.py"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import numpy as np, os, random
from math import *
from atlas import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); KIP = os.path.join(HERE, '../../source/maps'); os.makedirs(OUT, exist_ok=True); SS = 2
CREAM, INK = '#fff6e2', '#28111a'
def hexc(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def mixc(a, b, t): return '#%02x%02x%02x' % tuple(int(v) for v in hexc(a) * (1 - t) + hexc(b) * t)
def bez(p, n=40): return [tuple(sum(comb(len(p) - 1, j) * t ** j * (1 - t) ** (len(p) - 1 - j) * q[i] for j, q in enumerate(p)) for i in (0, 1)) for t in np.linspace(0, 1, n)]
def lerp(a, b, t): return a + (b - a) * t


class Art:
    """Coordinates are 0-1 from the top left."""
    def __init__(s, key, bg, bg2=None):
        s.key = key; _, _, w, h = RECT[key]; s.w, s.h = w - 2 * PAD, h - 2 * PAD; a, b = hexc(bg), hexc(bg2 or bg); t = np.linspace(0, 1, s.h * SS)[:, None, None]; s.im = Image.fromarray(np.uint8(np.broadcast_to(a * (1 - t) + b * t, (s.h * SS, s.w * SS, 3)))); s.d = ImageDraw.Draw(s.im)
    def q(s, pts): return [(x * s.w * SS, y * s.h * SS) for x, y in pts]
    def poly(s, pts, c): s.d.polygon(s.q(pts), c)
    def oval(s, x, y, a, b, c): p, r = s.q([(x - a, y - b), (x + a, y + b)]); s.d.ellipse((*p, *r), c)
    def rect(s, a, b, c, d, col): p, r = s.q([(a, b), (c, d)]); s.d.rectangle((*p, *r), col)
    def line(s, pts, c, w): q = s.q(pts); s.d.line(q, c, max(1, int(w * SS)), joint='curve'); [s.d.ellipse((x - w * SS / 2, y - w * SS / 2, x + w * SS / 2, y + w * SS / 2), c) for x, y in (q[0], q[-1])]
    def soft(s, x, y, a, b, c, k):
        yy, xx = np.mgrid[0:s.im.height, 0:s.im.width]; g = k * np.exp(-((xx / s.im.width - x) / a) ** 2 - ((yy / s.im.height - y) / b) ** 2)[..., None]; s.im = Image.fromarray(np.uint8(np.asarray(s.im) * (1 - g) + hexc(c) * g)); s.d = ImageDraw.Draw(s.im)
    def done(s, grain=1, seed=1):
        im = s.im.resize((s.w, s.h), Image.Resampling.LANCZOS); r = np.random.default_rng(seed); a = np.asarray(im).astype(float)
        for k, m in ((1, 2.0), (4, 1.5), (18, 2.2), (49, 2.4)): a += grain * m * np.asarray(Image.fromarray(r.normal(size=(max(2, s.h // k), max(2, s.w // k))).astype('f')).resize((s.w, s.h), Image.Resampling.BICUBIC))[..., None]
        return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


# skin, light spots, blush, lip, hair, hair dark, hair light, brow, iris light/dark, sole, strap, board rail, fin, trims
P = {
    'coco': dict(skin='#8f5233', light='#ab6a43', blush='#b0503c', lip='#74332a', hair='#3a2027', root='#24131b', gloss='#6b3d3f', brow='#26131a', iris=('#3a1a0c', '#b5702c'), sole='#ff5d4d', strap='#fff1d8', rail='#ff5d4d', fin='#ff5d4d', trim='#ff5d4d', trim2='#fff1d8', band='#ff5d4d', flower='#ffd23c'),
    'finn': dict(skin='#ffc39c', light='#ffd6b4', blush='#ff6f56', lip='#c9543f', hair='#e8641c', root='#b9440f', gloss='#ff9a48', brow='#a8420f', iris=('#0d3a5c', '#4fb4ea'), sole='#5a3b26', strap='#2f8f4a', rail='#fff1d8', fin='#fff1d8', trim='#2f8f4a', trim2='#fff1d8', band='#2f8f4a', flower='#fff1d8'),
    'luna': dict(skin='#e8a877', light='#f7c090', blush='#ef7058', lip='#a83e38', hair='#ff7a93', root='#d64a67', gloss='#ffb4bf', brow='#8c3046', iris=('#123c22', '#5cc46a'), sole='#18294d', strap='#ff7a93', rail='#ff7a93', fin='#ff7a93', trim='#ff7a93', trim2='#18294d', band='#18294d', flower='#fff1d8'),
    'bo': dict(skin='#b57145', light='#cd8a59', blush='#cc5c3e', lip='#8a3d2c', hair='#2b1d1c', root='#1d1314', gloss='#57403a', brow='#241617', iris=('#2c1608', '#94602c'), sole='#1f6fd0', strap='#ffffff', rail='#ffffff', fin='#1f6fd0', trim='#2f9bf0', trim2='#ffffff', band='#ffffff', flower='#ff8a2c'),
    'june': dict(skin='#eab08a', light='#f8c8a4', blush='#ee7a64', lip='#b04a44', hair='#e3e8ef', root='#a3b0c0', gloss='#ffffff', brow='#9aa5b4', iris=('#1c2f57', '#7fa3ea'), sole='#23242c', strap='#ffd21f', rail='#ffd21f', fin='#23242c', trim='#ffd21f', trim2='#ffffff', band='#ffd21f', flower='#ff6a5a'),
}


# ---------------------------------------------------------------- faces. x 0.5 is the nose, y runs from the crown to the chin
def open_mouth(a, p, L, R, top, bottom, teeth=.4, gap=None):
    up = bez([L, (lerp(L[0], R[0], .3), top), (lerp(L[0], R[0], .7), top), R]); dn = bez([L, (L[0] + .012, bottom), (R[0] - .012, bottom), R])
    a.poly(up + [(x, y + .016) for x, y in dn[::-1]], p['lip']); a.poly(up + dn[::-1], '#431424'); K = Image.new('L', a.im.size, 0); ImageDraw.Draw(K).polygon(a.q([(x, y + .006) for x, y in up] + [(x, y - .008) for x, y in dn[::-1]]), fill=255)
    F = Image.new('L', a.im.size, 0); cx, w = lerp(L[0], R[0], .46), (R[0] - L[0]) * .27; q = a.q([(cx - w, lerp(top, bottom, .55)), (cx + w, bottom + .05)]); ImageDraw.Draw(F).ellipse((*q[0], *q[1]), fill=255); a.im.paste(Image.new('RGB', a.im.size, '#ff6d72'), (0, 0), ImageChops.multiply(K, F)); a.d = ImageDraw.Draw(a.im)
    a.poly([(x, y + .008) for x, y in up[3:-3]] + [(x, y + .008 + (y2 - y) * teeth) for (x, y), (_, y2) in zip(up, dn)][3:-3][::-1], '#fff9e6')
    if gap: x = lerp(L[0], R[0], gap); y = up[int(gap * 39)][1]; a.rect(x - .004, y + .008, x + .004, y + .01 + (bottom - top) * .27, '#431424')
def smile(a, p, pts, w=8, dimple=1):
    q = bez(pts); a.line([(x, y + .012) for x, y in q[8:-8]], mixc(p['skin'], p['lip'], .5), w); a.line(q, '#4a1a20', w)
    for x, y in (pts[0], pts[-1])[:dimple + 1]: s = -1 if x < .5 else 1; a.line([(x + s * .004, y - .022), (x + s * .008, y + .016)], '#4a1a20', w * .7)
def face(n, mouth, freckles=0, blush=.6):
    p = P[n]; a = Art('face', mixc(p['skin'], p['lip'], .12), p['skin']); a.soft(.5, .5, .17, .5, p['light'], .85)
    for s in (-1, 1): a.soft(.5 + s * .12, .63, .038, .075, p['blush'], blush); a.soft(.5 + s * .07, .42, .055, .075, p['lip'], .28)
    random.seed(n)
    for s in (-1, 1):
        for _ in range(freckles): r = random.uniform(.0016, .0036); a.oval(.5 + s * random.uniform(.085, .16), random.uniform(.55, .655), r, r * 2, mixc(p['skin'], '#b2471f', .7))
    mouth(a, p); return a.done(.8)
FACE = {
    'coco': lambda: face('coco', lambda a, p: open_mouth(a, p, (.405, .705), (.595, .705), .735, .95, .36)),
    'finn': lambda: face('finn', lambda a, p: open_mouth(a, p, (.415, .735), (.592, .70), .745, .885, .5, .45), 15, .75),
    'luna': lambda: face('luna', lambda a, p: smile(a, p, [(.43, .775), (.48, .85), (.56, .83), (.592, .725)]), 5, .5),
    'bo': lambda: face('bo', lambda a, p: open_mouth(a, p, (.402, .715), (.598, .70), .73, .93, .5), 0, .45),
    'june': lambda: face('june', lambda a, p: (smile(a, p, [(.4, .73), (.45, .87), (.55, .87), (.6, .73)], 9), [a.line(bez([(.5 + s * .108, .665), (.5 + s * .122, .70), (.5 + s * .12, .75)]), mixc(p['skin'], p['lip'], .45), 4) for s in (-1, 1)]), 0, .7),
}


# ---------------------------------------------------------------- cloth. Body pictures: x 0.5 is the front, y 0 the top
def bloom(a, x, y, r, c, f, k=1, t0=0):
    for i in range(5):
        t = t0 + i * tau / 5; q = bez([(0, 0), (-.72, .55), (-.55, 1.08), (0, .9), (.55, 1.08), (.72, .55), (0, 0)], 14); a.poly([(x + r * (u * cos(t) - v * sin(t)), y + r * k * (u * sin(t) + v * cos(t))) for u, v in q], c)
    a.oval(x, y, r * .24, r * .24 * k, f)
def skin(n, key): p = P[n]; a = Art(key, p['skin'], mixc(p['skin'], p['light'], .5)); a.soft(.5, .06, .6, .1, p['blush'], .25); return a
def suit(n, c, front=.36, back=.3, strap=.05):
    """Racer-back swimsuit: straps over the shoulders, high enough to run and dive in."""
    p = P[n]; a = skin(n, 'torso')
    deep = lambda x: .43 if abs(x - .5) < .08 else .43 - .33 * min(1, (abs(x - .5) - .08) / .03) if abs(x - .5) < .11 else .5 if .16 < abs(x - .5) < .36 else .3
    a.poly([(0, 1)] + [(x, deep(x)) for x in np.linspace(0, 1, 300)] + [(1, 1)], c)
    for s in (-1, 1): a.poly([(.5 + s * .09, -.01), (.5 + s * .16, -.01), (.5 + s * .17, .52), (.5 + s * .08, .52)], c); a.poly([(.5 + s * .37, -.01), (.5 + s * .43, -.01), (.5 + s * .5, .4), (.5 + s * .36, .52)], c)
    return a
def art(n):
    p = P[n]; A = {'face': FACE[n](), 'skin': skin(n, 'skin').done(.9)}; torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':
        torso = suit(n, '#ff5d4d'); [torso.poly([(.5 + s * .16, 1), (.5 + s * .24, 1), (.5 + s * .27, .42), (.5 + s * .21, .42)], '#fff1d8') for s in (-1, 1)]; low = Art('bottom', '#ff5d4d', '#e8402f'); [low.rect(x - .035, 0, x + .035, 1, '#fff1d8') for x in (.25, .75)]
    if n == 'june':
        torso = suit(n, '#ffd21f'); low = Art('bottom', '#ffd21f', '#f7b80a')
        for a, y0 in ((torso, .5), (low, 0)):
            for i in range(9):
                for j in range(4): y = y0 + j * .24 + .1; a.oval((i + .5 * (j % 2)) / 9 + .03, y, .021, .042, '#ffffff') if y < 1 else None
    if n == 'finn':      # yesterday's tank top is still visible
        torso.soft(.5, .1, 2, .55, '#ff7a5c', .75); torso.poly([(0, 1), (0, .36), (.22, .5), (.28, .5), (.36, .05), (.41, .05), (.5, .42), (.59, .05), (.64, .05), (.72, .5), (.78, .5), (1, .36), (1, 1)], '#ffd3b2'); torso.line([(.5, .66), (.5, .7)], '#e79a72', 5); arm.soft(.5, .3, 2, .5, '#ff7a5c', .7)
        low = Art('bottom', '#38a457', '#207a3c'); random.seed(3); [low.poly([(x, .62), (x + .02, .2), (x + .04, .62)], '#fff1d8') for x in np.arange(0, 1, .125)]; [low.oval(x + .02, .7, .02, .04, '#fff1d8') for x in np.arange(0, 1, .125)]; low.rect(0, .88, 1, .94, '#fff1d8')
    if n == 'luna':
        torso = Art('torso', '#1f3564', '#18294d'); [torso.poly([(.5 + s * .13, 1.0), (.5 + s * .3, 1.0), (.5 + s * .26, .3), (.5 + s * .2, .3)], '#ff7a93') for s in (-1, 1)]; torso.rect(0, 0, 1, .1, '#ff7a93'); torso.line([(.5, .1), (.5, .62)], '#c9d4ea', 3); bloom(torso, .41, .42, .028, CREAM, '#ff7a93', 2)
        arm.rect(0, 0, 1, .47, '#1f3564'); arm.rect(0, .43, 1, .48, '#ff7a93'); low = Art('bottom', '#1f3564', '#18294d'); [low.poly([(x - .05, 0), (x + .05, 0), (x + .06, 1), (x - .06, 1)], '#ff7a93') for x in (.25, .75)]
    if n == 'bo':
        torso = Art('torso', '#ffffff', '#eef3fa'); torso.rect(0, 0, 1, .13, '#2f9bf0'); torso.poly([(0, .56), (1, .56), (1, .72), (0, .72)], '#2f9bf0'); torso.poly([(0, .77), (1, .77), (1, .82), (0, .82)], '#ff8a2c'); arm.rect(0, 0, 1, .52, '#2f9bf0'); arm.rect(0, .46, 1, .53, '#ffffff')
        low = Art('bottom', '#2f9bf0', '#1f6fd0'); random.seed(6)
        for i in range(7):
            x, y = i / 7 + .06, (.36, .66)[i % 2]
            for t in np.linspace(-1.5, 1.5, 6): low.line(bez([(x, y), (x + .03 * sin(t), y - .11 * cos(t)), (x + .058 * sin(t), y - .1 * cos(t) + .05)]), '#ffffff', 5)
        low.rect(0, .9, 1, 1, '#ff8a2c')
    A['torso'], A['arm'], A['bottom'] = torso.done(1.6), arm.done(.9), low.done(1.6)
    h = Art('hair', p['gloss'], p['root']); h.soft(.5, .55, 1, .5, p['hair'], .95); random.seed(n)
    for i in range(46): x = random.random(); h.line(bez([(x, 0), (x + .04, .33), (x - .05, .6), (x, 1)], 12), mixc(p['hair'], random.choice([p['gloss'], p['root']]), .35), random.choice([1, 2, 3]))
    A['hair'] = h.done(.8)
    e = Art('eye', p['iris'][0], p['iris'][1]); random.seed(5)
    for i in range(90): t = random.random() * tau; r = random.uniform(.31, .46); e.line([(.5 + .2 * cos(t), .5 + .2 * sin(t)), (.5 + r * cos(t), .5 + r * sin(t))], mixc(p['iris'][0], p['iris'][1], random.random()), 1.5)
    e.oval(.5, .47, .31, .34, '#0f0a1c'); e.oval(.32, .265, .12, .12, '#ffffff'); e.oval(.645, .67, .047, .047, '#d9fbff'); A['eye'] = e.done(.3)
    A['hat'] = hat(n).done(1.4); A['deck'] = deck(n).done(1.1)
    for k in SWATCH: A[k] = Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or p[k]).done(.8)
    return A
def hat(n):      # x runs around the hat, y from the middle of the crown (0) to the brim (1)
    a = Art('hat', '#2f9bf0'); [a.rect(i / 8, 0, i / 8 + 1 / 16, .55, '#ffffff') for i in range(8)]; a.rect(0, .5, 1, .62, '#ff8a2c'); a.rect(0, .62, 1, 1, '#2f9bf0'); [a.rect(0, y, 1, y + .02, '#ffffff') for y in (.72, .82, .92)]; return a


# ---------------------------------------------------------------- boards: nose at the top, both sides use the whole picture
def deck(n):
    if n == 'coco':
        a = Art('deck', CREAM, '#fff0d2')
        for y, h, c in ((.0, .15, '#ff5d4d'), (.18, .03, '#ffd23c'), (.60, .035, '#ffd23c'), (.665, .12, '#ff5d4d'), (.815, .03, '#ffd23c'), (.88, .12, '#ff5d4d')): a.poly([(x, y + .02 * sin(x * tau)) for x in np.linspace(0, 1, 30)] + [(x, y + h + .02 * sin(x * tau)) for x in np.linspace(1, 0, 30)], c)
        bloom(a, .5, .4, .4, '#ff5d4d', '#ffd23c', .5)
    if n == 'finn':
        a = Art('deck', '#2f8f4a', '#20743a'); a.rect(.42, 0, .58, 1, CREAM); a.rect(.47, 0, .53, 1, '#c98a4a'); [a.poly([(0, y + .1), (.5, y), (1, y + .1), (1, y + .17), (.5, y + .07), (0, y + .17)], CREAM) for y in (.2, .34)]; [bloom(a, x, y, .13, '#7fd08c', CREAM, .5, x) for x, y in ((.2, .66), (.82, .74), (.2, .85), (.85, .58), (.8, .9))]
    if n == 'luna':
        a = Art('deck', '#18294d', '#22417c'); a.oval(.5, .34, .4, .2, '#ff7a93'); [a.rect(0, y, 1, y + h, '#18294d') for y, h in ((.36, .012), (.4, .018), (.445, .024), (.5, .04))]
        for y, c in ((.62, '#ff7a93'), (.7, '#ffb9c4'), (.78, '#ff7a93')): a.line([(x, y + .022 * sin(x * tau * 1.5)) for x in np.linspace(-.05, 1.05, 40)], c, 20)
        random.seed(8); [a.oval(random.random(), random.uniform(.02, .16), .008, .004, CREAM) for _ in range(16)]
    if n == 'bo':
        a = Art('deck', '#49b4ff', '#2f9bf0'); a.rect(.0, .0, 1, .13, '#ffffff'); a.rect(.44, 0, .56, 1, '#ffffff'); a.poly([(0, .52), (1, .4), (1, .52), (0, .64)], '#ff8a2c'); a.poly([(0, .67), (1, .55), (1, .58), (0, .7)], '#ffffff'); a.rect(0, .88, 1, 1, '#ffffff')
    if n == 'june':
        a = Art('deck', '#ffffff')
        for i in range(6):
            for j in range(17):
                if (i + j) % 2: a.rect(i / 6, j / 17, (i + 1) / 6, (j + 1) / 17, '#23242c')
        a.oval(.5, .42, .34, .17, '#ffd21f'); bloom(a, .5, .42, .25, '#ffffff', '#ff6a5a', .5)
    return a


if __name__ == '__main__':
    import mouth; os.path.exists(OUT + '/surfer-base.png') or mouth.main()      # his picture with the lower mouth
    kip, orm = Image.open(OUT + '/surfer-base.png').convert('RGB'), Image.open(KIP + '/surfer-orm.png').convert('RGB'); C = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); C.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in NEW:
        X, Y = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); C.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * (.62 if n == 'coco' and k in ('hair', 'root') else ROUGH.get(k, .55))), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))
    C.save(OUT + '/surfer-crowd-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-crowd-orm.png'); assert np.array_equal(np.asarray(C)[:2048, :2048], np.asarray(kip)); print('approved surfer copied pixel for pixel')
