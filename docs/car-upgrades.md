# Brand new cars and what every upgrade gives

**24 December 2026.** The owner played with a new motorcycle and had too much control: a car without upgrades should drive much worse, and every upgrade should be felt. From about 50 to 60% of the upgrades on, the cars already felt nice.

**So only the start changed.** A new car reaches two thirds of the speed it has with two thirds of its upgrades, corners with half the grip, answers the steering about half as quickly and bounces longer after a landing. With two thirds of the upgrades it drives as before, apart from a little less boost from tricks and drifts and less steering in the air. The full car is exactly the same as before. All the numbers are agents' choices.

**Try it:** F1, page **Brand new cars**. "How much weaker new cars are" turns all of it up or down at once, and there's a slider for each part. 0% is a car that starts nearly as good as one with two thirds of its upgrades. "Try every upgrade at level" shows how a level feels without buying it, in rounds and races.

**Where the numbers are:** the new car in `data/cars.csv`, each level in `data/garage_stats.csv`, price and text in `data/garage_upgrades.csv`. `node sim/feel.mjs Motorcycle` prints what each level changes, for any car.

**Boost, 27 December.** The tank now holds about 40% more at every level. In defense, drifts and clean landings fill the meter twice as fast as before. The relative bonuses below still apply. Races use the larger tank and keep their own refill rates.

**A new car's boost, 28 December.** It hardly did anything: the push fades out over the last 6 m/s before the top speed with boost, and a new buggy only had 3.3 m/s to gain. Now it has 6.5, so the full push arrives. Cars with engine level 5 and 6 or more boost as before, and the levels in between are spread anew. Straight ahead, from the car's own top speed until the tank is empty and the car has rolled back down to it, by calculation:

| Buggy | First push | 90% of the extra speed after | A full tank lasts | Metres won by it |
|---|---:|---:|---:|---:|
| New, before | 5.2 m/s² | 1.5 s | 1.8 s | 7 |
| **New, now** | **14 m/s²** | **1.0 s** | **3 s** | **24** |
| Two thirds, unchanged | 17.1 m/s² | 0.7 s | 4.5 s | 28 |
| Full, unchanged | 19.2 m/s² | 0.7 s | 5.3 s | 33 |

When a boost starts, the view also opens wider for a moment, the car gets away from the camera a jet shoots out of each pipe, blue at first, and the back wheels throw up the ground. The jets burn as long as the boost lasts. The setting for less shake turns that down too. F1: "New car: the weak boost it had until 28 December" on the page Brand new cars, and "The kick you see when a boost starts" on the page Camera.

**Boost without tricks, 28 December.** In rounds, drifts and flips used to be nearly the only way to get boost, and somebody who does neither boosted 31 seconds in 20 minutes. Now two more things fill the tank there. Races stay as they were.

- **Driving at good speed:** it starts at half of the car's own top speed and is full from 90% on. An empty tank takes 35 seconds then. Not while boosting, drifting or flying. A steady drift does it in about 14 seconds in a new buggy.
- **Clean jumps that go somewhere:** 1% of the tank for each metre beyond 8 in a new buggy, up to 30% for one jump. The suspension's boost upgrades raise it. A hop on the spot gives nothing.

Big tank and Bella Forte make both faster. The numbers are `RoundDriveRefill` and `RoundJumpRefill` in `data/rules.csv`, and both are on the F1 page Driving. By calculation on that same drive, a tank comes about every 25 seconds and the car boosts 12% of the time.

**Counted with simulated drivers.** Rounds won of 72 each, before and with everything new: Coast on Medium 38 and 29, on Hard 4 and 12, Dam on Medium 38 and 38, on Hard 9 and 8. That goes in no clear direction, but 72 rounds can be off by about 12 points. The good driver won 311 of 560 races before and 319 now, 80 on each track and Salt Rush with a new car. With the stronger boost a new buggy got into trouble after eight chests that were fine before, four on the Coast and four on the Dam. They moved by 1 to 11 m, on the same level, and pass again.

## The two cars

The price in garage points is in brackets. The prices come from the new balance, see [balance.md](balance.md).

### Buggy

