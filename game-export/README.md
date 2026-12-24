# Exported models, ready for Unreal

**Files to fetch, not to merge.** Everything here is made by the game's own export scripts from the `.blend` files in `art`, so the PC can import it without Blender. Once it's imported, this branch can go.

Each package has an `ArtCache` with the folders of `Game/ArtCache`, which Git ignores everywhere else, so you can take them one after the other.

| Package | What | Size |
|---|---|---:|
| **`merged-reactions/ArtCache`** | What surfers do at the twelve merged towers without Max Volume | 7 MB |
| **`big-phony/ArtCache`** | Big Phony with all his upgrades, Nana's Handbag with the two smaller ones and the teeth, and the surfers who tug at them | 50 MB |
| **`bosses`** | Five new bosses with their loose pieces: Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus and Planet Gouda. And the kite captain, the shark rider and the surfer king | 229 MB |
| **`dragster-and-surprises/ArtCache`** | The dragster with its ghost, the six small surprises, and the lifeguards who carry off crowd carriers and wrestle bosses | 86 MB |
| **`newest/ArtCache`** | Tank Topps with his shirts, Clamantha with Mr. Please, Sublet with the three small crabs, Norbert with his buses, the lawnmower, the bumper car, the swan boat, the stretch limo, the bases for slopes, and what merged towers do to big enemies | 476 MB |
| **`merged-towers/ArtCache`** | All fourteen merged towers, already baked, now with Max Volume's two, the foam hats and the frozen tongues | 771 MB |
| **`finale`** | `finale-baked.zip`, now with Pipe Dream's three surprises: the bathtub, the sneaking firs, and the dam's guard with his paper barrier, and with the dragster's surfboard | 86 MB |
| `surprises/ArtCache` | The runaway chest and the nine hats for the water tank | 14 MB |
| `ArtCache` | Gurgle, Glare, Whistler with his lifeguards, and the newer surfers | 213 MB |
| `max-volume/ArtCache` | Max Volume | 34 MB |
| `weapons/ArtCache` | The evolutions, weapon merges, effect charms, enemy karts, finds, the giant scoop, and weapons 5 to 8 | 642 MB |
| `enemies/ArtCache` | The ten newest enemies, with everything they throw, build and lose | 264 MB |
| `auntie-ouch/ArtCache` | Auntie Ouch, her children, Big Sister, the beanbag and the hop | 66 MB |
| `animals/ArtCache` | Vulture, heron, beaver, tumbleweed and gopher, already baked, now with the golden tumbleweed, the start numbers and the beaver's whistle and checklist | 8 MB |

**The five new bosses need `five-bosses-import.patch`.** The three patches for earlier batches are in `next` since `c836f943`, so nobody has to apply them any more. All the others only need `next` at `d2b86586` or newer, which has their import lines and the art they read.

Nothing here starts Blender. The import lines start Unreal.

## The newest: the BONK! star, readable from both sides

At Good Coach, Bad Coach the star had its word only on the side facing the tower. Now the yellow star and the word are on both. Size, place and move stay the same.

**1. Take the art.** It's one commit on `next` at `fcee48d5`, four files:

```
git fetch origin claude/project-thread-05kvdb
git cherry-pick 1c301221
```

**2. Fetch and import the model,** without Blender. Only these three files are new, everything else in `Game\ArtCache\merged` stays:

```
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/merged-towers/ArtCache/merged/baked/pieces/CoachArrows.glb game-export/merged-towers/ArtCache/merged/baked/pieces/CoachArrows_1.glb game-export/merged-towers/ArtCache/merged/baked/pieces/CoachArrows_2.glb
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\merged-towers\ArtCache\merged\baked\pieces\CoachArrows*.glb Game\ArtCache\merged\baked\pieces -Force
```

From `Game\Tools`:

```
.\Import-Merged.ps1 -Step import
```

**Not `-Step bake` or `all`.** That throws the finished files away and needs files that only Blender writes.

**Checked:** pictures from the front, the back and the side, `verify.py` on the .blend and all its exports, and the baked move of the star is the same as before. The arrows and the star have 8,357 triangles now instead of 5,153. **Not checked:** Unreal.

## Before that: sounds for Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha

70 sounds in 236 files. Until now sounds of others stood in for them. The five bosses' sounds below are in `next` already.

**In `next` since `221b6e6f`.** Nothing to do here any more.

