#include "PhonePace.h"
#include "CrowdFast.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"

#if __has_include("WildMoving.h")
#include "WildMoving.h"
#define WB_HAS_WILD_MOVING 1
#else
#define WB_HAS_WILD_MOVING 0
#endif

namespace PhonePaceLocal
{
	static constexpr float Step60 = 1.f / 60.f;

	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoPace")) || FParse::Param(Cmd, TEXT("NoPhonePace"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("Pace="), Val)) return Val > 0;
		if (FParse::Value(Cmd, TEXT("PhonePace="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("Pace")) || FParse::Param(Cmd, TEXT("PhonePace"))) return true;
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("PhonePace"), bIni, GGameIni)) return bIni;
#if PLATFORM_IOS
		return true;
#else
		return false;
#endif
	}

	static bool ReadWildBetween()
	{
		// Safe lookup: when WildPicture plugin is absent, CVar does not exist -> 0.
		static IConsoleVariable* WildBetweenVar = nullptr;
		if (!WildBetweenVar) WildBetweenVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.BetweenFrame"));
		return WildBetweenVar && WildBetweenVar->GetInt() != 0;
	}

	static void SyncWildMoving(bool bSteppedNow, float ShareNow)
	{
#if WB_HAS_WILD_MOVING
		FWildMoving::bStepped = bSteppedNow;
		FWildMoving::Share = ShareNow;
#else
		(void)bSteppedNow;
		(void)ShareNow;
#endif
	}

	static struct FHooks
	{
		FHooks()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&)
			{
				FPhonePace::Refresh();
				FPhonePace::Reset();
			});
			FWorldDelegates::OnWorldTickStart.AddStatic(&FPhonePace::BeginWorldTick);
		}
	} HooksInstance;

	static FTunePageMaker Page(TEXT("Phone Pace"), 56, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Right now"), [] {}, [] { return FPhonePace::Summary(); }).OnlyShown();
		P.Switch(TEXT("Pace fast frames (60 Hz rules, smooth visuals)"), "PhonePaceOn",
			[] { return FPhonePace::On(); },
			[](bool b) { FPhonePace::Mode = b ? 1 : 0; FPhonePace::Refresh(); if (!b) FPhonePace::Reset(); })
			.Starts(FPhonePace::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Smooth positions & poses on in-between frames"), "PhonePaceSmooth",
			[] { return FPhonePace::bSmoothBetween; },
			[](bool b) { FPhonePace::bSmoothBetween = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Keep world, sound & wall-fade ticks at 60 Hz"), "PhonePaceWorld",
			[] { return FPhonePace::bSkipBetweenWorld; },
			[](bool b) { FPhonePace::bSkipBetweenWorld = b; })
			.Starts(1.0).EveryCar();
	}, [](UWorld*) { return FPhonePace::PlatformDefault() || Fingers::Has() || FPhonePace::Mode > 0 || FPhonePace::IsPacing(); });
}

bool FPhonePace::PlatformDefault()
{
	return PhonePaceLocal::ReadDefault();
}

void FPhonePace::Refresh()
{
	bActive = Mode >= 0 ? (Mode > 0) : PhonePaceLocal::ReadDefault();
	bReady = true;
}

void FPhonePace::Reset()
{
	bFastPace = false;
	bBetween = false;
	bReprojected = false;
	bWildLocked = false;
	bWildRecent = false;
	WildZeroStreak = 2;
	UsualDt = PhonePaceLocal::Step60;
	Accum = 0.f;
	CurStepDt = PhonePaceLocal::Step60;
	CurFrameDt = PhonePaceLocal::Step60;
	LastFullStepDt = PhonePaceLocal::Step60;
	CurAlpha = 1.f;
	CurShare = 1.f;
	FullSteps = 0;
	BetweenSteps = 0;
	LastWorld = nullptr;
	PhonePaceLocal::SyncWildMoving(true, 1.f);
}

