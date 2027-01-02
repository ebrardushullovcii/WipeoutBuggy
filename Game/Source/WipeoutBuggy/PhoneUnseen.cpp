#include "PhoneUnseen.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"
#include "ViewCull.h"

namespace PhoneUnseenLocal
{
	static uint64 CoveredFrame = MAX_uint64;
	static TWeakObjectPtr<const UWorld> CoveredWorld;
	static bool bCachedCovered = false;
	static bool bPrevCovered = false;

	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseenMenu"))) FPhoneUnseen::bMenuStop = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseenOffscreen"))) FPhoneUnseen::bOffscreenSkip = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseenOcclude"))) FPhoneUnseen::bHeightOcclude = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseenRate"))) FPhoneUnseen::bDistantRate = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseenSound"))) FPhoneUnseen::bSoundCull = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneUnseen"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("PhoneUnseen="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("PhoneUnseen"))) return true;
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("PhoneUnseen"), bIni, GGameIni)) return bIni;
#if PLATFORM_IOS
		return true;
#else
		return false;
#endif
	}

	static struct FPreLoadHook
	{
		FPreLoadHook()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&)
			{
				FPhoneUnseen::Refresh();
				CoveredFrame = MAX_uint64;
				CoveredWorld.Reset();
				bCachedCovered = false;
				bPrevCovered = false;
				FPhoneUnseen::StatMenuStopped = 0;
				FPhoneUnseen::StatOffscreenSkipped = 0;
				FPhoneUnseen::StatHeightOccluded = 0;
				FPhoneUnseen::StatRateReused = 0;
				FPhoneUnseen::StatSoundsDropped = 0;
			});
		}
	} PreLoadHookInstance;

	/** F1 > Phone Unseen: live switches and tunables for phone-only unseen visual & audio skipping. */
	static FTunePageMaker Page(TEXT("Phone Unseen"), 55, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Skip unseen visual & audio work (phone)"), "PhoneUnseenOn",
			[] { return FPhoneUnseen::On(); },
			[](bool b) { FPhoneUnseen::Mode = b ? 1 : 0; FPhoneUnseen::Refresh(); })
			.Starts(FPhoneUnseen::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Stop eye-only work behind covering menus"), "PhoneUnseenMenu",
			[] { return FPhoneUnseen::bMenuStop; },
			[](bool b) { FPhoneUnseen::bMenuStop = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Skip off-screen looks & catch up by clock"), "PhoneUnseenOffscreen",
			[] { return FPhoneUnseen::bOffscreenSkip; },
			[](bool b) { FPhoneUnseen::bOffscreenSkip = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Skip figures hidden behind hills & buildings"), "PhoneUnseenOcclude",
			[] { return FPhoneUnseen::bHeightOcclude; },
			[](bool b) { FPhoneUnseen::bHeightOcclude = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Lower pose & effect rate when tiny in view"), "PhoneUnseenRate",
			[] { return FPhoneUnseen::bDistantRate; },
			[](bool b) { FPhoneUnseen::bDistantRate = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Drop inaudible sounds & cap voices"), "PhoneUnseenSound",
			[] { return FPhoneUnseen::bSoundCull; },
			[](bool b) { FPhoneUnseen::bSoundCull = b; })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("Hard voice cap on phone"), TEXT(""), "PhoneUnseenMaxVoices", 1, 8, 24, 0,
			[] { return double(FPhoneUnseen::MaxVoices); },
			[](double V) { FPhoneUnseen::MaxVoices = FMath::Clamp(FMath::RoundToInt(V), 8, 24); })
			.Starts(16.0).EveryCar();
		P.Number(TEXT("Max spatial sound distance"), TEXT("m"), "PhoneUnseenSoundDist", 5, 40, 120, 0,
			[] { return double(FPhoneUnseen::SoundMaxDistM); },
			[](double V) { FPhoneUnseen::SoundMaxDistM = FMath::Clamp(float(V), 40.f, 120.f); })
			.Starts(90.0).EveryCar();
		P.Number(TEXT("Height-occlusion checks per frame"), TEXT(""), "PhoneUnseenOccBudget", 4, 8, 64, 0,
			[] { return double(FPhoneUnseen::OccludeBudget); },
			[](double V) { FPhoneUnseen::OccludeBudget = FMath::Clamp(FMath::RoundToInt(V), 8, 64); })
			.Starts(24.0).EveryCar();
		P.Number(TEXT("Height-occlusion cache lifetime"), TEXT("s"), "PhoneUnseenOccHold", 0.1, 0.1, 1.0, 1,
			[] { return double(FPhoneUnseen::OccludeHoldSec); },
			[](double V) { FPhoneUnseen::OccludeHoldSec = FMath::Clamp(float(V), 0.1f, 1.0f); })
			.Starts(0.5).EveryCar();
		P.Number(TEXT("Height-occlusion safety margin"), TEXT("cm"), "PhoneUnseenOccMargin", 20, 40, 300, 0,
			[] { return double(FPhoneUnseen::OccludeMarginCm); },
			[](double V) { FPhoneUnseen::OccludeMarginCm = FMath::Clamp(float(V), 40.f, 300.f); })
			.Starts(140.0).EveryCar();
		P.Action(TEXT("Skipped right now"), nullptr, [] { return FPhoneUnseen::Summary(); });
	}, [](UWorld*) { return FPhoneUnseen::PlatformDefault() || Fingers::Has() || FPhoneUnseen::Mode > 0; });
}

