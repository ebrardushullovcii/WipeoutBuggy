# Five new cars: design and build sheet

Lawnmower, bumper car, swan pedal boat, dragster and stretch limo. Together with the buggy, motorcycle, monster truck, tow truck and ice cream truck that makes ten. The shopping cart stays a secret extra.

**Decided by the owner on 23 December 2026:** the game grows to ten cars. **Everything else here is our suggestion:** which five, their tricks and every number. Nothing has been simulated or played. The numbers are first guesses, set against the values in `data/cars.csv` and `data/car_extras.csv`. The models can be made in the cloud, see [cloud-guide.md](cloud-guide.md). What exists already gets finished first.

## The five at a glance

| Build order | Car | How it drives | Trick | Tower bonus | Favorite ground | Price | Starting weapon |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Lawnmower | Slow, turns tightest, crowds never slow it | Fresh Cut | Compost | Grass | 2,500 | Saw wheels |
| 2 | Bumper car | Bounces off walls and big enemies and keeps its speed | Ding Ding | Bouncy castle | Sand | 3,500 | Lightning link |
| 3 | Swan pedal boat | Slides wide like on ice, fastest on water | Ugly Takeoff | Long neck | Water | 4,500 | Rubber duck army |
| 4 | Dragster | Fastest in a straight line, steers badly, breaks easily | Parasol Brake | Burnt rubber | Dirt | 6,000 | Ghost cars |
| 5 | Stretch limo | Strong, wide turn, its back end sweeps surfers away | Red Carpet | VIP | Dirt | 7,000 | Disco ball |

The build order starts with the two that need the least new code. The limo comes last because its carpet has to follow the ground.

**Grounds.** The driving code knows dirt, grass, sand, mud, water and wood. A favorite ground only helps if the maps have plenty of it, so these come from the ground maps in `sim/`: the coast has grass, dirt and sand, and Redwater is about 60% dirt and 39% sand. Wood isn’t in those maps at all, and mud covers only about 150 m² of the coast and none of Redwater, so no new car uses either. The dam has no ground map yet. Only the swan gets a ground of its own, water. It is at home on the coast and has very little water on Redwater.

**Prices.** The older cars cost 2,000 to 5,000 garage points. The dragster and the limo go above that on purpose, as big goals to save for.

## 1. Lawnmower: it mows the beach

**The joke.** Somebody was told to mow the lawn, and there is no lawn. The name on the hood is BUZZ CUT.

**Looks.** A ride-on mower in faded green with a cream hood and a torn seat. The wide blade deck sits under the belly, the side chute is on the right, and a fat grass bag hangs on the back. A flip-flop is stuck in the blades and goes round with them. The exhaust is a garden gnome with smoke coming out of its hat.

**When it drives.** The blades always turn. The bag swells with every surfer it runs over and burps itself empty after about 20.

**Trick, Fresh Cut (3 seconds, every 14 seconds).** The deck drops and sucks in small surfers up to 5 m ahead. They shoot out of the chute one by one, tied up as hay bales, and knock over whoever they hit. Big enemies are too large for the deck and only get scraped. A neatly mown stripe stays on the ground for a few seconds.

**Tower bonus, Compost.** A bale that rolls into a tower repairs it by 3%.

**Surfboard.** A strip of rolled lawn with one daisy in it.

**Ghost.** A neat stripe is mown through the sheet, front to back, and the mower shows through.

**Moving parts.** `Blades` (spin about Z), `Deck` (drops 0.12 m), `ChuteFlap`, `GrassBag` (one shape key, empty to full), `Gnome` (nods). Separate model: `HayBale`, a small surfer tied up with string, feet sticking out.

## 2. Bumper car: it escaped from the fair

**The joke.** It still thinks everyone is here to have fun. The name on the back is DODGY, and a coin slot on the dash says INSERT COIN.

**Looks.** A round tub in glittery red with a fat black rubber ring all the way around, and one big chrome headlight. The pole at the back reaches 3 m up and carries a small striped canopy, which holds the racks for weapons and babies. The pole’s tip drags along a power net that isn’t there and sparks anyway.

**When it drives.** It keeps 90% of its speed when it bounces off a wall or a big enemy. Every other car stops. The ring squashes on the side that was hit.

**Trick, Ding Ding (4 seconds, every 14 seconds).** A fairground bell rings and the ring puffs up. Every bump makes the car 10% faster, up to 50%, and hits harder than the last one. The bell rings higher with each bump.

**Tower bonus, Bouncy castle.** A tower it touches bounces surfers back for 8 seconds.

**Surfboard.** A square piece of fairground floor with a painted 7 and chewing gum underneath.

**Ghost.** The pole holds the sheet up in the middle, so it looks like a tent.

