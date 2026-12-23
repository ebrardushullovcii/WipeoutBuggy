"""A Muscle Beach lifeguard carries off the crowd carrier: up to the chest, over the head like a barbell, and away with it.
Both sides come out of one calculation. The same rule as for the surfers: put the carrier's actor exactly on the lifeguard's and start both on the same frame."""
from rigs import *
from guilty import ORDER as KIDS, kid

GRAB, CARRY, TOSS, RELEASE, FLYING = 48, 72, 96, 24, 26
FAR = 2.15                                                          # he stands this far in front of the lifeguard
MIDDLE = V((0, 0, 1.75))                                            # the middle of the coat


# ---- the lifeguard
def arms(l, r=None):
    """Directions of upper arm, forearm and flipper of the left side, in the chest's directions. The right side mirrors them."""
    out = {}
    for d, n, q in ((1, '.L', l), (-1, '.R', r or l)):
        for b, v in zip(('upperarm', 'forearm', 'flipper'), q): out[b + n] = Aim((d * v[0], v[1], v[2]), 'chest')
    return out


UP = ((.78, .10, .62), (.14, .42, .90), (-.05, .45, .90))             # under the load
FRONT = ((.55, -.72, .05), (.10, -.72, .70), (-.05, -.50, .86))      # load on the chest
WIDE = ((.72, -.66, -.30), (.25, -.95, -.20), (-.35, -.93, .0))      # around the coat
LOW = ((.45, -.80, -.42), (-.05, -.98, -.20), (-.40, -.90, .05))


def feet(w=1.5, l=0., r=0., out=16):
    x, z = .17 * w, .15
    return [('thigh.L', 'shin.L', 'foot.L', (x, l + .06, z), (.35, -2, .1), (0, 0, out)), ('thigh.R', 'shin.R', 'foot.R', (-x, r + .06, z), (-.35, -2, .1), (0, 0, -out))]


def guard_grab(g, t):
    k = getattr(g, 'grab', None)
    if not k:
        S = lambda hip, p, a, f: g.solve({**p, 'hips': (p.get('hips', (0, 0, 0)) + (0, 0, 0))[:3] + hip, **arms(*a), 'ik': f}, g.base)
        k = g.grab = [
            (0, g.base),
            (10, S((0, .10, -.24), {'hips': (14, 0, 0), 'spine': (14, 0, 0), 'chest': (8, 0, 0), 'neck': (-12, 0, 0), 'head': (-14, 0, 0)}, (WIDE,), feet(1.9))),
            (15, S((0, .08, -.28), {'hips': (16, 0, 0), 'spine': (14, 0, 0), 'chest': (10, 0, 0), 'neck': (-14, 0, 0), 'head': (-10, 0, 0)}, (LOW,), feet(1.9))),
            (23, S((0, .10, -.05), {'hips': (-4, 0, 0), 'spine': (-10, 0, 0), 'chest': (-12, 0, 0), 'neck': (4, 0, 0), 'head': (2, 0, 0)}, (FRONT,), feet(1.8))),
            (30, S((0, .06, -.24), {'spine': (-4, 0, 0), 'chest': (-10, 0, 0), 'neck': (4, 0, 0), 'head': (4, 0, 0)}, (FRONT,), feet(1.8))),
            (36, S((0, .04, .05), {'spine': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (34, 0, 0), 'head': (-34, 0, 0)}, (UP,), feet(1.9, -.28, .30))),
            (42, S((.03, .04, -.07), {'spine': (7, 3, 0), 'chest': (10, 3, 0), 'neck': (38, 0, 0), 'head': (-36, 0, 0)}, (UP,), feet(1.8, -.20, .22))),
            (GRAB, guard_run(g, 0))]
    return between(g, k, t)


def between(r, k, t):
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return r.mix(p, q, (t - a) / (b - a))
    return k[-1][1]


def guard_run(g, t):
    """The finished carrying run, only the arms and the head are new."""
    t %= CARRY
    c = g.__dict__.setdefault('run', {})
    if t not in c: c[t] = g.read('Muscle_CarryRun', t + 1)
    w = tau * t / CARRY
    look = key(t, (0, 0), (10, 0), (24, 1), (48, 1), (62, 0), (72, 0))
    return g.solve({'spine': (7 + 1.5 * sin(2 * w), 0, 0), 'chest': (10, 2.5 * sin(w), 0), 'neck': (38 + 2 * sin(2 * w), 0, -10 * look), 'head': (-36 - 4 * look, 0, -44 * look), **arms(UP)}, c[t])


