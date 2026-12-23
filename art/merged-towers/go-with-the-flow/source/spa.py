"""Everything that is new in the spa. Runs inside build.py with the spa's kit: gx, gy, gz turn a place on Gurgle's own tower into one here."""
R = random.Random(11); BG = towers.BIG; GV = V(towers.GURGLE_AT)
at = lambda x, y, z: GV + V((x, y, z)) * BG

# ---------------------------------------------------------------- ground
corner = [(cx * 11.6 + 2.4 * cos(radians(a0 + 15 * i)), cy * 2.6 + 2.4 * sin(radians(a0 + 15 * i))) for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(7)]
slab(V((0, 0, -.45)), X, Y, Z, corner, 1.6, 'stone', .16); slab(V((0, 0, .37)), X, Y, Z, [(x * .965, y * .91) for x, y in corner], .06, 'pebble', .02)
for i in range(34):                                          # pebbles along the edge
    a = tau * i / 34 + R.uniform(-.04, .04); x, y = 12.9 * cos(a), 4.35 * sin(a)
    x, y = max(-12.9, min(12.9, x * 1.35)), max(-4.45, min(4.45, y * 1.5)); r = R.uniform(.22, .46); ball(V((x, y, .42)), (r, r * R.uniform(.7, 1), r * .5), R.choice(['stone', 'stonedark', 'pebble', 'moss']), 9, 5)
done('GF_Ground', O, 'GF_Base')

# ---------------------------------------------------------------- the hot tub he sits in
TC, TR, TH = V((GV.x, GV.y - .15, .35)), 5.4, 2.55
for i in range(34):                                          # staves
    a = tau * i / 34; u = V((cos(a), sin(a), 0)); w = V((-u.y, u.x, 0)); h = TH + .06 * sin(i * 2.3); slab(TC + u * TR + Z * h / 2, w, Z, u, rect(tau * TR / 34 - .03, h, .05, 1), .30, 'cedar' if i % 3 else 'cedardark', .04)
for z in (.55, 1.95): ring(TC + Z * z, Z, TR + .17, .09, 'steel', 48, 6)
ring(TC + Z * (TH + .06), Z, TR, .20, 'cedar', 48, 7, flat=.6); done('GF_Tub', TC, 'GF_Base')
W_ = TC + Z * (TH - .42); lat(W_, Z, [(0, TR - .14), (.02, TR * .7), (.05, TR * .45), (.02, .1)], 'water', 36, True, rep=3)
for i in range(11):                                          # flowers on the water, only where there is water to see
    a = tau * (i * .382) + .3; r = R.uniform(4.45, 4.95); p = W_ + V((r * cos(a), r * sin(a), .07)); t = R.uniform(0, 6)
    for j in range(5): q = t + tau * j / 5; ball(p + V((.17 * cos(q), .17 * sin(q), .05)), (.17, .17, .06), 'petal' if i % 3 else 'white', 6, 3)
    ball(p + Z * .10, (.09, .09, .07), 'duck', 7, 5)
done('GF_Water', W_, 'GF_Base')


def duck(p, k, turn, name, parent, crown_=False):
    c, s = cos(turn), sin(turn); q = lambda x, y, z: p + V((x * c - y * s, x * s + y * c, z)) * k
    soft([(q(0, 0, .42), (.62 * k, .72 * k, .42 * k)), (q(0, .62, .62), (.22 * k, .30 * k, .22 * k)), (q(0, -.34, 1.12), (.43 * k,) * 3)], 'duck', .11 * k, 4)
    for s_ in (1, -1): ball(q(s_ * .17, -.70, 1.24), (.075 * k,) * 3, 'rub', 8, 6); ball(q(s_ * .56, .10, .52), (.14 * k, .34 * k, .22 * k), 'duck', 9, 6)
    ball(q(0, -.82, 1.05), (.20 * k, .22 * k, .09 * k), 'orange', 10, 6)
    if crown_: lat(q(0, -.30, 1.48), Z, [(0, .24 * k), (.10 * k, .26 * k), (.34 * k, .33 * k), (.10 * k, .22 * k)], 'gold', 10)
    return done(name, p, parent)


duck(W_ + V((-3.6, -3.15, 0)), .70, -.6, 'GF_Duck_1', 'GF_Base'); duck(W_ + V((3.65, -3.1, 0)), .56, .8, 'GF_Duck_2', 'GF_Base')

