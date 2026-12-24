# Map 6 · Lost Luggage International

**A suggestion from agents, not decided by the owner.** Nothing is built, and all numbers are first tries. Part of [the next five maps](../next-maps.md).

**In one line:** an airport where the surfers come out of the baggage claim on moving belts, and you can turn the belts around.

![Plan of the airport from above](airport.jpg)

*The picture shows heights and places, not the look. Belts are striped, and the red dots are their buttons.*

## The idea

No suitcase has ever left this airport. No surfer either. They came on holiday nine years ago, they're still waiting for their boards, and now they've found out that you have water. **You may not bring water through security,** so it has to go.

Somebody built the airport on hills because the land was cheap. RUNWAY 1. MIND THE BUMPS.

**Look:** an old-fashioned airport in mint, orange and yellow, a pink morning sky, big friendly letters, grass on every roof.

## The layout

| | |
|---|---|
| **Ground** | 680 × 580 m of rolling hills, with a runway through the south |
| **Tank** | In the middle, (0, 0). It has a luggage tag on its ear and a pilot's cap |
| **Steepest open ground** | 35.8° |

**The four entrances** are baggage halls, A to D. Each has a carousel and a curtain of rubber strips, and the surfers ride out between the suitcases. A big departure board shows which hall opens next and who's coming, so the wave preview stands in the world, too.

| | From wave | Where, X and Y | Road | In a straight line |
|---:|---:|---|---:|---:|
| 1 · Hall A | 1 | −236, 128 | 295 m | 268 m |
| 2 · Hall B | 4 | 238, 104 | 275 m | 260 m |
| 3 · Hall C | 7 | −206, −186 | 295 m | 278 m |
| 4 · Hall D, the scary one | 11 | 150, −222 | 299 m | 268 m |

**The places**

| Place | Where | What you do there |
|---|---|---|
| **The terminal** | −90, 150 · 0, 168 · 90, 150 | Three long hills with grass on top, about 110 m long. Drive up anywhere and jump from one to the next |
| **The runway** | along y = −132 | 610 × 44 m with seven humps. The fastest place on the map |
| **Four parked planes** | 24, −186 · −60, −178 · 96, −40 · −206, 10 | Wings down to the ground, so they're ramps from both sides |
| **Control tower** | 52, 96 | A small landmark with a big suitcase stuck on top. Nobody asks |
| **Engine test** | −262, −132 | The launcher. Park in front of the engine. PLEASE HOLD ON TO YOUR HAT, HAIR AND CAR |

## The trick: belts are moving roads

- **Six belts,** 14 m wide, lie flat in the ground on the four roads. They run toward the tank at 5 m/s.
- **Whoever stands on one goes along:** surfers, bosses, chests, XP and you. Drive with it and take off faster. Drive against it, and a jump gets shorter.
- **Each belt has a big red button** at its start. Drive over it, and the belt runs backward for 10 seconds. Everybody on it goes back to baggage claim. Then the button needs 40 seconds.
- Surfers who leave the road don't care about belts. So belts are strong against crowds that follow the road and weak against the rest, and you still need towers.
- Belts can't trap anyone. They're flush with the ground, and you can drive off to the side anywhere.

A surfer walks 4 m/s. On a belt that runs backward at 5 m/s, he slowly loses. He won't notice for a while.

## The big event: Flight 9 lands, wave 21

1. **Wave 20.** The departure board changes. FLIGHT 9: DELAYED 9 YEARS becomes FLIGHT 9: LANDING. All surfers look up. A small dot with a light comes closer.
2. **Wave 21.** Their plane finally lands, along the runway from east to west, over all seven humps and right through the crowd that's coming from halls C and D. It bounces seven times. At each bounce, suitcases fall out.
3. **It stops** at about (−16, −132), south of the tank, and opens its door. **For 20 seconds every normal surfer within 60 m forgets about you and queues.** They've waited nine years for this.
4. The pilot announces that the flight is full. They turn around, and now they're in a bad mood.
5. **What you can do:** jump over the plane while it lands, sweep the queue, and collect the suitcases. Three of them are chests. The others hold socks.
6. **After it.** The plane stays for the rest of the round. It's the biggest ramp on the map.

