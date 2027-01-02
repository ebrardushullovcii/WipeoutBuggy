# Tower defense

**More ways to play it,** each with a page of its own: [the journey](tower-defense-journey.md) over seven islands, [sixty puzzles](tower-defense-puzzles.md), and [islands that players draw](tower-defense-own-islands.md).

**Being built by agents since 30 December 2026..** A mode of its own in the same game: a small island from above, surfers who follow one path to the tank, and a driver who runs them over, by himself or with you at the wheel. It uses the game's towers, surfers, bosses and merged towers, with its own prices and numbers. The usual rounds and races know nothing of it.

**It's shown in the real world,** in a level of its own (`/Game/Maps/Tide`, made by `Import-Art.ps1 -Only tide`). The rules (`Tide::Match`) run on a board of 1920 by 1080, one unit of it is 12 cm. `TideWorld` holds the camera, the rings and placing, `TideLand` builds the island with the coast's paint, plants and sea, and `TideCrew` moves the game's own towers, tank and surfers. Without that level, and in the browser, the board is painted flat.

**Hills, bridges and shores:** `TideShape.cpp` says how high each road lies at each of its corners and how high other places are. The land follows the nearest of them, so terraces with rocky banks form by themselves, with a cliff and a beach below all around. Where roads meet, their heights are averaged, and where a road crosses water it gets a bridge that the driver can use. The shore is made of strips (`Land` in `TideIslands.cpp`), so islands can have bays and waists. Keep the front low, so nothing hides the road. `harness/tide/shape.cpp` draws all islands in a second without Unreal and says how much of each road the camera can't see, how steep it gets, and whether a special square stands somewhere it can't:

**What is solid:** everything bigger than the car that stands on the land has circles in its island's `Stands`, where nobody builds or drives. Starting the game with `-TideSizes` and `-TideLand=0+1+2…` writes the place and size of every big thing into the log. Add the circles when you add or move a landmark, and `harness/tide/towers.cpp` checks that they leave the roads, the special squares and the best place for the first tower free, and that the driver gets everywhere. Plants, animals, hay bales and rocks in the cliffs stay soft.

```
c++ -std=c++20 -O2 -I Game/Source/WipeoutBuggy harness/tide/shape.cpp $(bash harness/tide/rules.sh) -o /tmp/shape && /tmp/shape /tmp
```

**Looks:** every island has its own table in `TideLooks.cpp`: light and sky, colours of meadow, sand, road and cliffs, plants, houses, landmarks, gates across the road, fields, what lies around, and the wood of its bridges. Changing one changes nothing in the rules. `-TideLand=0 -TideShots=view` takes a picture from the game's camera, `-TideHour=1` shows the last wave's light, and `-TideModels=Props/TireLoose+Props/DiscoBall` puts any models side by side with their sizes.

**What makes an island full:** all of it is in the same table.

- `Scenes` are small groups of models, such as a sunbed with a towel and a parasol. `TideLand` looks for the widest open places and puts one there. They're soft and disappear as soon as a tower is built on them or something else needs the room.
- `Stone` says how the island's rocks are cut (boulders, slabs, columns, crystals or ice) and `StoneTop` what lies on them. `TideStones.cpp` cuts them when the island is built, so they need no model files. `Rubble` and `Chunk` are how many and how big. Cliffs and steep banks are built from pieces of wall of the same kind, side by side and looking downhill, and every stone has a simpler version for the camera above the island.
- `Drawn` are big patterns in the grass or snow, such as a target or a crown. They have a fixed place, so an island that gets another shape has to clear them.
- `Hamlet` are the small houses around the big ones behind the island.
- `Movers` go around the island. Without a `Reach` they're boats that keep off the shore by themselves. `Flocks` is how many groups of gulls fly along the shore. `TideLife.cpp` moves them.
- `Beyond` are clouds and far islands, which mostly the driver sees. `Ship` is what the surfers arrive on, if it isn't the landing ship from the Coast.
- `Waves`, `Clear` and `Glow` make the sea of each island its own.

`-MenuTest=tideisles -TideTour` takes six pictures of every island: an early wave, a late one and a boss, each from the usual camera and from close up. `-TideFrom=3 -TideTo=5` takes only those islands, and `-TidePart=late` only that wave. It needs about five minutes per island in the cloud, so start two at once.

**Every island does something by itself.** The rules are in `TideEvents.cpp`, the picture and sound in `TideIslandShow.cpp`. A sign and a siren tell about it a wave ahead, orange light shows where, and most can be used:

| Island | What happens | What to do with it |
|---|---|---|
| Sunscreen Bay | A big wave washes over the lower road | Hold them there until it comes |
| Rubber Ring | The ring at the tank rolls down the whole road | The closer they walk, the more it knocks over |
| Lazy River | The river rises over all four bridges | Everybody is slow there |
| Cactus Crossing | A sandstorm: towers see less far, and nobody runs | Towers right beside the road don't mind |
| Flip-Flop | A plane lands on the road and takes off again | It sweeps the crossing |
| Twin Piers | The ferry brings a whole wave to one pier | The sign says which |
| Low Tide | Both roads under water, and surfers fast | Wet surfers get more from lightning |
| Slippery Slope | An avalanche down the front | It sweeps three parts of the road, and towers in its way fall asleep |
| Sandcastle | A castle contest: everybody stops to look | They crowd around it |
| Rush Hour | The dam opens | It washes everybody in the middle far back |
| Short Cut | They jump over the hole | They all land in the same place |
| Four Winds | The wind turns with every wave | Whoever has it behind them runs |
| The Roundabout | The exit closes: everybody takes the ring once more | Build where they come past twice |
| The King's Stage | An encore: they walk in time with the music | Hit them when they stand |
| Carousel | Free rides: the turntable goes all the way round | Everything on it gets a turn on every side |
| Stepping Stones | A whale jumps over the road and throws them far back | Catch them when they come again |
| Gold Mile | Happy hour: surfers pay the gold price everywhere | Keep your abilities for it |
| Extension Cord | A power cut: towers far from a socket go dark | Two cables from a socket are always safe |
| Lookout | Low clouds: high towers don't see far | The ones at the bottom don't mind |
| Spring Cleaning | A flea market: everybody stops at three stalls | Aim there |
| Iceberg | Black ice: they slide, but fall after one push | Slow them down |
| Lighthouse Point | Full beam: the light gets twice as wide | More towers are in it than ever |
| Bargain Bay | A closing sale: for a few seconds everything is half price | Buy while they walk |
| Lost in the Corn | Something presses the corn flat | Everybody sees everything |
| Twin Tanks | Somebody fills one tank with lemonade, and the whole wave goes there | The sign says which tank. Get that side ready |

