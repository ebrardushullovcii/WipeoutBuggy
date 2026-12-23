"""The goose knight for the desert and the dam: the coast's own goose, with new things on it. Each piece that changes is swapped into the coast's text, so everything else stays exactly as it is there.
desert(), dam() and coast() give {'near': function that builds the full mesh, 'far': function that builds the lightest one}."""
import base
from kit import *
from kids import *

H = {}      # what the swapped text calls. Filled per place
TEXT = open(os.path.join(base.COAST, 'source', 'hunter.py'), encoding='utf8').read()
FEET = base.grab(TEXT, "        m.bone = 'foot' + t; R = rot(-90)", "    # knight\n"); LANCE = base.grab(TEXT, "    m.part = 'noodle'; pts", "    m.part = 'knight head'"); EGG = base.grab(TEXT, "    m.part = 'egg'", "    return m\n")
old = base.hunter([
    (FEET, "        H['feet'](m, s, t, c, b, O, lambda: exec_feet(m, s, t, c, O))\n"), (LANCE, "    H['lance'](m, P)\n"), (EGG, "    H['egg'](m)\n"),
    ("    # knight\n    m.part = 'knight'", "    H['saddle'](m, W, hy)\n    # knight\n    m.part = 'knight'"),
    ("wasp = Paint('rash guard', YELLOW, .65, art='wasp', wear=0)", "wasp = H['shirt']()"), ("rein = Paint('rope', 'ff4f2e', .6, wear=0)", "rein = Paint('rope', H['rein'], .5, wear=0)"), ("hair=bucket", "hair=H['helmet']"),
    ("m.tube([b, b + V(d) * l * .6, b + V(d) * l + Y * .07], [.05, .045, .004], W, 5)", "m.tube([b, b + V(d) * l * .6, b + V(d) * l + Y * .07], [.05, .045, .004], H['tuft'] or W, 5)"),
    ("    # wings held up and out", "    H['goose_head'](m)\n    # wings held up and out"), ("th=.035, n=8, bone=None", "th=.035, n=6, bone=None"), ("for y, z, a, b in q], W, 18, cap=1", "for y, z, a, b in q], W, 16, cap=1"),
    ("(s * (.2 + .5 * f_), 1, .02 + .2 * f_), (0, 0, 1), .44 - .05 * i, .16 - .012 * i, W, W, .045)", "(s * (.2 + .5 * f_), 1, .02 + .2 * f_), (0, 0, 1), .44 - .05 * i, .16 - .012 * i, W, W, .045, H['coverts'])"),
], dict(H=H, exec_feet=lambda *k: paddles(*k)))
BONES, SPINE, SEAT = old.BONES, old.SPINE, old.SEAT; ns = dict(old.__dict__); exec('def paddles(m, s, t, c, O):\n' + '\n'.join(l[4:] for l in FEET.splitlines()), ns); paddles = ns['paddles']
S2 = np.array(curve(SPINE, 2))
def back(y): return [float(np.interp(-y, -S2[:, 0], S2[:, i])) for i in (1, 2, 3)]      # height of the middle, half width and half height of the goose at y


def cover(m, paint, w, y0, y1, ang, lift=.03, ny=7, na=8):
    """A cloth over the goose's back, with the edges tucked in. The picture runs from chest to tail and from hem to spine, readable from both sides."""
    ang = radians(ang); L = [y0] + [y0 + (y1 - y0) * i / ny for i in range(ny + 1)] + [y1]; A = [-ang] + [-ang + 2 * ang * j / na for j in range(na + 1)] + [ang]; G = []
    for i, y in enumerate(L):
        z, a, b = back(y); G.append([])
        for j, t in enumerate(A): e = i in (0, len(L) - 1) or j in (0, len(A) - 1); k = -.012 if e else lift; q = V(((a + k) * sin(t), y, z + (b + k) * cos(t))); G[-1].append((m.vert(q, w(y)), q, t, y))
    for i in range(len(L) - 1):
        for j in range(len(A) - 1):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; s = 1 if q[0][2] + q[1][2] > 0 else -1; no = (q[1][1] - q[0][1]).cross(q[2][1] - q[0][1]); no = no if no.length > 1e-9 else (q[2][1] - q[0][1]).cross(q[3][1] - q[0][1]); c = sum((a[1] for a in q), V()) / 4; mid = V((0, c.y, back(c.y)[0]))
            out = c - mid      # the hem looks away from the cloth, the rest away from the goose
            if i in (0, len(L) - 2): out = Y * (-1 if i == 0 else 1)
            elif j in (0, len(A) - 2): w_ = -1 if j == 0 else 1; out = V((w_ * cos(ang), 0, -sin(ang)))
            if no.dot(out) < 0: q = q[::-1]
            f = lambda a: (lambda u: (u if s > 0 else 1 - u, max(.004, 1 - abs(a[2]) / ang)))((a[3] - y0) / (y1 - y0)); m.face([a[0] for a in q], paint, [(a[3], a[2] * .6) for a in q], [f(a) for a in q])