| | New, before | **New, now** | Two thirds | Full |
|---|---:|---:|---:|---:|
| Top speed | 62 km/h | **50 km/h** | 76 km/h | 79 km/h |
| Top speed with boost | 75 km/h | **74 km/h** | 95 km/h | 99 km/h |
| From standing to 40 km/h | 1.1 s | **1.9 s** | 0.9 s | 0.7 s |
| A full boost lasts | 2 s | **3 s** | 4.5 s | 5.3 s |
| Grip in corners, of today's buggy | 100% | **50%** | 100% | 110% |
| How quickly it steers | 100% | **55%** | 100% | 100% |
| Metres to stop from 50 km/h | 4 | **5.7** | 4 | 3.5 |
| Steering in the air | 100% | **30%** | 75% | 100% |
| Boost from tricks | 70% | **50%** | 85% | 115% |
| Boost from drifting | 64% | **40%** | 80% | 115% |
| Top speed on sand | 42 km/h | **34 km/h** | 64 km/h | 74 km/h |
| Seconds without grip after a landing | 0.6 | **1** | 0.3 | 0.3 |
| Health | 108 | **91** | 130 | 160 |
| Damage of a ram | 8 | **8** | 14 | 18 |
| Seconds in the drive-thru | 5.5 | **6.8** | 4 | 4 |

| Level | Engine | Suspension | Tires | Armor |
|---:|---|---|---|---|
| 1 | Top speed 50 to 58 km/h and pulls away 32% harder (40) | Bounces much less and grips sooner after a landing (30) | Corners with 44% more grip and steers 36% quicker (30) | Car health 91 to 109 (40) |
| 2 | Boost speed 74 to 84 km/h and it kicks 16% harder (75) | Tricks and jumps fill 36% more boost (55) | 13% faster on sand with 16% more grip. Mud and water too (55) | Ramming hurts 38% more (75) |
| 3 | Boost lasts 3 to 3.8 seconds (115) | Steers 67% more in the air (90) | Drifting fills 50% more boost (90) | Every surfer you ram slows you down 29% less (115) |
| 4 | Top speed 58 to 68 km/h and pulls away 27% harder (165) | Tricks and jumps fill 25% more boost (130) | Corners with 39% more grip and steers 33% quicker and brakes 43% harder (130) | Car health 109 to 130 (165) |
| 5 | Boost speed 84 to 95 km/h and it kicks 17% harder (220) | Bounces much less and grips sooner after a landing (175) | 11% faster on sand with 14% more grip. Mud and water too (175) | Ramming hurts 27% more (220) |
| 6 | Boost lasts 3.8 to 4.5 seconds (285) | Steers 50% more in the air (230) | Drifting fills 33% more boost (230) | Repairs take 6.8 to 5.2 seconds (285) |
| 7 | Top speed 68 to 76 km/h and pulls away 19% harder (360) | Tricks and jumps fill 18% more boost (290) | 10% faster on sand with 12% more grip. Mud and water too (290) | Repairs take 5.2 to 4 seconds (360) |
| 8 | Picks up speed 15% faster (440) | Steers 33% more in the air and lands softer (360) | Drifting fills 25% more boost (360) | Ramming hurts your own car 20% less (440) |
| 9 | Boost lasts 4.5 to 5.3 seconds (530) | Tricks and jumps fill 15% more boost (440) | Drifting fills 15% more boost (440) | Ramming hurts 29% more (530) |
| 10 | More of everything. Top speed 76 to 79 km/h (650) | Jumps go 15% higher and farther (540) | Corners with 10% more grip and brakes 15% harder (540) | Car health 130 to 160 (650) |

### Motorcycle

| | New, before | **New, now** | Two thirds | Full |
|---|---:|---:|---:|---:|
| Top speed | 70 km/h | **57 km/h** | 86 km/h | 90 km/h |
| Top speed with boost | 85 km/h | **78 km/h** | 100 km/h | 104 km/h |
| From standing to 40 km/h | 0.9 s | **1.4 s** | 0.7 s | 0.6 s |
| A full boost lasts | 2.6 s | **3.7 s** | 5.6 s | 6.6 s |
| Grip in corners, of today's buggy | 100% | **50%** | 100% | 110% |
| How quickly it steers | 100% | **55%** | 100% | 100% |
| Metres to stop from 50 km/h | 4.7 | **6.8** | 4.7 | 4 |
| Steering in the air | 100% | **30%** | 75% | 100% |
| Boost from tricks | 150% | **96%** | 163% | 220% |
| Boost from drifting | 120% | **63%** | 125% | 180% |
| Top speed on sand | 44 km/h | **36 km/h** | 63 km/h | 71 km/h |
| Seconds without grip after a landing | 0.6 | **1** | 0.3 | 0.3 |
| Health | 75 | **66** | 94 | 110 |
| Damage of a ram | 4 | **4** | 6 | 7 |
| Seconds in the drive-thru | 4 | **4.8** | 2.8 | 2.8 |

