"""Star signing, tier 1 to 6: back, head and snout. Runs inside build.py."""
# 1 · size XL
start()
def collar(u, v): a = tau * (u - .5); r = lerp(1.62, 1.20, v); return V((r * sin(a) * 1.02, .32 - r * cos(a), 10.17 - .15 * cos(a) + .62 * v + .05 * sin(a * 3)))
cloth(collar, 40, 3, tape, .07, uv=lambda u, v: (tw(u * 5), v))


def tape_end(a0, z1, seed):
    'one end of it, hanging over his belly'
    def f(u, v):
        a = a0 + (u - .5) * .6 * (1 - .18 * v); z = lerp(10.12, z1, v); p = tp(a, max(7.3, z), .24 + .06 * sin(v * 9 + seed)); return V((p.x, p.y + (.04 * sin(z * 5) if z < 7.3 else 0), z))
    cloth(f, 4, 14, tape, .06, uv=lambda u, v: (tw(v * 7 / 3.5), u), flip=True); pipe([f(u, 1) for u in (0, .5, 1)], .10, steel, 6)


tape_end(-1.16, 5.1, 0); tape_end(2.55, 7.4, 2); done('S1_Tape', 'TT_Body', BP_)
HK = V((-6.35, 1.75, 15.25)); start(); pipe(curve(tp(pi, 9.3, -.2), V((-1.2, 3.1, 11.0)), V((-4.2, 2.4, 15.4)), HK + Z * .12, 14), [.17 - .005 * i for i in range(15)], wood, 9)
rod(tp(pi, 9.3, -.1), tp(pi, 9.3, .35), .34, blue, 12, .04); ball(HK + Z * .12, .17, gold, 9, 6); done('S1_Pole', 'TT_Body', BP_)
start(); hanger(-Z * 1.15, X, 3.6, wood, .11); i0 = mark(); bigshirt(3.3, 3.9, .22, .42); moved(i0, shift(0, 0, -.98)); link('S1_Shirt', finish('S1_Shirt', MATS), 'S1_Pole', shift(HK) @ turn(-10, 'Z'))


# 2 · goalkeeper gloves, shin pads, mouthguard
def glove(s):
    start(); lat(O, -Z, [(-.35, .42), (-.30, .52), (.05, .54), (.12, .46)], blue, 16); rod(Z * .18, Z * .02, .57, orange, 16)
    slab(-Z * .72, -X, -Z, F, rect(1.5, 1.25, .34, 3), .44, orange, .13, True); slab(-Z * .74 + F * .22, -X, -Z, F, rect(1.16, .95, .28, 3), .10, ivory, .04, True)
    for i, (x, l) in enumerate(((-.56, .82), (-.19, .98), (.19, .98), (.56, .82))):
        d = V((x * .30, -.04, -1)).normalized(); a = V((x, 0, -1.25)); pipe([a, a + d * l * .5, a + d * l * .85, a + d * l * 1.02], [.225, .235, .21, .10], blue if i % 2 else orange, 10); pipe([a + F * .13, a + d * l * .8 + F * .14], .13, ivory, 6)
    pipe([V((s * .55, -.03, -.42)), V((s * .98, -.08, -.66)), V((s * 1.18, -.12, -1.08)), V((s * 1.18, -.13, -1.28))], [.26, .25, .22, .10], blue, 10); return finish('S2_Glove_' + LRN[s], MATS)


for s in (-1, 1): link('S2_Glove_' + LRN[s], glove(s), 'TT_Hand_' + LRN[s], REST[s][2])
start()
for i in (12, 25):                                                                       # two pads, one tail
    def pad(u, v):
        a = (u - .5) * 1.9; q = i + (v - .5) * 5.8; j = int(q); f = q - j; c = CP[j].lerp(CP[j + 1], f); d = out_of(j).normalized().lerp(out_of(j + 1).normalized(), f).normalized(); w = (CP[j + 1] - CP[j]).normalized(); r = lerp(CR[j], CR[j + 1], f) + .15 + .07 * cos(a * 1.4)
        return c + (d * cos(a) + w.cross(d).normalized() * sin(a)) * r
    cloth(pad, 8, 5, white, .1, inside=blue); pipe([pad(k / 10, 0) for k in range(11)] + [pad(1, k / 6) for k in range(1, 7)] + [pad(1 - k / 10, 1) for k in range(1, 11)] + [pad(0, 1 - k / 6) for k in range(1, 6)], .075, red, 5, True)
    for v in (.22, .78): j = int(i + (v - .5) * 5.8); ring(CP[j], (CP[j + 1] - CP[j - 1]).normalized(), CR[j] + .12, .07, blue, 18, 4)
    q = pad(.5, .5); d = out_of(i).normalized(); w = (CP[i + 1] - CP[i - 1]).normalized(); w = w if w.z > 0 else -w; slab(q + d * .10, w.cross(d), w, d, star(.42, .2), .08, orange, .02)
