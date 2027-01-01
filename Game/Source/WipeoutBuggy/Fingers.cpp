#include "Fingers.h"
#include "PhoneApp.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "Misc/Parse.h"
#include "Templates/Greater.h"
#include "TunePanel.h"
#include "UnrealClient.h"
#if __has_include("Phone.h") // comes with the iPhone build
#include "Phone.h"
#define FINGERS_PHONE 1
#else
#define FINGERS_PHONE 0
#endif

namespace Fingers
{
	static bool bPadLast = false;

	bool Has()
	{
#if PLATFORM_IOS
		return true;
#else
		static const bool bFake = FParse::Param(FCommandLine::Get(), TEXT("faketouches"));
		return bFake;
#endif
	}

	bool Used() { return Has() && !bPadLast; }
	bool Drive() { return Used() && !FPhoneApp::HasPad(); }
	void Note(bool bPad) { bPadLast = bPad; }

	void OpenF1(const APlayerController* Who)
	{
		UTunePanel* F1 = Who && Who->GetGameInstance() ? Who->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
		UTunePanel::KeysOn() = true;
		if (F1) F1->Key(EKeys::F1);
	}

	/** When each finger landed. */
	static TMap<int32, double> ThreeDown;
	static double ThreeSince = -1.;

	void Reset()
	{
		ThreeDown.Reset();
		ThreeSince = -1.;
	}

	bool Three(const APlayerController& Who, int32 Index, ETouchType::Type Type)
	{
		if (Type == ETouchType::Began) ThreeDown.Add(Index, FPlatformTime::Seconds()); else if (Type == ETouchType::Ended) ThreeDown.Remove(Index);
		if (ThreeDown.Num() < 3) { ThreeSince = -1.; return false; }
		if (ThreeSince < 0.)
		{
			// Only three that land together. Two thumbs that play and the hand that holds the phone are three as well, and those must go on driving.
			TArray<double> When; ThreeDown.GenerateValueArray(When); When.Sort(TGreater<>());
			if (Type != ETouchType::Began || When[0] - When[2] > .35) return false;
		}
		if (ThreeSince < 0.) { ThreeSince = FPlatformTime::Seconds(); return true; }
		// Once per hold. A finger never lies so still that no news comes from it.
		if (ThreeSince < 1e9 && FPlatformTime::Seconds() - ThreeSince > 1.)
		{
			ThreeSince = 1e18;
			OpenF1(&Who);
		}
		return true;
	}

	FName PlaceKey(int32 Which, int32 Axis) { return FName(*FString::Printf(TEXT("tplace%d%s"), Which, Axis ? TEXT("y") : TEXT("x"))); }

	void Buzz(EBuzz How)
	{
		if (!Has() || !FGameSettings::Get().Num("tbuzz") || FGameSettings::Live.Vibration < .05f) return;
		// Many at once would only be a hum.
		static double Last = -1.; static EBuzz Was = EBuzz::Tick;
		const double Now = FPlatformTime::Seconds();
		if (Now - Last < (How > Was ? .03 : .09)) return;
		Last = Now; Was = How;
#if FINGERS_PHONE
		// How strong each one is, next to each other. The setting for vibration makes all of them softer.
		const float Much = FMath::Clamp(FGameSettings::Live.Vibration / .7f, .2f, 1.f);
		if (How == EBuzz::Tick) Phone::Tap(Phone::ETap::Light, .7f * Much);
		else if (How == EBuzz::Bump) Phone::Tap(Phone::ETap::Medium, .8f * Much);
		else if (How == EBuzz::Thump) Phone::Tap(Phone::ETap::Heavy, Much);
		else Phone::Tap(Phone::ETap::Good);
#endif
	}

	FMargin Safe()
	{
		if (!Has()) return FMargin(0.f);
#if PLATFORM_IOS
		FDisplayMetrics M;
		FSlateApplication::Get().GetCachedDisplayMetrics(M);
		return FMargin(M.TitleSafePaddingSize.X, M.TitleSafePaddingSize.Y, M.TitleSafePaddingSize.Z, M.TitleSafePaddingSize.W);
#else
		// As on a 16 Pro Max held sideways: 62 points at both ends and 21 below, of 440.
		const FViewport* V = GEngine && GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr;
		const float Y = V ? V->GetSizeXY().Y : 1320.f;
		return FMargin(Y * .141f, 0.f, Y * .141f, Y * .048f);
#endif
	}
}
