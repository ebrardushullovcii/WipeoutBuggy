# Boss 10 · Planet Gouda

**Modelling brief, and what she does in the game.** Last boss of the moon, Moon Beach, and the last boss of the whole game for now. Part of [the five new bosses](../new-bosses.md). Everything here is a suggestion from agents, and all numbers are first tries.

![Planet Gouda](planet-gouda.jpg)

*Concept picture made from simple shapes, next to our real models. It shows size, silhouette and colors, not the finish.*

**In one line:** the moon mouse has eaten so much of the moon that she's now a planet herself, with her own gravity, her own ring, and King Kelvin in orbit.

## The joke

The moon is made of cheese, and somebody had to notice. Gouda arrived as a mouse of normal size. Then she had a snack. Now she's as round as a ball and 14 m tall, and things have started to circle around her. **Her feet don't reach the ground anymore.** They run anyway, very fast, in the air, while she bounces along like a beach ball. She's not angry. She's hungry, and she's thirsty after all that cheese.

## What she does in the game

| | |
|---|---|
| **Kind of fight** | Gravity. She pulls everything toward her, and you break her ring by flying around her |
| **Health, speed** | 4,400, 2.8 m/s |
| **Hits** | Tank 70, tower 50, car 18 |
| **Shield** | A ring of ten things. With four or more of them left, she takes only 40% of all damage |
| **Weak spot** | Her hot pink belly |

**How you beat her.** The ring is tilted: on the side where she looks it nearly touches the ground, behind her it's 11 m high. **Drive or fly through a piece, and it's gone.** Towers and weapons break them too, one piece for every 4% of her health they would have done. When fewer than four are left, she sits down and holds her belly for 8 seconds and takes 50% more damage. Then she breathes in and starts a new ring.

**Her attacks**

| Attack | You see it coming | What happens |
|---|---|---|
| **Breathe in** | Her cheeks open, everything small starts to roll toward her, 1.2 s. Every 17 s | For 3 s she pulls in everything within 40 m: surfers, XP, crumbs, you. Drive away from her with boost, or **use it: fly past her side, and she swings you round and throws you off 40% faster.** In her mouth: 18 damage, and she spits you out. Every surfer she catches becomes a new piece of the ring |
| **Burp** | Right after it: cheeks full, one finger up, 1.1 s | Blows everything within 30 m away. The car flies far and takes 8 damage. Towers within 18 m take 30 |
| **Bounce**, below 66% | She goes flat like a pancake, 1.3 s. Every 16 s | A hop of 40 m that takes 3.5 s. Her shadow shows where. Within 14 m of it: 24 damage to a car on the ground, 50 to towers. In the air nothing happens to you |

**The three phases:** ten things in the ring. Below 66%, she bounces. Below 33%, there are two rings, crossed, with 14 pieces, and she breathes in twice as often.

**With the moon's trick:** in low gravity you can really orbit her. When the lever goes to **WHY**, at 66% and 33%, there's no gravity for ten seconds. She floats up with her belly to the sky, the ring drifts apart, and this is the best moment of the whole fight.

**King Kelvin is part of her ring.** He's the halfway boss of this map. After that he sits in his swim ring in her orbit, and comes past every few seconds with his sceptre plunger, waving. You can't break him. He bows if you nearly do.

