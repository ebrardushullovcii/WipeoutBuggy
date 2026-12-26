"""What the shark rider pushes up when she swims under the ski valley: python snow.py [pictures]

Takes the fin, the burst and the bow wave from Redwater (../shark-fin, ../sand-bulge and ../sand-wake.blend) with all their bones and clips, and turns their sand into snow.
Her ears, her hat, the waving hand and the fin keep their colours. All three go in snow.blend and share one picture. One unit is a metre, forward is -Y."""
import colorsys, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; HERS = {'ear_L', 'ear_R', 'hat', 'hand', 'fin', 'tail'}
SNOW_UP = [(.3, '5c93dc'), (.55, '8fb4e6'), (.74, 'c3d7f2'), (.9, 'f4f6fb')]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n, (file, old, new) in enumerate((('shark-fin', 'SharkFin', 'Snow_Fin'), ('sand-bulge', 'SandBulge', 'Snow_Bulge'), ('sand-wake', 'SandWake', 'Snow_Wake'))):
        have = set(bpy.data.actions)
        with bpy.data.libraries.load(str(HERE.parent / (file + '.blend'))) as (a, b): b.objects = [old, old + '_LOD0']; b.actions = a.actions
        rig, me = b.objects
        for o in (rig, me): bpy.context.scene.collection.objects.link(o)
        rig.name = new; me.name = new + '_Mesh'; rig.location.x = n * 24
        rig.animation_data_clear(); rig.animation_data_create()
        for a in sorted(set(b.actions) | (set(bpy.data.actions) - have), key=lambda a: a.name):
            if a.name[-4:-3] == '.': continue
            t = rig.animation_data.nla_tracks.new(); t.name = a.name; s = t.strips.new(a.name, 1, a); s.name = a.name; t.mute = True
            if a.slots: s.action_slot = a.slots[0]
        print(new, [t.name for t in rig.animation_data.nla_tracks], sum(len(p.vertices) - 2 for p in me.data.polygons), 'triangles')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']; im = next(i for i in bpy.data.images if i.name.startswith('shark-sand_color')); N = 1024; im.scale(N, N); a = np.empty(N * N * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, :3].copy()
    keep = Image.new('L', (N, N)); d = ImageDraw.Draw(keep)
    for o in meshes:
        names = [g.name for g in o.vertex_groups]; uv = o.data.uv_layers.active.data; hers = [any(names[g.group] in HERS and g.weight > .5 for g in v.groups) for v in o.data.vertices]
        for p in o.data.polygons:
            if all(hers[i] for i in p.vertices): P = [(uv[l].uv[0] * N, (1 - uv[l].uv[1]) * N) for l in p.loop_indices]; d.polygon(P, fill=255, outline=255); d.line(P + P[:1], fill=255, width=5)
    hi, lo = a.max(2), a.min(2); sat = (hi - lo) / np.maximum(hi, 1e-6); r, g, b = a[..., 0], a[..., 1], a[..., 2]; hue = np.where(r >= hi - 1e-6, (g - b) / np.maximum(hi - lo, 1e-6) * 60, 999); sandy = (hue > 8) & (hue < 44) & (sat > .28) & (np.array(keep) == 0)
    hexed = lambda h: np.array(list(bytes.fromhex(h))) / 255.; snow = np.stack([np.interp(hi, [v for v, _ in SNOW_UP], [hexed(h)[k] for _, h in SNOW_UP]) for k in range(3)], -1); a[sandy] = snow[sandy]
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(HERE / 'snow-color.png'); i = bpy.data.images.load(str(HERE / 'snow-color.png')); i.name = 'shark-snow'; i.pack()
    m = bpy.data.materials.new('Shark snow'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Roughness'].default_value = .5; m.node_tree.links.new(t.outputs[0], q.inputs['Base Color'])
    for o in meshes: o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.scene.render.fps = 30; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'snow.blend'), compress=True)


def pictures():
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'snow.blend'), load_ui=False); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1100, 520; s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; s.world = w
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.2; sun.rotation_euler = (.8, .2, .7); s.collection.objects.link(sun)
    g = bpy.data.meshes.new('floor'); g.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .72, .88, 1); g.materials.append(m); s.collection.objects.link(bpy.data.objects.new('floor', g))
    for name, clip, x in (('Snow_Fin', 'Fin_Run', -13), ('Snow_Bulge', 'Bulge_Burst', 1), ('Snow_Wake', 'Wake', 14)):
        r = bpy.data.objects[name]; r.location.x = x; r.rotation_euler.z = .5; next(t for t in r.animation_data.nla_tracks if t.name == clip).mute = False
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, -30, 13); cam.data.lens = 32; cam.rotation_euler = (V((0, 0, 1.5)) - V(cam.location)).to_track_quat('-Z', 'Y').to_euler(); s.frame_set(36); s.render.filepath = str(HERE / 'renders/snow.jpg'); bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    build()
    if 'pictures' in sys.argv: pictures()
