# Merged towers in the game

The code for all twelve merged towers, and how to switch it on. How they look and move is in [art/merged-towers](../art/merged-towers), their numbers are in [merged_towers.csv](../data/merged_towers.csv) and [merged_looks.csv](../data/merged_looks.csv).

**Nothing here has been compiled or played yet.** It was written on a machine without Unreal. The new files were checked with Clang against the project's real headers and hand-written stand-ins for the engine, so typing errors and wrong calls into our own code are unlikely, but engine calls, materials, speed and how it feels are all untested. The model export and the movement bake did run, for all twelve.

## Switch it on

1. **Apply the hook-in.** It changes four files by a few lines each. Without it the game stays as it is.
   ```
   git -c core.autocrlf=false apply --3way --ignore-whitespace docs/merged-towers/hook-in.patch
   ```
2. **Import the models:** `Game\Tools\Import-Merged.ps1`. `Import-Art.ps1` has to have run once before.
3. **Import the sounds:** `Game\Tools\Import-Art.ps1 -Only screens`. The sounds of nine towers came to `main` later than the `towers` branch, so merge `main` first. A missing sound is just silent.
4. **Build, press F1 and open the page Merged towers.**
5. **After testing one, set `Ready` to `True`** for it in `merged_towers.csv`. Only then does the build screen offer it. Both of its towers have to be ready too.

Without step 2 a merged tower still works: the two towers stay as they are, and only the new power is added.

### What the hook-in changes

If the patch doesn't fit anymore, these are the places, with the line numbers of 23 December on `towers`:

| File | Where | What |
|---|---|---|
| `GameData.cpp` | Line 89, the list of tables | Adds `merged_towers` and `merged_looks` |
| `GameData.cpp` | Line 149, before the `return` of `Load()` | `MergedTowers::AddTo(Files["merged_towers"], Towers);` |
| `TowerAct.cpp` | Lines 6 and 11 | Declares `MakeMerged`, and `FTowerAct::For()` ends with it |
| `RoundScreens.cpp` | Lines 310, 371 and 754 | Leaves the merged tower out of the map pins, the counts and the tags. Its two halves have their own |
| `RoundScreens.cpp` | Line 1015, in `Choice()` | A finished tower shows the merge and its price instead of "You have this one" |
| `SoundBoard.cpp` | After line 38, the Kicker block | The sounds of all twelve |
| `SoundBoard.cpp` | Line 122, `Quiet` | The music steps back when two towers merge |

### Together with the other new code

- **The new towers** (Gurgle, Glare, Whistler, Max Volume) also add lines to `FTowerAct::For()` and the list of sounds. Keep both. `MakeMerged` belongs at the end.
- **Selling and moving towers in endless mode:** after a merge, call `AEndless::Of(this)->AddWorth(Tower, Xp)`, as its guide says. Selling or moving one half splits the merged tower, so either sell all of it or leave merged towers out.

## How it works

- **The two towers stay in the round.** They keep shooting, earning XP and upgrading, because a merged tower keeps everything both towers had. They're only hidden, and stand where the model has them.
- **The merged tower is a third tower** at the end of the list, with a character of its own like Kicker. It only adds the new power.
- **They share their health.** One knocked out means all are, and repairing one repairs all.
- **If one of the two disappears, the merge splits.** The other one shows up again.
- **Everyone is hit equally hard.** Only the first ten get the full show, such as a snowman, a cone or a ride. The number is in the F1 menu.

| File | What's in it |
|---|---|
| `MergedTowers` | Merging, splitting, price, attacks, damage, rides and luring. Shared by all |
| `MergedArt` | Draws the models. All of them are plain meshes that one picture of movements bends on the graphics card |
| `MergedShows.cpp` | Slushie Machine, Frankenfridge, Eel of Fortune, Bad Hair Day |
| `MergedCrowds.cpp` | The other eight |
| `MergedPage.cpp` | The F1 page |
| `Import-Merged.ps1` | Runs `export_merged.py` in Blender, `bake_merged.py` in Python and `build_merged.py` in Unreal |

