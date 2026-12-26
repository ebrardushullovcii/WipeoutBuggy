# Endless mode: how to put the rest into the game

Replacing weapons and effects, selling and moving towers, both paths to tier 6, and the 15 reactions. The rules are in [endless.md](endless.md), the stickers in [art/reaction-stickers](../art/reaction-stickers/README.md). Extra waves, points and the record were already there and stay as they are.

**This code has never been compiled in Unreal, and nobody has played it.** Every engine call and every function of the game was checked against how the project uses it. A normal compiler also read the new files together with the game's real headers, with a hand-written stand-in for the engine and for `BuggyPawn.h`. The lines of the patch weren't part of that. Expect a few things to fix in the first build.

## What's new

| File | What's in it |
|---|---|
| `Endless.h`, `Endless.cpp` | The rules: replacing, undoing, selling, moving, both paths, all unlocked towers, full chests |
| `EndlessReactions.cpp` | The six states, the 15 reactions and the crown on towers with two long paths |
| `EndlessScreen.h`, `EndlessScreen.cpp` | The button beside the next wave's sign, the swap screen, and the big name of a reaction |
| `EndlessPage.cpp` | The F1 page "Endless" |
| `data/endless.csv` | Every number |
| `data/reactions.csv` | The 15 reactions: their two states, damage, reach, whether they're ready |
| `data/leaves.csv` | What every weapon, every tower and ramming leaves on a surfer |
| `art/screens/img/icons`, `art/screens/unreal/icons` | The 15 stickers, so the usual import of the round brings them in |

## Hook it in

No existing code is changed yet. **Apply the patch together with the merge: without its line in `RoundGame.h` the new files don't compile.** It was made on top of `14587b0`:

```
git apply --3way docs/endless/hooks.patch
```

It also applies cleanly after the patch of the [six finds](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/83). If a file has moved on too far, these are the lines by hand. Each `.cpp` file also needs `#include "Endless.h"`.

| File | Where | Line |
|---|---|---|
| `RoundGame.h` | right after `private:` | `friend class AEndless;` |
| `RoundGame.cpp` | `BeginPlay`, before `Restart();` | `GetWorld()->SpawnActor<AEndless>()->Setup(this);` |
| | `Fight`, before `Effects->Advance(Dt);` | `if (AEndless* E = AEndless::Of(this)) E->Advance(Dt);` |
| | `KeepGoing`, after `bEndless = true;` | `AEndless::AddKinds(this, Kinds);` |
| `Crowd.cpp` | `Hurt`, after `Round->SurferHurt(S, Real, From);` | `AEndless::Touched(Round, S, From);` |
| `LootField.cpp` | `Open`, instead of `Round->HealCar(25.f);` | `AEndless::FullChest(Round);` |
| | `Draw`, first line | `if (AEndless* E = AEndless::Of(Round)) E->Draw(Art, Dt);` |
| `TowerActor.cpp` | `CanUpgrade`, the last line | `return Tier[Path] < AEndless::SideTiers(Round, Side) \|\| Tier[1 - Path] <= AEndless::SideTiers(Round, Side);` |
| | `Upgrade`, instead of `ShowTiers(Tier[0], Tier[1]);` | `const FIntPoint Look = AEndless::LookOf(Round, *this); ShowTiers(Look.X, Look.Y);` |
| `GameData.cpp` | `Load`, in the list of tables after `TEXT("rules")` | `TEXT("endless"), TEXT("reactions"), TEXT("leaves"),` |
| `RoundController.cpp` | `PlayerTick`, end of the line with `bShowMouseCursor` | `\|\| AEndless::WantsMouse(Round)` |
| `RoundScreens.cpp` | `PathRow`, `bShut` | `&& !AEndless::BothPaths(Round)` |
| | `Board`, the condition before "Makes … the main path" | `&& !AEndless::BothPaths(Round)` |
| | `Cards` | The cards shrink until all of them fit, because endless brings more than four kinds. Six small changes, see the patch |

The swap screen hears its keys by itself, before the game does, so `InputKey` stays as it is.

### By hand, not in the patch

