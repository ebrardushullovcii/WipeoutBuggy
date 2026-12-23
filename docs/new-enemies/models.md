# Ten new enemies: what to model

**One section is one modelling job.** What each enemy does in the game, with numbers and waves, is in [new-enemies.md](../new-enemies.md). Only the number (ten more normal enemies, no new bosses) comes from the owner. The designs are our suggestions.

## Rules for all ten

- **The example is [`art/new-enemies`](../../art/new-enemies/README.md)** (rubber surfer, leader, chain). Same files, same README, same quality.
- **Use the crowd's own body:** the skeleton of `art/surfers/crowd` with its 21 bones, its names and its rest pose. Then all the movements the weapons need (dancing, bubbles, being dragged, the drain) work without extra work, and hundreds stay cheap. No extra bones on the person.
- **What they carry hangs on the bone `board`,** so hiding that bone takes it away. The burglar gulls need that. The sections say where something hangs elsewhere.
- **Things that grow or run out are separate meshes** on the same skeleton that the game shows or hides, like the gear of the tough surfers. Things that stand on the ground are their own small model.
- **Size:** the body is the crowd's, about 1.9 m tall. Draw everybody 1.1 times as big, like the rubber surfer, unless the section says otherwise.
- **Easy to spot from 50 m:** one big shape above or beside the crowd, from the front, the side and the back, because they come from everywhere. Test it in a crowd of about 80 from the driver's seat.
- **Shapes that are taken:** a lifebuoy upright on the head (rubber), a sign on a pole (leader), a fence of boards (chain), upright noodles and a pot (tough ones), two big round fists (tower breaker), dark wings in the air (kite surfer), a tall coat (crowd carrier), a bucket on a goose (car hunter).
- **Triangles, everything they carry included:** at most 14,000 / 5,000 / 1,700 / 670 for LOD0 to LOD3. One material with one 2048 color picture and one 2048 roughness/metal picture.
- **Three looks:** coast, desert and dam. Same mesh names, bones and clips, only the mesh and the picture change. Desert: no big orange or red areas, they get lost on Redwater. Dam: they looted the drowned town, and big orange things are only landmarks there.
- **30 fps, frame 1 is the first.** Loops end on a copy of their first frame. Clips play in place. Name the frame where something hits, leaves or lands.
- **Everybody needs:** their own run, their own attack or job, a small hit reaction, and one funny ending of their own. For the rest they use the crowd's clips.
- **Also deliver:** an icon like the other enemies have, a picture in a crowd on the map, and large close-ups.
- Silly wipeouts and no blood. Clear skin under the nose. No real brands. The game's own font.
- Speeds, ranges and damage are still moving. Don't build a model around them.

## 1 · Beachcomber, the thief

**The joke:** a retired treasure hunter with a metal detector. He has searched this beach for 30 years and found one spoon, which he wears around his neck. Now there's XP lying everywhere. He runs off with all of it.

**In the game:** walks with the crowd and sucks up the XP on the ground around him. When his sack is full, he turns around and runs home with it. Beat him and it all bursts out.

| | |
|---|---|
| **Body** | Skinny, sunburned nose with a blob of sun cream, huge headphones, fisherman's vest full of pockets, socks in sandals, the spoon as a medal |
| **From 50 m** | A blue and white striped laundry sack on his back that grows until it's bigger than he is, up to 2.0 m wide, with gold light shining out of the top. In front of him a detector with a dinner-plate disc that blinks |
| **Meshes** | Body with detector (on `board`). `sack_1` to `sack_4` on `chest`: empty and flat, small, big, bursting with XP sticking out |
| **Clips** | `Comb_Run` loop, sweeping the detector from side to side. `Comb_Beep` once: detector goes mad, he scoops something into the sack. `Comb_Full` once: looks into the sack, looks around, tiptoe pose. `Comb_Flee` loop: bent under the sack, looking back over his shoulder, 7 m/s. `Comb_Burst` once: trips, the sack bursts (say which frame), he sits there and holds up the spoon |
| **Desert** | Gold prospector: floppy hat, long gray beard, pan on his belt, sack made of a patchwork quilt |
| **Dam** | Searches the drowned town in a bathrobe and rubber boots. The sack is a bed sheet with cutlery sticking out |

## 2 · Melon dad, the one who throws from far away

**The joke:** a dad on holiday who carried eleven melons to the beach and won't carry them back. He licks a finger, checks the wind, takes forever, and it's a perfect throw every time. He celebrates alone.

**In the game:** stops far from the water tank and lobs a melon at it every few seconds. If you park near him, he throws at you. A moving car is hard to hit.

