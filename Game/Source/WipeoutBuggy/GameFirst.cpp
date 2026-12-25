#include "GameFirst.h"
#include "Containers/Ticker.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#endif

namespace GameFirst
{
	static bool bWanted = false, bRaised = false;
	static FTSTicker::FDelegateHandle Ticker;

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
		if (bUp == bRaised) return;
		if (bUp && !Raise(true)) return;
		if (!bUp) Raise(false);
		bRaised = bUp;
		UE_LOG(LogTemp, Display, TEXT("GameFirst: priority %s"), bUp ? TEXT("above normal") : TEXT("normal"));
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

void FGameFirst::End() { Set(false); }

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

#if PLATFORM_WINDOWS
#include "Windows/HideWindowsPlatformTypes.h"
#endif