**Moving parts.** `Ring` (four shape keys: squashed front, back, left, right, plus one for puffed up), `Pole` (bends up to 12°), `PoleTip` (where the sparks start), `Canopy`, `Bell`. The wheels hide under the ring, and the ring stays 0.30 m above the ground.

## 3. Swan pedal boat: nobody told it that it’s a boat

**The joke.** It’s a rental from the lake. Its side says NOT A DUCK and RETURN BY 5 PM.

**Looks.** A white fiberglass swan with chipped paint, an orange beak and an insulted look. The tall neck is slim, so the driver can see past it. The seat is an old bench, with a life ring at the back. Tiny furniture wheels stick out below. The pedals spin by themselves, far too fast. No driver touches them, so all ten drivers keep the seated pose they already have.

**When it drives.** It slides wide and keeps its swing for a long time. On land its top speed is 10% below the buggy’s. On water it runs 15% faster than its own land speed and never sinks when it slows down.

**Trick, Ugly Takeoff (3 seconds, every 14 seconds).** The wings unfold, it flaps like mad and glides about 3 m above the ground. You can still steer. The wind from the wings pushes surfers up to 9 m to both sides. Then it lands on its bum and slides 10 m. There is no blast on landing, because that belongs to the monster truck.

**Tower bonus, Long neck.** Towers within 35 m stretch their necks and reach 20% farther.

**Surfboard.** A lily pad with a frog that holds on. The swan looks away from it.

**Ghost.** The neck makes the sheet look like a giant sock puppet, and the eyes sit on the head.

**Moving parts.** `Neck_1`, `Neck_2`, `Neck_3` (parented in a row), `Beak`, `Wing_L` and `Wing_R` (folded flat, two joints each), `Pedals`, `Tail`. The folded wings must leave room for the weapons on its sides, and nothing may sit where the wings open.

## 4. Dragster: far too much engine

**The joke.** All the money went into the engine. The name is ONE SECOND, because that’s how long the plan was. A beach umbrella replaces the brake parachute.

**Looks.** A long, thin nose in hot pink and black, huge back wheels and front wheels as thin as a bicycle’s. The engine sits behind the driver, is bigger than the driver and wears a sun hat. Eight exhaust pipes point up. The folded umbrella sits at the very back.

**When it drives.** It is 25% faster than the buggy in a straight line, but it turns wide, slides on soft ground and has the least health. The engine shakes, and the front wheels lift off when it boosts.

**Trick, Parasol Brake (1 second, every 12 seconds).** The umbrella pops open and stops the car within 0.4 seconds. It flips around to face the way it came, the exhaust blows over everyone within 12 m on the side it is leaving, and it shoots off at boost speed for 1 second. It costs no boost.

**Tower bonus, Burnt rubber.** Its tire marks within 20 m of a tower slow surfers by 30% for 6 seconds.

**Surfboard.** One huge water ski with a rubber foot strap that fits nobody.

**Ghost.** The sheet is too short, so the engine sticks out and has its own pair of eyes.

**Moving parts.** `Engine` (shakes), `Blower` (flaps open and shut), `Umbrella` (closed to open, plus one shape key for blown inside out), `SunHat`, `Nose` (lifts up to 8° about the back axle, together with the front wheels).

## 5. Stretch limo: a star nobody has heard of

**The joke.** Every sign says who it is, and nobody knows. The plate reads JUST FAMOUS.

**Looks.** Long, low and narrow in pearl white with too much gold trim. A bubbling hot tub sits in the back, with a rubber plant next to it. There are two tiny flags on the front fenders and a rolled-up red carpet on the front bumper. The dark side windows are stuck-on film with a corner peeling off.

**When it drives.** It is strong but needs a wide turn. In a drift the back end swings out and pushes surfers away. The hot tub sloshes over in corners.

**Trick, Red Carpet (4 seconds, every 16 seconds).** A carpet 25 m long and 3 m wide shoots forward. The limo drives 50% faster on it, and surfers on it stop to wave at cameras. Then the carpet rolls up from behind with everyone inside, like a burrito, and dumps them at the far end.

**Tower bonus, VIP.** The nearest tower within 40 m gets a gold rope around it. Surfers it beats drop 50% more XP.

**Surfboard.** The lid of a grand piano, with the keys along one edge.

**Ghost.** Three sheets sewn together, with crooked stitches, and still too short at the back.

**Moving parts.** `CarpetRoll` (spins and gets thinner), `TubWater` (tilts and has two wave shape keys), `Flag_L`, `Flag_R`, `Plant`. Separate models: `Carpet` (a strip with edges no longer than 0.8 m, so it can bend with the ground) and `CarpetBurrito` (the full roll, feet sticking out at both ends).

## Sizes and wheels

In metres, Blender axes, front is −Y. First guesses: move them if a weapon or a driver doesn’t fit, and write down what changed.

