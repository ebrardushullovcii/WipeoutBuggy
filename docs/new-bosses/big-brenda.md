# Boss 7 · Big Brenda

**Modelling brief, and what she does in the game.** Last boss of the corn field, Crop Circle County. Part of [the five new bosses](../new-bosses.md). Everything here is a suggestion from agents, and all numbers are first tries.

![Big Brenda](big-brenda.jpg)

*Concept picture made from simple shapes, next to our real models. It shows size, silhouette and colors, not the finish.*

**In one line:** the hen who won first prize at the county fair lays eggs full of surfers, and she can be hypnotized by a straight line.

## The joke

The goose of the corn field wears a rosette that says 2ND PLACE. **This is who came first.** Brenda is as big as a barn and has never lost anything. **Her head stays perfectly still while her body walks on underneath it.** Then the head snaps forward to catch up. On her back sits her husband Keith, a rooster of normal size. He does all the shouting.

It's a real thing that hens stare at a line drawn in front of their beak and forget everything else. And on this map, you draw lines with your car.

## What she does in the game

| | |
|---|---|
| **Kind of fight** | An egg hunt, and drawing lines |
| **Health, speed** | 3,400, 3.4 m/s |
| **Hits** | Tank 48, tower 18 per peck, car 8 per peck |
| **Weak spot** | Her hot pink behind, where the feathers are missing. Hits from behind do 30% more |

**How you beat her.** Drive a straight line of 14 m close in front of her beak, within 12 m of it and at 43 km/h or more. **She stares at the line for 5 seconds, cross-eyed, doesn't move and takes 75% more damage.** Then she needs 14 seconds before it works again. Every line works, in corn, on grass or on snow. Without a car, freezers and heavy hits do the job, only slower.

**Her attacks**

| Attack | You see it coming | What happens |
|---|---|---|
| **Egg** | She sits down and wiggles, 1.5 s. Every 12 s | One egg, 1.8 m tall, rolls up to 16 m into the corn. After 9 s it hatches into 6 small surfers. Drive over it before that, and it's an omelette with a bit of XP. At most five at once |
| **Peck** | Her head goes up and one eye squints, 1.0 s | Three pecks, 0.4 s apart, 7 to 11 m in front of her, each 3 m wide. Drive a curve and all three miss |
| **Flap**, below 66% | Keith crows, 1.2 s. Every 18 s | A gust of 2 s, 26 m long in front of her. It pushes the car away, throws surfers forward and flattens the corn. No damage |

**The three phases:** one egg at a time. Below 66% it's two, and she starts to flap. Below 33% it's three, half of her feathers are gone, she's embarrassed and walks a quarter faster.

**With the corn's trick:** her head always sticks out of the corn, but the eggs don't. You find them by driving, and that flattens the corn, so you make new paths for her surfers while you search. **Drive a circle around her,** and the UFO comes, lifts her half a meter, gives up and drops her: 6% of her health, once per wave. The score card says 10.

**The end:** the farmer's judge walks past with a clipboard and takes her rosette. Brenda gasps and faints backwards in a cloud of feathers. One last egg rolls out. It hatches, and it's Keith with a rosette: 1ST PLACE.

## How she looks

**From 100 m:** a huge white hen with a bright red comb. White against gold corn and a violet sky, with a neck that stretches and snaps.

| | |
|---|---|
| **Size** | 8 m wide, 12 m long, 12.5 m high to the top of the comb. Legs 3.6 m. Keith is 1.6 m |
| **Body** | Warm white `#fff4e0`, big soft feathers in layers like roof tiles, wings folded like hands on hips. Cream shadow color `#e8cfa4` |
| **Head** | Comb and wattles in red `#e0302a`, yellow-orange beak `#ffae1f`, two huge eyes looking to the sides, blue eye shadow, long lashes. Very proud |
| **Clothes** | A blue satin sash `#2459c9` with gold letters: 1ST PLACE. On it a rosette of 1.6 m. Navy rubber boots with gold rims |
| **Keith** | Brown and orange, tail feathers in teal, a small saddle with a megaphone |
| **Behind** | Bare and hot pink `#ff3d8b`, heart-shaped, with three stubborn little feathers |

**Damage steps**

| Step | What changes |
|---|---|
| 0 | Perfect |
| 1 | Bald patches, a plaster on the comb, sash torn at one end, one lash missing |
| 2 | Half bald with a knitted teal vest underneath, one boot gone, comb bent over, Keith holds on to her neck |
| 3 | Rosette gone, bald except for the wings and the tail, crossed eyes |

## What to make

