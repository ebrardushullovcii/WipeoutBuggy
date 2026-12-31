# Pipe Dream's surprises

The bathtub, the sneaking forest and the toll booth in the mountain half of Pipe Dream. What they look like and every clip are in the read-me files next to the models in [art/race-canyon/pieces](../art/race-canyon/pieces).

The longer track also has a duck crossing between the two high pipes above the second drop. The ship's duck captain and four ducklings ride a jet from one pipe to the other. The last one trails behind. The crossing waits for the player, runs independently of the drop and has no collision. F1 → **Pipe Dream's surprises** can turn it off, start the race on the approach or play it again. It uses the existing pool and water jet models from `props.json`.

The duck crossing still needs a drive in Unreal to check its timing and the view from the car.

## What's new

| File | What's in it |
|---|---|
| `PipeDreamShows.h`, `PipeDreamShows.cpp` | What starts each surprise, where the pieces go and which ones make sounds |
| `PipeDreamPage.cpp` | The F1 page "Pipe Dream's surprises" |
| `data/race_rules.csv` | Seven new lines at the end: how early each one starts |

## Hook it in

**There's nothing to hook in.** They start by themselves on a race track called `PipeDream`, and no existing code had to change. Without the models, each one stays off and the race is as it was.

The models come through the finale's import, which already knows them:

```
.\Import-Finale.ps1 -Baked finale-baked.zip
```

Use the newest `finale-baked.zip`, the one with `PipeTub`, `SneakyFir_…`, `TollBooth` and `TollPaper` in it.

## How it works

Each of the three mountain surprises **waits for you** and starts once per race (since 31 December, until then for the first car). A new race puts everything back. Nobody loses speed to any of them.

**What rivals ahead of you do to them:** the tub flies at least 13 m beside the lane and the firs stay 4 m off the road, so rivals drive past both. The paper stands across the road, so it tears for whoever drives through. The guard puts up a new one for you, only while you can't see it. If a rival tears it right in front of you, it stays torn.

| | When | What happens |
|---|---|---|
| Bathtub | 3.7 seconds before you reach the jump over the leak, but between 55 and 95 m | The pipe spits out the tub with Kip in it. It flies over the gap, hangs there for a moment and lands in the pool, where it floats until the race is over. It starts too when you come out of the pipe's shortcut |
| Sneaking forest | You are 132 m away on the road. In the pipe you miss them, because it leads past them | Five firs tiptoe towards the road. At 64 m they freeze. At 37 m they scream, run back and act like trees |
| Toll booth | 2.1 seconds before you reach the paper barrier | The guard wakes up and whistles. The car tears the paper, which stays torn. A car that flies higher than 4.2 m doesn't tear it |

## Test it

On the F1 page, only in this race:

1. **"Race from just before it"** puts the race a bit before each surprise. Stay on the road for the firs.
2. **Set each one off right now**, without a car near it. For the guard there's also "tear the paper" and "new paper".
3. **"They wait for you, not for the first car"** is on. Off, they start for the first car, as before.
4. Look at these first: does the tub land in the water and not next to it, does Kip sit in the tub, do the firs stand on the ground while they walk, and does the paper stand across the whole road?
5. Drive into the booth. It stops a car like a wall, and there's a line to switch that off.

## Decided while writing

- **They play for you, not for the first car.** Otherwise somebody in last place only sees the tub floating and the paper torn.
- **All sounds are borrowed** from the round: the drain, the geyser, the whistle, the guard's snoring. They're good enough to test with. A race only loads its own sounds, so every borrowed name has to stand in the list at the top of `RaceSound.cpp`. `Game/Tools/test_race_sounds.py` fails when one is missing. Checked in Unreal on 26 December: all 16 start.
- **Firs that wait for a car that never comes** stop after 9 seconds of tiptoeing.
- **The booth is solid,** because it stands beside the road and looks like a building.
