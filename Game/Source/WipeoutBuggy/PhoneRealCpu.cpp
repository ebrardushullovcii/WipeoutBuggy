#include "PhoneRealCpu.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"

#if !defined(WB_HARNESS)
#include "Async/Fundamental/Scheduler.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#endif

namespace PhoneRealCpuLocal
{
	static bool bParsedOnce = false;
	static bool bExplicitWorkers = false;
#if !defined(WB_HARNESS)
	static int32 DefaultFg = 0;
	static int32 DefaultBg = 0;
	static bool bWorkersChanged = false;
	static bool bSavedCVars = false;
	static int32 OrigIsolateQuery = 0;
	static int32 OrigAsyncUpdates = 1;
	static int32 OrigGpuSceneParallel = 2048;
	static int32 OrigRetryLimit = 3;

	static int32 GetIntCVar(const TCHAR* Name, int32 Fallback)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			return Var->GetInt();
		}
		return Fallback;
	}

	static void SetIntCVar(const TCHAR* Name, int32 Value)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			Var->Set(Value, ECVF_SetByCode);
		}
	}
#endif

	static void ReadFlag(const TCHAR* Cmd, const TCHAR* Name, const TCHAR* NoName, bool& Target)
	{
		if (FParse::Param(Cmd, NoName)) Target = false;
		int32 Val = -1;
		const FString Eq = FString(Name) + TEXT("=");
		if (FParse::Value(Cmd, *Eq, Val)) Target = (Val > 0);
		else if (FParse::Param(Cmd, Name)) Target = true;
	}

	static void ParseCommandLine()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		const bool bAllOff = FParse::Param(Cmd, TEXT("NoRealCpu"));
		if (bAllOff)
		{
			FPhoneRealCpu::bChaosFloaters = false;
			FPhoneRealCpu::bChaosTowers = false;
			FPhoneRealCpu::bChaosIsolateQuery = false;
			FPhoneRealCpu::bRaceLooseSleep = false;
			FPhoneRealCpu::bRaceRivalLean = false;
			FPhoneRealCpu::bHotNames = false;
			FPhoneRealCpu::bFastSlope = false;
			FPhoneRealCpu::bSyncEofUpdates = false;
			FPhoneRealCpu::bSerialGpuScene = false;
			FPhoneRealCpu::bFewWorkers = false;
		}
		else
		{
			FPhoneRealCpu::bChaosFloaters = true;
			FPhoneRealCpu::bChaosTowers = true;
			FPhoneRealCpu::bChaosIsolateQuery = true;
			FPhoneRealCpu::bRaceLooseSleep = true;
			FPhoneRealCpu::bRaceRivalLean = true;
			FPhoneRealCpu::bHotNames = true;
			FPhoneRealCpu::bFastSlope = true;
			FPhoneRealCpu::bSyncEofUpdates = true;
			FPhoneRealCpu::bSerialGpuScene = true;
			FPhoneRealCpu::bFewWorkers = true;
		}

		ReadFlag(Cmd, TEXT("RealChaosFloaters"), TEXT("NoRealChaosFloaters"), FPhoneRealCpu::bChaosFloaters);
		ReadFlag(Cmd, TEXT("RealChaosTowers"), TEXT("NoRealChaosTowers"), FPhoneRealCpu::bChaosTowers);
		ReadFlag(Cmd, TEXT("RealChaosIsolateQuery"), TEXT("NoRealChaosIsolateQuery"), FPhoneRealCpu::bChaosIsolateQuery);
		ReadFlag(Cmd, TEXT("RealRaceLooseSleep"), TEXT("NoRealRaceLooseSleep"), FPhoneRealCpu::bRaceLooseSleep);
		ReadFlag(Cmd, TEXT("RealRaceRivalLean"), TEXT("NoRealRaceRivalLean"), FPhoneRealCpu::bRaceRivalLean);
		ReadFlag(Cmd, TEXT("RealHotNames"), TEXT("NoRealHotNames"), FPhoneRealCpu::bHotNames);
		ReadFlag(Cmd, TEXT("RealFastSlope"), TEXT("NoRealFastSlope"), FPhoneRealCpu::bFastSlope);
		ReadFlag(Cmd, TEXT("RealSyncEofUpdates"), TEXT("NoRealSyncEofUpdates"), FPhoneRealCpu::bSyncEofUpdates);
		ReadFlag(Cmd, TEXT("RealSerialGpuScene"), TEXT("NoRealSerialGpuScene"), FPhoneRealCpu::bSerialGpuScene);
		ReadFlag(Cmd, TEXT("RealFewWorkers"), TEXT("NoRealFewWorkers"), FPhoneRealCpu::bFewWorkers);

		bExplicitWorkers = false;
		int32 Val = 0;
		if (FParse::Value(Cmd, TEXT("RealWorkersFg="), Val))
		{
			FPhoneRealCpu::WorkersFg = FMath::Clamp(Val, 1, 4);
			FPhoneRealCpu::bFewWorkers = true;
			bExplicitWorkers = true;
		}
		if (FParse::Value(Cmd, TEXT("RealWorkersBg="), Val))
		{
			FPhoneRealCpu::WorkersBg = FMath::Clamp(Val, 1, 4);
			FPhoneRealCpu::bFewWorkers = true;
			bExplicitWorkers = true;
		}
		if (FParse::Value(Cmd, TEXT("RealGpuSceneParallel="), Val))
		{
			FPhoneRealCpu::GpuSceneParallel = FMath::Max(0, Val);
			FPhoneRealCpu::bSerialGpuScene = (Val != 2048);
		}
		bParsedOnce = true;
	}

