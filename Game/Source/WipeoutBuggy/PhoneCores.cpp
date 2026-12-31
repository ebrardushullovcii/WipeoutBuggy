#include "PhoneCores.h"
#include "PhoneSleep.h"

#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "Async/Fundamental/Scheduler.h"
#include "AudioThread.h"
#include "Containers/Ticker.h"
#include "CoreGlobals.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/IQueuedWork.h"
#include "Misc/QueuedThreadPool.h"
#include "RenderingThread.h"
#include "Tasks/Task.h"
#include <atomic>
#include <pthread.h>
#include <pthread/qos.h>
#include <sched.h>

namespace PhoneCoresLocal
{
	static std::atomic<int32> PinnedBgWorkers{ 0 };
	static std::atomic<int32> PinnedBgPool{ 0 };
	static std::atomic<int32> PinnedIoPool{ 0 };
	static std::atomic<bool> bPinnedAudio{ false };
	static bool bApplied = false;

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
		for (int32 i = 0; i < NumThreads; ++i)
		{
			Pool->AddQueuedWork(new FBarrierQosWork(Qos, &Counter, State), EQueuedWorkPriority::Lowest);
		}
	}

	static void DispatchTaskGraphBgQos(qos_class_t Qos)
	{
		const int32 NumWorkers = FMath::Clamp(int32(LowLevelTasks::FScheduler::Get().GetNumWorkers()), 1, 16);
		PinnedBgWorkers.store(0, std::memory_order_relaxed);
		TSharedRef<std::atomic<int32>, ESPMode::ThreadSafe> Waiting = MakeShared<std::atomic<int32>, ESPMode::ThreadSafe>(NumWorkers);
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
			}, UE::Tasks::ETaskPriority::BackgroundLow);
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

	static void ApplyAll(bool bFrugal)
	{
		bApplied = bFrugal;
		const qos_class_t WorkerQos = bFrugal ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;
		const qos_class_t BgPoolQos = !bFrugal ? QOS_CLASS_USER_INITIATED : (FPhoneCores::BgPoolQosMode >= 1 ? QOS_CLASS_BACKGROUND : QOS_CLASS_UTILITY);
		const qos_class_t IoPoolQos = (bFrugal && FPhoneCores::bIoPoolUtility) ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;
		const qos_class_t AudioQos = (bFrugal && FPhoneCores::bAudioThreadUtility) ? QOS_CLASS_UTILITY : QOS_CLASS_USER_INITIATED;

		DispatchTaskGraphBgQos(WorkerQos);
		DispatchPoolQos(GBackgroundPriorityThreadPool, BgPoolQos, PinnedBgPool);
		DispatchPoolQos(GIOThreadPool, IoPoolQos, PinnedIoPool);
		DispatchAudioQos(AudioQos, bFrugal && FPhoneCores::bAudioThreadUtility);
	}

	static void Start()
	{
		if (!FPhoneSleep::FrugalCores()) return;
		ApplyAll(true);
		// One follow-up pass 5 s after engine init to catch any lazily spawned workers (e.g. AudioThread or standby bg workers), then stop.
		FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneCoresLatePin"), 5.0f, [](float)
		{
			if (FPhoneSleep::FrugalCores())
			{
				ApplyAll(true);
				UE_LOG(LogTemp, Display, TEXT("PhoneCores: %s"), *FPhoneCores::Summary());
			}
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
	PhoneCoresLocal::ApplyAll(FPhoneSleep::FrugalCores());
}

void FPhoneCores::Restore()
{
	PhoneCoresLocal::ApplyAll(false);
}

FString FPhoneCores::Summary()
{
	using namespace PhoneCoresLocal;
	if (!bApplied) return TEXT("Off (Unreal default SCHED_RR priorities)");
	return FString::Printf(TEXT("E-core QoS: %d bg workers, %d bg pool (%s), %d IO pool, audio %s"),
		PinnedBgWorkers.load(std::memory_order_relaxed),
		PinnedBgPool.load(std::memory_order_relaxed),
		BgPoolQosMode >= 1 ? TEXT("Background") : TEXT("Utility"),
		PinnedIoPool.load(std::memory_order_relaxed),
		bPinnedAudio.load(std::memory_order_relaxed) ? TEXT("Utility") : TEXT("default"));
}
#else
void FPhoneCores::Apply() {}
void FPhoneCores::Restore() {}
FString FPhoneCores::Summary() { return TEXT("Only on iPhone (E-core QoS)"); }
#endif
