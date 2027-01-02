#include "TankActor.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TankHats.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"

ATankActor::ATankActor()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Static);
}

void ATankActor::BeginPlay()
{
	Super::BeginPlay();
	// tank_parts.json is written by the art import: every moving or changing piece with its pivot, parent and damage states.
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/tank_parts.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	const auto Vec = [](const TSharedPtr<FJsonObject>& O, const TCHAR* K) { const TArray<TSharedPtr<FJsonValue>>* A; return O->TryGetArrayField(K, A) && A->Num() == 3 ? FVector((*A)[0]->AsNumber(), (*A)[1]->AsNumber(), (*A)[2]->AsNumber()) : FVector::ZeroVector; };
	int32 Loaded = 0;
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("parts")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		FPiece P;
		P.Name = O->GetStringField(TEXT("name"));
		P.States = O->GetStringField(TEXT("states"));
		P.Pivot = Vec(O, TEXT("pivot"));
		const TArray<TSharedPtr<FJsonValue>>* Q;
		if (O->TryGetArrayField(TEXT("rest"), Q) && Q->Num() == 4) P.Rest = FQuat((*Q)[0]->AsNumber(), (*Q)[1]->AsNumber(), (*Q)[2]->AsNumber(), (*Q)[3]->AsNumber());
		if (O->HasField(TEXT("scale"))) P.Size = Vec(O, TEXT("scale"));
		FString Up;
		if (O->TryGetStringField(TEXT("parent"), Up)) P.Parent = Pieces.IndexOfByPredicate([&Up](const FPiece& Piece) { return Piece.Name == Up; });
		USceneComponent* C;
		UStaticMesh* M = nullptr;
#if PLATFORM_IOS
		M = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/One/Tank/%s.%s"), *P.Name, *P.Name)).TryLoad());
#endif
		if (!M) M = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Tank/%s.%s"), *P.Name, *P.Name)).TryLoad());
		if (M)
		{
			UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(this);
			S->SetStaticMesh(M);
			S->SetCollisionEnabled(ECollisionEnabled::NoCollision); // the map's own tank is still there to drive against, only unseen
			S->SetGenerateOverlapEvents(false);
			S->SetCanEverAffectNavigation(false);
			S->bReceivesDecals = false;
			S->bAffectDynamicIndirectLighting = false;
			S->bAffectDistanceFieldLighting = false;
			C = S; ++Loaded;
		}
		else C = NewObject<USceneComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(P.Parent == INDEX_NONE ? RootComponent.Get() : Pieces[P.Parent].Part.Get());
		C->SetRelativeTransform(FTransform(P.Rest, P.Pivot, P.Size));
		C->RegisterComponent();
		P.Part = C;
		Parts.Add(C);
		Pieces.Add(P);
	}
	if (Loaded)
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
			if (It->GetWorld() == GetWorld() && It->GetOwner() != this && It->GetStaticMesh() && It->GetStaticMesh()->GetName().StartsWith(TEXT("Water_tank"))) It->SetVisibility(false);

	Wave = Piece(TEXT("Water_Wave")); Column = Piece(TEXT("Water_Column")); Goggles = Piece(TEXT("Goggles")); Blink = Piece(TEXT("Blink"));
	NeedleL = Piece(TEXT("Needle_Left")); NeedleR = Piece(TEXT("Needle_Right"));
	Doors[0] = Piece(TEXT("Door_In_Upper")); Doors[1] = Piece(TEXT("Door_Out_Upper")); Doors[2] = Piece(TEXT("Door_In_Lower")); Doors[3] = Piece(TEXT("Door_Out_Lower"));
	Brushes[0] = Piece(TEXT("Brush_Left")); Brushes[1] = Piece(TEXT("Brush_Right"));
	for (int32 i = 0; i < Pieces.Num(); ++i) { if (Pieces[i].Name.Contains(TEXT("_Eye_"))) Eyes.Add(i); if (Pieces[i].Name.Contains(TEXT("_Arm_"))) Arms.Add(i); }

	const auto MarkMoving = [this](int32 Idx) { if (Pieces.IsValidIndex(Idx)) Pieces[Idx].bMoves = true; };
	MarkMoving(Wave); MarkMoving(Column); MarkMoving(Goggles); MarkMoving(Blink);
	MarkMoving(NeedleL); MarkMoving(NeedleR);
	for (const int32 DoorIdx : Doors) MarkMoving(DoorIdx);
	for (const int32 BrushIdx : Brushes) MarkMoving(BrushIdx);
	for (const int32 EyeIdx : Eyes) MarkMoving(EyeIdx);
	for (const int32 ArmIdx : Arms) MarkMoving(ArmIdx);
	bool bPropagated = true;
	while (bPropagated)
	{
		bPropagated = false;
		for (FPiece& PieceItem : Pieces)
		{
			if (!PieceItem.bMoves && Pieces.IsValidIndex(PieceItem.Parent) && Pieces[PieceItem.Parent].bMoves)
			{
				PieceItem.bMoves = true;
				bPropagated = true;
			}
		}
	}
	SyncMobility();
	Reset();
}

