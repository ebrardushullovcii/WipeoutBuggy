"""Barry the barometer: a puffer fish on a post in front of the garage. The closer the storm tide is, the more air he holds."""
from kit import *

FISH = V((0, -.15, 4.95)); DIAL = V((0, -.34, 2.25)); RD = 1.72; LOD = (1, .42, .17, .07)
WORDS = [('SUNNY', 'ffc93c', 67.5), ('BREEZY', '7fd6c8', 22.5), ('UH-OH', 'ff9a3d', -22.5), ('BATH\nTIME', 'e2483f', -67.5)]          # needle: 0 is straight up, positive to the left of the picture
SKIN, BACK, BELLY, SPOT, INK, WHITE, WOOD = 'ffb92e', 'f0862a', 'fff2d2', 'c9651c', '1d2436', 'fffdf6', 'b98a5a'
EYE = {'L': V((.52, -.74, .38)), 'R': V((-.52, -.74, .38))}; ER = .40


def body_sdf(P):
    d = blob(P, (0, 0, 0), (1.0, 1.04, .94))
    for q in (-1, 1): d = smin(d, blob(P, (q * .56, -.58, -.22), (.42, .40, .36)), .22)                       # cheeks full of air
    return smin(d, blob(P, (0, .95, .05), (.34, .5, .30)), .3)


def spines(lod):
    """Short cones all over him. They sit on a bone of their own, so they slide out of his skin when he fills up."""
    s = Shape(); n = (64, 40, 16)[lod]
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = V((math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z))
        if d.y < -.52 and abs(d.x) < .78 and d.z > -.72 or d.y > .88: continue                            # not on his face
        c = V((d.x * .93, d.y * .96, d.z * .87)); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); g = loft([[V((cos(tau * j / 5) * r, sin(tau * j / 5) * r, h)) for j in range(5)] for r, h in ((.085, -.02), (.004, .30))], True, False); g.c = mix(SPOT, 'fff6df', np.repeat([0, 1], 5)); s.add(g.move(Matrix.Translation(c) @ q))
    return s


def fin(pts, thick, colour, tip):
    """A flat fin from points around its edge: a soft lens."""
    P = smooth([V((x, 0, z)) for x, z in pts], 2, True); mid = V(np.mean([tuple(p) for p in P], 0)); s = loft([[mid.lerp(p, k) + Y * h for p in P] for k, h in ((.01, -thick), (.55, -thick * .8), (1, 0), (.55, thick * .8), (.01, thick))], True, False); s.f = s.f if s.normals()[len(P)][1] < 0 else s.f[:, ::-1]; far = np.linalg.norm(s.v - s.v[np.argmin(np.linalg.norm(s.v, axis=1))], axis=1); s.c = mix(colour, tip, far / far.max()); return s


