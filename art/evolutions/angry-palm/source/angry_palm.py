# Angry Palm, the evolved coconut mortar: a palm shoots up where the coconut lands. He was asleep in there. He gives no shade, he throws coconuts.
import bmesh
import os; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
SIGNS = ('shade', 'eye'); KEEP = ('mouth',)
PROF = [(0, 1.05), (.45, .90), (1.0, .80), (1.6, .82), (2.3, .92), (3.0, .93), (3.6, .88), (4.1, .72), (4.6, .58), (4.9, .50)]
def rad(z): return interp(PROF, max(0, min(4.9, z)))
def fy(x, z): r = rad(z); return -sqrt(max(.01, r * r - x * x))
MZ, MW, MH, BOW = 2.12, .56, .27, .20      # mouth: height, half width, half height, how far the corners hang
def mouth(k, a): x = MW * k * cos(a); return x, MZ + MH * k * copysign(abs(sin(a)) ** .85, sin(a)) - BOW * (x / MW) ** 2
def inside(x, z): return sqrt((x / MW) ** 2 + ((z - MZ + BOW * (x / MW) ** 2) / MH) ** 2)
SH, EL, HA = V((.80, .02, 2.10)), V((1.90, .08, 1.70)), V((2.74, -.30, 2.42))      # shoulder, elbow, wrist of the left arm at rest
EYE = V((.37, -.80, 3.16)); NUT = V((.90, -.46, 4.26))
FR = ((50, 2.45, .72), (84, 2.7, .55), (118, 2.7, .46), (154, 2.6, .60), (-160, 2.6, .50), (-122, 2.7, .60), (-86, 2.7, .48), (-50, 2.45, .70))      # fronds: direction, length, rise
mir = lambda p, s: V((p[0] * s, p[1], p[2]))

def leaflet(b, p, d, up, l, w, sw):
    # one chunky leaf: thick rib, pointed tip that hangs a little
    d = V(d).normalized(); s = d.cross(V(up)).normalized(); n = s.cross(d); b.loft([(p, s * w * .34, n * w * .22), (p + d * l * .42 + n * l * .05, s * w, n * w * .26), (p + d * l, s * 0, n * 0)], sw, 4, False, phase=0)
def flat(b, p, d, up, l, w, sw):
    # the leaf of the lighter meshes: four triangles, both sides closed
    d = V(d).normalized(); s = d.cross(V(up)).normalized(); q = (V(p), V(p) + d * l * .42 + s * w, V(p) + d * l, V(p) + d * l * .42 - s * w); uv = [(.5, .95), (.9, .5), (.5, .05), (.1, .5)]
    for k in ((0, 1, 2), (0, 2, 3)): b.fc([b.vt(q[i]) for i in k], sw, [uv[i] for i in k]); b.fc([b.vt(q[i]) for i in k[::-1]], sw, [uv[i] for i in k[::-1]])
def frond(b, base, az, L, rise, sws, lod=0, droop=1.05, wide=.62):
    # each lighter mesh has fewer and wider leaves, so that the outline stays full
    pairs, fat, leaf, n = ((11, 1, leaflet, 6), (9, 1.18, flat, 4), (5, 1.9, flat, 3))[lod]
    d = V((sin(radians(az)), -cos(radians(az)), 0)); f = lambda t: base + d * (L * (t - .10 * t * t)) + Z * (rise * sin(pi * min(1, t * 1.02)) * 1.25 - droop * t ** 2.2)
    b.tube([f(t) for t in ((0, .2, .4, .6, .8, 1), (0, .3, .65, 1), (0, .4, 1))[lod]], ([.095, .085, .07, .055, .035, .012], [.095, .08, .05, .012], [.095, .08, .012])[lod], 'stem', n)
    for i in range(pairs):
        t = .16 + .80 * i / (pairs - 1); p = f(t); g = (f(min(1, t + .03)) - f(t - .03)).normalized(); sd = g.cross(Z).normalized(); l = wide * L * (.20 + .34 * sin(pi * (.18 + .74 * t)) ** .8)
        for s in (-1, 1): leaf(b, p, sd * s * .95 + g * .70 - Z * .34, Z, l * (1.08 if (i + (s > 0)) % 2 else .92), .17 * fat, sws[(i + (s > 0)) % len(sws)])
    leaf(b, f(.97), f(1) - f(.9), Z, L * .22, .13 * fat, sws[0])
def palm_leaves(b, lod=0):
    # fronds hang all round, and on top the hair stands on end, red at the tips
    for i, (a, l, h) in enumerate(FR): b.bone = 'frond_%d' % (i + 1); frond(b, V((sin(radians(a)) * .34, -cos(radians(a)) * .34, 4.72)), a, l, h, (('leaf', 'leafdk'), ('leaf', 'leaflt'))[i % 2], lod)
    b.bone = 'hair'; leaf = flat if lod else leaflet; steps, fat = (((0, 1, 2, 3, 4), 1), ((0, 1, 2, 3, 4), 1.15), ((0, 2.5), 2.0))[lod]
    for i, (a, l, tl) in enumerate(((0, 1.55, 6), (62, 1.35, 26), (-66, 1.40, 28), (128, 1.45, 24), (-132, 1.35, 22), (30, 1.15, 40), (-34, 1.12, 40), (180, 1.2, 34))):
        d = rot('Z', a) @ rot('X', tl) @ Z; d = V(d); c = V((0, 0, 4.86)) + V((d.x, d.y, 0)) * .30; s_ = d.cross(Y if abs(d.y) < .8 else X).normalized(); b.tube([c, c + d * l * .85], [.06, .02], 'stem', 5 if lod == 0 else 3)
        for k in steps:
            t = .22 + .15 * k
            for sd in (-1, 1): leaf(b, c + d * l * t, d * 1.0 + s_ * sd * .62, s_.cross(d), l * (.46 - .05 * k), .105 * fat, 'hot' if (int(k) + i) % 2 else 'hotlt')
        leaf(b, c + d * l * .80, d, s_.cross(d), l * .42, .11 * fat, 'hot')
