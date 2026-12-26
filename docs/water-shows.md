# The shows in the water: the storm tide and The Drop

**Built by an agent on 26 December 2026, on by default, not confirmed by the owner.** The water itself was in the game already, see [moving-water.md](moving-water.md). This adds what happens in it: the moon who judges the surfing on the coast, and the regatta that starts 115 years late in Redwater. The ideas are in [storm-tide.md](storm-tide.md) and [the-drop.md](the-drop.md). Where the numbers there differ from the ones here, these count.

Both come with the water: the storm tide in wave 21 on the coast, The Drop in wave 17 in Redwater, and in every fifth wave in endless.

## What changes how a round is played

Everything else is only something to look at and listen to. Each of these has its own F1 switch, so the owner can turn off one and keep the rest.

| | What happens | F1 switch |
|---|---|---|
| **Coast** | Up to 16 surfers share a wave, a new one every 3.5 seconds, at most 4 at once. Whoever already rides after the car stays there, and the rest of the crowd comes ashore as always. Riders can't fight while they ride. Then they fly off, are dizzy for 3 seconds and wet for 7, and walk to the tank over the open ground | Surfers come in on waves |
| | **The car takes a surfer off a wave with one touch,** whatever their health, from 9 m/s on. It counts as ramming | The car sweeps them off the waves |
| | A wave carries the car and fills its boost. Drive at it from behind and you take off. From the front you drive through | Waves carry the car and fill its boost |
| | **More XP:** for his 3 to 10 points the moon drops 3 pieces of popcorn each, worth 3 XP. That's 27 to 90 XP, once per storm tide | Popcorn is XP |
| **Redwater** | **Eight boats go round on the river.** They take half the health of every surfer they run over and throw them 12 m to the outer bank. Bosses and car hunters only get wet. It's nobody's weapon: nobody gets angry at the car for it and no upgrade adds to it, but a beaten surfer still pays XP | Boats knock over surfers in the river |
| | Everybody who reaches the river stops once and splashes for about 3 seconds | Surfers stop at the river and splash |
| | **The wave's chests ride on boats, and there's one more.** They're on board from the start of the wave and show up with the boats. Come within 4 m and the rower throws it into the car. What you don't catch waits at the start arch afterwards | The wave's chests ride on boats, Chests on top of the wave's own |
| | The waves behind the boats are small ramps | Waves behind the boats are ramps |
| **Garage** | The ninth hat, Moon cheese, can be won: 10 points from the Big Cheese in one round | none |

One point more for every 5 swept surfers, so 10 points take 35.

No road is blocked, and nothing here hurts the car or the tank.

## What you see

- **The Big Cheese** peeks over the horizon all round long. He slides up to the island with the tide while the sky turns dark blue. Afterwards he shows his card, laughs until the popcorn flies, and shuffles back.
- **Barry,** the barometer in front of the garage, puffs himself up seven, four and one wave before it comes, and pops when it's over.
- **The drop** on the giant tap grows a little with every wave and wobbles when the tank is hit in the wave before. Then it falls, a crown of water stands where it lands, and springs burst out of the sand.
- **The regatta:** eight boats with eight skeletons in eight hats. They sit up, row, cheer, look for their heads after a bump, and lie down again. **Boats hop over the car** when it's in their way, and dive when it comes down on them from above. The car feels nothing of it. "Boats hop over the car, or dive under it" on the F1 page turns that off, then they go through it.
- **Afterwards** the tap slurps it all up in one long column, and the marigolds stand bigger until the round ends.

## Where it is

| File | What's in it |
|---|---|
| `WaterShow.h`, `.cpp` | What both have in common: the water's clock, sounds, solid pieces, the saved round, and the starter that puts the right show on its map |
| `StormTide.h`, `.cpp` | The coast, and the F1 page "Storm tide show" |
| `DropShow.h`, `.cpp` | Redwater, and the F1 page "The Drop show" |
| `data/storm_lanes.csv` | The eight ways of the waves, two for each road |
| `data/regatta_river.csv` | The lap of the boats, 300 points |
| `Game/Tools/export_shows.py`, `bake_shows.py`, `build_shows.py`, `Import-Shows.ps1` | From the Blender files in `art/map-coast/pieces/storm-tide` and `art/map-redwater/pieces/the-drop` to Unreal |

Small edits in other files: `LootField.h` gives the wave's chests away, `RoundSave.cpp` keeps the points and the chests, `Surprises.cpp` draws the chests on the boats, `TankHats` counts the goal, `RoundPreload.cpp` and `GameData.cpp` load the new lists.

If even one of its models or its table is missing, the whole show stays away, and the water comes and goes as before. The F1 page and the log say so.

## Saving and starting over

- The game saves a round the moment a wave is beaten, which is before the show gives out its points, popcorn and chests. The save remembers that it still owes them, and they come when the round goes on.
- Popcorn that nobody picked up yet flies once more.
- Starting over during high water gives nothing. The show waits until the water belongs to the new round.
- Chests that already lie at the start arch come back after a save, like every other chest in the game.

`harness.py saves` checks the first three and the chests on the boats.

## What it costs

The search for riders runs ten times a second and only while a wave has free places. Popcorn looks up its ground once. Boats and rowers cast no shadows, because everything that moves needs new ones in every picture. "The boats cast shadows" on the F1 page turns them on.

## Put it in

`.\Import-Shows.ps1` builds everything from the Blender files. The finished files are also in the project's shared folder, in `water-shows`, with their checksums.

- All models use the material `M_Show`. It allows instances, and Nanite is off for all of them, because the moving ones bend with a picture of their bones.
- The sounds are already in `art/sound/sounds.csv`. Once this code is in, their names pass the game's filter, so the next sound import brings them along.

## Try it

F1, group **Maps**. Both pages have the same first lines: what is happening right now, start it, end it.

1. **Coast:** "Storm tide now", then drive out onto the water. "Send one wave with 16 surfers" sends one down the lane closest to you. "It's over: score and popcorn now" ends it.
2. **Redwater:** "Drop now", wait 18 seconds and drive along the river. "One more chest on a boat" gives you something to catch. Stop in the river and the next boat hops over you, or press "The closest boat hops".
3. **"Show what the wheels feel"** draws the solid part of the waves.

**With the robot:** `-RoundTest=car -Waves=Normal -FromWave=21` on the coast, 17 in Redwater. The log then has one line with what happened, like "Storm tide: 412 surfers came on 27 waves, 38 were swept off, 10 points". `harness/scenarios/water-shows.txt` plays whole rounds with and without the shows.
