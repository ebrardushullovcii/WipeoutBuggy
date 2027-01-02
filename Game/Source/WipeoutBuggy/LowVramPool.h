#pragma once

#include "CoreMinimal.h"

/**
 * Caps the texture streaming pool on PC graphics cards with little video memory (<= 4 GB discrete)
 * and laptops with shared memory (integrated GPUs / unified memory), so textures stay inside card
 * memory instead of spilling over PCIe and stuttering.
 *
 * Cards with 6 GB or more of dedicated video memory are left completely untouched.
 * Controlled live from F1 > "Loading & memory", SpeedSwitch "LowVramCap", or -LowVramCap=<0..4>.
 */
class FLowVramPool
{
public:
	enum class EMode : uint8
	{
		Auto = 0,
		Off = 1,
		Pretend4GB = 2,
		PretendShared8GB = 3,
		PretendShared16GB = 4,
	};

	struct FCardMemory
	{
		int32 DedicatedMB = 0;
		int32 SharedMB = 0;
		int32 SystemRamMB = 0;
	};

	struct FPolicy
	{
		bool bCap = false;
		int32 PoolMB = 0;
		int32 MipBias = 0;
		bool bAmortize = false;
		const TCHAR* Reason = TEXT("Enough card memory");
	};

	/** Pure decision rule for a given card memory report and mode. Never caps >= 6 GB discrete cards. */
	static FPolicy ComputePolicy(const FCardMemory& InMem, EMode InMode, int32 InOverridePoolMB = 0);

	/** Card memory reported by the active RHI and OS at startup. */
	static FCardMemory Detected();

	/** Active policy currently applied (or inactive on 6 GB+ cards / iOS / Off). */
	static FPolicy ActivePolicy();

	static EMode Mode();
	static void SetMode(EMode NewMode);

	/** Optional live pool size override in MB when capped (0 = automatic from card memory). */
	static int32 OverridePoolMB();
	static void SetOverridePoolMB(int32 NewPoolMB);

	/** Human-readable summary for the F1 menu (detected memory + active cap). */
	static FString StatusText();

	/** Re-applies the cap (safe to call after quality preset changes, Fast mode toggles, or map loads). */
	static void Refresh();
};
