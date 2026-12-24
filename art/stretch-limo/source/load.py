"""Opens a finished or half finished limo as name -> object, for the pictures and the tests."""
from place import *


def limo(path):
    path = os.path.join(ROOT, path); S = bpy.context.scene
    if path.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=path); obs = [o for o in S.objects if o.type == 'MESH' and not o.name.startswith('CarpetBurrito') and o.name != 'Carpet']
    else:
        with bpy.data.libraries.load(path) as (x, y): y.objects = x.objects
        obs = [o for o in y.objects if o and o.type == 'MESH' and not o.name.startswith(('QL', 'Carpet.', 'CarpetBurrito')) and o.name != 'Carpet']; [S.collection.objects.link(o) for o in obs]
    O = {o.name.split('.')[0]: o for o in obs}
    for o in O.values(): o.parent = None; o.rotation_mode = 'QUATERNION'
    pose(O); return O


def raw(O): return {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in O.items()}
