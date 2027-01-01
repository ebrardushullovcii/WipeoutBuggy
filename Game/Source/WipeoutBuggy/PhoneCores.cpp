#include "PhoneCores.h"
#include "PhoneSleep.h"

#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "Async/Fundamental/Scheduler.h"
#include "AudioThread.h"
#include "Containers/Ticker.h"
#include "CoreGlobals.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/IQueuedWork.h"
#include "Misc/Parse.h"
#include "Misc/QueuedThreadPool.h"
#include "RenderingThread.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SharedSettings.h"
#include "Tasks/Task.h"
#include "UObject/UObjectGlobals.h"
#include <atomic>
#include <pthread.h>
#include <pthread/qos.h>
#include <sched.h>
#import <Foundation/Foundation.h>

namespace PhoneCoresLocal
{
	static std::atomic<int32> PinnedBgWorkers{ 0 };
	static std::atomic<int32> PinnedBgPool{ 0 };
	static std::atomic<int32> PinnedIoPool{ 0 };
	static std::atomic<bool> bPinnedAudio{ false };
	static bool bApplied = false;
	static bool bInMapLoad = false;
	static bool bLoadBoostActive = false;
	static bool bLoadWatchRunning = false;
	static double BoostHoldUntil = 0.0;

	/** Never touch latency-critical frame threads even if a pool falls back inline. */
	static bool IsFrameThread()
	{
		return IsInGameThread() || IsInRenderingThread() || IsInActualRenderingThread() || IsInRHIThread();
	}

	/**
	 * Switch current thread off Unreal's fixed-priority SCHED_RR back to timeshare SCHED_OTHER
	 * and apply the requested Darwin QoS class so XNU schedules it on the E-cores.
	 */
	static bool SetSelfQos(qos_class_t QosClass)
	{
		if (IsFrameThread()) return false;
		struct sched_param ZeroParam;
		FMemory::Memzero(&ZeroParam, sizeof(ZeroParam));
		pthread_setschedparam(pthread_self(), SCHED_OTHER, &ZeroParam);
		return pthread_set_qos_class_self_np(QosClass, 0) == 0;
	}

