# Five new towers: what to model

**One section is one modelling job.** What each tower does in the game, with numbers, is in [new-towers.md](../new-towers.md). The owner asked for more towers and gave no number. Which five, their names, looks and upgrades are our suggestions.

| | Tower | Who it is | Silhouette in one word | Your car's part | Folder |
|---|---|---|---|---|---|
| 11 | Urchin nursery | **Auntie Ouch,** a giant sea urchin who runs a kindergarten | Pincushion | Give the children a lift | `art/urchin-tower` |
| 12 | Hermit crab | **Sublet,** a hermit crab who carries his house and never stays anywhere | Legs with a house | Drive under him and he follows you | `art/hermit-crab-tower` |
| 13 | Shirt cannon | **Tank Topps,** a seahorse who shoots free shirts out of his snout | Question mark | Your new team runs after your car | `art/shirt-tower` |
| 14 | Signpost | **Norbert,** a narwhal with a stack of wrong signs on his tusk | Fir tree | Drive past and the arrow points your way | `art/signpost-tower` |
| 15 | Bank | **Clamantha,** a clam who is a bank | Open shell | Collect your savings, or leave them in | `art/bank-tower` |

## Rules for all five

- **Same family as the other ten:** the rules at the top of [tower-designs.md](../tower-designs.md) count. Cartoon eyes, chunky worn paint, navy, cream, orange and teal as a base, one color of their own, a number plate with number and name.
- **Example for files and README:** [`art/lighthouse-tower`](../../art/lighthouse-tower/README.md). Parts that switch on and off for each tier, `parts.json`, pivots, moves as poses with times, loose pieces, an icon.
- **Size:** the height each section names, up to 25 m at tier 6. Near the ground everything stays on the 8 × 8 m square. High parts reach at most 9 m from the middle. Sublet has a rule of his own.
- **Paths:** one goes to 6, the other to 2. So tiers 1 and 2 of each path must fit together with everything on the other one. Each section says which places belong to which path.
- **Tiers 3 and 6 change the whole silhouette.** Every other tier adds one big thing you can name from 100 m away.
- **Units:** meters, Z up, front is −Y, origin on the ground in the middle. Everything that turns, tilts or swings has its own pivot.
- **Triangles:** about 40,000 for the base tower and at most 70,000 for the heaviest allowed mix. Lighter versions with about 45% and 16% of that. Small pieces that lie or run around in numbers are much lighter, see each section.
- **Knocked out and awake again** for each of them. It has to be clear from 100 m that a tower is out.
- **Lullaby singers put towers to sleep.** The eyes must be able to close, and a sleeping cap needs a place on the head (note position, size and tilt in the README). The same place takes Max Volume's sweatband.
- **Silly, no blood.** Clear skin under the nose, natural mouths, no real brands. Lettering in the game's own font.
- **Ranges, speeds and damage are still moving.** Don't build a model around them.
- **Two paths, twelve tiers and the loose pieces are one job.** The babies for the car are small jobs for later, and so are merged towers.

**Colors that are taken:** hot pink (Big Phony), royal purple (Gurgle), lime green (Kicker), sunshine yellow (Glare), lifeguard red (Whistler), powder blue (Max Volume).

**Shapes that are taken:** barrel, throne, triangle with a gate, needle with a ball, long legs with a seat, V-shaped suit.

---

## 11 · Auntie Ouch, the urchin nursery

> "MIND YOUR FEET, DEARS. TOO LATE."

**The joke:** every surfer's worst fear is stepping on a sea urchin. She runs a kindergarten for hundreds of them. The little ones are tired after playing, so they lie down for a nap anywhere in the sand, exactly where people walk barefoot. She's terribly sorry each time, and not at all surprised.

**In the game:** the only tower that prepares the ground **before** anybody comes. Her children waddle out, lie down and wait. Whoever steps on one hops away on one foot.

**Character:** a round, soft-hearted granny of a sea urchin, 8 m across, in a rocking chair. Half-moon glasses on a chain, a bun with two knitting needles in it, a flowery apron. Kind tired eyes with heavy lids. A small mouth, always a bit worried.

