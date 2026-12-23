"""The Regatta afloat: the eight finished boats without their folded oars, with a seat for the crew, and the wave each one pulls behind it. Bow along +X, like the boats on the map."""
from crew import *

SEAT = V((.85, 0, 1.225))                                              # where the rower sits, turned by -90 degrees
LIFT, NOSE = .15, 5.                                                   # a boat surfs on its own wave: its origin this far above the water, the bow this many degrees down
WAVE = V((-2.1, 0, 0))                                                 # where the crest is, seen from the boat
CHEST = V((-1.15, 0, 1.225))                                           # where a chest stands


def boat(k):
    b = R.boat(k)['enamel']; block(b, (SEAT.x, 0, SEAT.z - .045), (.46, 1.80, .09), WOOD[1], None, 'zyY'); block(b, (.0, 0, .84), (.12, 1.1, .16), WOOD[2], at(0, 0, 0) @ Matrix.Translation(V((0, 0, 0))), 'zyY'); return b


# ---- The wave. Its back is a ramp: the car drives up from behind and flies over the boat
LONG, WIDE, HIGH = 13., 3.4, 1.15                                      # metres, half the width at the crest
def half(x): return WIDE * (1 + .06 * min(max(x, 0), 3) / 3) * max(1 - (max(x, 0) / LONG) ** 2.6, 0) ** .5 if x >= 0 else WIDE * (1 - (x / 1.9) ** 2 * .42)
def top(x, y):
    """Height of the water behind the boat. x: 0 at the crest, LONG at the end; y: across."""
    w = half(x)
    if x >= LONG or w < .05: return 0.
    return HIGH * (1 - max(x, 0) / LONG) ** 1.8 * (1 - ease((abs(y) / w - .5) / .5)) * ease((x + 1.8) / 1.8)


def wake(foam, water):
    """Frame: the crest at x 0, the boat in front of it at +X, the water at z 0. Foam rolls away to both sides and back, in a loop."""
    ny = 14; xs = [-1.8, -1.45, -1.05, -.65, -.3] + [LONG * (1 - (1 - i / 17) ** 1.35) * .995 for i in range(18)]; n = len(xs); P = []; W = ny + 1
    for x in xs:
        for j in range(W): u = sin(pi / 2 * (-1 + 2 * j / ny)) * .5 + (-1 + 2 * j / ny) * .5; y = half(x) * u; z = top(x, y); P.append((-x + (.55 * z / HIGH if x < 0 else .28 * max(1 - x / 3, 0)), y, z - .03 - (.42 if j in (0, ny) or x in (xs[0], xs[-1]) else 0)))
    def col(p):
        streak = ease(sin(p.y * 4.6 + .5 * sin(p.x * 1.3)) * 1.5 - .8) * ease((p.z - .12) / .4) * .5            # light runs up the slope, so its steepness can be read
        return mix(mix('2aafc0', '5acce6', min(max(p.z / .8, 0), 1)), 'eafcff', max(ease((p.z - .82) / .27), streak))
    b = Parts(60); b.on('root'); b.add(P, [[i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j] for i in range(n - 1) for j in range(ny)], col, True, None, .01)
    r = Random(4); f = Parts(61); bones = {'root': (None, (0, 0, 0), (0, 0, .5))}; roll = []; f.on('root')
    arm = lambda t: V((.2 - 14.5 * t, WIDE * (.80 + .95 * t ** .8), 0))
    for e in (-1, 1):                                                   # a flat band of foam under each row, wide at the boat and torn at the end
        Q = []
        for i in range(15): t = i / 14; c = arm(t); d = (arm(t + .01) - arm(t - .01 if t > .01 else 0)).normalized(); s = V((-d.y, d.x, 0)); w = (.66 * (1 - t) ** .6 * ease(t / .16 + .22) + .05) * (1.2 if i % 2 else .74); Q += [((c + s * w * q).x, (c + s * w * q).y * e, .05 + .03 * (q == 0) + top(-(c + s * w * q).x, (c + s * w * q).y)) for q in (-1, 0, 1)]
        f.add(Q, [[3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3][::-e] for i in range(14) for j in (0, 1)], 'e8f8fa', True, None, .02)
    def puff(name, c, s, m, more):
        """A clump of foam: one fat ball and a few that grew on it."""
        f.on(name); q = [((0, 0, 0), 1.)] + [((cos(a) * .85, sin(a) * .85, r.uniform(-.1, .3)), r.uniform(.5, .8)) for a in [r.uniform(0, tau) + tau * i / max(more, 1) for i in range(more)]]
        for d, k in q: f.lathe([(k * s * cos(a), k * s * sin(a) * .72) for a in (-.35, .3, .9)] + [(0, k * s * .72)], m, lambda p: mix('c4ebf4', 'ffffff', min(max((p - V(c)).z / (s * .8) + .6, 0), 1)), Matrix.Translation(V(c) + V(d) * s) @ rot('Z', r.uniform(0, 90)), True, (False, False))
    for e in (-1, 1):
        for i in range(8): n_ = 'edge.%s%d' % ('L' if e > 0 else 'R', i); roll.append((n_, 'edge', e, i / 8 + r.uniform(-.03, .03), r.uniform(.75, 1.25))); bones[n_] = ('root', (-1 - i, e * 4, 0), (-1 - i, e * 4, .5)); puff(n_, bones[n_][1], .62, 7, 2 if i % 2 else 1)
    for i in range(7): n_ = 'lip.%d' % i; y = -2.5 + 2.5 / 3 * i + r.uniform(-.12, .12); roll.append((n_, 'lip', 0, i / 7, 1)); bones[n_] = ('root', (.4, y, 1.1), (.4, y, 1.6)); puff(n_, bones[n_][1], r.uniform(.36, .54), 7, 1 + i % 2)
    rig = armature('Boat wave', bones); out = [b.mesh('Boat wave ramp', water), f.mesh('Boat wave foam', foam, rig)]; out[0].parent = rig
    def pose(k):
        M = {'root': Matrix()}; t0 = k / 48
        for n_, kind, e, i, big in roll:
            h = V(bones[n_][1])
            if kind == 'edge': t = (i + t0) % 1; c = arm(t); z = top(-c.x, c.y) * .9 + .02; s = big * ease(t / .1) * (1.25 - .85 * t) * (1 - ease((t - .84) / .16)); M[n_] = Matrix.Translation(V((c.x, c.y * e, z))) @ rot('Z', e * 150 * t) @ Matrix.Diagonal((max(s, .02),) * 2 + (max(s * (1 - .35 * t), .02), 1)) @ Matrix.Translation(-h)
            else: a = tau * (t0 + i * 3); y = h.y; z = top(0, y); M[n_] = Matrix.Translation(V((.32 + .1 * cos(a), y + .12 * sin(a), z + .02 + .08 * sin(a)))) @ rot('Y', 20 * sin(a)) @ Matrix.Scale(1 + .14 * sin(a + 1), 4) @ Matrix.Translation(-h)
        return M
    clip(rig, 'Boat_Wave', 48, pose, 2); return rig, out
