"""Hall of Mirrors, the mini evolution of the laser headlights. The ants have put the magnifying glass away. Now they have mirrors.

MirrorAnt_L, MirrorAnt_R   an ant with a hand mirror as big as himself, on top of each headlight
RainbowBeam                eight metres of light, in six colours. Every jump takes the next one
BounceFlash                where the beam meets a surfer and turns
"""
RAYS = ('ray1', 'ray2', 'ray3', 'ray4', 'ray5', 'ray6')
M0 = V((0, -.185, 1.300)); GRIP = V((0, -.185, .845)); SIZE = (.300, .375)      # middle of the mirror, his hands, half its glass
SHOULDER = {1: V((.050, .045, .500)), -1: V((-.050, .045, .500))}
HAND = {1: V((.022, -.165, .890)), -1: V((-.022, -.165, .800))}


def ant(name, first):
    # origin: middle of the headlight's glass, like the old ant. The light leaves along -Y
    root = empty(name); s_ = (1, -1); body = V((0, .10, .36)); neck = V((0, .06, .55))
    bones = {'root': ((0, .10, .24), (0, .10, .32), None), 'body': ((0, .10, .33), (0, .10, .48), 'root'), 'bum': ((0, .16, .40), (0, .33, .46), 'body'), 'head': ((0, .05, .56), (0, .05, .74), 'body'),
             'ant.L': ((.05, .04, .74), (.12, .06, .92), 'head'), 'ant.R': ((-.05, .04, .74), (-.12, .06, .92), 'head'), 'mirror': (GRIP, M0, 'root')}
    for s in s_: bones['arm.' + 'RL'[s > 0]] = (SHOULDER[s], HAND[s], 'body')
    rig = armature(name + '_Rig', bones, root); b = B(); b.bone = 'root'; cap = 'red' if first else 'teal'
    # the old ant: clamp around the lamp, four planted legs, a plaster where it hurts
    b.tube([(.232 * sin(t), .05, .232 * cos(t)) for t in (radians(-62 + 124 * i / 12) for i in range(13))], (.022, .012), 'steel', 7, up=Y, ends=True)
    for s in s_:
        b.ball((s * .207, .05, .105), (.022, .026, .022), 'gold', 7, 4)
        for y0, y1 in ((.12, .16), (.07, .02)):
            b.tube([(s * .045, y0, .40), (s * .150, (y0 + y1) / 2, .43), (s * .135, y1, .245)], [.017, .015, .019], 'antdk', 6, sm=2, ends=True); b.ball((s * .138, y1 - .012, .243), (.028, .036, .016), 'orange', 7, 4)
    b.bone = 'body'; b.ball((0, .10, .42), (.072, .070, .092), 'ant', 12, 8); b.ball((0, .075, .505), (.060, .058, .055), 'ant', 10, 7)
    b.bone = 'bum'; b.ball((0, .275, .435), (.118, .150, .112), 'ant', 16, 10, rot=(18, 0, 0))
    for y, z, k in ((.235, -.012, .985), (.325, .018, .93)): b.tube([(.118 * cos(t) * k, y, .435 + z + .112 * sin(t) * k) for t in (tau * i / 18 for i in range(18))], (.010, .007), 'antlt', 5, up=Y, closed=True)
    b.prism([(-.042, -.018), (.042, -.018), (.042, .018), (-.042, .018)], .016, 'plaster', 'cream', .003, aim((.021, .420, .487), (.06, 1, .42)) @ T(r=(0, 0, 38)), art=('plaster', -.042, -.018, .042, .018))
    b.bone = 'head'; c = V((0, .03, .645)); b.ball(c, (.128, .112, .108), 'ant', 16, 10)
    for s in s_:
        b.eye(c + V((s * .060, -.074, .018)), (.048, .054), (s * .42, -1, .10), look=(-.06 * s, .12), art='eyemad', n=16, flat=.62, rim='antdk')
        b.tube([(s * .016, -.092, .708), (s * .060, -.088, .728), (s * .108, -.052, .738)], [(.007, .010), (.012, .016), (.004, .004)], 'ink', 7, sm=2, ends=True)
        b.tube([(s * .030, -.072, .568), (s * .050, -.120, .550), (s * .012, -.138, .545)], [.014, .011, .003], 'antdk', 6, sm=2, ends=True)
    with b.on(T((0, .045, .735), (12, 0, 0))):
        b.lathe([(.126, -.028), (.116, .0), (.112, .030), (.094, .040), (0, .042)], cap, 26); b.disc((0, 0, .043), Z, .066, 'five', 16)
        for i in range(18): b.ball((.122 * cos(tau * i / 18), .122 * sin(tau * i / 18), -.012), (.012, .012, .020), cap, 5, 4)
    for s in s_:
        b.bone = 'ant.' + 'RL'[s > 0]; sh = .55 if s > 0 else 1
        b.tube([(s * .070, .015, .715), (s * .125, -.01, .715 + .13 * sh), (s * .150, -.045, .715 + .20 * sh)], [.011, .009, .008], 'antdk', 6, sm=2, ends=True); b.ball((s * .152, -.048, .715 + .205 * sh), (.020,) * 3 if s < 0 else (.014, .014, .016), 'antdk' if s < 0 else 'scorch', 7, 5)
        # arms up. The hands reach around the handle
        b.bone = 'arm.' + 'RL'[s > 0]; h = HAND[s]; b.tube([SHOULDER[s], (s * .165, -.075, .64), h], [.018, .016, .019], 'antdk', 7, sm=3, ends=True); b.ball(h + V((0, -.012, 0)), (.034, .040, .026), 'orange', 8, 5)

    # the mirror: heavy gold frame, glass to the front, a cameo of the queen on the back, for the driver
    b.bone = 'mirror'; x = M0; (w, h) = SIZE; ov = lambda k, n, y=0: [x + V((w * k * sin(t), y, h * k * cos(t))) for t in (tau * i / n for i in range(n))]
    b.lathe([(.022, -.735), (.040, -.725), (.044, -.690), (.030, -.655), (.027, -.60), (.034, -.52), (.036, -.46), (.028, -.415), (.052, -.400), (.060, -.375), (.040, -.350)], ['gold', 'gold', 'gold', cap, cap, cap, cap, 'gold', 'gold', 'gold'], 12, T(x))
    b.tube(ov(1.06, 36), (.042, .040), 'gold', 8, up=Y, closed=True); b.tube(ov(.955, 32, -.030), .014, 'brass', 6, up=Y, closed=True); b.tube(ov(.955, 32, .030), .014, 'brass', 6, up=Y, closed=True)
    for i in range(12):
        t = tau * (i + .5) / 12; b.ball(x + V((w * 1.17 * sin(t), 0, h * 1.14 * cos(t))), (.034, .034, .034), cap if i % 2 else 'gold', 9, 6)
    # a crown on top
    with b.on(T(x + V((0, 0, h * 1.10)))):
        b.prism([(-.088, 0), (.088, 0), (.118, .125), (.056, .070), (0, .155), (-.056, .070), (-.118, .125)], .050, 'gold', 'gold', .010, FRONT())
        for s in (-1, 0, 1): b.ball((s * .118, 0, .135 if s else .168), .021, cap, 7, 5)
    face = 'thin' if first else 'wide'
    b.disc(x + V((0, -.012, 0)), -Y, (w, h), face, 32, bulge=.016); b.disc(x + V((0, .012, 0)), Y, (w, h), 'cameo', 32, bulge=.030)
    # his own reflection needs no gradient, so give the two discs their pictures upright
    b.make(name + '_Mesh', None, rig=rig, sharp=55)
    if first:
        b = B(); b.bone = 'body'; b.tube([(-.10, .17, .44), (-.200, .23, .90)], .010, 'wood', 6); k = BACK((-.215, .245, .90)) @ T(r=(0, 0, -6))
        b.prism([(-.165, -.083), (.165, -.083), (.165, .083), (-.165, .083)], .014, 'tiny', 'yellow', .004, k, art=('tiny', -.165, -.083, .165, .083)); b.make(name + '_Sign', None, rig=rig)
    # light from the lamp up to the mirror. Only while it shines
    b = B(); b.bone = 'root'; b.mat = 'hot'; p0, p1 = V((0, -.075, 0)), M0 + V((0, -.030, -.12)); mid = V((0, -.235, .20)); b.tube([p0, mid, p1], [.105, .060, .070], 'lasercore', 12, sm=1)
    b.mat = 'glass'; b.tube([p0, mid, p1], [.170, .105, .125], 'glowgold', 12); b.make(name + '_Light', None, rig=rig, sharp=180)
    e = empty(name + '_Beam', None, size=.12); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = 'mirror'; e.matrix_world = Matrix.Translation(M0 + V((0, -.03, 0)))
    side, ph = (1, 0) if first else (-1, pi)

    def pose_(bd=(0, 0, 0), dz=0, hd=(0, 0, 0), bum=(0, 0), fe=(0, 0), mi=(0, 0, 0), mo=(0, 0, 0)):
        D = {'root': I4}; D['body'] = P = about(body, E3(*bd), Z * dz); D['bum'] = P @ about((0, .16, .42), E3(bum[0], 0, bum[1])); D['head'] = H = P @ about(neck, E3(*hd))
        for s in s_: D['ant.' + 'RL'[s > 0]] = H @ about((s * .07, .015, .715), E3(fe[0], s * fe[1], 0))
        D['mirror'] = G = about(GRIP, E3(*mi), V(mo))
        for s in s_:
            a0, h0 = SHOULDER[s], HAND[s]; a1, h1 = P @ a0, G @ h0; d0, d1 = h0 - a0, h1 - a1; u = d0.normalized()
            D['arm.' + 'RL'[s > 0]] = Matrix.Translation(a1) @ d0.rotation_difference(d1).to_matrix().to_4x4() @ Matrix.Scale(d1.length / d0.length, 4, u) @ Matrix.Translation(-a0)
        return D
    aim0 = dict(bd=(-3, 0, 0), hd=(-16, 0, 0), mi=(12, 0, side * 5))

    def aim_(f):
        # it is much too heavy. The mirror goes one way, he goes the other
        a = tau * (f - 1) / 48; q = sin(a + ph); r = sin(2 * a + ph)
        return pose_((-3 + 2 * r, 5 * q, 0), .008 * abs(r), (-16 + 3 * r, -6 * q, 5 * q), (7 * sin(4 * a), 8 * q), (9 * sin(4 * a + 1), 5 * r), (12 + 2 * r, -7 * q, side * 5 + 4 * r), (.022 * q, 0, .008 * r))

    def flash(f):
        # the light hits the glass and pushes him back. Back in the aim on the last frame
        t = f - 1; k = sin(pi * min(1, t / 4) / 2) if t < 4 else 1 - smoothstep(4, 12, t); w = sin(t * 1.4) * (1 - t / 12); r0 = sin(ph)
        return pose_((-3 - 15 * k, 5 * r0 + 4 * w, 0), .02 * k, (-16 + 10 * k, -6 * r0, 5 * r0), (-16 * k, 8 * r0), (9 * sin(1) + 26 * k, 14 * k), (12 - 22 * k, -7 * r0 + 5 * w, side * 5), (.022 * r0, .055 * k, .02 * k))

    def preen(f):
        # nobody to burn: he turns the glass around and has a good look at himself. So does the driver
        a = tau * (f - 1) / 72; q = sin(a + ph); r = sin(2 * a + ph); n = max(0, sin(a + ph)) ** 2
        return pose_((-2 + 2 * r, 4 * q, 4 * q), .010 * abs(r), (-24 + 5 * r, 15 * q, 10 * q), (6 * sin(2 * a), 12 * r), (10 * sin(6 * a) * n, 8 * r), (-6 + 3 * r, 3 * q, side * 172 + 9 * q), (0, .005 * r, .010 * r))

    def flip(f):
        # from the vanity to the attack. Backwards for the way back
        t = f - 1; k = ease([(0, 0), (2, -.06), (9, 1.05), (12, 1)], t); mixed = lambda a, b: a + (b - a) * k; q = sin(ph)
        return pose_((mixed(-2, -3), 0, 8 * sin(pi * min(1, t / 10)) * side), .05 * sin(pi * t / 12), (mixed(-24, -16), 0, 0), (0, 14 * sin(t)* (1 - t / 12)), (14 * sin(pi * t / 12), 0), (mixed(-6, 12), 0, mixed(side * 172, side * 5)), (0, 0, .05 * sin(pi * t / 12)))
    absclip(rig, name + '_Flip', 13, flip); absclip(rig, name + '_Flash', 13, flash); absclip(rig, name + '_Aim', 49, aim_); absclip(rig, name + '_Preen', 73, preen)
    return root