**Mood:** warm and hopelessly polite. Counts the children all day and never gets the same number twice.

**Size:** 14 m tall with spines, 7.5 m wide at the ground. The spines are thick, blunt at close look and as long as a car, like a bristly cushion. They reach at most 9 m from the middle.

**Color of her own:** ink black with white tips. The apron, cushion and chair bring the family colors, so she doesn't become a black hole.

**Around her on the square:** a low picket fence, a tiny slide, coat hooks with six tiny hats, and a sign: **DAYS WITHOUT AN OUCH: 0**.

**Places:** Playtime uses the ground, the chair and the space behind her. Sharp lessons uses her spines, her head and her hands.

| Playtime | Looks like |
|---|---|
| 1 Bigger class | A bunk bed five levels high behind the chair, with a small urchin asleep in every bed |
| 2 Field trip | A long rope with loops over both armrests. Six children hold on to it, all with yellow caps |
| **3 Hopscotch** | **The chair stands on top of a playground:** a climbing frame 7 m high with a spiral slide around it. The children come down the slide three at a time |
| 4 Recess | A giant school bell on a bent pole, swinging |
| 5 Sleepover | A tent made of a patchwork quilt over the frame, with lanterns |
| **6 School's Out** | **A whole school building** with an open front stands on the frame, 25 m high with its clock tower. Children look out of every window and pour out of the doors. She sits on the roof and waves |

| Sharp lessons | Looks like |
|---|---|
| 1 Extra pointy | A pencil sharpener as big as a car, clamped to an armrest, with a spine in it. The spines have freshly cut wooden tips |
| 2 Splinters | A pair of tweezers 6 m long in one hand and a magnifier in the other |
| **3 Big Sister** | **She gets her hair done:** all spines stand up into a mohawk 5 m higher, and on her lap sits a teenager, a second urchin 4 m across with headphones and a very bored face |
| 4 Growing pains | A height chart on a board as tall as she is, with marks far above the top |
| 5 Steel toecaps | Iron spines with rivets, and a rack of flattened shoes as trophies |
| **6 Please Sit Down** | **The headmistress:** a black gown, a square academic cap and a cane, on a throne of school desks, 24 m high. In front of her stands one very comfortable flowery beanbag |

**Moves:** `Idle` 6 s loop, rocks and counts with one finger. `Send` 1.2 s, a child gets a kiss on the head and waddles off (say when it leaves). `Oops` 1 s, both hands to her cheeks, for when somebody steps on one. `Bell` 1.5 s. `KnockedOut` the chair tips back, only the slippers stick up, all spines go limp. `Revive`.

**Loose pieces**

| Piece | What | Triangles |
|---|---|---:|
| `Urchin_Small` | 0.9 m across, nightcap and a pacifier. Clips: waddle loop, lie down, sleep loop, `Stepped` (wakes up, cross face, rolls away), pop | 700 / 250 / 90 |
| `Urchin_Yellow` | The same with a yellow school cap. This one lies where your car dropped it | the same |
| `Urchin_Sister` | 3.5 m across, headphones, looks at her phone, three sizes up to 5 m | 4,000 / 1,400 / 500 |
| `Urchin_Beanbag` | 9 m across: a flowery beanbag, and the same popped open with spines everywhere | 5,000 / 1,800 / 600 |
| On the car | Three small ones that sit on the front bumper, with tiny seat belts | uses `Urchin_Small` |

Up to 60 small ones lie around, so they must be cheap and still easy to see **from the driver's seat** on sand, red rock and autumn grass. That's what the white tips are for.

**What surfers need:** hopping on one foot while holding the other one. One clip, 1 s loop, on the crowd's skeleton. It's the whole joke, so make it with this job.

**Her baby for the car, later:** one small urchin in the seat with far too big glasses. It drops tiny ones behind the car.

---

## 12 · Sublet, the hermit crab

> "LOCATION, LOCATION, LOCATION."

**The joke:** he's a hermit crab and an estate agent, and he's his own only customer. He carries his house on his back, finds a better place every ten seconds and moves in. The place is always full of surfers, so he has to clear it first.