	static void SetIntCVar(const TCHAR* Name, int32 Value)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			Var->Set(Value, ECVF_SetByCode);
		}
	}

	/** Ref-counted barrier probe so every thread in a pool gets visited concurrently without leaking or dangling. */
	struct FPoolProbeState
	{
		std::atomic<int32> Live;
		std::atomic<int32> InFlight;
		FPoolProbeState(int32 Count) : Live(Count), InFlight(Count) {}
	};

	struct FBarrierQosWork final : public IQueuedWork
	{
		qos_class_t Qos;
		std::atomic<int32>* Counter;
		FPoolProbeState* State;

		FBarrierQosWork(qos_class_t InQos, std::atomic<int32>* InCounter, FPoolProbeState* InState)
			: Qos(InQos), Counter(InCounter), State(InState) {}

		void Finish()
		{
			if (State->Live.fetch_sub(1, std::memory_order_acq_rel) == 1) delete State;
			delete this;
		}

		virtual void DoThreadedWork() override
		{
			if (SetSelfQos(Qos) && Counter) Counter->fetch_add(1, std::memory_order_relaxed);
			const double Deadline = FPlatformTime::Seconds() + 0.004;
			while (State->InFlight.load(std::memory_order_relaxed) > 1 && FPlatformTime::Seconds() < Deadline)
			{
				FPlatformProcess::SleepNoStats(0.0005f);
			}
			State->InFlight.fetch_sub(1, std::memory_order_relaxed);
			Finish();
		}

		virtual void Abandon() override
		{
			State->InFlight.fetch_sub(1, std::memory_order_relaxed);
			Finish();
		}
	};

	static void DispatchPoolQos(FQueuedThreadPool* Pool, qos_class_t Qos, std::atomic<int32>& Counter)
	{
		if (!Pool) return;
		const int32 NumThreads = FMath::Clamp(Pool->GetNumThreads(), 0, 16);
		if (NumThreads <= 0) return;
		Counter.store(0, std::memory_order_relaxed);
		FPoolProbeState* State = new FPoolProbeState(NumThreads);
		const EQueuedWorkPriority Priority = (Qos == QOS_CLASS_USER_INITIATED) ? EQueuedWorkPriority::Highest : EQueuedWorkPriority::Lowest;
		for (int32 i = 0; i < NumThreads; ++i)
		{
			Pool->AddQueuedWork(new FBarrierQosWork(Qos, &Counter, State), Priority);
		}
	}

	static void DispatchTaskGraphBgQos(qos_class_t Qos)
	{
		const int32 NumWorkers = FMath::Clamp(int32(LowLevelTasks::FScheduler::Get().GetNumWorkers()), 1, 16);
		PinnedBgWorkers.store(0, std::memory_order_relaxed);
		TSharedRef<std::atomic<int32>, ESPMode::ThreadSafe> Waiting = MakeShared<std::atomic<int32>, ESPMode::ThreadSafe>(NumWorkers);
		const UE::Tasks::ETaskPriority Priority = (Qos == QOS_CLASS_USER_INITIATED) ? UE::Tasks::ETaskPriority::BackgroundHigh : UE::Tasks::ETaskPriority::BackgroundLow;
		for (int32 i = 0; i < NumWorkers; ++i)
		{
			UE::Tasks::Launch(TEXT("PhoneCores.PinBgWorker"), [Qos, Waiting]()
			{
				if (SetSelfQos(Qos)) PinnedBgWorkers.fetch_add(1, std::memory_order_relaxed);
				const double Deadline = FPlatformTime::Seconds() + 0.004;
				while (Waiting->load(std::memory_order_relaxed) > 1 && FPlatformTime::Seconds() < Deadline)
				{
					FPlatformProcess::SleepNoStats(0.0005f);
				}
				Waiting->fetch_sub(1, std::memory_order_relaxed);
			}, Priority);
		}
	}

	static void DispatchAudioQos(qos_class_t Qos, bool bRecordPinned)
	{
		bPinnedAudio.store(false, std::memory_order_relaxed);
		FAudioThread::RunCommandOnAudioThread([Qos, bRecordPinned]()
		{
			if (SetSelfQos(Qos) && bRecordPinned) bPinnedAudio.store(true, std::memory_order_relaxed);
		});
	}

	static void ReadCommandLineGroups()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		int32 Val = 0;
		if (FParse::Param(Cmd, TEXT("NoPhoneCores")))
		{
			FPhoneCores::bWorkers = false;
			FPhoneCores::bSound = false;
			FPhoneCores::bStreaming = false;
			FPhoneCores::bAudioThreadUtility = false;
		}
		if (FParse::Value(Cmd, TEXT("PhoneCoresWorkers="), Val)) FPhoneCores::bWorkers = (Val > 0);
		if (FParse::Value(Cmd, TEXT("PhoneCoresSound="), Val)) FPhoneCores::bSound = (Val > 0);
		if (FParse::Value(Cmd, TEXT("PhoneCoresStreaming="), Val)) FPhoneCores::bStreaming = (Val > 0);
		if (FParse::Param(Cmd, TEXT("NoPhoneCoresLoadBoost"))) FPhoneCores::bLoadBoost = false;
		if (FParse::Value(Cmd, TEXT("PhoneCoresLoadBoost="), Val)) FPhoneCores::bLoadBoost = (Val > 0);
		if (FParse::Value(Cmd, TEXT("PhoneCoresAudioThread="), Val)) FPhoneCores::bAudioThreadUtility = (Val > 0);
		if (FParse::Value(Cmd, TEXT("PhoneCoresBgQos="), Val)) FPhoneCores::BgPoolQosMode = FMath::Clamp(Val, 0, 1);
		if (FParse::Value(Cmd, TEXT("PhoneFgWorkers="), Val))
		{
			const int32 WantFg = FMath::Clamp(Val, 1, 4);
			FPhoneCores::ForegroundWorkers = WantFg;
			const int32 Total = FMath::Max(2, FPlatformMisc::NumberOfWorkerThreadsToSpawn());
			const int32 WantBg = FMath::Max(1, Total - WantFg);
			SetIntCVar(TEXT("TaskGraph.NumForegroundWorkers"), WantFg);
			LowLevelTasks::FScheduler::Get().RestartWorkers(uint32(WantFg), uint32(WantBg));
		}
	}

	static bool IsWorldLoadingNow()
	{
		if (bInMapLoad || IsAsyncLoading() || FPlatformTime::Seconds() < BoostHoldUntil) return true;
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		if (!World) return true;
		if (const ARoundController* Ctrl = Cast<ARoundController>(UGameplayStatics::GetPlayerController(World, 0)))
		{
			if (const SMenuScreens* Menu = Ctrl->Menu(); Menu && Menu->IsSettling()) return true;
			if (const ARoundGame* Round = Ctrl->GetRound(); Round && Round->bSettling) return true;
		}
		else
		{
			for (TActorIterator<ARoundGame> It(World); It; ++It)
			{
				if (It->bSettling) return true;
				break;
			}
		}
		return false;
	}

	static void ApplyAll(bool bMasterOn)
	{
		const bool bWorkersOn = bMasterOn && FPhoneCores::bWorkers;
		const bool bSoundOn = bMasterOn && FPhoneCores::bSound;
		const bool bStreamingOn = bMasterOn && FPhoneCores::bStreaming;
		const bool bBoostNow = bMasterOn && FPhoneCores::bLoadBoost && bLoadBoostActive;
		const bool bWorkersFrugal = bWorkersOn && !bBoostNow;
		const bool bIoFrugal = bStreamingOn && !bBoostNow;
		bApplied = bWorkersOn || bSoundOn || bStreamingOn;

		// Group B: Sound decoding only (AudioMixerSourceDecode.cpp:236); CoreAudio real-time mixing is never touched.
		SetIntCVar(TEXT("AudioThread.UseBackgroundThreadPool"), bSoundOn ? 1 : 0);
		SetIntCVar(TEXT("AudioThread.AboveNormalPriority"), bSoundOn ? 0 : 1);

		// Group C: Texture streaming on bg pool + wider scan cadence (routed through FSharedSettings so PhoneDetail wins in races).
		SetIntCVar(TEXT("r.Streaming.UseBackgroundThreadPool"), bStreamingOn ? 1 : 0);
		if (bStreamingOn) FSharedSettings::Want(FSharedSettings::EOwner::PhoneCores, TEXT("r.Streaming.FramesForFullUpdate"), TEXT("60"));
		else FSharedSettings::Drop(FSharedSettings::EOwner::PhoneCores, TEXT("r.Streaming.FramesForFullUpdate"));
		SetIntCVar(TEXT("r.Streaming.WorkerCountForParallelRenderAssetStreamingManagerIncrementalUpdate"), bStreamingOn ? 1 : 0);

		// Group A: TaskGraph work-stealing retry limit + E-core QoS for bg workers & bg pool.
		// While loading (boot, PreLoadMap..settle, FlushAsyncLoading), keep workers and IO at normal User-Initiated QoS
		// so OodleLZ decompression is never starved behind the game thread.
		SetIntCVar(TEXT("TaskGraph.WorkStealingQueue.RetryLimit"), bWorkersFrugal ? 1 : 3);
		const qos_class_t WorkerQos = bWorkersFrugal ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;
		const qos_class_t BgPoolQos = !bWorkersFrugal ? QOS_CLASS_USER_INITIATED : (FPhoneCores::BgPoolQosMode >= 1 ? QOS_CLASS_BACKGROUND : QOS_CLASS_UTILITY);
		const qos_class_t IoPoolQos = bIoFrugal ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;
		const qos_class_t AudioQos = (bSoundOn && FPhoneCores::bAudioThreadUtility) ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;

		DispatchTaskGraphBgQos(WorkerQos);
		DispatchPoolQos(GBackgroundPriorityThreadPool, BgPoolQos, PinnedBgPool);
		DispatchPoolQos(GIOThreadPool, IoPoolQos, PinnedIoPool);
		DispatchAudioQos(AudioQos, bSoundOn && FPhoneCores::bAudioThreadUtility);
	}

	static void EnterLoadingBoost(double HoldSeconds)
	{
		BoostHoldUntil = FMath::Max(BoostHoldUntil, FPlatformTime::Seconds() + HoldSeconds);
		if (!FPhoneCores::bLoadBoost || !FPhoneSleep::FrugalCores()) return;
		const bool bWasBoosted = bLoadBoostActive;
		bLoadBoostActive = true;
		if (!bWasBoosted)
		{
			ApplyAll(true);
		}
		if (!bLoadWatchRunning)
		{
			bLoadWatchRunning = true;
			FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneCoresLoadWatch"), 0.25f, [](float)
			{
				if (!FPhoneCores::bLoadBoost || !FPhoneSleep::FrugalCores())
				{
					bLoadBoostActive = false;
					bLoadWatchRunning = false;
					ApplyAll(FPhoneSleep::FrugalCores());
					return false;
				}
				if (IsWorldLoadingNow()) return true;
				bLoadBoostActive = false;
				bLoadWatchRunning = false;
				ApplyAll(true);
				UE_LOG(LogTemp, Display, TEXT("PhoneCores: load settled -> %s"), *FPhoneCores::Summary());
				return false; // stops ticking completely during play
			});
		}
	}

	static void StopLegacyControllerDiscovery()
	{
		// Unreal calls [GCController startWirelessControllerDiscoveryWithCompletionHandler:] at boot for legacy MFi pads.
		// Modern PS5/Xbox Bluetooth controllers connect automatically via GCControllerDidConnectNotification without scanning.
		dispatch_async(dispatch_get_main_queue(), ^{
			Class GcClass = NSClassFromString(@"GCController");
			SEL StopSel = @selector(stopWirelessControllerDiscovery);
			if (GcClass && [GcClass respondsToSelector:StopSel])
			{
				[GcClass performSelector:StopSel];
			}
		});
	}

	static void Start()
	{
		ReadCommandLineGroups();
		if (FPhoneSleep::On()) StopLegacyControllerDiscovery();

		FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&)
		{
			bInMapLoad = true;
			EnterLoadingBoost(1.5);
		});
		FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([](UWorld*)
		{
			bInMapLoad = false;
			EnterLoadingBoost(0.75);
		});
		FCoreDelegates::OnAsyncLoadingFlush.AddLambda([]()
		{
			if (IsInGameThread()) EnterLoadingBoost(0.5);
		});
		FCoreDelegates::OnSyncLoadPackage.AddLambda([](const FString&)
		{
			if (IsInGameThread()) EnterLoadingBoost(0.5);
		});

		if (FPhoneSleep::FrugalCores() && FPhoneCores::bLoadBoost)
		{
			// Cold start: keep workers at normal priority until the startup map and settle screen finish.
			bLoadBoostActive = true;
			ApplyAll(true);
			EnterLoadingBoost(1.5);
		}
		else
		{
			bInMapLoad = false;
			bLoadBoostActive = false;
			ApplyAll(FPhoneSleep::FrugalCores());
		}
		// One follow-up pass 5 s after engine init to catch any lazily spawned workers (respects active LoadBoost).
		FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneCoresLatePin"), 5.0f, [](float)
		{
			ApplyAll(FPhoneSleep::FrugalCores());
			UE_LOG(LogTemp, Display, TEXT("PhoneCores: %s"), *FPhoneCores::Summary());
			return false; // one-shot: never ticks again
		});
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start);
	});
}

