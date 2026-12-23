"""Day Out: the baby towers get off the car. All nine finished babies get legs, arms, a bottle as big as themselves and a duck on their back.

The babies themselves are read from last-weapons, tower-babies and tower-baby-whistler, with their own faces and their own way to suck and shoot.
A new baby only needs a line in BABIES.
"""
FILE = 'day-out'
SIGNS = fields('dayout', 'back')
REG.update(SIGNS)

FIRST, LATER, WALRUS = 'last-weapons/roof-tower.blend', 'tower-babies/tower-babies.blend', 'tower-baby-whistler/tower-baby-whistler.blend'
# file, sleeves and legs, mittens, energy, and where in its loop it starts
BABIES = {
    'Riptide': (FIRST, 'teal', 'coral', 1, 0), 'BrainFreeze': (FIRST, 'mint', 'red', .5, 20), 'Gusto': (FIRST, 'teal', 'brown', 1, 38), 'Livewire': (FIRST, 'violet', 'ink', 1.5, 9),
    'BigPhony': (FIRST, 'ply', 'pink', 1, 52), 'Kicker': (FIRST, 'lime', 'navy', 1.25, 30), 'Glare': (LATER, None, 'orange', .8, 64), 'Gurgle': (LATER, 'violet', 'gold', .9, 45),
    'Whistler': (WALRUS, 'pup', 'pup', .9, 57),
}
OLD = ('root', 'body', 'head', 'gun', 'lids', 'brows', 'spin', 'hair', 'jaw', 'foot.L', 'foot.R', 'paci', 'cord.1', 'cord.2')
FACE = ('gun', 'lids', 'brows', 'spin', 'hair', 'jaw')

BODY = V((0, .03, .17))
MOUTH = V((0, -.215, .505))
SHOE = 1.22                                                     # the booties are a little larger than in the seat
SOLE = .080 * SHOE                                              # from the ankle to the ground
STAND = .112                                                    # how much higher the body is than in the seat
side = lambda s, p: V((s * p[0], p[1], p[2]))
HIP, KNEE, HEEL = (.070, .022, .205), (.076, .012, .105), (.080, .022, .005)
SHOULDER, ELBOW, HAND = (.108, .012, .372), (.172, -.010, .300), (.165, -.085, .235)
ANKLE = (.094, -.142, .208)
PACK = V((0, .160, .335))
POLE = V((.078, .200, .385))
LONG = .395                                                     # the bottle, from the teat to the bottom


def bones():
    b = {}
    for s, n in ((-1, '.R'), (1, '.L')):
        b['thigh' + n] = (side(s, HIP), side(s, KNEE), 'body')
        b['calf' + n] = (side(s, KNEE), side(s, HEEL), 'thigh' + n)
        b['upperarm' + n] = (side(s, SHOULDER), side(s, ELBOW), 'body')
        b['forearm' + n] = (side(s, ELBOW), side(s, HAND), 'upperarm' + n)
    b['pack'] = (PACK, PACK + Y * .1, 'body')
    b['sign'] = (POLE, POLE + Z * .3, 'pack')
    b['bottle'] = (MOUTH, MOUTH - Y * .2, 'root')
    return b


# ---- the new pieces

