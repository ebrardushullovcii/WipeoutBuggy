"""The drop's own effects: the crown when it lands, the column that runs back up into the tap, and the springs in the sand. And the signs that change."""
from fleet import *
from harbour import sign

DEEPW, MIDW, PALE = '2f86ea', '58b6f7', 'd9f3ff'
def deep(z0, z1): return lambda p: mix(mix(DEEPW, MIDW, min(max((p.z - z0) / (z1 - z0) * 1.6, 0), 1)), PALE, ease((p.z - z0) / (z1 - z0) * 2 - 1.05))


def ball(b, M, r, n=8, col=None): b.lathe([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], n, col or (lambda p: mix(DEEPW, PALE, .35)), M, True, (False, False))


def crown(water):
    """Radius 5 m and 5 m high at its best, frame 11. Then one small drop jumps up out of the middle, and that was it."""
    b = Parts(70); r = Random(7); N = 16; B = {'root': (None, (0, 0, 0), (0, 0, 1)), 'wall': ('root', (0, 0, 0), (0, 0, 2)), 'jet': ('root', (0, 0, 0), (0, 0, 3)), 'plip': ('root', (0, 0, 3.4), (0, 0, 4)), 'ring': ('root', (0, 0, 0), (1, 0, 0))}
    b.on('wall'); m = N * 3; prof = [(3.7, -.1), (3.75, .7), (4.0, 1.6), (4.45, 2.4), (4.9, 3.)]; P = []
    for q, (a, z) in enumerate(prof):
        for i in range(m): t = tau * i / m; peak = max(cos(t * N), -.4); P.append(((a + .07 * peak * q) * cos(t), (a + .07 * peak * q) * sin(t), z + (.62 * peak * max(q - 1, 0) / 3)))
    k = len(P); P += [(x * .93, y * .93, z + (.02 if j >= m * 4 else 0)) for j, (x, y, z) in enumerate(P)]; F = []
    for q in range(4):
        for i in range(m): a, c = q * m + i, q * m + (i + 1) % m; F += [[a, c, c + m, a + m], [k + c, k + a, k + a + m, k + c + m]]
    F += [[4 * m + i, 4 * m + (i + 1) % m, k + 4 * m + (i + 1) % m, k + 4 * m + i] for i in range(m)]; b.add(P, F, deep(-.3, 3.7), True, None, .015); fly = {}
    for i in range(N):
        t = tau * i / N; c = V((4.98 * cos(t), 4.98 * sin(t), 3.72)); n = 'bead.%d' % i; B[n] = ('root', c, c + V((0, 0, .5))); ball(b.on(n), Matrix.Translation(c), .34 if i % 2 else .44, 8); fly[n] = (t, r.uniform(2.6, 5.), r.uniform(3., 6.))
    b.on('jet'); b.lathe([(1.5, -.1), (.85, .5), (.5, 1.3), (.38, 2.2), (.44, 2.7), (.2, 3.02), (0, 3.08)], 14, deep(0, 3.4), None, True, (False, False)); ball(b.on('plip'), at(0, 0, 3.4), .42, 12)
    b.on('ring'); n = 40; b.add([(q * cos(tau * i / n), q * sin(tau * i / n), z) for q, z in ((5.2, .02), (5.55, .22), (5.95, .02)) for i in range(n)], [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in (0, 1) for i in range(n)], PALE, True, None, .02, (0, 0, -9))
    rig = armature('Drop crown', B); out = [b.mesh('Drop crown water', water, rig)]
    def pose(f):
        t = f / 54; w = ease(f / 9) ** .8 if f < 11 else 1 + .25 * ease((f - 11) / 12); h = ease(f / 9) if f < 11 else 1 - ease((f - 11) / 13); M = {'root': Matrix(), 'wall': Matrix.Diagonal((max(.12 + .88 * w, .01),) * 2 + (max(h, .004), 1)) if f < 24 else Matrix.Scale(.001, 4)}
        g = 1 + 1.4 * ease(f / 44); a = ease(f / 5) * (1 - ease((f - 30) / 16)); M['ring'] = Matrix.Diagonal((.25 + g * .75,) * 2 + (max(a, .001), 1)) if a > .01 else Matrix.Scale(.001, 4)
        up = ease((f - 16) / 9) * (1 - ease((f - 29) / 11)); M['jet'] = Matrix.Diagonal((.6 + .4 * up, .6 + .4 * up, max(up, .001), 1)) if up > .01 else Matrix.Scale(.001, 4)
        s = (f - 21) / 30; z = 3.6 * up if f < 25 else 0; hp = V((0, 0, 3.4)); y = 3.3 + 5.2 * (f - 24) / 30 * 2 - 9.8 * ((f - 24) / 30 * 1.55) ** 2; M['plip'] = Matrix.Scale(.001, 4) if f < 20 or y < -.4 else Matrix.Translation(V((0, 0, 3.4 * up + .1 if f < 24 else y)) ) @ Matrix.Scale(1., 4) @ Matrix.Translation(-hp)
        for n, (q, out_, vz) in fly.items():
            c = V(B[n][1]); rim = V((cos(q) * 4.98 * (.12 + .88 * w), sin(q) * 4.98 * (.12 + .88 * w), 3.72 * h))
            if f > 10: u = (f - 10) / 30; rim = V((cos(q) * (4.98 + out_ * u), sin(q) * (4.98 + out_ * u), max(3.72 + vz * u - 9. * u * u, -.5)))
            k_ = ease(f / 6) * (1 if rim.z > -.3 else 0); M[n] = Matrix.Translation(rim) @ Matrix.Scale(max(k_, .001), 4) @ Matrix.Translation(-c)
        return M
    clip(rig, 'Drop_Crown', 54, pose); return rig, out