### Add another one

Max Volume brings two more, see [max-volume.md](max-volume.md).

1. Put its model in `art/merged-towers` with the clips `Idle`, `Attack` and `KnockedOut`, like the others.
2. Add a row to `merged_towers.csv` and one to `merged_looks.csv`.
3. Add its sounds to `SoundBoard.cpp`. Their names start with `Sound` from `merged_looks.csv`: `SlushieAttack`, `SlushieKnocked`, `SlushieCaught`.

That's enough for a tower that hits, holds, pushes, wets or lures. If it should do something nobody else does, give it a small class in `MergedShows.cpp` or `MergedCrowds.cpp`.

### The columns of merged_looks.csv

| Column | What it is |
|---|---|
| `Sound` | What its sounds in `SoundBoard.cpp` start with |
| `Place1`, `Place2` | Where the two towers stand in the model, in metres from the middle |
| `Gate` | How wide the way through the middle is, in metres. 0 is none |
| `HitSecond` | When the attack hits, in seconds after it starts |
| `Speed` | How fast the hit runs through the crowd, in metres per second. 0 hits everyone at once |
| `Turn` | How far it turns to aim, in degrees |
| `HurtAfter` | Seconds they're stuck before it hurts, so you see them stuck |
| `Frozen` | Whether caught surfers freeze |
| `Clip`, `BigClip` | What caught surfers do, and what big ones do |

## Decided by the agent who wrote it

The docs left these open. All are easy to change.

- **Merging costs the `MergeXp` from the rules and works in endless mode only.** A switch in the F1 menu allows it in normal rounds.
- **Two towers fit** when both have a finished main path, stand on linked squares and are at most 22 m apart. When towers can stand anywhere, change `Partner()` in `MergedTowers.cpp`: it goes by the group of the squares.
- **Attacks on a whole road** pick the busiest one and need somebody within 60 m. When enemies walk off the road, it should become the thickest crowd, see [enemies-off-road.md](enemies-off-road.md).
- **It waits for five surfers** before it attacks, or for a boss.
- **Slushie Machine, Snow Globe, Free Samples and Speed Trap hurt later,** 1.5 to 2.4 seconds after they catch somebody. Otherwise most would be gone before you see them stuck.
- **Gusto's wind tunnel** moves to the way through the middle.
- **Driving through the Car Wash** plays only `carwash_wash`, without the usual boost sound.

## Still missing

- **Surfer moves made for the merges aren't in the crowd yet.** Similar moves stand in. For a new one, add it to `ESurferClip` and to `ClipNames` in `MergedTowers.cpp`, then change `Clip` in the table. `BigClip` is the place for the coming moves of big enemies.
- **Bags for Big Phony's four merges.** The models have the moves and the sounds exist, but throwing waits for Big Phony himself.
- **Flume of Doom, Speed Trap and Big Phony's four** need towers that aren't in the game. Their new power can be tried in the F1 menu.
- **Flume of Doom keeps Kicker's own ramp** as its shape for the car.

## What to test

For each tower: put it on a pair of squares, send 40 surfers, start its attack.

- [ ] The model stands in the middle, faces the road and moves
- [ ] The two old towers are hidden but still shoot
- [ ] The attack hits when the picture says so
- [ ] Surfers who ride or are stuck get free again, also when the tower is knocked out or split in the middle of an attack
- [ ] The car drives through the middle, and the camera stays out of the roof
- [ ] Knocking out one part knocks out all, and repairing works
- [ ] Splitting brings back both towers in their old places
- [ ] A new round leaves nothing behind
- [ ] Sounds play, and the loops stop with the tower

Once for all of them:

- [ ] In endless mode the build screen offers the merge, takes the XP and closes
- [ ] The frame rate with three merged towers and 300 surfers
- [ ] On a slope, the tower stands on the blocks and doesn't float
