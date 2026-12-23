"""Always moving: shoes, a van, and at last a parcel. Runs inside build.py after ladder.py."""
exec(compile(open(SRC + '/mates.py', encoding='utf8').read(), 'mates.py', 'exec'))


# ---- 1: running shoes ------------------------------------------------------------------------------------------------------------------------------
def shoe(leg_sock=True):
    """Origin at the ankle, 0.75 m above the ground, toes to -Y. 2.4 m long."""
    ys = [.72, .62, .30, -.10, -.60, -1.10, -1.50, -1.68]
    wid = [.30, .50, .58, .56, .60, .64, .50, .22]
    top = [.35, .46, .44, .30, .02, -.20, -.32, -.42]
    n = 14
    outline = [(-w, y) for w, y in zip(wid, ys)] + [(w, y) for w, y in zip(wid[::-1], ys[::-1])]
    slab((0, 0, -.605), X, Y, UP, [(x * 1.10, y * 1.05 - .0) for x, y in outline], .29, white, .05, True, side=sole)
    slab((0, 0, -.735), X, Y, UP, [(x * 1.04, y * 1.0) for x, y in outline], .05, mintdark)
    rows = []
    for y, w, h in zip(ys, wid, top): rows.append([V((w * copysign(abs(cos(t)) ** .75, cos(t)), y, -.50 + (h + .50) * abs(sin(t)) ** .8)) for t in [pi * i / (n - 1) for i in range(n)]])
    join(rows, white, n, cap=False, wrap=False)
    for r in (0, -1):
        b = len(G.vs)
        G.vs.extend(rows[r])
        face(list(range(b, b + n))[::1 if r else -1], mint if not r else white)
    sk = Skin(b - 8 * n - n)
    for s in (1, -1): sk.decal((s * .5, -.28, -.18), X * s, 1.35, .62, shoe_, 8, 4, .02, sub=(.10, .14, .82, .88))
    sk.decal((0, .66, .05), Y, .5, .5, mint, 4, 3, .02)
    ring((0, .20, .47), V((0, -.10, 1)), .43, .13, mint, 18, 6)
    slab((0, -.36, .42), X, (UP + F * .35).normalized(), (F - UP * -.35).normalized(), rect(.52, .62, .14), .10, mint, .02)
    for k in range(4):
        y = -.42 - .22 * k
        for s in (1, -1):
            a, b = sk.hit((s * .30, y, 1), UP)[0], sk.hit((-s * .30, y - .16, 1), UP)[0]
            pipe([a, (a + b) / 2 + UP * .06, b], .045, mintdark, 4)
    c = sk.hit((0, -.40, 1), UP)[0] + UP * .08
    for s in (1, -1):
        pipe(curve(c, c + V((s * .3, .1, .35)), c + V((s * .62, .0, .15)), c + V((s * .1, -.05, .0)), 6), .04, mintdark, 4)
        pipe(curve(c, c + V((s * .25, -.15, .05)), c + V((s * .45, -.2, -.1)), c + V((s * .55, -.25, -.35)), 4), .04, mintdark, 4)
    if leg_sock:
        lat((0, .12, .30), V((0, -.02, 1)), [(0, .42), (.36, .44), (.42, .50), (.58, .50), (.66, .42)], white, 16, colors=lambda i, j: mint if j == 2 else white)


shoe_ = T['shoe']
shoe()
G.vs = [V((p.x * 1.15, p.y * 1.15, p.z * (1.15 if p.z > 0 else 1))) for p in G.vs]          # huge, but the sole stays on the ground
first = done('M1_Shoe_L1', O, None)
SHOE_MESH = first.data
bpy.data.objects.remove(first)
del P['M1_Shoe_L1']
for leg in LEGS:
    o = link('M1_Shoe_' + leg, SHOE_MESH, STAND[leg] + V((0, 0, ANKLE)), 'HC_Shin_' + leg)

