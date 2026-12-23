# writes ../README.md from the tier table and the verified facts
import json
from tiers import *
f=json.load(open('work/facts.json'));T=f['tris'];P=f['pivots'];real=[n for n,_,_ in PARTS]
def diff(path,t):
 v=lambda k:set(visible(k,0) if path=='S' else visible(0,k));a,b=v(t-1),v(t)
 o=lambda s:', '.join(f'`{n}`' for n in real if n in s) or '-'
 return o(b-a),o(a-b)
S=['More damage: huge golden bolt hair','Jumps: raised arms with bolts hopping from ball to ball','**Rain Dancer**: water jar neck, inside-out umbrella, ring of waves','One storm cloud overhead','Five clouds, each with its own bolt','**Big Bang**: spiral storm, white-hot star, glowing eyes']
Q=['Fires faster: spinning fast-forward wheel','Stuns: orbiting dizzy stars','**Thunder Horns**: helmet and horns, giant bolt, fat glowing coil, crab legs','Nearby towers fire faster: four baby coils','Charges the car: roadside boom with a plug','**Mega Battery**: battery neck with a charge level, crown of batteries, bolt eyes']
o=f"""# Livewire 04

The lightning tower. Riptide, the water cannon, is a grumpy, heavy sideways barrel. Livewire is the opposite: a tall, thin-necked, wide-awake maniac with mismatched eyes, a chattering zigzag grin, hair standing on end and a mug of coffee. It stands on a giant buggy tyre because rubber is the only thing keeping it safe from itself.

- **Base tower:** 14.7 m tall, {T['0,0']:,} triangles, 6.4 m wide at the ground
- **Heaviest legal mix:** Storm 2 + Overcharge 6, {T['2,6']:,} triangles
- **Tier 6:** Storm {T['6,0']:,} triangles, Overcharge {T['0,6']:,}
- **Units:** meters. Origin at the center of the base on the ground. The face points to -Y in Blender.
- **Materials:** `M_Livewire_Enamel`, `M_Livewire_Glow` (single sided) and `M_Livewire_Glass`, all on one packed 4096 px color map and one 2048 px roughness/metal map

`lightning-tower.blend` opens on the base tower. To see another tier, open the text `show_tier.py` inside it, set the two numbers and press Run. The GLB contains every part at once, so hide what the tier doesn't use.

## Names

- `LW_` is the base tower, `S1_` to `S6_` the Storm path, `O1_` to `O6_` the Overcharge path. The number is the tier where the part first appears.
- `_FX_` marks frozen lightning and rain. Flicker these or swap them for real effects. Hiding them never leaves a hole.

## What each tier changes

Each row is the change from the tier before it.

| Storm | Look | Show | Hide |
|---|---|---|---|
"""
for i in range(6):a,b=diff('S',i+1);o+=f'| {i+1} | {S[i]} | {a} | {b} |\n'
o+='\n| Overcharge | Look | Show | Hide |\n|---|---|---|---|\n'
for i in range(6):a,b=diff('O',i+1);o+=f'| {i+1} | {Q[i]} | {a} | {b} |\n'
o+="""
**Mixing:** apply both columns. A part is visible only if neither path hides it. The exact rules are in `source/tiers.py`, which the renders and checks also use.

## Moving parts

| Part | Movement | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
"""
par=dict(LW_Head='LW_Body',LW_Jaw='LW_Head',LW_Lever='LW_Body',O1_Flywheel='LW_Body',O2_Stars='LW_Body',O5_Arm='O5_Charger',O6_Charge='O6_Battery',S5_FX_Bolts='S5_Clouds')
for n,_,d in PARTS:
 if any(w in d for w in('turns','spin','tilts','opens','swings','scale','bob')) or 'Brow' in n:
  o+=f"| `{n}` | {d} | `{par.get(n,'LW_Head')}` | {', '.join(f'{x:.2f}' for x in P[n])} |\n"
o+="""
Everything on the head turns with it. The clouds, umbrella, crown and arms are children of `LW_Head`. The waves, legs, baby coils, battery and strike bolts stay with the body.

## Size on the 8 x 8 m square

Everything near the ground stays within 4.0 m of the center, so two towers can stand side by side. Only high parts reach past the square: the tier 5 and 6 clouds (up to 4.5 m from the center, above 16 m) and the charging boom (7.0 m, above 4 m), which hangs over the road like Riptide's barrel does. Two cloud towers right next to each other would have clouds that touch.

## Rebuild

Run from `source` with Blender 5.3. `paint.py` needs Pillow, NumPy and the Windows fonts, but both maps are already here.

```sh
python paint.py
blender -b -P build.py -- save
blender -b -P verify.py       # reopens the blend and GLB and checks them
blender -b -P clearance.py    # sweeps every moving part in all 33 legal mixes
OUT=../renders PCT=100 SPP=96 VIEWS=hero ./render.sh shots.py      # also top, action
OUT=../renders PCT=100 SPP=80 P=storm ./render.sh lineup.py        # also overcharge
```

`stage.py` renders with OptiX. Change that to METAL on the Mac.
"""
open('../README.md','w',encoding='utf-8',newline='\n').write(o)
