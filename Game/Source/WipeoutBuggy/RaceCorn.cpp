// The corn in a race: it slows down whoever drives into it, everyone lays it flat for the rest of the race, and rivals only take shortcuts that somebody opened.
#include "RaceCorn.h"
#include "MapActors.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Paths.h"
#include "RaceDirector.h"
#include "RaceRival.h"
#include "RaceTrack.h"

void ARaceDirector::LoadCorn()
{
	const FString File = FGameData::Folder() / FString::Printf(TEXT("corn-%s%s.bin.gz"), *Track->TrackName.ToString().ToLower(), Track->BuiltLength > 0.f ? TEXT("long") : TEXT("")); // a longer track has corn of its own, from Tools/stretch_corn.py
	if (!FPaths::FileExists(File) || !Field.Load(File)) return; // most races have none
	for (const FRaceCut& C : Track->Cuts)
	{
		std::vector<float> Way;
		for (const FVector& P : C.Points) { Way.push_back((float)P.X * .01f); Way.push_back((float)P.Y * -.01f); }
		Lanes.Add(Field.Lanes, Field.Stands.GetData(), MoveTemp(Way));
	}
	// A patch asks for the height at five places, and again whenever it goes flat. The ground never moves, so each place is measured once.
	const double High = Track->At(0.f).Z;
	const TSharedRef<TMap<FIntPoint, float>> Known = MakeShared<TMap<FIntPoint, float>>();
	const auto Ground = [this, High, Known](const FVector2f& P)
	{
		const FIntPoint Key(FMath::RoundToInt(P.X * .1f), FMath::RoundToInt(P.Y * .1f));
		if (const float* Z = Known->Find(Key)) return *Z;
		FHitResult Hit;
		const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(P.X, P.Y, High + 5000.), FVector(P.X, P.Y, High - 5000.), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(RaceCorn), true));
		return Known->Add(Key, bHit ? (float)Hit.ImpactPoint.Z : (float)High);
	};
	for (UInstancedStaticMeshComponent* M : Field.Plant(*this, Ground)) CornPlants.Add(M);
}

void ARaceDirector::StandCornUp() { if (Field.IsThere()) Field.StandUp(); Mowers.Reset(); }
void ARaceDirector::OpenShortcuts() { if (Field.IsThere()) { Lanes.OpenAll(Field.Lanes, RaceCorn.LaneWidth * .5f); Field.bLook = true; } }

void ARaceDirector::MowCorn(float Dt)
{
	if (!Field.IsThere()) return;
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	Field.Height = RaceCorn.Height; Field.bShow = RaceCorn.bShow; Field.bStraw = RaceCorn.bStraw;
	// The F1 switch for everything beside the road. Nobody goes through the level for it while it stays as it is.
	static TWeakObjectPtr<UWorld> SceneryIn;
	static bool bSceneryWas = true;
	if (SceneryIn != GetWorld() || bSceneryWas != RaceCorn.bScenery)
	{
		SceneryIn = GetWorld(); bSceneryWas = RaceCorn.bScenery;
		for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It) if (It->IsHidden() == RaceCorn.bScenery) It->SetActorHiddenInGame(!RaceCorn.bScenery);
	}
	Field.Show(Cam ? Cam->GetCameraLocation() : FVector::ZeroVector);
	if (Phase == ERacePhase::Count) return;
	Mowers.SetNum(Racers.Num());
	for (const FRacer& X : Racers)
	{
		FMower& M = Mowers[X.Id];
		const bool bOn = X.State().GroundedWheels > 0 && X.Fall <= 0.f;
		const FVector2f Here(X.Pos.X, X.Pos.Y);
		// The patches under the car are flat already, so look a little ahead, once for each side. Nothing holds a car in the air.
		const FVector Way = X.Actor()->GetActorForwardVector().GetSafeNormal2D() * (X.State().ForwardSpeed < -50.f ? -1.0 : 1.0), Ahead = X.Pos + Way * 520.0, Side = (FVector::UpVector ^ Way) * 100.0;
		const float Thick = bOn ? .5f * CornStands(Ahead - Side) + .5f * CornStands(Ahead + Side) : 0.f;
		// One patch comes after the other, so the change is spread over a few metres.
		M.Through = FMath::FInterpTo(M.Through, FMath::Lerp(1.f, RaceCorn.Leaves, Thick), Dt, 12.f);
		if (X.bPlayer) X.Car->SetThrough(M.Through); else X.Rival->SetThrough(M.Through);
		// Whoever got put somewhere else didn't drive there.
		if (bOn) Field.Mow(M.bOn && FVector2f::Distance(M.From, Here) < 1000.f ? M.From : Here, Here, RaceCorn.LaneWidth * 50.f);
		M.From = Here;
		M.bOn = bOn;
	}
}
