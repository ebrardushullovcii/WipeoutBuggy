#pragma once

#include "CoreMinimal.h"

/**
 * Optional phone visual-quality upgrades ("spend-it") — all OFF by default so 0.82 stays untouched
 * until each piece or preset is reviewed in screenshots and measured in watts on the Mac.
 *
 * Every switch works live on F1 > "Phone quality spend" and via -SpeedOn=PhoneSpend... / -SpeedCompare=PhoneSpend:
 *   PhoneSpendPack       0 Off | 1 Balanced+ (~0 W net vs 0.82) | 2 Best+ (~0.15 W) | 3 Best+ with SMAA (~0.20 W)
 *   PhoneSpendAniso      0 Off | 1 8x anisotropy (crisp roads, sand and piers at grazing angles)
 *   PhoneSpendEdges      0 Off | 1 FXAA Q4 + Upscale Q3 | 2 SMAA Medium | 3 SMAA High
 *   PhoneSpendShadows    0 Off | 1 Tighter 2-cascade Exp 3.0 (0 mW) | 2 3 cascades + RadiusThreshold 0.02 (~0.06 W)
 *   PhoneSpendBloom      0 Off | 1 Smooth Q3 (half-res) | 2 Full PC Q5
 *   PhoneSpendCrowdLod   0 Off | 1 Surfer LOD 0.90 | 2 Surfer LOD 1.00 (PC)
 *   PhoneSpendEffects    0 Off | 1 Full PC emitters (1.0) + 480 puffs
 *   PhoneSpendCrowdCap   0 Off | 1 500 surfers | 2 600 surfers (PC)
 *   PhoneSpendScreenPop  0 Off (94%/95%) | 1 Brighter (98%/98%) | 2 Full PC (100%/100%)
 */
struct FPhoneSpend
{
	static int32 Pack();
	static void SetPack(int32 Mode);

	static int32 Aniso();
	static void SetAniso(int32 Mode);

	static int32 EdgeMode();
	static void SetEdgeMode(int32 Mode);

	static int32 ShadowMode();
	static void SetShadowMode(int32 Mode);

	static int32 BloomMode();
	static void SetBloomMode(int32 Mode);

	static float CrowdLod();
	static int32 CrowdLodMode();
	static void SetCrowdLodMode(int32 Mode);

	static bool FullEffects();
	static void SetFullEffects(bool bOn);

	static int32 CrowdCap();
	static int32 CrowdCapMode();
	static void SetCrowdCapMode(int32 Mode);

	static int32 ScreenPop();
	static void SetScreenPop(int32 Mode);

	/** Applies all active PhoneSpend settings immediately (CVars, FPhonePicture, PhoneWhite/Blue). */
	static void Apply();
	/** Optional startup preset via -PhoneSpend=Balanced|Best|BestSMAA|0|1|2|3. */
	static void ApplyFromCommandLine();
};
