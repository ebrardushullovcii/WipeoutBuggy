"""What stands round the valley: mountains, the village, the hotel, clouds. Outside the ground the car can reach, only to look at."""
from kit import *
from scipy.ndimage import gaussian_filter


class Crags:
    """Sharp ridges from a few layers of noise. The same numbers every time."""
    def __init__(s, seed): s.g = [np.random.default_rng(seed + k).uniform(-1, 1, (64, 64)) for k in range(6)]

    def at(s, k, x, y):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = s.g[k]; q = lambda a, b: g[(j + b) % 64, (i + a) % 64]
        return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v

    def ridge(s, x, y, size):
        x, y = np.asarray(x, float) + 60 * s.at(5, x / 310., y / 310.), np.asarray(y, float) + 60 * s.at(4, x / 290. + 9, y / 290.); out = 0; w = 1; total = 0
        for k in range(5): r = (1 - abs(s.at(k, x / size * 2.03 ** k + 7 * k, y / size * 2.03 ** k + 3 * k))) ** 2; out = out + r * w * (1 if k == 0 else (out / total) ** .7); total += w; w *= .52
        return out / total


PEAKS = [(118, 1080, 300, 250), (64, 1240, 330, 220), (12, 1150, 300, 240), (203, 1200, 320, 230), (300, 1220, 330, 250), (158, 1500, 380, 330)]     # degrees, metres from the tank, how wide, how much higher than the rest


def mountains(m, plan, ht):
    """A closed range all round, rock where it's steep. In four pieces, so the game can leave out what's behind you."""
    e = rays(plan, len(edge(plan)) // 2); n = len(e); out = np.r_[225, 300, 380, 440, np.arange(490, 1300, 27), np.arange(1300, 2100, 95)]; c = Crags(77); G = []
    for d in out:
        xy = np.array([(x + x / hypot(x, y) * d, y + y / hypot(x, y) * d) for x, y in e]); base = np.array([height(u, v, x, y, d, ht) for (u, v), (x, y) in zip(xy, e)]); on = np.clip((d - 400) / 520, 0, 1); on = on * on * (3 - 2 * on) * np.clip((2300 - d) / 700, .25, 1); r = c.ridge(xy[:, 0], xy[:, 1], 390.); z = base - (3 if d < 260 else 0) + on * (430 * np.clip(r - .34, 0, 1) ** 1.25 * 1.5)
        for deg, far_, wide, more in PEAKS: q = np.hypot(xy[:, 0] - far_ * cos(radians(deg)), xy[:, 1] - far_ * sin(radians(deg))) / wide; z += on * more * np.clip(1 - q, 0, 1) ** 1.35 * (.75 + .5 * c.ridge(xy[:, 0] * 1.3, xy[:, 1] * 1.3, 210.))
        G.append(np.c_[xy, z])
    # Rays and rings lie too far apart for the finest ridges. Without this they turn into needles.
    G = np.array(G); Z = gaussian_filter(G[..., 2], (.35, .95), mode=('nearest', 'wrap')); k = np.clip((np.array(out) - 420) / 120, 0, 1)[:, None]; G[..., 2] += (Z + .35 * (Z - gaussian_filter(Z, (2.5, 5), mode=('nearest', 'wrap'))) - G[..., 2]) * k; parts = {}; r = Random(5)
    for part in range(4):
        a, b_ = n * part // 4, n * (part + 1) // 4; w = b_ - a + 1; P = [tuple(G[j, (a + i) % n]) for j in range(len(out)) for i in range(w)]; Q = [V(p) for p in P]; F = []; C = []
        for j in range(len(out) - 1):
            for i in range(w - 1):
                q = [j * w + i + 1, j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1]
                for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                    nn = (Q[f[1]] - Q[f[0]]).cross(Q[f[2]] - Q[f[0]]).normalized(); mid = sum((Q[k] for k in f), V()) / 3; up = nn.z + .10 * sin(mid.x * .021 + mid.z * .05) + r.uniform(-.05, .05); rock = min(1, max(0, (.64 - up) / .12)) * min(1, max(0, (out[j] - 470) / 120)); band = .5 + .5 * sin(mid.z * .085 + 2 * sin(mid.x * .006) + mid.y * .004); F.append(f); C.append(mix(mix('dbe7f7', 'f6f7fb', r.random()), mix('66769a', '939db4', band), rock))
        b = Kit(300 + part); b.add(P, F, C, False, None, .02); parts['Mountains %d' % (part + 1)] = b.save('Mountains %d' % (part + 1), m['stone'])
    return parts


def edge(plan):
    X0, X1, Y0, Y1 = plan['extent']; e = []
    for (x0, y0), (x1, y1) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))): n = int(max(abs(x1 - x0), abs(y1 - y0))) // 5; e += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return e