def nut(b, M):
    # a small coconut in the mood of the big one
    with b.on(M @ Matrix.Scale(1.32, 4)):
        b.ball((0, 0, 0), (.27, .27, .285), lambda i, j: 'cocolt' if (i * 5 + j * 3) % 7 == 0 else 'coco', 14, 8)
        for i in range(9):
            t = i * 2.4; z = -.7 + 1.5 * i / 9; r = sqrt(max(0, 1 - z * z)); p = V((r * cos(t), r * sin(t), z)) * .262
            if p.y < -.10 and abs(p.x) < .2: continue
            q = V((-sin(t), cos(t), .5)).normalized(); b.tube([p, p + p.normalized() * .035 + q * .05, p + p.normalized() * .045 + q * .13], [.02, .015, 0], 'cocolt', 4)
        for s in (-1, 1): c = V((s * .10, -.228, .055)); b.eye(c, (.088, .098), (s * .32, -1, .12), look=(-.12 * s, 0), art='eye', n=10, rim='barkdk'); b.tube([(s * .02, -.33, .10), (s * .10, -.335, .155), (s * .19, -.27, .20)], [.018, .028, .012], 'barkdk', 5)
        b.tube([(-.07, -.262, -.135), (0, -.285, -.095), (.07, -.262, -.135)], [.012, .02, .012], 'mouth', 5)
