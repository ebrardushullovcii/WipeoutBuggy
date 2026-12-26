# Speed: what we know, and who does what

**The goal:** the slowest 1% never below 144 fps (6.9 ms) in the worst scenes, on a Ryzen 5 5500 with an RTX 4060, 1920 x 1080, everything on the highest, drawn at 100%. After that as far towards 300 or 500 as it gets. The owner wants big steps, not 2% here and 5% there: "If we cut this we gain 200, and if we replace it, we only lose 20." Nothing is off limits. Anything a player could see gets a switch and a picture pair, and he decides.

Where the time goes: [speed-numbers.md](speed-numbers.md). Ideas and who has them: [speed-ranking.md](speed-ranking.md).

## Findings of 24 December 2026
1. **The size of the picture inside matters most of all settings.** Without a saved setting, Unreal draws at about 75% and sharpens it. At 100% six merged weapons run at 46 instead of 80 fps, 700 surfers at 82 instead of 101. Every measurement sets `r.ScreenPercentage 100` itself and checks it.
2. **The crowd is cheap.** 300 more surfers cost 0.17 ms on the card and about 0.1 ms on the drawing thread.
3. **The maps are cheap.** All 3,169 plants of the coast have 1.15 million triangles together, and nearly the whole map's shadows cost 0.3 ms. Flat pictures for far trees would bring almost nothing.
4. **Expensive are** merged towers (107,000 to 184,000 triangles each), towers without lighter far versions (water cannon 188,000, freezer 140,000, fan, lightning tower, lighthouse), big weapon pieces with one version only (Whale 28,500, Nest 24,900, GrownUp 16,200, Tornado 12,000), and plain balls for sparks and splashes, half of all triangles outside the map with six merged weapons.
5. **Shadows took 9 of 20 ms with six merged weapons.** With soft painted shadows for weapons they're down to about 1 ms in `perf-all`.
6. **When a shadow is drawn anew (virtual shadow maps, our sun):** the moving half of every page in use, in every picture. A group counts as moving when one instance in it moves. Movement in the material counts as moving, too. `Rigid` ignores it and keeps the shadow, `Static` is only redrawn when something is added or removed, but adding an instance to an existing group doesn't refresh it.
7. **On the drawing thread the number of changed groups counts, not the number of instances,** about 1.5 µs each. If one instance moves, its whole group is sent again.
8. **Cheapest ways to move something:** by time in the material (nothing is sent), written by a compute shader (`UpdatePrimitiveInstancesFromCompute`), instances in few groups. Never single components.
9. **The drawing thread has about 6 ms of real work left in `perf-all`,** so fewer draw orders are the next wall after the card. It also waits about 2 ms for the card's answer about what's hidden (`r.AllowOcclusionQueries`).
10. **Chain reaction isn't worth making cheaper.** Six robot rounds in waves 24 and 25 (618 surfers, Chain reaction at level 3, 60 pictures a second): at most 8 explosions in one picture, together under 0.4 ms in the cloud. Spreading them over a few pictures gave no gain, 427 and 441 fps, so it was left out. Beaten surfers are gone after about 1.2 seconds, and at most 128 were there at once. An earlier test showed over 2,000 only because it sent new ones at once.

## Findings of 26 December 2026
11. **Not asking the card what's hidden makes the slow moments faster,** and it's on from the start since version 11. `r.AllowOcclusionQueries 0`, `r.InstanceCulling.OcclusionCull 1` and `r.GTSyncType 1` together: the card skips hidden models by itself, and the drawing thread no longer waits about 3 ms in every picture for an answer. Models that move in their paint could vanish with it, because the card only knew their box at rest. They have [boxes that hold every move](move-boxes.md) now, and on the owner's PC the [wall test](move-boxes.md#does-anything-still-vanish) proved all nine rows on 26 December. F1 > Engine & picture > "Who skips hidden things" switches back, and `-SpeedCompare=AskHidden` measures it. Measured in the real window, slowest 1%, before and after:

| Scene | No limit | 144 Hz |
|---|---:|---:|
| 700 surfers | 116 → 121 | 114 → 130 |
| 35 towers | 120 → 129 | 128 → 139 |
| Redwater wave | 130 → 131 | 124 → 137 |
| Dam wave | 111 → 123 | 128 → 136 |

12. **One long picture is still unexplained.** In 12 short scenes without a limit, two had one of 74 and 30 ms with these settings, both while other programs kept the processor busy, and none without. A hunt for it over 108,000 pictures in the same heavy scenes found none over 20 ms. The likeliest reasons are a late worker that prepares the card's orders and a game thread that lost its core, not the settings themselves. `r.RHICmd.ParallelTranslate.Enable 0` is the first thing to try if it comes back.
13. **High and Medium are slower than Ultra on that PC** (124 and 148 against 158 fps with 700 surfers), because turning the shadow quality down switches off the first look's cheaper shadows. Low has 167, Fast 198 to 227.
14. **Dead end: far surfers that move only in every second picture.** In the 700 surfer fight two of three far surfers are flying or dying and can't wait, so only about 45 of 340 rest, and whoever can't wait has to be drawn one version finer, which fills as many pools as the resting ones free (60 changed pools per picture with it, 58 without). Even with the flying ones waiting too, uploads fell by only 12 % and drawing the surfers stayed at 0.17 to 0.19 ms on the game thread, because the cost is per pool and there are only 13 far pools. Counted in the cloud without a graphics card, with a check that nobody was missing or drawn twice.
15. **Dead end: looking for pools that are uploaded without need.** Of the 58 pools uploaded per picture in that fight (21 for surfers, 25 for weapons, car parts and finds, 7 for effects, 3 for animals, 2 for thrown items), none sends the same content twice, because the pools' sleep check already catches that. 13 are single parts on the moving car and about 5 are animated on the spot, so fewer than 10 uploads could be saved at all, a guessed 0.1 ms at most.

## Who does what
| Topic | Who |
|---|---|
| Towers as one mesh each, parts moved by the card; many paints into one; lighter splashes and weapon models; loading and memory; the crowd's steps | Agents in the cloud, on their own branches |
| The renderer (Unreal's mobile renderer, shadows, smoothing), settings on the real card, big cuts object by object, Shipping build, slow moments, cost map | Agents on the Windows PC, on `next` |
| **The maps and races, the drawing thread's orders, ideas from consoles and phones** | Agents on the Mac |

The speed work is on `next`, like everything else: small steps that compile, each with a switch in `SpeedSwitches`. Until 24 December it had a branch of its own, `perf-all`, which is frozen now.
