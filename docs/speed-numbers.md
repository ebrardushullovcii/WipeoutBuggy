# Where the time goes, in numbers

The finished Development game (`next` at 78a7b881, 24 December 2026) on a Ryzen 5 5500, RTX 4060 8 GB, 16 GB, 1920 x 1080, everything on the highest, drawn at 100% inside.

| Scene | FPS | Slowest 1% | Calculation | Drawing thread | Graphics card | FPS drawn at 75% inside |
|---|---:|---:|---:|---:|---:|---:|
| 700 surfers, 45 towers | 82 to 86 | 56 to 61 | 8.7 ms | 12.1 ms | 11.6 ms | 101 |
| 400 surfers, 45 towers | 82 to 87 | 44 to 58 | 8.5 ms | 12.2 ms | 11.4 ms | 102 |
| Six merged weapons, 450 surfers, 8 towers | 46 to 48 | 30 to 33 | 7.6 ms | 21.8 ms | 21.4 ms | 80 |
| Redwater's fullest wave, 400 surfers, 12 towers | 91 to 100 | 43 to 88 | 6.1 ms | 10.5 ms | 10.1 ms | 114 |
| **The goal** | | **144** | **6.9 ms** | **6.9 ms** | **6.9 ms** | |

The drawing thread often only waits for the card, so its number can't be smaller than the card's.

**The tables below come from a recording, and recording slows the game down** (58 and 52 fps). They show what's expensive compared with the rest, not real frame times. Made with `Unreal Insights` from the packed game, 15 seconds per scene.

## 700 surfers, 45 towers (`crowd_700`)

**Graphics card** (each line includes the ones inside it, the level says how deep it sits)

| Step | Level | ms per picture |
|---|---:|---:|
| SceneRender | 1 | 15.10 |
| RenderGraphExecute | 2 | 13.71 |
| Scene | 3 | 12.29 |
| PostProcessing | 4 | 2.77 |
| ShadowDepths | 4 | 2.65 |
| TemporalSuperResolution(sg.AntiAliasingQuality=%d%s) %dx%d -> %dx%d | 5 | 2.49 |
| RenderVirtualShadowMaps | 5 | 2.20 |
| ParallelDraw | 5 | 1.58 |
| RenderDeferredLighting | 4 | 1.57 |
| BasePass | 4 | 1.55 |
| Batched | 6 | 1.48 |
| Nanite::DrawGeometry | 5 | 1.18 |
| Lights | 5 | 1.13 |
| DirectLighting | 6 | 1.13 |
| UnbatchedLights | 7 | 1.13 |
| %s | 8 | 1.13 |
| ShadowProjectionOnOpaque | 9 | 0.96 |
| NaniteBasePass | 4 | 0.64 |
| LightCompositionTasks_PreLighting | 4 | 0.60 |
| ScreenSpace | 5 | 0.60 |
| RenderVelocities(%s) | 4 | 0.59 |
| Nanite::VisBuffer | 4 | 0.58 |
| FVirtualShadowMapArray::BuildPageAllocation | 5 | 0.42 |
| InitializePhysicalPages | 6 | 0.36 |
| Rasterize | 7 | 0.35 |
| MainPass | 6 | 0.35 |
| Nanite::BasePass | 6 | 0.34 |
| PrePass %s %s | 4 | 0.32 |
| Nanite::EmitDepthTargets | 5 | 0.29 |
| DiffuseIndirectAndAO | 5 | 0.26 |
| HZB | 4 | 0.22 |
| ReflectionIndirect | 6 | 0.22 |
| ReflectionEnvironment | 7 | 0.22 |

**Drawing thread** (own time, without the parts inside)