| | |
|---|---|
| **Body** | Big round belly, flowered shirt wide open, bucket hat, white socks in sandals, mirrored sunglasses pushed up, WORLD'S OKAYEST DAD on his cap or shirt |
| **From 50 m** | A tall wicker basket on his back with a pyramid of huge striped melons, 1.5 m wide, reaching 3 m above the ground. One melon over his head while he aims |
| **Meshes** | Body. Basket with melons on `board`. `melon_hand` on `hand.R`, which the game hides when the melon leaves. Separate: `melon` (0.8 m) to fly, and `melon_splat`, a flat splash with six pieces of rind |
| **Clips** | `Dad_Run` loop, heavy waddle. `Dad_Aim` loop: wet finger in the wind, one eye closed. `Dad_Throw` once, about 60 frames, both hands over his head: **say on which frame the melon leaves** and where. `Dad_Cheer` once: dad dance. `Dad_Down` once: melons roll out of the basket, he sits on the last one and it bursts |
| **Desert** | Straw hat and poncho towel. Pale yellow melons, so they stand out on red ground |
| **Dam** | Autumn: knitted vest, and huge pale green and white pumpkins |

## 3 · Worried mum, the one who makes others stronger

**The joke:** nobody goes surfing without armbands. She runs along with the crowd and dresses everyone she can catch. They are deeply embarrassed. They're also much harder to beat.

**In the game:** puts gear on the surfers around her, one step at a time. It's the gear that already exists: `tough1` (water wings and a noodle), then `tough2` (pot and oven mitts). Beat her first.

| | |
|---|---|
| **Body** | Sturdy, one-piece swimsuit with big dots, bathing slippers, a whistle, reading glasses on a chain, a tissue in her hand. Kind face, very determined |
| **From 50 m** | A sun hat as big as a satellite dish, 2.2 m wide, yellow with a white rim, and under her arm a gigantic beach bag. No noodles sticking up, so nobody mixes her up with the surfers she dressed |
| **Size** | 1.25 times the crowd |
| **Meshes** | Body with hat on `head`. Bag on `board`, with water wings, a pot and a towel showing at the top |
| **Clips** | `Mum_Run` loop, quick small steps. `Mum_Dress` once, about 45 frames: grabs into the bag, holds the gear up, claps it onto someone in front of her. **Say on which frame the gear appears.** `Mum_Spit` once: wets the tissue and wipes a face that's standing in front of her. `Mum_Attack` once: swings the bag. `Mum_Down` once: the bag tips over her, she sits up wearing everything herself |
| **Desert** | Light turquoise hat, sun cream bottle as big as an arm in the bag |
| **Dam** | Rain hat of the same size in light blue, raincoat, and a thermos in the bag |

## 4 · Cardboard sneak, the one towers don't see

**The joke:** he painted a tree on cardboard and walks behind it. It says TREE. Your towers fall for it. From behind you see a man in heart-print shorts on tiptoes.

**In the game:** towers don't shoot at him as long as he has his cardboard. Your car's weapons or driving into him knock it away, and then he's an ordinary, very embarrassed surfer.

| | |
|---|---|
| **Body** | Lanky, heart-print shorts, a twig tied to his head, face half painted green |
| **From 50 m** | From the front, a flat cardboard cutout, 2.8 m high and 1.8 m wide, painted like a child would, in colors that are a bit too bright, with the word on it. Two bare feet below. **From behind, bare brown cardboard with tape and handles, and him.** It has to look fake from the front too, so people laugh and don't feel cheated |
| **Meshes** | Body. Cutout on `board`, held in front of him. Separate: the cutout alone, for falling over |
| **Clips** | `Sneak_Run` loop: tiptoes, knees high. `Sneak_Freeze` loop: stands still behind it, only the eyes come out at the side. `Sneak_Caught` once: the cutout falls (say the frame), he covers himself with both hands, then runs. `Sneak_Shame` loop: running with both hands in front of his shorts, 4 m/s |
| **Coast** | A palm tree: TREE |
| **Desert** | A gray boulder: ROCK |
| **Dam** | A dark green bush: BUSH |

## 5 · Hitchhiker, the one who rides on your car

**The joke:** he wants to get to your water tank, and you're going there anyway.

**In the game:** if you pass close and slowly, he jumps onto your car. Each one makes it heavier. If you drive close to the tank, he says thank you, hops off and attacks it. A flip, a hard landing or a drift throws him off, into the others.