def lance_path(): return [(-.45, .75, 1.72), (-.44, .3, 1.81), (-.44, -.03, 1.87), (-.44, -.75, 1.99), (-.43, -1.5, 2.08), (-.4, -2.1, 2.08), (-.38, -2.55, 1.97), (-.37, -2.72, 1.86)]
LW = ['noodle_1'] * 4 + [mixw('noodle_1', 'noodle_2', .6), mixw('noodle_2', 'noodle_3', .6), 'noodle_3', 'noodle_3']
def ring(m, c, d, r, th, paint, n=8, k=4): d = V(d).normalized(); u = X if abs(d.x) < .8 else Y; v = d.cross(u).normalized(); u = v.cross(d); m.tube([V(c) + (u * cos(tau * i / n) + v * sin(tau * i / n)) * r for i in range(n)], th, paint, k, closed=True, axis=d)


# ================================================================ desert: the rental place was out of camels
def desert_paint():
    if 'camel' not in D: D.update(camel=Paint('camel', 'eab469', .85, wear=0, grain=1.3, shade=(1.62, 2.05, '8e4a1c', .8)), hairy=Paint('camel hair', '4a2414', .9, wear=0), rug=Paint('blanket', '6a2bc4', .85, art='blanket-camel', wear=0, grain=.5), gold=Paint('tassels', 'ffc928', .6, wear=0), band=Paint('head band', '6a2bc4', .7, wear=0), ear=Paint('ear inside', 'ff9d86', .7, wear=0),
        pot=Paint('pot', '12b5ad', .45, art='pot', wear=.3), rim=Paint('pot rim', '0c8f8c', .45, wear=.4), cactus=Paint('cactus', '3aa845', .6, art='cactus', wear=0), flower=Paint('flower', 'ff3f8e', .5, wear=0), snake=Paint('snake', 'ffd21f', .35, art='snake', wear=0), scale=Paint('snake head', 'ffd21f', .35, wear=0), ink=Paint('snake eyes', '1d2440', .4, wear=0), rattle=Paint('rattle', 'f2dcb0', .6, wear=.2), tongue=Paint('snake tongue', 'ff3f8e', .4, wear=0), egg=Paint('egg', 'ffe9c4', .4, wear=0))
    return D
D = {}


def humps(m, w):
    m.part = 'saddle'; P = desert_paint(); cover(m, P['rug'], w, -.30, 1.02, 94); m.part = 'humps'
    for y, r, h, lean in ((-.42, .27, .46, -.05), (.86, .33, .60, .09)):
        z = back(y)[0] + back(y)[2] - .07; m.bone = 'body'; m.loft([((0, y + lean * (t ** 2), z + h * t), X * r * k, Y * r * k * .95) for t, k in ((0, 1.30), (.14, 1.12), (.40, .90), (.68, .66), (.90, .38), (1, .08))], P['camel'], 9, cap=2)
        m.tube([V((r * 1.10 * cos(q), y + r * 1.05 * sin(q), z + .13 + .02 * cos(2 * q))) for q in [tau * i / 9 for i in range(9)]], (.018, .036), P['band'], 3, axis=Z, closed=True)      # strapped on, so it can be given back
    m.part = 'saddle'
    for s in (1, -1):       # tassels along the hem, hanging free of the legs
        for y in (.30, .62, .94): m.bone = 'body'; z, a, b = back(y); t = radians(94); q = V((s * (a + .045) * sin(t), y, z + (b + .045) * cos(t))); m.tube([q, q + V((s * .03, 0, -.05)), q + V((s * .035, 0, -.17))], [.022, .044, .052], P['gold'], 4, cap=3)


