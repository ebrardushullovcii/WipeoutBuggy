"""Opens the .blend, then the GLB again, and compares them: triangles, weights, loop seams, poses, clips: python check.py

Also used by spare-sheets/source/check.py. EXTRA(play_frame) adds what only one of the two has to prove.
"""
if 'EXTRA' not in globals():
    exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
    FILE, LOOPS = 'day-out', ('Day_Stand', 'Day_Walk', 'Day_Climb', 'Day_Up')

    def EXTRA(go):
        """Feet on the ground: how high the lowest point of each baby is, over all frames. The nappy may squash 2 cm into the grass."""
        # clip: first frame that has to touch the ground
        for clip_, first, last in (('Day_Stand', 1, 73), ('Day_Walk', 1, 13), ('Day_Fire', 1, 19), ('Day_Hop', 28, 41)):
            for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Day_') and '_LOD' not in o.name]:
                z = []
                for f in range(first, last + 1, 3):
                    go(clip_, f)
                    z.append(float(frozen_points([o])[:, 2].min()))
                need(-.022 < min(z) and max(z) < .045, 'ground %s %s %.3f to %.3f' % (o.name, clip_, min(z), max(z)))
                if o.name == 'Day_Riptide': print('OUT lowest point', clip_, '%.3f to %.3f' % (min(z), max(z)))
bad = []


def need(ok, words):
    if not ok: bad.append(words)


def go(c, f):
    play(c)
    for q in (f + 1, f): bpy.context.scene.frame_set(q)        # plain objects are one step late after a change of clips
    bpy.context.view_layer.update()


def box(o):
    p = frozen_points([o])
    return np.concatenate([p.min(0), p.max(0)])


bpy.ops.wm.open_mainfile(filepath=HOME + '/%s.blend' % FILE)
S = bpy.context.scene
for i in bpy.data.images:
    if i.source == 'FILE': need(i.packed_file, 'not packed ' + i.name)
mesh = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and '_LOD' not in o.name}
count = {n: tris(o) for n, o in mesh.items()}
for n, o in mesh.items():
    need(len(o.data.uv_layers) == 1, 'uv ' + n)
    if o.vertex_groups:
        need(all(len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < .01 for v in o.data.vertices), 'weights ' + n)
clips = {}
for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: clips[t.name] = int(t.strips[0].frame_end)
want = {}
for c, e in clips.items():
    for f in (1, e // 2, e):
        go(c, f)
        want[c, f] = {n: box(o) for n, o in mesh.items()}
    if c in LOOPS:
        gap = max(float(np.abs(want[c, 1][n] - want[c, e][n]).max()) for n in mesh)
        need(gap < .003, 'loop %s jumps %.4f' % (c, gap))
print('OUT clips', clips, flush=True)
EXTRA(go)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 24
bpy.ops.import_scene.gltf(filepath=HOME + '/%s.glb' % FILE)
O = bpy.data.objects
for n in mesh: need(n in O and abs(tris(O[n]) - count[n]) <= .02 * count[n] + 4, 'triangles changed ' + n)
first = min(int(t.strips[0].frame_start) for o in O if o.animation_data for t in o.animation_data.nla_tracks)
for o in O:
    if o.animation_data: o.animation_data.action = None
worst = 0
for (c, f), w in want.items():
    go(c, f if first >= 1 else f - 1)
    for n, a in w.items():
        gap = float(np.abs(a - box(O[n])).max())
        worst = max(worst, gap)
        need(gap < .02, 'pose differs %s %s %d %.3f' % (n, c, f, gap))
print('OUT worst pose difference %.4f m, %d triangles, materials %s' % (worst, sum(count.values()), [m.name for m in bpy.data.materials]))
for l in (1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=HOME + '/%s-lod%d.glb' % (FILE, l))
    M = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]
    need(len(M) == len(mesh), 'lod%d has %d of %d pieces' % (l, len(M), len(mesh)))
    need({t.name for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks} >= set(clips), 'lod%d lost clips' % l)
print('OUT PROBLEMS', bad)