void FPhonePace::BeginWorldTick(UWorld* World, ELevelTick, float Dt)
{
	if (!World || !World->IsGameWorld()) return;
	if (World != LastWorld)
	{
		Reset();
		LastWorld = World;
	}

	const bool bReprojNow = PhonePaceLocal::ReadWildBetween();
	bReprojected = bReprojNow;
	if (bReprojNow) bWildRecent = true;

	const float SafeDt = FMath::Clamp(Dt, 0.f, 0.05f);
	CurFrameDt = SafeDt;

	if (World->IsPaused())
	{
		bBetween = false;
		bWildLocked = false;
		WildZeroStreak = 2;
		Accum = 0.f;
		CurStepDt = SafeDt;
		CurAlpha = 1.f;
		CurShare = 1.f;
		PhonePaceLocal::SyncWildMoving(true, 1.f);
		return;
	}

	constexpr float Step = PhonePaceLocal::Step60;
	const float Sample = FMath::Min(SafeDt, 0.034f);
	if (Sample > 0.f)
	{
		// Engage immediately on clearly fast frames (< 14.17 ms = > 70.6 Hz) so 120 fps locks on frame 1,
		// while normal 60 fps jitter (15.6-17.2 ms) stays completely outside the hysteresis band.
		if (Sample < Step * 0.85f) UsualDt = FMath::Min(UsualDt, Sample);
		UsualDt += (Sample - UsualDt) * 0.1f;
	}

	const bool bWantFast = On() && !FCrowdFast::bPrepareSpacing && UsualDt < Step * (bFastPace ? 0.97f : 0.92f);
	if (!bWantFast)
	{
		// At 60 fps and below: gameplay steps every single frame identically to before.
		// IsReprojected() remains independent so WildPicture at 60 fps can still skip pure drawing.
		const float Drain = Accum > 0.f ? FMath::Min(SafeDt + Accum, 0.05f) : SafeDt;
		Accum = 0.f;
		bFastPace = false;
		bBetween = false;
		bWildLocked = false;
		if (!bReprojNow)
		{
			++WildZeroStreak;
			if (WildZeroStreak >= 2) bWildRecent = false;
		}
		else
		{
			WildZeroStreak = 0;
		}
		CurStepDt = Drain;
		LastFullStepDt = FMath::Max(Drain, 0.001f);
		CurAlpha = 1.f;
		CurShare = 1.f;
		++FullSteps;
		PhonePaceLocal::SyncWildMoving(true, 1.f);
		return;
	}

	bFastPace = true;
	if (bReprojNow)
	{
		// Above 65 Hz with WildPicture active: phase-lock so reprojected frames never step gameplay.
		bWildLocked = true;
		WildZeroStreak = 0;
		Accum = FMath::Min(Accum + SafeDt, 0.05f);
		bBetween = true;
		CurStepDt = 0.f;
	}
	else if (bWildLocked && WildZeroStreak == 0)
	{
		// Drawn frame immediately following a reprojected frame: step now so draw and sim stay locked.
		WildZeroStreak = 1;
		const float Total = FMath::Min(Accum + SafeDt, 0.05f);
		CurStepDt = FMath::Abs(Total - Step) < 0.001f ? Step : Total;
		Accum = 0.f;
		bBetween = false;
	}
	else
	{
		++WildZeroStreak;
		if (WildZeroStreak >= 2) { bWildLocked = false; bWildRecent = false; }
		Accum = FMath::Min(Accum + SafeDt, 0.05f);
		if (Accum >= Step - 0.0005f)
		{
			const int32 N = FMath::Max(1, FMath::FloorToInt((Accum + 0.0005f) / Step));
			CurStepDt = float(N) * Step;
			Accum = FMath::Max(Accum - CurStepDt, 0.f);
			if (Accum < 0.0005f) Accum = 0.f;
			bBetween = false;
		}
		else
		{
			CurStepDt = 0.f;
			bBetween = true;
		}
	}

	if (!bBetween)
	{
		LastFullStepDt = FMath::Max(CurStepDt, 0.001f);
		CurAlpha = 1.f;
		++FullSteps;
	}
	else
	{
		CurAlpha = FMath::Clamp(Accum / FMath::Max(LastFullStepDt, Step), 0.f, 1.f);
		++BetweenSteps;
	}
	CurShare = FMath::Clamp(SafeDt / FMath::Max(LastFullStepDt, Step), 0.f, 2.f);
	PhonePaceLocal::SyncWildMoving(!bBetween, CurShare);
}

FString FPhonePace::Summary()
{
	const float Hz = UsualDt > 1e-4f ? 1.f / UsualDt : 0.f;
	return FString::Printf(TEXT("%s (%.0f Hz, full=%llu, between=%llu%s)"),
		IsPacing() ? TEXT("pacing 60 Hz") : TEXT("dormant <= 60 Hz"),
		Hz,
		(unsigned long long)FullSteps,
		(unsigned long long)BetweenSteps,
		bReprojected ? TEXT(", wild") : TEXT(""));
}