def palm():
    root = empty('AngryPalm'); bn = {'root': ((0, 0, 0), None), 'trunk': ((0, 0, .1), 'root'), 'body': ((0, 0, 1.45), 'root'), 'crown': ((0, 0, 4.35), 'root'), 'hair': ((0, .02, 4.75), 'root'), 'mouth': ((0, -.86, MZ + .10), 'root'), 'sign': ((0, -.90, 1.45), 'root'), 'shell': ((0, 0, 0), 'root'), 'soil': ((0, 0, 0), 'root'), 'nut_B': ((.15, .92, 4.22), 'root')}
    for s, n in ((1, 'L'), (-1, 'R')): bn.update({k + n: (mir(p, s), 'root') for k, p in (('arm_', SH), ('fore_', EL), ('hand_', HA), ('eye_', EYE), ('lid_', EYE), ('brow_', V((.40, -.92, 3.58))), ('nut_', NUT), ('puff_', V((.92, .05, 3.55))))})
    for i, (a, l, h) in enumerate(FR): bn['frond_%d' % (i + 1)] = (V((sin(radians(a)) * .34, -cos(radians(a)) * .34, 4.72)), 'root')
    rig = armature('AngryPalm_Rig', bone_table(bn), root); b = B()
    def w(z):
        u, c = smoothstep(1.05, 1.75, z), smoothstep(4.0, 4.6, z); return {k: v for k, v in (('trunk', 1 - u), ('body', u * (1 - c)), ('crown', u * c)) if v > .001}
    # ringed trunk below and above the face
    def rings(z0, z1, n):
        for i in range(n):
            a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; zs = (a - .05, a + (c - a) * .55, c - .02, c + .03); rr = (rad(a) * .93, rad((a + c) / 2) * 1.0, rad(c) * 1.10 + .02, rad(c) * .96); ph = i * .37
            b.loft([((0, 0, z), X * r, Y * r) for z, r in zip(zs, rr)], 'ring', 22, False, ws=[w(z) for z in zs], uv=lambda u, v: ((u * 1.0), min(1, v * 1.4)), ring=lambda k, x, y: (x * (1 + .022 * sin(5 * atan2(x, y) + ph * 9) * (k == 2)), y * (1 + .022 * sin(5 * atan2(x, y) + ph * 9) * (k == 2))))
    rings(-.12, 1.52, 4); rings(4.02, 4.88, 3)
    # the face is one smooth piece of wood: heavy brow, bags under the eyes, cheeks, chin and shoulders
    def shape(q):
        q.loft([((0, 0, z), X * rad(z), Y * rad(z)) for z in (1.38, 1.6, 1.9, 2.3, 2.7, 3.0, 3.3, 3.6, 3.9, 4.16)], 'bark', 30)
        for s in (-1, 1):
            q.tube([mir(p, s) for p in ((.06, -.93, 3.36), (.30, -.96, 3.56), (.58, -.80, 3.78), (.78, -.48, 3.86))], [.17, .20, .18, .12], 'bark', 12, sm=2, ends=True); q.tube([mir(p, s) for p in ((.14, -.88, 2.86), (.38, -.90, 2.76), (.64, -.72, 2.84))], [.08, .10, .07], 'bark', 10, sm=2, ends=True)
            q.ball(mir((.62, -.66, 2.32), s), (.25, .22, .24), 'bark', 12, 8); q.tube([mir((.55, 0, 2.12), s), mir(SH + V((.16, 0, -.05)), s)], [.36, .30], 'bark', 14, ends=True)
        q.tube([(-.34, -.80, 1.70), (0, -.92, 1.72), (.34, -.80, 1.70)], [.13, .18, .13], 'bark', 12, sm=2, ends=True)
    P, F = melt(shape, .055, 3000, 5)
    def wf(p):
        k = inside(p.x, p.z) if p.y < 0 else 9; m = 1 - smoothstep(1.05, 1.9, k); g = {q: v * (1 - m) for q, v in w(p.z).items()}; g['mouth'] = m; return {q: v for q, v in g.items() if v > .001}
    def pf(q, c, n):
        a0 = atan2(c.x, -c.y); o = []
        for p in q: a = atan2(p.x, -p.y); a += tau * round((a0 - a) / tau); o.append((max(0, min(1, .5 + a / tau)), max(0, min(1, (p.z - 1.38) / 2.8))))
        return 'face', o
    coat(b, P, F, pf, wf, lambda c, n: not (c.y < 0 and inside(c.x, c.z) < 1.0) and not (c.z > 4.1 and n.z > .7) and not (c.z < 1.42 and n.z < -.7))
    hit = tree(P, F)
    def front(x, z): h = hit.ray_cast(V((x, -4, z)), Y); return h[0].y if h[0] else fy(x, z)
    # mouth: deep, with a lip of darker wood and big square teeth that grind
    b.bone = 'mouth'; n = 30; A = [tau * i / n for i in range(n)]; Lp = [mouth(1.04, a) for a in A]; b.tube([V((x, front(x * 1.12, z + (.05 if z > MZ else -.03)) - .035, z)) for x, z in Lp], (.085, .075), 'barkdk', 8, closed=True, up=Y)
    G = []; v0, f0 = len(b.v), len(b.f)
    for k, dp in ((1.03, .02), (1.0, .22), (.8, .40), (0, .44)): G.append([b.vt((mouth(k, a)[0], fy(*mouth(1, a)) * .5 + fy(0, MZ) * .5 + dp, mouth(k, a)[1])) for a in A])
    for i in range(3):
        for j in range(n): b.fc([G[i][j], G[i][(j + 1) % n], G[i + 1][(j + 1) % n], G[i + 1][j]], ('mouth', 'mouth', 'mouthdk')[i])
    b.close(v0, f0, -Y); b.ball((0, fy(0, MZ) + .20, MZ - .13), (.30, .20, .11), 'tongue', 12, 6)
    def teeth(xs, up):
        for x, wd, h in xs:
            z = MZ + up * MH * sqrt(max(0, 1 - (x / (MW * 1.02)) ** 2)) ** .85 - BOW * (x / MW) ** 2; b.box((wd, .15, h + .06), 'tooth', .035, T((x, fy(x, z) + .06, z - up * (h * .5 + .015)), (0, degrees(.62 * x), degrees(asin(max(-1, min(1, x / .92)))))), 1)
    teeth(((-.40, .16, .13), (-.22, .185, .20), (-.02, .20, .23), (.19, .185, .19), (.40, .15, .11)), 1); teeth(((-.29, .17, .12), (-.10, .18, .16), (.27, .17, .13)), -1)
    # nose: the stump of a branch, sawn off. He has not forgotten
    b.bone = 'body'; p0, p1 = V((0, -.88, 2.80)), V((.02, -1.36, 2.86)); b.tube([p0, p0.lerp(p1, .5), p1], [.20, .165, .185], 'bark', 12); d = (p1 - p0).normalized(); b.disc(p1 + d * .004, d, .180, 'end', 14); b.ring((0, 0, 0), .178, .022, 'barkdk', 14, 5, M=aim(p1, d))
    for s, n_ in ((1, 'L'), (-1, 'R')):
        c = mir(EYE, s); d = V((s * .24, -1, .02)); b.bone = 'eye_' + n_; b.eye(c, (.335, .35), d, look=(-.13 * s, -.02), art='eye', n=22, flat=.66, rim='barkdk')
        b.bone = 'lid_' + n_; b.lid(c, (.345, .36), d, Z, 'lid', .20, roll=-24 * s, flat=.74, n=16); b.on(rot('Z', 0)); b.lid(c, (.34, .355), d, -Z, 'lid', .72, roll=-8 * s, flat=.70, n=14); b.M = b.stack.pop()
        # eyebrows of dry leaves
        b.bone = 'brow_' + n_; Q = [mir(p, s) for p in ((.05, -1.18, 3.25), (.24, -1.23, 3.37), (.50, -1.12, 3.58), (.78, -.82, 3.80))]; b.tube(Q, [(.085, .11), (.11, .15), (.10, .13), (.03, .04)], 'brow', 8, sm=3, ends=True)
        for i in range(7):
            t = i / 6; j = min(2, int(t * 3)); p = Q[j].lerp(Q[j + 1], t * 3 - j); leaflet(b, p + V((0, .02, .02)), (s * (.5 + .7 * t), -.30 + .3 * t, 1.1 - .5 * t), -Y, .30 + .10 * (i % 2), .075, 'brow' if i % 2 else 'leafdk')
        # arms, ringed like the trunk
        S_, E_, H_ = mir(SH, s), mir(EL, s), mir(HA, s)
        def limb(P0, P1, r0, r1, bone, m):
            u = (P1 - P0).normalized(); b.bone = bone
            for i in range(m):
                a, c = i / m, (i + 1) / m; ra, rc = r0 + (r1 - r0) * a, r0 + (r1 - r0) * c; q = aim(P0, u, Y); Lg = (P1 - P0).length
                with b.on(q): b.loft([((0, 0, Lg * a - .04), X * ra * .92, Y * ra * .92), ((0, 0, Lg * (a + c) / 2), X * ra * 1.02, Y * ra * 1.02), ((0, 0, Lg * c), X * rc * 1.12, Y * rc * 1.12), ((0, 0, Lg * c + .03), X * rc * .9, Y * rc * .9)], 'ring', 12, i == m - 1, uv=lambda u_, v: (u_ * .5, min(1, v * 1.3)))
        limb(S_, E_, .27, .21, 'arm_' + n_, 4); b.bone = 'fore_' + n_; b.ball(E_, .235, 'bark', 12, 7); limb(E_, H_, .20, .235, 'fore_' + n_, 4)
        M = aim(H_, H_ - E_, Y); b.bone = 'hand_' + n_
        def grip(q):
            q.ball((0, 0, .20), (.27, .19, .27), 'barklt', 14, 9); q.tube([(0, 0, -.05), (0, 0, .15)], .15, 'barklt', 12)
            for x, l in ((-.19, .92), (0, 1.0), (.19, .92)): q.tube([(x, 0, .32), (x * 1.28, -.02, .34 + .26 * l), (x * 1.24, -.24, .34 + .38 * l), (x * 1.12, -.42, .34 + .20 * l)], [.125, .115, .105, .10], 'barklt', 10, sm=2, ends=True)
            q.tube([(-s * .18, -.02, .12), (-s * .38, -.16, .22), (-s * .28, -.38, .34)], [.125, .115, .10], 'barklt', 10, sm=2, ends=True)
        HP, HF = GR[s] if s in GR else GR.setdefault(s, melt(grip, .034, 760, 3))
        with b.on(M):
            coat(b, HP, HF, lambda q, c, n: ('barklt', [(.5 + p.x, .1 + .85 * max(0, min(1, p.z / .9))) for p in q]), lambda p: None)
            for i in range(8): a = tau * i / 8; leaflet(b, V((.20 * cos(a), .20 * sin(a), .02)), (cos(a) * 1.0, sin(a) * 1.0, -.72), Z, .40 if i % 2 else .32, .105, 'leaf' if i % 2 else 'leaflt')
        b.bone = 'nut_' + n_; nut(b, T(mir(NUT, s), (6, 0, 34 * s))); b.tube([mir(NUT, s) + Z * .33, mir(NUT, s) * .9 + V((0, .1, .75))], .035, 'stem', 5)
        b.bone = 'puff_' + n_
        for i, (x, z, r) in enumerate(((.10, 0, .13), (.30, .10, .19), (.54, .16, .25), (.62, .40, .19), (.40, .32, .17))): b.ball(mir((.92 + x, .05 + .08 * (i % 2), 3.55 + z), s), r, 'foam', 10, 6)
    b.bone = 'nut_B'; nut(b, T((.15, .92, 4.22), (6, 0, 170)))
    b.bone = 'crown'; b.ball((0, 0, 4.82), (.52, .52, .26), 'leafdk', 14, 6); palm_leaves(b)
    # his sign, on a rope
    b.bone = 'trunk'; b.tube([V((sin(t_) * (rad(1.45) * 1.06 + .02), -cos(t_) * (rad(1.45) * 1.06 + .02), 1.45 - .04 * cos(t_))) for t_ in A], .055, 'rope', 7, closed=True)
    b.bone = 'sign'; sg = Matrix.Translation((0, -1.20, .98)) @ rot('Y', -4) @ rot('X', -7); W_, H_ = 1.84, .72
    with b.on(sg):
        b.box((W_, .10, H_), 'wood', .035, None, 1); b.on(FRONT((0, -.056, 0))); b.prism([(-W_ / 2 + .035, -H_ / 2 + .035), (W_ / 2 - .035, -H_ / 2 + .035), (W_ / 2 - .035, H_ / 2 - .035), (-W_ / 2 + .035, H_ / 2 - .035)], .012, 'wood', art=('shade', -W_ / 2 + .035, -H_ / 2 + .035, W_ / 2 - .035, H_ / 2 - .035), back=False); b.M = b.stack.pop()
    for s in (-1, 1): b.tube([V((s * .66, -1.22, 1.28)), V((s * .56, -1.04, 1.38)), V((s * .42, -.84, 1.43))], .036, 'rope', 6); b.ball((s * .66, -1.24, 1.27), .065, 'rope', 7, 5)
    # what is left of the coconut he came out of, and the ground that gave way
    b.bone = 'shell'; q = random.Random(4)
    for s in (-1, 1):
        v0, f0 = len(b.v), len(b.f); G = []; m = 13
        for k, (r, z) in enumerate(((.80, -.10), (1.26, .02), (1.52, .30), (1.60, .66), (1.48, .67), (1.38, .34), (1.05, .08))):
            row = []
            for j in range(m):
                a = radians(90 * s - 62 + 124 * j / (m - 1)); e = (.13 if j % 2 else -.10) + .16 * sin(j * 1.7 + s) if k in (3, 4) else 0; o = V((s * .10, 0, 0)); row.append(b.vt(o + V((sin(a) * r, -cos(a) * r, z + e))))
            G.append(row)
        for k in range(6):
            for j in range(m - 1): b.fc([G[k][j], G[k][j + 1], G[k + 1][j + 1], G[k + 1][j]], ('coco', 'coco', 'coco', 'cocolt', 'flesh', 'flesh')[k])
        for j in (0, m - 1): b.fc([G[k][j] for k in range(7)], 'cocolt')
        b.close(v0, f0)
        for i in range(12):
            a = radians(90 * s + q.uniform(-54, 54)); z = q.uniform(.12, .55); r = interp([(0, 1.24), (.3, 1.52), (.66, 1.60)], z); p = V((s * .1 + sin(a) * r, -cos(a) * r, z)); o = V((sin(a), -cos(a), 0)); b.tube([p - o * .02, p + o * .07 + Z * .10, p + o * .06 + Z * .26], [.05, .035, 0], 'cocolt', 4)
    b.bone = 'soil'
    for i in range(15):
        a = tau * i / 15 + q.uniform(-.1, .1); r = q.uniform(1.72, 2.0); s_ = q.uniform(.24, .44); b.box((s_, s_ * 1.35, s_ * .9), 'rock' if i % 3 else 'rockdk', s_ * .2, T((r * cos(a), r * sin(a), s_ * .12), (q.uniform(-14, 14), q.uniform(-14, 14), degrees(a))) @ T(r=(0, -28, 0)), 1)
    for a, l in ((-98, 1.5), (-62, 1.25), (78, 1.45), (112, 1.3)):
        o = V((cos(radians(a)), sin(radians(a)), 0)); b.bone = 'trunk'; b.tube([o * .80 + Z * .34, o * 1.12 + Z * .20, o * (.6 + l * .7) + Z * .13, o * (.7 + l) - Z * .06], [.20, .16, .11, .05], 'bark', 8, sm=2)
    b.make('AngryPalm_Mesh', rig=rig, sharp=48)
    # ------------------------------------------------------------------ clips
    H0 = {k: V(v[0]) for k, v in bn.items()}
    def pose(P):
        # P: lean and turn of the trunk, body, crown, hair, both hands, face. Everything is worked out from the ground up
        D = {'root': I4, 'shell': P.get('shell', I4), 'soil': P.get('soil', I4)}; k, st = P.get('k', 1), P.get('st', 1); off = V((0, 0, P.get('z', 0))); wd = k / sqrt(st); S0 = scl(wd, wd, k * st); g = lambda R: S0
        E = lambda r: rot('Z', r[2]) @ rot('X', r[0]) @ rot('Y', r[1]); Rt = E(P['trunk']); D['trunk'] = joint(H0['trunk'], H0['trunk'] * k + off, Rt, S0)
        Rb = Rt @ E(P['body']); D['body'] = joint(H0['body'], D['trunk'] @ H0['body'], Rb, S0); Rc = Rb @ E(P['crown']); D['crown'] = joint(H0['crown'], D['body'] @ H0['crown'], Rc, S0); D['hair'] = joint(H0['hair'], D['crown'] @ H0['hair'], Rc @ E(P.get('hair', (0, 0, 0))), scl(k, k, k * P.get('hs', 1)))
        on = lambda n, R, s=(1, 1, 1), sh=(0, 0, 0): joint(H0[n], D['body'] @ (H0[n] + V(sh)), Rb @ R, scl(*[max(.002, k * q) for q in s]))
        mw, mh = P.get('mouth', (1, 1)); D['mouth'] = on('mouth', I4, (mw, 1, mh)); D['sign'] = joint(H0['sign'], D['trunk'] @ H0['sign'], Rt @ rot('Y', P.get('sign', 0)), S0)
        for s, n in ((1, 'L'), (-1, 'R')):
            ey = P.get('eye', 1); D['eye_' + n] = on('eye_' + n, I4, (1, 1, 1), (0, .10 * (1 - min(1, ey)), 0)); D['lid_' + n] = on('lid_' + n, rot('X', P.get('lid', 0)), (1.0, 1.0, 1.0)); u, a = P.get('brow', (0, 0)); D['brow_' + n] = on('brow_' + n, rot('Y', -s * a), (1, 1, 1), (0, 0, u)); D['puff_' + n] = joint(H0['puff_' + n], D['body'] @ (H0['puff_' + n] + V((s * .35 * P.get('puff', (0, 0))[1], 0, .25 * P.get('puff', (0, 0))[1]))), I4, scl(*[max(.002, k * P.get('puff', (0, 0))[0])] * 3))
            h = P['hand_' + n]; S1 = P.get('sh_' + n) or D['body'] @ mir(SH, s); H1 = V(h[:3]) * k + off * (0 if P.get('sh_' + n) else 1); U, Fo = reach(mir(SH, s) * 1, mir(EL, s), mir(HA, s), S1, H1, h[3]); 
            if k != 1: ks = Matrix.Scale(k, 4); U, Fo = reach(mir(SH, s) * k, mir(EL, s) * k, mir(HA, s) * k, S1, H1, h[3]); U, Fo = U @ ks, Fo @ ks
            D['arm_' + n], D['fore_' + n] = U, Fo; Rf = Fo.to_quaternion().to_matrix().to_4x4(); ax = (mir(HA, s) - mir(EL, s)).normalized(); tw = Matrix.Rotation(radians(h[4]) * s, 4, ax) if len(h) > 4 else I4; side = ax.cross(Y).normalized(); fl = Matrix.Rotation(radians(h[5]), 4, side) if len(h) > 5 else I4; D['hand_' + n] = joint(H0['hand_' + n], H1, Rf @ tw @ fl, scl(k, k, k))
            nt = P.get('nut_' + n, (1, 0)); hang = D['crown'] @ H0['nut_' + n]
            if nt[1]: hp = D['hand_' + n] @ (H0['hand_' + n] + aim((0, 0, 0), ax, Y) @ V((-s * .02, -.52, .44))); hang = hang.lerp(hp, nt[1])
            D['nut_' + n] = joint(H0['nut_' + n], hang, Rc @ rot('Y', P.get('swing', 0)), scl(*[max(.002, k * nt[0])] * 3))
        D['nut_B'] = joint(H0['nut_B'], D['crown'] @ H0['nut_B'], Rc @ rot('Y', P.get('swing', 0)), scl(k, k, k)); fr = P.get('frond', lambda i: (0, 0))
        for i, (a, l, h) in enumerate(FR): n = 'frond_%d' % (i + 1); up, sd = fr(i); ax = V((cos(radians(a)), sin(radians(a)), 0)); D[n] = joint(H0[n], D['crown'] @ H0[n], Rc @ rot('Z', sd) @ Matrix.Rotation(radians(-up), 4, -ax), scl(k, k, k))
        return D
    HIP = (1.50, -.30, 1.50, (1, .35, .1), 75, 10); FIST = (-1.72, -1.02, 2.98, (-1, .2, -.5), 0, 0)
    def moods(f):
        a = tau * (f - 1) / 48; sk = max(0, sin(a)) ** .5; sh = sin(6 * a) * sk
        return {'trunk': (0, 2.2 * sin(a), 0), 'body': (7 + 2 * sin(2 * a), 2.5 * sin(a), 5 * sin(a)), 'crown': (-4 + 3 * sin(2 * a - .7), 3 * sin(a - .6), 0), 'hair': (3 * sin(2 * a - 1.2), 5 * sin(a * 4) * (sk > .3) * .4, 0), 'hand_L': (HIP[0], HIP[1], HIP[2] + .03 * sin(2 * a), *HIP[3:]), 'hand_R': (FIST[0] + .22 * sh, FIST[1] - .10 * sk, FIST[2] + .30 * sk + .16 * sh, FIST[3], 0, 14 * sh),
                'mouth': (1 + .05 * sin(2 * a + 1), 1 + .22 * max(0, sin(6 * a)) * sk), 'brow': (.03 * sin(2 * a), 3 * sin(4 * a) * sk), 'lid': 5 * sin(2 * a) + (34 if 36 < f - 1 < 40 else 0), 'sign': 5 * sin(a - .9), 'swing': 7 * sin(a - .8), 'frond': lambda i: (3 * sin(2 * a - 1 + i * .7), 3 * sin(a - .8 + i)), 'puff': (keys(f - 1, [(5, 0), (9, .9), (17, 1.1), (23, 0)]), keys(f - 1, [(5, 0), (23, 1)]))}
    clip(rig, 'Palm_Grumble', 49, lambda f: move(rig, pose(moods(f))), 1)
    def mix_(A, B_, t):
        if callable(A): return lambda i: tuple(x + (y - x) * t for x, y in zip(A(i), B_(i)))
        if isinstance(A, (tuple, list, V)): return tuple(mix_(x, y, t) for x, y in zip(A, B_))
        return A + (B_ - A) * t
    def throw(f, s):
        # picks a coconut out of his hair, winds up, throws on frame 12. A new one grows
        t = f - 1; n = 'LR'[s < 0]; P = dict(moods(1)); K = lambda *k: keys(t, list(k)); P['lid'] = 0; P['trunk'] = (K((0, 0), (8, -6), (11, 7), (15, 4), (24, 0)), 0, K((0, 0), (8, -8 * s), (11, 6 * s), (24, 0))); P['body'] = (7 + K((0, 0), (4, -4), (8, -16), (11, 13), (15, 8), (24, 0)), K((0, 0), (4, -7 * s), (8, 4 * s), (12, -4 * s), (24, 0)), K((0, 0), (8, -10 * s), (11, 8 * s), (15, 5 * s), (24, 0)))
        P['crown'] = (P['crown'][0] + K((0, 0), (4, 6), (9, 10), (13, -16), (18, 6), (24, 0)), P['crown'][1], 0); P['hair'] = (P['hair'][0] + K((0, 0), (9, 12), (13, -20), (18, 8), (24, 0)), 0, 0); P['hs'] = K((0, 1), (8, .9), (12, 1.18), (24, 1)); P['mouth'] = (K((0, 1), (6, .85), (11, 1.12), (16, 1.05), (24, 1)), K((0, 1), (6, .72), (10, 1.65), (15, 1.45), (24, 1))); P['brow'] = (K((0, 0), (6, -.04), (11, .08), (24, 0)), K((0, 0), (6, 5), (12, -4), (24, 0)))
        st = moods(1)['hand_' + n]; ps = [(0, V(st[:3])), (4, V((s * 1.30, -.86, 3.72))), (8, V((s * 1.75, .95, 3.72))), (11, V((s * 1.05, -2.02, 3.10))), (14, V((s * .35, -1.95, 1.75))), (24, V(st[:3]))]
        q = ps[-1][1]
        for (a, x), (c, y) in zip(ps, ps[1:]):
            if a <= t <= c: q = x.lerp(y, smoothstep(a, c, t) if c != 11 else ((t - a) / (c - a)) ** 1.3); break
        tw0, fl0 = (st[4], st[5]) if len(st) > 5 else (0, 0); P['hand_' + n] = (*q, (s, .3, K((0, .1), (4, -.6), (11, -.4), (24, .1))), K((0, tw0), (4, 0), (14, 0), (24, tw0)), K((0, fl0), (4, 0), (8, -30), (11, 25), (14, 20), (24, fl0)))
        P['nut_' + n] = (1 if t < 11 else .001 if t < 14 else K((14, .001), (19, 1.18), (22, .95), (24, 1)), 0 if t < 3 else 1 if t < 11 and t >= 4 else .5 if t == 3 else 0); P['sign'] += K((0, 0), (8, 9 * s), (12, -14 * s), (17, 8 * s), (24, 0)); P['frond'] = lambda i, o=P['frond']: (o(i)[0] + K((0, 0), (8, -8), (12, 16), (17, -7), (24, 0)), o(i)[1])
        P['puff'] = (0, 0); return P
    clip(rig, 'Palm_Throw_R', 25, lambda f: move(rig, pose(throw(f, -1))), 1); clip(rig, 'Palm_Throw_L', 25, lambda f: move(rig, pose(throw(f, 1))), 1)
    def grow(f):
        # frame 1: the coconut has just cracked. Up he shoots, stretches, wakes up, and sees surfers
        t = f - 1; K = lambda *k: keys(t, list(k)); m = moods(1); u = smoothstep(20, 29, t); P = {}
        P['k'] = K((0, .05), (3, .16), (12, 1.0), (40, 1)); P['st'] = K((0, 1), (6, 1.5), (12, 1.22), (15, .84), (19, 1.06), (23, 1)); P['trunk'] = (0, 7 * sin(t * .75) * (1 - smoothstep(4, 18, t)), 0); P['body'] = (K((0, 0), (12, -4), (18, -9), (24, 12), (29, m['body'][0])), 0, 0); P['crown'] = tuple(mix_((K((0, 0), (14, -10), (20, -6), (24, 8), (29, 0)), 0, 0), m['crown'], u)); P['hair'] = tuple(mix_((0, 0, 0), m['hair'], u)); P['hs'] = K((0, .3), (12, .55), (20, .6), (24, 1.35), (27, .92), (30, 1))
        wake = {1: (2.05, -.15, 4.10, (1, .3, -.3), 0, 0), -1: (-2.05, -.15, 4.10, (-1, .3, -.3), 0, 0)}; tuck = {1: (1.5, .1, 3.9, (1, .3, -.3), 0, 0), -1: (-1.5, .1, 3.9, (-1, .3, -.3), 0, 0)}
        for s, n in ((1, 'L'), (-1, 'R')): w0 = mix_(tuck[s], wake[s], smoothstep(9, 15, t)); P['hand_' + n] = mix_(w0, tuple(m['hand_' + n]) , u)
        P['mouth'] = (K((0, .7), (12, .7), (17, .75), (22, .9), (25, 1.15), (30, 1)), K((0, .3), (12, .5), (17, 1.75), (21, .6), (25, 1.6), (30, 1))); P['brow'] = (K((0, .10), (18, .16), (21, .18), (23, -.05), (30, 0)), K((0, -16), (21, -18), (23, 6), (30, 0))); P['lid'] = K((0, 62), (20, 62), (22, -10), (30, 0)); P['sign'] = K((12, 0), (15, 16), (19, -12), (24, 7), (30, m['sign'])); P['swing'] = K((12, 0), (15, -16), (20, 12), (30, m['swing']))
        P['frond'] = lambda i: mix_((K((0, 74), (10, 70), (15, -16), (19, 10), (23, -4), (30, 0)), 0), m['frond'](i), u); a = K((0, .35), (2, 1.18), (5, .96), (8, 1)); P['shell'] = scl(a, a, a); a = K((0, .3), (3, 1.12), (7, 1)); P['soil'] = scl(a, a, K((0, .3), (3, 1.9), (7, 1))); P['puff'] = (0, 0); return P
    clip(rig, 'Palm_Grow', 31, lambda f: move(rig, pose(grow(f)) if f < 31 else pose(moods(1))), 1)
    def leave(f):
        # time is up. The ground takes him back, but the fist has the last word
        t = f - 1; K = lambda *k: keys(t, list(k)); m = moods(1); P = dict(m); z = K((0, 0), (3, .18), (17, -7.6), (45, -7.6)); P['z'] = z; P['st'] = K((0, 1), (3, 1.06), (8, 1)); P['body'] = tuple(mix_(m['body'], (-6, 0, 0), smoothstep(0, 6, t))); P['frond'] = lambda i: mix_(m['frond'](i), (68, 0), smoothstep(3, 9, t)); P['hs'] = K((0, 1), (10, .7)); P['mouth'] = (1, K((0, 1), (5, 1.7), (16, 1.6))); P['brow'] = (.05, -4)
        sh = sin((t - 17) * 1.35) * (17 < t < 32); up = K((0, 0), (12, 1), (45, 1)); tz = K((0, 2.98), (6, 3.7), (17, 1.10), (32, 1.10), (34, 1.40), (39, -1.4)); tx = K((0, FIST[0]), (17, -.55)); ty = K((0, FIST[1]), (17, -.75)); P['hand_R'] = (tx + .22 * sh, ty, tz + .10 * abs(sh), (-1, .2, -.5), 0, 16 * sh)
        s0 = moods_sh; s1 = V((-.62, -.60, tz - 2.15)); P['sh_R'] = s0.lerp(s1, smoothstep(0, 10, t)); a = K((0, 1), (33, 1), (40, .02)); P['shell'] = joint((0, 0, 0), (0, 0, -.7 * (1 - a)), I4, scl(max(.02, a), max(.02, a), max(.02, a))); P['soil'] = P['shell']; P['hand_L'] = m['hand_L']; P['puff'] = (0, 0); P['lid'] = 0; return P
    moods_sh = pose(moods(1))['body'] @ mir(SH, -1); clip(rig, 'Palm_Leave', 41, lambda f: move(rig, pose(leave(f)) if f > 1 else pose(moods(1))), 1)
    rest(rig); empty('Throw_Spot_R', root, (-1.05, -2.5, 3.5), (0, 0, 0), .2, 'SPHERE'); empty('Throw_Spot_L', root, (1.05, -2.5, 3.5), (0, 0, 0), .2, 'SPHERE'); return root
