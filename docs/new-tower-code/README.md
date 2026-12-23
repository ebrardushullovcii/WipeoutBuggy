# Code for nine more towers

Written in the cloud for the game's agents to build, fix and test. First Gurgle, Glare, Whistler and Max Volume, then Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha.

**The first four towers end at commit `dfe3499`.** If you only want those, stop there. Everything about the other five comes after it.

**Newest:** [the finished models of Tank Topps, Clamantha, Sublet and Norbert](finished-models.md), one patch for `next`. It also answers whether Sublet's wide van fits the free building rules.

> **None of this has been compiled in Unreal.** The syntax was checked with clang against our real headers and stand-ins for Unreal's. Expect small compile errors, and expect to tune how things look.

The new files in `Game/Source/WipeoutBuggy` do nothing until they're hooked in. All changes to existing files are in one patch per tower, so nothing you're editing was touched.

| Tower | New files | Hooks | Guide |
|---|---|---|---|
| Gurgle, the whirlpool | `GurgleAct.h`, `GurgleAct.cpp`, `GurglePage.cpp` | [gurgle.patch](gurgle.patch) | [gurgle.md](gurgle.md) |
| Glare, the lighthouse | `GlareAct.h`, `GlareAct.cpp`, `GlarePage.cpp` | [glare.patch](glare.patch) | [glare.md](glare.md) |
| Whistler, the lifeguard post | `WhistlerAct.h`, `WhistlerAct.cpp`, `WhistlerPage.cpp` | [whistler.patch](whistler.patch) | [whistler.md](whistler.md) |
| Max Volume, the speaker | `MaxAct.h`, `MaxAct.cpp`, `MaxPage.cpp` | [max-volume.patch](max-volume.patch) | [max-volume.md](max-volume.md) |

| What the five below share | `ShoreKit.h`, `ShoreKit.cpp`, `ShoreTry.h`, `ShorePage.cpp` | [five-towers-first.patch](five-towers-first.patch) | [five-towers-first.md](five-towers-first.md) |
| Auntie Ouch, the urchin nursery | `OuchAct.h`, `OuchAct.cpp`, `OuchPage.cpp` | [auntie-ouch.patch](auntie-ouch.patch) | [auntie-ouch.md](auntie-ouch.md) |
| Sublet, the hermit crab | `SubletAct.h`, `SubletAct.cpp`, `SubletPage.cpp` | [sublet.patch](sublet.patch) | [sublet.md](sublet.md) |
| Tank Topps, the shirt cannon | `ToppsAct.h`, `ToppsAct.cpp`, `ToppsPage.cpp` | [tank-topps.patch](tank-topps.patch) | [tank-topps.md](tank-topps.md) |
| Norbert, the signpost | `NorbertAct.h`, `NorbertAct.cpp`, `NorbertPage.cpp` | [norbert.patch](norbert.patch) | [norbert.md](norbert.md) |
| Clamantha, the bank | `ClamAct.h`, `ClamAct.cpp`, `ClamPage.cpp` | [clamantha.patch](clamantha.patch) | [clamantha.md](clamantha.md) |

`TowerTry.h` is shared by all F1 pages of single towers: tier, free tower, "Take me there".

## Hooking in

Apply them **in this order,** from the top folder of the repo. Each patch builds on the one before.

```
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/gurgle.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/glare.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/whistler.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/max-volume.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/five-towers-first.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/auntie-ouch.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/sublet.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/tank-topps.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/norbert.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/clamantha.patch
```

They were made on `towers` at `d553bb0`. If one doesn't fit anymore, its guide lists every place. Then run the art import (`Import-Art.ps1`, and `Import-Weapons.ps1` for Whistler's lifeguards and Auntie Ouch's children).

**Before Auntie Ouch's patch,** `art/urchin-tower` from [PR 144](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/144) has to be on `towers`, or the import stops at the missing file. What Sublet, Tank Topps, Norbert and Clamantha need is in [finished-models.md](finished-models.md).

**The new `.cpp` files don't need the patches to compile,** except Glare's (`ATowerActor::Hurry`), Whistler's (`FSurfer::bWhole`), Auntie Ouch's (`SetSolid` with `Up`, `ESurferClip::Hop`) and Tank Topps's (`FSurfer::bOurs`). **So merge this together with those four patches, or `towers` stops compiling.** Up to `dfe3499` it's only the first two.

## What was checked, and what wasn't

| Checked | How |
|---|---|
| Syntax, names and arguments of all new files | clang, our headers, stand-ins for Unreal |
| All ten patches | Applied one after the other with the commands above on a fresh `towers` |
| Every part, move, stat, sound and rule name of the first four | Compared with the art and the data |
| Every part, move, clip, stat, sound and F1 name of Auntie Ouch | Compared with her model and the data |
| Every stat, sound and F1 name of the other four | Compared with the data. Their part and move names were compared with their models for [finished-models.patch](finished-models.md) |
| The export of the four models with the new lines | Run in Blender 5.3.1. For Auntie Ouch also what shows in all 33 mixes, and how high she sits |
| Auntie Ouch's children, Big Sister, the beanbag and the hop | Exported and baked with the changed scripts |
| Whistler's three lifeguards, all their moves | Exported and baked with the changed `bake_props.py` |
| Where Max's sweatbands sit | Rendered on the real models, tier 0 and tier 6 of both paths. The water cannon and the freezer only at tier 0, Auntie Ouch not at all |

**Not checked:** compiling, the import inside Unreal, the changed lines in `Crowd.cpp`, `RoundGame.cpp`, `RoundScreens.cpp`, `RoundTest.cpp` and `TowerActor.cpp` (they need too much of Unreal for the stand-ins), how anything looks or sounds in the game, performance and balance.

## For all of them

- The cards while building have texts and meters now (`TowerLooks.inl`). They're my suggestion.
- `TowerFaces` in `MenuPrep.cpp` has no short text for Decoy, Gurgle, Glare and Whistler yet, and Max and the five newest aren't in it.
- **Left out:** the eight merged towers from the same plan, and the babies for the roof of the car.
- The first four follow the simulation's rules from when surfers stayed on the roads. With surfers who walk freely, Whistler needs the most work, because he posts his lifeguards on roads.
- To see one tower at every tier: `-TowerTest=tiers -Tower=Whirlpool`, or its page in the F1 menu.
