# The big enemies' missing moves

> The tower breaker, caught on camera: "Which fists? Oh, these fists."

Three moves that the finished characters didn't have yet: guilty for [Speed Trap](../merged-towers/speed-trap), being carried off by a [Muscle Beach lifeguard](../lifeguard-tower), and wrestling the Big Hunk. They are clips on the skeletons that already exist. No model, name, size or old clip has changed.

![Everybody looks guilty on the coast](renders/coast-guilty.jpg)

![Tiny against the Big Hunk, and the crowd carrier leaves](renders/coast-wrestling.jpg)

## Files

| File | Skeletons | Clips |
|---|---|---|
| `guilty.blend` | `tower-breaker`, `crowd-carrier`, `car-hunter`, `kite-surfer`, `small-surfer` | `Caught` and `Guilty` for each one |
| `carry-off.blend` | `muscle`, `crowd-carrier` | 3 for the lifeguard, 4 for the crowd carrier |
| `wrestling.blend` | `board-giant`, `surf-van`, `kite-captain`, `shark-rider`, `surfer-king` | `Wrestled` for each one |
| `moves.json` | | Lengths, important frames, distances and the point where he lets go |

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

## What the game still needs

1. Import the clips onto the skeletons that are already in the game.
2. **Speed Trap:** let these five play `Caught` and `Guilty` instead of whatever they do now.
3. **Muscle Beach:** allow the crowd carrier as something to carry, with the numbers from `moves.json`.
4. **The Big Hunk:** bring boss and lifeguard to the distance from the table before the first frame, face to face.
5. **F1 menu:** one line each for "Everybody guilty now", "Carry off a crowd carrier now" and "Wrestle this boss now", so the owner can try them right away.

## Checked

`verify.py` loads every GLB again and passes for all eleven skeletons:

- Every clip arrives with its full length, and GLB and .blend match to less than 0.1 mm.
- All loops close, clips that follow each other fit together, and frames 18 to 108 of `Wrestled` can repeat.
- No joint jumps, and feet sink at most 10 cm into the sand, only during a blend.
- The desert's and the dam's versions of the tower breaker, crowd carrier, kite surfer and small surfer have the same skeletons, so the clips fit them too:

![Guilty in the desert and at the dam](renders/versions.jpg)

## Weak spots

- **Unreal is not tested.**
- **Damaged bosses, desert and dam:** I only looked at one moment for each of them, not at the whole clip.
- **The first and last 12 frames with Tiny and the captain are tight.** Tiny's board goes through the Big Hunk and the comb is under his feet. Let the Big Hunk start 2 m further back and slide in until frame 12, and slide back out after frame 126.
- **On a slope** the feet and the stuck board won't follow the ground.
- **Tiny's hands** stay fists, because his fingers are one piece. The Big Hunk's face disappears in his belly for most of the hold.
- **The lifeguard's flippers** lie against the coat but don't press into it.

## Making it again

With Blender 5.3 as a Python module, from `source`:

```
python save.py                    # the three .blend files and moves.json
python export.py                  # the GLBs
python verify.py                  # all checks
python pictures.py guilty         # or carry, wrestling
python coast.py guilty            # or wrestling, on the coast map
python film.py guilty             # or carry, or a boss like surf-van: a short film
```
