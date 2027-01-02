"""Writes ../README.md from parts.json, moves.json, the last check and tiers.py, so the numbers are always the real ones. python3 readme.py"""
import json,re
exec(open('tiers.py').read())
J=json.load(open('../parts.json'));M=json.load(open('../moves.json'));T=J['triangles'];about={n:t for n,_,t in PARTS}
tr=lambda k,a,s:sum(T[k][n] for n in visible(a,s));num=lambda v:f'{v:,}'
mix=[(a,s) for a in range(7) for s in range(7) if legal(a,s)];top=max(mix,key=lambda m:tr('full',*m))
SZ={tuple(map(int,m[0:2])):tuple(map(float,m[2:])) for m in re.findall(r'SIZE \((\d), (\d)\) height ([\d.]+), reaches ([\d.]+) m from the center, ([\d.]+) m below',open('../work/c_verify_full.txt').read())}
hi=max(v[0] for v in SZ.values());wide=max(v[1] for v in SZ.values());low=max(v[2] for v in SZ.values())
SPIN=['Wider bowl: a second, much wider bowl that spills over all the way round','Stir it up: the fork is gone, he carries a plunger as long as a truck like a sceptre','**Double flush:** two heads back to back under one arch, with two crowns, two chains and one plunger to argue about','Dizzy: spirals for eyes, and a ring of rubber fish circles both heads','Heavy duty: steel bowls with iron bands and a huge red valve wheel','**Maelstrom:** the sea itself as a hat, with a small ship going round in it']
PLUG=['Strong pull: a thick brass pipe winds around him, with a gauge for his thirst','Soaked: two shower heads, always running','**Plughole:** the bowl becomes a huge black drain with a chrome grid for teeth, and the plug on its chain is his necklace','Big gulp: fat cheeks, a napkin, and a pair of legs that did not get chewed enough','Blocked pipes: four bent pipes shoot up fountains, one has a flip-flop in it','**Royal Flush:** golden throne, ermine cape, a crown as big as a car and five giant playing cards']
def table(name,L,f):
 o=[f'| {name} | Looks like | Show | Hide | Triangles |','|---|---|---|---|---:|']
 for i,t in enumerate(L,1):
  a,b=set(visible(*f(i-1))),set(visible(*f(i)))
  def q(s):
   n=[p for p,_,_ in PARTS if p in s];h=[p for p in n if re.match(r'C3_\w+_[LR]$',p) and p[:-2]+'_L' in n and p[:-2]+'_R' in n];out=[]
   for p in n:
    if p in h:
     if p.endswith('_L'):out.append(f'`{p}`/`R`')
    else:out.append(f'`{p}`')
   return ', '.join(out) or '-'
  o.append(f'| {i} | {t} | {q(b-a)} | {q(a-b)} | {num(tr("full",*f(i)))} |')
 return '\n'.join(o)
