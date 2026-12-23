"""Tank Topps 13, the shirt cannon. The base tower and his arms. upgrades.py adds the tiers.
python build.py            counts triangles
python build.py save       writes everything (needs Blender 5.3 as a Python module, or blender -b -P build.py -- save)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tiers import PARTS, visible, legal

for o in list(bpy.data.objects):
    if __name__ == '__main__': bpy.data.objects.remove(o, do_unlink=True)
MATS = materials()
P = {}; WM = {}                                       # parts, and where they stand in the world as built
bn = lambda a: V((sin(a), -cos(a), 0))                # 0 is the front, + goes toward +X
bt = lambda a: V((cos(a), sin(a), 0))
LRN = {-1: 'L', 1: 'R'}
smooth = lambda t: t * t * (3 - 2 * t)
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: max(a, min(b, x))


def link(name, me, parent, M):
    'a part from a mesh in its own space, standing at M in the world'
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'
    M = M.copy(); WM[name] = M; P[name] = o
    if parent: o.parent = P[parent]; o.matrix_basis = WM[parent].inverted() @ M
    else: o.matrix_basis = M
    return o


def done(name, parent, pivot=None):
    'a part that was modelled in place, with its pivot at a point or in a frame'
    M = pivot if isinstance(pivot, Matrix) else shift(pivot if pivot is not None else O); moved(0, M.inverted())
    return link(name, finish(name, MATS), parent, M)


def keyed(keys):
    'smooth curve through (x, a, b, ...) rows'
    def f(x):
        if x <= keys[0][0]: return keys[0][1:]
        for i in range(len(keys) - 1):
            k0, k1 = keys[i], keys[i + 1]
            if x <= k1[0]:
                t = (x - k0[0]) / (k1[0] - k0[0]); out = []
                for c in range(1, len(k0)):
                    h = k1[0] - k0[0]; m0 = (k1[c] - keys[i - 1][c]) / (k1[0] - keys[i - 1][0]) if i else (k1[c] - k0[c]) / h; m1 = (keys[i + 2][c] - k0[c]) / (keys[i + 2][0] - k0[0]) if i + 2 < len(keys) else (k1[c] - k0[c]) / h
                    out.append((2 * t ** 3 - 3 * t * t + 1) * k0[c] + (t ** 3 - 2 * t * t + t) * h * m0 + (-2 * t ** 3 + 3 * t * t) * k1[c] + (t ** 3 - t * t) * h * m1)
                return tuple(out)
        return keys[-1][1:]
    return f


# ───────── the counter ─────────
CT = 2.35                                             # top of the counter
CW, CD = 6.5, 3.7; start()
box(V((0, 0, .05)), (7.7, 5.0, .10), ply, .03)
for x in (-2.6, -1.3, 0, 1.3, 2.6): box(V((x, 0, .102)), (.05, 4.94, .008), bark)
# number plate
i0 = mark(); lat(O, Z, [(0, .50), (.09, .52), (.16, .44)], blue, 18); rod(Z * .1, Z * 1.05, .075, wood, 10); sign(V((0, -.05, 1.75)), F, 1.5, 1.5, plate, blue, .07, .12)
moved(i0, shift(3.05, -3.2, 0) @ turn(12, 'Z'))
for s in (-1, 1):                                                                      # poles for the flags
    a = V((s * 3.55, 2.12, .1)); rod(a, a + Z * .5, .19, blue, 12, .03); rod(a + Z * .3, a + V((s * .5, 0, 6.65)), .08, ivory, 10); ball(a + V((s * .51, 0, 6.75)), .17, gold, 10, 6)
done('TT_Ground', None)
# the counter itself is its own part: the donation box takes its place later
start()
box(V((0, .0, .09)), (CW + .3, CD + .3, .18), blue, .03)
box(V((0, .55, 1.12)), (CW, CD - 1.1, 1.9), aqua, .03)                                  # back half is solid
for i in range(3):                                                                     # rounded planks on the sides
    for s in (-1, 1): box(V((s * (CW / 2 + .03), -1.2 + i * 1.2, 1.12)), (.12, 1.1, 1.86), aqua if i % 2 else ivory, .03)
box(V((0, -.05, CT - .16)), (CW + .55, CD + .5, .32), wood, .07)
for x in (-2.2, 0, 2.2): box(V((x, -.05, CT + .005)), (.05, CD + .4, .012), bark)
rod(V((-CW / 2 - .28, -CD / 2 - .3, CT - .16)), V((CW / 2 + .28, -CD / 2 - .3, CT - .16)), .19, orange, 14, .05)
for x in (-CW / 2 + .1, -1.62, 1.62, CW / 2 - .1): box(V((x, -1.27, 1.08)), (.2, 1.16, 1.86), blue, .03)
for x in (-2.41, 2.41):                                                                # shelves full of rolled shirts
    box(V((x, -1.2, 1.06)), (1.4, 1.1, .1), ply, .01)
r_ = rng(3)


def roll(c, d, r, l, m=TN['dye'], band=TN['blue'], n=16, plain=False):
    'a rolled-up shirt with a rubber band. d is its axis. plain: only the outer end shows'
    d = V(d).normalized(); c = V(c); u, v, w = frame(d)
    lat(c - d * l / 2, d, [(0, r * .86), (.08 * l, r), (l, r)] if plain else [(0, r * .86), (.06 * l, r), (.30 * l, r * 1.02), (.44 * l, r * .90), (.56 * l, r * .90), (.70 * l, r * 1.02), (.94 * l, r), (l, r * .86)], m, n, False, rep=2)
    for s in (-1, 1)[:1 if plain else 2]:
        i = mark(); q = c + d * s * l / 2; G.vs.extend([q + (u * cos(tau * k / n) + v * sin(tau * k / n)) * r * .86 for k in range(n)]); ids = list(range(i, i + n)); face(ids if s > 0 else ids[::-1], m, smooth=False)
        pipe([q + d * s * .012 * r + (u * cos(k * .36) + v * sin(k * .36)) * r * (.80 - .0185 * k) for k in range(41)], r * .045, ivory, 4) if not plain else None
    if not plain: ring(c, d, r * .93, r * .10, band, n, 5)


for x0 in (-2.41, 2.41):
    for k in range(6): roll((x0 - .42 + .42 * (k % 3), -1.28 + r_.uniform(-.05, .08), 1.34 + 0 * k if k < 3 else .40), (r_.uniform(-.08, .08), 1, 0), .195, .9, dye, blue, 12, True)
sign(V((0, -1.86, 1.1)), F, 2.9, 1.66, free, orange, .08, .12)
for x in (-1.35, 1.35):
    for z in (.42, 1.78): bolt(V((x, -1.93, z)), F, .07, gold)
# bunting along the edge
for i in range(9):
    x = -3.2 + .8 * i; a, b = V((x - .4, -2.17, CT - .32)), V((x + .4, -2.17, CT - .32)); m = (orange, ivory, blue)[i % 3]; k = mark()
    if abs(x) < 1.7: continue
    G.vs.extend([a + X * .05, b - X * .05, (a + b) / 2 - Z * .42 + F * .03]); face([k, k + 2, k + 1], m, smooth=False); face([k, k + 1, k + 2], m, smooth=False)
# on top: a bell nobody has to ring, and shirts
lat(V((-2.75, -1.2, CT)), Z, [(0, .34), (.07, .36), (.1, .24), (.12, .30), (.26, .27), (.36, .15), (.40, .05), (.48, .05), (.5, .07), (.54, .02)], gold, 16)


def folded(c, w, d, n, yaw=0, seed=1):
    'a pile of folded shirts'
    i0 = mark(); q = rng(seed)
    for k in range(n):
        j = mark(); slab(V((0, 0, .11 + .19 * k)), X, Y, Z, rect(w, d, .1, 2), .19, dye, .07, True); moved(j, shift(q.uniform(-.05, .05), q.uniform(-.05, .05), 0) @ Matrix.Rotation(q.uniform(-.09, .09), 4, 'Z'))
    moved(i0, shift(c) @ turn(yaw, 'Z'))


# the sizes, on the ground in front
i0 = mark(); sign(V((0, 0, 1.05)), V((0, -1, .2)), 1.5, 1.5, nobody, orange, .06, .1)
for s in (-1, 1): beam(V((s * .72, .20, .02)), V((s * .72, .06, .5)), (.12, .1), wood); beam(V((s * .62, .85, .02)), V((s * .62, .02, 1.6)), (.1, .08), wood)
moved(i0, shift(-2.95, -3.25, .02) @ turn(-14, 'Z'))
done('TT_Counter', 'TT_Ground')
start(); folded(V((2.72, .75, CT)), .95, .85, 5, 6, 2); folded(V((-2.75, .65, CT)), .95, .85, 3, -8, 5)
done('TT_Piles', 'TT_Ground', V((0, 0, CT)))
FL = {s: V((s * 4.04, 2.12, 6.55)) for s in (-1, 1)}
for s in (-1, 1):
    start()
    def flagf(u, v): return V((s * (.06 + 1.75 * u), .20 * sin(u * 5.2 + v * .9) * u ** .6 + .04 * sin(v * 6), -.1 - 1.25 * v * (1 - .12 * u) - .10 * u * sin(u * 3)))
    cloth(flagf, 12, 6, dye, .04, uv=lambda u, v: (u, 1 - v), flip=s > 0)
    for v in (.06, .5, .94): ring(V((s * .03, 0, -.1 - 1.25 * v)), Z, .10, .03, gold, 8, 4)
    link('TT_Flag_' + LRN[s], finish('TT_Flag_' + LRN[s], MATS), 'TT_Ground', shift(FL[s]) @ turn(s * 4.4, 'Y'))

# ───────── the tail he stands on ─────────
CC = V((0, .10, 4.72))
CK = keyed([(0, 1.62, 1.22), (.16, 1.72, 1.10), (.36, 1.52, .97), (.55, 1.32, .84), (.72, 1.12, .68), (.86, .98, .55), (1., .92, .46)])


def coilpath():
    'points and radii, from under his belly round and round to the shoe'
    pts = []; rr = []; n = 51; total = radians(452)
    for i in range(n + 1):
        t = i / n; R_, r = CK(t); a = radians(82) - t * total; side = 1.28 * smooth(clamp((t - .50) / .5)); pts.append(CC + V((side, R_ * cos(a), R_ * sin(a)))); rr.append(r)
    e = spline([pts[-1], pts[-1] + V((.34, -.52, .10)), pts[-1] + V((.80, -.98, .42)), pts[-1] + V((1.10, -1.18, .98))], 6)[1:]
    return pts + e, rr + [lerp(.46, .36, (i + 1) / len(e)) for i in range(len(e))]


CP, CR = coilpath(); low = min(p.z - r for p, r in zip(CP, CR)); CP = [p + Z * (CT + .02 - low) for p in CP]; CC = CC + Z * (CT + .02 - low)
start()


def loft(pts, rr, n, tile, v0=0., v1=1., ribs=0., per=3, front=None, squash=1., vper=0, caps=True, skip=()):
    """A body of rings along a line, with his skin on it. ribs: how far the bony rings of a seahorse stick out.
    front(i) gives the direction of the light belly side at point i"""
    fr = tubeframes(pts); rows = []; k = len(pts)
    for i, (p, (u, v, w)) in enumerate(zip(pts, fr)):
        f = front(i) if front else F; f = (f - w * f.dot(w)).normalized(); s = w.cross(f)
        b = 1 + ribs * (1. if i % per == 0 else -.25 if per > 2 and i % per == per // 2 else 0); row = []
        for j in range(n + 1): a = tau * (j / n - .5); row.append(p + (f * cos(a) * squash + s * sin(a)) * rr[i] * b)
        rows.append(row)
    base = mark(); G.vs.extend(sum(rows, []))
    for i in range(k - 1):
        if i in skip: continue
        for j in range(n):
            t0, t1 = (tw(i / vper + 1e-4), tw((i + 1) / vper - 1e-4)) if vper else (v0 + (v1 - v0) * i / (k - 1), v0 + (v1 - v0) * (i + 1) / (k - 1)); uv = [(j / n, t0), ((j + 1) / n, t0), ((j + 1) / n, t1), (j / n, t1)]
            face([base + i * (n + 1) + j, base + i * (n + 1) + j + 1, base + (i + 1) * (n + 1) + j + 1, base + (i + 1) * (n + 1) + j], tile, uv, True, True)
    if caps:
        face([base + j for j in range(n)][::-1], tile, smooth=False); face([base + (k - 1) * (n + 1) + j for j in range(n)], tile, smooth=False)
    return rows


out_of = lambda i: (V((0, CP[i].y - CC.y, CP[i].z - CC.z)) if i < 50 else V((-.4, -.3, 1)))
NC = len(CP); loft(CP, CR, 20, skin, 0, 1, .055, 3, lambda i: -out_of(i), vper=20, skip=(*range(20, 27), *range(42, NC)))
for i in (3, 9, 15, 33):                                                           # little horns on the rings
    d = out_of(i).normalized(); 
    for s in (-1, 1): e = (d * .75 + X * s * .66).normalized(); lat(CP[i] + e * CR[i] * 1.0, e, [(-.05, .15), (.08, .12), (.20, .004)], beige, 7, False)


def sock(i0, i1, cuff, off=.09, reps=2.):
    'a knee sock over a stretch of tail, from the cuff to the end'
    pts = CP[i0:i1 + 1]; rr = [CR[i] + off for i in range(i0, i1 + 1)]; k = len(pts); rows = []
    for (u, v, w), p, r in zip(tubeframes(pts), pts, rr): rows.append([p + (u * cos(tau * j / 22) + v * sin(tau * j / 22)) * r for j in range(22)])
    base = mark(); G.vs.extend(sum(rows, []))
    for a in range(k - 1):
        for j in range(22):
            q = (j + 1) % 22; t0, t1 = tw(a / (k - 1) * reps + 1e-5), tw((a + 1) / (k - 1) * reps - 1e-5); face([base + a * 22 + j, base + a * 22 + q, base + (a + 1) * 22 + q, base + (a + 1) * 22 + j], TN['sock'], [(j / 22, t0), ((j + 1) / 22, t0), ((j + 1) / 22, t1), (j / 22, t1)])
    c = i0 if cuff == 0 else i1; w = (CP[min(c + 1, NC - 1)] - CP[max(0, c - 1)]).normalized(); ring(CP[c], w, CR[c] + off + .01, .11, orange, 22, 7); ring(CP[c] + w * .2, w, CR[c] + off, .09, ivory, 22, 6)


sock(19, 28, 0); sock(41, NC - 1, 0, .06, 3.)
# the shoe. One is all he needs
def shoe(p, d, toes):
    'p: where the tail goes in, d: the way the tail comes from, toes: where they point'
    i0 = mark()
    pr = [(-.62, -.34, .36), (-.40, -.38, .48), (.1, -.40, .50), (.7, -.40, .56), (1.12, -.38, .50), (1.36, -.33, .26)]
    def sole(z0, z1, m, g=0.):
        pl = [(x, y + g if y > 0 else y - g) for x, y in ([(-.66, -.30), (-.40, -.42), (.30, -.42), (.8, -.55), (1.25, -.44), (1.46, 0), (1.25, .44), (.8, .55), (.30, .42), (-.40, .42), (-.66, .30)])]
        slab(V((0, 0, (z0 + z1) / 2)), X, Y, Z, pl, z1 - z0, m, .04, True)
    sole(-.16, .06, ivory, .04); sole(-.24, -.15, orange, .02)
    rows = []
    for t in range(9):
        f = t / 8; x = -.62 + 2.0 * f; h = keyed([(0, .78, .34), (.22, .86, .40), (.42, .62, .42), (.62, .44, .48), (.85, .36, .42), (1, .12, .16)])(f); rows.append([V((x, h[1] * cos(pi * j / 12), .02 + h[0] * sin(pi * j / 12) ** .8)) for j in range(13)])
    grid(lambda u, v: rows[round(v * 8)][round(u * 12)], 12, 8, blue, flip=True)
    grid(lambda u, v: (lambda q: q + V((.02 if v > .5 else 0, 0, .025)))(rows[6 + round(v * 2)][round(u * 12)] * 1.0), 12, 2, ivory, flip=True)
    for k in range(4): x = .02 + .24 * k; z = keyed([(0, .88), (.3, .72), (.75, .52)])(x)[0]; pipe([V((x, -.30, z - .16)), V((x + .02, 0, z + .02)), V((x, .30, z - .16))], .045, ivory, 6)
    for s in (-1, 1): slab(V((.05, s * .47, .34)), X, Z, Y * s, star(.19, .09), .05, orange)
    lat(V((-.22, 0, .55)), V((-.12, 0, 1)), [(0, .42), (.22, .44), (.3, .40)], ivory, 14, False)
    z = V(d).normalized(); x = V(toes); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; moved(i0, M)


d = (CP[-1] - CP[-2]).normalized(); shoe(CP[-1] + d * .48, -d, (.55, -.85, .15))
done('TT_Coil', 'TT_Ground', CC)

# ───────── belly, shirt and back ─────────
TK = keyed([(5.75, .95, .80, 1.05, .70), (6.25, 1.42, 1.42, 1.25, .60), (6.9, 1.98, 2.10, 1.50, .42), (7.6, 2.34, 2.62, 1.66, .30), (8.3, 2.30, 2.42, 1.72, .28), (9.0, 2.02, 1.86, 1.66, .32), (9.6, 1.76, 1.46, 1.52, .36), (10.1, 1.40, 1.16, 1.30, .36), (10.55, .96, .84, .94, .36)])
Z0, Z1 = 5.75, 10.55


def tp(a, z, off=0., lift=0.):
    'a point on his torso: angle, height, distance above the skin'
    rx, rf, rb, cy = TK(z); c, s = cos(a), sin(a); ry = rf if c > 0 else rb; p = V((rx * s, cy - ry * c, z))
    if not off: return p
    e = 1e-3; q = lambda aa, zz: (lambda k: V((k[0] * sin(aa), k[3] - (k[1] if cos(aa) > 0 else k[2]) * cos(aa), zz)))(TK(zz)); n = (q(a + e, z) - q(a - e, z)).cross(q(a, z + e) - q(a, z - e)).normalized(); return p + n * off


SHO = {s: V((s * 1.68, .20, 9.52)) for s in (-1, 1)}
HEM = lambda a: 7.46 + .30 * cos(a) + .07 * sin(a * 3 + .6) - .22 * (abs(a) / pi) ** 2          # it rides up over his belly
def NECKL(a):
    b = abs(a) / pi; front = 9.42; strap = 10.34; back = 9.75
    return lerp(front, strap, smooth(clamp((b - .10) / .17))) if b < .5 else lerp(back, strap, smooth(clamp((1 - b - .10) / .20)))
start(); NA = 40; NZ = 26
def ribz(j): return .035 * (1 if j % 3 == 0 else -.3)
grid(lambda u, v: tp(tau * (u - .5), lerp(Z0, Z1, v), ribz(round(v * NZ))), NA, NZ, skin, lambda u, v: (u, .05 + .9 * v), raw=True)
for s in (-1, 1): q = SHO[s]; d = V((s, -.05, .18)).normalized(); ball(q - d * .30, (.74, .74, .80), beige, 16, 9)
for i, z in enumerate((6.3, 6.95, 10.15)):                                                 # horns down his back
    lat(tp(pi, z, -.02), V((0, 1, .25)), [(-.05, .22), (.14, .17), (.36, .004)], beige, 8, False)
BP_ = V((0, .5, 6.3)); done('TT_Body', 'TT_Ground', BP_)
start()                                                                                # the shirt, and the belly button below it: an outie
q = tp(0, 7.35, .0); ball(q + F * .02, (.17, .13, .17), beige, 10, 6); ring(q + F * .03, F, .24, .05, beige, 14, 5)


def shirtp(u, v, off=.09):
    a = tau * (u - .5); lo, hi = HEM(a), NECKL(a); z = lerp(lo, hi, v); w = .022 * sin(a * 26 + v * 3) * (1 - v) ** 3 + .02 * sin(a * 9 + v * 11) * exp(-((abs(abs(a) - pi / 2)) / .5) ** 2)
    return tp(a, z, off + w + .05 * (1 - v) ** 8)
grid(lambda u, v: shirtp(u, v), 56, 13, shirt, lambda u, v: (u, (lerp(HEM(tau * (u - .5)), NECKL(tau * (u - .5)), v) - 7.35) / 3.0), raw=True)
grid(lambda u, v: shirtp(u, v * .06, .02), 56, 1, dye, flip=True)
pipe([shirtp(i / 56, 0, .085) for i in range(56)], .075, orange, 6, True); pipe([shirtp(i / 60, 1, .06) for i in range(60)], .085, orange, 6, True)
for s in (-1, 1):                                                                      # the armholes cut in
    q = SHO[s]; d = V((s, -.05, .18)).normalized(); ring(q - d * .02, d, .73, .085, orange, 22, 6)
# the seam gave up in summer
a0 = radians(58); pts = [tp(a0 + .035 * sin(k * 2.3), lerp(HEM(a0) + .02, 8.75, k / 7), .10) for k in range(8)]
for k in range(7):
    w = .17 * (1 - k / 7) ** .8; b = mark(); t = bt(a0); G.vs.extend([pts[k] - t * w + bn(a0) * .03, pts[k] + t * w + bn(a0) * .03, pts[k + 1] + t * w * .85 + bn(a0) * .03, pts[k + 1] - t * w * .85 + bn(a0) * .03]); face([b, b + 1, b + 2, b + 3], beige)
    if k < 6: pipe([pts[k] - t * (w + .1) + bn(a0) * .04, pts[k] + bn(a0) * .1 + Z * .04, pts[k] + t * (w + .1) + bn(a0) * .04 + Z * .07], .028, ivory, 4)
q = tp(a0, 8.22, .19); pipe([q + bt(a0) * x + Z * z for x, z in ((-.34, .02), (.28, .02), (.36, .09), (.28, .16), (-.30, .16))], .03, steel, 5); ball(q - bt(a0) * .36 + Z * .09, (.1, .1, .13), gold, 8, 5)
done('TT_Shirt', 'TT_Body', BP_)
# back fin
start(); FP = tp(pi, 8.75, .06); nr = 7
def finf(u, v):
    a = radians(lerp(-62, 66, u)); l = (1.55 + .22 * cos(u * tau * (nr - 1)) * (v > .9) + .25 * sin(pi * u)) * v; return FP + V((.10 * sin(u * 9) * v, .15 + l * cos(a), l * sin(a)))
cloth(finf, 24, 5, orange, .13)
for i in range(nr): u = i / (nr - 1); pipe([finf(u, v) + O for v in (0, .35, .7, 1.03)], [.10, .085, .065, .05], blue, 6)
done('TT_Fin', 'TT_Body', FP)

# ───────── neck ─────────
H = V((0, -.62, 13.05))                               # the middle of his head
NP = spline([V((0, .34, 9.95)), V((0, .52, 10.65)), V((0, .54, 11.35)), V((0, .22, 12.05)), V((0, -.25, 12.6))], 6); NR = [keyed([(0, .98), (.2, 1.06), (.5, .94), (.78, .92), (1, 1.0)])(i / 24)[0] for i in range(25)]
start(); loft(NP[:14], NR[:14], 24, skin, .1, .62, .05, 3, lambda i: F); ball(NP[13], NR[13] * .985, beige, 18, 10)
for i in (6, 12): lat(NP[i] + Y * NR[i], V((0, 1, .3)), [(-.05, .19), (.12, .15), (.32, .004)], beige, 8, False)
NV1 = NP[0]; done('TT_Neck1', 'TT_Body', NV1)
start(); loft(NP[12:], NR[12:], 24, skin, .1, .62, .05, 3, lambda i: F); ball(NP[12], NR[12] * .985, beige, 18, 10)
lat(NP[18] + Y * NR[18] * .8 + Z * .4, V((0, 1, .5)), [(-.1, .19), (.12, .15), (.32, .004)], beige, 8, False)
NV2 = NP[12]; done('TT_Neck2', 'TT_Neck1', NV2)

# ───────── head ─────────
ELL = [(V((0, .16, .28)), (1.44, 1.46, 1.46)), (V((.66, -.42, -.46)), (1.05, 1.02, .88)), (V((-.66, -.42, -.46)), (1.05, 1.02, .88)), (V((0, -.52, -.92)), (1.12, 1.08, .82)), (V((0, -.85, -.12)), (.98, .92, .88))]


def hr(d):
    'how far his skin is from the middle of the head, in direction d'
    s = 0.; k = 7.
    for c, r in ELL:
        a = sum((d[i] / r[i]) ** 2 for i in range(3)); b = -2 * sum(d[i] * c[i] / r[i] ** 2 for i in range(3)); q = sum((c[i] / r[i]) ** 2 for i in range(3)) - 1; D_ = b * b - 4 * a * q
        if D_ > 0: s += exp(k * (-b + sqrt(D_)) / (2 * a))
    return log(max(s, 1.0001)) / k


def hp(a, e, off=0.): d = bn(a) * cos(e) + Z * sin(e); return H + d * (hr(d) + off)
def hn(a, e): h = .02; return (hp(a + h, e) - hp(a - h, e)).cross(hp(a, e + h) - hp(a, e - h)).normalized()


MA = radians(60)                                      # how far round the grin goes
up = lambda x: radians(-37 + 21 * abs(x) ** 2.1)
lo = lambda x: radians(-61.5 + 45.5 * abs(x) ** 2.5)
start(); nu, nv = 46, 28
def hcell(i, j):
    'the jaw and the mouth are open space here'
    a = tau * ((i + .5) / nu - .5); e = pi * ((j + .5) / nv - .5) * .996
    return abs(a) < MA * 1.06 and e < (up(a / MA) if abs(a) < MA else up(1) - radians(4))
b = mark(); G.vs.extend([hp(tau * (i / nu - .5), pi * (j / nv - .5) * .996) for j in range(nv + 1) for i in range(nu + 1)])
for j in range(nv):
    for i in range(nu):
        if hcell(i, j): continue
        face([b + j * (nu + 1) + i, b + j * (nu + 1) + i + 1, b + (j + 1) * (nu + 1) + i + 1, b + (j + 1) * (nu + 1) + i], head, [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)], True, True)
def gum(u, v): x = 2 * u - 1; a = x * MA * 1.1; e = lerp(radians(-88), up(clamp(x * 1.1, -1, 1)) + radians(3), v); d = bn(a) * cos(e) + Z * sin(e); k = lerp(.42, .97, v ** 3); return H + Y * .15 * (1 - v) + d * hr(d) * k
grid(gum, 20, 8, mouth, flip=True)
L_ = [hp(MA * x, up(x), .03) for x in [-1 + i / 16 for i in range(33)]]; pipe(L_, [.05 + .085 * (1 - abs(i / 16 - 1) ** 6) for i in range(33)], pink, 9)
# one gap, and he is proud of it
for x, w, h in ((-.72, .30, .30), (-.50, .36, .38), (-.25, .42, .46), (.27, .42, .46), (.51, .36, .38), (.73, .30, .30)):
    a = MA * x; c = hp(a, up(x) - radians(5), -.10); n = hn(a, up(x)); n = V((n.x, n.y, 0)).normalized(); t = Z.cross(n).normalized(); slab(c - Z * (h / 2 - .08), t, Z, n, rect(w, h, .09, 3), .17, white, .035, True)
for s in (-1, 1):                                                                      # eye sockets
    ball(H + V((s * .98, -.70, .99)), (.99, .95, .99), beige, 20, 12)
    lat(H + V((s * 1.42, .52, .30)), V((s, .35, .1)), [(-.12, .26), (.12, .20), (.38, .004)], beige, 8, False)
def lowlid(u, v, r): lon = pi * u; e = radians(100) * v; return V((-cos(lon), -sin(lon) * cos(e), -sin(lon) * sin(e))) * .88 * r
for s in (-1, 1):                                                                      # lower lids
    i0 = mark(); grid(lambda u, v: lowlid(u, v, 1.09), 20, 7, beige, flip=True); pipe([lowlid(u, 0, 1.07) for u in [i / 20 for i in range(21)]], .065, beige, 6); moved(i0, shift(H + V((s * .98, -.98, 1.02))) @ turn(s * 9, 'Z') @ turn(40, 'X'))
# his crown: five points, like every seahorse. He says it is a haircut
for i in range(5):
    a = radians(-104 + 52 * i) ; d = (bn(a) * .55 + Z).normalized(); c = H + V((0, .30, 1.45)) + bn(a) * .42; pipe([c, c + d * .45, c + d * .85 + Z * .10, c + d * 1.08 + Z * .24], [.27, .22, .15, .03], beige, 9); ball(c + d * 1.02 + Z * .20, .15, orange, 9, 6)
lat(H + V((0, .30, 1.35)), Z, [(0, .75), (.22, .72), (.36, .55), (.44, .25), (.46, .005)], beige, 18, False)
done('TT_Head', 'TT_Neck2', H)
# jaw: a big spoon that talks
HJ = H + V((0, .10, -.70)); start()
JX = 1.24                                             # the sides curl in behind his cheeks, so no edge stands out when he shouts
def jawf(u, v): x = (2 * u - 1) * JX; a = x * MA; o = clamp((abs(x) - 1.0) / (JX - 1), 0, 1); return hp(a, lerp(radians(-89.5), lo(min(1, abs(x))) - radians(22) * o, v), .02 - .42 * o ** 1.6 - .10 * min(1, o * 4) * max(0, v * 9 - 8))
grid(jawf, 34, 9, head, lambda u, v: (.5 + (2 * u - 1) * JX * MA / tau, .02 + .24 * v), raw=True)
grid(lambda u, v: H + (jawf(u, v) - H) * lerp(.80, .93, v), 28, 6, mouth, flip=True)
pipe([hp(MA * x, lo(x), .02) for x in [-1 + i / 16 for i in range(33)]], [.05 + .10 * (1 - abs(i / 16 - 1) ** 6) for i in range(33)], pink, 9)
ball(H + V((0, -1.02, -1.40)), (.62, .66, .24), tongue, 20, 10, (X, (Y + Z * .15).normalized(), (Z - Y * .15).normalized()))
for x in (-.34, .02): a = MA * x; c = hp(a, lo(x) + radians(4), -.13); n = bn(a); slab(c + Z * .06, bt(a), Z, n, rect(.36, .30, .08, 3), .15, white, .03, True)
done('TT_Jaw', 'TT_Head', HJ)
# cheeks that fill up before every shot
def cheek(s):
    start(); r = .72; ax = V((s * .80, -.58, -.12)).normalized(); u = Z.cross(ax).normalized(); v = ax.cross(u); n = 18; k = 8
    def f(a, b): t = b * radians(118); return ax * cos(t) * r + (u * cos(tau * a) + v * sin(tau * a)) * sin(t) * r
    c0 = (.5 + s * .335 / 2, .37)
    grid(f, n, k, head, lambda a, b: (c0[0] + .078 * b * cos(tau * a), c0[1] + .135 * b * sin(tau * a)), raw=True, flip=True); return finish('TT_Cheek_' + LRN[s], MATS)
CHP = {s: H + V((s * 1.10, -.80, -.42)) for s in (-1, 1)}
for s in (-1, 1): link('TT_Cheek_' + LRN[s], cheek(s), 'TT_Head', shift(CHP[s]))
# eyes: wide open, all the time
ER = .88; EC = {s: H + V((s * .98, -.98, 1.02)) for s in (-1, 1)}
start(); ball(O, ER, white, 20, 12)
def cap(ang, r, m, n=26, k=4):
    def f(u, v): t = radians(ang) * v; return V((sin(tau * u) * sin(t), -cos(t), cos(tau * u) * sin(t))) * r
    grid(f, n, k, m, lambda u, v: (.5 + .5 * v * sin(tau * u), .5 + .5 * v * cos(tau * u)), raw=True, flip=True)
cap(40, ER * 1.012, iris)
for x, z, r in ((-.17, .20, .135), (.16, -.14, .06)): d = V((x, -.80, z)).normalized(); ball(d * ER * 1.012, (r, r, .03), white, 10, 5, frame(d))
EYE = finish('TT_Eye', MATS)
TOE = {s: turn(s * 9, 'Z') for s in (-1, 1)}
for s in (-1, 1): link('TT_Eye_' + LRN[s], EYE, 'TT_Head', shift(EC[s]) @ TOE[s])
start(); k = 7; n = 22                                  # upper lid: a half shell. 0 is wide open, 100 is shut
def lidp(u, v, r): lon = pi * u; lat_ = radians(100) * v; return V((-cos(lon), -sin(lon) * cos(lat_), sin(lon) * sin(lat_))) * ER * r
grid(lambda u, v: lidp(u, v, 1.085), 20, 8, beige, flip=False); grid(lambda u, v: lidp(u, v, 1.045), 12, 4, beige, flip=True)
pipe([lidp(u, 0, 1.07) for u in [i / 20 for i in range(21)]], .06, blue, 6)
LID = finish('TT_Lid', MATS)
LID0 = {s: -52 for s in (-1, 1)}                        # degrees about X as built
for s in (-1, 1): link('TT_Lid_' + LRN[s], LID, 'TT_Head', shift(EC[s]) @ TOE[s] @ turn(LID0[s], 'X'))
start(); pipe([V((x * .72, -.10 * (1 - x * x), .22 * (1 - x * x) - .06)) for x in [-1 + j / 8 for j in range(17)]], [.05 + .17 * (1 - abs(j / 8 - 1) ** 2.4) for j in range(17)], blue, 10)
BROW = finish('TT_Brow', MATS)
BRW = {s: EC[s] + V((s * .04, -.64, .80)) for s in (-1, 1)}
for s in (-1, 1): link('TT_Brow_' + LRN[s], BROW, 'TT_Head', shift(BRW[s]) @ TOE[s] @ turn(s * 8, 'Y') @ turn(-24, 'X'))
# foam visor, open on top so the crown fits
VC = H + V((0, .08, 1.84)); VT = turn(-19, 'X'); start(); VR = (1.52, 1.50)
def band(u, v, o=0.): a = tau * (u - .5); return V(((VR[0] + o) * sin(a), -(VR[1] + o) * cos(a), lerp(-.24, .24, v)))
grid(lambda u, v: band(u, v, .07), 36, 1, blue); grid(lambda u, v: band(u, v, -.04), 36, 1, blue, flip=True)
for z in (-.24, .24): pipe([band(i / 36, .5 + z / .48, .015) for i in range(36)], .085, ivory, 6, True)
def brim(u, v, z=0.): a = radians(lerp(-78, 78, u)); k = cos(a / radians(78) * pi / 2) ** .55; r = v * 1.75 * k; return V(((VR[0] + r * .62) * sin(a), -(VR[1] + r) * cos(a), -.20 + z - .16 * v * v * k + .10 * (1 - cos(a)) * -1.6 * v))
grid(lambda u, v: brim(u, v, .07), 26, 5, orange); grid(lambda u, v: brim(u, v, -.07), 26, 5, aqua, flip=True); pipe([brim(i / 26, 1) for i in range(27)], .09, orange, 7)
grid(lambda u, v: band(.5 + (u - .5) * .36, .08 + .84 * v, .09), 14, 1, fan)
moved(0, VT); link('TT_Visor', finish('TT_Visor', MATS), 'TT_Head', shift(VC))

# ───────── the snout, which is a cannon ─────────
SN0 = H + V((0, -1.05, -.10)); SNT = turn(10, 'X'); SL = 5.35
SK = keyed([(0, 1.0), (.5, .90), (1.0, .78), (1.8, .70), (3.4, .68), (4.2, .74), (4.7, .86), (5.1, .98)])
start(); ns = 27; pts = [F * (5.1 * i / ns) for i in range(ns + 1)]; loft(pts, [SK(5.1 * i / ns)[0] for i in range(ns + 1)], 26, skin, .02, .98, .045, 3, lambda i: -Z, caps=False)
lat(F * 5.1, F, [(-.06, .98), (-.02, 1.10), (.10, 1.17), (.24, 1.13), (.30, 1.0), (.27, .86), (.12, .78), (-.5, .68)], orange, 28, False, lambda i, j: orange if j < 6 else mouth)
i0 = mark(); G.vs.extend([F * 4.6 + (X * cos(tau * i / 20) + Z * sin(tau * i / 20)) * .69 for i in range(20)]); face(list(range(i0, i0 + 20)), mouth, smooth=False)
for l in (1.55, 3.55):                                                                 # straps, to be on the safe side
    r = SK(l)[0] + .03; lat(F * l, F, [(-.17, r), (-.15, r + .07), (.15, r + .07), (.17, r)], blue, 26, False)
    for i in range(8): d = X * cos(tau * i / 8 + .2) + Z * sin(tau * i / 8 + .2); bolt(F * l + d * (r + .07), d, .075, gold)
for s in (-1, 1): ball(V((s * .30, -4.62, .84)), (.13, .2, .07), blue, 9, 5)                    # nostrils on top
link('TT_Snout', finish('TT_Snout', MATS), 'TT_Head', shift(SN0) @ SNT)
start(); roll(F * 4.92, F, .70, 1.0, dye, blue, 24); link('TT_Loaded', finish('TT_Loaded', MATS), 'TT_Snout', WM['TT_Snout'])

# ───────── arms: each part points down its own -Z ─────────
AL = 1.62
start(); ball(O, .50, beige, 14, 9); pipe([-Z * t for t in (0, .5, 1.1, AL)], [.47, .42, .38, .37], beige, 16); rod(-Z * .72, -Z * .92, .425, blue, 16, .02); rod(-Z * 1.08, -Z * 1.2, .405, blue, 16, .02); UA = finish('TT_Upper', MATS)
start(); ball(O, .40, beige, 14, 9); pipe([-Z * t for t in (0, .5, 1.0, AL)], [.37, .36, .33, .30], beige, 16); rod(-Z * .56, -Z * .74, .385, blue, 16, .02)
lat(-Z * (AL - .42), -Z, [(0, .33), (.03, .44), (.16, .47), (.29, .44), (.32, .33)], orange, 16, False, lambda i, j: ivory if j == 2 or j == 1 else orange); FA = finish('TT_Fore', MATS)


def hand(s):
    'a fin with four fat fingers and skin between them. Fingers along -Z, palm to -Y, thumb on side s'
    start(); ball(-Z * .42, (.52, .24, .50), beige, 16, 9); tips = []
    for i, (x, l) in enumerate(((-.46, .74), (-.16, .92), (.16, .92), (.46, .74))): d = V((x * 1.05, -.05, -1)).normalized(); a = V((x * .72, 0, -.62)); p = [a, a + d * l * .5, a + d * l * .92 + F * .05, a + d * l * 1.05 + F * .07]; tips.append(p); pipe(p, [.19, .185, .16, .06], beige, 10)
    for k in range(3):
        a, b = tips[k], tips[k + 1]; cloth(lambda u, v: a[0].lerp(b[0], u).lerp(a[2].lerp(b[2], u), v * (.86 - .22 * sin(pi * u))) + Z * .02, 4, 3, orange, .08)
    pipe([V((s * .34, -.04, -.26)), V((s * .66, -.10, -.42)), V((s * .84, -.14, -.74)), V((s * .84, -.15, -.86))], [.20, .19, .16, .06], beige, 10); return finish('TT_Hand_' + LRN[s], MATS)


HA = {s: hand(s) for s in (-1, 1)}


def aim(p, f, n):
    'matrix: origin p, local -Z along f, local -Y along n'
    z = -V(f).normalized(); y = -V(n); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; return M


def elbow(S, W, pole):
    d = W - S; L = min(d.length, 2 * AL - .01); w = d.normalized(); h = sqrt(max(0, AL * AL - L * L / 4)); q = V(pole) - w * V(pole).dot(w); return S + w * L / 2 + q.normalized() * h


def arm(s, W, pole, fingers, palm):
    'world matrices of upper arm, forearm and hand, for a wrist at W'
    S = SHO[s]; E_ = elbow(S, W, pole); u = (E_ - S).normalized(); w = (W - E_).normalized(); W = E_ + w * AL; d0 = V((s * .8, 0, -.6))
    q = d0.rotation_difference(u); U = q.to_matrix().to_4x4() @ aim(O, d0, F); L = u.rotation_difference(w).to_matrix().to_4x4() @ U
    return shift(S) @ U, shift(E_) @ L, aim(W, fingers, palm)


REST = {-1: arm(-1, V((-3.35, -2.0, 9.0)), V((-.5, .5, -1)), V((-.35, -1, .45)), V((.45, .5, 1))), 1: arm(1, V((3.75, -.5, 11.0)), V((1, .2, -1)), V((.10, -.05, 1)), V((0, -1, .05)))}
for s in (-1, 1): n = LRN[s]; link('TT_Upper_' + n, UA, 'TT_Body', REST[s][0]); link('TT_Fore_' + n, FA, 'TT_Upper_' + n, REST[s][1]); link('TT_Hand_' + n, HA[s], 'TT_Fore_' + n, REST[s][2])
# the giant foam finger. In his hand's space: up is -Z, the front is -Y
start(); th = .62
pl = [(-.80, -.95), (.80, -.95), (.95, -.70), (1.02, -.1), (1.02, .55), (.94, .74), (.74, .80), (.66, .92), (.46, 1.0), (.30, .94), (.24, 1.04), (.02, 1.10), (-.10, 1.06), (-.12, 2.62), (-.22, 2.86), (-.42, 2.96), (-.64, 2.86), (-.74, 2.62), (-.76, .80), (-.98, .52), (-1.34, .62), (-1.52, .44), (-1.46, .18), (-1.10, -.20), (-.98, -.62)]
pl = [(q.x, q.y) for q in (lambda p: [p[(i // 2) % len(p)].lerp(p[(i // 2 + 1) % len(p)], .22 if i % 2 == 0 else .78) for i in range(2 * len(p))])([V((a, b)) for a, b in pl])]
U_, V_ = X, -Z; slab(-Z * 1.55, -U_, V_, F, pl, th, foam, .13, True)
rod(-Z * .30, -Z * .66, .74, blue, 20, .05)
text('TANK', -Z * 1.36 + F * (th / 2 + .02), -X, V_, F, .44, ivory, .08)
FOAM = finish('TT_Foam', MATS); link('TT_Foam', FOAM, 'TT_Hand_R', REST[1][2] @ shift(0, 0, .25))

for step in ('critters', 'team_spirit', 'star_signing', 'loose'): exec(compile(open(os.path.join(SRC, step + '.py'), encoding='utf8').read(), step + '.py', 'exec'))


def tri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def total(t, s): return sum(tri(P[n]) for n in visible(t, s))


if __name__ == '__main__':
    for n in P: print(f'{n:16} {tri(P[n]):6}')
    assert set(P) == {n for n, _, _ in PARTS}, set(P) ^ {n for n, _, _ in PARTS}
    for t in range(7): print('TOTAL', t, 0, total(t, 0), '   ', t, 2, total(t, 2), '   ', 0, t, total(0, t), '   ', 2, t, total(2, t))
    if 'save' in sys.argv: import save; save.save(globals())
