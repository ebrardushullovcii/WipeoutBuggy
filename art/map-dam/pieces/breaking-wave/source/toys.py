"""What the wave brings back. It is a bubble bath, so: a fish on the king's soap, his bottle of bubble bath, and the sign about the lost lake."""
from foam import *

SURF = 60


def rounded(size, r, seg=4):
    """A box with round edges."""
    a, b, c = (q / 2 - r for q in size); s = Shape(*ico(3)); v = s.v; s.v = np.sign(v) * (np.abs(v) > 1e-6) * (a, b, c) + v * r; return s


# ---------------------------------------------------------------- the fish that surfs on a bar of soap
FISH = {'root': ((0, 0, 0), None), 'soap': ((0, 0, .1), 'root'), 'fish': ((0, .1, .75), 'soap'), 'body': ((0, .15, 1.7), 'fish'), 'cap': ((0, .15, 4.35), 'body'), 'fin.L': ((1.12, .05, 2.75), 'body'), 'fin.R': ((-1.12, .05, 2.75), 'body')}


def soap():
    s = Shape(); n = 44; rings = []
    for z, k in ((-.62, .80), (-.56, .9), (-.36, .985), (0, 1.03), (.36, .985), (.56, .9), (.62, .80), (.56, .74), (.53, .6)):
        rings.append([V((math.copysign(abs(cos(a)) ** .55, cos(a)) * 1.75 * k, math.copysign(abs(sin(a)) ** .55, sin(a)) * 3.1 * k, z)) for a in [tau * j / n for j in range(n)]])
    s = loft(rings); s.c = mix('f2b632', 'ffe88a', (s.v[:, 2] + .5) / .9); return s