clips='\n'.join(f'| `{c}` | {v["seconds"]:g} s{", loop" if v["loop"] else ""} | {v["about"]} |' for c,v in M['clips'].items())
extra='\n'.join(f'| `{n}` | {about[n]} | {num(T["full"][n])} |' for n,_,_ in PARTS if n[0]=='X')
spins=[('GU_Water, C3_Water_L, C3_Water_R','Z','-180'),('P3_Vortex','Z','-180'),('C6_Maelstrom','Z','-40'),('C4_Fish','Z','-70'),('C4_Spiral_…','Y','-200'),('C5_Valve','Y','-60')]
text=f'''# Gurgle 06, the whirlpool

![Gurgle on the beach](renders/hero.jpg)

A greedy antique porcelain toilet on golden lion's paws. The lid is his head, the seat is his lower lip and the bowl is his belly. He looks down on everybody through a monocle, eats surfers with a golden fork and dabs his mouth with toilet paper after every flush. A sign on the chain says PLEASE FLUSH TWICE.

- **Base tower:** {SZ[0,0][0]:g} m tall, {num(tr('full',0,0))} triangles
- **Heaviest allowed mix:** Spin cycle {top[0]} + Plughole {top[1]}, {num(tr('full',*top))} triangles
- **Tallest:** {hi:g} m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Gurgle_Paint`, `M_Gurgle_Glass` for the monocle, both on one 4096 px color map and one 2048 px roughness/metal map

## Files

| File | What it is |
|---|---|
| `whirlpool-tower.blend` | All {len(PARTS)} parts and {len(M['clips'])} moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `whirlpool-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Spin cycle 3 and Plughole 0, and its triangles |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py -- save` writes them again.

## The whirlpool on the road

![Surfers go round while the buggy drifts past](renders/action.jpg)

| Piece | What it is | Triangles |
|---|---|---:|
{extra}

- **Size:** `X_Whirl` is 5 m in radius at scale 1. Scale X and Y by `PoolRadius` ÷ 5 and Z by the square root of that, so the edge stays low. The rim adds 12% outside the radius.
- **From 12 m on use `X_Maelstrom`,** made for 18 m. It has more arms, so it doesn't look blown up.
- **Direction:** clockwise from above, one turn in 2 seconds, the same as the black hole drain in `more-weapons`. Only `_Water` turns. `_Rim` and `_Hole` stand still.
- **On slopes** lay all three pieces along the ground and lift them until the rim is free, like in the pictures.
- **No collision.** Cars drive over the rim.
- **Surfers** use what they already have: `Surfer_Swirled` while they circle clockwise, with their front to the hole and the board hidden, then `Surfer_Flushed` once in the middle. The tower breaker plays `Breaker_Stuck`.
- `WhirlOpen`, `WhirlSwirl` and `WhirlClose` in `moves.json` have the size and turn for each step. Multiply them with your scale.
- **Blocked pipes:** put `X_Geyser` where somebody was flushed. It is 7.5 m tall.

![The maelstrom, 36 m across](renders/maelstrom.jpg)

## What each tier changes

![Spin cycle, tier 1 to 6](renders/path-spin.jpg)

`GU_` is the base tower, `C1_` to `C6_` the Spin cycle path, `P1_` to `P6_` the Plughole path. Each row is the change from the tier before.

{table('Spin cycle',SPIN,lambda i:(i,0))}

![Plughole, tier 1 to 6](renders/path-plughole.jpg)

{table('Plughole',PLUG,lambda i:(0,i))}

**Mixing:** ask `visible(spin, plughole)` in `source/tiers.py`, or read `parts.json`. Two parts only exist in a mix: `C3_P1_Pipe` is the brass pipe for the arch, and `P3_C1_Lip` is the wider bowl once he has turned into a drain.

## Moves

![Laughing, dabbing, chewing, one small burp, being sorry, and checking whether anybody saw him faint](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
{clips}

A good round for him is `Flush`, then `Dab`. When somebody goes down the drain, play `Chew`, `Swallow` and now and then `Burp`.

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `size` for each moving part, relative to its parent. One value means it doesn't change. Parts that aren't visible at the current tier can be skipped. From Spin cycle 3 on, both heads play every move, the right one a moment later.

**Always turning,** not part of the moves:

| Part | Axis | Degrees per second |
|---|---|---:|
'''+'\n'.join(f'| `{n}` | {a} | {v} |' for n,a,v in spins).replace(', C3','`, `C3')+f'''

**His head:** `GU_Lid` turns on local X. As built it is slightly open, +17 is shut and -20 is as wide as it goes before the crown touches the cistern. `GU_Upper_L` and `_R` are the eyelids: +60 shut, -40 wide open. Parts that end in `_L` are at -X, `_R` at +X.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | {num(tr('full',0,0))} | {num(tr('full',*top))} | 0 m |
| LOD1 | {num(tr('lod1',0,0))} | {num(tr('lod1',*top))} | 45 m |
| LOD2 | {num(tr('lod2',0,0))} | {num(tr('lod2',*top))} | 110 m |

The distances are a starting point, tune them in the game.

## Size

Below 3 m everything stays within {low:g} m of the middle. High up, the widest part reaches {wide:g} m, so two linked towers 18 m apart don't touch. For collision, a cylinder with a 3.6 m radius is enough.

![From the driver's seat, 60 m away](renders/driver.jpg)

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `clearance.py` tests new parts of one path against the other in all 33 allowed mixes, and arms, lid and crowns in every move.
- `smooth.py` checks that no move jumps and every loop closes.
- Unreal is not tested yet.

## Rebuild

From `source`, with Blender 5.3.1 and Python with Pillow and NumPy (fonts: `art/lettering.py`):

```sh
python paint.py
blender -b --factory-startup -P build.py -- save
blender -b --factory-startup -P verify.py -- full            # also lod1, lod2
blender -b --factory-startup -P clearance.py -- mix          # also moves
blender -b --factory-startup -P shots.py -- hero 1600 64     # also spin, plughole, moves, distance
blender -b --factory-startup -P coast.py -- action 1600 48   # also maelstrom, driver
blender -b --factory-startup -P icon.py && python icon.py finish
python3 readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `build.py` the base tower, `upgrades.py` the tiers and extra pieces, `moves.py` the moves. The pictures borrow the beach, the coast map, the surfers and the buggy from the other folders and never change them.
'''
open('../README.md','w').write(text)
