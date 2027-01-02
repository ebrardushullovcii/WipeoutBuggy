# What you fight in Road Trip

A Road Trip is won after 20 minutes and six bosses. After that it goes on for as long as you last. This page says who comes when, what they do and where to change it.

**The one rule to learn: boost breaks through.** Lines of people holding hands and shock waves on the ground let a boosting car pass. Everything else you drive around.

## The way to the win

Every minute has a theme, such as Fruit day or Rush hour. It says who comes and which events happen. [trip_minutes.csv](../data/trip_minutes.csv) has them all:

- `Land` is the land a theme belongs to. Every land has three of its own, and most minutes of a leg come from there. `Any` fits everywhere.
- `From` and `To` are the minutes a theme fits into, for a trip of 20 minutes. A longer or shorter trip stretches them.
- `Mix` is who comes, with a weight. `Crowd` and `Rate` are how many, against the usual.
- `Events` are names and the second of the minute they start in.

The last six seconds of every minute are quiet. While a boss is here, only events that can share the stage with him happen.

How dangerous everything is follows one curve, `ARoadTrip::Heat`. It climbs quickly for five minutes, then more slowly until the win, and a little quicker again after it. "Time to win" in F1 stretches the curve, the themes and the bosses together.

## The crowd around the car

Ordinary people stop about three metres from the car, so you can always see it. From there a few at a time crouch over a small red ring, jump at the car, hit it once and hop back. A car that keeps moving is much harder to jump at.

- **Standing still in a crowd wrecks a full car in 7 to 9 seconds.** Before 30 December it took over 30 seconds early in a trip, with everybody pressed against the car.
- **Boost is the way out.** It throws people aside, hardly slows down, and takes a fifth of the damage from jumps and a quarter from ramming. A car boosting out of 70 people is clear after two seconds.
- **Driving into them knocks them over as before.** They don't back away from a car at speed.

The distance, how many jump at once, how hard and how long they warn you are lines in F1. At a distance of 0 they press against the car as in ordinary rounds. `harness/build/play surround .` measures all this.

## Groups

The crowd comes in groups of the same people in the same clothes: surfers in a bunch, children two by two, noodle surfers in two rows, geese in a wedge. Groups keep room between them, wait about 25 metres away and take turns coming at the car, so there is always a way through and a front you can read. When too many are at the car, the ones further back step out into a group again. Whoever you leave behind forms a new group ahead. How many press the car at once grows with the trip. Dangerous people are bigger and stand on a bright spot. The code is in `TripPacks.cpp`.

## Mixed squads

Twelve squads put three kinds together so that they help each other. Each has one answer by driving, and a sign says what it is. Whoever finds it gets extra stars, and everybody left in the squad is dazed. Weapons only help a little where you can see why: a shield, a box, a helmet, a bubble. Somebody under a beam of light is yours to ram.

| Squad | What they do | The way out |
|---|---|---|
| Shield wall | Shields in front, melons from behind | Drive around it. They only look ahead |
| Marching band | Everybody near the drummer is fast | Ram the drummer |
| Lost kites | Kites dive where you're going, as long as somebody reads the map | Run down the one with the map |
| Tug of war | The rope throws you back | Boost through it |
| School outing | Two moms hand out helmets | Ram both |
| Bowling night | Two tire rollers in front of eight pins | Ram a roller back into the pins |
| Bullfight | The bulls charge from their places | Keep their own crew between you and a bull |
| Rest stop | Hitchhikers slow you down for the melon dads | Let one climb on and shake him off near the melons |
| Special delivery | Boxes in one row, askew | Run down three in a row |
| Rubber ring | The ring bounces you off | Boost into it |
| Goose pincers | Two wings close in | Drive through one side before they close |
| Famous guest | His guards throw you back | Come from behind |

A squad that loses whoever it needs goes on as everybody else. They come with the minutes in `data/trip_minutes.csv`, their people and signs are in `data/trip_squads.csv`, and the code is in `TripSquads.cpp`. `harness/build/play tripmore . squads` plays each one three times: standing still, driving straight on, and with the answer.

## What only one land does