SLURP = 10.                                                            # height the column is made for, scale it in Z to reach
def slurp(water, foam):
    """Three strands of water twisted into a rope. Turning it by a third looks like water running upwards, so the loop has no seam."""
    b = Parts(80); B = {'root': (None, (0, 0, 0), (0, 0, 1)), 'rope': ('root', (0, 0, 0), (0, 0, 3)), 'whirl': ('root', (0, 0, 0), (1, 0, 0))}; b.on('rope'); n, m = 27, 30; P = []
    rad = lambda t: .95 + 4.6 * (1 - t) ** 5 + .5 * ease((t - .8) / .2) * (1 - t)
    for j in range(m + 1):
        t = j / m; R0 = rad(t); tw = -t * tau * 1.35 - 1.2 * (1 - t) ** 3
        for i in range(n): a = tau * i / n + tw; q = R0 * (1 + .24 * cos(3 * (a - tw)) * (1 - .35 * t)); P.append((q * cos(a), q * sin(a), t * SLURP - .25 * (j == 0)))
    def col(p): z = p.z / SLURP; a = atan2(p.y, p.x); tw = -z * tau * 1.35 - 1.2 * (1 - max(z, 0)) ** 3; return mix(mix(DEEPW, MIDW, .5 + .5 * cos(3 * (a - tw))), PALE, ease(cos(3 * (a - tw) + .5) * 1.6 - .75))
    b.add(P, [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(m) for i in range(n)], col, True, None, 0); b.add(P[-n:], [list(range(n))], PALE)
    f = Parts(81); r = Random(3); f.on('whirl')
    size = [r.uniform(.7, 1.45) for _ in range(11)]; turn = [r.uniform(0, 90) for _ in range(11)]
    for s in range(3):                                                  # foam that winds towards the foot
        for i in range(11): t = i / 11; a = tau * s / 3 + 3.3 * t; q = 9.6 - 4.6 * t; k = (.34 + .34 * sin(pi * min(t * 1.2, 1))) * size[i]; ball_ = at(q * cos(a), q * sin(a), .04 + .3 * t * t); f.lathe([(k * cos(e), k * .75 * sin(e)) for e in (-.5, .1, .7, 1.25)], 7, lambda p: mix('bfe6f2', 'ffffff', min(max(p.z / .35, 0), 1)), ball_ @ rot('Z', turn[i] + 120 * s), True, (False, True))
    drops = []
    for i in range(12): t = i / 12; n_ = 'up.%d' % i; B[n_] = ('root', (0, 0, t * 9), (0, 0, t * 9 + .4)); ball(b.on(n_), at(0, 0, t * 9), .15 + .12 * (i % 3), 7, lambda p: PALE); drops.append((n_, t, i))
    rig = armature('Slurp', B); out = [b.mesh('Slurp water', water, rig), f.mesh('Slurp foam', foam, rig)]
    def pose(k):
        t = k / 30; M = {'root': Matrix(), 'rope': rot('Z', 120 * t), 'whirl': rot('Z', 120 * t)}
        for n_, t0, i in drops: u = (t0 + t) % 1; a = tau * (i * .382 + u * 2.); q = rad(u) * 1.3 + .45; s = ease(u / .08) * (1 - ease((u - .88) / .12)); M[n_] = Matrix.Translation(V((q * cos(a), q * sin(a), u * SLURP))) @ Matrix.Diagonal((max(s, .01),) * 2 + (max(s, .01) * 1.7, 1)) @ Matrix.Translation(-V((0, 0, t0 * 9)))
        return M
    clip(rig, 'Slurp_Loop', 30, pose); return rig, out