**1. Fetch and patch.** From the top folder of the repo, on `next` at `4cf1eab7` or newer, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git checkout FETCH_HEAD -- "art/sound/effects/ouch_*.wav" "art/sound/effects/sublet_*.wav" "art/sound/effects/topps_*.wav" "art/sound/effects/norbert_*.wav" "art/sound/effects/clam_*.wav" art/sound/source/ouch.py art/sound/source/sublet.py art/sound/source/topps.py art/sound/source/norbert.py art/sound/source/clamantha.py
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/tower-sounds.patch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\tower-sounds.patch
```

**2. Import.** From `Game\Tools`. It imports the pictures for the screens and all sounds, and needs no Blender:

```
.\Import-Art.ps1 -Only screens
```

**3. Build the game.**

**What the patch changes:** `SoundBoard.cpp`, the five towers' `OuchAct.cpp`, `SubletAct.cpp`, `ToppsAct.cpp`, `NorbertAct.cpp` and `ClamAct.cpp`, the sound list, and three docs. No damage, speed or time changes. New moments with a sound: each tower getting back up, Auntie Ouch's "Oops", steps on Big Sister, Sublet sitting down at home, his burning hits and his camper van while it drives, the signed shirt landing on a boss, and Norbert nodding off standing up. Tank Topps and Clamantha now also talk now and then while surfers are near. The music steps back for five more of the big moments.

**To try them:** each tower has a page in the F1 menu. `Play one of his moves` now plays the sound too, and `His best trick, right now` has the big ones. Hits are only heard when somebody is there to be hit.

**If somebody else's sounds came in between** and `art/sound/sounds.csv`, `README.md` or `index.html` don't merge, take the version from `next` and run `python page.py text` in `art/sound/source`. It writes all three again.

**Checked**

- `check.py` finds no problem in any of the 236 files.
- Every one of the 70 sounds is used by the game's code, and every sound the code asks for is in the list.
- The five towers' code compiles and runs on the stand-in for Unreal in `harness`: 45 short rounds with different upgrades, knock-outs, repairs and every move from the F1 menu.
- In those rounds two moments didn't happen: Tank Topps' final whistle, and Clamantha paying another tower's repair. The hum of the camper van isn't logged there, so that one is unseen too.
- `node sim/check-data.mjs` no longer finds any mistake.

**Not checked:** Unreal itself, and how it sounds in the middle of a fight. Nobody has listened to the sounds yet.

## Before that: sounds for the five new bosses

**In `next` since `6c86cd12`.** Nothing to do here any more.

Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus and Planet Gouda get their own sounds, 112 of them in 318 files. Until now sounds of others stood in for them.

**1. Fetch and patch.** From the top folder of the repo, on `next` at `b8b2726b` or newer, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git checkout FETCH_HEAD -- "art/sound/effects/thermidor_*.wav" "art/sound/effects/brenda_*.wav" "art/sound/effects/baggage_*.wav" "art/sound/effects/klaus_*.wav" "art/sound/effects/gouda_*.wav" art/sound/source/thermidor.py art/sound/source/brenda.py art/sound/source/baggage.py art/sound/source/klaus.py art/sound/source/gouda.py
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/boss-sounds.patch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\boss-sounds.patch
```

**2. Import.** From `Game\Tools`. It imports the pictures for the screens and all sounds, and needs no Blender:

```
.\Import-Art.ps1 -Only screens
```

**3. Build the game.**

**What the patch changes:** `FreshBossCues.inl`, `FreshBosses.h`, `FreshBosses.cpp`, `FreshFights.cpp`, the sound list, and two docs. No damage, speed or time changes. The bosses now also make a sound where they were silent: steps, wheels and feet, the swing at the tank, a warning at the start of a move, socks that stick to the car, and hits on a weak spot.

**To try them:** each boss has a page in the F1 menu, and every `Do it now` there plays the sounds of that move.

**If somebody else's sounds came in between** and `art/sound/sounds.csv`, `README.md` or `index.html` don't merge, take the version from `next` and run `python page.py text` in `art/sound/source`. It writes all three again.

**Checked**

- `check.py` finds no problem in any of the 318 files: loudness, length, clean loops, hits on the right moment, and versions that differ enough.
- Every sound in the list is used by the game's code, and every sound the code asks for is in the list.
- The game's own code with the patch compiles on the stand-in for Unreal in `harness`, and rounds ran there with each of the five bosses, once on the road and once at the tank. The sounds came at the right moments of the moves. The stand-in needed a few missing functions first, which aren't part of this patch.
- In those rounds these didn't happen: Gouda catching a surfer for her ring, and the avalanche that stops Klaus.
- `node sim/check-data.mjs` no longer misses sounds for the five. The five towers above were still missing then.

**Not checked:** Unreal itself, and how it sounds in the middle of a fight. Nobody has listened to the sounds yet.

## Before that: surfers at the merged towers, and sounds for the two with Max Volume

Twelve merged towers get reactions of their own for surfers. Eleven were in the art already, and `Surfer_Jackpot` for the Eel of Fortune is new. Go With the Flow and Good Coach, Bad Coach get their own sounds for attack, caught, knocked out, repaired and idle.

**1. Fetch, copy and patch.** From the top folder of the repo, on `next` at `c7bb65f2` or newer, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git checkout FETCH_HEAD -- "art/sound/effects/flow_*.wav" "art/sound/effects/coach_*.wav" art/sound/source/merged4.py art/merged-towers/eel-of-fortune/surfer-jackpot.blend art/merged-towers/eel-of-fortune/source/surfers.py art/merged-towers/eel-of-fortune/renders/surfer-jackpot.jpg
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/merged-reactions game-export/merged-reactions.patch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\merged-reactions\ArtCache\* Game\ArtCache -Recurse -Force
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\merged-reactions.patch
```

**2. Bake and import.** From `Game\Tools`, one after the other. The bake writes the bosses' and everybody else's moves again from the files in `ArtCache` and puts these behind them, all in one go:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Weapons.ps1 -Step import
.\Import-Art.ps1 -Only round -NoBlender
```

**3. Build the game.** The new moves need the patch's code and the new `crowd.json` together.

**What the patch changes:** the three scripts that export and bake the crowd, 15 new moves in `ESurferClip`, the twelve towers' code, the sound list, and the docs. [docs/merged-towers.md](https://github.com/ebrardushullovcii/WipeoutBuggy/blob/next/docs/merged-towers.md) then says what surfers do at each tower. In the F1 menu, `Everybody has moves of their own` on the page Merged towers switches all of it off and on.