def guard_toss(g, t):
    k = getattr(g, 'toss', None)
    if not k:
        S = lambda hip, p, a, f: g.solve({**p, 'hips': p.get('hips', (0, 0, 0))[:3] + hip, **arms(*a), 'ik': f}, g.base)
        end = ((.32, -.90, .30), (.12, -.98, .12), (.05, -.98, -.05))
        k = g.toss = [
            (0, guard_run(g, 0)),
            (13, S((0, .16, -.22), {'hips': (4, 0, 0), 'spine': (-10, 0, 0), 'chest': (-8, 0, 0), 'neck': (30, 0, 0), 'head': (-24, 0, 0)}, (((.78, .20, .58), (.15, .50, .86), (0, .55, .84)),), feet(1.9, -.40, .45))),
            (RELEASE, S((0, -.16, .04), {'hips': (8, 0, 0), 'spine': (10, 0, 0), 'chest': (10, 0, 0), 'neck': (-8, 0, 0), 'head': (-10, 0, 0)}, (((.50, -.62, .62), (.12, -.62, .78), (0, -.60, .80)),), feet(1.9, -.50, .50))),
            (31, S((0, -.16, -.08), {'hips': (12, 0, 0), 'spine': (16, 0, 0), 'chest': (12, 0, 0), 'neck': (-14, 0, 0), 'head': (-20, 0, 0)}, (end,), feet(1.9, -.50, .50)))]
    if t <= 31: return between(g, k, t)
    if t < 42: return g.mix(k[-1][1], g.read('Muscle_Toss', 43), (t - 31) / 11)
    return g.read('Muscle_Toss', t + 1)                              # the finished end: dusts off his flippers and looks who was watching


# ---- the crowd carrier
def body(r, W, w, fear=1., squash=0.):
    """The coat with everybody in it. W: where it goes. w runs around once for a whole round of kicking."""
    s = sin(w)
    p = {'all': W, 'hem': (0, 0, 0, 0, 0, 0), 'base': (3 * sin(w - .4), 3 * s, 0), 'mid': (4 * sin(w * 2 - .8), -4 * sin(w - .6), 3 * s), 'top': (3 * sin(w * 2 - 1.4), -6 * sin(w - 1.1), 0), 'head': (-6 + 8 * sin(w * 2 - 1.8), 0, 26 * sin(w - .5)),
         'feet_A': (24 * sin(w * 2), 0, 0, 0, .10 * sin(w * 2), -.08 - .06 * cos(w * 2)), 'feet_B': (-24 * sin(w * 2), 0, 0, 0, -.10 * sin(w * 2), -.08 + .06 * cos(w * 2)),
         'arm.L': (-78 + 18 * sin(w * 2), -34 + 20 * sin(w * 2 + .6), 0), 'cuff.L': (-20 + 24 * sin(w * 2 - .7), -20, 0), 'arm.R': (-20 - 18 * sin(w * 2), 62 + 20 * sin(w * 2 + 1.4), 0), 'cuff.R': (-20 - 24 * sin(w * 2 - .7), 20, 0),
         'hands': (0, 0, 20 * sin(w * 4)), 'kid_cuff': (0, 0, 20 * sin(w * 4 + 1))}
    for i, n in enumerate(KIDS): p[n] = kid(n, -.13 * (.5 + .5 * sin(w * 2 + i * 1.9)) * fear, 0, 16 * sin(w + i * 2.3))
    b = r.solve(p)
    H = r.M['head'] @ r.B0['head'].inverted()
    hop = .06 + .06 * sin(w * 2 - 2.2)
    for n in ('hat', 'mustache'):
        m = H @ shift((0, 0, hop if n == 'hat' else 0)) @ r.B0[n]
        b[n] = (r.M['root'] @ r.REL[n]).inverted() @ m
    return b


LYING = turn(0, 90, 0)                                              # head to the lifeguard's left, all faces forwards


def spot(rot, at):
    """The coat's middle at a place, turned."""
    return shift(at) @ rot.to_4x4() @ shift(-MIDDLE)


