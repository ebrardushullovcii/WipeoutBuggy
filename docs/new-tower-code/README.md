# Code for four more towers

Gurgle, Glare, Whistler and Max Volume, written in the cloud for the game's agents to build, fix and test.

> **None of this has been compiled in Unreal.** The syntax was checked with clang against our real headers and stand-ins for Unreal's. Expect small compile errors, and expect to tune how things look.

The new files in `Game/Source/WipeoutBuggy` do nothing until they're hooked in. All changes to existing files are in one patch per tower, so nothing you're editing was touched.

| Tower | New files | Hooks | Guide |
|---|---|---|---|
| Gurgle, the whirlpool | `GurgleAct.h`, `GurgleAct.cpp`, `GurglePage.cpp` | [gurgle.patch](gurgle.patch) | [gurgle.md](gurgle.md) |
| Glare, the lighthouse | `GlareAct.h`, `GlareAct.cpp`, `GlarePage.cpp` | [glare.patch](glare.patch) | [glare.md](glare.md) |
| Whistler, the lifeguard post | `WhistlerAct.h`, `WhistlerAct.cpp`, `WhistlerPage.cpp` | [whistler.patch](whistler.patch) | [whistler.md](whistler.md) |
| Max Volume, the speaker | `MaxAct.h`, `MaxAct.cpp`, `MaxPage.cpp` | [max-volume.patch](max-volume.patch) | [max-volume.md](max-volume.md) |

`TowerTry.h` is shared by the four F1 pages: tier, free tower, "Take me there".

## Hooking in

Apply them **in this order,** from the top folder of the repo. Each patch builds on the one before.

```
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/gurgle.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/glare.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/whistler.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/max-volume.patch
```

They were made on `towers` at `d553bb0`. If one doesn't fit anymore, its guide lists every place. Then run the art import (`Import-Art.ps1`, and `Import-Weapons.ps1` for Whistler's lifeguards).

**The new `.cpp` files don't need the patches to compile,** except Glare's (`ATowerActor::Hurry`) and Whistler's (`FSurfer::bWhole`). **So merge this together with those two patches, or `towers` stops compiling.**

## What was checked, and what wasn't

| Checked | How |
|---|---|
| Syntax, names and arguments of all new files | clang, our headers, stand-ins for Unreal |
| All four patches | Applied with the commands above on a fresh `towers` |
| Every part, move, stat, sound and rule name | Compared with the art and the data |
| The export of the three models with the new lines | Run in Blender 5.3.1 |
| Whistler's three lifeguards, all their moves | Exported and baked with the changed `bake_props.py` |
| Where Max's sweatbands sit | Rendered on the real models, tier 0 and tier 6 of both paths. The water cannon and the freezer only at tier 0 |

**Not checked:** compiling, the import inside Unreal, the changed lines in `RoundGame.cpp`, `RoundScreens.cpp` and `RoundTest.cpp` (they need too much of Unreal for the stand-ins), how anything looks or sounds in the game, performance and balance.

## For all four

- The cards while building have texts and meters now (`TowerLooks.inl`). They're my suggestion.
- `TowerFaces` in `MenuPrep.cpp` has no short text for Decoy, Gurgle, Glare and Whistler yet, and Max isn't in it.
- They follow the simulation's rules from when surfers stayed on the roads. With surfers who walk freely, Whistler needs the most work, because he posts his lifeguards on roads.
- To see one tower at every tier: `-TowerTest=tiers -Tower=Whirlpool`, or its page in the F1 menu.