def camel_ears(m):
    m.part = 'ears'; P = desert_paint(); m.bone = 'beak'; c = V((0, -1.80, 1.50)); n = 12; m.tube([c + V((.315 * sin(tau * i / n), 0, .325 * cos(tau * i / n))) for i in range(n)], (.022, .05), P['band'], 4, axis=X, closed=True)
    for s in (1, -1):
        b = V((s * .19, -1.80, 1.755)); d = V((s * .62, .10, .80)).normalized(); u = V((0, -1, 0)).cross(d).normalized(); v = u.cross(d)
        m.loft([(b + d * l, u * w_, v * w_ * .42) for l, w_ in ((0, .055), (.09, .105), (.19, .10), (.31, .012))], P['camel'], 7, cap=1); f = b - Y * .042; m.loft([(f + d * l, u * w_ * .6, v * w_ * .2) for l, w_ in ((.03, .05), (.10, .10), (.19, .085), (.26, .01))], P['ear'], 5, cap=1)


def flowerpot(m, P, p, a, h):
    """The pot goes on upside down, and the cactus just grew out of the hole."""
    Q = desert_paint(); part = m.part; m.part = 'helmet'; y = -.03; c = lambda z: p(0, y, 0) + Z * z
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .72, a * 1.24), (h * .665, a * 1.36), (h * .68, a * 1.48), (h * .90, a * 1.50), (h * .93, a * 1.33))], Q['rim'], 14, cap=0)
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .92, a * 1.36), (h * 1.44, a * 1.06), (h * 1.48, a * .98))], Q['pot'], 14, cap=2, art=lambda q, u, f: (u, (q[2] / h - .92) / .56))
    b = c(h * 1.44); k = lambda q, u, f: (u, (q[2] - h * 1.4) / .5); m.loft([(b + Z * z, X * r, Y * r) for z, r in ((0, .092), (.16, .118), (.33, .112), (.42, .070), (.45, 0))], Q['cactus'], 9, cap=0, art=k)
    for s, z, l in ((1, .17, .19), (-1, .10, .17)): m.tube([b + V((s * .08, 0, z)), b + V((s * .20, 0, z + .01)), b + V((s * .225, 0, z + .09)), b + V((s * .225, 0, z + l)), b + V((s * .225, 0, z + l + .035))], [.052, .060, .060, .054, .02], Q['cactus'], 6, cap=2, art=k)
    f = b + V((.03, -.03, .435)); [m.tube([f, f + V((cos(q) * .07, sin(q) * .07, .045)), f + V((cos(q) * .13, sin(q) * .13, .03))], [(.03, .012), (.05, .014), (.012, .008)], Q['flower'], 4, axis=(-sin(q), cos(q), 0), cap=2) for q in [tau * i / 5 for i in range(5)]]; m.ball(f + Z * .035, .035, Q['gold'], 6, 4)
    m.tube([p(1.3, y, .74), p(1.22, y - .5, .3), p(.75, y - .85, -.02), p(0, y - 1.0, -.12), p(-.75, y - .85, -.02), p(-1.22, y - .5, .3), p(-1.3, y, .74)], a * .075, Q['band'], 5, sub=1); m.part = part


def snake(m, P):
    """He picked it up because it was long, soft and striped. It is asleep."""
    m.part = 'noodle'; Q = desert_paint(); L = lance_path(); m.tube(L, [.045, .078, .092, .105, .105, .092, .075, .075], Q['snake'], 9, cap=0, sub=1, w=LW, axis=X)
    m.bone = 'noodle_1'; e, d = V(L[0]), V((0, 1, .30)).normalized(); m.lathe(e, d, [(-.03, .04), (.02, .068), (.07, .062), (.085, .046), (.10, .064), (.155, .054), (.17, .038), (.185, .05), (.25, .03), (.27, 0)], Q['rattle'], 7, cap=0)
    m.bone = 'noodle_3'; e, d = V(L[-1]), V((.03, -.20, -.15)).normalized(); u = X; v = d.cross(u).normalized(); m.loft([(e + d * l, u * w_, v * h_) for l, w_, h_ in ((-.05, .07, .07), (.04, .125, .095), (.13, .150, .098), (.23, .115, .075), (.30, .055, .045), (.315, 0, 0))], Q['scale'], 10, cap=0); up = v if v.z > 0 else -v
    for s in (1, -1): c = e + d * .15 + u * s * .088 + up * .072; m.tube([c - d * .055 + u * s * .015, c + up * .006, c + d * .055 + u * s * -.012], [.010, .017, .010], Q['ink'], 5); m.tube([e + d * .30 + u * s * .004, e + d * .40 + up * -.03 + u * s * .012, e + d * .47 - up * .06 + u * s * .045], [(.016, .007), (.016, .007), (.006, .005)], Q['tongue'], 4, axis=u)


