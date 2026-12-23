"""Builds every part. Used by save.py, look.py and the checks. python build.py count shows the triangles"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import kit
bpy.context.scene.unit_settings.system = 'METRIC'; materials(); start()
for f in ('figure', 'base', 'bigtalk', 'audiobook', 'extras', 'solid'):
    if os.path.exists(HERE + '/' + f + '.py'): exec(compile(open(HERE + '/' + f + '.py').read(), f + '.py', 'exec'))
for o in P.values():
    if not o.get('shown', True): o.scale = (.001,) * 3
bpy.context.view_layer.update()
if __name__ == '__main__' and 'count' in sys.argv:
    for n, o in P.items(): print('%-24s %6d' % (n, tris(o)))
