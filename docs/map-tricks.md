# The tricks of the new maps: how to put them into the game

**Suggested by agents, 23 December 2026.** The owner asked for the code, to find out while driving whether each trick is fun. He hasn't picked the numbers. What each trick should feel like is in [next-maps.md](next-maps.md) and in the README of each gray map.

**It compiles in Unreal, but nobody has played it.** Unreal 5.9 on a cloud machine built it without errors on `next` at `4dfb11a4`, with and without the lines in other files, and the editor starts with it. That was Linux, so Visual Studio may still find something. Afterwards some local names changed, and only a normal compiler with a stand-in for the engine has read those. See [what was checked](#what-was-checked).

**The maps we already have stay the same.** A trick only starts on its own map, and on every other one each of its lines multiplies by 1 or adds 0.

## What's new

| File | What's in it |
|---|---|
| `MapTrick.h`, `.cpp` | What all tricks share: the big event's clock, plain shapes, solid moving pieces, sliding, and the questions the rest of the game asks |
| `MapForces.h` | What a map does to the car: a pull, a moving floor, less gravity, less grip, floating |
| `MapEventClock.h` | When a big event is seen coming, runs and is over. Only arithmetic, no engine |
| `MapTables.h`, `.cpp` | Reads the three tables below, and makes F1 lines out of them |
| `ShipTrick.cpp`, `CornTrick.cpp`, `AirportTrick.cpp`, `MoonTrick.cpp`, `SkiTrick.cpp` | One map each, with its F1 page at the end |
| `CropCircle.h`, `CornCritics.h`, `.cpp` | Finds the circles you drive, and what the critics do about it |
| `CornAnimals.h`, `.cpp` | The crow, the hen and the pig |
| `AirportAnimals.h`, `.cpp` | The airport's pigeons and moles |
| `CornField.h`, `.cpp`, `CornLanes.h` | Corn that stands or lies flat, and the ways surfers take through it. A race can use it without a round |
| `data/map_tricks.csv` | Every number, with its line in the F1 menu |
| `data/map_zones.csv` | The places on each map |
| `data/corn-cells.bin.gz` | Where corn grows, from `art/map-corn` |

The code files are in `Game/Source/WipeoutBuggy`. Nothing has to be placed in a level.

## What it changes in other files

These changes are in `next`.

| File | What it does there |
|---|---|
| `BuggySim`, `BuggyPawn` | The car feels leaning, belts, ice and the moon, and the camera leans and goes back |
| `Crowd`, `CrowdWalk` | Surfers slide, sled, ride belts, follow lanes, fall slowly and get buried |
| `RoundGame`, `LootField` | XP and chests slide on the ship, golden chests from the combine |
| `MapActors`, `KickerAct` | Springboards and Kicker still throw you to the right place on the moon |
| `RoundScreens` | Lanes, belts and full slopes on the small map |
| `MovingWater` | Skips the big events that aren't water |
| `data/map_events.csv` | The five big events |

A map only plays its trick when its level is called `Ship`, `Corn`, `Airport`, `Moon` or `Ski`, as in the map pull requests [150](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/150), [153](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/153), [165](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/165), [166](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/166) and [168](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/168).

## Menus, small maps and packaging

These work for any new map, so most of a new map needs no code:

| What | How |
|---|---|
| **Small map** | `Game/Tools/make_minimaps.py` draws `art/screens/unreal/minimap-<map>.png`, and the game works out from the map's roads and build squares which part of the world it shows. Without a picture it shows the roads on plain ground, never the coast. After new roads or squares, draw it again |
| **Card in the menu** | Name and text are in `MenuPrep.cpp`. The picture is `art/map-<map>/renders/overview.jpg`, and without it the card stays plain. A new map's card appears once its level is there. More than five cards take two rows |
| **What opens it** | A `Race` row in `data/unlocks.csv`. The menus, the button after a win and the one after a race all read it from there. Without a row only "Unlock everything" in F1 opens the map |
| **Stars** | Four for each row in `data/maps.csv` |
| **A race's sea** | `"sea"` in `Game/Tools/races/<Race>.json`. **Without that line the import makes one.** The game never adds the coast's sea to a race |
| **Finished game** | The level must be in `MapsToCook` in `Game/Config/DefaultGame.ini`, and so must every folder that the code loads by name, in `DirectoriesToAlwaysCook`. All five maps and five races are in. `Build.ps1` stops if one is imported but didn't get into the package, and says which ones aren't imported yet |

Cards and small maps are pictures, so they need `Import-Art.ps1` once.

## The big events

One row in `data/map_events.csv` for each. The storm tide and The Drop are the first two and work as before.

| Column | What it means |
|---|---|
| `Kind` | `Water` for the two floods, which use the columns about water. `Show` for the others, which use the ones below |
| `Title` | Its name in the F1 menu |
| `Wave`, `EndlessEvery` | The wave it comes in, and every how many extra waves in endless. 0 is never |
| `WarningWaves` | So many waves before, you can see it coming. Never a pop-up |
| `StartSecond`, `Seconds` | When it starts after its wave does, and how long it lasts at most |
| `Chests` | How many chests you can get out of it |

It ends early when its wave is over. In a round that is picked up later, what it left behind is there: the combine's two lanes, for example.

### What a save keeps of it

A round that is saved in the middle of an event comes back in the middle of it, from an F3 moment as well as from somebody's problem report. Continue's own save is made between two waves, when no event runs, and keeps what the event left.

| Map | What comes back |
|---|---|
| Ship | The lean, and the ice cube where it was with its speed and bumps, also in the middle of its fall. Afterwards the wet deck |
| Corn | The combine on its way with everything behind it mown, everybody in a bale, the car's own bale, and in which wave the critics were called. Also every patch of corn that lies flat, with the wave it was laid down in: what the car or Big Brenda laid flat, and what the combine mowed, as far as it came before its wave was beaten, because the surfers' ways go over it: it stands up again in the same wave as without the save. With it come the lanes' lines on the map and who walks on a lane |
| Airport | Flight 9 on the runway or at its gate with its queue, every suitcase in the air or on the ground, and which belts run backwards. The suitcases also lie there after the wave |
| Moon | Who floats and since when, who still falls, and how far the boss's fight has come, so WHY doesn't start again for health that is long gone |
| Ski valley | The snowman's head with its size, laps and rams, its groove, everybody who sticks to it, which slopes are empty until when, and who lies under the snow |

Every map also keeps its own dice, so a round that is picked up rolls on as it would have.

**How a map does it.** `FMapTrick::Keep(FMapKeep& K)` names each thing once, and the same list writes the save and reads it (`MapKeep.h`). A save without a name leaves that thing as `NewRound()` set it, so older saves load. Numbers get borders, because a moment can come from anybody. Three rules:

- **Somebody in the crowd goes through `K.Who()`.** A loaded moment gives everybody a new number, and nobody is held. So `Restored()` takes hold of them again.
- **A time on the round's clock is kept as seconds from now.** The clock starts somewhere else after loading.
- **`Restored()` puts the rest in order:** what only exists while the event runs goes away when it doesn't (`IsEventOn()`), and what follows from the kept things is worked out again, like the mown corn behind the combine.

`EventResumes()` is called instead of `EventBegins()` when a round is picked up in the middle of the event. It sets up what the event needs without starting it over, and without its sound.

An event from a report is practice like the rest of that round (`Round.FromMoment()`): it pays nothing and wins no hat, and it never touches the player's own waiting round. An event that was called from F1 stays one after loading.

## The five tricks

**The first line of every page is "Start the big event now".** All numbers are live and can be reset. Starting one of these five events by hand gives its XP and chests in the current round, so you see all of it. Tank-hat progress belongs to the events that start in play. The separate controls for giving or taking away a hat still work.

### Ship

- **The deck leans** every 45 seconds, to one side and then the other. The picture leans, the car slides slowly down the deck and jumps farther that way, crowds get faster or slower, and stunned surfers, XP, chests, loungers and beach balls slide.
- **The rail bounces you back** where it's closed, and the net throws you on deck again.
- **The sea throws enemies back on deck.** Geese run straight at your car and fall off the side of a gangway. Before, they went on along the sea floor, under the ship.
- **The Ice Cube,** wave 19: seen on the horizon one wave earlier. It slides from side to side, knocks surfers over and breaks after five bumps or when its time is up. Its own model has a melted groove through the middle: up one worn side, through it and out the other, which doesn't count as a bump. The ramps reach the deck underneath. If the cube lands or moves over the car, the car comes up through the ice with its speed intact. It stands still for a few seconds at each end of its way, so that's the moment. **It rarely hits anybody:** its trough across the bow is 32 m from the closest road, so it only meets surfers who left the roads. In one round watched closely it slid 527 m and hit nobody. To change that, the trough in the map has to cross a road.
- **The cube comes down under a giant cocktail umbrella** in five seconds, with a red circle on the deck and a strip showing how far its ramps reach. Changing the fall time in F1 keeps the current height. Restarting the drop cancels the first fall without melting the ice. The umbrella stands 50 m above the deck, so you see from the stern where the cube is. Two curlers sweep the deck in front of it.
- **Company, only to look at:** a string quartet drifts in the open pool in its lifeboat, and guests queue for the buffet on the sun deck behind the port gangway. They step aside for cars. The counter on the funnel turns over after every wave, from 0 to 0. The loudspeaker says something every 150 seconds, but not while a boss is there. When the kite captain is beaten, the horn blows and the ship says sorry. `ShipCompany.h` runs them, [their page](../art/map-ship/pieces/company/README.md) shows them.
- **Animals, only to look at:** twelve penguins on holiday stroll about in three groups. They drop on their bellies and slide when the car comes, and downhill when the deck leans. Five pelicans stand beside the roads and fly a wide circle when the car comes, and dolphins jump beside the ship. See [their page](../art/map-ship/animals/README.md).
- **Three hats for the tank:** crack the Ice Cube with your car, beat the kite captain, or make 30 penguins slide in one round. See [their page](../art/map-ship/ship-hats/README.md).
- **Jump far enough and you go overboard.** The net is 24 m wide, and a big jump clears it. In two hours of robot rounds that happened 14 times. The car was set back each time, and the tank lost nothing.

### Corn

- **Corn lies flat where you drive** and stands up again after two waves.
- **Surfers follow your lanes** if a lane is worth it. For every place on the map it knows the cheapest way to the tank, where a metre in standing corn counts as 3.5. So there are no dead ends and nobody gets trapped. It's worked out next to the game, at most once a second. Only 35% of them follow lanes (F1: "How many follow them"). When all did, 77% came to the tank from just two of eight sides after the Harvest, with 75% leaving the roads. With 35% it's 52%.
- **The Harvest,** wave 17: a combine drives across the map and back. What it mows stays flat, and whoever gets in comes out as a hay bale. Flags stick out of the corn along both sides of the way it is going to take. Its back is a ramp. It leaves two golden chests.
- **Looks:** 21,000 patches in blocks of 24 m, with three levels of detail. Until the plants from PR 150 are imported, they're plain boxes.
- **Crop circles.** During a wave, drive a closed circle into standing corn, 20 to 50 m across. A saucer comes and flies along beside the road ahead, low enough for the driver's picture. Three critics put a score from 1 to 10 on their desk, and the verdict stays on the screen for 4 seconds. Then the saucer flies back over the circle. If the same wave is still running, it takes up to 25 basic surfers (plain, noodles or kitchen armor) with it, fewer for a lower score and never more than 12% of the wave. Nobody gets XP for those, but the circle drops 4 XP for each point as soon as it closes, so the stars make it into the next save. The F1 score buttons only preview the show. It works once per wave, and at least 60% of the rim has to be corn that stood. The best circle of the evening hangs on the farm's board next to the tank. A real circle gets 10, a square 7, a triangle 3. Driving somewhere and back counts for nothing.
- **Big Brenda flattens the corn** with every flap of her wings, so surfers can use her lane too.
- **Animals beside the corn:** a crow with a camera, a hen with arm floaties and a pig on a beach towel. They notice the car and get away. They're only there to be looked at.
- **King Kelvin has a new job.** Since the dam he has no kingdom, so he's the scarecrow's assistant: arms out, a sign that says PLEASE FEED, and three crows that aren't afraid of him. He stands next to the scarecrow. He's only there to be looked at, but a car can't drive through him.
- **Three tank hats** are won here: the farmer's foil hat (8 points or more for a circle), hen's nest (beat Big Brenda) and hay bale (25 surfers baled in one round).

### Airport

- **Belts carry everybody to the tank.** Drive over a button and that belt runs backward for 10 seconds. Surfers sit down and ride back, and get up again just as it turns. Then the button rests for 40 seconds. Surfers off the road never fight a belt: if their way leads against it, they turn straight to the tank.
- **Flight 9,** wave 11: a plane lands on the runway, stops across the road and stays. Surfers queue at it for a while, and suitcases fall out. With `ground-airport-flight9.bin.gz` from PR 168 surfers walk around it from then on. You can drive up on it from every side once its solid shape from PR 168 is imported (`Flight_9_Solid`, and `Flight_9_float` to look at). Until then it is made of plain slabs, and a car can get stuck on their open sides.

- **Pigeons with neck pillows and moles on a coffee break,** five flocks of five and 14 hills. They only are there to look at: nobody bumps into them, and where you build they stay away. When the car comes within 20 m the pigeons fly up and land again nearby, and the moles duck. Beyond 170 m they neither move nor get drawn.
- **The departure board is live:** which hall opens next, who comes out of it, where the big crowd is, and when a closed hall opens. FLIGHT 9: DELAYED 9 YEARS becomes LANDING one wave before the plane comes. Rows flip when they change. The writing is only there within 220 m and on the side the camera looks at, four pieces of text in all. Farther away you see the map's own board.
- **King Kelvin waits in the security line,** north of the tank. The gate beeps, so he takes off his crown, then his cape, then another crown, and it still beeps. Drive into him and he falls over and starts again from the top. The gate beeps at your car, too. You only hear it within 30 m (F1), and it has a bell of its own, so it doesn't use up the Pinball's climbing notes. He stops nobody, goes away where you build, and beyond 170 m he neither moves nor gets drawn.
- **Signs over the belts warn of the runway.** Belts C and D cross it, so one hangs on two balloons on each side of it. They say that the plane is late, then that it's on its way, and blink red while it lands. Cars drive through underneath.
- **Nobody builds on the runway,** because a plane needs it. None of the 35 marked squares lie there.
- **Three hats for the tank:** the captain's cap for 12 burst suitcases of Flight 9, the windsock for 40 startled pigeons, and the control tower for 150 surfers sent back on the belts. Each surfer counts once in a round.

### Moon

- **40% gravity in the air** for the car, normal gravity on the ground, so driving there stays the same. Flips only start on jumps of 4 seconds or longer, and the camera goes back.
- **Over the edge** you come back in on the other side. Off, it throws you back in.
- **WHY,** wave 9: gravity is gone for 10 seconds. Everybody floats, and the fall hurts surfers.
- **The lever shows it:** its arm stands on LOW, trembles its way to HIGH while surfers gather around it, and swings to WHY. A lamp above each word lights up: LOW sleeps, HIGH is wide awake and WHY panics. The back of the post has the same dial, so you can read it from both sides.
- **Only to look at:** a cow jumps over the moon about every 75 seconds, and mice look out of seven holes (`MouseHole` in `map_zones.csv`) and hide from the car. Popcorn from the corn field's silo keeps raining down around you. See [the animals](../art/map-moon/animals/README.md).
- **Three tank hats** are won here: a moon boot, a tinfoil hat and the mayor's goldfish bowl. See [the hats](../art/map-moon/hats/README.md).

### Ski valley

- **Land on a full slope** after 1.3 seconds in the air and its snow comes down. It buries surfers for 5 seconds and takes half their health. Bosses only stumble. You can surf on it. The slope is full again two waves later.
- **The avalanches, the cracks and pennants of a full slope and the head's trail have models of their own,** from [art/map-ski/events](../art/map-ski/events/README.md). The snowman's head is the one from the level.
- **The halfway boss is the Shark Rider in winter clothes,** and she swims under snow, not sand: [art/bosses/shark-rider-ski](../art/bosses/shark-rider-ski/README.md). `FMapTrick::Instead` swaps a boss's own pieces for the map's.
- **Everybody wears what the ski hotel had:** the [six surfers](../art/surfers/crowd-ski/README.md) and [the breaker, small surfers, kite surfer, carrier and goose knight](../art/more-enemies-ski/README.md). `Import-Clothes.ps1` brings them in.
- **Live lines for the avalanches:** how wide they are, how much health they take, how long they bury, after how many waves a slope is full again, how fast they are, and how long a jump it takes.
- **Surfers sled** at 6 m/s wherever it goes down, and the rink is slippery.
- **The two chairlifts run** at 3 m/s, down on one side and back up on the other. They stop nothing. Surfers sit in 60% of the chairs, only for looks: they don't arrive at the tank. Hit a chair in a jump and they fly out, and 40 seconds later others sit there.
- **King Kelvin's ski school** goes down the slope nearest to the car every 45 seconds, in long curves: he slides in front, nine screaming beginners behind him. The car and avalanches throw them about, and they slide back into the line. [Models of both](../art/map-ski/people/README.md).
- **Marmots, hares, ibexes and choughs,** only to look at: [art/map-ski/animals](../art/map-ski/animals/README.md).
- **Three hats for the tank** are won here: [art/map-ski/hats](../art/map-ski/hats/README.md).
- **Ten pennants, 10 m high, mark a full slope:** four across the top and three down each side of the loaded snow. Without them, there's nothing to slide.
- **Fences, flags and signs fly away** when the car hits them, and so do hockey goals, skis, sledges, piles of snowballs and stuck surfers. They cost no speed. After 45 seconds they stand again, once the car is 70 m away. `FlyAways.cpp` does it for any map: give it the names of the meshes. At most twelve parts move at once, without shadows.
- **The Snowman's head,** wave 10: crooked one wave earlier. It rolls around the valley, grows, and up to 40 surfers stick to it. Ram it to send it somewhere else. It bursts after one and a half laps or eight bumps, with a chest for every 15 surfers on it.

## Places

`data/map_zones.csv` is in metres of the map project, like all map tables. The game turns Y around.

| `Kind` | What the columns mean there |
|---|---|
| `RailGap` | A gap in the ship's rail with its `Width` |
| `IceCube` | From where to where the cube slides |
| `Pool` | A closed pool, along its middle |
| `HarvestPath` | One straight piece of the combine's way, `There` or `Back` in `Label` |
| `Belt` | On road `Road`, from `FromM` to `ToM` metres after its start |
| `BeltButton` | Belongs to the belt with the same `Label` |
| `Runway`, `PlaneStop` | Where the plane lands and where it stops |
| `Board` | The middle of the departure board |
| `SecurityLine` | Where King Kelvin stands, and what he looks at |
| `Pigeons`, `MoleHill` | Where a flock walks about, as wide as `Width`, and where a mole looks out |
| `Slope` | From the crack at the top to the foot, with its width |
| `Ice` | The rink, along its middle |
| `SnowHead`, `SnowRing` | Where the snowman stands, and the middle of the head's round with its radius in `Width` |
| `Edge` | The box around the moon's edge, which is an ellipse |
| `Lever`, `LooseChest` | What surfers queue at, and what floats at WHY |

`X` and `Y` are 0 where a kind doesn't use them.

## Add a trick, a number or a model

- **A number:** a row in `map_tricks.csv`, an `FMapValue` in the map's file, and its name in the list at the end of that file. That also makes its F1 line.
- **Another map:** a new file with a class made from `FMapTrick` and an `FMapTrickMaker` with the level's name.
- **Something new that moves or is counted:** also a line in the map's `Keep()`, or a loaded round starts without it. "What a save keeps of it" above has the rules.
- **A model:** a line in the map's own list. [map-pieces.md](map-pieces.md) says how.

## What was checked

- **All tables fit:** every number in the code has its row and its F1 line, and the other way around. `node sim/check-data.mjs` and `node sim/load.mjs` find nothing.
- **The event clock** ran on its own: once per round, seen one wave earlier, endless, picked up later, and by hand in any wave.
- **The ways through the corn** match the simulator from PR 150 to 13 cm, on the real ground, with up to 40 drives.
- **Today's maps drive exactly as before.** The game's own `BuggySim.cpp`, with and without the patch, drove the same 200 random drives of 40 seconds in the test world from PR 165. Every number came out the same, down to the last bit.
- **The new forces work in that test world:** a belt at 5 m/s takes a parked car along at 5 m/s, driving with it is 5 m/s faster and against it 5 m/s slower. At WHY the car rises to 7.8 m and can be steered. With the moon's gravity the longest jump grows from 58 to 114 m, with 3 bad landings in 273 jumps, the same as with normal gravity.
- **The belts match the airport's own crowd test:** a press catches 82% of the surfers, takes them 24 m back and costs everybody 11.8 seconds on average.
- **A save in the middle of each event** (26 December): the harness plays into the event on all five maps, takes a moment, plays on, loads it and compares everything the map keeps. It's back as it was, whoever was held is held again (213 floating on the moon, 6 on the snowman's head, 1 in a bale), and the event runs on. The same moment without the map's part still loads. After the wave, Continue brings back the plane at its gate with its suitcases, the wet deck and the groove.
- **Not checked:** everything you can see, hear or feel, how fast it runs with thousands of surfers, and whether it's fun.

## Not built yet

- A save doesn't keep the ship's sliding things, the corn's animals or the other decoration. They start anew when a round is picked up. None of them hurts anybody or pays anything
- A real model for the plane. It's made of plain shapes
