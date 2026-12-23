"""Writes ../sandcastle-spots.json: where the soft towers and flags stand on the hill. python spots.py (needs only NumPy; reads castle.py as text, so no Blender)"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOP, HIGH, FOOT = 5.6, 2.7, 15.0
def height(r): t = min(1, max(0, (r - TOP) / (FOOT - TOP))); s = t * t * (3 - 2 * t); return HIGH * (1 - (.80 * s + .20 * t)) if t < 1 else 0
assert 'TOP, H, FOOT = 5.6, 2.7, 15.0' in open(H + '/castle.py').read(); o = []
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2; z = height(9.6) - .12; o.append(dict(part='Tower', at=[round(v, 3) for v in (9.6 * math.cos(a), 9.6 * math.sin(a), z)], turn_z=round(math.degrees(a) + 90), flag_low=round(z + 5.95, 2), flag_high=round(z + 8.0, 2)))
    for j in (-1, 1): b = a + j * .30; o.append(dict(part='Small', at=[round(v, 3) for v in (8.3 * math.cos(b), 8.3 * math.sin(b), height(8.3) - .08)], turn_z=round(math.degrees(b) + 90, 1)))
json.dump(dict(note='Blender axes, metres, from the middle of the hill on the ground. Flags sit at the same x and y as their tower.', top_radius_m=5.6, top_height_m=2.7, foot_radius_m=15.0, crown_z=7.2, spots=o), open(H + '/../sandcastle-spots.json', 'w'), indent=1); print(len(o))
