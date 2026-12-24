# Boss 9 · Cuckoo Klaus

**Modelling brief, and what he does in the game.** Last boss of the ski valley, Off-Piste. Part of [the five new bosses](../new-bosses.md). Everything here is a suggestion from agents, and all numbers are first tries.

![Cuckoo Klaus](cuckoo-klaus.jpg)

*Concept picture made from simple shapes, next to our real models. It shows size, silhouette and colors, not the finish.*

**In one line:** a cuckoo clock as big as a house walks through the valley on ski boots, and when it strikes, the cuckoo punches.

## The joke

He hung in the lobby of Hotel Igloo and was five minutes early for forty years. Nobody ever thanked him. **He can only move when he ticks.** Tick, one boot. Tock, the other. In between he stands completely still, leaning over. The cuckoo inside has been waiting behind a small door all its life, and it has been working out.

## What he does in the game

| | |
|---|---|
| **Kind of fight** | A clock everybody can read. You know exactly when he hits, and you can stop it |
| **Health, speed** | 3,800, about 2.6 m/s, in steps: 0.4 s moving, 0.6 s still |
| **Hits** | Tank 60, tower 40, car 14 |
| **Weak spot** | The hot pink heart on his pendulum, which swings between his legs |

**How you beat him.** The big hand goes round once in 12 seconds. When it's at the top, he strikes. **Drive between his legs and hit the pendulum in the last 4 seconds before that,** and the strike goes wrong: the cuckoo shoots out at the back, comes round and hits Klaus on the head. **5% of his health, and he's dizzy for 4 seconds with 75% more damage.** Hit it at any other time, and the hand jumps back by 4 seconds. The pendulum can be hit once every 6 seconds. Weapons and towers always hurt him, and freezing him stops the clock too.

**His attacks**

| Attack | You see it coming | What happens |
|---|---|---|
| **Cuckoo** | The hand on his face, 12 s long. Then the little door flies open, 0.7 s | The cuckoo shoots out on a folding arm with a boxing glove, 18 m far, 4 m wide, at the car or the nearest tower. One punch at one o'clock, two at two, three at three, then one again. 0.8 s apart. 14 damage and a toss |
| **Boot** | One boot goes up and stays up, 1.1 s. Only if you stay near his feet | Stamps. 12 damage within 6 m, and snow falls off his roof |
| **Midnight**, below 66% | The numbers glow and he takes a deep breath, 2 s. Every fourth strike | DONG. Towers within 24 m are stunned for 3 s. The big doors open, and ten surfers in lederhosen ride out on the little stage, two by two, dancing |

**The three phases:** at first the hand goes round in 12 seconds. Below 66%, midnight begins. Below 33%, a spring hangs out, and the hand runs unevenly: slow, slow, fast. The strike still comes at the top, so look at him and don't count.

**With the valley's trick:** he can only walk on a tick. **An avalanche fills his case with snow, and the clock stops for 8 seconds.** No step, no strike. Slopes that are ready to slide are worth saving for him.

**The end:** he strikes thirteen. All the springs come out at once, the roof opens like a lid, the case folds up into a neat pile of boards. The cuckoo sits on top with a very small white flag, looks around, and says quietly: cuckoo.

## How he looks

**From 100 m:** a dark wooden chalet on two legs, tall and narrow, with a white clock face and a red roof with snow. The hand is readable from 80 m.

| | |
|---|---|
| **Size** | 8 m wide, 6 m deep, 15.5 m high. Legs 4.5 m with 3.6 m of room between them and 4.2 m of height, so every car fits through |
| **Case** | Dark brown wood `#6b3d22` with carved leaves in green `#3f8f4f` and small white flowers. Corner posts in cream and gold |
| **Roof** | Red shingles `#d8362c` with a thick cap of snow and icicles as a fringe. A chimney that puffs on every tick |
| **Clock face** | White, 4.4 m across, thick navy Roman numbers, gold rim. **It is his face:** two big eyes with teal irises above the middle, heavy carved eyebrows, a mouth on hinges below. Two navy hands with gold tips, and the big one is as long as his face |
| **Cuckoo** | Small teal bird `#17a398` with orange beak, headband, tiny and very muscular. Folding arm in brass. Red boxing glove |
| **Weights** | Two fir cones on chains hang at his sides as arms. He swings them |
| **Legs** | Wool socks in red and white stripes, huge yellow ski boots `#ffc21f` with navy buckles |
| **Pendulum** | Brass rod, and a heart of 1.8 m in hot pink `#ff3d8b`, 2.4 m above the ground at its lowest |

**Damage steps**

| Step | What changes |
|---|---|
| 0 | Perfect |
| 1 | Number VII missing, a crack in the face, plaster on the roof, one sock down |
| 2 | A spring hangs out, the roof sits crooked, one eyebrow gone, boards nailed over a hole |
| 3 | A pile of boards with the face on top, the cuckoo with its flag |

## What to make

**Bones, about 40:** root, case, roof, two eyes, two lids, two brows, jaw, small door, folding arm of four, glove, cuckoo with head and wings, two big doors, stage, two chains of two with cones, two legs of three, pendulum, three springs, chimney.

