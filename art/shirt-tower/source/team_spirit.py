"""Team spirit, tier 1 to 6: belly, counter and ground. Runs inside build.py."""
# 1 · a clothes rail, bent under far too many shirts
start(); RY = 2.86; r_ = rng(11); bar = lambda x: V((x, RY, 4.55 - .55 * (1 - (x / 4) ** 2)))
for s in (-1, 1):
    for e in (-1, 1): beam(V((s * 3.95, RY + e * .55, .2)), V((s * 3.95, RY + e * .04, 2.4)), (.10, .10), steel); ball(V((s * 3.95, RY + e * .55, .14)), (.08, .14, .14), rub, 8, 5)
    rod(V((s * 3.95, RY, 2.2)), V((s * 3.95, RY, 4.72)), .085, steel, 10); ball(V((s * 3.95, RY, 4.76)), .14, orange, 10, 6)
pipe([bar(-4 + 8 * i / 16) for i in range(17)], .085, steel, 8)
for i in range(17):
    p = bar(-3.55 + 7.1 * i / 16); a = radians(r_.uniform(38, 62)) * (1 if p.x < 0 else -1); u = V((cos(a), sin(a), 0)); w = r_.uniform(.80, .92)
    hanger(p - Z * .30, u, w, wood, .03); slab(p - Z * .36, u, Z, u.cross(Z), tee(w, r_.uniform(1.30, 1.5)), .12, sail, 0, False, dye, True)
done('T1_Rail', 'TT_Ground', V((0, RY, 0)))

# 2 · extra starch
start(); c = V((-2.36, .35, CT)); r = .74; nn = 28
lat(c, Z, [(0, r - .06), (.05, r)], steel, 24, False)
b = mark(); G.vs.extend([c + bn(tau * (i / nn - .5)) * r + Z * z for z in (.05, 2.55) for i in range(nn + 1)])
for i in range(nn): face([b + i, b + i + 1, b + nn + 2 + i, b + nn + 1 + i], can, [((i / nn + .25) % 1, 0), ((i / nn + .25) % 1 + 1 / nn, 0), ((i / nn + .25) % 1 + 1 / nn, 1), ((i / nn + .25) % 1, 1)], True, True)
lat(c, Z, [(2.55, r), (2.62, r + .02), (2.68, r - .02), (2.84, r * .74), (2.95, r * .52), (2.98, r * .40)], steel, 24)
lat(c, Z, [(2.9, .30), (3.0, .34), (3.36, .32), (3.44, .24)], red, 16); rod(c + Z * 3.22, c + Z * 3.22 + F * .44, .075, ivory, 10)
done('T2_Can', 'TT_Ground', c)
start(); lat(O, F, [(0, .05), (.5, .20), (1.3, .52), (1.7, .50)], shine + starch, 16, False); lat(O, F, [(0, .04), (.6, .14), (1.35, .34)], shine + white, 12, False)
link('T2_FX_Spray', finish('T2_FX_Spray', MATS), 'T2_Can', shift(c + Z * 3.22 + F * .46))
start(); c = V((2.42, -.25, 3.62)); d = V((.30, -1, 0)).normalized(); e_ = Z.cross(d); foot = V((c.x, c.y, CT + .03))
slab(c, d, e_, Z, [(-1.62, -.44), (.55, -.46), (1.2, -.34), (1.72, -.1), (1.78, .04), (1.66, .16), (1.2, .36), (.55, .46), (-1.62, .44)], .16, aqua, .05, True, ivory)
for e in (-1, 1): beam(c - Z * .08 + d * .8 * e, foot - d * .85 * e + e_ * .1 * e, (.09, .06), steel); beam(foot + d * .85 * e - e_ * .5, foot + d * .85 * e + e_ * .5, (.09, .06), rub)
slab(c + Z * .12 - d * .55, e_, -d, e_.cross(-d), tee(.9, 1.1, .3), .08, sail, .03, True, dye, True)                       # one that is stiff already
i0 = mark(); slab(V((0, 0, .06)), X, Y, Z, [(-.42, -.26), (.10, -.26), (.42, -.12), (.52, 0), (.42, .12), (.10, .26), (-.42, .26)], .10, steel, .02, True)
slab(V((-.02, 0, .20)), X, Y, Z, [(-.36, -.2), (.06, -.2), (.30, -.08), (.34, 0), (.30, .08), (.06, .2), (-.36, .2)], .2, red, .07, True); pipe([V((-.30, 0, .28)), V((-.30, 0, .52)), V((.0, 0, .56)), V((.18, 0, .46)), V((.2, 0, .28))], .06, rub, 7)
moved(i0, Matrix.Translation(c + Z * .10 + d * .95) @ Matrix.Rotation(atan2(d.y, d.x) + .5, 4, 'Z') @ Matrix.Scale(1.25, 4)); done('T2_Board', 'TT_Ground', V((c.x, c.y, CT)))

