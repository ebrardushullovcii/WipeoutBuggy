# The falling lake and the last minute

How the giant dam changes during its 15 waves, and what happens at the end. For whoever builds it in Unreal. All positions are markers in **map-dam.blend**. The last 50 seconds are also in [finale.json](finale.json): water level, breaking wave and surfboard over time.

**The story in one line:** the king steals the lake to make the ultimate wave, and in the end you're the one who rides it.

## 1. The falling lake

### When and how much

| After you beat wave | Lake falls | King's wave grows | What comes up |
| ---: | --- | --- | --- |
| at the start | stands at 20 m | 14 m | |
| 3 | 20 → 15 m | 14 → 28 m | Road 2, 5 tower squares |
| 6 | 15 → 10 m | 28 → 46 m | Road 3, the town's streets |
| 10 | 10 → 5 m | 46 → 66 m | Road 4, the last 2 tower squares |
| during 15 | 5 m → empty | 66 → 90 m | The whole lake floor |

It falls **right after a wave is beaten**, not when the next one starts. So it's quiet, you have time to watch, and you can already build at the new road.

### One fall, 14 seconds

| Second | What you see | What you hear |
| ---: | --- | --- |
| 0 | The dam's horn sounds. Rings spread over the whole lake | A long, deep horn |
| 1 | Far away the king takes a sip: his wave sucks in water at its foot | A giant slurp through a straw |
| 2 to 14 | The lake falls 5 m, slowly at first, fastest in the middle (about 0.6 m a second), slowly at the end. His wave grows at the same time | Gurgling, water running off, the far rumble gets one step louder |
| 14 | The new road's flags pop up, the new tower squares flash once | `road_open`, then a burp from far away |

- **You can't skip or stop it.** If you start the next wave before it's over, the other roads begin and the new road's first surfers wait until second 14.
- The ground that was under water stays dark and wet, with puddles, and dries over a minute.
- The king's wave is never still: it breathes by 2% every 9 seconds, and foam keeps running down from its crest.

### What happens to everything on the shore

| | Rule |
| --- | --- |
| **Surfers** | None are alive between waves. Roads never go below the lake of their stage. Surfers who leave the road have to walk around the water. Kite surfers fly over whichever is higher, land or lake |
| **Towers** | None can ever stand under water. A square can be built on once its ground is above the lake: `dry_from_wave` on the marker, `FromWave` in the data. Before that it shows as a pale outline under water with "from wave 4" |
| **Your car** | A falling lake can't hurt or reset it, the water only gets shallower. If it stands on a roof or an island, it can simply drive down afterwards |
| **XP drops** | They float. Each frame, put them on the ground or the lake, whichever is higher |
| **Loot** | All 12 places are above the full lake |
| **The Plughole** | Its floor is 0.6 m above the full lake, so it always works |

### Which reset points count

**A reset point counts when it is at least 0.3 m above the lake right now.** That one rule also works while the lake is falling. In wave 1 that leaves 25 of 30, from wave 4 on 28, and from wave 7 on all.

The car first goes back to its own last safe spots. They stay safe, because the lake only ever falls. Clear them when a round starts again.

### What the code needs

- `ADriveMap::WaterLevel` and `ASea` have to move together.
- `BuggySim` copies the water level once at the start. It has to follow every frame.
- `ASea::FeelGround` measures the ground once, and only down to 9 m below the water. The lake floor is up to 17.4 m deep, so it needs 20 m.
- Depth and shoreline are different at every stage. Measuring the ground once and working out the four shorelines while loading avoids a hitch in the middle of a round.
- `ABuggyPawn::Recover` looks for the nearest marker and needs the rule above.
- When the lake is empty, hide the sea, its foam and its sounds.

## 2. Wave 15, from the start to his fall

He already shows himself after wave 14: a tiny figure on the crest, waving.

| Second | What you see | What you hear |
| ---: | --- | --- |
| 0 | You start the wave. Surfers come down all four roads. The king tips over the edge and rides down the face of his wave (`KingPath`, clip `Ride`) | The battle music drops out. Only the deep rumble and one held note |
| 4 | He dives into the last pool at `KingEntrance`. A 20 m splash, then nothing | Splash, silence |
| 5 | **Only his crown circles in the pool, like a shark fin** (clip `Entrance` starts) | Two low notes, faster and faster |
| 6.9 | He shoots up. Within 3 seconds the pool and the rest of the lake are sucked away. The wave behind him grows to 90 m | A roar of water, then the boss music at full |
| 9 | He surges to the start of his road at 8 m/s | |
| 15 | On the road, at 2.4 m/s. He needs 142 seconds to the tank | |

