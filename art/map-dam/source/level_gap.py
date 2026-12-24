"""Levels the ground between the two middle houses of the sunken town, at (-16, 104). map-dam.blend has it. Run it again after building that file from its scripts.

  python art/map-dam/source/level_gap.py            says what it would move
  python art/map-dam/source/level_gap.py write      moves it and saves map-dam.blend

Python with bpy, or blender -b -P with the same words after --. It works on the blend as it is, so run it after everything else. A second run finds nothing left to move.

The street climbs between the houses, and it climbs higher in the middle than beside the walls. Cars drive with one side in that dip, tip over and get trapped below the
roofs. This lifts the ground to the height it has in the middle, from wall to wall. It lowers nothing, and the way up stays as steep as it was. Where a house ends, the lifted
ground runs out in a slope a car can drive on. A straight edge there would be a wall of earth up to 4 m high, and steep.py wouldn't allow it.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

MIDDLE, SOUTH = -15.7, 91.0  # metres
WALLS = ((-18.8, 105.2), (-13.2, 111.2))  # the west and the east house: where the wall along the gap stands, and where it ends in the north
INSIDE = 1.5  # the ground is lifted this far into the houses too, so nobody sees an edge along the wall
SLOPE = 0.6  # how steeply it runs out, 31 degrees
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

    points = [(v, out @ v.co) for v in ground.data.vertices]
    near = [(v, p) for v, p in points if -45 < p.x < 15 and SOUTH < p.y < 130]
    (west, west_end), (east, east_end) = WALLS
    lift, edge = {}, []
    for v, p in near:
        end = west_end if p.x < MIDDLE else east_end
        behind_wall = p.x < west or p.x > east
        if not west - INSIDE < p.x < east + INSIDE or p.y > end - (1.1 if behind_wall else 0):
            continue
        z = middle(p.y)
        if z is None:
            continue
        lift[v.index] = z
        if not behind_wall:
            edge.append((p.x, p.y, max(z, p.z)))
    for v, p in near:
        in_house = p.x < west and p.y < west_end or p.x > east and p.y < east_end
        if v.index not in lift and not in_house:
            lift[v.index] = max(z - SLOPE * math.hypot(p.x - x, p.y - y) for x, y, z in edge)
    todo = [(v, p, lift[v.index]) for v, p in near if v.index in lift and lift[v.index] - p.z > 0.15]  # less is only the slope between two points
    print(f'{len(todo)} points to lift, by {max((z - p.z for _, p, z in todo), default=0):.2f} m at most')
    if write and todo:
        for v, p, z in todo:
            v.co = back @ Vector((p.x, p.y, z))
        ground.data.update()
        bpy.ops.wm.save_mainfile(compress=True)
        print('Saved', BLEND.name)


if __name__ == '__main__':
    level('write' in sys.argv[1:])