def limbs(b, cloth, mitten, paws=False, walrus=False):
    """Chubby legs down to the booties it already has, and arms with mittens."""
    for s, n in ((-1, '.R'), (1, '.L')):
        up, low = 'thigh' + n, 'calf' + n
        first = len(b.f)
        h, k, a = side(s, HIP), side(s, KNEE), side(s, HEEL)
        b.tube([h + Z * .02, h.lerp(k, .5), k.lerp(h, .18), k.lerp(a, .18), k.lerp(a, .6), a], [.056, .058, .052, .050, .047, .043], cloth or 'navy', 12, ends=True, ws=[up, up, {up: .7, low: .3}, {up: .3, low: .7}, low, low])
        if not cloth: wind(b, first, h, a - h, 2, .10)
        b.bone = low
        b.ring((0, 0, 0), .043, .016, 'white', 14, 6, M=Matrix.Translation(k.lerp(a, .72)))
        up, low = 'upperarm' + n, 'forearm' + n
        first = len(b.f)
        h, k, a = side(s, SHOULDER), side(s, ELBOW), side(s, HAND)
        b.tube([h - (k - h) * .25, h.lerp(k, .5), k.lerp(h, .2), k.lerp(a, .2), a.lerp(k, .15)], [.040, .040, .037, .036, .035], cloth or 'navy', 11, ends=True, ws=[up, up, {up: .7, low: .3}, {up: .3, low: .7}, low])
        if not cloth: wind(b, first, h, a - h, 2, .10)
        b.bone = low
        d = (a - k).normalized()
        b.ring((0, 0, 0), .035, .012, 'white', 12, 5, M=aim(a - d * .020, d))
        b.ball(a + d * .022, (.042, .046, .042), mitten, 12, 8)
        b.tube([a + V((-s * .022, -.004, .016)), a + V((-s * .042, -.016, .040))], [.019, .016], mitten, 8, ends=True)
        if paws:
            for q in (-.022, .004, .028): b.ball(a + d * .050 + V((q, 0, .012)), .017, mitten, 7, 5)
        if walrus:                                              # a water wing, three claws, and an ankle above the flipper
            for q in (-.022, .002, .026): b.ball(a + d * .062 + V((q, 0, .006)), (.008, .008, .008), 'tooth', 5, 3)
            b.bone = up
            b.ring((0, 0, 0), .040, .0245, 'orange', 14, 6, M=aim(h.lerp(k, .62), k - h))
            b.bone = 'foot' + n
            b.ball(side(s, (.094, -.170, .204)), (.043, .046, .046), 'pup', 12, 8)


def bottle(b):
    """As big as the baby. The milk is what you see from far away, the glass is only a shine."""
    b.bone = 'bottle'
    F = frame(X, Z, -Y, MOUTH)
    b.lathe([(0, 0), (.011, .002), (.016, .010), (.015, .026), (.022, .040), (.040, .050), (.042, .058)], 'nose', 14, F, cap=False)
    b.lathe([(.047, .050), (.058, .054), (.060, .062), (.060, .086), (.054, .092)], 'coral', 18, F)
    for k in range(12): b.box((.007, .007, .028), 'red', .002, F @ T((.060 * cos(tau * k / 12), .060 * sin(tau * k / 12), .072), (0, 0, 30 * k)), 1)
    shape = [(.050, .092), (.070, .112), (.074, .130), (.074, .205), (.064, .228), (.064, .242), (.074, .264), (.074, .360), (.066, .386), (.040, LONG)]
    b.lathe([(0, .172), (.068, .172), (.068, .205), (.059, .228), (.059, .242), (.068, .264), (.068, .356), (.058, .380), (0, .384)], 'cream', 18, F)
    b.mat = 'glass'
    b.lathe(shape, 'glass', 18, F)
    b.mat = 'paint'
    for z, w in ((.150, .030), (.172, .046), (.194, .030), (.285, .046), (.307, .030), (.329, .046)):
        for s in (-1, 1): b.tube([(MOUTH.x + .0755 * sin(a), MOUTH.y - z, MOUTH.z + s * .0755 * cos(a)) for a in [(-.5 + k / 4) * w / .0755 * 1.2 for k in range(5)]], [(.0032, .0022)] * 5, 'aqua', 4, up=Y)