# 3 · his belly is a washing machine
WZ0, WZ1 = 5.72, 8.72; NW = 48


def wp(a, z, off=0.):
    'the box: square-ish all round, with a flat front'
    t = (z - WZ0) / (WZ1 - WZ0); k = 1 - .16 * abs(2 * t - 1) ** 7; q = lambda v, p: copysign(abs(v) ** p, v); return V(((2.36 * k + off) * q(sin(a), .42), -.12 - (2.52 * k + off) * q(cos(a), .42), z))


start(); fy = wp(0, 7.3).y; WC = V((0, fy, 7.22)); zt = WZ1 - .32
grid(lambda u, v: wp(tau * (u - .5), lerp(WZ0, WZ1, .5 - .5 * cos(pi * v))), NW, 12, ivory, lambda u, v: (tw(u * 4), v))
lat(V((0, -.12, 0)), Z, [(WZ1 - .02, 2.0), (WZ1 + .06, 1.6)], ivory, 24); lat(V((0, -.12, 0)), Z, [(WZ0 - .06, 1.5), (WZ0 + .02, 2.05)], ivory, 24)
for z in (WZ0 + .30, WZ1 - .60): pipe([wp(tau * i / NW, z, .02) for i in range(NW)], .055, aqua, 5, True)
lat(V((0, fy + .10, WC.z)), F, [(0, 1.30), (.10, 1.30), (.20, 1.25), (.26, 1.15), (.34, 1.08), (.36, .94), (.02, .91)], steel, 36, False, lambda i, j: orange if j in (0, 1, 2) else steel)
box(V((1.40, fy + .02, WC.z)), (.34, .34, .8), orange, .05); box(V((-1.36, fy + .06, WC.z)), (.22, .3, 1.0), steel, .04)
box(V((-1.05, fy + .02, zt)), (1.1, .16, .34), aqua, .03); box(V((-1.05, fy - .08, zt + .02)), (.5, .10, .08), steel, .02)
rod(V((.30, fy + .05, zt)), V((.30, fy - .18, zt)), .20, orange, 16, .03); box(V((.30, fy - .2, zt + .1)), (.05, .05, .16), ivory)
for i, m in enumerate((red, lemon, aqua)): rod(V((.80 + .27 * i, fy + .05, zt)), V((.80 + .27 * i, fy - .10, zt)), .09, m, 9)
pipe([V((1.9, 1.6, 6.6)), V((2.2, 2.5, 6.0)), V((1.2, 2.9, 5.6)), V((.4, 2.3, 6.2))], .16, steel, 8)                            # the hose
done('T3_Washer', 'TT_Body', BP_)
start(); lat(V((0, fy - .02, WC.z)), F, [(0, .94), (.02, .94), (.03, .004)], mouth, 30, False)
for i in range(9):
    a = tau * i / 9 + .3 * sin(i * 2.7); q = V((0, fy - .16, WC.z)) + (X * cos(a) + Z * sin(a)) * (.60 if i % 3 else .26); ball(q, (.36, .20, .30), dye if i % 4 != 1 else (aqua if i % 2 else orange), 10, 6, (V((cos(a * 2), 0, sin(a * 2))), Y, V((-sin(a * 2), 0, cos(a * 2)))))