def camel_egg(m):
    """Naturally it has two humps."""
    m.part = 'egg'; m.bone = 'egg'; Q = desert_paint(); c = V((0, .45, 1.02)); m.ball(c, (.16, .16, .2), Q['egg'], 10, 6); [m.ball(c + V((0, -.135, z)), (.062, .075, .062), Q['egg'], 6, 4) for z in (.075, -.075)]


# ================================================================ dam: somebody's front hall
N = {}
def dam_paint():
    if 'box' not in N: N.update(mat=Paint('doormat', 'b27a3c', .95, art='doormat', wear=0, grain=.8), box=Paint('mailbox', '1f6fe0', .3, art='mailbox', wear=.3), blue=Paint('mailbox plain', '1f6fe0', .3, wear=.3), door=Paint('mailbox door', '2a7cf0', .3, art='mailbox-door', wear=.2), dark=Paint('mailbox inside', '0c1c40', .8, wear=0), flag=Paint('flag', 'f02a20', .35, wear=.1), steel=Paint('steel', 'd5dde6', .3, metal=.3, wear=0), letter=Paint('letter', 'fffdf4', .8, art='letter', wear=0, grain=.3),
        carpet=Paint('carpet', 'c4152c', .9, art='carpet', wear=0, grain=.6), gold=Paint('gold', 'ffc62e', .5, wear=0), roll=Paint('carpet inside', '7c3a1c', .95, wear=0), boot=Paint('boots', 'e8261c', .16, wear=0), sole=Paint('boot soles', 'ffd23c', .4, wear=0), moss=Paint('wreath', 'b8431a', .8, wear=0, grain=2), leaf1=Paint('leaf red', 'd8301a', .6, wear=0), leaf2=Paint('leaf orange', 'ff8a1a', .6, wear=0), leaf3=Paint('leaf gold', 'ffc62e', .6, wear=0), berry=Paint('berries', 'b5101c', .25, wear=0), bow=Paint('bow', '7b2fd0', .6, wear=0), egg=Paint('egg', 'ffe9c4', .4, art='egg-stamp', wear=0))
    return N


def doormat(m, w):
    Q = dam_paint(); m.part = 'saddle'; cover(m, Q['mat'], w, -.30, 1.02, 94, .04)
    m.part = 'wreath'; y = -.80; z, a, b = back(y); m.bone = 'neck_1'; n = 14; c = V((0, y, z)); e = lambda q, k: c + V((sin(q) * (a + k), 0, cos(q) * (b + k))); m.tube([e(tau * i / n, .085) for i in range(n)], .105, Q['moss'], 5, closed=True, axis=Y)
    r = random.Random(3); K = [Q['leaf1'], Q['leaf2'], Q['leaf3']]
    for i in range(22):
        q = tau * i / 22 + r.uniform(-.06, .06); row_ = i % 2; o = e(q, .15 if row_ else .05) + Y * (-.045 if row_ else -.095); out = V((sin(q), 0, cos(q))); side = V((cos(q), 0, -sin(q))) * (1 if i % 4 < 2 else -1); d = (out * (.95 if row_ else .1) + side * (.55 if row_ else .85) + Y * (-.30 if row_ else -.22)).normalized(); ax = d.cross(Y).normalized(); m.tube([o, o + d * .075, o + d * .185], [(.03, .012), (.072, .016), (.004, .004)], K[i % 3], 4, axis=ax, cap=0)
    b_ = e(pi, .10) - Y * .13      # a bow at the bottom
    for s in (1, -1): m.tube([b_, b_ + V((s * .12, -.02, .055)), b_ + V((s * .21, 0, .03))], [(.03, .025), (.085, .035), (.095, .015)], Q['bow'], 5, axis=Z, cap=2); m.tube([b_, b_ + V((s * .06, -.02, -.11)), b_ + V((s * .10, 0, -.21))], [(.03, .014), (.045, .012), (.05, .010)], Q['bow'], 4, axis=X, cap=2)
    m.ball(b_, (.045, .04, .045), Q['bow'], 6, 4)


