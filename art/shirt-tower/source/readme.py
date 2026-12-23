"""Writes ../README.md from tiers.py, parts.json, moves.py and team-shirts.json, so the numbers can't get old. python readme.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); D = H + '/..'
from tiers import *
src = open(H + '/moves.py', encoding='utf8').read(); J = json.load(open(D + '/parts.json')); M = json.load(open(D + '/moves.json')); S = json.load(open(D + '/team-shirts.json')); T = J['triangles']; tot = lambda k, t, s: sum(T[k][n] for n in visible(t, s)); MIX = [(t, s) for t in range(7) for s in range(7) if legal(t, s)]; top = max(MIX, key=lambda m: tot('full', *m)); n_ = lambda x: f'{x:,}'; tick = lambda L: ', '.join(f'`{x}`' for x in L) or '-'
LOOK = {'t': {1: 'Bigger squad: a clothes rail behind the counter, 8 m long and bent under far too many shirts', 2: 'Extra starch: a can of spray starch as tall as a bus, and an ironing board with an iron', 3: '**Triple shirt:** his belly is a washing machine with shirts tumbling behind the round door, and he has three snouts like an organ', 4: 'Pompoms in both hands, and five crabs cheering on the counter', 5: 'Hand-me-downs: the counter becomes a cardboard donation box, GENTLY USED, as big as a garage', 6: '**Home Game:** a round stadium 24 m high with striped stands, about 80 fans, floodlights and a scoreboard: TEAM TANK 99, EVERYBODY 0. The crabs and the rail make room for it'},
        's': {1: 'Size XL: a measuring tape as a scarf, and a shirt on a hanger that would fit the buggy', 2: 'Shin pads, goalkeeper gloves and a mouthguard. The foam finger is gone', 3: '**Team captain:** coat, headset, a tactics board 8 m wide (SEA, ME, ?) and three substitutes on a bench', 4: 'Size XXXL: the snout is a real cannon now, with wheels and a burning fuse', 5: 'Trophy cabinet, 9 m tall. ALL TROPHIES ARE FOR TAKING PART', 6: '**Transfer of the Century:** golden helicopter seat with rotor, a golden pen as tall as he is, four TV cameras, and a shirt as big as a sail between two poles 25 m high'}}


def table(p):
    L = [f'| {"Team spirit" if p == "t" else "Star signing"} | Looks like | Show | Hide | Triangles |', '|---|---|---|---|---:|']
    for i in range(1, 7):
        a, b = ((i - 1, 0), (i, 0)) if p == 't' else ((0, i - 1), (0, i)); A, B = visible(*a), visible(*b); fan = [x for x in B if x not in A]; show = [x for x in fan if not x.startswith('T6_Fans')] + (['T6_Fans_1` to `T6_Fans_8'] if 'T6_Fans_1' in fan else []); L.append(f'| {i} | {LOOK[p][i]} | {tick(show)} | {tick([x for x in A if x not in B])} | {n_(tot("full", *b))} |')
    return '\n'.join(L)


moves_ = '\n'.join(f'| `{c}` | {v["seconds"]:g} s{", loop" if v["loop"] else ""} | {v["about"]} |' for c, v in M['clips'].items())
lod = '\n'.join(f'| {n} | {n_(tot(k, 0, 0))} | {n_(tot(k, *top))} | {d} |' for n, k, d in (('Full', 'full', '0 m'), ('LOD1', 'lod1', '45 m'), ('LOD2', 'lod2', '110 m')))
who = dict(surfer='Basic surfer, all six looks of the crowd', small='Small surfer. It reaches down to the flip-flops', hunter='Car hunter. The gull wears it, legs through the sleeves', kite="Kite surfer. Stuck over the head, he can't see a thing", breaker='Tower breaker. Far too short', carrier='Crowd carrier. Two heads in one collar'); st = S['triangles']; hd = S['shrunk']
shirts = '\n'.join(f'| `Team_Shirt_{n}` | {who[n]} | {" / ".join(n_(st[f"Team_Shirt_{n}_LOD{l}"]) for l in range(3))} | {"`Captain_Set_" + n + "`, " + n_(st["Captain_Set_" + n]) if "Captain_Set_" + n in st else "-"} | `{hd[n]["bone"]}` at {tuple(hd[n]["at"])}, {hd[n]["width"]} m wide |' for n in who)
open(D + '/README.md', 'w', encoding='utf8').write(f'''# Tank Topps 13, the shirt cannon

![Tank Topps at the beach](renders/hero.jpg)

> "FREE SHIRT! ONE SIZE FITS NOBODY."

A seahorse who shoots free shirts out of his snout. Whoever wears one is on TEAM TANK. His own tank top is two sizes too small, he sells his shirts from a counter where everything is free (NO REFUNDS), and he can't stand still.

- **Base tower:** 15.7 m tall, {n_(tot('full', 0, 0))} triangles
- **Heaviest allowed mix:** Team spirit {top[0]} + Star signing {top[1]}, {n_(tot('full', *top))} triangles
- **Tallest:** 25.2 m (Star signing 6)
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Topps_Paint`, `M_Topps_Glow`, `M_Topps_Glass` and `M_Topps_Beam`, all on one 4096 px color map and one 2048 px map (green = roughness, blue = metal)

## Files

| File | What it is |
|---|---|
| `shirt-tower.blend` | All {len(PARTS)} parts and {len(M['clips'])} moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `shirt-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `team-shirts.blend` | The shirts for six kinds of surfers on the surfers' own skeletons, captain's gear, the shrunk shirt, the shirt for a boss, and two new moves |
| `parts.json` | For every part, the mixes it shows in, like `30` for Team spirit 3 and Star signing 0, and its triangles |
| `moves.json` | All moves for the game, 15 or 30 steps a second (`fps` in each clip) |
| `team-shirts.json` | Where the shrunk shirt sits, triangles, the two new moves |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `python build.py save` and `python shirts.py save` write them again.

## What each tier changes

`TT_` is the base tower, `T1_` to `T6_` the Team spirit path, `S1_` to `S6_` the Star signing path. Each row is the change from the tier before.

![Team spirit, tier 1 to 6](renders/path-team.jpg)

{table('t')}

![Star signing, tier 1 to 6](renders/path-star.jpg)

{table('s')}

**Mixing:** ask `visible(team_spirit, star_signing)` in `source/tiers.py`, or read `parts.json`. Tiers 1 and 2 of each path fit on everything from the other one. From Team spirit 4 on the pompoms go into his hands, over the goalkeeper gloves if he has them.

## Moves

![Idle, cheeks full, thoomp, goal, folding his shirt, knocked out](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
{moves_}

**The shirt leaves the snout at {M['shirt_leaves']['seconds']:.2f} s, frame {M['shirt_leaves']['frame']} at 30 fps.** Spawn `X_Shirt_Roll` at the end of `TT_Snout`: local place (0, -5.4, 0), it flies along local -Y. `TT_Loaded` (`S4_Loaded` from Star signing 4 on) disappears for 0.16 s and the next shirt slides forward. If he has to shoot faster, play `Fire` faster, he starts and ends in the `Idle` pose.

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and `scale` for each moving part, relative to its parent. One value means it doesn't change. `show` and `hide` say when a part appears or disappears, as time and 1 or 0. Parts that aren't visible at the current tier can be skipped.

**Knocked out** works at every tier. He gets dizzy, takes his shirt off, folds it, puts it on his belly, the tail unrolls like a party blower and he drops on his back with the snout up like a chimney. What hung on his back stays: the pole stands on the counter, the board behind it, and the golden seat flies on without him. The can, the ironing board and the crabs hop to the ground. The last shirt pops up in the snout and falls back in. He is 14 m long then, from x = -9 to +5.

**Extra pieces**, never visible by default:

| Part | What it is |
|---|---|
{chr(10).join(f"| `{n}` | {d} |" for n, f, d in PARTS if not any(f(*m) for m in MIX))}

## Moving parts

| Part | Movement |
|---|---|
| `TT_Body` | Everything above the tail. Local Z to aim left and right, at any angle |
| `TT_Neck1`, `TT_Neck2`, `TT_Head` | Local X nods, Z looks to the side. Share the angle over the three, 30 / 30 / 40 % |
| `TT_Snout`, `S4_Cannon` | Local X to aim up and down. Stay within about 20°, or the snout runs into the visor or the chin. The snout squashes along local Y, the cannon rolls back 0.5 m |
| `TT_Eye_L`, `TT_Eye_R` | Turn about their center, up to 26° |
| `TT_Lid_L`, `TT_Lid_R` | Local X: 0 as built (open), **+95° shut** |
| `TT_Cheek_L`, `TT_Cheek_R` | Scale 1 to 1.55 |
| `TT_Jaw` | Local X: 0 grin, +19° shouting |
| `TT_Upper_` / `TT_Fore_` / `TT_Hand_` | Shoulder, elbow and wrist. Sleeves, gloves, pompoms and foam finger hang from them |
| `TT_Coil` | The tail, turns on X, stretches on Z when he hops |
| `T3_Drum` | Spins on local Y |
| `T6_Fans_1` to `_8` | Jump on Z. Numbered around the stadium, so the wave can go round |
| `S1_Shirt` | Sways on X and Y from the hanger |
| `S6_Rotor`, `S6_TailRotor` | Spin on Z and X. Turn them faster in the game than in the file |
| `S6_Pen` | Pivot at the nib |
| `S6_Cam_1` to `_4` | Free, they look at his face |
| `S6_Sail` | Scale Z from 0.05 to 1 and it unrolls |

Parts that end in `_L` are at -X, `_R` at +X.

**Sleeping cap (Lullaby Singers) and sweatband (Max Volume):** both hang from `TT_Head`. The rim of the cap sits on his visor: center at (0, 0.08, 1.84) from the pivot of `TT_Head`, 3.2 m wide inside, tilted -19° about X. It needs 1.0 m of room inside for the crown of little horns. The sweatband goes below it at (0, 0.05, 1.25), same width and tilt.

## The team shirts

![All six in their shirts, from the front and from behind](renders/crew-team.jpg)

| Shirt | Who wears it | Triangles, LOD0 / 1 / 2 | Captain's gear | The shrunk shirt |
|---|---|---|---|---|
{shirts}

- Each shirt is its own mesh on the enemy's skeleton (`rig_<name>`, the same bones and rest pose as in `art/surfers/animated` and `art/more-enemies`). Draw it on top of the surfer with the same bones and the same clip, nothing on the surfer has to be hidden. It uses `M_Topps_Paint`, so the crowd needs no new pictures.
- The back says TEAM TANK with a big 1, and a tie-dye flag sticks out at the neck, above everybody's hair, because the crowd usually hides the shirt itself.
- `Captain_Set` is shown together with the shirt: shoulder pads, armband with a star, and a second, bigger flag on the same pole.
- `Shirt_Shrunk` ({n_(st['Shirt_Shrunk'])} triangles) is 1 m wide with its pivot at the bottom. Attach it to the bone in the table and scale it to that width.
- `Shirt_Boss` ({n_(st['Shirt_Boss'])} triangles) is knotted around the neck, the back hangs down like a cape. Pivot in the middle of the neck, fits a neck 1 m in radius. Scale it for each boss.

![Putting it on, and the captain](renders/crew-captain.jpg)

**What surfers do with it:**

| Moment | Clip | Notes |
|---|---|---|
| Shirt hits | new `ShirtOn`, 24 frames | 0.8 s. Show the shirt **from frame 11 on**, while the arms are up |
| Proud look | new `ShirtProud`, 36 frames | Tugs at it, looks down, fists up. The gull turns its head to show off |
| Turns around and runs | `Run`, as it is | |
| Swings the board at another surfer | `Attack`, as it is | The board already reaches 1.98 m forward and hits on frame 21 (breaker 25, small surfer 13, gull 13, carrier 21) |
| Shirt shrinks | `Hit`, then the shrunk shirt on the head for the 1.5 s he is dizzy | |

The kite surfer has no new clips: put the shirt on him, play `Fall` and then `Crash`, and he can't see where he lands.

![The shirt when it is over, and the one for a boss, from the front and from behind](renders/crew-loose.jpg)

## Size

Below 3 m everything stays within 4.4 m of the middle, except at Star signing 6: the pen and the golden poles stand 4 to 5 m out and the arms of the cameras lean out to 6.7 m. Higher up, the snout reaches 7.1 m, the shirt on its hanger 9.2 m, the stands 8.7 m and one camera 9.3 m.

For collision, a box of 7 × 4 × 2.4 m for the counter and a capsule with a radius of 2.4 m for him are enough. The stands begin 4 m above the ground on four legs, so cars can drive under their edge.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
{lod}

The distances are a starting point, tune them in the game.

## In the game

![The team stands up to the crowd](renders/action.jpg)

![Home Game with goalkeeper gloves](renders/home.jpg)

![From the driver's seat, 50 m away](renders/driver.jpg)

![Next to two towers that are already finished](renders/neighbors.jpg)

## What the game has to do

1. Aim with `TT_Body` (Z) and the snout (X), play `Fire`, spawn `X_Shirt_Roll` at {M['shirt_leaves']['seconds']:.2f} s. From Team spirit 3 on, two more leave from `T3_Snout_L` and `T3_Snout_R`.
2. On a hit: `ShirtOn` with the shirt from frame 11, then `ShirtProud`, then the surfer runs for you.
3. Show `Captain_Set` on the captain, `Shirt_Shrunk` when it is over, `Shirt_Boss` on a boss.
4. Play `Goal` when a team member beats somebody, `Wave` during Home Game, `Sign` when Star signing 6 is bought or its ability starts.
5. For the F1 page: buttons for each of the seven moves, for a shirt on each of the six enemies, for the captain, the shrunk shirt and the boss's shirt, and "everybody near me on the team".

## Made up while modeling

The counter with NO REFUNDS and a bell, the size chart where S, M and L are crossed out, the foam finger, the visor that says LOUDEST FAN, one shoe because he has one tail, the seam that gave up, the safety pin, the substitutes 1, 2 and 3, the contract under the pen, and two heads in the carrier's collar.

## Weak spots

- The base has {n_(tot('full', 0, 0))} triangles, a bit more than the 40,000 we aimed for, and the heaviest mix {n_(tot('full', *top))} instead of 70,000. That is about as much as Big Phony.
- Seen exactly from the front and below, the snout hides part of his face. He looks best from the side, so let him turn to his target and not to the player.
- At Home Game the four floodlight masts can stand in front of his face, depending on where you are.
- In fast clips a surfer's hips and shorts can come through the hem by a few centimeters. It looks like a loose shirt, but it is there.
- When he lies on the donation box or in the stadium, his hips sink up to half a meter into the cardboard, and his feet reach 9 m to the side.
- The shirts were fitted to the full meshes. How well they sit on the lighter surfers is not checked.
- Unreal is not tested yet.

## Checked

`verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures, moves and skeletons match, no loop has a jump, and every move starts and ends in the `Idle` pose, except `Wave`, which needs a short blend. `verify.py touch` lists what runs through each other in all {len(MIX)} mixes: mostly soft things, like the pompoms over the gloves and the tape on his shirt. The clothes rail also touches the shin pads and the trophy cabinet, and the donation box the shin pads. You only see that if you look for it. `shirts.py` measures in every clip how much skin comes through the shirts.

## Rebuild

From `source`, with Python 3.13, `pip install bpy pillow numpy` (Blender 5.3). Everything runs on a machine without a graphics card:

```sh
python paint.py                 # the two pictures
python build.py save            # the tower, moves.json, parts.json
python shirts.py save           # the shirts
python verify.py full           # also lod1, lod2, shirts, moves, touch
python shots.py hero 1600 40    # also team, star, moves, distance, neighbors
python coast.py action 1920 40  # also driver, home
python crew.py team 1920 48     # also captain, loose
python icon.py && python icon.py finish
python readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `build.py` the base tower, `critters.py` the shirts and sea animals, `team_spirit.py` and `star_signing.py` the two paths, `loose.py` the extra pieces, `moves.py` the moves. The pictures borrow the beach, the coast map, the surfers and the buggy from the other folders and never change them. All lettering is the game's own Bowlby One.
''')
print('README written')
