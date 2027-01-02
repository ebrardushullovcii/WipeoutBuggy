#include "LowVramPool.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "RHI.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectGlobals.h"

namespace LowVramPoolLocal
{
	// 6 GB discrete cards typically report ~5,800–6,144 MB after OS/driver carve-outs; 4 GB cards report <= 4,096 MB.
	constexpr int32 DiscreteNoCapThresholdMB = 5400;
	constexpr int32 SmallDiscreteThresholdMB = 3400;
	constexpr int32 SharedGpuDedicatedCeilingMB = 1536;
	constexpr int32 SharedLaptopSmallRamThresholdMB = 11000;

	static FLowVramPool::FCardMemory RealMem;
	static bool bDetected = false;
	static FLowVramPool::EMode ActiveMode = FLowVramPool::EMode::Auto;
	static int32 PoolOverrideMB = 0;

	static int32 BytesToMB(int64 Bytes)
	{
		return Bytes > 0 ? int32(FMath::Min<int64>(Bytes / (1024 * 1024), MAX_int32)) : 0;
	}

	static void DetectOnce()
	{
		if (bDetected) return;
#if !PLATFORM_IOS
		if (FApp::CanEverRender())
		{
			FTextureMemoryStats Stats;
			RHIGetTextureMemoryStats(Stats);
			RealMem.DedicatedMB = BytesToMB(Stats.DedicatedVideoMemory);
			RealMem.SharedMB = BytesToMB(Stats.SharedSystemMemory);
		}
		RealMem.SystemRamMB = BytesToMB(int64(FPlatformMemory::GetStats().TotalPhysical));
		// Latch once the RHI reports real memory; if queried before RHI init, retry on Refresh().
		if (RealMem.DedicatedMB > 0 || RealMem.SharedMB > 0) bDetected = true;
#else
		bDetected = true;
#endif
	}

	static FLowVramPool::FCardMemory EffectiveMem(const FLowVramPool::FCardMemory& Real, FLowVramPool::EMode InMode)
	{
		switch (InMode)
		{
		case FLowVramPool::EMode::Pretend4GB:
			return { 4096, 8192, 16384 };
		case FLowVramPool::EMode::PretendShared8GB:
			return { 128, 4096, 8192 };
		case FLowVramPool::EMode::PretendShared16GB:
			return { 128, 8192, 16384 };
		default:
			return Real;
		}
	}

