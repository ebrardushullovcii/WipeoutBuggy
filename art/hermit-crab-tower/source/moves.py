"""All of Sublet's moves. Every moment is worked out as numbers for the joints, then written as position, rotation and scale of each part inside its parent, so the game just sets them.
Used by save.py (writes moves.json) and by the pictures. Needs the parts that build.py made."""
from math import cos, exp, pi, radians, sin, tau

from joints import *
from mathutils import Euler, Matrix, Quaternion

FPS = 20                                                        # keys a second in moves.json, twice as many in these:
QUICK = ('run', 'slam', 'sit', 'ship', 'knocked_out', 'revive')
P, REST, CLAW = {}, {}, {}
STRIDE = 1.5                                                    # a foot lands this far in front of its place and lifts as far behind it
METRES = 4 * STRIDE                                             # so one round of `walk` and of `run` is this long
ROLL = 2 * pi * WHEEL_R                                         # one round of `drive`
LEG_MODES = ('legs', 'hotel', 'parcel')
ALL = LEG_MODES + ('van',)
UP, FRONT = V((0, 0, 1)), V((0, -1, 0))


def setup(parts, claw_frames=None):
    P.clear()
    P.update(parts)
    for n, o in P.items(): REST[n] = (o.location.copy(),)
    CLAW.update({'L': (V((-.10, -.16, 1)), V((-.10, -1, -.1))), 'R': (V((.06, -.42, 1)), V((.12, -1, .1)))})


def settle(parts, house):
    """What stays the same for a house, whatever he does."""
    parts['P2_Chimney'].location = CHIMNEY[house] - HOUSE
    p, s = SHUTTER[house]
    parts['HC_KO_Shutter'].location, parts['HC_KO_Shutter'].scale = V(p) + V((0, 0, .35)) - HOUSE, s


