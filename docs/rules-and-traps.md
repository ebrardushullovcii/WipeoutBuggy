# Design rules, dead ends and traps

What agents learned while building the game, so nobody has to learn it twice. [decisions.md](decisions.md) wins wherever this says something else. The technical rules for driving, water and crowds are in [building-on-the-driving.md](building-on-the-driving.md#rules-that-will-save-you-time).

## Design rules and their reasons

- **The car matters, but nobody is forced to fight with it.** Playing mostly with the car, mostly with towers or with both should all work, so test all three.
- **Found weapons are what make the car powerful.** If they're too weak, let them hit more surfers first and raise the numbers last.
- **Ramming slows you down,** or you could plow through everything. The monster truck and giant mode are the exceptions.
- **Tower XP counts damage, not last hits,** so the car can't steal it.
- **Newer towers get better when you do something fun with the car,** and still work without it.
- **Car tricks are for fun, not for winning,** and never change the approved driving.
- **The best loot appears during waves and disappears again.** Fetching it is a risk.
- **Falling is never a punishment.** A quick, obvious way back is always near.
- **Nobody dies.** Surfers wipe out with a splash. No grim pictures, not even with nuclear ducks.
- **Towers are characters with eyes,** about 15 m tall. Every tier is readable from far away, with big changes at tiers 3 and 6.
- **Drivers need a head or hat you recognize from behind.** The seat hides the rest.
- **Every gameplay number is a CSV in `data`,** shared by the game and the simulation.

## On the computers

These add to [AGENTS.md](../AGENTS.md#leave-the-computers-tidy).

- **PC:** have at least 4 GB of memory free before you compile, import, package or run the game. Nothing heavy while `WipeoutBuggy.exe` is open. Heavy jobs take turns, and a new version for the owner goes first.
- **Mac:** keep 3 GB of memory free. Pause heavy work when the battery is below 25%.
- **Don't search a whole drive.**
- **Several agents share one checkout.** Commit only your own files, merge instead of rebasing, and never stash, reset or delete what you didn't make.
- **Keep new declarations close to their users.** On 25 December, changing `Crowd.h`, `RoundGame.h` or `BuggyPawn.h` meant recompiling 194 to 220 source files. That can hold up everyone for five to eight minutes. A change in one `.cpp` took about a minute. Keep helpers in that file or give them a small header that only their callers include.

## Waiting for a job

Use the job's completion event and exit code when available. Skip fixed sleeps, recurring timers and repeated status calls. If a timer is the only fallback, let completion wake you early.

For a text log, run [wait-for.sh](../Game/Tools/wait-for.sh) as a background task and let its exit wake you. For example, set `log` to the fresh log for **one** menu test and run this from the repo root in Bash.

```bash
bash Game/Tools/wait-for.sh -f 'MENU: FAILED,' 'MENU: ALL GOOD,' "$log"
```

- The first matching line ends the wait. A line needs a newline unless the process watched with `-p` has exited. It returns 0 for success, 1 for failure, 2 for timeout (6,900 seconds by default), 3 if the process disappeared or 4 for silence. The waiter never stops the job. Check the whole suite's exit code separately.
- Use a new log per run. `-N` skips existing text, including any result already written. A log rewritten in place can grow past the old position between reads.
- Set `-t` for an overall limit. Add `-p "$!"` immediately after launching the job in Bash, using Bash's PID. Use `-q` only for jobs that reliably write progress. A slow Unreal start can stay quiet for several minutes.
- On Windows, Git Bash runs the waiter. For a compile after a merge, `pwsh -NoProfile -File Game/Tools/Build.ps1 -FailFast` asks Unreal to stop after a compiler error. Omit it to collect more diagnostics. `-SingleFile` takes a project `.cpp` path and checks it on the first target before the full build.
- Group related driving or round tests in one Unreal start. Both `-DriveTest` and `-RoundTest` accept names joined with `+`.

## Dead ends, don't try again

- The first prototype models and maps, not even as a style reference.
- One big mountain as a map, or flat land with ramps on it.
- Space plus a direction for tricks, 360° spins, and a second press to flip.
- Slowing down the switch between two drifts with a single number. It needs a value that eases over time.
- Items that lie on a road and wait. Surfers come from all sides, so they'd mostly wait for nobody.

## Traps

- **Keep scripts in one shell.** Nested PowerShell, Bash and Python commands can lose quotes and backslashes. Run a script file instead. Convert Git Bash paths to native paths before passing them to Windows tools.
- **Keep the command's exit code.** A successful `tail` can hide a failed build. In Bash, use `set -o pipefail` for pipelines. For separate commands save `status=$?` immediately, show the log, then `exit "$status"` in the script.
- **Check the menu log too.** Even after a zero exit code, look for `MENU: ALL GOOD,` and check for `WRONG` or `FAILED` in the fresh log. Confirm screenshots exist before opening them.
- **The simulation shares two slices of source.** Keep the anonymous namespace in `CarsNew.cpp` and the section from `GROUND = (` up to `def trunk(` in `Game/Tools/export_art.py`. Run `python sim/test_slices.py` after editing either.
- **A local ground file takes priority.** The simulation reads `sim/ground-<map>.bin.gz` first, then the game's grid in `data`, then the heights in `sim`. The example writer creates a local override from heights. After table, tuning or ground changes, run `node sim/check-data.mjs` and `node sim/check-ground.mjs Coast` or substitute the affected map.
- **Keep prop bakes in a sibling staging folder.** `Game/Tools/bake_props.py` validates inputs and finishes the bake before replacing the previous output. Run `python Game/Tools/test_bake_props.py` after changing it.
- **A constructor in C++ can't set mass or centre of mass.** The editor accepts it, packaging fails. Do it in `BeginPlay`.
- **Never set the car's velocity directly.** Use `LaunchFrom`, `PlaceAt`, `AddBoost` and `Recover`.
- **Never edit `Content` or `ArtCache` by hand.** The import rebuilds them.
- **A `static` value belongs to no level, so it outlives every one of them,** and the next level's clock starts at 0 again. What a weapon tells the rest of the game goes into `FWeaponTells` (`WeaponTells.cpp`), which every level and every new round takes back. `-LevelChangeTest` goes from a round into every race and compares the cars' values.
- **Don't add up frames in a `float`.** After half an hour it drops a part of every frame: 45 seconds in four hours at 60 pictures a second. Add up in a `double`, like the crowd's clock and the round's time.
- **Walls built in separate runs leave holes where they meet.** Abandon Ship's outer wall had four of 2 to 3.7 m, where the road's wall ends and a shortcut's begins, and rivals drove out through them. They're closed with invisible walls in `data/map_guards.csv`, which works for race courses too. In the picture `art/race-ship/look/place.py` fills them, until `walls()` in `art/race-ship/source/rooms.py` joins the ends.
- **A rounded rim is a ramp, not a wall.** Down the Drain's aqueduct has rims that rise 1.8 m in a curve, and a car that drifted onto one was thrown up to 8 m high and over the side, 18 m down. The landing before it also narrows from 34 m to 13 m on each side, so cars drove off beside it. In 40 races 7 cars left the course there, and with four invisible walls in `data/map_guards.csv` none did in the next 40. Where a car must not leave, build an upright wall.
- **Fine patterns painted on faces smear in the game.** Unreal thins pieces out with the distance, so kerbs, stripes and tiles melt into each other, and a floor just under the road comes through it. Let a material draw them from metres along and across the road, as `Game/Tools/ship_floor.py` does for Abandon Ship.
- **A race shortcut's floor that rises right at the fork crosses the main road.** A shortcut starts on the road's middle and needs about 45 m to leave it, so four races had floors 0.3 to 3 m above the road. Unreal stops a car only from the side a face looks to, so cars came up through them, and the harness, which stops from both sides, counted them as stuck. Let the floor leave like a slip road: `deck()` in `art/race-airport/source/route.py`. Three things follow it and broke at first: the ground has to follow the floor across its width, not along its middle (`source/land.py`), the game's export has to keep the road where the floor is lower than it (`DIP` in `Game/Tools/export_race.py`), and houses or posts under the floor need it to be high where they stand, which is why Pipe Dream's Pool Roofs is still open.
- **Blender's rotation order `'ZXY'` tilts around the world's axes, not the object's.** It turns to the heading first and applies pitch and roll afterwards, so a piece laid onto a sloping road is only right where the road runs along +Y. Where it runs along X, pitch and roll swap. Down the Drain's six roofs were placed like this, and the one at 1,135 m stood with one corner 1.24 m above the banked road and one 1.69 m below it. For heading, then pitch, then roll around the piece's own axes, the order is `'YXZ'`. A piece that should lie on the road is quickly checked by measuring its corners against the ground.
- **Slow rivals miss jumps.** Whoever drives at 80% to be fair lands in the gap. So `RaceHunt.cpp` gives everybody a full run-up from 45 m before a jump, and no more than that, or they fly past the next bend.
- **If the driving changes in `BuggyTuning.h`,** change the 65% level in `data` too. `node sim/load.mjs` complains when they disagree.
- **Sounds with a `VersionPer`** in `sounds.csv` have one version per thing, so don't pick them at random.
- **Blender's own Python has no SciPy.**
- **Don't draw things that stand still as `HierarchicalInstancedStaticMeshComponent`,** it makes the processor go through them in every picture. The plain `InstancedStaticMeshComponent` lets the graphics card pick what's in sight and how much detail each one gets, like in `PlantDraw.cpp`.
- **Don't put a whole map's worth of small things into a few components either.** The corn as three groups of 20,929 patches each, one per level of detail, was 18% slower on the Mac than 451 blocks, and its slowest 1% nearly twice as slow: nothing out of view could be left out, every patch was checked three times, and adding or removing one patch touched the whole group.
- **`SetForcedLodModel` builds a component's drawing data anew.** Never call it while somebody is driving. `InstanceMinDrawDistance` and `SetCullDistances` give each level of detail its own distance instead.
- **The walking grid's heights are not always the ground.** The grid doesn't know the invisible shapes that only help the car, like the hump over the logs in the tank's garage (`Guide_logs_*_Solid`, up to 62 cm high and 22 m from the tank), and it holds Flight 9's surface while the plane stands. The rays that look for the ground find the first and never the second, because the plane only stops the car. So the round's height map takes nothing from the grid within 23 m of the tank, never changes for the plane, and measures a grid value again when a ray contradicts it. `python3 harness/harness.py heights` and `-ProofTest=heights` check all three.
- **A cache that's asked differently than the one it replaces needs a test with its callers' real questions.** The surfers' old lookups remembered the ground from measuring the roads and gave it back whatever height they were asked from. The round's shared height map only knows the ground from there on up. `Spawn` and a dozen others asked from 15 m, a number that just sounds high enough, so on Ski Lift, whose roads start 40 m up, new surfers came out up to 25 m inside the mountain, at the Dam 11 m and on the Moon 9 m. The map's own test found nothing, because it asked from the right height. Whoever knows a place but not its height uses `ACrowd::RoadGround` or `GroundHere`, never `Ground` with a fixed number. `python3 harness/harness.py heights` puts surfers down along every road of all eight maps with `Spawn` itself.
- **A look by kind finds everything of that kind, whatever it answers to.** All who look for the ground ask for the kind `ECC_WorldStatic` (`LineTraceSingleByObjectType`), and that ignores a piece's responses. The camera's see-through rule (`InTheWay.cpp`) gave big decoration a shape that only answers the camera, and from then on surfers, towers and marks on the ground took it for ground: at the Dam's landings they stood on planks the car drives through. A piece that only some may find needs a kind of its own, like `ECC_WorldDynamic` there. `-ProofTest=heights` counts such pieces and must find none.
- **No ray of the height map looks deeper than 12 m below zero.** The Moon's low plains at the map's edge are deeper, so the map has no ground there. No road goes there. Splashes use their own ray in that case.
- **The proof fight only compares over its first 30 seconds when a switch moves anybody.** `-ProofTest=play -ProofSwitch=...` plays the same seeded fight with a switch on and off. As soon as a switch changes where somebody walks, the wave is over at another moment and the next one starts earlier or later, so the totals after 60 seconds differ a lot although the fight is the same. With `CrowdFast` on 25 December the towers did 6,887 damage in 60 seconds with it on and 12,984 with it off, and over the first 30 seconds the two were within 3% on six seeds.
- **Patches from the cloud** need `git -c core.autocrlf=false apply --3way --ignore-whitespace` on the PC.
- **`ACrowd::Clear()` also turns the round's clock back to 0.** That's right for a new round. In a round that goes on, the car's weapons still wait for their old times and stay silent until the clock gets there: after a win on the Dam and "Endless tide" that was the whole length of the round. Send everybody home with `RoundClock::SendHome` instead, which keeps the clock.
- **Unreal only takes a camera cut back when it draws a picture.** `bGameCameraCutThisFrame` is cleared in `UGameViewportClient::Draw`, and a game started with `-nullrhi` never draws. Code that reads the flag, like `FViewCull`, saw a cut in every frame after the first one, drew everything, and the counting speed check came out twice as heavy. `CutWithoutPicture.cpp` takes the cut back at the end of the frame in such a game. Anything else that Unreal resets while drawing needs the same thought.
- **Unreal keeps one value for everything that code sets on a console setting.** A second feature that sets the same setting takes the first one's place, and "put back what I found" then puts back the other feature's value. Fast mode, the speed switches, sun shadows and soft spots did that to each other, and soft spots on, Fast on, soft spots off, Fast off ended with `r.ShadowQuality` at 0. A feature that changes an engine setting says so to `FSharedSettings` (`Want`, `Drop`) and never remembers the old value itself. `-SettingsTest` checks the orders that went wrong.
- **Unreal saves the quality levels when the game ends, as they are at that moment.** `UGameEngine::PreExit` writes the `sg.` settings into `GameUserSettings.ini`, and so does every `ApplySettings`. A level that a line for trying things out holds, like F1's "Overall quality preset", became the player's own at the next start. `FSharedSettings` writes the player's own back into the file after Unreal's save, and the menu's picture settings let go of that line before they apply. `-SettingsTest=QuitAtLow` checks it.
- **Virtual shadow maps keep the shadows of still things until something moves there.** After `r.ShadowQuality` or the shadow quality level went down and came back, shadows that had been left out stayed missing. `FreshShadows.cpp` looks at `r.ShadowQuality`, `sg.ShadowQuality` and `r.Shadow.RadiusThreshold` once a picture and makes every light draw its shadows afresh when one of them changed, whoever changed it. That's one longer picture, so it must never come from play: a fight and the `merged_crowd` scene log that line once, 1 second into the level, and never again.
- **A level's first pictures keep shadows of pieces that are swapped right after.** The lighter paints go on when a level opens and again at 0.1 and 1 second, and the shadows drawn before stayed: on the Coast four of them lay on the ground from the start, and looked like the true picture until the Mac turned the shadows' cache off. `FreshShadows.cpp` sets the lights up again once in the picture of the 1 second swap, which the loading screen still covers. Anything that swaps models later than that, in play, leaves such ghosts too and can't be mended this way.
- **Never set `r.PSOPrecache.KeepInMemoryUntilUsed`.** Unreal's own `BaseWindowsEngine.ini` already sets `r.PSOPrecache.KeepInMemoryForActiveMaterials=1`, and the two exclude each other. With both on, a packaged game on an NVIDIA card stops in `ReleasePrecachedPSO` as soon as a material is let go. Unreal's setting alone is enough: prepared shaders stay as long as their material is loaded. Neither the editor nor the cloud can show this, because the editor never prepares shaders and Linux has no such setting.
- **Read Unreal's own settings for Windows before you add one of ours.** They're in `Engine/Config/Windows/BaseWindowsEngine.ini`, and Linux and the Mac have others. The setting's help text in Unreal's code says what it excludes. On 25 December the 212 settings that the game's files and code name were checked that way, and no other pair that excludes each other turned up.
- **A quality level can't change what `DefaultEngine.ini` sets.** Unreal ignores the weaker one and only writes "was ignored as it is lower priority" into the log. That happens to `r.Shadow.Virtual.Enable`: it's 1 in `DefaultEngine.ini`, so the 0 for low and medium shadows in `DefaultScalability.ini` does nothing, and both still draw the expensive virtual shadow maps. Code such as Fast mode is stronger and does switch them. The switch `LowCascades` (F1, **Light & shadows**) sets it from code for low and medium. It's off until somebody has compared the pictures, because it changes how both look.
- **A model made while the game runs has no measured texture sizes in a finished game.** The first picture then fails `UVChannelData.bInitialized`, which writes a crash report and stops the game for 0.2 to 0.7 seconds at every start. The editor measures by itself, so it never shows there. Whoever builds a mesh with `BuildFromMeshDescriptions` marks its material slots as measured right after, as `LightShapes.cpp` and `SceneryCasters.cpp` do.
- **Harness stand-ins must never be looser than Unreal 5.9.** In Unreal 5.9 `FJsonObject::Values` uses `UE::FSharedString` keys (not `FString`), `TWeakObjectPtr` deletes `operator bool()`, and `FString(FStringView)` / `FString(UE::FSharedString)` are `explicit`. When adding or editing a stand-in under `harness/engine`, check the real 5.9 header first and keep harness-only fields and helpers private so code that breaks Unreal fails in the cloud check too.
- **A harness stand-in that is only a field tells the game nothing.** `USceneComponent::Bounds` was a field nobody filled, so `TankGuards.cpp`, which reads the tank's `Bounds` to find its middle and foot, put its smooth walls at height zero in the map's middle on every map. And the harness's car only bumped into shapes that are `QueryAndPhysics`, so it would have driven through those `PhysicsOnly` walls anyway. So in counted rounds the robot's car still got caught in the tank's own triangles, where the real car hasn't since 24 December. When game code reads something from the engine, look whether the stand-in really gives it

## Known gaps in the code

Found by reading the code at `e6bdd6e` on 23 December 2026. Nobody ran the game for this, so check before you fix.

- **Water cannon, Flood from tier 4:** the rolling wave replaces the normal splash and only hits people on its road. It skips everyone in the air, and whoever has left the road or stands right at the tank can be missed (`TowerActor.cpp`, `RoundGame.cpp`, `W.Life`).
- **Freezer, Absolute Zero:** no C++ reads `BossFreezeSeconds`, `BossFreezeEvery` and `BossSmashDamage`, so bosses don't seem to freeze.
- **Snowmen:** the code loads `/Game/Art/Items/Snowman`, but no import script makes that model, so they're probably invisible.
- **Favorite grounds:** nothing in the game reads them until the patch in [new-car-code.md](new-car-code.md) is in.

- **What a tower or weapon does must not depend on its model.** The ramp tower threw its coconuts and stunt buggies away when their model wasn't loaded. The harness loads no models, so the tower did no damage in any count until 25 December, and rounds with it were won half as often. Move and show a model only if it is there, and let the hit happen either way. `harness/scenarios/ramp-tower-hits.txt` checks it.
