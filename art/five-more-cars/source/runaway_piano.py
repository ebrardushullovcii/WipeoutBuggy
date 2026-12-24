"""Runaway Piano: the ship's grand piano, on its way downhill since the ship leaned over. The keys are its grin, the lid is its sail, and the band keeps playing."""
from base import *
NAME, TITLE = 'RunawayPiano', 'RUNAWAY PIANO'
C = V((.299, .02, .30))
F_, R_ = (.98, -1.12, .37), (.98, 1.12, .37)
HINGE, BEAT = V((-.80, .10, 1.225)), V((.02, 1.30, 1.30))
PIVOT = dict(Lid=HINGE, Pendulum=BEAT)
OUT = [(-.82, -1.30), (.82, -1.30), (.82, -.30), (.80, .05), (.70, .38), (.52, .68), (.42, 1.00), (.36, 1.35), (.20, 1.62), (-.08, 1.74), (-.42, 1.74), (-.70, 1.62), (-.82, 1.36)]      # from above
OPEN = 56


def paints():
    paint('black', '1b1622', .10, wear=.10, wear_col='7a5a6e', grain=.2, ao=.3, coat=1); paint('gold', 'f2b233', .25, .85, wear=.1); paint('plate', 'e0a02c', .35, .6); paint('ivory', 'fffaf0', .22, wear=.05, grain=.15); paint('velvet', 'c21237', .85, wear=0, grain=.6); paint('rubber', '2a2630', .8, wear=0); paint('steel', 'd4d8de', .25, .9); paint('wax', 'fff6e0', .5, wear=0)
    paint('flame', 'ffb52e', .3, wear=0, ao=0); paint('core', 'fff6b8', .3, wear=0, ao=0); paint('wood', '8d3f22', .3); paint('paper', 'fffdf6', .7, wear=0); paint('dial', 'fff5d8', .4); paint('red', 'ff3b30', .25, wear=0, ao=.1); paint('ink', '17131d', .3, wear=0); paint('board', '1b1622', .12, wear=0, ao=.3)
    decal('board', 'runaway', (0, -1.40, 1.12), X, V((0, .25, 1)), 1.30, .165); decal('paper', 'sheet', (0, -.86, 1.47), X, V((0, .45, 1)), .60, .34, .8); decal('velvet', 'encore', (-.18, 1.80, .98), -X, Z, .80, .22)
    decal('black', 'steinwoe', (-.86, .25, .96), -Y, Z, 1.5, .30, .3)


def slab(grow, z0, z1, r=.02):
    pts = np.array(OUT, F)

    def f(P):
        d = poly2(P[0][:, :, :], P[1], pts, 0) - F(grow); d = np.broadcast_to(d, np.broadcast(P[0], P[1], P[2]).shape); b = np.abs(P[2] - F((z0 + z1) / 2)) - F((z1 - z0) / 2); return np.maximum(d, b)
    f.box = (np.array((-1.0, -1.5, z0)), np.array((1.0, 1.9, z1))); return f


def rim_line(grow, z):
    """The outline as a smooth closed path, pushed out by grow."""
    q = curve(OUT[2:], 4) + [(-.82, -1.30), (.82, -1.30)]; c = V((-.1, .2)); return [V((p[0] + math.copysign(grow, p[0] + .1), p[1] + math.copysign(grow, p[1] - .2) * (abs(p[1]) > 1.2), z)) for p in q]