def rainbow_beam():
    # 8 m along -Y from the origin. A white core, a coloured glass shaft, and arrowheads that run ahead so you see where it goes
    root = empty('RainbowBeam'); spin = []
    for i, ray in enumerate(RAYS):
        r0 = empty('RainbowBeam_%d' % (i + 1), root); b = B(); b.mat = 'hot'; b.tube([(0, 0, 0), (0, -.25, 0), (0, -7.75, 0), (0, -8, 0)], [.10, .17, .17, .10], 'bolt', 10); b.make('Beam_%d_Core' % (i + 1), r0, sharp=180)
        b = B(); b.mat = 'glass'; b.tube([(0, 0, 0), (0, -.35, 0), (0, -7.65, 0), (0, -8, 0)], [.22, .46, .46, .22], ray, 6); b.make('Beam_%d_Glass' % (i + 1), r0, sharp=30)
        b = B(); b.mat = 'glow'
        for k in range(8):
            y = -.30 - k; out = .52
            for s in range(3):
                a = tau * s / 3 + (k % 2) * pi / 3; d = V((cos(a), 0, sin(a))); b.tube([d * out * .72 + Y * (y + .30), d * out + Y * (y + .02), d * out * .80 + Y * (y - .42)], [(.05, .03), (.15, .055), (.004, .004)], ray, 6, up=Y.cross(d))
        o = b.make('Beam_%d_Arrows' % (i + 1), r0, sharp=40); o.rotation_mode = 'XYZ'; spin.append(o)

    def run(f):
        for o in spin: o.location = (0, -(f - 1) / 12 * 1.0, 0); o.rotation_euler = (0, radians(60) * (f - 1) / 12, 0)
    clip(spin, 'Beam_Run', 13, run, 1); linear('Beam_Run'); return root


