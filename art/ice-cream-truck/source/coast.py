# Pictures on the real coast map, run by shots.py. Staging helpers follow more-weapons/source/shot.py.
GR = D.objects['Sunbreak • ground']; k, i = COAST[NAME]; RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z'); RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y')


def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
def on(p, dz=0): return V((p[0], p[1], height(p[0], p[1]) + dz))
def tilt(x, y, e=1.4): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
def yaw(d): return degrees(atan2(d.y, d.x)) + 90


from math import degrees, atan2
q = [p.co.to_3d() for p in D.objects['SurferPath_0%d' % k].data.splines[0].points]; p0 = q[i]; d = q[min(i + 4, len(q) - 1)] - q[max(i - 4, 0)]; d.z = 0; d.normalize(); n = V((d.y, -d.x, 0))


def actors(path, clips):
    out = []; o, acts = bring(path, lambda s: True, acts=[c for c, _ in clips if c]); arm = next(x for x in o if x.type == 'ARMATURE'); skin = [x for x in o if x.type == 'MESH' and (x.parent == arm or x.find_armature() == arm)] or [x for x in o if x.type == 'MESH']
    for c, f in clips:
        if c:
            ac = next(x for x in acts if x.name.split('.')[0].split(' | ')[0] == c); arm.animation_data.use_nla = False; arm.animation_data.action = ac; arm.animation_data.action_slot = ac.slots[0]
        S.frame_set(f); out.append(freeze(skin, arm.matrix_world.inverted() if c else Matrix()))
    D.batch_remove(o); return out


def crowd(centre, count, wide, long, look, keep, sets, gap=.95):
    pl = []
    for _ in range(count * 14):
        if len(pl) >= count: break
        c = V(centre) + n * U(-1, 1) * wide + d * U(0, 1) * long
        if not keep(c) or any((c - o).xy.length < gap for o in pl): continue
        pl.append(c); s = ran.choice(sets(c)); a = V(look) - c if look else d; put(s, Matrix.Translation(on(c)) @ RZ(yaw(a) + U(-16, 16)))


def cull():
    bpy.context.view_layer.update(); M = S.camera.matrix_world.inverted(); w = 18 / S.camera.data.lens * 1.25; g = []
    for o in D.objects:
        if o.type != 'MESH' or o.hide_render or ACT in o.users_collection or o.name not in S.objects: continue
        c = M @ (sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8); r = max(o.dimensions) * .75
        if r < 20 and (c.z > r + 6 or abs(c.x) > w * max(0, -c.z) + r + 5): g.append(o)
    D.batch_remove(g)


CROWD = ART + '/surfers/crowd/surfer-crowd.blend'; LOOKS = ('june', 'finn', 'coco', 'bo', 'luna', 'kip')


def cast(clips):
    """(look, clip, frame) -> frozen mesh, feet at the origin, looking along -Y"""
    o, acts = bring(CROWD, lambda n: n.endswith('_LOD0') or not n.startswith('surfer-'), acts=sorted({q for q, _ in clips})); arm = next(x for x in o if x.type == 'ARMATURE'); arm.animation_data_create(); arm.animation_data.use_nla = False; out = {}
    for cl, f in clips:
        ac = next(x for x in acts if cl in x.name); arm.animation_data.action = ac; arm.animation_data.action_slot = ac.slots[0]; S.frame_set(f)
        for x in o:
            if x.type == 'MESH' and '_LOD0' in x.name: x.hide_render = False; out[x.name.split('-')[1].split('_')[0], cl, f] = freeze([x], arm.matrix_world.inverted())
    D.batch_remove(o); return out


if NAME == 'queue':
    # the truck strolls up the road with everybody in line behind it, June first
    M = Matrix.Translation(on(p0)) @ tilt(p0.x, p0.y) @ RZ(yaw(-d)); truck(M, 'nana-nitro', 10, at=1.42, number=99, steer=-5)
    fr = (1, 5, 9, 13); P_ = cast([('Run', f) for f in fr]); last = None; j = 0; path = [on(p0 + d * (3.9 + .95 * i) + n * (.9 * sin(i * .33) * min(1, i / 5))) for i in range(34)]
    for i, q in enumerate(path[:-1]):
        look = LOOKS[i % 6] if i else 'june'; v = (path[max(i - 1, 0)] - path[i + 1]).normalized(); put(P_[look, 'Run', fr[(i * 3) % 4]], Matrix.Translation(q) @ RZ(yaw(v) + U(-6, 6)))
    camera(on(p0 - d * 5.0 + n * 7.6, 4.6), on(p0 + d * 5.4) + Z * .9, 27)
cull()
render()