void FPhoneCores::Apply()
{
	if (!bLoadBoost) PhoneCoresLocal::bLoadBoostActive = false;
	PhoneCoresLocal::ApplyAll(FPhoneSleep::FrugalCores());
}

void FPhoneCores::Restore()
{
	PhoneCoresLocal::bLoadBoostActive = false;
	PhoneCoresLocal::ApplyAll(false);
}

bool FPhoneCores::IsLoadingBoosted()
{
	return bLoadBoost && PhoneCoresLocal::bLoadBoostActive;
}

FString FPhoneCores::Summary()
{
	using namespace PhoneCoresLocal;
	if (!bApplied) return TEXT("Off (Unreal defaults)");
	return FString::Printf(TEXT("Workers=%d (fg=%d, %d bg/%d pool %s) | Sound=%d (decode bg, audio %s) | Stream=%d (%d IO) | LoadBoost=%s"),
		int32(bWorkers), ForegroundWorkers,
		PinnedBgWorkers.load(std::memory_order_relaxed),
		PinnedBgPool.load(std::memory_order_relaxed),
		BgPoolQosMode >= 1 ? TEXT("Bg") : TEXT("Util"),
		int32(bSound), bPinnedAudio.load(std::memory_order_relaxed) ? TEXT("Util") : TEXT("Normal"),
		int32(bStreaming), PinnedIoPool.load(std::memory_order_relaxed),
		!FPhoneCores::bLoadBoost ? TEXT("off") : bLoadBoostActive ? TEXT("ACTIVE") : TEXT("ready"));
}
#else
void FPhoneCores::Apply() {}
void FPhoneCores::Restore() {}
bool FPhoneCores::IsLoadingBoosted() { return false; }
FString FPhoneCores::Summary() { return TEXT("Only on iPhone (E-core QoS)"); }
#endif