def bounce_flash():
    # a star of glass splinters in all six colours. Faces -Y, turn it to the camera
    root = empty('BounceFlash'); rig = armature('Flash_Rig', {'root': ((0, 0, 0), (0, 0, .2), None), 'star': ((0, 0, 0), (0, 0, .5), 'root'), 'ring': ((0, .02, 0), (0, .02, .5), 'root')}, root); b = B(); b.bone = 'star'
    b.mat = 'hot'; b.prism(star(.62, .40, 6), .14, 'bolt', 'glowgold', .03, FRONT()); b.mat = 'glow'
    for i in range(12):
        a = tau * (i + .5) / 12; d = V((sin(a), 0, cos(a))); l = 1.12 if i % 2 else .82; u = d.cross(Y)
        b.tube([d * .34 + Y * .03, d * (.40 + l * .32) + Y * .01, d * l + Y * .03], [(.030, .02), (.105, .055), (.003, .003)], RAYS[i % 6], 6, up=Y)
    b.bone = 'ring'
    for i in range(6):
        arc = [tau * (i + .06 + .88 * k / 6) / 6 for k in range(7)]; b.tube([(.98 * sin(t), .06, .98 * cos(t)) for t in arc], [(.012, .012)] + [(.055, .030)] * 5 + [(.012, .012)], RAYS[i], 6, up=Y)
    b.make('Flash_Mesh', None, rig=rig, sharp=35)

    def pop(f):
        t = f - 1; k = ease([(0, .10), (2, 1.25), (4, 1), (7, .95), (12, .01)], t); g = ease([(0, .10), (5, 1.15), (12, 1.45)], t) * (1 - smoothstep(8, 12, t) * .99)
        return {'root': I4, 'star': about((0, 0, 0), E3(0, 8 * t, 0), (0, 0, 0), k), 'ring': about((0, .02, 0), E3(0, -10 * t, 0), (0, 0, 0), max(.01, g))}
    absclip(rig, 'Flash_Pop', 13, pop); return root


FILE = 'hall-of-mirrors'; LOOPS = ('MirrorAnt_L_Aim', 'MirrorAnt_R_Aim', 'MirrorAnt_L_Preen', 'MirrorAnt_R_Preen'); LIMIT = {'MirrorAnt_L_Mesh': 9000, 'MirrorAnt_R_Mesh': 9000}
# Beam_Run ends one arrowhead further on and turned by a sixth, which looks the same
INSPECT = {'MirrorAnt_R': (-1.2, 0, 0), 'RainbowBeam': (3, 0, 1), 'BounceFlash': (-3.5, 0, 1)}


def build(): collection('Hall of Mirrors'); return [ant('MirrorAnt_L', True), ant('MirrorAnt_R', False), rainbow_beam(), bounce_flash()]


def level(n): pass