**Two things play a little differently**

- Surfers stop for Wacky Walter for the 1.6 seconds until his hand hits them. In 12 rounds with and 12 without it, his damage was the same.
- Whoever is stuck in slush, in a globe or in front of the camera gets up again after a push from another tower, and is still stuck. Before, they lay there until it was over, and nobody would have seen the new moves.

**Checked**

- In the bake, every move that was there before is the same, number by number, for all 20 kinds of enemies in it. The five new bosses weren't in that bake, but the patch doesn't touch their lines.
- The game's own code with the patch compiles on the stand-in for Unreal in `harness`, and the game's test for merged towers ran there with all twelve. Every new move shows up, nobody sinks into the ground or floats, and the damage stays in the same range. The stand-in needed three missing functions first, which aren't part of this patch.
- The sounds pass `check.py`: loudness, length, and hits on the right moment.
- The patch applies cleanly to `next` at `3f25bbf5`.

**Not checked:** Unreal itself, so neither the import nor how it all looks. The stand-in has no big enemies' bodies and draws nothing. Nobody has listened to the sounds yet.

**Good to know:** the surfers' pictures of movements get up to 4,542 rows. The weapons' picture has 8,000, so that size already works. The twins keep their old moves, because each half needs clips of its own.

## Before that: Big Phony

`Decoy` in the tables. Everything is made with the scripts of the branch `big-phony` at `4652b93b`, after the list in its `docs/big-phony/export.md`, so his import needs that branch, or `next` once it's merged.

**1. Fetch and copy.** From the top folder of the repo, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/big-phony
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\big-phony\ArtCache\* Game\ArtCache -Recurse -Force
```

**2. Bake and import.** From `Game\Tools`, one after the other:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
```

**What's in it:** `round/Decoy` with his 87 parts, each with two lighter versions, his two pictures and `pieces.json`. And in `weapons/glb` the files `nanas-handbag.glb` and `surfer-tug.glb`. His 22 moves need no file: the import reads them from `art/decoy-tower/moves.json` and `art/road-items/phony-bag-moves.json`. His 15 menu pictures were in `next` already.

**Checked**

- All parts in all three versions have the triangles and the size of their `.blend`. A few lighter ones have up to 13 triangles fewer, because the export drops those without any area.
- The import's own scripts make all 22 moves from the files. His own 14 are the same as before at every key they had, and all other towers' moves stay as they are.
- The three bags, what flies out of them and the teeth are at most 4 mm off their `.blend`, in all 26 clips, looked at in five frames each. `Surfer_Tug` moves like in its file.
- He was put together from these files alone and looked at with each way to throw: purse in hand, bag in hand, just before letting go, punched, and out of the souvenir shop.

**Good to know:** from 150 m away, his parachute has no strings. That's how the lightest version in the art is. And the new pattern for repeating clips also catches `Dog_Tug` of the gift wrap, which is meant to go round.

**Not checked:** the import in Unreal, and the PowerShell lines on Windows.

## And before: Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus and Planet Gouda

The models are those of pull requests 187, 188, 190, 192 and 195, and the names and numbers are those the code in pull request 185 asks for. Nothing here changes a model or the code.

**1. Fetch, copy and patch.** From the top folder of the repo, on `next` at `9a94d57b` or newer, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/bosses game-export/five-bosses-import.patch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\bosses\art\* art -Recurse -Force
git apply --3way Game\Saved\five-bosses-import.patch
```

Each boss's `.glb` files belong in his own folder in `art\bosses`. Git ignores them there. The folder `bosses` also holds the kite captain, the shark rider and the surfer king.

**2. Bake and import.** From `Game\Tools`, one after the other:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Bosses.ps1 -Step bake
.\Import-Bosses.ps1 -Step import
```

The first two bring the bosses, the last two their loose pieces. **Don't leave out `-Step` in `Import-Bosses.ps1` on a computer that shouldn't start Blender:** without it, it exports files that are older than their `.blend` again.

### What the patch does

- `bake_crowd.py` knows which of the new moves go round, and that parts such as `EB_D1_S0_Big` are extras: the suitcase's plasters are only in looks 4 to 6.
- `bake_reactions.py` knows where hats, foam and globes sit on the five, and how far each one stands from The Big Hunk. The middle suitcase has places of its own in `wears`: `MidFoam` for `Mid_Wash` and `MidGlobe` for `Mid_Souvenir`.
- New are `bake_bosses.py`, `build_bosses.py` and `Import-Bosses.ps1`. They put the loose pieces into `Content/Data/boss_props.json` and a picture of movements of their own. What they share with the car's items moved into a function, and the items come out the same as before.

### Names for the code