done('S2_Pads', 'TT_Coil', CC)
start(); pipe([hp(MA * x, up(x) - radians(9 - 3 * abs(x) ** 3), .04) for x in [-.86 + 1.72 * i / 20 for i in range(21)]], [.10 + .09 * (1 - abs(i / 10 - 1) ** 5) for i in range(21)], water, 9)
pipe([hp(0, up(0) - radians(12), .1), hp(.05, up(0) - radians(24), .34), hp(.2, radians(-72), .62), hp(.42, radians(-68), .78)], .05, orange, 6); ball(hp(.42, radians(-68), .8), .11, orange, 8, 5); done('S2_Guard', 'TT_Head', H)

# 3 · team captain, now a coach
start(); A0 = radians(42)
RC = keyed([(4.75, 2.86, 2.55, 2.98), (6.2, 2.72, 2.72, 2.66), (7.6, 2.62, 2.90, 2.12), (8.8, 2.42, 2.45, 2.02), (9.7, 2.02, 1.72, 1.82), (10.35, 1.42, 1.22, 1.44)])


def coatf(u, v, off=0.):
    'open at the front, down to just above the clothes rail'
    e = A0 + radians(50) * max(0, 1 - v / .42) ** 1.3; a = lerp(e, tau - e, u); z = lerp(4.75, 10.35, v); rx, rf, rb = RC(z); a = a if v < .75 else lerp(a, pi + (a - pi) * 1.12, (v - .75) / .25); c, s = cos(a), sin(a); r = off + .10 * (1 - v) ** 1.5 * sin(u * 34)
    return V(((rx + r) * s, .30 - ((rf if c > 0 else rb) + r) * c, z))


cloth(coatf, 42, 11, coat, .10, inside=blue, uv=lambda u, v: (tw(u * 3), v))
for q in ([coatf(0, i / 12, .02) for i in range(13)], [coatf(1, i / 12, .02) for i in range(13)], [coatf(i / 42, 0) for i in range(43)]): pipe(q, .09, coat, 6)
for s in (-1, 1):                                                                       # lapels and pockets
    g = lambda u, v: coatf(u if s > 0 else 1 - u, v, .13); b = [g(.0, .98), g(.10, .99), g(.115, .84), g(.075, .80), g(.10, .74), g(.012, .52)]; c = sum(b, V((0, 0, 0))) / 6
    k = mark(); G.vs.extend(b + [q + (q - V((0, .3, q.z))).normalized() * .12 for q in b]); ids = [k + 6 + i for i in range(6)]; face(ids[::-1] if s > 0 else ids, bark, smooth=False)
    for i in range(6): j = (i + 1) % 6; q = [k + i, k + j, k + 6 + j, k + 6 + i]; face(q[::-1] if s > 0 else q, bark, smooth=False)
    q = g(.04, .40); n = V((q.x, q.y - .3, 0)).normalized(); slab(q, Z.cross(n), Z, n, [(-.5, -.12), (.5, -.12), (.5, .16), (-.5, .16)], .14, coat, .03)
