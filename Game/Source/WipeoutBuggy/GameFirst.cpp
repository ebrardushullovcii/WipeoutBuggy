#include "GameFirst.h"
#include "Containers/Ticker.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#if PLATFORM_WINDOWS
#include "HAL/RunnableThread.h"
#include "HAL/ThreadManager.h"
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#endif

namespace GameFirst
{
	static bool bWanted = false, bRaised = false;
	static bool bCalmPools = false;
	static FTSTicker::FDelegateHandle Ticker;
	static FTSTicker::FDelegateHandle PoolsTicker;

#if PLATFORM_WINDOWS
	static bool bLastProcessAboveNormal = false;
	static int32 LoweredPoolCount = 0;
	static TMap<uint32, int32> SavedPoolPriorities;

	/**
	 * Match ONLY shader precompile and BackgroundThreadPool threads so Discord/Sonar/browsers don't stutter
	 * while the game runs in ABOVE_NORMAL_PRIORITY_CLASS (base 10):
	 *   - PSOPrecompilePool    (UE default -1 -> Win pri 9) -> THREAD_PRIORITY_LOWEST (-2 -> Win pri 8)
	 *   - BackgroundThreadPool (UE default -2 -> Win pri 8) -> THREAD_PRIORITY_LOWEST (-2 -> Win pri 8)
	 * Never uses THREAD_PRIORITY_IDLE (background saves must never hang) and never touches loading/IO
	 * (FAsyncLoadingThread, IOThreadPool, IoDispatcher, IoService), frame threads, or TaskGraph workers.
	 */
	static bool ShouldLowerPoolThread(const FString& ThreadName)
	{
		return ThreadName.StartsWith(TEXT("PSOPrecompilePool"), ESearchCase::IgnoreCase)
			|| ThreadName.StartsWith(TEXT("BackgroundThreadPool"), ESearchCase::IgnoreCase);
	}

	static void RestorePoolPriorities()
	{
		if (SavedPoolPriorities.IsEmpty())
		{
			LoweredPoolCount = 0;
			return;
		}
		for (const TPair<uint32, int32>& Pair : SavedPoolPriorities)
		{
			if (const HANDLE Thr = ::OpenThread(THREAD_SET_LIMITED_INFORMATION, FALSE, Pair.Key))
			{
				::SetThreadPriority(Thr, Pair.Value);
				::CloseHandle(Thr);
			}
		}
		SavedPoolPriorities.Reset();
		if (LoweredPoolCount > 0)
		{
			UE_LOG(LogTemp, Display, TEXT("GameFirst: CalmPools restored %d background pool threads"), LoweredPoolCount);
			LoweredPoolCount = 0;
		}
	}

	static void UpdatePools()
	{
		const bool bProcessAboveNormal = (::GetPriorityClass(::GetCurrentProcess()) == ABOVE_NORMAL_PRIORITY_CLASS);
		bLastProcessAboveNormal = bProcessAboveNormal;
		if (!bCalmPools || !bProcessAboveNormal)
		{
			RestorePoolPriorities();
			return;
		}

		// Only enumerates Unreal's own threads (dozens, not thousands of OS threads); do Win32 calls outside ThreadsCritical.
		TArray<uint32> TargetThreadIds;
		TargetThreadIds.Reserve(16);
		FThreadManager::Get().ForEachThread([&TargetThreadIds](uint32 ThreadId, FRunnableThread* Thread)
		{
			if (Thread && ShouldLowerPoolThread(Thread->GetThreadName()))
			{
				TargetThreadIds.Add(ThreadId);
			}
		});

		int32 ActiveLowered = 0;
		for (const uint32 ThreadId : TargetThreadIds)
		{
			const HANDLE Thr = ::OpenThread(THREAD_QUERY_LIMITED_INFORMATION | THREAD_SET_LIMITED_INFORMATION, FALSE, ThreadId);
			if (!Thr) continue;

			const int32 CurPri = ::GetThreadPriority(Thr);
			if (CurPri != THREAD_PRIORITY_ERROR_RETURN)
			{
				if (!SavedPoolPriorities.Contains(ThreadId))
				{
					SavedPoolPriorities.Add(ThreadId, CurPri);
				}
				if (CurPri == THREAD_PRIORITY_LOWEST || ::SetThreadPriority(Thr, THREAD_PRIORITY_LOWEST))
				{
					++ActiveLowered;
				}
			}
			::CloseHandle(Thr);
		}

		if (ActiveLowered != LoweredPoolCount)
		{
			LoweredPoolCount = ActiveLowered;
			UE_LOG(LogTemp, Display, TEXT("GameFirst: CalmPools holding %d shader/background pool threads at lowest"), LoweredPoolCount);
		}
	}

