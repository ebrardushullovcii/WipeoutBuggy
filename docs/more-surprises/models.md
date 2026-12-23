# More surprises: what to model

**One section is one modelling job.** What each thing does in the game is in [more-surprises.md](../more-surprises.md). All of it is our suggestion, not the owner's decision. The order to build them is there too, the numbers here are only names.

**Sections 1 to 5 are for the coast, which the owner likes as it is.** Make a model there, but nothing gets placed in the map before the owner has seen it in a picture.

## Rules for all

- **Metres, Z up, front is −Y.** Origin on the ground in the middle, unless the section says otherwise.
- **Own work only,** made in Blender from scripts. No image generators, no downloaded models, no real brands.
- **Letters** come from the game's font, `art/screens/fonts/BowlbyOne-Regular.ttf`, as meshes. No fonts in the file. Signs are in English and readable from the car.
- **What stops the car and what doesn't are separate meshes:** `Name` and `Name • trim`. Collision faces point outwards. Drivable slopes are at most 20°, without steps.
- **Room for the biggest car:** the monster truck is 3.8 m wide, 4.2 m high and 6 m long. Openings for driving are at least 6 m wide.
- **Each one gets its own folder** with the scripts, a `.blend`, a README with sizes, pivots, clip names and frames, one picture from the driver's seat with the buggy from `art/hero-buggy` for scale, and one close-up. Lighter versions for far away, like the Gift Shop in `art/map-dam/pieces`.
- **Clips** at 30 fps, frame 1 is the first, loops end on a copy of their first frame. **Every moving part is one bone** hanging directly on `Root`, like in `art/finds`.
- **The coast's look:** open `art/map-coast/map-coast.blend` and its `kit.blend`, and use the same colours and materials. Put a finished piece next to the shipwreck and the lighthouse once.
- **Don't change shared files** like `data`, `docs/game-plan.md` or `art/README.md`. Write in the pull request what they need.

## 1 · Say Cheese

Folder `art/map-coast/pieces/say-cheese`. At X −72, Y −4. Cars come from the south-west and fly north-east, so turn the front to the south-west.

| | |
|---|---|
| **The board** | 14 m wide, 12 m high, 0.6 m thick, held up at the back by two beams like a real one. Painted on it: a very muscular surfer in very small trunks, flexing, one foot on a tiny shark that has seen this too often. All flat, as if with a big brush |
| **The hole** | Round, 7 m across, from 3 m to 10 m above the ground, where the head should be. A bright yellow rim so you aim for it. Painted hair around the top edge, so the car wears it |
| **The curtain** | Below the hole the middle 7 m are cloth strips. No collision |
| **The ramp** | In front of it, 14 m long, 7 m wide, 3 m high, ends 8 m before the board. It looks like the photographer's stacked crates with a board on top |
| **The camera** | On a tripod 9 m high, 20 m behind the board, off the flight path to one side. The black cloth covers somebody. Only two flippers stick out |
| **Signs** | Front: SAY CHEESE. Ramp: STAND HERE. 100 KM/H. Back of the board: THIS SIDE IS NOT ART |
| **Solid** | Ramp, two outer posts. Rim and board are trim, so a bad jump never ends in a wall |
| **Clips** | `Board_Wobble` once after a pass, `Camera_Flash` once with the frame of the flash |
| **Triangles** | Up to 14,000 |

**Check before you finish:** the buggy at 12, 17 and 21 m/s and the monster truck at 15 m/s have to fit through. If they don't, move the ramp, not the hole.

## 2 · Reserved Beach

Folder `art/map-coast/pieces/reserved-beach`. Around X −86, Y −36, on road 1, in an area of 28 × 28 m.

| | |
|---|---|
| **The lounger** | One model, used 24 times. 2.9 m long, 1.2 m wide, 0.6 m high. White plastic, a little crooked |
| **Four towels** | Separate meshes, one is shown on each: stripes, one with a sleeping cat on it, one with RESERVED, one with RESERVED (MORE) |
| **Shut** | Folds in half like a taco. Two bare feet stick out and wriggle. The feet are their own mesh, hidden until it shuts |
| **Extras** | One big parasol, and a sign: NO RESERVING. The sign has a towel on it as well |
| **Solid** | Nothing. Cars and surfers go straight through the shape, the game does the rest |
| **Clips** | `Lounger_Idle` loop where only the towel's corner moves, `Lounger_Snap` once and very fast, `Lounger_Held` loop, `Lounger_Release` once, `Lounger_Flip` once when a car drives over it |
| **Triangles** | Lounger with one towel up to 1,600, then 600 and 200. They're drawn as instances |

**Also deliver** `loungers.json` with 24 positions and turns: five untidy rows across the road, with gaps so that it looks like a beach and not like a parking lot.

