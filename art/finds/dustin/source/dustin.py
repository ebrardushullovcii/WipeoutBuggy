"""Dustin, the beach vacuum cleaner that sucks in all XP. Metres, Z up, front is -Y.

A round pink barrel on wheels in a swim ring, with goggles, a hose for a nose and a plug for a tail. The hose is built lying flat in front of him, and bends in moves.py.
moves.py has the clips, package.py puts everything together."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); FINDS = os.path.dirname(HOME)
sys.path[:0] = [HERE, os.path.join(FINDS, 'source')]; sys.dont_write_bytecode = True
import bpy
sys.path.append(os.path.join(sys.prefix, 'lib', 'python%d.%d' % sys.version_info[:2], 'site-packages', 'bpy', '5.3', 'python', 'lib', 'python3.13', 'site-packages'))      # openvdb, when Blender runs as a Python module
from base import *
import kit
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = kit.ROOT = os.path.dirname(HERE); kit.MAPS = os.path.join(HERE, 'maps')
COL.update(hot=('#ff2e7e', .30, 0, dict(wear=.12, grain=.2)), hotd=('#c4125a', .4, 0, dict(wear=.1)), hose=('#ffc21f', .45, 0, dict(wear=.1, grain=.2)), hosed=('#d98a12', .5, 0, dict(wear=.1)), dark=('#0d1020', .8, 0, dict(wear=0)),
           ringa=('#12a7b5', .28, 0, dict(wear=0, grain=.1)), ringb=('#fff8ea', .28, 0, dict(wear=0, grain=.1)), rubber=('#23252d', .7, 0, dict(wear=.25)))

SEG = 8; LONG = .150; HY, HZ = -.40, .60      # the hose: joints, the length of each, and where it leaves his face
EYES = {'L': (.165, -.300, .955), 'R': (-.165, -.300, .955)}; ER = .150
BONES = {'body': ((0, 0, .16), None), 'ring': ((0, 0, .42), 'body')}
for n, c in EYES.items(): BONES.update({'eye.' + n: (c, 'body'), 'lid.' + n: (c, 'body')})
BONES['hose1'] = ((0, HY, HZ), 'body')
for i in range(2, SEG + 1): BONES['hose%d' % i] = ((0, HY - LONG * (i - 1), HZ), 'hose%d' % (i - 1))
BONES['nozzle'] = ((0, HY - LONG * SEG, HZ), 'hose%d' % SEG)
for s, n in ((1, 'L'), (-1, 'R')): BONES['wheel.' + n] = ((s * .37, .16, .165), 'body')
CORD = [(0, .42, .42), (0, .58, .42), (0, .74, .42), (0, .90, .42)]
for i in range(3): BONES['cord%d' % (i + 1)] = (CORD[i], 'cord%d' % i if i else 'body')


def one(bone): return lambda co: {bone: np.ones(len(co))}
def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def along(names, at, soft):
    """Soft weights along a row of bones. at: how far along the row each point is, in bones."""
    def f(co):
        x = at(co); w = {}; left = np.ones(len(co))
        for i, n in enumerate(names):
            up = ease(i + 1 - soft, i + 1 + soft, x) if i + 1 < len(names) else np.zeros(len(co)); w[n] = left * (1 - up); left = left * up
        return w
    return f
HOSEW = along(['hose%d' % i for i in range(1, SEG + 1)] + ['nozzle'], lambda co: (HY - co[:, 1]) / LONG, .42); CORDW = along(['cord1', 'cord2', 'cord3'], lambda co: (co[:, 1] - CORD[0][1]) / .16, .45)


def star(m, c, right, up, r, deep, mat, inner=.52):
    """A chunky star that bulges in the middle."""
    c, a, b = V(c), V(right).normalized(), V(up).normalized(); n = a.cross(b); k = len(m.v); P = [c + a * (r * q * sin(t)) + b * (r * q * cos(t)) for i in range(10) for t, q in ((tau * i / 10, 1 if i % 2 == 0 else inner),)]
    m.v += P + [p + n * deep * .55 for p in P] + [c + n * deep]
    for i in range(10): j = (i + 1) % 10; m.face((k + i, k + j, k + 10 + j, k + 10 + i), mat, True); m.face((k + 10 + i, k + 10 + j, k + 20), mat, True)


def body():
    """[(object, weights)]"""
    out = []; B = one('body')
    tub = [('+', ell((0, .02, .60), (.455, .440, .430)), 0), ('+', cyl((0, .02, .40), 2, .425, .20, .10), .10), ('-', rbox((0, 0, .07), (.8, .8, .13), .01), .03)]
    out.append((solid('tub', tub, 2100, M('hot'), .016, .06), B))
    m = kit.Mesh(); bands = ((.215, .035, .452, 'cream'),)
    for z, h, r, c in bands: m.lathe((0, .02, z), Z, [(-h - .03, r - .07), (-h, r - .012), (-h * .4, r + .012), (h * .4, r + .012), (h, r - .012), (h + .02, r - .06)], M(c), 30)
    m.lathe((0, .02, .150), Z, [(-.035, .33), (.0, .38), (.05, .38)], M('rubber'), 24)
    # the motor cap with its slots, and the handle
    m.lathe((0, .06, .955), Z, [(0, .300), (.030, .305), (.075, .265), (.105, .185), (.118, .06), (.118, 0)], M('cream'), 24)
    for i in range(5): m.box((-.10 + .05 * i, .235, 1.022), (.012, .055, .02), M('ink'), .006, rx(-27))
    for s in (-1, 1): m.tube([(s * .135, .10, 1.02), (s * .135, .09, 1.14)], .030, M('ringa'), 10)
    m.tube([(s * .175, .09, 1.155) for s in (-1, -.6, 0, .6, 1)], [.034, .042, .042, .042, .034], M('ringa'), 10)
    # the strap of the goggles, all around the back
    m.tube([(.362 * sin(a), .02 - .352 * cos(a), .945 - .045 * (1 - cos(a)) / 2) for a in np.linspace(1.02, tau - 1.02, 27)], [(.040, .016)] * 27, M('navy'), 8, Z)
    for n, c in EYES.items():      # goggles: a fat round frame
        d = V((c[0] * .38, -1, .02)).normalized(); m.lathe(V(c) - d * .055, d, [(0, .150), (.0, .188), (.035, .202), (.085, .200), (.105, .184), (.105, .160), (.05, .150)], M('ringa'), 24, cap=False)
    m.tube([(-.045, -.43, .965), (0, -.445, .975), (.045, -.43, .965)], .024, M('ringa'), 8)
    # where the hose starts, and a gold star on his chest under it
    m.lathe((0, HY + .055, HZ), -Y, [(0, .165), (.05, .165), (.075, .150), (.085, .115)], M('cream'), 20)
    for s in (-1, 1): m.ball((s * .285, -.335, .655), (.070, .024, .048), M('pink'), 12, 5, rz(s * 38))      # rosy cheeks
    # caster wheels in front
    for s in (-1, 1): m.lathe((s * .23 - .035, -.25, .075), X, [(0, .055), (.012, .075), (.058, .075), (.07, .055)], M('rubber'), 14); m.box((s * .23, -.25, .145), (.048, .05, .05), M('steel'), .014)
    # the socket of his tail
    m.lathe((0, .40, .42), Y, [(0, .085), (.045, .085), (.06, .06)], M('cream'), 14)
    out.append((m.build('trim'), B))
    m = kit.Mesh()      # his name on both sides, bent around him
    for s in (1, -1):
        LABELS.pop('name', None); lab = label('name', 'cream', (.44 * s, .02, .70), Y * s, Z, .46, .161, .4)
        rows = [[V((r * cos(a) * s, .02 + r * sin(a) * s, z)) for a in np.linspace(-.50, .50, 9)] for z, r in ((.775, .435), (.700, .459), (.620, .4685))]; m.sheet(rows, lab, .014, M('navy'))
    out.append((m.build('nameplate'), B))
    lab = label('gauge', 'cream', (0, .46, .69), -X, Z, .30, .30, .4); m = kit.Mesh(); m.lathe((0, .425, .69), V((0, 1, .12)), [(0, .165), (.028, .165), (.036, .150)], M('ringa'), 24); m.lathe((0, .425, .69), V((0, 1, .12)), [(.030, .148), (.037, .146), (.0371, 0)], lab, 24)
    out.append((m.build('gauge'), B)); return out


def ring():
    """The swim ring: teal and white, with a duck's worth of air in it."""
    n, k = 40, 12; R_, r = .505, .112; m = kit.Mesh(); base = len(m.v)
    for i in range(n):
        a = tau * i / n
        for j in range(k): b = tau * j / k; q = R_ + r * cos(b); m.v.append(V((q * sin(a), .02 - q * cos(a), .42 + r * .92 * sin(b))))
    for i in range(n):
        c = M('ringa' if (i // 4) % 2 else 'ringb')
        for j in range(k): p = lambda i_, j_: base + (i_ % n) * k + j_ % k; m.face((p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)), c)
    a = radians(140); p = V((R_ * sin(a), .02 - R_ * cos(a), .42 + r * .90)); m.lathe(p, Z, [(0, .030), (.035, .026), (.04, .036), (.06, .036), (.065, .02)], M('red'), 10)      # the plug
    return m.build('ring')


def hose():
    """Lying flat, straight ahead. Ribs all the way, then a trumpet that is dark inside."""
    m = kit.Mesh(); prof = []; ribs = 20; L = LONG * SEG
    for i in range(ribs): y = L * i / ribs; h = L / ribs; prof += [(y + h * .10, .088), (y + h * .30, .112), (y + h * .62, .112), (y + h * .85, .088)]
    m.lathe((0, HY, HZ), -Y, [(-.02, .088)] + prof + [(L, .088)], M('hose'), 14, cap=False); o = m.build('hose')
    m = kit.Mesh(); at = (0, HY - L, HZ)
    m.lathe(at, -Y, [(-.035, .095), (-.03, .124), (.03, .128), (.045, .112), (.10, .135), (.17, .195), (.215, .250), (.235, .262), (.250, .258), (.252, .240)], M('hot'), 26, cap=False)
    m.lathe(at, -Y, [(.252, .240), (.225, .222), (.17, .160), (.10, .100), (.02, .080), (.02, 0)], M('dark'), 26, cap=False)
    m.lathe(at, -Y, [(.200, .232), (.212, .268), (.240, .280), (.262, .270), (.266, .246), (.250, .236)], M('cream'), 26, cap=False)      # a soft lip
    return o, m.build('nozzle')


def wheels():
    out = {}
    for s, n in ((1, 'L'), (-1, 'R')):
        m = kit.Mesh(); c = V((s * .37, .16, .165)); m.lathe(c, X * s, [(-.03, .135), (-.015, .162), (.075, .162), (.095, .140), (.095, .10)], M('rubber'), 22); m.lathe(c, X * s, [(.09, .110), (.102, .104), (.106, .05), (.125, .042), (.125, 0)], M('yellow'), 18)
        for i in range(5): a = tau * i / 5; m.ball(c + V((s * .101, .075 * cos(a), .075 * sin(a))), (.010, .016, .016), M('ink'), 7, 4)
        out['wheel.' + n] = m.build('wheel' + n)
    return out


def cord():
    m = kit.Mesh(); m.tube([(0, .42 + .04 * i, .42) for i in range(13)], .026, M('ink'), 8); at = V((0, .90, .42))
    m.lathe(at, Y, [(-.02, .030), (.0, .058), (.06, .072), (.135, .072), (.15, .058)], M('hot'), 14)
    for s in (-1, 1): m.tube([at + V((s * .034, .14, 0)), at + V((s * .034, .235, 0))], [.015, .013], M('chrome'), 8)
    return m.build('cord')


def eyes():
    """The balls look with their bones, the lids close with theirs."""
    out = {}
    for n, c in EYES.items():
        m = kit.Mesh(); d = V((c[0] * .30, -1, .0)).normalized(); eye(m, c, ER, d, 'iris', .60); out['eye.' + n] = m.build('eye' + n)
        m = kit.Mesh(); lid(m, V(c), ER * 1.02, M('hotd'), 1.0, 0, 14); out['lid.' + n] = m.build('lid' + n)
    return out


def parts():
    """[(object, weights, how much paint it gets)] for the whole Dustin, not yet baked."""
    h, z = hose(); out = [(o, w, 1.15) for o, w in body()] + [(ring(), one('ring'), .9), (h, HOSEW, .8), (z, one('nozzle'), 1), (cord(), CORDW, .7)]
    out += [(o, one(b), .7) for b, o in wheels().items()] + [(o, one(b), 1.2 if b[0] == 'e' else .8) for b, o in eyes().items()]; return out
