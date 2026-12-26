# Faster light, shadows and picture steps: tests ready to run

**A suggestion from an agent in the cloud, 24 December 2026. Nothing here is decided.** The cloud has no graphics card, so every saving that isn't in the first table is a guess until the PC has run its line. All settings were checked against the source of Unreal 5.9: they exist and can be changed while the game runs.

**Where the code stands (24 December, 16:50 UTC):** all ten switches and two `-SpeedTry` tests ran through `crowd_700` in the cloud without a crash or an unknown setting. `ShadowStandIns` was checked again after a fix: exactly as many simple shadow meshes as close surfers. Those runs had a pretend graphics card that draws nothing, so they say nothing about savings or looks. Pictures with light and shadows didn't finish in the cloud, two tries. Next: the PC measures them and takes the pictures with `-SpeedShots`.

## What the PC has measured already

At 100%, in the finished game without the speed work of `perf-all`, from the checked tables in [speed-map.md](speed-map.md). Graphics card with six merged weapons unless it says otherwise:

| Test | Before and after | Saved | What it means |
|---|---:|---:|---|
| **L5**, normal shadow size | 20.8 to 13.2 ms | **7.6 ms** | Nearly the same picture. **Already on in `perf-all`** as the switch `VsmTune`, so `ShadowLean` shows about nothing there. With 700 surfers it's 1.2 of 11.8 ms |
| **L2**, cascades in turns | 21.6 to 12.4 ms | **9.2 ms** | **Too good to be true:** the scenery had no shadows in it, see [below](#why-kept-shadows-lose-the-scenery-and-the-hidden-casters) |
| L3, cascades that are kept | 20.6 to 13.3 ms | 7.3 ms | Behind L2 |
| L1, plain cascades | 21.8 to 14.8 ms | 7.1 ms | 367 more draw calls |
| L4, half-size lookup | 20.6 to 20.1 ms | 0.4 ms | Small |
| L7, no Nanite | 21.1 to 20.7 ms | 0.4 ms | Not worth it, and 129 more draw calls |
| L6, smoothing beside other work | 20.0 to 19.7 ms | 0.2 ms | Not worth it |
| C0, no shadows | 21.5 to 9.7 ms | 11.8 ms | The limit |
| C1, hardly any pixels | 21.4 to 6.2 ms | 15.1 ms | About 160 fps is all the card could do then |
| C2, everything cheap | 20.5 to 7.6 ms | 12.9 ms | About 130 fps on the card |

On the coast, also at 100%, on against off within one run: no shadows at all saved 2.5 ms, the shadow size at 0 saved 0.8, fewer shadow rays 0.6 and no dark corners 0.6. **P1 was 0.2 ms slower, so the software variable rate shading stays on.**

**Next on `next`**, where `VsmTune` and painted weapon shadows are already on: `Shadows` first, because it shows whether shadows are worth more work at all. Then `ShadowTurns` and `ShadowStandIns`. Until then nobody builds new shadow ideas.

## Look 1: the ones that won, now in every quality

Kept shadows with hidden casters, `KeptDetail` 1, the two Nanite settings, `Hzb` and dark corners in one step. Measured on the quiet PC in the three heaviest scenes, before `KeptDetail` 1 came in, which costs 2 to 4 FPS:

| | Typical | Slowest 1 % | Graphics card |
|---|---:|---:|---:|
| Ultra before | 120 FPS | 94 FPS | 7.8 to 8.2 ms |
| Look 1 | 144 FPS | 108 FPS | 6.2 to 6.8 ms |

- **It's in every quality except Fast,** which has its own shadows. The owner chose it for Ultra on 25 December. On the 26th the PC measured with 700 surfers that High was slower than Ultra (124 against 158 FPS), because High brought the virtual shadow maps back.
- **Each quality asks for less shadow than the one above it.** The table is below.
- **To compare:** F1 > Light & shadows, first line, has "Off" too. In a test, `-SpeedOn=LookOne=1` is off. `-SpeedCompare=LookOne` compares both in one run.
- **What the player changed by hand in F1 stays,** and is still there after look 1 goes off and on. Set back to how it was, look 1 takes over again. The lines "Ambient occlusion detail", "HZB occlusion culling" and "Shadows of small things left out below" show the player's own value, not look 1's, so look 1 never gets saved as the player's choice.
- **HZB can't be switched back in "HZB occlusion culling",** because that line is off already. Use the switch "Offscreen: HZB occlusion" on "What costs speed", which counts more.
- **To let the game come without it,** set `LookOne=False` under `[WipeoutBuggy.Picture]` in `DefaultGame.ini`.
- **The smoothing stays as it is** (TSR), and so does everything else in each quality.
- `-SettingsTest` checks that all of it comes on at every quality except Fast, that each quality asks for less shadow than the one above it, and that it leaves alone what was set by hand and goes back exactly.

| Quality | Shadows reach | Shadow maps | Things smaller than this cast none | One more map far away |
|---|---:|---:|---:|---|
| Ultra | 280 to 320 m | 4 of 2048 | 0.025 | yes |
| High | 260 m | 4 of 2048 | 0.035 | yes |
| Medium | 200 m | 3 of 1024 | 0.045 | yes |
| Low | 120 m | 2 of 1024 | 0.055 | no |

The numbers are in `FSunShadows::ProfileFor` and `FSunShadows::Dots`. **What each step saves isn't measured yet.** For the shadows alone, on the PC:

```
-SpeedTest=crowd_700 -SpeedCompare=Try "-SpeedTry=High:sg.ShadowQuality=2;Medium:sg.ShadowQuality=1;Low:sg.ShadowQuality=0"
```

## How to run them

**With this branch built**, one run does everything. Each switch is compared off, on, on, off within the same run, so nothing else gets in the way:

```
.\WipeoutBuggy.exe -SpeedTest=crowd_700+towers_35+merged_crowd -SpeedTag=light -SpeedCompare=LightShadows "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100"
```

Add `"-SpeedShots=<folder>"` and every switch also leaves a picture without and one with it.

| Test | Switch |
|---|---|
| L2, with every 2nd, 3rd and 4th picture | `ShadowTurns` |
| L3 | `ShadowKeep` |
| L4 | `ShadowHalf` |
| L5 | `ShadowLean` |
| L6 | `SmoothBeside` |
| L7 | `NoNanite` |
| L8 | `ShadowStandIns` |
| S3 | `CornersOne` |
| C1 | `FewPixels` |
| C2 | `AllCheap` |

L1 is the switch `Csm4` and S1 and S2 are `Smoother`, which were there before.

**Any other idea needs no new build either.** Name it and list its settings, and it runs the same way:

```
-SpeedCompare=Try "-SpeedTry=NoBloom:r.BloomQuality=0;Half:r.ScreenPercentage=50|r.BloomQuality=0"
```

**Without a build**, do two runs per test with the same scene and seed. "Before" is the same line without the last part:

```
.\WipeoutBuggy.exe -SpeedTest=<scenes> -SpeedTag=<name> -SpeedSeconds=20 -Seed=1 "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100, <settings>"
```

- **Compare** the graphics card's time and the step named in the test, then the slowest 1%.
- **A new kind of shadow makes its shaders on first use**, so run the test twice and keep the second.
- **Take one picture while driving fast.** Everything in the second table of tests can be seen, so it's the owner's choice.

## Tests that should look the same

| # | Settings to add | Scenes | Look at | What it does |
|---|---|---|---|---|
| L1 | `r.Shadow.Virtual.Enable 0, r.Shadow.CSM.MaxCascades 4, r.Shadow.MaxCSMResolution 2048, r.Shadow.RadiusThreshold 0.02` | `crowd_700`, `merged_crowd`, `towers_35` | ShadowDepths, ShadowProjection, drawing thread | The older kind of sun shadow. This is only the starting point for L2 and L3 |
| **L2** | L1 and `r.Shadow.CSMShadowDepthReuse 1, r.Shadow.CSMShadowDepthReuse.Interval 3, r.Shadow.CSMShadowDepthReuse.SeparateDynamic 1, r.Shadow.CSMShadowDepthReuse.DynamicInterval 1, r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask 3` | same | same, and the slowest 1% | **New in the engine, off by default, and nobody here has tried it.** Shadows further than about 40 m are redrawn every third picture, in turns. Closer than that, everything that moves stays fresh in every picture |
| L3 | L1 and `r.Shadow.CSMCaching 1` | same | same | Shadows of things that never move are kept and only shifted along. Run it apart from L2, because the two were not checked together |
| L4 | `r.Shadow.Virtual.ProjectionResolutionScale 0.5` | same | ShadowProjection | Keeps today's shadows, but looks them up at half size and fills in along the edges |
| L5 | `r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 0, r.Shadow.Virtual.ResolutionLodBiasDirectional 0, r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving 0` | same | ShadowDepths | What Fortnite did: no surfers and towers in the coarse far shadows, and a normal shadow size. Ours is set to -1.5, which asks for about 8 times as many shadow pixels as 0 |
| L6 | `r.TSR.AsyncCompute 3` | all | the whole graphics card time, not the TSR step | The smoothing runs beside other work instead of after it |
| L8 | Only as a switch, `ShadowStandIns` | `crowd_700`, `merged_crowd` | ShadowDepths, shadow draw calls, drawing thread | One simple mesh per kind of surfer casts the shadows. Today it's up to 18 for normal surfers: six looks with three levels each. Expect little: only 9 to 38 surfers were close enough to cast a shadow in `crowd_700`, see below |
| L7 | `r.Nanite 0` | `towers_35`, `crowd_700` | BasePass, PrePass, Nanite steps, draw calls | Do we gain from Nanite at all? Its plain replacements still have all their triangles, so if it's even close, plain models with proper far versions will win |

**Surfers hardly cost shadows any more.** Counted in the cloud over 13 moments of `crowd_700`: 9 to 38 drawn surfers were close enough for a shadow, and 199 to 387 further ones cast none, because the lightest model has no shadow. So painted spots under the whole crowd would mostly add something. What's left of the shadow time comes mainly from towers, weapons, the map and what the crowd wears or carries.

## Tests that change the look a little

| # | Settings to add | Scenes | Look at | What it changes |
|---|---|---|---|---|
| S1 | `r.AntiAliasingMethod 2` | all | PostProcessing | The older smoothing (TAA) instead of TSR. **Out: on the PC, it wrecks every see-through weapon cloud** |
| S2 | `r.AntiAliasingMethod 1` | all | PostProcessing, RenderVelocities | The cheapest smoothing (FXAA). **Out for the same reason** |
| S3 | `r.AmbientOcclusionLevels 1` | all | SSAO | Dark corners in one step instead of two |

## What light, shadows and visibility cost the processor

Counted in the cloud on 24 December with `-ShadowReport`, on `perf-all` as of 17:50 UTC. Draw orders are the real ones, after Unreal joined equal ones. They don't need a graphics card. Milliseconds from the cloud do, so there are none in this table.

**There is one sun and one sky light.** Neither moves or is updated while playing, the sky light isn't drawn again, and there are no lamps. So the cost isn't the lights, it's what casts a shadow.

| | 700 surfers | 6 merged weapons | 35 towers |
|---|---:|---:|---:|
| Things that cast a shadow | 1,154 | 370 | 921 |
| with each tower as one mesh (PR 241) | **284** | **189** | **169** |
| Orders only for shadows | 659 | 273 | 256 |
| with PR 241 | **263** | **206** | **109** |
| Orders for depth | 363 | 74 | 472 |
| with PR 241 | **126** | **70** | **184** |
| Orders for color | 537 | 247 | 556 |
| with PR 241 | **313** | **194** | **267** |

These runs had a pretend card without Nanite and with plain cascades, so the PC's shadow counts differ. The proportions are what counts.

- **Four of five casters were tower parts.** Only 106 to 151 of about 900 part groups moved at any time. PR 241 is the fix, and after it nothing else in the list stands out.
- **Leaving out the shadows of tiny tower parts isn't worth it.** Unreal keeps them because it looks at the box around a whole group. Splitting them off saved 21 of 243 shadow orders, but cost 35 color orders, and no time that could be measured. The code was thrown away.
- **Orders for how things move (motion) aren't extra.** Unreal draws moving things and plants in the wind there instead of in the depth step, not on top of it.
- **For kept shadows of still things:** the part groups were all set to Movable, so Unreal counted every one of them as moving. `TowerStaticShadow` in `perf-all` has since changed that.

### What the drawing thread waits for

On the PC, the drawing thread stood still for 3.3 to 3.8 ms while it found out what's visible. It isn't the looking that takes long. Unreal's source shows two waits, one behind the other:

1. **For the last picture's orders to be handed to the card.** Unreal puts a marker behind the questions "is this hidden?" and doesn't start sorting before the marker has gone through.
2. **For the card's answers.** Every question is read with "wait until it's there". One late answer holds up the helper that needs it, and the drawing thread waits for all helpers.

**Whether the questions are worth it depends on the scene.** The PC measured both ways:

| Without asking (`OccNone`) | On the PC |
|---|---|
| 35 towers | About 4 ms faster per picture, 76 to 111 fps, 826 fewer orders. Even the card was 0.32 ms faster. **The 823 questions aren't worth it here** |
| 700 surfers | 1.3 to 2.7 ms faster |
| 6 merged weapons on the coast | **3.2 ms slower** in every repeat, on the Mac about 1 ms slower |

**Since version 11 the card alone is the normal setting,** with the threads kept in step (`r.GTSyncType 1`), see [finding 11](speed-findings.md#findings-of-26-december-2026). The table is from before that and without the third setting. F1 > Engine & picture > "Who skips hidden things" switches back to asking. Only Fast mode still picks by scene (`SmartOcc`): no questions with many towers, questions near big weapons.

**Why merged weapons get slower is still open.** One guess is that more gets drawn behind the big weapons. But in the first run in [speed-map.md](speed-map.md) (`O1_never_ask`), the picture took 2.39 ms longer while the card's own work took 0.67 ms *less*, and there were 22 fewer orders. That looks more like the threads getting out of step: the marker behind the questions also stops the drawing thread from running ahead, and it's gone without them. `r.GTSyncType 1` puts the threads back in step. To measure asking against the card alone in the three scenes:

`-SpeedTest=towers_35+merged_crowd+crowd_700 -SpeedCompare=AskHidden`

The switches `OccNone`, `OccNoneSync`, `OccQueries` and `Occlusion` are gone, because the game now comes with what they did.

**To see that nothing goes missing**, film both next to each other. Watch for things that pop up late behind towers:

`.\Compare-Looks.ps1 -Scenes towers_35 -Looks 'Asking: Ultra, AskHidden=1; Card alone: Ultra'` (in `Game\Tools`, see [compare-looks.md](compare-looks.md))

### Why kept shadows lose the scenery, and the hidden casters

With `r.Shadow.CSMShadowDepthReuse=1`, only cars, surfers and other moving things cast a shadow. No Nanite palm, sign, arch or cliff does. The source says why, and a picture of Salt Rush on the PC shows it:

- **The engine always skips Nanite there.** It draws a cascade's ordinary models first and notes that the cascade was drawn in this picture. The Nanite step comes right after, takes that note as "already up to date" and does nothing. This holds for `SeparateDynamic` 0 and 1, even with an interval of 1.
- **So every number measured with it is too good,** because the scenery's shadows were missing. That includes L2 above.
- **No setting fixes it while the scenery is Nanite.** `r.Nanite 0` does, but then everything is drawn as ordinary models, in the picture too.

**The switch `SceneryCasters`** (F1 > Light & shadows, "Kept shadows: scenery casts through hidden simple models", off at first) gives the scenery hidden copies that aren't Nanite and only cast shadows. The scenery itself then casts none, and is still drawn with Nanite. See `SceneryCasters.h`.

**The water tank gets such copies by itself** whenever shadows are kept, because its lighter paint (`OneTank`) made its pieces Nanite and it had a shadow there before. That's at most 73 pieces with 84,000 triangles, as many as cast before `OneTank`: its Nanite pieces keep every triangle in the model that's drawn without Nanite. The number is from the cloud, counted on the tank's ordinary models, because the Nanite ones aren't in the cloud's content. F1 > Light & shadows, "Kept shadows: the water tank casts through hidden simple models", on at first. It steps aside for the big stand-ins, which give the tank a cylinder, and it follows `OneTank` going on and off. The cars' lighter versions are ordinary models at every distance, so they cast for themselves.

| Map | Pieces | Groups, each one order in a cascade | Triangles, before | Triangles, with the switch |
|---|---|---|---|---|
| Coast | 77 | 58 | 1.46 million | 0.49 million |
| Redwater | 132 | 84 | 1.02 million | 0.36 million |
| Salt Rush | 316 | 78 | 1.77 million | 0.76 million |

- **The ground casts through a light grid,** with a corner every 2.5 to 4 m. It lies a bit under the real ground, so a hill's shadow can end up to about a step too early. A tunnel or overhang that's part of the ground itself counts as solid.
- **Things under 40 cm are left as they are,** so with kept shadows they have none.
- **Checked in the cloud, with ordinary cascades and without Nanite:** with kept shadows and the switch on, Salt Rush's start and one view of Coast look the same as today's shadows there. On Salt Rush, none of the 175 kinds of scenery still casts by itself. Turning it off brings everything back.
- **Not known yet:** what it costs on the PC. Only turn it on together with kept shadows. With today's virtual shadow maps it just adds work.

### Why thin things far away get wide shadows, and `KeptDetail`

On the PC, the shadow of a palm on the hillside after Salt Rush's start gets much wider with kept shadows. Two things in the source can do that:

- **The edge is blurred by dots, not by cm.** One dot of the shadow is about 16 cm wide in the third cascade (61 to 146 m in a race) and about 35 cm in the fourth (up to 320 m). The blur reaches 2 to 3 dots, so a thin leaf grows by about half a metre to a metre on each side.
- **Far cascades use lighter versions of things than the picture does.** `SunShadows.cpp` asks for the version from 2.45 times as far in the third cascade and 3.05 times in the fourth. A palm changes at about 66, 172 and 456 m, so one 70 m away casts the version meant for 172 m. Without the holes in its leaves, its outline stays within a fifth of the full one, so this is probably the smaller part.

`KeptDetail` is off at first, and only does something with kept shadows. F1 > Light & shadows: "Kept shadows: thin things far away".

| Choice | What it does | Cost |
|---|---|---|
| 1 | Edges about half as wide, and the version of each thing that the picture shows | The sharper edge is a step the shader does anyway. The fuller versions add triangles in the far cascades |
| 2 | The same with 3072 instead of 2048 dots | 2.25 times as many dots to fill, and as much more memory |

**Not measured, and no picture yet:** the cloud's software graphics card gives broken colours. In Salt Rush in the cloud, the drawing thread took as long with choice 2 as without (5.5 and 5.6 ms). Every test in `-SpeedCompare` starts by turning all switches off, kept shadows too, so this needs one run per choice:

`-SpeedTest=race_saltrush+crowd_700 -SpeedOn=KeepShadows=1+SceneryCasters=1+KeptDetail=1` (then `=0` and `=2`)

### What no sun shadows at all would bring

Ebrar said on 24 December that details may go when the gain is big. In light and shadows, the biggest gain left is having the sun cast none:

| Measured on the PC | Faster by |
|---|---|
| 700 surfers, all shadows off (`no_shadows`) | 3.05 ms on the card, 10.36 ms per picture, 281 fewer orders |
| The same on top of Fast mode (`fast_no_shadow`) | 1.84 ms on the card, 295 fewer orders |

A game without any shadows looks as if everything floats. So the switch **`SoftSpots`** puts one long soft spot on the ground under each thing, on the side away from the sun: buggy, rivals, surfers up to 110 m away, towers, tank, trees, rocks and houses. All of them together are two draw orders. They only get worked out once for what stands still, and again when a tower comes or goes.

- **What gets lost:** real outlines, shadows on walls and on other things, and the buggy getting darker when it drives into the shadow of a rock. A spot also lies flat, so on steep ground its far end can sink in.
- **Off unless somebody turns it on.** F1 > Light & shadows > "Long soft spots on the ground, no sun shadows", and next to it how dark they are.
- **Not measured yet.** The table is what leaving out the shadows brings. The spots cost a bit of that, the PC has to say how much: `-SpeedTest=crowd_700+merged_crowd+towers_35 -SpeedCompare=SoftSpots`.
- **To look at it moving:** `.\Compare-Looks.ps1 -Scenes race_saltrush,crowd_700 -Looks 'Ultra; Soft spots: Ultra, SoftSpots=1; Fast + spots: Fast, SoftSpots=1'`

### Cascades for Low and Medium without look 1

**Only of use while look 1 is off,** since look 1 brings its own cascades to every quality.

`DefaultScalability.ini` asks for cascades at Low and Medium shadow quality, but both still get the dearer virtual shadow maps, because `DefaultEngine.ini` is stronger. So the numbers for Low and Medium so far are with virtual ones.

**The switch `LowCascades`** (F1 > Light & shadows, "Low and Medium without look 1: cheaper cascaded shadows", off at first) gives them what the file asks for: one cascade of 512 at Low and two of 1024 at Medium, which reach half as far and 70% as far as usual. High and Ultra get the virtual ones back, and Fast mode keeps its own choice. The change comes one picture after the quality changes. Unreal builds the drawing data of everything anew for it, as it does when Fast mode is switched, so that one picture is long.

**Not measured yet,** and nobody has seen it on a screen. On the PC:

```
-SpeedTest=crowd_700+merged_crowd+towers_35 -SpeedCompare=Try "-SpeedTry=LowNow:sg.ShadowQuality=0;LowCascaded:sg.ShadowQuality=0|r.Shadow.Virtual.Enable=0;MediumNow:sg.ShadowQuality=1;MediumCascaded:sg.ShadowQuality=1|r.Shadow.Virtual.Enable=0"
```

Each one is compared with the quality the game has. What the switch saves is the difference between `LowNow` and `LowCascaded`, and the same for Medium. `-SpeedOn=Preset=3` doesn't work together with a comparison, because every comparison first puts all switches back. Don't set `sg.ShadowQuality` with `-ExecCmds` either: Unreal saves it, and every later test then runs at Low.

Look at how sharp the shadows under the car and the surfers are, and at where far shadows end.

## The drawing thread waits for the card

Unreal asks the card which things were hidden and, by default, reads the answer in the very next picture. If the card is behind, the thread stands still. What the engine's source and others say:

- **`r.HZBOcclusion 1` saves the many small orders, but not the wait.** It also reads its answer back from the card and stops until it's there. A developer on [Epic's forum](https://forums.unrealengine.com/t/occlusioncullpipe-stalls-render-thread/2670417) saw several ms of it.
- **`r.NumBufferedOcclusionQueries 2` makes the wait shorter** by using answers that are one picture older. Things that come out from behind a corner can then appear a moment late. On [Epic's forum](https://forums.unrealengine.com/t/inconsistent-sync-wait-related-to-occlusion-culling/2604964) it helped somewhat, and the rest of the wait moved elsewhere.
- **The way out is never asking.** [Battlefield 3 and Killzone 3](https://www.slideshare.net/slideshow/visibility-optimization-for-games/9082635) worked out on the processor what's hidden. Newer engines leave it all to the card, which skips hidden things itself and never reports back. Unreal has that for instanced models, and that's test O1.
- **It may not be the card at all.** While the thread waits for helpers, it can pick up somebody else's long job. In that same forum thread, it was the navigation mesh. O1 tells: with nothing left to ask, any wait that stays comes from there.
- **As long as the card is the slowest part, the wait only moves to another place.** So run O1 to O3 at `r.ScreenPercentage 50` as well. Only there can a shorter drawing thread turn into more fps.

| # | Settings to add | Scenes | Look at | What it does |
|---|---|---|---|---|
| **O1** | `r.AllowOcclusionQueries 0, r.InstanceCulling.OcclusionCull 1` | `towers_35`, `crowd_700` | drawing thread, waiting, draw calls, triangles | Never asks. The card skips hidden instanced models by itself |
| O2 | `r.NumBufferedOcclusionQueries 3` | same | waiting, and things that appear late | Uses answers that are two pictures older. Compare with the 2 you're running |
| O3 | `r.Visibility.TaskSchedule 0` | same | waiting | The drawing thread sorts out what's visible itself, instead of waiting for helpers |

## What gets redrawn in every picture: the towers

**Counted in the cloud on 25 December, with joined towers and the tuned shadow size.** Unreal keeps the shadow of what stands still and draws the rest again in every picture. Nearly all of that rest is towers. Surfers, weapons, plants and the tank together are 2,000 to 11,000 triangles, and in `towers_35` another 47,000 come from 36 gulls.

| Shadow triangles in every picture | `merged_crowd` | `crowd_700` | `towers_35` |
|---|---:|---:|---:|
| Before the lighter towers (PR 319) | 336,000 | 1,816,000 | 899,000 |
| Today, with the lighter towers | 265,000 | 1,323,000 | 293,000 |
| Far shadows stand still (`TowerFarShadows`) | 265,000 | 649,000 | 78,000 |
| Shadow of at least the third version (`TowerShadowVersion`) | 146,000 | 1,052,000 | 293,000 |
| **Both** | **147,000** | **378,000** | **78,000** |

- **Why towers:** a joined tower is one mesh of up to 90,000 triangles. A single turning wheel on it has all of them drawn again, once for every ring of the shadow map that the tower and its shadow reach, up to six. Unreal then counts it as moving for another 100 pictures. In `merged_crowd`, nearly all of it is a single water cannon.
- **Twins aren't the reason.** Unreal keeps a shadow only for a whole group. But giving each tower a group of its own saved just 1 to 6%, because nearly every tower has something that turns.
- **Fewer updates a second save nothing here.** Because of those 100 pictures, a shadow that's updated 30 or 60 times a second (`TowerShadowRate`) is still drawn in every picture. Only a tower that isn't updated for that long gets its shadow kept.
- **Far shadows stand still:** the switch is new and off at first, F1 > What costs speed > Towers, "One-mesh towers: shadows far away", from 65 or 120 m on. The shadow is drawn again when the tower is upgraded, changes its version, walks or comes closer. Look at a cannon far away that has turned: its shadow may still point the old way.
- **What the PC says:** in `merged_crowd`, shadows took 1.28 ms before the lighter towers. Drawing the triangles was only 0.35 ms of that, 0.28 of it for ordinary models such as towers. The lookup per pixel took 0.36, marking pages 0.21, and page work and culling the rest. So lighter shadows can save about 0.1 ms there. In `crowd_700` it's five times as many triangles, so there should be more to win, but that isn't measured yet.

One line for the PC, every choice against today, off, on, on, off within the same run. Blocks of 5 seconds, because Unreal needs up to a second before it keeps a shadow:

```
.\WipeoutBuggy.exe -SpeedTest=merged_crowd+crowd_700+towers_35 -SpeedTag=towershadows -SpeedCompare=TowerFarShadows+TowerShadowVersion -SpeedCompareSeconds=5 "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100"
```

**To count again,** in the editor build and without a graphics card: `-SpeedTest=<scene> -ShadowPages`. It writes two tables to `Saved/SpeedTests`: `<tag>-pages.csv` with everything that's drawn again, by model and reason, and `<tag>-resting.csv` with the casters whose shadow is kept. Triangles count once for every ring, worked out from size and distance, so they are an estimate.

## More picture steps

| # | Settings to add | Scenes | Look at | What it changes |
|---|---|---|---|---|
| P1 | `r.VRS.EnableSoftware 0, r.VRS.ContrastAdaptiveShading 0, r.Nanite.SoftwareVRS 0` | all | ContrastAdaptiveShading, BasePass | Nothing to see. The speed map shows 2.31 ms for this step in one recording. If that's true, it costs more than it can save. **Measured on the coast: 0.17 ms slower, so leave it on** |
| P2 | `r.SeparateTranslucencyScreenPercentage 50` | `merged_crowd` | Translucency | See-through effects at half size. Spray and smoke get softer |
| P3 | `r.BloomQuality 2`, then `r.BloomQuality 0` | all | PostProcessing | Glow a little coarser, then none |
| P4 | `r.Water.SingleLayer.Reflection 2` | `coast_wave`, `towers_35` | SingleLayerWater | Water mirrors only the sky, no houses or towers |
| P5 | `r.Water.SingleLayer.Reflection.DownsampleFactor 2, r.Water.SingleLayer.RefractionDownsampleFactor 2` | same | SingleLayerWater | Mirror and see-through part of the water at half size |
| P6 | `r.TranslucencyLightingVolume.Dim 24, r.TranslucencyLightingVolume.Blur 0` | `merged_crowd` | the whole graphics card time | Light on see-through effects a little coarser |
| P7 | `r.ReflectionEnvironment 0` | all | ReflectionEnvironment | Shiny things lose the sky's gleam |
| P8 | `r.Tonemapper.Quality 2` | all | PostProcessing | Skips film grain, keeps the dark edges |
| P9 | `r.Streaming.FramesForFullUpdate 30` | all | game thread, slowest 1% | Nothing to see. Unreal checks which textures it needs over 30 pictures instead of 5. Meanwhile it's a switch in `perf-all` |
| P10 | F1 `AoBeside` (`r.AmbientOcclusion.Method 1, r.AmbientOcclusion.Compute 3, r.GTAO.Downsample 1`) | all | the whole picture time, dark corners in a film | Unreal's newer dark corners (GTAO), worked out on the card's second queue while it draws other things. Today's two steps take 0.51 to 0.64 ms of the main queue. The corners look a little different, so film them next to each other. Not measured yet |

**TSR with 32-bit numbers is out.** On the PC, the smoothing went from 1.47 to 1.89 ms (`towers_35`) and from 1.51 to 1.96 ms (`crowd_700`). The switches for it are gone.

**The pass that records movement (0.47 ms) stays.** Moving things also draw their depth there, so leaving some out only moves that work to another pass, and TSR would smear them.

### Recording movement in the main step: probably no gain

`r.VelocityOutputPass=1` looks as if it saved the whole 0.34 to 0.57 ms. From Unreal's source, it mostly moves the work. It isn't measured.

- **The orders stay.** Nanite makes Unreal draw the depth of everything first. Today, moving things do that in the movement pass. With the setting, the same things go into the depth pass instead. For the same reason, `r.EarlyZPass=1` changes nothing here.
- **The corners stay.** The old position of every moving corner is worked out in the main step instead.
- **Every picture point writes more.** The main step gets one more target of 64 bits, also for things that stand still. At 1920×1080, that's up to 17 MB per picture. Nanite writes it too.
- **What's really saved** is the small pixel program of the movement pass, and that simple things can use an even simpler depth program.
- **It doesn't go with `AoBeside`.** Those dark corners are worked out before the main step and need the movement by then. They would get none.
- It needs a recook, because nearly every paint's program changes. It can't be a switch.

`r.VelocityOutputPass=2` is worse: moving things then get drawn once more.

### One long translation: nine settings the game doesn't need

Unreal builds support for many features into every paint's program, whether a game uses them or not. Taking one out means translating all paints again, which can take an hour or more on the PC. So these nine go in together, in `Game/Config/DefaultEngine.ini` under `[/Script/Engine.RendererSettings]`. **Nothing should look different.**

| Line | What goes | Why the picture stays the same |
| --- | --- | --- |
| `r.DBuffer=False` | Three texture reads per point for decals (stickers projected onto surfaces) in the main step | The PC searched all 17,163 content files: no decal |
| `r.Water.SingleLayer.ShadersSupportDistanceFieldShadow=0` | An extra full-size target (`SLW.SeparatedMainDirLight`) that water writes its sunlight into, only to add it back later | It only exists for distance field shadows, which are off. The same sunlight then goes straight into the picture |
| `r.SupportSkyAtmosphere=False`, `r.SupportSkyAtmosphereAffectsHeightFog=False` | Unreal's own sky in the fog and in see-through paints | No map has that sky. Without it, both ways work out the same fog and the same glow around the sun |
| `r.SupportLocalFogVolumes=False` | Small fog clouds placed by hand | None in the game |
| `r.SupportAmbientLightingVolumes=False` | Boxes that tint the sky's light, checked in the sky light step | None in the game |
| `r.Lumen.Supported=0` | Unreal's bounce light in see-through paints, and all its own programs | It's off in every quality level |
| `r.MegaLights.Supported=0` | Unreal's many-lights feature, the same way | It's never turned on |
| `r.VirtualTextures=False` | A list of needed texture tiles that's cleared, filled and read back every picture | All 1,377 textures on the PC that name the setting say no |

- **Nobody has measured the gain.** Each one is probably small. A guess for the decals alone is up to 0.1 ms. Turning a feature off shouldn't cost anything.
- **Tried in the cloud:** `merged_crowd`, `towers_35`, `crowd_700` and `map_redwater` run through, with no new warnings or errors. That was Vulkan with a pretend graphics card, so it says nothing about the look or the card's time in Direct3D.
- **Searched on the PC:** no content file mentions `SkyAtmosphere`, `VolumetricCloud`, `LocalFogVolume`, `AmbientLightingVolume` or `AtmosphereLight`.
- **Compare:** the same scenes with the old and the new build, `-SpeedTest=merged_crowd+towers_35+crowd_700+coast_wave`, plus a picture pair of water in the sun and one of the fog towards the sun. Also compare the size of the packaged game and the time of its first start, because Lumen, MegaLights and the others no longer bring their programs along.
- **Trap:** Unreal doesn't notice a change to the water, Lumen or MegaLights line and keeps the old programs. The other lines make it translate everything. To change one of those three on its own later, change one of the others too, or clear the paint programs from the cache.
- **If decals, Unreal's own sky, placed fog or virtual textures ever come,** their line has to go again.

**The water's depth pass stays** (`r.Water.SingleLayer.DepthPrepass=1`). On the PC, leaving it out saved 0.22 ms for the pass itself, but smoothing (TSR) got 0.22 to 0.36 ms slower. From Unreal's source:

- **The waves would lose their movement.** `M_Sea` moves its corners, and only that pass records it. Without it, TSR takes the waves for still, throws away more of its earlier pictures and does more repair work. That probably explains the extra time. It can also smear waves, and something moving under water leaves its own movement on the surface.
- **Shadows on water could go wrong.** The pass also tells the virtual shadow maps where the water's surface is. Without it, they only prepare shadows for the ground below.
- `VelocityOutputPass=2` would record the waves in the water's main step instead, but that costs time there and doesn't bring the shadows back.

### Next to try: thin things and dark corners

Both work in today's build, without a new one:

`-SpeedCompare=Try "-SpeedTry=TsrThin:r.TSR.History.UpdateQuality=1|r.TSR.ShadingRejection.Flickering=0|r.TSR.RejectionAntiAliasingQuality=0|r.TSR.ReprojectionField=0|r.TSR.Resurrection=0|r.TSR.ThinGeometryDetection=1;TsrSteady:r.TSR.History.UpdateQuality=1|r.TSR.RejectionAntiAliasingQuality=0|r.TSR.ReprojectionField=0|r.TSR.Resurrection=0;CornersWide:r.AmbientOcclusionLevels=1|r.AmbientOcclusionRadiusScale=1.4"`

- **`TsrThin`** is `TsrLean` plus Unreal's own search for thin things. `Flickering` can't be limited to them: it's one pass over the whole picture. The search is separate and works without it, but it adds up to four passes of its own, so it may eat much of the gain. Leave its range at 3. Range 0 only covers leaves with Unreal's leaf shading, which none of our paints use.
- **`TsrSteady`** is `TsrLean` with `Flickering` left on. From the numbers of both, it should keep about 0.1 to 0.4 ms of the gain.
- **`CornersWide`** makes the one step of dark corners reach 42 cm instead of 30. Today, a 30 cm step makes up 40 % and a 51 cm step 60 %, so 42 cm is the average.
- **GTAO (`AoBeside`) is further from today's look:** it reaches 2 m and works out its angles in another way.
- **One step on the second queue isn't the same picture either:** there, Unreal guesses the surface's direction from the depth, so small bumps from the paint get no dark corners.

The three ways left to save time on the dark corners and on the questions "is this hidden?":

`-SpeedTest=merged_crowd+towers_35+crowd_700 -SpeedOn=AskHidden=1 -SpeedCompare=AoBeside+Hzb -SpeedCompareSeconds=5`

### `Hzb` won. Do things pop up late with it?

On the PC (quiet, 25 December), `Hzb` took 0.3 to 0.5 ms off the card in all three scenes. The card alone without `r.GTSyncType 1` is out: the drawing thread runs ahead and then stops for up to 119 ms. Since version 11 the card decides alone with it, and `Hzb` only counts while asking.

**There's no second look for normal things.** Only Nanite tests again in the same picture. Everything else uses the answer from an earlier picture. But from the source, `Hzb` should pop less than what we have today, not more:

- **Its answers are one picture old.** Ours are two pictures old, because `r.NumBufferedOcclusionQueries` is 2.
- **The edge of the picture is safe.** Something that wasn't in the last picture has no answer, and without an answer Unreal draws it. The same goes for a camera cut or a jump.
- **It tests more coarsely** and draws in doubt.

What's left is something coming out from behind something else: it can be missing for one picture. At 120 fps and 40 m/s, the car moves 33 cm in that time.

**If you still see it, switch on `HideRoom`** (`r.ExpandAllOcclusionTestedBBoxesAmount`, F1 > Engine & picture > "Room around things when testing if they're hidden"). It tests everything as if it were 40 or 80 cm bigger on each side, so it counts as visible a little earlier. It costs whatever is drawn too early, and nobody has measured that yet. It's off at first. With `Hzb` on in both:

`-SpeedTest=towers_35+crowd_700 -SpeedOn=Hzb=2+HideRoom=1` (then `-SpeedOn=Hzb=2`)

`Hzb` choices 2 and 3 were the same thing on Windows, so only one is left.

## Three runs that show how far this road goes

| # | Settings to add | Scenes | Why |
|---|---|---|---|
| **C0** | `r.ShadowQuality 0` | all, on `next` | No shadows at all. No shadow test can ever save more than this, so run it first. With a build of `next`, that is the switch `Shadows` |
| C1 | `r.ScreenPercentage 25` (in place of 100) | all | Hardly any pixels are left, so this is the speed that no pixel saving can ever beat. If it isn't far above 300, the rest has to come from fewer objects, triangles and calculation |
| C2 | L2, S1 and `r.HZBOcclusion 1, r.AmbientOcclusionLevels 0, r.BloomQuality 0, r.Shadow.CSM.MaxCascades 2` | all | Everything cheap at once. The distance between this and "before" is all that light, shadows and picture steps can give |