| Who | Looks, each with two lighter versions | Moves of his own |
|---|---|---|
| `LordThermidor` | `Thermidor0` to `Thermidor3` | `Roll`, `Entrance`, `Slide_L`, `Slide_R`, `Snip`, `Butter`, `Ring`, `Tip`, `Belly_Loop`, `Tip_Up`, `Attack`, `Stunned`, `Wipeout`, `Bath_Loop` |
| `BigBrenda` | `Brenda0` to `Brenda3` | `Walk`, `Entrance`, `Lay`, `Peck`, `Flap`, `Stare_In`, `Stare_Loop`, `Stare_Out`, `Attack`, `Stunned`, `Lifted`, `Wipeout` |
| `ExcessBaggage` | `Baggage0` to `Baggage3`, and `Baggage4` to `Baggage6` are 0 to 2 with plasters | `Walk`, `Belt`, `Entrance`, `Check_In`, `Timber`, `Timber_Loop`, `Timber_Up`, `Burst_1`, `Burst_2`, `Attack`, `Stunned`, `Wipeout`, the middle one's `Mid_…` and the small one's `Small_…` |
| `CuckooKlaus` | `Klaus0` to `Klaus3` | `Tick`, `Entrance`, `Door`, `Cuckoo`, `Door_Shut`, `Backfire`, `Boot`, `Midnight`, `Attack`, `Stopped`, `Stunned`, `Wipeout` |
| `PlanetGouda` | `Gouda0` to `Gouda3` | `Bounce_Walk`, `Entrance`, `Inhale_In`, `Inhale_Loop`, `Swallow`, `Burp`, `Flat`, `Air`, `Land`, `Belly_In`, `Belly_Loop`, `Belly_Out`, `Float`, `Attack`, `Stunned`, `Wipeout`, `Tiny_Land`, `Tiny_Loop` |

All five also have `Souvenir`, `Wash`, `Refuse` and `Wrestled`, and the middle suitcase has its own four. No name was changed.

**Loose pieces in `boss_props.json`,** with the same form as `props.json`: `Thermidor_Butter`, `_Band`, `_Tray`, `_BowTie`; `Brenda_Egg`, `_Egg_Cracked`, `_Shell`, `_Omelette`, `_Feather`, `_Judge` with the clip `Judge`; `Baggage_Case`, `_Flying`, `_Sock`, `_Shell_Big`, `_Shell_Middle`; `Granny` with `Granny_Fetch`, `Granny_Walk` and `Granny_Wave`; `Klaus_Hand_Big`, `_Hand_Small`, `_Number_Seven`, `_Spring`; `Gouda_Ring_Cheese_A` to `_C`, `_DeckChair`, `_ParkingMeter`, `_Surfer`, `_PedalBoat`, `_Popcorn`, `_Satellite`, `_Goldfish`, `_Crumbs`. The butter and the omelette throw no shadow.

**Chosen here, because the models don't say:** the sizes of the milkshake hats and the foam, and the size of the globes for Klaus and the suitcase. The foam also sits lower than the marked places, so that its heap lies on the head instead of floating above it. All of that is in `HATS` and `FRESH` in `bake_reactions.py`.

### Checked

- All 23 looks in all three levels of detail have exactly the triangles of their `.blend`, and at rest no point is off by more than 0.002 mm.
- In all 102 moves, looked at in five frames each, joints are at most 27 mm away from the model, and in almost all moves less than 10 mm. The largest is in Klaus's `Backfire`.
- All 31 loose pieces have their triangles, their size and their own origin. Granny and the judge move like in their files.
- The bosses and enemies who were in the crowd already come out exactly as before.
- Hats, foam and globes were looked at in pictures of all five.

**Not checked:** the import in Unreal, and the PowerShell lines on Windows.

## The batch before: kite captain, shark rider and surfer king

Their import scripts and code are in `next`, and their files come with the commands above.

### Their names for the code

| Who | Looks for damage steps 0 to 3 | Moves in `crowd.json` |
|---|---|---|
| `KiteCaptain` | `Captain0` to `Captain3`, each with two lighter versions | `Fly`, `Dash`, `Attack` (`Swoop` in the art), `Fall`, `Crash`, `Stunned` (`Down_Loop`), `Take_Off`, `Entrance`, `Wipeout` |
| `SharkRider` | `Shark0` to `Shark3`, each with two lighter versions | `Run` (`Swim`), `Dive`, `Pop`, `Attack` (`Bite`), `Stunned`, `Entrance`, `Wipeout` |
| `SurferKing` | `King0` to `King3`, with `MI_King0`, `MI_King0_robe` and `MI_King0_water` | `Run` (`Ride`), `Entrance`, `Drop`, `Big_Wave`, `Attack`, `Hit`, `Tantrum`, `Wipeout`, `Puddle_Wave`, `Float`, `Cheer` |
| All three | | `Souvenir`, `Wash`, `Refuse` and `Wrestled`, with their places for hats, foam and globe, and `wrestle` under `towers` |

- **These go round:** `Fly`, `Dash`, `Fall`, `Run`, `Stunned`, `Puddle_Wave`, `Float`, `Cheer`, `Souvenir` and `Wash`.
- **Their special moves are in the import, but no code plays them yet.** That's the captain's change of road, the shark's dive and pop, and the king's big wave and drops. Their numbers are in `data/boss_moves.csv`. Until then the three come in, move, attack, get hurt and go down.
- **The surfer king has no lighter versions** in the art, so he always has up to 94,000 triangles.

## Before that: dragster, small surprises, lifeguards' moves, Clamantha

**1. Use `next` at `700377f3` or newer.** It has the import lines, the art and the lifeguards' code. **Import "The batch before that" below first,** if it isn't in yet.

**2. Fetch, copy and patch.** From the top folder of the repo, in PowerShell:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/dragster-and-surprises game-export/finale game-export/animals game-export/newest/ArtCache/round/Bank
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\dragster-and-surprises\ArtCache\*, Game\Saved\animals\ArtCache\* Game\ArtCache -Recurse -Force
Copy-Item Game\Saved\newest\ArtCache\round\Bank Game\ArtCache\round -Recurse -Force
```

**3. Bake and import.** From `Game\Tools`, one after the other:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
.\Import-Art.ps1 -Only cars -NoBlender
.\Import-Wildlife.ps1 -Step import
.\Import-Finale.ps1 -Baked ..\Saved\finale\finale-baked.zip
```

