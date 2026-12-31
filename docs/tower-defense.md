# Tower defense

**Being built by agents since 30 December 2026. Hidden until it's worth showing.** A mode of its own in the same game: a small island from above, no car, and surfers who follow one path to the tank. It uses the game's towers, surfers, bosses and merged towers, with its own prices and numbers. The usual rounds and races know nothing of it.

**It's shown in the real world,** in a level of its own (`/Game/Maps/Tide`, made by `Import-Art.ps1 -Only tide`). The rules (`Tide::Match`) run on a board of 1920 by 1080, one unit of it is 12 cm. `TideWorld` holds the camera, the rings and placing, `TideLand` builds the island with the coast's paint, plants and sea, and `TideCrew` moves the game's own towers, tank and surfers. Without that level, and in the browser, the board is painted flat.

**How `TideCrew` shows a match:** it reads `Tide::Match` and never changes it. It fills a round that isn't played (`ARoundGame::bStage`) with the real classes: `ATowerActor` for towers, `ACrowd` for surfers and bosses, `AFxField` for effects. Each tower attacks with its own real act, and damage there counts for nothing, because the match decides who is hit. A merged tower is two real halves joined by the game's own merging. Heroes are the drivers (`FShownCar`), each in a car of their own, because from above nobody sees who's at the wheel. Everything is shown larger than it is, or it would be too small from up there. Some effects are smaller on a stage, because a cloud or tornado seen from above hides who is under it.

**Hits, kills and big moves:** `TideCrew::ShowCues` looks at what the match has just reported (`Match::Effects`) and shows it with the game's own picture strips, stars, light beams and rings: a pop and stars for everybody beaten, what heroes throw, a leap with a turn for their abilities, a column of light and a ring for every ability, explosions and lightning where they strike, and a red glow under bosses. The camera is hundreds of metres away, so `AFxStrips::Reach` lets strips play that far, and `AFxStrips::Bigger` and `UPuffField::Bigger` enlarge them. Both are 1 in every round and race. When a boss comes ashore, `TideShelf` shows a sign with their name and plays their own entrance.

**Films:** `-MenuTest=tideshow -TidePart=1` films a small wave, `2` a thick one and `3` a boss, with `-MenuVideo`, `-FFmpeg` and `-TideNotes`. `harness/tide/score.py` adds the sounds afterwards.

**To play it:** F1, page **Game modes**, switch on "The menu also shows game modes that aren't finished". Then **Other ways to play** stands on the title.

| | Mouse and keyboard | Gamepad |
|---|---|---|
| Pick a tower | Click it on the right or drag it onto the island, or Q and E. H shows the heroes | LB, RB |
| Place it, or choose one that stands | Click. Anywhere on the tower counts, and another click takes the one behind it | Left stick or D-pad, then A |
| Upgrade left, right | 1, 2 | X, Y |
| Next ability that is ready | G, or its button on the island | Right stick up |
| Whom a tower aims at | T | Right stick down |
| Merge, sell | M, Delete | LT, right stick pressed |
| Start a wave, pause | Space | Menu |
| Backwash, once 30 surfers are down | F | RT |
| Speed, next wave by itself | Tab, R | Left stick pressed, View |
| Back | Esc | B |