**Bones, about 42:** root, body, neck of four, head, beak, two eyes, two lids, comb, wattles, two wings of three, two legs of three with feet, tail of two, sash end, rosette, Keith with body, head, beak, wings and tail.

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 110 | Head comes up out of the corn, looks left, right, straight at you. Then the rest of her stands up. Keith crows on frame 80 |
| `Walk` | 40, loop | The basic loop, two steps, 4.5 m. **The head stays in one place in the world for 14 frames and snaps ahead in 6,** twice per loop. The game moves her evenly, so the clip has to move the head back against that |
| `Lay` | 75 | Sits by frame 20, wiggles, surprised face on 44. **The egg comes out on frame 46**, stands up again |
| `Peck` | 72 | Warning on frames 1 to 30. **Hits on frames 32, 44 and 56**, 7, 9 and 11 m in front of the origin |
| `Flap` | 100 | Keith crows on 1 to 36. **Wind on frames 37 to 96** |
| `Stare_In` | 14 | Head goes down to the ground, eyes cross |
| `Stare_Loop` | 60, loop | Beak 0.4 m above the line, body behind it in the air, a drop on the beak. Keith shouts at her and nothing happens |
| `Stare_Out` | 20 | Shakes her head, looks around whether anybody saw it |
| `Attack` | 60 | Pecks at the tank. **Hit on frame 32** |
| `Stunned` | 60, loop | Head goes in circles, small chicks fly around it |
| `Lifted` | 90, once | The UFO tries: feet off the ground from 20 to 60, legs run, drops on frame 64 |
| `Wipeout` | 190 | The end from above. **Switch to step 3 on frame 60**, on her back on frame 96. The egg opens on frame 150 |

**Separate models,** named in the game `Brenda_Egg`, `Brenda_Egg_Cracked`, `Brenda_Shell` and `Brenda_Omelette`: an `egg`, once whole and once with cracks, plus half a shell. The code makes it wobble. White with teal and orange flowers, 900 triangles. `omelette`, flat, 3 m, 400. `feather`, 60.

**At the towers**

| Tower | What she does |
|---|---|
| `Souvenir` | Sits down on the globe and tries to hatch it |
| `Wash` | Fluffs up into a perfect ball. Keith holds an umbrella |
| `Refuse` | Turns her head away, then turns it all the way round to look whether you're still offering |
| `Wrestled` | Pushes with both wings, and her head stays perfectly still. Distance 7 m |

**Small jokes for the code, no model needed:** when Norbert, the signpost, points the wrong way, she stares at his arrow for a second. The goose knights bow to her when they run past.

## Sounds

`BrendaArrives` (a very long, very deep cluck), `BrendaStep` (rubber boots), `BrendaLay` (pop), `BrendaPeck`, `BrendaFlap`, `BrendaStare` (everything goes quiet, one long note), `BrendaHurt`, `BrendaBeaten` (a gasp from a whole audience), `KeithCrows` in three versions, `EggWobble`, `EggHatch`, `EggOmelette` (a sizzle).

## Rules for every new boss

**Files.** Everything goes into `art/bosses/big-brenda/`, in one pull request against `next` from a branch of its own. Finished `.blend` under 100 MB and committed once, scripts in `source/`, JPG pictures under 400 KB, and a README like [the first two bosses](../../art/bosses/README.md) with size, bones, clips, frames and honest weak spots. Export a GLB, import it again and compare, but don't commit it. Don't change `data`, other docs or finished models.

**Style.** The finished bosses are the bar: [Party Wave and Tiny](../../art/bosses/README.md), [Captain Gorgeous and Princess](../../art/bosses/REDWATER.md), [King Kelvin](../../art/bosses/surfer-king/README.md). Chunky, toy-like, big eyes with the same teal iris, thick navy and gold hardware. Reuse `art/bosses/source/kit.py`, `anim.py` and `tools.py` instead of writing new helpers. Only our own Blender work, no real brands. Lettering in `art/screens/fonts/BowlbyOne-Regular.ttf`. Clear skin, fur or shell between nose and mouth, and never a light band around a mouth. Silly, no blood, nobody suffers.

**Units.** One unit is one meter, Z is up, the front is −Y, the origin is on the ground in the middle. 30 frames a second, frame 1 is the first. Loops end on a copy of their first frame. Clips play in place, the game does the moving.

**Budget.** One skeleton with at most 45 bones, at most 3 bones per vertex, one material with one 2048 color picture, one 2048 roughness and metal picture and one 2048 normal map. Triangles for one damage step: about 45,000 near, 18,000 from 35 m and 5,500 from 80 m. All three are needed from the start. Scale bones to 0.001 to hide small things.

**Damage steps.** A mesh belongs to a step when that digit is in its name, like `BB_S012_Body_LOD0`. The game shows one step at a time: 0 healthy, 1 below 66%, 2 below 33%, 3 beaten.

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