def duck_pack(b):
    """From behind you see a duck, because the car is always ahead of them. The straps are the belts of the seat, which came along."""
    b.bone = 'pack'
    c = V((0, .208, .322))
    b.ball(c, (.098, .070, .096), 'yellow', 18, 11)
    b.tube([c + V((0, -.02, .088)), c + V((.004, .0, .118)), c + V((-.014, .016, .132))], [.012, .010, .002], 'yellow', 7, sm=2)
    b.ball(c + V((0, .070, -.018)), (.040, .030, .014), 'orange', 12, 6)
    b.ball(c + V((0, .064, -.034)), (.030, .024, .010), 'orange', 10, 5)
    for s in (-1, 1):
        b.eye(c + V((s * .040, .050, .030)), (.027, .031), (s * .30, 1, .16), art='eye', n=14, flat=.5, rim='ink', look=(s * .05, 0))
        b.ball(c + V((s * .066, .046, -.018)), (.014, .008, .010), 'coral', 7, 4)
        b.tube([c + V((s * .088, .0, -.01)), c + V((s * .122, .012, -.030)), c + V((s * .128, .020, -.004))], [(.030, .014), (.024, .012), (.004, .004)], 'gold', 8, up=Y, sm=2, ends=True)
    # the pole on a spring
    b.bone = 'sign'
    p = POLE
    b.tube([p + V((.013 * cos(t * tau * 5), .013 * sin(t * tau * 5), -.045 + .12 * t)) for t in (i / 26 for i in range(27))], .0055, 'chrome', 4)
    b.tube([p + Z * .06, p + Z * .44], .0075, 'chrome', 7, ends=True)
    diamond(b, 'dayout', p + Z * .575)


def diamond(b, field, at, r=.150):
    sign(b, [(0, -r), (r, 0), (0, r), (-r, 0)], .016, field, 'ink', frame(X, Z, -Y, at), r * 1.04)


# ---- one baby

SOURCES = {}


def load(path):
    if path not in SOURCES:
        with bpy.data.libraries.load(os.path.join(ART, path)) as (a, b): b.objects = [n for n in a.objects if n.startswith('Baby_') and '_LOD' not in n]
        SOURCES[path] = {o.name: o for o in b.objects}
        for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return SOURCES[path]


def finished(name):
    """The finished mesh, and how its face moves in its own two clips: (mesh, {clip: [per frame {bone: movement relative to its parent}]})."""
    O = load(BABIES[name][0])
    mesh, rig = O['Baby_' + name], O['Baby_%s_Rig' % name]
    s = bpy.context.scene
    moves = {}
    rest_ = {q.name: q.bone.matrix_local for q in rig.pose.bones}
    for c, n in (('Baby_Suck', 73), ('Baby_Fire', 19)):
        for t in rig.animation_data.nla_tracks: t.mute = t.name != c
        moves[c] = []
        for f in range(1, n + 1):
            s.frame_set(f)
            D = {q.name: q.matrix @ rest_[q.name].inverted() for q in rig.pose.bones}
            moves[c].append({k: D[rig.pose.bones[k].parent.name].inverted() @ D[k] if rig.pose.bones[k].parent else D[k] for k in ('head',) + FACE})
    s.frame_set(1)
    return mesh, rig, moves


def own_colours(me):
    """Lets the finished mesh use the materials that are already here instead of a second copy."""
    for i, m in enumerate(me.materials):
        q = next((x for x in bpy.data.materials if x.name == m.name.split('.0')[0]), m)
        me.materials[i] = q


def pieces(bm, wanted):
    """The loose pieces of a mesh that hang on one of these bones."""
    layer = bm.verts.layers.deform.active
    seen = set()
    for v in list(bm.verts):
        if v in seen or not any(i in wanted for i in v[layer].keys()): continue
        todo, piece = [v], []
        seen.add(v)
        while todo:
            a = todo.pop()
            piece.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o not in seen: seen.add(o); todo.append(o)
        yield piece