#if !defined(WB_HARNESS)
	static void StartEngine()
	{
		FPhoneRealCpu::Refresh();
		FPhoneRealCpu::ApplyCVars();
		FPhoneRealCpu::ApplyWorkers();
		UE_LOG(LogTemp, Display, TEXT("RealCpu: floaters=%d towers=%d isolateQ=%d raceLoose=%d raceRival=%d hotNames=%d fastSlope=%d syncEof=%d gpuScene=%d(%d) fewWorkers=%d(%d+%d)"),
			int32(FPhoneRealCpu::bChaosFloaters), int32(FPhoneRealCpu::bChaosTowers), int32(FPhoneRealCpu::bChaosIsolateQuery),
			int32(FPhoneRealCpu::bRaceLooseSleep), int32(FPhoneRealCpu::bRaceRivalLean), int32(FPhoneRealCpu::bHotNames),
			int32(FPhoneRealCpu::bFastSlope), int32(FPhoneRealCpu::bSyncEofUpdates), int32(FPhoneRealCpu::bSerialGpuScene),
			FPhoneRealCpu::GpuSceneParallel, int32(FPhoneRealCpu::bFewWorkers), FPhoneRealCpu::WorkersFg, FPhoneRealCpu::WorkersBg);
	}

	static FDelayedAutoRegisterHelper RegisterInit(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddStatic(&StartEngine);
	});