def boots(m, s, t, c, b, O, _):
    """Red rubber boots. The lake is gone, but it is still muddy."""
    Q = dam_paint(); m.part = 'boots'; top = b.lerp(c, .28); m.tube([top + V((0, -.012, .012)), top, b.lerp(c, .65), c + Z * .02, c - Z * .02], [.118, .150, .132, .128, .10], Q['boot'], 8, cap=1, w=['shin' + t, 'shin' + t, 'shin' + t, mixw('shin' + t, 'foot' + t, .5), 'foot' + t]); m.bone = 'shin' + t; ring(m, top, c - b, .150, .022, Q['sole'], 8, 3)
    m.bone = 'foot' + t; R = Matrix.Rotation(radians(8 * s), 3, 'Z'); at_ = lambda y, z: V((c.x, c.y, 0)) + R @ V((0, y, z))
    m.loft([(at_(y, z), R @ X * w_, Z * -h_) for y, z, w_, h_ in ((.155, .10, .06, .045), (.12, .115, .125, .085), (-.05, .125, .145, .100), (-.24, .105, .195, .080), (-.42, .092, .225, .066), (-.53, .080, .17, .050), (-.56, .075, .05, .02))], Q['boot'], 10, cap=3, k=.85)
    m.loft([(at_(0, z), X, Y) for z in (.012, .050)], Q['sole'], 9, cap=3, fn=lambda p, i: at_(0, .012 + .038 * i) + R @ (lambda q, y: V((sin(q) * float(np.interp(y, [-.57, -.44, -.24, -.05, .12, .17], [.10, .235, .205, .155, .135, .09])), y, 0)))(*(lambda q: (q, -.20 - .37 * cos(q)))(atan2((V(p) - at_(0, 0)).x, -(V(p) - at_(0, 0)).y))))


def mailbox(m, P, p, a, h):
    """A knight's helmet needs a visor, and this one has a door."""
    Q = dam_paint(); part = m.part; m.part = 'helmet'; w = .305; z0, zs = -.01, .30; y0, y1 = -.185, .36; n = 8
    arc = [(-w, z0), (-w, zs)] + [(-w * cos(pi * i / n), zs + w * sin(pi * i / n)) for i in range(1, n)] + [(w, zs), (w, z0)]; run = [0]; [run.append(run[-1] + hypot(b[0] - a_[0], b[1] - a_[1])) for a_, b in zip(arc, arc[1:])]; T = run[-1]
    def row(y, k): return [m.vert((x * k, y, z0 + (z - z0) * k + (1 - k) * .30)) for x, z in arc]
    O_ = [row(y0, 1), row(y1 - .04, 1), row(y1, .92)]; I_ = [row(y0 - .012, .97), row(y0 - .004, .90), row(y0 + .05, .885)]
    for i in range(len(arc) - 1):
        s = 1 if arc[i][0] + arc[i + 1][0] > 1e-6 or i >= (len(arc) - 1) / 2 else -1; f = lambda j, u: (u if s > 0 else 1 - u, 2 * min(run[j], T - run[j]) / T); uv = lambda j, y: (y, run[j])
        for A, B, ya, yb, u0, u1, M_ in ((O_[0], O_[1], y0, y1 - .03, 0, .95, Q['box']), (O_[1], O_[2], y1 - .03, y1, .95, 1, Q['blue']), (I_[0], O_[0], y0 - .012, y0, 0, 0, Q['blue']), (I_[1], I_[0], y0, y0 + .03, 0, 0, Q['blue']), (I_[2], I_[1], y0, y0 + .05, 0, 0, Q['dark'])): m.face([A[i + 1], B[i + 1], B[i], A[i]], M_, [uv(i + 1, ya), uv(i + 1, yb), uv(i, yb), uv(i, ya)], [f(i + 1, u0), f(i + 1, u1), f(i, u1), f(i, u0)])
    flat = [(x, z) for x, z in arc]; m.face(I_[2][::-1], Q['dark'], flat[::-1], [(.5, .5)] * len(arc)); m.face(O_[2], Q['blue'], flat, [(.5, .5)] * len(arc)); [m.face([B[0], B[-1], A[-1], A[0]], M_, [(0, 0), (.6, 0), (.6, .5), (0, .5)], [(.5, .5)] * 4) for A, B, M_ in ((O_[0], O_[1], Q['blue']), (O_[1], O_[2], Q['blue']), (I_[0], O_[0], Q['blue']), (I_[1], I_[0], Q['blue']), (I_[2], I_[1], Q['dark']))]
    dw, dh = .235, .40; m.plate([(-dw, 0), (-dw, -dh + dw)] + [(-dw * cos(pi * i / 7), -dh + dw - dw * sin(pi * i / 7)) for i in range(1, 7)] + [(dw, -dh + dw), (dw, 0)], .026, Q['door'], rot(-24), (0, y0 - .02, .0), side=Q['blue'], inset=.95); k = V((0, y0 - .02, 0)) + rot(-24) @ V((0, -.03, -dh + .055)); m.ball(k, (.034, .034, .034), Q['gold'], 7, 4)
    m.tube([(w + .022, .12, .22), (w + .022, .12, .86)], .017, Q['steel'], 5); m.ball((w + .015, .12, .24), (.03, .045, .045), Q['steel'], 7, 4); m.plate([(0, 0), (.27, .015), (.27, .185), (0, .20)], .03, Q['flag'], rot(0, 0, 38), (w + .02, .12, .665))      # up means there is mail
    m.plate([(-.15, -.09), (.15, -.09), (.15, .09), (-.15, .09)], .014, Q['letter'], rot(-14, -58, 12), (-.215, y0 - .035, .475)); m.plate([(-.14, -.085), (.14, -.085), (.14, .085), (-.14, .085)], .014, Q['letter'], rot(-10, 34, -8), (.175, y0 - .035, .535)); m.part = part