**The end:** one last hiccup. Then the longest burp in the universe. She flies backwards across the sky like a balloon, in loops, smaller and smaller, and lands in the dust as a normal mouse in a very big spacesuit, with one crumb in her paw. She had drunk the sea as well, so it comes out again as a blue column, all the way down to Earth. **You ride home on it,** as planned in [the moon's page](../next-maps/moon.md).

## How she looks

**From 100 m:** a gray-blue ball with round ears and a tilted ring around it, against a black sky. A planet that chews.

| | |
|---|---|
| **Size** | 14 m across, 17 m high with the ears. The ring is 25 m across and 2 m thick, tilted by 25° |
| **Fur** | Blue-gray `#7f93b8` with a lighter face `#c9d4e8`. Two huge round ears, 5 m, with peach insides `#ffc9a3` |
| **Face** | Low on the ball, tiny next to the rest: big shiny eyes with teal irises, small dark nose, two front teeth, whiskers, cheeks like bags. Crumbs around it |
| **Spacesuit** | White with orange `#ff7a1a` stripes, made for a mouse of normal size. It has burst open and sits on her shoulders like a vest, with a mission badge: CHEESE 1. The helmet is a hat on one ear |
| **Arms, legs, tail** | Very short arms, tiny running feet in white boots, long pink-gray tail `#d9a7a0` that she trips over |
| **Belly** | Bare and hot pink `#ff3d8b`, with a belly button. It's covered by both paws and a cheese wheel she holds, until she sits down |
| **Ring pieces** | Three cheese rocks, a deck chair, a parking meter, a surfer with a board, a pedal boat, a popcorn, a satellite, a goldfish in its bowl |

**Damage steps**

| Step | What changes |
|---|---|
| 0 | Perfect. Bitten cheese wheel in her paws |
| 1 | A plaster on one ear, badge hangs down, one whisker bent, cheese half eaten |
| 2 | Suit only on one shoulder, a tooth gone, holes in her fur like in cheese, cheese wheel is only a rind |
| 3 | A separate small mouse of 1.4 m in the big empty suit |

## What to make

**Bones, about 44:** root, body, belly, `squash` (for flat and tall), head area, jaw, two cheeks, two eyes, two lids, two ears of two, nose, whiskers, two arms of two with paws, two legs of two, tail of five, helmet, cheese wheel, badge. **The ring isn't part of the skeleton.** The game places its pieces.

| Clip | Frames | What happens |
|---|---:|---|
| `Entrance` | 120 | A new moon rises behind the hill. It opens its eyes. It burps |
| `Bounce_Walk` | 40, loop | The basic loop, one soft bounce, 3.7 m. Squash on frame 1, 1.4 m high on 20. The feet run ten steps meanwhile |
| `Inhale_In`, `Inhale_Loop` | 36, 20 loop | Cheeks open. Fur, ears and whiskers get pulled forward |
| `Swallow` | 20 | If somebody reaches her mouth |
| `Burp` | 66 | Warning on frames 1 to 33, one finger up. **Blast on frame 35** |
| `Flat` | 40 | Goes flat. **Leaves the ground on frame 40** |
| `Air` | 30, loop | Arms out, very happy |
| `Land` | 36 | **Touches the ground on frame 2**, wobbles like jelly |
| `Belly_In`, `Belly_Loop`, `Belly_Out` | 20, 60 loop, 24 | Sits down, holds her belly, hiccups |
| `Float` | 90, loop | WHY: on her back in the air, looks for the ground with one foot |
| `Attack` | 60 | Licks the tank, then bites. **Hit on frame 38** |
| `Stunned` | 60, loop | Small moons circle her head |
| `Wipeout` | 150 | Hiccup on 20, swells up until 60. **Leaves on frame 64**, and shrinks to nothing. The game flies her in loops |
| `Tiny_Land`, `Tiny_Loop` | 60, 60 loop | Step 3: falls into the dust, finds a crumb, nibbles |

**Separate models:** the ten ring pieces ([their names in the game](game-code.md#the-models)), 1.5 to 2.6 m, 300 to 900 triangles each, on one shared 1024 picture. `kelvin-in-orbit`: use the clip `Float` of [King Kelvin](../../art/bosses/surfer-king/README.md), nothing new.

**At the towers**

| Tower | What she does |
|---|---|
| `Souvenir` | Eats the globe. It snows inside her cheeks |
| `Wash` | Turns round and round on the spot like an orange |
| `Refuse` | The only boss who doesn't: takes the biggest ice cream, eats it whole, and gets brain freeze. Nothing else happens to her |
| `Wrestled` | The Big Hunk sinks in up to his shoulders and bounces off. Distance 8.5 m |

**Small jokes for the code, no model needed:** things from the Angry Goat to Nana's Handbag circle her once before they land. If the UFO picks her as the strongest, it's the UFO that gets pulled in.

## Sounds

`GoudaArrives` (a choir, then a burp), `GoudaBounce`, `GoudaFeet` (a loop, tiny quick steps), `GoudaInhale` (a loop), `GoudaSwallow`, `GoudaBurp`, `GoudaFlat`, `GoudaLand`, `GoudaHiccup`, `GoudaRing` (a glass note, higher with every piece you break), `GoudaHurt`, `GoudaBeaten` (a balloon that flies away for eight seconds, a small thud, a nibble).

## Rules for every new boss

**Files.** Everything goes into `art/bosses/planet-gouda/`, in one pull request against `next` from a branch of its own. Finished `.blend` under 100 MB and committed once, scripts in `source/`, JPG pictures under 400 KB, and a README like [the first two bosses](../../art/bosses/README.md) with size, bones, clips, frames and honest weak spots. Export a GLB, import it again and compare, but don't commit it. Don't change `data`, other docs or finished models.

**Style.** The finished bosses are the bar: [Party Wave and Tiny](../../art/bosses/README.md), [Captain Gorgeous and Princess](../../art/bosses/REDWATER.md), [King Kelvin](../../art/bosses/surfer-king/README.md). Chunky, toy-like, big eyes with the same teal iris, thick navy and gold hardware. Reuse `art/bosses/source/kit.py`, `anim.py` and `tools.py` instead of writing new helpers. Only our own Blender work, no real brands. Lettering in `art/screens/fonts/BowlbyOne-Regular.ttf`. Clear skin, fur or shell between nose and mouth, and never a light band around a mouth. Silly, no blood, nobody suffers.

**Units.** One unit is one meter, Z is up, the front is −Y, the origin is on the ground in the middle. 30 frames a second, frame 1 is the first. Loops end on a copy of their first frame. Clips play in place, the game does the moving.

**Budget.** One skeleton with at most 45 bones, at most 3 bones per vertex, one material with one 2048 color picture, one 2048 roughness and metal picture and one 2048 normal map. Triangles for one damage step: about 45,000 near, 18,000 from 35 m and 5,500 from 80 m. All three are needed from the start. Scale bones to 0.001 to hide small things.

**Damage steps.** A mesh belongs to a step when that digit is in its name, like `PG_S012_Body_LOD0`. The game shows one step at a time: 0 healthy, 1 below 66%, 2 below 33%, 3 beaten.

**Hot pink means weak.** Every boss shows his weak spot in the same hot pink, `#ff3d8b`. Use that color nowhere else on him.

**Points for the game.** Four empties, each parented to a bone: `Point_Hat` (where a hat sits), `Point_Foam` (foam from the car wash), `Point_Globe` (the small snow globe) and `Point_Shirt` (chest). Write their bones and positions into the README.

**Clips every boss needs for the towers**, with the same names and lengths as in [big enemy moves](../../art/big-enemy-moves/README.md), so the code works unchanged. All of them start and end on the first frame of the basic loop:

| Clip | Frames | When |
|---|---|---|
| `Souvenir` | 121, loop | Snow Globe: a small globe is stuck on him |
| `Wash` | 65, loop | Car Wash: he is too heavy for the brush, so he has a wash |
| `Refuse` | 90, once | Free Samples: he says no to ice cream |
| `Wrestled` | 150, once | Whistler's Big Hunk. The grip holds from frame 18 to 108 and that part must be able to repeat. On 116 he is pushed away |

**Pictures.** One on the map or on a plain ground in the map's colors, next to the buggy, a surfer and Tiny. Then sharp close-ups of the face, the weak spot, each damage step and the ending, on a plain background. Look at each one closely and improve it before you send it.

**Order of work.** Shape and face first, then one picture for feedback, then clips, then damage steps. If time runs out, `Souvenir`, `Wash`, `Refuse` and `Wrestled` come last. The code plays `Stunned` for a clip that's missing.
