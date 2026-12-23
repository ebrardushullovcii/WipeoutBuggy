"""Pictures on the finished dam map, flooded for the last ride: python stage.py [view ...] [percent] [samples] -> work/<view>.png
Reads dam-burst.blend, the map, the buggy, the tank and the king's board. The view `film` makes the pictures of a short film in work/film."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
MAP = os.path.join(ROOT, '..', '..'); WANT = [a for a in sys.argv[1:] if not a.isdigit()]; NUM = [int(a) for a in sys.argv[1:] if a.isdigit()] + [100, 32][len([a for a in sys.argv[1:] if a.isdigit()]):]
ride = json.load(open(MAP + '/finale.json'))['board']

# view: second of the finale, camera, what it looks at (from the origin of the pieces), lens. chase: from behind the car
VIEWS = {
    'postcard': (39.6, (-9, -43, 13.6), (-1.7, -4, 5.7), 23),
    'ride': (36.75, 'chase', None, 20),
    'leaks': (37.95, (-13, 88, 3), (3, 12, -3), 26),
    'above': (39.6, (-62, -74, 46), (0, -8, 2), 30),
    'pour': (41.5, (-52, -92, 14), (4, -10, 0), 32),
}


def seat(t):
    """Where the board is at a second of the finale, and its axes."""
    i = max(0, min(len(ride) - 2, int((t - ride[0][0]) / .25))); a, b = V(ride[i][1:]), V(ride[i + 1][1:]); k = (t - ride[i][0]) / .25; p = a.lerp(b, k); d = (b - a).normalized()
    if t > 38.7: d = (d - Z * .10).normalized()
    x = (-d).cross(Z).normalized(); return p - ORIGIN, Matrix((x, -d, x.cross(-d))).transposed()


def film():
    """15 pictures a second: the ride to the wall, the burst from the camera of the postcard, the burst again from the side."""
    shots = [('a', 35, 51, 'ride'), ('b', 38.4, 19, 'postcard'), ('c', 38.6, 45, 'pour')]
    return [('film/%s%03d' % (n, i), (start + i / 15, *VIEWS[v][1:])) for n, start, count, v in shots for i in range(count)]


def main():
    bpy.ops.wm.open_mainfile(filepath=MAP + '/map-dam.blend'); s = bpy.context.scene; new = s.collection
    def link(path, pick, actions=()):
        with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if pick(n)]; b.actions = [n for n in a.actions if n in actions]
        for o in b.objects: new.objects.link(o)
        return b.objects
    for o in s.objects:
        n = o.name
        if o.type == 'MESH' and n.startswith(('Ultimate wave', 'Lake •', 'King stand-in', 'Garage', 'Tank ', 'Hoop', 'Cache')): o.hide_render = True
    # the flood of the last ride: one level for the whole map, with long swells painted on
    n = 90; q = [(-900 + 1800 * i / n, -900 + 1800 * j / n, 26.5) for j in range(n + 1) for i in range(n + 1)]; me = bpy.data.meshes.new('Flood'); me.from_pydata(q, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); o = bpy.data.objects.new('Flood', me); new.objects.link(o)
    m = bpy.data.materials.new('Flood'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb('0f8c86'), 1); b.inputs['Roughness'].default_value = .16
    tex = t.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = .16; tex.inputs['Detail'].default_value = 3; at = t.nodes.new('ShaderNodeTexCoord'); bump = t.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = 1.2; t.links.new(at.outputs['Object'], tex.inputs[0]); t.links.new(tex.outputs[0], bump.inputs['Height']); t.links.new(bump.outputs[0], b.inputs['Normal'])
    ramp = t.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = .42; ramp.color_ramp.elements[1].position = .62; ramp.color_ramp.elements[0].color = (*rgb('0b6f78'), 1); ramp.color_ramp.elements[1].color = (*rgb('27b5a0'), 1); t.links.new(tex.outputs[0], ramp.inputs[0]); t.links.new(ramp.outputs[0], b.inputs['Base Color']); me.materials.append(m)
    piece = [o for o in link(ROOT + '/dam-burst.blend', lambda n: n.startswith('Dam') and 'LOD' not in n) if o]
    for o in piece:
        if o.parent is None: o.location = ORIGIN
    rigs = {o.name: o for o in piece if o.type == 'ARMATURE'}
    tank = link(ART + '/water-tank/water-tank.blend', lambda n: n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n and 'UCX' not in n); root = bpy.data.objects.new('tank', None); new.objects.link(root); root.location = (0, 0, 26)
    for o in tank:
        if o.parent is None: o.parent = root
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None); new.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']
    board = link(ART + '/bosses/surfer-king/kings-board.blend', lambda n: True); hold = bpy.data.objects.new('board', None); new.objects.link(hold)
    for o in board:
        if o.type not in ('MESH', 'ARMATURE', 'EMPTY'): o.hide_render = True
        elif o.parent is None: o.parent = hold
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = NUM[1]; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 32; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 900, NUM[0]; s.render.use_persistent_data = True
    for v, (t, eye, to, lens) in film() if WANT == ['film'] else [(v, VIEWS[v]) for v in WANT or VIEWS]:
        p, R = seat(t); car.hide_render = hold.hide_render = t > ride[-1][0];  car.matrix_world = Matrix.Translation(ORIGIN + p + R.col[2] * .12) @ R.to_4x4(); hold.matrix_world = Matrix.Translation(ORIGIN + p) @ R.to_4x4(); leak, burst = rigs['DamLeak_Rig'], rigs['DamBurst_Rig']; clip = [(leak, 'DamLeak_Run', (t - 35) * FPS + 1)] if t < 38.6 else [(leak, 'DamLeak_Loop', (t - 38.6) * FPS + 1), (burst, 'DamBurst_Break', (t - 38.6) * FPS + 1)]
        for o in piece: o.hide_render = t < 38.6 and 'Burst' in o.name
        f = round(clip[-1][2]); s.frame_set(f)
        for r, name, at in clip:
            for k in r.animation_data.nla_tracks:
                k.mute = k.name != name; k.strips[0].frame_start = 1 + f - round(at) if k.name == name else k.strips[0].frame_start; k.strips[0].extrapolation = 'HOLD'
        s.frame_set(f + 1); s.frame_set(f); c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); new.objects.link(c); c.data.lens = lens; c.data.clip_end = 5000; s.camera = c
        if eye == 'chase': d = -R.col[1]; flat = V((d.x, d.y, 0)).normalized(); eye = p - flat * 11.5 + Z * 5.2; to = p + flat * 12 + Z * 3.
        c.location = ORIGIN + V(eye); c.rotation_euler = (V(to) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
        os.makedirs(ROOT + '/work/film', exist_ok=True); s.render.filepath = ROOT + '/work/%s.png' % v; bpy.ops.render.render(write_still=True); print('OUT', v, flush=True)


main()