**Eleven islands have a rule of their own** that changes how you build there. The sign says it when a game begins, and so does the island page. The rules are in `TideQuirks.cpp`, the islands with their roads, waves, events and jobs in `TideFarIslands.cpp`, how they look in `TideFarLooks.cpp`, and what shows the rule in `TideQuirkShow.cpp`. An island gets one by a `Custom` in its table, and all others play exactly as before.

| Island | Its rule |
|---|---|
| Carousel | After every wave, the turntable moves on by a quarter, with every tower on it |
| Stepping Stones | Every rock has room for one tower |
| Gold Mile | On gold, surfers pay triple. Before it, only half |
| Extension Cord | A tower needs a socket close by, or a neighbour with power |
| Lookout | The higher a tower stands, the farther it sees |
| Spring Cleaning | Six heaps of junk lie on good places. Your driver clears one in 20 seconds by standing next to it, and it pays XP |
| Iceberg | Every five waves a floe drifts off with its towers, and all their XP comes back |
| Lighthouse Point | A beam goes round. In it, towers work twice as fast |
| Bargain Bay | Every wave another tower is half price, upgrades too |
| Lost in the Corn | Towers can't see through the corn |
| Twin Tanks | The road forks, and a tank stands at either end. At the fork, surfers go for the fuller one, and the two together are your lives |

**How `TideCrew` shows a match:** it reads `Tide::Match` and never changes it. It fills a round that isn't played (`ARoundGame::bStage`) with the real classes: `ATowerActor` for towers, `ACrowd` for surfers and bosses, `AFxField` for effects. Each tower attacks with its own real act, and damage there counts for nothing, because the match decides who is hit. A merged tower is two real halves joined by the game's own merging. Heroes are the drivers (`FShownCar`), each in a car of their own, because from above nobody sees who's at the wheel. Everything is shown larger than it is, or it would be too small from up there. Some effects are smaller on a stage, because a cloud or tornado seen from above hides who is under it.

**Hits, kills and big moves:** `TideCrew::ShowCues` looks at what the match has just reported (`Match::Effects`) and shows it with the game's own picture strips, stars, light beams and rings: a pop and stars for everybody beaten, what heroes throw, a leap with a turn for their abilities, a column of light and a ring for every ability, explosions and lightning where they strike, and a red glow under bosses. The camera is hundreds of metres away, so `AFxStrips::Reach` lets strips play that far, and `AFxStrips::Bigger` and `UPuffField::Bigger` enlarge them. Both are 1 in every round and race. When a boss comes ashore, `TideShelf` shows a sign with their name and plays their own entrance.