GR = {}
# ------------------------------------------------------------------ car part: a seedling in the mortar
def sprout_leaves(b, lod=0):
    b.bone = 'hair'; leaf = flat if lod else leaflet; steps, fat = (((0, 1, 2, 3, 4, 5), 1), ((0, 1, 2, 3, 4, 5), 1.15), ((0, 2, 4), 1.8))[lod]; n = (5, 4, 3)[lod]
    for i, a in enumerate((46, 92, 138, 180, -138, -92, -46)):
        d = V((sin(radians(a)), -cos(radians(a)), 0)); f = lambda t: V((0, 0, 1.12)) + d * (.44 * t) + Z * (.20 * sin(pi * t) - .17 * t * t); b.tube([f(t) for t in ((0, .35, .7, 1) if lod < 2 else (0, .5, 1))], [.018, .015, .010, .003] if lod < 2 else [.018, .013, .003], 'stem', n)
        for k in steps:
            t = .16 + .15 * k; g = (f(t + .03) - f(t - .03)).normalized(); sd = g.cross(Z).normalized()
            for s in (-1, 1): leaf(b, f(t), sd * s + g * .8 - Z * .35, Z, (.165 - .012 * k), .040 * fat, ('leaf', 'leaflt', 'leafdk')[(i + k) % 3])
    for i, (a, tl) in enumerate(((0, 4), (90, 24), (-90, 24), (180, 24))): d = V(rot('Z', a) @ rot('X', tl) @ Z); s_ = d.cross(Y if abs(d.y) < .8 else X).normalized(); c = V((0, 0, 1.12)); [leaf(b, c + d * .30 * t, d + s_ * sd * .6, s_.cross(d), .14, .026 * fat, 'hot' if (i + (sd > 0)) % 2 else 'hotlt') for t in (.2, .5, .8) for sd in (-1, 1)]; leaf(b, c + d * .24, d, s_.cross(d), .15, .028 * fat, 'hot'); b.tube([c, c + d * .28], [.014, .006], 'stem', n)