def over(g, up=1.72, back=.62, tip=-6):
    """Over the lifeguard's head, going along with his chest."""
    C = g.M['chest'] @ g.B0['chest'].inverted()
    return C @ spot(turn(0, tip, 0) @ LYING, V((-.10, back, g.J['chest'].z + up)))


def on_chest(g, up=.62):
    C = g.M['chest'] @ g.B0['chest'].inverted()
    return C @ spot(turn(0, -6, 0) @ LYING, V((-.10, -1.50, g.J['chest'].z + up)))


def lerp(a, b, u, arc=0.):
    u = smooth(u)
    p, q = a @ MIDDLE, b @ MIDDLE
    return spot(a.to_quaternion().slerp(b.to_quaternion(), u).to_matrix(), p.lerp(q, u) + V((0, 0, arc * sin(pi * u))))


def tip(b, u, facing):
    """From standing to lying. facing: how far he still is from having his back to the lifeguard."""
    u = smooth(u)
    back = Quaternion().slerp(b.to_quaternion(), u).to_matrix()
    return spot(back @ turn(0, 0, facing), V((0, -FAR, MIDDLE.z)).lerp(b @ MIDDLE, u) + V((0, 0, .25 * sin(pi * u))))


def carrier_grab(r, g, t):
    facing = 180 * (1 - smooth((t - 4) / 14))                        # he sees who it is and wants to sneak off
    now = lambda f, *a: (hold_pose(g, guard_grab(g, t)), f(g, *a))[1]
    if t <= 23: W = tip(now(on_chest), (t - 14) / 9, facing)
    elif t <= 30: W = now(on_chest)
    elif t <= 37: W = lerp(now(on_chest), now(over), (t - 30) / 7)
    else: W = now(over)
    b = body(r, W, tau * 3 * (t - GRAB) / CARRY)
    if t < 15:                                                       # he notices that he's being looked at from up close
        calm = r.solve({'head': (-8, 0, 12 * sin(t * .9)), 'top': (-4, 2 * sin(t * 1.3), 0), 'all': W})
        H = r.M['head'] @ r.B0['head'].inverted()
        for n in ('hat', 'mustache'): calm[n] = (r.M['root'] @ r.REL[n]).inverted() @ H @ r.B0[n]
        return r.mix(calm, b, (t - 3) / 12)
    return b


def hold_pose(g, basis):
    """Lets the lifeguard's matrices follow from finished bone turns, so things can be attached to him."""
    M = {}
    for n in g.ORD: M[n] = (M[g.PAR[n]] if g.PAR[n] else Matrix.Identity(4)) @ g.REL[n] @ basis[n]
    g.M = M


def carrier_carried(r, g, t):
    hold_pose(g, guard_run(g, t))
    return body(r, over(g), tau * 3 * t / CARRY)


def fly(r, t):
    """Head over heels. The origin is the middle of the coat, because now the game throws him."""
    w = tau * t / FLYING
    return spot(turn(-20 - 360 * t / FLYING, 0, 0) @ LYING, V((0, 0, 0))), w


def carrier_tossed(r, g, t):
    hold_pose(g, guard_toss(g, t))
    here = over(g, 1.72, .62 + key(t, (0, 0), (13, .12), (24, -.50)))
    if t > 18:
        W, _ = fly(r, 0)
        end = shift(release(g)) @ W
        here = lerp(here, end, (t - 18) / (RELEASE - 18))
    return body(r, here, tau * t / RELEASE)


def release(g):
    k = g.__dict__.get('_release')
    if k is None:
        keep = g.M
        hold_pose(g, guard_toss(g, RELEASE))
        k = g._release = over(g, 1.72, -.25) @ MIDDLE
        g.M = keep
    return k


def carrier_flying(r, t):
    W, w = fly(r, t)
    return body(r, W, w)


GUARD = {'Grab_Carrier': (GRAB, guard_grab), 'CarryRun_Carrier': (CARRY, guard_run), 'Toss_Carrier': (TOSS, guard_toss)}
CARRIER = {'Grabbed': (GRAB, carrier_grab), 'Carried': (CARRY, carrier_carried), 'Tossed': (RELEASE, carrier_tossed)}
