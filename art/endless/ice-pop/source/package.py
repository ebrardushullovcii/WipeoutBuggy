"""Builds ice-pop.blend and three .glb files: the ice pop that bursts. python package.py

IcePopBits looks exactly like Extra_IcePop of surfers.py on frame 1, but every piece is closed and hangs on its own bone.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/pop.py', encoding='utf8').read())
exec(open(HERE + '/lighter.py', encoding='utf8').read())
begin(); collection('01 Ice Pop')
N = len(SEEDS); CUBES = 8; LAST = 46; BANG = 5       # on frame 5 it flies apart

mid = {i + 1: V((x, 0, z)) for i, (x, z) in enumerate(SEEDS)}
bones = {'root': ((0, 0, 0), None), 'splash': ((0, 0, 0), 'root'), 'stick': ((0, 0, STICK[2] / 2), 'root'), 'collar': ((HOLE[0], -.36, HOLE[1]), 'root')}
bones |= {'bit_%d' % i: (p, 'root') for i, p in mid.items()} | {'cube_%d' % (i + 1): ((0, 0, 1.5 + .12 * i), 'root') for i in range(CUBES)}
rig = armature('IcePopBits', bone_table(bones))

b = B(); ice(b, bits=True)
drips(b, lambda x: 'bit_%d' % (min(range(N), key=lambda i: hypot(SEEDS[i][0] - x, SEEDS[i][1] - FOOT)) + 1))
b.bone = 'collar'; collar(b)
stick(b, 'stick'); splash(b, 'splash')
rs = random.Random(12)
for i in range(CUBES):                               # small ice cubes that only show when it bursts
    s = rs.uniform(.13, .20); b.bone = 'cube_%d' % (i + 1); b.box((s, s * .9, s * .95), ('ice', 'frost')[i % 2], s * .16, T((0, 0, 1.5 + .12 * i)), 1)
first = b.make('IcePopBits_' + FLAVOURS[0], rig=rig, sharp=58)

G = 17.
def fall(t, p, v, ground):
    """Where a thrown thing is after t seconds. It bounces twice and stays on the ground. Second value: how long it was in the air."""
    p, v, air = V(p), V(v), 0
    for k in range(3):
        hit = (v.z + sqrt(max(0, v.z * v.z + 2 * G * max(0, p.z - ground)))) / G
        if t <= hit: return V((p.x + v.x * t, p.y + v.y * t, p.z + v.z * t - G * t * t / 2)), air + t
        t -= hit; air += hit * (1 if k == 0 else .5)
        p = V((p.x + v.x * hit, p.y + v.y * hit, ground)); v = V((v.x * .42, v.y * .42, (G * hit - v.z) * .32))
    return p, air


FLY = {}
for i, p in mid.items():
    out = V((p.x * 6.2 + rs.uniform(-.8, .8), (-1, 1, -1)[i % 3] * rs.uniform(1.4, 3.4), rs.uniform(3.6, 5.8) + max(0, p.z - 1.6) * 1.2))
    FLY['bit_%d' % i] = (p, out, V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-.5, .5))).normalized(), rs.uniform(330, 620), .24)
for i in range(CUBES):
    t = tau * (i + rs.random() * .6) / CUBES; q = rs.uniform(3.2, 5.2)
    FLY['cube_%d' % (i + 1)] = (V((0, 0, 1.5 + .12 * i)), V((q * sin(t), -q * cos(t), rs.uniform(4.2, 7.4))), V((rs.uniform(-1, 1), rs.uniform(-1, 1), .3)).normalized(), rs.uniform(400, 900), .08)
FLY['collar'] = (V((HOLE[0], -.36, HOLE[1])), V((-.5, -2.6, 4.2)), V((1, .15, 0)).normalized(), 210, .06)
HIDE = .004                                          # bones cannot be scaled to nothing


def gone(f, start): return max(HIDE, 1 - smoothstep(start, LAST - 1, f))


def burst(f):
    """1 to 4: it swells and shakes. 5: bang. The stick turns over in the air and lands with its message up. All gone on the last frame."""
    D = {}; t = max(0, f - BANG + 1) / 30
    swell = keys(f, [(1, 0), (3, .4), (BANG, 1)])
    for k, (n, (c, v, axis, speed, ground)) in enumerate(FLY.items()):
        cube = n.startswith('cube')
        if f < BANG:
            off = V((c.x, 0, (c.z - 2) * .8)) * .07 * swell + V((.012 * sin(f * 2.6 + k), .012 * cos(f * 3.1 + k), 0)) * swell
            D[n] = Matrix.Translation(off) @ about(c, scl(*(HIDE,) * 3) if cube else I4); continue
        p, air = fall(t, c, v, ground); s = gone(f, 31 + k % 5)
        D[n] = Matrix.Translation(p - c) @ about(c, Matrix.Rotation(radians(speed * air), 4, axis) @ scl(s, s, s))
    c = V((0, 0, STICK[2] / 2))
    # the stick: up, one and a quarter turns backwards, flat on its back, foot to the left so the text reads from the front
    q = smoothstep(BANG, 25, f); h = c.z + 7.4 * t - G * .5 * t * t; land = STICK[1] + .06
    tl = (7.4 + sqrt(7.4 ** 2 + 2 * G * (c.z - land))) / G
    if t > tl: u = t - tl; h = land + max(0, 1.5 * u - G * .5 * u * u); q = 1
    else: q = smoothstep(0, 1, t / tl) if t else 0
    s = gone(f, 40)
    lie = rot('Z', 90 * q) @ rot('X', -90 * q) if q == 1 else rot('Z', 90 * q) @ rot('X', -90 * q - 360 * q)
    lie = rot('Z', -90 * q) @ rot('X', -450 * q)
    D['stick'] = Matrix.Translation(V((0, -.5 * q, h)) - c) @ about(c, lie @ scl(s, s, s))
    s = max(HIDE, 1 - smoothstep(BANG, 18, f)); D['splash'] = scl(1 + .5 * (1 - s), 1 + .5 * (1 - s), s) if s > HIDE else scl(HIDE, HIDE, HIDE)
    move(rig, D)


clip(rig, 'IcePopBits_Burst', LAST, burst, 1)
rest(rig)
made = [no_loose(first)] + [thinner(first, n, share) for n, share in ((1, .42), (2, .18))]
for k, name in enumerate(FLAVOURS[1:], 1):
    for o in list(made[:3]):
        q = bpy.data.objects.new(o.name.replace(FLAVOURS[0], name), flavour(o, k)); COL.objects.link(q); q.parent = rig
        for g in o.vertex_groups: q.vertex_groups.new(name=g.name)
        q.modifiers.new('Rig', 'ARMATURE').object = rig; made.append(q)
for o in made:
    if '_LOD' in o.name: o.hide_render = True
    print('OUT', o.name, tris(o), len(rig.data.bones), 'bones', [round(x, 2) for x in o.dimensions], flush=True)
for a in bpy.data.actions: a.use_fake_user = True
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, LAST


def export(name, meshes, clips):
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig] + meshes: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_animations=clips, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')


export('ice-pop', [o for o in made if '_LOD' not in o.name], True)
for n in (1, 2): export('ice-pop-lod%d' % n, [o for o in made if o.name.endswith('_LOD%d' % n)], False)
for o in made:
    if o is not first: o.hide_set(True)
    if o is not first: o.hide_render = True
bpy.context.scene.frame_set(1)
tidy_file(HOME + '/ice-pop.blend')
print('OUT saved ice-pop')
