# Faster light, shadows and picture steps: tests ready to run

**A suggestion from an agent in the cloud, 24 December 2026. Nothing here is decided, and nothing here is measured on the PC yet.** The cloud has no graphics card, so every saving below is a guess until the PC has run its line. All settings were checked against the source of Unreal 5.9: they exist and can be changed while the game runs.

## How to run them

Two runs per test, with the same scene and seed. Only the settings differ, nothing needs a compile.

```
.\WipeoutBuggy.exe -SpeedTest=<scenes> -SpeedTag=<name> -SpeedSeconds=20 -Seed=1 "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100, <settings>"
```

- **"Before" is the same line without the last part.** Run it at the start and at the end of a batch, so a warm or busy computer shows up.
- **Compare** the graphics card's time and the step named in the test, then the slowest 1%.
- **A new kind of shadow makes its shaders on first use**, so drop the first seconds or run the test twice and keep the second.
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
| L7 | `r.Nanite 0` | `towers_35`, `crowd_700` | BasePass, PrePass, Nanite steps, draw calls | Do we gain from Nanite at all? Its plain replacements still have all their triangles, so if it's even close, plain models with proper far versions will win |

## Tests that change the look a little

| # | Settings to add | Scenes | Look at | What it changes |
|---|---|---|---|---|
| S1 | `r.AntiAliasingMethod 2` | all | PostProcessing | The older smoothing (TAA) instead of TSR. Slightly softer when driving fast |
| S2 | `r.AntiAliasingMethod 1` | all | PostProcessing, RenderVelocities | The cheapest smoothing (FXAA). Thin edges flicker more |
| S3 | `r.AmbientOcclusionLevels 1` | all | SSAO | Dark corners in one step instead of two |

## Two runs that show how far this road goes

| # | Settings to add | Scenes | Why |
|---|---|---|---|
| C1 | `r.ScreenPercentage 25` (in place of 100) | all | Hardly any pixels are left, so this is the speed that no pixel saving can ever beat. If it isn't far above 300, the rest has to come from fewer objects, triangles and calculation |
| C2 | L2, S1 and `r.HZBOcclusion 1, r.AmbientOcclusionLevels 0, r.BloomQuality 0, r.Shadow.CSM.MaxCascades 2` | all | Everything cheap at once. The distance between this and "before" is all that light, shadows and picture steps can give |