**The bosses need this bake even if their moves are in already.** Tiny's board vanished while he got his souvenir, his wash or his refusal, and now it stays.

### Names for the code

| What | Where | Names |
|---|---|---|
| Dragster | `/Game/Art/Cars/Dragster` | `Body` and 47 parts under their own names, racks included |
| Its umbrella | the same | Seven poses, one shown at a time, all with the same `at`, `turn` and `parent`: `Umbrella` (closed), `Umbrella_1`, `Umbrella_2`, `Umbrella_3`, `Umbrella_Open`, `Umbrella_Blown`, `Umbrella_InsideOut` |
| Its places | `spots` in `car.json` | Besides `Spot_*` also `Nose`, `Pipe_L1` to `Pipe_R4`, `Smoke_L`, `Smoke_R` and `Umbrella_Tip` |
| Its ghost, its surfboard | `props.json`, `finale.json` | `Ghost_Dragster`, `Ghost_Dragster_Roses`, `Ghost_Dragster_Picnic`, and `Board_Dragster`, `Wake_Dragster` |
| Clamantha | tower `Bank` | All names stay. New are the shapes of `CL_Pearls`, `CL_KO_Sign` and `CL_Pile_1` to `_4`, and where the piles go in seven moves |
| Lunch break | `props.json` | `LunchHorn` with `Horn_Blow` and `Horn_Idle` |
| The surfers' lunch | `crowd.json`, `/Game/Art/Crowd` | `Lunch_Sit`, `Lunch_Chew`, `Lunch_ChewFast`, `Lunch_GetUp`, and `Sandwich_0` to `_2` and `SandwichBite_0` to `_2` with `MI_Sandwich` |
| Seagull heist | `props.json` | `Nest` with `Nest_Sway` and `Nest_Burst` |
| Mirage | `props.json` | `Mirage` with `Mirage_Appear`, `Mirage_Idle`, `Mirage_Vanish`, and `DiveHeap` |
| Surfers in the mirage | `crowd.json` | `Mirage_Dive`, `Mirage_Stuck`, `Mirage_Out` |
| Tumbleweed derby | `wildlife.json` | `GoldenTumbleweed`, `ChestInside` and `StartNumber_01` to `_12`, all with the tumbleweed's clips and `Golden_Burst` |
| Safety inspection | `props.json` | `InspectionSign`, `HatCrate` |
| Its inspector | `wildlife.json` | `Beaver` himself with `Beaver_Whistle` and `Beaver_Point`, and `Whistle` and `Checklist`, which move with him |
| The surfers' hard hats | `/Game/Art/Crowd` | `HardHat_0` to `_2` with `MI_HardHat` |
| Plughole burps | `props.json` | `Piano`, `Fridge`, `TelephoneBox`, `LeftBoot`, `Bathtub`, `FishingRod`, `Sofa`, `WeedyChest`, and `Burp_Shadow` |
| Shapes to bump into | `/Game/Art/Finds` | `LunchHorn_Col`, `Nest_Col`, `HatCrate_Col`, `InspectionSign_Col_1` and `_2`, `Piano_Col`, `Fridge_Col`, `TelephoneBox_Col_1` and `_2`, `LeftBoot_Col_1` and `_2`, `Bathtub_Col`, `FishingRod_Col_1` and `_2`, `Sofa_Col_1` and `_2`, `WeedyChest_Col` |
| Carrying off | `props.json`, `crowd.json` | `GuardMuscle` with `Grab_Carrier`, `CarryRun_Carrier`, `Toss_Carrier`, and `CrowdCarrier` with `Grabbed`, `Carried`, `Tossed`, `Flying` |
| Wrestling | `crowd.json` | `SurfVan` and `BoardGiant` with `Wrestled`, and how far they stand from the lifeguard as `wrestle` under `towers` |

- **These clips go round,** everything else plays once: `Horn_Idle`, `Nest_Sway`, `Mirage_Idle`, `Lunch_Chew`, `Lunch_ChewFast`, `Mirage_Stuck`, `Beaver_Point`, `Carried`, `Flying`, `RollLoop`, `DashLoop`, `Rest`. All have 30 frames a second.
- **Sandwiches and hard hats** lie on the surfers' own bones, like the shirts. Draw them with the surfer's place, clip and frame.
- **The dragster's springs, shocks, links and `Shaft_R` are turned at rest,** like the limo's. `turn` in `car.json` says how much.
- **The kite captain, the shark rider and the surfer king** have their `Wrestled` file in the package. It gets baked together with them, see the newest package above.

## The batch before that

**1. Use `next` at `d2b86586` or newer.** The import reads moves and weapon places from its `art` folder.

**2. Fetch and copy.** From the top folder of the repo, in PowerShell. Nothing gets checked out:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/newest game-export/merged-towers game-export/finale game-export/surprises
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
Copy-Item Game\Saved\newest\ArtCache\*, Game\Saved\surprises\ArtCache\*, Game\Saved\merged-towers\ArtCache\* Game\ArtCache -Recurse -Force
```

**3. Bake and import.** From `Game\Tools`, one after the other:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
.\Import-Art.ps1 -Only cars -NoBlender
.\Import-Bases.ps1 -Step import
.\Import-Merged.ps1 -Step import
.\Import-Finale.ps1 -Baked ..\Saved\finale\finale-baked.zip
```

