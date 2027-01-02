// Shadows are drawn afresh, once, after a setting changed that decides which things cast one, and once a second into every level.
//
// Virtual shadow maps keep the shadows of things that stand still and redraw them only when something moves there. After the shadow quality went
// down and came back, the shadows that had been left out meanwhile stayed missing: four on the Coast after "r.ShadowQuality" 0 or 1 and back to 5,
// and the same after F1's "Overall quality preset" alone. Unreal has no command that empties what the shadow maps keep, but a light that is set up
// again starts with nothing kept.
//
// This looks at the settings themselves once a picture instead of at who sets them, so the menu's quality, an F1 line, Fast mode and the console
// all count. Setting the lights up again costs one longer picture, so it must never come from play: a fight and the merged_crowd scene log none
// of the "draw their shadows afresh" lines below.
//
// A level's first pictures keep shadows too, and they are drawn before the level has swapped its pieces: the lighter paints go on when the level
// opens and again at 0.1 and at 1 second (OnePaint.cpp). On the Coast four shadows of pieces that had gone stayed on the ground from the start.
// So the lights are also set up again once in the picture of that last swap. The loading screen is still up then, because it waits for
// this (Settle.cpp): it counts real seconds and this counts the game's, so a fast PC could be ready before. After that this costs nothing.
#include "FreshShadows.h"
#include "PhoneQuickStart.h"
#include "CoreMinimal.h"
#include "Components/LightComponent.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "UObject/UObjectIterator.h"

namespace FreshShadowsLocal
{
	static const TCHAR* const Names[] = { TEXT("r.ShadowQuality"), TEXT("sg.ShadowQuality"), TEXT("r.Shadow.RadiusThreshold") };
	static IConsoleVariable* Vars[UE_ARRAY_COUNT(Names)] = {};
	static float Last[UE_ARRAY_COUNT(Names)] = {};
	static bool bKnown = false;
	/** The last of the lighter paints' looks while the loading screen is up. They look once more at 4 seconds, in the middle of play, which is too late for this. */
	static constexpr float StartIsOver = 1.f;
	static TWeakObjectPtr<UWorld> Started;

	/** True once per level, in the picture in which its start is over. */
	static bool StartJustOver()
	{
		UWorld* World = GWorld;
		if (!World || !World->IsGameWorld() || Started == World || !World->HasBegunPlay() || World->GetTimeSeconds() <= StartIsOver) return false; // game time, like the swaps' own timers
		Started = World;
		return FFreshShadows::bAtStart;
	}

	static void Look()
	{
		const TCHAR* Changed = StartJustOver() ? TEXT("the pieces of the level's start") : nullptr;
		for (int32 i = 0; i < UE_ARRAY_COUNT(Names); ++i)
		{
			if (!Vars[i]) Vars[i] = IConsoleManager::Get().FindConsoleVariable(Names[i]);
			if (!Vars[i]) continue;
			const float Now = Vars[i]->GetFloat();
			if (bKnown && Now != Last[i]) Changed = Names[i];
			Last[i] = Now;
		}
		bKnown = true;
		if (!Changed) return;
		int32 Lights = 0;
		for (TObjectIterator<ULightComponent> It; It; ++It)
		{
			if (!It->IsRegistered() || !It->CastShadows || !It->GetWorld() || !It->GetWorld()->IsGameWorld()) continue;
			It->MarkRenderStateDirty();
			++Lights;
		}
		UE_LOG(LogTemp, Display, TEXT("FreshShadows: %s changed, so %d lights draw their shadows afresh"), Changed, Lights);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddLambda([] { FCoreDelegates::OnEndFrame.AddStatic(&Look); }); });
}

bool FFreshShadows::StartPending()
{
	if (FPhoneQuickStart::FastSettle())
	{
		// FreshShadows works around cached Virtual Shadow Maps; mobile CSM redraws shadows every frame and never needs a 1 s wait.
		static IConsoleVariable* VsmVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable"));
		if (!VsmVar || VsmVar->GetInt() <= 0) return false;
	}
	const UWorld* World = GWorld;
	return bAtStart && World && World->IsGameWorld() && World->HasBegunPlay() && FreshShadowsLocal::Started != World;
}
