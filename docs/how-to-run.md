# How to run it

**Just play:** double-click **Wipeout Buggy** on the PC's desktop. It opens on the title. Press Enter four times and you're driving with what you picked last time. Alt+F4 closes it, Alt+Enter switches between full screen and a window.

## Controls

| | Keyboard | Gamepad |
|---|---|---|
| Gas, brake and reverse | W, S | RT, LT |
| Steer | A, D | Left stick |
| Boost | Shift | A |
| Brake, and drift with steering | Space | B or X, in a race RB too |
| Throw item 1. Hold to aim, let go to throw, tap to drop it behind you | Left mouse button or Q | LB |
| Throw item 2 | Right mouse button or E | RB |
| Move the ring while you aim | Mouse | Right stick |
| The car's trick, crowd surfing for the buggy. A second press ends a wheelie | F | Press the right stick (R3) |
| Flip, in the air | Hold W for forward, S for backward | Hold RT or LT |
| Steer a little, in the air | A, D | Left stick |
| Change the camera, in a round | C | D-pad down |
| Watch the crowd for as long as you hold it, in a round | V | Press the left stick (L3) |
| Turn the view, with the free look camera | Mouse | Right stick |
| See every sign for as long as you hold it | Tab | D-pad left |
| Back on track | R | D-pad up |
| Start the next wave early | Enter | View |
| Build and upgrade towers | B | Y |
| Use your item, in a race | E | Y or LB |
| Pause, settings, start over, leave | Esc | Menu |
| Show or hide controls. A key you give to something else does only that | H | |
| Menu for trying things out | F1 | |
| Something is wrong, annoying or great: keeps a picture and the moment | F3 | |
| Next setup | F2 | |

The arrow keys work too. Landing flips and holding drifts fill the boost bar. A drift also slows you down, so you can brake into a bend with it. Keep Space held and steer the other way to swing from one drift into the next.

Hold W or S over a big jump and the car flips by itself, also when you were holding it since the ground. It only starts a turn it can finish, so small hops stay level and holding W never ends on the roof. Let go and it straightens out. The other key stops the turn. Space does nothing in the air. To swap the direction of the flips, set `bGasFlipsForward=False` in `Game\Config\DefaultBuggy.ini`.

You can change the buttons in the settings. In a race they're in the pause menu. There, E, Y and LB always use your item.

## Menus

Arrows, W A S D, the D-pad, the left stick and the mouse all move the duck. Enter or A picks, Esc or B goes back, and Q and E or LB and RB switch pages. When the duck sits on something you've already picked, Enter moves on.

- **Before a round:** the map, then how hard, then driver and car, then your towers. You start with four spots, stars open more, and eight is the most. A locked spot says how many stars it takes. You may bring fewer than you have spots for, but at least one. See [tower-spots.md](tower-spots.md). A click on a map or a difficulty goes straight on. Back is always in the top left corner.
- **The mouse** has its normal pointer in every menu, while building and while a chest is open. It's gone while you drive or use a gamepad.
- **Settings:** a click on a line shows all its choices. Screen and resolution only change when you press "Use this", and the game asks once whether you can see the new picture. If you don't answer, the old one comes back after 10 seconds. Borderless always uses your screen's own resolution, so picking another one switches to full screen.
- **Garage:** spend points on engine, suspension, tires and armor. It counts from the next round on.
- **All upgrades,** in the main menu and the pause menu: every merge with what it takes, and what each level of every weapon, effect, tower and car part does. In a round it marks what you have. See [upgrade-book.md](upgrade-book.md).
- **Leave and go on later:** after the first wave, "Save and leave" in the pause menu puts the round away, and closing the game does the same. "Continue" on the title starts at the wave that was next. In the middle of a fight, that wave starts again. There is room for one round, and it's gone once the round ends.
- **Points:** every cleared wave pays, also when you lose. A saved round pays when it ends, or when you start another one. The first win on each difficulty pays extra.
- **Soon** or **Coming soon** means it's planned, but not in the game yet.

## Your saved game

It's in `%LOCALAPPDATA%\WipeoutBuggy\Saved`, outside the game's folder, so a new version never touches it.

| File | What's in it |
|---|---|
| `Profile.json` | Points, garage, unlocks, records and your last picks |
| `Settings.json` | Settings and buttons |
| `Round.json` | The round you left, for "Continue" |
| `*.copy.json` | The same save once more. Used if the first one breaks |
| `*.previous.json`, `*.older-1.json` to `*.older-3.json` | The save before, and copies from three earlier days |
| `*.before-f1-*` | Your save as it was before the F1 menu first changed points, stars, drivers or cars, one for each time you played |

If a file is broken, the game goes back to the newest good one, keeps the broken one beside it, and tells you on the title.

## A round

Surfers come off the ships and walk to the water tank. Keep it from bursting for 5 waves. More roads open in waves 3, 4 and 5.

- **The screen is calm.** Your health is always there, and every other sign comes when it matters. Hold Tab, or left on the D-pad, to see all of them. Rather have everything all the time? Settings, Comfort, "Signs while driving". Which sign comes when: [calm-screen.md](calm-screen.md).
- **Waves come by themselves.** You have 20 seconds before the first one and about 6 between two. Enter starts the next one early. Rather decide yourself? Settings, Comfort, "Next wave".
- **Your buggy** sends out a wave of its own whenever surfers are close. Driving into them works too, but it slows you down and hurts a little.
- **Towers:** B stops time and lifts the camera. Pick a tower, then any place on the ground: green is fine, red says why not. Or the place first and then the tower. The marked squares are always good places. With a gamepad, the right stick moves the view and the tower goes in its middle. Every tower has two paths with 6 upgrades. Only one path can go past 2.
- **Two ways to upgrade:** pay with XP, or wait until the tower has filled its own bar by fighting. Paying empties that bar.
- **Damaged buggy:** drive into the garage under the tank. It takes a few seconds.
- **Knocked-out tower:** park next to it, or pay.
- **Kicker, the ramp tower:** drive between her sneakers and hold the gas for a flip. The better your jump, the higher her score, and every flip makes her kid shoot faster for a few seconds.

The short list of 5 waves only has normal surfers. Switch to all 30 waves on the Round page of the F1 menu to meet the rest:

- **Small surfers:** quick and weak.
- **Tower breakers:** head for the tank and smash the towers they come close to on the way.
- **Car hunters:** only want you. Your car is faster, so one alone is harmless, but they come in packs and cut off your way.
- **Kite surfers:** fly straight to the tank. Jump into them, or let the giant fan blow them down.
- **Crowd carriers:** nine small surfers in one coat. They all jump out when you beat it.
- **Rubber surfers:** wear all their swim rings at once. Small hits bounce off and water does almost nothing. Use lightning, fire, strong hits or your car.
- **Leaders:** carry a chest on their back. Beat one and it's yours. If he reaches the tank, it's gone.
- **Chains:** run around your car, join hands and close the ring. Jump out, or drive through the one who needs the toilet.
- **Tough surfers:** water wings and pool noodles mean tough, a cooking pot on the head means very tough.
- **Surf van:** the boss halfway. It stops to let surfers out, and it rams you. When it stops turning, get out of its way.
- **Board giant:** the last boss. His board takes most of the damage from the front. Ram him from behind to stun him.
- **Kite captain:** takes half the damage in the air. Jump into him or let a fan blow him down, then hit him while he's on the ground.
- **Shark rider:** dives and bursts out of the sand next to a tower. Nothing reaches her under the ground, so watch the fin.
- **Surfer king:** after his third plunge a big wave rolls down his road. Jump over it. The pink plug behind him is his weak spot.

You lose when the tank is empty or the buggy is wrecked.

In the building view, the mouse, the arrow keys or the left stick pick things. Enter or A confirms, Esc or B goes back. Drag, W A S D or the right stick move the view, and the mouse wheel or the triggers zoom. The number keys take a tower: 1 is the first card, 2 the second, and 0 the tenth. LB and RB go to the next or the last tower you can pay for. With more than five kinds the cards are slim, and a sign above the card you're on says what that tower does.

## A race

Every race has its own card in the menu, in the row **Races** below the maps. Click one, pick driver and car, and press **Race!**. A race opens when you win the map above it, and then you can drive it as often as you like. The first win opens the next map. A locked card says what opens it. At the finish you choose between going on, racing again and the menu.

To try a race that's still locked, press F1. **Every race is open from the start** on the page **Progress** opens all cards, and the page **Go racing** starts a race right away. **Salt Rush** is about 1.9 km long, with seven rivals, and you drive your own car with its garage upgrades.

- **Flying start:** press the gas just before GO.
- **Hurt the others:** ram them, land on them, or throw what you find in the item boxes. The first 10 hits pay 4 garage points each.
- **Red signs on the road** drop the bridge above onto whoever drives behind you.
- **Shortcuts:** two wooden piers cut off a bend each. Falling off costs more than they save.
- **Your life ring** empties when you're hit. At zero you wipe out, and come back with a full one.

