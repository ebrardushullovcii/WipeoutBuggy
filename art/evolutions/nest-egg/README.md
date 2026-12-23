# Wipeout Buggy · Nest Egg

The evolved rubber duck army. It evolves with Chain reaction, see [weapon-evolutions.md](../../../docs/weapon-evolutions.md).

**The joke:** the ducks are an army, so even the eggs are soldiers. Every duck that bursts throws up an egg, and the egg comes down on a parachute made of a fried egg. It digs in behind sandbags, puts its helmet on and waits. Then out climbs a recruit who still wears half the shell as trousers and already carries dynamite. On the gumball machine sits the mother of them all, a drill sergeant with a whistle. The sign on her nest says SIT! STAY!

![Nest Egg on the coast](renders/nest-egg.jpg)
![The egg waiting, a recruit, an egg landing and one hatching](renders/group.jpg)
![Level 5 on the left, Nest Egg on the right](renders/level-5-and-evolved.jpg)

More close-ups are in [renders](renders): the egg, the parachute, the recruit from both sides, the hatching in six steps, and the sergeant.

One unit is one meter, Z is up, everything faces −Y, 24 frames per second. The finished duck, the gumball machine and their files are unchanged.

## Pieces

All three are in `nest-egg.blend`. Each has one skeleton with stiff parts, one material and the same two maps (2048 × 2048).

| Piece | What it is | Size in m (wide, long, high) | Triangles, full and two lighter ones | Bones |
|---|---|---|---:|---:|
| `NestEgg` | The egg with helmet, eyes, wings, sandbags and shell | 1.31 × 1.28 × 1.14 | 7,578 / 2,540 / 843 | 17 |
| `NestEgg_Chute` | The parachute, on the egg's skeleton | about 2 wide when open | 1,018 / 458 / 194 | |
| `Recruit` | The duckling | 0.98 × 0.82 × 1.41 | 4,104 / 1,467 / 519 | 9 |
| `BroodNest` | The sergeant on her nest | 1.10 × 1.07 × 1.15, on the car at size 0.8 | 7,848 / 2,611 / 876 | 10 |

- **Pivots:** `NestEgg` and `Recruit` on the ground in the middle. `BroodNest` at the bottom of the nest.
- **Scale:** egg and recruit are built to the size of `Duck`, so give them the same scale as the ducks in the game.
- **Up to eight eggs lie around at once,** so use the lighter meshes early. Hide `NestEgg_Chute` as soon as the egg has landed.

### Where the sergeant sits

`DuckDispenser` stays where it is, on the right rear fender at (−0.93, 1.02, 1.31). `BroodNest` goes on top of it at **(−0.93, 1.20, 2.34), turned 180°, size 0.8**, so she looks back at you.

**The rule for every car:** 1.03 m above the foot of the gumball machine and 0.18 m further back, at size 0.8, always turned toward the player. On the motorcycle all of it times 0.62, like every part there. [places.json](places.json) has her position for every place of the gumball machine on all six cars.

- **`also_blocked_by`** in that list names parts that only get in *her* way. While the ducks are evolved, count them like `blocked_by`, in both directions. On the buggy and the monster truck there are none.
- **Motorcycle:** leave out the right side rack. There she touches Nana and Lucky Lou.
- **All 2,543,728 possible sets of six still fit on every car** with her on top, tested like in [car-places](../../car-places). The super weapons are included.
- When the ducks evolve in the middle of a round, another part may have to move.

**Hide the buggy's little flag** (`Beach pennant`) while she's there. It would go right through her, and already touches the gumball machine today.

## Clips

| Clip | Frames | | What happens |
|---|---:|---|---|
| `Egg_Drop` | 41 | Once | Thrown up by the bang. The parachute opens around frame 8, the egg lands on frame 31 and the sandbags pop up |
| `Egg_Wait` | 49 | Loop | The lid lifts a little, two eyes look left and right |
| `Egg_Hatch` | 37 | Once | The lid flies off on frame 12 and the helmet lands on his head around frame 27. The last frame is the first of `Recruit_March` |
| `Recruit_March` | 17 | Loop | Goose step, or duck step |
| `Brood_Guard` | 73 | Loop | She sits and looks around strictly |
| `Brood_Drill` | 25 | Once | She blows her whistle and lifts off the nest, and there is a new egg under her on frames 5 to 21 |

All clips stay on the spot. The game moves the pieces.

## What the game has to do

1. **A duck bursts.** Everything as today. Then put `NestEgg` on the ground at the same spot and play `Egg_Drop`.
2. **Waiting.** Hide the parachute, loop `Egg_Wait` for about a second.
3. **Hatching.** Play `Egg_Hatch`. After its last frame, swap `NestEgg` for `Recruit` in the same place with the same turn, and play `Recruit_March` from frame 1. The swap can't be seen. Shell and sandbags are gone by then, they shrink away within the clip.
4. **The recruit** runs to the closest group and bursts like a duck. No egg follows. That's `RubberDuckArmy_Generations` 2: the duck is the first generation, the recruit the second. Should it ever be 3, let the recruit leave an egg too.
5. **On the car,** show `BroodNest` from the moment the weapon evolves. Loop `Brood_Guard`, and play `Brood_Drill` whenever the machine drops ducks.
6. **The giant of level 5** leaves an egg too, at the same size as the others. A giant egg would come too close to Nuclear ducks.
7. **When the ducks merge into Nuclear ducks,** remove `BroodNest` together with the gumball machine. Eggs that are still lying around may hatch.

If somebody drives or runs over an egg, nothing happens. Eggs don't block anyone.

**Damage:** the recruits bring the same number of bursts again, so lower `DamageShare` until the whole weapon does about 25% more than level 5.

**F1 menu:** a line "Nest Egg" on the Weapons page that evolves the ducks right away. On Weapon habits, sliders for the number of generations (1 to 3), the seconds an egg waits (0 to 5) and the share of the recruit's damage.

**Sounds still needed:** a whistle, the parachute opening, the egg landing in the sand, the shell cracking and one small, brave quack. Marching and bursting can use `duck_march_loop` and `duck_boom`, a bit higher.

The icon is [icons/nest-egg.png](icons/nest-egg.png).

## Known limits

- Smoke, sand and feathers aren't modelled. The landing and the hatching want a small puff.
- Not yet imported into Unreal. Opened again as `.blend` and as GLB in Blender, every clip was the same.
- From the chase camera, the sergeant hides up to a quarter of the road on the buggy, just inside the limit for car parts. If that bothers you while driving, make her smaller first.
- She has only been looked at on the buggy. On the other cars her place is tested, but not seen.

## Build it again

Needs Blender 5.3 as the Python module `bpy`, NumPy and Pillow. In `source`:

```
python paint.py                  # the two maps
python package.py nest-egg       # nest-egg.blend, and a GLB that Git ignores
python verify.py nest-egg        # compares both files, clip by clip
python fit.py                    # does the sergeant touch anything, on any car?
python closeups.py nest-egg      # close-ups, into work
python stage.py nest-egg nest-egg   # the picture on the coast
```

`kit.py`, `package.py`, `verify.py`, `closeups.py` and `stage.py` also build [Bubble Wrap](../bubble-wrap).