	static void UpdatePoolsIfPriorityChanged()
	{
		if (!bCalmPools) return;
		const bool bProcUp = (::GetPriorityClass(::GetCurrentProcess()) == ABOVE_NORMAL_PRIORITY_CLASS);
		if (bProcUp != bLastProcessAboveNormal)
		{
			UpdatePools();
		}
	}
#else
	static void UpdatePools() {}
	static void UpdatePoolsIfPriorityChanged() {}
#endif

	/** Only from normal to above normal and back. Whoever started the game with another priority keeps it. */
	static bool Raise(bool bUp)
	{
#if PLATFORM_WINDOWS
		const HANDLE Game = ::GetCurrentProcess();
		const DWORD From = bUp ? NORMAL_PRIORITY_CLASS : ABOVE_NORMAL_PRIORITY_CLASS, To = bUp ? ABOVE_NORMAL_PRIORITY_CLASS : NORMAL_PRIORITY_CLASS;
		if (::GetPriorityClass(Game) != From) return false;
		if (::SetPriorityClass(Game, To)) return true;
		UE_LOG(LogTemp, Warning, TEXT("GameFirst: Windows said no (%u)"), uint32(::GetLastError()));
#endif
		return false;
	}

	static void Update()
	{
		const bool bUp = bWanted && FApp::HasFocus();
		if (bUp != bRaised)
		{
			if (!bUp || Raise(true))
			{
				if (!bUp) Raise(false);
				bRaised = bUp;
				UE_LOG(LogTemp, Display, TEXT("GameFirst: priority %s"), bUp ? TEXT("above normal") : TEXT("normal"));
			}
		}
		UpdatePoolsIfPriorityChanged();
	}
}

bool FGameFirst::ComesOn()
{
	FString Scenes;
	// Unreal says a game with -benchmark is always in front, even without a window, so films and test tours would raise themselves.
	return !FParse::Value(FCommandLine::Get(), TEXT("SpeedTest="), Scenes) && !FParse::Param(FCommandLine::Get(), TEXT("SpeedTest")) && !FParse::Param(FCommandLine::Get(), TEXT("benchmark"));
}

void FGameFirst::Begin()
{
	if (!IsRunningCommandlet() && !GIsEditor && ComesOn()) Set(true);
}

void FGameFirst::End()
{
	SetCalmPools(false);
	Set(false);
}

void FGameFirst::Set(bool bOn)
{
	using namespace GameFirst;
	check(IsInGameThread());
	if (bOn == bWanted) return;
	bWanted = bOn;
	if (bOn) Ticker = FTSTicker::GetCoreTicker().AddTicker(TEXT("GameFirst"), .25f, [](float) { Update(); return true; });
	else FTSTicker::RemoveTicker(Ticker);
	Update();
}

bool FGameFirst::IsOn() { return GameFirst::bWanted; }

FString FGameFirst::Summary()
{
#if PLATFORM_WINDOWS
	const DWORD Now = ::GetPriorityClass(::GetCurrentProcess());
	return Now == ABOVE_NORMAL_PRIORITY_CLASS ? TEXT("Above normal") : Now == NORMAL_PRIORITY_CLASS ? TEXT("Normal") : TEXT("Something else, set from outside the game");
#else
	return TEXT("Only on Windows");
#endif
}

void FGameFirst::SetCalmPools(bool bOn)
{
	using namespace GameFirst;
	check(IsInGameThread());
	if (bOn == bCalmPools) return;
	bCalmPools = bOn;
	// Refresh at most once every 30 s for any threads spawned later (never in every tick).
	if (bOn) PoolsTicker = FTSTicker::GetCoreTicker().AddTicker(TEXT("GameFirstPools"), 30.f, [](float) { UpdatePools(); return true; });
	else FTSTicker::RemoveTicker(PoolsTicker);
	UpdatePools();
}

bool FGameFirst::IsCalmPoolsOn() { return GameFirst::bCalmPools; }

FString FGameFirst::PoolsSummary()
{
#if PLATFORM_WINDOWS
	if (!GameFirst::bCalmPools) return TEXT("Off (usual pool priorities)");
	if (::GetPriorityClass(::GetCurrentProcess()) != ABOVE_NORMAL_PRIORITY_CLASS) return TEXT("Standing by (game is at normal priority)");
	return FString::Printf(TEXT("%d shader/background pool threads at lowest"), GameFirst::LoweredPoolCount);
#else
	return TEXT("Only on Windows");
#endif
}

#if PLATFORM_WINDOWS
#include "Windows/HideWindowsPlatformTypes.h"
#endif