| Land | Event | The way out |
|---|---|---|
| Sunburn Beach | `BigWaves`: waves across the whole way | Through the gap |
| Spillway | `OpenGates`: half the land floods, then the other half | Change sides |
| Redwater Canyon | `Rockfall` | Keep turning |
| All Aboard | `Broadside`: rows of cannonballs from the side | Through the gap |
| Popcorn County | `Popcorn`: the field pops, and each kernel is worth stars | Pick your way through |
| Last Call | `Landing`: a plane lands across your way and loses luggage | Off the runway |
| Powder Pass | `Avalanche`: comes from behind, faster than a car without boost | Boost ahead, or out to the side |
| Cheddar Moon | `Meteors`: a stone, then the ring around its crater | Away from where you were going |
| Lunatic Park | `LooseWheel`: the Ferris wheel rolls across the land. `Fireworks`: 26 rockets come down where you're going | Let the wheel pass. Stay off the circles |
| Rush Hour | `GreenLight`: the light turns green for the first time since 1987, and eight lanes of traffic want to go home. `Sweeper`: the street sweeper comes once a year | Leave the street. Lead the crowd in front of it |
| The Big Nap | `RollOver`: somebody turns over and a ridge of blanket runs across the bed. `CatPaw`: the cat plays with whatever moves | Boost away or jump over it. Stay off the circles |

The crowd also wears what people wear in that land, with the clothes the maps already have. The code is in `TripLands.cpp`.

## Who does what