**The two hands are two loose models,** `Klaus_Hand_Big` and `Klaus_Hand_Small`. They point up, and 0 is the middle of the face. The code hangs them on his face and turns them, because they show the real time to the next strike. So don't put any hands on the body, except on the beaten one, and write down where the middle of the face is, measured from `Point_Hat`.

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 120 | Stands with his back to you like a chalet. An alarm rings, he turns round, yawns, stamps the snow off |
| `Tick` | 60, loop | The basic loop, two steps, 5.2 m. **He moves on frames 1 to 12 and 31 to 42 and stands still otherwise,** leaning to one side. The pendulum swings the opposite way |
| `Door` | 21 | The small door flies open, the cuckoo warms up |
| `Cuckoo` | 24, repeats | One punch. **Fully out on frame 7**, 18 m in front of the door, back in on 20 |
| `Door_Shut` | 15 | |
| `Backfire` | 60 | The cuckoo leaves at the back and **hits his head on frame 34** |
| `Boot` | 54 | Warning on frames 1 to 32. **Hit on frame 34** |
| `Midnight` | 150 | Breath on 1 to 60. **DONG on frame 62.** Doors open on 75, the stage turns until 140 |
| `Attack` | 60 | Headbutts the tank with his roof. **Hit on frame 32** |
| `Stopped` | 60, loop | Full of snow. Only the eyes move. He whistles |
| `Stunned` | 60, loop | Both eyes go round like clock hands |
| `Wipeout` | 200 | The end from above. **Switch to step 3 on frame 96.** The flag comes up on 140, "cuckoo" on 172 |

**Separate models,** besides the hands: `Klaus_Spring` (200 triangles) and `Klaus_Number_Seven` (150). They fall off him at the damage steps. The dancers are normal surfers of the ski valley.

**At the towers**

| Tower | What he does |
|---|---|
| `Souvenir` | The cuckoo holds the globe and gives it a push: snow! Klaus wants to see too and can't look down that far |
| `Wash` | Opens every door and lets it run through. The cuckoo has a shower cap |
| `Refuse` | Points at his own face: it isn't time for that |
| `Wrestled` | Pushes only on every tick. The Big Hunk leans in, nothing happens, tick, he slides a meter. Distance 6 m |

**Small jokes for the code, no model needed:** he and the Lullaby Singer can't stand each other. Every strike wakes the towers she put to sleep. Grandpa's Nap: if Klaus strikes beside him, Grandpa wakes up at once.

## Sounds

`KlausArrives` (an alarm clock and a yodel), `KlausTick` and `KlausTock` (deep wood, heard from far away, louder in the last 4 s), `KlausDoor`, `KlausCuckoo` in three pitches for one, two and three o'clock, `KlausPunch`, `KlausBackfire`, `KlausPendulum` (a gong that chokes), `KlausBoot`, `KlausMidnight` (DONG), `KlausStopped`, `KlausHurt`, `KlausBeaten` (all springs, a pause, one small cuckoo).

## Rules for every new boss

**Files.** Everything goes into `art/bosses/cuckoo-klaus/`, in one pull request against `next` from a branch of its own. Finished `.blend` under 100 MB and committed once, scripts in `source/`, JPG pictures under 400 KB, and a README like [the first two bosses](../../art/bosses/README.md) with size, bones, clips, frames and honest weak spots. Export a GLB, import it again and compare, but don't commit it. Don't change `data`, other docs or finished models.

**Style.** The finished bosses are the bar: [Party Wave and Tiny](../../art/bosses/README.md), [Captain Gorgeous and Princess](../../art/bosses/REDWATER.md), [King Kelvin](../../art/bosses/surfer-king/README.md). Chunky, toy-like, big eyes with the same teal iris, thick navy and gold hardware. Reuse `art/bosses/source/kit.py`, `anim.py` and `tools.py` instead of writing new helpers. Only our own Blender work, no real brands. Lettering in `art/screens/fonts/BowlbyOne-Regular.ttf`. Clear skin, fur or shell between nose and mouth, and never a light band around a mouth. Silly, no blood, nobody suffers.

**Units.** One unit is one meter, Z is up, the front is −Y, the origin is on the ground in the middle. 30 frames a second, frame 1 is the first. Loops end on a copy of their first frame. Clips play in place, the game does the moving.

**Budget.** One skeleton with at most 45 bones, at most 3 bones per vertex, one material with one 2048 color picture, one 2048 roughness and metal picture and one 2048 normal map. Triangles for one damage step: about 45,000 near, 18,000 from 35 m and 5,500 from 80 m. All three are needed from the start. Scale bones to 0.001 to hide small things.

**Damage steps.** A mesh belongs to a step when that digit is in its name, like `CK_S012_Body_LOD0`. The game shows one step at a time: 0 healthy, 1 below 66%, 2 below 33%, 3 beaten.

**Hot pink means weak.** Every boss shows his weak spot in the same hot pink, `#ff3d8b`. Use that color nowhere else on him.

**Points for the game.** Four empties, each parented to a bone: `Point_Hat` (where a hat sits), `Point_Foam` (foam from the car wash), `Point_Globe` (the small snow globe) and `Point_Shirt` (chest). Write their bones and positions into the README.

**Clips every boss needs for the towers**, with the same names and lengths as in [big enemy moves](../../art/big-enemy-moves/README.md), so the code works unchanged. All of them start and end on the first frame of the basic loop:

| Clip | Frames | When |
|---|---|---|
| `Souvenir` | 121, loop | Snow Globe: a small globe is stuck on him |
| `Wash` | 65, loop | Car Wash: he is too heavy for the brush, so he has a wash |
| `Refuse` | 90, once | Free Samples: he says no to ice cream |
| `Wrestled` | 150, once | Whistler's Big Hunk. The grip holds from frame 18 to 108 and that part must be able to repeat. On 116 he is pushed away |

**Pictures.** One on the map or on a plain ground in the map's colors, next to the buggy, a surfer and Tiny. Then sharp close-ups of the face, the weak spot, each damage step and the ending, on a plain background. Look at each one closely and improve it before you send it.

**Order of work.** Shape and face first, then one picture for feedback, then clips, then damage steps. If time runs out, `Souvenir`, `Wash`, `Refuse` and `Wrestled` come last. The code plays `Stunned` for a clip that's missing.