**In the game:** the only tower that **leaves its square and walks to the enemies.** He squashes a crowd, looks around, and goes to the next one. When nobody is left, he walks home.

**Character:** a big friendly crab with two eyes on long stalks, a tiny tie and a clipboard. One huge claw for work and one small claw for shaking hands. He's proud of every house, however bad it is.

**Mood:** busy and optimistic. Wipes his feet before he steps on somebody.

**Silhouette:** six long legs with a house on top. He's the only tower that walks, so he has to look like he can.

**Size, at home:** legs folded, 12 m tall, inside the 8 × 8 m square. A wooden post with a sign stays on the square when he's away: **BACK IN 5 MINUTES.**

**Size, walking:** body up on long legs, 15 m tall. The feet stand up to 6 m from the middle. **Between the legs there has to be a free gate 6 m wide and 4.5 m high** in the walking direction, so every car can drive under him, the monster truck too. His legs don't stop the car.

**Color of his own:** mint green, for his shells and doors. The crab himself is warm orange with cream spots, but not plain red: Redwater is red and the crab crew on the car is too.

**He's not the crab crew:** those are many small red crabs with a king. Sublet is alone, has a house, a tie and stalks for eyes.

**Places:** Property ladder changes the house from tier 3 on. Always moving changes the legs, and the house from tier 3 on. Tiers 1 and 2 of both hang on claws, legs and the outside, so they fit on every house.

| Property ladder | Looks like |
|---|---|
| Built | A striped beach hut that's much too small. He has to hold his breath |
| 1 Door knocker | A brass door knocker as big as the buggy on the huge claw |
| 2 Housewarming | A brick chimney tied to the side with rope, with glowing coals flying out |
| **3 Beach villa** | **A white villa with two floors,** a pool on the roof and a garden gate. It's wide enough to sit on people, and that's what he does now |
| 4 Nosy neighbors | A balcony on both sides. Two old lobsters lean out and throw flowerpots |
| 5 Extension | Another floor still in scaffolding, with a crane and a garage that hangs over the edge |
| **6 Grand Hotel** | **A hotel with five floors, 25 m high,** with lit windows, a sign with bulbs and a revolving door at the front. A laundry chute comes out at the top. People go in below and leave above |

| Always moving | Looks like |
|---|---|
| 1 Running shoes | Six huge white running shoes with mint green stripes |
| 2 Long lease | A rolled-up map 7 m long and a removal blanket over the back, with a coiled rope |
| **3 Camper van** | **The house is a round old camper van** with an awning, a surfboard rack and bunting. He pulls in his legs and rolls on its four big wheels |
| 4 House keys | A key ring as big as a car hangs from his claw, with a rubber duck on it |
| 5 Flatmates | Three small hermit crabs look out of the windows, living in a teapot, a boot and a bucket |
| **6 Worldwide Shipping** | **He's a parcel:** a cardboard box 14 m high with tape, stamps of many countries and a sticker THIS WAY UP pointing down. Legs and eyes stick out. A drill bit is mounted under it |

**Moves:** `Home` loop, sits and polishes the doorbell. `Rise` 1.5 s and `Settle` 1.5 s, between folded and standing. `Walk` 1.2 s loop, **the game moves him, so say how many meters one loop is**, with a run at double speed. `Slam` 1 s with the claw. `Sit` 1.4 s with the house, from tier 3 on (say when it hits). `Follow` the walk with both eyes on the car. `Ship` 3 s: tape goes on, drills into the ground, bursts out. `KnockedOut` he slips into the house and the shutters fall: **NO VACANCY.** `Revive`.

**Rig:** he needs real legs with two joints each and feet that can find uneven ground. This is the most work of the five.

**Loose pieces:** the sign post for the empty square, a flowerpot that flies and breaks, three flatmates (1.8 m, walk, pinch, 2,500 triangles each), a mound of earth for coming out of the ground.

**His baby for the car, later:** a small hermit crab in a teacup, who pinches with a claw on a spring.

---

## 13 · Tank Topps, the shirt cannon

> "FREE SHIRT! ONE SIZE FITS NOBODY."