void ATankActor::SyncMobility()
{
	if (bStaticSplit)
	{
		// Set static parents before static children so attachment mobility is always valid.
		bool bAnyLeft = true;
		for (int32 Pass = 0; Pass < Pieces.Num() && bAnyLeft; ++Pass)
		{
			bAnyLeft = false;
			for (FPiece& PieceItem : Pieces)
			{
				if (!PieceItem.Part) continue;
				const EComponentMobility::Type Want = PieceItem.bMoves ? EComponentMobility::Movable : EComponentMobility::Static;
				if (PieceItem.Part->Mobility == Want) continue;
				if (Want == EComponentMobility::Static && Pieces.IsValidIndex(PieceItem.Parent)
					&& Pieces[PieceItem.Parent].Part && Pieces[PieceItem.Parent].Part->Mobility != EComponentMobility::Static)
				{
					bAnyLeft = true;
					continue;
				}
				PieceItem.Part->SetMobility(Want);
			}
		}
	}
	else
	{
		// Set movable children before movable parents so attachment mobility is always valid.
		for (int32 Idx = Pieces.Num() - 1; Idx >= 0; --Idx)
			if (Pieces[Idx].Part && Pieces[Idx].Part->Mobility != EComponentMobility::Movable)
				Pieces[Idx].Part->SetMobility(EComponentMobility::Movable);
		for (FPiece& PieceItem : Pieces)
			if (PieceItem.Part && PieceItem.Part->Mobility != EComponentMobility::Movable)
				PieceItem.Part->SetMobility(EComponentMobility::Movable);
	}
}

int32 ATankActor::Piece(const TCHAR* Ending) const { return Pieces.IndexOfByPredicate([Ending](const FPiece& P) { return P.Name.EndsWith(Ending); }); }

void ATankActor::Reset() { Look = 0; Level = 1.f; Clock = 0.0; bWorking = false; Wobble = 0.f; bVisualsInit = false; bWasBusy = false; bWasBlinking = false; bTankCulled = false; LastColScaleZ = -1.f; LastDial = 1e9f; LastDoor[0] = LastDoor[1] = -1.f; Show(); }
void ATankActor::SetLook(int32 State) { if (State == Look) return; Look = State; Wobble = 1.f; Show(); }

void ATankActor::Show()
{
	const TCHAR Digit = TCHAR('0' + FMath::Clamp(Look, 0, 3));
	for (FPiece& P : Pieces) { int32 At; P.Part->SetVisibility(P.States.FindChar(Digit, At), false); }
	if (Blink != INDEX_NONE) Pieces[Blink].Part->SetVisibility(false);
}

