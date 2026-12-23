"""Writes ../README.md from parts.json, moves.json, the last check and tiers.py, so the numbers are always the real ones. python readme.py"""
import json
import re
from tiers import PARTS, legal, visible
J, M = json.load(open('../parts.json')), json.load(open('../moves.json')); T = J['triangles']; about = {n: t for n, _, t in PARTS}
num = lambda v: f'{v:,}'; count = lambda k, s, l: sum(T[k][n] for n in visible(s, l)); MIXES = [(s, l) for s in range(7) for l in range(7) if legal(s, l)]; top = max(MIXES, key=lambda m: count('full', *m))
SIZE = {tuple(map(int, m[:2])): tuple(map(float, m[2:])) for m in re.findall(r'SIZE \((\d), (\d)\) height ([\d.]+), reaches ([\d.]+) m from the center, ([\d.]+) m below', open('../work/c/verify_full.txt').read())}
high, wide, low = (max(v[i] for v in SIZE.values()) for i in range(3)); hat = J['pivots']['CL_Hat']['at']; three = lambda k, *m: num(count(k, *m))
SAVINGS = ['Long gloves: four white gloves on folding arms, each with a net', 'Vault: a round steel vault door, 5 m across, with a spoked wheel', '**Golden shell:** gold and open almost twice as wide, with a crown of seven giant golden cards', 'Coupons: a cash register as big as a car, with a strip of coupons down to the ground', 'Umbrella: a see-through umbrella upside down, full of coins and XP',
           '**Dividend Day:** a fountain of three golden shells with XP running down. She sits on top in an evening gown']
SHARK = ['Small print: two contracts roll down the steps, and a fountain pen on a chain', 'Cash machine: it swallowed the left column. The money slot is a mouth', '**Mr. Please:** a gray shark in a pinstripe suit leans out of a window that wasn\'t there yesterday. Black marble, neon sign EASY MONEY', 'Second cash machine, red carpet and velvet ropes', 'Repo men: two pilot fish in overalls with a hand truck full of boards and pots',
         '**Hostile takeover:** a black skyscraper in the shape of a shark fin. He has the top office, feet on the desk. She is the reception']


def names(on):
    out = []
    for n in [n for n, _, _ in PARTS if n in on]:
        k = re.sub(r'_(Shark)_.*$|_[LR]$|_\d$', lambda m: '_Shark_…' if m[1] else '_…', n); k = f'`{k}`'
        if k not in out: out.append(k)
    return ', '.join(o for o in out if o.replace('_…', '') not in out or '…' not in o) or '-'


def table(title, lines, mix):
    out = [f'| {title} | Looks like | Show | Hide | Triangles |', '|---|---|---|---|---:|']
    for i, t in enumerate(lines, 1): a, b = set(visible(*mix(i - 1))), set(visible(*mix(i))); out.append(f'| {i} | {t} | {names(b - a)} | {names(a - b)} | {three("full", *mix(i))} |')
    return '\n'.join(out)