def fish(p, lod):
    m = toy_mat(); mv = Matrix.Translation(FISH); s = carve(body_sdf, (-1.2, -1.2, -1.1), (1.2, 1.6, 1.1), (.05, .07, .1, .14)[lod], int(2600 * LOD[lod]) + 60, 1); n = s.normals()
    c = mix(SKIN, BACK, (s.v[:, 2] * .7 + s.v[:, 1] * .5 - .15) / .8); c = mix(c, BELLY, np.clip((-s.v[:, 2] * 1.15 - s.v[:, 1] * .28 - .30) / .26, 0, 1)); r = random.Random(9)
    for _ in range(15):
        a = V((r.uniform(-1, 1), r.uniform(-.5, 1), r.uniform(.25, 1))).normalized(); w = r.uniform(.13, .24); c = mix(c, SPOT, .85 * np.clip((w - np.linalg.norm(s.v / np.linalg.norm(s.v, axis=1)[:, None] - np.array(a), axis=1)) / .05, 0, 1) * (s.v[:, 1] > -.55))
    for q in (-1, 1): c = mix(c, 'ff8a72', .6 * np.clip(1.3 - np.linalg.norm((s.v - (q * .72, -.88, -.18)) / (.26, .3, .2), axis=1), 0, 1))
    s.c = c; p.add(s.move(mv), m, 'body')
    if lod < 3: p.add(spines(lod).move(mv), m, 'spines', True)
    for s_ in ('L', 'R'):
        x = 1 if s_ == 'L' else -1; e = FISH + EYE[s_]; p.add(ball(e, ER, 3 if lod == 0 else 2 if lod < 3 else 1).paint(WHITE), m, 'eye.' + s_)
        for w, col, up, h in ((.24, '2b8f8a', 0, .012), (.155, INK, 0, .02), (.06, WHITE, 1, .03))[:3 if lod < 2 else 2]:
            look = V((-x * .16, -1, 0)).normalized(); u = look if not up else (look + V((-.24, 0, .28))).normalized(); q = u.to_track_quat('Y', 'Z').to_matrix(); k = (28, 14, 8, 6)[lod]
            g = loft([[e + (u * cos(t) + (q @ V((cos(tau * j / k), 0, sin(tau * j / k)))) * sin(t)) * (ER + h) for j in range(k)] for t in (w / ER, w / ER * .5, .001)], True, False); g.f = g.f if (g.normals() @ np.array(u)).mean() > 0 else g.f[:, ::-1]; p.add(g.paint(col), m, 'pupil.' + s_)
        if lod < 3: p.add(tube(smooth([e + V((-x * .33, -.20, .47)), e + V((0, -.26, .60)), e + V((x * .34, -.06, .42))], (6, 3, 2)[lod]), list(.035 + .06 * np.sin(np.linspace(.35, 2.9, 1 + 2 * (6, 3, 2)[lod]))), (9, 6, 4)[lod]).paint('9c4a12'), m, 'brow.' + s_)
        g = fin([(0, -.2), (.5, -.34), (.78, -.05), (.62, .24), (.06, .2)], .06, BACK, 'ffd76a')
        if x < 0: g.move(Matrix.Diagonal((-1, 1, 1, 1))); 
        p.add(g.move(Matrix.Translation(FISH + V((x * .93, -.12, -.12))) @ Matrix.Rotation(x * .35, 4, 'Z')), m, 'fin.' + s_)
    t = fin([(0, -.16), (.45, -.5), (.72, -.36), (.58, 0), (.72, .40), (.42, .5), (0, .16)], .07, BACK, 'ffd76a'); p.add(t.move(Matrix.Translation(FISH + V((0, 1.32, .06))) @ Matrix.Rotation(pi / 2, 4, 'Z')), m, 'tail')
    t = fin([(-.42, 0), (-.18, .36), (.22, .42), (.45, .1), (.4, -.06)], .06, BACK, 'ffd76a'); p.add(t.move(Matrix.Translation(FISH + V((0, .12, .90))) @ Matrix.Rotation(pi / 2, 4, 'Z')), m, 'body')
    k, q = (18, 12, 8, 6)[lod], (7, 5, 4, 3)[lod]; mid = FISH + V((0, -1.10, -.30)); rows = [[mid + V((cos(a) * (.17 + .075 * cos(b)), -.075 * sin(b), sin(a) * (.13 + .075 * cos(b)))) for b in [tau * j / q for j in range(q)]] for a in [tau * i / k for i in range(k + 1)]]                                        # lips pressed around his air
    s = loft(rows, True, False); mids = np.repeat([np.mean([tuple(v) for v in row], 0) for row in rows], q, 0); s.f = s.f if ((s.v - mids) * s.normals()).sum(1).mean() > 0 else s.f[:, ::-1]; p.add(s.paint('ff7a4d'), m, 'lips'); p.add(ball(mid + V((0, .05, 0)), (.17, .06, .13), 2 if lod < 2 else 1).paint('5c1626'), m, 'lips')


