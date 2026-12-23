# Big Brenda, the prize hen

The last boss of the corn field, modeled after [her brief](../../../docs/new-bosses/big-brenda.md). She has never lost anything, her head stays perfectly still while her body walks on underneath it, and her husband Keith does all the shouting.

![Brenda in the corn next to the buggy, three surfers and Tiny](renders/size.jpg)

[From the car](renders/from-the-car.jpg) · [Face](renders/face.jpg) · [Keith](renders/keith.jpg) · [Weak spot](renders/weak-spot.jpg) · [Damage steps](renders/damage-steps.jpg) · [All moves](renders/moves.jpg) · [The end](renders/ending.jpg) · [Detail levels](renders/detail-levels.jpg)

The corn in these pictures is only a stand-in for the photo and isn't in the files.

| File | What's in it |
|---|---|
| `big-brenda.blend` | Brenda and Keith: four damage steps, three detail levels, `BB_Rig` with 16 clips, four points |
| `brenda-judge.blend` | The farmer's judge who takes her rosette, `BJ_Rig` with one clip. **My own addition,** the ending works without him |
| `brenda-props.blend` | The loose egg, whole and cracked, half a shell, the omelette and a feather. No bones |

One unit is one metre, Z is up and **forward is −Y**. Her origin is on the ground between the feet. Textures are packed.

| | |
|---|---|
| **Size** | 9.4 m wide with lashes and wings, 12.8 m long, 13.0 m high. Legs 3.6 m, Keith 1.6 m |
| **Skeleton** | 41 bones, at most 3 per vertex |
| **Material** | One, with a color, a roughness/metal and a normal picture, 2048 each |
| **Triangles near**, steps 0 / 1 / 2 / 3 | 48,219 / 46,703 / 40,765 / 33,227 |
| **From 35 m** | 16,104 / 15,708 / 14,580 / 12,592 |
| **From 80 m** | 5,500 / 5,238 / 4,837 / 4,149 |
| **Weak, always hot pink** | The bare heart behind, about 3.4 m wide, at (0, 5, 6.2) |

## Damage steps

A mesh belongs to a step when that digit is in its name: `BB_S012_Brenda_LOD0` shows in steps 0, 1 and 2. Show one step and one LOD at a time.

![The four steps](renders/damage-steps.jpg)

| Step | What changes |
|---|---|
| 0 | Perfect |
| 1 | Bald patches, plasters on the comb, sash torn at the end, one lash missing |
| 2 | Half bald with a knitted teal vest, one boot gone, comb bent over, Keith holds on to her neck |
| 3 | Rosette gone, bald except for wings and tail, stubble, a tattoo that says KEITH. Keith comes out of the egg with a prize of his own |

## Clips, 30 fps

Frame 1 is the first. A loop ends on a copy of its first frame, so `Walk` has 41 frames and lasts 40.

