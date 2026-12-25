#include "GameFirst.h"
#include "Containers/Ticker.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include <tlhelp32.h>
#endif

namespace GameFirst
{
	static bool bWanted = false, bRaised = false;
	static bool bCalmPools = false;
	static FTSTicker::FDelegateHandle Ticker;
	static FTSTicker::FDelegateHandle PoolsTicker;

#if PLATFORM_WINDOWS
	static int32 LoweredPoolCount = 0;
	static TMap<uint32, int32> SavedPoolPriorities;
	using FGetThreadDescFn = HRESULT(WINAPI*)(HANDLE, PWSTR*);

	static FGetThreadDescFn ResolveGetThreadDescription()
	{
		static const FGetThreadDescFn Fn = []() -> FGetThreadDescFn
		{
			if (const HMODULE K32 = ::GetModuleHandleW(L"kernel32.dll"))
			{
				return reinterpret_cast<FGetThreadDescFn>(::GetProcAddress(K32, "GetThreadDescription"));
			}
			return nullptr;
		}();
		return Fn;
	}

	/**
	 * Match only non-frame background pools that should never preempt Discord/Sonar/browsers or frame threads
	 * when the game process runs in ABOVE_NORMAL_PRIORITY_CLASS (base 10):
	 *   - PSOPrecompilePool (UE default -1 -> Win pri 9) -> THREAD_PRIORITY_LOWEST (-2 -> Win pri 8)
	 *   - IOThreadPool      (UE default +1 -> Win pri 11)-> THREAD_PRIORITY_LOWEST (-2 -> Win pri 8)
	 *   - FAsyncLoadingThread / IoDispatcher / IoService (0 -> 10) -> THREAD_PRIORITY_LOWEST (-2 -> Win pri 8)
	 *   - BackgroundThreadPool (UE default -2 -> Win pri 8) -> THREAD_PRIORITY_IDLE (-15 -> Win pri 1)
	 * Never touches GameThread, RenderThread, RHIThread, RHISubmissionThread, or TaskGraph workers.
	 */
	static bool ShouldLowerPoolThread(const TCHAR* ThreadName, int32& OutTargetPriority)
	{
		if (!ThreadName || !*ThreadName) return false;
		if (FCString::Strnicmp(ThreadName, TEXT("BackgroundThreadPool"), 20) == 0)
		{
			OutTargetPriority = THREAD_PRIORITY_IDLE;
			return true;
		}
		if (FCString::Strnicmp(ThreadName, TEXT("PSOPrecompilePool"), 17) == 0
			|| FCString::Strnicmp(ThreadName, TEXT("IOThreadPool"), 12) == 0
			|| FCString::Stricmp(ThreadName, TEXT("FAsyncLoadingThread")) == 0
			|| FCString::Stricmp(ThreadName, TEXT("IoDispatcher")) == 0
			|| FCString::Stricmp(ThreadName, TEXT("IoService")) == 0)
		{
			OutTargetPriority = THREAD_PRIORITY_LOWEST;
			return true;
		}
		return false;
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
		if (!bCalmPools || !bProcessAboveNormal)
		{
			RestorePoolPriorities();
			return;
		}
		const FGetThreadDescFn GetDesc = ResolveGetThreadDescription();
		if (!GetDesc) return;

		const DWORD SelfPid = ::GetCurrentProcessId();
		const HANDLE Snap = ::CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
		if (Snap == INVALID_HANDLE_VALUE) return;

		int32 ActiveLowered = 0;
		THREADENTRY32 Entry;
		Entry.dwSize = sizeof(Entry);
		if (::Thread32First(Snap, &Entry))
		{
			do
			{
				if (Entry.th32OwnerProcessID != SelfPid) continue;
				const HANDLE Thr = ::OpenThread(THREAD_QUERY_LIMITED_INFORMATION | THREAD_SET_LIMITED_INFORMATION, FALSE, Entry.th32ThreadID);
				if (!Thr) continue;

				PWSTR Desc = nullptr;
				if (SUCCEEDED(GetDesc(Thr, &Desc)) && Desc)
				{
					int32 TargetPri = THREAD_PRIORITY_LOWEST;
					if (ShouldLowerPoolThread(Desc, TargetPri))
					{
						const int32 CurPri = ::GetThreadPriority(Thr);
						if (CurPri != THREAD_PRIORITY_ERROR_RETURN)
						{
							if (!SavedPoolPriorities.Contains(Entry.th32ThreadID))
							{
								SavedPoolPriorities.Add(Entry.th32ThreadID, CurPri);
							}
							if (CurPri == TargetPri || ::SetThreadPriority(Thr, TargetPri))
							{
								++ActiveLowered;
							}
						}
					}
					::LocalFree(Desc);
				}
				::CloseHandle(Thr);
			} while (::Thread32Next(Snap, &Entry));
		}
		::CloseHandle(Snap);

		if (ActiveLowered != LoweredPoolCount)
		{
			LoweredPoolCount = ActiveLowered;
			UE_LOG(LogTemp, Display, TEXT("GameFirst: CalmPools holding %d background pool threads below normal"), LoweredPoolCount);
		}
	}
#else
	static void UpdatePools() {}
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
		UpdatePools();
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
	if (bOn) PoolsTicker = FTSTicker::GetCoreTicker().AddTicker(TEXT("GameFirstPools"), 1.f, [](float) { UpdatePools(); return true; });
	else FTSTicker::RemoveTicker(PoolsTicker);
	UpdatePools();
}

bool FGameFirst::IsCalmPoolsOn() { return GameFirst::bCalmPools; }

FString FGameFirst::PoolsSummary()
{
#if PLATFORM_WINDOWS
	if (!GameFirst::bCalmPools) return TEXT("Off (usual pool priorities)");
	if (::GetPriorityClass(::GetCurrentProcess()) != ABOVE_NORMAL_PRIORITY_CLASS) return TEXT("Standing by (game is at normal priority)");
	return FString::Printf(TEXT("%d background pool threads held below normal"), GameFirst::LoweredPoolCount);
#else
	return TEXT("Only on Windows");
#endif
}

#if PLATFORM_WINDOWS
#include "Windows/HideWindowsPlatformTypes.h"
#endif
