"""Levels the ground between the two middle houses of the sunken town, at (-16, 104). Not in map-dam.blend yet: it goes in with the next change of the dam that needs an import anyway.

  python art/map-dam/source/level_gap.py            says what it would move
  python art/map-dam/source/level_gap.py write      moves it and saves map-dam.blend

Python with bpy, or blender -b -P with the same words after --. It works on the blend as it is, so run it after everything else. A second run finds nothing left to move.

The street climbs between the houses, and it climbs higher in the middle than beside the walls. Cars drive with one side in that dip, tip over and get trapped below the
roofs. This lifts the ground to the height it has in the middle, from wall to wall. It lowers nothing, and the way up stays as steep as it was.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

WEST, EAST, MIDDLE, SOUTH, NORTH = -22.3, -9.7, -15.7, 91.0, 117.0  # metres: the walls of both houses reach a bit into it
BLEND = Path(__file__).resolve().parent.parent / 'map-dam.blend'


def level(write):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    ground = bpy.data.objects['Dam • ground']
    out = ground.matrix_world
    back = out.inverted()
    seen = {}

    def middle(y):
        """How high the ground is in the middle of the gap, before anything moves."""
        y = round(y, 2)
        if y not in seen:
            hit, at, _, _ = ground.ray_cast(back @ Vector((MIDDLE, y, 200)), back.to_3x3() @ Vector((0, 0, -1)))
            seen[y] = (out @ at).z if hit else None
        return seen[y]

    todo = []
    for v in ground.data.vertices:
        p = out @ v.co
        if WEST < p.x < EAST and SOUTH < p.y < NORTH:
            z = middle(p.y)
            if z is not None and z - p.z > 0.15:  # less is only the slope between two points
                todo.append((v, p, z))
    print(f'{len(todo)} points to lift, by {max((z - p.z for _, p, z in todo), default=0):.2f} m at most')
    if write and todo:
        for v, p, z in todo:
            v.co = back @ Vector((p.x, p.y, z))
        ground.data.update()
        bpy.ops.wm.save_mainfile(compress=True)
        print('Saved', BLEND.name)


if __name__ == '__main__':
    level('write' in sys.argv[1:])