| Who | What they do | What helps |
|---|---|---|
| Surfers holding hands | A line that stands across your way | Boost through, or go around |
| A ring | Closes in around the car | Find the gap |
| Geese (`CarHunter`) | Dive at the car, bite once and wheel away. In a stampede they run straight through | Leave their lane |
| Melon dads | Throw melons at where you're going to be | Leave the circles |
| Tire rollers | Send tires down a lane | Leave the lane |
| Bulls (`TowerBreaker`) | Aim, then charge in a straight line | Turn late |
| Kite surfers | Circle overhead and swoop down | Keep turning |
| Hitchhikers | Jump on and slow the car down | Drift, jump or boost to lose them |
| Worried moms | Hand out helmets, so everybody around them takes more | Get them first |
| Cardboard boxes (`Sneak`) | Look like boxes until you're close | Shoot boxes from far away |
| Thieves | Run off with a prize | Catch them |
| Sandcastle builders | Dig in ahead of the car. The castle blocks the way, everybody behind it takes a third of the damage, and more people come out of it | Boost through it, and it goes flying with everybody around it. Without a boost it costs the car a little. A heap that isn't finished can just be driven over |
| Balloon sellers | Lift a handful of others over the crowd. They come down where circles show it, one of them right where you're going | Leave the circles, or beat the seller: then the others fall out of the sky |
| Lullaby singers | Stand still and sing. The car gets slower, and shots hardly hurt them | Follow the notes and the light, and ram them. That gives XP and boost |
| Get-along twins | Jump at the car together. If one falls, the other wakes them up | Get both within a few seconds. A ring shows the time that's left |
| Elites | One of eight twists: fast, giant, bursting, drumming, throwing, stomping, ticking (blows up after he's beaten) or clinging (holds the car on a rope until it boosts). Each has a light in his own colour over him | Each says what helps when it arrives |

Big and dangerous kinds have a limit on how many can be around, in `FTripFoes::Most`.

## Bosses

The first comes after three minutes and the last one, the king, when it's time to win. The others are spread evenly in between. Whoever lives in the land you're in comes first, otherwise somebody you haven't met.

**A fight is won by ramming.** After a big move a boss is open for about four seconds: he's dazed and a golden spot pulses under him. Drive past him and he stumbles ahead of you once more. Once the car is past him he drops a wave or slam and jumps ahead within half a second, and the camera leans up to six degrees toward him at the edge of the picture. Without rams even the strongest car needs about 75 seconds for him, and every ram shortens that. Weapons hurt him twice as much then, and ramming him takes 8% of his health, or more with boost. It costs the car nothing.

[trip_bosses.csv](../data/trip_bosses.csv) lists his moves: three acts with `/` between them, and moves with `|`. The next act starts at two thirds and at one third of his health, and the car gets a small repair then. Shared moves are Charge, Slam, Rain, Dive, Swoop, Wave, Summon, Drop and Leap. These belong to one boss first, and the king borrows some:

| Move | What it does | The answer |
|---|---|---|
| `Donuts` | A ring on the ground, then its middle | Inside first, then out |
| `Fins`, `Rows` | Lanes side by side | Where the last ones were |
| `Swing` | Half a circle in front of him, then the other half | Round behind him |
| `Bombs` | A row across your way | Through the gap |
| `Pincers` | An X where you're going, then a plus | Turn off early |
| `Carousel` | Three arms turn around him | Drive round with them, or stay away |
| `Clock` | One hand turns around him | Stay ahead of it |
| `Ripples` | Ring after ring | Wait for a ring to pass, then follow it in |
| `Gust` | The kite captain's fan blows the car at a strip along the road | Steer against the wind |
| `Hook` | His line flies at the car, pulls it in and lifts it | Out of the lane, or boost to tear it off |
| `Claw` | Rigged Rita's claw hangs over the car and then drops | Turn off when it stops following |
| `RedLight` | Red Light Fred shows red, and whoever still drives when it ends pays for it | Brake, or be in the air |
| `Snap` | Lefty pulls his rubber band back and a lane follows the car | Leave the lane once it stands still |
| `Arena` | The king's ropes | Nobody leaves until one of them has won |

Every move shows on the ground before it hits. Between moves a boss stays in front of the car, and if the car passes him he leaps ahead again. Fewer people press the car during a fight.

His health adjusts to what your weapons really do to him, within limits, so a weak car gets there and a strong car still sees the fight. Better weapons always win faster. Nothing beats him by itself. **The king kneels at the end and has to be finished with the car.**

### The second half

At half his health every boss changes the fight once, and each in his own way. The answer is always a way to drive, and it wears him out like one of his big moves. What doesn't get answered ends by itself and comes again later. [trip_second_half.csv](../data/trip_second_half.csv) has the numbers, and `TripSecondHalf.cpp` and `TripSecondHalfNew.cpp` the rest.

| Boss | What changes | The answer |
|---|---|---|
| Surf van | Opens the back doors | Drive up the ramp and onto the roof |
| Shark rider | The sharks swim off alone | Ram them when they surface |
| Board giant | Hides behind the board. Shots bounce off | Drive round behind him, he turns slowly |
| Kite captain | Takes off, out of reach of most shots | Tear out the three pegs of his kite |
| Lord Thermidor | Butter on the road, and nothing but charges | Keep a puddle between the two of you, and he slips |
| Big Brenda | Lays three eggs along your way | Smash two of them before they hatch |
| Excess Baggage | Drops three suitcases | Knock one back at him |
| Cuckoo Klaus | Turns time back once, then winds himself up | Drive round him, ahead of the hand |
| Planet Gouda | A ring around him, and two cheese pads outside | Hit a pad and land on him |
| Surfer king | Waves from everywhere, three times | Be in the calm spot when they break, at least twice |
| Rigged Rita | Stands still and rattles, while her claw tries its luck | Race past her left side, then her right side, then her left again: tilt |
| Red Light Fred | A driving test: a light over the car, green and red in turns | Only the way driven at green counts. Brake at red, or some of it is gone |
| Lefty | A loose thread hangs out of him | Catch its end and keep driving until he comes undone |

`harness/build/play tripmore . secondhalf` drives every answer, and `secondhalf_measure` compares fights with and without (`TRIP_MEASURE_LEVEL`, `TRIP_MEASURE_SEEDS`, `TRIP_MEASURE_WHO`). `play tripmore . folk` and `captain` do the same for the four above and for the captain's own moves.

`harness/build/play bosses . player 1` fights all of them and prints how long each took, how much he was in the picture, and what it cost.

## Endless

After the win a new danger arrives every minute and stays: beach balls from the sky, geese that never stop, one more boss at a time, ground that blows up, big waves, and rings. Their order is different each time. After six minutes they come round again, more often.

Weapons can't remove most of these, and every hit hurts 15% more than a minute before. So a strong car lasts longer, but every trip ends.

## How hard it is

Measured on 1 January with test drivers, who can't enjoy it but are fair judges of numbers. They used the coast road and had bought nothing.

| Level | Driver | Trips | Won |
|---|---|---|---|
| Easy | `new` | 16 | 10 |
| Easy | `player` | 16 | 16 |
| Medium | `player` | 24 | 12 |
| Medium | `good` | 24 | 12 |
| Hard | `player` | 16 | 2 |
| Hard | `good` | 16 | 4 |

`new` sees no warnings, `player` sees half of them and takes random cards, `good` sees all of them and picks good cards. Eight in ten boss fights took 34 to 68 seconds, half of them over 49, with about three rams each. The king mostly took 68 to 100 seconds. Every trip ended by itself, the longest after 31 minutes. Later that day bosses learned to get ahead of the car sooner. On Medium `player` then won 8 of 16 and `good` 10 of 16, and half of the fights took over 46 seconds. With the stronger first weapons after that, `player` won 6 of 12 and `good` 5 of 12. On the fourth level, Wipeout, `good` won none of 4 without purchases and 3 of 5 with everything from the shop. In whole trips a boss is in the picture of the game's own camera 82% of the time, and in a single fight he's gone for two to three seconds at most on average. Hills and things in the way aren't counted. With only 16 to 24 trips, a win rate can be off by 10 to 12 points either way. `TRIP_LEVEL=Hard` in front of `play trips` or `play builds` chooses the level.

## Trying it out

The F1 page **Road Trip enemies** sends any event, elite or boss, changes the theme, and jumps to the endless part. [harness.md](harness.md#road-trip) says how test drivers play whole trips without Unreal.