def rays(plan, n):
    """Where n even rays from the tank leave the ground. Uneven ones crowd at the corners and pull the peaks there into needles."""
    X0, X1, Y0, Y1 = plan['extent']; e = []
    for i in range(n): c, s = cos(2 * pi * i / n - 2.4), sin(2 * pi * i / n - 2.4); k = min((X1 if c > 0 else X0) / c if c else 1e9, (Y1 if s > 0 else Y0) / s if s else 1e9); e.append((c * k, s * k))
    return e


def chalet(m, k):
    b = Kit(320 + k); g = Kit(330 + k); w, d, h = [(9, 11, 6.2), (8, 9, 5.4), (11, 12, 7.4)][k]; col = [WOOD, 'b5743f', '9a5a34'][k]; b.box((0, 0, 1.2), (w, d, 3.4), 'dfe4ec', None, .1); b.box((0, 0, (h + 2.9) / 2), (w + .3, d + .3, h - 2.9), col, None, .08)
    for z in np.arange(3.2, h, .55): b.box((0, 0, z), (w + .42, d + .42, .1), DARKWOOD, None, .02)
    e = w / 2 + 1.5; R = 3.4 + k * .3; T = d / 2 + 1.5
    for f in (-1, 1): L = hypot(e, R); M = at(f * e / 2, 0, h + R / 2 - .1) @ rot('Y', f * degrees(atan2(R, e))); b.box((0, 0, 0), (L, 2 * T, .28), DARKWOOD, M, .05); b.pillow(0, 0, .12, L, 2 * T, .75, M, 8, 10, .05, k + f)
    for y, f in ((-(d + .3) / 2, -1), ((d + .3) / 2, 1)): b.add([(-w / 2 - .1, y, h - .1), (w / 2 + .1, y, h - .1), (0, y, h + R * w / (2 * e) + .5)], [(0, 1, 2) if f < 0 else (2, 1, 0)], col)
    for f in (-1, 1):
        for x in (-w * .27, w * .27):
            for z in (1.7, 4.5): y = f * (d / 2 + .16); b.box((x, y, z), (1.7, .16, 1.5), CREAM, None, .04); g.box((x, y + f * .06, z), (1.35, .1, 1.15), WARM, None, .02); b.box((x, y + f * .12, z), (.1, .06, 1.15), CREAM, None, .01); [b.box((x + s_ * 1.1, y, z), (.5, .14, 1.5), [RED, TEAL, BLUE][k], None, .03) for s_ in (-1, 1)]
        b.box((0, f * (d / 2 + .8), 3.25), (w + .6, 1.4, .16), DARKWOOD, None, .03); b.box((0, f * (d / 2 + 1.45), 4.), (w + .6, .1, .14), DARKWOOD, None, .02); [b.box((-w / 2 + i * w / 9, f * (d / 2 + 1.45), 3.62), (.36, .08, .7), WOOD, None, .02) for i in range(10)]
    b.box((w * .28, d * .2, h + 2.6), (1.1, 1.1, 3.2), 'b9bfca', None, .06); b.pillow(w * .28, d * .2, h + 4.15, 1.2, 1.2, .4, None, 5, 5, .1, 2); return {'Chalet %d' % k: b.save('Chalet %d' % k, m['timber']), 'Chalet %d windows' % k: g.save('Chalet %d windows' % k, m['lamp'])}