def soap_surfer(lod=0):
    k = (1, .45, .17, .055)[lod]; p = Piece('Soap Surfer'); m, f = toy_mat(), foam_mat(); OR, DEEP, CREAM = 'ff8a3d', 'e2562f', 'fff1d8'
    if lod < 2: p.add(soap(), m, 'soap')
    else: p.add(rounded((3.5, 6.1, 1.2), .5).paint('ffdf72') if lod == 2 else loft([[V((x * 1.7, y * 3., z)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for z in (-.6, .6)]).paint('ffdf72'), m, 'soap')
    if lod < 2:
        e = 2 / .55; rim = lambda q, across, along: across * 1.012 * max(0, 1 - (abs(q) / along) ** e) ** (1 / e)
        for turn, across, along, wide in ((0, 3.1, 1.75, 2.45), (pi / 2, 1.75, 3.1, 3.4), (-pi / 2, 1.75, 3.1, 3.4)):      # on the end in front and on both long sides
            w = letters('KING SIZE', .58, .12, lod); w.v[:, 0] *= wide / np.ptp(w.v[:, 0]); w = bend(w, lambda x, y, z: (x, y - rim(x, across, along * 1.03), z + .1)); p.add(w.paint('d9641f').move(Matrix.Rotation(turn, 4, 'Z')), m, 'soap', True)
    # body: one skin from the head to the tail he stands on
    s = Shape().add(ball((0, .1, 2.2), (1.28, 1.12, 1.35), 3), ball((0, .0, 3.15), (1.2, 1.08, 1.05), 3), ball((0, .3, 1.1), (.66, .62, .8), 3), ball((0, .35, .55), (.42, .45, .55), 3))
    for q in (-1, 1): s.add(tube(smooth([(0, .3, .42), (q * .55, .0, .16), (q * 1.05, -.55, .06), (q * 1.3, -1.05, .05)], 5), [.36, .38, .42, .47, .5, .53, .55, .56, .57, .57, .56, .53, .48, .4, .28, .1], 10, flat=1.).move(Matrix.Diagonal((1, 1, .42, 1))))
    body = sculpt(s, .075, int(3000 * k), 2); body.move((0, .0, .72)); z = body.v[:, 2]; front = np.clip((-body.v[:, 1] - .12 - .0 * z) / .35, 0, 1) * np.clip((3.35 - z) / .3, 0, 1) * np.clip((z - 1.25) / .3, 0, 1) * np.clip((1.02 - np.abs(body.v[:, 0])) / .2, 0, 1); a = shade(body, .8) if lod < 2 else np.ones(len(z)); body.c = mix(mix(mix(OR, DEEP, np.clip((body.v[:, 1] - .55) / .5, 0, 1) + np.clip((1.15 - z) / .4, 0, .8)), CREAM, front), 'b8431f', .5 * np.clip((.75 - a) / .6, 0, 1))
    body.v += (0, .1 - .1, 0); p.add(body, m, 'body'); on = Skin(body)
    if lod < 3:
        E = ((-.52, 4.12), (.52, 4.12)); r = .5
        for i, (x, y) in enumerate(E):
            c = on.at(x, y) + V((0, .20, 0)); p.add(ball(c, (r, r * .92, r * 1.12), 3 if lod == 0 else 2).paint('ffffff'), m, 'body'); look = V((x * -.10, -1, -.12)).normalized()
            for w, col, up in ((.30, '1c7f8a', .0), (.185, '16242c', .0), (.075, 'ffffff', .14)):
                u = look if not up else (look + V((-.16, 0, .20))).normalized(); q = u.to_track_quat('Y', 'Z').to_matrix(); n = 18 if lod == 0 else 9; rr = r * .985; lift = {.30: .022, .185: .036, .075: .05}[w]
                rings = [[c + V(((d := (u * cos(t) + (q @ V((cos(tau * j / n), 0, sin(tau * j / n)))) * sin(t)).normalized()).x * (rr + lift), d.y * (rr * .92 + lift), d.z * (rr * 1.12 + lift))) for j in range(n)] for t in (w / r, w / r * .5, .001)]; g = loft(rings, True, False); g.f = g.f if (g.normals() @ np.array(u)).mean() > 0 else g.f[:, ::-1]; p.add(g.paint(col), m, 'body')
        # a wide laughing mouth, well below the eyes
        top = [(x, 3.36 + .16 * (abs(x) / .82) ** 2) for x in np.linspace(-.82, .82, 13)]; low = [(.82 * cos(t), 3.50 - .74 * sin(t) ** .8) for t in np.linspace(0, pi, 15)[1:-1]]; edge = top + low; p.add(on.patch(edge, .03, '7a1f2b'), m, 'body')
        if lod < 2:
            p.add(on.patch([(.44 * cos(t), 2.98 + .19 * sin(t)) for t in np.linspace(0, tau, 17)[:-1]], .07, 'ff7f7a', 3), m, 'body'); teeth = [(x, 3.37 + .16 * (abs(x) / .82) ** 2) for x in np.linspace(-.62, .62, 9)]; p.add(on.patch(teeth + [(x, 3.20 + .20 * (abs(x) / .82) ** 2) for x in np.linspace(.56, -.56, 9)], .075, 'ffffff', 3), m, 'body')
            p.add(on.line(edge + edge[:2], .085, 'f2602f', .02), m, 'body')
            for q in (-1, 1): p.add(on.patch([(q * .96 + .17 * cos(t), 3.66 + .15 * sin(t)) for t in np.linspace(0, tau, 13)[:-1]], .015, 'ff5f4a', 3), m, 'body')
    # fins up in the air like arms
    for q, side in ((1, 'fin.L'), (-1, 'fin.R')):
        s = Shape(); root = V((q * 1.0, .1, 2.72))
        for a, L in ((62, 1.75), (36, 1.95), (10, 1.6)): d = V((q * cos(radians(a)), -.12, sin(radians(a)))); s.add(tube([root + d * L * t for t in np.linspace(0, 1, 8)], [.2, .27, .32, .35, .35, .32, .25, .1], 8, up=Y))
        g = sculpt(s, .07, int(560 * k), 1) if lod < 3 else sculpt(s, .1, 40); d = np.linalg.norm(g.v - np.array(root), axis=1); g.c = mix(DEEP, 'ffb04a', d / 1.7); p.add(g, m, side)
    s = Shape()
    for y, z, h in ((1.0, 3.5, .8), (1.1, 3.1, 1.05), (1.15, 2.7, 1.05), (1.1, 2.3, .8)): s.add(tube([(0, y - .45, z - .1), (0, y + .1 * h, z + .05), (0, y + h * .55, z + .22 * h), (0, y + h * .9, z + .5 * h)], [.24, .24, .19, .07], 8, up=X))
    if lod < 3: p.add(sculpt(s, .07, int(300 * k), 1).paint(DEEP), m, 'body')
    # the shower cap: a puffy dome with a frill, polka dots and a little duck's worth of style
    C = Matrix.Translation(V((0, .26, 4.50))) @ Matrix.Rotation(radians(-20), 4, 'X'); n = (40, 20, 12, 8)[lod]; rings = [[V((r_ * (1 + .035 * cos(10 * tau * j / n) * w) * cos(tau * j / n), r_ * (1 + .035 * cos(10 * tau * j / n) * w) * sin(tau * j / n), h)) for j in range(n)] for r_, h, w in ((1.02, .1, 0), (1.2, .16, 1), (1.42, .42, 1), (1.46, .75, .9), (1.28, 1.12, .7), (.92, 1.38, .4), (.45, 1.52, .1), (.05, 1.55, 0))]
    cap = loft(rings); cap.c = mix('128c93', '3fd0c6', cap.v[:, 2] / 1.4); p.add(cap.copy().move(C), m, 'cap'); fr = [[V((r_ * cos(tau * j / (2 * n)), r_ * sin(tau * j / (2 * n)), h + (.10 * sin(14 * pi * j / n) if e else 0))) for j in range(2 * n)] for r_, h, e in ((1.06, .16, 0), (1.5, -.04, 1), (1.53, -.1, 1), (1.04, .03, 0))]; p.add(loft((fr + fr[:1])[::-1], True, False).paint('fff1d8').move(C), m, 'cap')
    if lod < 2:
        t = BVHTree.FromPolygons(cap.v.tolist(), cap.f.tolist()); r = random.Random(3)
        for i in range(17):
            a = i * 2.399; e = asin_ = math.asin(min(1, .30 + .68 * i / 17)); d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); h = t.ray_cast(V((0, 0, .35)) + d * 5, -d)
            if h[0] is None: continue
            q = h[1].to_track_quat('Z', 'Y').to_matrix(); R = .19 + .03 * (i % 3); ring = lambda k_, z_: [t.find_nearest(h[0] + q @ V((cos(tau * j / 10) * R * k_, sin(tau * j / 10) * R * k_, 0)))[0] + h[1] * z_ for j in range(10)]; g = loft([ring(1, .0), ring(.92, .03), ring(.4, .036), ring(.01, .038)], True, False); p.add(g.paint('ffd23f').move(C), m, 'cap')
    if lod < 3:                                   # suds round the soap
        s = Shape(); r = random.Random(9)
        for i in range(30): a = tau * i / 30; q = r.uniform(.28, .55); s.add(ball((math.copysign(abs(cos(a)) ** .6, cos(a)) * 1.95, math.copysign(abs(sin(a)) ** .6, sin(a)) * 3.3, r.uniform(-.85, -.62)), q, 2))
        for i, (x, y, q) in enumerate(((-1.2, 1.9, .34), (-.8, 2.2, .24), (1.15, -2.2, .28), (.2, 2.5, .3))): s.add(ball((x, y, .62), (q, q, q * .7), 2))
        p.add(froth_paint(sculpt(s, .1, int(1300 * k), 1, 1), .6), f, 'soap')
    return p


def soap_rig(): return skeleton('SoapSurfer_Rig', FISH)
def soap_pose(f):
    t = tau * f / SURF; r = lambda x=0, y=0, z=0: Quaternion(Z, radians(z)) @ Quaternion(Y, radians(y)) @ Quaternion(X, radians(x)); return {
        'soap': (V((0, 0, .14 * sin(t * 2))), r(5 * sin(t * 2 + .8), 7 * sin(t)), 1), 'fish': (V((0, 0, .05 * sin(t * 2 + 2))), r(-4 + 4 * sin(t * 2 + 2.4), -10 * sin(t - .35), 9 * sin(t + .5)), 1), 'body': (V(), r(4 * sin(t * 2), -8 * sin(t - .9)), 1),
        'cap': (V((0, 0, .07 * max(0, sin(t * 2 - .6)))), r(4 * sin(t * 2 - 1), 6 * sin(t - 1.6)), 1), 'fin.L': (V(), r(0, -14 * sin(t - .9) - 9 * sin(t * 3)), 1), 'fin.R': (V(), r(0, -14 * sin(t - .9) + 9 * sin(t * 3 + 1)), 1)}


# ---------------------------------------------------------------- his bottle of bubble bath
def crown(c, r, h, n=5):
    seg = n * 6; low, top, inn = [], [], []
    for j in range(seg): a = tau * j / seg; w = abs(((j / 6) % 1) * 2 - 1); d = V((cos(a), sin(a), 0)); low.append(V(c) + d * r); top.append(V(c) + d * r * 1.12 + Z * h * (.45 + .55 * w)); inn.append(V(c) + d * r * .98 + Z * h * (.42 + .52 * w))
    return loft([low, top, inn, [V(c) + (q - V(c)) * .82 + Z * .02 for q in low]], True, False).add(*[ball(top[6 * i] + Z * .09 * h, .13 * h, 1) for i in range(n)])


def bottle(lod=0):
    k = (1, .45, .17, .055)[lod]; p = Piece('Bubble Bath Bottle'); m = toy_mat(); n = (48, 24, 14, 8)[lod]; wide, deep = 1.9, 1.25; tilt = Matrix.Translation(V((0, 0, .2))) @ Matrix.Rotation(radians(-17), 4, 'Y') @ Matrix.Rotation(radians(6), 4, 'X')
    sec = [(.86, -2.5), (.97, -2.4), (1., -2.1), (1., .2), (1., 2.4), (.97, 2.9), (.84, 3.35), (.6, 3.65), (.42, 3.8), (.36, 3.95), (.36, 4.35), (.42, 4.38), (.42, 4.55), (.3, 4.55), (.28, 4.2)]; o = lambda r_, a, z, off=0: V((math.copysign(abs(cos(a)) ** .8, cos(a)) * (wide * r_ + off), math.copysign(abs(sin(a)) ** .8, sin(a)) * ((deep if r_ > .6 else deep + (wide - deep) * min(1, (.75 - r_) / .35)) * r_ + off), z))
    if lod > 1: sec = sec[::3] + sec[-2:]
    b = loft([[o(r_, tau * j / n, z) for j in range(n)] for r_, z in sec]); b.c = mix('8f1230', 'd8213f', (b.v[:, 2] + 2.4) / 3.4); b.c[b.v[:, 2] > 3.9] = rgb('ffc93a'); p.add(b.move(tilt), m)
    def on(x, y, z, off):            # x metres round the bottle from the front, z up
        a = -pi / 2 + x / 1.62; return o(1, a, z, off - y)
    for face in (0, 1):              # labels, front and back
        turn = Matrix.Rotation(pi * face, 4, 'Z'); nu, nv = ((26, 6), (12, 3), (6, 2), (3, 1))[lod]; half = 1.75; lab = loft([[on(x, 0, z + .16 * cos(x / half * pi) * (1 if z > 0 else -1), .05) for z in np.linspace(-1.05, 2.4, nv + 1)] for x in np.linspace(-half, half, nu + 1)], False, False); lab.f = lab.f if (lab.normals() @ np.array((0, -1, 0))).mean() > 0 else lab.f[:, ::-1]; p.add(lab.paint('fff1d8').move(tilt @ turn), m)
        if lod > 1: continue
        words = ((('ROYAL', .62, 1.02, 'c8213f'), ('BUBBLE', .62, .22, '1c7f8a'), ('BATH', .62, -.58, '1c7f8a'), ('ONE CAP IS PLENTY', .25, -1.18, '24404f')), (('KELVIN', .52, 1.1, 'c8213f'), ('USED', .52, .42, '24404f'), ('ALL', .52, -.26, '24404f'), ('OF IT', .52, -.94, '24404f')))[face]
        for t, h, z, c in words: w = letters(t, h, .07, lod); wide_ = np.ptp(w.v[:, 0]); w.v[:, 0] *= min(1, 2.95 / wide_); p.add(bend(w, lambda x, y, zz: on(x, y, zz + z + .47, .07)).paint(c).move(tilt @ turn), m, flat=True)
    p.add(crown((0, 0, 0), .62, .95).paint('ffc93a').move(tilt @ Matrix.Translation(V((1.62, -1.1, 3.55))) @ Matrix.Rotation(radians(48), 4, 'Y')), m)      # the cap is his crown, on a chain
    if lod < 2:
        path = smooth([(.38, -.1, 4.12), (.85, -.5, 3.78), (1.25, -.85, 3.42), (1.7, -1.1, 3.6)], 4)
        for i, q in enumerate(path[:-1]): p.add(ball(q, .085, 1).paint('ffe08a').move(tilt), m)
    if lod < 3:                      # it still foams over
        r = random.Random(12); s = Shape()
        for i in range(16): t = i / 15; q = V((-.05 - 2.05 * t ** .7, -.2 + .15 * t, 4.75 - 4.1 * t ** 1.7)); w = .62 * (1 - .55 * t) * r.uniform(.8, 1.2); s.add(ball(q, w, 2), ball(q + V((r.uniform(-.4, .4), -.3, r.uniform(-.1, .4))) * w, w * .6, 2))
        for i in range(5): s.add(ball((r.uniform(-.5, .4), r.uniform(-.4, .4), 4.7 + .28 * i), .62 - .09 * i, 2))
        for i in range(18): a = tau * i / 18; q = r.uniform(.4, .75); s.add(ball(V((cos(a) * 2.25, sin(a) * 1.65, -2.15 + .2 * r.random())), q, 2))
        p.add(froth_paint(sculpt(s, .1, int(1500 * k), 1, 1).move(tilt), .7), foam_mat())
    return p


# ---------------------------------------------------------------- the lake is found
def found_sign(lod=0):
    """The map's own sign, LOST: ONE LAKE, torn out of the ground. Somebody has nailed the good news over it."""
    k = 1.5; p = Piece('Found Sign'); m = toy_mat(); lean = Matrix.Rotation(radians(9), 4, 'Y') @ Matrix.Rotation(radians(-8), 4, 'X'); L, H = 9.0 * k * .82, 2.55 * k; zc = 1.7
    for q in (-1, 1):
        post = tube([(q * L * .32, 0, -3.1 + .5 * (q > 0)), (q * L * .32, 0, zc + H / 2 + .1)], .17, (10, 6, 4, 3)[lod]).paint('31566b'); p.add(post.move(lean), m)
        if lod < 2: g = ball((q * L * .32, 0, -3.1 + .5 * (q > 0)), (.55, .5, .5), 2); g.v += np.random.default_rng(3 + q).normal(0, .05, g.v.shape); p.add(g.paint('8a6a4a').move(lean), m, flat=True)      # a lump of lake floor still on it
    slab = lambda w, d, h, c: loft([[V((x * (w / 2 - e), y, z * (h / 2 - e))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, e in ((-d / 2, .07), (-d / 2 + .07, 0), (d / 2 - .07, 0), (d / 2, .07))]).paint(c)
    def right(s): t = s.v[s.f]; return s if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0 else Shape(s.v, s.f[:, ::-1], s.c)
    up = Matrix.Translation(V((0, 0, zc))); p.add(right(slab(L + .36, .3, H + .36, '24303a')).move(lean @ up), m, flat=True); p.add(right(slab(L, .46, H, 'fff6e0')).move(lean @ up), m, flat=True)
    if lod < 3:
        for face in (0, 1):
            turn = Matrix.Rotation(pi * face, 4, 'Z')
            for t, z in (('LOST: ONE LAKE', .72), ('CALL THE TANK', -.82)): w = letters(t, .98, .06, lod); w.v[:, 0] *= 10.2 / np.ptp(w.v[:, 0]); w.v += (0, -.25, z); p.add(w.paint('24404f').move(lean @ up @ turn), m, flat=True)
            tip = Matrix.Translation(V((-3.55, -.36, 1.0))) @ Matrix.Rotation(radians(7), 4, 'Y'); p.add(right(slab(4.5, .2, 1.45, 'ff7a2f')).move(lean @ up @ turn @ tip), m, flat=True); w = letters('FOUND!', .95, .07, lod); w.v[:, 0] *= min(1, 4.0 / np.ptp(w.v[:, 0])); w.v += (0, -.12, 0); p.add(w.paint('fff8ea').move(lean @ up @ turn @ tip), m, flat=True)
            if lod < 2:
                for x in (-2.08, 2.08): p.add(ball((x, -.12, .52 * (1 if x < 0 else -1)), (.11, .06, .11), 1).paint('d5dfe2').move(lean @ up @ turn @ tip), m)
    if lod < 3:
        r = random.Random(5); s = Shape()
        for i in range(26): x = (i / 25 - .5) * (L + .4); q = r.uniform(.4, .85); s.add(ball((x, r.uniform(-.5, .5), -.55 + .25 * r.random()), (q * 1.1, q * 1.25, q), 2))
        for i in range(9): s.add(ball((L / 2 - i * .42, r.uniform(-.15, .15), zc + H / 2 + .2), r.uniform(.2, .46), 2))
        p.add(froth_paint(sculpt(s, .11, int(1300 * (1, .45, .17)[lod]), 1, 1).move(lean), .7), foam_mat())
    return p