bool FPhoneUnseen::PlatformDefault()
{
	return PhoneUnseenLocal::ReadDefault();
}

void FPhoneUnseen::Refresh()
{
	bActive = Mode >= 0 ? (Mode > 0) : PhoneUnseenLocal::ReadDefault();
	bReady = true;
}

FString FPhoneUnseen::Summary()
{
	return FString::Printf(TEXT("menu=%d, off=%d, occ=%d, rate=%d, sfx=%d"),
		StatMenuStopped, StatOffscreenSkipped, StatHeightOccluded, StatRateReused, StatSoundsDropped);
}

bool FPhoneUnseen::IsWorldCovered(const UWorld* World)
{
	using namespace PhoneUnseenLocal;
	if (!MenuStop() || !World)
	{
		if (bPrevCovered && World && CoveredWorld.Get() == World)
		{
			bPrevCovered = false;
			FViewCull::NotifyCameraCut(World, 2, false);
		}
		return false;
	}
	if (CoveredFrame == GFrameCounter && CoveredWorld.Get() == World)
	{
		return bCachedCovered;
	}

	bool bCovered = false;
	if (const UGameViewportClient* VP = World->GetGameViewport(); VP && VP->bDisableWorldRendering)
	{
		bCovered = true;
	}
	if (!bCovered)
	{
		if (const ARoundController* Ctrl = Cast<ARoundController>(UGameplayStatics::GetPlayerController(World, 0)))
		{
			const SMenuScreens* Menu = Ctrl->Menu();
			const bool bShows = Menu && Menu->ShowsPicture(); // the picture page: plants, details and shadows change right beside it
			if (Menu && Menu->IsOpen() && !bShows)
			{
				const EMenu OpenPage = Menu->Current();
				if (Menu->CoversWorld() || OpenPage == EMenu::Pause || OpenPage == EMenu::Book || OpenPage == EMenu::Settings)
				{
					bCovered = true;
				}
			}
			if (!bCovered && !bShows)
			{
				if (const ARoundGame* Round = Ctrl->GetRound())
				{
					// Keep the world updating behind the runaway chest, which animates live while its cards are open.
					if ((Round->IsPicking() && ASurprises::Header(*Round) == nullptr) || (Round->IsPaused() && !Round->IsBuilding()))
					{
						bCovered = true;
					}
				}
			}
		}
	}

	const bool bSameWorld = (CoveredWorld.Get() == World);
	if (bSameWorld && bPrevCovered && !bCovered)
	{
		// Menu just closed: force a 2-frame view-cull wake so every figure, tower, and effect refreshes immediately.
		FViewCull::NotifyCameraCut(World, 2, false);
	}
	CoveredFrame = GFrameCounter;
	CoveredWorld = World;
	bCachedCovered = bCovered;
	bPrevCovered = bCovered;
	StatMenuStopped = bCovered ? 1 : 0;
	return bCovered;
}
