#include "Fingers.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "Misc/Parse.h"
#include "TunePanel.h"
#include "UnrealClient.h"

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
	bool Drive() { return Used() && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsGamepadAttached(); }
	void Note(bool bPad) { bPadLast = bPad; }

	bool Three(const APlayerController& Who, int32 Index, ETouchType::Type Type)
	{
		static TSet<int32> Down;
		static double Since = -1.;
		if (Type == ETouchType::Began) Down.Add(Index); else if (Type == ETouchType::Ended) Down.Remove(Index);
		if (Down.Num() < 3) { Since = -1.; return false; }
		if (Since < 0.) { Since = FPlatformTime::Seconds(); return true; }
		// Once per hold. A finger never lies so still that no news comes from it.
		if (Since < 1e9 && FPlatformTime::Seconds() - Since > 1.)
		{
			Since = 1e18;
			UTunePanel* F1 = Who.GetGameInstance() ? Who.GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
			UTunePanel::KeysOn() = true;
			if (F1) F1->Key(EKeys::F1);
		}
		return true;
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