| | |
|---|---|
| **Body** | Backpacker with a sunburn in the shape of sunglasses, a scarf, rolled-up trousers, one sandal and one flip-flop |
| **From 50 m** | A backpack that's far too tall, reaching 3.2 m above the ground: rolled tent, sleeping mat, frying pan, a stuffed crocodile. And one arm out with a giant thumb, as wide as his head |
| **Meshes** | Body with a bigger right hand and thumb. Backpack on `board`. A small cardboard card on `chest`: TO THE TANK PLEASE |
| **Clips** | `Hitch_Run` loop, thumb out. `Hitch_Wave` loop: stands and bounces, thumb out, big smile. `Hitch_Jump` once: a jump forward onto something 1.5 m high, say when he lands. `Hitch_Ride_A` loop: sits and waves at everyone like a queen. `Hitch_Ride_B` loop: hangs on behind and flaps in the wind like a flag, hands together at one point, say where. `Hitch_Thanks` once: hops off, tips his hat. `Hitch_Off` once: thrown off, tumbles, the pack opens and the tent unfolds over him |
| **Places on the car** | Suggest four places on the buggy, and check the other five cars: two to hang on at the back, two to sit. They must not cover the camera's view over the hood or stand in a weapon's place |
| **Desert** | Cactus stings in his trousers, a water bottle as big as a child |
| **Dam** | Yellow raincoat, a suitcase with a duck's head looking out instead of the crocodile |

## 6 · Sandcastle builder, the one who builds a nest

**The joke:** a very serious architect with a mustache, a tiny bucket and a building permit. Stops in the middle of the battle and opens a hotel. Guests check out right away.

**In the game:** stops far away from the tank and builds a sandcastle. Small surfers keep coming out of its door until you drive through it. That's what it's for.

| | |
|---|---|
| **Body** | Upright, mustache, bow tie, swimming shorts pulled up to the ribs, a pencil behind the ear |
| **From 50 m** | A turquoise plastic spade, 2.8 m long, carried over the shoulder with the blade up, and a turquoise bucket on the head, brim down |
| **Meshes** | Body with bucket. Spade on `board` |
| **The castle** | Its own model, **6 × 6 m and 4.5 m high,** with a door 1.3 m high on every side and a sign: HOTEL, five stars painted out except one. Three stages: heap, half built, open. The open one has flags, tiny balconies and a doormat. At most 3,500 / 1,200 / 400 triangles. Low and soft enough that you want to drive through it, and nothing that looks solid |
| **It breaks** | Into 10 to 14 pieces of sand that fly forward when a car drives through, one clip, and a low heap that stays |
| **Clips** | `Build_Run` loop. `Build_Dig` loop: shovels fast and pats the wall. `Build_Proud` once: hands on hips, straightens the flag. `Build_Cry` once: sees the castle break, falls on his knees. `Build_Attack` once with the spade. `Build_Down` once: his own bucket drops over his whole face |
| **Desert** | The castle is a saloon out of pale sand with swinging doors, still HOTEL. He wears a waistcoat |
| **Dam** | Gray-brown mud with bathroom tiles and a tap. He wears a raincoat and rubber boots |

## 7 · Balloon seller, the one you pop

**The joke:** he hasn't sold a single balloon today. That's why he has so many, and why he's in the air.

**In the game:** floats slowly toward the tank. **Every hit pops exactly one balloon, no matter how strong it is.** So lots of small hits win, and one huge hit is wasted. When the last one is gone, he falls on whoever is below. He's the opposite of the rubber surfer.

| | |
|---|---|
| **Body** | Small, round, striped shirt, straw boater hat, a money pouch with a moth in it. Holds on with both hands, legs kicking. He clearly didn't plan this |
| **From 50 m** | Eight balloons, each 0.9 m wide, in a round bunch 3 m above him. Loud colors: pink, yellow, turquoise, white. The whole thing is 5.5 m high and 2.8 m wide |
| **Meshes** | Body. `balloon_1` to `balloon_8`, each with its string, all on `board`, so the bunch swings together. The order they pop in must leave a bunch that looks right at every number. Separate: a `balloon_pop` of a few torn pieces |
| **Clips** | `Float_Fly` loop: dangles, pedals with his legs. The root is under his feet, the game sets the height, about 4 m. `Float_Pop` once: jolt, sinks a bit, looks up. `Float_Last` once: one balloon left, holds on with one finger. `Float_Fall` loop. `Float_Land` once: lands on his seat, the hat comes down after him. `Float_Kick` once: kicks at the tank |
| **Desert** | Balloon animals: giraffes, dogs and one that didn't work out. Cowboy hat |
| **Dam** | He blew up washing-up gloves, in pink, yellow and light blue. They wave |

## 8 · Lullaby singer, the one who puts towers to sleep

**The joke:** your towers have been awake since wave 1. One soft song on a tiny ukulele and they're gone. He's so moved by his own voice that he cries.

