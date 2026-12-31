#include "Fingers.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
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
