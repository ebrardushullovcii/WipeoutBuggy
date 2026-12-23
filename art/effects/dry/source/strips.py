"""Every dry strip, one function each. Give it a moment (0 to 1) and a look (0, 1), and it draws that frame. make.py puts them on sheets.

Places are in cell units: a square cell is 1 x 1, y goes up. A loop meets its own start, everything else ends empty."""
import numpy as np
from scipy.ndimage import gaussian_filter
from draw import SS, Bolts, Clay, bend, down, noise1, shrink, smooth

TAU = 2 * np.pi
STRIPS = {}


def strip(name, cell, grid, fps, loop, metres, pivot, facing='Camera', looks=1, blend='Translucent', open_ends=False):
    """metres: how wide the cell is. pivot: the point that sits on the place in the game, from the lower left corner.
    open_ends: runs over the left and right edge, so pieces can be chained."""
    def add(f):
        STRIPS[name] = dict(cell=cell, grid=grid, fps=fps, loop=loop, metres=metres, pivot=pivot, facing=facing, looks=looks, blend=blend, open_ends=open_ends, draw=f); return f
    return add


def crowd(t, n, seed, sets=2):
    """Things that are born one after the other and live for `sets` times the strip. Yields (their random numbers, age 0 to 1).

    The same ones come again in every round, so the strip still loops and each picture moves less."""
    for k in range(n):
        for j in range(sets):
            r = np.random.default_rng([seed, k]); yield r, k, ((k + r.uniform(0, .8)) / n / sets + (t + j) / sets) % 1


# ---------------------------------------------------------------- lightning

def fork(pen, at, angle, length, width, seed, n=3, core=.36):
    end = np.array(at) + length * np.array([np.cos(angle), np.sin(angle)])
    pen.line(bend((at, end), seed, .16, n), np.linspace(width, width * .1, n + 1), core)


@strip('Bolt_Link', (512, 128), (2, 8), 14, True, 8, (0, .5), 'Along', blend='Translucent', open_ends=True)
def bolt_link(t, look):
    i = int(round(t * 16)); r = np.random.default_rng(100 + i); pen = Bolts(512, 128, 128); n = 7 + i % 3
    thin = bend(((0, .5), (4, .5)), 300 + i, .066, 10); pen.line(thin, np.r_[.06, r.uniform(.04, .07, 9), .06], .3)
    line = bend(((0, .5), (4, .5)), 200 + i, .058, n); w = np.r_[.17, r.uniform(.16, .25, n - 1), .17]
    for k in r.choice(np.arange(1, n), 4, replace=False):
        up = 1 if line[k][1] > .5 else -1; a = up * r.uniform(.35, .95); fork(pen, line[k], a if r.random() < .5 else np.pi - a, r.uniform(.3, .5), w[k] * .55, 900 + i * 10 + k, 2)
    pen.line(line, w, .4)
    return pen.done(.075)


@strip('Bolt_Strike', (256, 512), (8, 2), 20, False, 6, (.5, .1), 'Upright', looks=2, blend='Translucent')
def bolt_strike(t, look):
    i = int(round(t * 8)); s = look * 50; pen = Bolts(256, 512, 256); r = np.random.default_rng(s + i); foot = np.array((.5, .1)); top = (.5 + (.12 if look else -.1), 1.96)
    if i == 0:                                      # feels its way down
        line = bend((top, (.47, .75)), s + 1, .06, 6); pen.line(line, np.linspace(.08, .015, 7), .4); fork(pen, line[3], -2.3, .3, .04, s + 2)
        return pen.done(.05)
    shape = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3}[i]; fat = {1: 1.3, 2: 1.05, 3: 1.2, 4: .8, 5: .6, 6: .42, 7: .24}[i]
    line = bend((top, foot), s + 10 * shape, .062, 7); w = np.r_[.05, .13, .17, .175, .165, .15, .135, .12] * fat
    if i <= 4:
        for k, a in ((2, -.6), (3, -2.5), (4, -.75), (5, -2.4)): fork(pen, line[k], a + r.uniform(-.2, .2), r.uniform(.26, .4) * (1 if i < 4 else .7), w[k] * .55, s + 7 * k + shape, 3)
        pen.line(line, w, .42)
    else:                                           # falls apart into short pieces that shrink
        for k in range(1, 7):
            if r.random() < {5: 0, 6: .25, 7: .5}[i]: continue
            m = (line[k] + line[k + 1]) / 2; h = (line[k + 1] - line[k]) * {5: .42, 6: .32, 7: .24}[i]; pen.line([m - h, m, m + h], [.01, w[k] * 1.3, .01], .42)
    big = {1: .42, 2: .46, 3: .4, 4: .32, 5: .22, 6: .12, 7: 0}[i]
    for k, a in enumerate(np.linspace(.2, np.pi - .2, 7)):          # the star where it hits
        L = big * (.62 + .38 * np.sin(a)) * (1 if k % 2 == 0 else .7) * r.uniform(.88, 1.1); d = np.array([np.cos(a), np.sin(a)])
        if L > .03: pen.line([foot - d * .01, foot + .45 * L * d, foot + L * d], [.05 * fat, .085 * fat, .006], .42)
    return pen.done(.05)


