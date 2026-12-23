"""The tumbleweed. Nobody ever asks what makes them roll. There's a gopher in it, and he thinks he's in a race."""
from kit import *

R = .95
NAME, FLOOR = 'Tumbleweed', -R
LINKS = (('Rest', 'Peek'), ('Peek', 'DashLoop'), ('Bump', 'RollLoop'))
STANDS = ()
TWIG = (('5e3a26', '8c5a34'), ('7a4c2c', 'b57c3f'), ('96632f', 'd9a452'), ('a8743a', 'eec272'))
FUR, FUR2, BELLY, DARK = 'a8642f', 'd6934c', 'f3cf93', '2b1a1c'
RED, WHITE, SCARF, SCARF2 = 'f0403a', 'fff6e6', '12b5ad', '0b7f86'

BONES = {
    'root': ((0, 0, 0), None),
    'ball': ((0, 0, 0), 'root'),
    'body': ((0, .02, -.42), 'root'),
    'head': ((0, -.04, -.06), 'body'),
    'jaw': ((0, -.15, .02), 'head'),
    'eye.L': ((.098, -.235, .165), 'head'), 'eye.R': ((-.098, -.235, .165), 'head'),
    'lid.L': ((.098, -.235, .165), 'head'), 'lid.R': ((-.098, -.235, .165), 'head'),
    'scarf1': ((.04, .14, -.06), 'body'), 'scarf2': ((.06, .34, -.05), 'scarf1'),
    'arm.L': ((.155, -.05, -.17), 'body'), 'fore.L': ((.255, -.12, -.27), 'arm.L'), 'hand.L': ((.235, -.27, -.25), 'fore.L'),
    'arm.R': ((-.155, -.05, -.17), 'body'), 'fore.R': ((-.255, -.12, -.27), 'arm.R'), 'hand.R': ((-.235, -.27, -.25), 'fore.R'),
    'thigh.L': ((.12, .02, -.46), 'body'), 'shin.L': ((.14, -.08, -.57), 'thigh.L'), 'foot.L': ((.14, .02, -.68), 'shin.L'),
    'thigh.R': ((-.12, .02, -.46), 'body'), 'shin.R': ((-.14, -.08, -.57), 'thigh.R'), 'foot.R': ((-.14, .02, -.68), 'shin.R'),
    'tail': ((0, .20, -.46), 'body'),
}


