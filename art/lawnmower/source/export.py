"""Writes lawnmower.glb and the two lighter ones from lawnmower.blend. Needs nothing else from this folder.
From art/lawnmower:  blender -b lawnmower.blend --factory-startup --python-exit-code 1 -P source/export.py"""
import bpy, os, json, struct


def no_paths():
    """Blender remembers full folder paths. This drops them before saving."""
    for i in bpy.data.images:
        if i.packed_file:
            i.filepath_raw = '//' + i.name + '.png'
            for q in i.packed_files: q.filepath = i.filepath_raw
    for l in list(bpy.data.libraries):
        assert not [i for i in bpy.data.user_map() if i.library == l], l.name      # everything was copied, only the note of where it came from is left
        bpy.data.libraries.remove(l)
    for s in bpy.data.screens:
        for a in s.areas:
            for v in a.spaces:
                if v.type == 'FILE_BROWSER' and v.params: v.params.directory = b'//'


def run():
    for col, end in (('LAWNMOWER', ''), ('LAWNMOWER_LOD1', '-lod1'), ('LAWNMOWER_LOD2', '-lod2')):
        f = bpy.data.filepath[:-6] + end + '.glb'; c = bpy.data.collections[col]; hid = c.hide_viewport; c.hide_viewport = False
        want = {o.name for o in c.all_objects}; bpy.context.view_layer.update()
        for o in bpy.context.view_layer.objects: o.hide_viewport = False; o.select_set(o.name in want)
        bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_extras=True, export_animations=False, export_morph=True, export_yup=True); c.hide_viewport = hid
        with open(f, 'rb') as h: h.read(12); n = struct.unpack('<II', h.read(8))[0]; got = {q['name'] for q in json.loads(h.read(n))['nodes']} - {'Mower'}
        assert got == want - {'Mower'}, ('parts missing from the GLB', want ^ got)
        print('RESULT exported', os.path.basename(f), len(got), 'nodes, %.1f MB' % (os.path.getsize(f) / 1e6))


if __name__ == '__main__': run()
