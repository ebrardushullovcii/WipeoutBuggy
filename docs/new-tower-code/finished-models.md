# The finished models of Tank Topps, Clamantha, Sublet and Norbert

One patch swaps the stand-ins of all four for their real parts and moves: [finished-models.patch](finished-models.patch). **Not compiled.** It was made on `next` at `d2b86586`, and it contains the changes that are in there already. [Back to the overview](README.md)

```
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-tower-code/finished-models.patch
```

**The import has to run too.** The four models and the import scripts for them are in `next` already, and the exported files are in [PR 142](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/142). Without the import the towers work, but you can't see their parts.

## Can Sublet's camper van stand everywhere?

**Not by the old rules, but with this patch he fits.** The van needs 10.4 m from side to side, and 13 m from front to back. A normal place is checked over 8 × 8 m, and its base is 8.3 m wide. I tried 4,000 random places on each map that the rules allow:

| | Coast | Redwater | Dam |
|---|---|---|---|
| A wheel hangs over the edge of the base | 90% | 94% | 90% |
| Something solid is inside the van | 6% | 2% | 3% |
| The hill comes up through its floor | 3% | 9% | 8% |

So for Sublet alone:

- **His base is 10.4 × 10.4 m,** at every tier, because nobody knows yet what you'll buy.
- **The ground is checked over 10 × 10 m,** and 3 m more behind him, where only the back of the van hangs over. That takes away 15% of his places on the coast, 18% at Redwater and 13% at the dam.
- **Two Sublets need 16 m between them** instead of 14. To every other tower 14 m is enough, with 2 m left.
- **The marked squares** are 18 m apart, so there's always room. Squares 20 at Redwater and 19, 20, 23, 24, 32 and 33 at the dam have something solid within the van's area. Look at those with the van.

## Changes outside the four towers

| File | What |
|---|---|
| `BuildRules.h`, `BuildRules.cpp` | The rules above |
| `TowerBase.cpp` | Sublet's bigger base |
| `CrowdWalk.cpp` | Nobody walks around a tower that has left its square |
| `Crowd.h` | Two new clips, `ShirtOn` and `ShirtProud`, at the end of the list, and what somebody wears of Tank Topps's things (`Kit`, `ShrunkUntil`) |
| `Crowd.cpp` | Names of the two clips. Loads the shirts, and draws them on the wearer's own bones |
| `TowerAct.h`, `TowerAct.cpp` | `LoopPace`: how fast a loop runs, so feet don't slide |
| `MaxAct.cpp`, `SpecialJobs.cpp` | Where Max's sweatbands and the nightcap sit on these four |
| `docs/how-to-run.md` | The new lines in the F1 menu |

**`Crowd.cpp`, `TowerAct.cpp`, `TowerBase.cpp`, `BuildRules.cpp`, `CrowdWalk.cpp` and `SpecialJobs.cpp`** need too much of Unreal for my check, so look there first when something doesn't compile.

## Test

Every tower has "Play one of his moves" in the F1 menu.

**Tank Topps**

1. His snout follows whoever he shoots at, and the shirt leaves it half a second after the move starts.
2. "Drop one in with a shirt on" for every enemy. The shirt has to follow the arms and not hang at the feet. Six kinds have their own, everybody else on foot wears a surfer's.
3. When it shrinks, it sits on the head for a moment and pops off.
4. Star signing 6: the boss gets his shirt around the neck. The van has no neck, so it goes on top.

**Clamantha**

1. "How full she looks" shows all four piles of stars. In the game they grow with the vault.
2. She snaps shut when she takes XP, and the sack leaves her glove when she pays.
3. At Savings 6 she sits on top of the building and at Loan shark 6 in front of it, both times smaller. Look at her from all sides.
4. The shark walks to his victim, bites and walks home.

**Sublet**

1. Five homes: hut, villa, hotel, camper van and parcel. Each has its own way to get up, walk and hit.
2. On a slope his feet and wheels stand on the ground. "His feet and wheels follow the ground" turns that off, to compare.
3. Drive under him while he walks. His feet shouldn't slide.
4. Hotel: guests go in at the door and come out of the laundry chute.
5. "Mail him to my car": he goes into the ground and comes up 25 m ahead of you.
6. Two flatmates and more: each has a body of its own, and nobody sits in the window while they're out.

**Norbert**

1. He flicks the big arrow, and it stops where the detour goes. It should never point at the water tank by itself.
2. "The big arrow follows my car" shows quickly whether it points the right way.
3. Rush hour 6 lifts him 4.6 m onto the bus station. The car drives through between its pillars.
4. The clocks turn at different speeds, one of them backwards.
5. Small Norbert falls over when he's knocked out. With a merry-go-round, a shelter or the station he nods off standing up.
6. The falling signs have three texts, and their arrows point along the detour.
7. "One double-decker now" works at any tier.

## Good to know

- **Names** of parts, moves and loose pieces were compared with the four models and with the export of PR 142.
- **Norbert's tusk** goes through his nightcap. There's no better place on his head.
- **Sublet's two old lobsters** throw from the balcony. The hotel hides them, so there the pots come from the roof.
- Asleep, Clamantha takes off her hat, Norbert his cap, and Sublet's right eyebrow is hidden, so the nightcap has room.

## What was checked

The nine files of the towers, their F1 pages and `MaxAct.cpp` pass clang with our headers and stand-ins for Unreal's. The patch applies to a fresh `next`. **Not checked:** compiling in Unreal, the import, how anything looks in the game, and speed.
