"""Writes ../ice-cube.glb for the game from ../ice-cube.blend: python pack.py  (Blender 5.3 as a Python module). The names are those in Game/Tools/pieces/Ship.py."""
import sys
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'source')); sys.dont_write_bytecode = True
import paint
# Two of them stand everywhere on deck, so the game starts from their second version: name in the .blend, name in the game
THINGS = {**{f'Ice Cube {i}': f'Ice_Cube_{i}' for i in range(5)}, 'Ice Inside': 'Ice_Inside', 'Lounger Aqua': 'Lounger_Aqua', 'Lounger Coral': 'Lounger_Coral', 'Loose Ball_LOD1': 'Loose_Ball', 'Pool Melt': 'Pool_Melt'}
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / 'ice-cube.blend'))
toys, ice, glass, glow = paint.look('Ship_Paint'), paint.look('Ship_Frost', .3), paint.look('Ship_Ice', .12, 0, .3), paint.look('Ship_Glow', .4, .55)
looks = {'Ship toys': toys, 'Ship ice': (ice, glass), 'Ship inside ice': glow}; out = []
for old, new in THINGS.items():
    o = bpy.data.objects[old]; o.name = new; o.data.name = new; names = [m.name for m in o.data.materials]; paint.wear(o.data, [looks[n] for n in names]); out.append(o); print(f'{new:16} {len(o.data.polygons):6} triangles, paints', [m.name for m in o.data.materials])
paint.export(str(HERE.parent / 'ice-cube.glb'), out)
