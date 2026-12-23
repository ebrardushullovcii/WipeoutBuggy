"""Draws the Beachcomber's pictures for the three maps: python paint.py [coast|desert|dam]. Needs Pillow and NumPy. The finished maps are committed.
The lettering is the game's own font, ../../screens/fonts/BowlbyOne-Regular.ttf. No image generators and no brands."""
import os, random, sys
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from regions import R
FONT = os.path.join(HERE, '../../screens/fonts/BowlbyOne-Regular.ttf'); PAD, SS = 4, 2      # the UVs stay PAD pixels away from the edge of a region


def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) if isinstance(c, str) else np.array(c, float)
def mix(a, b, t): return '#%02x%02x%02x' % tuple(int(round(v)) for v in rgb(a) * (1 - t) + rgb(b) * t)
def bez(p, n=40): return [tuple(sum(comb(len(p) - 1, j) * t ** j * (1 - t) ** (len(p) - 1 - j) * q[i] for j, q in enumerate(p)) for i in (0, 1)) for t in np.linspace(0, 1, n)]


class Art:
    """One region. Coordinates are 0-1 from the top left, line widths in pixels of the finished picture."""
    def __init__(s, key, top, bottom=None):
        s.key = key; w, h = R[key][2:]; s.w, s.h = w * SS, h * SS; t = np.linspace(0, 1, s.h)[:, None, None]
        s.im = Image.fromarray(np.uint8(np.broadcast_to(rgb(top) * (1 - t) + rgb(bottom or top) * t, (s.h, s.w, 3)))); s.d = ImageDraw.Draw(s.im); s.kx = s.ky = 1; s.pad = 2 * PAD / w, 2 * PAD / h
    def q(s, pts): return [((PAD + x * (R[s.key][2] - 2 * PAD)) * SS, (PAD + y * (R[s.key][3] - 2 * PAD)) * SS) for x, y in pts]
    def poly(s, pts, c): s.d.polygon(s.q(pts), c)
    def oval(s, x, y, a, b, c): p, r = s.q([(x - a, y - b), (x + a, y + b)]); s.d.ellipse((*p, *r), c)
    def rect(s, a, b, c, d, col): p, r = s.q([(a, b), (c, d)]); s.d.rectangle((*p, *r), col)
    def line(s, pts, c, w):
        q = s.q(pts); w *= SS; s.d.line(q, c, max(1, int(w)), joint='curve')
        for x, y in (q[0], q[-1]): s.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), c)
    def dash(s, pts, c, w, on=9, off=7):
        """A seam: short stitches along a line."""
        q = s.q(pts); walk = 0
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            L = hypot(x1 - x0, y1 - y0); t = 0
            while t < L:
                k = walk % ((on + off) * SS); e = min(L, t + ((on * SS - k) if k < on * SS else (on + off) * SS - k) + .01)
                if k < on * SS: s.d.line((x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L, x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L), c, int(w * SS))
                walk += e - t; t = e
    def soft(s, x, y, a, b, c, k):
        yy, xx = np.mgrid[0:s.h // 4, 0:s.w // 4]; g = k * np.exp(-((xx * 4 / s.w - x) / a) ** 2 - ((yy * 4 / s.h - y) / b) ** 2); m = Image.fromarray(np.uint8(g.clip(0, 1) * 255)).resize((s.w, s.h), Image.BICUBIC); s.im.paste(Image.new('RGB', s.im.size, tuple(int(v) for v in rgb(c))), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def text(s, x, y, size, t, c, turn=0, edge=0, edgecol='#000000'):
        f = ImageFont.truetype(FONT, int(size * SS)); (px, py), = s.q([(x, y)]); L = Image.new('RGBA', s.im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((px, py), t, c, font=f, anchor='mm', stroke_width=int(edge * SS), stroke_fill=edgecol)
        if turn: L = L.rotate(turn, Image.BICUBIC, center=(px, py))
        s.im.paste(L, (0, 0), L); s.d = ImageDraw.Draw(s.im)


def field(rng, w, h, k): a = rng.normal(size=(max(2, h // k), max(2, w // k))).astype('f'); return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))
class Sheet:
    def __init__(s): s.color = Image.new('RGB', (2048, 2048), '#1c3a58'); s.orm = Image.new('RGB', (2048, 2048), (255, 140, 0)); s.rng = np.random.default_rng(5)
    def add(s, a, rough=.5, metal=0, grain=1.0, glow=0):
        """Red of the second picture is how much a spot glows, green its roughness, blue its metal."""
        x, y, w, h = R[a.key]; p = np.asarray(a.im.resize((w, h), Image.LANCZOS)).astype(float)
        for k, m in ((1, 2.0), (4, 1.6), (18, 2.4), (49, 2.4)): p += grain * m * field(s.rng, w, h, k)[..., None]
        s.color.paste(Image.fromarray(np.uint8(p.clip(0, 255))), (x, y)); o = np.zeros((h, w, 3), np.uint8); o[..., 0] = round(255 * glow); o[..., 1] = np.uint8((rough + .02 * field(s.rng, w, h, 9) + .025 * field(s.rng, w, h, 40)).clip(.04, 1) * 255); o[..., 2] = round(255 * metal); s.orm.paste(Image.fromarray(o), (x, y))


# ---------------------------------------------------------------- colours. swatch: (top, bottom, roughness, metal)
SKIN, LIGHT, BURN, LIP = '#f2a27c', '#ffbf98', '#f0604a', '#b8483a'
COMMON = {'nose': ('#ff7a62', '#e2473a', .4), 'nostril': ('#a83a30', '#a83a30', .6), 'lash': ('#3a1a1c', '#2a1014', .5), 'white': ('#ffffff', '#f4f6f4', .28), 'brow': ('#ffffff', '#dfe4ea', .6), 'hair': ('#ffffff', '#d7dde6', .55), 'hairdk': ('#ccd3dc', '#aab4c2', .6), 'zinc': ('#ffffff', '#e9f3f6', .35),
          'steel': ('#eef3f7', '#a9b6c2', .22, .8), 'spoon': ('#ffffff', '#c2ccd6', .12, .9), 'brass': ('#ffd873', '#c98a22', .25, .7), 'violet': ('#8a3cf5', '#5c1fd0', .25, 0, .12), 'magenta': ('#a94bff', '#7a2bea', .22, 0, .15), 'lilac': ('#d9a6ff', '#b56cff', .2, 0, .2), 'glow': ('#fff2ff', '#d9a8ff', .4, 0, 1), 'ink': ('#1a2436', '#0b1322', .5), 'blade': ('#f2f6fa', '#aebac6', .18, .85), 'neck': (SKIN, SKIN, .5), 'hand': (LIGHT, SKIN, .5),
          'horn': ('#ffdf85', '#c8821c', .22, .55), 'cap2': ('#fffbe0', '#ffe27a', .15, 0, .9), 'phone2': ('#ff9a3c', '#f2792a', .3), 'lamp': ('#7a1d1d', '#4c0f12', .15), 'lampon': ('#ff6a4a', '#ff2a1c', .2, 0, 1), 'cord': ('#e8c48a', '#b98a4c', .8), 'rope': ('#e4bd80', '#b0803f', .85)}
LOOK = {
    'coast': {'sock': ('#fffdf6', '#e8e6dc', .85), 'sockband': ('#f2493a', '#d2332a', .8), 'sole': ('#6a4028', '#4c2c1a', .8), 'sandal': ('#a8683a', '#7e4a26', .6), 'belt': ('#fff2d8', '#e8d3a8', .7), 'trim': ('#fff2d8', '#e6d2a6', .7), 'pocket': ('#2fb8ac', '#14857f', .75), 'flap': ('#fff2d8', '#ecd8ae', .7),
              'phone': ('#ff8a2e', '#e85a12', .28), 'cushion': ('#33425a', '#1a2538', .8), 'band': ('#ff8a2e', '#e25510', .35), 'hose': ('#27b3a6', '#0f7f79', .45), 'hosedk': ('#0f7f79', '#0a5f5c', .5), 'shaft': ('#fff6e4', '#e6d8bc', .35), 'joint': ('#2c3d58', '#16223a', .4), 'rim': ('#22314c', '#111b2e', .55), 'strap': ('#9a5a30', '#6c3a1c', .65), 'inside': ('#2b2f7a', '#171a4c', .9), 'lining': ('#0f6f6b', '#0b5552', .8),
              'hatband': ('#f2493a', '#c9302a', .7), 'lure': ('#ffd23c', '#f0a010', .3), 'lure2': ('#f2493a', '#c22a24', .3), 'bottle': ('#ffd23c', '#f5a80e', .35), 'cap': ('#ffffff', '#e4e8ea', .35), 'seam': ('#fff2d8', '#e8d3a8', .8), 'handle': ('#a8683a', '#7e4a26', .6), 'leaf': ('#3fae5a', '#1f7a3a', .7), 'leaf2': ('#e8b04a', '#c07e20', .7)},
    'desert': {'sock': ('#8a5a38', '#5e3a22', .7), 'sockband': ('#c08a5a', '#8c5c34', .7), 'sole': ('#33241c', '#1e140e', .8), 'sandal': ('#6e4428', '#4a2c18', .65), 'belt': ('#4a3222', '#2e1d12', .6), 'trim': ('#ffffff', '#dfe6e8', .7), 'pocket': ('#3a5f96', '#223f6c', .8), 'flap': ('#ffe08a', '#e8b83c', .7),
               'phone': ('#22c2c0', '#0b8a90', .28), 'cushion': ('#33425a', '#1a2538', .8), 'band': ('#22c2c0', '#0b8a90', .35), 'hose': ('#2c4f86', '#1a3560', .45), 'hosedk': ('#1a3560', '#122544', .5), 'shaft': ('#c79a62', '#8e6434', .7), 'joint': ('#2c3d58', '#16223a', .4), 'rim': ('#ffd873', '#c98a22', .25, .7), 'strap': ('#5a3a24', '#3c2414', .65), 'inside': ('#2b2f7a', '#171a4c', .9), 'lining': ('#223f6c', '#182c4e', .8),
               'hatband': ('#22c2c0', '#0b8a90', .7), 'lure': ('#ffd23c', '#f0a010', .3), 'lure2': ('#ffffff', '#dfe6e8', .3), 'bottle': ('#ffe08a', '#e8b83c', .35), 'cap': ('#8a5a38', '#5e3a22', .6), 'seam': ('#ffffff', '#dfe6e8', .8), 'handle': ('#8e6434', '#5e3f1e', .7), 'leaf': ('#6aa84a', '#3e7a2c', .7), 'leaf2': ('#ffffff', '#d8dde4', .7), 'hair': ('#dfe2e6', '#a7adb6', .65), 'hairdk': ('#b2b8c0', '#868d98', .7), 'brow': ('#eceef0', '#b8bec6', .65)},
    'dam': {'sock': ('#2f9a6a', '#14694a', .22), 'sockband': ('#fff2d8', '#e6d2a6', .3), 'sole': ('#fff2d8', '#dcc79c', .6), 'sandal': ('#1f7a56', '#105a3e', .3), 'belt': ('#fff2d8', '#e4cfa4', .8), 'trim': ('#fff2d8', '#e4cfa4', .85), 'pocket': ('#8c2f4a', '#661c34', .9), 'flap': ('#fff2d8', '#e4cfa4', .85),
            'phone': ('#3a66c8', '#234290', .28), 'cushion': ('#33425a', '#1a2538', .8), 'band': ('#3a66c8', '#234290', .35), 'hose': ('#fff2d8', '#dcc79c', .5), 'hosedk': ('#c9b384', '#a08a5c', .5), 'shaft': ('#8a5230', '#5e341c', .5), 'joint': ('#2c3d58', '#16223a', .4), 'rim': ('#ffd873', '#b87c1e', .25, .7), 'strap': ('#fff2d8', '#dcc79c', .8), 'inside': ('#2b2f7a', '#171a4c', .9), 'lining': ('#fff2d8', '#e0caa0', .9),
            'hatband': ('#ffffff', '#dfeee8', .9), 'lure': ('#ffd23c', '#f0a010', .3), 'lure2': ('#ff9db4', '#ee6f90', .3), 'bottle': ('#7fd0f0', '#3f9cd0', .35), 'cap': ('#ffffff', '#e4e8ea', .35), 'seam': ('#ffffff', '#dfe6e8', .8), 'handle': ('#8a5230', '#5e341c', .5), 'leaf': ('#e8792a', '#c24a14', .7), 'leaf2': ('#f2b83a', '#d08a14', .7)},
}


# ---------------------------------------------------------------- the body
def face(where):
    a = Art('face', mix(SKIN, BURN, .22), SKIN); a.soft(.5, .5, .17, .5, LIGHT, .55); a.soft(.5, .60, .16, .15, BURN, .38)
    for s in (-1, 1): a.soft(.5 + s * .125, .665, .04, .08, BURN, .85); a.soft(.5 + s * .07, .42, .05, .07, LIP, .30); a.soft(.5 + s * .3, .55, .1, .3, BURN, .3)
    ink = mix(SKIN, LIP, .62)
    for s in (-1, 1):      # thirty years of looking at the ground in the sun
        for k, (dy, L) in enumerate(((-.035, .020), (.0, .026), (.035, .020))): a.line(bez([(.5 + s * .148, .50 + dy), (.5 + s * (.148 + L * .6), .50 + dy * 1.5), (.5 + s * (.148 + L), .50 + dy * 2.1)], 12), ink, 3)
        a.line(bez([(.5 + s * .045, .615), (.5 + s * .075, .655), (.5 + s * .115, .625)], 14), ink, 3); a.line(bez([(.5 + s * .105, .72), (.5 + s * .125, .78), (.5 + s * .115, .85)], 14), ink, 3.5)
    for y, w in ((.17, .10), (.215, .12), (.26, .09)): a.line(bez([(.5 - w, y + .012), (.5 - w * .3, y - .018), (.5 + w * .3, y + .02), (.5 + w, y)], 20), ink, 3)
    # the grin, well below the nose: one gap, one gold tooth
    up = bez([(.415, .800), (.465, .845), (.535, .845), (.585, .795)]); dn = bez([(.415, .800), (.43, .955), (.57, .955), (.585, .795)])
    a.poly(up + [(x, y + .014) for x, y in dn[::-1]], LIP); a.poly(up + dn[::-1], '#431424'); a.oval(.5, .925, .035, .022, '#ff6d72')
    teeth = [(x, y + .004) for x, y in up[3:-3]] + [(x, y + .006 + (y2 - y) * .46) for (x, y), (_, y2) in zip(up, dn)][3:-3][::-1]; a.poly(teeth, '#fff9e6')
    for x in (.445, .470, .496, .522, .548): a.line([(x, .815), (x, .875)], '#d9c8a8', 1.6)
    a.rect(.497, .826, .521, .888, '#431424'); a.rect(.4715, .826, .495, .880, '#ffc83c')
    return a
def skin(key): a = Art(key, SKIN, mix(SKIN, LIGHT, .6)); a.soft(.5, .05, .7, .14, BURN, .35); return a
def eye(top='#0d3a5c', low='#4fb4ea'):
    a = Art('eye', top, low); random.seed(5)
    for i in range(90): t = random.random() * tau; r = random.uniform(.31, .46); a.line([(.5 + .2 * cos(t), .5 + .2 * sin(t)), (.5 + r * cos(t), .5 + r * sin(t))], mix(top, low, random.random()), 1.5)
    a.oval(.5, .47, .29, .32, '#0f0a1c'); a.oval(.32, .265, .12, .12, '#ffffff'); a.oval(.645, .67, .047, .047, '#d9fbff'); return a
def plaid(a, base, dark, light, nx, ny, w=.32):
    """Crossing bands and thin lines, like an old bathrobe."""
    for i in range(nx): a.rect((i + .1) / nx, 0, (i + .1 + w) / nx, 1, mix(base, dark, .55))
    for j in range(ny):
        for i in range(nx): a.rect(i / nx, (j + .1) / ny, (i + 1) / nx, (j + .1 + w) / ny, mix(base, dark, .55)); a.rect((i + .1) / nx, (j + .1) / ny, (i + .1 + w) / nx, (j + .1 + w) / ny, dark)
    for i in range(nx): a.rect((i + .72) / nx, 0, (i + .77) / nx, 1, light)
    for j in range(ny): a.rect(0, (j + .72) / ny, 1, (j + .78) / ny, light)
def body(where, sheet):
    sheet.add(face(where), .52, grain=.6); sheet.add(eye(), .2, grain=.3); sheet.add(skin('skin'), .5, grain=.7)
    torso, arm, leg = skin('torso'), skin('arm'), skin('leg')
    if where == 'coast':
        torso.soft(.5, .2, .11, .35, BURN, .7); torso.line(bez([(.488, .70), (.5, .735), (.512, .70)], 10), mix(SKIN, LIP, .6), 4); random.seed(4)      # burned where the vest is open, a belly button, and the last hairs on his chest
        for i in range(13): x, y = .5 + random.uniform(-.055, .055), random.uniform(.24, .46); torso.line(bez([(x, y), (x + random.uniform(-.012, .012), y + .03), (x + random.uniform(-.02, .02), y + .06)], 8), '#ffffff', 2.2)
        arm.soft(.5, .35, 2, .4, BURN, .5); leg.soft(.5, .55, 2, .16, BURN, .45)
        low = Art('bottom', '#ff7a5e', '#ea4c3c'); low.rect(0, .84, 1, .93, '#fff2d8'); [low.line(bez([(x, .0), (x + .012, .35), (x - .008, .62)], 12), '#dd4536', 2.5) for x in (.1, .3, .46, .62, .84)]
        for i in range(9):      # little anchors
            x, y = (i + .5) / 9, (.36, .58)[i % 2]; low.line([(x, y - .09), (x, y + .09)], '#fff2d8', 3.5); low.line(bez([(x - .022, y + .03), (x - .015, y + .13), (x + .015, y + .13), (x + .022, y + .03)], 14), '#fff2d8', 3.5); low.line([(x - .012, y - .045), (x + .012, y - .045)], '#fff2d8', 3.5)
    elif where == 'desert':
        # long johns he has worn since the gold rush
        for a in (torso, arm, leg):
            a.__init__(a.key, '#fff6e2', '#ead9b6'); n = 40
            for i in range(n): a.line([((i + .5) / n, 0), ((i + .5) / n, 1)], '#e2cfa8', 1.6)
        torso.line([(.5, 0), (.5, 1)], '#c9ae7c', 3); [torso.oval(.5, y, .011, .022, '#22a2a6') for y in (.16, .34, .52, .70, .88)]; arm.rect(0, .90, 1, 1, '#d8c194'); leg.rect(.30, .40, .72, .62, '#9ac3e6'); leg.dash([(.31, .42), (.71, .42), (.71, .60), (.31, .60), (.31, .42)], '#ffffff', 3)
        low = Art('bottom', '#4a76b4', '#2a4a80'); [low.line([(x, 0), (x, 1)], '#7fa4d6', 2) for x in (.02, .25, .5, .75, .98)]; low.rect(0, .86, 1, 1, '#6f98d0'); low.dash([(0, .84), (1, .84)], '#ffe08a', 3)
    else:
        low = Art('bottom', '#ffffff', '#e8eef2')      # under the bathrobe: his best underpants, with ducks
        for i in range(8): x, y = (i + .5) / 8, (.35, .62)[i % 2]; low.oval(x, y, .021, .075, '#ffc832'); low.oval(x + .016, y - .09, .012, .05, '#ffc832'); low.poly([(x + .026, y - .10), (x + .038, y - .08), (x + .026, y - .06)], '#f2792a')
        low.rect(0, .9, 1, 1, '#3a66c8'); arm = Art('arm', '#9c3652', '#7a2440'); plaid(arm, '#8c2f4a', '#5c1a32', '#f2d9a8', 4, 5); arm.rect(0, .84, 1, 1, '#fff2d8'); torso.soft(.5, .3, .1, .4, BURN, .3); random.seed(4)
        for i in range(13): x, y = .5 + random.uniform(-.055, .055), random.uniform(.2, .42); torso.line(bez([(x, y), (x + random.uniform(-.012, .012), y + .03), (x + random.uniform(-.02, .02), y + .06)], 8), '#ffffff', 2.2)
    for a, r in ((torso, .55), (arm, .55), (leg, .55), (low, .7)): sheet.add(a, r, grain=.8)


# ---------------------------------------------------------------- hat, vest and sack
def folds(a, n, y0, y1, c, w, seed=1):
    random.seed(seed)
    for i in range(n): x = (i + random.uniform(.2, .8)) / n; L = random.uniform(.55, 1) * (y1 - y0); a.line(bez([(x, y0), (x + random.uniform(-.004, .004), y0 + L * .5), (x + random.uniform(-.008, .008), y0 + L)], 10), c, w * random.uniform(.6, 1.2))
def hat(where):
    if where == 'coast':
        a = Art('hat', '#fff0cc', '#e6c88e'); [a.dash([(0, y), (1, y)], '#c9a466', 2.6, 8, 6) for y in (.55, .62, .70, .78, .86, .94)]; [a.line([(x, 0), (x, .5)], '#d9b87c', 2.5) for x in (0, .25, .5, .75, 1)]
        return a
    if where == 'desert':
        a = Art('hat', '#6b84a4', '#3f5674'); a.soft(.3, .8, .08, .2, '#8fa8c6', .5); a.soft(.7, .7, .1, .25, '#2f435e', .5); [a.dash([(0, y), (1, y)], '#a9c0da', 2.4, 10, 8) for y in (.9,)]; a.rect(.60, .60, .70, .84, '#ffe08a'); a.dash([(.605, .62), (.695, .62), (.695, .82), (.605, .82), (.605, .62)], '#ffffff', 2.6); return a
    a = Art('hat', '#aee6cc', '#6fc6a4')      # a towel
    for i in range(9): a.rect(0, (i + .15) / 9, 1, (i + .42) / 9, '#ffffff')
    return a
def coat(where):
    if where == 'coast':
        a = Art('coat', '#27b0a4', '#128079'); a.rect(0, .92, 1, 1, '#fff2d8'); [a.dash([(0, y), (1, y)], '#7fe0d6', 2.4) for y in (.89, .06)]; [a.dash([(x, .06), (x, .89)], '#7fe0d6', 2.4) for x in (.2, .8)]; return a
    if where == 'desert':
        a = Art('coat', '#3a5f96', '#223f6c'); [a.dash([(0, y), (1, y)], '#9db8de', 2.4) for y in (.93, .06)]; return a
    a = Art('coat', '#8c2f4a', '#7a2440'); plaid(a, '#8c2f4a', '#5c1a32', '#f2d9a8', 14, 7); return a
def cloth(where):
    """Once around the sack. y 0 is the neck, 1 the bottom."""
    if where == 'coast':
        a = Art('cloth', '#fffaf0', '#f0e6d2'); n = 12
        for i in range(n): a.poly([((i + .02 + .012 * sin(y * 9 + i)) / n, y) for y in np.linspace(0, 1, 30)] + [((i + .53 + .012 * sin(y * 7 + i * 2)) / n, y) for y in np.linspace(1, 0, 30)], '#1f7ee0')
        for i in range(n): a.line([((i + .02) / n, 0), ((i + .02) / n, 1)], '#0f5cb4', 2); a.line([((i + .53) / n, 0), ((i + .53) / n, 1)], '#0f5cb4', 2)
    elif where == 'desert':
        a = Art('cloth', '#fff6e2'); random.seed(12); nx, ny = 14, 6; P = ['#1fb4b2', '#fff3d6', '#ffd23c', '#2c5fa8', '#ffffff', '#5fae56', '#8fd2ee']; last = {}
        for j in range(ny):
            for i in range(nx):
                c = random.choice([p for p in P if p not in (last.get((i - 1, j)), last.get((i, j - 1)), last.get((0, j)) if i == nx - 1 else None)]); last[i, j] = c; x, y, w, h = i / nx, j / ny, 1 / nx, 1 / ny; a.rect(x, y, x + w, y + h, c); q = mix(c, '#ffffff' if c not in ('#ffffff', '#fff3d6') else '#1fb4b2', .55); k = random.randrange(5)
                if k == 0: [a.oval(x + w * u, y + h * v, w * .10, h * .10, q) for u in (.25, .5, .75) for v in (.25, .5, .75)]
                if k == 1: [a.rect(x + w * (u + .02), y, x + w * (u + .12), y + h, q) for u in (.1, .35, .6, .85)]
                if k == 2: a.poly([(x + w * .5, y + h * .15), (x + w * .85, y + h * .5), (x + w * .5, y + h * .85), (x + w * .15, y + h * .5)], q)
                if k == 3: [a.rect(x, y + h * v, x + w, y + h * (v + .1), q) for v in (.15, .45, .75)]
        for i in range(nx + 1): a.dash([(i / nx, 0), (i / nx, 1)], '#1a2c4a', 4.5, 12, 9)
        for j in range(1, ny): a.dash([(0, j / ny), (1, j / ny)], '#1a2c4a', 4.5, 12, 9)
    else:
        a = Art('cloth', '#ffffff', '#eef0f6'); random.seed(9)
        for i in range(46):      # grandma's best bed sheet
            x, y, r = ((i * .618) % 1), (i + .5) / 46, random.uniform(.013, .019); c = ('#4a8fe0', '#ff8fae', '#4a8fe0')[i % 3]
            for X in (x - 1, x, x + 1):
                for k in range(3): t = .6 + k * 2.1 + i; a.oval(X + r * 1.5 * cos(t), y + r * 4 * sin(t), r * .5, r * 1.1, '#6fb87a')
                for k in range(6): t = k * tau / 6 + i; a.oval(X + r * .75 * cos(t), y + r * 2.0 * sin(t), r * .55, r * 1.45, c)
                a.oval(X, y, r * .5, r * 1.33, '#ffd23c')
        a.rect(0, .0, 1, .02, '#4a8fe0')
    dark = {'coast': '#6f86a8', 'desert': '#5a6a86', 'dam': '#9aa6bf'}[where]; random.seed(2); g = Image.new('L', a.im.size, 0); d = ImageDraw.Draw(g)
    for i in range(64):      # the cloth is pulled together at the neck
        x, L, w = (i + random.uniform(.1, .9)) / 64, random.uniform(.10, .34), random.uniform(.0014, .0032); p = a.q([(x - w, 0), (x + w, 0), (x + w * .2, L), (x - w * .2, L)]); d.polygon(p, int(random.uniform(50, 130)))
    a.im.paste(Image.new('RGB', a.im.size, dark), (0, 0), g); a.d = ImageDraw.Draw(a.im); a.soft(.5, 0, 9, .07, dark, .55); a.soft(.5, 1, 9, .16, dark, .4); return a
def pieces(where, sheet):
    base, ink, st = {'coast': ('#ffd23c', '#1a2c4a', '#1a2c4a'), 'desert': ('#fff3d6', '#1a2c4a', '#1f8f92'), 'dam': ('#ffd9e2', '#7a2440', '#7a2440')}[where]
    a = Art('mine', base, mix(base, '#e08a10' if where == 'coast' else '#d8b48a', .35)); a.text(.5, .5, 108, 'MINE', ink, 2); E = [(.04, .06), (.96, .06), (.96, .94), (.04, .94), (.04, .06)]; a.dash(E, st, 5, 16, 11); sheet.add(a, .8)
    # what the ground sees least and everybody else most: the top of the detector
    hub, ring, face_ = {'coast': ('#22314c', '#fff6e4', '#ff7a1f'), 'desert': ('#22314c', '#fff6e4', '#17a9ab'), 'dam': ('#5c1a32', '#fff2d8', '#e0a83c')}[where]
    a = Art('disc', face_); a.oval(.5, .5, .47, .47, mix(face_, '#ffffff', .12)); a.oval(.5, .5, .40, .40, ring); a.oval(.5, .5, .335, .335, face_); a.oval(.5, .5, .20, .20, ring); a.oval(.5, .5, .145, .145, hub)
    for k in range(12): t = k * tau / 12; a.line([(.5 + .425 * cos(t), .5 + .425 * sin(t)), (.5 + .45 * cos(t), .5 + .45 * sin(t))], ring, 5)
    sheet.add(a, .3 if where != 'dam' else .25, 0 if where == 'coast' else .15 if where == 'desert' else .5)
    a = Art('cup', LOOK[where]['phone'][0], LOOK[where]['phone'][1]); a.oval(.5, .5, .36, .36, '#fff6e4'); a.oval(.5, .5, .285, .285, LOOK[where]['phone'][1])
    for i in range(5): a.poly([(.5 + (.21 if k % 2 == 0 else .095) * sin(k * pi / 5), .5 - (.21 if k % 2 == 0 else .095) * cos(k * pi / 5)) for k in range(10)], '#fff6e4')
    sheet.add(a, .3)
    a = Art('label', '#fff6e4'); a.oval(.5, .42, .26, .26, '#ff8a2e'); [a.poly([(.5 + .30 * cos(t - .13), .42 + .30 * sin(t - .13)), (.5 + .44 * cos(t), .42 + .44 * sin(t)), (.5 + .30 * cos(t + .13), .42 + .30 * sin(t + .13))], '#ff8a2e') for t in (k * tau / 8 for k in range(8))]; a.text(.5, .84, 21, 'SPF 2', '#1a2c4a'); sheet.add(a, .4)
    a = Art('map', '#f2dcae', '#e2c288'); a.line(bez([(.1, .8), (.3, .4), (.55, .9), (.75, .35)], 30), '#8a5a2c', 4); [a.line([(.62 + s * .14, .18), (.62 - s * .14 + .28 * 0, .46)], '#d8302a', 8) for s in (-1, 1)]; [a.line([(x, 0), (x, 1)], '#c9a468', 2) for x in (.33, .66)]; sheet.add(a, .85)
    q = {'coast': (('#ff7a5e', '#fff2d8'), ('#2fb8ac', '#ffd23c'), ('#fff2d8', '#1f7ee0')), 'desert': (('#ffd23c', '#2c5fa8'), ('#8fd2ee', '#ffffff'), ('#5fae56', '#fff3d6')), 'dam': (('#aee6cc', '#ffffff'), ('#ffd23c', '#ffffff'), ('#4a8fe0', '#ffffff'))}[where]
    for i, (c, e) in enumerate(q):
        a = Art('patch%d' % (i + 1), c, mix(c, '#000000', .12))
        if i == 0: [a.oval(x, y, .06, .06, e) for x in (.25, .5, .75) for y in (.25, .5, .75)]
        if i == 1: [a.rect(x, 0, x + .1, 1, e) for x in (.12, .37, .62, .85)]
        if i == 2: [a.rect((u + .0) / 4, v / 4, (u + 1) / 4, (v + 1) / 4, e) for u in range(4) for v in range(4) if (u + v) % 2]
        a.dash([(.08, .08), (.92, .08), (.92, .92), (.08, .92), (.08, .08)], '#1a2c4a', 5, 13, 9); sheet.add(a, .8)


def main():
    for where in (sys.argv[1:] or ['coast', 'desert', 'dam']):
        sheet = Sheet(); body(where, sheet); sheet.add(hat(where), .8); sheet.add(coat(where), .8 if where != 'dam' else .92); sheet.add(cloth(where), .82); pieces(where, sheet)
        for k in R:
            if R[k][3] == 64: c = {**COMMON, **LOOK[where]}[k]; sheet.add(Art(k, c[0], c[1]), c[2], c[3] if len(c) > 3 else 0, 1.0, c[4] if len(c) > 4 else 0)
        n = where.capitalize(); sheet.color.save(HERE + '/maps/Beachcomber_%s.png' % n, optimize=True); sheet.orm.save(HERE + '/maps/Beachcomber_%s_ORM.png' % n, optimize=True); print('painted', n)
if __name__ == '__main__': main()
