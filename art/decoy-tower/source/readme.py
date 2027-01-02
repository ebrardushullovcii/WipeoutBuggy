"""Writes ../README.md from parts.json, moves.json and the table in tiers.py, so the numbers are always the real ones. python3 readme.py"""
import json,os,re
from math import *
exec(open('tiers.py').read())
J=json.load(open('../parts.json'));M=json.load(open('../moves.json'));T=J['triangles'];about={n:t for n,_,t in PARTS}
tr=lambda k,a,s:sum(T[k][n] for n in visible(a,s));num=lambda v:f'{v:,}'
mix=[(a,s) for a in range(7) for s in range(7) if legal(a,s)];top=max(mix,key=lambda m:tr('full',*m))
SUP=['Spotlights: two film spotlights, beams crossing in the sky','Autographs: pink carpet with gold posts, a pen 9 m tall and a signed photo','**Paparazzi, movie star:** star sunglasses, fur collar, a giant golden star behind him, four flashing cameras','Fan club: a balloon of his own head, bigger than he is','Souvenir shop under his belly, full of little Big Phonys','**World Premiere:** cinema marquee with running lights, curtains, a golden front, and he holds up a gold statue of himself']
STU=['Boxing gloves on springs instead of hands','Crash helmet, chin strap and a taped mattress. The duck gets a helmet too','**Wobble man:** legs and planks are gone, he sits on a big round ball','Ten-ton bottom: the ball is black iron now, with chains','Firework shorts, with 10 TONS as a champion belt','**Blockbuster:** cape, real goggles, a giant rocket with its own opinion, scorched launch pad']
def table(name,L,f):
 o=[f'| {name} | Looks like | Show | Hide | Triangles |','|---|---|---|---|---:|']
 for i,t in enumerate(L,1):
  a,b=set(visible(*f(i-1))),set(visible(*f(i)));q=lambda s:', '.join(f'`{n}`' for n,_,_ in PARTS if n in s) or '-'
  o.append(f'| {i} | {t} | {q(b-a)} | {q(a-b)} | {num(tr("full",*f(i)))} |')
 return '\n'.join(o)