**In the game:** stops near a tower and sings until it falls asleep. A sleeping tower doesn't shoot. Drive past it to wake it up. He doesn't damage towers.

| | |
|---|---|
| **Body** | Crooner: silver sequin jacket over swimming shorts, bare feet, hair in one perfect wave, eyes closed, one hand on his heart |
| **From 50 m** | His own moon: a glowing crescent, 1.6 m high, on a bent fishing rod above his head, 4 m above the ground, with two stars dangling. Pale yellow with a sleepy face |
| **Meshes** | Body with rod and moon on `chest`. Ukulele on `board`, much too small |
| **For the tower** | `nightcap`, one soft striped nightcap with a bobble that hangs over, that the game puts on the head of a sleeping tower and scales. Suggest a place, size and angle for each of the nine towers in `art/`. And `zzz`, three fat letters that rise and wobble |
| **Clips** | `Sing_Run` loop: tiptoes, a finger on his lips. `Sing_Song` loop: sways and strums, tears run. `Sing_High` once: the long high note at the end, say on which frame the tower falls asleep. `Sing_Bow` once. `Sing_Attack` once: bonk with the ukulele. `Sing_Down` once: the moon falls on him, he hugs it and sleeps |
| **Desert** | Fringed white cowboy jacket |
| **Dam** | Dressing gown with sequins and curlers. No pajamas and no nightcap, the dam's tower breaker wears those |

## 9 · Get-along twins, the ones you have to beat together

**The joke:** they had a fight in the car. Now they have to wear one giant shirt together until they get along. It says WE LOVE EACH OTHER. They don't.

**In the game:** two surfers in one shirt, each with their own health. If only one is beaten, the other drags them along and shakes them awake again after a few seconds. Beat both within that time.

| | |
|---|---|
| **Body** | Two people from the crowd's body: one tall and thin with a snorkel, one short and wide with an ice cream on the head. Same freckles, same grumpy mouth, looking away from each other |
| **From 50 m** | One shirt, 2.4 m wide and down to the knees, sunny yellow with a giant broken heart in white on front and back. No other enemy is wider than tall |
| **How it's built** | Two skeletons, side by side, 1.0 m apart. **Each carries half of the shirt, cut straight at the middle.** Both always play the same frame, and the edge must stay on the middle plane in every clip, so the shirt looks like one piece. The chain solved the same problem with hands and stays within 2.7 cm |
| **Meshes** | `twin-left` and `twin-right`, with their half of the shirt. Outer arms free. They share one board, held on the outside by the left one, on `board` |
| **Clips, each as `_L` and `_R`** | `Twin_Run` loop: out of step, shoulders bump. `Twin_Fight` loop: stand and push each other. `Twin_Attack` once: both hit the same thing and blame each other. `Twin_Drag` loop: one runs, the other hangs limp in the shirt, in both versions. `Twin_Wake` once: shakes the other, slap, awake. `Twin_Down` once: both fall, look at each other, and hug |
| **Desert** | Mint green shirt, because yellow gets close to the sand |
| **Dam** | A knitted sweater in light pink with the same broken heart |

## 10 · Tire roller, the one you play bowling with

**The joke:** walking is for people without a tire. He's stretched out inside it like a hamster in its wheel, and he regretted it after the first hill.

**In the game:** rolls toward the tank fast and in a straight line, faster downhill. Hit him with the car and he rolls back the other way, straight through his friends. Ramming him doesn't slow you down. He's the only one you should always ram.

| | |
|---|---|
| **Body** | Gangly, swimming cap, knee pads, arms and legs stretched out against the inside of the tire, green in the face, cheeks full |
| **From 50 m** | A fat black tractor tire standing upright, **2.4 m across and 0.8 m wide,** with deep tread, white paint splashes that show how fast it turns, and a flag on a spring |
| **Meshes** | Body. Tire on `board`, its axis through the middle of his body. Because the whole person turns with the tire, the clips turn the skeleton around that point. The root stays on the ground below |
| **Clips** | `Tire_Roll` loop, one turn is 7.5 m, so 35 frames at 6.5 m/s. `Tire_Wobble` once: like a coin before it falls, ends lying flat. `Tire_Dizzy` loop: lies in it with spiral eyes. `Tire_Up` once: pulls it up and climbs in again. `Tire_Crash` once: hits something, bounces back, for the tank. `Tire_Down` once: he falls out, the tire rolls on alone, comes back and drops over him |
| **Desert** | A wooden wagon wheel with a white rim, with him tied between the spokes |
| **Dam** | A washing machine drum with foam and one sock, pale metal |