| Car | Length × width × height | Front wheels (±X, Y), radius | Rear wheels (±X, Y), radius | Mass, kg |
| --- | --- | --- | --- | --- |
| Lawnmower | 3.0 × 1.9 × 2.0 | 0.62, −0.95, r 0.30 | 0.72, 0.85, r 0.48 | 480 |
| Bumper car | 3.0 × 2.4 × 3.0 with pole | 0.80, −0.95, r 0.28 | 0.80, 0.95, r 0.28 | 600 |
| Swan pedal boat | 4.4 × 2.4 × 3.0 with neck | 0.85, −1.35, r 0.32 | 0.85, 1.35, r 0.32 | 700 |
| Dragster | 6.0 × 2.7 × 1.9 | 0.80, −2.55, r 0.38 | 1.00, 1.55, r 0.85 | 900 |
| Stretch limo | 6.6 × 2.3 × 1.9 | 0.95, −2.25, r 0.48 | 0.95, 2.05, r 0.48 | 1,500 |

The lawnmower and bumper car grew from the first list, because six weapons and a driver have to fit. The limo is 6.6 m long. A longer one would fit the water tank’s garage too: that is a drive-through, 6.8 m wide and 5.4 m high, and a box 8 m long got through in its test. But the farther apart the wheels are, the sooner the belly touches a hilltop. Being low and narrow keeps the limo looking long.

## What every modelling thread needs

### Same as the existing cars

- Work in Blender 5.3.1. One unit is one metre, Z is up, the front is −Y, and the origin is on the ground between the axles.
- Follow [cloud-guide.md](cloud-guide.md) first. Where this page and an existing car’s files disagree, the files win.
- The cars have no bones. They are separate named objects that the game moves. Copy the names from `art/monster-truck`: `Body`, `Cockpit`, `Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR`, `Caliper_*`, `Axle_F`, `Axle_R`, `Spring_*`, `ShockTop_*`, `ShockRod_*`, `Link_*`, `Shaft_*`. Take the left and right sides from that file too. Leave out suspension that nobody can see, as on the bumper car and the swan.
- `Spot_Driver` marks the seat. Seat, steering wheel, dash and belts come from the buggy’s cockpit. All ten drivers use their seated pose, and the steering wheel doesn’t turn, because their hands are fixed to it.
- Aim for 70,000 to 100,000 triangles, like the others, with a body material, a running-gear material and small glowing ones for lamps. Body textures: 4096 paint, 2048 ORM, 2048 normal. Moving parts: 2048 paint, 1024 ORM, 1024 normal.
- Make lighter versions for far away right from the start. The older cars were missing them.

### Files

Folders: `art/lawnmower`, `art/bumper-car`, `art/swan-boat`, `art/dragster`, `art/stretch-limo`. Each holds:

- `<car>.blend` with packed textures. The `.glb` is exported by script and stays out of Git.
- `README.md` with sizes, moving parts, weapon places and weak spots.
- `places.json` with the weapon places.
- `source/` with `place.py` (`pose()` moves every part), `export.py`, `test.py` and `shots.py`, plus `renders/`.

### Weapons and babies

- 41 weapon parts exist. The rule and the scripts are in `art/car-places`. Every possible set of six must find places, and a place is out if it hides more than 45% of the driver’s view or more than 25% of the road.
- The lawnmower and bumper car are small. Do what the motorcycle does: parts at 0.62 times their size, on racks that only show when they are used.
- The swan and the dragster have little flat space. Use the swan’s back and bench, and a frame over the dragster’s nose and back axle. Keep the umbrella and the wings free.
- Leave one spot for the small aerial that will carry the effect charms.

### Surfboard and ghost

- The board follows `art/car-boards`: bones `root`, `car`, `board`, `middle`, `wing.L`, `wing.R`, `nose`, `tail`, `fins`, `foam.L`, `foam.R`, `foam.back`, and the clips `Board_Flip_Out`, `Board_Surf`, `Board_Land` and `Board_Fold_In`. The wheels stand on the deck at height 0.
- The ghost sheet follows `art/more-ghost-cars`, with the same bones, clips and names (`Ghost_<Car>`, `GhostSheet_<Car>`, `GhostEyes_<Car>`, `GhostTag_<Car>`): drop a cloth on the finished car, add eyes, a washing tag and the car’s own joke, and give it the same four moves (appear, drift, boo, vanish).

### Done when

- The wheels touch nothing in any position, and all ten drivers fit.
- Every set of six weapons fits.
- It drives in and out of the water tank’s garage with weapons on.
- There are close-ups, and one picture on the coast next to the buggy.

## Numbers for the game

### New rows for `data/cars.csv`

Values for a new car before upgrades. The buggy is there to compare.