clips='\n'.join(f'| `{c}` | {v["seconds"]:g} s{", loop" if v["loop"] else ""} | {v["about"]} |' for c,v in M['clips'].items())
never=[n for n,f,_ in PARTS if not any(f(*m) for m in mix)]
extra='\n'.join(f'| `{n}` | {about[n]} |' for n in never)
move=[('BP_Body','Everything that topples. Use the formula below'),('BP_Eye_L','BP_Eye_R turns the same way. Up to 24° each way'),('BP_Lid_L','Local X: -40° wide open, 0 as built, +55° shut'),('BP_Brow_L','Up and down on Z, tilt on Y'),('BP_Upper_L','Shoulder. The elbow (`BP_Fore_L`) and wrist (`BP_Hand_L`) hang from it'),('S1_Spring_L','Starts at the elbow. Scale local Z from 1 to 2.5 to punch, and move the glove with it'),('BP_Duck','Rocks on local Y'),('BP_Sign','Swings on local X'),('A1_Lamp_L','Free. The beam hangs from it'),('A2_Pen','Pivot at the nib, so it can be knocked over'),('A3_Cam_1','Free, also 2 to 4. They look at his face'),('A4_Balloon','Sways about its knot, 5° is plenty'),('A6_Statue','Up and down on Z, only with the arms (move `Trophy`)'),('S6_Cape','Flutters on local X, a few degrees')]
import struct
text=f'''# Big Phony 05, the decoy

![Big Phony waving at the beach](renders/hero.jpg)

A badly painted plywood copy of the [water tank](../water-tank) who thinks he's a movie star. The goggles are painted on, the eyes behind them are real. The wrench sign is his nose, the garage is his mouth, and only the front got paint. From behind you see bare plywood, tape and two planks holding him up.

- **Base tower:** 13.9 m tall, {num(tr('full',0,0))} triangles
- **Heaviest allowed mix:** Superstar {top[0]} + Stuntman {top[1]}, {num(tr('full',*top))} triangles
- **Tallest:** 25.4 m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Phony_Paint`, `M_Phony_Glow`, `M_Phony_Glass` and `M_Phony_Beam`, all on one 4096 px color map and one 2048 px roughness/metal map

## Files

| File | What it is |
|---|---|
| `decoy-tower.blend` | All {len(PARTS)} parts and {len(M['clips'])} moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `decoy-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Superstar 3 and Stuntman 0, and its triangles |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py -- save` writes them again.

## What each tier changes

![Superstar, tier 1 to 6](renders/path-superstar.jpg)

`BP_` is the base tower, `A1_` to `A6_` the Superstar path, `S1_` to `S6_` the Stuntman path. Each row is the change from the tier before.

{table('Superstar',SUP,lambda i:(i,0))}

![Stuntman, tier 1 to 6](renders/path-stuntman.jpg)

{table('Stuntman',STU,lambda i:(0,i))}

**Mixing:** ask `visible(superstar, stuntman)` in `source/tiers.py`, or read `parts.json`. Two things only happen in a mix: at Superstar 6 the boxing gloves hold the statue (`A6_Glove_L`, `A6_Glove_R`, `A6_Spring_L`, `A6_Spring_R`), and the crash helmet moves to the statue's head (`A6_Helmet`).

## Moves

![Waving, throwing, sweating, peeking while he dies, falling over, lying on the ball](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
{clips}

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `stretch_z` for each moving part, relative to its parent. One value means it doesn't change. `show` and `hide` say when a part appears or disappears, as time and 1 or 0. Parts that aren't visible at the current tier can be skipped.

**Toppling in any direction.** `Topple` and `BlastLand` also have a curve called `tilt`, in degrees. The arms and face in the file work for every direction, only `BP_Body` has to be calculated:

- **On legs (Stuntman 0 to 2):** turn him by `tilt` around the edge of his feet. That edge is `r` meters from the middle in the falling direction, where `r` is the largest value of `x * dx + y * dy` over the points in `support`.
- **On the ball (3 and up):** he rolls. Turn him around the ball's center, 3.8 m above the ground, and move him `3.8 * tilt` meters (tilt in radians) in the falling direction.
- A negative tilt leans the other way. `topple()` in `source/moves.py` is the whole thing in eight lines.

He lies flat at {M['flat']['legs']}° on legs and {M['flat']['ball']}° on the ball. His nose and shoulders are up to 0.5 m in the ground then, which looks like squashing.

**Blockbuster:** `BlastLaunch`, then the game flies him over while `BlastFall` loops, `BlastLand` on the X, `BlastHome` under the parachute, and `BlastArrive`. The rocket is used up on the way home. Show `S6_Rocket` and `S6_FX_Fuse` again when it's recharged, and players can see when he's ready.

**Extra pieces**, never visible by default:

| Part | What it is |
|---|---|
{extra}

## Moving parts

| Part | Movement |
|---|---|
'''+'\n'.join(f'| `{n}` | {t} |' for n,t in move)+f'''

Parts that end in `_L` are at -X, `_R` at +X. Parts with `_FX_` are light, sparks, flames, smoke and sweat. Swap them for real effects any time, nothing gets a hole.

**Running lights:** show `A6_Bulbs_A` and hide `A6_Bulbs_B`, then swap every 0.15 s.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | {num(tr('full',0,0))} | {num(tr('full',*top))} | 0 m |
| LOD1 | {num(tr('lod1',0,0))} | {num(tr('lod1',*top))} | 45 m |
| LOD2 | {num(tr('lod2',0,0))} | {num(tr('lod2',*top))} | 110 m |

The distances are a starting point, tune them in the game.

## Size

Below 3 m everything stays within 4.25 m of the middle, except the carpet: it lies flat and reaches 7.2 m to the front, with two posts at 6.4 m. **Give the carpet no collision,** so cars drive over it. High up, the widest parts reach 8.5 m (cameras and golden star at Superstar 3 and up, the rocket at Stuntman 6), so two linked towers 18 m apart don't touch.

For collision, one capsule or cylinder with a 3.4 m radius for the body is enough. It should topple with him.

## In the game

![Fans at square 4, with the real tank behind him](renders/action.jpg)

![Falling onto a crowd](renders/topple.jpg)

![From the driver's seat, 60 m away](renders/driver.jpg)

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `clearance.py` tests new parts of one path against the other in all 33 allowed mixes, the arms in every move, and toppling in 16 directions. What still touches is soft on purpose: the fur collar on the mattress, and the cape around the spotlight arms.
- Unreal is not tested yet.

## Rebuild

From `source`, with Blender 5.3.1 and Python with Pillow and NumPy (fonts: `art/lettering.py`):

```sh
python paint.py
blender -b --factory-startup -P build.py -- save
blender -b --factory-startup -P verify.py -- full        # also lod1, lod2
blender -b --factory-startup -P clearance.py -- mix      # also moves, ground
blender -b --factory-startup -P shots.py -- hero 1600 64 # also superstar, stuntman, moves, distance
blender -b --factory-startup -P coast.py -- fans 1600 48 # also topple, driver
blender -b --factory-startup -P icon.py && python icon.py finish
python3 readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `build.py` the base tower, `upgrades.py` the tiers and `moves.py` the moves. The pictures borrow the beach, the coast map, the surfers and the buggy from the other folders and never change them.
'''
open('../README.md','w').write(text)