def parts():
    paints(); c = C + PILOT; O = {}; g = Mesh()
    case = [('+', slab(0, .74, 1.20), 0), ('-', slab(-.075, .98, 1.5), 0), ('-', rbox((c.x, c.y - .16, 1.35), (.30, .48, .52), .06), .02)]
    b = solid('case', case, 9000, m('black'), .022, box=((-1.0, -1.45, .66), (1.0, 1.90, 1.28)))
    me = b.data; [me.materials.append(m(k)) for k in ('plate', 'velvet')]
    for p in me.polygons:
        q = p.center
        if abs(q.x - c.x) < .315 and c.y - .66 < q.y < c.y + .34: p.material_index = 2 if q.z < 1.19 else 0
        elif p.normal.z > .5 and .94 < q.z < 1.02: p.material_index = 1
    g.tube(rim_line(.004, .775), .022, m('gold'), 6, closed=True)
    # ---- harp and strings, seen from above
    for i in range(26):
        x = -.68 + i * .049; y1 = 1.56 - max(0, x + .30) * 1.05 if x < .36 else .95 - (x - .36) * 2.3
        if y1 < .55: y1 = max(y1, .42)
        for y0, y in (((.44, y1),) if abs(x) < .33 else ((-1.10, y1),)): g.tube([(x, y0, 1.040), (x, y, 1.040)], .0055, m('steel'), 4)
    for a, e in (((-.52, 1.50), (-.42, .46)), ((.05, 1.55), (-.10, .46)), ((.40, .90), (.20, .46)), ((-.55, 1.30), (-.50, -.9)), ((.55, .45), (.50, -.9))): g.tube([(*a, 1.015), (*e, 1.015)], (.035, .026), m('gold'), 6)
    for x, y in ((-.30, .80), (-.30, 1.15), (.14, .82)): g.lathe((x, y, .985), Z, [(0, .085), (.012, .085), (.016, .070)], m('ink'), 16)
    # ---- the grin: 22 white keys that hang down a little, and the black ones between
    n = 20; w = 1.56 / n; tilt = radians(38); down = V((0, -cos(tilt), -sin(tilt))); up = V((0, -sin(tilt), cos(tilt))); top = V((0, -1.30, 1.00)); Q = Matrix((X, down, up)).transposed()
    if Q.determinant() < 0: Q = Matrix((-X, down, up)).transposed()
    ran = random.Random(3)
    for i in range(n): x = -.78 + w * (i + .5); k = .008 * sin(i * 1.9); g.box(top + X * x + down * .235 + up * k, (w * .455, .235, .035), m('ivory'), .010, Q)
    for i in range(n - 1):
        if i % 7 in (0, 1, 3, 4, 5): g.box(top + X * (-.78 + w * (i + 1)) + down * .13 + up * .045, (w * .27, .135, .030), m('ink'), .010, Q)
    g.box(top + down * .22 - up * .065, (.86, .24, .035), m('black'), .02, Q)
    for s in (-1, 1): g.box(top + X * s * .825 + down * .22 + up * .0, (.045, .27, .075), m('black'), .03, Q); g.lathe(top + X * s * .872 + down * .22, X * s, [(0, .05), (.012, .05), (.02, .035)], m('gold'), 14)
    g.box((0, -1.365, 1.12), (.80, .022, .098), m('board'), .012, (-.25, 0, 0)); g.tube([(-.82, -1.345, 1.225), (.82, -1.345, 1.225)], .022, m('gold'), 8)
    # ---- candles are the headlights
    for s in (-1, 1):
        a = V((s * .80, -1.22, 1.20)); g.lathe(a, Z, [(0, .070), (.02, .070), (.035, .035), (.07, .024)], m('gold'), 14); g.tube([a + Z * .05, a + Z * .20], .018, m('gold'), 8)
        for j in (-1, 0, 1):
            q = a + V((j * .125, 0, .24 + .05 * (j == 0))); g.tube(curve([a + Z * .16, a + V((j * .07, 0, .15)), a + V((j * .125, 0, .19)), q], 3), .013, m('gold'), 6); g.lathe(q, Z, [(-.01, .020), (.0, .046), (.018, .050)], m('gold'), 12); g.tube([q, q + Z * .13], .025, m('wax'), 10); g.lathe(q + Z * .13, Z, [(0, .010), (.035, .034), (.065, .026), (.125, 0)], m('flame'), 10, False); g.lathe(q + Z * .135 - Y * .012, Z, [(0, .008), (.03, .026), (.05, .018), (.085, 0)], m('core'), 8, False)
    # ---- the music, held by a stand: also a very small windscreen
    g.box((0, -.86, 1.47), (.335, .012, .195), m('paper'), .006, (-.42, 0, 0)); g.tube([(-.36, -.93, 1.285), (.36, -.93, 1.285)], .020, m('gold'), 8); g.tube([(0, -.92, 1.285), (0, -.94, 1.18)], .022, m('gold'), 8); g.sheet([[(x, -.875 + .19 * t - .05 * sin(pi * abs(x) / .30), 1.30 + .36 * t) for x in np.linspace(-.30, .30, 9)] for t in (0, .5, 1)], m('paper'), .004)
    # ---- legs and gold forks
    for x, y, r in (F_, R_):
        for s in (-1, 1):
            g.lathe((s * .74, y * .98, .86), -Z, [(0, .125), (.05, .14), (.10, .105), (.15, .075), (.24, .095), (.32, .070), (.40, .085), (.45, .07)], m('black'), 18); g.lathe((s * .74, y * .98, .71), -Z, [(0, .098), (.03, .098)], m('gold'), 18); g.tube([(s * .72, y, r), (s * .86, y, r)], .05, m('gold'), 10)
    g.tube([(.36, 1.02, .86), (.74, 1.10, .82)], .055, m('gold'), 10); g.lathe((.38, 1.03, .855), V((-1, -.2, 0)), [(-.05, .085), (0, .085)], m('gold'), 14)     # the curve leaves this leg alone, so it gets an arm
    # ---- the back: velvet sign, lamps, prop for the lid, three pedals that hang under the nose
    g.box((-.18, 1.785, .97), (.42, .022, .125), m('velvet'), .012); g.tube([V((-.18, 1.80, .97)) + V((x, 0, z)) for x, z in ((-.43, -.135), (.43, -.135), (.43, .135), (-.43, .135))], .017, m('gold'), 6, closed=True)
    for x in (-.68, .28): g.lathe((x, 1.71 - .05 * (x > 0), .95), V((-.25 if x < 0 else .5, 1, 0)), [(-.05, .065), (.05, .078), (.065, .06)], m('gold'), 14); g.lathe((x, 1.71 - .05 * (x > 0), .95) + V((-.25 if x < 0 else .5, 1, 0)).normalized() * .055 if False else V((x, 1.71 - .05 * (x > 0), .95)) + V((-.25 if x < 0 else .5, 1, 0)).normalized() * .055, V((-.25 if x < 0 else .5, 1, 0)), [(0, .058), (.025, .045), (.035, 0)], m('red'), 14, False)
    th = radians(OPEN); lidp = lambda u, y: HINGE + V((u * cos(th), y - HINGE.y, u * sin(th))); g.tube([(.72, .20, 1.18), lidp(1.22, .30)], .020, m('gold'), 8)
    for x in (-.14, 0, .14): g.tube([(x, -1.02, .78), (x, -1.06, .56)], .014, m('gold'), 6); g.box((x, -1.13, .545), (.034, .10, .012), m('gold'), .01)
    # the metronome sits on the tail, only its hand moves
    q = V((.02, 1.36, 1.0)); g.loft([(q, X * .15, Y * .12), (q + Z * .03, X * .15, Y * .12), (q + Z * .031, X * .125, Y * .10), (q + Z * .56, X * .055, Y * .045), (q + Z * .60, X * .055, Y * .045)], m('wood'), 4, True, .6, True); g.box(q + V((0, .078, .30)), (.040, .004, .21), m('dial'), .003, (.10, 0, 0))
    O['Body'] = [b, g.build('gear')] + driver_place(C, 'velvet', 'gold', 'ink', 'gold', dash=False)
    # ---- the lid, open. It turns about its long hinge
    L = Mesh(); up_ = [(-.30, 0), (-.30, 1.22), (.10, 1.24), (.42, 1.12), (.66, .92), (.92, .74), (1.22, .62), (1.50, .44), (1.64, .20), (1.66, 0)]; edge = [(y, u) for y, u in curve(up_[1:9], 4)]; edge = [(-.30, 0)] + edge + [(1.66, 0)]; nrm = V((-sin(th), 0, cos(th))); v = len(L.v); N = len(edge)
    for off in (0, .045): L.v += [lidp(u, y) + nrm * off for y, u in edge]
    L.face([v + i for i in range(N)][::-1], m('wood')); L.face([v + N + i for i in range(N)], m('black'))
    for i in range(N): j = (i + 1) % N; L.face([v + i, v + j, v + N + j, v + N + i], m('black'), True)
    L.tube([lidp(u, y) + nrm * .022 for y, u in edge[1:-1]], .026, m('gold'), 6)
    for y in (-.1, .65, 1.4): L.tube([lidp(0, y - .07), lidp(0, y + .07)], .032, m('gold'), 8)
    O['Lid'] = [L.build('lid')]; k = O['Lid'][0].data; import bmesh as _b; bm = _b.new(); bm.from_mesh(k); _b.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(k); bm.free()
    p = Mesh(); q = BEAT; p.tube([q + V((0, .165, -.18)), q + V((0, .128, .46))], .009, m('steel'), 6); p.box(q + V((0, .139, .27)), (.036, .016, .030), m('gold'), .008); O['Pendulum'] = [p.build('hand')]
    f = Mesh(); r, w = F_[2], .12; f.lathe((0, 0, 0), X, [(-w, r * .72), (-w * 1.02, r * .90), (-w * .7, r), (w * .7, r), (w * 1.02, r * .90), (w, r * .72)], m('rubber'), 36, False); f.lathe((0, 0, 0), X, [(-w, r * .74), (-w * .5, r * .66), (w * .5, r * .66), (w, r * .74), (w * 1.05, r * .66), (w * .9, r * .58), (-w * .9, r * .58), (-w * 1.05, r * .66)], m('gold'), 36, False, closed=True)
    for i in range(8): a = tau * i / 8; f.lathe((0, 0, 0), V((0, cos(a), sin(a))), [(.05, .030), (.10, .022), (.14, .034), (.18, .022), (.235, .032)], m('gold'), 8)
    f.lathe((0, 0, 0), X, [(-w * 1.0, .05), (-w * .8, .08), (w * .8, .085), (w * 1.15, .06), (w * 1.3, 0)], m('gold'), 18, False)
    for i in range(16): a = tau * i / 16; f.box((0, cos(a) * (r - .004), sin(a) * (r - .004)), (w * .62, .022, .010), m('rubber'), .005, (a - pi / 2, 0, 0))
    O['Caster'] = [f.build('caster')]; done(); return {k_: join(k_, v_) for k_, v_ in O.items()}


def place(A): W = A.pop('Caster'); O = dict(A); O.update(wheels(W, W, F_, R_)); return O
def pose(O, lid=0, beat=0): O['Lid'].rotation_euler = (0, radians(-lid), 0); O['Pendulum'].rotation_euler = (0, radians(beat), 0)
