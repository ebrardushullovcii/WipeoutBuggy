"""Takes Kicker's two maps out of ramp-tower.blend, because they are not in Git on their own: python maps.py -> maps/Kicker_*.png"""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + '/maps', exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE + '/../../../ramp-tower/ramp-tower.blend')
for i in bpy.data.images:
    if i.packed_file and i.name.startswith('Kicker_'): open('%s/maps/%s.png' % (HERE, i.name.split('.')[0]), 'wb').write(i.packed_file.data); print('OUT', i.name)
