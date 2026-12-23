"""Measures what the test of the places needs, into art/car-places/work, which Git ignores: python shapes.py [part ...]

- The space of every weapon part through all its clips, at every level: all 41, the mini evolutions that change something on the car, and the motorcycle's racks.
- The six cars come from car-places/source/cars.py. Run that one first, the monster truck before the others.
car-places/source/shapes.py does the same, but it needs the work folders of other computers. This one only needs what is in Git.
"""
import os
import sys

import bpy
import numpy as np
from math import radians
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ART, 'car-places', 'work')
sys.path.insert(0, os.path.join(ART, 'car-places', 'source'))
sys.dont_write_bytecode = True
from parts import PARTS, NEW

LIST = {}
exec(open(os.path.join(ART, 'more-weapons', 'source', 'place_list.py'), encoding='utf8').read(), LIST)
FILE = {n: f for f, names in LIST['FILES'].items() for n in names} | {n: f + '.blend' for n, f in NEW.items()}
FILE |= {'Coffin': 'last-weapons/sunscreen-slick.blend', 'Cat': 'last-weapons/lightning-link.blend', 'IroningBoard': 'last-weapons/ghost-cars.blend', 'BabySeat': 'last-weapons/roof-tower.blend'}
FILE |= {'Gulp': 'evolutions/gulp/gulp.blend', 'SawHub': 'evolutions/loose-screws/loose-screws.blend'}
EVOLVED = {'BroodNest': 'nest-egg', 'FluffCat': 'static-cling', 'CountBall': 'strike', 'Passenger': 'its-catching', 'CongaDrum': 'conga-line', 'LootBox': 'finders-keepers',
           'Juggler': 'juggling-act', 'SheetStack': 'spare-sheets', 'ChumBucket_Flowers': 'synchronised-sharks', 'Kennel_Bow': 'gift-wrap'}
FILE |= {n: 'evolutions/%s/%s.blend' % (f, f) for n, f in EVOLVED.items()}
BOARDS = {'hero-buggy': 'Buggy', 'motorcycle': 'Motorcycle', 'monster-truck': 'Monster Truck', 'tow-truck': 'Tow Truck', 'ice-cream-truck': 'Ice Cream Truck', 'shopping-cart': 'Shopping Cart'}
HIDE = ('_LOD', 'HitchArms', 'BumperArms', 'RoofArms', 'Beam')      # lighter versions, arms that only belong to single places, light


def thin(points, faces, cell=.015):
    """One triangle for each cell and main direction is enough."""
    t = points[faces]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    key = np.column_stack((np.round(t.mean(1) / cell).astype(int), np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .0015))
    faces = faces[np.sort(np.unique(key, axis=0, return_index=True)[1])]
    used, new = np.unique(faces, return_inverse=True)
    return points[used], new.reshape(-1, 3)


def merge(pieces):
    P, F, k = [], [], 0
    for p, f in pieces:
        P.append(p); F.append(f + k); k += len(p)
    return np.concatenate(P), np.concatenate(F)


def mesh_of(o, inverse):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    m.calc_loop_triangles()
    p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p)
    f = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', f)
    M = np.array(inverse @ e.matrix_world)
    e.to_mesh_clear()
    return p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], f.reshape(-1, 3)


def sweep(name, aim=None, skip=()):
    s, root = bpy.context.scene, bpy.data.objects[name]
    family = [root, *root.children_recursive]
    meshes = [o for o in family if o.type == 'MESH' and not any(k in o.name for k in HIDE)]
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_viewport = o not in meshes
            if o in meshes: o.hide_set(False)
    moving = [o for o in family if o.animation_data] + [k for o in meshes if (k := o.data.shape_keys) and k.animation_data]
    clips = sorted({t.name for o in moving for t in o.animation_data.nla_tracks if t.name not in skip}) or ['']
    whole = None
    for c in clips:
        end, pieces = 1, [whole] if whole else []
        for o in moving:
            for t in o.animation_data.nla_tracks:
                t.mute = t.name != c
                if t.name == c: end = max(end, int(t.strips[0].frame_end))
        for f in range(1, end + 1, 5 if end > 30 else 3):
            s.frame_set(f)
            for a in range(0, 360, 45) if aim else (0,):
                if aim:
                    bpy.data.objects[aim].rotation_euler.z = radians(a)
                    bpy.context.view_layer.update()
                pieces += [mesh_of(o, root.matrix_world.inverted()) for o in meshes]
        whole = thin(*merge(pieces))
    return whole


def bring(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(ART, path)) as (a, b): b.objects = a.objects
    for o in b.objects:
        if o: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()


def save(name, p, f):
    np.savez_compressed(os.path.join(OUT, name + '.npz'), v=p.astype(np.float32), f=f.astype(np.int32))
    print('OUT', name, len(f), p.min(0).round(2), p.max(0).round(2), flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in [a for a in sys.argv[1:] if a != 'boards'] if sys.argv[1:] else [*PARTS, 'Gulp', 'SawHub', *EVOLVED]:
        bring(FILE[n])
        q = LIST['PARTS'].get(n, {})
        p, f = sweep('FryBox' if n == 'LootBox' else q.get('root', n), q.get('aim'), q.get('skip', ()))
        if 'copies' in q:                                   # one on every wheel
            pieces = []
            for at, turn in q['copies']:
                M = np.array(Matrix.Translation(at) @ Matrix.Rotation(radians(turn), 4, 'Z'))
                pieces.append((p @ M[:3, :3].T + M[:3, 3], f))
            p, f = merge(pieces)
        if 'root2' in q:                                    # a left and a right one
            p2, f2 = sweep(q['root2'])
            p, f = merge([(p, f), (p2 + np.array(q['shift2']), f2)])
        if n == 'Kennel_Bow':                               # it turns with the kennel
            bring(FILE['Kennel'])
            at = np.array(bpy.data.objects['Kennel'].matrix_world.inverted() @ bpy.data.objects['Kennel_Turn'].matrix_world)[:3, 3]
            p, f = merge([(p @ np.array(Matrix.Rotation(radians(a), 3, 'Z')).T + at, f) for a in range(0, 360, 30)])
        save('part_' + n, p, f)
    if not sys.argv[1:] or 'boards' in sys.argv:             # the surfboards under the cars, seen from the car, which hops along on its bone
        bring('car-boards/car-boards.blend')
        s = bpy.context.scene
        for car, name in BOARDS.items():
            o, rig = bpy.data.objects['Board ' + name], bpy.data.objects[name + ' board rig']
            pieces, rest = [], rig.data.bones['car'].matrix_local
            for t in rig.animation_data.nla_tracks:
                for u in rig.animation_data.nla_tracks: u.mute = u != t
                for f in range(1, int(t.strips[0].frame_end) + 1, 4 if 'Surf' in t.name else 1):
                    s.frame_set(f)
                    pieces.append(mesh_of(o, (rig.matrix_world @ rig.pose.bones['car'].matrix @ rest.inverted()).inverted()))
            save('board_' + car, *thin(*merge(pieces)))
    if not sys.argv[1:]:
        bring('car-places/motorcycle-racks.blend')
        for o in bpy.data.objects:
            if o.name.startswith('Rack_'): save('rack_' + o.name[5:], *mesh_of(o, Matrix()))