def rot(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_quaternion()


def key(t, *k):
    """Smooth way through (time, value) pairs. Values may be numbers or tuples."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            return x + (y - x) * u if not isinstance(x, tuple) else tuple(p + (q - p) * u for p, q in zip(x, y))
    return k[-1][1]


def fast(t, a, b, x, y, p=2.4):
    """From x to y, faster and faster: a fall."""
    u = max(0, min(1, (t - a) / (b - a)))
    return x + (y - x) * u ** p


def bump(t, a, b): return sin(pi * (t - a) / (b - a)) if a < t < b else 0.


def base(mode):
    """How he stands."""
    lift = PARCEL_LIFT if mode == 'parcel' else .30
    sp = SPREAD.get(mode, 0)
    return dict(z=lift, x=0, y=0, turn=(0, 0, 0), feet={l: (*STAND[l], 0) for l in LEGS}, body=1., slip=(0, 0, 0), puff=1., house=(0, 0, 0), squash=1., hop=0., stalk={'L': (0, sp, 0), 'R': (0, -sp, 0)}, look=(0, 0), look2=None, lid=(.0, .0), brow=(0, 0),
                mouth='grin', cheek=1., arm={'L': (0, 0, 0), 'R': (0, 0, 0)}, claw={'L': (0, 0, 0), 'R': (0, 0, 0)}, grip={'L': 0, 'R': 0}, tie=0, cloth=0., board=1., shut=0., roll=0., drill=1., spin=0., door=0., tape=0., strap=0., ring=0., keys=0., chute=1.,
                pots=(1., 1.), lob={'L': (0, 0, 0), 'R': (0, 0, 0)}, load=(0, 0), crane=0.)


def fold(mode): return {l: (FOLD[l].x * (1.28 if mode == 'parcel' else 1), FOLD[l].y, 0, 0) for l in LEGS}


def home_pose(S, mode, k=1.):
    """k = 1: down on the square, 0: standing."""
    S['z'] += (HOME_DROP - S['z']) * k
    if mode != 'van':
        f = fold(mode)
        S['feet'] = {l: tuple(a + (b - a) * k for a, b in zip(S['feet'][l], f[l])) for l in LEGS}
    a = S['arm']['L']
    S['arm']['L'] = (a[0] - .55 * k, a[1] + .35 * k, a[2] + .55 * k)
    S['keys'] -= 27 * k                                          # they lie on the ground
    return S


# ---- the moves --------------------------------------------------------------------------------------------------------------------------------------------
def blink(t, at): return max(0, 1 - abs(t - at) / .09)


def home(t, mode):
    S = home_pose(base(mode), mode)
    b = sin(tau * t / 4)
    S['z'] += .07 * b
    S['squash'] = 1 + .006 * b
    rub = key(t, (0, 0), (.5, 1), (2.5, 1), (3.0, 0), (4, 0))     # polishes, then looks at himself in it
    a = tau * 2 * t
    S['arm']['R'] = key(t, (0, (.75, .55, .55)), (.5, (.92, .72, .42)), (2.5, (.92, .72, .42)), (3.0, (.35, .30, .15)), (3.6, (.35, .30, .15)), (4, (.75, .55, .55)))
    S['arm']['R'] = tuple(p + q for p, q in zip(S['arm']['R'], (.20 * cos(a) * rub, 0, .20 * sin(a) * rub)))
    S['claw']['R'] = (-8 + 10 * sin(a) * rub, 46, 0)
    S['cloth'], S['board'] = 1., 0.
    S['look'] = key(t, (0, (-26, -24)), (3.0, (-26, -24)), (3.3, (-30, -20)), (3.8, (-22, -24)), (4, (-26, -24)))
    S['stalk'] = {'L': (S['stalk']['L'][0] + 3, S['stalk']['L'][1] - 9, 0), 'R': (S['stalk']['R'][0] + 1, S['stalk']['R'][1] - 6, 0)}
    S['lid'] = (max(.10, blink(t, 2.75), blink(t, 3.65)),) * 2
    S['claw']['L'] = (0, 0, 3 * b)
    S['grip']['L'] = 7 * max(0, sin(tau * t / 2))
    S['tie'] = 3 * b
    S['load'] = (3 * b, 0)
    return S


def rise(t, mode):
    k = key(t, (0, 1), (.18, 1.06), (.95, -.05), (1.15, .025), (1.5, 0))
    S = home_pose(base(mode), mode, k)
    if mode != 'van':
        for n, l in enumerate(('L1', 'R2', 'L3', 'R1', 'L2', 'R3')):     # first three feet step out, then the others
            a = .15 + (.30 if n > 2 else 0)
            u = key(t, (a, 1), (a + .34, 0))
            f, g = fold(mode)[l], (*STAND[l], 0)
            S['feet'][l] = tuple(q + (p - q) * u for p, q in zip(f, g))[:2] + (.75 * bump(t, a, a + .34), -14 * bump(t, a, a + .34))
    S['look'] = key(t, (0, (-26, -24)), (.25, (0, 14)), (1.0, (0, -4)), (1.5, (0, 0)))
    S['lid'] = (key(t, (0, .1), (.2, -.12), (1.2, -.1), (1.5, 0)),) * 2
    S['brow'] = (key(t, (0, 0), (.25, .22), (1.1, .16), (1.5, 0)), 0)
    S['squash'] = key(t, (0, 1), (.2, .96), (.8, 1.045), (1.1, .985), (1.5, 1))
    S['tie'] = key(t, (0, 0), (.4, -16), (.9, 20), (1.2, -8), (1.5, 0))
    S['turn'] = (key(t, (0, 0), (.35, -3), (.9, 2), (1.5, 0)), 0, 0)
    d = home(0, mode)
    q = key(t, (0, 1), (.4, 0))
    S['arm']['R'] = tuple(a * q for a in d['arm']['R'])
    S['claw']['R'] = tuple(a * q for a in d['claw']['R'])
    S['cloth'], S['board'] = max(0, key(t, (0, 1), (.2, 0))), key(t, (.2, 0), (.42, 1.1), (.55, 1))
    sp = SPREAD.get(mode, 0)
    S['stalk'] = {'L': (3 * q, sp - 9 * q, 0), 'R': (1 * q, -sp - 6 * q, 0)}
    return S


def settle_down(t, mode): return rise(1.5 - t, mode)


def gait(t, T, mode, stride=STRIDE, lift=1.25, bob=.16, sway=2.0):
    """Six legs: three on the ground, three in the air, all the time."""
    S = base(mode)
    ph = t / T
    for l in LEGS:
        u = (ph + (0 if l in ('L1', 'R2', 'L3') else .5)) % 1
        x, y, _ = STAND[l]
        if u < .5: dy, z, p = -stride + 2 * stride * u / .5, 0, 0
        else:
            q = (u - .5) / .5
            dy, z = stride - 2 * stride * (q * q * (3 - 2 * q)), lift * sin(pi * q) ** .8
            p = key(q, (0, 0), (.25, 34), (.7, -16), (1, 0))
        S['feet'][l] = (x, y + dy, z, p)
    S['z'] += bob * -cos(2 * tau * ph) * .5
    S['turn'] = (1.2 * sin(2 * tau * ph + .6), sway * sin(tau * ph), 1.2 * cos(tau * ph))
    S['house'] = (1.4 * sin(2 * tau * ph - .5), -sway * 1.1 * sin(tau * ph - .7), 0)
    S['squash'] = 1 + .012 * cos(2 * tau * ph - 1)
    S['stalk'] = {n: (a[0] + 4 * sin(2 * tau * ph - (.3 if n == 'L' else .8)), a[1] - 3 * sin(tau * ph - .8), 0) for n, a in S['stalk'].items()}
    S['claw'] = {'L': (4 * sin(2 * tau * ph - .4), 5 * sin(tau * ph - .5), 0), 'R': (5 * sin(2 * tau * ph - .9), 4 * sin(tau * ph - .2), 0)}
    S['arm'] = {'L': (0, .12 * sin(tau * ph), .14 * sin(2 * tau * ph - .3)), 'R': (0, -.10 * sin(tau * ph), .10 * sin(2 * tau * ph - .8))}
    S['tie'] = 13 * sin(2 * tau * ph - 1.1)
    S['ring'], S['keys'] = 10 * sin(2 * tau * ph - 1.4), 9 * sin(2 * tau * ph - 1.0)
    S['load'] = (8 * sin(tau * ph - 1), 6 * cos(2 * tau * ph))
    S['lob'] = {'L': (5 * sin(2 * tau * ph), 4 * sin(tau * ph), 0), 'R': (5 * sin(2 * tau * ph + 1), 4 * sin(tau * ph + 1), 0)}
    S['lid'] = (blink(t, T * .62),) * 2 if T > 1 else (0, 0)
    return S


def walk(t, mode): return gait(t, 1.2, mode)


def run(t, mode):
    S = gait(t, .6, mode, lift=1.6, bob=.26, sway=2.4)
    S['turn'] = (S['turn'][0] - 3, *S['turn'][1:])
    S['stalk'] = {n: (a[0] - 14, a[1], 0) for n, a in S['stalk'].items()}
    S['lid'], S['brow'] = (-.1, -.1), (-.02, 9)
    return S


def eyes_on_car(S, t, T):
    """Both eyes bend down over his own face to see who drives under him."""
    sp = 2 * sin(tau * t / T)
    S['stalk'] = {'L': (31 + sp, S['stalk']['L'][1] * .6 + 5, 0), 'R': (31 - sp, S['stalk']['R'][1] * .6 - 5, 0)}
    S['look'] = (0, -52)
    S['lid'], S['brow'] = (-.16, -.16), (.20, -6)
    S['arm']['R'] = (-.35, .1, .2)
    return S


def follow(t, mode): return eyes_on_car(gait(t, 1.2, mode), t, 1.2)


def drive(t, mode, T=1.):
    S = base('van')
    ph = t / T
    S['roll'] = 360 * ph
    S['z'] += .06 * sin(2 * tau * ph) + .03 * sin(3 * tau * ph)
    S['turn'] = (1.0 * sin(2 * tau * ph + 1), 1.6 * sin(tau * ph), 0)
    S['stalk'] = {'L': (-9 + 5 * sin(2 * tau * ph), 3 * sin(tau * ph), 0), 'R': (-9 + 5 * sin(2 * tau * ph - .6), 3 * sin(tau * ph + .4), 0)}
    S['claw'] = {'L': (-10 + 5 * sin(2 * tau * ph - .4), 6 * sin(tau * ph), 0), 'R': (5 * sin(2 * tau * ph - .9), 0, 0)}
    S['tie'], S['ring'], S['keys'] = 26 + 9 * sin(2 * tau * ph), 9 * sin(2 * tau * ph), -14 + 7 * sin(2 * tau * ph - .6)
    S['lid'], S['brow'] = (-.08, -.08), (.12, 0)
    S['mouth'] = 'wow'
    return S


def follow_van(t, mode): return eyes_on_car(drive(t, mode), t, 1.)


def idle(t, mode):
    """Between two crowds: looks around for something better, crosses one off the list, and holds his breath because the house is so small."""
    S = base(mode)
    b = sin(tau * t / 4)
    S['z'] += .08 * b
    S['look'] = key(t, (0, (0, 0)), (.3, (-34, 6)), (.9, (-34, 6)), (1.15, (34, 8)), (1.7, (34, 8)), (1.95, (-30, -30)), (2.5, (-30, -30)), (2.75, (0, 4)), (4, (0, 0)))
    w = key(t, (0, 0), (.35, 1), (.9, 1), (1.25, -1), (1.7, -1), (2.0, .6), (2.5, .6), (2.8, 0), (4, 0))
    sp = SPREAD.get(mode, 0)
    S['stalk'] = {'L': (0, sp - 9 * w, 0), 'R': (0, -sp - 9 * w, 0)}
    S['turn'] = (0, 1.0 * w, -3 * w)
    puff = key(t, (2.7, 0), (3.0, 1), (3.55, 1), (3.72, -.15), (4, 0))
    S['cheek'], S['squash'] = 1 + .55 * puff + .03 * puff * sin(t * 50), 1 + .035 * puff
    S['mouth'] = 'breath' if 2.85 < t < 3.6 else 'wow' if 3.6 <= t < 3.85 else 'grin'
    S['lid'] = (max(blink(t, 1.02), blink(t, 1.83), -.18 * puff),) * 2
    S['brow'] = (.22 * puff + .10 * abs(w), 0)
    S['claw']['R'] = (0, 0, 10 * key(t, (1.8, 0), (2.0, 1), (2.5, 1), (2.8, 0)))
    S['arm']['R'] = (0, 0, .35 * key(t, (1.8, 0), (2.0, 1), (2.5, 1), (2.8, 0)))
    S['grip']['L'] = 12 * (bump(t, .5, .7) + bump(t, .72, .92))
    S['tie'], S['load'] = 3 * b, (3 * b, 0)
    return S


def slam(t, mode):
    """The huge claw comes down flat in front of him. Hits at 0.42 s."""
    S = base(mode)
    up = key(t, (0, 0), (.26, 1), (.30, 1))
    dn = fast(t, .30, .42, 0, 1, 2.0)
    back = key(t, (.62, 0), (1.0, 1))
    a, d = up * (1 - dn), dn * (1 - back)
    S['turn'] = (-9 * a + (12 if mode != 'van' else 9) * d, 0, -7 * a + 10 * d)
    S['z'] += .35 * a - (1.0 if mode != 'van' else .9) * d
    S['y'] = .5 * a - 1.0 * d
    S['arm']['L'] = (-.7 * a - 1.5 * d, 1.0 * a - 1.05 * d, 1.5 * a - {'van': 3.80, 'parcel': 3.75}.get(mode, 3.30) * d)
    S['claw']['L'] = (-34 * a + 86 * d, 0, 6 * a - 24 * d)
    S['grip']['L'] = 22 * a - 6 * d
    S['mouth'] = 'wow' if .1 < t < .75 else 'grin'
    S['lid'], S['brow'] = (-.15 * a + .22 * d * (t > .42),) * 2, (.16 * a, 12 * d)
    S['look'] = (10 * d, -28 * d)
    shake = exp(-9 * max(0, t - .42)) * sin(60 * (t - .42)) * (t > .42)
    S['house'] = (5 * a - 7 * d + 2.5 * shake, 0, 0)
    S['squash'] = 1 + .03 * a - .05 * d + .03 * shake
    S['stalk'] = {n: (q[0] - 12 * a + 14 * d + 9 * shake, q[1], 0) for n, q in S['stalk'].items()}
    S['tie'], S['ring'], S['keys'] = -20 * a + 25 * d, 40 * a + 68 * d + 8 * shake, 25 * a - 53 * d - 6 * abs(shake)
    S['arm']['R'] = (-.5 * a, 0, .4 * a + .3 * d)
    S['load'] = (18 * a - 20 * d, 0)
    return S


def sit(t, mode):
    """He jumps, tucks in his legs and lands on them with the whole house. Hits at 0.72 s."""
    S = base(mode)
    crouch = key(t, (0, 0), (.24, 1), (.36, 0))
    air = max(0, 1 - ((t - .50) / .22) ** 2) if .28 < t < .72 else 0
    down = 1 - key(t, (1.0, 0), (1.32, 1.04), (1.4, 1)) if t >= .72 else key(t, (.50, 0), (.72, 1))
    S['z'] += -1.2 * crouch + 2.7 * air - 4.35 * down * (1 if mode != 'van' else .80)
    if mode != 'van':
        for l in LEGS:
            x, y, _ = STAND[l]
            s = SIDE[l[0]]
            S['feet'][l] = (x + s * (1.75 if l[1] != '2' else .85) * down, y * (1 + .16 * down), 2.7 * air, -10 * air)
    hit = exp(-7 * (t - .72)) * cos(26 * (t - .72)) if t >= .72 else 0
    S['squash'] = 1 - .05 * crouch + .05 * air - .13 * hit
    S['hop'] = .25 * max(0, bump(t, .74, .95))
    S['lid'] = (key(t, (0, 0), (.24, .25), (.4, -.18), (.70, -.18), (.74, .55), (.95, .1), (1.4, 0)),) * 2
    S['brow'] = (key(t, (.2, 0), (.45, .28), (.72, .28), (.8, 0)), 0)
    S['mouth'] = 'breath' if .10 < t < .72 else 'wow' if .72 <= t < .95 else 'grin'
    S['cheek'] = key(t, (0, 1), (.25, 1.5), (.70, 1.5), (.78, .9), (1.0, 1))
    S['stalk'] = {n: (q[0] + 6 * crouch - 6 * air + 16 * hit, q[1] - (10 if n == 'R' else -10) * hit, 0) for n, q in S['stalk'].items()}
    for n in 'LR': S['arm'][n] = (0, 0, -.4 * crouch + .9 * air + .9 * down)
    S['claw']['L'], S['claw']['R'] = (0, 16 * air + 10 * down, 0), (0, -22 * air - 10 * down, 0)
    S['tie'], S['keys'], S['ring'] = -40 * air + 20 * hit - 60 * down, -20 * air + 8 * hit - 29 * down, 40 * air - 25 * hit
    S['load'] = (25 * hit, 12 * hit)
    S['lob'] = {'L': (18 * hit, 0, 0), 'R': (18 * hit, 0, 0)}
    return S


def ship(t, mode):
    """Tape, drill, gone. Under the ground at 1.5 s: that's when the game moves him. Bursts out at 1.9 s."""
    S = base(mode)
    S['strap'] = key(t, (.05, 0), (.22, 1.25), (.32, 1)) if t < 2.6 else key(t, (2.6, 1), (2.75, 0))
    S['tape'] = key(t, (.28, 0), (.38, 1.2), (.46, 1)) if t < 2.35 else key(t, (2.35, 1), (2.5, 0))
    S['mouth'] = 'wow' if t < .34 or t > 2.42 else 'breath'
    if t > 2.8: S['mouth'] = 'grin'
    crouch = key(t, (.40, 0), (.60, 1))
    S['drill'] = key(t, (.42, 1), (.62, 5.0), (1.5, 5.0), (1.9, 5.0), (2.3, 5.0), (2.75, 1))
    S['spin'] = -360 * 4 * max(0, t - .45) if t < 2.6 else -360 * 4 * 2.15 - 0
    if t < 1.5:
        sink = fast(t, .70, 1.5, 0, 1, 1.5)
        S['z'] += .6 * bump(t, .40, .72) - 25.5 * sink
        S['turn'] = (0, 1.5 * sin(t * 44) * crouch, 540 * sink)
    elif t < 1.9: S['z'] += -25.5 + (t - 1.5) * 3
    else:
        z = key(t, (1.9, -24.3), (2.12, 0), (2.28, 3.4), (2.40, 3.0))
        if t < 2.12: z = -24.3 + 24.3 * ((t - 1.9) / .22)
        if t > 2.34: z = fast(t, 2.34, 2.58, 3.3, 0, 2)
        S['z'] += z - 1.1 * bump(t, 2.58, 2.86)
        S['turn'] = (0, 0, 360 * key(t, (1.9, -.5), (2.55, 0)))
    if t < 1.55 or 1.55 <= t < 2.58:                                # legs pulled in tight against the box while he is in the air or in the ground
        k = key(t, (.55, 0), (.75, 1)) if t < 1.9 else key(t, (2.30, 1), (2.56, 0))
        for l in LEGS:
            x, y, _ = STAND[l]
            s = SIDE[l[0]]
            zz = S['z'] - PARCEL_LIFT
            free = (x + s * .9, y * .9, zz + 2.6, 30)
            ground = (x, y, max(0, zz) if t > 1.9 else 0, 0)
            S['feet'][l] = tuple(a + (b - a) * k for a, b in zip(ground, free))
    S['lid'] = (key(t, (0, 0), (.1, -.2), (.40, -.2), (.62, .9), (1.5, .95), (2.0, .9), (2.2, -.2), (2.7, -.1), (3, 0)),) * 2
    S['brow'] = (.25 if t < .4 else .25 * bump(t, 2.0, 2.9), 0)
    S['cheek'] = 1 + .45 * key(t, (.34, 0), (.45, 1), (2.3, 1), (2.45, 0))
    a = key(t, (.40, 0), (.70, 1), (2.0, 1), (2.45, 0))
    S['arm']['L'], S['arm']['R'] = (-1.6 * a, .9 * a, 1.0 * a), (1.2 * a, .7 * a, .9 * a)
    S['claw']['L'], S['claw']['R'] = (0, -10 * a, 0), (0, 8 * a, 0)
    S['stalk'] = {n: (q[0] + 4 * bump(t, 2.5, 2.9), q[1] - (6 if n == 'L' else -6) * a, 0) for n, q in S['stalk'].items()}
    S['squash'] = 1 + .05 * bump(t, .45, .8) + .07 * bump(t, 1.95, 2.3) - .08 * bump(t, 2.56, 2.8)
    S['keys'], S['tie'] = 20 * sin(t * 20) * bump(t, 1.9, 3.0), 30 * bump(t, 2.0, 3.0) * sin(t * 14)
    S['board'] = key(t, (.40, 1), (.6, 0), (2.6, 0), (2.85, 1))
    return S


DROP = {'legs': -6.84, 'hotel': -6.84, 'van': HOME_DROP - .90, 'parcel': -4.95 - PARCEL_LIFT}


def knocked_out(t, mode):
    """He slips into the house, the house drops, the shutter falls. Shut at 0.9 s."""
    S = base(mode)
    gasp = key(t, (0, 0), (.14, 1), (.30, 0))
    k = key(t, (.22, 0), (.52, 1))
    S['body'] = 1 + .05 * gasp - .68 * k if t < .52 else .32
    S['slip'] = (0, 1.25 * k, 2.35 * k)
    f = fast(t, .34, .62, 0, 1, 2)
    b = .55 * bump(t, .62, .80) + .15 * bump(t, .80, .92)
    S['z'] += .30 * gasp + DROP[mode] * f + b
    S['turn'] = (0, key(t, (.34, 0), (.62, -2), (.72, 3.5), (.86, -1.5), (1.0, 1.0), (1.2, 1.5)), 0)
    S['squash'] = 1 + .04 * gasp - .12 * bump(t, .61, .76)
    S['shut'] = fast(t, .70, .90, 0, 1, 2) - .06 * bump(t, .90, 1.0)
    S['mouth'], S['lid'], S['brow'] = 'wow', (-.2, -.2), (.3, 0)
    if mode != 'van':
        for l in LEGS:
            x, y, _ = STAND[l]
            c = V((0, 1.35, 0))
            u = 1 - .72 * k
            z = S['z'] - base(mode)['z'] + 4.3 * k
            S['feet'][l] = (x * u, y * u + c.y * k, max(0, z) * min(1, 5 * k), 0)
    S['board'], S['drill'] = 1., 1 - .9 * f
    S['keys'], S['load'] = 30 * gasp, (20 * bump(t, .5, 1.2), 0)
    S['lob'] = {'L': (22 * bump(t, .55, .9) + 20 * key(t, (.6, 0), (1.1, 1)), 0, 0), 'R': (22 * bump(t, .55, .9) + 20 * key(t, (.6, 0), (1.1, 1)), 0, 0)}
    return S


def revive(t, mode): return knocked_out(max(0, 1.2 - t * .8), mode)


def check_in(t, mode):
    """Grand Hotel: the door spins, the house swallows, and the laundry chute lets them go. In from 0.5 s, out from 3.5 s."""
    S = home_pose(base(mode), mode, key(t, (0, 0), (.45, 1.12), (3.9, 1.12), (4.5, 0)))
    S['door'] = -360 * 5 * key(t, (.25, 0), (1.6, .8), (2.2, 1))
    gulp = sum(bump(t, .6 + .3 * k, .85 + .3 * k) for k in range(5))
    S['squash'] = 1 - .02 * gulp + .035 * key(t, (1.8, 0), (2.4, 1), (3.3, 1), (3.5, 0)) + .01 * sin(t * 40) * key(t, (2.4, 0), (3.2, 1), (3.5, 0))
    S['chute'] = 1 + .30 * bump(t, 3.38, 3.62) + .22 * bump(t, 3.62, 3.86)
    S['look'] = key(t, (0, (0, 0)), (.5, (0, -30)), (1.8, (0, -30)), (2.4, (0, 34)), (3.6, (-30, 34)), (4.2, (0, 0)))
    S['mouth'] = 'breath' if 1.9 < t < 3.45 else 'grin'
    S['cheek'] = 1 + .5 * key(t, (1.9, 0), (2.3, 1), (3.4, 1), (3.5, 0))
    S['lid'] = (blink(t, 1.7) - .1,) * 2
    S['brow'] = (.2 * key(t, (.3, 0), (.6, 1), (3.6, 1), (4.2, 0)), 0)
    S['arm']['R'] = (.4 * bump(t, .3, 1.9), 0, .5 * bump(t, .3, 1.9))
    return S


def throw_pot(n):
    """One neighbour throws. The pot leaves at 0.40 s, the next one is there at 0.85 s."""
    def f(t, mode):
        S = {}
        a = key(t, (0, 0), (.26, 26), (.40, -34), (.60, -20), (1.0, 0))
        S['lob'] = {n: (-a, 0, key(t, (0, 0), (.3, 12), (.45, -10), (1, 0)))}
        p = 1. if t < .40 else 0. if t < .80 else key(t, (.80, 0), (.92, 1.15), (1.0, 1))
        S['pots'] = (p, None) if n == 'L' else (None, p)
        return S
    return f


TABLE = {
    'home': dict(f=home, seconds=4., loop=True, modes=ALL, what='On his square, legs folded. Polishes the doorbell and admires himself in it'),
    'rise': dict(f=rise, seconds=1.5, modes=ALL, what='Stands up, three feet first, then the other three'),
    'settle': dict(f=settle_down, seconds=1.5, modes=ALL, what='Sits down on his square again'),
    'idle': dict(f=idle, seconds=4., loop=True, modes=ALL, what='Standing: looks for something better, checks his list and holds his breath'),
    'walk': dict(f=walk, seconds=1.2, loop=True, modes=LEG_MODES, metres=METRES, what='Three feet on the ground all the time'),
    'run': dict(f=run, seconds=.6, loop=True, modes=LEG_MODES, metres=METRES, what='The same steps at double speed, higher and leaning forward'),
    'follow': dict(f=follow, seconds=1.2, loop=True, modes=LEG_MODES, metres=METRES, what='The walk with both eyes bent down to the car under him'),
    'drive': dict(f=drive, seconds=1., loop=True, modes=('van',), metres=ROLL, what='The camper van rolls, he shouts'),
    'follow_drive': dict(f=follow_van, seconds=1., loop=True, modes=('van',), metres=ROLL, what='The same with both eyes on the car'),
    'slam': dict(f=slam, seconds=1., modes=ALL, events={'hit': .42}, what='The huge claw comes down flat'),
    'sit': dict(f=sit, seconds=1.4, modes=ALL, events={'jump': .28, 'hit': .72}, what='Jumps, tucks in his legs and lands with the whole house'),
    'ship': dict(f=ship, seconds=3., modes=('parcel',), events={'tape': .30, 'drill': .70, 'under': 1.5, 'burst': 2.0, 'land': 2.58}, what='Tape over the mouth, drills himself in, bursts out somewhere else'),
    'check_in': dict(f=check_in, seconds=4.5, modes=('hotel',), events={'in': .5, 'full': 2.0, 'out': 3.5}, what='Sits down, the revolving door spins, the laundry chute spits them out'),
    'throw_pot_L': dict(f=throw_pot('L'), seconds=1., modes=('legs',), layer=True, events={'throw': .40, 'next_pot': .85}, what='Granny throws. Plays on top of any other move'),
    'throw_pot_R': dict(f=throw_pot('R'), seconds=1., modes=('legs',), layer=True, events={'throw': .40, 'next_pot': .85}, what='Grandpa throws. Plays on top of any other move'),
    'knocked_out': dict(f=knocked_out, seconds=1.2, modes=ALL, hold=True, events={'house_lands': .62, 'shut': .90}, what='Slips into the house, it drops, the shutter falls: NO VACANCY. Stays in the last pose'),
    'revive': dict(f=revive, seconds=1.5, modes=ALL, events={'open': .40}, what='Backwards and a bit slower'),
}


# ---- from numbers to parts ------------------------------------------------------------------------------------------------------------------------------------
def turned(rest_dir, rest_side, new_dir, new_side):
    """The turn that takes one pair of directions to another."""
    def fr(d, s):
        d = V(d).normalized()
        s = V(s)
        s = (s - d * s.dot(d)).normalized()
        return Matrix((d, s, d.cross(s))).transposed()
    return (fr(new_dir, new_side) @ fr(rest_dir, rest_side).transposed()).to_quaternion()


def pose(name, t, mode='legs'):
    """Part -> (position, rotation, scale) inside its parent. None: the part keeps its rest value."""
    m = TABLE[name]
    S = m['f'](t % m['seconds'] if m.get('loop') else min(t, m['seconds']), mode)
    out = {}
    at = lambda n, d=(0, 0, 0): REST[n][0] + V(d)
    small = lambda k: V((1, 1, 1)) * max(.001, k)
    if 'lob' in S:
        for n, a in S['lob'].items(): out['P4_Lobster_' + n] = (None, rot(0, 0, {'L': 48, 'R': -48}[n]) @ rot(*a) @ rot(0, 0, {'L': -48, 'R': 48}[n]), None)
        for n, p in zip('LR', S['pots']):
            if p is not None: out['P4_Pot_' + n] = (None, None, small(p))
    if m.get('layer'): return out
    fq = rot(*S['turn'])
    fp = BODY + V((S['x'], S['y'], S['z']))
    out['HC_Frame'] = (V((S['x'], S['y'], S['z'])) + REST['HC_Frame'][0], fq, None)
    k = S['body']
    bp = V(S['slip'])
    out['HC_Body'] = (bp, None, small(k))
    to_body = lambda p: ((fq.inverted() @ (V(p) - fp)) - bp) / k + BODY       # from the ground to the body's own space
    # legs
    legs_in = fq.inverted()
    for l in LEGS:
        x, y, z, pitch = S['feet'][l]
        s = SIDE[l[0]]
        foot = to_body(V((x, y, z + ANKLE * k)))
        h = HIP[l]
        r0, r1 = STAND[l] + V((0, 0, ANKLE)), None
        k0, k1 = knee(h, r0, POLE(l)), knee(h, foot, POLE(l))
        foot = k1 + (foot - k1).normalized() * SHIN
        s0, s1 = (k0 - h).cross(r0 - h), (k1 - h).cross(foot - h)
        q1 = turned(k0 - h, s0, k1 - h, s1)
        q2 = turned(r0 - k0, s0, foot - k1, s1)
        q3 = legs_in @ rot(pitch)
        out['HC_Thigh_' + l] = (None, q1, None)
        out['HC_Shin_' + l] = (None, q1.inverted() @ q2, None)
        out['HC_Foot_' + l] = out['M1_Shoe_' + l] = (None, q2.inverted() @ q3, None)
    # arms
    for n, s in SIDE.items():
        a, w0 = SHOULDER[n], WRIST[n]
        w1 = w0 + V(S['arm'][n])
        l1, l2 = ARM[n]
        if (w1 - a).length > (l1 + l2) * .985: w1 = a + (w1 - a).normalized() * (l1 + l2) * .985
        e0, e1 = elbow(a, w0, l1, l2, a + ELBOW_POLE[n]), elbow(a, w1, l1, l2, a + ELBOW_POLE[n])
        s0, s1 = (e0 - a).cross(w0 - a), (e1 - a).cross(w1 - a)
        q1, q2 = turned(e0 - a, s0, e1 - a, s1), turned(w0 - e0, s0, w1 - e1, s1)
        q3 = rot(*S['claw'][n])
        out['HC_UpArm_' + n] = (None, q1, None)
        out['HC_Forearm_' + n] = (None, q1.inverted() @ q2, None)
        out['HC_Claw_' + n] = (None, q2.inverted() @ q3, None)
        axis = V(CLAW[n][1]).normalized()
        out['HC_Finger_' + n] = (None, Quaternion(axis, radians(S['grip'][n])), None)
        if n == 'L': out['M4_Keys'] = (None, q2.inverted() @ fq.inverted() @ rot(S['keys'] - 13, S['keys'] * .5, 0), None)
    out['P1_Ring'] = (None, rot(S['ring']), None)
    out['HC_Cloth'], out['HC_Clipboard'] = (None, None, small(S['cloth'])), (None, None, small(S['board']))
    # face
    for i, (n, s) in enumerate(SIDE.items()):
        out['HC_Stalk_' + n] = (None, rot(*S['stalk'][n]), None)
        yaw, pitch = S['look']
        out['HC_Eye_' + n] = (None, rot(0, 0, yaw) @ rot(-pitch), None)
        out['HC_Lid_' + n] = (None, rot(LID_SHUT * S['lid'][i]), None)
        out['HC_Brow_' + n] = (at('HC_Brow_' + n, (0, 0, S['brow'][0])), rot(0, s * S['brow'][1]), None)
        out['HC_Cheek_' + n] = (None, None, small(S['cheek']))
    for n, kind in (('HC_Mouth', 'grin'), ('HC_Mouth_Wow', 'wow'), ('HC_Mouth_Breath', 'breath')): out[n] = (None, None, small(1. if S['mouth'] == kind else 0))
    out['HC_Tie'] = (None, rot(S['tie'] * .8, S['tie'] * .3), None)
    # house
    q = 1 / max(.5, S['squash']) ** .5
    out['HC_House'] = (at('HC_House', (0, 0, S['hop'])), rot(*S['house']), V((q, q, S['squash'])))
    if mode == 'legs': out['P5_Load'] = (None, rot(*S['load']), None)
    if name in ('knocked_out', 'revive'):
        c = SHUTTER_SCALE[mode]
        out['HC_KO_Shutter'] = (None, None, V((c[0], c[1], c[2] * max(.001, S['shut'])))) if mode != 'legs' else (None, None, V((1, 1, max(.001, S['shut']))))
    if mode == 'van':
        for n in WHEEL: out['M3_Wheel_' + n] = (None, rot(S['roll']), None)
    if mode == 'parcel':
        out['M6_Drill'] = (None, rot(0, 0, S['spin']), V((1, 1, S['drill'])))
        if name == 'ship': out['M6_Tape_Mouth'], out['M6_FX_Tape'] = (None, None, small(S['tape'])), (None, None, small(S['strap']))
    if mode == 'hotel':
        out['P6_Door'] = (None, rot(0, 0, S['door']), None)
        out['P6_Chute'] = (None, None, V((1, 1, 1)) * (1 + (S['chute'] - 1) * .25))
    return out


LID_SHUT = 134                                                  # degrees from open to shut
SHUTTER_SCALE = {'legs': (1, 1, 1), **{h: SHUTTER[h][1] for h in ('hotel', 'van', 'parcel')}}


def knee(h, foot, pole): return elbow(h, foot, THIGH, SHIN, h + pole)


def elbow(a, b, l1, l2, pole):
    d = b - a
    L = max(abs(l1 - l2) * 1.001, min(d.length, (l1 + l2) * .999))
    w = d.normalized()
    k = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = pole - a
    q = (q - w * q.dot(w)).normalized()
    return a + w * k + q * max(0, l1 * l1 - k * k) ** .5


def apply(parts, name, t, mode='legs', house=None):
    """Sets a move on the parts, for pictures and checks."""
    for n, (l, q, s) in pose(name, t, mode).items():
        o = parts.get(n)
        if not o: continue
        o.rotation_mode = 'QUATERNION'
        if l is not None: o.location = l
        if q is not None: o.rotation_quaternion = q
        if s is not None:
            if n == 'HC_KO_Shutter' and house: s = V((*SHUTTER[house][1][:2], SHUTTER[house][1][2] * s.z / SHUTTER_SCALE[mode][2]))
            o.scale = s


def export():
    """moves.json: per move the keys of every part, FPS a second. What is the same in every mode stands under 'parts', the rest under 'modes'."""
    out = {}
    r4 = lambda q, n=4: [round(x, n) + 0. for x in q]
    for name, m in TABLE.items():
        n = round(m['seconds'] * FPS * (2 if name in QUICK else 1))
        times = sorted({round(k * m['seconds'] / n, 4) for k in range(n + 1)} | set(m.get('events', {}).values()))      # the moment of a hit always has its own key
        tracks = {}
        for mode in m['modes']:
            tr = tracks[mode] = {}
            for k, t in enumerate(times):
                if m.get('loop') and k == len(times) - 1: p = pose(name, 0, mode)
                else: p = pose(name, t, mode)
                for part, (l, q, s) in p.items():
                    if part not in P: continue
                    if part == 'HC_KO_Shutter': s = V((1, 1, s.z / SHUTTER_SCALE[mode][2]))      # times the size in places
                    d = tr.setdefault(part, {})
                    if l is not None: d.setdefault('position', []).append([round(t, 3), *r4(l)])
                    if q is not None:
                        keys = d.setdefault('rotation_wxyz', [])
                        if keys and sum(a * b for a, b in zip(keys[-1][1:], q)) < 0: q = -q
                        keys.append([round(t, 3), *r4(q)])
                    if s is not None: d.setdefault('scale', []).append([round(t, 3), *r4(s)])
            for d in tr.values():
                for c, keys in d.items():                       # a value that doesn't change needs one key
                    if all(k[1:] == keys[0][1:] for k in keys): d[c] = [[0.0, *keys[0][1:]]]
        first = tracks[m['modes'][0]]
        same = {p: d for p, d in first.items() if all(tr.get(p) == d for tr in tracks.values())}
        e = out[name] = dict(what=m['what'], seconds=m['seconds'], loop=bool(m.get('loop')))
        if 'metres' in m: e['metres_per_loop'] = round(m['metres'], 3)
        if m.get('events'): e['events'] = m['events']
        if m.get('layer'): e['layer'] = True
        if m.get('hold'): e['holds_last_pose'] = True
        e['parts'] = same
        e['modes'] = {mode: {p: d for p, d in tr.items() if p not in same} for mode, tr in tracks.items()}
        if not m.get('layer') and any(k != 'van' for k in m['modes']):
            e['feet'] = {mode: {l: [[round(t, 3), *r4(m['f'](t % m['seconds'] if m.get('loop') else t, mode)['feet'][l], 3)] for t in times] for l in LEGS} for mode in m['modes'] if mode != 'van'}
    return out
