# The big enemies' missing moves

> The tower breaker, caught on camera: "Which fists? Oh, these fists."

Moves that the finished characters didn't have yet. They are clips on the skeletons that already exist. No model, name, size or old clip has changed.

| For | What |
|---|---|
| [Speed Trap](../merged-towers/speed-trap) | [Guilty](#guilty) |
| [Muscle Beach and the Big Hunk](../lifeguard-tower) | [Carried off](#the-lifeguard-carries-off-the-crowd-carrier) and [wrestling](#wrestling-the-big-hunk) |
| [Snow Globe](../merged-towers/snow-globe) | [Shaken, trapped, and a souvenir for the bosses](#snow-globe) |
| [Car Wash](../merged-towers/car-wash) | [Scrubbed, bosses too](#car-wash) |
| [Free Samples](../merged-towers/free-samples) | [Licking, stuck by the tongue, and five bosses who say no](#free-samples) |

![Everybody looks guilty on the coast](renders/coast-guilty.jpg)

![Tiny against the Big Hunk, and the crowd carrier leaves](renders/coast-wrestling.jpg)

## Files

| File | Skeletons | Clips |
|---|---|---|
| `guilty.blend` | `tower-breaker`, `crowd-carrier`, `car-hunter`, `kite-surfer`, `small-surfer` | `Caught` and `Guilty` for each one |
| `carry-off.blend` | `muscle`, `crowd-carrier` | 3 for the lifeguard, 4 for the crowd carrier |
| `wrestling.blend` | `board-giant`, `surf-van`, `kite-captain`, `shark-rider`, `surfer-king` | `Wrestled` for each one |
| `snow-globe.blend` | the five enemies and the five bosses | `Shaken` and `Trapped` for the enemies, `Souvenir` for the bosses |
| `car-wash.blend` | the same ten | `Scrubbed` for the enemies, `Wash` for the bosses |
| `free-samples.blend` | the same ten and `SurferTongue` | `Lick`, `LickStuck` and `LickFree` for the enemies with their tongues, `Refuse` for the bosses |
| `moves.json` | | Lengths, important frames, distances, sizes, and where the globe and the foam sit |

In the files each clip carries its character's name in front, like `tower-breaker_Guilty`. The meshes in there are only light previews in one colour, so use just the clips, on the finished characters. `python source/export.py` writes one GLB per skeleton in a few seconds, with the clip names on their own. GLBs aren't in Git.

One unit is one metre, Z is up and the front is −Y. All clips run at 30 frames a second, stay in place and move only bones. Faces that are bones, like jaws and brows, move a little on the bosses, the car hunter and nobody else. The scared, frozen and dizzy faces are a separate job.

## Guilty

![Top: ashamed. Bottom: is he still writing?](renders/guilty.jpg)

Same names, lengths and timing as the surfers' `Surfer_Caught` and `Surfer_Guilty`, so the game can treat everybody the same.

| Clip | Frames | What happens |
|---|---|---|
| `Caught` | 1–21, once | Starts on the first frame of the basic loop, freezes in the flash and sinks into `Guilty` |
| `Guilty` | 1–97, loops | Ashamed, then looks up to see whether anybody's still writing (from about frame 46), then looks away and whistles (from about 74) |

- **Tower breaker:** hides two fists the size of beach balls by tapping them together, and draws in the sand with his toes.
- **Crowd carrier:** all the children vanish into the coat and the sleeves hold it shut. One after the other peeks out, then all at once.
- **Car hunter:** the goose hangs its head with its wings folded in front. The knight hides the pool noodle behind his back.
- **Kite surfer:** hangs there like washing, hands behind his back. The manta's wings droop too.
- **Small surfer:** if he can't see you, you can't see him. He hides behind his board and peeks past it.

**In the game:** start `Caught` at the flash, 0 to 5 frames late for each one, then `Guilty` at a different speed or starting point. Blend back to the basic loop in about 6 frames.

## The lifeguard carries off the crowd carrier

![Grab, lift, run, throw, and nobody saw anything](renders/carry.jpg)

Only the Muscle Beach lifeguard is strong enough. He lifts the whole coat over his head like a barbell.

| Lifeguard | Crowd carrier | Frames | What happens |
|---|---|---:|---|
| `Grab_Carrier` | `Grabbed` | 48 | He turns around to sneak off. Touched on frame 14, on the chest on 23, overhead on 37 |
| `CarryRun_Carrier` | `Carried` | 72 | Loops. Same steps and speed as `CarryRun`, and everybody kicks |
| `Toss_Carrier` | `Tossed` | 96 and 24 | Lets go on frame 24, then dusts off his flippers like in `Toss` |
| | `Flying` | 26 | Loops, one turn head over heels |

The rule is the same as for the surfers: put the crowd carrier's actor **exactly on the lifeguard's**, same position, same turn, scale 1, and start both clips on the same frame. In `Flying` the origin is the middle of the coat, and the game throws him.

- **Before the grab** the crowd carrier stands 2.15 m in front of the lifeguard, face to face. When `Grabbed` starts, his actor jumps onto the lifeguard's, turned by 180°, and the picture stays the same.
- **He lets go at** (−0.10, −1.34, 2.84) in the lifeguard's own space. There `Flying` starts without a jump.

## Wrestling the Big Hunk

![All five bosses](renders/wrestling.jpg)

The Big Hunk keeps his finished `Wrestle` of 126 frames. Each boss has one new clip, `Wrestled`, with 150 frames that follow it frame by frame. The last 24 are for finding his feet again.

| Boss | Stands in front of him at | What he does |
|---|---:|---|
| Tiny | 4.1 m | Sticks his NOPE board into the sand, leans over him and shoves. His back foot keeps slipping |
| The Surf Van | 8.2 m | Spins its wheels at full speed and gets nowhere |
| Captain Quiff | 2.5 m | Is lifted off his comb. Holds the mirror up high where it's safe and pushes his other hand into the Big Hunk's face, while the manta pulls |
| Princess and Joanie | 8.3 m | Her mouth is held shut. Her tail thrashes and Joanie pulls the reins |
| King Kelvin | 9.0 m | Puts the plunger on the Big Hunk's head. Plop, plop, plop |

- **Distance** is from origin to origin. They look at each other, both at scale 1. The Big Hunk doesn't have to grow for this.
- **Start both on the same frame.** He has the grip from frame 18 to 108. That part can repeat for as long as he should hold on. On 116 he pushes the boss away.
- **`Wrestled` starts and ends** on the first frame of the boss's basic loop, so blend into it over about 6 frames.
- **Every damage step** of a boss can play it. Only step 3 of the king looks wrong, because his wave is gone by then. He's beaten at that point anyway.

## Snow Globe

![Everybody in a globe of their own, and Tiny got one stuck on his fist](renders/coast-snow-globe.jpg)

![Five enemies who want out, and five bosses with a souvenir](renders/snow-globe.jpg)

Everything that isn't in the towers' own READMEs is my idea, so it can all be changed.

| Clip | Frames | What happens |
|---|---|---|
| `Shaken` | 1–25, loops | Head over heels. **The origin is the middle of the body**, like in `Surfer_Shaken`, so it can hang on the bones `rider_1` to `rider_10` |
| `Trapped` | 1–61, loops | In a `SurferGlobe` of their own: look left, look right, knock, hop. The origin is on the ground, and they already stand on the globe's floor |
| `Souvenir` | 1–121, loops | Bosses only. They don't fit into a globe, so a small one gets stuck on them |

- **Put `SurferGlobe` and its glass at the enemy's origin** and make it this many times as big: tower breaker 1.4, crowd carrier and car hunter 1.75, kite surfer 2.05, small surfer 0.6.
- **Into the big globe** I'd only let the tower breaker and the small surfer, at their own size and not 1.3 times as big. The others need too much room and get their own globe.
- **Tower breaker:** two fists that break towers. The glass doesn't care.
- **Crowd carrier:** everybody in the coat looks for the way out.
- **Car hunter:** the goose taps on the glass with its beak.
- **Kite surfer:** the manta is folded up like an umbrella, and he stands under it.
- **Small surfer:** leaves his board outside. The clip makes that bone tiny.
- **Tiny** has the globe stuck on his fist, shakes it and knocks on it. His board stands in the sand. **The Surf Van** wears it on its hand and dances. **The captain** wears it on his head: snow around his hair at last, and he looks at himself in the mirror. **Princess** balances it on her nose like a seal, and Joanie claps. **King Kelvin** has a crown and a sceptre, and now he has an orb.

![Head over heels](renders/shaken.jpg)

`moves.json` has the bone, place, turn and size of each boss's globe under `souvenir_globe`. Put it there in the rest pose and let it follow the bone.

## Car Wash

![The brush drives everybody back to the beach](renders/coast-car-wash.jpg)

![Five enemies who get scrubbed, and five bosses who have a wash](renders/car-wash.jpg)

| Clip | Frames | What happens |
|---|---|---|
| `Scrubbed` | 1–33, loops | Same length and rules as `Surfer_Scrubbed`: they face the tank and slide backwards in front of the brush |
| `Wash` | 1–65, loops | Bosses only. They're too heavy for the brush, so they stay where they are and have a wash |

- **`SurferFoam` fits eight of them** in another size. Bone, place and size are in `moves.json` under `foam`. The captain and the king wear none.
- **Tower breaker:** slides on the seat of his trousers and needs both hands for his hair.
- **Crowd carrier:** arms up, like on a slide. In the coat everybody washes himself.
- **Car hunter:** a duck in a bath. The knight does its back with the pool noodle.
- **Kite surfer:** washes his hair while the manta shakes itself dry.
- **Small surfer:** lies on his board, feet first. He loves it.
- **Tiny** scratches his back with the NOPE board. **The Surf Van** bounces, then shakes itself like a wet dog. **The captain** saves his hair: the manta becomes an umbrella. **Princess** gets scrubbed behind the ear by Joanie, and one fin starts to run all by itself. **King Kelvin** sings in the shower, with the plunger as his microphone.

## Free Samples

![Everybody had a lick, only Tiny said no](renders/coast-free-samples.jpg)

![Licking, pulling, pushing](renders/free-samples.jpg)

| Clip | Frames | What happens |
|---|---|---|
| `Lick` | 1–31, loops | A happy lick |
| `LickStuck` | 1–121, loops | Pulls from about frame 12 to 56, snaps back into the ice, pushes from about 70 to 104. Starts in the first pose of `Lick` |
| `LickFree` | 1–26, once | The tongue snaps back. Starts in frame 50 of `LickStuck` and ends on the first frame of the basic loop |
| `Refuse` | 1–90, once | Bosses only. Starts and ends on the first frame of the basic loop |

**The tongue** is the surfers' `SurferTongue` with a clip for each enemy, like `Tongue_LickStuck_car-hunter`. Put it at the same place as the enemy, size 1, and start both on the same frame. The clips give it the right place and thickness.

**How far away they stand**, from their origin to the middle of the ice cream:

| | `SampleCone` | Big Phony |
|---|---:|---:|
| Tower breaker | 2.37 m | 6.42 m |
| Crowd carrier | 2.42 m | 6.75 m |
| Car hunter | 4.03 m | 7.95 m |
| Kite surfer | 1.90 m | 5.82 m |
| Small surfer | 1.58 m | 5.52 m |

- **Tower breaker:** pulls on his own tongue with both hands and one foot. Then he hits the ice, and that doesn't help either.
- **Crowd carrier:** his tongue is almost three metres long by the end. The children watch.
- **Car hunter:** the goose walks backwards with both wings, and the knight pulls on the reins.
- **Kite surfer:** the manta pulls. That's what it's for.
- **Small surfer:** too short for ice cream, so he hangs on the rim of the wafer. Later he puts both feet against it.

![No, thank you](renders/refuse.jpg)

**The bosses don't fall for it.** They walk on, and the first time they come past they play `Refuse`. Tiny holds up his board, because it already says so. The Surf Van's hand wags no-no-no. The captain asks his mirror. Princess turns up her nose. A king doesn't lick, a king is served.

## What the game still needs

1. Import the clips onto the skeletons that are already in the game.
2. **Snow Globe, Car Wash and Free Samples:** let the big enemies play these clips where the surfers play theirs, with the sizes and distances from `moves.json`. How long they're held, how far they're pushed and how much damage they take is up to the game.
3. **Speed Trap:** let these five play `Caught` and `Guilty` instead of whatever they do now.
4. **Muscle Beach:** allow the crowd carrier as something to carry, with the numbers from `moves.json`.
5. **The Big Hunk:** bring boss and lifeguard to the distance from the table before the first frame, face to face.
6. **F1 menu:** one line each for "Everybody guilty now", "Carry off a crowd carrier now", "Wrestle this boss now", "Everybody into a globe now", "Everybody scrubbed now", "Everybody stuck to an ice cream now" and "This boss: souvenir, wash or no, thank you", so the owner can try them right away. The size of each globe and foam hat would be good to have there too.

## Checked

`verify.py` loads every GLB again and passes for all eleven skeletons and the tongue:

- Every clip arrives with its full length, and GLB and .blend match to less than 0.1 mm.
- All loops close, clips that follow each other fit together, and frames 18 to 108 of `Wrestled` can repeat.
- In `Trapped` nobody touches the glass, not even with the feelers and hats of the desert's and the dam's versions, and the tip of every tongue stays on the ice.
- No joint jumps, and feet sink at most 10 cm into the sand, only during a blend.
- The desert's and the dam's versions of the tower breaker, crowd carrier, kite surfer and small surfer have the same skeletons, so the clips fit them too:

![Guilty in the desert and at the dam](renders/versions.jpg)

![In a globe, scrubbed and stuck, in the desert and at the dam](renders/tower-versions.jpg)

## Weak spots

- **Unreal is not tested.**
- **Damaged bosses, desert and dam:** I only looked at one moment of each move, not at the whole clip. The nose of the dam's small surfer's board sticks up in front of his face in `Scrubbed`.
- **The first and last 12 frames with Tiny and the captain are tight.** Tiny's board goes through the Big Hunk and the comb is under his feet. Let the Big Hunk start 2 m further back and slide in until frame 12, and slide back out after frame 126.
- **`Shaken` on the tower's moving bones** was only looked at in one moment. A hand can poke through the glass.
- **The knight** scrubs the goose more in general than in detail, and the noodle drags through the sand.
- **The tower breaker** pushes his whole face into the ice cream when the tongue snaps back.
- **In the snow and in the foam** they still make their normal faces, except for the jaws and brows of the bosses and the goose.
- **On a slope** the feet and the stuck board won't follow the ground.
- **Tiny's hands** stay fists, because his fingers are one piece. The Big Hunk's face disappears in his belly for most of the hold.
- **The lifeguard's flippers** lie against the coat but don't press into it.

## Making it again

With Blender 5.3 as a Python module, from `source`:

```
python save.py                    # the six .blend files and moves.json
python export.py                  # the GLBs
python verify.py                  # all checks
python pictures.py guilty         # or carry, wrestling, snow-globe, car-wash, free-samples
python coast.py guilty            # or wrestling, snow-globe, car-wash, free-samples, on the coast map
python film.py guilty             # or carry, a boss like surf-van, snow-globe, car-wash, free-samples: a short film
```
