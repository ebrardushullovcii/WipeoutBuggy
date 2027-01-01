#include "Leaves.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameFramework/Pawn.h"
#include "MapActors.h"
#include "PuffField.h"
#include "ViewCull.h"

ALeaves::ALeaves()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	Green = CreateDefaultSubobject<UPuffField>("Green");
	Green->SetupAttachment(RootComponent);
	Petals = CreateDefaultSubobject<UPuffField>("Petals");
	Petals->SetupAttachment(RootComponent);
}

void ALeaves::BeginPlay()
{
	Super::BeginPlay();
	if (Green) Green->Prewarm();
	if (Petals) Petals->Prewarm();
	struct FKind { const TCHAR* Name; float Reach; uint8 Leaves; bool bPetals, bTree; };
	static const FKind Kinds[] = {
		{ TEXT("Myrtle"), 175, 11, false, false }, { TEXT("Heliconia"), 150, 8, true, false }, { TEXT("Agave"), 140, 6, false, false }, { TEXT("Poppy"), 120, 3, true, false },
		{ TEXT("Oats"), 110, 2, false, false }, { TEXT("Palm"), 330, 16, false, true }, { TEXT("Citrus"), 330, 20, false, true } };
	for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
		for (const UInstancedStaticMeshComponent* C : All)
		{
			if (!C->GetStaticMesh()) continue;
			const FString Name = C->GetStaticMesh()->GetName();
			const FKind* Kind = nullptr;
			for (const FKind& K : Kinds) if (Name.StartsWith(K.Name)) Kind = &K;
			if (!Kind) continue;
			for (int32 i = 0; i < C->GetInstanceCount(); ++i)
			{
				FTransform T;
				C->GetInstanceTransform(i, T, true);
				const FVector P = T.GetLocation();
				FSpot S;
				S.At = P; S.Reach = Kind->Reach * (Kind->bTree ? 1.f : FMath::Clamp((float)T.GetScale3D().X, 0.7f, 1.6f));
				S.Leaves = Kind->Leaves; S.bPetals = Kind->bPetals; S.bTree = Kind->bTree;
				Spots.FindOrAdd(FIntPoint(FMath::FloorToInt(P.X / Cell), FMath::FloorToInt(P.Y / Cell))).Add(S);
			}
		}
	}
}

void ALeaves::Burst(const FVector& At, const FVector& Along, int32 Count, bool bPetals, float Spread)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		P.Pos = At + FMath::VRand() * Spread;
		P.Vel = Along * FMath::FRandRange(0.15f, 0.55f) + FMath::VRand() * 190.f + FVector(0, 0, FMath::FRandRange(60.f, 420.f));
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f));
		P.Turn = FRotator(FMath::FRandRange(-420.f, 420.f), FMath::FRandRange(-300.f, 300.f), FMath::FRandRange(-420.f, 420.f));
		P.Size = FMath::FRandRange(90.f, 170.f);
		P.Life = FMath::FRandRange(0.9f, 2.1f);
		P.Gravity = 420.f; // they sail more than they fall
		P.Drag = 1.7f;
		(bPetals && i % 3 == 0 ? Petals : Green)->Add(P);
	}
}

void ALeaves::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ALeaves_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Nature);
	Super::Tick(Dt);
	if (FSpeedLab::bNoAnimals) return;
	if (FPhoneSleep::IsWorldQuiet(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	const float Now = GetWorld()->GetTimeSeconds();
	bool bCheckPlants = true;
	if (FPhoneSleep::SleepIdle())
	{
		SleepAccum += Dt;
		if (SleepAccum < (1.f / 15.f)) bCheckPlants = false;
		else SleepAccum = 0.f;
	}
	const auto CheckPawn = [this, Now](APawn* PawnRef)
	{
		if (!PawnRef) return;
		const FVector At = PawnRef->GetActorLocation(), Speed = PawnRef->GetVelocity();
		FVector& Was = LastSpeed.FindOrAdd(PawnRef, Speed);
		const float Lost = Was.Size2D() - Speed.Size2D();
		Was = Speed;
		if (Speed.Size() < 350.f && Lost < 250.f) return;
		const FIntPoint C(FMath::FloorToInt(At.X / Cell), FMath::FloorToInt(At.Y / Cell));
		for (int32 y = -1; y <= 1; ++y) for (int32 x = -1; x <= 1; ++x)
		{
			TArray<FSpot>* Near = Spots.Find(C + FIntPoint(x, y));
			if (!Near) continue;
			for (FSpot& S : *Near)
			{
				if (Now < S.Rest || FVector::DistSquared2D(S.At, At) > FMath::Square(S.Reach) || FMath::Abs(At.Z - S.At.Z) > 260.f) continue;
				if (S.bTree)
				{
					if (Lost < 250.f) continue;
					Burst(S.At + FVector(0, 0, 520), FVector::ZeroVector, S.Leaves, false, 210.f);
				}
				else Burst(S.At + FVector(0, 0, 45), Speed, S.Leaves, S.bPetals, 60.f);
				S.Rest = Now + 1.2f;
			}
		}
	};
	if (!bCheckPlants) {}
	else if (FViewCull::bWorldFast)
	{
		if (!Spots.IsEmpty())
		{
			if (Now >= PawnRefreshAt)
			{
				PawnRefreshAt = Now + 0.5f;
				CachedPawns.Reset();
				for (TActorIterator<APawn> It(GetWorld()); It; ++It) CachedPawns.Add(*It);
			}
			for (const TWeakObjectPtr<APawn>& PawnPtr : CachedPawns) CheckPawn(PawnPtr.Get());
		}
	}
	else
	{
		for (TActorIterator<APawn> It(GetWorld()); It; ++It) CheckPawn(*It);
	}
	Green->Advance(Dt);
	Petals->Advance(Dt);
}