## 3 · Hole 19

Folder `art/map-coast/pieces/hole-19`. The tee is at X 60, Y 166, the hole at X 92, Y 110.

| | |
|---|---|
| **The ball** | 3.6 m across, big dimples, scuffed, a seagull's opinion on one side. Origin in the middle. Its own file, because it rolls. Round collision |
| **The tee** | A giant orange golf tee, broken off, so it's only a low dish 5 m across and 0.4 m high with soft edges. The ball rests in it and rolls out when a car pushes it |
| **The hole** | A white ring 6 m across lying flat on the ground, 0.1 m high, with a black disc inside. No real hole in the ground, the ball sinks into it as a clip. Around it a dark green patch 14 m across |
| **The flag** | 14 m high, red, 19. It stands beside the ring and leans out of the way when the ball comes close |
| **The sign** | PAR 1. Below it in chalk: 4,316 tally marks in rows, and one crossed out as cheating |
| **Decoration** | A small windmill from a crazy golf course, 4 m high, off to the side. It's scared of the ball and ducks |
| **Solid** | Sign post, windmill. Not the flag |
| **Clips** | `Flag_Wave` loop, `Flag_Lean` once, `Hole_Swallow` once with the ball's path, `Hole_Prize` once: the ring burps and a chest pops up, `Windmill_Turn` loop, `Windmill_Duck` once |
| **Triangles** | Ball 2,000, everything else up to 9,000 |

## 4 · Surf School

Folder `art/map-coast/pieces/surf-school`. At X 134, Y −4, the turtle looks at the sea in the south-west.

| | |
|---|---|
| **The turtle** | 4.2 m long, 3 m wide, 2.6 m high. Very old, wrinkly, half-moon glasses, a whistle, zinc on the nose. The shell wears the top half of a wetsuit. A tiny surfboard is strapped to it, far too short |
| **Three practice boards** | Ramps shaped like surfboards on heaps of sand, each 8 m long and 4 m wide: 1.2 m, 1.8 m and 2.4 m high. In a row with 14 m between them. Labelled BEGINNER, ADVANCED and WHY |
| **The sign** | DAYS SINCE LAST WAVE, with three flip numbers like at an old station. Each digit is a separate mesh with ten faces on a wheel, so the game can turn it |
| **The class** | Two rows of small towels in the sand. Nobody has come. One towel has a cactus on it, and it's paying attention |
| **Solid** | Boards, turtle as one simple shape, sign post |
| **Clips** | `Turtle_Wait` loop, 8 s, blinks once. `Turtle_Look` once, slowly, after the car. `Turtle_ThumbUp` once: raises a flipper. `Turtle_Whistle` once. `Turtle_Surf` loop on its little board, arms out, terrified and happy |
| **Triangles** | Turtle 12,000, 4,500 and 1,500, everything else up to 7,000 |

## 5 · Passport Control

Folder `art/map-coast/pieces/passport-control`. At X −176, Y 154, beside road 3. The front points along the road towards the arriving surfers.

| | |
|---|---|
| **The crab** | A hermit crab, 4 m high with its shell. The shell is an old brown suitcase, full of stickers from places like UNDER THE SOFA and THE OTHER BEACH. Border guard's cap, tired eyes on stalks, a coffee in one claw and a stamp as big as a bucket in the other |
| **The booth** | 6 m wide and 4 m high, 19 m long with the ramp. Glass window with a hole in it that's too low for everybody. **The roof is the road:** 6 m wide, up the back over a ramp of 13 m at 17°, 6 m flat on top, open at the front as a jump |
| **The queue** | Six posts with rope barriers. The rope lies on the ground, because everyone walked over it |
| **Signs** | PASSPORT CONTROL. NOW SERVING 4. A ticket machine shows 88,412. ANYTHING TO DECLARE? with a green arrow and a red one, both pointing at the same door |
| **The stamp mark** | A small flat mesh, DENIED in red, for the forehead of a surfer. Fits the bone `head` of the crowd's body |
| **The card** | NOTHING TO DECLARE?, held up when a car jumps off the roof |
| **Solid** | Booth with ramp and roof. Ropes, crab's claws and signs are trim |
| **Clips** | `Crab_Bored` loop, `Crab_Stamp` once with the frame where it hits, `Crab_Card` once, `Crab_Coffee` once, eyes on stalks look in two directions |
| **Triangles** | Crab 11,000, 4,000 and 1,400, booth up to 9,000 |

## 6 · The runaway chest

Folder `art/finds/runaway-chest`. **Start from the loot box in [`art/weapons-and-items`](../../art/weapons-and-items/README.md)** and keep its shape and colours, because at first it has to pass for a normal one.