**Films:** `-MenuTest=tideshow -TidePart=1` films a small wave, `2` a thick one and `3` a boss, `4` takes a picture of every tower new, upgraded and merged, and `5` of every boss winding up and of everything that can happen to a surfer (`-TidePick=merged3+boss2_0` takes only some, `-TideWave=2` takes part 4 by day, and `cards` and `pages` there show every tower's card and the book), with `-MenuVideo`, `-FFmpeg` and `-TideNotes`. `harness/tide/score.py` adds the sounds afterwards.

**Every tower has one color and a stage** (`TideMarks`). From up there fifteen detailed towers looked alike, so each one's paint is mixed with its own color, and it stands on a round stage in it. Every step adds a lamp to the front of the stage and makes the tower and its shots bigger. Each side has a flag: longer with the first three steps, higher with the others, and with a stripe for every step, the fourth to sixth in gold. A turning crown says that a side is finished. The rim is smooth, has knobs or stripes, so that colour is never the only sign. Its shots fly in the same color. A merged tower shows only the one big thing it is known by (the ice cream, the hair, the wheel of fortune), enlarged and in the color of its name sign. The models stay as they are: copies of their paints with the word `Only` leave the rest out (`Import-Art.ps1 -Only tide`, about two minutes). Without those copies the whole model stands there. All of it has lines in F1.

**Late waves make room.** From the eighth tower on, all towers and stages get up to a fifth smaller, and the flags shrink and then go, because twenty towers with their flags hid the road. A tower that was just upgraded still shows its flag for a moment. F1: "With many towers: how much smaller they and their flags get".

**What a hit leaves on a surfer** (`TideAftermath.cpp`) stays for about a second and tells which tower it was: drops from the water cannon, ice up to the knees from the freezer, a crab that won't let go from Sublet, red-hot ears from Max Volume, hair on fire from the lighthouse, a lifebuoy around the neck from the lifeguards, biting teeth from Clamantha, and so on for all fifteen, with a disc in the tower's color under them. Once one shows it stays for at least 0.8 s, so nobody flickers between three towers. A merged tower leaves what the first of its two leaves. It's only for show. Slowed surfers turn only a little blue here (F1: "How blue slowed surfers turn"), or a slowed crowd looks white from above and nobody can be told apart. F1: "A hit leaves something on surfers", with lines for how long and how big. Test pictures: `-TidePart=7 -TidePick=after`.

**One small thing for each path** (`TideKeepsake.cpp`) stands on the stage of the eight towers whose first two steps change little: left for the first path, right for the second. A sign or a boot for Sublet, a flexing lifeguard or a lifebuoy, a class of urchins or Big Sister, rolled shirts or a gold crown, a flamingo to look at or a bus, and so on for the whirlpool, the ramp and Max Volume. It gets bigger with the second step and goes with the third, when the tower itself shows it. F1: "A small thing for each path on the towers' stages".

**A wide tower stands a little back from the road** (`TideAside.cpp`), by up to 2.9 m and with its stage, if it would lean over the surfers otherwise. Only the picture moves: what it reaches stays where the match has it. F1: "Wide towers stand a little back from the road". While surfers are close to a tank, every tower that hides it from the camera turns see-through (F1: "Towers in front of a tank in danger: how solid they stay").

**Drivers show how good they are** (`TideRankShow.cpp`). From level 6 on a ring of lamps turns around the car, one for each level, and at level 12 all of them are gold, a crown floats above and gold dust follows. F1: "Lamps and a crown for drivers of level 6 and 12". A boss that loses a quarter of its health bursts loose in smoke and sparks, is furious from half of it on, and burns in its last quarter.

**The end of the road shows that a crowd gets close** (`TideDanger.cpp`), because half of the lost games on Hard end within seconds and with nearly all lives left. Whoever is past 68% of the road counts, fully from 88% on, with as many lives as they would take. The more that is of the lives left, the stronger it gets, and half of them is the most: red curbs grow along the road, their lights run to the tank, its eyes jump and its water swashes over. The tank also shows what it has lost: a puddle grows around it, the ground glows red in the last quarter, and a big loss makes a big splash. Two tanks each show their own. It only reads the match. F1: "Road and tank warn when a crowd gets close". Test pictures: `-TidePart=7 -TidePick=tank`, and `-TideLate` with a whole game for a wave that gets through.

**A driver's talent shows when it works** (`TideTalentWork.cpp`). Each of the 54 talents has a thing of its own on or around the car (`TideTalentShow.cpp`), and that thing does the work: it flies to whoever the driver hits, slams down where the car rams somebody or opens a crate, or grows huge above the car and comes down with one of the two tricks. A talent for a parked car puts a small one above every tower it helps. What a talent does is always in the driver's own color, the one of the ring under the car: a ray from the car, a disc where it lands and one under each tower it helps. From above the driver's face pops up there too, like the faces over bosses, because in a crowd the color alone didn't tell a driver from a tower. It reads the match's numbers and changes none. F1: "A driver's talent shows when it works". Test pictures: `-TidePart=7 -TidePick=talent3a`, and the same with 6 and 9, and with b for the second of two.

**Every merged tower's trick is one picture, right where it hits** (`TideMergeShow.cpp`): three brushes roll down the road, a bucket as big as a house tips over, a snow globe comes down over a group, a pool opens under them. The tower's own act from the rounds winds up for seconds, while here whoever it hits is stuck at once. If the trick reaches all around the tower, the one big piece lands where the crowd is thickest. Heroes throw their own things too, which grow with each talent, and a boss below half his health is furious: he staggers on big hits and keeps a cloud of steam over his head.

**A legend is a character of its own** (`TideLegendShow.cpp`). Somebody from the main game stands on top of each of the 15, such as the popcorn tub, the storm cat or the Crab King, and things circle it. Its big attack has its own picture on top of the light: ice blocks fall, sharknados roam the road, a loan shark runs after surfers. The models come from `props.json` through `FTidePlays`, which moves any of them from one place to another with a clip.

**Who gets hit shows it** (`TideHitShow.cpp`). Each tower has its own flinch, a small push, and its own way to send a beaten surfer off: soaked, frozen, charged, spun or bonked. A boss who loses more than 3.5% of his health within a moment staggers and sees stars. Below half of it he roars, and steams from then on. What a hero has learned stands on the car's roof, hops behind it and circles above it, one thing for each of the 54 talents (`TideTalentShow.cpp`).

**Bosses have moves one can see coming.** Their face floats above everything, because tall towers may hide them. While a boss winds up, a red circle shows where it will hit and fills until it does, a sign says what helps, and a yellow bar under their health says how much damage is missing to stop them. Whoever is stopped stands there dazed and takes more damage for a while. The moves are `Stunts` in `TideRiders.cpp`, such as the Van's charge, the gull's swoop that a fan ends, a tower packed into a suitcase until your driver gets there, or the king's wave. F1 sets how often they come. A boss who reaches the tank takes only as many lives as he has health left (`Match::Step`), so every hit on him counts.

**They use the same movements as in a round** (`TideBossShow.cpp`). Its table says for each move which movement belongs to it, at which second of it the hit comes, and what follows. It is stretched so that it hits exactly when the red circle is full. The charge, the swoop and the hop travel to where they land in the last moments before that. Whoever is stopped stands there dizzy, and the clock's punch hits itself. The king tears his robe when a third of his health is gone, and again after two thirds, and his wave is the real one. The mouse's ring has as many pieces as the match says, and the clock's big hand shows when it strikes next. The five newer bosses need `BossMove` to move at all. F1: "Bosses use their own moves, and their looks wear down". Test pictures: `-TidePart=5 -TidePick=moves` (`moves9` for the king alone) and `-TidePick=worn`.

**While a boss winds up, everything else steps back** (`ATideCrew::Hush`), because that is when a player has to look at it. The curbs at the end of the road get smaller and their lights stop, shots and sparks shrink, talents lose their faces and most of their glow. F1: "Everything else gets quieter while a boss winds up". Test pictures: a whole game with `-TideBrace` in its tenth waves.

**Gnorman the garden gnome is the secret one.** He hides in a quiet corner of one island (`Angler::Nest`), and whoever clicks him keeps him for good. Then he has his own place among the towers, costs nothing and sits down once in a game. He does nothing at all until a boss walks past: that one he hooks, holds upside down, and throws back into the sea for the whole way once more, with a third less health and soaking wet. After that he rests for three waves. F1 has "Gnorman is yours" and his size.

**The Lighthouse's spot is a soft pool of light here**, because the bright plate from the rounds hides the road when one looks from above (`GlareAct`, only on a stage).

**Small faces show who to beat first.** In a crowd nobody sees who puts towers to sleep or heals the others, so the five troublemakers closest to the tank have their face above them (F1: "Small faces over troublemakers").

**Two surfers go for your driver.** Hitchhikers climb on his car and slow it down, and car hunters leave the path and chase it. They come alone first, in waves 19 and 27.

**You come with a driver, and he really drives.** One driver per game, free and there from the start; another one may take over until the first wave. Choose him and click the ground, or right-click anywhere, and he goes there round water and towers and straight through whoever is in the way. **Drive** (your own key for build mode, B at first) puts you behind the wheel in the middle of a wave, with the keys you drive with everywhere: gas, brake, steering, boost, both items for his tricks, trick for the Backwash. Time then runs at normal speed. The same key or Esc goes back up. `TideHeroes` holds how the car moves (`Route`, `Drive`, `Steer`), `TideWheel` the keys and what is on the screen, `ATideWorld::Follow` the camera behind it. Towers between camera and car turn see-through. Medium and Hard surfers got about a tenth more health for it.

**Crates fall from the sky,** one in every wave after the first, never close to the car. Click one or drive there. In it are XP, eight seconds in which every tower is twice as fast, or a third of the Backwash. It waits 45 seconds of a wave, and hops before it goes. The rule "No mercy" has none.

**After every third wave there's a race.** A red button at the top offers it, with the prizes and how long it takes, and nothing waits for it: starting the next wave ends the offer, and not racing costs nothing. You pick one of the island's three courses, each with its own prize: the Backwash, XP, gates that stay up for a wave and zap whoever walks through, towers that hurry, or endless boost and a harder bumper. Gold, silver and bronze each bring more of it, in up to three tries on the same course. The camera dives from above the island to behind the car, and from there on it's the real car of the rounds at its real size, with its own physics and camera (`ATideRace` in `TideRaceWorld.cpp`). On the way back up the prize stays in the middle of the picture, and the driver goes back to where he stood.
- **The courses are found by code** (`TideCourses.cpp`): gates on road, beach and grass, scored for how well the way flows, and never up something the car can't climb, along a bank it would slide down, or round a bend right before a gate. Onto bridges they go only from the ends, because of the rails. Towers in the way make it go round them. If that isn't possible, the course says so and the try isn't used up. A new island has its three courses by itself. `harness/tide/courses.cpp` draws them.
- **Medals** come from what a good driver needs for this very way in this very car (`Lap`), so a tower across the course makes the time longer too.
- **Robots drive them all:** `harness/tide/races.cpp` with the car of the board, and the real game with the real one: `/Game/Maps/Tide -game -nullrhi -benchmark -FPS=60 -TideRace=all`, or `-TideRace=3 -TideCourse=1 -TideShots=3` for pictures of one race in `Saved/TideRace`. All 72 courses on the 24 islands have been driven this way, with 50 gold, 19 silver and 3 bronze. `-TideTrace` writes down where the car was all the time and what it ran into, and `-TideGround` how high the ground really is next to what the courses expect. Run it for a new island, and whenever roads, cliffs or the car's driving change.
- **What the real car needs from an island:** it drives about 26 m/s, brakes weakly and flies off every edge. So roads have gentle sides (`Rise` in `TideLand.cpp`), and plants and cliff stones within a few metres of the way are gone while the race is on (`ATideWorld::Sweep`).
- **Towers never stop the car dead:** while it drives, every stage has a round wall only for the car (`ATideRace::Fence`), and it slides along that as along every wall in the main game. Ramps and lanes that reach out over the road stop it no longer, because a car at its real size gets caught under them. 30 races on 10 islands between 20 towers each all ended with a medal.
- **Missed a gate?** The Reset key puts the car back at the last one, and so does the robot.
- **Skipping stays fair:** `TIDE_RACES=3 play` wins every race with gold, and the average robot wins about as many games as without.

**Rings on the road are a reason to drive during a wave.** One lights up near some towers, and whoever drives through it makes them hurry for a few seconds and gets boost back. The next one comes soon, and catching them one after the other makes it last longer. Sending the driver there with a click works too. At the wheel there are two more reasons: a dazed tower wakes up when you roar past it, and surfers you run over one after the other get hit harder from the third on, up to 40%. `TIDE_RINGS=1 play` drives to every one of them: that wins about 16 more of 100 games on Hard, 10 of them only because the car runs over more surfers on the way.

**After every fifth wave you pick one of three prizes,** and it stays for the rest of the game. There are 24. Half make you stronger in a plain way, such as longer reach, harder hits, more XP or a second crate. The other half change how you play: towers that hit harder alone or next door to each other, surfers who topple those beside them, new towers with the first step of both paths, a car that speeds up the towers near it, a Backwash that comes back a second time. In 60 games each on three islands, a robot that took only one prize won up to about 20 of 100 games more than without any, and the strongest are the plain ones, so none of the new ones is a must. The game waits while you choose. The same game always offers the same three, so the game of the day stays the same for everybody, and "No mercy" has none. What you have shows in a row at the top left. The list is `Rewards` in `TideRules.cpp`, and `TIDE_PRIZE=3 /tmp/tide 100 1 1 1 0` counts games in which everybody takes that one first (-1 is none).

**You hear what matters without looking.** All choices of sounds are in `TideSound.cpp`, and the board only says what happened. Shots and falling surfers stay underneath and get quieter the more of them there are. These come through, and everything else steps back for them: a leak, a boss winding up (the warning from the rounds, then the hit or what stopping it in time does), a crate, a full Backwash, a finished wave, a tower's big steps and a legend's trick. Every legend has a sound of its own. Below 35% life the tank's alarm goes on. The first of each special surfer in a wave says who is coming, towers talk when they are built or chosen, and everything that isn't allowed says so. `build/play tidesound <repo>` checks that every sound exists and is heard, and `build/play tidetape` with [sound_mix.py](../harness/sound_mix.py) makes a recording of a whole game without Unreal and measures it. The start and the end of a wave have seven versions each, and whatever was heard again and again steps back for a minute or two (`Worn` in `TideSound.cpp`, a slider in F1), so a long game doesn't get on anybody's nerves.

**Bosses make an entrance.** The first of each kind comes with the sound from the rounds, a big sign with name and weak spot, a camera that leans in and slow motion; when one falls there is a short slow motion too. The camera stays put while a tower is selected or being placed, and any key or click gives the island back. At the wheel there is only the sound. F1 can let in one boss after the other.

**A game is a day.** It starts around noon, the sun wanders on after each wave, and in the last one it nearly touches the sea. In a game that never ends the days come and go. The sun stands still during a wave, so shadows cost no more than before.

**How it ends:** the camera goes to the tank. A win has fireworks, and driver and towers jump. After a defeat the tank bursts with all of its water, and the surfers cheer. Then the page comes. `-MenuTest=tideisles -TideEnds` shows the day and both ends, `-TideWheel` a drive and a crate (with `-TideRank=9` all three talents, `-TideTook=1` the second of every two, `-TideFirst=12` no pictures for the first steps), `-TideFight` real fights, all best with `-UseFixedTimeStep -FPS=15` on a computer without a graphics card.

**What tells the player what a tower does** is in `TideCard.cpp`, made like build mode in the rounds and with the same signs. Pointing at a tower in the tray shows one sentence, four bars and what both sides become. Choosing one that stands shows both next steps side by side: cream is what it has, gold what comes on top, red what gets lost. Point at a number below to look further ahead. The wave board puts the sign that beats them under everybody who comes.

**One command checks the rules:** `bash harness/tide/check.sh` takes about a minute and says whether the rules, the merges and the car's ways still work, and how often an average robot wins on each level (about 80% on Medium, 60% on Hard and 18% on Storm). Run it after every change to the rules. Each counted game needs its own seed in `Game.Begin`, or all of them get the same prizes and look easier than they are.

**The bars are measured, not guessed.** `harness/tide/towers.cpp strength 6` puts every tower at every step into the same small team and finds how much more health crowds, a strong one and flyers may have. It prints `TideStrength.inl`. Run it again after every change to what towers do.

**New players meet the towers one at a time:** the water cannon first and another after every wave of a usual game. Whoever has played before has them all, and F1 can start that over.

**Special squares work like in the rounds** and have the same signs: more damage to crowds, the strong or flyers, slower surfers, more range, or more XP. A tower let go close to one stands right on it, and a merged tower keeps what both halves had. Every island has seven or eight, in `TideIslands.cpp`, and on most of them two stand so close that the towers on them can merge.

**A goal buys itself.** Click a later step on a tower's card, and the tower buys its way there as soon as there is XP, the cheapest step of all goals first and never on credit. Click it again to clear it. The number under the tower then says "3 > 5".

**To play it:** **More ways to play** on the title, then the Tower Defense postcard.

| | Mouse and keyboard | Gamepad |
|---|---|---|
| Pick a tower | Click it in the tray or drag it onto the island, or 1 to 0. Q and E go through them. H shows the heroes | LB, RB |
| Place it, or choose one that stands | Click. Anywhere on the tower counts, and another click takes the one behind it | Left stick or D-pad, then A |
| Upgrade left, right, with a tower chosen | Q, E, as in the rounds | LB, RB |
| Undo, until the wave begins | Z | LT |
| Goal: a later step the tower buys by itself | Click the step on its card | X with a tower chosen, each press one step further, after 6 none |
| Look closer, and back | Mouse wheel | Only from the car: take the wheel |
| Send the driver, or to a crate | Right click, or click with him chosen. Click a crate | X |
| Take the wheel, and back | Drive, or your key for build mode | Y with no tower chosen |
| Next ability that is ready | G, or its button on the island | Right stick up |
| Whom a tower aims at | T | Right stick down |
| Merge, sell | M, Delete | Y, right stick pressed |
| Start a wave, pause | Space | Menu |
| Backwash, once 30 surfers are down | F | RT |
| Speed, next wave by itself | Tab, R | Left stick pressed, View |
| Back | Esc | B |

- **A game** is 20 waves on Easy, 30 on Medium, 40 on Hard and 50 on Storm, with a boss every tenth, and the rules can go on for ever after that. A new kind of surfer comes on its own first, and after a hard wave comes an easy one. All lives left give three stars, 10 or more two.
- **Twenty-four islands and the king's own.** Eleven have a rule of their own. The others ask for different plans: long ones to learn on (Sunscreen Bay, Rubber Ring, Lazy River), crossings, two roads or a tide that picks the road every wave (Cactus Crossing, Flip-Flop, Twin Piers, Low Tide), little room or little time (Slippery Slope, Sandcastle, Rush Hour), and two for experts (Short Cut, Four Winds). How many wins open an island is its `Opens` in the tables. There are always a few new ones to choose from, and the king waits behind 13 wins.
- **How hard it is,** counted over 200 games for each island and level: a bot that plans, hires a hero and finishes its upgrades wins 100, 98, 97 and 80 of 100 on Easy, Medium, Hard and Storm, one that only looks for good places 99, 81, 62 and 14, and one that builds anywhere 95, 30, 7 and 0. Each island is balanced with its own health in `TideIslands.cpp`. A boss has less health on a short road, because there is less time to beat it. Count again after every change to towers or riders.
- **Where on the road waves are stopped:** about 70% of them between a third and three quarters of the way (`play reach`). Before that, half of them never got past the first third, and four towers at the entrance won nearly every game on all three levels. Three things changed that. New surfers wear a swim ring that lets only a quarter of every hit through, until it slips off after 30% of the road (bosses have none). Whoever loses too many seconds in one place gets stubborn and walks on, and can be held again further along. And everybody walks at a slightly different pace, so a wave stretches out. Four towers at the entrance now win about 55, 10 and 10 of 100.
- **How many surfers one can still tell apart:** about 35 to 45 at 1080p. It isn't the number that hides them, it's the pile: where towers hold a crowd, only a third of 45 kites could be seen well. So surfers push apart, whoever is held in one place for long gets stubborn, and waves are spread out so that few have more on the road at once.
- **Fifteen towers with two paths of six.** One path goes to 6, the other stops at 2, so a tower is one thing or the other. The steps have the names the game already uses. What a step did for the car now does something for the towers around. The last steps are mostly abilities the player sets off.
- **Merging** needs three upgrades on each of two neighbours and 250 XP. The button on a tower opens a page with every partner it has: both towers, what they become, how strong that is, and one button. That works with the mouse, the keys and a gamepad. The merged tower keeps both weapons with their own steps, frees a place, and has one trick of its own every few seconds.
- **The beach bag** (`TideBag.cpp`): six helpers that are used up, at most three in a game. A win brings one, a new win or the game of the day two, a game lost past the middle one. None with special rules or in the game of the day.
- **Free play** is a button on the page of the special rules: every island that is open, any wave, ten of any surfer or one of any boss, XP without end. Nothing counts there.
- **Islands that players draw** (`TideMaker*.cpp`): up to three roads, hills, water, special squares, who comes and with what rules, and a code that a friend pastes in. A code is checked before anything of it is used. The rules are in; the page to draw on comes next.
- **A game that waits** is one line in `FTideBoard::Keep`. Everything new goes into `KeepMore` and `ResumeMore` under a name of its own.
- **Talents:** at levels 3, 6 and 9 the driver picks one of two (`TideTalents.cpp`, 54 in all). The cards come up when the wave is over and the prize is taken. Without a pick nothing of it runs. What was picked stands on the driver's card, and the book has a chapter for all drivers.
- **Legends** are for the very end: Storm and endless games. A tower with six steps on one path takes in two more of its kind with five steps on the other, for about 3,900 XP, and both are gone. There is one for each kind of tower and only one of a kind in a game. Each does one great trick every five seconds by itself. `TideLegends.cpp` has them all, and `harness/tide/legends.cpp` weighs each against the three towers it was made from. They stand in a chapter of their own in the book. To see them: `-MenuTest=tideisles -TideLegends`.
- **After the last wave** it goes on for as long as it holds. Right away, and again after every fifth wave, come three bargains: a prize each, and a curse with it. There are fifteen curses in three strengths (`TideCurses.cpp`), and taking one again makes it stronger. Each of them is aimed at one way to build, never only at health: raincoats hurt whoever lives off water, union rules whoever builds the same tower five times, beach rent whoever builds many small ones. The score counts waves, more on a harder level, and four points for every strength of a curse a wave was survived with. So it pays to take one that hurts. What was carried stands on the last page, and the best score of each island on its plate.
- **Twenty-one kinds of surfers, ten bosses.** Hits are made of water, cold, wind, lightning, blows, spines or heat, and every surfer is weak or tough against some of it. Armour takes a fixed bite out of every hit, so it's bad news for many small ones. Flyers need a tower that reaches up. Against the plain Kite there are three good answers, so nobody has to buy the Giant fan: the fan blows him down, lightning strikes him, and the lighthouse burns holes in his kite. The one in the box has to be found first, and some put towers to sleep, which Max Volume prevents. Holding or pushing the same surfer again works less each time.
- **Heroes** are the drivers, one per game and free. They get better after every wave, learn a trick at level 4 and one at 8, and can't be bought better. Kevin copies another one, a different one each time.
- **Twelve special rules** for a whole game: less pay, all XP at the start, no breaks, bigger big ones, faster surfers, boxes, more bosses, six towers at most, only some towers (three kinds), and one life.
- **Jobs:** every island has four, such as "let nobody through for a win" or "beat 250 surfers by ramming". They show on the island page, in a game under the button Jobs with how far each one is, and count only in a usual game without a second try. The list is `Jobs` in `TideCareer.cpp`.
- **Waves:** `TideWaves.cpp`. Everybody meets the same forty, ten more come on Storm, and each island has six of its own in between ("The big duck race" on Rubber Ring, "Smugglers" on Short Cut). How many come in those is worked out from the wave they replace, so an island doesn't get harder by them. The Surfer king's island has thirty waves of its own on every level: one boss comes back every third wave, and he comes last.
- **The first game teaches by playing:** `TideSchool.cpp` has twelve short tips. Each comes when it's useful, with a ring around what it's about, and never again once you've done it. F1 has lines to hear all of them again or none.
- **The book** (on the island page) shows every surfer with what they're weak against and how many you've beaten, every tower with all twelve steps, and every merged tower once you've built it.
- **The workshop:** stars, jobs (two each), medals and won games of the day bring shells. They buy three steps for each tower, for the driver's car and for the tank, which then help in every game. All steps can be given back at any time for all their shells. The game of the day goes without the workshop.
- **Storm** is the fourth level, for islands won on Hard. It's meant for people with a good workshop: over 40 games each on Sunscreen Bay the three bots win 25, 57 and 77 of 100 with everything bought.
- **The game of the day** is the same for everybody: an island, a difficulty and a special rule that follow from the date. Random line-ups won between 4 and 48 of 48 games on each of the first 24 days, so none was impossible.
- **The boss of the week** (`TideWeek.cpp`) comes every Monday: one of the ten bosses as a giant, on an island with one road. He comes in waves 6, 12, 18, 24 and 30, one tier tougher each time. At the tank he drinks some lives and goes round again with the health he has left, and every time he drinks more. Meanwhile the other waves keep coming, up to the one before his next visit. His bar has three swim rings. Each one that bursts sets off his own trick, such as a busload of surfers, a nest full of eggs or time turned back. A beaten tier brings XP, five lives and, the first time that week, shells: nine for all five. After all five, extra large opens for that week, with more health and more thirst. The best result of each week is kept, and a wall shows which bosses were beaten as giants, and how far.
- **Time trials** change every Monday and Friday: 15 waves on one island with eight kinds of towers and a driver that are given. The clock only runs during a wave, so thinking is free, and as soon as everybody is out of the sea the next wave can be sent. A lost life costs three seconds. Gold is a quarter over the time the waves need by themselves, silver 60 percent over it, and bronze is for holding out. They bring three, two or one shell, and the best time is kept with what the clock said at each wave.
- **Both events are the same for everybody and need no server:** the date decides. They share the Events page with the game of the day, three postcards with the chosen one on the right, and open with the first win. Nothing from the workshop, the souvenirs or the beach bag comes along.
- **How hard the events are** (200 games each, [`weekly.cpp`](../harness/tide/weekly.cpp)): of the average robots 98% get past the giant's first tier, 48% past the third and 4% past the last. Of the good ones 41% and 85% beat all five. With six towers picked by chance no tower is needed and none is enough: with or without any one of them the share changes by 20 points at most, and of the fifteen kinds alone only lightning and the fan ever beat all five tiers, in the hands of a good player and in at most 3 of 10 games. The robots win about nine in ten trials, and gold only when they call the waves early. `weekly` checks the rules, `weekly giants`, `weekly teams` and `weekly trials` measure, and `weekly tune` finds how much health each boss needs to be as hard as the others.
- **Pictures of the events:** `-MenuTest=tideweek` clicks through all of it. `-TideWeeks=3` takes another week `-TideTier=2` begins with that tier and `-TideTrial` goes straight to the time trial.
- **Twelve souvenirs** (their own page on the island page, and a line in F1 for all or none) come with 2 to 90 stars and then help a little in every game: some XP, two more lives, wet surfers who stay wet, or a life ring that saves the tank once. All together they lift random line-ups on Hard from about a third to about three quarters of the games, so Hard gets friendlier the more of the mode somebody has finished. The game of the day goes without them, and counts how many days in a row somebody won.
- **Leaving:** a game is saved after every purchase between waves. The island page then has a Continue button, and it goes on with the wave you were in.
- **Music:** songs of its own, made with code: a calm one between waves, a march and a ska song that take turns with the island's map, a tango for the king, and two endings. Their parts come in as the road fills up, and bosses have their own part. See [art/sound](../art/sound/README.md#tower-defense-and-road-trip).
- **Losing:** the end page names the three best towers and says what would have helped. In the usual game the lost wave can be tried again from its start, with at least ten lives, as often as wanted. A game won that way gives one star.
- **What comes later:** at the right of the wave's plate stands the next boss or the next wave that mostly flies, two to five waves ahead (`Match::Ahead`). Before, half of the games an average player lost on Medium ended from full lives, most of them in the kite wave 29. Kites now also come in 24 and 26.
- **Hints:** if the next wave brings somebody none of the towers can hit, a red sign below the start button says so and what to build.
- **Is any tower useless or a must?** Counted over 3,000 games in which the bot gets five random towers: every one of the 30 paths is in winning teams, from about half to 70% of the games on Medium and a fifth to two fifths on Hard. Teams without anything against flyers lose more, so the towers that only reach the ground look a bit weaker in that count than they are.
- **Measuring towers:** `harness/tide/towers.cpp` checks every upgrade, merge, ability, hero, rule and surfer. `towers lab 1` says how each path does against crowds, fast ones, armour, flyers and a boss, `towers merges 2` what a merge is worth, `towers games 1500 2` which towers and heroes the winners had, `towers rules 200 1` how hard each rule is, `towers days 24` the same for the game of the day, and `towers souvenirs 500 2` what the souvenirs do. Each takes less than half a minute.
- **What each tower is worth:** `play worth 68 1 2.5` plays the same 204 games on three islands for every case: one more of this tower along this path, none of it at all, each hero, each merge against its two halves side by side, and Gnorman. It prints how many more or fewer games are won. The third number makes surfers tougher, so that about half the plain games are won and there is room both ways. `sides`, `never`, `pairs`, `heroes` or `gnome` takes only that part, and words after that only what has them in its name. A difference below 5 in 100 is luck. Everything takes about 20 minutes for each level.
- **Where it is in the code:** `TideTowers` has the tables and buying, `TideAttack` what towers do, `TideRiders` the surfers, `TideHeroes` and `TideRules` what their names say. `TideWeekShow` has the Events page and everything around the events, `TideShelf` the warning before a wave. `TideDefense` holds the game itself and knows nothing of Unreal. `TideBoard` is input, saving and F1, `TidePaint` draws it. `GameModes` and [modes.csv](../data/modes.csv) are the one list of modes, for this one and every other.
- **Counting without Unreal:** `harness/tide/play.cpp` plays it with three bots: one builds anywhere, one looks for good places, one also plans and merges. Its first number is the games for each island, level and bot, then come other values for health, damage and XP, 0.8 for 80%, and a single island. `tune` finds how much health an island needs, so that the middle bot wins 60 of 100 on Medium. `spots` says how much room each island has, `reach` how far each wave comes along the road (its last number 3 is a bot with only four towers at the entrance), `few` how often so many towers win, `same` how often one kind of tower wins alone, `waves` how strong each wave is, and `scene` prints one moment for `harness/tide/draw.py`, which draws it with the game's pictures.

```sh
c++ -std=c++20 -O2 -pthread -I Game/Source/WipeoutBuggy harness/tide/play.cpp $(bash harness/tide/rules.sh) -o /tmp/tide
/tmp/tide 40
/tmp/tide scene 4 1 20 12 8119 | python3 harness/tide/draw.py island.png
```

- **In the browser, also on a phone:** `harness/tideweb` builds the same rules and the same board as one HTML file, with the pictures, sounds and music in it. It needs Emscripten, Pillow, fontTools and ffmpeg. The drawing is its own (`page.js`), and so is the island: `TideScene.h` shows a picture of the real one and puts everybody on it as pictures taken in Unreal from the game's camera (`TideLens.h`). Whatever else changes in the `Tide` files is in both. F1, page **Browser**, has a switch back to the flat board. F1 is a button in the corner there. `play.js` plays whole games with the page's own buttons and says how each wave went, or who is stuck. `look.js` takes a picture of every island and `shoot.js` goes through the pages as a desk, a phone and an upright phone.

```sh
cd harness/tideweb && make -j4 && python3 pack.py    # out/tide.html
node play.js out/tide.html /tmp/game 3 1 7            # island 3, Medium, the seventh random player
```

- **New pictures for the browser:** when a tower, a surfer or an island looks different, start `/Game/Maps/Tide` with `-TideSprites=<empty folder> -TideOnly=towers -ResX=1920 -ResY=1080` (or `merged`, `heroes`, `tank`, `riders`, `bosses`, or `kind4` for one tower) and `-dpcvars=r.TextureStreaming=0`. The islands want `-TideOnly=isles -ResX=2340 -ResY=1080`. It takes everybody on a green and a purple floor and closes itself. `sprites.py <folders>` makes see-through pictures of that, and `pack.py` puts them into `harness/tideweb/real`, which is in Git.
- **Checks of the islands' own rules:** `harness/tide/quirks.cpp` plays each one and sees whether it does what its line says. It's part of `check.sh`.
- **Pictures of an island's rule:** the same with `-MenuTest=tideisles -TideRules -TideFrom=13 -TideTo=13`: as it lies there, with a tower in hand, and in a fight.
- **Pictures of an island's event:** the same with `-MenuTest=tideisles -TideEvents -TideFrom=3 -TideTo=3`.
- **Pictures of an island:** start `/Game/Maps/Tide` with `-MenuTest=tideworld -MenuTag=name`, and `-TideIsland=5` for another one. It puts up twelve towers and starts wave 14.
- **Tests in the real game:** `Test-Menus.ps1 -Tests tide,tidewin,tidelose` builds and merges, wins a whole game with mouse and keys, and loses one.

## How long endless lasts

Counted on 2 January 2027 with `bargains robots 200 <island> -1 <robot>`, 200 games each. The median of the last wave, and the median score.

| | Easy | Medium | Hard | Storm |
|---|---|---|---|---|
| Sunscreen Bay, average robot | 73, 6,532 | 76, 6,460 | 79, 6,538 | 83, 6,444 |
| Sunscreen Bay, careful robot | 79, 7,412 | 83, 7,592 | 92, 8,988 | 96, 9,220 |
| Twin Piers, average robot | 76, 6,968 | 76, 6,460 | 79, 6,538 | 83, 6,444 |
| Twin Piers, careful robot | 83, 8,016 | 85, 7,920 | 96, 9,768 | 99, 9,880 |

Nine in ten games end by wave 108, and none went past 119. The score of the same robot is nearly the same on every level, so levels can be compared. `bargains curses` shows what each curse does to each kind of crew, and `bargains check` tests the rules.

## How many towers it takes

Counted on 31 December 2026 with `play few 10`: games won of 100, before the change and after it. "Entrance" is four towers beside the first quarter of the road and no hero. The other columns are a bot that plans, with so many towers at most, anywhere on the island, and a hero beside them. Ten games stand behind each number of an island, so only differences of 30 and more mean something there. The last row counts 120.

| | Medium: entrance | 2 towers | 4 | 10 | Hard: entrance | 2 towers | 4 | 10 |
|---|---|---|---|---|---|---|---|---|
| Sunscreen Bay | 70 → 0 | 90 → 70 | 100 → 70 | 100 → 80 | 10 → 0 | 10 → 0 | 50 → 20 | 70 → 60 |
| Rubber Ring | 100 → 10 | 100 → 80 | 100 → 90 | 100 → 90 | 80 → 30 | 80 → 20 | 70 → 60 | 100 → 60 |
| Lazy River | 20 → 0 | 100 → 60 | 100 → 70 | 100 → 90 | 0 → 0 | 40 → 20 | 80 → 40 | 90 → 70 |
| Cactus Crossing | 10 → 0 | 100 → 70 | 100 → 80 | 100 → 100 | 0 → 0 | 60 → 40 | 100 → 50 | 90 → 80 |
| Flip-Flop | 100 → 90 | 100 → 80 | 100 → 90 | 100 → 90 | 80 → 60 | 50 → 10 | 90 → 60 | 80 → 60 |
| Twin Piers | 0 → 0 | 70 → 50 | 90 → 40 | 100 → 100 | 0 → 0 | 30 → 20 | 30 → 30 | 80 → 100 |
| Low Tide | 0 → 0 | 70 → 30 | 100 → 80 | 100 → 90 | 0 → 0 | 40 → 20 | 90 → 70 | 90 → 90 |
| Slippery Slope | 40 → 0 | 80 → 40 | 90 → 40 | 100 → 100 | 0 → 0 | 20 → 0 | 20 → 10 | 30 → 30 |
| Sandcastle | 40 → 0 | 100 → 70 | 90 → 90 | 100 → 100 | 20 → 0 | 80 → 50 | 90 → 80 | 100 → 90 |
| Rush Hour | 0 → 0 | 70 → 50 | 90 → 90 | 90 → 90 | 0 → 0 | 40 → 10 | 50 → 40 | 60 → 50 |
| Short Cut | 0 → 0 | 90 → 60 | 100 → 100 | 100 → 100 | 0 → 0 | 60 → 20 | 100 → 80 | 60 → 90 |
| Four Winds | 0 → 0 | 80 → 40 | 100 → 90 | 90 → 90 | 0 → 0 | 10 → 0 | 60 → 30 | 80 → 70 |
| **All** | 32 → 8 | 88 → 58 | 97 → 78 | 98 → 93 | 16 → 8 | 43 → 18 | 69 → 48 | 77 → 71 |

Easy stays easy: two towers and a hero win nearly every game there, before and after.

**What it was:** all the XP of 30 waves pays for two and a half finished towers, so few towers doesn't mean little money. It means everything in one place, and that was as good as spreading it out. One finished tower hit 8.5 times as hard as a new one.

**What changed,** in small steps, a few numbers at a time and counted after each:

| | Before | After |
|---|---|---|
| How hard towers hit after step 4, 5 and 6 (a new one is 1) | 3.2, 5.2, 8.5 | 2.8, 3.7, 5 |
| Health on Medium | 54% | 50%, and 2% more for every wave after the eighth |
| Health on Hard | 59% | 57% |
| Water cannon's Flood, Lighthouse's Searchlight and Lookout | 1, 1, 1.1 | 0.9, 0.85, 1 |
| Whirlpool's Plughole, Ramp tower's Kickboxer | 1.7, 0.85 | 1.85, 0.9 |
| Auntie Ouch's Sharp lessons, Tank Topps' two paths | 2.1, 1.1, 1.5 | 2.3, 1.2, 1.7 |
| What a hero gains with every level | 24% | 22% |
| Health on Rubber Ring and Flip-Flop | 1.1, 1 | 1.15, 1.08 |
| Special rules: Pay cut, Big trouble, Hot sand | 25% less, 60% more, 35% faster | 20% less, 45% more, 30% faster |

**Towers that are always or never worth buying:** none is useless. With five random towers every path wins between 50 and 71 of 100 games on Medium (58 to 84 before) and between 22 and 44 on Hard (30 to 61 before). Two were too good: nothing but Water cannons with Flood won 53 of 100 games on Medium, and nothing but Lighthouses with Searchlight 58. Now it's about 21 and 10 (`play same 4 1`). Only a hero is always worth it: without one, a third to a half fewer games are won.

**What's still open:** Flip-Flop is won from the entrance on Medium in 9 of 10 games, because its road crosses itself right there and four towers see most of it. A little more health there (1 to 1.08) hardly changed that, and much more would make the island too hard for everyone else. The rule Pay cut on Rubber Ring is the hardest game of the day in the first 24 (4 of 48 random line-ups won).