def church(m):
    b = Kit(340); g = Kit(341); b.box((0, 0, 4), (9, 16, 9), 'f1ead9', None, .1); b.box((0, -10, 9), (6, 6, 19), 'f1ead9', None, .1)
    for f in (-1, 1): L = hypot(5.4, 5); M = at(f * 2.7, 0, 10.9) @ rot('Y', f * degrees(atan2(5, 5.4))); b.box((0, 0, 0), (L, 17, .3), DARKWOOD, M, .05); b.pillow(0, 0, .12, L, 17, .7, M, 7, 10, .05, 2 + f)
    b.lathe([(4.6, 18.3), (3.9, 19.6), (2.6, 21.4), (2.9, 23.2), (2.3, 25), (.9, 27), (.35, 30), (0, 31.5)], 8, ['c8413a', 'd84f45', 'c8413a', 'c8413a', 'd84f45', 'c8413a', YELLOW], at(0, -10), False, (False, False), pi / 8)
    for deg in range(0, 360, 90): Q = at(0, -10, 15.2) @ rot('Z', deg) @ at(0, -3.05, 0) @ rot('X', 90); b.lathe([(1.7, 0), (1.7, .12)], 20, [CREAM], Q, False); b.box((0, .55, .16), (.2, 1.1, .06), NAVY, Q, .01); b.box((.35, 0, .16), (.8, .2, .06), NAVY, Q, .01)
    for f in (-1, 1):
        for y in (-3, 1, 5): g.box((f * 4.52, y, 4.6), (.1, 1.3, 3.2), WARM, None, .02)
    return {'Church': b.save('Church', m['enamel']), 'Church windows': g.save('Church windows', m['lamp'])}


def hotel(m):
    """The front desk of Hotel Igloo: a palace of blocks, with a sign you can read from the tank. It looks to -X."""
    b = Kit(350); g = Kit(351); r = Random(5); tint = lambda: mix('b7d6f3', 'edf6fe', r.random())
    def wall(x0, y0, x1, y1, z1, holes=()):
        L = hypot(x1 - x0, y1 - y0); a = degrees(atan2(y1 - y0, x1 - x0)); T = at(x0, y0) @ rot('Z', a); k = 0; z = -6.
        while z < z1:
            u = -1.2 if k % 2 else 0
            while u < L:
                a0, a1 = max(u, 0), min(u + 2.4, L); mid = (a0 + a1) / 2
                if a1 - a0 > .3 and not any(h0 < mid < h1 and z + .7 < ht_ for h0, h1, ht_ in holes): b.box((mid, 0, z + .7), (a1 - a0 - .06, 1.4, 1.34), tint(), T, .12)
                u += 2.4
            z += 1.4; k += 1
    def tower(x, y, rad, h, roof):
        n = 16; k = 0; z = -6.
        while z < h:
            for i in range(n): a = tau * (i + .5 * (k % 2)) / n; win = 2 < z < h - 3 and k % 4 == 2 and i % 4 == 0; (g if win else b).box((rad, 0, z + .75), (1.3, tau * rad / n * .97, 1.44), WARM if win else tint(), at(x, y) @ rot('Z', degrees(a)), .12)
            z += 1.5; k += 1
        b.lathe([(rad + 1.6, h), (rad + 1.7, h + .5), (rad * .75, h + roof * .45), (rad * .3, h + roof * .8), (0, h + roof)], 18, snowy(None, h - 1, h + roof * .7), at(x, y), True, (True, False)); b.icicles((x - rad - 1, y - rad, h), (x - rad - 1, y + rad, h), 8, 2.2, None, int(h)); b.tube([(x, y, h + roof - .4), (x, y, h + roof + 4)], .14, 6, IRON); b.add([(x, y, h + roof + 4), (x, y, h + roof + 2.2), (x, y + 3.4, h + roof + 3.2)], [(0, 1, 2)], RED)
    wall(0, -20, 0, 20, 13, [(17, 23, 6.)]); wall(12, -20, 12, 20, 13); wall(0, -20, 12, -20, 13); wall(0, 20, 12, 20, 13); b.pillow(6, 0, 12.6, 15, 42, 3.2, None, 10, 16, .05, 3); tower(0, -21, 5, 19, 9); tower(0, 21, 5, 19, 9); tower(9, 0, 7, 25, 11)
    for y in (-14, -9.5, 9.5, 14):
        for z in (4., 9.): g.box((-.72, y, z), (.12, 1.9, 2.2), WARM, None, .04)
    g.box((-.1, 0, 2.), (.3, 7., 11.), 'ffdf9e'); b.tube([(-1., -3.4, -3), (-1., -3.4, 4.5)] + [(-1., -3.4 * cos(t), 4.5 + 3.2 * sin(t)) for t in np.linspace(.2, pi - .2, 9)] + [(-1., 3.4, 4.5), (-1., 3.4, -3)], .55, 8, RED); b.box((-6, 0, -.1), (12, 5, .2), RED, None, .04)
    b.board(34, 8.6, [('HOTEL IGLOO', 4.1, None), ('ROOMS WITH ICE', 1.7, YELLOW)], at(-2.4, 0, 20.5) @ rot('Z', -90) @ rot('X', 90), NAVY, CREAM, YELLOW, .5, True, 3)
    for y in (-15, -5, 5, 15): b.box((-1.6, y, 15.6), (.6, .6, 5), IRON, None, .08)
    for i in range(18): g.lathe([(.3, 0), (.42, .3), (.2, .62)], 7, [WARM], at(-2.7, -16.5 + i * 33 / 17, 25.0), True)
    return {'Hotel front': b.save('Hotel front', m['glaze']), 'Hotel front lamps': g.save('Hotel front lamps', m['lamp'])}