def dial(p, lod):
    m = toy_mat(); n = (10, 6, 3, 2)[lod]
    p.add(tube([V((0, 0, -1.2)), V((.03, 0, .8)), V((-.02, 0, 3.75))], [.21, .18, .19], (9, 7, 5, 4)[lod]).paint(WOOD), m, 'root')
    p.add(tube([V((0, 0, 3.66)), V((0, 0, 3.80))], .27, (14, 10, 6, 5)[lod]).paint('8f643c'), m, 'root')
    A = [pi * i / (4 * n) for i in range(4 * n + 1)]; edge = [(cos(a), sin(a)) for a in A]                     # half a disc, its front at y = 0
    rim = [DIAL + V((x * 1.94, .02, z * 1.94)) for x, z in edge] + [DIAL + V((-1.94, .02, -.52)), DIAL + V((1.94, .02, -.52))]; s = loft([rim, [v + Y * .26 for v in rim]], True, True); p.add(s.paint('8f643c'), m, 'root', True)
    for i, (word, colour, a0) in enumerate(WORDS):
        w = [pi * (1 - (i + k / n) / 4) for k in range(n + 1)]; g = loft([[DIAL + V((cos(a) * r, -.03, sin(a) * r)) for a in w] for r in (.02, RD)], False, False); g.f = g.f if g.normals()[-1][1] < 0 else g.f[:, ::-1]; p.add(g.paint(colour), m, 'root')
        if lod < 3:
            for j, line in enumerate(word.split('\n')):
                t = letters(line, .23, .03, min(lod + 1, 2)); a = radians(90 + a0); c = DIAL + V((cos(a) * 1.27 + (0, -.05, .05, 0)[i], -.035, sin(a) * 1.20 + ((.14, -.14)[j] if '\n' in word else 0))); wide = np.ptp(t.v[:, 0]); t.v[:, 0] *= min(1, (.86, .80, .80, .82)[i] / wide); p.add(t.paint(INK if i < 3 else WHITE).move(c), m, 'root', True)
    if lod < 3: t = letters('SEA', .22, .03, min(lod + 1, 2)); p.add(t.paint('fff1d8').move(DIAL + V((0, .0, -.36))), m, 'root', True)
    s = loft([[DIAL + V((x, y, z)) for y in (-.07, -.13)] for x, z in ((-.10, 0), (-.03, .92), (.03, .92), (.10, 0), (-.10, 0))], False, False); f = Shape([DIAL + V((x, -.13, z)) for x, z in ((-.10, 0), (.10, 0), (.03, .92), (-.03, .92))], [(0, 1, 2), (0, 2, 3)]); s.add(f); p.add(s.paint(INK), m, 'needle', True); p.add(ball(DIAL + V((0, -.09, 0)), (.16, .1, .16), 2 if lod < 2 else 1).paint('e2483f'), m, 'needle')


TIE = V((0, 0, 3.8)); KNOT = FISH + V((0, 0, -.86))
def string(p, lod):
    """The string he hangs on when he is so full that he floats."""
    n = (10, 6, 3, 1)[lod]; T = np.linspace(0, 1, n + 1); path = [TIE.lerp(KNOT, t) for t in T]; s = tube(path, .035, (5, 4, 3, 3)[lod]); t = np.clip((s.v[:, 2] - TIE.z) / (KNOT.z - TIE.z), 0, 1); p.add(s.paint('fff1d8'), toy_mat(), {'root': (1 - t) ** 1.5, 'knot': 1 - (1 - t) ** 1.5})


def barry(lod=0): p = Piece('Barry Barometer'); fish(p, lod); dial(p, lod); string(p, lod); return p


def barry_rig():
    B = {'root': ((0, 0, 0), None), 'needle': (DIAL, 'root'), 'fly': (FISH, 'root'), 'knot': (KNOT, 'fly'), 'body': (FISH, 'fly'), 'spines': (FISH, 'body'), 'lips': (FISH + V((0, -1.10, -.30)), 'body'), 'tail': (FISH + V((0, 1.25, .06)), 'body')}
    for s, x in (('L', 1), ('R', -1)): B['eye.' + s] = (FISH + EYE[s], 'body'); B['pupil.' + s] = (FISH + EYE[s], 'eye.' + s); B['brow.' + s] = (FISH + EYE[s] + V((0, -.2, .5)), 'body'); B['fin.' + s] = (FISH + V((x * .9, -.12, -.12)), 'body')
    return skeleton('Barry_Rig', B)


# ---------------------------------------------------------------- moves
def turn(x=0, y=0, z=0): return Quaternion(Z, radians(z)) @ Quaternion(Y, radians(y)) @ Quaternion(X, radians(x))


