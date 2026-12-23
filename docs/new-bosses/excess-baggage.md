# Boss 8 · Excess Baggage

**Modelling brief, and what it does in the game.** Last boss of the airport, Lost Luggage International. Part of [the five new bosses](../new-bosses.md). Everything here is a suggestion from agents, and all numbers are first tries.

![Excess Baggage](excess-baggage.jpg)

*Concept picture made from simple shapes, next to our real models. It shows size, silhouette and colors, not the finish.*

**In one line:** a giant suitcase that nobody picked up for nine years. Inside it is an angrier one. Inside that is the angriest of all, and it's tiny.

## The joke

It has gone round on the carousel for nine years, and nobody ever came. Now it collects others so it isn't alone: it packs your towers. **The big one walks like a wardrobe that two people are moving,** corner by corner, always about to fall over. The middle one spins on four wheels that all want to go somewhere else. **The small one has no wheels and legs like a chihuahua,** and it's furious.

## What it does in the game

| | |
|---|---|
| **Kind of fight** | Three bosses in one health bar. Slow and huge, then quick, then tiny and very fast |
| **Health** | 3,600 together: the big one has 50%, the middle one 32%, the small one 18% |
| **Speed** | 2.4, then 4.2, then 10 m/s. Your car is always faster |
| **Hits** | Tank 55, then 35, then 14. Tower 50, then 25, then 0 |
| **Weak spot** | The hot pink lining. It shows whenever a lid is open. The small one is hot pink all over |

**How you beat it.** Strong weapons and towers open the big one. But **the small one runs in zigzags and dodges towers' slow shots,** so in the end you hunt it with the car. Every ram takes a third of what the small one had at the start. A team of towers alone can do it, too, it just takes longer.

**The attacks**

| Attack | Who | You see it coming | What happens |
|---|---|---|---|
| **Check-in** | Big, middle | The lid opens and a suitcase climbs onto the edge, 1.4 s. Every 14 s | It flies to a tower within 60 m and snaps shut around it. **The tower is packed and doesn't work for 15 s.** Bump the case with your car, and it's free at once. At most two at a time |
| **Timber** | Big | It leans back, then farther back, 1.4 s | Falls flat on its face, 13 m long, 9 m wide. 22 damage and a toss, 50 to a tower. Then it lies there for 3 s with its back open: **50% more damage** |
| **Laundry** | Middle | Spins once and opens, 0.9 s. Every 9 s | Ten balls of socks in a fan. 3 damage each, and each one sticks to the car and makes it 4% slower for 5 s |
| **Bite** | Small | It growls and shakes, 0.6 s | 5 damage. It hangs on your bumper until you drift or jump |

**The change between them:** the big one bursts open like a stage curtain, and the next one jumps out over the car, 1.5 s. Nothing can hurt it during that jump. The empty shell stays as a ramp until the next wave.

**With the airport's trick:** it's luggage, so **it always gets on a belt and stands still there.** On a belt that runs forward it's twice as fast, and that's dangerous. Hit the red button, and the big one rides back to baggage claim, looking straight ahead, for the whole 10 seconds. The middle one notices after 4 seconds. The small one runs against the belt and stays in one place, which makes it easy to hit.

**The end:** the small one flips its lid open one last time. Inside is a photo of a family on a beach. An old lady walks up, looks at the tag, says "There you are!", clips on a leash, and it trots off beside her, wagging its handle.

## How it looks

**From 100 m:** a leather suitcase as tall as a tower, with eyes under its lid, teeth made of zipper, and straps for arms. It's the only square boss.

| | Big | Middle | Small |
|---|---|---|---|
| **Size, W × D × H** | 9.5 × 5 × 12 m, 14.5 with the handle | 6 × 3.4 × 7.5 m | 2.6 × 1.6 × 2.4 m |
| **What it is** | An old trunk in cognac leather `#a8602c` with brass corners and two navy straps | A hard shell in sky blue `#46b4e6` with ribs and a dent | A vanity case, hot pink `#ff3d8b` with white dots |
| **Face** | Tired eyes in the gap under the lid, brass locks as heavy eyebrows, zipper teeth | Eyes wide open, crooked grin, tongue is a striped tie | Two huge eyes, underbite, one tooth |
| **Arms and legs** | Straps with buckles as fists. It walks on its two lower corners | Four wheels on swivels, a pull handle that whips | Four thin legs, handle as a tail |
| **Written on it** | Stickers of our maps: coast, Redwater, the dam, the ship, the corn. A tag: HEAVY | FRAGILE, upside down | A tag: BITES |

Inside each lid, hot pink quilted lining, socks and shirts hanging out. No real airline or brand anywhere.

**Damage steps are the three cases.** Step 0 is the big one, step 1 the middle one, step 2 the small one. Step 3 is the small one with its lid open and its tongue out. Inside each step, add plasters and torn corners as separate small meshes named `EB_D1_...`, which the game shows at half of that case's health.

## What to make

**One skeleton for all three, about 42 bones,** so the game keeps it as one enemy. Root, then a set for each case: body, lid, two eyes, two lids, jaw. Big: two arms of three, handle. Middle: four wheels, handle of two, tie. Small: four legs of two, tail. Hide the sets that aren't used by scaling them to 0.001.