void ATankActor::Animate(float Dt, ARoundGame& Round, const FTowerView* View)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Tank_Animate);
	if (Pieces.IsEmpty()) return;
	Clock += Dt;
	const auto Place = [this](int32 I, const FVector& Move, const FRotator& Turn, const FVector& Scale = FVector::OneVector)
	{
		if (I == INDEX_NONE) return;
		const FPiece& P = Pieces[I];
		P.Part->SetRelativeLocationAndRotation(P.Pivot + Move, P.Rest * FQuat(Turn));
		if (!Scale.Equals(FVector::OneVector)) P.Part->SetRelativeScale3D(Scale);
	};
	// The water stands as high as the tank's health, between the art's own full and critical marks and a little below.
	Level = FMath::FInterpTo(Level, Round.TankShare(), Dt, 1.6f);
	Wobble = FMath::Max(Wobble - Dt * 0.8f, 0.f);
	if (Round.News.TankHit != SeenHit) { SeenHit = Round.News.TankHit; Wobble = FMath::Min(Wobble + 0.35f, 1.f); }

	// The face looks at whoever hits it, else at the car.
	const FVector Here = GetActorLocation();
	FVector To = Round.Car() ? Round.Car()->GetActorLocation() - Here : FVector(0, 1, 0);
	if (Round.Crowd() && Round.Crowd()->Clock() - Round.News.TankHit < 4.0) To = Round.News.TankHitFrom - Here;
	const float Want = FRotator::NormalizeAxis(To.Rotation().Yaw - 90.f - GetActorRotation().Yaw);
	Face = FRotator::NormalizeAxis(Face + FMath::FindDeltaAngleDegrees(Face, Want) * (1.f - FMath::Exp(-1.6f * Dt)));
	FTankHats::Face = Face; FTankHats::Look = Look; // its hat goes along
	NextBlink -= Dt;
	const bool bBlinkNow = Look < 3 && NextBlink < 0.f;
	if (NextBlink < -0.1f) NextBlink = FMath::FRandRange(1.6f, 4.5f);

	// Doors close while the arms and brushes work. The one behind the car waits until the camera is through as well, or all you'd see of the repair is that door.
	const FVector Eye = GetActorTransform().InverseTransformPosition(View && View->bHasCam ? View->CamLoc : Round.Car() ? Round.Car()->CameraSpot() : Here);
	Gates.Step(Dt, bWorking, Eye.Y);
	Busy = FMath::FInterpTo(Busy, bWorking ? 1.f : 0.f, Dt, 5.f);

	if (View && View->bHasCam)
	{
		double DistCm = 0.0;
		const ETowerStep StepMode = View->Evaluate(Here + FVector(0.0, 0.0, 1500.0), 2600.0, FTowerArt::bThrottleFar, !bVisualsInit, bTankCulled, DistCm);
		if (StepMode == ETowerStep::Skip) return;
	}
	bVisualsInit = true;

	const float Surface = FMath::Lerp(12.6f, 19.7f, FMath::Clamp(Level, 0.f, 1.f)), Slosh = float(FMath::Sin(Clock * 7.0)) * Wobble * 25.f + float(FMath::Sin(Clock * 9.0)) * Scared * 70.f;
	Place(Wave, FVector(0, 0, Surface * 100.f - (Wave != INDEX_NONE ? Pieces[Wave].Pivot.Z : 0.f) + Slosh), FRotator(float(FMath::Sin(Clock * 5.0)) * Wobble * 2.f + float(FMath::Sin(Clock * 6.3)) * Scared * 7.f, float(FMath::Fmod(Clock * -16.0, 360.0)), 0));
	const float ColScaleZ = FMath::Max((Surface - 11.1f) / 8.6f, 0.02f);
	if (FMath::Abs(ColScaleZ - LastColScaleZ) > 0.0005f)
	{
		LastColScaleZ = ColScaleZ;
		Place(Column, FVector::ZeroVector, FRotator::ZeroRotator, FVector(1, 1, ColScaleZ));
	}
	const float Dial = FMath::DegreesToRadians(FMath::Lerp(-125.f, 107.5f, Level) + float(FMath::Sin(Clock * 23.0)) * Wobble * 6.f);
	if (FMath::Abs(Dial - LastDial) > 0.001f)
	{
		LastDial = Dial;
		if (NeedleR != INDEX_NONE) Pieces[NeedleR].Part->SetRelativeRotation(FQuat(FVector::ForwardVector, Dial));
		if (NeedleL != INDEX_NONE) Pieces[NeedleL].Part->SetRelativeRotation(FQuat(FVector::ForwardVector, -Dial));
	}

	Place(Goggles, FVector(0, 0, float(FMath::Sin(Clock * (Look == 2 ? 17.0 : 1.7))) * (Look == 2 ? 5.f : 8.f) + float(FMath::Abs(FMath::Sin(Clock * 10.0))) * Scared * 170.f), FRotator(0, Face, float(FMath::Sin(Clock * 31.0)) * (Wobble * 2.f + Scared * 5.f)));
	const float Side = FMath::Clamp(FMath::FindDeltaAngleDegrees(Face, Want), -18.f, 18.f);
	for (const int32 E : Eyes) Place(E, FVector::ZeroVector, FRotator(0, Side + float(FMath::Sin(Clock * .9)) * 4.f, 0));
	if (Blink != INDEX_NONE && bBlinkNow != bWasBlinking) { bWasBlinking = bBlinkNow; Pieces[Blink].Part->SetVisibility(bBlinkNow); }

	for (int32 i = 0; i < 2; ++i) if (FMath::Abs(Gates.Now[i] - LastDoor[i]) > 0.0005f)
	{
		LastDoor[i] = Gates.Now[i];
		Place(Doors[i], FVector(0, 0, (Gates.Now[i] - 1.f) * 250.f), FRotator::ZeroRotator); // its upper half, then the lower one
		Place(Doors[i + 2], FVector(0, 0, (Gates.Now[i] - 1.f) * 560.f), FRotator::ZeroRotator);
	}
	const bool bBusyNow = Busy > 0.001f;
	if (bBusyNow || bWasBusy)
	{
		bWasBusy = bBusyNow;
		for (int32 i = 0; i < 2; ++i) Place(Brushes[i], FVector::ZeroVector, FRotator(0, float(FMath::Fmod(Clock * (i ? -520.0 : 520.0), 360.0)) * (Busy > .05f ? 1.f : 0.f), 0));
		for (int32 k = 0; k < Arms.Num(); ++k)
		{
			const FPiece& P = Pieces[Arms[k]];
			const int32 Joint = P.Name.Right(1)[0] - '1'; const float Way = P.Name.Contains(TEXT("Left")) ? 1.f : -1.f;
			const float Swing = Busy * float(FMath::Sin(Clock * double(5 + Joint) + Joint * 1.4 + Way));
			Place(Arms[k], FVector::ZeroVector, Joint == 0 ? FRotator(0, Swing * 28.f * Way, 0) : FRotator(Swing * 13.f, 0, 0));
		}
	}
}

static FTunePageMaker GarageDoorLine(TEXT("Camera"), 21, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("The tank's garage door waits for the camera before it closes"), "GarageDoorWaits", [] { return FGarageDoors::bWait; }, [](bool b) { FGarageDoors::bWait = b; }).Starts(1).EveryCar();
});
