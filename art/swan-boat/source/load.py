"""Opens a finished swan (.blend or .glb) and gives its parts by name, ready for pose()."""
from place import *


def load(path):
    path = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if path.endswith('.glb'): reset(); bpy.ops.import_scene.gltf(filepath=path)
    else: bpy.ops.wm.open_mainfile(filepath=path)
    return {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('Rack_', 'QL'))}


def raw(O): return {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in O.items()}
