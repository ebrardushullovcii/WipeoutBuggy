"""Puts the weapon places from spots.py and the chain points from trail.py into the finished tow-truck.blend and exports the GLB again, without baking. Run it after changing one of the two."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from math import radians
from spots import SPOTS
from trail import TRAIL
import export
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.open_mainfile(filepath=ROOT + '/tow-truck.blend', load_ui=False); c = bpy.data.collections['TOW TRUCK']; root = bpy.data.objects['Truck']
for o in list(c.objects):
    if o.name.startswith('Trail_') or o.name.startswith('Spot_') and o.name != 'Spot_Driver': bpy.data.objects.remove(o)


def spot(n, p, rz=0):
    e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = .2; e.empty_display_type = 'ARROWS'; e.parent = root; e.location = p; e.rotation_euler.z = radians(rz)


for i, (x, y) in enumerate(TRAIL): spot('Trail_%02d' % (i + 1), (x, y, 0))
for n, q in SPOTS.items():
    for i, (p, rz, _) in enumerate(q): spot('Spot_' + n + ('' if i == 0 else '_%d' % (i + 1)), p, rz)
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/tow-truck.blend', compress=True); export.run(); print('RESULT places', sum(len(q) for q in SPOTS.values()), 'and', len(TRAIL), 'chain points')
