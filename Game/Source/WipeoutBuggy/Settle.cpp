#include "Settle.h"
#include "FirstLook.h"
#include "FreshShadows.h"
#include "PhoneQuickStart.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CString.h"
#include "Misc/Parse.h"

bool FSettle::HasPlayer()
{
	static const bool bForced = FParse::Param(FCommandLine::Get(), TEXT("Settle"));
	static const bool bTest = IsRunningCommandlet() || FApp::IsUnattended() || FApp::IsBenchmarking() || FCString::Stristr(FCommandLine::Get(), TEXT("Test=")) != nullptr;
	return bForced || (!bTest && FApp::CanEverRender());
}

void FSettle::Begin(bool bWorld)
{
	// On phone quick-start, 2D menus cover the world (bDisableWorldRendering=true), so never hold them behind a 3D settle wait.
	if (FPhoneQuickStart::FastSettle() && !bWorld)
	{
		bUp = false;
		FShaderPrep::Drop();
		Shaders = FShaderPrep();
		return;
	}
	bUp = bOn && Most > 0.f && HasPlayer();
	// For tests: a slow computer needs more than two seconds for its first picture alone.
	static const bool bAsked = FParse::Value(FCommandLine::Get(), TEXT("SettleMost="), Most);
	(void)bAsked;
	Began = Last = SmoothSince = FPlatformTime::Seconds();
	Slow = 0; Longest = 0.0; Seen = 0;
	FShaderPrep::Drop();
	Shaders = FShaderPrep();
	if (bUp && bWorld) Shaders.Begin();
}

bool FSettle::Step(const FString& Where)
{
	if (!bUp) return false;
	// The level has shown its first picture, so Unreal knows what the camera sees. That wait is this screen's job and no slow picture, and it doesn't count towards Most.
	if (++Seen == 2) { const double Waited = FFirstLook::Behind(Where); Began += Waited; Last += Waited; SmoothSince += Waited; }
	// The shaders come first, and how long that takes is up to the computer. Only then the pictures can run smoothly.
	if (Seen >= 2 && Shaders.Step(Where)) { Began = Last = SmoothSince = FPlatformTime::Seconds(); return false; }
	const double Now = FPlatformTime::Seconds(), Took = (Now - Last) * 1000.0;
	Last = Now;
	Longest = FMath::Max(Longest, Took);
	const bool bFast = FPhoneQuickStart::FastSettle();
	// At 30 fps (33.33 ms/frame on a warm/idle phone), SlowMs=33.0 tripped on every single frame and forced a full 3 s timeout.
	const float EffectiveSlowMs = bFast ? FMath::Max(SlowMs, 38.f) : SlowMs;
	const float SmoothTarget = bFast ? FMath::Min(SmoothFor, FPhoneQuickStart::SettleSmoothSec) : SmoothFor;
	const float MostTarget = bFast ? FMath::Min(Most, FPhoneQuickStart::SettleMostSec) : Most;
	if (Took > EffectiveSlowMs) { ++Slow; SmoothSince = Now; }
	if (Now - SmoothSince < SmoothTarget && Now - Began < MostTarget) return false;
	// The shadows are drawn afresh at one second of the game's time. A fast PC is smooth before that, and after one very long picture Most is over before it. A second more is always enough.
	if (FFreshShadows::StartPending() && Now - Began < MostTarget + 1.0) return false;
	bUp = false;
	LastSeconds = float(Now - Began); LastSlow = Slow; LastLongest = float(Longest);
	FPhoneQuickStart::NoteSettleDone(FFirstLook::LastMs, FShaderPrep::LastSeconds * 1000.0, LastSeconds * 1000.0);
	UE_LOG(LogTemp, Display, TEXT("Settle: the loading screen of %s stayed up for %.2f s more. Behind it were %d pictures over %.0f ms, the longest took %.0f ms"), *Where, LastSeconds, LastSlow, EffectiveSlowMs, LastLongest);
	return true;
}
