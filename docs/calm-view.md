# Seeing the road with six weapons

The owner played on 23 December 2026 and felt there was too much around the car, like the rubber ducks: things should be much smaller, and circle higher above the car instead of standing on the ground. Big shows belong to very late in a round. How that's done here, and the numbers, are agents' choices. **Nobody has tried it in the game yet.** Damage and reach are the same as before.

![Six weapons at level 1, 3 and 5, before and now, from the driver's camera](calm-view/six-weapons.jpg)

## What's different

1. **Small first.** At level 1 ducks and sharks are 42% as big as before, at level 5 60%. The flamingo, seagulls, crabs, coconuts, boomerangs and meteors shrink less, to 65% and 77%. Mini evolutions and merges keep their size.
2. **Out of the way.**
   - Ducks march in a circle in the air above the car. When one attacks, it dives to the ground.
   - Sharks swim beside the car, not in front of it.
   - The flamingo rises over the road when it passes in front of the car, and still hits whoever is below.
   - Seagulls circle higher, around the car itself.
   - The octopus keeps its waiting arms at the sides and behind the car. All its arms are slimmer.
   - The disco dancer is small and dances above the driver's view. Only the lights are as wide as the party.
   - The personal wave is lower.
3. **The road shows through.** All weapons together may cover 10% of the road ahead in the first third of a round, 20% in the second and 30% after that. If it's more, everything in front of the road gets see-through until it fits, but never below 15%. That goes for mini evolutions, merges and every weapon added later too. Things right in front of the camera fade as well.

"The road ahead" is a strip 6 m wide, from 6 to 40 m in front of the car, along the way it's turning into. Endless mode counts as late.

## Measured

Two simulated drives of 24 seconds with turns and a crowd, with the real models from the driver's camera. In the worst 5% of moments the weapons cover at least this much:

| | Road before | Road now | Picture before | Picture now |
|---|---:|---:|---:|---:|
| Six close weapons, level 1 | 41% | 10% | 8% | 3% |
| Six close weapons, level 3 | 44% | 20% | 15% | 8% |
| Six close weapons, level 5 | 66% | 30% | 25% | 19% |
| Six that fly and bounce, level 1 | 23% | 10% | 4% | 4% |
| Six that fly and bounce, level 3 | 67% | 20% | 15% | 10% |
| Six that fly and bounce, level 5 | 96% | 30% | 47% | 28% |
| Four mini evolutions and merges, ducks and sharks | 91% | 30% | 41% | 32% |

Close: ducks, sharks, flamingo, octopus, disco ball, personal wave. Flying: beach ball, boomerang, bubbles, seagulls, lightning, UFO.

One weapon at level 5, worst 5% of moments:

| | Road before | Road now |
|---|---:|---:|
| Rubber ducks | 54% | 0% |
| Sharks | 16% | 0% |
| Flamingo | 24% | 6% |
| Octopus | 50% | 30% |
| Beach ball | 96% | 30% |
| Boomerang | 58% | 30% |
| Bubbles | 62% | 30% |
| Dinosaur boots | 72% | 30% |
| Fire tornado | 99% | 30% |
| Tsunami | 100% | 30% |

- The measurement fades at once and exactly to the limit. The game fades within a few tenths of a second and works with boxes around the models, so it will be close to the limit, not exactly on it.
- Of the mini evolutions and merges, 28 were measured, at typical places instead of the ones the game would pick. The other 13 weren't, but they go through the same fading: Frying Pan, Spare Sheets, Day Out, Loose Screws, It's Catching, Hall of Mirrors, Finders Keepers, Bubble Wrap, Ghost army, Pinball, Crab bombers, Slip and slide and Flamingo blender.

## Try it

F1, page **Driver's view.** The first line switches between this and how it was on 23 December. Below it are the three limits, how much stays of what fades, the five sizes, and how much of the road the weapons cover right now. The numbers are `ViewSizeLevel1` to `5`, `ViewMostEarly`, `ViewMostMiddle`, `ViewMostLate` and `ViewLeast` in [rules.csv](../data/rules.csv).

The disco ball's lights are a piece of their own now, `Disco_Lights`. Until the weapons are baked and imported again, the disco ball looks as before.

## For new weapons

Draw them with `Put()` like the others, and they fade by themselves. What `AFxField` draws doesn't. Aim for this much on their own, in the worst moments:

| Level | Picture | Road ahead |
|---|---:|---:|
| 1 and 2 | 1.5% | 3% |
| 3 and 4 | 3% | 6% |
| 5 | 5% | 10% |
| Mini evolutions and merges | 8% | 15% |