def sprout():
    # origin and axis of Mortar_Barrel: the muzzle is .73 up. He looks back at the player and holds on to the rim
    root = empty('MortarSprout'); bn = {'root': ((0, 0, 0), None), 'body': ((0, 0, .66), 'root'), 'hair': ((0, 0, 1.10), 'root'), 'mouth': ((0, -.165, .815), 'root'), 'lids': ((0, -.15, .965), 'root')}; rig = armature('MortarSprout_Rig', bone_table(bn), root); b = B(); PR = [(.55, .125), (.74, .150), (.86, .172), (.98, .168), (1.08, .130), (1.13, .10)]; r_ = lambda z: interp(PR, max(.55, min(1.13, z)))
    b.bone = 'body'
    for i in range(6): a, c = .56 + .095 * i, .56 + .095 * (i + 1); b.loft([((0, 0, z), X * r, Y * r) for z, r in ((a - .01, r_(a) * .95), ((a + c) / 2, r_((a + c) / 2)), (c - .004, r_(c) * 1.055), (c + .008, r_(c) * .94))], 'ring', 16, False, uv=lambda u, v: (u, min(1, v * 1.3)))
    b.ball((0, 0, 1.11), (.125, .125, .05), 'leafdk', 12, 5)
    for s in (-1, 1):
        c = V((s * .072, -.150, .965)); b.bone = 'body'; b.eye(c, (.066, .070), (s * .28, -1, .03), look=(-.12 * s, 0), art='eye', n=16, flat=.66, rim='barkdk'); b.tube([mir(p, s) for p in ((.012, -.226, .985), (.06, -.234, 1.012), (.115, -.206, 1.052), (.158, -.158, 1.09))], [(.017, .022), (.023, .028), (.018, .024), .006], 'brow', 7, sm=2, ends=True)
        b.bone = 'lids'; b.lid(c, (.068, .072), (s * .28, -1, .03), Z, 'lid', .22, roll=-24 * s, flat=.74, n=12); b.bone = 'root'
        b.tube([mir(p, s) for p in ((.15, -.02, .76), (.235, -.07, .82), (.225, -.13, .765))], [.034, .030, .032], 'bark', 8, sm=3, ends=True); [b.tube([mir((.225 + x, -.115, .775), s), mir((.232 + x, -.150, .765), s), mir((.232 + x, -.158, .735), s)], .0175, 'barklt', 6, ends=True) for x in (-.034, 0, .034)]
    b.bone = 'body'; b.tube([(0, -.155, .905), (.004, -.235, .915)], [.030, .032], 'bark', 9); b.disc((.004, -.2365, .915), (0, -1, .1), .031, 'end', 10)
    b.bone = 'mouth'; A = [tau * i / 18 for i in range(18)]; mo = lambda k, a: (.082 * k * cos(a), .815 + .036 * k * sin(a) - .026 * cos(a) ** 2 * k * k); f_ = lambda x, z: -sqrt(max(.001, r_(z) ** 2 * 1.10 - x * x)); b.tube([V((x, f_(x, z) - .004, z)) for x, z in (mo(1, a) for a in A)], .0125, 'barkdk', 6, closed=True, up=Y); v0, f0 = len(b.v), len(b.f); c = b.vt((0, f_(0, .81) + .002, .812)); e = [b.vt((mo(1, a)[0], f_(*mo(1, a)) + .001, mo(1, a)[1])) for a in A]; [b.fc([c, e[i], e[(i + 1) % 18]], 'mouth') for i in range(18)]; b.close(v0, f0, -Y)
    for x, h in ((-.040, .026), (-.010, .034), (.024, .030), (.052, .020)): b.box((.027, .016, h), 'tooth', .005, T((x, f_(x, .83) - .001, .840 - h * .5 - 9 * x * x), (0, 0, degrees(x / .17))), 1)
    sprout_leaves(b)
    o = b.make('MortarSprout_Mesh', rig=rig, sharp=48); H0 = {k: V(v[0]) for k, v in bn.items()}
    # he is modelled looking ahead and turned round here, so that the player sees his face
    o.data.transform(rot('Z', 180)); TU = rot('Z', 180); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for e in rig.data.edit_bones: h, t = TU @ e.head, TU @ e.tail; e.head, e.tail = h, t
    bpy.ops.object.mode_set(mode='OBJECT')
    def P_(z, sq, rx, ry, hr, mh, ld):
        w_ = 1 / sqrt(sq); E = lambda a, c: rot('X', a) @ rot('Y', c); D = {'root': I4}; Rb = E(rx, ry); D['body'] = joint(H0['body'], H0['body'] + Z * z, Rb, scl(w_, w_, sq)); D['hair'] = joint(H0['hair'], D['body'] @ H0['hair'], Rb @ E(*hr[:2]), scl(hr[2], hr[2], hr[3])); D['mouth'] = joint(H0['mouth'], D['body'] @ H0['mouth'], Rb, scl(1, 1, mh)); D['lids'] = joint(H0['lids'], D['body'] @ H0['lids'], Rb @ rot('X', ld)); return {n: TU @ M @ TU for n, M in D.items()}
    def idle(f): a = tau * (f - 1) / 48; return P_(.008 * sin(2 * a), 1 + .02 * sin(2 * a), 4 + 3 * sin(2 * a), 7 * sin(a), (4 * sin(2 * a - .8), 8 * sin(a - .7), 1, 1), 1 + .35 * max(0, sin(4 * a)), 0)
    def fire(f): t = f - 1; K = lambda *k: keys(t, list(k)); return P_(K((0, 0), (4, -.46), (7, -.46), (11, .10), (14, -.02), (20, 0)), K((0, 1), (4, .9), (8, .9), (11, 1.18), (14, .94), (20, 1)), K((0, 4), (11, -8), (20, 4)), 0, (K((0, 0), (11, 0), (20, 4 * sin(-.8))), K((0, 0), (14, 9), (20, 8 * sin(-.7))), K((0, 1), (4, .32), (8, .32), (12, 1.12), (16, 1)), K((0, 1), (4, 1.2), (8, 1.2), (11, 1.5), (16, 1))), K((0, 1), (11, 2.0), (20, 1)), K((0, 0), (3, 40), (9, 40), (11, -6), (20, 0)))
    clip(rig, 'Sprout_Grumble', 49, lambda f: move(rig, idle(f)), 1); clip(rig, 'Sprout_Fire', 21, lambda f: move(rig, fire(f) if 1 < f < 21 else idle(1)), 1); rest(rig); return root
