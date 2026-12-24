# Wipeout Buggy · Things to find

Four risky shrines and two secrets. The rules are in [docs/proposals.md](../../docs/proposals.md#d--things-to-find), this page says what every part does and how to use it in the game.

![All six: duck, wheel, sandcastle, leap, cart and Gnorman](renders/all-six.jpg)

| Find | File | Folder with the GLBs |
|---|---|---|
| The Golden Duck | `golden-duck.blend` | `golden-duck/` |
| Wheel of Misfortune | `wheel-of-misfortune.blend` | `wheel-of-misfortune/` |
| King of the Sandcastle | `sandcastle.blend` | `sandcastle/` |
| The Leap of Shame | `leap-of-shame.blend` | `leap-of-shame/` |
| The shopping cart | `shopping-cart.blend` | `shopping-cart/` |
| Gnorman | `gnorman.blend` | `gnorman/` |

GLBs are not in Git: `blender -b -P source/export.py` writes them all, and `blender -b -P source/collision.py` the collision. The stickers are in `icons`, 512 px, made by `source/icon.py`: one for each find, plus one for the cart's lost wheel. One unit is one metre, Z up, front is −Y, 30 pictures a second. Everything below uses Blender axes.

Two more live in folders of their own: the [runaway chest](runaway-chest/README.md) and [Dustin, the vacuum cleaner](dustin/README.md) who brings in all the XP.

**The same for all of them**

- **Three versions of everything:** `duck.glb`, `duck-lod1.glb` and `duck-lod2.glb` have the same names, bones and clips.
- **Every part is one bone,** and all bones hang directly on `Root`. Nothing bends, so each vertex belongs to exactly one bone.
- **One set of pictures per file:** color and normal, and one with roughness in green and metal in blue. Bulbs have their own glowing material. They come in two sets, `Bulbs_A` and `Bulbs_B`, so they can blink in turns.
- **The cart, its racks and bricks, and the duck's pole have no skeleton.** They are loose parts, like on the other cars.
- **Collision:** use only the shapes in each folder's `collision.glb`. They are named after their find, like `Hill_Col_Ground` or `Wheel_Col_Booth`. Everything without one has no collision: the pond, the duck, the soft towers, the hoops and the gulls.

| Part | Triangles, near / far / farthest | Clips |
|---|---|---|
| Duck | 16,324 / 5,868 / 1,930 | Idle, Quack, Offended, Beam, Leap, Swim |
| Throne | 4,244 / 1,524 / 470 | Sway, Bump |
| Pole | 352 / 132 / 56 | |
| Nest | 7,080 / 2,546 / 790 | |
| Pond | 5,920 / 2,126 / 668 | Greet |
| Wheel | 27,850 / 10,004 / 3,186 | Idle, Invite, Spin, Cheat, Curse, Blessing |
| Hill | 7,724 / 2,780 / 848 | |
| Tower | 2,784 / 1,000 / 308 | Sway, Squash |
| Small tower | 604 / 216 / 66 | Squash |
| Flag | 120 | Wave |
| Crown | 2,812 / 1,012 / 308 | Float, Win |
| Hoop, each of 5 | 5,848 / 2,102 / 640 | Hang, Hit |
| Gull | 11,150 / 4,007 / 1,389 | Fly, Strain, Sit, Laugh, Cheer |
| Jury bench | 1,432 / 508 / 204 | Score |
| Sign | 200 / 80 / 48 | Point |
| Gnorman | 17,024 / 6,302 / 2,430 | Idle, TooSmall |
| Shopping cart, with the seats | 29,546 / 10,631 / 3,277 | |
| All its racks | 7,500 / 2,696 / 816 | |
| Receipt | 320 | Flutter |
| Brick stack | 264 / 94 / 28 | |
| Lost wheel | 1,204 / 431 / 136 | Wait, Found |

---

## The Golden Duck

She is worth more than you, and she knows it. A price tag says PRICELESS, DO NOT TOUCH.

1. **In the nest:** `Nest` with `Duck` on top, 0.30 m above its origin, playing `Idle`. The nest is open towards −X −Y.
2. **On the roof:** [duck-places.json](duck-places.json) has the numbers for each car. Put `Pole` on `foot` and stretch it in Z to `pole_m`. `Throne` stands on its upper end. Attach `Duck` to the throne's bone `Cushion`, at `duck`.
3. **While driving:** `Quack` and `Sway` in a loop. She never stops.
4. **Every bump:** `Offended` and `Bump` together. She shuts her eyes, her crown hops, and she turns away from you. Wait until it's over before the next one.
5. **Her pond comes into view:** `Beam`, from about 60 m on.
6. **At the pond:** `Leap`. The game carries her along the arc, she's in the air from 0.42 to 1.0 s. Then `Swim` for the rest of the round, 5 cm above the pond's origin, and `Greet` once on the pond.

The throne misses every weapon in every place, through all their moves, by at least 18 cm on the buggy and 26 cm on the monster truck. The cushion stays above the highest one, also when it bounces. **On the motorcycle** the pole stands on the tail, beside the fin. That height is an estimate, no driver was tested there. **Still missing:** the tow truck and the ice cream truck, and on the buggy the four weapons in `last-weapons`.

The pond is 9.7 m across. Its edge is 15 cm high, so cars drive right through.

## Wheel of Misfortune

![From the driver's seat: he looks away and whistles while his glove shoves the wheel](renders/driver.jpg)

The car stops on `Turntable`, the origin is its middle. The wheel stands 12 m further along +Y, so all of it fits into the windshield. Keep a circle of 7 m free, and a strip 8 m wide up to 14 m along +Y.

The game turns `Wheel` around Y. Field 0 is at the top at the start, the others follow clockwise, 30 degrees each. **Even fields are blessings with a green ring, odd ones are curses with a red ring.**

| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Double jump | Square wheels | Magnet | Banana | Lucky | Hiccups | Armor | Ten tons | Repair | Mirrored steering | Boost | Gulls |

Only double jump and square wheels are decided. The other ten are suggestions, and their pictures are easy to change in `source/maps.py`.

1. A car comes closer than 40 m: `Invite`. Otherwise `Idle`.
2. **First spin, the blessing:** `Spin` in a loop while the game turns the wheel. Let it stop on a blessing, then `Blessing`. He sulks.
3. **Second spin, the curse:** let it stop on a **blessing** again, one field before the curse you want. Then `Cheat`: he looks at the sky and whistles, and his glove shoves the wheel one field further, from 1.12 to 1.55 s. Now it's a curse. Then `Curse`. He laughs, and his hat hops.

`Cheat` turns `Wheel` by −30 degrees from where it was built. If the wheel stands somewhere else, take the glove from the clip and turn the wheel yourself.

## King of the Sandcastle

`Hill` is one smooth hill, 30 m across and 2.7 m high, with a flat top of 11 m. The slope is 22 degrees at the steepest and has no edge anywhere. `Hill_Col_Ground` is the same surface, closed at the bottom. It reaches 0.9 m below the ground at the foot, so it also fits on uneven ground.

**Everything that looks like a castle is soft.** [sandcastle-spots.json](sandcastle-spots.json) has the places for 4 `Tower` and 8 `Small`. They have no collision. When something drives through, play `Squash`: flat at once, back after 1.6 s, with a wobble.

**The flags are the clock.** Each `Flag` starts at `flag_low` and rises 2 m to `flag_high`, one after another, 7.5 seconds each. They are white, so the game can color them: red `#ef4236`, teal `#12a7b5`, yellow `#ffc21f`, green `#3da34d`. When you get pushed off, they slide down again.

`Crown` floats 4.5 m above the top while you're king. After 30 seconds it plays `Win`.

The dam has its own hill with a flat top of 28 m. Use only the towers, the flags and the crown there, 16 m from the middle.

## The Leap of Shame

Two gulls carry every hoop, so it can hang anywhere. `Hoop_1` to `Hoop_5` have their origin in the middle of the ring, and you fly along +Y. Tilt each one along the flight.

- **Room:** 11.2 m inside the ring. The widest car is 3.6 m. The dam's markers still say 4 m for the radius: better use 5.4 m, or you miss a hoop you clearly flew through.
- **Gulls:** at (±2.6, 0, 9.31) in the hoop's space, 2.6 times their size, playing `Fly` a little out of step.
- **You fly through:** `Hit` on the hoop. **You touch it:** `Strain` on its two gulls for a second.
- **You miss one:** all gulls play `Laugh`, the jury too.
- **All five:** `Cheer`.
- **`Jury`:** 13 m wide and 11 m high, so you can read it while you fall past. Put it beside hoop 4, facing the car. Three gulls sit on the bench at (−4.0, 1.1, 4.9), (0, 1.1, 4.9) and (4.0, 1.1, 4.9), 3.4 times their size, playing `Sit`. `Score` shows the cards: 1, −7 and LOL.
- **`Sign`:** stands at the edge, with a hopping arrow.

## The shopping cart

A car like the others: the buggy's own seats, wheel and belts, two fire extinguishers as the engine, two torches as eyes. The basket has met a few lamp posts, and the receipt never tears off.

| | |
|---|---|
| Wheel centres | (±0.98, ±1.38, 0.46), radius 0.46 |
| Names | `Wheel_FL` and so on, with FL and RL at −X, the same as on the buggy and the monster truck |
| `Fork_*` | Steers and rides up and down with its wheel, but doesn't spin. Front up to 25°, rear up to 12°, travel 0.12 m up and 0.10 m down |
| Driver | At (0, 0.10, 0.62), no turn, no scale, the same seated pose as in the buggy. All ten fit |
| Engine nozzles | (±0.45, 2.36, 0.84), pointing back |
| `Receipt` | At (−0.30, 2.06, 2.10) on the body, `Flutter` faster with speed |

**The squeaky wheel is `Wheel_FL`,** the rusty one that stands a little crooked. It squeaks once per turn. Let the cart pull to the left all the time, lightly.

**Finding the wheels.** `Lost_wheel` waits on a heap of sand with `Wait`, and plays `Found` when collected. One on each map, and the fourth in the Salt Rush race. In the garage the cart shows every stage from 0 to 4 wheels: hide a missing `Wheel_*` and put a stack of `Bricks` at (±0.98, ±1.38, 0) instead. A good order is RL, RR, FR, and the squeaky FL last.

**Weapons.** [cart-places.json](cart-places.json) has every place, with what blocks it, like on the other cars. New here is `needs`: these home-made racks have to be switched on, all others stay hidden.

| Rack | What it is |
|---|---|
| `Rack_Roof`, `Rack_Back` | Wooden pallets on mops |
| `Rack_Front_L/R`, `Rack_Rear_L/R`, `Rack_Rim_L/R` | Vegetable crates in front, behind and on the rim |

`WaveTaps` and `TsunamiFlippers` go on both sides. For the flippers, `at` X is how far each half moves outwards. `SawFish` sits on each hub, 1.11 m from the middle.

## Gnorman

One metre tall, 1 XP, no upgrades. He fishes in a bucket. `Idle` is eight seconds of nothing, with one blink.

**When a boss walks past, he plays `TooSmall` once. 12.4 seconds. Every pause is part of the joke, so please don't speed it up.**

| Time | What he does | What the game does |
|---:|---|---|
| 0.0 | The bobber dips twice | |
| 1.0 | One brow goes up, then he looks at the boss | Turn him until −Y points at the boss, from 1.25 to 1.8 s |
| 2.1 | The rod grows to 28 m, with eight clicks | A click every 0.1 s from 2.15 on |
| 2.4 | The hook flies | Bend `Bobber`, `Hook` and `Line` to the boss. In the clip it lands 16 m ahead, 5 m high |
| 3.2 | He waits | The boss stops |
| 3.9 | He pulls | Attach the boss to the bone `Catch` with one foot or a bumper, and turn him upside down until 4.25 s |
| 4.7 | He holds the rod in one hand | The boss swings with `Catch` |
| 5.6 | He measures him, one eye shut, with a ruler of 15 cm | Music off |
| 7.5 | He shakes his head | |
| 8.4 | The sign turns: **TOO SMALL** | |
| 9.0 | Nothing. Nothing at all | Silence |
| 10.2 | A swing back and a flick of the wrist | |
| 10.42 | | **Let go.** The boss flies to the sea in a high arc |
| 11.1 | The rod clicks back together | A huge splash, far away |
| 12.0 | The bobber is back in the bucket, the sign turns back | Music on |

**After that the boss comes back.** He climbs out of the sea at the start of his road, soaking wet and with a third less health. Once per round. Gnorman fishes as if nothing had happened.

`Catch` hangs 22.7 m above the ground, 13 m in front of him, so even the Surfer King with his 18.4 m hangs free. Gnorman needs open sky above him.

## Checked

- **All 60 GLBs were loaded again.** Parts, bones and clips match, and every bone is where it should be on every frame of every clip, to less than 0.1 mm. The export leaves out triangles that got flattened to a line: at most 5% in the middle versions, and up to a third in the farthest version of a few thin things, like the straws of the nest.
- **Weapons on the cart:** all 29 parts, through all their moves, against the cart, its wheels, the ten drivers and each other, on a grid of 4 cm. All 298,042 possible sets of six fit. The four weapons in `last-weapons` were not tested, and there is no place for the duck on the cart yet.
- **The hill** is 21.9 degrees at its steepest.
- **Not tested yet:** Unreal itself, driving the cart, and driving up the hill.

## Rebuild

```sh
python source/maps.py                                # signs, cards and fields, needs Pillow
source/run.sh package.py gnorman                     # builds, bakes, saves and exports one file. QUIET=1 bakes on the processor
blender -b -P source/export.py -- gnorman            # only the GLBs, from the .blend
blender -b -P source/check.py -- gnorman,sandcastle
blender -b -P source/shots.py -- wheel 100 48 renders
blender -b -P source/icon.py -- gnorman && python source/icon.py
```

`duck.py`, `wheel.py`, `castle.py`, `leap.py`, `cart.py` and `gnome.py` have the models and their moves, `base.py` what they share. `roof.py` looks for the duck's place on a car, and `quick/` builds, draws and measures the finds without Blender. `quick/cart_places.py` writes `cart-places.json`. The modelling kit comes from `../monster-truck/source`, the cart's seats from `../hero-buggy`. Everything is our own work.
