# The six small surprises: how to put them into the game

Two for each map, one in wave 5 and one in wave 13, as planned in [more-surprises.md](more-surprises.md#six-small-surprises). What they look like and every clip are in [art/small-surprises](../art/small-surprises/README.md).

**This code has never been compiled in Unreal, and nobody has played it.** It was written without Unreal at hand. A normal compiler read it together with the game's real headers and a hand-written stand-in for the engine, without errors. Expect a few things to fix in the first build.

## What's new

| File | What's in it |
|---|---|
| `SmallSurprises.h`, `SmallSurprises.cpp` | The clock for all six, the saved round, what several of them need |
| `SmallCoast.cpp` | Lunch Break and Gull Heist |
| `SmallRedwater.cpp` | Mirage and Tumbleweed Derby |
| `SmallDam.cpp` | Safety Inspection and the Plughole's burps |
| `SmallSurprisesPage.cpp` | The F1 page "Small surprises" |
| `Game/Tools/build_haze.py`, `shaders/haze.hlsl` | The material for the hot air around the mirage |
| `data/surprises.csv` | 29 new lines at the end |

`Surprises.cpp` calls them, so the round itself needs no new lines. `TankHats.cpp` now counts who was beaten in the queue, and the **hard hat** can be won.

## Hook it in

**Without the patch** the game builds and runs, and Gull Heist, the Tumbleweed Derby and the Plughole's burps already work once their models are in. The other three need new moves and things in the surfers' hands and on their heads, and stay away until the crowd knows them:

```
git apply --3way docs/surprises/small.patch
```

On Windows, `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/surprises/small.patch`. It was made on `9f9d8fcf`, and also applies cleanly after `game-export/tools.patch` of [PR 142](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/142).

If a file has moved on too far, these are the lines by hand:

| File | Where | What |
|---|---|---|
| `Crowd.h` | before `ESurferClip` | `#define WB_SMALL_SURPRISES 1`, which switches the three on |
| | `ESurferClip`, right before `Num` | `LunchSit, LunchChew, LunchChewFast, LunchGetUp, MirageDive, MirageStuck, MirageOut` |
| | `FSurfer` | `uint8 Props = 0;` |
| | next to `WornBits` | `FInstancePool PropBits[3][3];` |
| `Crowd.cpp` | end of `ClipNames` | The seven names, such as `Lunch_Sit`, in the same order |
| | `Setup`, after `WornNames` | Loads `Sandwich_0` to `_2`, `SandwichBite_…` and `HardHat_…` |
| | `Hurt` | `if (S.Props & SmallCrowd::HardHat) Damage *= FSmallSurprises::HatShare;` |
| | `Draw` | Draws them, see the patch |
| `RoundScreens.cpp` | the chest's arrow | `ASurprises::ArrowText(Round)` instead of "Runs away", because the nest has an arrow too |
| `build_round.py`, `Import-Art.ps1` | last lines, `$stages` | The new stage `haze` |

**The models** come with the latest batch of PR 142. Each surprise looks for its own, and without them it stays off and nothing else changes.

**The plants:** the nest needs a free circle of 9 m around X 126, Y 40 on the coast.

## How it works

**When.** The first one comes 15 seconds into wave 5, the other one in wave 13. Luck decides which is first. If a wave has a boss or rising water, or there's nobody around for the joke, it waits for a better moment or the next wave.

**Lunch Break.** Everybody who's on foot sits down for 8 seconds. Hits still count, and only make them chew faster. Whoever is hit so hard that they fly away loses lunch.

**Gull Heist.** Twelve gulls take up to 60 XP that lie on the ground. The 25 seconds start when the first stars are in the nest. An arrow points to it. Jump in for double, or get three quarters back at the end of the wave.

**Mirage.** Surfers within 30 m run to the lake for 10 seconds, dive, and stick in the sand for 10 seconds. The car drives right through.

**The hot air.** The model only wobbles. So there's a see-through cylinder around it, 39 m wide and 9.5 m high, that has no color and bends what's behind it, in two layers of waves that rise. From close by it fades out, so driving in shows no edge. It's one draw call, only while the lake is there. "The hot air shimmers" on the F1 page makes it stronger or turns it off. Without the material, only the shimmer is missing. The method is Unreal's refraction with "2D Offset".

**Tumbleweed Derby.** Forty roll past the car with the wind. Each bump gives 2 XP and counts for the cowboy hat. They knock surfers over. The golden one has a real chest inside.

**Safety Inspection.** It looks for the fullest road, and up to 30 surfers queue there for 10 seconds. Then they get hats one after the other, and 20 percent less damage with them. Beat 20 of them in the queue for the tank's hard hat.

**The Plughole's burps.** Seven things land where most surfers are, with a growing shadow for the last 2 seconds. Whoever is within 4 m loses half of what a basic surfer of that wave has. The car and the towers are never hurt. The eighth is a chest that lands 20 to 35 m from the car.

**Saved rounds** know how many have come, in which wave, and which one is next. The game only saves between waves, when none of them runs. Whoever leaves in the middle of one gets that wave again, with its surprise.

## Test it

F1, page **Small surprises**. Every line starts with the name of the surprise, and every start button works in any wave. The gulls, the lake, the queue and the lunch want surfers or their own map.

1. **First of all:** the game starts, no table is reported missing, and a normal round plays as before, also without the models.
2. **Lunch:** do they sit on the ground, also on slopes? Is the sandwich in the hand, and swapped for the bitten one?
3. **Gulls:** "take me to the nest", then start it. Does the nest sit on the hill, and does the car get in with one jump? That was never tried.
4. **Mirage:** "take me to the lake". Does the shimmer look like hot air, or like a glass wall? Try 0.5 and 2. Do heads and sand heaps fit?
5. **Derby:** do they roll without sliding? Is forty too many for the frame rate?
6. **Inspection:** do they walk to their places without a jumble? Then "hard hats for all": does the hat fit, and turn with the head?
7. **Burps:** is the shadow under the spot, also on slopes? Does the chest always land where the car can go?
8. **End one halfway** with "end the one that runs", and by winning the wave. Nobody may stay seated, stuck or in the queue.
9. **Save and continue** in wave 6 and see that wave 13 still brings the other one.

## Decided while writing

- **One table.** The plan had a file of its own for these. The numbers are in `data/surprises.csv` with the chest's and the hats', so nothing new has to be loaded.
- **Only usual surfers** queue, eat and dive, because the clips are made for their bodies.
- **The arrow to the nest is on.** The nest is far from the fight and you can't see it from there. The switch is on the F1 page.
- **Sounds are borrowed.** `SurprisesCues.inl` has all of them, and the art's page says what each moment should sound like.
