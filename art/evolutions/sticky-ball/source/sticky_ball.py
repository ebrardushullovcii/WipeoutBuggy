"""Sticky Ball: the beach ball, dipped in bubblegum. Everybody he rolls over sticks to him, until he's full and bursts.

Needs kit.py. Three pieces: StickyBall (the ball with 14 places for surfers), GumBurst (the splash) and BlasterGum (the gum on his pump).
"""
RADIUS, PLACES, TALL = 2.0, 14, 2.05        # TALL: a surfer who stands on the ball, with his hair

# 14 places, evenly spread over the ball and none on his face
def _places():
    n, out = 20, []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.399963 + .55
        d = V((sqrt(1 - z * z) * sin(a), -sqrt(1 - z * z) * cos(a), z))
        out.append(d)
    out.sort(key=lambda d: d.y + .35 * d.z)         # the first six are too close to his face
    return sorted(out[n - PLACES:], key=lambda d: -d.z)


STICK = _places()


def stick_rig(name, bones, par):
    """Like armature(), but the places for surfers have axes of their own: a surfer who's put on the bone stands on the ball."""
    rig = armature(name, bone_table(bones), par)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for i, d in enumerate(STICK):
        b = rig.data.edit_bones.new('stick_%02d' % (i + 1))
        b.head, b.tail = d * RADIUS, d * RADIUS + d * .4
        b.parent = rig.data.edit_bones['body']
        # bone +Y points away from the ball, bone +Z to the surfer's back. They look towards the side with his face, more or less
        ahead = -Y if abs(d.y) < .9 else -Z
        back = -(ahead - d * ahead.dot(d)).normalized()
        b.align_roll(Matrix.Rotation(radians((0, 38, -34, 16, -46)[i % 5]), 3, d) @ back)
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def splat(b, d, r, h, lod, seed):
    """A splat of gum that hugs the ball, with a dent for whoever stands in it."""
    q = random.Random(seed); n = (32, 14, 7)[lod]; turn, k = q.uniform(0, 6), q.choice((4, 5, 5))
    M = Matrix.Translation(V((0, 0, 0))) @ outward(d); v0, f0 = len(b.v), len(b.f)
    rings = [(.28, .62, 'gumlt'), (.46, 1.0, 'gumlt'), (.68, .60, 'gum'), (.90, .26, 'gum'), (1.0, -.30, 'gumdk')] if lod < 2 else [(.5, 1.0, 'gumlt'), (1.0, -.30, 'gum')]
    G = [[b.vt(M @ V((0, 0, RADIUS + h * .5)))]]
    for s, z, _ in rings:
        G.append([])
        for j in range(n):
            t = tau * j / n; w = r * s * (1 + (s > .6) * ((.17 if lod < 2 else .1) * sin(k * t + turn) + .08 * sin(2 * t + turn * 2)))
            G[-1].append(b.vt(M @ (V((w * sin(t), -w * cos(t), RADIUS)).normalized() * (RADIUS + h * z))))
    for (g, c), (_, _, name) in zip(zip(G, G[1:]), rings):
        for j in range(n):
            b.fc([g[j % len(g)], c[j], c[(j + 1) % n]] + ([g[(j + 1) % n]] if len(g) > 1 else []), name)
    b.close(v0, f0, d)


