# Which towers hit flyers, and how the game says so

Kite surfers, balloon sellers and the kite captain fly over the roads, and six of the fifteen towers can't touch them. Nothing in the game said which. In the balance tests an average player with at most one kind of tower that hits flyers lost 14 to 15% of the tank to kite surfers, and nothing with four kinds.

Since 25 December the game shows it. **No tower or surfer number changed.**

## What a player sees

![Mock-ups of the symbol](flyers/kite-mockup.png)

*Mock-ups, drawn with the same corners as the code. Nobody has seen it in the game yet.*

1. **A small kite on every tower that always hits flyers:** on its tile on the towers page of the menu, and on its card in the building view.
2. **On the two towers that need a path,** the kite sits on the tier that brings it: Big gulp, the fourth tier of the Whirlpool's Plughole, and Nosy neighbors, the fourth tier of Sublet's Property Ladder. It isn't drawn while that path is closed, because the other one is the tower's main path.
3. **A tip before the first flyers:** in the break before a round's first wave with flyers, on the left above the build hint, but only while no tower that stands hits them. It names up to two kinds of tower the player brought that do, the ones that always do first. With none, it says the car's weapons do.

## The facts

One table, `data/tower_flyers.csv`, and the game reads nothing else for this.

| Tower | Hits flyers |
|---|---|
| Water cannon, Freezer, Giant fan, Lightning tower, Decoy, Lighthouse, Tank Topps | Always |
| Ramp tower | Always: its slingshot does, on both paths. Its kicks don't |
| Whirlpool | Only from Plughole 4, Big gulp. The pools and all of Spin Cycle hold whoever walks |
| Sublet | Only from Property Ladder 4, Nosy neighbors, whose flowerpots reach them. He himself fights on the ground |
| Lifeguard post, Max Volume, Auntie Ouch, Norbert, Clamantha | Never |

**One difference to [the report on every tower alone](findings/every-tower-alone.md):** it had the ramp tower's Kickboxer path from tier 3 at nothing against flyers. That was measured while the harness couldn't load the tower's coconuts. With them, the slingshot hits flyers on every tier of both paths.

**All 30 car weapons hurt flyers,** the starting weapon of every car among them. That's why the tip may say so.

## How it's kept true

- `python3 harness/flyer_check.py` sets every Ready tower alone against 72 kite surfers: without upgrades and on each of the six tiers of both paths, 195 rounds. A tower the table calls a hitter has to hurt them, and one it says can't must not. Every car weapon gets a round too, and a second one if the driver didn't meet them. It takes about two minutes, GitHub's check runs it on a machine of its own, beside the other parts, and it fails with the tower and tier when a row is wrong.
- `python3 harness/harness.py flyers` tests that the game reads the table as it's meant, and the tip in a real round on Sunbreak Cay: not before wave 1, there before the first wave with flyers when nothing stands, still there with only Clamantha or a Whirlpool without Big gulp, gone with Big gulp or a water cannon, the car's weapons for somebody who brought four towers that can't, and never before the second wave with flyers.
- **"Hits" means:** in that round it did damage to a flyer or beat one. The tower stands on square 11 of Sunbreak Cay, beside the road the kites fly along. A "never" is what the round showed there on all 13 states of that tower, and for the Whirlpool, the ramp tower's kicks and Sublet the code says the same (`GurgleAct.cpp`, `KickerAct.cpp`).

## The F1 page "Flyers"

| Line | What it does |
|---|---|
| A kite on towers that hit flyers | The symbol, on |
| A tip before the first flyers, when no tower reaches them | The tip, on |
| Show that tip now | Shows it for eight seconds while you drive, whatever the round is doing |
| What the table says, next tower | Goes through `tower_flyers.csv` one tower at a time, with the reason |

## What wasn't checked

- **Nobody has seen it in the game.** The kite is drawn from shapes, without a picture file, and its places on the tiles and cards come from the numbers in the code. It compiled in Unreal 5.9 on a cloud machine. It wants a look on the PC: the towers page, the building view with five and with more than five kinds, the Whirlpool's paths, and the tip with the F1 line.
- The tip's place, on the left above the build hint, was chosen from the code. It may sit on something there.
- Merged towers have no kite.