| Clip | Frames | Who | What happens |
|---|---:|---|---|
| `Entrance` | 110 | Big | Falls onto the ground from the baggage hall, lies there, opens one eye, stands up corner by corner |
| `Walk` | 48, loop | Big | Corner, corner, 3.6 m per loop, always nearly falling |
| `Belt` | 48, loop | Big | Stands still, looks ahead, arms at the sides |
| `Check_In` | 72 | Big | **The case flies on frame 42** |
| `Timber` | 60 | Big | Warning on 1 to 42. **Hit on frame 44** |
| `Timber_Loop`, `Timber_Up` | 45 loop, 45 | Big | Face down with the back open, socks everywhere |
| `Burst_1` | 60 | Big to middle | **Switch to step 1 on frame 24** |
| `Mid_Roll` | 24, loop | Middle | Wheels wobble in four directions |
| `Mid_Check_In` | 50 | Middle | **The case flies on frame 34** |
| `Mid_Laundry` | 54 | Middle | **Socks leave on frame 28** |
| `Burst_2` | 60 | Middle to small | **Switch to step 2 on frame 24** |
| `Small_Run` | 14, loop | Small | A chihuahua at full speed, lid flaps |
| `Small_Bite` | 30 | Small | **Hit on frame 19** |
| `Small_Hang` | 20, loop | Small | Hangs on the bumper by its teeth |
| `Attack`, `Mid_Attack`, `Small_Attack` | 60, 48, 24 | Each | At the tank. **Hits on 36, 28 and 14** |
| `Stunned`, `Mid_Stunned`, `Small_Stunned` | 60, loop | Each | Dizzy |
| `Wipeout` | 170 | Small | The end from above. **Switch to step 3 on frame 30.** The old lady comes from the right on 80 and leaves with it from 125 |

`Souvenir`, `Wash`, `Refuse` and `Wrestled` are only needed for the big and the middle one, the middle ones with `Mid_` in front. If time is short, only the big one.

**Separate models,** named in the game `Baggage_Case`, `Baggage_Flying`, `Baggage_Sock`, `Baggage_Shell_Big` and `Baggage_Shell_Middle`: `packed-tower` (a suitcase that fits around a tower base of 8 × 8 × 14 m, teal with a yellow strap, clips `Snap` 18 and `Pop` 24, 3,000 triangles), `flying-case` (1.6 m, 500), `sock-ball` (0.5 m, 200), `empty-shell` (the open big case as a ramp of 25°, 2,500), `granny` (a static old lady with three clips is enough, or one of our passengers).

**At the towers**

| Tower | What it does |
|---|---|
| `Souvenir` | Puts the globe into its lid, closes it, looks innocent |
| `Wash` | Opens the lid and does its laundry |
| `Refuse` | Lifts the tag: NO LIQUIDS |
| `Wrestled` | The Big Hunk tries to lift it by the handle, like everybody at check-in. HEAVY. Distance 6.5 m |

**Small jokes for the code, no model needed:** the Speed Trap weighs it instead: 9,999 KG. Sublet, the hotel tower, offers it a luggage rack.

## Sounds

`BaggageArrives` (a chime, a voice without words, a thud), `BaggageStep` (wood on stone), `BaggageLid`, `BaggagePack` (zip, click), `BaggageUnpack`, `BaggageTimber`, `BaggageBurst`, `BaggageWheels` (a loop), `BaggageSocks`, `BaggageYap` in three versions, `BaggageHurt`, `BaggageBeaten` ("Aww").

## Rules for every new boss

**Files.** Everything goes into `art/bosses/excess-baggage/`, in one pull request against `next` from a branch of its own. Finished `.blend` under 100 MB and committed once, scripts in `source/`, JPG pictures under 400 KB, and a README like [the first two bosses](../../art/bosses/README.md) with size, bones, clips, frames and honest weak spots. Export a GLB, import it again and compare, but don't commit it. Don't change `data`, other docs or finished models.

**Style.** The finished bosses are the bar: [Party Wave and Tiny](../../art/bosses/README.md), [Captain Gorgeous and Princess](../../art/bosses/REDWATER.md), [King Kelvin](../../art/bosses/surfer-king/README.md). Chunky, toy-like, big eyes with the same teal iris, thick navy and gold hardware. Reuse `art/bosses/source/kit.py`, `anim.py` and `tools.py` instead of writing new helpers. Only our own Blender work, no real brands. Lettering in `art/screens/fonts/BowlbyOne-Regular.ttf`. Clear skin, fur or shell between nose and mouth, and never a light band around a mouth. Silly, no blood, nobody suffers.

**Units.** One unit is one meter, Z is up, the front is −Y, the origin is on the ground in the middle. 30 frames a second, frame 1 is the first. Loops end on a copy of their first frame. Clips play in place, the game does the moving.

**Budget.** One skeleton with at most 45 bones, at most 3 bones per vertex, one material with one 2048 color picture, one 2048 roughness and metal picture and one 2048 normal map. Triangles for one damage step: about 45,000 near, 18,000 from 35 m and 5,500 from 80 m. All three are needed from the start. Scale bones to 0.001 to hide small things.

**Damage steps.** A mesh belongs to a step when that digit is in its name, like `EB_S012_Body_LOD0`. The game shows one step at a time: 0 healthy, 1 below 66%, 2 below 33%, 3 beaten.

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
