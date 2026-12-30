# Attack warnings and escape routes

The 21 enemy tips and ten boss tips have matching rows in `enemies.csv`. The review covered the 76 enemy settings, 170 boss settings, seven scheduled events and the Dam's separate ending. Most of those settings describe the same handful of moves at different points in a fight. The counts below distinguish reading a setting from exercising a move.

## What the driver can do

| Enemy | What to watch for or try |
|---|---|
| Surfer, noodles, kitchen armor | They go for the tank but can turn on the car. The last two have much more health. Upgrades help get through pots and pans. |
| Small surfer, crowd carrier | The small ones move faster. A normal kill releases nine from the coat. Removing a carrier whole skips the burst. |
| Tower breaker | Goes for nearby towers on the way. His turn toward the tower is the warning. |
| Car hunter | A goose has a wide turning circle. Its running pace is capped against the car's possible speed on that surface. A stopped or slowed car can still get bitten. No separate warning by design. |
| Kite surfer | Check the kite symbol on a tower. Airborne attacks have their own height test, separate from the captain's swoop. |
| Rubber surfer | Little tower hits still do some damage. Water does less. Car hits bypass the rubber. |
| Leader | A plain leader loses the chest at the tank. A badge guarantees one even there. A badge and a leader's chest pay once. |
| Chain | Jump, reverse out of an open arc or ram the yellow weak link faster than 3 m/s. The yellow spot follows him through the close. |
| Beachcomber | Fills the sack to 60 XP, then runs. Beat him before he gets away for 125% of what he took. |
| Melon dad | Usually throws at the tank. Within 35 m he can target the car. His pink spot stays where the car was at release for the two-second flight. Clear it with the entire car. |
| Worried mom | Clothing gives ordinary surfers extra health. Wash it off or interrupt her. |
| Sneak | The cardboard hides him from tower targeting. Come within 4 m or hit him with the car's weapons. |
| Hitchhiker | She can attach below 13 m/s. Land after over 0.7 s in the air or drift for over 0.8 s. |
| Builder | Hit the castle at 7 m/s or faster. At 700 live enemies a completed castle waits and retries once a second. |
| Balloon seller | Eight balloons. Hits are spaced at least 0.15 s apart, with a longer interval for continuous fire. Grounding him bypasses the balloons. |
| Lullaby singer | A car within 15 m keeps the tower awake or wakes it up. |
| Twins | Four seconds to finish the pair. A survivor revives the other with half health. |
| Tire roller | A ram sends him bowling into the others. He takes extra damage while dizzy. |

## Bosses

| Boss | Cues, counters and limits |
|---|---|
| Surf van | A 1.23 s rev and a marked direction. Aim locks for the last 0.3 s. Dodge sideways. Its 17 m/s charge can outrun a stock buggy. Doors open for two loads per stop. |
| Kite captain | Switches roads, takes half damage aloft and can be grounded by a fan or a collision. The dark swoop shadow now has a separate attack strip. |
| Board giant | Hit the back or attack as he swings. The board smash follows the car until 0.35 s before it lands. |
| Shark rider | The fin shows her path when untouchable. Watch the orange strip for the bite, including when she surfaces near a tower. |
| Surfer king | Third plunge launches the wave. The mark follows the start across the road as he moves. Leave the road or clear the crest in the air. The plug takes extra car damage. |
| Lord Thermidor | Avoid the clacking claw and butter, interrupt the waiters and ram his side at 10 m/s or more to roll him. A hard collision tips him. |
| Big Brenda | Crush eggs, dodge the three pecks and keep out of the gust. A 14 m straight run at 12 m/s by her beak makes her stop. Circling her in Corn gives another opening. |
| Excess Baggage | Knock cases off packed towers, get clear as the big bag leans and dodge the laundry. Ram the little one. Drift or jump if it bites. |
| Cuckoo Klaus | Watch the hand. Through the legs in the last four seconds can backfire on him. Each punch follows the last. The stomp is centred between the feet. Midnight silences nearby towers. An avalanche stops him. |
| Planet Gouda | Break the ring to reach her belly. Pass beside her mouth, then keep going before the burp. An orange spot shows the landing when she hops. |

Ground spots show the weapon, so keep the whole car clear. The game allows another 1.3 m for the body on the newer strip attacks and 1 m on blasts. A warning can end without a hit if the driver leaves or a tower interrupts the move. Boss directions have a reserved edge slot. With several bosses the driver sees at most one boss arrow. The harness checks screen geometry and sound requests, not the final picture, loudness or how well a driver distinguishes overlapping cues.

## Maps

The Coast and Redwater have separate rise, hold and drain clocks. The other five events warn a wave ahead. Finishing their wave early now cancels a pending start. F1 can change the delay or trigger each one by hand.