clips = '\n'.join(f'| `{c}` | {v["seconds"]:g} s{", loop" if v["loop"] else ""} | {v["about"]} |' for c, v in M['clips'].items())
places = '\n'.join(f'| {t} | {", ".join(f"{v:g}" for v in J["place"][m]["move"])} | {J["place"][m]["size"]:g} |' for t, m in (('Savings 6', '60'), ('Loan shark 3 to 5', '03'), ('Loan shark 6', '06'), ('Everything else', '00')))
text = f'''# Clamantha 15, the bank

> "Sorry, we're clammed."

![Clamantha on the beach](renders/hero.jpg)

A giant clam who is a bank. Her shell is her face, two big pearls are her eyes and the brass hinge is her hair. She keeps your XP on a red velvet cushion, wears satin gloves, and trusts nobody. She goes soft when she hears a coin.

- **Base tower:** {SIZE[0, 0][0]:g} m tall with the feather on her hat, {three('full', 0, 0)} triangles
- **Heaviest allowed mix:** Savings {top[0]} + Loan shark {top[1]}, {three('full', *top)} triangles, and {num(count('full', *top) - T['full']['CL_Pile_3'] + T['full']['CL_Pile_4'])} with the biggest pile
- **Tallest:** {high:g} m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Clam_Paint`, `M_Clam_Pearl` (inside of the shell, with a little light of its own), `M_Clam_Glow` (XP, neon, screens) and `M_Clam_Glass` (umbrella). All four use one 4096 px color map and one 2048 px map with roughness in green and metal in blue

## Files

| File | What it is |
|---|---|
| `bank-tower.blend` | All {len(PARTS)} parts and {len(M['clips'])} moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `bank-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Savings 3 and Loan shark 0, plus its parent, pivot and triangles, and where `CL_Head` goes |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py save` writes them again.

## What each tier changes

![Savings, tier 1 to 6](renders/savings.jpg)

`CL_` is the base tower, `S1_` to `S6_` the Savings path, `L1_` to `L6_` the Loan shark path. Each row is the change from the tier before. `L3_Shark` and `L6_Shark` mean the whole shark, with every part under them.

{table('Savings', SAVINGS, lambda i: (i, 0))}

![Loan shark, tier 1 to 6](renders/shark.jpg)

{table('Loan shark', SHARK, lambda i: (0, i))}

**Mixing:** ask `visible(savings, loan_shark)` in `source/tiers.py`, or read `parts.json`.

**`CL_Head` has to move with some tiers.** It is an empty that holds all of her. `place` in `parts.json` has the numbers:

| Tier | Move CL_Head by (x, y, z in m) | Size |
|---|---|---:|
{places}

## The pile of XP

![Empty, the four sizes, and nearly shut with light in between](renders/pile.jpg)

![Empty and the four sizes, 60 m from the driver's seat](renders/pile-far.jpg)

| Part | Show it while she is |
|---|---|
| none | empty |
| `CL_Pile_1` | up to a quarter full: one heap, on the right when you look at her |
| `CL_Pile_2` | up to half full: a heap on both sides |
| `CL_Pile_3` | up to three quarters full: both heaps as high as her brows. On in the file |
| `CL_Pile_4` | full: a mountain behind her eyes as well, and it runs over her lip |
| `CL_Glow` | nearly shut and not empty: violet light between the two halves |

They are violet five-point stars like the XP the surfers drop in the game.

## Moves

![Collecting, laughing, peeking, paying, closed, asleep, knocked out](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
{clips}

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `size` for each moving part, relative to its parent. One value means it doesn't change. `show` and `hide` say from when to when a part is switched on or off. Parts that aren't visible at the current tier can be skipped. For `CL_Head`, only use `place` above.

- **`Snap`** is shut at 0.22 s and looks through the crack until 0.7 s. The last 0.4 s are only for opening again, so you can blend out early.
- **`PayOut`:** `X_Sack` starts in her glove `CL_Hand_R` at 0.95 s.
- **`Shark_Bite`** plays on top of `Idle`, it only moves the shark. He bites at 0.7 s.
- **Talking:** loop `Laugh` at half strength.

**Always moving,** not part of the moves:

| Part | Motion |
|---|---|
| `S6_Stars` | Slides down 1.05 m on local Z, then starts again. The jump doesn't show, because the next star is exactly there |
| `S2_Wheel` | Turns around the axis 0.8, -0.6, 0 while she collects interest. It looks the same after every fifth of a turn |

**Her shell:** `CL_Jaw` opens and shuts on local X, 0 is shut and -50 as built. The golden one is `S3_Jaw`, 0 to -80. `CL_Hat` and `S3_Hat` turn the other way, so the hat stays upright. `CL_Upper_L` and `_R` are the eyelids: local X -21 as built, +35 shut.

## Loose pieces

![Sack, coupon and contract](renders/loose.jpg)

| Piece | What it is | Triangles |
|---|---|---:|
| `X_Sack` | {about['X_Sack']} | {num(T['full']['X_Sack'])} |
| `X_Coupon` | {about['X_Coupon']} | {num(T['full']['X_Coupon'])} |
| `X_Contract` | {about['X_Contract']} | {num(T['full']['X_Contract'])} |
| `X_Shark_…` | Mr. Please on his feet, 4.7 m tall. {len([n for n in about if n.startswith('X_Shark')])} parts under `X_Shark` | {num(sum(v for n, v in T['full'].items() if n.startswith('X_Shark')))} |

![Mr. Please](renders/shark-front.jpg)

Mr. Please walks with `Shark_Walk`, 2.0 m per loop, on the spot. Move `X_Shark` along at that speed. When he gets there, play `Shark_Bite`: the briefcase opens and bites. His lighter versions have {num(sum(v for n, v in T['lod1'].items() if n.startswith('X_Shark')))} and {num(sum(v for n, v in T['lod2'].items() if n.startswith('X_Shark')))} triangles.

## Sleeping cap and sweatband

They go where her hat is. Hide `CL_Hat` (from Savings 3 on `S3_Hat`) and put the piece at the same place, with the same parent.

| | |
|---|---|
| Place in the file | {hat[0]:g}, {hat[1]:g}, {hat[2]:g} m, on the front edge of the upper half |
| Tilt | 8 degrees to her right (local Y -8), otherwise upright |
| Size | The hat's brim is 2.0 m across. A cap 2 m wide at the bottom fits |

`Sleep` shuts her eyes. While she sleeps the piece has to follow `CL_Hat` in `moves.json`.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | {three('full', 0, 0)} | {num(max(count('full', *m) for m in MIXES))} | 0 m |
| LOD1 | {three('lod1', 0, 0)} | {num(max(count('lod1', *m) for m in MIXES))} | 45 m |
| LOD2 | {three('lod2', 0, 0)} | {num(max(count('lod2', *m) for m in MIXES))} | 110 m |

The distances are a starting point, tune them in the game.

## In the game's setting

![Mr. Please is out for a walk on the coast map](renders/action.jpg)

![From the driver's seat, 60 m away](renders/driver.jpg)

## Size

Below 4 m everything stays within {low:.2f} m of the middle. High up, the widest part reaches {wide:g} m. For collision, a box of 8 x 8 x 5 m is enough.

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `smooth.py`: no move jumps, every loop closes and moves that follow each other fit.
- `clearance.py` tests all allowed mixes and every move. Known and small: at Savings 2 + Loan shark 6 the vault door cuts into the top of the second cash machine, in quick moves her right forearm brushes the vault door, and when she is knocked out her left glove rests on the neon sign.
- **Not tested in Unreal.**

## Rebuild

From `source`, with Blender 5.3.1 as a Python module (`pip install bpy==5.3.1`), Pillow and NumPy:

```sh
python paint.py
python build.py save
python verify.py full          # also lod1, lod2
python smooth.py
python clearance.py mix        # also own, arms, shark
python shots.py hero 1800 24   # the other names are at the top of the file
python coast.py action 1800 20 # also driver
python icon.py && python icon.py finish
python readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `tower.py` the base tower, `savings.py`, `loanshark.py` and `shark.py` the tiers, `loose.py` the loose pieces, `moves.py` the moves. The pictures borrow the beach, the buggy and Gurgle from the other folders and never change them.
'''
open('../README.md', 'w', encoding='utf8').write(text)