- **For the merged towers not `-Step bake` or `all`.** That throws the finished files away and needs files that only Blender writes.
- **The other packages have to be in `Game\ArtCache` already,** or the bake leaves them out and prints `missing`.

### Names for the code, the batch before it

| What | Where | Names |
|---|---|---|
| Tank Topps | tower `ShirtCannon` | Parts and moves as in `art/shirt-tower`. All moves come at 30 frames a second |
| His loose shirts | `props.json` | `Shirt_Roll`, `Shirt_Shrunk`, `Shirt_Boss` |
| Shirts on enemies | `/Game/Art/Crowd` | `Team_Shirt_<Kind>_0` to `_2`, `Captain_Set_<Kind>_0`, `Shirt_Shrunk_<Kind>_0`, all with `MI_Shirts`. The kite surfer has no captain's set |
| New clips of the crowd | `crowd.json` | `ShirtOn`, `ShirtProud`, and `Surfer_Baled` for the hay bale. From the merged towers `Caught`, `Guilty`, `Shaken`, `Trapped`, `Scrubbed`, `Lick`, `LickStuck`, `LickFree`, for the bosses `Souvenir`, `Wash`, `Refuse` |
| Clamantha | tower `Bank` | Parts and moves as in `art/bank-tower`. `show` and `hide` are lists of changes, like Tank Topps's. `CL_Head` stays where it is in the file, and its place and size for each pair of tiers are in `tower_parts.json` under `places` |
| Her loose pieces | `props.json` | `Xp_Sack`, `Coupon`, `Contract`, `Clam_Star`, and `Loan_Shark` with `Shark_Walk` and `Shark_Bite` |
| Sublet | tower `HermitCrab` | Parts and moves as in `art/hermit-crab-tower`, 40 frames a second. A move that differs from house to house is one move for each, such as `walk_legs`, `walk_hotel` and `walk_parcel`. Moves that only one house has keep their plain name: `drive` and `follow_drive` (van), `ship`, `check_in`, `throw_pot_L` and `throw_pot_R`. Where chimney and shutter sit on each house is under `places` |
| His loose pieces | `props.json` | `Sublet_Sign`, `Sublet_Mound`, `Flowerpot`, `Flowerpot_Broken`, and `Flatmate_Teapot`, `Flatmate_Boot`, `Flatmate_Bucket` with `Flatmate_Walk`, `Flatmate_Pinch`, `Flatmate_Idle` |
| Norbert | tower `Signpost` | Parts and moves as in `art/signpost-tower`, 40 frames a second. `NB_Mouth_Talk` and `NB_KO_Sign` have no tier, and the shapes `Norbert_Col_*` are `solid` |
| His loose pieces | `props.json` | `Sign_Ground`, `Sign_Ground_2`, `Sign_Ground_3`, `Guide_Umbrella`, and `Bus` and `Bus_Double` with `Drive` |
| Pipe Dream's surprises | `finale.json` | `PipeTub` and `PipeTub_Kip` with `Tub_Launch` and `Tub_Float`. `SneakyFir_Flowers`, `SneakyFir_Stripes` and `SneakyFir_Kid` with `Fir_Sneak`, `Fir_Freeze`, `Fir_Frozen`, `Fir_Panic`, `Fir_Run`, `Fir_Plant`, `Fir_Peek`. `TollBooth` with `Toll_Sleep` and `Toll_Wake`, `TollPaper` with `Toll_Paper`, `Toll_Paper_Burst`, `Toll_Paper_Torn` |
| New cars | `/Game/Art/Cars/<Car>` | `Lawnmower`, `BumperCar`, `SwanBoat`, `StretchLimo`, each moving part under its own name, racks included |
| Their ghosts | `props.json` | `Ghost_<Car>`, `Ghost_<Car>_Roses`, `Ghost_<Car>_Picnic` |
| Their surfboards, the hay bale | `finale.json` | `Board_<Car>`, `Wake_<Car>`, `HayBale` |
| The limo's trick | `props.json` | `Carpet`, 25 m long and flat, and `CarpetBurrito` |
| Merged towers | `merged.json` | New: `GoWithTheFlow`, `FlowPool`, `FlowRing`, `FlowSlices`, `GoodCoachBadCoach`, `CoachArrows`, `SurferFoam`, `SurferTongue` |
| Chest and hats | `props.json` | `RunawayChest`, `Spill`, `Sand`, and `Hat_SunHat`, `Hat_IceCreamCone`, `Hat_MoonCheese`, `Hat_CowboyHat`, `Hat_Cactus`, `Hat_SharkFin`, `Hat_HardHat`, `Hat_ShowerCap`, `Hat_Crown` |

- **Kip in the bathtub** is a piece of his own. Draw him at the tub's place with the same clip and frame, and he sits in it. His size and seat are already in.
- **Where the surprises stand** is in `bathtub.json`, `sneaking-forest.json` and `toll-booth.json` in `art/race-canyon/pieces`. The race itself comes from PR 132. The surprises aren't in its folder, so importing one leaves the other alone.
- **Norbert's `Drive`** isn't in his art file. The export makes it from the numbers in his README: half a second, one turn of the wheels for 4.8 m, the body goes 6 cm up and down and rolls 1.5 degrees. His lift of 4.6 m at Rush hour 6 isn't in the parts either, so the code has to do it.
- **Some car parts are turned at rest.** `turn` in `car.json` isn't zero for the swan's `Wing_*` and `WingTip_*` and for the limo's springs, shocks, links and shafts. A part has to start from that turn, or the wings point the wrong way.
- **Shape keys don't come along,** like for all cars. The limo's flags and tub water have some, so the code has to move those parts itself.
- **The chest is at size 1** and needs 1.7, like the normal one. Where a hat goes is in `art/tank-hats/places.json`.
- **The kite captain, the shark rider and the surfer king** get the same new clips, see the newest package at the top.