def standing_shoes(me, groups):
    """In the seat, a short stub of leg hangs on every bootie, and the bobble sits on the sole side. Off goes the stub, and the bobble moves on top of the toes."""
    feet = {g.index for g in groups if g.name.startswith('foot.')}
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = []
    for piece in pieces(bm, feet):
        ys, zs = [a.co.y for a in piece], [a.co.z for a in piece]
        if max(ys) > -.09: gone += piece
        elif max(ys) - min(ys) < .035 and min(zs) > .245 and abs(sum(a.co.x for a in piece) / len(piece)) - .098 < .004 and max(zs) < .285:
            for a in piece: a.co += V((0, .050, -.004))
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(me)
    bm.free()


def standing_walrus(me, groups):
    """Whistler's baby has two flippers for arms already, but they can't hold a bottle, so new ones replace them. His tail flippers turn flat and move down to where the others have their soles."""
    index = {g.name: g.index for g in groups}
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = [v for piece in pieces(bm, {index['spin']}) for v in piece]
    for piece in pieces(bm, {index['body']}):
        if min(v.co.x for v in piece) > .066 and min(v.co.z for v in piece) > .33: gone += piece
    for s, n in ((1, 'foot.L'), (-1, 'foot.R')):
        c = V((s * .094, -.172, .196))
        # mirrored front to back as well, so the claws and the webbing are on top and not under his feet
        flat = Matrix.Translation(V((s * .094, -.142 - .080 + .0125, .200))) @ Matrix.Scale(.86, 4) @ Matrix.Diagonal((1, -1, 1, 1)) @ T(r=(-12, s * 20, s * 10)).inverted() @ Matrix.Translation(-c)
        for piece in pieces(bm, {index[n]}):
            if sum(v.co.y for v in piece) / len(piece) > -.150: gone += piece          # the stub of leg and its cuff
            else:
                for v in piece: v.co = flat @ v.co
                bmesh.ops.reverse_faces(bm, faces=list({f for v in piece for f in v.link_faces}))
    bmesh.ops.delete(bm, geom=list(set(gone)), context='VERTS')
    bm.to_mesh(me)
    bm.free()


def between(p, q, k):
    """From one set of numbers to the other."""
    if isinstance(p, dict): return {n: between(p[n], q[n], k) for n in p}
    if isinstance(p, (tuple, list)): return tuple(between(a, b_, k) for a, b_ in zip(p, q))
    return p + (q - p) * k


def through(t, *K):
    """Smoothly from pose to pose. K: (time, pose)"""
    if t <= K[0][0]: return K[0][1]
    for (a, p), (c, q) in zip(K, K[1:]):
        if t <= c: return between(p, q, smoothstep(a, c, t))
    return K[-1][1]


# tilt, height above the seat, squash, extra turn of the head | bottle: teat, direction | hands: in the baby's own space | feet: place of the ankle, turn, toes up
BASE = dict(tilt=(0, 0, 0), at=(0, 0, STAND), squash=1, head=(0, 0, 0), teat=(.135, -.175, .505), down=(-.50, -.16, -.62), right=(-.035, -.262, .205), left=(.150, -.232, .400), foot_r=(-.092, .012, SOLE), foot_l=(.092, .012, SOLE), toe_r=(0, -14), toe_l=(0, 14), sway=(0, 0))
DRINK = dict(BASE, tilt=(-7, 0, 0), head=(-13, 0, 0), teat=(0, -.222, .512), down=(0, -.86, .42), right=(-.080, -.345, .535), left=(.080, -.345, .535))
WIDE = dict(BASE, teat=(-.215, -.060, .372), down=(-.42, -.18, -.80), right=(-.215, -.050, .330), left=(.245, -.035, .385))


