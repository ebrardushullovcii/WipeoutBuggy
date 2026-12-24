# Boss 6 · Lord Thermidor

**Modelling brief, and what he does in the game.** Last boss of the ship, UNSINKABLE 7. Part of [the five new bosses](../new-bosses.md). Everything here is a suggestion from agents, and all numbers are first tries.

![Lord Thermidor](lord-thermidor.jpg)

*Concept picture made from simple shapes, next to our real models. It shows size, silhouette and colors, not the finish.*

**In one line:** the biggest lobster from the restaurant's tank rolls out on a silver serving trolley, because your water tank would make a lovely home.

## The joke

He was the catch of the day in 1987. Nobody dared to order him, so he grew, and now he thinks he's a guest. He wears a bow tie and a monocle, rings for service and never walks a step. **The trolley has one bad wheel.** Whenever the deck leans, he rolls away sideways, in the wrong direction, with an unmoved face, and his ten tiny legs paddle in the air.

## What he does in the game

| | |
|---|---|
| **Kind of fight** | Billiards. You bump him, and he's the ball |
| **Health, speed** | 3,000, 3.2 m/s |
| **Hits** | Tank 45, tower 45, car 16, once every 2.5 s |
| **Armor** | On his wheels he takes half of all damage, from every side |
| **Weak spot** | His hot pink belly. It only shows when he has tipped over |

**How you beat him.** Ram him from the side at 36 km/h or more, and the trolley rolls 18 m away from you. If he rolls into a tower, a wall or anything else solid, **he tips over for 6 seconds and takes double damage.** Then he can't tip again for 12 seconds. Towers do it without you: a water cannon or a fan rolls him 6 m, every 10 seconds at most. While he rolls, he flattens his own surfers.

**His attacks**

| Attack | You see it coming | What happens |
|---|---|---|
| **Snip** | One claw goes up and clacks twice, 1.3 s | It snaps shut 10 m in front of him, 5 m wide. 16 damage and a toss. 45 to a tower |
| **Butter** | He tips the gravy boat, 1.2 s. Every 15 s | A golden puddle, 10 m wide, for 10 s. Cars slide on it, surfers slide forward on it. He rolls twice as far on it, so it helps you too |
| **Room service**, below 66% | He rings the bell three times, 1.5 s. Every 22 s | Six waiters run to him with trays. Each one who arrives heals him by 1%, but never back over the two thirds or the third he is already below. Stop them |

**The three phases:** first there are blue rubber bands on both claws, so a snip is only a bonk. Below 66%, the left one snaps off and he starts to ring for waiters. Below 33%, both are gone, he snips twice in a row, and the trolley has lost a wheel, so every bump rolls him half as far again.

**With the ship's trick:** every time the deck leans, he rolls to the low side by himself, about 14 m. Watch the horizon, and you know where he'll go. During the Ice Cube's 12 degree lean he rolls 28 m. On maps that don't lean, only bumps move him.

**The end:** the trolley rolls off backwards, he sails through the air, lands in his own silver platter, and the big silver lid falls on him. Ding. The lid lifts a little. The platter is full of water. He finally has a tank of his own, and he's delighted.

## How he looks

**From 100 m:** two enormous red claws, held up like a boxer, over a shining silver table. No other boss is red all over, and none is wider than tall.

| | |
|---|---|
| **Size** | 12 m wide across the claws, 13 m long with the tail, 11.5 m high to the tips of his feelers. The trolley alone is 6 × 9 × 3.2 m |
| **Body** | Lobster red `#e2321f` with darker plates `#a81d17` and cream freckles. Upright chest, tail with a fan hanging over the back of the trolley, folded like a napkin |
| **Claws** | Each about 4 m long and 3 m high, the left one bigger. Blue rubber bands `#2f7fe0` around them, 0.6 m wide |
| **Face** | Two big eyes on short stalks, half closed. A gold monocle on the right one with a chain. Long curled feelers, waxed like a moustache |
| **Clothes** | White shirt front, black bow tie, a napkin over one arm |
| **Trolley** | Silver `#cfd6de` with gold edges, white tablecloth with a scalloped rim, four fat navy wheels. The front left wheel wobbles. On top: a silver platter with a lid, a gravy boat, a brass bell, half a lemon |
| **Card on the front** | CATCH OF THE DAY, crossed out. Under it, in handwriting: GUEST |
| **Belly** | Hot pink `#ff3d8b`, with a white pattern like a sofa. Hidden as long as he's upright |

**Damage steps**

| Step | What changes |
|---|---|
| 0 | Perfect |
| 1 | Left rubber band gone, monocle cracked, tablecloth torn, plaster on one claw |
| 2 | Both bands gone, bow tie hangs down, one wheel missing with the axle on the ground, a feeler bent |
| 3 | Shirt front gone, claws hang down, dizzy eyes, lid on his head |

