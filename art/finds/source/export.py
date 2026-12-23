"""Writes the GLB files again from the .blend files alone, all six or the ones named. blender -b -P export.py -- golden-duck
Every find gets <name>.glb, <name>-lod1.glb and <name>-lod2.glb in ../<file>/, with the same names, bones and clips."""
import bpy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ALL = ('golden-duck', 'wheel-of-misfortune', 'sandcastle', 'leap-of-shame', 'shopping-cart', 'gnorman')
def run(file, opened=True):
    if not opened: bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, file + '.blend'), load_ui=False)
    os.makedirs(os.path.join(ROOT, file), exist_ok=True); s = bpy.context.scene; s.render.fps = 30
    for o in bpy.data.objects: o.hide_set(False); o.hide_viewport = False
    for c in [c for c in bpy.data.collections if c.name.startswith('find ')]:
        n = c.name[5:]; arm = next((o for o in c.objects if o.type == 'ARMATURE'), None)
        for lod in (0, 1, 2):
            keep = {}
            for o in bpy.data.objects:
                on = o.name in c.objects and (o == arm or (o.get('lod') == lod if not arm else o.name.endswith('_LOD%d' % lod))); o.select_set(on)
                if on and not arm and lod: keep[o] = o.name; other = bpy.data.objects.get(o.name[:-5]); other.name = 'x_' + o.name[:-5]; o.name = o.name[:-5]
            if arm:
                bpy.context.view_layer.objects.active = arm
                for t in arm.animation_data.nla_tracks: t.mute = False
            f = os.path.join(ROOT, file, n.lower().replace('_', '-') + ('-lod%d' % lod if lod else '') + '.glb'); bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_yup=True, export_animations=bool(arm), export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False, export_rest_position_armature=True, export_extras=True, export_image_format='AUTO')
            for o, k in keep.items(): o.name = k; bpy.data.objects['x_' + k[:-5]].name = k[:-5]
            if arm:
                for t in arm.animation_data.nla_tracks: t.mute = True
            print('RESULT exported', os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), 'MB', flush=True)
if __name__ == '__main__':
    for n in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ALL): run(n, False)