def judges(m):
    """The judges' tower beside the ski jump. All three have fallen asleep on a 2. It looks to -X."""
    b = Kit(360); g = Kit(361)
    for x in (-3, 3):
        for y in (-4, 4): b.log((x, y, -14), (x * .85, y * .85, 15), .4, DARKWOOD)
    for z in (0, 5, 10):
        for y in (-3.8, 3.8): b.log((-3, y, z), (3, y, z + 4.6), .18, WOOD)
        for x in (-2.9, 2.9): b.log((x, -3.8, z), (x, 3.8, z + 4.6), .18, WOOD)
    b.box((0, 0, 15.2), (9, 11, .5), DARKWOOD, None, .08); b.box((.6, 0, 18), (6.6, 9.6, 5.2), 'd9412f', None, .1); b.pillow(0, 0, 20.8, 9.6, 12, 1.3, None, 9, 10, .08, 4); b.icicles((-4.9, -5.8, 20.7), (-4.9, 5.8, 20.7), 14, 1.3, None, 2)
    for y, t in ((-3.1, '2'), (0, '2'), (3.1, '2.5')): g.box((-2.75, y, 18.6), (.12, 2.5, 2.), WARM, None, .03); b.board(2.1, 1.7, [(t, 1.05, None)], at(-4.5, y, 17.) @ rot('Z', -90) @ rot('X', 90), CREAM, NAVY, NAVY, .1, False)
    b.box((-4.4, 0, 15.95), (.14, 11, 1.2), CREAM, None, .04); return {"Judges' tower": b.save("Judges' tower", m['timber']), "Judges' tower lamps": g.save("Judges' tower lamps", m['lamp'])}


def cloud(m, k):
    b = Kit(370 + k)
    for x, w, h in ((0, 1., 1.), (-.85, .62, .62), (.9, .7, .7), (.3, .5, 1.35))[:3 + k % 2]: b.lathe([(1.02 * w * 42 * cos(q), max(0, sin(q)) * 13 * h) for q in np.linspace(0, 1.5, 7)], 18, lambda p: mix('d5e2f6', 'fffaf0', min(max(p.z / 11, 0), 1)), at(x * 42, 0), True, (True, True), 0, .42)
    return b.save('Winter cloud %d' % k, m['cloud'])


def rim(m, plan, ht):
    """Snow goes on past the edge of the ground, up to the feet of the mountains. Shares its points with the ground's edge."""
    e = edge(plan)
    out = [0, 6, 14, 26, 44, 70, 104, 150, 200, 255]; P = []; n = len(e); b = Kit(380)
    for d in out:
        for x, y in e: l = hypot(x, y); u, v = x + x / l * d, y + y / l * d; P.append((u, v, height(u, v, x, y, d, ht)))
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i][::-1] for j in range(len(out) - 1) for i in range(n)]
    b.add(P, F, lambda p: mix(mix('d2e0f3', 'eef3fa', .5 + .5 * sin(p.x * .021 + sin(p.y * .03))), 'c3d6f0', .35 * (.5 + .5 * sin(p.y * .017 + 2))), True, None, 0); o = b.save('Far snow', m['snow']); return o


def height(u, v, x, y, d, ht):
    t = min(1, d / 60); wave = 7 * sin(u * .021 + 1.3 * sin(v * .013)) + 5 * sin(v * .027 + u * .008); return ht(x, y) - (.02 if d == 0 else 0) + t * wave * .8 + max(0, d - 40) * .16 * min(1, 700 / max(d, 1)) - (0 if d < 700 else (d - 700) * .11)