def pose(air, needle, look=(0, 0), flap=0, lift=0., tilt=(0, 0, 0), worry=None, wob=0., side=0., lips=1.):
    """air: 0 flat and calm, 1 a ball that could burst."""
    k = .74 + .50 * air + wob; worry = air if worry is None else worry; out = {'needle': (V(), turn(0, -needle), 1.), 'fly': (V((side, 0, lift - .30 * (1 - air))), turn(*tilt), 1.), 'body': (V(), Quaternion(), (k * (1 + .06 * air), k * (1.10 - .12 * air), k * (.86 + .16 * air))), 'spines': (V(), Quaternion(), .80 + .30 * min(1, air * 1.15)), 'lips': (V((0, .05 * air, 0)), Quaternion(), (lips * (1.15 - .30 * air), 1, lips * (1.0 - .25 * air))), 'tail': (V(), turn(0, 0, 16 * sin(flap)), 1.), 'knot': (V((0, 0, .86 * (1 - k))), Quaternion(), 1.)}
    for s, x in (('L', 1), ('R', -1)):
        e = (1.02 + .20 * worry) / (1 + .22 * air); out['eye.' + s] = (V(), Quaternion(), e); out['pupil.' + s] = (V(), turn(-look[1], 0, look[0]), 1.); out['brow.' + s] = (V((0, 0, .02 + .09 * worry)), turn(0, x * (4 + 22 * worry)), 1.); out['fin.' + s] = (V(), turn(0, x * (12 + 26 * sin(flap * 2 + .4)), 0), 1 - .15 * air)
    return out


STAGE = [(0., 67.5), (.33, 22.5), (.68, -22.5), (1., -67.5)]; FLOAT = 1.0
def idle(f): a = tau * f / 60; return pose(.02 + .03 * sin(a), 67.5 + 2 * sin(2 * a), (16 * sin(a), 0), a * 2, .03 * sin(a), (0, 3 * sin(a), 0), .1)


def puff(f):
    """Frame 1, 31, 61 and 91 are the four stages. Between them he takes a gulp."""
    i = min(2, int(f // 30)); t = f / 30 - i; (a, n), (b, m) = STAGE[i], STAGE[i + 1]; g = ease((t - .30) / .32); over = .10 * sin(pi * min(1, max(0, (t - .30) / .6))); gulp = sin(pi * min(1, t / .34)); needle = n + (m - n) * ease((t - .35) / .35) + 7 * sin(tau * 2 * t) * t * (1 - t) * 4 * (t > .6)
    air = a + (b - a) * g; lift = FLOAT * ease((f - 72) / 16); return pose(air + over - .06 * gulp, needle, (0, 14 * sin(pi * t)), f * .5 * min(1, t * (1 - t) * 6), lift, (-10 * gulp, 0, 0), max(a, air), 0, 0, 1 + .55 * gulp * (t < .34))


def hold(f):
    """Full to the brim, on his string, and he must not breathe out."""
    a = tau * f / 60; return pose(1. + .018 * sin(6 * a), -67.5 + 2.5 * sin(8 * a), (20 * sin(a), 6 * sin(2 * a)), a * 6, FLOAT + .10 * sin(a), (3 * sin(2 * a), 5 * sin(a), 0), 1.05, 0, .10 * sin(a))


def pop(f):
    """Pffft: he lets go, flies three rounds like a balloon and comes down flat and dizzy on his post."""
    k = ease((f - 5) / 46); a = 1 - k; u = min(1, max(0, (f - 5) / 47)); w = tau * 3 * u ** .9; r = 1.7 * sin(pi * u) ** .7; h = FLOAT * (1 - u) + 2.1 * sin(pi * u) ** .8; fl = 0 < u < 1
    p = pose(a, -67.5 + 135 * ease((f - 6) / 40) + 6 * sin(f) * (1 - u), (0, 0) if u < 1 else (24 * sin(f * .8) * (1 - (f - 52) / 23), 18 * cos(f * .8) * (1 - (f - 52) / 23)), f * 1.3, h, (0, 0, 0), 1 - .9 * ease((f - 55) / 18), 0, 0, 1.7 if fl else 1.); d = .16 * sin(pi * min(1, max(0, (f - 52) / 12)))
    p['fly'] = (p['fly'][0] + V((r * sin(w), -r * .55 * (1 - cos(w)), .55 * r * sin(2 * w) - d)), turn(28 * sin(w) if fl else 0, -360 * 3 * ease(u), 24 * sin(w) if fl else 0), 1.); o, q, s = p['body']; p['body'] = (o, q, (s[0] * (1 + d), s[1], s[2] * (1 - 1.6 * d))); return p


def barry_clips(rig): clip(rig, 'Barry_Idle', 60, idle, True); clip(rig, 'Barry_Puff', 90, puff, False); clip(rig, 'Barry_Hold', 60, hold, True); clip(rig, 'Barry_Pop', 75, pop, False)