	static int32 CurrentTextureQuality()
	{
		if (const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.TextureQuality")))
		{
			return Var->GetInt();
		}
		return 3;
	}

	static void ApplyNow()
	{
#if PLATFORM_IOS
		return;
#else
		DetectOnce();
		const FLowVramPool::FPolicy Pol = FLowVramPool::ComputePolicy(RealMem, ActiveMode, PoolOverrideMB);
		const FSharedSettings::FHold Hold;
		if (!Pol.bCap)
		{
			FSharedSettings::DropAll(FSharedSettings::EOwner::LowVram);
			return;
		}

		// Never raise Low texture quality (500 MB, MipBias 1) if the player explicitly chose Low.
		const bool bLowTex = CurrentTextureQuality() == 0;
		const int32 FinalPoolMB = bLowTex ? FMath::Min(Pol.PoolMB, 500) : Pol.PoolMB;
		const int32 FinalMipBias = bLowTex ? FMath::Max(Pol.MipBias, 1) : Pol.MipBias;

		FSharedSettings::Want(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.LimitPoolSizeToVRAM"), TEXT("1"));
		FSharedSettings::Want(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.PoolSize"), FString::FromInt(FinalPoolMB));
		if (FinalMipBias > 0)
		{
			FSharedSettings::Want(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.MipBias"), FString::FromInt(FinalMipBias));
		}
		else
		{
			FSharedSettings::Drop(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.MipBias"));
		}
		if (Pol.bAmortize)
		{
			FSharedSettings::Want(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.AmortizeCPUToGPUCopy"), TEXT("1"));
		}
		else
		{
			FSharedSettings::Drop(FSharedSettings::EOwner::LowVram, TEXT("r.Streaming.AmortizeCPUToGPUCopy"));
		}
#endif
	}

	static void RegisterSwitches()
	{
		DetectOnce();

		// Register SpeedSwitch so automated tests can exercise 4 GB / shared-memory caps on any PC.
		TArray<FSpeedSwitch>& All = FSpeedSwitches::All();
		if (!All.ContainsByPredicate([](const FSpeedSwitch& Sw) { return Sw.Key == "LowVramCap"; }))
		{
			FSpeedSwitch& Sw = All.AddDefaulted_GetRef();
			Sw.Key = "LowVramCap";
			Sw.Category = TEXT("Memory");
			Sw.Title = TEXT("Texture pool cap for small cards");
			Sw.Choices = {
				{ TEXT("Auto by card memory"), 0.f },
				{ TEXT("Off (never cap)"), 1.f },
				{ TEXT("Pretend 4 GB card (600 MB)"), 2.f },
				{ TEXT("Pretend 8 GB shared laptop (500 MB)"), 3.f },
				{ TEXT("Pretend 16 GB shared laptop (800 MB)"), 4.f }
			};
			Sw.Apply = [](float Val)
			{
				FLowVramPool::SetMode(FLowVramPool::EMode(FMath::Clamp(FMath::RoundToInt(Val), 0, 4)));
			};
		}

		int32 CliMode = -1;
		if (FParse::Value(FCommandLine::Get(), TEXT("LowVramCap="), CliMode))
		{
			ActiveMode = FLowVramPool::EMode(FMath::Clamp(CliMode, 0, 4));
		}
		int32 CliPool = -1;
		if (FParse::Value(FCommandLine::Get(), TEXT("LowVramPoolMB="), CliPool))
		{
			PoolOverrideMB = CliPool > 0 ? FMath::Clamp(CliPool, 300, 1400) : 0;
		}

		ApplyNow();

		const FLowVramPool::FPolicy Pol = FLowVramPool::ActivePolicy();
		if (Pol.bCap)
		{
			UE_LOG(LogTemp, Display, TEXT("LowVramPool: %s -> capping texture pool to %d MB (MipBias %d, Amortize %d). Card=%d MB ded, %d MB shared, %d MB RAM."),
				Pol.Reason, Pol.PoolMB, Pol.MipBias, Pol.bAmortize ? 1 : 0, RealMem.DedicatedMB, RealMem.SharedMB, RealMem.SystemRamMB);
		}
		else if (RealMem.DedicatedMB > 0 || RealMem.SharedMB > 0)
		{
			UE_LOG(LogTemp, Display, TEXT("LowVramPool: %s (no cap). Card=%d MB ded, %d MB shared, %d MB RAM."),
				Pol.Reason, RealMem.DedicatedMB, RealMem.SharedMB, RealMem.SystemRamMB);
		}
	}

	static FDelayedAutoRegisterHelper RegisterLowVram(
		EDelayedRegisterRunPhase::ObjectSystemReady,
		[]
		{
			FCoreDelegates::GetOnPostEngineInit().AddStatic(&RegisterSwitches);
			FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([](UWorld*) { FLowVramPool::Refresh(); });
		});
}

FLowVramPool::FPolicy FLowVramPool::ComputePolicy(const FCardMemory& InMem, EMode InMode, int32 InOverridePoolMB)
{
	using namespace LowVramPoolLocal;
	FPolicy Pol;
	if (InMode == EMode::Off)
	{
		Pol.Reason = TEXT("Off in F1");
		return Pol;
	}

	const FCardMemory Eff = EffectiveMem(InMem, InMode);
	if (Eff.DedicatedMB <= 0 && Eff.SharedMB <= 0)
	{
		Pol.Reason = TEXT("Card memory unknown");
		return Pol;
	}

	// 6 GB+ discrete GPU: never change anything.
	if (Eff.DedicatedMB >= DiscreteNoCapThresholdMB)
	{
		Pol.Reason = TEXT("6 GB+ card (untouched)");
		return Pol;
	}

	// Shared-memory laptop / integrated GPU / UMA device (e.g. Intel Iris Xe, Radeon iGPU, Steam Deck 1 GB UMA).
	const bool bSharedGpu = (Eff.DedicatedMB < SharedGpuDedicatedCeilingMB && Eff.SharedMB >= 1024)
		|| (Eff.DedicatedMB <= 0 && Eff.SharedMB > 0);
	if (bSharedGpu)
	{
		Pol.bCap = true;
		if (Eff.SystemRamMB > 0 && Eff.SystemRamMB < SharedLaptopSmallRamThresholdMB)
		{
			Pol.PoolMB = 500;
			Pol.MipBias = 1;
			Pol.bAmortize = true;
			Pol.Reason = TEXT("Shared-memory laptop (<= 8 GB RAM)");
		}
		else
		{
			Pol.PoolMB = 800;
			Pol.MipBias = 0;
			Pol.bAmortize = false;
			Pol.Reason = TEXT("Shared-memory laptop");
		}
	}
	else if (Eff.DedicatedMB < SmallDiscreteThresholdMB)
	{
		// 2-3 GB discrete card (e.g. GTX 1060 3 GB, GT 1030).
		Pol.bCap = true;
		Pol.PoolMB = 500;
		Pol.MipBias = 1;
		Pol.bAmortize = true;
		Pol.Reason = TEXT("Small card (<= 3 GB)");
	}
	else
	{
		// 4 GB discrete card (e.g. GTX 1650 4 GB, RTX 3050 4 GB laptop, RX 570 4 GB).
		Pol.bCap = true;
		Pol.PoolMB = 600;
		Pol.MipBias = 0;
		Pol.bAmortize = false;
		Pol.Reason = TEXT("4 GB card");
	}

	if (Pol.bCap && InOverridePoolMB > 0)
	{
		Pol.PoolMB = FMath::Clamp(InOverridePoolMB, 300, 1400);
	}
	return Pol;
}

FLowVramPool::FCardMemory FLowVramPool::Detected()
{
	LowVramPoolLocal::DetectOnce();
	return LowVramPoolLocal::RealMem;
}

FLowVramPool::FPolicy FLowVramPool::ActivePolicy()
{
	LowVramPoolLocal::DetectOnce();
	return ComputePolicy(LowVramPoolLocal::RealMem, LowVramPoolLocal::ActiveMode, LowVramPoolLocal::PoolOverrideMB);
}

FLowVramPool::EMode FLowVramPool::Mode()
{
	return LowVramPoolLocal::ActiveMode;
}

void FLowVramPool::SetMode(EMode NewMode)
{
	LowVramPoolLocal::ActiveMode = NewMode;
	LowVramPoolLocal::ApplyNow();
}

int32 FLowVramPool::OverridePoolMB()
{
	return LowVramPoolLocal::PoolOverrideMB;
}

void FLowVramPool::SetOverridePoolMB(int32 NewPoolMB)
{
	LowVramPoolLocal::PoolOverrideMB = NewPoolMB > 0 ? FMath::Clamp(NewPoolMB, 300, 1400) : 0;
	LowVramPoolLocal::ApplyNow();
}

FString FLowVramPool::StatusText()
{
	const FCardMemory Mem = Detected();
	const FPolicy Pol = ActivePolicy();
	FString CardPart;
	if (Mem.DedicatedMB > 0 || Mem.SharedMB > 0)
	{
		CardPart = FString::Printf(TEXT("%.1f GB card, %.1f GB shared"), Mem.DedicatedMB / 1024.f, Mem.SharedMB / 1024.f);
	}
	else
	{
		CardPart = TEXT("Card unknown");
	}
	if (Pol.bCap)
	{
		return FString::Printf(TEXT("%s -> cap %d MB%s (%s)"), *CardPart, Pol.PoolMB, Pol.MipBias > 0 ? TEXT(", MipBias 1") : TEXT(""), Pol.Reason);
	}
	return FString::Printf(TEXT("%s -> no cap (%s)"), *CardPart, Pol.Reason);
}

void FLowVramPool::Refresh()
{
	LowVramPoolLocal::ApplyNow();
}