- **Two bare, hairy legs** with sunburned knees and an ankle bracelet. Folded away inside, so that it looks normal while it sits. When it runs, it's 2.6 m high.
- **Its sunglasses** slide down when it notices you. Behind them are very wide eyes.
- **One leg has a plaster,** the other a sock.
- **Clips:** `Chest_Sit` loop, exactly like the normal one. `Chest_Notice` once, 20 frames. `Chest_Run` loop with a scream, the lid flapping behind it. `Chest_Skid` once, for a sharp turn. `Chest_Trip` once: falls flat, opens, everything flies out, **say on which frame**. `Chest_Dig` once: digs itself into the sand, one foot waves goodbye.
- **Legs bend,** so this one may have a skeleton with real knees, unlike the other finds. At most 14 bones.
- **An icon** like the ones in `art/finds/icons`, for the test menu and the results screen.
- **Triangles:** 11,000, 4,000 and 1,300.

## 7 · Props for the small surprises

Folder `art/small-surprises`, one subfolder each. Small jobs that fit into one thread.

| For | What to make | What already exists |
|---|---|---|
| **Lunch Break** | A factory horn on a pole 7 m high with a paper bag over it. A sandwich, with a bite and without, for the bone `hand.R`. Clips on the crowd's body: `Lunch_Sit` once, `Lunch_Chew` loop, `Lunch_ChewFast` loop for whoever gets hit, `Lunch_GetUp` once | The crowd's body with its 21 bones |
| **Gull Heist** | A nest out of surfboards, sunglasses and one tuba. 7 m across at the rim, 17 m on the ground and 1.6 m high, because **all sides are ramps of 18° at most**, with a dip in the middle. Clips `Nest_Sway` and `Nest_Burst` | The gulls that already fly over the coast, and `art/finds` for the Leap of Shame's gulls |
| **Mirage** | A flat lake 36 m across, three palm trees and a beach bar, all slightly see-through and shimmering, no collision. Bar sign: FREE EVERYTHING. A crowd clip `Mirage_Dive`: headfirst into the sand, then `Mirage_Stuck` loop with wriggling legs, then `Mirage_Out` | The sand from Redwater's look |
| **Tumbleweed Derby** | A golden tumbleweed with a chest inside instead of the gopher. Twelve start numbers for the others to wear | Tumbleweed and gopher in `art/wildlife` with all clips |
| **Safety Inspection** | A hard hat for the bone `head`, a checklist on a board for the beaver, a sign on a stand: NO HELMET, NO ATTACK. A beaver clip `Beaver_Whistle` and `Beaver_Point` | Beaver in `art/wildlife` |
| **The Plughole burps** | Eight lost things as single meshes with simple collision: a piano, a fridge, a telephone box, a left boot 3 m long, a bathtub, a garden gnome's fishing rod, a sofa, and a chest covered in seaweed. A round shadow for the ground | Lost things on the lake floor in `art/map-dam`. Use those that are there and add what's missing |

**Desert and dam:** the horn, nest and sandwich are only for the coast, the mirage only for Redwater, so they need one look each.

## 8 · Nine hats for the water tank

Folder `art/tank-hats`, one `.blend` with all nine. The tank is in [`art/water-tank`](../../art/water-tank/README.md).

**The tank:** 26.5 m across, 29.5 m high with its wave. The duck rides the wave on top, and the goggles sit on the tank as a face.

- **Where a hat goes:** worn at an angle on the back half of the upper rim, so the wave, the duck and the eyes stay free. Measure it on the model. If a hat covers the duck, the duck wins.
- **Origin:** at the point where the hat touches the rim. Two empties in the file: `Hat_Up` for the healthy tank, and `Hat_Down`, slipped over one eye, for damage states 1 and 2. In state 3, when the glass bursts, the hat falls to the ground at `Hat_Floor`.
- **Size:** 12 to 16 m wide. It has to be clear from 200 m, because the tank is where you always look.
- **Nine hats:** `SunHat` with a price tag, `IceCreamCone` upside down and melting, `MoonCheese` with a bite, `CowboyHat` far too small, `Cactus` that wears a smaller cactus, `SharkFin` on an elastic band, `HardHat` with a FAILED sticker, `ShowerCap` with ducks, `Crown` a size too big. The crown has to match the one in `art/bosses` that Kelvin wears.
- **One clip for all:** `Hat_Bounce`, when the tank gets hit.
- **Triangles:** up to 5,000, 1,800 and 600 for each. One material and one 2048 picture for all nine. No collision.
- **Nine icons** in the style of `art/icons`, 512 × 512. Hats are things, so they have no eyes.
- **Pictures:** all nine in a row on the tank, each with the healthy and the badly hurt tank, and one from the driver's seat 80 m away.