def ball_mesh(rig, lod=0):
    b = B(); n, m = ((44, 26), (24, 15), (16, 10))[lod]
    b.bone = 'body'
    b.ball((0, 0, 0), RADIUS, 'ball', n, m, uv=lambda u, v: (u, v), phase=n // 2)
    if lod < 2:                                    # the valve of the beach ball, with gum on it
        k = P(158, 30); b.lathe([(.22, -.06), (.23, .05), (.12, .08), (.11, .20), (.15, .22), (.15, .29), (.07, .32)], ['gumlt', 'gumlt', 'gumlt', 'gumlt', 'cream', 'cream'], (12, 8)[lod], aim(k * RADIUS, k))
    q = random.Random(4)
    for i in range((22, 10, 0)[lod]):              # lumps of gum all over him, so that he isn't round any more
        while True:
            d = P(q.uniform(0, 360), degrees(asin(q.uniform(-1, 1))))
            if d.angle(-Y) > radians(60) and all(d.angle(e) > radians(15) for e in STICK): break
        r = q.uniform(.13, .30)
        with b.on(Matrix.Translation(d * (RADIUS - r * .25)) @ outward(d)):
            b.ball((0, 0, 0), (r, r, r * .8), q.choice(('gum', 'gumdk', 'gumlt')), (9, 6)[lod], (6, 4)[lod])
    for i, d in enumerate(STICK):
        b.bone = 'stick_%02d' % (i + 1)
        splat(b, d, .56, .20, lod, i)
    # threads between him and the ground he's just left
    for i, (x, y, r) in enumerate(((-.62, .95, .085), (.10, 1.25, .11), (.66, .88, .09), (-.20, .70, .07), (.38, 1.42, .06))[:(5, 3, 2)[lod]]):
        b.bone = 'thread_%d' % (i + 1)
        top = V((x * .94, y * .86, -sqrt(RADIUS ** 2 - x * x * .88 - y * y * .74) + .05)); low = V((x, y, -RADIUS))
        k = [0, .035, .12, .50, .84, .95, 1] if lod < 2 else [0, .5, 1]
        w = [3.4, 1.9, .55, .36, .55, 1.5, 3.4] if lod < 2 else [2.4, .7, 2.6]
        b.tube([low.lerp(top, t) for t in k], [r * v for v in w], ['gum', 'gum', 'gumlt', 'gumlt', 'gum', 'gum'] if lod < 2 else 'gum', (7, 5, 4)[lod])
    return b.make('StickyBall' + ('_Mesh', '_LOD1', '_LOD2')[lod], rig=rig, sharp=60)


def under(u, tall=TALL):
    """How far a surfer in direction u is pushed into the gum, so that the ball rolls over him. The game can use the same rule."""
    if u.z >= 0: return 0
    return max(0, min(tall + .12, RADIUS + tall + RADIUS / u.z))


def sticky_ball():
    root = empty('StickyBall')
    T5 = [(-.62, .95), (.10, 1.25), (.66, .88), (-.20, .70), (.38, 1.42)]
    rig = stick_rig('StickyBall_Rig', {'root': ((0, 0, 0), None), 'body': ((0, 0, 0), 'root'), **{'thread_%d' % (i + 1): ((x, y, -RADIUS), 'root') for i, (x, y) in enumerate(T5)}}, root)
    ball_mesh(rig)

    def pose(turn, size=1., shake=(0, 0, 0), threads=None, lift=0., bounce=0.):
        R_ = Matrix.Translation(V(shake) + Z * bounce) @ rot('X', turn)
        D = {'root': I4, 'body': R_ @ scl(size, size, size)}
        for i, d in enumerate(STICK):
            u = R_.to_3x3() @ d
            # the surfers keep their size, so only the place moves when he swells
            D['stick_%02d' % (i + 1)] = R_ @ Matrix.Translation(d * (RADIUS * (size - 1) + lift - under(u)))
        for i, (x, y) in enumerate(T5):
            D['thread_%d' % (i + 1)] = threads(i) if threads else I4
        move(rig, D)

    N = 30

    def roll(f):
        """One turn towards -Y, 12.57 m. Threads stretch behind him and snap, one after the other."""
        t = (f - 1) / N

        def thread(i):
            s = (t * 2 + i * .37) % 1; h = V((*T5[i], -RADIUS)); y = .75 * s; k = 1 + 1.1 * s
            thin = (1.25 - .75 * s) * smoothstep(0, .12, s) * (1 - smoothstep(.86, .99, s))
            return Matrix.Translation(Y * (y - .35)) @ scale_at(h, thin, thin, k * (1 - .85 * smoothstep(.86, .99, s)))
        pose(360 * t, threads=thread, bounce=.045 * abs(sin(tau * 1.5 * t)))

    def full(f):
        """Stops with his face in front, swallows three times and is about to go off. Swap him for GumBurst on the last frame."""
        s = ease([(1, 1.0), (4, .97), (8, 1.10), (11, 1.06), (15, 1.20), (18, 1.16), (23, 1.40), (25, 1.46)], f)
        j = .05 * smoothstep(9, 25, f)
        turn = ease([(1, 0), (5, 9), (10, -5), (15, 0), (25, -7)], f)
        flat = lambda i: scale_at((*T5[i], -RADIUS), 1 + .5 * smoothstep(1, 8, f), 1 + .5 * smoothstep(1, 8, f), 1 - .97 * smoothstep(2, 9, f))
        pose(turn, s, (j * sin(f * 2.9), 0, 0), flat, bounce=RADIUS * (s - 1))
    clip(rig, 'Sticky_Roll', N + 1, roll, 1)
    clip(rig, 'Sticky_Full', 25, full, 1)
    rest(rig)
    return root


# ------------------------------------------------------------------ the burst
DROPS = [(-164, 48, 4.4, .30), (-128, 24, 5.3, .36), (-92, 58, 3.9, .27), (-58, 20, 5.0, .33), (-27, 47, 4.6, .27), (62, 40, 5.6, .30), (44, 55, 4.1, .35), (79, 22, 5.2, .27), (113, 45, 4.5, .33), (147, 25, 5.4, .30)]


def burst_mesh(rig, lod=0):
    b = B(); n = (63, 35, 14)[lod]
    tongues = [.92 + .30 * (.5 + .5 * sin(7 * tau * j / n + .6)) ** .75 + .11 * sin(3 * tau * j / n + 2) for j in range(n)]
    # the puddle, with fat fingers all round
    b.bone = 'puddle'
    rows = [(2.35, -.02), (2.32, .10), (2.12, .17), (1.55, .11), (0, .09)] if lod < 2 else [(2.35, -.02), (2.15, .15), (0, .10)]
    b.loft([((0, 0, z), X * r, Y * r) for r, z in rows], ['gumdk', 'gumdk', 'goo', 'goo'], n, False, ring=lambda i, a, c: tuple(v * (tongues[int(round((atan2(a, -c) / tau % 1) * n)) % n] if rows[i][0] > 1.6 else 1) for v in (a, c)))
    # what's left of him: his skin, flat as a pancake
    b.bone = 'rag'; m = (40, 20, 12)[lod]; v0, f0 = len(b.v), len(b.f); G = []
    edge = [1 + .07 * sin(4 * tau * j / m + 1) + .035 * sin(7 * tau * j / m) for j in range(m)]
    height = lambda r, t: .20 + .05 * sin(3 * t + 1) * r + .045 * cos(5 * t) * r * r - .10 * max(0, r - .82) / .18
    G.append([b.vt((0, 0, .21))])
    for r in ((.3, .55, .78, .92, 1.0) if lod < 2 else (.5, 1.0)):
        G.append([b.vt((1.62 * r * edge[j] * sin(tau * j / m), -1.62 * r * edge[j] * cos(tau * j / m), height(r, tau * j / m))) for j in range(m)])
    uv = lambda p: (.5 + p.x / 1.62 * .43, .5 + p.y / 1.62 * .43)
    for a, c in zip(G, G[1:]):
        for j in range(m):
            f = [a[j % len(a)], c[j], c[(j + 1) % m]] + ([a[(j + 1) % m]] if len(a) > 1 else [])
            b.fc(f, 'rag', [uv(b.v[i]) for i in f])
    b.close(v0, f0, Z)
    if lod < 2: b.tube([V((1.62 * edge[j] * sin(tau * j / m), -1.62 * edge[j] * cos(tau * j / m), height(1, tau * j / m) - .02)) for j in range(m)], .05, 'berry', 5, closed=True)
    # flying gum, each piece on a thread
    for i, (az, el, reach, r) in enumerate(DROPS[::2] if lod == 2 else DROPS):
        i = i * 2 if lod == 2 else i; d = P(az, 0)
        b.bone = 'drop_%02d' % (i + 1)
        with b.on(Matrix.Translation(d * 1.2 + Z * .4) @ aim((0, 0, 0), d)):
            b.ball((0, 0, 0), (r, r * .9, r * 1.25), 'gum' if i % 3 else 'gumlt', (12, 8, 6)[lod], (8, 5, 4)[lod])
            if lod < 2: b.ball((r * .9, .10, -.45), r * .30, 'gumlt', 7, 5); b.ball((-r * .7, -.12, -.70), r * .22, 'gumdk', 6, 4)
            b.tube([(0, 0, -r), (0, 0, -r - .30), (0, 0, -r - .62)], [r * .55, r * .22, .01], ['gum', 'gumlt'], (8, 6, 4)[lod], sm=3 if lod < 2 else 0)
    return b.make('GumBurst' + ('_Mesh', '_LOD1', '_LOD2')[lod], rig=rig, sharp=60)


def gum_burst():
    root = empty('GumBurst')
    hubs = {'drop_%02d' % (i + 1): (P(az, 0) * 1.2 + Z * .4, 'root') for i, (az, *_) in enumerate(DROPS)}
    rig = armature('GumBurst_Rig', bone_table({'root': ((0, 0, 0), None), 'puddle': ((0, 0, 0), 'root'), 'rag': ((0, 0, .2), 'root'), **hubs}), root)
    burst_mesh(rig)

    def pose(f):
        """Frame 1 is the bang, at the size of the full ball. The drops land from frame 12 on, and everything has soaked away by frame 60."""
        gone = 1 - smoothstep(48, 60, f)
        s = ease([(1, .55), (4, 1.12), (7, .96), (10, 1.0)], f) * (.35 + .65 * gone)
        D = {'root': I4, 'puddle': scale_at((0, 0, 0), s, s, max(.02, ease([(1, 3.2), (4, 1.5), (8, 1)], f) * gone))}
        # his skin sails down like a wet towel
        h = ease([(1, 3.1), (4, 3.7), (9, 2.5), (15, .9), (20, 0), (60, 0)], f); k = ease([(1, 1.25), (6, .92), (19, .96), (22, 1.08), (26, 1)], f) * max(.02, gone)
        D['rag'] = Matrix.Translation(Z * (h - .28 * (1 - gone))) @ about((0, 0, .2), rot('X', ease([(1, 62), (6, 48), (12, 24), (20, 0)], f)) @ rot('Y', 13 * sin(f * .55) * (1 - smoothstep(8, 20, f)))) @ scale_at((0, 0, .2), k, k, k)
        for i, (az, el, reach, r) in enumerate(DROPS):
            land = 12 + (i * 5) % 7; t = min(1, (f - 1) / (land - 1)); c0 = V(hubs['drop_%02d' % (i + 1)][0]); d = P(az, 0)
            up = 1.6 + 4 * (1.2 + el / 34) * t * (1 - t) - 2.0 * t * t; p = d * (1.0 + reach * t) + Z * max(up, r * .3)
            splat = smoothstep(land - 1, land + 3, f); lean = (1 - 2 * t) * el * .9
            z = 1 - .72 * splat; w = (1 + .55 * splat) * max(.02, gone)
            D['drop_%02d' % (i + 1)] = Matrix.Translation(p) @ rot(P(az + 90, 0), -lean * (1 - splat)) @ scl(w, w, max(.02, z * gone)) @ Matrix.Translation(-c0)
        move(rig, D)
    clip(rig, 'Gum_Burst', 60, pose, 1)
    rest(rig)
    return root


# ------------------------------------------------------------------ on the car
def gum_on_pump(lod=0):
    """Gum in the funnel of the beach ball's pump, running down its sides. The pump itself stays as it is."""
    b = B(); n = (20, 12, 8)[lod]; q = random.Random(2)
    b.lathe([(.345, .665), (.352, .70), (.30, .735), (.20, .69), (0, .67)], ['gumdk', 'gum', 'gumlt', 'gum'], n)
    for i in range((9, 7, 5)[lod]):
        a = tau * i / (9, 7, 5)[lod] + q.uniform(-.15, .15); l = (.10, .26, .15, .34, .12, .22, .30, .09, .19)[i]
        k = lambda z: interp([(.36, .125), (.42, .135), (.47, .165), (.55, .25), (.64, .325), (.70, .338)], z)      # the funnel's own outline
        z = [.70, .66, .66 - l * .45, .66 - l * .8, .66 - l]
        b.tube([V((sin(a) * k(v), -cos(a) * k(v), v)) for v in z], [(.050, .024), (.052, .024), (.030, .018), (.036, .022), (.040, .028)], ['gum', 'gum', 'gumlt', 'gum'], (8, 5, 4)[lod], sm=2 if lod == 0 else 0, ends=lod == 0, up=V((cos(a), sin(a), 0)).cross(Z))
    return b


def blaster_gum():
    root = empty('BlasterGum')
    gum_on_pump().make('BlasterGum_Mesh', root, sharp=60)
    return root