## What to make

**Bones, about 38:** root, trolley, four wheels, chest, head, two eye stalks, two lids, two feelers of three, two arms of three, two claws with a moving half each, tail of three and its fan, ten little legs as four groups, platter lid, bell, gravy boat, monocle.

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 110 | The lid sits on the trolley. It lifts, he rises out of it, puts in the monocle, looks at the tank, rings once |
| `Roll` | 48, loop | The basic loop, driving forward. The wheel wobbles, his legs paddle, his face doesn't move |
| `Slide_L`, `Slide_R` | 24, loop | Rolls sideways, leaning against it. Feelers and napkin blow the other way |
| `Snip` | 72 | Warning on frames 1 to 38: up, clack on 14, clack on 26. **Hit on frame 40** |
| `Butter` | 60 | Tips the gravy boat. **The butter lands on frame 36** |
| `Ring` | 60 | Rings on 12, 24 and 36. **The waiters come on frame 45** |
| `Tip` | 30 | Trolley hits something and falls over. **On his back on frame 18** |
| `Belly_Loop` | 48, loop | On his back, belly up, legs paddle fast, tries to reach his monocle |
| `Tip_Up` | 36 | Swings himself up again, straightens the bow tie |
| `Attack` | 60 | Knocks on the tank with one claw, politely, then hard. **Hit on frame 34** |
| `Stunned` | 60, loop | Upright, spiral eyes, feelers droop |
| `Wipeout` | 180 | The end from above. **Switch to step 3 on frame 70**, when the lid falls. It lifts on frame 140 |

**Separate models,** named in the game `Thermidor_Butter`, `Thermidor_Band`, and `Thermidor_Tray` and `Thermidor_BowTie` for the waiters: `butter` (a flat golden puddle, 10 m, 600 triangles), `waiter-tray` (a small tray with a lid that a normal surfer holds, 500), `rubber-band` (snapped, to fly away, 200).

**At the towers**

| Tower | What he does |
|---|---|
| `Souvenir` | The globe is stuck on one claw. He looks into it: a lobster in a tank. He's touched |
| `Wash` | Scrubs his back with the napkin, then dries the monocle |
| `Refuse` | Looks at the ice cream through the monocle and sends it back to the kitchen |
| `Wrestled` | Both claws in The Big Hunk's hands. The trolley rolls backwards all the time. Distance 7.5 m |

**Small jokes for the code, no model needed:** the Speed Trap gives him a parking ticket, and he signs for it as if it were a bill. Tank Topps can't get a shirt over the claws.

## Sounds

`ThermidorArrives` (a lid lifts, an orchestra tunes), `ThermidorBell`, `ThermidorSqueak` (the wheel, a loop), `ThermidorClack`, `ThermidorSnip`, `ThermidorButter`, `ThermidorTip` (a tray of cutlery falls down the stairs), `ThermidorHurt` ("I shall write to the captain!" as a mumble without words), `ThermidorBeaten` (the lid: ding).

## Rules for every new boss

**Files.** Everything goes into `art/bosses/lord-thermidor/`, in one pull request against `next` from a branch of its own. Finished `.blend` under 100 MB and committed once, scripts in `source/`, JPG pictures under 400 KB, and a README like [the first two bosses](../../art/bosses/README.md) with size, bones, clips, frames and honest weak spots. Export a GLB, import it again and compare, but don't commit it. Don't change `data`, other docs or finished models.

**Style.** The finished bosses are the bar: [Party Wave and Tiny](../../art/bosses/README.md), [Captain Gorgeous and Princess](../../art/bosses/REDWATER.md), [King Kelvin](../../art/bosses/surfer-king/README.md). Chunky, toy-like, big eyes with the same teal iris, thick navy and gold hardware. Reuse `art/bosses/source/kit.py`, `anim.py` and `tools.py` instead of writing new helpers. Only our own Blender work, no real brands. Lettering in `art/screens/fonts/BowlbyOne-Regular.ttf`. Clear skin, fur or shell between nose and mouth, and never a light band around a mouth. Silly, no blood, nobody suffers.

**Units.** One unit is one meter, Z is up, the front is −Y, the origin is on the ground in the middle. 30 frames a second, frame 1 is the first. Loops end on a copy of their first frame. Clips play in place, the game does the moving.

**Budget.** One skeleton with at most 45 bones, at most 3 bones per vertex, one material with one 2048 color picture, one 2048 roughness and metal picture and one 2048 normal map. Triangles for one damage step: about 45,000 near, 18,000 from 35 m and 5,500 from 80 m. All three are needed from the start. Scale bones to 0.001 to hide small things.

**Damage steps.** A mesh belongs to a step when that digit is in its name, like `LT_S012_Body_LOD0`. The game shows one step at a time: 0 healthy, 1 below 66%, 2 below 33%, 3 beaten.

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