def build_baby(name):
    file, cloth, mitten, pep, start = BABIES[name]
    old, old_rig, moves = finished(name)
    late = file != FIRST
    B0 = {q.name: (q.head_local.copy(), q.tail_local.copy(), q.parent.name if q.parent else None) for q in old_rig.data.bones}
    rig = armature('Day_%s_Rig' % name, {**B0, **bones()})
    # new pieces, in the baby's own colours
    b = B()
    bottle(b)
    duck_pack(b)
    parts = [b.make('new', None, rig=rig, sharp=58)]
    b = B()
    if late:
        with later_colours():
            limbs(b, cloth, mitten, name == 'Gurgle', name == 'Whistler')
            parts.append(b.make('limbs', None, rig=rig, sharp=62))
    else:
        limbs(b, cloth, mitten)
        parts.append(b.make('limbs', None, rig=rig, sharp=62))
    me = old.data.copy()
    own_colours(me)
    ob = bpy.data.objects.new('Day_' + name, me)
    COL.objects.link(ob)
    for g in old.vertex_groups: ob.vertex_groups.new(name=g.name)
    (standing_walrus if name == 'Whistler' else standing_shoes)(me, ob.vertex_groups)
    ob.parent = rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts + [ob]: o.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    ob.modifiers.clear()
    ob.modifiers.new('Rig', 'ARMATURE').object = rig
    ob.name = 'Day_' + name

    S, E, W = (V((.066, -.102, .398)), V((.030, -.205, .410)), V((.012, -.258, .480))) if late else (V((.045, -.118, .372)), V((.025, -.205, .410)), V((.012, -.258, .480)))
    S2 = V(B0['cord.1'][0])

    def pose(p, face, swing=0):
        """p: the numbers above. face: the frame of its own clips whose face it borrows."""
        D = {'root': I4}
        q = p['squash']
        D['body'] = G = Matrix.Translation(BODY + V(p['at']) + V((p['sway'][0], p['sway'][1], 0))) @ (E3(*p['tilt']).to_4x4() @ Matrix.Diagonal((1 / q ** .5, 1 / q ** .5, q, 1))) @ Matrix.Translation(-BODY)
        neck = V((0, .03, .40))
        D['head'] = H = G @ about(neck, E3(*p['head'])) @ face['head']
        for k in FACE: D[k] = H @ face[k]
        for s, n, f, toe, h in ((-1, '.R', p['foot_r'], p['toe_r'], p['right']), (1, '.L', p['foot_l'], p['toe_l'], p['left'])):
            A = V(f)
            D['foot' + n] = Matrix.Translation(A) @ E3(0, 0, toe[1]).to_4x4() @ E3(90 - toe[0], 0, 0).to_4x4() @ Matrix.Scale(SHOE, 4) @ Matrix.Translation(-side(s, ANKLE))
            up = (E3(0, 0, toe[1]) @ E3(-toe[0], 0, 0) @ Z) * .012
            D['thigh' + n], D['calf' + n] = reach(side(s, HIP), side(s, KNEE), side(s, HEEL), G @ side(s, HIP), A + up, (s * .35, -1, .1))
            D['upperarm' + n], D['forearm' + n] = reach(side(s, SHOULDER), side(s, ELBOW), side(s, HAND), G @ side(s, SHOULDER), G @ V(h), (s * 1, .25, -.7))
        d = (G.to_3x3() @ V(p['down'])).normalized()
        D['bottle'] = Matrix.Translation(G @ V(p['teat'])) @ (-Y).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(-MOUTH)
        D['pack'] = G @ about(PACK, E3(.35 * swing, 0, 0))
        D['sign'] = D['pack'] @ about(POLE, E3(swing, .6 * swing, 0))
        hang = V((.098, -.158, .262))
        D['paci'] = G @ Matrix.Translation(hang - W) @ about(W, E3(-90 + swing, 0, 12))
        D['cord.1'], D['cord.2'] = reach(S, E, W, G @ S, D['paci'] @ W, (.3, -1, 0))
        return D

    suck, fire_ = moves['Baby_Suck'], moves['Baby_Fire']
    calm = min(1, pep)

    def stand(f):
        """Legs are new, and so is standing on them. Looks around, takes a long drink, hiccups."""
        t = f - 1
        a = tau * t / 72
        face = dict(suck[(t + start) % 72])
        k = smoothstep(24, 33, t) * (1 - smoothstep(58, 65, t))
        w = 1 - .6 * k
        p = between(BASE, DRINK, k)
        gulp = k * max(0, sin(tau * t / 9))
        hic = max(0, sin(pi * (t - 66) / 4)) if 66 < t < 70 else 0
        p = dict(p, tilt=(p['tilt'][0] + 2.5 * sin(2 * a), 5 * sin(a) * w, 3 * sin(a + 1) * w), sway=(.014 * sin(a), .008 * sin(2 * a)), at=(0, 0, STAND - .010 * abs(sin(a)) + .028 * hic - .006 * gulp), squash=1 + .012 * sin(4 * a) + .05 * hic - .02 * gulp)
        tap = max(0, sin(2 * a)) * (1 - k) * pep
        p['toe_l'] = (16 * tap, 14)
        face['head'] = I4.lerp(face['head'], 1 - .85 * k)
        if k > .3: face['gun'] = face['gun'] @ I4
        return pose(p, face, 5 * sin(2 * a) + 8 * hic)

    def fire(f):
        """Same timing as in the seat, shot on frame 6. Standing up, the kick is a problem."""
        t = f - 1
        up = ease([(0, 0), (3, 1), (4, 1.1), (6, -.7), (10, .2), (14, 0), (18, 0)], t)
        back = max(0, -up)
        o = ease([(0, 0), (3, .5), (6, 1), (11, .85), (17, 0), (18, 0)], t)
        wob = sin((t - 6) * 1.1) * smoothstep(6, 7, t) * (1 - smoothstep(12, 18, t))
        p = between(BASE, WIDE, o)
        hop = max(0, sin(pi * (t - 4) / 5)) if 4 < t < 9 else 0
        p = dict(p, tilt=(4 * max(0, up) - 20 * back - 5 * wob, 6 * wob, 0), at=(0, .030 * o, STAND - .030 * max(0, up) - .022 * back), squash=1 - .06 * max(0, up) + .04 * back)
        p['foot_r'] = tuple(V(p['foot_r']) + V((0, .070 * o, .040 * hop)))
        p['toe_r'] = (22 * hop, -14 - 10 * o)
        p['toe_l'] = (26 * back + 8 * hop, 14)
        return pose(p, fire_[t], -22 * back + 12 * wob)

    def walk(f):
        """Toddles: straight legs, wide steps, one arm out, the bottle in the other hand. One step per half loop."""
        t = f - 1
        a = tau * t / 12
        p = dict(WIDE, tilt=(9, 9 * sin(a), 7 * cos(a)), at=(0, 0, STAND - .012 + .020 * abs(cos(a))), sway=(-.022 * sin(a), 0), head=(-6, -5 * sin(a), -5 * cos(a)))
        p['right'] = tuple(V(p['right']) + V((0, .030 * sin(a), .020 * cos(a))))
        p['teat'] = tuple(V(p['teat']) + V((0, .030 * sin(a), .020 * cos(a))))
        p['down'] = (-.42, -.18 + .30 * sin(a), -.80)
        p['left'] = (.250, -.050 - .03 * sin(a), .420 + .05 * sin(2 * a))
        for s, n in ((-1, '_r'), (1, '_l')):
            u = (t / 12 + (0 if s < 0 else .5)) % 1
            if u < .5: y, z, toe = STEP * (4 * u - 1), 0, 0                 # on the ground, carried back evenly
            else: v = (u - .5) * 2; y, z, toe = STEP * (1 - 2 * smoothstep(0, 1, v)), .062 * sin(pi * v), 26 * sin(pi * v)
            p['foot' + n] = (s * .100, .012 + y, SOLE + z)
            p['toe' + n] = (toe, s * 20)
        return pose(p, suck[(start + t * 6) % 72], 8 * sin(a * 2))

    CLIMB = dict(BASE, tilt=(10, 0, 0), at=(0, 0, .085), teat=(-.010, .215, .640), down=(0, .05, -1), right=(-.150, -.215, .560), left=(.150, -.215, .560), foot_r=(-.095, -.030, SOLE), foot_l=(.095, -.030, SOLE))

    def climb(f):
        """Backwards, as it has been told: both hands on the car, and one foot looks for the next step. Faces the car."""
        t = f - 1
        a = tau * t / 24
        p = dict(CLIMB, tilt=(10 + 3 * sin(2 * a), 7 * sin(a), 0), sway=(.016 * sin(a), 0), at=(0, 0, .080 + .018 * cos(2 * a)), head=(8, 0, 22 * sin(a)))
        for s, n, h in ((-1, '_r', 'right'), (1, '_l', 'left')):
            u = max(0, s * sin(a))
            j = u * sin(6 * a) * pep
            p['foot' + n] = (s * .100 + .010 * j, -.030 + .110 * u + .028 * j, SOLE + .035 - .085 * u)
            p['toe' + n] = (-28 * u + 12 * j, s * 12)
            p[h] = (s * .150, -.215, .560 + .060 * max(0, -s * sin(a)))
        return pose(p, suck[(start + 3 * t) % 72], 5 * sin(2 * a))

    FALL = dict(CLIMB, tilt=(-16, 0, 0), at=(0, 0, .10), head=(-8, 0, 0), right=(-.215, .010, .610), left=(.215, .010, .610), foot_r=(-.135, -.180, SOLE + .06), foot_l=(.135, -.180, SOLE + .06), toe_r=(40, -20), toe_l=(40, 20))
    SIT = dict(FALL, tilt=(-4, 0, 0), at=(0, 0, -.148), head=(0, 0, 0), right=(-.205, -.090, .245), left=(.205, -.090, .245), foot_r=(-.120, -.250, .060), foot_l=(.120, -.250, .060), toe_r=(78, -16), toe_l=(78, 16))
    PUSH = dict(BASE, tilt=(34, 0, 0), at=(0, .055, .030), head=(-22, 0, 0), teat=(-.010, .215, .640), down=(0, .05, -1), right=(-.125, -.180, .200), left=(.125, -.180, .200))
    TAKE = dict(BASE, tilt=(3, 0, 0), teat=(-.262, .060, .560), down=(-.12, .10, -.60), right=(-.262, .040, .500), left=(.190, -.120, .380))

    def hop(f):
        """Lets go, falls onto the nappy, which is what a nappy is for, bounces, gets up and takes its bottle. The nappy touches the ground on frame 11."""
        t = f - 1
        p = through(t, (0, CLIMB), (4, FALL), (9, FALL), (10, SIT), (13, dict(SIT, at=(0, 0, -.075), right=(-.215, -.02, .42), left=(.215, -.02, .42))), (16, SIT), (18, dict(SIT, at=(0, 0, -.130))), (20, SIT), (27, PUSH), (32, TAKE), (38, BASE), (40, BASE))
        thud = ease([(9, 0), (10, 1), (13, -.35), (16, .5), (19, 0), (40, 0)], t)
        kick = sin(t * 2.4) * (1 - smoothstep(7, 9, t)) * smoothstep(2, 4, t)
        p = dict(p, squash=1 - .22 * thud)
        p['foot_r'] = tuple(V(p['foot_r']) + V((0, .05 * kick, .04 * kick)))
        p['foot_l'] = tuple(V(p['foot_l']) - V((0, .05 * kick, .04 * kick)))
        if t > 8:                                       # heels stay out of the ground while the feet turn
            for n in ('_r', '_l'): x = radians(p['toe' + n][0]); y = p['foot' + n]; p['foot' + n] = (y[0], y[1], max(y[2], SHOE * (.080 * cos(x) + .046 * abs(sin(x)))))
        q = fire_[min(18, max(0, t - 6))] if 6 <= t < 25 else suck[(start + t) % 72]
        return pose(p, q, 26 * thud - 10 * (1 - smoothstep(20, 40, t)) * sin(t * .9))

    def up(f):
        """Home again. Both arms in the air, on tiptoe: carry me."""
        t = f - 1
        a = tau * t / 24
        j = abs(sin(2 * a))
        p = dict(BASE, tilt=(-7, 5 * sin(a), 0), at=(0, 0, STAND + .040 * j), head=(-14, 0, 6 * sin(a)), teat=(-.225, -.075, .655), down=(-.20, -.12, .85), right=(-.205, -.070, .660), left=(.205 + .015 * sin(4 * a), -.080, .670 + .020 * sin(4 * a)))
        for s, n in ((-1, '_r'), (1, '_l')): p['foot' + n] = (s * .092, .012, SOLE + .034 * j); p['toe' + n] = (-20 * j, s * 14)
        return pose(p, suck[(start + t * 3) % 72], 9 * sin(4 * a))

    for clip_, n, fn in (('Day_Climb', 25, climb), ('Day_Hop', 41, hop), ('Day_Walk', 13, walk), ('Day_Fire', 19, fire), ('Day_Up', 25, up), ('Day_Stand', 73, stand)): absclip(rig, clip_, n, fn)
    e = empty('Day_Shot_' + name, None, (0, 0, 0), size=.05)
    e.parent = rig
    e.parent_type = 'BONE'
    e.parent_bone = 'gun'
    gun = rig.data.bones['gun']
    e.matrix_parent_inverse = I4
    e.matrix_basis = (gun.matrix_local @ Matrix.Translation(Y * gun.length)).inverted() @ Matrix.Translation(MOUTH)
    return rig