# ---- 2: long lease: blanket, map and rope --------------------------------------------------------------------------------------------------------------
n_, rows = 40, []
for j, e in enumerate((-.02, .16, .36, .56, .78)):
    rows.append([skin(a, rim(a) + e + (.05 * sin(i * 1.9) if j == 0 else 0), .15 + (.07 * sin(i * 1.9 + .5) if j < 2 else 0)) for i, a in enumerate([radians(64 + 232 * i / (n_ - 1)) for i in range(n_)])])
join(rows, blanket, n_, cap=False, wrap=False, rep=8)
join([[p + (BODY - p).normalized() * .07 for p in r] for r in rows[::-1]], navy, n_, cap=False, wrap=False)
pipe(rows[0], .10, orange, 6)
for k in range(4): ring(V((2.98 + .05 * k, 1.95 + .05 * (k % 2), 6.75 - .02 * k)), V((1, .12, .25)), .66 - .03 * k, .12, rope, 20, 6, rep=6)      # the coiled rope
pipe(curve((3.25, 1.75, 7.35), (3.3, 1.7, 6.9), (3.4, 1.75, 6.5), (3.25, 1.7, 6.1), 6), .10, rope, 6, rv=6)
done('M2_Blanket', BODY, 'HC_Body')
MA, MB = V((-3.0, -2.25, 6.5)), V((-6.05, -1.55, 12.75))
md = (MB - MA).normalized()
u, v, w = frame(md)
face_dir = (F - md * F.dot(md)).normalized()
n_, turns = 24, 2.2
spiral = lambda t: (face_dir * cos(tau * turns * t) + md.cross(face_dir) * sin(tau * turns * t)) * (.30 + .30 * t)
rows = [[a + spiral(i / (n_ * 2 - 1)) for i in range(n_ * 2)] for a in (MA, MB)]
join(rows, cream, n_ * 2, cap=False, wrap=False, rep=4)
join(rows[::-1], chart, n_ * 2, cap=False, wrap=False, rep=4)
side = X * -1 - md * (-X).dot(md)                                # the loose end hangs open: the way home
side.normalize()
lo_, hi_ = MA.lerp(MB, .42), MA.lerp(MB, .985)
fl = [[q + face_dir * (.62 - .16 * k + .05 * k * k) + side * (.10 + .56 * k) for k in range(5)] for q in (lo_, lo_.lerp(hi_, .5), hi_)]
b = len(G.vs)
G.vs.extend(sum(fl, []))
for off, m_ in ((0, chart), (1, cream)):
    for j in range(2):
        for i in range(4):
            q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            pts = [G.vs[b + a * 5 + c] for a, c in q]
            if ((pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(face_dir) < 0) != bool(off): q = q[::-1]
            k = len(G.vs)
            G.vs.extend([fl[a][c] - face_dir * .02 * off for a, c in q])
            face(list(range(k, k + 4)), m_, [(1 - c / 4, a / 2) for a, c in q])
for t in (.10, .24): ring(MA.lerp(MB, t), md, .63, .08, orange, 20, 6)
lat(MA - md * .15, md, [(0, .40), (.1, .68), (.6, .72), (.62, .6)], wood, 16)
pipe(curve(MA + md * .7, MA + V((.5, -.3, .9)), MA + V((1.0, .2, .8)), MA + V((1.2, .3, .3)), 6), .09, orange, 6)
done('M2_Map', MA, 'HC_Body')

# ---- 3: camper van --------------------------------------------------------------------------------------------------------------------------------------------
VW, VF, VB, VZ0, VZ1 = 3.28, -1.75, 6.15, 4.78, 11.3               # half width, front, back, floor, roof


def van_section(y, k=1., n=36, grow=0.):
    """A round-cornered box, upright sides, high soft roof. k < 1 pulls the ends in."""
    r = []
    zc, hz = (VZ0 + VZ1) / 2, (VZ1 - VZ0) / 2
    for i in range(n):
        a = tau * (i + .5) / n - pi / 2
        x, z = copysign(abs(cos(a)) ** .42, cos(a)), copysign(abs(sin(a)) ** (.55 if sin(a) > 0 else .32), sin(a))
        taper = 1 - .13 * max(0, z) ** 2
        r.append(V((x * (VW * k + grow) * taper, y, zc + z * (hz * (.5 + .5 * k) + grow))))
    return r


ends = [(VF, .985), (VF + .35, 1), (0.6, 1), (2.6, 1), (4.4, 1), (5.2, .985), (5.75, .93), (6.05, .82), (VB, .66)]
belt = 7.35
rows = [van_section(y, k) for y, k in ends]
van_paint = lambda i, j: (lambda z: mint if z < belt + .05 else cream)(sum((rows[j][q % 36].z for q in (i, i + 1)), 0) / 2)
join(rows, mint, 36, cap=False, colors=van_paint)
b = len(G.vs)
G.vs.extend(rows[-1])
face(list(range(b, b + 36)), cream, smooth=False)
inner = [[p * 1 for p in van_section(y, k, grow=-.12)] for y, k in ends[:4]]
join(inner[::-1], navy, 36, cap=False)                             # dark inside, seen past his shoulders
b = len(G.vs)
G.vs.extend(inner[3])
face(list(range(b, b + 36))[::-1], navy, smooth=False)
pipe(van_section(VF - .02, .985), .20, mintdark, 8, closed=True)
for s in (1, -1):
    pipe([(s * (VW + .02) * (.985 if y < VF + .2 or y > 5 else 1) * (1 if y < 5.5 else .93), y, belt) for y in (VF, 0, 2, 4, 5.2, 5.7)], .11, white, 6)
    for y in (-.05, 3.05):                                        # round windows. The flatmates of tier 5 use them
        c = V((s * (VW - .015), y, 8.72))
        lat(c - X * s * .05, X * s, [(0, 1.02), (.14, 1.02), (.20, .92), (.20, .80)], white, 24, cap=False)
        sticker(c + X * s * .06, X * s, 1.7, 1.7, window, round_=True)
        for q in (1, -1): slab(c + X * s * .09 + V((0, q * .55, .12)), Y, UP, X * s, [(-.24, .52), (.24, .42), (.22, -.45), (.0, -.62), (-.24, -.55)] if q > 0 else [(-.24, .42), (.24, .52), (.24, -.55), (0, -.62), (-.22, -.45)], .05, curtain)
    c = V((s * (VW + .01), 4.95, 6.2))
    for z in (0, .3, .6): slab(c + UP * z, Y, UP, X * s, rect(.9, .12, .05), .05, navy)
    for y in (WHEEL['FL'].y, WHEEL['BL'].y): box((s * (VW + .04), y, 7.0), (.14, .34, 4.1), brass, .03)       # the rails: the van slides down along its struts
# a side door on his right, and a step
slab((-VW - .02, 1.5, 7.3), Y, UP, -X, rect(1.25, 4.1, .25), .10, mintdark, .03)
sticker((-VW - .08, 1.5, 8.55), -X, .8, 1.0, window, k=.18)
sticker((-VW - .08, 1.5, 6.9), -X, .86, .72, sold, k=.08)
ball((-VW - .12, 1.98, 7.4), .10, brass, 8, 5)
box((-VW - .3, 1.5, 5.0), (.55, 1.3, .12), steel, .03)
for y in (1.05, 1.95): pipe([(-VW - .30, y, 5.0), (-VW - .06, y, 5.14), (-VW + .45, y, 5.75)], .055, steel, 6)
# back: window, lights, sign, ladder
sticker((0, VB + .01, 9.75), Y, 2.3, .85, window, k=.2)
with moved(place(0, VB + .16, 7.95)):
    box(O, (2.55, .12, 2.1), navy, .03)
    sticker((0, .07, 0), Y, 2.48, 2.03, T['moved'], k=.08)
for s in (1, -1):
    lat((s * 2.35, 5.62, 6.4), (s * .35, 1, 0), [(0, .34), (.24, .34), (.30, .24)], red, 14)
    lat((s * 2.35, 5.70, 5.65), (s * .35, 1, 0), [(0, .26), (.20, .26), (.25, .18)], yellow, 14)
pipe([(-2.7, 5.55, 5.05), (-1.6, 6.45, 5.05), (1.6, 6.45, 5.05), (2.7, 5.55, 5.05)], .17, chrome, 8)
# roof: rack with two boards, a suitcase and too much rope
for y in (.4, 2.4, 4.3):
    pipe(curve((-2.45, y, 10.95), (-2.5, y, 11.75), (2.5, y, 11.75), (2.45, y, 10.95), 8), .07, steel, 6)


def surfboard(l, w, m, stripe):
    k = 12
    out_ = [V((w * sin(pi * (i / k) ** .8) ** .75, l * (i / k - .5), .10 * (2 * i / k - 1) ** 2 * l * .35)) for i in range(k + 1)]
    for z, flip_ in ((.07, 0), (-.07, 1)):
        r = [[V((p.x * q, p.y, p.z + z * (1 - q * q))) for q in (-1, -.5, 0, .5, 1)] for p in out_]
        join(r[::-1] if flip_ else r, m, 5, cap=False, wrap=False, colors=lambda i, j: stripe if i in (1, 2) and not flip_ else m)
    for x in (0, -.2, .2): slab((x, l * .40, -.22), Y, UP, X, [(-.2, .2), (.16, .2), (.24, -.2)], .04, navy)


with moved(place(-1.05, 2.2, 11.68, rz=3)): surfboard(6.6, .66, orange, cream)
with moved(place(.75, 2.5, 11.70, rz=-4)): surfboard(5.8, .62, teal, yellow)
with moved(place(.2, 3.6, 12.12, rz=14)):
    box((0, 0, 0), (1.7, 1.15, .62), wood, .10)
    for s in (1, -1): box((s * .5, 0, 0), (.14, 1.2, .66), brass, .02)
    pipe(curve((-.22, -.62, .05), (-.2, -.85, .1), (.2, -.85, .1), (.22, -.62, .05), 5), .05, rub, 6)
for k in range(3): box((-1.1, 4.4, 11.98 + .17 * k), (1.7 - .06 * k, 1.5 - .05 * k, .17), blanket if k != 1 else navy, .06)      # the removal blanket, folded
# bunting from corner to corner
for a, b_ in (((-2.6, VF - .15, 11.0), (2.6, VF - .15, 11.0)), ((2.75, VF, 10.9), (2.75, 5.0, 10.9))):
    a, b_ = V(a), V(b_)
    pts = [a.lerp(b_, t / 12) - UP * .55 * sin(pi * t / 12) for t in range(13)]
    pipe(pts, .035, rope, 5)
    dd = (b_ - a).normalized()
    nn = dd.cross(UP).normalized()
    for i in range(12):
        c = (pts[i] + pts[i + 1]) / 2
        slab(c - UP * .28, dd, UP, nn, [(-.17, .26), (0, -.30), (.17, .26)], .03, (orange, mint, yellow, white)[i % 4])
done('M3_Van', HOUSE, 'HC_House')
canopy((-VW + .1, 1.5, 10.55), -X, 5.6, 2.5, .75, n=9)
for y in (-1.1, 4.1):
    rod((-VW - 2.35, y, 9.80), (-VW - .05, y, 8.0), .06, steel, 6)
for k in range(9): ball((-VW - 2.42, -1.15 + .66 * k, 9.42), .10, bulb, 7, 5)
done('M3_Awning', V((-VW, 1.5, 10.55)), 'HC_House')


def tire(s):
    """Around the hub, axis X, outside is +X * s."""
    r, w = WHEEL_R, WHEEL_W / 2
    pr = [(-w, r * .56), (-w * 1.02, r * .72), (-w * .92, r * .90), (-w * .62, r * .965), (w * .62, r * .965), (w * .92, r * .90), (w * 1.02, r * .72), (w, r * .56)]
    lat(O, X * s, pr, rub, 36, cap=False)
    for i in range(18):
        a = tau * i / 18
        d = V((0, cos(a), sin(a)))
        t = V((0, -sin(a), cos(a)))
        for q in (1, -1): slab(d * r * .965 + X * q * w * .45 + t * (.10 * q), X, t, d, rect(w * .80, r * .20), .09, rub, .015)
    lat(O, X * s, [(-w * .9, r * .10), (-w * .8, r * .56), (w * .70, r * .58), (w * .78, r * .53), (w * .55, r * .46), (w * .62, r * .30)], white, 24, cap=False)
    lat(X * s * w * .55, X * s, [(0, r * .47), (.05, r * .30), (.24, r * .26), (.34, r * .16), (.38, r * .02)], mint, 24, cap=False)
    for i in range(5): bolt(X * s * (w * .55 + .05) + V((0, cos(tau * i / 5), sin(tau * i / 5))) * r * .37, X * s, .10, brass, 6)


for n, c in WHEEL.items():
    s = 1 if c.x > 0 else -1
    pts = [c + V((s * .98, 0, 0)), c + V((s * 1.0, 0, 1.2)), c + V((s * .92, 0, 2.25)), c + V((s * .35, 0, 2.85)), c + V((-s * .40, 0, 2.92)), c + V((-s * .66, 0, 2.92))]
    pipe(catmull(pts, 3), .21, mintdark, 9, flat=1)
    lat(c + X * s * .72, X * s, [(0, .30), (.42, .30), (.50, .18)], brass, 14)
    box(c + V((-s * .70, 0, 2.92)), (.36, .62, .80), mintdark, .05)
    with moved(place(*c)):                                       # mudguard
        arc_ = [radians(20 + 140 * i / 10) for i in range(11)]
        for flip_, rr_ in ((0, WHEEL_R + .30), (1, WHEEL_R + .20)):
            r = [[V((x, -rr_ * cos(a), rr_ * sin(a) * .99)) for x in (-.72, 0, .72)] for a in arc_]
            join(r if not flip_ else r[::-1], mint, 3, cap=False, wrap=False)
        for x in (-.72, .72): pipe([V((x, -(WHEEL_R + .25) * cos(a), (WHEEL_R + .25) * sin(a) * .99)) for a in arc_], .08, white, 6)
    done('M3_Strut_' + n, c, 'HC_Root')
    with moved(place(*c)): tire(s)
    done('M3_Wheel_' + n, c, 'M3_Strut_' + n)
Rs = random.Random(8)                                            # his running shoes, tied to the back like after a wedding
for k, (x, z, rz, rx) in enumerate(((-1.95, 7.7, 10, 84), (-3.05, 7.4, -22, 96), (-2.45, 6.0, 40, 90), (1.95, 7.6, -12, 95), (3.0, 7.7, 24, 84), (2.5, 6.05, -44, 88))):
    p = V((x, 6.75 + .34 * (k % 2) + .3 * (k % 3 == 2), z))
    with moved(place(*p, rx=-rx, rz=rz, s=.82)): shoe(False)
    a = V((x * .8, 5.95, 9.6))
    pipe(curve(a, a + V((0, .5, .1)), p + V((0, .1, 1.1)), p + V((0, .0, .45)), 5), .035, white, 5)
done('M3_Shoes', V((0, 5.95, 9.6)), 'HC_House')
ropes("van", round_chimney('van', VW + .02, VF - .10, VB - .4), (8.0, 10.2))

# ---- 4: house keys ------------------------------------------------------------------------------------------------------------------------------------------------
KW = V(WRIST['L']) + (ARMS['L'][1] - V(WRIST['L'])).normalized() * .95   # below the cuff
ring(KW + UP * -.55, V((.35, -1, 0)), 1.18, .11, steel, 32, 8)


def key_(p, m, l, turn, tilt, kind):
    with moved(Matrix.Translation(p) @ Euler((0, radians(tilt), radians(turn))).to_matrix().to_4x4()):
        ring((0, 0, -.12), F, .17, .05, steel, 12, 5)
        if kind == 0: ring((0, 0, -.72), F, .38, .13, m, 20, 6, flat=.8)
        elif kind == 1: slab((0, 0, -.70), X, UP, F, [(-.44, -.30), (.44, -.30), (.44, .16), (0, .54), (-.44, .16)], .16, m, .03); sticker((0, -.085, -.74), F, .30, .30, navy)
        else: slab((0, 0, -.70), X, UP, F, disc(.44, 16), .16, m, .03); sticker((0, -.085, -.60), F, .20, .16, navy, round_=True)
        rod((0, 0, -1.05), (0, 0, -1.0 - l), .115, m, 9)
        for z, w in ((l - .10, .36), (l - .36, .26), (l - .60, .34)): slab((w / 2 + .05, 0, -1.0 - z), X, UP, F, rect(w, .17), .13, m, .015)
        ring((0, 0, -1.12), UP, .13, .05, m, 12, 5)


kb = KW + UP * -1.68
key_(kb + V((-.42, .05, .10)), brass, 1.35, 20, 13, 0)
key_(kb + V((.02, -.08, .0)), mint, 1.55, -14, -3, 1)
key_(kb + V((.45, .02, .12)), steel, 1.2, -40, -17, 2)
KEYS = KW + V((0, 0, .30))
done('M4_Keys', KEYS, 'HC_Forearm_L')
dk = kb + V((.80, -.55, -.05))
pipe([kb + V((.62, -.10, .30)), dk + V((0, 0, .1)), dk + V((0, 0, -.12))], .035, steel, 5)
with moved(place(dk.x, dk.y, dk.z - 1.45, rz=-24, s=1.0)):
    soft([((0, .10, .48), (.56, .72, .46)), ((0, .72, .72), (.22, .26, .20)), ((0, -.34, 1.02), .44)], yellow, .13, 4)
    for s in (1, -1):
        ball((s * .52, .16, .55), (.12, .40, .24), yellow, 10, 6)
        ball((s * .19, -.70, 1.14), (.085, .06, .10), black, 9, 6)
        ball((s * .17, -.755, 1.18), .025, white, 6, 4)
    ball((0, -.80, .96), (.20, .22, .065), orange, 12, 6)
    ball((0, -.78, .90), (.16, .17, .05), red, 10, 5)
    slab((0, -.38, .64), X, Y, UP, disc(.36, 16), .12, mintdark, .03)
done('M4_Duck', kb + V((.62, -.10, .30)), 'M4_Keys')

# ---- 5: flatmates in the windows -----------------------------------------------------------------------------------------------------------------------------------
MATE_HOME = {'Teapot': place(-VW + .10, -.05, 7.75, rz=-90, s=1.35), 'Boot': place(VW - .10, -.25, 7.75, rz=78, s=1.35), 'Bucket': place(-.1, -.35, 11.15, rz=6, s=1.35)}
for kind, m_ in MATE_HOME.items():
    with moved(m_):
        for part in MATE_PARTS:
            if not part.startswith('leg'): mate(kind, part)
    if kind == 'Bucket': lat((-.1, -.15, 11.05), UP, [(0, .98), (.22, .98), (.26, .90), (.26, .5)], mintdark, 20, cap=False)      # a hatch in the roof
    done('M5_Mate_' + kind, m_ @ V((0, 0, .3)), 'HC_House')

# ---- 6: worldwide shipping --------------------------------------------------------------------------------------------------------------------------------------------
QX, QY0, QY1, QZ0, QZ1 = 3.55, -1.80, 5.35, 5.0, 19.0
Rb = random.Random(21)


def carton(p, u, v, nu=4, nv=8, bulge=.16):
    """A cardboard wall that has been through a lot. Its front is u x v."""
    p, u, v = V(p), V(u), V(v)
    d = u.cross(v).normalized()
    dents = [(Rb.random(), Rb.random(), Rb.uniform(.05, .12), Rb.choice((-.16, -.10, .07))) for _ in range(5)]
    f = lambda a, b: bulge * sin(pi * a) * sin(pi * b) + sum(h * exp(-((a - x) ** 2 + (b - y) ** 2 * 3) / r) * min(1, 9 * a * (1 - a)) * min(1, 9 * b * (1 - b)) for x, y, r, h in dents)
    rows = [[p + u * (i / (nu * 2)) + v * (j / (nv * 2)) + d * f(i / (nu * 2), j / (nv * 2)) for i in range(nu * 2 + 1)] for j in range(nv * 2 + 1)]
    join(rows, cardboard, nu * 2 + 1, cap=False, wrap=False, rep=nu, rv=nv)


carton((-QX, QY0, QZ0), X * 2 * QX, UP * (QZ1 - QZ0))
carton((QX, QY0, QZ0), Y * (QY1 - QY0), UP * (QZ1 - QZ0))
carton((QX, QY1, QZ0), -X * 2 * QX, UP * (QZ1 - QZ0))
carton((-QX, QY1, QZ0), -Y * (QY1 - QY0), UP * (QZ1 - QZ0))
wall((-QX, QY1, QZ0), X * 2 * QX, -Y * (QY1 - QY0), cardboard, 3, 3)
wall((-QX, QY0, QZ1 - .5), X * 2 * QX, Y * (QY1 - QY0), cardedge, 3, 3)
for x in (-QX, QX):
    for y in (QY0, QY1): pipe([(x, y, QZ0), (x + Rb.uniform(-.05, .05), y, 9.5), (x, y + Rb.uniform(-.05, .05), 14.5), (x, y, QZ1)], .09, cardedge, 6)
sk = Skin()
# tape, stamps, labels
sk.decal((0, -3, 15.6), F, .62, 6.8, tape, 2, 16, .03)
sk.decal((0, 9, 12), Y, .62, 13.8, tape, 2, 20, .03)
for z in (13.1, 18.2): sk.decal((0, -3, z), F, 2 * QX - .02, .52, tape, 14, 2, .045); sk.decal((0, 9, z), Y, 2 * QX - .02, .52, tape, 14, 2, .045); [sk.decal((s * 9, 1.78, z), X * s, QY1 - QY0 - .02, .52, tape, 14, 2, .045) for s in (1, -1)]
sk.decal((-1.95, -3, 15.55), F, 2.7, 3.6, thisup, 8, 8, .06)
sk.decal((1.95, -3, 16.55), F, 2.6, 2.2, address, 8, 6, .06)
sk.decal((1.35, -3, 14.2), F, 1.15, 1.25, stamp2, 4, 4, .07)
sk.decal((2.65, -3, 14.35), F, 1.15, 1.25, stamp1, 4, 4, .085, up=V((-.12, 0, 1)))
for s in (1, -1):
    sk.decal((s * 9, 2.2, 15.7), X * s, 3.6, 3.2, fragile if s > 0 else thisup, 8, 8, .06, up=V((0, .06, 1)))
    sk.decal((s * 9, -.6 if s < 0 else 4.2, 11.4), X * s, 1.3, 1.4, stamp1 if s > 0 else stamp2, 4, 4, .06, up=V((0, -.15, 1)))
sk.decal((-1.7, 9, 15.6), Y, 2.8, 2.8, fragile, 8, 8, .06, up=V((.08, 0, 1)))
sk.decal((1.9, 9, 16.2), Y, 1.2, 1.3, stamp2, 4, 4, .06)
sk.decal((1.9, 9, 9.4), Y, 2.4, 2.0, address, 6, 6, .06, up=V((-.05, 0, 1)))


def torn(c, d, up, rx, rz, a0, a1, n, size=.75, dark=True):
    """A hole somebody kicked into the box: dark, with flaps of cardboard bent outwards."""
    d = V(d).normalized()
    u = V(up).cross(d).normalized()
    v = d.cross(u)
    c = V(c)
    if dark:
        b = len(G.vs)
        G.vs.extend([c + d * .10 + u * rx * cos(tau * i / 24) + v * rz * sin(tau * i / 24) for i in range(24)])
        face(list(range(b, b + 24)), T['black'], smooth=False)
    for i in range(n):
        a, h = radians(a0 + (a1 - a0) * (i + .5) / n), radians((a1 - a0) / n) * .56
        q = [c + d * .08 + u * rx * cos(a + e) + v * rz * sin(a + e) for e in (-h, h)]
        o_ = (u * cos(a) * rx + v * sin(a) * rz).normalized()
        l = size * Rb.uniform(.7, 1.25)
        tip = (q[0] + q[1]) / 2 + (o_ * .75 + d * .75) * l
        w_ = (q[1] - q[0]) * Rb.uniform(.12, .32)
        for off, m in ((0, cardedge), (.05, cardboard)):
            b = len(G.vs)
            e_ = (d - o_).normalized() * off
            G.vs.extend([q[0] + e_, q[1] + e_, tip + w_ + e_, tip - w_ + e_])
            face([b, b + 1, b + 2, b + 3] if off else [b + 3, b + 2, b + 1, b], m, [(0, 0), (1, 0), (.7, 1), (.3, 1)], False)


torn((0, QY0 - .02, 6.55), F, UP, 3.25, 2.05, -18, 198, 15, .8, dark=False)
b = len(G.vs)
G.vs.extend([V((3.25 * cos(tau * i / 32), QY0 - .20, max(QZ0 - .02, 6.55 + 2.05 * sin(tau * i / 32)))) for i in range(32)])
face(list(range(b, b + 32)), T['black'], smooth=False)
for leg in LEGS:
    s = SIDE[leg[0]]
    torn((s * (QX + .10), HIP[leg].y * 1.18 + .02, 6.40), X * s, UP, .95, 1.10, 0, 360, 9, .42)
# open at the top, foam everywhere
for p, u, d in (((0, QY0, QZ1), X * 2 * QX, F), ((0, QY1, QZ1), -X * 2 * QX, Y), ((QX, (QY0 + QY1) / 2, QZ1), Y * (QY1 - QY0), X), ((-QX, (QY0 + QY1) / 2, QZ1), -Y * (QY1 - QY0), -X)):
    p, h = V(p), u.normalized()
    l = u.length
    dn = V((d.x * .86, d.y * .86, -.28 if d.y <= 0 else .35)).normalized()
    slab(p + dn * 1.15, h, dn, h.cross(dn), [(-l / 2 + .05, -1.15), (l / 2 - .05, -1.15), (l / 2 - .35, 1.05), (-l / 2 + .25, 1.15)], .10, cardboard, .01, side=cardedge)
for i in range(46):
    x, y = Rb.uniform(-QX + .4, QX - .4), Rb.uniform(QY0 + .4, QY1 - .4)
    r = Rb.uniform(.30, .46)
    c = V((x, y, QZ1 - .28 + .75 * (1 - (x / QX) ** 2) * (1 - ((y - 1.8) / 3.6) ** 2) + Rb.uniform(-.1, .1)))
    a = Rb.uniform(0, pi)
    ball(c, (r * 1.35, r * .85, r * .8), white if i % 6 else mint, 7, 5, ax=(X * cos(a) + Y * sin(a), Y * cos(a) - X * sin(a), Z))
done('M6_Parcel', HOUSE, 'HC_House')
DR = V((0, 1.35, 4.86))
lat(DR + UP * .28, -UP, [(0, 1.95), (.06, 2.0), (.22, 2.0), (.30, 1.85)], iron, 28)
for i in range(8): bolt(DR + V((1.75 * cos(tau * i / 8), 1.75 * sin(tau * i / 8), .02)), -UP, .12, brass, 6)
lat(DR, -UP, [(0, 1.45), (.12, 1.42), (.85, .10), (.90, .02)], steel, 28)
pts = [DR + V(((1.50 * (1 - t) + .06) * cos(tau * 3 * t), (1.50 * (1 - t) + .06) * sin(tau * 3 * t), -.08 - .80 * t)) for t in [i / 48 for i in range(49)]]
pipe(pts, [.15 * (1 - .7 * i / 48) for i in range(49)], orange, 6, flat=.7, up=UP)
done('M6_Drill', DR, 'HC_Frame')
ropes('parcel', round_chimney('parcel', QX + .20, QY0 - .22, QY1 + .20), (10.4, 12.3))
