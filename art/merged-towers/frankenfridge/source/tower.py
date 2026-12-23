"""The shape of Frankenfridge: python tower.py count. model() builds every part and returns {name: object}.
One monster on two linked squares. His right half (-X) is Brain Freeze and nearly asleep, his left half (+X) is Livewire and has had coffee."""
from kit import *
import kit as K_

HIP = 8.6                                                 # height of the body's pivot
SIDE = 8.2                                                # his feet stand at X -8.2 and +8.2
ANKLE = {'Flipper': V((-SIDE, -.2, 1.9)), 'Coil': V((SIDE, 0, 2.05))}
HIPS = {'Flipper': V((-3.1, 0, .35)), 'Coil': V((3.1, 0, .35))}                       # inside the body
SHOULDER = {'Flipper': V((-4.75, -.1, 8.3)), 'Coil': V((4.75, -.1, 8.3))}
UPPER, FORE = 3.9, 3.7
HINGE = V((3.85, -2.78, 5.4)); DOOR_W, DOOR_H = 7.7, 9.2
NECK = V((0, 0, 10.9))
B = lambda x, y, z: V((x, y, z - HIP))                    # a place in the world, seen from the body
GRIP = V((0, -.35, -1.45))                                # where the mitten holds the bottle
leg_length = lambda s: (HIPS[s] + Z * HIP - ANKLE[s]).length

# ---------------------------------------------------------------- his head: Livewire's skull, wider and with a flat top
A, HC, HU, HL = 4.2, 2.7, 3.85, 2.75
TOP = HC + HU
def Rh(h): q = abs(h - HC) / (HU if h > HC else HL); e = 4.6 if h > HC else 2.7; return A * max(0, 1 - q ** e) ** (1 / e)
def hp(t, h, off=0): r = Rh(h) + off; return V((r * sin(t), -r * cos(t), h))        # a point on it. t = 0 is the front, + is his awake half
AWAKE, ASLEEP = radians(66), radians(46)                  # the corners of his mouth
def lip_up(t): return 1.75 + 1.5 * min(1, t / AWAKE) ** 2 if t >= 0 else 1.75 - .35 * min(1, -t / ASLEEP) ** 2
def lip_low(t): return .55 + 2.7 * min(1, t / AWAKE) ** 2.3 if t >= 0 else 1.4 - .85 * (1 - min(1, -t / ASLEEP)) ** 2.4
def behind(t):                                            # past the corners the jaw and the skull share one line
    c, h = (AWAKE, 3.25) if t >= 0 else (ASLEEP, 1.4); k = (abs(t) - c) / (pi - c); return 2.8 + (h - 2.8) * (1 - k) ** 2
