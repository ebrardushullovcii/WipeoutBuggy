# Five new bosses

**Decided by the owner on 23 December 2026:** with this many maps, the game aims for ten bosses instead of five.

**Everything else here is our suggestion:** which five, their names, looks, moves and every number. Nobody has played with them.

Each one belongs to one of [the next five maps](next-maps.md) and is its last boss, in wave 15.

| | Boss | Map | In one line | Modelling brief |
|---:|---|---|---|---|
| 6 | **Lord Thermidor** | The ship | A giant lobster on a serving trolley who rolls away whenever the deck leans | [Brief](new-bosses/lord-thermidor.md) |
| 7 | **Big Brenda** | The corn field | The prize hen. She lays eggs full of surfers, and a straight line hypnotizes her | [Brief](new-bosses/big-brenda.md) |
| 8 | **Excess Baggage** | The airport | A giant suitcase with an angrier one inside, and the angriest inside that | [Brief](new-bosses/excess-baggage.md) |
| 9 | **Cuckoo Klaus** | The ski valley | A walking cuckoo clock. When he strikes, the cuckoo punches | [Brief](new-bosses/cuckoo-klaus.md) |
| 10 | **Planet Gouda** | The moon | A mouse who ate so much moon that she has her own gravity and a ring | [Brief](new-bosses/planet-gouda.md) |

![The five new bosses next to Tiny, the buggy and a surfer](new-bosses/all-five.jpg)

*Concept pictures from simple shapes. The finished models follow, one job per boss.*

**The game code is written:** [how to put it in and try it](new-bosses/game-code.md). Never compiled in Unreal yet.

## No two play the same

| Boss | What only he does | What you do | How towers beat him without you |
|---|---|---|---|
| Surf van | Drops surfers and charges at you | Dodge sideways, hit when the doors are open | Damage while he unloads |
| Kite captain | Flies from road to road | Jump into him | Fans bring him down |
| Board giant | Blocks everything from the front | Get behind him | Towers on both sides of his road |
| Shark rider | Dives where nothing can hit her | Save the big hits for when she's up | Spread out |
| Surfer king | Sends waves down the road | Jump over them, hit the plug | Lots of strong single hits |
| **Lord Thermidor** | Rolls, and is hard everywhere until he tips over | Bump him into something solid | Water and wind roll him |
| **Big Brenda** | Hides eggs that hatch | Search for eggs, draw a line in front of her beak | Freeze her, cover the ground around her |
| **Excess Baggage** | Is three bosses, and packs your towers | Free towers, then hunt the tiny one | Strong hits first, fast ones for the end |
| **Cuckoo Klaus** | Hits on a clock everybody can read | Drive between his legs just before he strikes | Freeze him, and the clock stops |
| **Planet Gouda** | Pulls everything in and wears a shield of ten things | Fly around her and break the ring | Every hard hit breaks a piece |

**Close calls, and why they're fine**
- **Board giant and Lord Thermidor** both block damage. Tiny blocks only the front, so you need a place. Thermidor blocks everywhere, so you need a push.
- **Surf van and Big Brenda** both bring surfers. The van drops them where he stands. Brenda's come late, somewhere else, and you can prevent all of them.
- **Surfer king and Planet Gouda** both have something you jump over. His wave comes down the road. She pulls you in, throws you out and lands from above.

**What all ten keep:** the tank is their goal. Every big hit is announced by their own body for at least 0.9 seconds, or 0.6 for the smallest one, never by a sign. One strong weapon against a single target or two are still needed. The game shows from the start of the round which boss is coming. Bosses never turn around, and they can't be stopped for long.

## Which boss comes on which map

| | Map | Wave 8 | Wave 15 |
|---:|---|---|---|
| 1 | The coast | Surf van | Board giant |
| 2 | Redwater | Kite captain | Shark rider |
| 3 | The dam | **Board giant**, today it's the shark rider | Surfer king, and the four others come back weakened |
| 4 | The ship | Kite captain. A captain at last | **Lord Thermidor** |
| 5 | The corn field | Surf van, pulling a hay wagon | **Big Brenda** |
| 6 | The airport | Board giant. OVERSIZE BAGGAGE | **Excess Baggage** |
| 7 | The ski valley | Shark rider, under the snow | **Cuckoo Klaus** |
| 8 | The moon | King Kelvin in a goldfish bowl | **Planet Gouda**, with King Kelvin in her ring |

- **Every new map ends with a boss you've never seen,** and each of the five old ones comes back exactly once, halfway, in new clothes.
- **No boss comes back on the very next map.** The only exception is the dam's last wave, where the owner wants all four old ones back.
- **One change on a finished map:** the dam's halfway boss. Today it's the shark rider, right after she was Redwater's last one. The board giant had a map off by then. It's one cell in `data/maps.csv`, but it changes how hard wave 8 is, so whoever balances the dam should make it.
- **King Kelvin's running joke stays.** He works on every map before the moon, is king again there in wave 8, loses, and spends wave 15 in orbit. The ride home from [the moon](next-maps/moon.md) stays too, only the sea now comes out of Gouda.
- **In endless,** each map brings its own two, as today.

## First numbers

All of them are first tries for the balancing teams. Health is before the wave's multiplier, like in `data/enemies.csv`.

| | Health | Speed, m/s | Tank | Tower | Car | Counts as, with his armor |
|---|---:|---:|---:|---:|---:|---:|
| Board giant, for comparison | 3,200 | 2.6 | 55 | 60 | 20 | about 4,500 |
| Lord Thermidor | 3,000 | 3.2 | 45 | 45 | 16 | about 4,300 |
| Big Brenda | 3,400 | 3.4 | 48 | 18 a peck | 8 a peck | about 3,000 |
| Excess Baggage | 3,600 | 2.4 to 10 | 55 to 14 | 50 to 0 | 22 | about 3,400 |
| Cuckoo Klaus | 3,800 | 2.6 | 60 | 40 | 14 | about 3,400 |
| Planet Gouda | 4,400 | 2.8 | 70 | 50 | 18 | about 6,000 |

The last column is a rough guess of how much damage it takes when somebody uses the weak spot now and then. It isn't simulated.