![All moves](renders/moves.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 110 | Head out of the corn, left, right, straight at you, then the rest of her. **Keith crows on 80** |
| `Walk` | 40, loop | Two steps, 4.5 m. The head stays in one place in the world for 14 frames and snaps ahead in 6, twice. **Move her evenly at 3.4 m/s at normal speed,** otherwise the head drifts |
| `Lay` | 75 | Sits down, wiggles, surprised on 44. **Egg on 46**, let `Brenda_Egg` appear at (0, 4.9, 1.0) |
| `Peck` | 72 | Warning on 1 to 30. **Hits on 32, 44 and 56**, 7, 9 and 11 m in front of her origin |
| `Flap` | 100 | Keith crows on 1 to 36. **Wind on 37 to 96** |
| `Stare_In`, `Stare_Loop`, `Stare_Out` | 14, 60 loop, 20 | Beak 0.4 m above the line, **7.1 m in front of her origin**, eyes crossed, a drop on the beak. Afterwards she looks around whether anybody saw it |
| `Attack` | 60 | Pecks at the tank. **Hit on 32**, 9.2 m in front and 4.5 m up |
| `Stunned` | 60, loop | Head in circles, three chicks fly around it. They're part of her |
| `Lifted` | 90 | Off the ground on 20 to 60, legs run, **drops on 64** |
| `Wipeout` | 190 | **Step 3 on 60**, on her back on 96, an egg rolls out from 108 to 134 and **opens on 150** |
| `Souvenir` | 120, loop | Sits on the globe and tries to hatch it, looks under herself on 62 to 84 |
| `Wash` | 64, loop | Fluffs up into a ball, Keith holds an umbrella |
| `Refuse` | 90 | Turns her head away, then all the way round |
| `Wrestled` | 150 | Pushes with both wings. **18 to 108 can repeat**, pushed away on 116, distance 7 m |

`Refuse` and `Wrestled` start and end on the first frame of `Walk`.

## The end

![The judge takes the rosette, she faints, and Keith gets first prize](renders/ending.jpg)

The judge is his own model: `Brenda_Judge` (5,816 triangles) and `Brenda_Judge_LOD1` (1,499) on `BJ_Rig` with 15 bones. Put him at **her origin and rotation** and start his clip `Judge` together with `Wipeout`, both have 190 frames. He comes from her right, hooks the rosette on 33 and walks off to her left, out to 17.6 m.

**The rosette changes owner on frame 60.** Until then it's hers and follows his pole, from then on it's his. So step 3 has to come on exactly that frame, or there are two rosettes or none for a moment. Without the judge the rosette would float away by itself, so leave him out only if that's the joke.

## Points

| Point | Bone | Position in the rest pose | |
|---|---|---|---|
| `Point_Hat` | `comb` | (0, −3.95, 12.05) | |
| `Point_Foam` | `head` | (0, −4.0, 12.1) | |
| `Point_Globe` | `root` | (0, −1.7, 0) | On the ground between her boots. The small globe fits at 0.8 times its size |
| `Point_Shirt` | `body` | (0, −4.35, 6.2) | |

## Loose pieces

| Object | Size | Triangles | Origin |
|---|---|---:|---|
| `Brenda_Egg`, `Brenda_Egg_Cracked` | 1.8 m high, 1.3 m wide | 528 each | In the middle |
| `Brenda_Shell` | Lower half, 1.1 m high | 556 | On the ground |
| `Brenda_Omelette` | 2.9 m | 790 | On the ground |
| `Brenda_Feather` | 1.2 m | 344 | On the ground |

All five share one material with 1024 pictures.

## What the game has to do

- **Wobble and hatching:** there are no egg clips. The code turns `Brenda_Egg`, swaps to `Brenda_Egg_Cracked` and then to `Brenda_Shell`.
- **Dust, feathers and wind:** nothing of that is in the files. A cloud of feathers fits on frame 92 to 100 of `Wipeout`, and `Brenda_Feather` is there for it.
- **Corn:** `Entrance` starts 11 m under the ground. Only her head and the tips of her tail look out, so stand her in tall corn or cover the spot with leaves.
- **Small parts** like the umbrella, the chicks, the drop and the egg are always there, shrunk to 0.001 by their bones. Don't strip bone scale on import.
- **F1 menu:** play every clip, switch the four damage steps and the three detail levels, show the judge, and drop an egg, a shell and an omelette.

## What's weak

- **Never seen in Unreal.** I checked her in Blender and compared a fresh export and import: same parts, bones, clips and shape.
- **3,200 triangles over the 45,000** near and healthy. The feathers cost the most.
- **Feather tips have corners** when you stand right next to her, and from 80 m the feathers are flat plates.
- **In `Lay`** her right leg goes up to 45 cm into the ground while she wiggles. The feathers hide most of it.
- **In `Wipeout`** her tail feathers go into the ground on landing, 1.3 m for a moment and 50 cm afterwards.
- **The step from 2 to 3** loses vest and feathers in one frame. The cloud of feathers should cover that.

## Build it again

Python 3.13 with `bpy` 5.3.1, NumPy, SciPy and Pillow. In `source/`:

```
python paint.py                  flat pictures: sash, rosette, tattoo, eggs, soles
python assemble.py bake          model and textures, 8 minutes on 4 cores
python assemble.py rig           bones, clips, big-brenda.blend and .glb
python judge.py bake && python judge.py rig
python props.py                  the loose pieces
python check.py                  compares both files with the brief
python photo.py                  the pictures here
```

`motion.py` shows single moves while you work on them. The `.glb` isn't in Git.
