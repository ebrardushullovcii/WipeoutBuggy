// A longer race without a new track. See FRaceFeel::bFast.
//
// Faster cars finish sooner, and jumps that fit 60 km/h are over in a blink at 90. So a track that is ready for it gets bigger as a whole while it loads: everything moves apart and grows by
// the same share, the road, its bends, gaps and landings too. Things smaller than 4 m keep their size and only move, so posts, cones and people still look right next to a car.
// Only races do this, and only with faster races switched on. -RaceStretch=1.3 does it for any track, for films and measuring. What stands in metres in the tables of other tracks,
// such as belts and corn, doesn't move along yet.
#include "RaceFeel.h"
#include "RaceTrack.h"

#if !defined(WB_HARNESS)
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"

namespace RaceStretch
{
	/** Things smaller than this keep their size, in cm. */
	constexpr double Small = 400.;

	static void Track(ARaceTrack& T, float By)
	{
		const auto Far = [By](TArray<float>& List) { for (float& V : List) V *= By; };
		for (FVector& P : T.Points) P *= By;
		for (FVector& P : T.Boxes) P *= By;
		for (FTransform& G : T.Grid) G.SetLocation(G.GetLocation() * By);
		Far(T.Half); Far(T.Shoulder); Far(T.Lips); Far(T.Gaps); Far(T.Bridges);
		T.Step *= By; T.First *= By; T.Length *= By; T.Lap *= By; T.LapFrom *= By;
		for (FRaceCut& C : T.Cuts) { C.Start *= By; C.End *= By; C.Length *= By; Far(C.Half); for (FVector& P : C.Points) P *= By; }
	}

	static void World(UWorld* W)
	{
		if (!W || !W->IsGameWorld()) return;
		FRaceFeel::GiveBack();
		FRaceFeel::LongerNow = 1.f;
		FRaceFeel::Road = nullptr;
		ARaceTrack* Road = nullptr;
		for (TActorIterator<ARaceTrack> It(W); It; ++It) Road = *It;
		if (!Road) return;
		FRaceFeel::Road = Road;
		const float Asked = FRaceFeel::NextLonger;
		FRaceFeel::NextLonger = 0.f;
		// A track that was made longer for good, by Tools/stretch_race.py, only says so.
		if (Road->BuiltLength > 0.f) { FRaceFeel::LongerNow = Road->Length / Road->BuiltLength; return; }
		float By = Asked > 0.f ? Asked : FRaceFeel::LongerFor(Road->TrackName);
		FParse::Value(FCommandLine::Get(), TEXT("RaceStretch="), By);
		if (By <= 0.5f || By > 3.f || FMath::IsNearlyEqual(By, 1.f)) return;
		int32 Count = 0;
		for (TActorIterator<AActor> It(W); It; ++It)
		{
			USceneComponent* Root = It->GetRootComponent();
			if (!Root || It->GetAttachParentActor() || It->IsA<APawn>()) continue;
			const bool bSmall = It->GetComponentsBoundingBox(true).GetSize().GetMax() < Small;
			It->UnregisterAllComponents();
			Root->SetRelativeLocation_Direct(Root->GetRelativeLocation() * By);
			if (!bSmall) Root->SetRelativeScale3D_Direct(Root->GetRelativeScale3D() * By);
			It->RegisterAllComponents();
			++Count;
		}
		for (TActorIterator<ADriveMap> It(W); It; ++It)
		{
			It->WaterLevel *= By; It->PlayMin *= By; It->PlayMax *= By;
			It->Start.SetLocation(It->Start.GetLocation() * By);
			for (FTransform& R : It->Recovery) R.SetLocation(R.GetLocation() * By);
		}
		Track(*Road, By);
		FRaceFeel::LongerNow = By;
		UE_LOG(LogTemp, Display, TEXT("RaceStretch: %d things and the road, %.2f times as big. The race is %.0f m long now"), Count, By, Road->Length);
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FWorldDelegates::OnWorldInitializedActors.AddLambda([](const FActorsInitializedParams& P) { World(P.World); }); });
}
#endif