**The joke:** surfers can't say no to a free shirt. This one says TEAM TANK, and whoever wears it is on your team. They have no idea what the game is about, but they really want to win.

**In the game:** the only tower that **makes enemies fight for you.** He shoots a rolled-up shirt at a surfer, who puts it on, turns around and hits the others with his board. After a while the shirt shrinks and pops off.

**Character:** a seahorse, the loudest fan in the stadium. His long snout is the cannon. He wears a tank top that's far too tight, striped knee socks on a creature without knees, and a foam visor. Big excited eyes, one tooth gap.

**Mood:** every second is the last minute of the final.

**Silhouette:** a question mark. A big curl at the bottom, a round belly, a long neck bent forward and the snout pointing out. Stands on his rolled-up tail on a wooden sales counter.

**Size:** 15 m tall, 6 m wide. The snout reaches 7 m from the middle.

**Color of his own:** tie-dye, a spiral of turquoise, orange and white. Only on the shirts and flags, so it always means "our team". The seahorse himself is sandy beige with navy stripes.

**He's no loudspeaker:** no megaphone and no music, those belong to Big Phony and Max Volume. And he never wears a sweatband of his own.

**Places:** Team spirit uses the belly, the counter and the ground. Star signing uses the back, the head and the snout.

| Team spirit | Looks like |
|---|---|
| 1 Bigger squad | A clothes rail 8 m long behind the counter, bent under far too many shirts |
| 2 Extra starch | A giant can of spray starch and an ironing board on the counter |
| **3 Triple shirt** | **His belly is a washing machine** with a round glass door, shirts tumbling inside. Three snout pipes stick out like an organ |
| 4 Pompoms | Two huge pompoms on his fins, and a row of small crabs with pompoms on the counter |
| 5 Hand-me-downs | A donation box as big as a garage, overflowing, with a note: GENTLY USED |
| **6 Home Game** | **He is the stadium:** four curved grandstands stand around him, 24 m high with floodlights, full of cheering sea animals who do the wave |

| Star signing | Looks like |
|---|---|
| 1 Size XL | A measuring tape as wide as a road around his neck, and a shirt on a hanger that could fit the buggy |
| 2 Shin pads | Goalkeeper gloves, shin pads and a mouthguard |
| **3 Team captain** | **He becomes a coach:** a long coat, a tactics board 8 m wide on his back with arrows that make no sense, and a bench with substitutes |
| 4 Size XXXL | The snout is now a real cannon with wheels and a fuse |
| 5 Trophy cabinet | A glass cabinet 9 m tall. All trophies are for taking part |
| **6 Transfer of the Century** | **The biggest contract ever:** a golden helicopter seat, a golden pen as tall as he is, cameras all around, and a shirt the size of a sail that unrolls between two poles, 25 m high |

**Moves:** `Idle` 4 s loop, can't stand still. `Fire` 1.1 s: cheeks swell, the belly squeezes, *thoomp*. **Say on which frame the shirt leaves.** `Goal` 2 s, when a team member beats somebody. `Wave` 3 s for Home Game. `Sign` 2.5 s for tier 6. `KnockedOut`: folds his shirt, unrolls his tail and lies flat with the visor over his eyes. `Revive`.

**Loose pieces**

| Piece | What |
|---|---|
| `Shirt_Roll` | A rolled-up shirt with a rubber band, 1.2 m, flies |
| `Team_Shirt` | The shirt on a surfer: a separate mesh on the crowd's skeleton, for the basic surfer, small surfer, car hunter, kite surfer, tower breaker and crowd carrier. A kite surfer gets it over his head and comes down. Baggy, big number, TEAM TANK on the back. **Has to be readable from 50 m,** so with a small tie-dye flag on a stick at the neck |
| `Captain_Set` | Armband, shoulder pads and a taller flag |
| `Shirt_Shrunk` | The shirt when it's over: doll-sized on his head |
| `Shirt_Boss` | The one shirt that nearly fits a boss: worn as a scarf |

**What surfers need:** putting the shirt on in 0.8 s, a proud look at it, and a swing with the board at another surfer. The run and the swing may already fit, look in the crowd's clips first.