done('T3_Drum', 'T3_Washer', WC)
start(); lat(V((0, fy - .18, WC.z)), F, [(0, .95), (.16, .86), (.28, .62), (.34, .33), (.36, .004)], glass + starch, 28, False); ball(V((-.36, fy - .44, WC.z + .44)), (.20, .03, .08), white, 9, 4, (V((.8, 0, .6)), Y, V((-.6, 0, .8)))); done('T3_Glass', 'T3_Washer', WC)
start()                                                                                 # what is left of the shirt
HEM3 = lambda a: 8.50 + .05 * sin(a * 7) + .04 * sin(a * 11 + 1)
def shirt3(u, v, off=.10): a = tau * (u - .5); return tp(a, lerp(HEM3(a), NECKL(a), v), off + .30 * (1 - v) ** 3)
grid(shirt3, 48, 6, shirt, lambda u, v: (u, (lerp(HEM3(tau * (u - .5)), NECKL(tau * (u - .5)), v) - 7.35) / 3.0), raw=True); pipe([shirt3(i / 42, 0, .09) for i in range(42)], .085, orange, 6, True); pipe([shirt3(i / 48, 1, .07) for i in range(48)], .085, orange, 6, True)
for s in (-1, 1): q = SHO[s]; d = V((s, -.05, .18)).normalized(); ring(q - d * .02, d, .73, .085, orange, 22, 6)
done('T3_Shirt', 'TT_Body', BP_)
for s, L3 in ((-1, 3.55), (1, 4.25)):                                                   # three snouts, like an organ
    start(); p3 = spline([V((s * .30, -.55, -.30)), V((s * .95, -.95, -.36)), V((s * 1.42, -1.55, -.32)), V((s * 1.56, -2.2, -.28)), V((s * 1.60, -L3, -.24))], 4); k = len(p3)
    loft(p3, [lerp(.60, .52, i / (k - 1)) for i in range(k)], 14, skin, .05, .95, .05, 3, lambda i: -Z, caps=False); e = p3[-1]; d = (p3[-1] - p3[-2]).normalized()
    lat(e, d, [(-.25, .54), (.0, .70), (.10, .78), (.22, .76), (.28, .66), (.22, .56), (-.35, .5)], orange, 20, False, lambda i, j: orange if j < 5 else mouth); lat(e - d * 1.1, d, [(0, .56), (.02, .63), (.26, .63), (.28, .56)], blue, 18, False)
    roll(e - d * .12, -d, .50, .8, dye, blue, 16, True); link('T3_Snout_' + LRN[s], finish('T3_Snout_' + LRN[s], MATS), 'TT_Snout', WM['TT_Snout'])

# 4 · pompoms
start(); pompom(4); PM = finish('T4_Pom', MATS)
for s in (-1, 1): link('T4_Pom_' + LRN[s], PM, 'TT_Hand_' + LRN[s], REST[s][2] @ shift(0, -.35, -1.0))
for q, xs in (('A', (-1.95, 0., 1.95)), ('B', (-.98, .98))):
    start()
    for x in xs:
        critter('crab', V((x, -1.55, CT)), 0, .78, .9, aqua if q == 'B' else red, 1)
        for s in (-1, 1): i0 = mark(); pompom(int(x * 10 + 40 + s), .30, 10, (ivory, orange)); moved(i0, shift(x + s * .53, -1.68, CT + 1.0))
    done('T4_Crabs_' + q, 'TT_Ground', V((0, -1.55, CT)))

# 5 · the donation box
start(); BX, BY0, BY1 = 3.72, -2.42, 2.36; r_ = rng(21); COL5 = (dye, aqua, ivory, dye, coat, lemon, dye, blue, pink, ivory)
box(V((0, (BY0 + BY1) / 2, .24)), (2 * BX + .1, BY1 - BY0 + .1, .44), blue, .04)


def wall(a, b, h):
    a, b = V(a), V(b); u = (b - a).normalized(); slab((a + b) / 2 + Z * h / 2, u, Z, u.cross(Z), rect((b - a).length, h), .2, card, .02); rod(a + Z * (h + .02), b + Z * (h + .02), .13, orange, 8, .02)


wall((-BX, BY0, 0), (BX, BY0, 0), 2.22); wall((BX, BY0, 0), (BX, BY1, 0), 3.35); wall((BX, BY1, 0), (-BX, BY1, 0), 3.7); wall((-BX, BY1, 0), (-BX, BY0, 0), 3.35)
for x in (-BX, BX):
    for y_ in (BY0, BY1): rod(V((x, y_, 0)), V((x, y_, 3.75 if y_ > 0 else 3.4)), .17, blue, 10, .03)