# The earlier packages

Their patches are in `next` already.

## 1. Gurgle, Glare, Whistler and the newer surfers

From the top folder of the repo, in PowerShell. Nothing gets checked out or merged:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/ArtCache
tar -xf Game\Saved\export.tar -C Game --strip-components 1
Remove-Item Game\Saved\export.tar
```

Then from `Game\Tools`:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
```

The first line only needs Python. It puts Whistler's lifeguards into `props.exr` and the newer enemies into the surfers' movements, so it comes before the import. It builds on the files that are already in the PC's `ArtCache`: if it prints `missing`, that weapon hasn't been exported there yet.

Then set `Ready` to `True` in `data/towers.csv` for the towers that are in.

## 2. Max Volume

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/max-volume
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\max-volume\ArtCache\* Game\ArtCache -Recurse -Force
```

- The import reads his moves from `art/speaker-tower/moves.json`.
- Then `.\Import-Art.ps1 -Only round -NoBlender`.
- **For the code:** his cassette, his sweatband and the drop of sweat are pieces that no tier shows: `X_Cassette` with two reels, `X_Band` and `X_Sweat`. All ten sheets of the flip chart show at once until the code picks one. From Big Talk 5 on, `MV_Legs` and `B3_Sign` go 4 m up.

## 3. Merged towers

They're in "The batch before it".

- **Free Samples:** `BagReady` and `BagThrow` only move the drawer and its door. Played on the whole tower, they also show the ice and the sign SOLD OUT. His README says how to layer them. Nothing plays them yet.

## 4. Evolutions, merges, effects, karts, finds and tricks

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/weapons
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\weapons\ArtCache\* Game\ArtCache -Recurse -Force
```

Then from `Game\Tools`:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Weapons.ps1 -Step import
```

- **The 29 older weapon files aren't here,** because the PC exported them itself before 23 December, 19:14, and their art hasn't changed since. If the bake prints `missing` for one of them, say so and it gets added: `weapons`, `items`, `tornado-drift`, `bubble-blower`, `meteor-landing`, `fire-trail`, `loud-speakers`, `disco-ball`, `harpoon-chain`, `giant-octopus`, `inflatable-flamingo`, `surfer-actions`, `breaker-actions`, `ufo`, `crab-crew`, `whale`, `squashed-surfer`, `marks`, `splash`, `whale-signal`, `pinball`, `tsunami`, `surfer-super`, `ghost-cars`, `lightning-link`, `roof-tower`, `sunscreen-slick`, `saw-wheels`, `tower-babies`.
- **The picture strips** for splashes, fire and lightning never need Blender: `.\Import-Art.ps1 -Only effects`.

## 5. The ten newest enemies

**First merge the newest commits of PR 108,** which know the tire roller and the balloon seller, and the art from PRs 127, 128, 130, 141 and 147. The hitchhiker's places on the cars come from there.

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/enemies
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\enemies\ArtCache\* Game\ArtCache -Recurse -Force
```

- Then `.\Import-Weapons.ps1 -Step bake`, which bakes the enemies too, and `.\Import-Enemies.ps1 -Step import`.

## 6. Auntie Ouch

**First merge PR 144,** because the import reads her moves from `art/urchin-tower`, and her code from PR 122.

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/auntie-ouch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\auntie-ouch\ArtCache\* Game\ArtCache -Recurse -Force
```

- **From `docs/new-tower-code/auntie-ouch.patch` leave out the import scripts,** with `--exclude='Game/Tools/*'`. `next` has those lines already.
- Then `.\Import-Weapons.ps1 -Step bake`, `.\Import-Art.ps1 -Only round -NoBlender` and `.\Import-Weapons.ps1 -Step import`.

## 7. Animals and the dam's finale

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/animals/ArtCache game-export/finale
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\animals\ArtCache\* Game\ArtCache -Recurse -Force
cd Game\Tools
.\Import-Wildlife.ps1 -Step import
.\Import-Finale.ps1 -Baked ..\Saved\finale\finale-baked.zip
```

## What's in the first package

| Folder | What | From |
|---|---|---|
| `round/Whirlpool` | Gurgle: 102 parts with two lighter versions each, 306 GLB files | `next` |
| `round/Lighthouse` | Glare: 71 parts, 66 GLB files. She has no lighter versions in the game's export | `next` |
| `round/LifeguardPost` | Whistler: 78 parts with lighter versions, and 5 shapes to bump into | `next` |
| `weapons/glb/lifeguard….glb` | Whistler's three kinds of lifeguards with all their moves | `next` |
| `enemies` | Rubber surfer, leader with and without his chest, chain, and the gear of the tough surfers on the coast and in the desert | `next` |

The moves of Gurgle and Whistler aren't here: the import reads them from `moves.json` in `art`. Glare's moves are in `GlareAct.cpp`.