- **Once it runs,** take "Not hooked in yet" out of the line "Endless" in [how-to-run.md](how-to-run.md).
- **The real ice pop.** It's in since 26 December: `bake_reactions.py` bakes the suit and its three clips from [art/endless/ice-pop](../art/endless/ice-pop/README.md), `ACrowd` draws the pop around every surfer who plays one of them, and `EndlessReactions.cpp` picks the clip. Without the baked files, and for every enemy without a surfer's skeleton, Popsicle still shows the round bar of ice made of simple shapes. The flying pieces show up by themselves once `IcePopBits_Tropical`, `_Melon` and `_Lagoon` are in `props.json`.
- **Merged towers.** Merging adds its 1,500 XP to one of the two halves with `AddWorth`. Selling that half gives them back. Each half still counts what it cost itself.
- **Building anywhere.** Moving a tower only offers the empty squares, because that's all the game knows today. When towers can stand nearly anywhere, let `AEndless::Move` and the page "Towers" use the same check as building.
- **New weapons and towers** need a line in `data/leaves.csv`. Without one they work as usual and just never start a reaction.

## How it works

**Swapping.** In endless, at any time (between two waves if you start them yourself), press T (D-pad right on a gamepad), or X, C or V if the player uses T for something else. The world stands still. On the first page you pick something on the car, then what goes in instead. You see what it leaves on surfers and which reactions it opens with everything else you have. "Undo" goes back one swap at a time until the next wave starts. The second page is a map with your towers: sell one, or move it to an empty square.

**Reactions.** Every hit leaves its state on the surfer for 4 seconds. When a different one arrives, `Touched` plans the reaction, and `Advance` plays it once everybody has moved and fired. A reaction's own damage leaves no state, so one can't start the next forever. Each kind works once per surfer. Bosses take the smaller damage and everybody around them still gets the splash, but the boss just walks on.

**Two long paths.** The tower shows the shape of the path that finished first, with a gold crown. The crown grows and turns once both are at tier 6. Since 26 December it's the model from [art/endless/gold-crown](../art/endless/gold-crown/README.md), at the place its `places.json` gives for that tower and path, copied into `EndlessReactions.cpp`. It lands when the tower gets it, and it's smaller until both paths are at tier 6. Without the baked model the crown of light stays.

## Test it

F1, page **Endless**.

1. **First of all:** the game starts, no table is reported missing, and a normal round plays as before. No reactions, one main path per tower, a full chest heals 25.
2. **All 15 reactions:** "Set off a reaction near the car", pick one and press Enter. If nobody is near, 16 surfers drop in first. Is each one easy to recognize? Is the sticker beside its name, and not a pink box?
3. **On a boss:** drop one in and do the same. He takes damage and isn't moved, held or turned into ice.
4. **For real:** "Reactions in normal waves too", then hit wet surfers with a cold tower. Watch the speed of the game with a big crowd. "Most reactions at once" is the brake.
5. **Balance:** nobody should stay in the air or frozen for good, also with lots of reactions.
6. **Swap screen:** "Start endless right now", then T. Try mouse, keyboard and gamepad, a narrow window, replace weapons and effects, undo twice, replace a super weapon, and close it with keys still held down. Also open the pause menu and another window while it's up.
7. **Weapon gone, new one in:** the old part leaves the car, the new one pops on, and nothing of the old one keeps flying or humming.
8. **Towers:** sell the first of three, then check that the other two still earn XP for themselves. Move one, also the fan and one with a full bar.
9. **Both paths:** "Finish both paths of the closest tower" with each kind. Is the crown on top? Can you still drive through the fan's tunnel?
10. **Building in endless:** all unlocked towers are there, and all cards fit.
11. **Restart in the middle of a reaction, or with the swap screen open:** nothing stays behind and the world runs.

## Decided while writing

The plan left these open. They're the simplest choice each time, and the numbers are in the tables.

- **States have their own table** instead of a column in `weapons` and `towers`, because several people work on those two at the same time.
- **Empty slots stay for chests.** You replace what you have, you don't get a free seventh thing.
- **Weapons and effects count as finished** when the car could also find them in a chest. Unready ones and super weapons never show up.
- **Selling asks once** and can't be undone. Swapping can.
- **If several states are on a surfer,** the freshest one decides.
- **The last hit counts too.** If the hit that brings the second state beats him, the reaction still plays where he was.
- **Somebody a weapon is already holding** isn't taken away from it. The reaction then only brings its bang.
- **The fan** always shows its wind tunnel from Tailwind 4 on, because the car has to drive through it.
- **"In a row"** counts reactions less than 2 seconds apart, anywhere on the map. Names only show within 60 m of the car.

## Not in here

- **Lifeguard towers:** at most one per entrance, also in endless. That tower isn't in the game yet, so the rule comes with it.
- **Saved mixes and the picture at the end** of a run. They were last on the list.
- **One thing to know about lightning towers:** Overcharge 3 sets the number of jumps to 1. With both paths finished, that also takes away the jumps from Storm. It's how `tower_stats` has always added up, but it only shows now.
