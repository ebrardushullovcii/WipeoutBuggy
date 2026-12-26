# The storm tide: the coast's big event

**An agent's idea from 23 December 2026, built on 26 December.** How it really works now, and in which wave, is in [water-shows.md](water-shows.md). The owner hasn't confirmed it. All numbers are first tries. What was checked and how is [at the end](#what-was-checked).

**In one line:** the moon comes closer to watch the surfing, and the sea comes with him.

![A surfer wave with the moon behind it](../art/map-coast/pieces/storm-tide/renders/ride.jpg)

![The island before and during the storm tide](storm-tide/before-and-after.jpg)

## The joke

Far out on the horizon sits **the Big Cheese**: the moon, made of cheese, and the most important surf judge there is. All round long you see his eyes over the edge of the sea, looking through binoculars. After wave 10 he has had enough of watching from so far away. He grabs his popcorn, sits down on his storm cloud like on a sofa and pulls it right up to the island.

He doesn't notice that he's the moon, and that the tide follows him. The sea rises 6 m, the beach is gone, and for one wave the surfers finally get what they've come for: real waves. They're terrible at it.

When it's over he holds up a card with your score, laughs until his popcorn flies all over the island, and shuffles back. It pays out in XP.

## What the player has to understand

Three things, and you see all three without reading anything:

1. **The beach is under water.** Your car surfs on it.
2. **Surfers come in on big waves** and land dizzy. Sweep them off before they land.
3. **Popcorn is XP.**

Nothing else changes. Same enemies, same towers, same goal.

## When

**Wave 21 of 30,** once per round, on every difficulty. The five-wave version doesn't have it.

- That's the wave that opens road 4, and road 4 has been called **High Tide** all along.
- Its enemies fit without any new rules: surfers surf, geese swim and kite surfers fly. No tower breakers or crowd carriers are in it.
- It lies halfway between the two bosses, in waves 8 and 15.

## Seeing it coming

There's no warning sign and no countdown. You can see it, if you look:

| From | What you see |
| --- | --- |
| Wave 1 | Only his eyes and binoculars over the horizon, north-east of the island |
| Wave 1 | **Barry,** a puffer fish on a post in front of the garage. He's the island's barometer. His needle points to SUNNY |
| Waves 4, 7 and 10 | Barry puffs up a little more each time: BREEZY, UH-OH, BATH TIME. By wave 10 he's as round as a ball |
| Before wave 11 | The usual pictures of who's coming show a surfer on a big wave |
| The sea rises | All seagulls fly inland, and you hear a very large "ooooh". That's enough for somebody who is looking the other way |

While the wave is on, the usual arrows still point to danger at the tank. Waves near the car get no arrow, as decided.

## How it runs

### He arrives: 14 seconds, right after wave 10

| Second | What happens |
| ---: | --- |
| 0 | The gulls take off. He puts down the binoculars and stands up |
| 1 to 12 | He slides closer on his cloud, from 1,500 to 520 m away. The sky behind him turns dark blue, the island itself stays bright |
| 2 to 14 | The sea rises from 0 to 6 m, slowly at first, at most 0.75 m a second. The four ships float up with it |
| 14 | He plumps down and reaches for his popcorn |

It happens between two waves, so you have time to watch and to build. **No tower can get wet:** the lowest of the 35 squares lies at 7.5 m. If you start wave 11 early, its first surfers wait until second 14.

### The wave: surfers on waves

- **A big wave rolls in** about every 3.5 seconds, 12 in total on medium, in turn from the four landing sides. Each side has two lanes, eight in total, shown on the map above.
- **Each one is 36 m wide and 4.5 m high,** carries 16 surfers on its crest and comes 110 m at 12 m/s. So you see it for 9 seconds before it lands.
- **At the shore it breaks** and throws everybody onto the grass. They tumble up to 8 m, are dizzy for 2 seconds and wet for 6. Then they walk to the tank like always. Wet surfers take more from Livewire, the lightning tower. That rule exists already.
- **The numbers stay the ones in `waves.csv`.** Only the way in is different: instead of walking the first 34 to 49 m, which takes them about 10 seconds, they surf for 9.

### What the car can do

- **Sweep them off.** Whoever stands on a wave has no hands free. Touch him at 9 m/s or faster and he's out, whatever his health. It counts as a hit by your car. That only goes for normal surfers, and only on the wave.
- **Jump.** Seen from the front, a wave is a ramp. From behind it's a soft hill.
- **Ride.** On the front of a wave the car is carried at 12 m/s, never sinks and fills its boost.
- **Go everywhere.** The towns' streets are 40 cm deep, so you still drive through them. The lighthouse hill is an island. Both small islands with loot lie less than a metre under water.

The waves never damage the car, the towers or the tank. If you don't feel like water, stay on land and fight there. The towers don't need you out there.

### He leaves: 10 seconds, when wave 11 is beaten

| Second | What happens |
| ---: | --- |
| 0 | He holds up his card: **3 to 10 points, one more for every 5 surfers you swept off a wave** |
| 1.5 | He laughs so hard that the popcorn flies. **Three giant pieces per point** rain onto the island, and float where there's still water |
| 3 to 13 | He shuffles back, and the sea falls to 0 again. The grass that was under water stays dark for a minute |
| 13 | He's back on the horizon, still holding your card. It stays there until the end of the round |

A piece of popcorn is worth 3 XP and lies there for 25 seconds, like other XP. So 9 to 30 pieces bring 27 to 90 XP. A normal player earns about 430 in that whole wave.

**In endless,** he comes back every fifth wave, in the first of the five. That's a copy of wave 13, with only surfers, geese and kites.

## Why it isn't the dam again

| | Storm tide, coast | Falling lake and flood, dam |
| --- | --- | --- |
| The water | Rises once, for one whole wave, then leaves | Falls in four steps and never comes back, except twice for 8 seconds |
| What it does to the map | Makes it smaller | Makes it bigger |
| Who brings it | A fan who only wants to watch | The final boss, who steals it |
| What it's for | Surfers ride waves, and you meet them on the water | New roads open, then a flood in the boss fight |
| How it ends | A score and a rain of popcorn | A last ride and a bursting dam |

## Rules for everything on the shore

| | Rule |
| --- | --- |
| **The car while the sea rises** | It starts to surf as soon as it's fast enough. If it stands still and the water gets deeper than 1.1 m, it's put back on land without damage |
| **Reset points** | Same rule as on the dam: only those at least 0.3 m above the water right now. At high water that's 15 of 30 |
| **Safe spots the car remembers** | Forget those that lie lower than 6.3 m when the sea starts to rise. The dam never needed that, because its lake only falls |
| **Surfers who are walking** | They wade through up to 0.9 m, as always. The whole dry island can be reached |
| **Car hunters** | Their geese paddle in beside the ships and come for you, also on the water, at their normal speed |
| **Kite surfers** | Unchanged |
| **Chests and XP** | Float on whichever is higher, ground or water |
| **Items you throw** | Those that land in the water float to the nearest shore |
| **The ships** | Rise and fall 6 m with the sea, only between waves. Drive up their ramps from the water and jump off |

**If surfing on water doesn't stay in the game,** the event still works: the car stays on land, the surfers land right in front of it, and the score counts the dizzy ones you hit in their first 2 seconds instead.

## What it takes

**One system for all maps.** The dam's falling lake needs the same thing: a water level that changes while you play. It's best built once, with a table for all maps. Suggested as `data/map_events.csv`:

| Name | Map | Wave | WaterM | RiseSeconds | FallSeconds | Arrive |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Coast_StormTide | Coast | 11 | 6 | 14 | 10 | Waves |

| Where | What |
| --- | --- |
| `ADriveMap::WaterLevel`, `ASea`, `BuggySim` | Move together every frame, as in [finale.md](../art/map-dam/finale.md#what-the-code-needs). The coast's shoreline at 6 m has to be measured once while loading |
| `data/ground-coast.bin.gz` | A second water stage: `Coast=[(1,.02),(11,6.),(12,.02)]` in `art/map-coast/source/grid.py`, then run it again |
| `RoundGame`, start of a wave | In wave 11, two groups of 8 share one wave and one lane. Lanes are in `art/map-coast/pieces/storm-tide/storm-tide.json` |
| `Crowd` | On the wave: the clip `Ride`, held by the wave. Landing: `KnockDown`, then `GetUp`, wet for 6 seconds |
| `RoundGame::DriveIntoSurfers` | Whoever is on a wave is out at 9 m/s |
| `ABirds::Scare` | Exists already. Let them land inland |

**Models** are finished, in [art/map-coast/pieces/storm-tide](../art/map-coast/pieces/storm-tide/README.md): the Big Cheese with his cloud, popcorn, binoculars and score cards, the big wave with places for 16 surfers, three pieces of popcorn, and Barry on his post.

**In steps, each works without the next:** 1. the sea rises and falls. 2. The Big Cheese and Barry. 3. Surfers on waves. 4. Sweeping them off, riding and jumping. 5. Score and popcorn.

**F1 menu, page "World":** height of the sea (0 to 8 m), "Storm tide now", "Send one wave", surfers per wave, speed of the waves, sweeping off on or off, popcorn per point, how close he comes and how dark the sky gets.

**Sounds:** a very large "ooooh", the sea rising (14 s), a wave rolling and breaking, munching from far away, the laugh, popcorn landing, and Barry letting out his air.

## What was checked

- **The land,** with the game's own walking grid: at 6 m, 65% of the island stays dry, in one piece plus the lighthouse hill. All of it can be reached on foot. At 7 m a part gets cut off, so 6 is close to the most the map can take.
- **The eight lanes** run over water at least 1 m deep up to 14 m from the shore, and stay clear of the ships and rocks. From where they end, surfers walk another 150 to 248 m to the tank.
- **How hard it is,** in simulated rounds with 600 on each side. Surfers start at the new shoreline, wet and dizzy for 2 seconds. Nobody is swept off, and the popcorn isn't counted:

| | Rounds won | Rounds lost in wave 11 | Tank health lost in wave 11 |
| --- | ---: | ---: | ---: |
| Medium, as today | 85% | 10 of 586 | 14 |
| Medium, storm tide | 84% | 8 of 586 | 11 |
| Hard, as today | 64% | 23 of 538 | 17 |
| Hard, storm tide | 66% | 7 of 538 | 17 |

So it's as hard as today without the car's new trick, and easier with it. That's fine for a highlight. If it gets too easy, put more surfers on each wave.

**Not checked:** nothing was tried in Unreal, and nobody has played it. The simulation still has everybody on the roads and knows nothing about swimming or waves. Whether surfing feels good enough to carry a whole wave has to be tried first.
