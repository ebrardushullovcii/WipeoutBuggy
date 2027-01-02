# Road Trip's own weapons

Ten weapons and twelve merges that only Road Trip has. Rounds and races never meet them: their rows are in `data/trip_arms.csv` and its sisters, and `FGameData::bTripArms` adds those to the usual tables only while a trip is on.

**These are suggestions from agents**, made after the owner asked for far more to find in this mode. Numbers and single weapons can still change.

## The weapons

Each has five levels and a last trick, like every other weapon. A challenge opens it, and two more make it start at a higher level.

| Weapon | What it does | Its last trick | Opens with |
|---|---|---|---|
| **Couch surfing** | A couch on a rope swings out behind you. Steer it through the crowd | **Full House:** Surfers hop on the couch. A hard swing throws them into the crowd | Drift for 2 and a half minutes in total |
| **Hold the line** | A phone box stays behind and its cord mows down whoever is in between | **Collect Call:** The cord pulls the whole phone box back to you, through everybody | Drive 12 doughnuts |
| **Loan shark** | The toughest one signs. Everything that hits them is collected again, with interest | **Family Plan:** When a debtor is gone, two others take over the debt | Earn 9,000 clams |
| **Moving day** | Furniture falls on the strongest surfer around | **House Warming:** The furniture stays and everybody comes to look. The next piece lands there | Beat 14 bosses |
| **Angry goose** | A goose guards your car. Every peck makes her angrier, until she honks | **Traffic Control:** After the honk she charges right through the crowd | Ram 1,200 surfers |
| **Lost property** | Throws whatever it finds. Everything does something else, and luck helps | **Everything Must Go:** Every 7 seconds the whole office empties itself | Open 25 chests |
| **Pass the corn** | A hot corn cob goes from hand to hand. The longer it takes, the bigger the pop | **Second Helping:** Every pop throws three more small ones | Beat 30,000 surfers in the corn |
| **Bathtub express** | A bathtub in front of the car picks people up and shoots off with them | **Bubble Bath:** It leaves a trail of foam, and nobody stays on their feet on it | Beat 35,000 surfers at the dam |
| **Bus line** | The number 9 takes the short way, straight through the biggest crowd | **Last Stop:** A double-decker that brakes at the end, and everybody flies out | Drive 120 km |
| **Crater mice** | Mice dig holes in the crowd. Whoever steps on one goes up in the air | **Whack a Human:** When one mouse comes up, all the others do too | Beat 40,000 surfers on the moon |

## The merges

Both weapons at their last trick, and one of the two effects. A merge is a weapon of its own, hits the crowd harder than its two parts together, and frees a place for another weapon.

| Merge | Made of | Effect | What it does | Its own effect |
|---|---|---|---|---|
| **Moving house** | Couch surfing and moving day | Giant mode or longer lasting | The whole household flies around the car on ropes. Now and then everything lets go | **Everything Out:** Everything lets go at once and lands on somebody each, then it is hauled back |
| **Conference call** | Hold the line and loud speakers | Chain reaction or longer lasting | Five phone boxes pull their cords together around the crowd, and then all of them hang up | **Bad Connection:** All five hang up with a blast, harder for everybody who was on the line |
| **Pyramid scheme** | Loan shark and flip-flop launcher | Lucky or more at once | One talks two into it, two talk four into it, and then it falls apart. The top pays for everybody | **The Top Pays:** Who started it pays a share for every one below. Made for bosses |
| **Wild goose chase** | Angry goose and seagull swarm | Faster firing or critical hits | A flock of geese in a V flies through the crowd, turns around and does it again | **After Her:** Part of the crowd runs after the last goose and stands together when the flock returns |
| **Garage sale** | Lost property and tornado drift | Bigger area or lucky | A whirlwind full of old junk looks for the biggest crowd, and then lets go of everything | **Clearance:** The wind lets go and everything in it lands on people |
| **Blockbuster** | Pass the corn and popcorn cannon | Chain reaction or bigger area | A corn cob as tall as a house lands in the crowd and pops for seconds | **The Big Finish:** The cob goes up as a whole |
| **Bathtub regatta** | Bathtub express and personal wave | Big tank or wet socks | A wave with a whole row of bathtubs on top washes the road clean | **Photo Finish:** All tubs tip over where the race ends |
| **Night bus** | Bus line and ghost cars | Speed is power or last stand | You can see right through it. It stops wherever most people are waiting | **Everybody Off:** A blast at every stop |
| **Swiss cheese** | Crater mice and black hole drain | Bigger area or magnet | The road turns into cheese. Whoever falls into a hole comes flying out of another one | **Say Cheese:** Every second one who comes flying out is a cannonball |
| **Grand finale** | Moving day and disco ball | More at once or giant mode | A piano lands and plays, everybody comes to dance, and then the disco ball falls | **Bring the House Down:** The disco ball falls on the piano with the last note |
| **Couch potato** | Couch surfing and pass the corn | Snacks or longer lasting | A sofa on each side of the car throws hot corn without a break | **Crumbs Everywhere:** The corn leaves a mess that slows and hurts |
| **Pawn shop** | Loan shark and lost property | Lucky or grudge | A hungry old chest hops through the crowd and swallows it. It gives nothing back, except all at once | **No Returns:** Full at 30, it throws everything out. The fuller, the bigger the bang |

## What they look like

Everything they show is a model the game already had: the furniture of the plughole, the goose from the airport, the mice from the moon, the corn, the buses and the loan shark of the bank. Their icons are made from the same models, see [art/trip-arms](../art/trip-arms/README.md).

- **Big things hide nothing.** They go through the same rules as all weapons: what stands in front of the road or right at the camera turns see-through.
- **They rather pick somebody you see.** A target in the picture counts up to three times as much as one behind the camera. Before that, much of the furniture came down behind you.
- **Circles on the ground** show where something is about to land and how wide.

## Weighing them

`play builds .. weigh:BusLine 2 5` weighs one alone at level 5, in the crowd and against a boss. Three mistakes in that measurement were repaired on 2 January: free cards did much of the damage, the crowd was that of the first minute, and levels came for free. **Weights from before that are not reliable.**

## How to build one

- **Code:** one file, `Weapon<Name>.cpp`, with a class from `TripArms.h` that fires, moves and draws. `TTripArm` puts it into the game.
- **Numbers:** `trip_arms`, `trip_arm_levels`, `trip_arm_leaves` and a weight in `trip_weapons` for all of them. Weapons also need `trip_arm_evolutions`, `trip_arm_evolution_stats`, `trip_arm_signs` and three challenges in `trip_goals`. Merges need `trip_arm_merges` and `trip_arm_effects`. `python harness/trip_tables.py` says what is missing.
- **F1:** every number of a trick gets a line on "Road Trip weapon numbers". The numbers of a merge show up on "Road Trip merges" by themselves. "Road Trip weapons" gives any of them at any level.
- **Sound:** `Say("name", where)` for a moment, `Hum("name_loop", where)` for something that goes on. The sounds are code in `art/sound/source/trip_arms.py` and `trip_merges.py`. A new one also goes into `TripSound::Weapons()`, so that F1 can play it. What hits several times a second is thinned out with the rest of the crowd. The big moments in `Ends()` in `TripSound.cpp` never are. `play armtape .. out.txt 12 BusLine` writes down what one weapon sounds like.
- **Test:** `play tripmore .. arms` puts each one into a crowd and looks whether it hits, learns its trick and stops when it's gone.
- **Pictures:** `-TripArms=<folder> -ArmsOf=BusLine+CraterMice -ArmsAt=13` films each in the crowd of minute 13, six pictures half a second apart.