| Part | own ms | with everything inside | calls per picture |
|---|---:|---:|---:|
| WaitForTasks | 4.64 | 4.64 | 3 |
| FTaskBase::WaitImpl_StateChangeEvent_WaitFor | 1.58 | 1.58 | 8 |
| FRDGBuilder::AllocateTransientResources | 0.37 | 0.40 | 2 |
| FPrimitiveSceneInfo_AddToScene_UpdateBounds | 0.33 | 0.33 | 1 |
| FRDGBuilder::CollectResources | 0.27 | 0.73 | 2 |
| FScene_VirtualShadowCacheUpdate | 0.27 | 0.34 | 2 |
| RHICmdList_Submit | 0.21 | 0.24 | 35 |
| FPrimitiveSceneInfo_AddToScene_AddToPrimitiveOctree | 0.19 | 0.19 | 1 |
| FWaitingQueue_Unpark_SignalWaitingThread | 0.18 | 0.18 | 43 |
| FDeferredShadingSceneRenderer_Render | 0.12 | 9.56 | 1 |
| FDeferredShadingSceneRenderer_InitViews | 0.11 | 1.66 | 1 |
| FScene_SwapPrimitiveSceneInfos | 0.10 | 0.10 | 2 |
| AddSlateDrawElements | 0.10 | 0.10 | 1 |
| FShadowSceneRenderer_DispatchVirtualShadowMapViewAndCullingSetup | 0.10 | 0.10 | 1 |
| FVirtualShadowMapArray_BeginMarkPages | 0.09 | 0.11 | 1 |
| SceneCulling_Update_FinalizeAndClear | 0.08 | 0.50 | 1 |
| FVirtualShadowMapArray_BuildPageAllocation | 0.06 | 0.08 | 1 |
| FDeferredShadingSceneRenderer_InitViewsAfterPrepass | 0.06 | 0.09 | 1 |
| UpdateUniformBuffers | 0.05 | 0.06 | 1 |
| PassCulling | 0.05 | 0.05 | 2 |
| FScene_UpdateAllPrimitiveSceneInfos | 0.04 | 3.55 | 1 |
| LaunchVisibilityTasks | 0.03 | 0.16 | 1 |

**Game thread** (own time, without the parts inside)

| Part | own ms | with everything inside | calls per picture |
|---|---:|---:|---:|
| WB_ARoundGame_Tick | 2.75 | 8.62 | 1 |
| StaticMeshComponent | 1.65 | 1.94 | 2391 |
| WB_ACrowd_Advance | 1.49 | 1.49 | 1 |
| GameThreadWaitForTask | 0.98 | 0.98 | 0.4 |
| WB_ACrowd_Draw | 0.84 | 0.84 | 1 |
| WB_AArsenal_Draw | 0.77 | 0.86 | 1 |
| WB_Waters_Tornadoes_Drops | 0.46 | 0.47 | 1 |
| BuggyPawn | 0.45 | 0.61 | 3 |
| WB_SRoundScreens_OnPaint | 0.43 | 0.44 | 1 |
| ProcessUntilTasksComplete | 0.39 | 10.50 | 7 |
| WB_AArsenal_Advance | 0.38 | 0.42 | 1 |
| DeferredRenderUpdates | 0.29 | 1.35 | 271 |
| FStreamingTextureLevelContext::GetStreamingRenderAssetInfoWithNULLRemoval | 0.26 | 0.26 | 80 |
| ParallelFor.Wait | 0.26 | 0.26 | 0.8 |
| FViewport_Draw | 0.25 | 2.29 | 1 |
| UWorld_Tick | 0.25 | 11.00 | 1 |
| kip | 0.18 | 0.18 | 0.2 |
| UWorld_SendAllEndOfFrameUpdates | 0.16 | 1.81 | 1 |
| BeginRenderingViewFamily | 0.15 | 1.98 | 1 |
| FDynamicRenderAssetInstanceManager::IncrementalUpdate | 0.15 | 0.41 | 0.9 |
| WB_ABuggyPawn_Tick | 0.14 | 0.16 | 1 |
| WB_AFxStrips_Tick | 0.13 | 0.13 | 1 |

## Six merged weapons, 450 surfers, 8 towers (`merged_crowd`)

**Graphics card** (each line includes the ones inside it, the level says how deep it sits)

| Step | Level | ms per picture |
|---|---:|---:|
| SceneRender | 1 | 19.45 |
| RenderGraphExecute | 2 | 19.18 |
| Scene | 3 | 18.72 |
| ShadowDepths | 4 | 9.05 |
| RenderVirtualShadowMaps | 5 | 8.56 |
| Batched | 6 | 8.28 |
| PostProcessing | 4 | 2.95 |
| TemporalSuperResolution(sg.AntiAliasingQuality=%d%s) %dx%d -> %dx%d | 5 | 2.64 |
| ParallelDraw | 6 | 2.34 |
| BasePass | 4 | 1.48 |
| RenderDeferredLighting | 4 | 1.42 |
| Lights | 5 | 0.91 |
| DirectLighting | 6 | 0.91 |
| UnbatchedLights | 7 | 0.91 |
| %s | 8 | 0.91 |
| ShadowProjectionOnOpaque | 9 | 0.74 |
| PrePass %s %s | 4 | 0.70 |
| Nanite::DrawGeometry | 5 | 0.70 |
| NaniteBasePass | 4 | 0.66 |
| LightCompositionTasks_PreLighting | 4 | 0.62 |
| ScreenSpace | 5 | 0.62 |
| Nanite::VisBuffer | 4 | 0.50 |
| FVirtualShadowMapArray::BuildPageAllocation | 5 | 0.45 |
| InitializePhysicalPages | 6 | 0.40 |
| SingleLayerWater | 4 | 0.37 |
| RenderVelocities(%s) | 4 | 0.37 |
| Nanite::BasePass | 6 | 0.36 |
| MainPass | 6 | 0.36 |
| Rasterize | 7 | 0.35 |
| DiffuseIndirectAndAO | 5 | 0.31 |
| Nanite::EmitDepthTargets | 5 | 0.30 |
| SingleLayerWaterDepthPrepass | 4 | 0.26 |
| SLW::Draw | 5 | 0.23 |

