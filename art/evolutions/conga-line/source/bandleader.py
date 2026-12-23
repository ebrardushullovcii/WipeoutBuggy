"""The armadillo as bandleader: feather headdress, two maracas and a conga drum to stand on.

He has no hand free for the drum, so he plays it with his platform shoes.
"""
BEAT = 12                                   # frames. Eight beats per loop: one, two, three, kick, and the same to the other side
SIZE = .48                                  # his shell is 0.48 m in radius
DRUM = .58                                  # height of the skin above the roof
HZ = CZ + 1.06                              # middle of his head
FAN = V((0, .30, HZ + .42))                 # where all feathers come together, behind the afro
LONG = 11                                   # long feathers, one bone each
ANGLES = [-104 + 208 * i / (LONG - 1) for i in range(LONG)]
HAND = {s: ARM[s] + V((s * .90, -.31, -.22)) for s in (1, -1)}
GRIP = {s: V((s * .95, -.24, .20)).normalized() for s in (1, -1)}               # which way the maracas point. Upright once his arms are up


def feather(b, base, angle, length, width, colour, tip, bone, lean=.10, curl=.34, eye=None, barbs=8):
    """One plume in the plane of the fan. It leans back, and its tip rolls forward and hangs a little."""
    a = radians(angle)
    out, side = X * sin(a) + Z * cos(a), X * cos(a) - Z * sin(a)
    b.bone = bone

    def at(t):
        return base + out * length * t + Y * length * (lean * t - curl * t ** 3.2) - Z * length * .16 * abs(sin(a)) * t * t

    def frame_at(t):
        d = (at(min(1, t + .02)) - at(max(0, t - .02))).normalized()
        n = side.cross(d).normalized()
        return d, n if n.y < 0 else -n
    shape = [(0, .10), (.12, .15), (.28, .50), (.48, .80), (.66, .97), (.80, 1.0), (.90, .88), (.96, .64), (1, .30)]
    lay = []
    # every barb widens slowly and stops short, so the edge is combed towards the tip
    steps = [(0, 1), (.10, 1)]
    for i in range(barbs):
        t = .14 + .80 * i / barbs
        steps += [(t, .80), (t + .72 / barbs, 1.04)]
    steps += [(.955, .98), (.985, .90), (1, .55)]
    for t, k in steps:
        d, n = frame_at(t)
        lay.append((at(t), side * width * interp(shape, t) * k, n * (.026 + .030 * (1 - t))))
    b.loft(lay, lambda i, j: tip if steps[i][0] >= .68 else colour, 6)
    b.tube([at(t) for t in (0, .2, .4, .6, .78)], [.050, .046, .040, .032, .012], 'gold', 5)
    if eye:
        d, n = frame_at(.76)
        c = at(.76)
        for f in (1, -1):
            for r, k, z in ((.62, eye[0], .045), (.42, eye[1], .062), (.21, eye[2], .078)):
                b.disc(c + n * f * z - d * width * (.62 - r) * .35, n * f, (width * r, width * r * 1.25), k, 12, up=d, bulge=.012)