Made with Blender 5.3.1. The five new bosses use `next` at `9a94d57b` with `five-bosses-import.patch`, and the art of PR 187 at `94804f29`, 188 at `9da317dd`, 190 at `f59405c0`, 192 at `d67730ad` and 195 at `8d0fcff5`. The three before them use the scripts that `next` has since `160d9f88`. The batch with the dragster uses `next` at `25d04834` with the lines that are in `next` since `a2f3446a`. The one before that uses the scripts that `next` has since `d2b86586`, and the art of PR 134 at `a97d706b`, 143 at `880bba60`, 145 at `613216bc`, 146 at `519160a8`, 151 at `1eb3ac1e`, 154 at `48a32dda`, 156 at `41e285a0`, 157 at `b674182a`, 158 at `817fadd9`, 160 at `3f8b1a4d`, and 135 at `bd8acda4` for the surprises. The earlier packages were made with `next` at `5be26f86` (1 to 3) and `2e21c4d9` (the others). The chest is from PR 149 at `7efd3700`, the hats from PR 140 at `7b5d7a99`. Max Volume is from PR 137, Auntie Ouch from PR 144, the ten newest enemies from `next`, PRs 127, 128, 130, 141 and 147, with the export lines of PR 108 at `769fe440`.

## Checked

Everything was loaded back in and compared with its `.blend`:

- **The towers:** same size, materials, UV maps and pictures for every part. Put together again from `pieces.json`, every joint sits where it does in the art. Every part that a move needs is there. A few lighter versions lost triangles that lay exactly on another one.
- **The merged towers:** all models with all their pieces, compared in 1 to 3 frames of every move. Size, surface and place match to 2.3 mm. The lighter versions follow the full ones. The two bag moves of Free Samples were left out of that.
- **The lifeguards** went through `bake_props.py` with every move the game plays.

- **Weapons, enemies and animals:** 131 GLB files, every mesh in two frames of every clip. The full versions match to less than 0.1 mm. In a few fast clips that were made with 24 frames a second, up to 8 cm, because the game plays 30.
- **The bake ran through** with all of it: weapons, reactions, what surfers wear, all enemies, animals. All 469 pieces move exactly as without it.
- **The finale:** exported and baked again from today's art, every file in the zip came out the same.
- **The chest and the hats:** every mesh in several frames of every clip, no difference. With them in the bake, `props.exr` is 291 x 7,999 and the other pieces move exactly as before.
- **Towers:** Tank Topps with 94 parts, Clamantha with 107, Sublet with 106 and Norbert with 101, put together again from `pieces.json`. Every joint sits where it does in the art. Mr. Please matches his moves to about 1 mm.
- **Sublet's and Norbert's moves** against their `moves.json`: no part is missing. Between two frames, Norbert is at most 1.7 cm and 3.9 degrees off. His paper roll and small roads come with one side instead of two, which looks the same because the towers' materials show both sides.
- **Pipe Dream's surprises:** the baked pieces against the `.blend` in up to 7 frames of every clip, at most 1.1 cm off, because places far from the origin are rounded. The 53 pieces that were in the finale before are the same as before.
- **Cars:** every part and body of all four matches its `.blend` to 0.01 mm, with the same triangles and materials. Boards, ghosts, carpet and bale match to 0.3 mm.
- **Shirts:** on five kinds of enemies in 24 poses each, within 1.6 mm.
- **Merged towers:** all fourteen baked again together. The first twelve towers' files came out the same as before. Foam and tongues match in all 18 clips. In the lightest versions of a few towers, single parts are 0.3 to 1.3 m off the middle of the full ones, because thinning took triangles away.
- **Bakes:** weapons, crowd, shirts, merged towers and finale all ran through with everything in. The 490 pieces that were there before move exactly as they did, and `props.exr` is 291 x 7,999.
- **The scripts** in `next` at `d2b86586` have every line that this export was made with.

- **The three bosses:** every damage step and lighter version has the same triangles as in the `.blend`, and at rest every point sits where it does there. In all 27 moves of their own, the joints are at most 13.6 mm off. In the 12 moves with lifeguards and merged towers it's 8.4 mm.
- **Single points of their skin** are up to 9 cm off on the captain, 5.5 cm on the shark, and 35 cm on the king, who is 17 m tall. The game bends each point with three bones and the art with four. 99 of 100 points are within 3 cm.
- **The bake with the three bosses:** all other enemies came out the same as before, byte for byte.
- **Dragster:** the body and 40 parts match the `.blend` to 0.01 mm, with the same triangles and materials, and so do all seven poses of the umbrella. Its surfboard is at most 2.5 mm off in all clips and its ghost 12 mm, because its clips were made with 24 frames a second and the game plays 30.
- **Small surprises:** every piece in several frames of every clip, at most 8.8 mm off.
- **Lifeguards' moves:** the joints of the crowd carrier and the two bosses are at most 6.1 mm off. `GuardMuscle` is up to 7.6 cm off at some points of his skin, because the game bends each point with three bones and not four. With three bones in Blender too, it's 1 mm.
- **Clamantha again:** all 107 pieces with their lighter versions against the new `.blend`: same size, triangles, UV map, materials and pictures, and every joint sits where it does there. Her loose pieces came out the same as before.
- **The bakes with the dragster's batch:** the old pieces of weapons, finale and animals and all old clips of the crowd move exactly as before, besides Tiny's board. `props.exr` is 297 x 7,999.

**Not checked:** the import in Unreal, the code of the three bosses in a compiler, and the PowerShell lines on Windows.
