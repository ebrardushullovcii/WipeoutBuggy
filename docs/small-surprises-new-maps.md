# Small surprises on the five new maps

Ten jokes of 10 to 18 seconds for the ship, the corn field, the airport, the ski valley and the moon, two per map. The sketches and model guides are in [art/small-surprises/new-maps](../art/small-surprises/new-maps/README.md). The rules are those of [the first six](more-surprises.md#six-small-surprises): won by reacting, a miss costs nothing, the fight goes on.

**All ten are in the game's code.**

## What was tried, and what wasn't

- **Built** with Unreal 5.9 on Linux (Clang), without errors or warnings in these files. **Never compiled with Visual Studio.** The check for names that stop it (`hidden_names.py`) found nothing in them.
- **Played by the robot** without pictures, each on its own map: started from the menu, left alone once, and once with the car put where the arrow points. And whole rounds on all five maps with the game's own clock, where both surprises of each map came by themselves, in shuffled order, with no crash.
- **The first five:** a miss paid nothing and took nothing. A catch paid 10 XP per mouse, 40 XP for the cow and a quarter of the car's health for the soup. The goose gathered five surfers and cleared "a flight of 5". The towels rolled up four surfers and let them go after 9 seconds. **No rolling bundle met anybody in these runs, so bowling surfers over has never run.**
- **Abandon Pool!** paid 30 XP for the nudge and ended 4.6 seconds after its start. Left alone it ended after 14 seconds.
- **Hot Buttered** popped a cob with one surfer beside it ("1 buttered"). In another run no surfer came within 3 m of a cob in its 16 seconds: the cobs stand at the edge of the lane, and their popcorn reaches half of it. **Boarding Denied** flattened 12 and 10 surfers with its three boards in two runs, and 2 in each of three others.
- **Mint Condition** stopped five surfers at the floss, and the twang sent all five back down the road. With nobody left alive there it said so.
- **Loose Change** hooked three surfers onto a chair of the lift, 118 m from the car, paid 10 XP for the one the robot's own weapons had left alive, and put him back on his piste. Left alone it ended after 12 seconds. On the coast, where there is no lift, it hung its bench of plain shapes in the air, and the robot drove beneath two riders by itself.
- **The robot fights while all this runs.** So how many surfers a cob or a board alone takes out of a wave was not measured, and neither was it checked apart from the robot's own kills that theirs go into the round's count. They hurt the way the Plughole's lost things do. **Hot Buttered and Boarding Denied need balance runs.**
- **Nobody has seen any of it on the cloud machine**, which has no graphics card. Everything ran as plain shapes there, because the models weren't imported on that machine. **The code that shows the models has never run there.** Sizes, headings, heights and clip times come from the model guides and need a look on the PC.
- **No frame times were measured.**
- **The harness** builds with all ten (`harness.py build`). No scenario there plays them.

## The ten

| | Map | What happens | You win by | You get |
|---|---|---|---|---|
| **Crater Mice** | Moon | Three mice in space suits open holes near the car and look out of them in turns | Tapping a helmet with the car while the mouse is up | 10 XP per mouse |
| **Mint Condition** | Moon | Dental floss is strung across the road ahead, from its box to a pick. Up to five surfers stop behind it | Driving through the floss. It twangs and flings everybody who waits there 10 m back down the road | The surfers lose 10 m and a few seconds. No XP |
| **Return to Sender** | Corn field | The UFO comes with its cow and lets her sink into a lit circle ahead of the car | Being in the circle when she is down at roof height. She bounces off the roof back into the saucer | 40 XP |
| **Hot Buttered** | Corn field | Three hot cobs grow at the roadside ahead, on both sides in turn | Clipping a cob while surfers pass it. It pops | Every ordinary surfer within 4 m is knocked over and loses half a basic surfer's health |
| **Soup to Go** | Ski valley | The rescue dog skis down the road ahead of the car with a mug of soup and drinks it | Pulling up beside him before the mug is empty | 25% of the car's full health |
| **Loose Change** | Ski valley | A chair of the lift hooks up to three surfers off the piste. They hang from its footrest upside down | Driving beneath one of them | 10 XP per rider, 30 at most |
| **Goose Control** | Airport | A goose in a safety vest waves two glowing wands ahead of the car. Up to five surfers nearby get cardboard wings and queue up behind him | Driving under a wand. He clears the flight, and it follows the car for the rest of the 15 seconds | Five surfers that run where you lead them, past your towers |
| **Boarding Denied** | Airport | A carry-on gate stands on the road ahead, with three surfboards jammed into it | Ramming the stack. The boards shoot out the other side, fanned out | Every ordinary surfer a board meets is knocked over and loses half a basic surfer's health |
| **Reserved** | Ship | Loungers unfold under up to four surfers near the car, and the towels roll them up | Clipping a lounger. Its bundle rolls 10 m across the deck and sits everybody in its way down | The bowled-over surfers lose a few seconds. No XP |
| **Abandon Pool!** | Ship | A duck captain marches three ducklings in a circle ahead of the car. A fourth stands lost in the middle | Nudging the lost one with the car. It hops into line, and the captain salutes | 30 XP |

Missed mice duck for good after 18 seconds. A missed cow lands, sits whoever stood in the circle down without hurting them, and is beamed back up. The dog keeps the leftovers. A goose nobody passes packs up, and his queue walks on. Sunbathers nobody clips are let out of their towels after 9 seconds. The parade marches off without its fourth. Cobs nobody clips sink back, the gate folds up with its boards, the floss is packed away and its queue walks on, and the chair puts its riders back where it took them.

**Goose Control, Reserved, Mint Condition and Loose Change hold surfers for up to 15, 9, 10 and 12 seconds, also on a miss.** That helps the player a little, like a decoy does. None of the four hurts anybody.

**Hot Buttered and Boarding Denied hurt surfers.** A hit costs half the health a basic surfer has in that wave (`ButteredDamage`, `DeniedDamage`), and counts like something thrown from the car, the way the Plughole's lost things do: a kill is the player's kill, with its XP. A surfer is hit once per cob, and once by the boards, whichever of the three meets him.

None of them has a fixed place. Each one looks for free, level ground near the car when it starts, or for the open road closest to it, and Loose Change for the lift's chair closest to the car that hangs low. So a changed map can't break one, and no coordinates are in the code.

### Where the code differs from the model guides

The guides call their timings "proposed starting values". The code keeps what the owner was shown in the sketches and leaves the rest to the F1 menu:

- **Crater Mice:** the mice come up and duck in turns (2.6 s up, 1.4 s down) instead of all three staying up for 17 seconds, so "before it ducks" is true. `Mouse_Bonk` plays where the guide says.
- **Return to Sender:** the cow sinks once, over 5 seconds, instead of dipping three times. The saucer comes from the side and not from the first crop circle. **The map's own saucer and its light are hidden while this one flies**, and shown again on every way out: at the end, and when the wave or the round ends early. The map's 26 cows are one mesh, `Cow`, and stay. Should one of them hang in the air within 15 m of the map's saucer, she shrinks to nothing with it and comes back with it. On the cloud's copy of the map none does: no cow is within 60 m of the saucer.
- **Soup to Go:** he skis at 11 m/s instead of 8, and turns round at the end of the road.
- **Goose Control:** the surfers queue up behind the goose and wait, instead of running circles behind him. Their boards stay in their hands: the code has no way to hide a board.
- **Reserved:** the loungers are plain shapes also when the towels are models, because the ship's own loungers are part of the map and no model the game can place. They unfold where the surfers are, instead of the surfers walking to them. A rolling passenger tumbles head over heels inside his towel: the crowd can turn a surfer around one axis only, so he can't spin around his own length. And `ReservedLeanDegrees` is in F1 because nobody has seen whether he leans the right way.
- **Abandon Pool!:** the parade marches in a circle of 7 m around the lost duckling instead of in a line along the pool, so all of it stays on the free deck that was found for it, wherever on the ship that is.
- **Hot Buttered:** the cobs stand 4.2 m from the middle of the road and 9 m apart, on both sides in turn, and not in the crop's rows. The car clips one from 2.4 m. A hit costs health on top of the knock-down.
- **Boarding Denied:** no surfer peers out from behind the pile, because the code has no way to hide his board. The gate stands in the middle of the road and looks at the car. A hit costs health on top of the wipeout.
- **Mint Condition:** the surfers queue up at one place 3.5 m before the floss instead of standing 1.53 m apart behind it, and keep their boards. Whoever hasn't got within 9 m of that place when it twangs just walks on.
- **Loose Change:** the lift is 30 to 110 m away from the pistes, so no surfer ever passes a chair. The chair hooks the up to three closest ordinary surfers from as far as 150 m, and they fly up to it in a bow within a second. At the end they fly back the same way, to where they stood, instead of being dropped under the chair: off the piste they would have no way to walk on. The chair it takes is the one closest to the car, where one that hangs higher or lower than 4.2 m counts as farther away. Their boards stay in their hands.

## Numbers

All in `data/surprises.csv`, at the end, and every one is a line in the F1 menu.

| Name | Value | |
|---|---:|---|
| `MiceSeconds`, `MiceCount`, `MiceXp` | 18, 3, 10 | How long, how many, XP each |
| `MiceUpSeconds`, `MiceDownSeconds` | 2.6, 1.4 | A mouse's turn up and down |
| `MiceTapMetres`, `MiceApartMetres` | 2.6, 14 | How close the car has to come, and from hole to hole |
| `CowSeconds`, `CowFallSeconds` | 12, 5 | All of it, and her way down |
| `CowHighMetres`, `CowCircleMetres`, `CowAwayMetres` | 12, 5, 35 | The saucer's height, the circle from middle to rim, how far ahead it appears |
| `CowXp` | 40 | |
| `SoupSeconds`, `SoupHeal` | 15, 0.25 | How long the soup lasts, and the share of full health |
| `SoupDogSpeed`, `SoupReachMetres`, `SoupLeadMetres` | 11, 3.5, 25 | His speed, how close you have to come, how far ahead he starts |
| `GooseSeconds`, `GooseFlight` | 15, 5 | All of it, and how many get wings |
| `GooseAwayMetres`, `GooseReachMetres`, `GooseCallMetres` | 30, 2.4, 45 | How far ahead he stands, how close to the ground under a wand the car has to come, from how far he calls surfers |
| `GooseSpeed` | 1.5 | How many times their usual speed the flight runs after the car |
| `ReservedSeconds`, `ReservedCount` | 10, 4 | All of it, and how many loungers |
| `ReservedCallMetres`, `ReservedReachMetres` | 40, 2.6 | How close to the car a surfer has to be to get one, and how close the car has to come to clip it |
| `ReservedRollSpeed`, `ReservedRollSeconds`, `ReservedLeanDegrees` | 12, 0.8, 49 | A bundle's speed in m/s and its time, and how far back a sunbather leans |
| `PoolSeconds`, `PoolXp` | 14, 30 | All of it, and what the nudge pays |
| `PoolReachMetres`, `PoolAwayMetres`, `PoolRingMetres`, `PoolWalkSpeed` | 2.6, 30, 7, 2 | How close the car has to come to the lost one, how far ahead the parade is, its circle from middle to rim, and its speed in m/s |
| `ButteredSeconds`, `ButteredCobs` | 16, 3 | All of it, and how many cobs |
| `ButteredApartMetres`, `ButteredLeadMetres`, `ButteredReachMetres` | 9, 25, 2.4 | From cob to cob, how far ahead the first stands, how close the car has to come |
| `ButteredBlastMetres`, `ButteredDamage` | 4, 0.5 | How far the popcorn reaches, and the share of a basic surfer's health it costs |
| `DeniedSeconds`, `DeniedLeadMetres` | 12, 28 | All of it, and how far ahead the gate stands |
| `DeniedBoardSpeed`, `DeniedBoardSeconds`, `DeniedDamage` | 24, 0.8, 0.5 | A board's speed in m/s and its time, and the share of a basic surfer's health it costs |
| `MintSeconds`, `MintCount`, `MintBackMetres` | 10, 5, 10 | All of it, how many wait at the floss, how far back the twang flings them |
| `MintLeadMetres`, `MintCallMetres` | 25, 40 | How far ahead the floss is, and from how far it stops surfers |
| `LooseSeconds`, `LooseCount`, `LooseXp` | 12, 3, 10 | All of it, how many riders, XP each |
| `LooseReachMetres`, `LooseCallMetres`, `LooseAwayMetres` | 2.2, 150, 150 | How close to the ground beneath a rider the car has to come, from how far the chair catches surfers, how far from the car the chair may be |

**The balance:** a map's two pay 30 XP and nothing (moon), 40 XP and a few hurt surfers (corn field), a quarter of the car's health and 30 XP (ski valley), nothing and a few hurt surfers (airport), nothing and 30 XP (ship), each once in a round of 30 waves. The soup heals a car that is still alive, and never above full. **What a popped cob and the three boards take out of a wave has to be measured in balance runs.** A board flies 19 m and is 7.4 m wide, so on a full road the three can meet a few dozen surfers. Half a basic surfer's health doesn't finish a healthy one, but it finishes whoever the towers have worked on.

## When they come

The clock of the first six runs them: the first of a map in wave 9, the second in wave 25, 15 seconds into the wave, shuffled per round (`SmallFirstWave`, `SmallSecondWave`, `SmallStartSeconds`). A map with only one so far gets it in wave 9.

**A wave with a boss or with the map's big event is left out**, and so is the time while that event runs. This is new in `ASurprises::IsQuietWave`, and it also holds for the runaway chest on the new maps. The big events are in waves 17 to 21 (`data/map_events.csv`), so with today's waves nothing meets.

## Models and plain shapes

Each one shows its models when they are imported, and plain shapes when they aren't: cubes, balls, cones and cylinders in the colours of the thing, enough to play and test it. The F1 menu says which it is, and can ask for shapes anyway.

**To import the models on the PC:**

1. Copy the ten `.glb` files from their folders under `art/small-surprises/new-maps` into `Game\ArtCache\weapons\glb`.
2. `Game\Tools\Import-Weapons.ps1 -Step bake`, then `-Step import`. Their `PIECES` are in `bake_props.py`, as the guides give them. `verify.py` passed for all ten.

| Piece | Clips the code plays |
|---|---|
| `CraterMouse`, `MouseBurrow` | `Mouse_Idle` while up, `Mouse_Bonk` once when tapped |
| `ReturnCow`, `ReturnSaucer`, `CowTarget` | `Cow_Float`, and `Cow_Bounce` on the roof and on the ground |
| `SoupSkier` | `Soup_Idle`, and `Soup_Serve` when the mug changes hands or is empty |
| `GooseMarshal`, `CardboardWings` | `Marshal_Idle`, and `Marshal_Clear` once when the car passes a wand. The wings ride 1.01 m above a runner's feet |
| `DeckRollCoral`, `DeckRollPool`, `DeckRollBerry`, `DeckRollSun` | None. One colour per lounger, grown from 5% of its length in 0.4 s |
| `PoolCaptain`, `PoolDuckling` | `Captain_Idle`, `Captain_Salute` once when the lost one is back, `Duckling_Idle`. The captain is drawn 1.63 times as big |
| `HotEar`, `ButterFlake` | `HotEar_Idle`, and `HotEar_Pop` once when clipped. Eight flakes per cob for 0.8 s |
| `CarryOnGate`, `JammedBlue`, `JammedRed`, `JammedGold` | `Gate_Spin`. The boards lie where the guide puts them, and fly flat, 16 degrees apart |
| `MintBox`, `MintPick`, `MintStrand` | `Mint_Open` once. Six strands: three runs, each in two halves that meet in the middle, stretched along their length |
| `LiftSnag` | `Snag_Idle`, and `Snag_Shake` once when the car is beneath. One per rider, on the chair's footrest |

## What it costs

- **While none runs: nothing per picture.** The clock asks once per round which models exist. The four meshes for plain shapes are only made on a map whose surprise needs them, at the start of the round, with the material every map trick uses (`M_Puff`), and they are hidden and asleep while nothing is drawn.
- **While one runs:** a few instanced pieces. With models, at most nine pieces of the prop art, which loads them early in the round like every other prop. Some ask the crowd who is near: the goose and the floss every 0.4 seconds until their queue is full, starting at a moment of their own, a rolling bundle in every step of its 0.8 seconds, the three boards in every step of theirs, and a cob once when it pops. Loose Change reads one chair's place from the lift in every step, and looks for the lift once per map. With shapes, a few dozen instances in four draws.
- **Nothing is loaded when one starts.** No new material, no new shader, no new sound file: the 33 cues in `SurprisesCues.inl` use sounds the game has.

## F1 menu

Page **Small surprises: new maps**:

- Start each one now, on any map and in any wave. The line says when one is plain shapes. Reserved and Loose Change need surfers, and look three times as far for them when started here. Away from the ski valley, Loose Change hangs a bench of plain shapes in the air instead of the lift's chair.
- End the one that runs, and go to it.
- Plain shapes instead of the models, from the next start on.
- An arrow to the one that runs, and each one in the game or not.
- Every number from the table above.

The waves and the switch for all small surprises are on the page "Small surprises".

## Files

| File | What's in it |
|---|---|
| `SmallNewMaps.h`, `SmallNewMaps.cpp` | What the ten share: free ground near the car, a place on the road ahead, whether the car is at a place, XP as stars around the car, a hit that counts as the player's |
| `SmallShapes.h`, `SmallShapes.cpp` | The plain shapes |
| `SmallMoon.cpp` | Crater Mice, Mint Condition |
| `SmallCorn.cpp` | Return to Sender, Hot Buttered |
| `SmallSki.cpp` | Soup to Go, Loose Change |
| `SmallAirport.cpp` | Goose Control, Boarding Denied |
| `SmallShip.cpp` | Reserved, Abandon Pool! |
| `SmallNewMapsPage.cpp` | The F1 page |
| `SmallSurprises.h`, `SmallSurprises.cpp` | The clock now takes any number of surprises per map, asks for the models once per round, and runs the shapes |
| `Surprises.cpp` | Waves with a big event are left out. The arrow's text comes from the surprise |
| `SurprisesCues.inl`, `data/surprises.csv`, `Game/Tools/bake_props.py` | 33 cues, 60 numbers, 24 pieces |

## Adding the next one

1. A class in its map's file that derives from `FSmallNewSurprise`: `Map`, `Title`, `HasArt`, `Need`, `Start`, `Step`, `Draw`, `Stop`, `Points`.
2. `Start` looks for its place with `SmallNew::OpenGround` or `SmallNew::RoadAhead` and ends with `Runs(Game, Place)`. `Draw` shows models when `bPlain` is false, and shapes from `Toys` otherwise. One that needs shapes next to its models says so with `NeedsShapes`.
3. Whatever it does to surfers or to the map, `Stop` undoes: it runs at the end, and when the wave or the round ends under it.
4. A name in `ESmall`, a maker in the list in `SmallSurprises.cpp`, one more `true` in `On`.
5. Its numbers at the end of `data/surprises.csv`, its lines and its start line on the F1 page, its cues.
6. Its `PIECES` in `bake_props.py`.