def spring(water, paint):
    """Water squirts out of the sand, for the seconds before the sea arrives. 3.5 m high."""
    b = Parts(90); s = Parts(91); B = {'root': (None, (0, 0, 0), (0, 0, 1)), 'jet': ('root', (0, 0, 0), (0, 0, 2)), 'cap': ('root', (0, 0, 2.6), (0, 0, 3.2))}; r = Random(9); s.on('root'); n = 14
    prof = [(1.75, -.12), (1.25, .16), (.8, .36), (.55, .3), (.45, -.1)]; s.add([(q * (1 + .1 * sin(i * 2.4 + j)) * cos(tau * i / n), q * (1 + .1 * sin(i * 2.4 + j)) * sin(tau * i / n), z) for j, (q, z) in enumerate(prof) for i in range(n)], [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(4) for i in range(n)], lambda p: mix('c98a5c', 'f0c795', min(max((p.z + .1) / .4, 0), 1)), False, None, .04)
    b.on('jet'); b.lathe([(.5, .0), (.34, .5), (.27, 1.2), (.3, 1.9), (.42, 2.6)], 10, deep(-.4, 2.9), None, True, (False, False)); b.on('cap')
    for i in range(6): t = tau * i / 6; b.lathe([(k * cos(e), k * .8 * sin(e)) for k in (.42,) for e in (-1.2, -.5, .2, .8, 1.3)], 7, lambda p: mix(MIDW, PALE, min(max((p.z - 2.3) / .7, 0), 1)), rot('Z', degrees(t)) @ at(.36, 0, 2.66 + .1 * (i % 2)), True, (True, True))
    b.lathe([(.4 * cos(e), .4 * sin(e)) for e in (-1.2, -.5, .2, .8, 1.3)], 9, PALE, at(0, 0, 3.), True, (True, True)); fly = []
    for i in range(10): n_ = 'drop.%d' % i; B[n_] = ('root', (0, 0, .1 * i), (0, 0, .1 * i + .3)); ball(b.on(n_), at(0, 0, .1 * i), .11 + .05 * (i % 3), 7); fly.append((n_, tau * i * .382, i / 10, r.uniform(1.1, 2.1)))
    rig = armature('Sand spring', B); out = [b.mesh('Sand spring water', water, rig), s.mesh('Sand spring sand', paint, rig)]
    def pose(k):
        t = k / 30; h = 1 + .16 * sin(tau * t) + .06 * sin(2 * tau * t + 1); M = {'root': Matrix(), 'jet': Matrix.Diagonal((1.06 - .1 * h + .04, 1.06 - .1 * h + .04, h, 1)), 'cap': Matrix.Translation(V((0, 0, 2.6 * h))) @ rot('Z', 120 * t) @ Matrix.Scale(1 + .12 * sin(tau * t + 2), 4) @ Matrix.Translation(-V((0, 0, 2.6)))}
        for i, (n_, a, t0, q) in enumerate(fly): u = (t0 + t) % 1; z = 2.7 + 2.4 * u - 5.2 * u * u; e = q * u + .25; s_ = ease(u / .1) * (1 - ease((u - .88) / .12)); M[n_] = Matrix.Translation(V((e * cos(a), e * sin(a), z))) @ Matrix.Scale(max(s_, .01), 4) @ Matrix.Translation(-V((0, 0, .1 * i)))
        return M
    clip(rig, 'Sand_Spring', 30, pose); return rig, out


