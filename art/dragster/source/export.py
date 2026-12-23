"""Writes dragster.glb from dragster.blend. Needs nothing else from this folder.
From art/dragster:  blender -b dragster.blend --factory-startup --python-exit-code 1 -P source/export.py"""
import bpy, os, json, struct


def no_paths():
    """Blender remembers full folder paths. This drops them before saving."""
    for i in bpy.data.images:
        if i.packed_file:
            i.filepath_raw = '//' + i.name + '.png'
            for q in i.packed_files: q.filepath = i.filepath_raw
    for s in bpy.data.screens:
        for a in s.areas:
            for v in a.spaces:
                if v.type == 'FILE_BROWSER' and v.params: v.params.directory = b'//'


def run(coll='DRAGSTER', f=None):
    f = f or bpy.data.filepath[:-6] + '.glb'
    want = {o.name for o in bpy.data.collections[coll].all_objects}; bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects: o.hide_viewport = False; o.hide_set(False); o.select_set(o.name in want)
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_extras=True, export_animations=False, export_morph=True, export_yup=True)
    with open(f, 'rb') as h: h.read(12); n = struct.unpack('<II', h.read(8))[0]; got = {q['name'] for q in json.loads(h.read(n))['nodes']}
    assert got == want, ('parts missing from the GLB', want ^ got)
    print('RESULT exported', len(got), 'nodes,', os.path.getsize(f) // 1048576, 'MB')


if __name__ == '__main__': run()