def headdress(rig):
    b = B()
    long_ = ('pink', 'eqcor', 'eqteal', 'orange', 'blue', 'pink')
    eyes = (('eqyel', 'navy', 'eqteal'), ('cream', 'blue', 'eqyel'), ('eqyel', 'navy', 'pink'), ('cream', 'eqteal', 'navy'), ('eqyel', 'navy', 'aqua'), ('cream', 'eqcor', 'eqyel'))
    mid, short = ('eqyel', 'aqua', 'pink', 'lime', 'eqcor'), ('eqcor', 'eqteal', 'eqcor', 'eqteal')
    for i, a in enumerate(ANGLES):
        k = abs(i - LONG // 2)
        feather(b, FAN + Y * .16, a, 2.55 - .05 * k, .40, long_[k], long_[k], 'f%d' % i, eye=eyes[k])
    for i in range(LONG - 1):
        k = int(abs(i - (LONG - 2) / 2))
        feather(b, FAN + Y * .05, (ANGLES[i] + ANGLES[i + 1]) / 2, 1.66, .28, mid[k], 'cream', {'f%d' % i: .5, 'f%d' % (i + 1): .5}, lean=.05, curl=.40, barbs=6)
    for i in range(7):
        feather(b, FAN - Y * .06, -78 + 26 * i, 1.12, .22, short[abs(i - 3)], 'white', 'fan', lean=0, curl=.45, barbs=5)
    # the band sits round the afro, with a sun in the middle
    b.bone = 'afro'
    ring = []
    for i in range(25):
        w = radians(-122 + 244 * i / 24)
        p = V((.79 * sin(w), .02 - .775 * cos(w), HZ + .66 + .10 * cos(w)))
        ring.append((p, V((sin(w), -cos(w), 0))))
    b.loft([(p, n * .040, Z * (.105 + .05 * max(0, n.dot(-Y)) ** 6)) for p, n in ring], 'gold', 8, k=.7)
    for i in range(3, 22, 2):
        if abs(i - 12) > 1:
            p, n = ring[i]
            b.ball(p + n * .045, .052, ('eqteal', 'pink')[(i // 2) % 2], 8, 5)
    p, n = ring[12]
    for r, q, c, y in ((.30, .60, 'eqyel', .05), (.20, .62, 'eqcor', .085)):
        b.prism(star(r, q, 9), .05, c, c, .012, FRONT(p + V((0, -y, .06))))
    b.ball(p + V((0, -.125, .06)), (.10, .06, .10), 'eqteal', 12, 6)
    for s in (-1, 1):                                                           # a tassel over each ear end of the band
        p, n = ring[0 if s < 0 else 24]
        b.ball(p, .075, 'eqcor', 8, 5)
    return b.make('Band_Headdress', None, rig=rig, sharp=50)


def maracas(rig):
    b = B()
    for s in (1, -1):
        b.bone = 'mar.L' if s > 0 else 'mar.R'
        with b.on(aim(HAND[s], GRIP[s], -Y)):
            b.lathe([(.0, -.36), (.085, -.35), (.10, -.30), (.085, -.25), (.055, -.22), (.055, .30), (.085, .36)], ['eqcor', 'eqcor', 'eqcor', 'gold', 'wood', 'wood'], 12)
            b.ring((0, 0, .36), .085, .035, 'gold', 14, 5)
            prof = [(.08, .36), (.22, .43), (.33, .56), (.385, .72), (.385, .80), (.36, .92), (.27, 1.04), (.14, 1.115), (0, 1.13)]
            b.lathe(prof, ['eqcor', 'eqcor', 'eqyel', 'eqteal', 'eqteal', 'eqyel', 'eqcor', 'eqcor'], 18)
            for i in range(9):                                                  # painted beads and a zigzag, modelled so they read from far
                w = tau * i / 9
                b.prism([(-.075, -.062), (.075, -.062), (0, .070)], .022, 'cream', 'cream', .005, aim((.386 * cos(w), .386 * sin(w), .76), (cos(w), sin(w), 0)))
            for z, r in ((.50, .285), (.985, .325)):
                for i in range(8):
                    w = tau * (i + .5) / 8
                    b.ball((r * cos(w), r * sin(w), z), .034, 'cream', 6, 4)
        # his fist round the handle
        b.bone = 'arm.L' if s > 0 else 'arm.R'
        M = aim(HAND[s], GRIP[s], -Y)
        with b.on(M):
            for z in (-.095, 0, .095):
                b.tube([(.13 * cos(w), .13 * sin(w), z) for w in [radians(q) for q in range(-60, 241, 50)]], [.052] * 7, 'dillo', 7, up=Z, ends=True)
    return b.make('Band_Maracas', None, rig=rig, sharp=45)


def no_fingers(body):
    """The disco ball points at the sky. Here the hands are full, so the two pointing fingers go."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    seen, gone = set(), []
    tips = [HAND[s] + V((s, -.35, -.22)).normalized() * .36 for s in (1, -1)]
    for v in bm.verts:
        if v in seen: continue
        todo, part = [v], []
        seen.add(v)
        while todo:
            a = todo.pop()
            part.append(a)
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); todo.append(w)
        if any((a.co - t).length < .06 for a in part for t in tips): gone += part
    assert 0 < len(gone) < 250, len(gone)
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(body.data)
    bm.free()


def leader(root):
    """The finished armadillo with extra bones for 11 long feathers, the fan and the maracas"""
    global armature
    plain = armature

    def more(name, bones, par=None):
        bones = dict(bones)
        bones['fan'] = (FAN, FAN + Z * .5, 'head')
        for i, a in enumerate(ANGLES):
            d = V((sin(radians(a)), 0, cos(radians(a))))
            bones['f%d' % i] = (FAN + d * .2, FAN + d * 1.6, 'fan')
        for s, n in ((1, 'L'), (-1, 'R')):
            bones['mar.' + n] = (HAND[s], HAND[s] + GRIP[s] * .8, 'arm.' + n)
        return plain(name, bones, par)
    armature = more
    rig = dillo('Bandleader', 1, root)
    armature = plain
    body, shell = bpy.data.objects['Bandleader_Body'], bpy.data.objects['Bandleader_Shell']
    no_fingers(body)
    parts = [body, shell, headdress(rig), maracas(rig)]
    with bpy.context.temp_override(active_object=body, object=body, selected_objects=parts, selected_editable_objects=parts):
        bpy.ops.object.join()
    body.name = body.data.name = 'Bandleader_Mesh'
    return rig


def dressed(D, fold=0, wave=lambda i: 0, back=0, ml=(0, 0, 0), mr=(0, 0, 0), k=1):
    """Adds the costume to a pose of the armadillo. fold 1: feathers shut like a peacock's, 0: open"""
    D['fan'] = D['afro'] @ about(FAN, E3(back, 0, 0), k=k)
    for i, a in enumerate(ANGLES):
        D['f%d' % i] = D['fan'] @ about(FAN, E3(wave(i), -a * fold * .93, 0))
    D['mar.L'] = D['arm.L'] @ about(HAND[1], E3(*ml))
    D['mar.R'] = D['arm.R'] @ about(HAND[-1], E3(*mr))
    return D


def beat(t):
    """Number of the beat, 0 to 7, and how far into it"""
    t = t % (8 * BEAT)
    return int(t // BEAT), (t % BEAT) / BEAT


def sway(t):
    """-1 to 1: the side his weight is on. One, two, three and hold, then the other way round"""
    side = (1, -1, 1, 1, -1, 1, -1, -1)
    b, p = beat(t)
    a, c = side[b - 1], side[b]
    return a + (c - a) * smoothstep(0, .62, p)


def kick(t, s):
    """How high the leg on side s (1 his left) is kicked, 0 to 1. Beat four kicks right, beat eight left"""
    b, p = beat(t)
    return sin(pi * p) ** .8 if b == (3 if s < 0 else 7) else 0


def lift(t, s):
    """The foot that is about to take the weight comes up first"""
    side = (1, -1, 1, 0, -1, 1, -1, 0)
    b, p = beat(t)
    return sin(pi * min(1, p / .6)) if side[b] == s and p < .6 else 0


def conga(f):
    t = f - 1
    w, (b, p) = sway(t), beat(t)
    kl, kr = kick(t, 1), kick(t, -1)
    k = kl + kr
    hop = .10 * sin(pi * p) + .06 * k
    dip = .12 * (1 - sin(pi * p))
    bo = about((0, 0, 0), E3(7 * k, 9 * w, 13 * w), (.13 * w, 0, hop - .12 * (1 - sin(pi * p)) * .6))
    a = tau * t / BEAT
    shake = sin(2 * a)
    D = moves(bo, (6 * sin(a), -9 * w, -9 * w), (5 * sin(a - 1), -5 * w, 0),
              (0, -58 - 13 * w - 12 * k - 9 * shake, 14), (0, 58 - 13 * w + 12 * k - 9 * shake, -14),
              (-62 * kl, -9 * w, -13 * w), (-62 * kr, -9 * w, -13 * w), (0, 0, 26 * sin(a)), 22 * w,
              (.16 * lift(t, 1) - hop * (1 - kl) + dip * .6, .16 * lift(t, -1) - hop * (1 - kr) + dip * .6), 0, 1 + .04 * sin(a))
    return dressed(D, .04 + .04 * cos(a), lambda i: 5 * sin(a - .55 * abs(i - 5)) + 3 * w * (i - 5) / 5, 5 * sin(a - .6), (0, 13 * sin(2 * a + .6), 0), (0, 13 * sin(2 * a + .6), 0))


def arrive(f):
    """Rolled up as the disco ball he drops from the sky, lands on the drum, and the feathers snap open"""
    t = f - 1
    z = ease([(0, 9.0), (3, 7.6), (9, 0), (11, -.30), (14, .10), (17, 0), (40, 0)], t) if t > 3 else 9.0 - .47 * t
    e = smoothstep(7, 11, t)
    size = ease([(0, .9), (8, .9), (10, 1.10), (13, .96), (16, 1), (40, 1)], t)
    spin = -900 * (1 - smoothstep(0, 9, t))
    bo = Matrix.Translation(Z * z) @ about(C0, E3(0, 0, spin), k=size)
    squat = max(0, -z)
    ta = smoothstep(17, 22, t)
    D = moves(bo, (-6 + 16 * squat - 8 * ta * (1 - smoothstep(26, 36, t)), 0, 0), (-10 * (1 - e) - 16 * squat, 0, 0),
              (0, 66 - 66 * e - 58 * ta, 14 * ta), (0, -66 + 66 * e + 58 * ta, -14 * ta), (0, 0, 8 * (1 - e)), (0, 0, -8 * (1 - e)), (0, 0, 18 * sin(t * .9) * ta), 0,
              (squat / max(size, .1), squat / max(size, .1)), 0, 1 + .10 * squat)
    fold = ease([(0, 1), (15, 1), (18, 1.06), (22, -.12), (26, .06), (30, .04), (40, .04)], t)
    M = dressed(D, fold, lambda i: 26 * (1 - ta) * -1 + 10 * sin((t - 20) * .8 - .3 * abs(i - 5)) * smoothstep(19, 23, t) * (1 - smoothstep(28, 38, t)), 24 * (1 - ta), (0, 0, 0), (0, 0, 0), .55 + .45 * smoothstep(14, 20, t))
    # the last frames glide into frame 1 of the dance
    g = smoothstep(32, 40, t)
    if g:
        C = conga(1)
        for n in M: M[n] = blend(M[n], C[n], g)
    return M


def leave(f):
    """The feathers shut, he curls up and shoots back into the sky"""
    t = f - 1
    z = ease([(0, 0), (8, -.30), (11, .8), (20, 10.0), (24, 11)], t)
    e = smoothstep(8, 13, t)
    size = ease([(0, 1), (8, 1), (12, 1), (20, .5), (24, .001)], t)
    bo = Matrix.Translation(Z * z) @ about(C0, E3(0, 0, 900 * smoothstep(9, 24, t)), k=size)
    squat = max(0, -z)
    D = moves(bo, (10 * squat, 0, 0), (-14 * e, 0, 0), (0, -58 + 124 * e, 14 * (1 - e)), (0, 58 - 124 * e, -14 * (1 - e)), (0, 0, 8 * e), (0, 0, -8 * e), (0, 0, 0), 0, (squat, squat))
    M = dressed(D, smoothstep(1, 8, t), lambda i: 0, 24 * e, k=1 - .45 * e)
    g = 1 - smoothstep(0, 5, t)
    if g:
        C = conga(1)
        for n in M: M[n] = blend(M[n], C[n], g)
    return M


def blend(a, b_, g):
    la, ra, sa = a.decompose()
    lb, rb, sb = b_.decompose()
    return Matrix.LocRotScale(la.lerp(lb, g), ra.slerp(rb, g), sa.lerp(sb, g))


def drum(cb):
    """A conga drum on the podium's place: same foot, same brackets"""
    H = DRUM
    prof = [(.215, 0), (.225, .03), (.205, .05), (.200, .08), (.240, .17), (.288, .29), (.310, .38), (.312, .44), (.300, H - .08)]
    b = B()
    n = 20
    v0 = len(b.v)
    b.lathe(prof, lambda i, j: 'gold' if i < 2 else ('eqcor', 'eqyel')[(j // 2) % 2], n)
    b.lathe([(.300, H - .08), (.300, H - .012), (.286, H), (0, H + .004)], ['cream', 'cream', 'cream'], n, cap=False)
    for z, r, c in ((.075, .206, 'gold'), (.225, .264, 'gold'), (H - .075, .310, 'chrome')):
        b.ring((0, 0, z), r, .017, c, 24, 6)
    # a band of teal triangles round the belly
    for i in range(12):
        w = tau * i / 12
        b.prism([(-.062, -.045), (.062, -.045), (0, .048)], .018, 'eqteal', 'eqteal', .004, aim((.291 * cos(w), .291 * sin(w), .335), (cos(w), sin(w), -.30)))
    for i in range(6):
        w = tau * (i + .5) / 6
        c, s = cos(w), sin(w)
        b.tube([(.328 * c, .328 * s, H - .06), (.334 * c, .334 * s, H - .12), (.322 * c, .322 * s, H - .18)], .010, 'chrome', 6, ends=True)
        b.box((.030, .040, .045), 'chrome', .008, T((.322 * c, .322 * s, H - .18), (0, 0, degrees(w))), 1)
    skin = b.make('CongaDrum_Mesh', cb)
    b = B()
    for y in (-.13, .13):
        b.tube([(-.08, y, -.012), (-.33, y, -.012)], .022, 'steel', 8, ends=True)
        b.ring((0, 0, 0), .045, .02, 'chrome', 12, 6, M=frame(X, Z, -Y, (-.355, y, -.012)))
    b.make('CongaDrum_RoofArms', cb)
    # the bracket for the front bumper, 0.16 m longer than the podium's, so his shoes stay clear of the laser headlights
    b = B()
    for x in (-.15, .15):
        b.tube([(x, .10, -.013), (x, -.58, -.013), (x, -.615, -.045)], .022, 'steel', 8, ends=True)
        b.ring((0, 0, 0), .068, .020, 'chrome', 14, 6, M=frame(Y, Z, X, (x, -.61, -.112)))
    b.make('CongaDrum_BumperArms', cb)
    return skin


def bandleader():
    cb = empty('CongaDrum')
    cb['socket'] = 'flat'
    drum(cb)
    stage = empty('Bandleader', cb)
    rig = leader(stage)
    absclip(rig, 'Bandleader_Leave', 25, leave)
    absclip(rig, 'Bandleader_Arrive', 41, arrive)
    absclip(rig, 'Bandleader_Conga', 8 * BEAT + 1, conga)
    shrink(stage, SIZE)
    stage.location = (0, 0, DRUM + .004)
    return cb


GIANT = 4                                   # how much bigger he is while the line dances: his shell is then 1.92 m in radius, the disco ball's at level 5 is 1.70 m


def stage():
    """What the giant dances on: a flat drum as wide as a car, kept in the air by four bunches of balloons. In metres, for GIANT"""
    root = empty('CongaStage')
    H, R = .95, 1.62
    b = B()
    n = 28
    b.lathe([(R * .70, 0), (R * .74, .06), (R * .86, .28), (R * .97, .56), (R, H - .20)], lambda i, j: 'gold' if i < 1 else ('eqcor', 'eqyel')[(j // 2) % 2], n)
    b.lathe([(R * .985, H - .20), (R * .985, H - .03), (R * .95, H), (0, H + .01)], ['cream', 'cream', 'cream'], n, cap=False)
    for z, r, c, k in ((.07, R * .745, 'gold', .055), (H - .19, R * 1.005, 'chrome', .06)):
        b.ring((0, 0, z), r, k, c, 32, 7)
    for i in range(14):
        w = tau * i / 14
        b.prism([(-.21, -.15), (.21, -.15), (0, .17)], .05, 'eqteal', 'eqteal', .012, aim((R * .925 * cos(w), R * .925 * sin(w), .43), (cos(w), sin(w), -.36)))
    q = random.Random(7)
    colours = ('pink', 'eqteal', 'eqyel', 'eqcor', 'blue', 'cream')
    for k, a in enumerate((-22, 22, 158, 202)):                                 # left and right, so his belly and legs stay free
        w = radians(a)
        tie = V((R * 1.03 * cos(w), R * 1.03 * sin(w), H - .19))
        b.ball(tie, .11, 'gold', 10, 6)
        for j, (dw, r, z) in enumerate(((-9, 2.75, 1.75), (11, 2.65, 2.10), (0, 3.45, 2.35), (2, 3.20, 1.35))):
            v = w + radians(dw)
            c = V((r * cos(v), r * sin(v), z + q.uniform(-.1, .1)))
            d = (c - tie).normalized()
            col, size = colours[(k * 2 + j) % 6], q.uniform(.44, .54)
            with b.on(aim(c, d)):                                               # narrower towards the knot
                b.lathe([(.07, -1.30 * size), (.03, -1.20 * size), (.42 * size, -.94 * size), (.82 * size, -.50 * size), (size, .05 * size), (.90 * size, .52 * size), (.55 * size, .90 * size), (0, 1.04 * size)], [col] * 7, 16)
            b.tube([tie, tie.lerp(c, .4) - Z * .10, c - d * 1.25 * size], .022, 'cream', 5, sm=2)
    b.make('CongaStage_Mesh', root, sharp=40)
    return root


def plume():
    """Three small feathers for everyone in the line. The root is where they are stuck into the hair"""
    root = empty('CongaPlume')
    b = B()
    for a, l, c, t in ((-34, .40, 'eqteal', 'eqyel'), (34, .40, 'eqcor', 'eqyel'), (0, .54, 'pink', 'eqyel')):
        feather(b, V((0, .02 - .015 * (a == 0), -.03)), a, l, .085, c, t, None, lean=.05, curl=.30, barbs=4)
    # the ribs of the big ones are too thick here
    for i, p in enumerate(b.v): b.v[i] = V((p.x, p.y * .62, p.z))
    b.prism(star(.075, .5), .035, 'eqyel', 'eqyel', .008, FRONT((0, -.035, .015)))
    b.make('CongaPlume_Mesh', root, sharp=50)
    return root