def carpet(m, P):
    m.part = 'noodle'; Q = dam_paint(); L = lance_path(); m.tube(L, [.118, .120, .092, .128, .132, .130, .124, .122], Q['carpet'], 9, cap=0, sub=1, w=LW, axis=X, vs=[0, .13, .22, .43, .65, .82, .95, 1])
    for e, b, d in ((V(L[0]), 'noodle_1', V((0, 1, -.15))), (V(L[-1]), 'noodle_3', V((.03, -.17, -.11)))):
        f0 = len(m.f); m.bone = b; m.lathe(e, d, [(0, .121), (.006, .085), (-.012, .080), (-.008, .050), (.006, .045), (.004, .018), (-.05, .015)], [Q['gold'], Q['roll'], Q['roll'], Q['gold'], Q['gold'], Q['roll']], 9, cap=2); d = d.normalized()
        if sum(((m.v[f[1]] - m.v[f[0]]).cross(m.v[f[2]] - m.v[f[0]]).dot(d) for f in m.f[f0:])) < 0:      # the end of the roll looks outward
            for i in range(f0, len(m.f)): m.f[i] = m.f[i][::-1]; m.uv[i] = m.uv[i][::-1]; m.art[i] = m.art[i][::-1] if m.art[i] else m.art[i]
        u = X; v = d.cross(u).normalized()
        for i in range(6): q = tau * i / 6; o = u * cos(q) + v * sin(q); m.tube([e + o * .108, e + o * .128 + d * .075], [.024, .012], Q['gold'], 3, cap=2)
    for i, (b, y, z) in enumerate((('noodle_1', -.22, 1.902), ('noodle_3', -2.2, 2.066))): m.bone = b; ring(m, (-.44 + .04 * i, y, z), (0, -1, .15 if not i else -.12), .118 if not i else .130, .022, Q['gold'], 8, 3)


def stamped_egg(m): m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), dam_paint()['egg'], 10, 6)