- **A game** is 20 waves on Easy, 30 on Medium and 40 on Hard, with a boss every tenth, and the rules can go on for ever after that. A new kind of surfer comes on its own first, and after a hard wave comes an easy one. All lives left give three stars, 10 or more two.
- **Twelve islands,** and each asks for another plan: long ones to learn on (Sunscreen Bay, Rubber Ring, Lazy River), crossings, two roads or a tide that picks the road every wave (Cactus Crossing, Flip-Flop, Twin Piers, Low Tide), little room or little time (Slippery Slope, Sandcastle, Rush Hour), and two for experts (Short Cut, Four Winds). The first seven are open from the start, the next three after two wins, the last two after five.
- **How hard it is,** counted over 24 games for each island and level: a bot that plans, hires a hero and finishes its upgrades wins 100, 96 and 76 of 100 on Easy, Medium and Hard, one that only looks for good places 98, 80 and 45, and one that builds anywhere 70, 23 and 7. A boss has less health on a short road, because there is less time to beat it. Count again after every change to towers or riders.
- **Where on the road waves are stopped:** about 70% of them between a third and three quarters of the way (`play reach`). Before that, half of them never got past the first third, and four towers at the entrance won nearly every game on all three levels. Three things changed that. New surfers wear a swim ring that lets only a quarter of every hit through, until it slips off after 30% of the road (bosses have none). Whoever loses too many seconds in one place gets stubborn and walks on, and can be held again further along. And everybody walks at a slightly different pace, so a wave stretches out. Four towers at the entrance now win 69, 35 and 16 of 100.
- **How many surfers one can still tell apart:** about 35 to 45 at 1080p. It isn't the number that hides them, it's the pile: where towers hold a crowd, only a third of 45 kites could be seen well. So surfers push apart, whoever is held in one place for long gets stubborn, and waves are spread out so that few have more on the road at once.
- **Fifteen towers with two paths of six.** One path goes to 6, the other stops at 2, so a tower is one thing or the other. The steps have the names the game already uses. What a step did for the car now does something for the towers around. The last steps are mostly abilities the player sets off.
- **Merging** needs three upgrades on each of two neighbours and 250 XP. The merged tower keeps both weapons with their own steps, frees a place, and has one trick of its own every few seconds.
- **Nineteen kinds of surfers, ten bosses.** Hits are made of water, cold, wind, lightning, blows, spines or heat, and every surfer is weak or tough against some of it. Armour takes a fixed bite out of every hit, so it's bad news for many small ones. Flyers need a tower that reaches up, the one in the box has to be found first, and some put towers to sleep, which Max Volume prevents. Holding or pushing the same surfer again works less each time.
- **Heroes** are the drivers, one per game. They get better after every wave, learn a trick at level 4 and one at 8, and can't be bought better. Kevin copies another one, a different one each time.
- **Twelve special rules** for a whole game: less pay, all XP at the start, no breaks, bigger big ones, faster surfers, boxes, more bosses, eight towers at most, only some towers (three kinds), and one life.
- **The game of the day** is the same for everybody: an island, a difficulty and a special rule that follow from the date. Random line-ups won between 4 and 48 of 48 games on each of the first 24 days, so none was impossible.
- **Twelve souvenirs** (their own page on the island page, and a line in F1 for all or none) come with 2 to 90 stars and then help a little in every game: some XP, two more lives, wet surfers who stay wet, or a life ring that saves the tank once. All together they lift random line-ups on Hard from about a third to about three quarters of the games, so Hard gets friendlier the more of the mode somebody has finished. The game of the day goes without them, and counts how many days in a row somebody won.
- **Leaving:** a game is saved after every purchase between waves. The island page then has a Continue button, and it goes on with the wave you were in.
- **Music:** the calm tune between waves, then the coast's battle song, whose parts come in as the road fills up. Bosses have their own part.
- **Losing:** the end page names the three best towers and says what would have helped. In the usual game the lost wave can be tried again from its start, with at least ten lives, as often as wanted. A game won that way gives one star.
- **Hints:** if the next wave brings somebody none of the towers can hit, a red sign below the start button says so and what to build.
- **Is any tower useless or a must?** Counted over 3,000 games in which the bot gets five random towers: every one of the 30 paths is in winning teams, from about half to three quarters of the games on Medium and a sixth to two fifths on Hard. Teams without anything against flyers lose more, so the towers that only reach the ground look a bit weaker in that count than they are.
- **Measuring towers:** `harness/tide/towers.cpp` checks every upgrade, merge, ability, hero, rule and surfer. `towers lab 1` says how each path does against crowds, fast ones, armour, flyers and a boss, `towers merges 2` what a merge is worth, `towers games 1500 2` which towers and heroes the winners had, `towers rules 200 1` how hard each rule is, `towers days 24` the same for the game of the day, and `towers souvenirs 500 2` what the souvenirs do. Each takes less than half a minute.
- **Where it is in the code:** `TideTowers` has the tables and buying, `TideAttack` what towers do, `TideRiders` the surfers, `TideHeroes` and `TideRules` what their names say. `TideShelf` draws the souvenirs, the game of the day and the warning before a wave. `TideDefense` holds the game itself and knows nothing of Unreal. `TideBoard` is input, saving and F1, `TidePaint` draws it. `GameModes` and [modes.csv](../data/modes.csv) are the one list of modes, for this one and every other.
- **Counting without Unreal:** `harness/tide/play.cpp` plays it with three bots: one builds anywhere, one looks for good places, one also plans and merges. Its first number is the games for each island, level and bot, then come other values for health, damage and XP, 0.8 for 80%, and a single island. `spots` says how much room each island has, `reach` how far each wave comes along the road (its last number 3 is a bot with only four towers at the entrance), `waves` how strong each wave is, and `scene` prints one moment for `harness/tide/draw.py`, which draws it with the game's pictures.

```sh
c++ -std=c++20 -O2 -pthread -I Game/Source/WipeoutBuggy harness/tide/play.cpp Game/Source/WipeoutBuggy/Tide{Defense,Islands,Towers,Riders,Attack,Rules,Heroes}.cpp -o /tmp/tide
/tmp/tide 40
/tmp/tide scene 4 1 20 12 8119 | python3 harness/tide/draw.py island.png
```

- **In the browser, also on a phone:** `harness/tideweb` builds the same rules and the same board as one HTML file, with the pictures, sounds and music in it. It needs Emscripten, Pillow, fontTools and ffmpeg. The drawing is its own (`page.js`), and so is the island: `TideScene.h` shows a picture of the real one and puts everybody on it as pictures taken in Unreal from the game's camera (`TideLens.h`). Whatever else changes in the `Tide` files is in both. F1, page **Browser**, has a switch back to the flat board. F1 is a button in the corner there. `play.js` plays whole games with the page's own buttons and says how each wave went, or who is stuck. `look.js` takes a picture of every island and `shoot.js` goes through the pages as a desk, a phone and an upright phone.

```sh
cd harness/tideweb && make -j4 && python3 pack.py    # out/tide.html
node play.js out/tide.html /tmp/game 3 1 7            # island 3, Medium, the seventh random player
```

- **New pictures for the browser:** when a tower, a surfer or an island looks different, start `/Game/Maps/Tide` with `-TideSprites=<empty folder> -TideOnly=towers -ResX=1920 -ResY=1080` (or `merged`, `heroes`, `tank`, `riders`, `bosses`, or `kind4` for one tower) and `-dpcvars=r.TextureStreaming=0`. The islands want `-TideOnly=isles -ResX=2340 -ResY=1080`. It takes everybody on a green and a purple floor and closes itself. `sprites.py <folders>` makes see-through pictures of that, and `pack.py` puts them into `harness/tideweb/real`, which is in Git.
- **Pictures of an island:** start `/Game/Maps/Tide` with `-MenuTest=tideworld -MenuTag=name`, and `-TideIsland=5` for another one. It puts up twelve towers and starts wave 14.
- **Tests in the real game:** `Test-Menus.ps1 -Tests tide,tidewin,tidelose` builds and merges, wins a whole game with mouse and keys, and loses one.