sign(V((-1.55, BY0 - .14, 1.18)), F, 2.0, 1.7, used, blue, .08, .1)
box(V((1.45, BY0 - .12, 1.52)), (2.5, .16, 1.0), rub, .03); slab(V((1.45, BY0 - .40, 1.60)), X, (Z * .8 + F * .6).normalized(), (F * .8 - Z * .6).normalized(), rect(2.4, .80, .1), .09, steel, .02); rod(V((.85, BY0 - .70, 1.76)), V((2.05, BY0 - .70, 1.76)), .06, orange, 8)
for i in range(25):
    x = r_.uniform(-3.1, 3.1); y_ = r_.uniform(-1.85, 1.8); e = max(abs(x) / 3.3, y_ / 2.); lump((x, y_, 2.12 + .75 * max(0, e - .45) + (.2 if y_ > .8 else 0)), r_.uniform(.75, 1.05), COL5[i % 10], r_)
for i, (x, y_) in enumerate(((-3.0, BY0), (-2.2, BY0), (.2, BY0), (3.1, BY0), (-BX, -1.2), (BX, -.8), (BX, .9), (-BX, .9))):      # hanging over the edge
    side = abs(y_ - BY0) > .1; h = 3.35 if side else 2.24; n = X * (1 if x > 0 else -1) if side else F; u = Z.cross(n).normalized(); w = r_.uniform(.8, 1.05); l = r_.uniform(.65, 1.0)
    cloth(lambda a, b: V((x, y_, h)) + u * (w * (a - .5) * (1 + .15 * b)) + n * (.30 * sin(min(1, b * 2.2) * pi * .5) - .12 + .05 * sin(a * 9)) + Z * (.22 * (1 - b * 2.2) if b < .45 else -(b - .45) * 1.8 * l + .04 * sin(a * 7)), 5, 6, COL5[(i * 3 + 3) % 10], .06, flip=True)
for x, m in ((.9, dye), (1.7, red), (2.2, ivory)): pipe([V((x, BY0 - .3, 1.75)), V((x + .05, BY0 - .68, 1.95)), V((x + .02, BY0 - .88, 1.5)), V((x + .08, BY0 - .85, .95))], [.17, .2, .19, .17], m, 7, flat=.6)     # sleeves in the flap
lump((.15, BY0 - .55, .30), .5, aqua, r_); done('T5_Box', 'TT_Ground')

# 6 · Home Game
start(); ST = [radians(45 + 90 * i) for i in range(4)]; HW = radians(34.5); RW = 4; ROW = lambda j: (4.75 + .98 * j, 5.15 + 1.30 * j); nn = 10     # radius and height of each row
bs = lambda a, r, z: bn(a) * r + Z * z
for a0 in ST:
    prof = []; cols = []
    for j in range(RW): r, z = ROW(j); prof += [(r - .12, z - (.9 if j == 0 else 1.30)), (r - .12, z), (r + .86, z)]; cols += [ivory, aqua, ivory]
    r, z = ROW(RW - 1); prof += [(r + .92, z + .62), (r + 1.12, z + .62), (r + 1.16, z - .1), (r - 1.0, z - 2.75), (ROW(0)[0] + .9, ROW(0)[1] - 1.05)]; cols[-1] = orange; cols += [orange, orange, ivory, blue, blue]
    rows = [[bs(a0 + HW * (2 * i / nn - 1), r, z) for r, z in prof] for i in range(nn + 1)]; k = len(prof); b = mark(); G.vs.extend(sum(rows, []))
    for i in range(nn):
        for j in range(k):
            q = (j + 1) % k; m = (ivory if i % 2 else aqua) if j == k - 3 else orange if j == k - 4 else cols[j]; t = [(.1, i / nn), (.9, i / nn), (.9, (i + 1) / nn), (.1, (i + 1) / nn)]; face([b + i * k + j, b + i * k + q, b + (i + 1) * k + q, b + (i + 1) * k + j][::-1], m, t[::-1], False)
    for i in (0, nn): ids = [b + i * k + j for j in range(k)]; face(ids if i == 0 else ids[::-1], blue, smooth=False)
    for i in range(11):                                                                 # pennants under the rim, tie-dyed, and a painted line where the stripes end
        a = a0 + HW * .92 * (2 * (i + .5) / 11 - 1); q = bs(a, r + 1.24, z + .02); w_ = bt(a) * .40; h_ = -Z * 1.15 - bn(a) * .52; b = mark(); G.vs.extend([q - w_, q + w_, q + h_])
        for ids, uv_ in (([b, b + 2, b + 1], [(.1, .9), (.5, .1), (.9, .9)]), ([b, b + 1, b + 2], [(.1, .9), (.9, .9), (.5, .1)])): face(ids, dye, uv_, False)
    pipe([bs(a0 + HW * (2 * i / nn - 1), r - .98, z - 2.76) for i in range(nn + 1)], .07, orange, 5)
    pipe([bs(a0 + HW * (2 * i / nn - 1), ROW(0)[0] - .12, ROW(0)[1] + .34) for i in range(nn + 1)], .06, gold, 6)
    for i in range(0, nn + 1, 2): q = bs(a0 + HW * (2 * i / nn - 1), ROW(0)[0] - .12, ROW(0)[1]); rod(q, q + Z * .34, .04, gold, 5)
    sx = copysign(1, sin(a0)); foot = V((sx * 3.95, 1.9 if cos(a0) < 0 else -1.75, .1)); e = .42 if (sin(a0) * cos(a0)) > 0 else -.42
    beam(foot, bs(a0, 6.4, 5.7), (.5, .42), blue, .05); beam(foot + Z * 2.4 + X * sx * .2, bs(a0 + e, 6.3, 6.0), (.26, .24), orange, .03); box(foot + Z * .1, (.8, .8, .3), steel, .05)