# ================================================================ the lightest version, made by hand: a goose of a few big faces in the same colours
def far(m, W, hy, place):
    C = {k: Paint(k, 'ffffff') for k in ('orange', 'feather tips', 'feathers', 'navy')}; W, tip, O = C['feathers'], C['feather tips'], C['orange']; navy = C['navy']; own = {'coast': {}, 'desert': desert_paint(), 'dam': dam_paint()}[place]; skin = Paint('a skin', 'ffffff'); face = Paint('a face face-teeth-angry', 'ffffff'); shirt = Paint('rash guard', 'ffffff')
    q = [(1.36, 1.60, .10, .06), (.72, 1.27, .59, .46), (-.18, 1.13, .67, .59), (-.82, 1.36, .27, .29), (-1.55, 1.46, .20, .21), (-1.86, 1.52, .32, .32), (-2.18, 1.53, .24, .24)]
    m.loft([((0, y, z), X * a, Z * -b) for y, z, a, b in q], W, 6, cap=0, w=[hy(r[0]) for r in q]); m.bone = 'tail'; m.tube([(0, 1.1, 1.50), (0, 1.62, 1.92)], [(.34, .07), (.40, .02)], tip, 4, cap=3, axis=X)
    m.bone = 'beak'; m.loft([((0, -2.08, 1.55), X * .2, Z * -.13), ((0, -2.62, 1.55), X * .07, Z * -.05)], O, 4, cap=2); m.bone = 'jaw'; J = at((0, -1.98, 1.42), rot(24)) @ at((0, 1.98, -1.42)); m.M = J; m.loft([((0, -2.0, 1.42), X * .18, Z * -.07), ((0, -2.50, 1.42), X * .07, Z * -.03)], O, 3, cap=2); m.M = Matrix(); m.bone = 'beak'
    for s in (1, -1): m.tube([(s * .03, -2.28, 1.68), (s * .32, -2.02, 1.84)], [.05, .075], tip, 3, cap=3)
    for s, t in ((1, '.L'), (-1, '.R')):
        a, b, c = V(BONES['wing_1' + t][0]), V(BONES['wing_2' + t][0]), V(BONES['wing_2' + t][1]); u, v = 'wing_1' + t, 'wing_2' + t; e = c + V((s * .42, .32, .16))
        m.tube([a + V((-.12 * s, .24, -.04)), b + V((s * .1, .30, .06)), c + Y * .30, e], [(.44, .12), (.56, .10), (.40, .06), (.0, .0)], [W, W, tip], 4, axis=Y, cap=0, w=['body', mixw(u, v, .5), v, v])
        a, b, c = [V(BONES[n + t][0]) for n in ('thigh', 'shin', 'foot')]; foot_ = O if place != 'dam' else own['boot']; m.tube([a + Z * .1, b, c], [.25, .10, .08 if place != 'dam' else .15], [W, foot_], 3, cap=0, w=['body', 'thigh' + t, 'shin' + t]); m.bone = 'foot' + t; m.loft([(c + V((0, .13, -.02)), X * .10, Z * -.07), (c + V((s * .05, -.52, -.04)), X * .29, Z * -.05)], foot_, 4, cap=2)
    o = SEAT; m.bone = 'rider'; m.body([(o.z - .06, .21, .19, o.y), (o.z + .45, .16, .14, o.y - .02)], shirt, 5, cap=0)
    for s in (1, -1): m.bone = 'rider_leg' + ('.L' if s > 0 else '.R'); m.tube([o + V((s * .1, -.02, 0)), o + V((s * .46, -.25, 0)), o + V((s * .60, -.22, -.42))], [.13, .13, .09], navy, 3, cap=0)
    m.bone = 'rider_head'; h = V((0, .24, 2.03)); m.body([(h.z, .13, .13, h.y - .02), (h.z + .10, .235, .215, h.y - .02), (h.z + .36, .235, .215, h.y)], face, 6 if place != 'dam' else 5, cap=0); c = lambda z: h + V((0, -.007, z))
    L = lance_path(); cols = {'coast': Paint('noodle', 'ffffff'), 'desert': own.get('snake'), 'dam': own.get('carpet')}[place]; r = {'coast': .09, 'desert': .105, 'dam': .135}[place]; m.tube([L[0], L[2], L[4], L[7]], [r * .8, r, r * 1.05, r], cols, 4, cap=2, w=[LW[i] for i in (0, 2, 4, 7)])
    if place == 'coast':
        b, rim = Paint('bucket', 'ffffff'), Paint('bucket rim', 'ffffff'); m.loft([(c(z), X * k, Y * k) for z, k in ((.31, .33), (.36, .33), (.37, .29), (.66, .23), (.80, .13))], [rim, rim, b, b], 6, cap=2)
    if place == 'desert':
        m.loft([(c(z), X * k, Y * k) for z, k in ((.31, .35), (.42, .36), (.68, .24))], [own['rim'], own['pot']], 6, cap=2); m.loft([(c(z), X * k, Y * k) for z, k in ((.66, .12), (1.02, .12), (1.13, 0))], own['cactus'], 4, cap=0); m.tube([c(.86) - X * .23, c(.86) + X * .23], .062, own['cactus'], 3, cap=2)
        m.bone = 'body'
        for y, k, t in ((-.40, .27, .38), (.84, .32, .46)): z = back(y)[0] + back(y)[2] - .10; m.loft([((0, y, z), X * k, Y * k), ((0, y, z + t * .72), X * k * .74, Y * k * .74), ((0, y, z + t + .10), X * 0, Y * 0)], own['camel'], 4, cap=0)
    if place == 'dam':
        w = .31; m.loft([((0, h.y + y, h.z + .295), X * w, Z * -.31) for y in (-.19, .36)], own['blue'], 6, cap=3, k=.8); m.plate([(0, 0), (.27, 0), (.27, .20), (0, .20)], .03, own['flag'], rot(0, 0, 38), h + V((w, .12, .60)))
    if place != 'coast':
        m.bone = 'body'; g = own['rug'] if place == 'desert' else own['mat']; R = []
        for y in (-.32, 1.0): z, a, b = back(y); R.append([m.vert(((a + .07) * sin(t), y, z + (b + .09) * cos(t)), hy(y)) for t in [radians(d) for d in (-94, -48, 0, 48, 94)]])
        for j in range(4): m.face([R[0][j], R[0][j + 1], R[1][j + 1], R[1][j]], g, [(0, 0), (1, 0), (1, 1), (0, 1)], [(.5, .5)] * 4)
    if place == 'dam': y = -.80; z, a, b = back(y); m.bone = 'neck_1'; m.loft([((0, y + .06, z), X * (a + .06), Z * -(b + .06)), ((0, y - .05, z), X * (a + .17), Z * -(b + .17)), ((0, y - .12, z), X * a, Z * -b)], own['leaf2'], 6, cap=0)
    return m