# ---------------------------------------------------------------- Gurgle is looked after
EYES = [at(s * 1.22, -1.70, 10.50) for s in (-1, 1)]
for s, n, e in ((-1, 'L', EYES[0]), (1, 'R', EYES[1])):      # pivot in the eyeball, so a slice can slide up over it
    d = V((s * .10, -1, .10)).normalized(); c = e + d * (1.04 if s < 0 else 1.10) * BG; r = 1.02 * BG; lat(c, d, [(0, r), (.30, r), (.34, r * .96)], 'cucumberskin', 26, True, colors=lambda i, j: 'cucumberskin' if j == 0 else 'cucumber'); sticker(c + d * .345, d, r * 1.94, r * 1.94, 'cucumber', True)
    ball(c + d * .36 + V((s * .45, 0, .75)), (.10, .06, .12), 'white', 7, 5); ball(c + d * .36 + V((s * .62, 0, .45)), (.06, .05, .08), 'white', 7, 5); done('GF_Cucumber_' + n, e, 'GU_Lid')
CUP = [at(s * 3.72, .35, 9.15) for s in (-1, 1)]             # headphones as big as armchairs
for s, c in zip((-1, 1), CUP):
    d = X * s; lat(c - d * .35, d, [(-.55, 1.25), (-.60, 1.75), (-.30, 2.02), (.05, 2.02), (.30, 1.80), (.30, 1.0)], 'towel', 30, True, rep=3)
    lat(c + d * .02, d, [(0, 1.80), (.22, 1.98), (.75, 1.98), (.98, 1.78), (1.02, 1.35)], 'walnut', 30, True, rep=2); ring(c + d * .98, d, 1.62, .14, 'gold', 30, 7); lat(c + d * 1.0, d, [(0, 1.42), (-.10, 1.30), (-.28, .60), (-.05, .55), (.16, .34), (.20, .05)], 'cushion', 26, True, colors=lambda i, j: 'gold' if j > 2 else 'cushion')
    box(c + V((d.x * .45, 0, 2.05)), (.55, 1.0, .75), 'gold', .08)
arc = [at(3.98 * cos(q), .35 - .15 * sin(q), 9.15 + 5.2 * sin(q)) for q in [radians(14 + 152 * i / 26) for i in range(27)]]; pipe(arc, .30, 'walnut', 10, flat=.62, up=Y, vrep=3); pipe([p + V((0, 0, -.02)) for p in arc[6:21]], .56, 'towelblue', 12, flat=.75, up=Y, vrep=3)
c = CUP[0]; tip = at(-2.1, -4.6, 7.95); pipe(catmull([c + V((-.7, -1.2, -1.2)), at(-4.3, -2.3, 7.7), at(-3.7, -4.0, 7.6), tip], 5), .12, 'steel', 8); ball(tip, (.46, .42, .40), 'rub', 14, 9); done('GF_Headphones', at(0, 2.05, 7.02), 'GU_Lid')

