// The corn in a race: it slows down whoever drives into it, everyone lays it flat for the rest of the race, and rivals only take shortcuts that somebody opened.
#include "RaceCorn.h"
#include "MapActors.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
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
	if (Track->BuiltLength <= 0.f || Track->Laps() < 2) return;
	// Same paint as RaceMarks, one batch for the whole field and no ground queries.
	UStaticMesh* Plane = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Plane.Plane")).TryLoad());
	UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	const UStaticMesh* Straw = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Corn/Plants/CornFlat_LOD0.CornFlat_LOD0")).TryLoad());
	if (!Plane || !Paint || !Straw) return;
	StrawTop = float(Straw->GetBoundingBox().Max.Z) + 1.5f;
	CornTracks = NewObject<UInstancedStaticMeshComponent>(this);
	CornTracks->bDisableCollision = true;
	CornTracks->SetupAttachment(GetRootComponent());
	CornTracks->SetStaticMesh(Plane);
	CornTracks->SetMaterial(0, Paint);
	CornTracks->SetNumCustomDataFloats(5);
	CornTracks->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	CornTracks->SetGenerateOverlapEvents(false);
	CornTracks->SetCanEverAffectNavigation(false);
	CornTracks->SetCastShadow(false);
	CornTracks->SetCullDistances(8500, 11000);
	CornTracks->SetVisibility(false);
	CornTracks->RegisterComponent();
}

void ARaceDirector::StandCornUp()
{
	if (Field.IsThere()) Field.StandUp();
	Mowers.Reset();
	CornPrints.Reset();
	PrintedCells.Reset();
	if (CornTracks) { CornTracks->ClearInstances(); CornTracks->SetVisibility(false); }
}
void ARaceDirector::OpenShortcuts() { if (Field.IsThere()) { Lanes.OpenAll(Field.Lanes, RaceCorn.LaneWidth * .5f); Field.bLook = true; } }

void ARaceDirector::RecordCornTracks(FMower& M, const FRacer& X)
{
	const FBuggyWheelState* Rear = X.State().Wheels + 2;
	const auto InStraw = [this](const FVector& P)
	{
		const int32 Cell = Field.Of(FVector2f(P.X, P.Y));
		return Cell >= 0 && Field.Stands[Cell] && Field.Lanes.IsFlat(Cell);
	};
	if (!Rear[0].bGrounded || !Rear[1].bGrounded || X.Fall > 0.f || X.Down > 0.f ||
		!InStraw(Rear[0].Contact) || !InStraw(Rear[1].Contact))
	{
		M.bRecording = false;
		return;
	}
	const FVector A = (M.Wheels[0] + M.Wheels[1]) * .5, B = (Rear[0].Contact + Rear[1].Contact) * .5;
	const double Span = FVector::DistSquared(A, B);
	if (M.bRecording && Span < 240. * 240.) return;
	// Never join two sides of a reset, a jump or a strip of road. The first pair
	// through a patch wins, so eight cars sharing a cut leave a readable trail.
	if (M.bRecording && Span < 450. * 450.)
	{
		const FVector Mid = (A + B) * .5;
		const int32 Cell = Field.Of(FVector2f(Mid.X, Mid.Y));
		if (InStraw(Mid) && !PrintedCells.Contains(Cell))
		{
			PrintedCells.Add(Cell);
			for (int32 i = 0; i < 2; ++i)
			{
				const FVector Way = Rear[i].Contact - M.Wheels[i], Up = Rear[i].Normal;
				if (Way.SizeSquared() < 100. || Up.Z < .65) continue;
				const FVector At = (M.Wheels[i] + Rear[i].Contact) * .5 + Up * StrawTop;
				CornPrints.Add(FTransform(FRotationMatrix::MakeFromXZ(Way, Up).ToQuat(), At, FVector(Way.Size() * .0097, .34, 1.)));
			}
		}
	}
	M.Wheels[0] = Rear[0].Contact;
	M.Wheels[1] = Rear[1].Contact;
	M.bRecording = true;
}

int32 ARaceDirector::ShowCornTracks()
{
	if (!CornTracks) return 0;
	CornTracks->ClearInstances();
	if (CornPrints.IsEmpty()) return 0;
	CornTracks->AddInstances(CornPrints, false, true, false);
	TArray<float> Paint;
	Paint.Reserve(CornPrints.Num() * 5);
	for (int32 i = 0; i < CornPrints.Num(); ++i) Paint.Append({ .29f, .115f, .028f, 0.f, 1.f });
	CornTracks->SetCustomData(0, CornPrints.Num() - 1, Paint, true);
	UE_LOG(LogTemp, Display, TEXT("Race corn: tracks across %d patches"), PrintedCells.Num());
	return PrintedCells.Num();
}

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
	if (CornTracks)
	{
		if (ShownLap > 1 && CornTracks->GetInstanceCount() != CornPrints.Num()) ShowCornTracks();
		const bool bVisible = RaceCorn.bTracks && RaceCorn.bShow && RaceCorn.bStraw && CornTracks->GetInstanceCount() > 0;
		if (CornTracks->IsVisible() != bVisible) CornTracks->SetVisibility(bVisible);
	}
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
		if (CornTracks && ShownLap == 1 && X.Spot.S < Track->LapFrom + Track->Lap) RecordCornTracks(M, X);
		M.From = Here;
		M.bOn = bOn;
	}
}