mouth = lambda t: -ASLEEP < t < AWAKE
up = lambda t: lip_up(t) if mouth(t) else behind(t)
low = lambda t: lip_low(t) if mouth(t) else behind(t) - .05
N = 72; THS = [-pi + tau * i / N for i in range(N)]
half = lambda a, b: (lambda i, j: a if i < N // 2 else b)           # colour of the sleepy side, colour of the awake side
def grid(f0, f1, k, colours, off=0, ease=1.): join([[hp(t, f0(t) + (f1(t) - f0(t)) * (1 - (1 - j / k) ** ease), off) for t in THS] for j in range(k + 1)], navy, N, True, False, False, colours, True, 4)


def ground():
    """both feet and what stands around them"""
    empty('FF_Base'); start()
    # ---- the sleepy foot, frozen to the ground
    r_ = random.Random(5); c = V((-SIDE, -.45, 0)); n = 44; rim = lambda a: 3.75 / (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** .25 * (1 - .03 * sin(7 * a + .6) - .03 * sin(12 * a + 2))
    join([[c + polar(tau * j / n) * rim(tau * j / n) * f + Z * z for j in range(n)] for f, z in ((1.0, -1.2), (1.03, 0), (1.02, .26), (.95, .42), (.60, .47))], frost, n, True, True, colors=lambda i, j: [ice, frost, white, frost][min(j, 3)])
    for a, h, r in ((2.2, 2.3, .55), (2.55, 1.4, .4), (1.75, 1.5, .4), (3.3, 1.7, .42), (3.65, 1.0, .3), (.7, 1.3, .36), (1.1, 1.9, .45), (4.05, .9, .3)): d = polar(a); crystal(c + d * rim(a) * .84 + Z * .1, d * .35 + Z, h, r)
    for k in range(9): a = 3.4 + k * .62 + r_.uniform(-.1, .1); t = r_.uniform(.24, .46); ball(c + polar(a) * rim(a) * .96 + Z * .3, (t * 1.3, t, t * .75), snow, 9, 5)
    f = V((-SIDE, 0, 0)); ball(f + V((0, .15, .95)), (1.75, 1.75, 1.25), tang, 20, 10)
    for x, a, l in ((-1.45, -24, 2.15), (0, 0, 2.5), (1.45, 24, 2.15)):
        d = V((sin(radians(a)), -cos(radians(a)), 0)); u = Z.cross(d); ball(f + d * (l * .74) + V((x * .28, -.35, .72)), (.94, l, .74), tang, 18, 9, (u, d, Z)); ball(f + d * (l * 1.55) + V((x * .28, -.35, .62)), (.60, .55, .40), orange, 12, 6, (u, d, Z))
    for s in (-1, 1): slab(f + V((s * .95, -1.95, .55)), X, Y, Z, [(-.9, -1.25), (.9, -1.25), (.8, 1.5), (-.8, 1.5)], .5, orange, .12)
    icicle(f + V((-2.4, -2.9, 1.0)), .55, .16); icicle(f + V((2.35, -2.8, 1.05)), .5, .15)
    # ---- the awake foot: Livewire's own tyre, and his mug
    k = len(G.vs); level(.13, 2.75, .26, navy, .05, 28); lat(O, Z, [(-.9, 2.5), (.2, 2.5), (.2, 2.35), (.12, 2.62), (.2, 2.86), (.42, 2.98), (.98, 2.98), (1.22, 2.86), (1.34, 2.62), (1.3, 2.3)], rub, 44, False)
    for q in range(22):
        a = tau * q / 22
        for s in (0, 1):
            d = polar(a + s * tau / 44); u = Z.cross(d); t = .30 if s else -.30; ax = (u * cos(t) + Z * sin(t), Z * cos(t) - u * sin(t), d); slab(d * 3.03 + Z * (.47 if s else .93), *ax, [(-.27, -.25), (.27, -.25), (.32, 0), (.27, .25), (-.27, .25), (-.32, 0)], .30, rub, .05)
    lat(O, Z, [(1.325, 2.66), (1.352, 2.64), (1.352, 2.5), (1.32, 2.48)], ivory, 44, False); ring(Z * 1.33, Z, 2.34, .13, orange, 40, 8); level(1.3, 2.3, .14, navy, .03, 36); pins(Z * 1.37, Z, 2.02, 16, .08, steel)
    lat(O, Z, [(1.34, 1.72), (1.44, 1.72), (1.62, 1.35), (1.66, .9)], violet, 32, rep=3); level(1.42, 1.78, .1, gold, .02, 36); moved(k, Matrix.Translation((SIDE, 0, 0)) @ Matrix.Scale(1.22, 4))
    k = len(G.vs); lat(O, Z, [(0, .24), (.04, .29), (.66, .33), (.7, .31), (.66, .275), (.52, .27), (.515, .02)], ivory, 20, True); level(.2, .312, .12, red, .01, 20); level(.5, .275, .03, wood, 0, 20); pipe([X * (.30 + .24 * sin(pi * t)) + Z * (.16 + .4 * t) for t in [j / 8 for j in range(9)]], .05, ivory, 8); moved(k, Matrix.Translation((SIDE + 1.05, -2.1, 1.62)) @ Matrix.Scale(1.75, 4))
    # ---- please do not bump
    q = V((SIDE - 2.6, -4.55, 0)); rod(q + V((0, .1, -1.0)), q + V((0, .1, 3.0)), .13, wood, 10, .02)
    k = len(G.vs); box(O, (2.5, 2.5, .2), navy, .05, (X, Z, F), .22); sticker(F * .115, F, 2.42, 2.42, bump); moved(k, Matrix.Translation(q + V((0, -.12, 3.05))) @ Matrix.Rotation(radians(-4), 4, 'Y'))
    for s in (-1, 1): bolt(q + V((s * .02, -.24, 3.05 + s * 1.12)), F, .08, steel)
    # ---- a puddle, a bucket for the drips, and the yellow sign
    q = V((-3.1, -3.4, 0)); n = 40; wob = lambda a: 1 + .16 * sin(3 * a + 1) + .09 * sin(5 * a)
    join([[q + V((cos(tau * j / n) * 1.95, sin(tau * j / n) * 1.35, 0)) * wob(tau * j / n) * f + Z * z for j in range(n)] for f, z in ((1, .0), (.97, .055), (.8, .06))], water, n, True, True)
    p = q + V((.75, .35, .05)); lat(p, Z, [(0, .46), (.06, .50), (.98, .66), (1.06, .70), (1.06, .62), (.86, .60), (.84, .05)], steel, 22, True, lambda i, j: water if j == 5 else red if j == 1 else steel); pipe([p + V((.68 * cos(a), -.25 * sin(a), 1.0 - .75 * sin(a) * .5)) for a in [pi * j / 10 for j in range(11)]], .035, navy, 6)
    p = q + V((-.85, -.35, .04))
    for s in (-1, 1): m = Matrix.Translation(p + Z * 1.72) @ Matrix.Rotation(radians(-13 * s), 4, 'X'); k = len(G.vs); box(-Z * .86, (1.5, 1.72, .09), yellow, .02, (X, Z, F), .14); sticker(-Z * .86 + F * .05 * s, F * s, 1.42, 1.6, caution); moved(k, m)
    done('FF_Ground', O, 'FF_Base')


def legs():
    """along their own Z from the ankle to the hip, so they can stretch like a spring"""
    L = leg_length('Flipper'); start(); ball(O, 1.02, tang, 18, 10); lat(O, Z, [(0, .80), (L * .5, .78), (L, .95)], tang, 20)
    for k in range(9): z = L * (.20 + .062 * k); c = red if k % 2 else ivory; r = 1.26 + .10 * sin(k * 1.3); lat(Z * z, Z, [(-.32, r - .32), (-.24, r - .06), (0, r), (.24, r - .06), (.32, r - .32)], c, 24)       # a knitted leg warmer
    for z in (.155, .775): ring(Z * L * z, Z, 1.10, .24, berry, 24, 8)
    for z in (.84, .9): level(L * z, 1.02, .16, orange if z > .85 else navy, .03, 24)
    done('FF_Flipper_Leg', ANKLE['Flipper'], 'FF_Base')
    L = leg_length('Coil'); start(); ball(O, 1.1, gold, 20, 11); ring(O, Z, 1.1, .1, violet, 24, 6)
    def sheds(z, rows):
        for r, h in rows: lat(Z * z, Z, [(0, r * .74), (h * .08, r * .92), (h * .26, r * .985), (h * .46, r), (h * .66, r * .965), (h * .84, r * .86), (h * .96, r * .70)], ivory, 30, rep=3); z += h
        return z
    z = sheds(.95, [(1.62, .5), (1.46, .44), (1.3, .4)]); level(z + .1, 1.34, .2, navy, .03, 26); z1 = L - 2.1; level((z + z1) / 2 + .1, .92, z1 - z, rub, .03, 22); k = int(9 * 20); pipe([polar(tau * 9 * i / k) * (1.10 - .06 * i / k) + Z * (z + .32 + (z1 - z - .4) * i / k) for i in range(k + 1)], .155, copper, 7)
    level(z1 + .1, 1.34, .2, navy, .03, 26); level(z1 + .24, 1.18, .1, gold, .02, 26); sheds(z1 + .28, [(1.42, .42), (1.24, .38)]); level(L - .6, .8, 1.2, steel, .04, 20); done('FF_Coil_Leg', ANKLE['Coil'], 'FF_Base')


def body():
    """a fridge out of two fridges. Rows run from the back over the front edge into the inside"""
    empty('FF_Body_Pivot', Z * HIP, 'FF_Base'); start(); W, H, R_ = 8.2, 9.7, 1.45; c = B(0, 0, 14.05); prof = [(3.0, .9), (2.98, .42), (2.86, .16), (2.6, .02), (2.3, 0), (-2.2, 0), (-2.5, .03), (-2.68, .16), (-2.76, .38), (-2.76, .72), (-2.62, .84), (2.1, .90)]
    row = lambda y, e: [c + V((x, y, z)) for x, z in outline(W - 2 * e, H - 2 * e, max(.25, R_ - e))]; rows = [row(*q) for q in prof]; n = len(rows[0])
    join(rows, inside, n, True, False, colors=lambda i, j: (ivory if 7 <= j <= 8 else inside if j > 8 else violet if i < n // 2 else mint))
    def lid(ids, m): k = len(G.vs); G.vs.extend(ids); face(list(range(k, k + len(ids))), m, [((p.x / W) + .5, (p.z - c.z) / H + .5) for p in ids], False)
    lid(rows[-1], inside); lid(rows[0][:n // 2 + 1][::-1], violet); lid((rows[0][n // 2:] + rows[0][:1])[::-1], mint)
    [rod(B(-3.2, y, 13.95), B(3.2, y, 13.95), .06, steel, 6) for y in (-1.5, -.8, -.1, .6, 1.3, 2.0)]; [rod(B(x, -1.55, 13.95), B(x, 2.05, 13.95), .05, steel, 6) for x in (-2, 0, 2)]          # a shelf, a lamp, and frost in the corners
    ball(B(0, .6, 18.0), (.62, .62, .42), warm, 16, 8); disk(B(0, .6, 18.3), Z, .8, .25, steel, 20)
    for x, y, z, r in ((-2.9, 1.6, 9.95, .7), (-2.2, 1.7, 9.9, .55), (2.7, 1.7, 9.95, .6), (-3.0, 1.7, 17.9, .55), (2.9, 1.8, 18.0, .5), (3.0, .2, 9.85, .4), (-3.1, -.4, 9.85, .45)): ball(B(x, y, z), (r * 1.2, r, r * .8), snow, 10, 6)
    for k in range(7): icicle(B(-2.7 + k * .9, -2.2, 18.2), [.7, .45, .9, .5, .75, .4, .65][k], .13)
    # hips, plinth and the shelf his neck stands on
    box(B(0, 0, 9.0), (6.9, 4.9, .62), navy, .1, radius=1.0); box(B(0, 0, 8.55), (5.2, 3.7, .62), deep, .1, radius=.9); box(B(0, 0, 9.3), (7.2, 5.1, .16), gold, .03, radius=1.0)
    for s, m, e in ((-1, orange, navy), (1, violet, gold)): q = Z * HIPS['Coil'].z + X * 3.1 * s; ball(q, 1.0, navy, 22, 12); ring(q, Y, .98, .10, m, 28, 7); disk(q + F * 1.3, F, .7, .3, e, 20); bolt(q + F * 1.42, F, .3, steel)
    for z, w, d, h, m in ((18.98, 7.2, 5.3, .34, navy), (19.2, 7.35, 5.45, .2, red), (19.38, 7.2, 5.3, .22, ivory)): box(B(0, 0, z), (w, d, h), m, .06, radius=1.2)
    for s in (-1, 1):                                     # shoulders
        q = SHOULDER['Coil'] * 1.; q.x = 4.1 * s
        for x, r, h, m in ((0, 1.45, .4, navy), (.24, 1.3, .16, orange if s < 0 else gold), (.42, 1.05, .3, steel)): disk(q + X * s * x, X, r, h, m, 26, .05)
        pins(q + X * s * .2, X * s, 1.36, 10, .07, steel)
    for x, y, r in ((-2.9, -1.9, .62), (-3.05, -.5, .5), (-2.6, -2.35, .46), (-2.0, -2.4, .52), (-1.1, -2.5, .42)): ball(B(x, y, 19.5), (r * 1.25, r, r * .62), snow, 10, 6)          # snow on the cold shoulder
    for x, h in ((-3.3, .8), (-2.75, 1.25), (-2.2, .7), (-1.6, .95), (-1.05, .5)): icicle(B(x, -2.66, 18.86), h, .16)
    for y, h in ((-1.9, .9), (-1.2, .6), (.6, 1.1), (1.3, .7), (2.0, .9)): icicle(B(-3.62, y, 18.86), h, .16)
    for x, h in ((-3.0, .55), (-2.2, .9), (-1.4, .5), (-.7, .7)): icicle(B(x, -2.35, 8.75), h, .15)
    # the seam over his back, his top and his sides, and patches where something came loose
    pts = [B(.22 * (-1) ** k, 3.02, 9.9 + k * .92) for k in range(10)]; thread(pts, [Y] * 10, .085, .78, .5)
    for s, y, z, w, h, m in ((1, .5, 11.7, 2.2, 1.9, leather), (-1, .9, 16.6, 1.7, 1.5, cobalt)):
        q = B(4.1 * s, y, z); box(q + X * s * .02, (w, h, .1), m, .03, (Y * s, Z, X * s), .3); poly = rect(w - .1, h - .1, .3); pts = [q + Y * a + Z * b for a, b in poly + poly[:1]]; thread(pts, [X * s] * len(pts), .06, .42, .20, False)
    box(B(-1.9, 3.02, 12.0), (2.0, 1.7, .1), red, .03, (-X, Z, Y), .25); poly = rect(1.9, 1.6, .25); thread([B(-1.9 + a, 3.02, 12.0 + b) for a, b in poly + poly[:1]], [Y] * (len(poly) + 1), .06, .42, .2, False)
    # his cold side: Brain Freeze's fat orange pipe and thermometer
    s = -1; loc = lambda y, z, x=4.1: B(s * x, y, z); arc_ = [i * pi / 12 for i in range(1, 7)]
    pipe([loc(-.95, 10.3, 3.6), loc(-.95, 10.3, 4.2)] + [loc(-.95, 11.0 - .7 * cos(t), 4.2 + .7 * sin(t)) for t in arc_] + [loc(-.95, 14.1, 4.9)] + [loc(-.95, 14.1 + .7 * sin(t), 4.2 + .7 * cos(t)) for t in arc_] + [loc(-.95, 14.8, 3.6)], .40, tang, 16)
    for z in (11.25, 13.8): disk(loc(-.95, z, 4.9), Z, .52, .42, navy, 16); disk(loc(-.95, z, 4.9), Z, .535, .15, orange, 16)
    for z in (11.8, 12.0, 13.2): disk(loc(-.95, z, 4.9), Z, .42, .11, ivory, 16, .01)
    q = loc(1.0, 12.6, 4.12); box(q, (1.3, 4.2, .34), deep, .08, (-Y, Z, -X), .5); box(q - X * .17, (1.04, 3.9, .1), ivory, .03, (-Y, Z, -X), .42); rod(q - X * .28 - Z * 1.3, q - X * .28 + Z * 1.5, .15, steel, 10, .03); rod(q - X * .31 - Z * 1.3, q - X * .31 - Z * .4, .13, red, 10, .02); ball(q - X * .34 - Z * 1.35, .36, red, 14, 8)
    # his awake side: volts and cooling fins
    q = B(4.12, -1.35, 13.0); box(q, (1.75, 1.75, .2), navy, .04, (Y, Z, X), .18); sticker(q + X * .115, X, 1.68, 1.68, volts)
    for k in range(8): box(B(4.32, .55 + k * .28, 14.6), (.62, .10, 1.9), aqua, .02)
    for z in (13.9, 15.3): beam(B(4.4, .4, z), B(4.4, 2.7, z), (.13, .13), navy)
    # the back: ribs, and a plug that isn't plugged in
    for k in range(7): pipe([B(.75, 3.1, 14.5 + k * .5), B(3.1, 3.1, 14.5 + k * .5)], .09, navy, 6)
    for x in (.95, 2.9): rod(B(x, 3.08, 14.2), B(x, 3.08, 17.8), .07, steel, 6)
    q = curve(B(2.4, 2.9, 10.6), B(2.4, 4.6, 10.4), B(2.0, 4.0, 8.9), B(2.2, 4.2, 7.7), 10); pipe(q, .15, rub, 8); e = q[-1]; box(e - Z * .4, (.95, .7, .8), ivory, .08, radius=.2); [box(e + V((x, 0, -1.05)), (.14, .24, .56), gold, .02) for x in (-.26, .26)]
    # scarf, and the bolts through his neck
    for z, r, h, m in ((19.75, 3.36, .62, berry), (20.12, 3.52, .56, red), (20.42, 3.5, .18, ivory), (20.7, 3.5, .5, red)): level(z - HIP, r, h, m, min(.16, h * .27), 44)
    for s in (-1, 1):
        d = V((s, -.10, .10)).normalized(); q = B(3.2 * s, -.35, 20.15); rod(q, q + d * 1.35, .46, steel, 16, .02)
        for t in (.62, .8, .98): ring(q + d * t, d, .46, .06, navy, 16, 5)
        disk(q + d * 1.36, d, .82, .16, gold, 20); lat(q + d * 1.42, d, [(0, .92), (.05, 1.0), (.55, 1.0), (.62, .88)], steel, 6); ball(q + d * 2.06, .22, arc, 12, 7)
    done('FF_Body', O, 'FF_Body_Pivot')
    start()                                               # scarf tails in the wind
    for k in (0, 1):
        pts = curve(O, V((-2.3, 1.2, -.7)), V((-3.0, .9, 1.9 - k * 1.5)), V((-5.2 + k * .9, .7, 1.2 - k * 1.7)), 16); rows = []
        for j, p in enumerate(pts): a = (pts[min(j + 1, 16)] - pts[max(j - 1, 0)]).normalized(); u = a.cross(Z).normalized(); v = a.cross(u); rows.append([p + u * x + v * y for x, y in rect(.32, 1.15 - .16 * k, .13)])
        join(rows, red, 12, colors=lambda i, j: ivory if j in (12, 14) else berry if j == 15 else red)
        for j in range(5): e = pts[-1] + Z * (j - 2) * .2; rod(e, e - X * .3 - Z * (.05 + .06 * cos(j)), .07, berry, 6)
    ball(O, (1.1, .75, .85), red, 14, 9); done('FF_Scarf', B(-2.2, 2.75, 20.3), 'FF_Body_Pivot')


def door():
    start(); W, H, R_ = DOOR_W, DOOR_H, 1.25; c = V((-W / 2, 0, 0)); prof = [(-.02, .30), (-.10, .06), (-.24, 0), (-.72, 0), (-.90, .07), (-.98, .24)]
    row = lambda y, e: [c + V((x, y, z)) for x, z in outline(W - 2 * e, H - 2 * e, R_ - e)]; rows = [row(*q) for q in prof]; n = len(rows[0]); h = n // 2
    join(rows, inside, n, True, False, colors=lambda i, j: navy if j == 0 else violet if i < h else aqua)
    k = len(G.vs); G.vs.extend(rows[0]); face(list(range(k, k + n))[::-1], inside, smooth=False)
    # the front is two pieces of sheet metal with a jagged cut between them
    zs = [H / 2 - .24 - (H - .48) * j / 11 for j in range(12)]; xs = [0] + [.30 * (-1) ** j for j in range(1, 11)] + [0]; cut = [c + V((x, -.98, z)) for x, z in zip(xs, zs)]; front = rows[-1]
    uv = lambda pts: [((p.x - c.x) / W + .5, p.z / H + .5) for p in pts]
    for ids, m in ((front[0:h + 1] + cut[1:-1], violet), (front[h:] + front[:1] + cut[1:-1][::-1], aqua)): k = len(G.vs); G.vs.extend(ids); face(list(range(k, k + len(ids))), m, uv(ids), False)
    y = -.98; at = lambda x, z, o=0: c + V((x, y - o, z)); thread([at(p.x - c.x, p.z) for p in cut], [F] * 12, .085, .55, .36)
    box(at(0, 0, -.52), (W + .06, H + .06, .16), gold, .04, (X, Z, F), R_)
    # magnets: FREE HUGS, his own sign, a drawing and a list
    letters('FREE HUGS', Matrix.Translation(at(.06, 3.18, .0)) @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Diagonal((.74, 1, 1, 1)), 1.16, .3, [red, yellow, cobalt, orange, mint, tang, yellow, red], .06, random.Random(3))
    box(at(0, .75, .08), (3.1, 3.1, .2), navy, .05, (X, Z, F), .28); sticker(at(0, .75, .20), F, 3.0, 3.0, plate); [bolt(at(x, .75 + z, .19), F, .1, gold) for x in (-1.36, 1.36) for z in (-1.36, 1.36)]
    def paper(x, z, w, h_, name, turn, magnet):
        k = len(G.vs); u = X * cos(turn) + Z * sin(turn); v = Z * cos(turn) - X * sin(turn); p = at(x, z, .035); i = len(G.vs); G.vs.extend([p + u * w * a / 2 + v * h_ * b / 2 + F * o for a, b, o in ((-1, -1, .14), (1, -1, .05), (1, 1, 0), (-1, 1, 0))]); face([i, i + 1, i + 2, i + 3], name, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
        q = p + v * h_ * .43 - u * w * .40; ball(q + F * .06, (.17, .17, .13), magnet, 12, 6)
    paper(2.52, .62, 1.85, 1.85, drawing, radians(-6), red); paper(2.22, -2.35, 1.75, 1.9, todo, radians(5), cobalt)
    p = at(-1.75, -2.6); disk(p + F * .1, F, 1.12, .3, navy, 32, .05); disk(p + F * .24, F, 1.06, .1, gold, 32, .02); sticker(p + F * .30, F, 1.96, 1.96, dial, True); a = radians(4); d = X * cos(a) * .86 + Z * sin(a) * .86; pipe([p + F * .36 - d * .25, p + F * .36 + d * .5, p + F * .36 + d * .84], [.08, .06, .015], red, 6); ball(p + F * .36, .15, navy, 12, 6)
    for k in range(5): box(at(.75, -1.75 - k * .32, .04), (1.15 - .0 * k, .14, .12), navy, .02, (X, Z, F), .05)
    # handle on the left, hinges on the right
    p = at(-3.28, .3); [disk(p + Z * s * 1.55 + F * .08, F, .27, .26, orange, 16) for s in (-1, 1)]; pipe([p + Z * z - Y * o for z, o in ((-1.55, .05), (-1.45, .38), (-1.1, .55), (1.1, .55), (1.45, .38), (1.55, .05))], .19, steel, 14)
    for z in (-3.55, 1.95): rod(V((.10, -.42, z - .55)), V((.10, -.42, z + .55)), .24, steel, 14, .04); box(at(3.55, z, .02), (.55, .8, .14), gold, .03, (X, Z, F), .12); [bolt(at(3.5, z + a, .1), F, .08, navy) for a in (-.22, .22)]
    # inside: eggs, milk, and a jar he got as a present
    for z in (-2.9, -.4, 2.1): box(c + V((0, .38, z)), (6.2, .72, .12), white, .03); box(c + V((0, .74, z + .28)), (6.2, .08, .5), frost, .02)
    for k in range(7): ball(c + V((-2.5 + k * .82, .38, 2.5)), (.29, .29, .39), ivory, 12, 8)
    for x, m in ((-2.4, white), (-1.5, cobalt)): box(c + V((x, .38, .35)), (.72, .62, 1.4), m, .05); box(c + V((x, .38, 1.12)), (.7, .12, .3), red, .03)
    q = c + V((1.3, .38, -.3)); level(.75, .62, 1.5, frost, .08, 20, q); level(1.55, .52, .2, red, .04, 20, q)
    for s in (-1, 1): [ball(q + V((s * .15 + .13 * cos(a) * s, .50, .74 + .20 * sin(a))), (.15, .16, .13), cheek, 9, 6) for a in (0, 1.3, 2.6, 3.9, 5.2)]
    for x, m, h_ in ((-2.5, tang, 1.0), (-1.75, red, 1.25), (-1.0, violet, .9), (2.3, yellow, 1.2), (1.5, copper, .85)): level(h_ / 2 + .06, .30, h_, m, .05, 14, c + V((x, .38, -2.9))); level(h_ + .14, .2, .2, navy, .03, 12, c + V((x, .38, -2.9)))
    done('FF_Door', HINGE, 'FF_Body_Pivot')


def arms():
    """all of them hang straight down from their pivot"""
    side = lambda i, n: ivory if n * .30 <= i < n * .70 else navy
    def flat(rows, n=22, colours=None): join([[V((a * cos(tau * i / n), b * sin(tau * i / n), z)) for i in range(n)] for z, a, b in rows[::-1]], navy, n, colors=colours or (lambda i, j: ivory if min(i + .5, n - i - .5) < .14 * n else navy))
    start(); ball(O, (1.15, 1.32, 1.15), navy, 22, 12); ring(O, X, 1.24, .15, orange, 26, 7); disk(-X * 1.05, X, .62, .3, ivory, 20); disk(-X * 1.2, X, .4, .2, red, 16); flat([(-.2, .92, 1.25), (-1.0, .90, 1.24), (-2.2, .82, 1.14), (-3.3, .78, 1.05), (-UPPER, .72, .95)]); done('FF_Flipper_Upper', SHOULDER['Flipper'], 'FF_Body_Pivot')
    start(); ball(O, (.86, 1.06, .95), navy, 20, 11); flat([(0, .78, 1.02), (-1.2, .74, 1.0), (-2.4, .66, .9), (-3.2, .60, .82)])
    for z, m in ((-1.9, orange), (-2.2, red)): flat([(z + .16, .72, .98), (z + .11, .78, 1.04), (z - .11, .76, 1.02), (z - .16, .70, .96)], 22, lambda i, j, m=m: m)
    for k in range(12): a = tau * k / 12; ball(V((.66 * cos(a), .90 * sin(a), -3.35 + .05 * (k % 2))), .40, snow if k % 2 else white, 9, 6)
    done('FF_Flipper_Fore', -Z * UPPER, 'FF_Flipper_Upper')
    start(); flat([(.1, .58, .80), (-.35, .82, 1.12), (-1.0, .95, 1.36), (-1.7, .93, 1.36), (-2.3, .80, 1.14), (-2.7, .52, .74), (-2.85, .16, .22)], 22, lambda i, j: red); q = curve(V((.1, -.95, -.55)), V((.1, -1.75, -.7)), V((.15, -1.95, -1.3)), V((.35, -1.75, -1.95)), 7); pipe(q, [.40, .48, .50, .50, .47, .41, .30, .10], red, 12); [ball(V((-.93, .55 - .5 * k, -1.35)), (.06, .16, .16), ivory, 8, 5) for k in range(0)]
    for a, b, h in ((0, .42, 0), (0, .42, 60), (0, .42, 120)): d = Y * cos(radians(h)) + Z * sin(radians(h)); pipe([V((-.97, .05, -1.35)) - d * b, V((-.99, .05, -1.35)), V((-.97, .05, -1.35)) + d * b], .075, ivory, 6)
    done('FF_Mitten', -Z * FORE, 'FF_Flipper_Fore')
    start(); n = 26; prof = [(.55, .30, .28), (.35, .34, .30), (.18, .44, .32), (-.1, .95, .42), (-.45, 1.22, .55), (-1.4, 1.30, .66), (-2.4, 1.28, .62), (-2.85, 1.10, .46), (-3.05, .80, .2)]          # a hot-water bottle. It isn't helping
    join([[V((a * cos(tau * i / n) * (abs(cos(tau * i / n)) ** -.25 if abs(cos(tau * i / n)) > .05 else 1), b * sin(tau * i / n), z)) for i in range(n)] for z, a, b in prof[::-1]], tang, n)
    for x in range(-3, 4): pipe([V((x * .29, -(.40 + .24 * (1 - (x / 4) ** 2) ** .5) * (1 if -2.3 < z < -.7 else .86) - .03, z)) for z in (-.55, -.9, -1.5, -2.1, -2.6)], .055, orange, 6)
    level(.62, .42, .16, orange, .03, 18); level(.82, .27, .3, rub, .03, 14); moved(0, Matrix.Translation((0, 0, -1.35))); done('FF_Bottle', GRIP, 'FF_Mitten')
    # the awake arm: ball terminals, insulators, and a crocodile clip for a hand
    start(); ball(O, 1.22, gold, 24, 13); ring(O, X, 1.22, .13, violet, 28, 7); disk(X * 1.12, X, .5, .22, navy, 20); disk(X * 1.24, X, .3, .16, steel, 6); rod(-Z * .8, -Z * (UPPER - .5), .30, steel, 14)
    for z, r in ((-1.45, .78), (-1.85, .92), (-2.25, .92), (-2.65, .78)): lat(Z * z, -Z, [(-.17, r * .5), (-.12, r * .92), (0, r), (.10, r * .94), (.17, r * .55)], ivory, 24)
    done('FF_Coil_Upper', SHOULDER['Coil'], 'FF_Body_Pivot')
    start(); ball(O, .94, gold, 22, 12); ring(O, X, .94, .11, violet, 24, 6); rod(-Z * .6, -Z * 3.1, .48, rub, 16); k = 7 * 18; pipe([polar(tau * 7 * i / k) * .62 - Z * (.95 + 1.75 * i / k) for i in range(k + 1)], .125, copper, 7)
    for z, r, m in ((-.86, .76, navy), (-2.86, .78, navy), (-3.04, .68, gold), (-3.22, .80, navy)): level(z, r, .18, m, .03, 22)
    rod(V((-.9, 0, -FORE)), V((.9, 0, -FORE)), .30, steel, 14, .04); box(V((0, 0, -3.5)), (1.1, 1.3, .5), red, .08, radius=.2); done('FF_Coil_Fore', -Z * UPPER, 'FF_Coil_Upper')
    for s, name in ((1, 'FF_Clip_Out'), (-1, 'FF_Clip_In')):
        start(); q = [(.05, .55), (.78, .35), (1.10, -.5), (1.08, -1.6), (.80, -2.6), (.18, -3.05), (.06, -2.75)] + [(x, z) for k in range(5) for x, z in ((.44 - .02 * k, -2.5 + k * .42), (.10, -2.29 + k * .42))] + [(.45, -.35), (.02, -.1)]
        q = [(x * s, z) for x, z in q]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; slab(O, X, Z, F, q, 1.15, red, .10)
        for y in (-1, 1): rod(V((.62 * s, y * .55, -.35)), V((.62 * s, y * .72, -.35)), .22, gold, 12, .02)
        k = len(G.vs)
        for j in range(5): ball(V((s * .16, 0, -2.29 + j * .42)), (.14, .60, .13), copper, 8, 6)
        done(name, V((.30 * s, 0, -FORE)), 'FF_Coil_Fore')


EYES = {'Cold': (V((-1.72, -3.12, 4.42)), V((-.16, -1, .05)).normalized(), 1.22), 'Volt': (V((1.80, -3.12, 4.72)), V((.17, -1, .10)).normalized(), 1.42)}


def head():
    start(); grid(up, lambda t: TOP - .004, 20, half(navy, yellow), 0, 2.4)
    inner = lambda f, d: join([[hp(t, f(t)) for t in THS], [hp(t, f(t), -d) for t in THS]], navy, N, True, False)
    inner(up, .6); lat(O, Z, [(.75, 2.0), (1.2, 2.9), (2.0, 3.35), (3.2, 3.5), (3.6, 3.7)], plum, 40, True); pipe([hp(t, up(t) + .03, .05) for t in THS], .16, navy, 8, True)
    def tooth(t, h, w, l, m, d): q = hp(t, h, -.18); nr = V((sin(t), -cos(t), 0)); u = V((cos(t), sin(t), 0)); pl = [(-w / 2, .16 * d), (w / 2, .16 * d), (w * .46, -l * .45 * d), (w * .12, -l * d), (-w * .12, -l * d), (-w * .46, -l * .45 * d)]; slab(q, u, Z, nr, pl if d < 0 else pl[::-1], .32, m, .05)
    head.tooth = tooth
    for i in range(6): t = radians(-15 + i * 14.2); tooth(t, lip_up(t) - .02, .98, max(.35, (lip_up(t) - lip_low(t)) * .60), gold if i == 4 else ivory, 1)
    def band(x0, x1, m, off, k=3, n=34):                  # Livewire's racing stripe, cut off by the seam
        rows = []
        for j in range(n + 1):
            a = j / n; r = []
            for i in range(k + 1):
                x = x0 + (x1 - x0) * i / k; e = 1 - abs(a * 2 - 1); h = (3.9 if a < .5 else 2.9) + (TOP - (3.9 if a < .5 else 2.9)) * (1 - (1 - e) ** 2.4); q = Rh(min(h, TOP - .002)) + off; r.append(V((x, (-1 if a < .5 else 1) * sqrt(max(0, q * q - x * x)), h + off * (h > TOP - .5))))
            rows.append(r[::-1])
        join(rows, m, k + 1, True, False, wrap=False)
    # ---- the sleepy half: white face, beanie, ear muff
    c, nr, _ = EYES['Cold']; u = Z.cross(nr).normalized(); w = nr.cross(u); ball(V((-1.86, -3.02, 3.92)), (1.66, 2.05, 1.05), ivory, 34, 18, (u, w, nr))
    for j in range(3): ball(V((-2.35 - .30 * j, -3.80 + .22 * j, 2.95 + .10 * j)), (.10, .17, .10), tang, 9, 6)
    m = 22; half_ring = lambda r, z: [V((-r * sin(pi * i / m), -r * cos(pi * i / m), z)) for i in range(m + 1)]
    def cut_dome(rows, colours, inside_):                  # half a hat. The cut is closed
        L = [half_ring(r, z) for z, r in rows]; join([q[::-1] for q in L], aqua, m + 1, True, False, colors=colours, wrap=False); e = [q[0] for q in L] + [q[-1] for q in L[::-1]]; k = len(G.vs); G.vs.extend(e); face(list(range(k, k + len(e))), inside_, smooth=False)
    cut_dome([(5.35, 3.6), (5.35, 4.28), (5.48, 4.36), (6.28, 4.36), (6.42, 4.26), (6.42, 3.6)], lambda i, j: ivory if j in (1, 3) else red, berry); cut_dome([(6.38, 4.05), (6.95, 3.82), (7.45, 3.25), (7.80, 2.35), (7.98, 1.2), (8.02, .05)], lambda i, j: mint if (i // 2) % 2 else aqua, deep)
    ball(V((-1.0, 0, 8.35)), .82, snow, 16, 10); [ball(V((-1.0, 0, 8.35)) + polar(i * tau / 7) * .58, .34, white, 9, 6) for i in range(7)]; [ball(V((-1.0, 0, 8.35)) + polar(i * tau / 5 + .4) * .42 + Z * .48, .34, snow, 9, 6) for i in range(5)]
    q = hp(radians(-34), 5.88, .13); d = V((q.x, q.y, 0)).normalized(); disk(q, d, .72, .22, navy, 26); sticker(q + d * .125, d, 1.34, 1.34, beanie, True)
    q = V((-4.0, .15, 3.55))
    for off, r, h, m_ in ((0, 1.95, .6, deep), (.36, 1.84, .42, orange), (.56, 1.70, .25, ivory), (.75, 1.58, .33, red), (.93, 1.28, .16, navy)): disk(q - X * off, X, r, h, m_, 34, .07)
    pins(q - X * .9, -X, 1.43, 10, .07, ivory)
    for j in range(6): d = Y * cos(pi * j / 3 + .5) + Z * sin(pi * j / 3 + .5); pipe([q - X * 1.03, q - X * 1.03 + d * .95], .085, ivory, 6); [pipe([q - X * 1.03 + d * .55, q - X * 1.03 + d * .8 + X.cross(d) * e * .26], .065, ivory, 6) for e in (-1, 1)]
    pipe([V((-3.95 + .0, .15, 3.55)) + V((-.35 + .75 * (1 - cos(a)), 0, 3.0 * sin(a))) for a in [radians(38 + 9 * j) for j in range(6)]], .26, orange, 10)
    # ---- the awake half: stripe, terminal, bolts for hair
    band(.10, .72, violet, .035); band(.74, .92, ivory, .03, 1)
    q = V((3.95, .1, 3.9)); rod(q - X * .2, q + X * .35, 1.12, navy, 28, .06)
    for i, r in enumerate((.92, .78)): lat(q + X * (.32 + i * .34), X, [(0, r * .7), (.10, r), (.22, r * .92), (.34, r * .66)], ivory, 26)
    rod(q + X * .95, q + X * 1.35, .32, steel, 14, .03); ball(q + X * 1.6, .52, gold, 20, 12); hair = []
    for x, y, a, tilt, l in ((.75, -.9, -6, -14, 2.3), (1.9, -1.5, 22, -24, 2.9), (2.9, -.3, 46, -4, 2.7), (2.2, 1.2, 30, 22, 3.0), (.95, .9, 6, 14, 3.5)):
        e = V((sin(radians(a)), sin(radians(tilt)), 1.1)).normalized(); p = V((x, y, TOP - .15 - .05 * x)); g = e.cross(F).normalized(); s = 1 if a > 0 else -1; rod(p - e * .2, p + e * .42, .50, navy, 14, .05); rod(p + e * .30, p + e * .52, .53, red, 14, .03)
        t = [p + e * .2, p + e * l * .36 - g * .22 * s, p + e * l * .40 + g * .32 * s, p + e * l * .66 - g * .24 * s, p + e * l * .70 + g * .24 * s, p + e * l * 1.12]; pipe(t, [.36, .38, .40, .30, .28, .02], yellow, 4); hair.append(t[-1])
    # ---- the seam: over his forehead, his flat head and down the back
    hs = [3.95 + (TOP - 3.95) * (1 - (1 - k / 12) ** 2.4) for k in range(13)]; f = [V((0, -Rh(min(h, TOP - .002)), h)) for h in hs]; nf = [V((0, -1, 0)).lerp(Z, min(1, max(0, (h - 5.6) / .9))) for h in hs]; thread(f + [V((0, y, TOP)) for y in (-1.2, 0, 1.2)] + [V((0, -p.y, p.z)) for p in f[::-1]], nf + [Z] * 3 + [V((0, -q.y, q.z)) for q in nf[::-1]], .10, .66, .46)
    disk(V((0, -3.95, 3.1)), F, 1.22, .62, tang, 28, .1); disk(V((0, -4.25, 3.1)), F, 1.04, .24, navy, 28, .06)          # where the beak is screwed on
    q = V((0, -4.3, 3.1)); lat(q, F, [(0, .84), (.22, 1.06), (.46, 1.06), (.74, .92), (.95, .78), (1.22, .74)], orange, 32); disk(q + F * 1.18, F, .81, .26, tang, 28); disk(q + F * 1.34, F, .75, .16, navy, 28); disk(q + F * 1.44, F, .60, .12, steel, 24); ball(q + F * 1.5, (.44, .20, .44), ice, 20, 9); ring(q + F * 1.52, F, .44, .06, frost, 24, 6); icicle(q + V((-.35, -.75, -.78)), .7, .13); icicle(q + V((.05, -1.0, -.70)), .42, .10)
    level(.12, 2.3, .3, navy, .05, 32)
    done('FF_Head', NECK, 'FF_Body_Pivot'); P['FF_Head']['hair'] = [x for v in hair for x in v]
    start(); grid(lambda t: .30, low, 11, half(ivory, yellow), -.02, 1.2); inner(low, .6); pipe([hp(t, low(t) - .05, .05) for t in THS if -ASLEEP * 1.03 < t < AWAKE * 1.02], .175, red, 9); level(.38, 2.5, .24, orange, .04, 36)
    for i in range(5): t = radians(-8 + i * 14.2); tooth(t, lip_low(t) + .02, .92, max(.3, (lip_up(t) - lip_low(t)) * .50), ivory, -1)
    hs = [.32 + .02 * k for k in range(1)] + [.36, .44]; thread([V((0, -Rh(h) - .0, h)) for h in (.31, .38, .46)], [F] * 3, .09, .3, .4); j = V((0, 1.6, 2.8)); moved(0, Matrix.Translation(-j)); done('FF_Jaw', j, 'FF_Head')
    # ---- eyes: he can look around with both, and the lid falls down by itself
    for k, (c, nr, r) in EYES.items():
        u = Z.cross(nr).normalized(); w = nr.cross(u); start(); rod(c - nr * r * .9, c + nr * .02, r * 1.05, navy if k == 'Cold' else violet, 34, .06); rod(c - nr * .2, c + nr * .12, r * 1.13, navy, 34, .06); ring(c + nr * .14, nr, r * 1.02, .11, orange if k == 'Cold' else gold, 34, 8); done('FF_Socket_' + k, O, 'FF_Head')
        ball(O, r, white if k == 'Cold' else ivory, 30, 16, (u, w, nr), 4); b = r * (.56 if k == 'Cold' else .40); q = nr * r * .90; ball(q, (b, b, .20), cobalt if k == 'Cold' else violet, 26, 9, (u, w, nr)); ball(q + nr * .07, (b * .70, b * .70, .19), rub, 24, 9, (u, w, nr)); ball(q + nr * .20 + u * b * .28 + w * b * .32, b * .22, white, 12, 7); ball(q + nr * .20 - u * b * .3 - w * b * .3, b * .11, white, 9, 6); done('FF_Eye_' + k, c, 'FF_Head')
        if k == 'Cold':                                   # half a shell round the eye. Turning it on X opens it
            rows = [[(X * cos(t) + F * sin(t)) * cos(b_) * r * 1.09 + Z * sin(b_) * r * 1.09 for t in [pi * (i / 26) * 1.10 - .05 * pi for i in range(27)]] for b_ in [radians(-4 + 94 * j / 10) for j in range(11)]]; join(rows, deep, 27, True, False, wrap=False); pipe(rows[0], .10, navy, 8)
            for x in (-.62, 0, .62): pipe([V((x, -sqrt(max(0, (r * 1.10) ** 2 - x * x)), -.05)), V((x * 1.25, -sqrt(max(0, (r * 1.10) ** 2 - x * x)) - .30, -.22))], [.075, .02], rub, 6)
            done('FF_Lid', c, 'FF_Head')
        if k == 'Cold': continue
        l = r * .92; e = u * cos(.16) - w * sin(.22); g = nr.cross(e); pts = [e * x * l + g * (.24 * (1 - x * x)) * l - nr * (.42 * l * x * x) for x in [-1 + j / 5 for j in range(11)]]; pipe(pts, [l * (.03 + .22 * (1 - (j / 5 - 1) ** 4) ** .7) for j in range(11)], plum, 12); done('FF_Brow', c + w * r * 1.34 + nr * r * .42, 'FF_Head')


def effects():
    """frozen lightning and fog. The game can swap them for real effects"""
    r_ = random.Random(8); start(); h = P['FF_Head']['hair']; tips = [V(h[i:i + 3]) for i in range(0, 15, 3)]
    for a, b in ((0, 1), (1, 2), (3, 4), (2, 3)): m = (tips[a] + tips[b]) / 2 + Z * .35; zap(tips[a], m, .075, 4, .28, r_); zap(tips[b], m, .075, 4, .28, r_)
    zap(V((5.75, .1, 4.1)), V((5.3, -.3, 6.4)), .07, 4, .3, r_); path([hp(radians(-6 + i * 6.2), (lip_up(radians(-6 + i * 6.2)) + lip_low(radians(-6 + i * 6.2))) / 2 + .20 * (-1) ** i, -.5) for i in range(11)], .07, 2.2, taper=.2); del P['FF_Head']['hair']; done('FF_FX_Hair', O, 'FF_Head')
    zap(V((-.55, 0, -2.75)), V((.55, 0, -2.6)), .10, 5, .42, r_); zap(V((.5, .2, -2.3)), V((-.5, -.2, -1.9)), .075, 4, .3, r_); zap(V((0, 0, -3.0)), V((.7, 0, -4.4)), .09, 4, .4, r_); zap(V((0, 0, -3.0)), V((-.8, .2, -4.1)), .08, 4, .35, r_); done('FF_FX_Clip', -Z * FORE, 'FF_Coil_Fore')
    pts = [V((x, y, z)) for x, y, z in ((0, 0, 0), (.9, .1, 3.4), (-.7, 0, 4.6), (.8, -.2, 9.0), (-1.3, .3, 11.2), (.5, 0, 16.0), (-1.2, -.2, 18.4), (.9, .2, 25.0), (-.4, 0, 27.6), (1.2, 0, 36))]; path(pts, .42, 1.9, 7, taper=-1.1)          # out of the blue sky
    for i, d, l in ((3, V((1, .2, -.55)), 5.0), (5, V((-1, .1, -.5)), 6.5), (7, V((1, -.2, -.4)), 7.0)): zap(pts[i], pts[i] + d.normalized() * l, .26, 5, .9, r_)
    for k in range(7): a = tau * k / 7; zap(O, polar(a) * 2.6 + Z * r_.uniform(-.6, 1.5), .13, 4, .5, r_)
    done('FF_FX_Strike', V((5.6, -.8, 30.5)), 'FF_Base')
    start()                                               # the shock runs down his whole body
    for k in range(9):
        a = tau * k / 9 + .2; d = polar(a); x = lambda z, e: V((d.x * 5.3 / max(abs(d.x), abs(d.y) * 1.25, .72) * .85 + e, d.y * 4.4 / max(abs(d.x), abs(d.y), .72) * .85, z)); zap(x(17.5 - HIP, 0), x(10.0 - HIP - .5 * (k % 3), .9 * (-1) ** k), .13, 8, .62, r_)
    done('FF_FX_Shock', O, 'FF_Body_Pivot')
    start()                                               # cold air rolls out of the open door
    for k in range(40):                                   # over the sill and down in front of him, thinner and thinner
        t = (k / 39) ** 1.5; x = 3.1 * sin(k * 2.4) * (1 - .45 * t); r = (.66 - .50 * t) * r_.uniform(.8, 1.15); ball(V((x, -.1 - 1.7 * t ** .5 + r_.uniform(-.25, .25), .30 - 3.4 * t * t + r_.uniform(-.12, .2))), (r * 1.35, r, r * .86), white if k % 4 else frost, 12, 7)
    done('FF_FX_Fog', B(0, -2.8, 9.9), 'FF_Body_Pivot', 80)


# ---------------------------------------------------------------- simple shapes for bumping into things
def hull(name, points, parent='FF_Base'):
    import bmesh
    b = bmesh.new(); [b.verts.new(p) for p in points]; r = bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = P[parent]; o.rotation_mode = 'QUATERNION'; P[name] = o


def solid_shapes():
    tube = lambda c, r, z0, z1, n=16: [V((c[0] + r * cos(tau * i / n), c[1] + r * sin(tau * i / n), z)) for i in range(n) for z in (z0, z1)]
    hull('FF_Col_Flipper_Foot', [V((-SIDE + x, -.45 + y, z)) for x, y in rect(7.6, 7.6, 2.0, 3) for z in (0, .45)] + [V((-SIDE + x, y, 1.9)) for x, y in ((-1.7, 1.2), (1.7, 1.2), (1.2, -2.2), (-1.2, -2.2))]); hull('FF_Col_Coil_Foot', tube((SIDE, 0), 3.95, 0, 1.6, 20))
    for s in ANKLE: a, b = ANKLE[s], HIPS[s] + Z * HIP; d = (b - a).normalized(); u, v, _ = frame(d); hull('FF_Col_%s_Leg' % s, [p + (u * cos(tau * i / 10) + v * sin(tau * i / 10)) * 1.45 for p in (a, b) for i in range(10)])
    hull('FF_Col_Body', [V((x * 4.15, y, z)) for x in (-1, 1) for y in (-3.8, 3.05) for z in (8.4, 19.4)]); hull('FF_Col_Head', [V((x, y, z)) for x, y in rect(9.2, 8.6, 2.6, 3) for z in (19.4, 27.4)])


def passengers():
    """the three snowmen in the air, arms up. The game puts the ones that can move in their place"""
    import snowman
    arm, looks = snowman.meshes(); snowman.put(arm, snowman.jump(16)); bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    for i, o in enumerate(looks): me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.name = 'FF_Snowman_%d' % (i + 1); q = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(q); q.parent = P['FF_Base']; q.rotation_mode = 'QUATERNION'; P[me.name] = q
    start(); snowman.put(arm, {**snowman.STILL, 'up': (.45, -.35, -.80), 'fore': (.05, -.75, -.65), 'head': (14, 10, 0), 'squash': .93}); bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); parts_ = []
    for i, x in enumerate((-2.0, 0, 2.0)):                 # the next ones, still asleep on the upper shelf
        o = looks[(i + 1) % 3]; q = bpy.data.objects.new('tmp', bpy.data.meshes.new_from_object(o.evaluated_get(deps))); bpy.context.scene.collection.objects.link(q); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = .3; m.use_collapse_triangulate = True; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); me.transform(Matrix.Translation(B(x, .15, 14.0)) @ Matrix.Rotation(radians((8, -5, -12)[i]), 4, 'Z')); parts_.append(bpy.data.objects.new('FF_Sleepers', me)); bpy.context.scene.collection.objects.link(parts_[-1])
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in parts_]; bpy.context.view_layer.objects.active = parts_[0]; bpy.ops.object.join(); q = parts_[0]; q.name = 'FF_Sleepers'; q.parent = P['FF_Body_Pivot']; q.rotation_mode = 'QUATERNION'; P['FF_Sleepers'] = q
    for o in (*looks, arm): bpy.data.objects.remove(o, do_unlink=True)


solid = lambda n: '_Col_' in n
def model():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'; P.clear(); materials(); ground(); legs(); body(); door(); arms(); head(); effects(); passengers(); solid_shapes(); return P


if __name__ == '__main__':
    model()
    for n, o in P.items(): print('%-20s %6d' % (n, tris(o)))
    print('OUT', sum(tris(o) for n, o in P.items() if not solid(n)))
