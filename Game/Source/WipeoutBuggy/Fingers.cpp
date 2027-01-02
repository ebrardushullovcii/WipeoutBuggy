#include "Fingers.h"
#include "PhoneApp.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Framework/Application/SlateUser.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "Misc/Parse.h"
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
		if (Phone::Is()) return true;
		static const bool bFake = FParse::Param(FCommandLine::Get(), TEXT("faketouches"));
		return bFake;
	}

	bool Used() { return Has() && !bPadLast; }
	bool Drive() { return Used() && !FPhoneApp::HasPad(); }
	void Note(bool bPad) { bPadLast = bPad; }

	bool MayF1() { return UTunePanel::KeysOn(); }

	void OpenF1(const APlayerController* Who)
	{
		if (!MayF1()) return;
		UTunePanel* F1 = Who && Who->GetGameInstance() ? Who->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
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

#if PLATFORM_IOS
	/** Slate has a touch from before its start reaches the game until its end or cancel. */
	static bool SlateHas(int32 Index)
	{
		struct FAsk : FSlateUser { static bool IsThere(const FSlateUser& Who, int32 Touch) { return (Who.*&FAsk::IsTouchPointerActive)(Touch); } };
		const TSharedPtr<const FSlateUser> User = FSlateApplication::IsInitialized() ? FSlateApplication::Get().GetUser(0) : nullptr;
		return User && FAsk::IsThere(*User, Index);
	}
	/** The last finger that landed was there. If not, Slate counts them for somebody else, and nobody may be dropped for that. */
	static bool bSlateCounts = false;
#endif

	bool IsTouchActive(int32 Index)
	{
#if PLATFORM_IOS
#if !UE_BUILD_SHIPPING
		FString Script;
		static const bool bScripted = FParse::Value(FCommandLine::Get(), TEXT("FingerPlay="), Script);
		if (bScripted) return true;
#endif
		return !bSlateCounts || SlateHas(Index);
#else
		(void)Index;
		return true;
#endif
	}

	bool Three(const APlayerController& Who, int32 Index, ETouchType::Type Type)
	{
		const bool bMay = MayF1();
#if PLATFORM_IOS
		if (Type == ETouchType::Began) bSlateCounts = SlateHas(Index); // every finger on the game comes by here first
#endif
		if (Type == ETouchType::Began) ThreeDown.Add(Index, FPlatformTime::Seconds()); else if (Type == ETouchType::Ended) ThreeDown.Remove(Index);
		TArray<int32, TInlineAllocator<4>> Dead;
		for (const TPair<int32, double>& P : ThreeDown) if (P.Key != Index && !IsTouchActive(P.Key)) Dead.Add(P.Key);
		for (const int32 D : Dead) ThreeDown.Remove(D);
		if (!bMay || ThreeDown.Num() < 3) { ThreeSince = -1.; return false; } // without F1 three fingers mean nothing else than three fingers
		if (ThreeSince < 0.)
		{
			// Only three that land together. Two thumbs that play and the hand that holds the phone are three as well, and those must go on driving.
			TArray<double> When; ThreeDown.GenerateValueArray(When); When.Sort([](double A, double B) { return A > B; });
			if (Type != ETouchType::Began || When[0] - When[2] > .35) return false;
		}
		if (ThreeSince < 0.) { ThreeSince = FPlatformTime::Seconds(); return true; }
		// Once per hold. A finger never lies so still that no news comes from it.
		if (ThreeSince < 1e9 && FPlatformTime::Seconds() - ThreeSince > 1.)
		{
			Reset();
			OpenF1(&Who);
		}
		return true;
	}

	FName PlaceKey(int32 Which, int32 Axis) { return FName(*FString::Printf(TEXT("tplace%d%s"), Which, Axis ? TEXT("y") : TEXT("x"))); }

	bool CanBuzz() { return Has() && FGameSettings::Get().Num("tbuzz") != 0; }

	void Buzz(EBuzz How)
	{
		if (!CanBuzz()) return;
		// Many at once would only be a hum.
		static double Last = -1.; static EBuzz Was = EBuzz::Tick;
		const double Now = FPlatformTime::Seconds();
		if (Now - Last < (How > Was ? .03 : .09)) return;
		Last = Now; Was = How;
#if FINGERS_PHONE
		// Touch haptics have their own switch (tbuzz); the gamepad rumble slider (vib) is hidden whenever no controller is attached.
		if (How == EBuzz::Tick) Phone::Tap(Phone::ETap::Light, .7f);
		else if (How == EBuzz::Bump) Phone::Tap(Phone::ETap::Medium, .8f);
		else if (How == EBuzz::Thump) Phone::Tap(Phone::ETap::Heavy, 1.f);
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

	bool InBezel(FVector2f Pixels, int32 ViewW)
	{
		if (!Has() || ViewW <= 0) return false;
		const FMargin S = Safe();
		return (S.Left > 1.f && Pixels.X < S.Left * .7f) || (S.Right > 1.f && Pixels.X > ViewW - S.Right * .7f);
	}
}