Backspace starts the race over at any time.

## The F1 menu

F1 opens a menu for trying things out while you play. Changes work right away. Only the [copy for friends](for-friends.md#f1-and-f2-are-off) leaves F1 and F2 out, unless it starts with `-F1`.

On the ship, corn field, airport, ski valley and moon, **Garage test drive** puts the car facing either door. **Ship test drives** starts on either side of the round jump or the folding pool sign. **Airport test drives** puts you at the runway chevrons, the engine test circle, the back of the HOME sign or the view of the terminal from the garage. **Ski test drives** starts beside the red or blue piste markings. **Moon test drives** faces Earth on the climb out of the crater. Press Enter to return to the same approach.

**The pages stand in groups:** Driving, Cars, Weapons, Towers, Surfers & bosses, Rounds, Maps & races, Picture, sound & speed, and Tests. Click a group and its pages stand below. It opens the page of that group you used last. Groups and pages together never take more than a third of the panel. If a group ever outgrows that, its pages scroll with the wheel.

**The search** is at the top, or Ctrl+F. Type a few letters and it shows every page and every single line that fits, with its value. The pages you used last come first, and before you type anything it lists them. Several words narrow it down, also across page and line: "camera height". Enter or a click goes there. Left and right change a line right in the list, and Delete resets it. While you type, the keyboard is only for the text: the car doesn't drive, and Backspace only erases letters. Esc or a click beside the menu gives the keyboard back. Backspace right after Enter goes back to the search.

**Rather have one long list as before?** Page **F1 menu**, "Pages in groups, with a search". Resetting everything leaves that line alone.

**With the mouse:** click a page, a line or a value. Numbers have a slider to drag, and − and + that keep going while you hold them. The wheel scrolls, or changes the value it's over. The round arrow resets a line, and "Reset this page" the whole page. The game keeps running and you keep driving with the keyboard.

**With the keys:**

| Key | What it does |
|---|---|
| Tab | Next page, through all groups |
| Page Up | The page before |
| Ctrl+F | Search |
| Up, Down | Pick a line |
| Left, Right | Change it |
| Enter | Do it, on lines like "Jump to a place" |
| Delete | Reset this line |
| Backspace | Reset everything |
| F2 | Switch between your three saved setups, also while the menu is closed |

Blue lines differ from the default.

| Page | What's on it |
|---|---|
| Problems | Write something down (F3), whether it asks for words, whether F3 also puts a zip on the desktop, a zip of the last one, go back to any kept moment, open the folder. See [play-log.md](play-log.md) |
| Your rounds | Whether your rounds are written down on this PC, the 10-second slow-moment black box (on/off, adaptive spike ratio, live status), from how many milliseconds on a picture counts as slow, open the folder |
| F1 menu | Pages in groups with a search, or the old list. Forget which pages were used last |
| Maps | Go to any map right away. A map whose level isn't built yet says so |
| Desert | Only on Redwater: ripples in the sand, cracks in the hard ground, the layers in the rock, sunlight and haze |
| Snow | Only on snowy ground, so far the ski valley: ridges on the pistes, drifts, painted lines and rings, sparkle, how blue the snow is, white spray from the wheels, sunlight and haze |
| World | Height of the waves, how clear the water is, wind in the plants, how many seagulls there are and how shy they are |
| Trees and plants | Only where plants grow: whether the graphics card or the processor picks what to draw, how far away they keep their detail, and their shadows |
| Animals | How many vultures, tumbleweeds, herons and beavers there are and how shy, whether surfers startle them, wind and gophers for the tumbleweeds, bringing one in front of the car, watching every move |
| Strips | Splashes, sand and mud from little balls or from picture strips, their size, speed and glow, how many there may be and how much of the road and the screen they may cover, 50 splashes at once with what they cost, a strike, an explosion, a fire |
| Every strip | A button for each picture strip that plays it in front of the car, in any color |
| Driving | Which car you drive, new, today's or fully upgraded, three setups for each car, speed, grip, drifts, jumps, flips and springs. Two lines are about flips that end on the nose: whether a flip only starts if it can be finished, and what boost does while a flip points down. Three more switch the invisible walls at the tank, which keep cars from getting caught there, show them as lines, and let the camera look past the two signs beside the entrances. Three more do the same for the walls between the houses of the dam's town, and one of them takes away the lost things and the sign in the closed gap there. Two are for the walls in the coast's creek, below the first bridge, and the last two for the walls from `data/map_guards.csv`, so far at Redwater's mine and pier. One line says from how high above the ground a slow car counts as jumping, so it doesn't get the hop that's meant for a car on its roof or side. One says how much room a car needs above its roof before it's put back on the road under a bridge or a shortcut, and not on top of it |
| Brand new cars | Drive the car new, as usual or fully upgraded, or try every upgrade at one level, in rounds and races. How much weaker new cars are, all at once from 0 to 200%, and each part of it: top speed, acceleration, boost, grip, steering, brakes, steering in the air and health. Also how hard slow cars get pushed before the big race jumps |
| Camera | Two ready-made views, far and high or closer and lower, then distance, height, how much of both the small motorcycle keeps (80%, so it comes closer), how quickly it follows, width of the view, shake, how see-through houses get when they stand in the way. Whether a tower right in front of the camera gets small until the camera is past, and how small. Whether big map pieces without a wall, like a plane's tail or a line of pennants, turn see-through like houses. Shows how many towers are small right now and how many such pieces this map has |
| Look around | In a round: which camera, behind the car, free look or watch the crowd. For free look when and how softly it swings back, how fast the mouse and the stick turn it, up and down flipped, whether the view holds still while the car turns. For the crowd how many it watches right now, how far away and how big a group has to be, how far, how fast and how softly the view turns, how much faster while the key is held, where the group sits in the picture, how much farther, higher and wider it gets, how much road stays in view, and when it changes to another group. For every camera in a thick crowd: how many surfers are right around the car and how far it has lifted, within how many metres they count, at how many it starts and is all the way up, how much farther and higher it gets, and how softly. See [driving-cameras.md](driving-cameras.md) |
| Playground | Jump to a place, slow motion, endless boost, a jump meter with your records |
| Go racing | Drive any race whose level is built, from any map |
| Beside the road | Only on Pipe Dream: whether big rocks stop you, and rocks, grass and the layers on the cliffs on or off, to see what they cost |
| Pipe Dream's surprises | Only on Pipe Dream, see [pipe-dream-surprises.md](pipe-dream-surprises.md). The bathtub, the sneaking forest and the toll booth: each one on or off, race from just before it, set it off right now, how early it starts, its size, how many firs, and whether they wait for you or for the first car |
| Signs | Few signs while driving, or everything. All of them for 5 seconds. With few: how big they are, how long one stays, how many arrows there are, the arrow to the biggest crowd, how close surfers have to be for it to go and how many of them it takes, from which wave the throws, the trick and the small map come, how thick the outline around the trick's name is while the trick runs, how much room the duck gets above the buttons on a race's end card, and for every single sign: when it matters, always, or only with Tab |
| Race | Switch the driver behind the wheel, start from any point of the track, take any item, how long item boxes stay away, bridges, endless life, after how many seconds a race is over, whether a missed plane still pays. Also the small map: on the right under the style points, at the top in the middle or nowhere, and how big it is |
| Race rivals | **After you:** how aggressive they are, how many come at once, how long you see an attack coming, your break after a hit, which cars they go easier on, how hard they ram, and "Attack me now", which sends the closest one to ram you, squeeze you to the edge, block you or brake in front of you. **Catching up:** how fast rivals ahead of you and behind you may be next to your usual speed, from how many meters on, how much of the end of the race goes without it, whether they ease off when the flood of Down the Drain carries them, how fast they are on the last part next to your car, this race's own number on top of that, how much of the waiting far ahead this race wants, and your usual speed right now. **Always:** how fast they are altogether, how many mistakes they make, whether they back out when stuck and for how long, how many seconds before a stuck car is rescued, how far a car has to move to count as not stuck, and how many rivals there are |
| Round | Waves by themselves or when you say so, the time before the first one and between two, how many may be left when the next one comes, whether it waits for a boss, how many of the last wave may be left when they give up (switched off), start it now. Endless health, skip to a wave, whether the final boss ends the round where the maps table says so, 5 or 30 waves, from which wave on chests can bring a second weapon, and how many waves later there is room for the next one, drop in any enemy or boss, free towers at any tier, the most kinds of towers you can bring (8), every tower spot open without stars, how many spots are open right now, how many tower parts are in view and how many of them are different, how many kinds a round without the menu gets, XP, the speed of surfers, whether everybody hits the car and how hard, what counts as fast and what that does to small surfers and the monster truck, how fast geese are, the lit road while building, the two lines after a wave, how far away something has to be for an arrow, bosses in the preview, the lit road and the lines where surfers will walk while building, whether an upgrade can undo a better one of the tower's other path or of a lower tier (it can't; off is as it was), 100 XP for every tower's own bar, and how much faster towers close to the buggy fill theirs, how much less damage they take close to the monster truck, and how long finished freezers wait for each other before the next Ice Age |
| Balance | The numbers from before the balancing or the new ones, right away while you play, how many surfers come, how much everyone takes, how much bosses take, how hard towers hit, and how long a full tank lasts at least when a crowd stands at it (60 seconds, and 0 is no limit). One button puts you right before the last wave with 30 towers, half of them finished, and four finished weapons. Surfers who are already on the island keep their health |
| Crowd | The most surfers at once, who leaves the road, how many of a wave come along its main road, three numbers that are switched off until somebody turns them up (how often the main road is the one nearest to the car, how many surfers turn to the car when it comes near and from how far, how much likelier the car's side of the tank is for whoever leaves the road), how many surfers send a car hunter instead late in a round, whether surfers ride towards the car (on by default), the first wave with riders, how many waves they take to reach full numbers, how many start each second (zero stops them), how many can ride at once, their speed, how far ahead they aim, where they slow down and get off, the longest ride, how much damage the board takes, how hard attacks and collisions hit afterwards, how much of their tower XP the defenses can still earn, how far their stars fly to the car, after how many seconds somebody out of reach is brought back and how close land has to be for that (switched off), how long to spread groups out for an earlier boss and for the last boss, how far around they go, how big the groups are, how much they weave, calmer first waves, the bosses' shadows, how wide and how dark they are, how close big ones have to come to turn on a tower, 100 surfers at once |
| Final Boarding Call | Only in that race: whether the plane at the end rolls away, a race from just before the runway, start the plane now, its speed, its head start, how long its door stays open, how hard it takes off, when the rivals stop waiting for you and go for the door, and how long before it closes they get there |
| Race belts | Only on races with belts, so far Final Boarding Call: whether they carry cars along, how fast they run, whether the ones that run against you are slower for slow cars, whether rivals look for the better one, whether driving against one counts as being stuck, and a race from just before any of them |
| Down the Drain | Only in that race: how hard the flood pushes, how much more it helps whoever is last, from which speed on it stops, whether the finish line floats away, how far ahead of you it stays, let it go now or put it back, how fast, how white and how rough the water is, how fast the drain turns its toys, whether wheels throw up water on the flood, and what the flood gives you at this spot |
| Down the Drain: the look | Only in that race: the clouds, how golden the horizon is, haze, the rock faces at the quay, and the railing on the aqueduct |
| Abandon Ship: what you see | Only on Abandon Ship: the arrows and words on the road, the posts and flags, the paint on the walls, the furniture, the roof's beams, its ceilings and lamps, the hull with the funnel, the duck, the beach, the corn and everything far away, each one on or off, to see what they cost. Also how strong the planks, tiles and seams on the floor are |
| Black Run | Only on Black Run: gravity that fades on the last 600 m, on or off, how much is left at the top, where it starts and ends, and a race from just before the climb |
| Black Run: what you see | Only on Black Run: the orange arrows, the posts and flags, the fir trees, the snowmen and other fun, the chairlift, the clouds, everything far away, the stars and what stands on the moon, each one on or off, to see what they cost |
| Abandon Ship | Only in that race: whether the sinking ship leans, how far and how often, how fast cars slide along, how much the picture leans, from where to where, and a race from just before the slide |
| Building | Towers anywhere or only on the squares, how close they may be to each other, to roads, to the tank and to where surfers land, how uneven the ground may be, how many there may be, what stands under towers on a slope (this map's own, another map's, or a plain block), how far that stands above the ground, one wide base under merged towers, whether surfers go around towers, a freezer on the steepest place around the car, 5,000 XP |
| Race corn | Only in a race with corn. Whether rivals open lanes through standing corn themselves, how flat a lane has to be for them, how wide a car's lane is, how much speed standing corn leaves, how high it is, corn on or off, flat corn as combed straw or as plants, everything beside the road on or off to see what it costs, all shortcuts flat, all corn standing |
| Race speed | Only in a race. Counts what the race holds into `Saved/Census`. Rivals' wheels and propellers without shadows, item boxes without shadows, a rival's wheels sharing their models, far spectators in their lighter versions, the seagull and the items loaded and prepared before the start, the tower finale's models and pictures left out, memory cleared at the start and after the finish instead of while driving. How many files the race has stopped and waited for since its start signal, how long the start signal waited for what was still arriving, when memory was last cleared, and how many long pictures this level has had, each one in the log with its reason. And a price for each thing in a race: hide the spectators, the cones and tires, the rivals' wheels, riders or bodies, the item boxes, the plants or everything else that stands there as copies, to see what it costs. [race-speed.md](race-speed.md) has the numbers |
| Race extras | The camera flight over the start grid and the one around the winner: on or off, how long, how fast, how far and how high, and each one right now. Also opens the race's own settings page |
| Kicker | The ramp tower at any tier, a shortcut to her ramp, the score of your last jump, how hard the ramp throws you, how long you hang in the air, how much she helps you aim, how far her boots shoot out |
| Gurgle | The whirlpool at any tier, everything he can do right now, 25 surfers for him, how hard his whirlpools pull, how fast surfers go round, how many whirlpools at once, how much surfers slow down in them, how often he burps, how long a boss is safe after a Royal Flush (switched off) |
| Glare | The lighthouse at any tier, High Noon and the foghorn right now, 25 surfers for her, how fast she turns her head, how many burning shorts you see |
| Whistler | The lifeguard post at any tier, everything he can do right now, 25 surfers for him, wrecking your car to see the helicopter, carry off a crowd carrier or wrestle any boss right now, their own moves for that on or off, how much The Big Hunk can take, how fast his lifeguards run, how far they throw surfers |
| Max Volume | The speaker at any tier, a tape for you, a tape for every tower, all the way up, the next sheet on his flip chart, how strong his boosts are, how far he reaches, how long tapes play, how often and how close you have to pass, whether boosts add up, who wears a sweatband and where it sits, lines to everybody he reaches, how loud he talks, and how much of the damage came from him |
| New towers | For Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha: all five for free, the best trick of the closest one, knock it out, repair it, how hard they hit, how often they do things, how far they reach. The moves on their own pages play with their sounds |
| Auntie Ouch | The urchins at any tier, fill or clear the ground, three on your bumper, any of her moves, an urchin, Big Sister or the beanbag in front of you, everybody near you hops, her best trick right now, 25 surfers for her, how many lie there, how long they sleep, how long people hop, and circles where they lie down |
| Sublet | The hermit crab at any tier, follow me, go home, his best trick right now, 25 surfers for him, how far he goes, how fast he walks, how long he follows you, any of his moves, mail him to your car, feet and wheels that follow the ground, and a line along his way |
| Tank Topps | The shirt cannon at any tier, a shirt for everyone near you, his best trick right now, 25 surfers for him, how many are on the team, how long a shirt lasts, how hard the team hits, how many on the whole map, one team member who never changes back, any of his moves, drop any enemy in with a shirt on, make a captain, shrink all shirts, and sign the boss who's here |
| Norbert | The signpost at any tier, point where your car looks, one bus or double-decker now, one falling sign now, any of his moves, his best trick right now, 25 surfers for him, how far they walk, how many follow a sign, how often one surfer believes him, how fast everything on him turns, the big arrow follows your car, and lines where the detours go |
| Clamantha | The bank at any tier, fill the vault, pay out, send the shark, any of her moves, how full she looks, her best trick right now, 50 XP next to her, 25 surfers for her, interest, how much fits into the vault, credit on or off, and how much XP she saved in this round |
| Big Phony | The decoy at any tier, throw a bag now or at whoever is chasing you, 25 surfers for him, World Premiere, Topple and Blockbuster rocket right now, any of his moves, which bag, how often, how far, pull radius, room, health, max time, smallest crowd, only one bag on the map, car hunters, his own lure reach, rest time, flight time/height/somersaults, and circles for his reach and the bag's |
| Newer enemies | Drop in rubber surfers, leaders, chains and tough surfers, send the closest chain after you, how long a chain takes to close and how fast it runs, rubber and gear on or off, how much gets through kitchen armor without upgrades, whether washed kitchen armor comes off. The same page has the ten with a job of their own: drop them in, let the closest one show its next move, take his things, expose all cardboard sneaks, let a hitchhiker jump on, and what each of them does, from how many people the worried mum dresses to how long a tower sleeps |
| Enemies in the waves | Which of the newer enemies come in the waves, all or one by one, whether those without a model come too, and how many. Good for leaving somebody out whose model or code doesn't work yet |
| Surf van, Kite captain, Board giant, Shark rider, Surfer king | One page for each boss: drop one in, start any of their moves right now, and every number of them. When none is around, a move button drops one in first. How the moves work is in [boss-moves.md](boss-moves.md) |
| Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus, Planet Gouda | **Needs the patch** in [new-bosses/game-code.md](new-bosses/game-code.md). One page for each of the five new bosses: bring one in on any map, start any move right now, wear it down to the next phase, red spots where hits land, whether they push the car, and every number of theirs |
| Merged towers | Put any of the fourteen on the closest pair of squares, start its attack, send surfers, drive through it, knock it out, split it again. Send a big enemy or a boss. Switch everybody's own moves off and on, the surfers' too, choose how often bosses stop for their joke, and change the size of snow globes and foam hats. Damage, pauses, how long surfers are stuck, how many get the full show, a calm version, and merging in normal rounds or for free. Play any of their movements. For the two with Max Volume: open the whirlpool or the arrows in front of you, how big and how fast the whirlpool is, the rubber rings, the coach's score, and how long the crowd hesitates. How to switch them on is in [merged-towers.md](merged-towers.md) |
| Weapons | Every weapon at any level, and the super weapons. 0 takes it off the car, and one step after level 5 is its mini evolution |
| Effects | Every effect at any level |
| Effect extras | Drop five hot dogs, get hungry, prick the nearest surfer, a trick without a trick, the grudge in numbers above every enemy, the aerial with its charms, how big it and they are, and all of them in turn, how many enemies show their socks, notes and spines, a second effect as the key for nine merges, and how long wet socks, show-off and the stumble last |
| Loot | A chest right in front of the car or on every spot, three on the same spot to see them land side by side, six weapons at once or the three steady ones alone, everything for a merge and a chest that asks, merging right now, how long a chest waits before it offers a merge, how many chests there are and how long they stay, damage, firing speed and shaking. How long a merge rests after "keep both" before a chest asks again |
| All upgrades | Open the page with all upgrades, which tab it opens on, the marks for what you have in this round, whether merges you've started come first, what isn't in the game yet, and a merge on the car that is nearly there |
| Finds | Go to any shrine or secret, a column of light on each, their rewards, the wheel's next blessing and curse, driving the shopping cart, Gnorman and a boss, and their numbers |
| Surprises | See [surprises-code.md](surprises-code.md). The treasure chest that runs away: put one ahead, wake it, catch it, let it get away, watch every move, its speed and how long you have. The tank's hats: try each one on, the bounce, how bad the tank looks, have one or give it back, how far you are with it |
| Dustin, the XP vacuum | See [surprises-code.md](surprises-code.md#dustin). Put him in front of you, let him come where he would, suck in all XP right now, scatter 100 stars, watch every move, whether he stays low enough on the car to never hide the road ahead, and when he comes, how long he waits, how long he sucks, how much faded XP comes back and his size |
| Small surprises | **Three of the six need the patch** in [small-surprises-code.md](small-surprises-code.md). The six small ones of waves 5 and 13: start each one now, end it, go to the nest, the lake or the Plughole, each one on or off, the waves they come in, and every number: how long lunch takes, what the gulls carry off, how strongly the hot air shimmers, how many tumbleweeds race, what a hard hat stops, how hard the piano lands. Also hard hats for everybody |
| Small surprises: new maps | See [small-surprises-new-maps.md](small-surprises-new-maps.md). All ten: start each one now on any map, end it, go to it, plain shapes instead of the models, the arrow, each one on or off, and every number: how long the mice stay up and what a helmet pays, how high the UFO hovers, how wide the circle is and what the cow pays, how fast the dog skis and how much health his soup brings back, how many surfers the goose gives wings and how fast they run after the car, how many loungers there are, how fast and how long a towel rolls and how far back a sunbather leans, what the lost duckling pays and how wide the parade's circle is, how many cobs there are, how far their popcorn reaches and what it costs a surfer, how fast and how long the boards fly and what they cost a surfer, how many surfers wait at the floss and how far back it flings them, how many riders the chair catches, from how far, and what their pockets pay |
| Weapon habits | Old and new side by side: how often the personal wave comes and how hard it hits, whether every weapon picks its own targets, surfers who knock others over, ducks that burst when somebody hits you, how fast the beach ball grows, and how wide any ball may get |
| Mini evolutions | Evolve the weapons on the car right away, switch evolutions off or let them happen without the right effect, how much damage they do, how long they hold surfers and how long those rest, and how each evolution works: how many there are, how fast they are, how far they reach and when they do their thing |
| Weapon sizes | How big weapons look, all at once or one by one, and how much Bigger area also makes them look bigger. It changes nothing about how far they hit |
| Weapon strength | How hard each weapon and super weapon hits. **"Whale drop" switches between the jump, the smaller whale that falls, and the one from 23 December.** One can jump beside the road right now. For the new ones: how far she pushes, how much of the ring is under her belly, how hard the splash around her hits, and the size and strength of the calves |
| Driver's view | Switches between weapons that start small and end huge, how they were on 23 December, and the first calm version. Sets all weapons on the car to one level or to their mini evolutions, to see the difference right away, and tries out the limits of the start, the middle or the end of a round. How much of the picture and of the road ahead the weapons take right now, and how much they may take. How much show there is around shots and hits, and how big big weapons look, at each level. How clear the line on the ground is where something small hits further than it looks, and whether wide rings of towers and bosses are only a line. How big crabs, bubbles and other small ones are at level 1 at least, and how strong the lights around the mini evolutions are. How much more ghost cars, meteors and the roof tower's shots grow until level 5, and how strong the beams and tails are that show whom small and far things hit. Whether weapons in the way, dust, beaten surfers and animals get smaller or turn into dots, and how strong the jets of tornadoes are. Whether weapons leave the picture when the round is over. Whether surfers keep their own colours in a big fight, with lines for how white a hit turns them, how icy they look and how many splashes stay big, whether faded weapons right in front of the camera disappear, and whether octopus arms and water hands stay low until there's somebody to grab. Up to which length an octopus arm gets thicker. For the whale: how much is left of her when she hides the road, and how many seconds ahead she keeps out of the car's way |
| Weapon areas | How far each weapon and super weapon hits. Models that are drawn as big as they hit grow along |
| Trick | Any car's trick on any car, how long and how hard, how much rest in between, how much of a belly flop's circle beats fresh surfers |
| More tricks | The wheelie, the hammer throw and the dropped scoop: do one right now, skip to its next part, how high, how wild, how many surfers and how far they fly |
| Items | Grandpa and the goat: hits for their line at the end of the round, how far you can throw them, how big the ring is, how hard they hit and how far people fly, when he shouts, when the goat charges and how long he stays. How many you get, how soon the next one is ready, how the ring finds crowds and moves, slow motion while aiming, RB for drifting again. The springboard and how deep it bends, the rope of floats or drawn lines, the column of light, and every movement of the models in front of the car |
| Lawnmower, Bumper car, Swan boat, Dragster, Stretch limo | One page for each of these five cars: drive it now, its trick on any car, a crowd ahead, every number of its trick, tower bonus and favorite ground, and each moving part held where you want to look at it. The swan has a face to choose and can ride its lily pad. The dragster has an umbrella that the wind turns inside out, and an engine with a mouth and a hat. Three of each car's own sounds play at a press: landing, boost and letting go of the gas, and you choose how many gears you hear. Until a model is imported, plain shapes stand in for the car. How it drives is on the page Driving while you sit in it |
| Car pages | The page that picks a car: what its sign says about any car: you drive it, it's yours, buy it, points missing or coming soon, only to look at |
| Snow Cat, Popcorn Harvester, Runaway Piano, Lost Luggage, Flying Saucer | One page for each of the five cars that are [at home on one map](home-cars.md): drive it now, its trick on any car, a crowd ahead, and every number of its trick, tower bonus and favorite ground. At the top is what makes it at home, with what it's worth where you stand right now: the cat's claws on ice, the harvester's reel in the corn, how much of the ship's lean the piano feels, how the suitcase takes belts, and how the saucer glides. The Snow Cat's page holds the moving parts of all five where you want to look at them |
| Tow Truck, Ice Cream Truck | One page each for [the two trucks](trucks.md): drive it now, its trick on any car, a crowd ahead, and the numbers of its trick and favorite ground. The tow truck: how many hang on the chain right now, how many it holds, how close others get before they hang on it too and how long, towing: on or off, hook up or set down the closest tower, how close the truck has to be, how tall the tower looks on the hook, how many surfers leave the button to the trick, and the light over free squares. Then the counter at the back, and the crane held at any point of a hammer throw. The ice cream truck: how many queue right now, how far the music reaches, how long they stay for it, how loud it is, how much more towers hurt the queue, the organ, how high the scoops jump, and NOW SERVING |
| Drivers | Anybody behind the wheel right now, their bonuses, a new driver's entrance, one step before a challenge is done, locking everybody again |
| Surfing | Whether cars surf on water, never, only when the lake floods back or everywhere, from which speed on, and the boards under the wheels |
| Moving water | Let the storm tide or Redwater's flood come and go, any height by hand, how high and how fast it comes, from which depth on surfers swim, whether ships and buckets float, a hole in the water. Only once it is [hooked in](moving-water.md) |
| Ship | Only on the cruise ship, like the next four only on their map and see [map-tricks.md](map-tricks.md): the Ice Cube right now, lean to either side, how far, how often and how long the deck leans, how much the picture, the car and the crowds feel it, how fast things slide, how hard the rail and the net throw you back, whether the sea throws enemies back on deck, and the cube's size and strength |
| Ship's deck | Only on the cruise ship too, how it looks: how strong the deck's planks, pool tiles and net ropes are, how light and dark the hills' sides are, the cake's sharp icing on or off, how deep all colours are, words and lines on or off, wrecks and clouds on or off, sunlight and haze |
| Corn | Only on the corn field: the Harvest right now, how high the corn is, how wide lanes are and how long they last, whether surfers follow them, how many and how long a detour they take, arrows that show their ways, flatten or stand up all of it, whether flat corn shows combed straw, how far away you see whole plants, and the combine's speed and strength |
| Airport | Only at the airport: Flight 9 right now, taking it away again, turning all belts around, how fast they run, how long backward and how long a button rests, whether surfers sit down, how much belts move the car, and what the plane does |
| Airport look | Only at the airport: trees, flowers, paint on the ground, small things and everything beyond the fence, each on and off, and how pink the sky is |
| Final Boarding Call, the look | Only in that race: trees, flowers, small things, winter things, and mountains with the village, each on and off, whether the plane casts a shadow, and whether buildings beside the road do |
| Moon | Only on the moon: WHY right now, the burp hole, gravity in the air, on the ground and for surfers, from how long a jump on you flip, how far the camera goes back, coming back in on the other side, and how high everybody floats |
| Moon: what you see | Only on the moon: Earth, the stars, the dust cloud at the edge, the huge things behind it, the landmarks and the small things on the ground, each one on or off, to see what they cost. Also the sharp edges of the painted face, roads and holes. And the light inside the tank's garage, which only the moon has because its sky is black: 100 % as it comes, 0 takes the two lamps away |
| Ski | Only in the ski valley: the snowman's head right now, one avalanche or all six, filling the slopes again, how wide and how strong avalanches are, how often a slope can slide, the jump it takes, how fast surfers sled, how slippery the rink is, the head's size, speed and grip, how fast the chairlifts run, and whether fences, flags and signs fly away, how far and until when they stand again, with a button that stands them all up |
| Dam finale | Only on the giant dam, and only once it is [hooked in](finale-code.md): let the lake fall, start the last wave, put the king on his road, flood the lake, bring back an old boss, both endings from any moment, the bursting dam, the Plughole, a postcard of right now, and the numbers behind them |
| Progress | Garage points, any number of stars, every race open from the start, staying for endless, unlocking everything, winning the map, single garage levels, forgetting your first super weapons and merged towers so they pay again, ending a round, starting fresh |
| First hour | The switch for a gentler start for saves that begin empty, whether this save is one, playing the short first round once on any save, how many new towers come after one round, whether a race counts as one of them, how many first rounds always bring something, how often the short round comes back, and when and how often the tip about Easy comes, with a line that shows it once. Also how long the result waits before it takes a press, which counts for every save. See [first-hour.md](first-hour.md) |
| Flyers | The kite symbol on towers that hit flyers, the tip before the first flyers, a line that shows the tip now, and what the table says about each tower. See [flyers.md](flyers.md) |
| Path lines | The line under each upgrade path's name that says what the path is for, and what the table says about each path. The lines are `data/path_lines.csv` |
| Saved round | What's saved and how long that took, saving now, something worth saving, the towers that are hardest to bring back (merged on a slope, a ramp, long paths in endless), saving and loading and what differs, leaving, going on, throwing it away, whether rounds are saved at all, whether the files are written beside the game, and a disk that is slow on purpose |
| Endless | Start endless right now, the swap screen, all 15 reactions on the surfers near the car, how strong they are, how long wet or cold lasts, the big names, both paths of a tower to tier 6, what comes back when you sell one, whether Undo gives a merged weapon its size back |
| Merge effects | The one crazy effect of each merged weapon: all of them, one by one, and a button that starts those on the car now. With the Tsunami on the car that's the Big One, siren first, and with the Pinball a jackpot with its chest. One more line shows the Pinball's hits and sets them just short of the next jackpot, and a switch makes the Tsunami's own ring wait while the siren and the Big One run, so the crowd is still there to ride it. Two more switches for the Big One: the foot of the wave picks everybody up and carries them to the crest, and the wave stays whole when it fills the picture |
| Merge numbers | Every number of these effects, such as how many sharks swim around the tank, how far the dancer throws your car, how long the Big One leaves surfers soaked and dizzy, how big its Flos and their wave are, how close to the camera its foam shrinks away, or how many hits a jackpot takes |
| What costs speed | Live FPS and frame/game/draw/GPU ms delta against baseline, optimization switches (ISM fast-path, O(1) pooled bounds, 60 Hz fight beat with gliding, parallel crowd, loose things lying still, pictures not waiting for the physics, hits that hop on only looking for as many as they need, how many of their little balls fly at once, tornadoes hitting one after the other, fast calm-view/audio, weapon soft ground shadows, cached empty-air floor levels & fast shadow slope, fast weapon/boss draw path, cached world actor lookups & batched birds/leaves, map trick shape shadows, crowd extra-shadow trimming, tuned VSM shadow density/4x2 SMRT/no coarse non-Nanite, 2-frame buffered occlusion queries, adaptive smart occlusion rule & near-distance occlusion skip, lean/low 100% TSR presets, puff fade/near-camera culling, 1-level SSAO, tower grouping/throttling/small-piece culling, HUD batching, HUD invalidation cache, async end-of-frame updates, UI font & text-size caching, static water-tank shell split, buggy overlap & 30 Hz Driver URO cleanup, stationary pool & idle puff-field sleep, off-screen culling for crowd/effects/props/nature, puffs, drops and splashes that start off screen waiting for the camera, idle pool hiding, far tiny scenery & ground-cover shadows, minimap/edge-arrow caching, shadows, VRS, TSR/TAA, reflections, LOD distances, lighter models of weapons, bosses and items further away, lighter cars and drivers, RDG pass-audit groups (`RdgDeadPasses`, `RdgNoTransVol`, `RdgBloomFast`, `RdgNoBloom`, `RdgWaterNoSsr`, `RdgWaterHalfRes`, `RdgTonemapLean`), presets), plus cost-map isolation switches for surfers, towers, weapons, splashes, sparks, numbers, every HUD sign by itself, sounds, world, render passes, physics, offscreen/far/hidden work, ceiling/object/stand-in diagnostics, and big groups — all live while playing |
| What costs speed (Picture) | Try lighter Nanite, sun shadows and water with normal bloom or with bloom off. The two shortcuts set seven individual choices. Reset just those seven or adjust any one separately. Nanite shares more shading work between similar pixels and its streaming buffer can shrink to 4,096 requests. The sun receiver mask is off, water reflects only the sky, and reflection and refraction run at half size. All seven start at “As set”. |
| Speed test | Run the five classic scenes, the 4 crowds (400–1,500 surfers), `merged_14` (45 towers + all 14 merged towers), the true endgame (650 surfers, 45 towers with merges, 6 super weapons, boss, Dustin), all 8 maps, or all 7 races; read average, worst 1%, longest frame and game/draw/GPU times on screen; stop early, change scene length, unlock the fixed camera. "Test camera" chooses the driving camera or one that flies around the fight or over the towers, the same ones [comparison videos](compare-looks.md) use, and "Flying camera: one circle takes" sets its pace. "Show where the time goes" lists the most expensive parts of a frame while you play, "Surfers and towers think" sets how often a second they do that (60, 120, 30 or in every picture, as before) while gliding in between, plus live toggles for tower grouping and far throttling |
| Speed test (counting) | More lines on the same page. "Show draw orders, parts and ticks of this moment" counts what the world asks of the processor while you play. "Speed tests also count" writes those counts next to a test's report. Three lines run every tower, every merged tower or every weapon by itself, two run the late round of this map or of every map (600 surfers with 200 around the car, 35 towers, six merged weapons, the last boss and the map's big event), and one shows the last count again. See [speed-check.md](speed-check.md) |
| Speed test (long pictures) | "Try long pictures: the game stops for a quarter of a second" makes them on purpose, every 5 seconds or every second, on any map and in any race. So you can feel whether everything goes on calmly after one. Starts at never, every time the game starts. For a test, `-TryLongPictures=2` is every second |
| Map speed | The cheaper ways that belong to one map or to the things on it, each next to what it did in the last pictures. The cruise ship's loungers and beach balls are sent to the graphics card in every picture as before, or only when you could see them move (off to start with), with how many dots a lounger may be off and how many of the last hundred pictures sent them. The shrines, Gnorman and Abandon Ship's leaning ship read their numbers from the table once, or every time as before, with how many numbers they asked for in the last picture. The switches are the same as on "What costs speed". See [map-speed.md](map-speed.md) |
| Fast mode | Toggle the "Fast" picture mode live while playing (Balanced 100% or Bolder 75% + close shadows + steeper LOD), and tune or reset every ingredient inside it (kept sun shadows + simple invisible shadow shapes for big things, lean/low TSR vs TAA/FXAA smoothing, ambient occlusion, sky-only half-res water reflections, bloom and film grain, trimmed puffs and faded weapons, model detail/Nanite edge size, hidden-object checks, and Fast render size override). The last line counts the engine settings held right now for Fast mode, the speed switches, sun shadows and soft spots, and Enter writes them to the log with who wants what |
| Engine & picture | Live side-by-side switches for render resolution scale, TSR history resolution (100% vs 200%), TSR update and anti-aliasing quality, 32-bit vs 64-bit scene color, water reflection mode/quality/color size, ambient occlusion detail and quality, dark corners worked out beside the shadows, translucency light grid and blur, volumetric fog, anisotropic materials, software variable-rate shading, who skips hidden things (asking the card and waiting, or the card alone), HZB & GPU instance occlusion culling, room around things when testing if they're hidden (off at first), buffered occlusion queries (1/2/3 frames), VSM sun shadow density & SMRT rays, off-screen culling for crowd, splashes/puffs, weapon props, birds/wildlife, cut-safe live-camera culling (`CullCutSafe`), idle pool hiding, active-pool crowd drawing (`CrowdActivePools`), instanced Max Volume sweatbands (`MaxBandsInst`), instanced Lighthouse/tower FX without bogus sun shadows (`TowerFxClean`), lazy velocity & static WPO off on props/finds (`PropLazyVel`), tighter far culling on map finds (`FindsCull`), far tiny scenery & ground-cover shadows, minimap/edge-arrow caching, UI font & text-size caching, static water-tank shell parts, fast weapon & boss draw path, cached world lookups & batched birds/leaves, global puff cap & max effect spawn distance, texture streaming pool size & scan cadence, and garbage collection interval / between-wave cleanup and how long it waits before cleaning up again |
| Loading & memory | Whether a round's things and sounds are all here before its first picture or still come while you drive. Whether the loading screen stays until the pictures run smoothly, and for how long at most, and whether shadows are drawn afresh behind it once the level has swapped its pieces. Whether the car, its weapons and the view get their sharp pictures behind the loading screen, how long it waits for them, and how long that took. How this level loaded: how long it took, the longest picture since, what is still on its way for this round, how many files the game stopped and waited for, and how much memory the game uses. Switches between loading only what the round can show, everything there is, or each thing when it first shows. Counts what lies in memory and writes the biggest to the log. See [loading.md](loading.md) |
| Sound | How loud the engine, music and everything else is, the pause between two lines of a driver, the battle music of any map, whether every second wave brings another piece, and the background of any place with its loudness |
| Render thread priority (Windows) | On "What costs speed", "Give the render thread priority on a busy PC" raises only that thread by one step. Starts off. Switching back restores the previous priority. |
| The game goes first (Windows) | On "Engine & picture", "Windows lets the game go first while it's in front", and the same on "What costs speed". The two lines always say the same, and "Reset every switch" undoes either. Other programs that want the processor at the same time then wait a little for the game. Starts on. As soon as another window is in front, everything is as usual. The line below it shows the priority right now. Speed tests with `-SpeedTest` run without it, unless you add `-SpeedOn=GameFirst=1`. Then the game's window has to be in front. |
| Background pools below normal (Windows) | On "Engine & picture", "Keep shader and background pools at lowest priority while game goes first", and `CalmPools` on "What costs speed" (`-SpeedOn=CalmPools=1`; both lines share one value). Starts off. When the game process is running at Above normal priority, lowers `PSOPrecompilePool` and `BackgroundThreadPool` to `LOWEST` (never `IDLE`, so background saves never stall) using Unreal's own `FThreadManager` list on priority transition and every 30 s at most, leaving loading/IO (`FAsyncLoadingThread`, `IOThreadPool`, `IoDispatcher`, `IoService`), frame threads, and TaskGraph workers untouched. Restores original priorities when turned off or when leaving Above normal. |
| Shared height map | On "What costs speed", `SharedHeights` lets surfers, weapons and splashes read the ground from one shared map of the round. Starts off, and "all on", "all off" and `-SpeedOff=all` leave it alone: on Ski Lift it let new surfers start inside the mountain. `-SpeedOn=SharedHeights=1` (or the bare `-SpeedOn=SharedHeights`) switches it on for a test, `-SpeedOff=SharedHeights` says off. The height map tests (`-ProofTest=heights`) need it on. |
| Towers as one mesh | On "Speed test", "Each finished tower is one mesh" switches the joined towers on and off. On "What costs speed" you choose when their shadows are drawn again: only once a part moved, 60 or 30 times a second, or in every picture. "One-mesh towers: shadows far away" lets the shadows of far towers [stand still](speed-light-and-shadows.md#what-gets-redrawn-in-every-picture-the-towers). There normal and merged towers can also throw the shadow of a lighter version, "One-mesh towers get lighter nearer" moves all their distances, and "One-mesh towers: lightest version" leaves out the ones for far away. See [tower-skins](tower-skins/README.md) |
| Merged towers with one paint | On "Speed test", "Merged towers: one paint, lighter far away" switches between that and how they were before, with up to eight paints and three versions. On "What costs speed", "Merged towers get lighter nearer" moves all their distances. See [one-paint](merged-towers/one-paint.md) |
| First start | What the game picks for a new player on this computer: measure it, and see its marks and the quality it would get. That changes nothing in your own settings. The limits behind it, as shares of an RTX 4060 and a Ryzen 5 5500. And the message for a graphics card that can't do DirectX 12, on any computer. See [other-computers.md](other-computers.md) |
| Light & shadows | Look 1, nearly the same picture as before for less of the graphics card's time: on at Ultra as the game comes, off to compare, or on at every quality. The line below it shows what counts right now. The kind of sun shadows: the newest, cascades, cascades whose far shadows are redrawn in turns, or cascades that keep the shadows of still things. How often far ones are redrawn, up to where moving ones stay fresh, how far shadows reach, finer shadows for thin things far away like palms, off at first, from what size on things cast one, one simple mesh for the shadows of each kind of surfer, and hidden simple models that cast the scenery's shadows, which kept shadows need, and the same for the water tank, on at first. Cheaper cascaded shadows for Low and Medium quality, off at first. Or no sun shadows at all, only one long soft spot on the ground per thing, and how dark it is. Whether the weapons' soft shadows are drawn without light, which is the same dark picture from a much smaller shader, off at first. For the newest kind its size, softness and far crowds. Which edge smoothing, whether it runs beside other work, and Nanite on or off |

New and fully upgraded cars have fixed numbers from `data/cars.csv`. Only today's version of a car can be changed, except for the camera, which counts for all three.

"What costs speed" also has two switches for effects: balls and beams with only as many triangles as their size on the screen needs (on), and tornadoes from towers in one spinning piece instead of 26 balls (on).

Everything is saved by itself in `%LOCALAPPDATA%\WipeoutBuggy\Saved\DrivingTune.json`. That's outside the game's folder, so a new version never touches it. Test drives ignore the file, unless they get a copy with `-TuneFile=`, and they never write it.

Robot rounds (`-RoundTest=`) play without the two cheats even then: "Health never runs out" and "Endless boost" go off when a round starts, only in memory, so rounds of two versions can be compared. Each round's report in `Saved/RoundTests/<tag>.json` lists under `f1` every line that differed from the game's own value while it ran, and under `f1_off` the cheats that the file had on.

**Adding a page or a line:** see the example at the top of `Game/Source/WipeoutBuggy/TuneMenu.h`. A page can live in any .cpp file.

## What you need to build it

- Unreal Engine 5.9 (on this PC: `D:\Epic Games\UE_5.9`)
- Visual Studio 2022 Build Tools with the C++ workload, and a Windows 11 SDK
- Blender 5.3

If Unreal is somewhere else, set `UE_ROOT` to its folder.

## Build it

All of these are in `Game\Tools`. Run them in PowerShell.

| Do this | With |
|---|---|
| First time, or when the art changes | `.\Build.ps1`, then `.\Import-Art.ps1` |
| Only the map changed | `.\Import-Art.ps1 -Only map` |
| Changed `map_shapes.json`, the invisible shapes that keep cars from getting stuck | The same, and with `-Map Redwater` or `-Map Dam` for those. The four humps in the garage are on every map |
| Only the cars changed | `.\Import-Art.ps1 -Only cars` |
| Any of the newer enemies changed: rubber surfers, leaders, chains, their gear, or the ten with a job of their own | `.\Import-Enemies.ps1` |
| New drivers | `.\Import-Art.ps1 -Only drivers` |
| New pictures for screens and menus, or new sounds | `.\Import-Art.ps1 -Only screens` |
| Only the plants changed | `.\Import-Art.ps1 -Only plants` |
| Only the animals changed | `.\Import-Wildlife.ps1` |
| New splashes, fire, smoke or lightning in `art/effects` | `.\Import-Art.ps1 -Only effects` |
| The dam's finale | `.\Import-Finale.ps1 -Baked finale-baked.zip`, see [finale-code.md](finale-code.md) |
| Only the merged towers with one paint are missing, or how they are made changed | `.\Import-Merged.ps1 -Step one` |
| Merged towers | `.\Import-Merged.ps1`, and `.\Import-Weapons.ps1` for what surfers do in the two with Max Volume |
| What towers stand on where it's steep | `.\Import-Bases.ps1` |
| Changed light or colors in `map_settings.json` | `.\Import-Art.ps1 -Only look` |
| Changed the race track, rivals or items | `.\Import-Race.ps1`, and for the second race `.\Import-Race.ps1 -Only track,map -Track PipeDream` |
| Grandpa, the goat, the springboard or the marks for aiming | `.\Import-Items.ps1` |
| The loose pieces of the bosses on the new maps: butter, eggs, suitcases, cheese and the old lady | `.\Import-Bosses.ps1`. The bosses themselves come with `.\Import-Weapons.ps1` |
| Changed the code | `.\Build.ps1` |
| Make the playable game and the desktop shortcut | `.\Build.ps1 -Package` |
| Reuse unchanged cooked assets for a Development test | `.\Build.ps1 -Package -Iterative -NoSwap`. Leave out `-Iterative` or use `-FullCook` to cook from scratch. Shipping always uses a full cook. |
| Make the fast Shipping playable game (add `-NoSwap` to keep it in `PackagedNew`) | `.\Build.ps1 -Package -Shipping` |
| Make the zip for friends out of the Shipping game | `python make_zip.py`, see [for-friends.md](for-friends.md) |
| Make it, but try it before it replaces the desktop version | `.\Build.ps1 -Package -NoSwap`, then `.\Build.ps1 -Swap` |
| Repeat the check of a waiting version | `.\Build.ps1 -Check` |
| Take a version although it failed its check | `.\Build.ps1 -Swap -Anyway` |
| Open the editor | `Game\WipeoutBuggy.uproject` |

Importing never edits the `art` folder. It exports from Blender into `Game\ArtCache`, then rebuilds `Game\Content`. Git ignores both folders because the import makes them. Don't edit anything in `Content` by hand, since the next import replaces it.

A new version has to drive and play by itself before it replaces the one on the desktop. What it checks, and where logs and crash files are kept, is in [version-check.md](version-check.md).

If scripts are blocked, start them with `powershell -ExecutionPolicy Bypass -File .\Build.ps1`.

## Tune the driving

Every number is in `Game\Config\DefaultBuggy.ini`, with names and defaults in `BuggyTuning.h`: speed, grip, each kind of ground, suspension, tricks, boost and camera. Changes work after a restart, without compiling. For the desktop version, run `.\Build.ps1 -Package` again.

## Test the menus

`.\Test-Menus.ps1` goes through every menu with keys and gamepad buttons, checks saving, breaks a saved game on purpose, and puts a picture of every page in `Game\Saved\MenuTests`. It never touches your own saved game. `.\Test-Menus.ps1 -Tests film -Video D:\menus.mp4` films the way from the title into a round, and back to the garage.

## Test every map and race

`.\Test-Tour.ps1` goes once through the whole game by itself, from the coast over all races to the last map, in the order in which they open. In each map it starts the first wave, in each race the rivals drive, and it says what's missing or locked. It needs no window and never touches your own saved game.

## Test the driving

`.\Test-Drive.ps1` drives every jump, road and way out of the gorge, plus some careless random driving, and prints what happened. No window needed. `.\Test-Drive.ps1 -Runs 'show_*' -Video D:\drive.mp4` films it. `-Runs 'water_*' -Shots 1.5` saves pictures of the beach, the gorge and the open sea.

## Test the race

`.\Test-Race.ps1 -Races 6` runs races with a simulated average player and prints places, times, overtakes, falls and trouble spots. `-Player none` lets the rivals race alone, and `-Player careful` or `good` changes who plays. `-Garage Buggy:new` or `:full` puts the player into that car from the garage. `-FullBoost` gives the player endless boost, and `-Stand 40-60` makes them stand still from second 40 to 60. `-Races 1 -Video D:\race.mp4 -Film 0-60` films the first minute, with sound. `-ShotsAt 795+905` takes pictures at these metres along the road, and `-Size 1280x720` shows how it looks on a small screen. The numbers are in `data\race_*.csv` and are read again at every start.

## Compare two looks in a video

`.\Compare-Looks.ps1` films the same 8 seconds on the coast with Ultra and with Fast, and joins both into one video with each look's frame rate on it. `-Scenes maps`, `races` or `fights` films more, and `-Looks 'Now: Ultra; No bloom: Ultra, r.BloomQuality=0'` compares any picture quality, speed switch, console setting, rule or F1 line. No window, no sound, one game at a time. The results are in `Game\Saved\Looks`: the video, each look alone, and a real screenshot of each look that the video is checked against, so a soft video can't pass for a soft look. See [compare-looks.md](compare-looks.md).

## Look at things without playing

Every line below goes to Unreal Editor after `Game/WipeoutBuggy.uproject` and the map, together with `-game -unattended -nosplash -nosound`. For pictures add `-RenderOffscreen -windowed -ResX=1280 -ResY=720`, without pictures `-nullrhi`. `-benchmark -UseFixedTimeStep -FPS=30` makes it run as fast as the computer can, so a round of 15 waves takes under a minute. Leave that out for `-MenuTest`, which goes by the real clock.

| What you want to see | Add |
|---|---|
| The countdown to the next wave, the tower menu with all towers, and Dustin from landing to flying off | `/Game/Maps/Coast -MenuTest=nonstop -MenuTag=name` |
| Everything somebody new sees: title to the first won round, then every map and race, first locked and then open | `/Game/Maps/Coast -MenuTest=first -MenuTag=name -benchmark -UseFixedTimeStep -FPS=20`. This one has its own clock, so it can run faster than real time |
| Every car's garage and driver page, and what the page says when a car is yours, too expensive or coming soon | `-MenuTest=newcars` |
| The result takes no press in its first 0.95 seconds, and the pause page leads to the controls and back with a gamepad, the keyboard and the mouse | `/Game/Maps/Coast -MenuTest=presses -MenuTag=name` |
| The F1 menu: the old list, every group and page clicked with the mouse, and the search with real keys | `/Game/Maps/Coast -MenuTest=f1 -MenuTag=name` |
| The hop for a car in trouble: on its roof, hanging on two rails with no wheel down, and a jump straight up that gets no hop and keeps its air time | `-MenuTest=lying -MenuTag=name` |
| The tower spots: four at the start, five with their stars, eight, what the F1 number does, the build menu with eight kinds and its keys, and endless with every kind in two rows | `-MenuTest=spots -MenuTag=name` |
| The five home cars with their drivers, six weapons and tricks | `/Game/Maps/Coast -MenuTest=homecars -MenuTag=name -benchmark -UseFixedTimeStep -FPS=30`, for one of them add `-HomeCar=FlyingSaucer` |
| The two trucks with six weapons, their tricks, the growing chain and the queue | `/Game/Maps/Coast -MenuTest=trucks -MenuTag=name -benchmark -UseFixedTimeStep -FPS=30`, for one of them add `-HomeCar=TowTruck` |
| The tricks of the six older cars (motorcycle, lawnmower, bumper car, swan boat, dragster, stretch limo), each in a crowd and started with the trick key: pictures as it starts, in the middle and at the end, then whether the car stands on its wheels and drives on. The wheelie also gets held too long once | `/Game/Maps/Coast -MenuTest=cartricks -MenuTag=name`, for some of them add `-TrickCars=Motorcycle+Dragster`. It waits for the game's own clock, so it also runs with `-benchmark -UseFixedTimeStep -FPS=30`, but then faster than real time: signs stay in the pictures for longer and a model may not have loaded yet |
| The tow truck takes a tower to another square: with the button, over the end of a wave, through a saved round, with merged towers and when the round is lost | `/Game/Maps/Coast -MenuTest=towing -MenuTag=name -benchmark -UseFixedTimeStep -FPS=30` |
| The two small surprises of a new map, each as it comes, from close by, and with the car driving to where the arrow points | `/Game/Maps/Moon -MenuTest=smallnew -MenuTag=name`, also on `Corn`, `Ski`, `Airport` and `Ship`. `-SmallBoth` shows each as plain shapes too, `-Small=Mice+Cow` picks them on any map, and `-SmallSaucer` checks that the corn map's own saucer hides and comes back |
| The surfers who ride to the car, filmed by the player's own camera | `/Game/Maps/Coast -MenuTest=riders -RidePath=-100:-37/-40:-47/10:-22 -RideWave=20 -RideSeconds=30 -MenuVideo=file.mp4 -FFmpeg=... -benchmark -UseFixedTimeStep -FPS=60`. The path is in metres and is driven round and round. `-RideSet=SurfGuard:0/SurfSpeed:30` tries other numbers of the F1 page Crowd, and the log says every second how many ride |
| Every car from behind, with its full and its lighter model, from the player's camera and from 15 and 30 m | `/Game/Maps/Coast -MenuTest=carlook -MenuTag=name -LookCars=Buggy+StretchLimo` |
| The race cards: locked, open, and the way to the car | `/Game/Maps/Coast -MenuTest=races -MenuTag=name` |
| From a race card into the race, to the finish and back to the card | `/Game/Maps/Coast -RaceTrip -RaceTest=1 -ProfileDir=<empty folder>`, for Pipe Dream with `-RaceTripTo=Dam`. `-RaceTripLeave=25` leaves the race in the middle, 25 seconds after its level opened. Either way the game closes itself at the end |
| That nothing of a round comes along into a race | `/Game/Maps/Coast -LevelChangeTest -ProfileDir=<empty folder>`, without pictures. It notes the values of every car in every race, then plays 20 seconds of a round with the seven merged weapons before each race and compares. The log ends with `LevelChange: ALL GOOD` or `SOMETHING WRONG`, and has a line for each value that changed. `-LevelChangeRaces=PipeDream+BlackRun` takes only some races, `-LevelChangeSeconds=60` plays longer, and any other map can stand in for the coast |
| A round that is started again one frame after it was started: does its music come? | `/Game/Maps/Coast -MenuTest=restart -MenuTag=name -Waves=Normal -ProfileDir=<folder>`, with sound, so without `-nosound` and without `-benchmark`. The log says which pieces of music play. For a silent run put a `Settings.json` with `{"version":1,"values":{"all":0,"bgs":0}}` into the folder |
| A merged weapon's round effect on film, with a big crowd: the Tsunami's Big One or the Pinball's Jackpot | `/Game/Maps/Coast -MenuTest=mergefilm -Merge=Pinball -Waves=Normal -MenuVideo=file.mp4 -FFmpeg=... -benchmark -UseFixedTimeStep -FPS=60`, with `-MergeBoss=SurfVan`, `-MergeLooks=beach`, `-MergeAlong=0.5`, `-MergeSeconds=14`. `-MergeDrop=1.2` drops the weapon that long after the effect was asked for. `-MergeSide=40` films from 40 m beside the road instead of from the player's camera. The log says where every boss is and how many chests lie around |
| A round from the menu to its first saved point, and the same round going on after a new start | `/Game/Maps/Coast -MenuTest=savepoint -Waves=Normal -ProfileDir=<copy of a save>`, then `-MenuTest=goeson` on the same folder |
| The gentler first hour as somebody new gets it: the map's card, the short round, its two cards and the F1 page | `/Game/Maps/Coast -MenuTest=firsthour -MenuTag=name -Waves=Normal -ProfileDir=<empty folder> -TuneFile=file.json` with `{"setup":1,"other":{"FirstHour":{"value":1}}}`, or `-FirstHourOn`. `-FirstHourTip` goes on with a round on Medium that is lost, and the page after it with the tip about Easy. See [first-hour.md](first-hour.md) |
| Look 1: what the game says at Ultra and at High, switched off and on while driving, its F1 page, and pictures from the car | `/Game/Maps/Coast -MenuTest=lookone -MenuTag=name`. On another map with `-LookOnly` for just the two pictures from the car. The log has `LookOne: on` or `off` each time it changes |
| The kite on towers that hit flyers: the menu's tower page, the building view, and the tip before the first flyers | `/Game/Maps/Coast -MenuTest=kite -MenuTag=name -Waves=Normal` |
| The six older cars as a save without them sees them: the page with the cars and each one in the garage | `/Game/Maps/Coast -MenuTest=forsale -MenuTag=name -ProfileDir=<empty folder>` |
| The Lightning Tower's "One huge bolt" with two upgrades of the other path, bought after it and before it | `/Game/Maps/Coast -MenuTest=onebolt -MenuTag=name -Waves=Normal`. The log says how many bolts each of the two towers has, and the pictures show them firing |
| Every older enemy and boss, or the five newer bosses, with each of their moves | `-RoundTest=enemies` or `-RoundTest=newbosses`, with `-RoundTag=name` |
| Big Phony's bags from the hand to the last tug, and how he topples | `-TowerTest=throws -Mixes=00+40+62 -TowerTag=name`. He only topples with the second number at 3 or more, like `03` |
| A whole round with certain towers | `-RoundTest=mixed -Waves=Normal -Difficulty=Medium -Seed=91 -Build=LightningTower+HermitCrab`. The first one is the robot's favourite. `-CarStage=0` gives it a brand new car, `2` one with every upgrade. Without it, the car has about two thirds of them |
| How surfers walk: who hangs somewhere, goes through walls, floats, never arrives, and from which sides they come | `/Game/Maps/Corn -RoundTest=idle -Waves=Corn -WalkArrive -WalkShare=75 -WalkTape=<full path>/Corn-first.tape`, without pictures. Nobody stops them, and the tank holds forever. Then `python Game/Tools/walk_report.py Corn-first.tape` |
| The same moment with another number from the F1 menu | `-TuneFile=file.json` with `{"setup":1,"other":{"BossShadows":{"value":0}}}` |

**Good to know**

- **Does a small change show at all?** Take the same picture with and without it and subtract the two. That's how the bosses' shadows turned out to be there, only far too weak.
- **[The weapon bake](../Game/Tools/bake_props.py) needs `art/last-weapons/source/maps` in the repo.** It builds a complete copy next to the old one before switching folders. Allow space for both and wait for the bake to finish before importing. If the switch and rollback both fail, the old files remain in a sibling `.bake-*.old` folder.
- **`Burst` in `FxField` takes a strength of about 1,** not a speed in cm/s. With 420, the puffs are 90 m wide.
- **One game with pictures at a time** on a computer with 16 GB. Two without pictures are fine.

## Test the merged towers

Pass `-game -unattended -nosplash -nosound -RenderOffscreen -windowed -ResX=1920 -ResY=1080 -TowerTest=merged -Merged=all -TowerTag=merged` to Unreal Editor with `Game/WipeoutBuggy.uproject` (or `-Merged=CarWash` for one, or `+`-separated names for a few). For each merged tower it enters endless mode, builds and upgrades both towers on two dry linked squares, merges them the way a player does, takes three standing pictures and two mid-attack pictures in `Game\Saved\TowerTests\<Tag>`, measures attacks, surfers hit, effects, damage, frame times and log errors, sells a half to split it while surfers are still in it, takes a picture of what's left 1.5 seconds later, and restarts the round to check nothing is left standing. The report goes to `Game\Saved\TowerTests\<Tag>_merged.txt` and `<Tag>_merged.csv`, and all 14 finish in a few minutes without a window.

**What a player sees around a merge** is in `-MenuTest=merge -MenuTag=merge`, without `-benchmark`: the MERGE! sign over the two towers, the offer in the tower menu, the big MERGED! sign, and the menu afterwards. `-Merges=CarWash+SpeedTrap` picks which ones.

## Test the shared settings

Fast mode, the speed switches, sun shadows and soft spots change some of the same engine settings. One place owns those settings (`SharedSettings.h`): each feature says what it wants, the cheaper wish wins, and with everything off every setting is the player's own again.

Pass `-game -unattended -nosplash -nosound -nullrhi -SettingsTest` to Unreal Editor with `Game/WipeoutBuggy.uproject` and any map. It switches them on and off in the orders that used to leave settings wrong, compares every setting with the fresh start after each, and ends with `SettingsTest: all 87 checks clean` and exit code 0, or with the settings that differ and exit code 1. It needs no picture and takes a few seconds after the map is open. The computer's own quality has to be Ultra.

`-SettingsTest=QuitAtLow` sets F1's "Overall quality preset" to Low and ends the game the way a player quits. Unreal saves the quality levels at that moment, as they are. Afterwards `[ScalabilityGroups]` in `Game/Saved/Config/<platform>/GameUserSettings.ini` has to be what it was before, and the log names each level that was put back, like `sg.ShadowQuality 3 and not 0`.