**Drawing thread** (own time, without the parts inside)

| Part | own ms | with everything inside | calls per picture |
|---|---:|---:|---:|
| WaitForTasks | 12.28 | 12.28 | 1 |
| FTaskBase::WaitImpl_StateChangeEvent_WaitFor | 0.35 | 0.35 | 7 |
| FRDGBuilder::AllocateTransientResources | 0.32 | 0.32 | 2 |
| FRDGBuilder::CollectResources | 0.22 | 0.58 | 2 |
| RHICmdList_Submit | 0.18 | 0.21 | 35 |
| FWaitingQueue_Unpark_SignalWaitingThread | 0.16 | 0.16 | 38 |
| FDeferredShadingSceneRenderer_Render | 0.10 | 17.30 | 1 |
| FDeferredShadingSceneRenderer_InitViews | 0.10 | 12.41 | 1 |
| FScene_SwapPrimitiveSceneInfos | 0.10 | 0.10 | 2 |
| SceneCulling_Update_FinalizeAndClear | 0.09 | 0.11 | 1 |
| FScene_VirtualShadowCacheUpdate | 0.08 | 0.13 | 2 |
| FVirtualShadowMapArray_BeginMarkPages | 0.07 | 0.09 | 1 |
| FPrimitiveSceneInfo_AddToScene_UpdateBounds | 0.07 | 0.07 | 1 |
| FShadowSceneRenderer_DispatchVirtualShadowMapViewAndCullingSetup | 0.07 | 0.07 | 1 |
| AddSlateDrawElements | 0.06 | 0.06 | 1 |
| FVirtualShadowMapArray_BuildPageAllocation | 0.05 | 0.06 | 1 |
| FPrimitiveSceneInfo_AddToScene_AddToPrimitiveOctree | 0.03 | 0.03 | 1 |
| FScene_UpdateAllPrimitiveSceneInfos | 0.03 | 1.72 | 1 |
| FSkinningSceneExtension_FRenderer_UpdateViewData | 0.03 | 0.13 | 1 |
| LaunchVisibilityTasks | 0.03 | 0.05 | 1 |
| FRDGBuilder::ExecutePasses | 0.03 | 0.21 | 2 |
| PassCulling | 0.03 | 0.03 | 2 |

**Game thread** (own time, without the parts inside)

| Part | own ms | with everything inside | calls per picture |
|---|---:|---:|---:|
| GameThreadWaitForTask | 12.10 | 12.10 | 1.0 |
| WB_ACrowd_Advance | 0.86 | 0.86 | 1 |
| WB_AArsenal_Draw | 0.70 | 0.74 | 1 |
| WB_AArsenal_Advance | 0.54 | 0.55 | 1 |
| WB_ARoundGame_Tick | 0.53 | 3.56 | 1 |
| WB_ACrowd_Draw | 0.46 | 0.46 | 1 |
| WB_ASea_Tick | 0.34 | 0.34 | 1 |
| ProcessUntilTasksComplete | 0.28 | 5.19 | 7 |
| StaticMeshComponent | 0.27 | 0.31 | 465 |
| BuggyPawn | 0.21 | 0.31 | 3 |
| UWorld_Tick | 0.19 | 5.48 | 1 |
| WB_SRoundScreens_OnPaint | 0.17 | 0.17 | 1 |
| ParallelFor.Wait | 0.15 | 0.15 | 0.9 |
| FStreamingTextureLevelContext::GetStreamingRenderAssetInfoWithNULLRemoval | 0.13 | 0.13 | 77 |
| Tick_Core | 0.10 | 0.12 | 1 |
| FViewport_Draw | 0.10 | 0.86 | 1 |
| WB_ABuggyPawn_Tick | 0.09 | 0.10 | 1 |
| WB_AFxStrips_Tick | 0.09 | 0.09 | 1 |
| SpeedTest | 0.08 | 0.08 | 1 |
| Sphere | 0.07 | 0.12 | 6 |
| FDynamicRenderAssetInstanceManager::IncrementalUpdate | 0.07 | 0.20 | 0.9 |
| UInstancedStaticMeshComponent::CalcBoundsImpl | 0.06 | 0.06 | 11 |

