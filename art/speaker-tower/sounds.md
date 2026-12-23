# Sounds for Max Volume and his two merged towers

Every clip that needs a sound, with its length and its moments in seconds from the start of the clip. The clips and times are the same as in each `moves.json`, where the moments are called `events`. **The clips are finished.** What a sound could be is only a suggestion.

No sounds are made yet, and nothing here has been heard in the game.

## Max Volume

In `art/speaker-tower/moves.json`. His voice is excited babble without words, as if through a loudspeaker.

| Clip | Seconds | Moments | What happens |
|---|---:|---|---|
| `idle` | 6.0, loop | - | Fixes his tie and hair, gives a thumbs up. Quiet |
| `talk` | 3.0, loop | - | He talks and counts the points on his hand |
| `point` | 1.2 | `you` 0.42 | YOU! He points at a tower |
| `flip` | 1.0 | `new_sheet_visible` 0.18 | A big sheet of paper turns over |
| `tape_throw` | 1.1 | `show_tape` 0.26, `release` 0.50 | A click when he shows the cassette, a clack when it leaves his hand |
| `keynote` | 6.0 | `full_volume` 1.20, `over` 5.40 | Breathes in, then as loud as he can until `over` |
| `on_air` | 1.6 | `sign_on` 0.55 | The ON AIR sign lights up |
| `knocked_out` | 4.0 | - | The battery runs down: slower and lower, until he stops in the middle of a word |
| `revive` | 1.2 | `it` 0.30 | "...IT!" The word he didn't finish |

**The sweatband,** in `_moves` in `art/speaker-tower/sweatband.json`:

| Move | Seconds | Moment |
|---|---:|---|
| `on` | 0.45 | Snaps tight at 0.20 |
| `off` | 0.35 | Jumps away at the start |
| `stronger` | 0.60, loop | Drops of sweat at 0.40 |

**The cassette** lands on the car's roof whenever the game says so: a tape deck that shuts.

**His baby,** in `art/tower-baby-max`, 24 frames a second. The same voice, much higher and through a tiny speaker.

| Clip | Seconds | Moments |
|---|---:|---|
| `Baby_Suck` | 3.0, loop | Chats, asleep from about 1.8, awake for the thumbs up from 2.1 to 2.6 |
| `Baby_Fire` | 0.75 | The pacifier pops out and he cheers, loudest at 0.21 |

## Go With the Flow

In `art/merged-towers/go-with-the-flow/moves.json`. Everything here is quiet. He whispers, and `tok` is a bamboo pipe that tips over and knocks on wood. There are three pipes, 1 at the top and 3 at the bottom.

| Clip | Seconds | Moments | What happens |
|---|---:|---|---|
| `Idle` | 6.0, loop | `tok_6` 0.06, `tok_1` 1.46, `tok_2` 2.26, `tok_3` 3.06, `tok_4` 4.46, `tok_5` 5.26 | Whispering, bubbles, running water. `tok_4` to `tok_6` are pipes 1 to 3 for the second time |
| `Flow` | 4.4 | `hush` 0.22, `sigh` 0.50, `open_whirlpool` 0.65, `tok_1` 1.06, `tok_2` 1.51, `tok_3` 1.96, `thumb` 3.40 | The attack: one long sigh |
| `Faster` | 1.6, loop | `tok_3` 0.46, `tok_1` 1.06, `tok_2` 1.56 | Max cheers as quietly as he can |
| `Shush` | 1.8 | `shush` 0.36 | SHHH! |
| `Gone` | 1.8 | `gulp` 0.55, `sigh` 0.95 | The last surfer is down |
| `KnockedOut` | 5.0 | - | So relaxed that nothing works any more |
| `Revive` | 1.3 | `awake` 0.30 | Wide awake |
| `PoolOpen` | 1.2 | Full size at 0.70 | The whirlpool opens on the road |
| `PoolDrift` | 8.0, loop | - | Calm water that turns |
| `PoolFast` | 4.0, loop | - | The same, exactly twice as fast |
| `PoolClose` | 1.4 | - | It runs dry |

Surfers, 30 frames a second: `Surfer_Drift` 3.2, loop. `Surfer_DriftDown` 1.6, once, down the plughole.

## Good Coach, Bad Coach

In `art/merged-towers/good-coach-bad-coach/moves.json`. Two voices that never agree: Kicker is strict, Max is thrilled.

| Clip | Seconds | Moments | What happens |
|---|---:|---|---|
| `Idle` | 6.0, loop | `she_talks` 0.35, `he_talks` 2.90 | She tells him what was wrong, he tells her that it was perfect |
| `Orders` | 3.2 | `breathe_in` 0.05, `shout` 0.55, `road_orders` 0.55, `bonk` 2.00, `pile_flies_back` 2.15 | Both shout at the same time. The band stretches and pulls their heads together at `bonk` |
| `Score` | 4.2 | `show_cards` 0.34, `cards_up` 0.62, `flip` 0.95, `sixteen` 1.32, `hmpf` 2.95, `flip_back` 3.35, `hide_cards` 3.69 | Both hold up a score, the kid turns the board to = 16. `sixteen` is the big moment |
| `Blame` | 2.0 | `your_fault` 0.42 | Something hit them. Each points at the other |
| `KnockedOut` | 5.0 | `heads_together` 1.60, `towel` 2.31 | Head against head, and the kid throws in the towel |
| `Revive` | 1.3 | `again` 0.34, `towel_gone` 0.36 | AGAIN! |
| `RoadOrders` | 2.6 | `arrows` 0, `bonk` 1.45 | On the road, starts 0.55 after `Orders`. Its `bonk` and the one in `Orders` are the same moment, so play one sound for the crowd |

Surfers, 30 frames a second: `Surfer_WhichWay` 1.6, loop. `Surfer_Bonk` 1.33, once, the crash is at 0.20.