#endif

	static struct FPreLoadHook
	{
		FPreLoadHook()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&)
			{
#if defined(WB_HARNESS)
				FPhoneRealCpu::Refresh();
#else
				if (!bParsedOnce) FPhoneRealCpu::Refresh();
				FPhoneRealCpu::ApplyCVars();
#endif
			});
		}
	} PreLoadHookInstance;

	static FTunePageMaker Page(TEXT("Real CPU"), 54, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("1A: Floaters stay dynamic & per-instance near check"), "RealChaosFloaters",
			[] { return FPhoneRealCpu::ChaosFloaters(); },
			[](bool b) { FPhoneRealCpu::bChaosFloaters = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("1A: Live-toggled tower solids stay movable"), "RealChaosTowers",
			[] { return FPhoneRealCpu::ChaosTowers(); },
			[](bool b) { FPhoneRealCpu::bChaosTowers = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("1A: Isolate QueryOnly chaos objects (next map)"), "RealChaosIsolateQuery",
			[] { return FPhoneRealCpu::ChaosIsolateQuery(); },
			[](bool b) { FPhoneRealCpu::bChaosIsolateQuery = b; FPhoneRealCpu::ApplyCVars(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("1B: Sleep loose race props faster & when far"), "RealRaceLooseSleep",
			[] { return FPhoneRealCpu::RaceLooseSleep(); },
			[](bool b) { FPhoneRealCpu::bRaceLooseSleep = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("1B: Lean rival physics (no CCD, upright Top off)"), "RealRaceRivalLean",
			[] { return FPhoneRealCpu::RaceRivalLean(); },
			[](bool b) { FPhoneRealCpu::bRaceRivalLean = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("2: Cache hot names, squares & MaxAct::Hear"), "RealHotNames",
			[] { return FPhoneRealCpu::HotNames(); },
			[](bool b) { FPhoneRealCpu::bHotNames = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("2: Single-quad visual SlopeQuat"), "RealFastSlope",
			[] { return FPhoneRealCpu::FastSlope(); },
			[](bool b) { FPhoneRealCpu::bFastSlope = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("3: Inline end-of-frame render updates"), "RealSyncEofUpdates",
			[] { return FPhoneRealCpu::SyncEofUpdates(); },
			[](bool b) { FPhoneRealCpu::bSyncEofUpdates = b; FPhoneRealCpu::ApplyCVars(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("3: Serial GPUScene upload (don't wake workers)"), "RealSerialGpuScene",
			[] { return FPhoneRealCpu::SerialGpuScene(); },
			[](bool b) { FPhoneRealCpu::bSerialGpuScene = b; FPhoneRealCpu::ApplyCVars(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("3: Fewer TaskGraph workers (less Park spin)"), "RealFewWorkers",
			[] { return FPhoneRealCpu::FewWorkers(); },
			[](bool b) { FPhoneRealCpu::bFewWorkers = b; FPhoneRealCpu::ApplyCVars(); FPhoneRealCpu::ApplyWorkers(); })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("3: Foreground workers"), TEXT(""), "RealWorkersFg", 1, 1, 4, 0,
			[] { return double(FPhoneRealCpu::WorkersFg); },
			[](double V) { FPhoneRealCpu::WorkersFg = FMath::Clamp(FMath::RoundToInt(V), 1, 4); FPhoneRealCpu::ApplyWorkers(); })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("3: Background workers"), TEXT(""), "RealWorkersBg", 1, 1, 4, 0,
			[] { return double(FPhoneRealCpu::WorkersBg); },
			[](double V) { FPhoneRealCpu::WorkersBg = FMath::Clamp(FMath::RoundToInt(V), 1, 4); FPhoneRealCpu::ApplyWorkers(); })
			.Starts(1.0).EveryCar();
	});
}

void FPhoneRealCpu::Refresh()
{
	PhoneRealCpuLocal::ParseCommandLine();
	bReady = true;
}

void FPhoneRealCpu::ApplyCVars()
{
	EnsureReady();
#if !defined(WB_HARNESS)
	if (!PhoneRealCpuLocal::bSavedCVars)
	{
		PhoneRealCpuLocal::OrigIsolateQuery = PhoneRealCpuLocal::GetIntCVar(TEXT("p.Chaos.AccelerationStructureIsolateQueryOnlyObjects"), 0);
		PhoneRealCpuLocal::OrigAsyncUpdates = PhoneRealCpuLocal::GetIntCVar(TEXT("AllowAsyncRenderThreadUpdates"), 1);
		PhoneRealCpuLocal::OrigGpuSceneParallel = PhoneRealCpuLocal::GetIntCVar(TEXT("r.GPUScene.ParallelUpdate"), 2048);
		PhoneRealCpuLocal::OrigRetryLimit = PhoneRealCpuLocal::GetIntCVar(TEXT("TaskGraph.WorkStealingQueue.RetryLimit"), 3);
		PhoneRealCpuLocal::bSavedCVars = true;
	}
	PhoneRealCpuLocal::SetIntCVar(TEXT("p.Chaos.AccelerationStructureIsolateQueryOnlyObjects"), bChaosIsolateQuery ? 1 : PhoneRealCpuLocal::OrigIsolateQuery);
	PhoneRealCpuLocal::SetIntCVar(TEXT("AllowAsyncRenderThreadUpdates"), bSyncEofUpdates ? 0 : PhoneRealCpuLocal::OrigAsyncUpdates);
	PhoneRealCpuLocal::SetIntCVar(TEXT("r.GPUScene.ParallelUpdate"), bSerialGpuScene ? GpuSceneParallel : PhoneRealCpuLocal::OrigGpuSceneParallel);
	if (bFewWorkers)
	{
		PhoneRealCpuLocal::SetIntCVar(TEXT("TaskGraph.WorkStealingQueue.RetryLimit"), 1);
	}
	else if (PhoneRealCpuLocal::bWorkersChanged)
	{
		PhoneRealCpuLocal::SetIntCVar(TEXT("TaskGraph.WorkStealingQueue.RetryLimit"), PhoneRealCpuLocal::OrigRetryLimit);
	}
#endif
}

void FPhoneRealCpu::ApplyWorkers()
{
	EnsureReady();
#if !defined(WB_HARNESS)
	const TCHAR* Cmd = FCommandLine::Get();
	int32 PhoneFg = 0;
	if (!PhoneRealCpuLocal::bExplicitWorkers && FParse::Value(Cmd, TEXT("PhoneFgWorkers="), PhoneFg)) return;
	if (PhoneRealCpuLocal::DefaultFg <= 0)
	{
		const int32 Total = FMath::Max(2, FPlatformMisc::NumberOfWorkerThreadsToSpawn());
		int32 CVarFg = 2;
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("TaskGraph.NumForegroundWorkers")))
		{
			CVarFg = FMath::Clamp(Var->GetInt(), 1, Total - 1);
		}
		PhoneRealCpuLocal::DefaultFg = CVarFg;
		PhoneRealCpuLocal::DefaultBg = FMath::Max(1, Total - CVarFg);
	}
	if (bFewWorkers)
	{
		const int32 WantFg = FMath::Clamp(WorkersFg, 1, 4);
		const int32 WantBg = FMath::Clamp(WorkersBg, 1, 4);
		PhoneRealCpuLocal::SetIntCVar(TEXT("TaskGraph.NumForegroundWorkers"), WantFg);
		LowLevelTasks::FScheduler::Get().RestartWorkers(uint32(WantFg), uint32(WantBg));
		PhoneRealCpuLocal::bWorkersChanged = true;
	}
	else if (PhoneRealCpuLocal::bWorkersChanged)
	{
		PhoneRealCpuLocal::SetIntCVar(TEXT("TaskGraph.NumForegroundWorkers"), PhoneRealCpuLocal::DefaultFg);
		LowLevelTasks::FScheduler::Get().RestartWorkers(uint32(PhoneRealCpuLocal::DefaultFg), uint32(PhoneRealCpuLocal::DefaultBg));
		PhoneRealCpuLocal::bWorkersChanged = false;
	}
#endif
}