**His baby for the car, later:** a small seahorse who shoots bibs.

---

## 14 · Norbert, the signpost

> "TRUST ME. IT'S LEFT."

**The joke:** he's a narwhal and the official tourist guide. He has never been lost, because he has never admitted it. The signs on his tusk are all wrong, and surfers believe every one of them.

**In the game:** the only tower that **decides where surfers walk.** Whoever reads his sign walks the way it points, for a while. He doesn't stop anybody and nobody runs back. They just take the scenic route, past all your towers.

**Character:** a fat, spotted narwhal who stands upright on his tail in a concrete bucket, like a real signpost. A guide's vest with a badge, ASK ME, a small umbrella under one fin. Friendly sleepy eyes that look in two slightly different directions.

**Mood:** calm, helpful and completely wrong. Nods after each sentence.

**Silhouette:** a fir tree. The tusk goes straight up, 8 m long, with eight wooden arrows on it, wide ones below and short ones above.

**Size:** 17 m tall, 5 m wide at the bottom. The lowest arrows reach 7 m from the middle.

**Color of his own:** dark road sign green with white edges. The arrows bring worn cream, navy and orange.

**On the arrows,** each one readable, all pointing in different directions: TANK (NOT THIS WAY) · FREE PARKING · QUIET BEACH · YOUR MUM · HERE · LAST TOILET 400 KM · SHORTCUT (LONG) · STILL THERE?

**One arrow is different:** the big bottom one in green and white, 6 m long, with **WATER TANK** on it. It has its own pivot and is the one the game turns. It must be clear from the driver's seat where it points.

**Places:** Scenic route uses the tusk and the ground around the bucket. Rush hour uses his back, his fins and the bucket itself.

| Scenic route | Looks like |
|---|---|
| 1 Group ticket | A ticket machine and a long roll of paper tickets around the bucket |
| 2 Scenic view | A coin telescope 6 m long and a tall postcard rack |
| **3 Roundabout** | **He stands on an island with flower beds** and a ring of blue arrows that turns around him. The arrows on his tusk now form a spinning wheel |
| 4 Guided tour | He holds a bundle of closed umbrellas, one of them opens. Headsets hang everywhere |
| 5 Coach parties | A sign on two poles across his back like at a motorway, WIDE LOADS THIS WAY |
| **6 Spaghetti Junction** | **A knot of small motorways** winds around him from the ground to 24 m, with bridges, loops and tiny road lamps. He looks out of the middle and still isn't sure |

| Rush hour | Looks like |
|---|---|
| 1 Heavy signs | The arrows are thick iron with bolts, and one hangs on a chain and swings |
| 2 Wet paint | Two paint buckets on his fins and a roller 5 m long. A white line leads out of the square |
| **3 The Number 9** | **He's a bus stop:** a glass shelter with a bench on his back, a timetable with everything crossed out, and a conductor's cap |
| 4 Request stop | A stop button as big as a car on a pole, glowing |
| 5 Double-decker | A second shelter on top of the first one, with a spiral staircase |
| **6 Rush Hour** | **A bus station:** a clock tower with four wrong clocks, 25 m high, and three bus bays with half a bus looking out of each |

**Moves:** `Idle` 6 s loop, nods, looks at a map, turns it upside down. `Point` 0.8 s, he turns the big arrow with a fin and it wobbles to a stop. `Explain` 3 s, gestures to the left and says right. `Hail` 1.2 s, waves down the bus. `KnockedOut`: he tips over in the bucket like a felled sign, the tusk sticks in the ground. `Revive`.

**Loose pieces**

| Piece | What |
|---|---|
| `Sign_Ground` | A small arrow on a stick that pops up where surfers should turn, 2 m |
| `Guide_Umbrella` | An open umbrella that floats ahead of a group, 1.5 m |
| `Bus` | **The number 9:** a stubby old bus, 9 × 3 × 4.5 m, full of fish with cameras. The driver is a flounder who sees nothing. Wheels turn, body bounces. 12,000 / 4,000 / 1,300 triangles |
| `Bus_Double` | The same with a second deck, open at the top |