| Map | Check |
|---|---|
| Coast | Tide in wave 21, ready at 14 s. Incoming wave seats release their riders. |
| Redwater | Flood in wave 17, ready at 18 s. Mine and pier walls protect the car. |
| Ship | Deck lean, sliding ice in wave 19, ramps, rail and net. |
| Corn | Follow the flags and avoid the combine's mouth in wave 17. The car bale releases after 1.5 s or at event end. |
| Airport | Reverse belts at their buttons. Watch runway signs and the five-second approach in wave 21. The plane switches the walking grid when it stops. |
| Ski | Avalanche paths, the rolling head in wave 19 and release of its riders. |
| Moon | Gravity changes in the air. The float in wave 17 repeats at two boss health thresholds. |
| Dam | Separate clock for the last wave. See the spoiler section below. |

The car guards are invisible collision shapes. There are 21 defense rows in `map_guards.csv` plus generated tank, creek and town walls. The other 35 rows belong to races.

## Repeating the checks

Build once with `python3 harness/harness.py build`. Use the current exports for all eight maps. Run the following with the same exports.

```sh
python3 harness/harness.py run harness/scenarios/boss-routes.txt -j1
python3 harness/harness.py run harness/scenarios/crowded-counters.txt harness/scenarios/enemy-overlap.txt -j1
harness/build/play risk . "$HARNESS_MAPS" --case=boss_attack_marks
harness/build/play risk . "$HARNESS_MAPS" --case=crowded_counters
harness/build/play risk . "$HARNESS_MAPS" --case=short_event_waves
make -C harness -j1 arrows
```

- All 16 map and boss combinations got to the tank in the route control. With an ordinary idle buggy, the crew wrecked it first in three runs. The control gives the parked car extra health, leaves it unarmed and uses wave 29 so both bosses have their roads without starting the ending. The longest stay within two metres away from the tank was 7.2 seconds.
- The hit test uses the game's own attack code at 20, 60 and 120 updates per second. It tries ten attacks three ways at each rate. The parked car took the listed hit on time in 30 cases. A car already airborne avoided all 30. A car moving straight out at 8 m/s after a 250 ms delay avoided all 30 from the tested positions. These are controlled paths. They do not include acceleration from rest, traffic or steering. The first peck and first punch are measured separately from their follow-ups.
- Five counter checks failed before the repairs. Beating the marked twin first lost the chest. The saucer could take a marked surfer and Gouda could eat a carrier or leader. A little suitcase bit a car eight metres above it. A chain could lose the only weak link and still close. The same checks now pass. At the same height the suitcase still bites for 5 and hangs on for eight seconds at base strength.
- The five event clocks now pass early finish, delayed start, normal end and manual replay checks in both normal and endless waves. Eight save cases passed with both normal and delayed writes. The tank wall drives passed in all four directions from ten starts on each of eight maps. The arrow suite found zero wrong or missing turns in 341,145 turns.
- The Coast comparison with 300 and 900 ordinary surfers peaked at 342 and 939 live enemies. The stock monster truck averaged 9.0 and 8.7 m/s. Neither run needed a reset. The tank lost 193.7 in each, including melon damage outside the crowd limit by design. The castle was built in both runs. The mother handed out six pieces of gear in the smaller crowd and 21 in the larger one.
- With the stock truck and two level-three weapons, the seven event waves with both local bosses added peaked at 963–974 enemies. No reset or standstill was recorded. These are 75-second spot checks. The two crowd comparisons and all eight overlap runs gave the same kills, car damage, tank damage and outcomes before and after the five counter repairs. They do not establish a win rate or test human reaction to the new warnings.
- A static check matched 132 named sound requests and move cues to the sound table. Most boss warnings have priority. The captain's swoop and road change share a sound with a three-second minimum gap, and the airport approach uses an ordinary slide sound. The ground marks and runway signs matter when these sounds are busy. No audio playback was used.

## Dam finale spoilers

In the unmodified last wave, the stock truck with two light weapons and no towers was wrecked after 72.3 seconds of fighting. The crowd peaked at 976. The scripted entrance was scheduled to hand off to the real boss at 15 seconds, but he was still queued. A full beach blocks even a boss, and only the first 60 groups are examined in each step. The returning bosses also wait for him. Changing this timing can change difficulty, so the counter repairs leave the landing queue alone.

### Separate change to boss timing

With the timing switch on, the queue makes an exception only for bosses who are already due. It keeps the road, badge and attack settings of the scheduled group. The rest still wait. In F1, Round, turn off **Bosses arrive on time even in a full crowd** to compare.

The test uses `python3 harness/harness.py run harness/scenarios/boss-arrival.txt -n 4 -j1` with seeds 87 to 90. The full-beach case in `boss_on_time` also checks that no future boss or ordinary group skips ahead.

- In the four overloaded runs without towers, the real boss appeared in zero before and all four after, at 15 s. The truck was lost in all eight. Median survival from the start of combat changed from 49.0 to 53.3 s. Average tank damage changed from 396 to 427. Individual survival changes ran from 30.4 seconds shorter to 29.6 seconds longer. A different spawn order changes the rest of the fight too.
- With four merged weapons, a full garage and 25,000 XP for towers, all four paired runs won both ways. Each pair matched on boss timings, kills, health and fight duration. One control ran into the harness's wall-clock timeout and finished when repeated with the same seed and a longer limit. These are checks of the last wave alone. Four pairs cannot establish a change in full-round win rate.