The camera stays with the driver the whole time. An arrow points to him from second 0.

**The wave behind him** stands still at the north end. It never reaches towers or roads. It shows how he is doing:

| His health | The ultimate wave | Light |
| --- | --- | --- |
| Full | Stands tall and breathes | Clear |
| Below 66% | Trembles. Pieces of the crest fall off | A little greener, as if the sun shone through water |
| Below 33% | Leans forward over the lake floor and rumbles with each of his plunges | Its shadow lies over the lake floor, about 15% darker. Roads and surfers stay easy to see |

**The four old bosses come back.** Each has 30% of its health, and they come one after the other:

| Second | Boss | Road |
| ---: | --- | ---: |
| 40 | Surf van | 1 |
| 60 | Kite captain | 2 |
| 80 | Board giant | 3 |
| 100 | Shark rider | 2 |

In 200 simulated rounds on medium and 150 on hard, that didn't change how hard the wave is. Wins with the car, mixed and with towers: medium 81/81/72% before and 79/83/76% after, hard 61/56/36% and 59/58/39%. It takes four rows in `waves.csv` and a new column for the share of health, 1 everywhere else. The round still ends when the king falls.

**The lake floods back twice,** when he drops below 66% and below 33%. One of his plunges makes the big wave slop over.

- The water rises to 9 m in 2 seconds, stays for 8 and runs off in 2. Not 10 m: then the two squares below would have to stand so high that the king's road tilts. At the start of the King's Road it's 3 m deep.
- Your car surfs on it, see [below](#5-surfing-on-water). **Without surfing, leave the flood out,** because it would only reset cars.
- Surfers on the road grab their boards and keep coming at the same speed, at the height of the water. The king wades through it.
- The two Throne view squares stand at 9.5 m, so they stay dry, and so do all 30 reset points. The first 64 m of the King's Road go under. Don't raise the squares to 10.4 m or more: then the ground beside the King's Road gets too uneven for him.

**His last stand** is the final third of the road. Six tower squares reach it.

## 3. You win: the last 50 seconds

**The round is won when his health reaches zero, even if other surfers are still there.** Today the game waits until everyone is gone. From here on nothing can hurt the car, the tank or a tower.

Zero is the moment he is beaten. His clip is `Wipeout`.

| Second | What you see | What you hear |
| ---: | --- | --- |
| 0 | Half a second at 30% speed. All other surfers stop, drop their arms and turn to the wave. The camera cuts to him from the front, low, with the wave filling everything behind him | The music stops mid-bar |
| 0.8 | **Pop.** His pink plug flies off in a high arc | A dry pop. Then only wind |
| 0.8 to 3.4 | His own wave drains, he goes round twice. Behind him the big one starts to sag | A bathtub emptying |
| 2.4 | The ultimate wave tips over and starts to move | A rumble you feel before you hear it |
| 3.4 | He lands in an ankle-deep puddle and fights for his life | Splash, panic, then one small "oh" |
| 5.7 | The crown drops onto his head | Clonk |
| 6.2 | He waves shyly. The shadow of the wave slides over him. He looks up | |
| 7.0 | White foam fills the picture | The wave breaks, the loudest sound in the game |
| 7.6 | **The foam clears. You're on the wave, your car on his golden surfboard with the red carpet.** Whatever car you drive, wherever you were | The surf rock theme starts with its best part |
| 12 to 21 | Round the Plughole, which is swallowing the lake in a huge whirlpool. All the surfers ride with you and cheer. They finally got their wave | Cheering, `tsunami_ride` |
| 27 to 29 | Over the roofs of the sunken town. Only the striped awnings show | Awnings slapping |
| 31 to 34 | Past the tank. It cheers with its goggles up. The king floats by in his seahorse ring | The tank's happy gurgle |
| 35 | Cracks run along the wall in front of you, and the first jets of water shoot out | Deep cracking, faster and faster |
| 38.6 | Up the dam and off the top. **The dam bursts behind you.** It's only to look at, nothing touches the car | The music holds its breath |
| 39.6 | At the highest point, 49 m up, the picture freezes into a postcard: the car, the board, the sun, the lake | A camera click, then the last chord |
| 41.8 | The results appear on the back of the [postcard](postcards) | `Win` |

**The ride**

- It follows `VictoryRide`: 1,035 m in 34 seconds at up to 31 m/s, with a 76 m jump at the end. The tightest curve has a radius of 44 m.
- **Your keys still work, but you can't fail.** A and D slide the board up to 8 m to each side, W and S do flips off the dam.
- **There are things to collect:** rings on the water and surfers who want a lift, about one every 2 seconds, left and right of the path. Each gives extra garage points, and the postcard shows how many you got. Missing them costs nothing.
- Holding a key for a second skips to the postcard. After the first win it can be skipped right away.
- Put his low wave ([`kings-ride-wave`](../bosses/surfer-king#the-wave-under-his-board), 15 m wide) under the board, facing the way you ride. The one he throws at you is too tall and comes up through the deck. So it looks like a wave everywhere, also where the flood is flat.

**The water**

- The breaking wave is the same model as before. Its foot moves south from the north end to the dam in 18 seconds, while it shrinks from 90 m to nothing. `breaking_wave_foot_y_height` has the values.
- The lake comes back behind it. For the game that's still one water level: from the empty floor to 26.5 m between second 7 and 7.6, while the foam fills the picture. So there is water under the board from the first moment on. Foam at the wave's foot hides that the low spots fill first.
- 26.5 m covers the town and wets the tank's feet. The board stays at least 0.6 m above the ground all the way and 31 m away from anything that sticks out of the water.
- From second 43 the Plughole swallows everything. After 14 seconds the lake is empty, behind the results.

**If you play on in endless mode,** the lake stays empty, all four roads are open and the horizon is clear. The king sits in his puddle at `KingEntrance`, only to look at, and waves when you drive past.

## 4. If he wins

**The tank bursts in wave 15.** He gets the drop he was missing. 9 seconds, and a key skips it.

| Second | What you see | What you hear |
| ---: | --- | --- |
| 0 | The tank bursts, as on every map. Its water runs down the King's Road, straight to the big wave | `TankBurst` |
| 2.5 | The wave drinks it, grows from 90 to 110 m and gets a crown of foam | One last sip |
| 4 | The king stands on its crest with his arms up. All surfers cheer and run towards it | Fanfare, badly played |
| 5.5 | It rolls over the lake, the roads and you. The picture fills with foam | |
| 7.5 | From behind the dam: the wave comes over the top, the king in front | `Lose` |
| 9 | A postcard: the king on his wave, his thumb over half the lens. "Wish you were here. K." Then the results. Both cards are in [`postcards`](postcards) | Camera click |

**The tank bursts before wave 15:** the normal ending. But his wave at the horizon jumps up to its next height, and you hear a far cheer. So you always see what the tank was good for.

**Your car is wrecked:** the normal ending. The wave stays where it is.

## 5. Surfing on water

Decided for every map, not only this one. Nothing of it has been tried in the game yet, so the numbers are starting values.

- **On:** above 9 m/s, a surfboard ([`car-boards`](../car-boards)) flips under the wheels and the water carries the car like ground. In shallow water nothing changes.
- **Off:** below 7 m/s the car sinks, and is put back on shore as today.
- **Feel:** slippery, with wide drifts and a wake. Boost and jumps work. A car that lands from a jump above 9 m/s surfs right away.
- **Code:** in `BuggySim`, a wheel whose ground lies under water takes the water's surface as its ground while surfing. A wheel over water too deep to find any ground needs the same. `ABuggyPawn::WatchForTrouble` measures `WaterDepth`, which must be 0 while surfing, and must not save safe spots on the water.
- **Bosses, waves and the falling lake** move the water, so read its height every frame.
- With the test car and the full lake as ground, 3.7% of drives at 76 km/h end in a hard stop, and none in the water.

## 6. What is still missing

| | What |
| --- | --- |
| **Sounds** | Dam horn, the king's sip and burp, falling lake (14 s), far wave rumble in five steps, two-note crown theme, plug pop, wave break, whirlpool, badly played fanfare, camera click. The king's own sounds don't exist yet either |
| **Music** | The ride, 34 seconds, ending on a chord at the postcard |
| **Models** | Rings and surfers for the last ride, cracks and water jets for the bursting dam. A foam front for the breaking wave, a whirlpool for the Plughole. His golden board and his plug come with the king |

**For the F1 menu:** lake level, a button for each stage, height of the king's wave, his health in thirds, "beat the king" and "lose the tank", and the speed of the last ride. Also one button for each old boss, "flood now" and the flood's height, things to collect on or off, and "burst the dam". On the driving page: surfing on or off, the speeds where it starts and ends, and how slippery it is.

**To build it in steps:** 1. the falling lake, 2. the wave that grows, 3. the king's entrance, 4. the ride, 5. losing, 6. the old bosses, 7. surfing, 8. the flood. Each step already works without the next.

None of this has been tried in the game yet. The times are my starting values, except the ones from his finished clips.