STEP = .100                                                     # half a step: the baby moves four of these in one loop of Day_Walk


class later_colours:
    """The three youngest babies share a colour map of their own."""

    def __enter__(s):
        import importlib.util
        spec = importlib.util.spec_from_file_location('later', os.path.join(ART, 'tower-baby-whistler', 'source', 'regions.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        s.old, s.mat = dict(REG), dict(MAT)
        s.size = getattr(m, 'SIZE', None)
        REG.clear()
        REG.update(m.R)
        MAT['paint'] = next(x for x in bpy.data.materials if x.name == 'M_Babies_Paint')

    def __exit__(s, *a):
        REG.clear()
        REG.update(s.old)
        MAT.update(s.mat)


def wind(b, first, origin, axis, turns=3, pitch=.16):
    """The stripes of the lighthouse around a sleeve, exactly as on the body of Glare's baby."""
    global _wind
    if _wind is None:
        code = open(os.path.join(ART, 'tower-babies', 'source', 'babies.py'), encoding='utf8').read()
        code = code[code.index('def wind('):]
        env = dict(globals())
        exec(code[:code.index('\n\n\n')], env)
        _wind = env['wind']
    _wind(b, first, origin, axis, turns, pitch)


_wind = None


def back_soon():
    """For the empty seat. It hangs on the empty `Sign` of the seat, in place of `Sign_Plate`."""
    root = empty('Seat_Back')
    b = B()
    b.bone = None
    diamond(b, 'back', V((0, 0, .105)), .125)
    b.make('Sign_Back', root)
    return root


ROW = {}


def build(only=None):
    collection('Day Out')
    names = [n for n in BABIES if not only or n in only]
    load(WALRUS)                                                # first, because his map has room for all three youngest babies
    for n in names: build_baby(n)
    for path in SOURCES.values():
        for o in path.values(): bpy.data.objects.remove(o)
    SOURCES.clear()
    back_soon()
    for i, n in enumerate(names): bpy.data.objects['Day_%s_Rig' % n].location = ROW[n] = (i * .9 - .45 * (len(names) - 1), 0, 0)
    bpy.data.objects['Seat_Back'].location = (-.45 * len(names) - .5, 0, .5)
    return names


LOOPS = ('Day_Stand', 'Day_Walk', 'Day_Climb', 'Day_Up')