# The lighter meshes thin the trunk only. Thinning would eat the leaves first, so they get simpler ones in the same places
LEAVES = {'AngryPalm_Mesh': (palm_leaves, I4), 'MortarSprout_Mesh': (sprout_leaves, rot('Z', 180))}
def bare(o):
    me = o.data.copy()
    if o.name in LEAVES:
        g = {v.index for v in o.vertex_groups if v.name == 'hair' or v.name.startswith('frond_')}; bm = bmesh.new(); bm.from_mesh(me); w = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if any(k in g and x > .5 for k, x in v[w].items())], context='VERTS'); bm.to_mesh(me); bm.free()
    return me
def regrow(o, full, lod):
    if full.name in LEAVES:
        fn, M = LEAVES[full.name]; b = B(); fn(b, lod); q = b.make('leaves', rig=full.find_armature(), sharp=48); q.data.transform(M); q.parent = o.parent; q.matrix_local = o.matrix_local.copy(); o.hide_set(False); bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.hide_set(True)
    return o
LODS = {'AngryPalm_Mesh': (.27, .085), 'MortarSprout_Mesh': (.30, .11)}
def build_angry_palm(layout=True):
    for n, fn, p in (('01 Angry palm', palm, (0, 0, 0)), ('02 Seedling in the mortar', sprout, (5, 0, 0))):
        collection(n); r = fn()
        if layout: r.location = p