for i in range(4): q = coatf(.03, .46 - .11 * i, .10); n = V((q.x, q.y - .3, 0)).normalized(); rod(q - n * .06, q + n * .07, .13, bark, 10, .02)
pipe([coatf(i / 20 * .9 + .05, 1, .06) + Z * (.08 + .1 * sin(pi * i / 20)) for i in range(21)], [.12 + .10 * sin(pi * i / 20) for i in range(21)], bark, 8); done('S3_Coat', 'TT_Body', BP_)
start(); lat(O, -Z, [(-.48, .30), (-.35, .60), (0, .68), (.6, .60), (1.2, .55), (AL + .05, .54)], coat, 18, rep=2); SU = finish('S3_Upper', MATS)
start(); ball(O, .55, coat, 14, 8); lat(O, -Z, [(.0, .54), (.6, .53), (.92, .56), (.94, .62), (1.24, .64), (1.26, .50)], coat, 18, True, lambda i, j: bark if j >= 2 else coat); SF_ = finish('S3_Fore', MATS)
for s in (-1, 1): link('S3_Upper_' + LRN[s], SU, 'TT_Upper_' + LRN[s], REST[s][0]); link('S3_Fore_' + LRN[s], SF_, 'TT_Fore_' + LRN[s], REST[s][1])
start(); c = V((0, 3.12, 11.75)); sign(c, F, 7.7, 4.0, tactics, wood, .16, .22, r=.06)
for s in (-1, 1): beam(V((s * 1.0, 2.0, 9.0)), V((s * 1.3, 2.98, 10.4)), (.2, .2), wood)
box(c + V((0, -.24, -2.14)), (6.6, .34, .1), wood, .02); box(c + V((2.9, -.28, -1.98)), (.6, .22, .2), blue, .03)
for x, m in ((-2.4, white), (-1.9, lemon), (2.2, orange)): rod(c + V((x, -.3, -2.03)), c + V((x + .42, -.28, -2.03)), .06, m, 7)
done('S3_Board', 'TT_Body', c)
start(); by = -3.12                                                                      # the bench
box(V((.05, by, .78)), (4.0, .62, .13), wood, .03); box(V((.05, by + .40, 1.28)), (4.0, .1, .34), wood, .03)
for x in (-1.75, .05, 1.85): beam(V((x, by - .18, 0)), V((x, by - .10, .75)), (.14, .14), blue); beam(V((x, by + .32, 0)), V((x, by + .42, 1.4)), (.14, .14), blue)
done('S3_Bench', 'TT_Ground', V((0, by, 0)))
start()
for i, (kd, x, k, m) in enumerate((('crab', -1.25, 1.0, red), ('octo', .05, 1.12, pink), ('puff', 1.35, 1.05, aqua))):
    critter(kd, V((x, by, .84)), 0, k, 0, m, 1); y0, z0 = by - .47 * k, .84 + .16 * k; u0 = i / 4                                    # with bibs
    slab(V((x, y0, z0)), X, Z, F, [(-.25, -.17), (.25, -.17), (.21, .17), (-.21, .17)], .05, dye, .01)
    b = mark(); G.vs.extend([V((x + a * .13, y0 - .032, z0 + e * .12)) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); face([b, b + 1, b + 2, b + 3], numbers, [(u0 + .02, .05), (u0 + .23, .05), (u0 + .23, .95), (u0 + .02, .95)], False)
done('S3_Subs', 'S3_Bench', V((0, by, .84)))
start(); pipe([H + V((sin(radians(a)) * 1.72, .22, .12 + cos(radians(a)) * 1.60)) for a in range(-100, 101, 10)], .085, rub, 7)                      # headset
for s in (-1, 1): q = H + V((s * 1.60, .20, -.10)); rod(q, q + X * s * .24, .40, rub, 16, .05); rod(q + X * s * .22, q + X * s * .28, .22, orange, 12)
q = H + V((1.80, .1, -.3)); e = H + V((1.12, -1.92, -1.30)); pipe(curve(q, q + V((.18, -.6, -.55)), e + V((.7, .1, -.05)), e, 9), .05, rub, 6); ball(e, (.2, .17, .17), rub, 9, 6); done('S3_Headset', 'TT_Head', H)

# 4 · size XXXL: now it really is a cannon
def ironcol(i, j): return gold if j in (3, 4, 5, 7, 8, 9, 11, 12, 13) else orange if j in (15, 16, 17, 18) else mouth if j > 18 else iron
start(); lat(O, F, [(-.35, .55), (-.30, .86), (.0, 1.02), (.55, 1.04), (.60, 1.12), (.82, 1.12), (.87, 1.0), (2.1, .90), (2.15, .98), (2.35, .98), (2.4, .88), (4.1, .84), (4.15, .92), (4.32, .92), (4.4, .88), (4.75, 1.02), (4.95, 1.24), (5.18, 1.30), (5.34, 1.22), (5.34, 1.06), (4.4, 1.0)], iron, 32, False, ironcol)
lat(F * 4.42, F, [(0, .98), (.01, .004)], mouth, 24, False)
WL = V((0, -1.75, -.50)); rod(WL - X * 1.75, WL + X * 1.75, .13, wood, 10)
for s in (-1, 1):
    box(WL + V((s * 1.14, .4, -.02)), (.22, 2.1, .42), wood, .05); c = WL + X * s * 1.52; ring(c, X, .92, .13, wood, 26, 6); lat(c, X, [(-.07, .99), (-.07, 1.09), (.07, 1.09), (.07, .99)], iron, 26, False); rod(c - X * .17, c + X * .17, .22, gold, 12, .03)
    for i in range(8): d = Y * cos(tau * i / 8) + Z * sin(tau * i / 8); rod(c + d * .18, c + d * .86, .065, wood, 6)
    ball(V((s * .32, -4.62, .92)), (.15, .22, .08), rub, 9, 5)
rod(V((0, -.38, .95)), V((0, -.38, 1.18)), .13, gold, 10, .02); FU = [V((0, -.38, 1.12)), V((.05, -.46, 1.42)), V((.24, -.70, 1.55)), V((.34, -.98, 1.42))]; pipe(spline(FU, 5), .055, rope, 6)
link('S4_Cannon', finish('S4_Cannon', MATS), 'TT_Head', WM['TT_Snout'])
start(); lat(O, Z, [(-.12, .03), (0, .16), (.12, .08), (.34, .004)], glow, 8, False)
for i in range(7): d = V((cos(i * 2.4) * .8, sin(i * 2.4) * .8, .5 - .15 * i)).normalized(); lat(O, d, [(.05, .06), (.36, .004)], glow, 4, False)
link('S4_FX_Fuse', finish('S4_FX_Fuse', MATS), 'S4_Cannon', WM['TT_Snout'] @ shift(FU[-1]))
start(); roll(F * 4.92, -F, .92, .95, dye, blue, 24, True); link('S4_Loaded', finish('S4_Loaded', MATS), 'S4_Cannon', WM['TT_Snout'])


# 5 · the trophy cabinet
def cup(p, k, kind, m):
    i0 = mark()
    if kind == 0:
        lat(O, Z, [(0, .26), (.10, .27), (.14, .12), (.30, .06), (.40, .10), (.52, .26), (.82, .34), (.90, .36), (.90, .30), (.6, .2)], m, 9)
        for s in (-1, 1): pipe([V((s * .30, 0, .82)), V((s * .54, 0, .78)), V((s * .5, 0, .56)), V((s * .24, 0, .52))], .035, m, 4)
    if kind == 1: box(Z * .10, (.42, .34, .2), bark, .02); slab(Z * .60, X, Z, F, star(.38, .18), .12, m, .02)
    if kind == 2: box(Z * .10, (.46, .34, .2), bark, .02); critter('fish', V((0, 0, .18)), 0, .72, 1, m)
    if kind == 3: lat(O, Z, [(0, .24), (.10, .25), (.16, .08), (.5, .06), (.56, .2), (.6, .2)], m, 10); ball(Z * .78, .22, m, 10, 6)
    if kind == 4:
        rod(V((0, .02, .4)), V((0, -.05, .4)), .34, m, 18, .02); slab(Z * .4 + F * .07, X, Z, F, star(.2, .1), .04, ivory)
        for s in (-1, 1): beam(V((s * .15, .02, .70)), V((s * .26, .02, 1.05)), (.12, .02), red)
    moved(i0, shift(p) @ Matrix.Scale(k, 4))


start(); KX, KY, KW, KD, KH = 2.62, 3.93, 2.8, .80, 8.7; r_ = rng(5)
box(V((KX, KY, .32)), (KW + .2, KD + .1, .64), bark, .05); box(V((KX, KY, KH)), (KW + .3, KD + .2, .3), bark, .06)
for s in (-1, 1):
    for e in (-1, 1): box(V((KX + s * (KW / 2 - .08), KY + e * (KD / 2 - .08), KH / 2 + .1)), (.18, .18, KH - .5), bark, .02)
for i in range(5):
    z = .64 + 1.5 * i
    if i: box(V((KX, KY, z)), (KW - .2, KD - .16, .09), wood, .01)
    if i == 4:                                                                          # the plaque, high enough to see over the clothes rail
        sign(V((KX, KY - .1, z + .78)), F, 1.36, 1.22, part, gold, .05, .08)
        for s in (-1, 1): cup(V((KX + s * .98, KY - .05, z + .05)), 1.0, 1, gold)
    else:
        for j in range(3): cup(V((KX - .86 + .86 * j, KY - .05, z + .05)), r_.uniform(.92, 1.10), (i * 3 + j * 2) % 5, (gold, gold, steel)[(i + j) % 3])
for x in (-1.1, 1.1): rod(V((KX + x, KY - .2, KH - .16)), V((KX + x, KY - .2, KH - .22)), .16, glow, 10)
ball(V((KX + .12, KY - KD / 2 - .06, 4.2)), .09, gold, 8, 5); done('S5_Cabinet', 'TT_Ground', V((KX, KY, 0)))
start()
for s in (-1, 1): box(V((KX + s * (KW / 4 - .02), KY - KD / 2 - .01, KH / 2 + .1)), (KW / 2 - .2, .03, KH - .9), glass + starch)
box(V((KX, KY + KD / 2 + .01, KH / 2 + .1)), (KW - .3, .03, KH - .9), glass + starch)
done('S5_Glass', 'S5_Cabinet', V((KX, KY, 0)))

# 6 · the Transfer of the Century
start()                                                                                  # helicopter seat
def seatb(u, v): a = lerp(radians(100), radians(260), u); z = lerp(5.6, 11.4, v); k = 1 - .75 * max(0, v - .6) * (2 * u - 1) ** 2; return V((2.85 * k * sin(a), .5 - 2.35 * cos(a) * (1 - .1 * v), z - .5 * abs(2 * u - 1) ** 3 * (v > .5) * v))
cloth(seatb, 18, 12, gold, .34, inside=ivory, uv=lambda u, v: (tw(u * 3), tw(v * 3)))
pipe([seatb(0, i / 10) for i in range(11)] + [seatb(i / 14, 1) for i in range(1, 14)] + [seatb(1, 1 - i / 10) for i in range(11)], .2, gold, 8)
for s in (-1, 1): pipe([V((s * 2.74, 1.2, 7.1)), V((s * 3.35, 0, 7.2)), V((s * 3.4, -1.0, 7.15))], [.22, .24, .2], gold, 9); rod(V((s * 3.4, -.8, 7.2)), V((s * 3.4, -.86, 7.95)), .06, rub, 7); ball(V((s * 3.4, -.87, 8.05)), .15, red, 9, 6); pipe([V((s * 3.3, 0, 7.1)), V((s * 3.0, .5, 6.2)), V((s * 1.8, 1.4, 5.7))], .12, gold, 7)
pipe([V((0, 2.6, 9.6)), V((0, 4.4, 10.3)), V((0, 7.2, 10.9))], [.75, .46, .20], gold, 12); slab(V((0, 7.35, 11.4)), Y, Z, X, [(-.5, -.5), (.25, -.5), (.62, 1.0), (.1, 1.0)], .16, gold, .03)      # tail
pipe([V((0, 2.75, 10.6)), V((0, 2.65, 14.0)), V((0, 1.0, 16.1)), V((0, -.4, 16.55))], [.28, .22, .2, .18], gold, 10); rod(V((0, -.4, 16.4)), V((0, -.4, 17.0)), .28, orange, 12, .03); done('S6_Seat', 'TT_Body', BP_)


def blades(R_, w, n, m, th):
    for i in range(n): d = polar(tau * i / n); t = (Z.cross(d) + Z * .16).normalized(); slab(d * R_ * .53, d, t, d.cross(t), [(-R_ * .47, -w * .35), (R_ * .3, -w * .5), (R_ * .47, -w * .36), (R_ * .47, w * .36), (R_ * .3, w * .5), (-R_ * .47, w * .35)], th, m, .02)


start(); blades(3.1, .66, 4, gold, .1); lat(O, Z, [(-.12, .34), (.12, .36), (.28, .16), (.32, .004)], orange, 14)
for i in range(4): d = polar(tau * i / 4); t = (Z.cross(d) + Z * .16).normalized(); box(d * 2.78, (.42, .68, .13), red, 0, (d, t, d.cross(t)))
link('S6_Rotor', finish('S6_Rotor', MATS), 'S6_Seat', shift(0, -.4, 17.05))
start(); blades(.95, .26, 3, gold, .05); ball(O, .13, orange, 8, 5); moved(0, turn(90, 'Y')); link('S6_TailRotor', finish('S6_TailRotor', MATS), 'S6_Seat', shift(.26, 7.45, 11.5))
start()                                                                                  # golden pen, nib at the origin
slab(Z * .55, X, Z, F, [(0, -.55), (.34, .35), (.30, .95), (-.30, .95), (-.34, .35)], .18, steel, .04); rod(V((0, -.11, .75)), V((0, .11, .75)), .07, rub, 8); box(V((0, -.10, .30)), (.03, .02, .8), rub)
lat(O, Z, [(1.4, .30), (1.7, .46), (2.7, .56), (3.2, .58), (3.25, .70), (3.6, .70), (3.65, .62), (7.4, .72), (7.45, .84), (7.95, .84), (8.0, .80), (13.0, .74), (13.6, .60), (13.65, .48), (14.1, .40), (14.2, .1)], gold, 20, True, lambda i, j: blue if j in (0, 1, 2) else orange if j == 8 else gold)
pipe([V((0, -.70, 13.3)), V((0, -1.08, 13.2)), V((0, -1.02, 11.6)), V((0, -.88, 9.6))], [.12, .14, .12, .17], steel, 8); text('SIGN HERE', V((0, -.70, 5.5)), Z, -X, F, .52, blue, .1)
link('S6_Pen', finish('S6_Pen', MATS), 'TT_Ground', shift(-3.92, -2.0, .16) @ turn(-14.5, 'Y'))
start()                                                                                  # and the contract, as long as he is patient
def ctr(u, v): return V((-3.95 + 1.9 * (u - .5), -1.35 - 2.35 * v, .14 + .05 * sin(v * 9) + .55 * max(0, v - .86) / .14))
cloth(ctr, 3, 10, contract, .03, uv=lambda u, v: (u, 1 - v), flip=True); rod(ctr(0, 1), ctr(1, 1), .12, gold, 8); done('S6_Contract', 'TT_Ground', V((-3.9, -2, 0)))
start(); box(O, (1.15, 1.7, 1.05), rub, .1); lat(F * .84, F, [(0, .40), (.35, .40), (.38, .50), (.72, .54), (.72, .44)], steel, 16, False, lambda i, j: orange if j == 2 else rub); rod(F * 1.20, F * 1.24, .43, water, 14)
box(V((.62, .1, .25)), (.10, .8, .4), orange, .02); box(V((0, .3, .72)), (.5, .9, .4), blue, .05); ball(V((-.40, -.7, .64)), .11, red, 7, 5); lat(V((0, -.5, .74)), F, [(0, .12), (.2, .3), (.22, .28)], steel, 10, False); lat(V((0, -.68, .74)), F, [(0, .25), (.03, .004)], glow, 10, False); TV = finish('S6_Cam', MATS)
CAMS = [(V((-8.2, -1.9, 5.6)), V((-3.95, -1.05, .2))), (V((6.6, -4.0, 8.3)), V((3.72, -1.8, .2))), (V((7.6, 2.0, 7.0)), V((3.95, 1.1, .2))), (V((-7.6, 2.2, 8.2)), V((-3.95, 1.1, .2)))]; start()
for c, f in CAMS:
    d = V((c.x, c.y, 0)).normalized(); e = c - Z * .62; pipe(curve(f, f + d * 1.2 + Z * 3, e - d * .8 - Z * 2.6, e, 12), [.19 - .007 * i for i in range(13)], blue, 8); rod(f - Z * .1, f + Z * .35, .32, orange, 10, .03); rod(e - Z * .1, e + Z * .14, .22, gold, 9)
done('S6_Booms', 'TT_Ground')
for i, (c, f) in enumerate(CAMS, 1): t = V((0, -.6, 11.6)) - c; y = -t.normalized(); x = y.cross(Z).normalized(); M = Matrix((x, y, x.cross(y))).transposed().to_4x4(); M.translation = c; link(f'S6_Cam_{i}', TV, 'TT_Ground', M)
start()
for s in (-1, 1): q = spline([V((s * 4.12, 3.95, .1)), V((s * 5.5, 3.95, 8)), V((s * 6.9, 3.95, 16)), V((s * 7.9, 3.95, 24.7))], 5); pipe(q, [.23 - .006 * i for i in range(len(q))], gold, 10); ball(q[-1] + Z * .15, .3, orange, 10, 7); rod(q[0], q[0] + Z * .6, .4, blue, 12, .04)
pipe([V((-7.85, 3.95, 24.3)), V((0, 3.95, 23.75)), V((7.85, 3.95, 24.3))], .07, rope, 6); done('S6_Poles', 'TT_Ground')
start(); bigshirt(10.2, 7.2, .20, .55, 26, 11, 6.5); link('S6_Sail', finish('S6_Sail', MATS), 'TT_Ground', shift(0, 3.95, 24.1))