def ball(f):
    """Hoops around the X axis, so from the side you look right in, and a hatch on top."""
    rng = Random(21)
    many = (15, 12, 9, 6)[f.lod]
    thick = (.026, .030, .038, .052)[f.lod]
    hatch = lambda p: V((p.x, p.y, max(0, p.z))).normalized().z
    def push(p):
        """Twigs bend out of the way of the hatch."""
        h = (p.x ** 2 + p.y ** 2) ** .5
        if p.z > .3 and h < .36:
            k = .36 / max(h, .02)
            q = V((p.x * k, p.y * k, 0))
            return q + Z * sqrt(max(0, p.length ** 2 - q.length ** 2))
        return p
    for i in range(many):
        q = (i + .5) / many * 2 - 1
        x = .74 * q + rng.uniform(-.05, .05)
        r = sqrt(R * R - x * x) * rng.uniform(.93, 1.0)
        tilt = M.Rotation(rng.uniform(-.55, .55), 3, 'Y') @ M.Rotation(rng.uniform(-.55, .55), 3, 'Z')
        ph, a0, ripple, col = rng.uniform(0, tau), rng.uniform(0, tau), rng.uniform(.03, .07), rng.choice(TWIG)
        pts = []
        n = 12
        for j in range(n + 1):
            a = a0 + tau * j / n
            p = tilt @ V((x + ripple * sin(3 * a + ph), r * cos(a), r * sin(a)))
            p = p.normalized() * R * (.95 + ripple * .9 * sin(5 * a + ph))
            pts.append(push(p))
        f.tube(pts, thick * rng.uniform(.8, 1.25), lambda u, a, p, c=col, k=ph: mix(paint(c[0]), paint(c[1]), .5 + .5 * sin(u * 14 + k)), 'ball', 5, 20, X, caps=(0, 0))
    # twigs across, that tie the hoops together
    for i in range((16, 10, 5, 0)[f.lod]):
        a, x = rng.uniform(0, tau), rng.uniform(.35, .62)
        w = rng.uniform(.3, 1.1) * rng.choice((-1, 1))
        pts = [push(V((mix(-x, x, t) + .04 * sin(9 * t + i), cos(a + w * t), sin(a + w * t))).normalized() * R * (.90 + .06 * sin(pi * t))) for t in (0, .33, .66, 1)]
        f.tube(pts, [.012, thick * .85, thick * .85, .012], ramp(*rng.choice(TWIG)), 'ball', 4, 6, X, 2, caps=(0, 0))
    # loose ends that curl outwards, some with a dry little leaf
    for i in range((46, 26, 9, 0)[f.lod]):
        d = V((rng.gauss(0, .8), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if hatch(d) > .90 or abs(d.x) > .86:
            continue
        t = d.orthogonal().normalized()
        t = (t * rng.uniform(-1, 1) + d.cross(t) * rng.uniform(-1, 1)).normalized()
        l = rng.uniform(.16, .30)
        a = d * R * .92
        b, c = a + (d * .45 + t) * l * .6, a + (d * 1.0 + t * .9) * l
        f.tube([a - t * .08, b, c], [thick * .75, thick * .55, .004], ramp(*rng.choice(TWIG)), 'ball', 4, 3, d, 2, caps=(0, 0))
        if i % 2 == 0:
            f.feather(b, b + (d * .7 - t * .5) * .17, .045, ramp('8f7a3a', 'c9b45a', 'f0dd8c'), 'ball', d.cross(t), .16, .15, 4, 2, 1, start=.5)


def gopher(f):
    # ---- pear with a pale belly
    def coat(u, a, p):
        c = mix(paint(FUR), paint(FUR2), smooth(0, .5, u))
        return mix(c, paint(BELLY), smooth(.55, .9, -sin(a)))
    f.tube([(0, .03, -.60), (0, .04, -.48), (0, .02, -.30), (0, -.01, -.14), (0, -.04, -.03)], [(.13, .13), (.215, .205), (.205, .195), (.155, .15), (.12, .12)], coat, lambda u, p: chain(['body', 'head'], [0, 1.0], .4)(u), 14, 7, Y)
    f.tube([(0, .17, -.46), (0, .30, -.45), (0, .42, -.36), (0, .46, -.24)], [.045, .042, .038, .010], lambda u, a, p: paint(DARK) if u > .72 else paint(FUR), 'tail', 7, 6, X, 2)
    # ---- head: fat cheeks, two teeth
    f.ball((0, -.06, .115), (.205, .195, .185), lambda u, a, p: paint(FUR2), 'head', 14, 8)
    for s in (-1, 1):
        f.ball((s * .110, -.165, .040), (.105, .100, .088), ramp('e0a25a'), 'head', 10, 6, upto=2)
        f.eye((s * .098, -.235, .165), .078, 'eye.L' if s > 0 else 'eye.R', 'lid.L' if s > 0 else 'lid.R', ('3a2415', '7a4a22'), ramp(FUR, FUR2), V((s * .20, -1, 0)))
        f.ball((s * .205, .045, .060), (.045, .060, .055), FUR, 'head', 7, 5, upto=1)
    f.ball((0, -.225, .055), (.085, .075, .062), ramp('e0a25a'), 'head', 9, 6, upto=2)
    f.ball((0, -.295, .090), (.036, .028, .027), 'e8607a', 'head', 8, 5, upto=2, shine=.6)
    f.ball((0, -.185, .000), (.066, .070, .032), '6a2a2a', 'jaw', 8, 4, upto=1)
    f.ball((0, -.180, -.012), (.072, .074, .032), 'd99a55', 'jaw', 9, 4, upto=2)
    for s in (-1, 1):
        f.tube([(s * .022, -.268, .012), (s * .022, -.280, -.050)], [(.020, .011), (.019, .007)], 'fff7e0', 'head', 6, 2, Y, 1, .5)
    # ---- crash helmet with a white stripe and goggles pushed up. Number 1, he says
    f.ball((0, -.040, .185), (.232, .232, .205), RED, 'head', 16, 7, V((0, .16, 1)), 3, .75, span=(pi * .46, pi))
    rim = V((0, .16, 1)).normalized()
    q = Z.rotation_difference(rim)
    f.tube([V((0, -.040, .185)) + q @ V((0, -cos(a) * .233, sin(a) * .206)) for a in [pi * (.02 + .96 * i / 8) for i in range(9)]], [(.008, .054)] * 9, WHITE, 'head', 6, 10, X, 2, .7, caps=(0, 0))
    f.tube([V((0, -.040, .185)) + q @ V((cos(a) * .236, sin(a) * .236, .012)) for a in [tau * i / 18 for i in range(19)]], .019, DARK, 'head', 5, 18, rim, 2, .3, caps=(0, 0))
    for s in (-1, 1):
        f.tube([(s * .225, -.03, .19), (s * .195, -.05, .04), (s * .09, -.07, -.055), (0, -.08, -.075)], [(.010, .022)] * 4, DARK, 'head', 4, 6, Y, 1)
    # ---- scarf
    f.tube([(cos(a) * .150, -.025 + sin(a) * .150, -.075 - .02 * sin(a)) for a in [tau * i / 14 for i in range(15)]], .052, ramp(SCARF), 'body', 6, 14, Z, 3, caps=(0, 0))
    for k, (x, l) in enumerate(((.02, .40), (.09, .33))):
        f.tube([(x, .11, -.07), (x + .02, .11 + l * .45, -.05 - .02 * k), (x + .05 * (1 - 2 * k), .11 + l, -.07 - .03 * k)], [(.036, .014), (.052, .013), (.064, .011)], ramp(SCARF2, SCARF, '3fd6c8'), lambda u, p: chain(['scarf1', 'scarf2'], [0, .5], .8)(u), 6, 5, Z, 2 if k else 3, caps=(0, 2))
    # ---- arms and legs
    for s, n in ((1, 'L'), (-1, 'R')):
        P = lambda x, y, z: V((s * x, y, z))
        f.tube([P(.13, -.04, -.16), P(.20, -.075, -.215), P(.255, -.12, -.27), P(.25, -.20, -.265), P(.235, -.255, -.25)], [.055, .052, .047, .042, .036], ramp(FUR, FUR2), lambda u, p: chain(['body', 'arm.' + n, 'fore.' + n, 'hand.' + n], [0, .12, .52, .92], .5)(u), 8, 7, Z)
        f.ball(P(.233, -.285, -.248), (.044, .048, .042), WHITE, 'hand.' + n, 8, 5, upto=2)
        for i in range(3 if f.lod == 0 else 0):
            f.tube([P(.205 + .028 * i, -.305, -.225), P(.205 + .028 * i, -.345, -.225), P(.205 + .028 * i, -.355, -.258)], [.016, .016, .010], WHITE, 'hand.' + n, 5, 3, X, 0)
        f.tube([P(.11, .02, -.44), P(.135, -.06, -.55), P(.14, -.03, -.62), P(.14, .02, -.685)], [.095, .070, .046, .038], ramp(FUR2, FUR), lambda u, p: chain(['thigh.' + n, 'shin.' + n, 'foot.' + n], [0, .5, .92], .6)(u), 8, 6, Y)
        f.tube([P(.14, .06, -.700), P(.143, -.02, -.695), P(.150, -.13, -.702), P(.153, -.19, -.708)], [(.040, .030), (.056, .034), (.066, .024), (.040, .014)], ramp('8a5030', 'b87040'), 'foot.' + n, 8, 4, Z)


def poses(r):
    TURN = tau * R

    def lids(p, deg, other=None):
        p['lid.L'] = dict(r=(deg, 0, 0))
        p['lid.R'] = dict(r=(deg if other is None else other, 0, 0))

    def eyes(p, x=0, z=0, s=1.):
        for n in 'LR':
            p['eye.' + n] = dict(r=(x, 0, z), s=s)
            p.setdefault('lid.' + n, {})['s'] = s

    def legs(p, a, long, high, lean=0.):
        """Runs on the inside of the ball."""
        for k, (n, s) in enumerate((('L', 1), ('R', -1))):
            c, q = cos(a + pi * k), sin(a + pi * k)
            y = -.04 - long * c - lean
            z = -.685 + (.94 - sqrt(max(.01, .885 - y * y))) * .9 + high * max(0, q)
            r.leg(p, 'thigh.' + n, 'shin.' + n, 'foot.' + n, (s * .13, y, z), (-30 * c * long / .3 + 34 * max(0, q) * (c > -.2), 0, 0), -Y)

    def arms(p, l, rr):
        for n, s, t in (('L', 1, l), ('R', -1, rr)):
            r.leg(p, 'arm.' + n, 'fore.' + n, 'hand.' + n, (s * t[0], t[1], t[2]), (0, 0, 0), V((s, .6, -.5)))

    def run(p, a, speed):
        b = sin(2 * a)
        p['body'] = dict(r=(14 + 12 * speed, 0, 7 * sin(a)), t=(0, .05 * (1 - speed), .03 + .035 * sin(2 * a - .6)))
        p['head'] = dict(r=(-10 - 10 * speed - 3 * b, 0, -6 * sin(a)))
        p['jaw'] = dict(r=(8 + 14 * speed, 0, 0))
        p['tail'] = dict(r=(-14 + 18 * sin(2 * a - 1), 0, 14 * sin(a)))
        p['scarf1'] = dict(r=(10 + 14 * sin(2 * a - .8), 0, 9 * sin(a)))
        p['scarf2'] = dict(r=(26 * sin(2 * a - 1.9), 0, 12 * sin(a - .9)))
        legs(p, a, .24 + .05 * speed, .19)
        c = cos(a)
        arms(p, (.25, -.17 + .16 * c, -.24 + .05 * abs(c)), (.25, -.17 - .16 * c, -.24 + .05 * abs(c)))
        return p

    def roll(t, i):
        """One turn of the ball, four steps. 5.97 metres."""
        p = {}
        p['ball'] = dict(r=Q(X, tau * t))
        run(p, tau * t * 3, .15)
        lids(p, mix(-30, 60, pulse(t, .45, .56)))
        eyes(p, -2)
        return p

    def dash(t, i):
        p = {'ball': dict(r=Q(X, tau * t), s=(1, 1, 1))}
        run(p, tau * t * 3, 1.)
        lids(p, -58)
        eyes(p, -4, 0, 1.14 + .03 * wave(t, 4))
        return p

    def rest(t, i):
        """The ball rocks in the wind. He sits in it like in a hammock and catches his breath."""
        w = wave(t)
        p = {'ball': dict(r=Q(X, radians(7 * w)))}
        pant = wave(t, 8)
        nap = smooth(.25, .40, t) * smooth(.80, .74, t)
        wake = pulse(t, .74, .84)
        p['body'] = dict(r=(-24 + 5 * w - 2 * nap, 4 * w, 0), t=(0, .10, -.085 + .008 * pant), s=(1 + .02 * pant, 1 + .02 * pant, 1 - .01 * pant))
        p['head'] = dict(r=(18 + 16 * nap - 22 * wake + 2 * pant * (1 - nap), 9 * nap, 14 * wave(t, 2) * (1 - nap)))
        p['jaw'] = dict(r=(14 + 5 * pant, 0, 0))
        lids(p, mix(-14, 60, max(nap, pulse(t, .10, .13), pulse(t, .92, .95))))
        eyes(p, 3)
        p['tail'] = dict(r=(6 * w, 0, 10 * wave(t, 2)))
        p['scarf1'] = dict(r=(-38, 0, 0))
        p['scarf2'] = dict(r=(-24 + 6 * w, 0, 0))
        for n, s in (('L', 1), ('R', -1)):
            r.leg(p, 'thigh.' + n, 'shin.' + n, 'foot.' + n, (s * .19, -.34, -.655), (-42 + 6 * wave(t, 4, .25 * s), 0, s * 14), V((s * .5, 0, 1)))
        arms(p, (.24, -.14, -.42), (.24, -.14, -.42))
        return p

    def peek(t, i):
        """Pops out of the top, sees the car, and is suddenly in a great hurry. Ends where Dash starts."""
        up = keys(i, (0, 0), (4, -.08), (10, 1.06), (13, 1), (30, 1), (35, 0))
        if i <= 30:
            a, k = rest(0, 0), smooth(0, 6, i)
        else:
            a, k = dash(0, 0), smooth(40, 34, i)
        p = {'ball': dict(r=Q(X, radians(-6 * pulse(i, 2, 14) + 9 * pulse(i, 28, 42))))}
        see = smooth(15, 18, i)
        look = keys(i, (10, 0), (13, -38), (16, -38), (19, 0))
        p['body'] = dict(r=(0, 0, 0), t=(0, .02, .83 * up + .02 * abs(sin(i * 1.4)) * see))
        p['head'] = dict(r=(-4 - 10 * see, 0, look))
        p['jaw'] = dict(r=(6 + 34 * see, 0, 0))
        lids(p, mix(-14, -62, see))
        eyes(p, 0, look * .3, 1 + .34 * see)
        p['scarf1'] = dict(r=(-60 * clamp(up), 0, 0))
        p['scarf2'] = dict(r=(-20, 0, 0))
        r.leg(p, 'thigh.L', 'shin.L', 'foot.L', V((.13, .04, -.70 + .80 * up)), (30, 0, 0), -Y)
        r.leg(p, 'thigh.R', 'shin.R', 'foot.R', V((-.13, .04, -.70 + .80 * up)), (30, 0, 0), -Y)
        h = .74 * up
        arms(p, (.27, -.22, -.18 + h), (.27, -.22, -.18 + h))  # paws on the edge
        return r.blend(a, p, k)

    def bump(t, i):
        """The car hit the ball. It squashes and springs, he goes round inside, and staggers on. Ends where Roll starts."""
        ring = 2.718 ** (-i / 9)
        q = -.26 * ring * cos(i * .75)
        p = {'ball': dict(r=Q(X, 0), s=(1 - q * .5, 1 - q * .5, 1 + q))}
        spin = 720 * (1 - (1 - smooth(0, 30, i)) ** 1.4)
        inside = {}
        inside['body'] = dict(r=Q(X, radians(-spin)), t=V((0, -.02, .42)) + (Q(X, radians(-spin)) @ V((0, 0, -.36))))
        inside['head'] = dict(r=(18 * sin(i * .8), 14 * sin(i * .55), 0))
        inside['jaw'] = dict(r=(30, 0, 0))
        lids(inside, -40, 10)
        for n, s in (('L', 1), ('R', -1)):  # eyes go round, each its own way
            inside['eye.' + n] = dict(r=(26 * sin(i * .7), 0, s * 26 * cos(i * .7)), s=1.22)
            inside['lid.' + n]['s'] = 1.22
            inside['arm.' + n] = dict(r=(0, -s * (50 + 25 * sin(i * .9 + s)), 0))
            inside['thigh.' + n] = dict(r=(-40 + 30 * sin(i * .8 + s), 0, s * 14))
        inside['scarf1'] = dict(r=(30 * sin(i * .6), 0, 0))
        inside['scarf2'] = dict(r=(40 * sin(i * .6 - 1), 0, 0))
        p.update(inside)
        end = roll(0, 0)
        a = r.blend(end, p, smooth(0, 3, i)) if i < 4 else p
        return a if i < 30 else r.blend(p, end, smooth(30, 42, i))

    turn = round(TURN, 2)
    r.clip('Rest', 180, rest, 'The ball rocks in the wind, the gopher pants and dozes off', True)
    r.clip('Peek', 42, peek, 'Pops out of the top, sees the car, dives back in. Starts at Rest, ends where DashLoop starts', False)
    r.clip('DashLoop', 18, dash, 'Runs for his life. One turn', True, metres=turn)
    r.clip('RollLoop', 30, roll, 'Just out for a run. One turn', True, metres=turn)
    r.clip('Bump', 42, bump, 'The car hit it: the ball squashes and springs, he goes round inside. Ends where RollLoop starts', False)


def build(scene, mat):
    rig = Rig(NAME, BONES, scene)
    levels(scene, rig, mat, NAME, ball, dict(depth=.45, reach=.22))
    levels(scene, rig, mat, 'Gopher', gopher, dict(reach=.22))
    poses(rig)
    return rig