@strip('Shock_Ball', (256, 256), (4, 4), 15, True, 2.6, (.5, .5), blend='Translucent')
def shock_ball(t, look):
    i = int(round(t * 16)); r = np.random.default_rng(4000 + i); pen = Bolts(256, 256, 256); turn = r.uniform(0, TAU)
    for k in range(3):
        a0 = turn + k * TAU / 3 + r.uniform(-.25, .25); span = r.uniform(1.2, 1.75); n = 6; a = a0 + np.linspace(0, span, n + 1)
        rad = .29 + np.where(np.arange(n + 1) % 2 == 0, 1, -1) * r.uniform(.02, .05, n + 1); P = np.stack([.5 + rad * np.cos(a), .5 + rad * np.sin(a) * 1.08], 1)
        w = np.sin(np.linspace(.1, np.pi - .1, n + 1)) * .075 + .004
        for j in (1, 3, 5): fork(pen, P[j], a[j] + r.uniform(-.6, .6), r.uniform(.08, .16), w[j] * .6, 5000 + i * 31 + k * 7 + j, 2)
        pen.line(P, w, .42)
    return pen.done(.05)


@strip('Shock_Ring', (256, 256), (4, 4), 24, False, 10, (.5, .5), 'Ground', blend='Translucent')
def shock_ring(t, look):
    i = int(round(t * 16)); r = np.random.default_rng(6000 + i // 2); pen = Bolts(256, 256, 256); p = (i + .8) / 16; R = .07 + .35 * (1 - (1 - p) ** 2.2); n = 20
    a = np.linspace(0, TAU, n + 1) + r.uniform(0, 1); d = np.where(np.arange(n + 1) % 2 == 0, 1, -1) * r.uniform(.4, 1, n + 1) * (.014 + .034 * min(p * 3, 1)); d[-1] = d[0]
    P = np.stack([.5 + (R + d) * np.cos(a), .5 + (R + d) * np.sin(a)], 1); w = .075 * (1 - p) ** .6 + .004
    gone = np.random.default_rng(77).random(n) < smooth(.5, 1.1, p)
    for k in range(0, n, 3):
        if p < .85 and not gone[k]: fork(pen, P[k], a[k] + r.uniform(-.4, .4), .08 * (1 - p) + .035, w * .7, 6100 + i // 2 * 40 + k, 2)
    if not gone.any(): pen.line(np.vstack([P, P[1:2]]), np.full(n + 2, w), .42)
    else:                                           # pieces of the ring, each with sharp ends
        first = int(np.argmax(gone)); run = []
        for k in [(first + j) % n for j in range(1, n + 1)]:
            if gone[k]:
                if run: pen.line(np.vstack([P[run[0]], *[P[q + 1] for q in run]]), np.r_[.006, np.full(max(len(run) - 1, 0), w * 1.1), .006], .42)
                run = []
            else: run.append(k)
    return pen.done(.05)


# ---------------------------------------------------------------- sparks

def shard(pen, at, d, length, width, core=.52):
    """A kite-shaped spark, thick near its head. d: where it flies."""
    at, d = np.array(at), np.array(d) / (np.hypot(*d) + 1e-9); s = np.array([-d[1], d[0]])
    for name, k in (('body', 1), ('core', core)): pen.shape(name, [at + d * length * .3 * k, at + s * width / 2 * k, at - d * length * .7 * k, at - s * width / 2 * k])
    low = -1 if s[1] > 0 else 1; pen.shape('dark', [at + d * length * .3, at + low * s * width / 2, at - d * length * .7])


def star(pen, at, R, inner, points, turn, core=.6):
    a = turn + np.arange(points * 2) * np.pi / points; rad = np.where(np.arange(points * 2) % 2 == 0, R, inner)
    for name, k in (('body', 1), ('core', core)): pen.shape(name, [(at[0] + k * x * np.cos(b), at[1] + k * x * np.sin(b)) for x, b in zip(rad, a)])


@strip('Spark_Burst', (256, 256), (8, 4), 30, False, 3, (.5, .5), looks=2, blend='Translucent')
def spark_burst(t, look):
    r = np.random.default_rng(700 + look); pen = Bolts(256, 256, 256); p = t + .04; n = (15, 18)[look]
    a = (np.arange(n) + r.uniform(-.3, .3, n)) * TAU / n; far = r.uniform(.2, .43, n); life = r.uniform(.72, 1.05, n); wide = r.uniform(.035, .072, n)
    for k in range(n):
        q = p / life[k]
        if q >= 1: continue
        go = lambda q: far[k] * (1 - max(1 - q, 0) ** 2.4); at = lambda q: np.array([.5 + np.cos(a[k]) * go(q), .53 + np.sin(a[k]) * go(q) - .15 * q * q])
        shard(pen, at(q), at(q + .02) - at(max(q - .03, 0)), (.07 + .2 * (1 - q) ** 1.5) * min(1, .35 + q * 6) * (1 - q ** 5), wide[k] * (1 - q ** 3) ** .8)
    if t < .25: star(pen, (.5, .53), .24 * (1 - t / .25) ** .6 * (.75 + 3 * min(t, .08)), .09 * (1 - t / .25), 6 + look, .3 + look)
    return pen.done(.04, .8)


@strip('Spark_Spray', (256, 256), (4, 4), 30, True, 2.4, (.07, .5), blend='Translucent')
def spark_spray(t, look):
    pen = Bolts(256, 256, 256)
    for r, k, q in crowd(t, 24, 810, 1):
        a, far, wide = r.normal(.12, .3), r.uniform(.5, .88), r.uniform(.028, .055); at = lambda q: np.array([.06 + far * np.cos(a) * (1 - max(1 - q, 0) ** 1.5), .5 + far * np.sin(a) * (1 - max(1 - q, 0) ** 1.5) - .34 * q * q])
        shard(pen, at(q), at(q + .01) - at(max(q - .02, 0)), .05 + .14 * (1 - q) * min(1, q * 8), wide * min(1, q * 8 + .3) * (1 - q ** 3))
    flick = .075 + .02 * noise1(5)(t); star(pen, (.085, .5), flick, flick * .45, 5, t * TAU * 2)
    return pen.done(.04, .8)


@strip('Twinkle', (128, 128), (4, 4), 24, False, .8, (.5, .5), looks=2, blend='Translucent')
def twinkle(t, look):
    pen = Bolts(128, 128, 128); R = .42 * np.sin(np.pi * min((t + .08) / 1.02, 1)) ** .8
    star(pen, (.5, .5), R, R * (.24 if look == 0 else .4), 4 if look == 0 else 5, np.pi / 2 + (t - .4) * (.7 if look == 0 else 1.6), .58); return pen.done(.07, .8)


@strip('Embers', (256, 256), (4, 4), 16, True, 3, (.5, .06), 'Upright', blend='Translucent')
def embers(t, look):
    pen = Bolts(256, 256, 256)
    for r, k, q in crowd(t, 7, 955):
        x0, size, sway = np.clip(r.normal(.5, .16), .2, .8), r.uniform(.045, .085), noise1(960 + k, 3); at = lambda q: np.array([x0 + .06 * sway(q * .8) * q + (x0 - .5) * .3 * q, .07 + .82 * q ** .85])
        s = size * np.sin(np.pi * q) ** .6 * (1 - .4 * q); shard(pen, at(q), at(q + .02) - at(q), s * 1.9, s)
    return pen.done(.04, .8)


# ---------------------------------------------------------------- cold fog

def fog(c, amount, top, soft):
    """Soft and see-through, thicker in the middle, a little darker below."""
    lit, face, _ = c.light(); thick = gaussian_filter(c.thick, soft * SS); here = gaussian_filter((c.sum > 0).astype(np.float32), soft * SS); fill = lambda a: gaussian_filter(np.where(c.sum > 0, a, 0), soft * SS * .6) / np.maximum(gaussian_filter((c.sum > 0).astype(np.float32), soft * SS * .6), 1e-3)
    lit = fill(lit); cover = (1 - np.exp(-thick * amount)) * smooth(.25, .85, here) * top
    return down(light=smooth(.22, .72, lit), bright=smooth(.5, .9, lit) * .9, glow=lit * 0, cover=cover)


@strip('Fog_Creep', (256, 128), (8, 4), 16, True, 8, (.5, .07), 'Upright')
def fog_creep(t, look):
    """A low bank that rolls out to both sides, with curls on top."""
    c = Clay(256, 128, 128, 14)
    for r, k, q in crowd(t, 21, 21):
        side = 1 if k % 2 else -1; g = np.sin(np.pi * q) ** .7; x = side * r.uniform(-.2, .46) + side * .42 * q; size = r.uniform(.17, .25) * (1 - .35 * abs(x) / .9)
        c.ball(1 + x, .02 + size * g * .8 + r.uniform(0, .25) * np.sin(np.pi * q) * (1 - min(abs(x), 1) ** 1.5) + .06 * q, r.uniform(-.15, .15), size * g)
    f = fog(c, 7., .8, 2.2); f['cover'] *= smooth(.03, .16, (np.arange(128)[::-1, None] + .5) / 128); return f


@strip('Cold_Breath', (256, 128), (8, 4), 24, True, 6, (.04, .5), 'Along')
def cold_breath(t, look):
    """Blows for as long as it plays. Frost, steam and exhaust are the same picture in other colours."""
    c = Clay(256, 128, 128, 16)
    for r, k, q in crowd(t, 26, 33):
        a = r.uniform(-1, 1); x = .1 + r.uniform(1.35, 1.7) * (1 - (1 - q) ** 1.45); wide = .02 + .25 * q ** .8
        c.ball(x, .5 + a * wide + .05 * np.sin(TAU * (q + a)) * q, r.uniform(-.1, .1), r.uniform(.8, 1.25) * (.045 + .15 * q ** .7) * min(1, q * 14) * (1 - smooth(.6, 1, q)) ** .6)
    return fog(c, 10, .86, 1.2)


# ---------------------------------------------------------------- smoke

def smoke(c):
    lit, face, _ = c.light()
    return down(light=smooth(.2, .84, lit), bright=smooth(.72, .97, lit) * .75, glow=lit * 0, cover=smooth(0, 1, c.edge * 1.5))


def heap(r, n, wide, big):
    """Balls in a round heap: a few big ones in the middle, small ones around them. (angle, how far, size)"""
    k = np.arange(n); return k * TAU * .382 + r.uniform(-.25, .25, n), np.sqrt((k + .3) / n) * wide, big * (1 - .45 * k / n) * r.uniform(.8, 1.2, n)


@strip('Smoke_Puff', (256, 256), (8, 4), 20, False, 3, (.5, .46), looks=2, blend='Masked')
def smoke_puff(t, look):
    r = np.random.default_rng(41 + look); c = Clay(256, 256, 256, 38); n = 24; p = t + .05; a, far, size = heap(r, n, .28, .14); end = r.uniform(.95, 1.2, n); deep = r.uniform(-.05, .09, n) - far * .2; out = 1 - (1 - p) ** 3.4
    for k in range(n):                              # opens from the middle, so the outside stays round until the end
        b = smooth(end[k] * .3, end[k], p); go = far[k] * (out + .16 * p); c.ball(.5 + np.cos(a[k]) * go, .45 + np.sin(a[k]) * go + .09 * p, deep[k], size[k] * (.42 + .68 * out) * (1 - .5 * b), 0, b * .97, a[k] + np.pi)
    return smoke(c)


@strip('Smoke_Column', (256, 512), (8, 2), 14, True, 3, (.5, .06), 'Upright', blend='Masked')
def smoke_column(t, look):
    c = Clay(256, 512, 256, 34)
    for r, k, q in crowd(t, 17, 52):
        off = r.uniform(-1, 1); x = .5 + off * (.03 + .15 * q) + .06 * np.sin(TAU * (q * .9 - .1)) * q
        b = smooth(.62, 1, q + .06 * off); c.ball(x, .1 + 1.66 * q ** .92, r.uniform(-.08, .08), r.uniform(.75, 1.2) * (.07 + .135 * q ** .7) * min(1, q * 12 + .45) * (1 - .62 * b), 0, b * .9, -1.57 + off)
    return smoke(c)


@strip('Boom', (256, 256), (8, 4), 22, False, 6, (.5, .47), looks=2, blend='Translucent')
def boom(t, look):
    """A yellow flash, then the main colour, then dark smoke that is eaten away."""
    r = np.random.default_rng(64 + look); c = Clay(256, 256, 256, 38); n = 28; p = t + .055; a, far, size = heap(r, n, .33, .16); a += look; end = r.uniform(.98, 1.2, n); cool = r.uniform(.26, .56, n); out = 1 - (1 - min(p * 1.15, 1)) ** 4
    deep = .1 * (1 - far / .33) + r.uniform(-.04, .04, n)
    for k in range(n):
        b = smooth(end[k] * .45, end[k], p); go = far[k] * (out + .1 * p); c.ball(.5 + np.cos(a[k]) * go, .46 + np.sin(a[k]) * go + .08 * p, deep[k], size[k] * (.5 + .56 * out) * (1 - .5 * b), 1 - np.clip((p - .02) / cool[k], 0, 1.7), b * .97, a[k] + np.pi)
    lit, face, heat = c.light(); cover = smooth(0, 1, c.edge * 1.5); f = heat + (face - .72) * .6; ash = smooth(.06, -.3, f)          # hot in the middle of each ball, cooler at its rim
    o = down(light=(1 - ash) * smooth(.2, .8, lit) + ash * smooth(.45, .97, lit) * .2, bright=smooth(.34, .74, f), glow=cover * smooth(-.1, .5, heat), cover=cover)
    g = o['glow']; o['glow'] = np.clip(gaussian_filter(g, 7) * .7 + gaussian_filter(g, 18) * .7, 0, 1) * .75
    if t < .2:                                      # sharp teeth in the first moments
        pen = Bolts(256, 256, 256); R = min((.3 + 1.6 * t) * (1 - t / .3), .44); star(pen, (.5, .47), R, R * .55, 9, .2 + look, .6); s = pen.done(.05); b = o['cover']
        for k in ('light', 'bright'): o[k] = o[k] * b + s[k] * (1 - b)
        o['cover'] = np.maximum(b, s['cover']); o['glow'] = np.maximum(o['glow'], s['glow'])
    return o


# ---------------------------------------------------------------- fire

class Fire:
    """Two flames in one: the outside in the main colour, a smaller one inside in the bright colour."""

    def __init__(self, w, h, px): self.out, self.heart = Clay(w, h, px, 30), Clay(w, h, px, 30)

    def tongue(self, x, y, high, wide, sway=lambda s: 0, lean=0., deep=0., tip=1.05, up=(0, 1), foot=.6, heart=(.62, .56)):
        """A round belly and a sharp tip that sways. foot: how thick it starts. heart: length and width of the inside."""
        for c, long, fat in ((self.out, 1, 1), (self.heart, *heart)):
            s = 0
            while s < 1:
                body = foot + (1 - foot) * np.sin(min(s / .25, 1) * np.pi / 2) if s < .25 else (1 - (s - .25) / .75) ** tip; r = max(wide * fat * body, .003); q = s * long
                off = sway(q) * q * q * high * .3 + lean * q * high; c.ball(x + up[0] * q * high + up[1] * off, y + up[1] * q * high - up[0] * off + (0 if c is self.out else wide * .05), deep, r, 1 - s)
                s += max(r / (high * long) * .22, .004)

    def done(self, reach=9, power=.6):
        lit, face, _ = self.out.light(); cover = smooth(0, 1, self.out.edge * 1.5); heart = smooth(0, 1, self.heart.edge)
        f = down(light=smooth(.15, .55, lit), bright=heart, glow=cover, cover=cover); f['bright'] = gaussian_filter(f['bright'], 1.2)
        f['glow'] = np.clip(gaussian_filter(f['glow'], reach * .6) * .5 + gaussian_filter(f['glow'], reach * 1.8) * .7, 0, 1) * power; return f


@strip('Flame', (256, 256), (8, 4), 16, True, 2.4, (.5, .06), 'Upright', looks=2, blend='Translucent')
def flame(t, look):
    c = Fire(256, 256, 256); spots = [(.5, .72, .15, .0), (.36, .5, .115, .05), (.65, .54, .115, .06), (.235, .27, .08, .1), (.775, .3, .08, .1)]
    if look: spots = [(.43, .62, .14, .02), (.61, .72, .13, .0), (.28, .4, .1, .06), (.77, .4, .095, .08), (.52, .34, .1, .12)]
    r = np.random.default_rng(71 + look)
    for k, (x, high, wide, deep) in enumerate(spots):
        a, b = noise1(80 + k + 9 * look, 3), r.uniform(0, 1); c.tongue(x, .06 + wide * .62, high * (1 + .13 * a(t)), wide, lambda s: np.sin(TAU * (s * .8 - t * (1 + k % 2) + b)), (x - .5) * -.25, deep)
    for x in np.linspace(.22, .78, 50): c.out.ball(x, .13, 0, .07, 1); c.heart.ball(.5 + (x - .5) * .92, .15, 0, .058, 1)        # one flat foot instead of five round ones
    for r, k, q in crowd(t, 3, 75 + look, 1):       # drops that come loose and burn out
        s = np.sin(np.pi * q) ** .7; c.tongue(.5 + r.uniform(-.2, .2) + .03 * np.sin(TAU * q), .42 + .42 * q, .14 * s, .042 * s, deep=.2, heart=(.6, .5))
    return c.done()


@strip('Flame_Jet', (512, 256), (4, 4), 24, True, 4, (.04, .5), 'Along', blend='Translucent')
def flame_jet(t, look):
    """Shoots for as long as it plays: boost, flamethrower, rocket."""
    c = Fire(512, 256, 256); c.tongue(.12, .5, 1.62 + .06 * np.sin(TAU * t * 2), .15, lambda s: .32 * np.sin(TAU * (s * 1.4 - t * 2)), 0, .1, .85, (1, 0), .35, (.72, .55))
    for r, k, q in crowd(t, 6, 91):
        side = (-1) ** k * r.uniform(.4, 1); s = np.sin(np.pi * min(q * 1.02, 1)) ** .6
        c.tongue(.14 + 1.5 * q, .5 + side * (.04 + .17 * q ** .8), (.44 - .12 * q) * s, (.115 - .035 * q) * s, lambda s: np.sin(TAU * (s * .7 - q * 2 + k * .3)) * .7, side * -.1, r.uniform(-.05, .05), 1., (1, 0))
    return c.done(10, .7)


@strip('Fire_Glow', (128, 128), (4, 4), 12, True, 5, (.5, .5), 'Ground', blend='Translucent')
def fire_glow(t, look):
    """Only light, nothing solid. On the ground below fire, or facing the camera around a lamp."""
    a = np.linspace(-1, 1, 128, endpoint=False) + 1 / 128; x, y = np.meshgrid(a, -a); ang = np.arctan2(y, x)
    wob = sum(.03 * noise1(200 + k, 3)(t) * np.cos(k * ang + 1.7 * k) for k in (1, 2, 3)); d = np.hypot(x, y) / (.92 + .04 * noise1(210, 3)(t) + wob)
    g = np.clip(1 - d, 0, 1); z = np.zeros_like(g); return dict(light=z + 1, bright=z, glow=(g * g * (3 - 2 * g)) ** 1.25 * (.86 + .08 * noise1(211, 3)(t)), cover=z)