def hy_(y): return 'tail' if y > 1.15 else mixw('body', 'tail', ease((y - .8) / .35)) if y > .8 else 'body' if y > -.42 else mixw('body', 'neck_1', ease((-.42 - y) / .4)) if y > -.82 else 'neck_1' if y > -.98 else mixw('neck_1', 'neck_2', ease((-.98 - y) / .28)) if y > -1.26 else 'neck_2' if y > -1.52 else mixw('neck_2', 'beak', ease((-1.52 - y) / .22)) if y > -1.74 else 'beak'
nothing = lambda *k: None
GEAR = {
    'desert': dict(feet=lambda m, s, t, c, b, O, plain: plain(), lance=snake, egg=camel_egg, saddle=lambda m, W, hy: humps(m, hy), shirt=lambda: Paint('rash guard', 'fff6e0', .65, art='bathing', wear=0), rein='ff3f8e', helmet=flowerpot, goose_head=camel_ears, coverts=6),
    'dam': dict(feet=boots, lance=carpet, egg=stamped_egg, saddle=lambda m, W, hy: doormat(m, hy), shirt=lambda: Paint('rash guard', '22306e', .65, art='postman', wear=0), rein='ffc62e', helmet=mailbox, goose_head=nothing, coverts=6)}


def near(place):
    if place == 'coast': return base.hunter().hunter()      # the finished one, only to know which face has which colour
    H.clear(); H.update(GEAR[place]); H['tuft'] = desert_paint()['hairy'] if place == 'desert' else None; m = old.hunter()
    for i, w in enumerate(m.w):      # on the coast the knight's feet sit in the feathers. Here they would come through the cloth, so his legs hang outside it
        if any(b.startswith('rider_leg') for b in w): q = m.v[i]; m.v[i] = V((q.x + (.21 if q.x > 0 else -.21) * ease((1.62 - q.z) / .28), q.y, q.z))
    return m
def light(place):
    for q in (*D.values(), *N.values()): q.m = None      # after a bake the first materials are gone
    return far(Mesh(), None, hy_, place)