| Column | Buggy | Lawnmower | Bumper car | Swan | Dragster | Limo |
| --- | --- | --- | --- | --- | --- | --- |
| StartingWeapon | PersonalWave | SawWheels | LightningLink | RubberDuckArmy | GhostCars | DiscoBall |
| UnlockCost | 0 | 2500 | 3500 | 4500 | 6000 | 7000 |
| Health | 108 | 100 | 110 | 95 | 70 | 125 |
| TopSpeed | 17.2 | 13 | 15.5 | 15.5 | 21.5 | 16.5 |
| Acceleration | 10 | 9.5 | 11 | 8 | 14 | 8.5 |
| BoostSpeed | 20.8 | 17 | 19 | 20 | 26 | 20.5 |
| BoostAcceleration | 14 | 13 | 14 | 12 | 18 | 12.5 |
| BoostSeconds | 2 | 2.2 | 2 | 2.4 | 1.6 | 2.4 |
| TrickBoost | 0.7 | 0.7 | 0.7 | 1.1 | 0.8 | 0.7 |
| DriftBoost | 0.64 | 0.7 | 0.6 | 1.1 | 0.5 | 0.8 |
| JumpPower | 1 | 0.9 | 1 | 1.1 | 0.85 | 0.85 |
| Damping | 0.7 | 0.75 | 0.6 | 0.8 | 0.75 | 0.75 |
| SoftGroundSlowdown | 2.5 | 1.6 | 2.2 | 2.2 | 3.2 | 2.1 |
| SoftGroundGrip | 0.82 | 0.95 | 0.85 | 0.8 | 0.75 | 0.9 |
| BrakePower | 1 | 1.1 | 0.9 | 0.7 | 0.7 | 0.85 |
| CornerGrip | 1 | 1.1 | 0.95 | 0.7 | 0.8 | 0.95 |
| RamDamage | 8 | 14 | 20 | 10 | 12 | 25 |
| RamMinSpeed | 5 | 3 | 4 | 5 | 8 | 5 |
| RamSlowdown | 1 | 0 | 0.4 | 0.9 | 1.1 | 0.6 |
| RamDamageTaken | 1 | 0.4 | 0.2 | 0.9 | 1.5 | 0.5 |
| RepairTime | 1.375 | 1.25 | 1.3 | 1.4 | 1.2 | 1.75 |
| PickupRadius | 5 | 6 | 5 | 7 | 5 | 7 |

The rest is like the buggy: DragMost 4, DragTime 1, DragGrab 0, LureRadius 0, LureSeconds 0, CrowdCrusher False.

### New rows for `data/car_extras.csv`

Every car keeps FavoriteBoost 1.4 and starts with Ready False.

| Car | Ground | Bonus, amount, radius, seconds | Trick | Every | Seconds | Radius | Health share | Boss share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lawnmower | Grass | Compost, 0.03, 4, 0 | FreshCut | 14 | 3 | 5 | 0.4 | 0.03 |
| Bumper car | Sand | BouncyCastle, 1, 4, 8 | DingDing | 14 | 4 | 0 | 0.35 | 0.03 |
| Swan | Water | LongNeck, 0.2, 35, 0 | UglyTakeoff | 14 | 3 | 9 | 0.3 | 0.02 |
| Dragster | Dirt | BurntRubber, 0.3, 20, 6 | ParasolBrake | 12 | 1 | 12 | 0.35 | 0.03 |
| Limo | Dirt | VIP, 0.5, 40, 0 | RedCarpet | 16 | 4 | 25 | 0.4 | 0.03 |

### New code each car needs

- **Every car:** a line in `CARS` in `Tools/export_cars.py`, a place in `$cars` in `Tools/Import-Art.ps1`, a `Make...` function in `CarModels.cpp`, an engine row in `art/sound/engines.csv`, garage numbers in `data/garage_stats.csv`, and a way to try it in the F1 menu.
- **Lawnmower:** the most steering of all cars, and the hay bales.
- **Bumper car:** a bounce that keeps 90% of the speed, from walls and big enemies.
- **Swan:** its own water speed, no sinking, and the glide.
- **Dragster:** the stop and turn within a second, without tipping over.
- **Limo:** the drift’s back end pushes surfers. The carpet bends with the ground, using the height under each point.

## Still to check

- Two older cars have a favorite ground they can hardly use. Rock is the tow truck’s in `car_extras.csv`, but the driving code has no rock (`EBuggyGround` in `BuggySim.h`). Mud is the monster truck’s, and the ground maps of the coast and Redwater show almost none.
- Whether the dam has enough grass, dirt, sand and water for these cars.
- Four of the five starting weapons aren’t in the game yet. Only the rubber duck army is marked Ready in `data/weapons.csv`.
- Whether 13 m/s is fun for the lawnmower, or just slow. That needs a test drive.
- The simulation in `sim/` has to run with the new rows.