| Level | Engine | Suspension | Tires | Armor |
|---:|---|---|---|---|
| 1 | Top speed 57 to 66 km/h and pulls away 32% harder (40) | Bounces much less and grips sooner after a landing (30) | Corners with 44% more grip and steers 36% quicker (30) | Car health 66 to 79 (40) |
| 2 | Boost speed 78 to 88 km/h and it kicks 15% harder (75) | Tricks and jumps fill 35% more boost (55) | 9% faster on sand with 13% more grip. Mud and water too (55) | Ramming hurts 25% more (75) |
| 3 | Boost lasts 3.7 to 4.7 seconds (115) | Steers 67% more in the air (90) | Drifting fills 49% more boost (90) | Every surfer you ram slows you down 29% less (115) |
| 4 | Top speed 66 to 77 km/h and pulls away 26% harder (165) | Tricks and jumps fill 25% more boost (130) | Corners with 39% more grip and steers 33% quicker and brakes 44% harder (130) | Car health 79 to 94 (165) |
| 5 | Boost speed 88 to 100 km/h and it kicks 17% harder (220) | Bounces much less and grips sooner after a landing (175) | 8% faster on sand with 13% more grip. Mud and water too (175) | Ramming hurts 20% more (220) |
| 6 | Boost lasts 4.7 to 5.6 seconds (285) | Steers 50% more in the air (230) | Drifting fills 33% more boost (230) | Repairs take 4.8 to 3.6 seconds (285) |
| 7 | Top speed 77 to 86 km/h and pulls away 19% harder (360) | Tricks and jumps fill 17% more boost (290) | 8% faster on sand with 10% more grip. Mud and water too (290) | Repairs take 3.6 to 2.8 seconds (360) |
| 8 | Picks up speed 12% faster (440) | Steers 33% more in the air and lands softer (360) | Drifting fills 26% more boost (360) | Ramming hurts your own car 20% less (440) |
| 9 | Boost lasts 5.6 to 6.6 seconds (530) | Tricks and jumps fill 15% more boost (440) | Drifting fills 15% more boost (440) | Ramming hurts 17% more (530) |
| 10 | More of everything. Top speed 86 to 90 km/h (650) | Jumps go 19% higher and farther (540) | Corners with 10% more grip and brakes 18% harder (540) | Car health 94 to 110 (650) |

## All ten cars

Top speed in km/h.

| Car | Top speed, new before | New now | Two thirds | Full |
|---|---:|---:|---:|---:|
| Buggy | 62 | **50** | 76 | 79 km/h |
| Motorcycle | 70 | **57** | 86 | 90 km/h |
| Monster truck | 54 | **44** | 66 | 68 km/h |
| Tow truck | 55 | **45** | 68 | 71 km/h |
| Ice cream truck | 59 | **48** | 71 | 75 km/h |
| Lawnmower | 47 | **40** | 57 | 60 km/h |
| Bumper car | 56 | **45** | 68 | 71 km/h |
| Swan pedal boat | 56 | **45** | 68 | 71 km/h |
| Dragster | 77 | **63** | 94 | 99 km/h |
| Stretch limo | 59 | **48** | 72 | 76 km/h |

## The jumps in races

A new car would be too slow for the big jumps in both races. So a car that holds the gas and would fall short gets pushed on the last 45 metres, just enough to land behind the gap. It works for rivals too and on every race course that has its jumps in the track. Cars that are fast enough, and cars that brake, get nothing. The code is `RaceRunUp.cpp`, and the last slider on the F1 page switches it off.

## What was checked

Only with robots so far. Nobody has driven it yet. The first point ran in Unreal, everything else on the game's own code without it.

- **In Unreal, Salt Rush with seven rivals:** two races each with a new buggy and a new lawnmower. The player came 1st, 3rd, 1st and 2nd and made every jump. The 32 cars together missed one.
- **Coast on medium, all 15 waves:** 30 of 42 rounds won with a new car, before 39 of 42. Buggy, motorcycle and a motorcycle driver who hardly builds, 14 rounds each.
- **Salt Rush:** an average player in a new buggy won 5 of 12 races, before 2 of 10. A good one won 10 of 12, before 6 of 10. So races stay about as winnable, because the rivals go by your car's speed. They take about 20 to 25% longer than with the old new car.
- **Pipe Dream:** 10 of 12 won, before 5 of 12.
- **Jumps:** without the push, everybody in a new buggy fell short at two of Salt Rush's three jumps. With it, the slowest new car, the lawnmower, made all of them in four races alone on the road. In full races there's still a miss now and then.
- **Salt Rush again with the rivals that hunt you,** and the new car's real grip: an average player won 3 of 8 races in a new buggy and 6 of 8 in a new lawnmower, and missed 3 jumps in all 16 together.
- **Coast, Redwater and the dam:** all ten new cars drove around for 20 hours and got stuck no more often than before.
- **F1 page:** every kind of line on it was tried in a round, and the car's numbers followed.