You see and hear the plane from far away, and its lights shine on the runway before it touches down. If it hits your car, you slide along in front of it and lose a little health.

Towers on the runway get in the way, so the runway is a place where you can't build. The sign says why.

## Bosses, crowd and jokes

- **Halfway, wave 16: the board giant.** OVERSIZE BAGGAGE. He comes down the belt lying on his back, waving, and doesn't fit through the curtain.
- **Last, wave 30: Excess Baggage,** a giant suitcase with an angrier one inside, and the angriest inside that. It packs your towers into suitcases, and on a belt it's just luggage. [What it does](../new-bosses/excess-baggage.md).
- **Newer enemies with a big part:** the hitchhiker with a sign for the wrong country, the get-along twins on one leash, and the worried mum with nine passports.

| Who | Outfit |
|---|---|
| **Six looks** | A neck pillow as a helmet, with a suitcase as a board · a security tray as a hat, with the X-ray belt · eleven jackets, to save on baggage, with an ironing board · a pilot who isn't one, with a plane's wing · wrapped in plastic film, with a trolley · headphones and an eye mask, with a row of three seats |
| **Tower breaker** | Two huge suitcases as fists. FRAGILE |
| **Small surfer** | Rides a children's suitcase that looks like a duck |
| **Kite surfer** | Hangs from an inflated life vest and a safety card |
| **Crowd carrier** | Nine kids in one flight attendant |
| **Goose knight** | The goose has a boarding pass: SEAT 1A. The lance is a stop sign for planes |

- The loudspeaker: "Would the owner of a small blue car please stop."
- A duty-free shop that sells only water. It's sold out.
- One lonely suitcase goes round on every carousel. After the round it's still there.
- King Kelvin waits in the security line and takes off his crown, then his cape, then another crown.

## The races

**In: Short Cut.** It ends at the fence, at (306, 40). See [the corn](corn.md).

**Out: Final Boarding Call.** It starts at (−308, −84). Through check-in, over belts that run with you or against you, over the baggage sorter with its flaps, and down the runway. At the end a plane is already rolling, with its back door open as a ramp. You jump in. Then you read the sign: **this one goes skiing.**

## Pieces to model

| Piece | Size, W × L × H | What cars do | Triangles |
|---|---|---|---:|
| **Baggage hall** with carousel and curtain | 26 × 22 × 11 m | Drive past it. Surfers come out | 14,000 |
| **Belt**, a part of 10 m, straight and curved | 14 × 10 × 0.2 m | Drive on it. It moves you | 800 |
| **Red button** | 6 × 6 × 0.6 m | Drive over it | 1,200 |
| **Terminal front**, glass between the hills | 40 × 6 × 9 m | Hit it. The hills are ground | 9,000 |
| **Parked plane** | 44 × 46 × 12 m | Up a wing, over the back | 15,000 |
| **Flight 9** with its suitcases | 60 × 62 × 18 m | Jump over it, later drive over it | 18,000 |
| **Control tower** with the suitcase | 14 × 14 × 42 m | Hit its foot | 10,000 |
| **Engine test**, the launcher | 12 × 18 × 12 m | Drive in front of it | 12,000 |
| **Departure board** that can change | 30 × 3 × 16 m | Drive underneath | 6,000 |
| **Security gate, duty-free shop** | up to 14 × 10 × 6 m | Drive through, hit it | 7,000 each |
| **Small things:** suitcase in five kinds, trolley, cone, seat row, stairs | under 6 m | Bump them away | 800 to 4,000 |

## F1 page: Airport

| Line | Default |
|---|---:|
| Land Flight 9 now | |
| How fast the belts run | 5 m/s |
| How long they run backward | 10 s |
| How long a button rests | 40 s |
| Turn all belts around now | |
| Belts move the car, too | On |
| How long the surfers queue | 20 s |
| Suitcases that fall out | 30, three with chests |

## Still to check

- Whether a car on a belt feels good at 60 km/h or just wobbly.
- Whether 10 seconds are too strong when a boss is on the belt. If so, bosses are too heavy.
- How a belt looks when it bends over a hill.
- Whether six buttons are too many to remember. Four, one for each road, would be simpler.