done('T6_Stands', 'TT_Ground')
start()
for a0 in ST:
    m = bs(a0, 8.5, 0); a_ = m + Z * 8.75; b_ = m + Z * 22.6; u = bt(a0)
    for e in (-1, 1): rod(a_ + u * e * .34, b_ + u * e * .2, .09, steel, 7)
    for j in range(8): z0, z1 = j / 8, (j + 1) / 8; e = 1 if j % 2 else -1; rod(a_.lerp(b_, z0) + u * e * lerp(.34, .2, z0), a_.lerp(b_, z1) - u * e * lerp(.34, .2, z1), .05, steel, 5)
    n = (-bn(a0) * .84 - Z * .54).normalized(); u = Z.cross(n).normalized(); v = n.cross(u); c = m + Z * 22.9 - bn(a0) * .2; slab(c, u, v, n, rect(3.0, 1.9, .15), .24, blue, .04)
    for x in (-1.05, -.35, .35, 1.05):
        for y_ in (-.5, .5): lat(c + u * x + v * y_ + n * .1, n, [(0, .24), (.18, .33)], steel, 7, False); lat(c + u * x + v * y_ + n * .27, n, [(0, .31), (.02, .004)], glow, 7, False)
done('T6_Lights', 'TT_Ground')
start(); c = V((0, 7.45, 15.4)); sign(c, F, 5.6, 2.8, score, gold, .14, .3)
for s in (-1, 1):
    for z in (14.5, 16.1): rod(V((s * 2.9, 7.5, z)), V((s * 6.0, 6.01, z - .2)), .09, steel, 7)
for i, x in enumerate((-1.9, 0, 1.9)): critter('fish', c + V((x, 0, 1.52)), 0, .8, 1, (lemon, aqua, pink)[i])
done('T6_Score', 'TT_Ground', c)
KIND = ('crab', 'fish', 'octo', 'star', 'puff'); PAINT = dict(crab=(red, orange), fish=(lemon, aqua, white), octo=(pink, coat, aqua), star=(orange, lemon), puff=(aqua, ivory, pink)); r_ = rng(66)
for w in range(8):                                                                       # eight blocks, so the wave can go round
    start(); h = HW * (-.5 if w % 2 == 0 else .5)
    for j in range(RW):
        r, z = ROW(j); n = (2, 2, 3, 3)[j]
        for i in range(n):
            a = ST[w // 2] + h + HW * .88 * ((i + .5) / n - .5) + r_.uniform(-.02, .02); kd = KIND[(i * 2 + j * 3 + w) % 5]; p = bs(a, r + .38, z); critter(kd, p, a + pi, r_.uniform(1.02, 1.2), r_.choice((0, 1, 1)), r_.choice(PAINT[kd]), -1)
            if (i + j + w) % 5 == 0:
                q = p + bt(a) * .42 + Z * .7; rod(q, q + Z, .025, wood, 3); b = mark(); G.vs.extend([q + Z, q + Z * .62, q + Z * .74 + bt(a) * .62 - bn(a) * .1])
                for ids in ([b, b + 1, b + 2], [b + 2, b + 1, b]): face(ids, dye, smooth=False)
    done(f'T6_Fans_{w + 1}', 'TT_Ground', V((0, 0, 5)))