m = Matrix.Diagonal((BG, BG, BG)).to_4x4()                    # a coconut with a straw and an umbrella, in the hand that used to hold the plunger
i0 = len(G.vs); lat(O - Z * .55, Z, [(0, .35), (.12, .72), (.45, .95), (.85, .98), (1.15, .86), (1.16, .74), (1.0, .70)], 'walnut', 22, True, rep=2, colors=lambda i, j: 'walnut' if j < 4 else 'white')
lat(Z * .48, Z, [(0, .72), (.01, .1)], 'water', 16); pipe([V((.2, 0, .3)), V((.42, .05, 1.35)), V((.72, .08, 1.70)), V((1.05, .08, 1.72))], .075, 'coral', 8)
rod((-.32, .1, .3), (-.62, .15, 1.9), .035, 'cedar', 6); u = V((-.30, .05, 1.6)).normalized(); lat(V((-.62, .15, 1.9)), -u, [(-.10, .03), (.0, .20), (.30, .85), (.31, .80)], 'petal', 12, True, colors=lambda i, j: ('petal', 'white')[i // 1 % 2]); box(V((0, -.93, .12)), (.5, .12, .28), 'cream', .03)
done('GF_Coconut', O, None)

# ---------------------------------------------------------------- the cistern: towel, hot stones, one more duck
top, yf, yb = 14.98, 3.85 - 1.22, 3.85 + 1.22; prof = [(yf - .06, 10.75), (yf - .10, 11.6), (yf - .08, 12.6), (yf - .06, 13.6), (yf - .14, 14.4), (yf - .06, 14.85), (yf + .35, top), (yb - .4, top), (yb + .10, 14.75), (yb + .12, 13.2)]
def cloth(off, u): return [[at(-2.05 + 4.1 * i / 12, y + (.05 * sin(i * 1.7 + j) if j < 5 else 0) + off[0] * (1 if j > 7 else -1 if j < 6 else 0), z + (off[0] if 5 < j < 8 else 0) - (.05 * sin(i * 1.1) if j == 0 else 0)) for i in range(13)] for j, (y, z) in enumerate(prof)]
front, back_ = cloth((.05,), 1), cloth((0,), -1); n5 = 5
grid(front[:n5], 'his', lambda j, i: (i / 12, j / (n5 - 1))); grid(front[n5 - 1:], 'towel', lambda j, i: (tw(i / 6 + 1e-6), tw(j / 2 + 1e-6))); grid(back_, 'towel', flip=True); pipe(front[0], .10, 'purple', 7); pipe(front[-1], .09, 'purple', 7)
done('GF_Towel', at(0, 3.85, 14.9), 'GU_Body')
z = 15.05; STONES = at(0, 3.85, z)
for k, (rx, ry, h, m_, dx) in enumerate(((2.35, 1.55, 1.75, 'stonedark', 0), (1.85, 1.30, 1.10, 'stone', .18), (1.45, 1.10, .92, 'stonedark', -.16), (1.05, .85, .74, 'stone', .10))): ball(at(dx, 3.85, z + h / 2), (rx * BG, ry * BG, h / 2 * BG * 1.05), m_, 26, 12); z += h * .97
STACK = at(.10, 3.85, z); done('GF_Stones', STONES, 'GU_Body'); duck(STACK - Z * .12, 1.15, .35, 'GF_Duck_3', 'GF_Stones', True)


def puff(p, k, name, parent):
    ball(p, (.9 * k, .75 * k, .8 * k), 'steam', 12, 8); ball(p + V((.75, .1, .28)) * k, (.62 * k,) * 3, 'steam', 10, 7); ball(p + V((-.72, 0, .22)) * k, (.66 * k,) * 3, 'steam', 10, 7); ball(p + V((.1, .1, .72)) * k, (.62 * k,) * 3, 'steam', 10, 7); return done(name, p, parent)


STEAM = [puff(p, k, 'GF_FX_Steam_%d' % (i + 1), 'GF_Base') for i, (p, k) in enumerate(((at(-2.3, 3.2, 15.6), 1.0), (at(2.3, 3.4, 15.9), 1.15), (at(1.0, 3.2, 18.4), .85), (W_ + V((-4.2, -1.2, .5)), .9), (W_ + V((4.3, .2, .5)), 1.0), (W_ + V((-1.2, -4.4, .4)), .75)))]

# ---------------------------------------------------------------- bamboo fountain, 25 m
BX, BY, ML = -13.0, 1.9, 2.2; LIPX = BX + ML + .85


def bamboo(a, b, r, m='bamboo', gap=1.9, n=12, tip=True):
    """a pole with knots, cut at a slant"""
    a, b = V(a), V(b); L = (b - a).length; d = (b - a).normalized(); k = max(1, round(L / gap)); pr = [(0, r)]
    for i in range(1, k): z = L * i / k; pr += [(z - .10, r * .97), (z - .04, r * 1.13), (z + .04, r * 1.13), (z + .10, r * .97)]
    lat(a, d, pr + [(L, r)], m, n, True, rep=2)
    if tip: lat(a + d * (L + .005), d, [(0, r * .99), (.012, r * .70), (-.25, r * .62)], 'bambooend', n, True)


POLES = [(0, .55, 25.2, .62), (-1.05, .2, 21.4, .52), (.95, .95, 19.0, .50), (-.35, -.62, 15.6, .46), (-1.35, 1.25, 23.3, .44), (.15, 1.65, 12.2, .48)]
for i, (x, y, h, r) in enumerate(POLES): bamboo((BX + x, BY + y, .2), (BX + x * 1.12, BY + y * 1.12, h), r, 'bamboo' if i % 2 == 0 else 'bamboodark')
for z in (3.2, 12.0, 18.6): [ring(V((BX - .12, BY + .55, z + q * .26)), Z, 1.55 if z < 12 else 1.45, .15, 'rope', 18, 5) for q in (-1, 0, 1)]
bamboo((BX - .3, BY + .45, 24.0), (LIPX - .2, BY - .55, 23.55), .40, 'bamboodark', 1.2); done('GF_Bamboo', V((BX, BY, 0)), 'GF_Base')
for k, (x, z, t) in enumerate(((BX - 1.0, 14.5, .3), (BX + 1.2, 10.8, -.4), (BX - .4, 23.0, .6), (BX + .5, 17.6, -.2))):     # leaves
    for i in range(6): a = t + tau * i / 6; d = V((cos(a), sin(a) * .8, .35 - .25 * (i % 2))); p = V((x, BY - .3, z)); w = d.cross(Z).normalized() * .22; i0 = len(G.vs); G.vs.extend([p, p + d * .7 + w, p + d * 1.9 - Z * .5, p + d * .7 - w]); face([i0, i0 + 1, i0 + 2, i0 + 3], 'leaf', [(.5, 1), (1, .5), (.5, 0), (0, .5)]); face([i0 + 3, i0 + 2, i0 + 1, i0], 'leaf', [(0, .5), (.5, 0), (1, .5), (.5, 1)])
done('GF_Leaves', V((BX, BY, 14)), 'GF_Base')
DIP = [V((BX + .75, BY - 1.75, z)) for z in (20.6, 16.9, 9.0)]; REST_TILT = -15
for i, p in enumerate(DIP):                                  # each one fills up, tips over, and knocks on its stone
    for s in (1, -1): bamboo(p + V((0, s * .72, -1.2)), p + V((0, s * .72, .75)), .19, 'bamboodark', 9, 10); rod(p + V((0, s * .72, -1.05)), V((BX + .3, BY + .45, p.z - 1.05)), .15, 'cedardark', 8)
    rod(p - Y * .95, p + Y * .95, .12, 'steel', 10); q = p + V((-1.9, 0, -1.28)); ball(q, (.62, .55, .38), 'stonedark', 14, 8); rod(q - Z * .1, V((BX - .2, BY + .4, q.z - .6)), .16, 'cedardark', 8)
done('GF_Frame', V((BX, BY, 0)), 'GF_Base')
for i, p in enumerate(DIP):                                  # built level. The tail is the shut end
    lat(p - X * 2.35, X, [(0, .30), (.12, .44), (1.0, .43), (1.04, .50), (1.12, .50), (1.16, .43), (2.9, .43), (2.94, .50), (3.02, .50), (3.06, .43), (2.35 + ML, .44)], 'bamboo', 18, False, rep=2); i0 = len(G.vs)
    lat(p + X * ML, X, [(0, .44), (.01, .33), (-1.5, .31), (-1.52, .02)], 'bambooend', 18, True); lat(p - X * 2.35, -X, [(0, .30), (.02, .05)], 'bambooend', 14); ring(p, X, .47, .09, 'rope', 14, 5); done('GF_Dipper_%d' % (i + 1), p, 'GF_Frame')



def stream(p, q, r, name):
    """falling water. Pivot at the top, so it can grow downwards"""
    p, q = V(p), V(q); L = p.z - q.z; pipe([p + (q - p) * V((1, 1, 1)).x * t for t in (0, .15, .35, .6, .8, 1)], smooth1([r * .8, r, r * 1.1, r * 1.05, r * 1.2, r * 1.7], 1)[:6], 'water', 10, mod=lambda i, a: 1 + .16 * sin(i * 2.1 + 3 * tau * a)); return done(name, p, 'GF_Frame')


stream((LIPX - .25, BY - .60, 23.45), (LIPX - .25, BY - 1.7, DIP[0].z + .75), .24, 'GF_FX_Spout')
LOWX = DIP[0].x + ML - .15
for i in range(3): stream((LOWX, DIP[i].y, DIP[i].z - 1.1), (LOWX + .1, DIP[i].y, (DIP[i + 1].z + .65) if i < 2 else 2.0), .33, 'GF_FX_Fall_%d' % (i + 1))
BC = V((LOWX - .1, BY - 1.75, .4)); lat(BC, Z, [(0, 1.25), (.5, 1.62), (1.45, 1.72), (1.62, 1.60), (1.60, 1.36), (1.15, 1.28)], 'stone', 26, True, colors=lambda i, j: 'moss' if j == 2 and i % 7 < 2 else 'stone'); lat(BC + Z * 1.30, Z, [(0, 1.32), (.02, .1)], 'water', 22, True, rep=2)
done('GF_Basin', BC, 'GF_Base')

# ---------------------------------------------------------------- where Max stands, and his console turned down to MIN
MB = V((towers.MAX_AT[0], towers.MAX_AT[1], 0)); PT = towers.MAX_AT[2] + 1.1
for j, (rx, ry, h, m_) in enumerate(((4.75, 3.75, .90, 'stonedark'), (4.35, 3.45, .80, 'stone'))): z0 = .35 + .85 * j; lat(MB + Z * z0, Z, [(0, .88), (.12, .97), (h * .5, 1.0), (h - .10, .96), (h, .88)], m_, 40, True, rep=4); k_ = len(G.vs) - 5 * 40; G.vs[k_:] = [V((MB.x + (p.x - MB.x) * rx, MB.y + (p.y - MB.y) * ry, p.z)) for p in G.vs[k_:]]
for a in range(0, 360, 24): p = MB + V((4.6 * cos(radians(a)), 3.6 * sin(radians(a)), 1.15)); r = .30 + .12 * sin(a); ball(p, (r * 1.3, r, .16), 'moss', 9, 5)
done('GF_Plinth', MB, 'GF_Base')
TM = Matrix.Translation(V(towers.MAX_AT)) @ Matrix.Rotation(radians(towers.MAX_TURN), 4, 'Z'); mxp = lambda x, y, z: TM @ V((x, y, z))
ax = TM.to_3x3(); cx, cy = ax @ X, ax @ Y; cu = (cy * .42 + Z * .91).normalized(); cn = cx.cross(cu).normalized(); CC = mxp(5.05, -2.75, 5.0)          # the slope of the console
for s in (1, -1): slab(mxp(5.05 + s * 1.35, -2.35, 3.0), cy, Z, cx, [(-.85, -1.95), (.95, -1.95), (.95, 2.55), (.55, 2.75), (-.85, 1.45)], .22, 'walnut', .04)
slab(CC - cn * .05, cx, cu, cn, rect(2.75, 2.35, .12), .28, 'navy', .05); slab(CC - cu * 1.32 + cn * .02, cx, cu, cn, rect(2.8, .22, .05), .34, 'gold', .03); box(mxp(5.05, -2.2, 1.55), (2.5, 1.5, .5), 'walnut', .06, ax=(cx, cy, Z))
done('GF_Console', CC, 'GF_Base'); KN = CC + cn * .10 - cu * .55 + cx * .15
lat(KN, cn, [(0, .74), (.16, .74), (.20, .62), (.62, .56), (.72, .44)], 'gold', 28); a = radians(140); k = -(cx * sin(a)) + cu * -cos(a) * -1; box(KN + cn * .74 + (cu * cos(radians(135)) - cx * sin(radians(135))) * .28, (.10, .36, .05), 'coral', .01, ax=((cx * cos(radians(135)) + cu * sin(radians(135))), (cu * cos(radians(135)) - cx * sin(radians(135))), cn)); done('GF_Knob', KN, 'GF_Console')

MICB = mxp(2.75, -4.05, 0); MICB.z = PT; HEADM = mxp(2.3, -4.1, 10.45); lat(MICB, Z, [(0, .85), (.14, .85), (.22, .60), (.30, .14)], 'navy', 24); J = V((MICB.x, MICB.y, 8.6)); rod(MICB + Z * .2, J, .10, 'steel', 10); ball(J, .22, 'gold', 12, 8); rod(J - (HEADM - J) * .25, HEADM, .075, 'steel', 8); ball(J - (HEADM - J) * .27, .24, 'navy', 12, 8)
d = (mxp(0, -1.6, 11.9) - HEADM).normalized(); lat(HEADM - d * .75, d, [(0, .30), (.05, .42), (.9, .46), (.95, .52), (1.05, .52)], 'steel', 20, colors=lambda i, j: 'navy' if j < 2 else 'gold'); ball(HEADM + d * .50, (.50, .50, .50), 'steel', 18, 12); ring(HEADM + d * .32, d, .53, .07, 'gold', 20, 6)
sc = HEADM + d * 1.18; ring(sc, d, .72, .06, 'rub', 26, 6); sticker(sc, d, 1.4, 1.4, 'rub', True); sticker(sc - d * .01, -d, 1.4, 1.4, 'rub', True); pipe([sc - Z * .72, sc - Z * 1.2 - d * .5, J + (HEADM - J) * .72], .04, 'steel', 6); done('GF_Mic', MICB, 'GF_Base')
JK = V((4.35, 3.75, .42)); box(JK + Z * .32, (1.0, 1.0, .75), 'walnut', .08); lat(JK + Z * .70, Z, [(0, .32), (.10, .32), (.12, .20), (.45, .18)], 'gold', 16)
pipe(catmull([MICB + V((-.6, .1, .1)), MICB + V((-1.6, .3, .02)), V((5.9, -2.9, 1.15)), V((4.9, -2.2, .52)), V((4.3, .4, .52)), V((4.7, 2.4, .52)), JK + V((.1, -.45, .2))], 5), .09, 'orange', 7); done('GF_Jack', JK, 'GF_Base'); CORD_A = JK + Z * 1.12; CORD_B = CUP[1] + V((.75, 1.1, -1.95))
L = (CORD_B - CORD_A).length; turns = 24; pts = [V((0, 0, L * t)) + V((.33 * cos(tau * turns * t), .33 * sin(tau * turns * t), 0)) * min(1, 9 * t, 9 * (1 - t)) + V((0, -1.5 * sin(pi * t), 0)) for t in [i / (turns * 7) for i in range(turns * 7 + 1)]]
pipe(pts, .105, 'orange', 6); o = done('GF_Cord', O, 'GF_Base'); o['length'] = L

# ---------------------------------------------------------------- signs
def board(c, w, h, m, frame_='cedardark', d=F, up=Z, back='cedar'):
    u = up.cross(d).normalized() * 1.0; u = u if u.x > 0 else -u; slab(c, u, up, d, rect(w + .35, h + .35, .18), .30, frame_, .06); sticker(c + d * .165, d, w, h, m, up=up); slab(c - d * .17, u, up, d, rect(w, h, .1), .05, back, .01)


SX, SZ = 10.45, 21.1; W2, H2 = 9.0, 9.0 * .563
for s in (1, -1): bamboo((SX + s * 5.15, 3.4, .2), (SX + s * 5.15, 3.4, 25.3), .46, 'bamboo'); [ring(V((SX + s * 5.15, 3.4, z + q * .22)), Z, .50, .11, 'rope', 16, 5) for z in (18.9, 23.4) for q in (-1, 0, 1)]
for z in (18.9, 23.4): bamboo((SX - 6.1, 3.0, z), (SX + 6.1, 3.0, z), .27, 'bamboodark', 1.9, 12)
board(V((SX, 2.62, SZ)), W2, H2, 'letgo'); 
for s in (1, -1):                                            # a small roof with turned-up corners, like a real retreat
    rows = [[V((SX + x * 6.9, 3.2 + s * (.12 + 2.15 * t), 27.2 - 1.75 * t ** .7 + .85 * abs(x) ** 3 * (.35 + .65 * t))) for x in [i / 7 - 1 for i in range(15)]] for t in (0, .25, .5, .75, 1)]; grid(rows, 'cedardark', lambda j, i: (tw(j / 2 + 1e-6), tw(i / 3 + 1e-6)), flip=s > 0); grid([[p - Z * .22 for p in r] for r in rows], 'cedar', flip=s < 0); pipe(rows[-1], .20, 'coral', 8)
    for e in (0, -1): pipe([r[e] for r in rows], .18, 'coral', 8)
pipe([V((SX + x * 7.0, 3.2, 27.32 + .85 * abs(x) ** 3 * .35)) for x in [i / 7 - 1 for i in range(15)]], .30, 'coral', 9); [ball(V((SX + s * 7.05, 3.2, 27.65)), .42, 'gold', 12, 8) for s in (1, -1)]
done('GF_Gate', V((SX, 3.4, 0)), 'GF_Base')
board(V((10.6, -4.3, 1.72)), 3.7, 2.08, 'volume'); done('GF_Volume', V((10.6, -4.3, .4)), 'GF_Base')           # how loud he is
c = V((3.35, -4.35, 2.35)); [rod((c.x + s * .95, c.y + .2, .35), (c.x + s * .95, c.y + .2, 3.3), .11, 'bamboodark', 9) for s in (1, -1)]; board(c, 2.75, 1.55, 'quiet'); done('GF_Quiet', V((c.x, c.y, .35)), 'GF_Base')

# ---------------------------------------------------------------- the board rack
RK = V((-11.1, -3.2, .4))
for s in (1, -1): rod(RK + V((s * 2.55, .55, 0)), RK + V((s * 2.55, .55, 3.3)), .16, 'cedardark', 10)
for z in (.55, 2.35): rod(RK + V((-2.8, .55, z)), RK + V((2.8, .55, z)), .13, 'cedar', 10)
for i, (m_, h) in enumerate((('boardred', 4.9), ('boardstripe', 5.5), ('boardteal', 5.1), ('boardstripe', 4.6), ('boardred', 5.3))):
    c = RK + V((-2.0 + i * 1.0, .05, h / 2 + .05)); lean = Quaternion(X, radians(-9)); u, v, w = X, lean @ Z, lean @ F; pts = [(.42 * sin(pi * t) ** .55 * (1 if t < .97 else .3), h * (t - .5)) for t in [j / 12 for j in range(13)]]; slab(c, u, v, w, pts + [(-x, y) for x, y in pts[-2:0:-1]], .16, m_, .05, True)
board(RK + V((0, -.85, 1.45)), 3.7, 2.08, 'boards'); done('GF_Rack', RK, 'GF_Base')

# ---------------------------------------------------------------- candles. The flames are parts of their own, so they can flicker
FL = []
for i, (x, y, h, r) in enumerate(((-6.1, -4.55, 1.2, .30), (-5.45, -4.75, .75, .34), (.55, -4.72, 1.35, .32), (1.25, -4.5, .8, .36), (5.6, -4.6, 1.0, .34), (6.35, -4.75, 1.5, .30), (7.05, -4.7, .65, .36), (12.95, -3.7, 1.3, .32), (13.3, -3.0, .8, .34))):
    p = V((x, y, .4)); lat(p, Z, [(0, r), (h - .08, r * .98), (h, r * .85), (h - .07, r * .6)], 'wax', 16); lat(p, Z, [(0, r * 1.5), (.05, r * 1.55), (.09, r * 1.5)], 'stonedark', 14); rod(p + Z * (h - .1), p + Z * (h + .10), .025, 'rub', 5); FL.append(p + Z * (h + .06))
done('GF_Candles', V((0, -4.5, .4)), 'GF_Base')
for p in FL: lat(p, Z, [(0, .03), (.10, .12), (.22, .13), (.38, .07), (.52, .01)], 'flame', 9)
done('GF_Flames', V((0, -4.5, .4)), 'GF_Base')

# ---------------------------------------------------------------- for the road: the calm whirlpool, 20 m wide, and the rubber ring
PR, HI = 10., .62                                            # like Gurgle's own it lies on the road: the rim is high, the middle just above the ground
def depth(r): r /= PR; return .10 + HI * (1 - max(0, 1 - r) ** 2.4)
twist = lambda r: 5.2 / 3 * log(r / PR + .08); rows = []; n = 72; m_ = 13
for j in range(m_ + 1):                                      # the net itself is twisted, so the foam runs in clean arms
    r = PR * (.10 + .90 * (j / m_) ** 1.25); rows.append([V((r * cos(a + twist(r)), r * sin(a + twist(r)), depth(r) + .16 * min(1, r / 3) * (1 - .75 * (r / PR) ** 4) * sin(3 * a))) for a in [tau * i / n for i in range(n)]])
join(rows[::-1], 'water', n, True, False, colors=lambda i, j: 'foam' if i % 24 in (3, 4, 5, 6) else 'water', rep=6, vrep=3); done('GF_Pool_Water', O, None)
for i in range(64): a = tau * i / 64; r = PR + .25 * sin(i * 2.7); ball(V((r * cos(a), r * sin(a), .34)), (.66 + .16 * sin(i * 1.9), .60, .52), 'foam' if i % 4 else 'white', 9, 5)
for i in range(15): a = tau * i / 15 + .1; r = PR + .95 + .25 * sin(i * 5); k = .34 + .1 * sin(i * 3); ball(V((r * cos(a), r * sin(a), .12)), (k * 1.3, k, k * .55), ('stone', 'pebble', 'stonedark')[i % 3], 10, 6)
done('GF_Pool_Rim', O, None)
ring(V((0, 0, depth(PR * .1) + .02)), Z, PR * .105, .20, 'gold', 30, 8); lat(V((0, 0, depth(PR * .1) - .03)), Z, [(0, PR * .10), (.01, .05)], 'navy', 26, True); done('GF_Pool_Hole', O, None)
for i in range(22):
    a = i * 2.39996; r = PR * (.22 + .72 * ((i + .5) / 22) ** .6); p = V((r * cos(a), r * sin(a), depth(r) + .20)); t = i * 1.3
    if i % 4 == 0:
        for j in range(8): q = t + tau * j / 8; ball(p + V((.42 * cos(q), .42 * sin(q), .10)), (.34, .20, .13), 'lotus' if j % 2 else 'petal', 8, 5)
        ball(p + Z * .22, (.20, .20, .15), 'duck', 9, 6); lat(p - Z * .06, Z, [(0, .95), (.03, .95), (.05, .1)], 'leaf', 14)
    else: ball(p, (.30, .19, .07), 'petal', 8, 4)
done('GF_Pool_Petals', O, None)
ring(O, Z, .78, .30, 'ringpink', 30, 12, rep=1); ball(V((0, -1.02, .55)), (.27, .27, .27), 'duck', 14, 9); ball(V((0, -1.02, .22)), (.20, .20, .30), 'duck', 12, 7); ball(V((0, -1.30, .50)), (.13, .14, .06), 'orange', 9, 5); [ball(V((s * .12, -1.24, .62)), .05, 'rub', 7, 5) for s in (1, -1)]; done('GF_Ring', O, None)
# two slices for a surfer's eyes: in the surfer's own metres, the origin is the root between the feet, the pivot the bone `head`
for s in (1, -1):
    d = V((s * .16, -1, .06)).normalized(); c = V((s * .102, -.376, 1.545)); lat(c, d, [(0, .094), (.028, .094), (.031, .088)], 'cucumberskin', 14, True, colors=lambda i, j: 'cucumberskin' if j == 0 else 'cucumber'); sticker(c + d * .034, d, .178, .178, 'cucumber', True)
done('GF_Surfer_Slices', V((0, -.09, 1.313)), None)

# ---------------------------------------------------------------- collision, all convex
def hull(name, sides, z0, z1):
    """an upright block. sides: its corners from above, anticlockwise"""
    i = len(G.vs); n = len(sides); G.vs.extend([V((x, y, z)) for z in (z0, z1) for x, y in sides]); face([i + k for k in range(n)][::-1], 'stone', smooth=False); face([i + n + k for k in range(n)], 'stone', smooth=False)
    for k in range(n): q = (k + 1) % n; face([i + k, i + q, i + n + q, i + n + k], 'stone', [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    done('GF_Col_' + name, O, 'GF_Base')['collision'] = 'convex'


oval = lambda x, y, rx, ry, n=14: [(x + rx * cos(tau * k / n), y + ry * sin(tau * k / n)) for k in range(n)]; block = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
hull('Ground', corner, -1.2, .45); hull('Tub', oval(TC.x, TC.y, TR + .2, TR + .2, 18), .3, 2.95); hull('Gurgle', oval(GV.x, GV.y + .6, 5.0, 4.6), 2.9, 18); hull('Cistern', block(GV.x - 3.4, GV.x + 3.4, 3.4, 8.0), 2.9, 26.5)
hull('Bamboo', oval(BX, BY + .5, 1.9, 1.9, 10), .3, 25); hull('Basin', oval(BC.x, BC.y, 1.7, 1.7, 10), .3, 2.0); hull('Plinth', oval(MB.x, MB.y, 4.6, 3.6), .3, PT); hull('Max', oval(MB.x, MB.y, 3.4, 2.5, 12), PT, 17.4)
hull('Console', [(p.x, p.y) for p in (mxp(3.6, -3.3, 0), mxp(6.5, -3.3, 0), mxp(6.5, -1.3, 0), mxp(3.6, -1.3, 0))], .3, 6.0); hull('Rack', block(RK.x - 2.8, RK.x + 2.8, RK.y - 1.1, RK.y + .8), .3, 5.4)
for s, n in ((-1, 1), (1, 2)): hull('Post_%d' % n, oval(SX + s * 5.15, 3.4, .55, .55, 8), .2, 25.3)