# ---- What changes on the signs
def today():
    """Replaces 'Sign • next drop' for one wave: same boards, but somebody couldn't wait to paint it."""
    b = sign('drop'); F = at(0, -.14, 2.3) @ rot('X', 90)
    b.box((0, .02, .06), (3.9, .2, .04), RED, F @ rot('Z', 4), .02); b.box((0, -.03, .11), (3.7, .17, .04), RED, F @ rot('Z', -4), .02)
    G = at(.12, -.2, 1.42) @ rot('X', 90) @ rot('Z', -5); b.box((0, 0, 0), (4.5, 1.25, .1), FOAM, G, .04); words(b, G @ at(0, 0, .052), [('TODAY!', RED)], 3.9, .92, 0, 0, .05, True, .012)
    for x in (-2.02, 2.02): disc(b, G @ at(x, .38, .05), .085, 8, .05, BRASS[1])
    return b


def banner():
    """Hangs over the board on the Regatta's start, on both sides. Same origin as 'Regatta start'."""
    b = Batch(95)
    for s in (-1, 1):
        M = lock.face(s, s * .7, 0) @ at(0, 8.28, .24) @ rot('Z', -1.6); n = 18; w, h = 14.9, 2.16; z = lambda u: .07 * sin(u * 1.9) + .05; U = [-w / 2 + w * i / n for i in range(n + 1)]
        for v0, v1, c in ((-h / 2, -h / 2 + .2, GOLD), (-h / 2 + .2, h / 2 - .2, 'e0473a'), (h / 2 - .2, h / 2, GOLD)): b.add([(u, v, z(u)) for u in U for v in (v0, v1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], c, True, M, .01)
        b.add([(u, v, z(u) - .03) for u in U for v in (-h / 2, h / 2)], [[2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i] for i in range(n)], '9c2f33', True, M, .01)
        k = len(b.v); words(b, M @ at(0, 0, .02), [('STARTED!', FOAM)], 11., .98, 0, .33, .05, False, .03); words(b, M @ at(0, 0, .02), [('ONLY 115 YEARS LATE', GOLD)], 9., .46, 0, -.55, .05, False, .02); I = M.inverted()
        for i in range(k, len(b.v)): p = I @ b.v[i]; p.z += z(p.x); b.v[i] = M @ p
        for x in (-w / 2 + .25, w / 2 - .25): b.tube([(x, h / 2 - .1, .1), (x * .985, h / 2 + .55, -.1)], .05, 5, FOAM, M)
    return b


def notice():
    """Covers POSTPONED on the stand, so it says TODAY! UNTIL FURTHER NOTICE. Same origin as 'Regatta stand'."""
    b = Batch(96); G = at(0, -3.3, 0) @ FRONT @ at(-4.35, 1.33, .1) @ rot('Z', -1.8); plate(b, G, 0, 0, 8.5, 1.62, .1, FOAM, .10, .04); plate(b, G, 0, 0, 8.16, 1.3, .03, GREEN, .2); words(b, G @ at(0, 0, .23), [('TODAY!', GOLD)], 7.3, 1., 0, 0, .05, False, .02)
    for u in (-4.05, 4.05): disc(b, G @ at(u, .62, .2), .1, 8, .06, BRASS[1])
    return b


def flag():
    """The skeleton in the stand turns his flag round. Covers SOON! with NOW!, same origin as 'Regatta stand'."""
    b = Batch(97); R.fan(b, R.WHO[1], R.WHO[0]); v0, f0, v1, f1 = b.flag; q = Batch(98); q.v = b.v[v0:v1]; q.f = [tuple(i - v0 for i in f) for f in b.f[f0:f1]]; q.c = b.c[f0:f1]; q.sm = b.sm[f0:f1]; return q
