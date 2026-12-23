# Builds an evolution's finished file: python package.py nest-egg|bubble-wrap -> <name>.blend with the full and two lighter meshes, plus <name>.glb
import os, sys
SET = sys.argv[-1]; _D = os.path.dirname(os.path.abspath(__file__)); _F = os.path.normpath(os.path.join(_D, '..', '..', SET, 'source', SET.replace('-', '_') + '.py')); __file__ = _F; exec(open(_F, encoding='utf8').read())
begin(); build(); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 48; s.frame_set(1); DEL = [c for c in bpy.data.collections]
ROOT = HOME; exec(_read('super-weapons/source/package.py', 'def islands(bm):', 'full=[o for c in DEL').replace("FACE=lambda c:c.y<-.22 and abs(c.x)<.36 and 1.35<c.z<1.95", "FACE=lambda c:False").replace('4096', '2048').replace("('eye','eyemad','dropit','walkies','news2')", "('eye','eyemad','plate','sticker','nopop','tape')").replace("'Water' in m.name", "'Film' in m.name"))
full = [o for c in DEL for o in c.objects if o.type == 'MESH']; low_ = {n: [lighter(o, n, LODS[o.name][n - 1]) for o in full] for n in (1, 2)}
for a in bpy.data.actions: a.use_fake_user = True
collection('Studio (not exported)')
for n, r, e, c in (('Key', (46, 0, -34), 3.6, (1, .94, .84)), ('Rim', (-60, 0, 20), 2, (.8, .95, 1))): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = c; l.angle = .2; o = bpy.data.objects.new(n, l); COL.objects.link(o); o.rotation_euler = [radians(a) for a in r]
s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .6; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
[bpy.data.materials.remove(m) for m in list(bpy.data.materials) if not m.users]; bpy.ops.outliner.orphans_purge(do_recursive=True)
for o, a, b in zip(full, low_[1], low_[2]): print('OUT', o.name, '|', tris(o), '|', tris(a), '|', tris(b), '|', len(o.find_armature().data.bones) if o.find_armature() else 0, 'bones |', [m.name for m in o.data.materials], flush=True)
bpy.ops.file.pack_all(); TD = {'__name__': 'tidy', '__file__': 'x'}; exec(_read('super-weapons/source/tidy.py'), TD); TD['tidy_save'](HOME + '/%s.blend' % SET)
for o in bpy.data.objects:
    if o.animation_data: [setattr(t, 'mute', False) for t in o.animation_data.nla_tracks]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for c in DEL for o in c.objects if o.type != 'MESH' or o in full]
bpy.ops.export_scene.gltf(filepath=HOME + '/%s.glb' % SET, export_format='GLB', use_selection=True, export_yup=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_extras=True, export_image_format='AUTO'); print('OUT saved', SET)