**Not the narwhal's job:** he pokes nobody with the tusk.

**His baby for the car, later:** a small narwhal with one arrow on the tusk, NOT HERE.

---

## 15 · Clamantha, the bank

> "SORRY, WE'RE CLAMMED."

**The joke:** the safest bank in the world is a clam, because nobody can open it. She takes good care of everybody's money and has never given any back without a deep sigh. The bank's opening hours: a crossed-out list.

**In the game:** the only tower that looks after your **XP.** She collects what's lying around in the grass where you never get to, and pays it back with interest. Whoever comes too close to the counter gets the shell shut on their board.

**Character:** a giant clam standing upright on marble steps, open like a mouth. Inside, on a red velvet cushion, two big pearls are her eyes. Curly gold hinges like a hairdo, a pearl necklace, a small hat with a net. Two thin arms in long gloves.

**Mood:** elegant, suspicious, softens when she hears a coin.

**Silhouette:** an open shell, a wide fan 11 m across above a small staircase with two columns. The upper half opens and shuts, that's how she laughs, talks and bites.

**Size:** 13 m tall as built, steps and columns stay on the square. The shell may reach 7 m from the middle, but only higher than 4 m.

**Color of her own:** mother-of-pearl, a pale shimmer from cream to rose and light green, with brass. No plain pink, that's Big Phony's.

**The XP has to look like the game's XP,** so use the game's own drops, a pile of them in the shell. **How full she is must be visible from 60 m:** a pile in four sizes, `Pile_1` to `Pile_4`, and light coming out between the shells.

**Places:** Savings uses the shell, the pile and the top. Loan shark uses the steps, the columns and the sides.

| Savings | Looks like |
|---|---|
| 1 Long gloves | Four long white gloves on extending arms, each with a little net |
| 2 Bigger vault | A round steel vault door on the side of the shell, 5 m across, with a spoked wheel |
| **3 Gold card** | **The shell is gold** and stands twice as open, with a crown of giant golden cards behind it like a fan |
| 4 Coupons | A cash register 6 m high spits out a strip of coupons that hangs down to the ground |
| 5 Rainy day fund | A huge transparent umbrella full of coins, upside down |
| **6 Dividend Day** | **A money fountain:** three shells above each other, 25 m high, with XP running down from one to the next. She sits on top in an evening gown |

| Loan shark | Looks like |
|---|---|
| 1 Small print | Contracts with tiny writing, as long as a road, roll down the steps. A pen on a chain |
| 2 Credit | A cash machine in one column with a hungry slot |
| **3 The loan shark** | **He moves in:** a big gray shark in a pinstripe suit with a briefcase and gold tooth, leaning out of a window that wasn't there. The columns are now black marble, and a neon sign says EASY MONEY |
| 4 Better credit | A second cash machine, a velvet rope and a red carpet |
| 5 Repo men | Two pilot fish in overalls with a hand truck full of surfboards and pots |
| **6 Hostile Takeover** | **The bank has changed hands:** a black skyscraper shaped like a shark fin grows out of the steps, 25 m high. The shark sits in the top office with his feet on the desk. Clamantha is the reception |

**He's not one of the sharks on the car:** those are wild fish with swim caps. This one wears a suit, stands upright and says please.

**Moves:** `Idle` 6 s loop, counts the pile, looks over her shoulder. `Collect` 1 s, a glove brings XP and she drops it in with two fingers. `Snap` 0.7 s, the shell slams shut (say when) and opens a crack to look. `PayOut` 1.5 s, sighs and throws a sack to your car. `Closed` pose for after the wave. `Shark_Bite` 1.4 s with the briefcase: it opens and has teeth. `KnockedOut`: shut tight with a padlock, a sign CLOSED FOR LUNCH, and some XP spills down the steps. `Revive`.

**Loose pieces:** a sack of XP (0.8 m) that flies to the car, a coupon for the roof of other towers (one sticker each), the shark as a loose figure who can walk to an enemy (8,000 / 2,700 / 900 triangles), a contract that wraps around somebody.

**Her baby for the car, later:** a small clam as a piggy bank with a slot on top, who burps XP.
