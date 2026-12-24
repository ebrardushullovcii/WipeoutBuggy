"""Lighter versions for far away, which wear the same single paint as the full model. For the spectators of a race and for the buggy.

  blender -b -P bake_far.py -- people <ArtCache/race_SaltRush> <art/race-people>
  blender -b -P bake_far.py -- car <ArtCache/car> <art/buggy-far>

They are made while every part still has its own material, so no triangle ends up between two colours. one_paint.py joins the paints afterwards:
for the spectators right here, for the buggy in Import-OnePaint.ps1. The results are kept in art, so that the import needs no Blender.
"""
import os, re, shutil, sys, tempfile
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one_paint

PEOPLE = (.35, .12, .06)  # how many triangles are left in each lighter version
CAR = (.2, .08)
SIZE = 1024


def lighter(src, out, shares):
    """The same piece with fewer triangles. Corners that only differ in their picture are welded first, or the surface would tear."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src, merge_vertices=True)
    piece = next(o for o in bpy.data.objects if o.type == 'MESH')
    counts = [sum(len(p.vertices) - 2 for p in piece.data.polygons)]
    for o in bpy.data.objects: o.select_set(o is piece)
    bpy.context.view_layer.objects.active = piece
    for k, share in enumerate(shares, 1):
        m = piece.modifiers.new('Lighter', 'DECIMATE'); m.ratio = share; m.use_collapse_triangulate = True
        file = os.path.join(out, f'{os.path.basename(src)[:-4]}_L{k}.glb')
        bpy.ops.export_scene.gltf(filepath=file, use_selection=True, export_apply=True, export_animations=False, export_image_format='NONE')
        piece.modifiers.remove(m)
        j, _ = one_paint.read(file); counts.append(sum(j['accessors'][p['indices']]['count'] // 3 for p in j['meshes'][0]['primitives']))
    print('FAR', os.path.basename(src), counts, 'triangles')


def empty(out):
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(('.glb', '.png', '.json')): os.remove(os.path.join(out, f))


def people(src, out):
    with tempfile.TemporaryDirectory() as tmp:
        for f in sorted(os.listdir(src)):
            if re.match(r'(Kip|Riptide).*_\d+\.glb$', f): shutil.copy(os.path.join(src, f), tmp); lighter(os.path.join(src, f), tmp, PEOPLE)
        empty(out); one_paint.main(tmp, out, SIZE)
    for f in os.listdir(out):  # spectators have plain skin and cloth, so only the colours are needed
        if f.startswith('rest_'): os.remove(os.path.join(out, f))


def car(src, out):
    empty(out)
    for f in sorted(os.listdir(src)):
        if f.endswith('.glb') and not f.startswith('Caliper'): lighter(os.path.join(src, f), out, CAR)


if __name__ == '__main__':
    what, *where = sys.argv[sys.argv.index('--') + 1:]
    dict(people=people, car=car)[what](*where)
