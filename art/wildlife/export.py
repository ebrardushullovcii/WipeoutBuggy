"""Writes one GLB per animal beside its .blend, with all four levels, the skeleton and every clip, then loads it into an empty scene and compares.
The GLBs are local build products and stay out of Git.

  blender -b --factory-startup --python-exit-code 1 -P export.py                 all of them
  blender -b --factory-startup --python-exit-code 1 -P export.py -- Vulture      only some"""
import json, sys
from pathlib import Path
import bpy
import numpy as np
ROOT = Path(__file__).resolve().parent


def look(name, clips):
    """Triangles, size, paint, and where every bone is in the middle and at the end of each clip."""
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    out = dict(meshes={}, moves={})
    for o in bpy.data.objects:
        if o.type != 'MESH' or '_LOD' not in o.name:
            continue
        m = o.data
        m.calc_loop_triangles()
        co = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        dye = m.color_attributes[0]
        c = np.empty(len(dye.data) * 4, np.float32)
        dye.data.foreach_get('color', c)
        out['meshes'][o.name] = len(m.loop_triangles), co.min(0), co.max(0), c.reshape(-1, 4).min(0), c.reshape(-1, 4).max(0), len(m.materials)
    for clip in clips:
        a = bpy.data.actions[clip['clip']]
        rig.animation_data.action = a
        rig.animation_data.action_slot = a.slots[0]
        for f in (0, clip['frames'] // 2, clip['frames']):
            bpy.context.scene.frame_set(f)
            out['moves'][clip['clip'], f] = {b.name: np.array(b.matrix @ b.bone.matrix_local.inverted()) for b in rig.pose.bones}
    return out


def pack(name):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / (name + '.blend')))
    s = bpy.context.scene
    rig = bpy.data.objects[name]
    clips = json.loads(rig['clips'])
    for c in bpy.data.collections:
        c.hide_viewport = c.hide_render = False
    before = look(name, clips)
    # The paint goes out through an unwired colour, as in art/plants, so that its alpha survives
    nt = bpy.data.materials['Wildlife'].node_tree
    b = nt.nodes['Principled BSDF']
    for key in ('Base Color', 'Roughness'):
        for l in list(b.inputs[key].links):
            nt.links.remove(l)
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (1, 1, 1, 1), .56
    s.frame_set(0)
    file = ROOT / (name + '.glb')
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                              export_animations=True, export_animation_mode='ACTIONS', export_anim_slide_to_zero=False, export_force_sampling=True, export_optimize_animation_size=True,
                              export_rest_position_armature=True, export_extras=True, export_influence_nb=4)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(file))
    after = look(name, clips)
    worst = 0
    for n, (tris, lo, hi, c0, c1, mats) in before['meshes'].items():
        t, lo2, hi2, d0, d1, m2 = after['meshes'][n]
        assert t == tris and m2 == mats == 1, n
        assert np.allclose(lo, lo2, atol=1e-4) and np.allclose(hi, hi2, atol=1e-4), n
        assert np.allclose(c0, d0, atol=.01) and np.allclose(c1, d1, atol=.01), (n, c0, d0, c1, d1)
    for k, pose in before['moves'].items():
        for b, m in pose.items():
            if abs(np.linalg.det(m[:3, :3])) > 1e-6:  # the folded or open wings that are hidden right now
                worst = max(worst, np.abs(m - after['moves'][k][b]).max())
    assert worst < .02, worst
    print('Round trip OK', name, {n: v[0] for n, v in sorted(before['meshes'].items())}, len(clips), 'clips, bones off by at most %.1f mm' % (worst * 1000), '%.1f MB' % (file.stat().st_size / 1e6), flush=True)


if __name__ == '__main__':
    names = [p.stem for p in sorted(ROOT.glob('*.blend'))]
    for n in [a for a in sys.argv[1:] if a in names] or names:
        pack(n)
