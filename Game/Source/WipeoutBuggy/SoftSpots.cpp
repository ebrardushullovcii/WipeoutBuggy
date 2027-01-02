#include "SoftSpots.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "PhoneUnseen.h"
#include "BuggyPawn.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "MapActors.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/CoreDelegates.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "RaceRival.h"
#include "RoundGame.h"
#include "SceneryCasters.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "TowerActor.h"
#include "ViewCull.h"

namespace SoftSpotsLocal
{
	// The spot's model is a soft disc, 4 m from its middle to its edge
	static constexpr float DiscRadius = 400.f;

	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "SoftSpots"; Sw.Category = TEXT("LightShadows"); Sw.Title = TEXT("Long soft spots on the ground, no sun shadows");
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float Val) { USoftSpots::Set(Val > 0.5f); };
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}

void USoftSpots::Set(bool bWant)
{
	using namespace SoftSpotsLocal;
	if (bOn == bWant) return;
	bOn = bWant;
	// The spots stand in for the shadows. The setting belongs to FSharedSettings, because Fast mode and the speed switches want it too.
	if (bOn) FSharedSettings::Want(FSharedSettings::EOwner::SoftSpots, TEXT("r.ShadowQuality"), TEXT("0"));
	else FSharedSettings::Drop(FSharedSettings::EOwner::SoftSpots, TEXT("r.ShadowQuality"));
}

bool USoftSpots::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && World->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

void USoftSpots::Clear()
{
	if (Holder) Holder->Destroy();
	Holder = nullptr;
	Moving = FInstancePool(); Still = FInstancePool();
	StillFor = -1;
}

void USoftSpots::Deinitialize()
{
	Clear();
	Super::Deinitialize();
}

bool USoftSpots::Prepare()
{
	if (Moving.Mesh && Still.Mesh) return true;
	UWorld* World = GetWorld();
	UStaticMesh* Disc = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Art/Props/Burp_Shadow.Burp_Shadow"));
	if (!World || !Disc) return false;
	FActorSpawnParameters How;
	How.ObjectFlags |= RF_Transient;
	Holder = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, How);
	if (!Holder) return false;
	USceneComponent* Root = NewObject<USceneComponent>(Holder);
	Holder->SetRootComponent(Root);
	Root->RegisterComponent();
	Moving.Mesh = FInstancePool::Make(Holder, Disc, 4, false, false, 256);
	Still.Mesh = FInstancePool::Make(Holder, Disc, 4, false, false, 256);
	// Its paint bends with the weapons' bones, and frame 0 there belongs to another piece that folds the disc up to nothing
	Moving.Mesh->SetEvaluateWorldPositionOffset(false);
	Still.Mesh->SetEvaluateWorldPositionOffset(false);
	return true;
}

bool USoftSpots::FindGround(const FVector& From, float Down, const AActor* Without, FVector& OutAt, FVector& OutUp) const
{
	FHitResult Hit;
	FCollisionQueryParams Query(SCENE_QUERY_STAT(SoftSpots), false, Without);
	if (!GetWorld()->LineTraceSingleByObjectType(Hit, From, From - FVector(0, 0, Down), FCollisionObjectQueryParams(ECC_WorldStatic), Query)) return false;
	OutAt = Hit.ImpactPoint;
	OutUp = Hit.ImpactNormal.Z > 0.35 ? FVector(Hit.ImpactNormal) : FVector::UpVector;
	return true;
}

void USoftSpots::Put(FInstancePool& Pool, const FVector& Ground, const FVector& Up, float Radius, float Tall, float Above, float Shade) const
{
	// High up, a shadow gets wider and paler
	const float Air = FMath::Clamp(1.f - Above / 2500.f, 0.f, 1.f);
	const float Out = FMath::Clamp(Dark * Shade * Air, 0.f, 0.9f);
	if (Out < 0.03f) return;
	const float Reach = FMath::Min(Tall * Long, Radius * 5.f);
	const FVector Along = FVector::VectorPlaneProject(Away, Up).GetSafeNormal();
	const FVector Mid = Ground + Along * (Above * Long + Reach * 0.5f) + Up * (14.f + Reach * 0.04f);
	const FQuat Lies = FRotationMatrix::MakeFromXZ(Along, Up).ToQuat();
	const FTransform At(Lies, Mid, FVector((Radius + Reach * 0.5f) / SoftSpotsLocal::DiscRadius, Radius / SoftSpotsLocal::DiscRadius, 1.f));
	Pool.Add(At, At, { 0.f, 0.f, Out, 0.f });
}

/** Trees, rocks, crates, houses, towers and the tank. They only change when a tower comes or goes. */
void USoftSpots::PutStill()
{
	Still.Begin();
	const auto PutOne = [this](const FBox& Box)
	{
		const FVector Half = Box.GetExtent();
		const float Radius = float(FMath::Sqrt(Half.X * Half.Y));
		// Bigger than that is the ground itself, smaller is grass
		if (Radius < 35.f || Radius > 2200.f || Half.Z < 35.) return;
		const FVector Mid = Box.GetCenter();
		FVector At, Up;
		if (!FindGround(FVector(Mid.X, Mid.Y, Box.Min.Z + 150.), 900.f, nullptr, At, Up)) return;
		// Leaves let light through, and a round spot fills more than most outlines do
		Put(Still, At, Up, Radius * 0.8f, float(Half.Z * 2.), 0.f, 0.8f);
	};
	const USceneryCasters* Casters = GetWorld()->GetSubsystem<USceneryCasters>();
	const auto PutPart = [&PutOne, Casters](const UStaticMeshComponent& Part)
	{
		if (!(Part.CastShadow || (Casters && Casters->Replaces(Part))) || !Part.IsVisible() || !Part.GetStaticMesh()) return;
		const FBox Box = Part.GetStaticMesh()->GetBoundingBox();
		if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(&Part))
		{
			FTransform At;
			for (int32 i = 0; i < Many->GetInstanceCount(); ++i) if (Many->GetInstanceTransform(i, At, true)) PutOne(Box.TransformBy(At));
		}
		else PutOne(Box.TransformBy(Part.GetComponentTransform()));
	};
	for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It) It->ForEachComponent<UStaticMeshComponent>(false, [&PutPart](const UStaticMeshComponent* Part) { PutPart(*Part); });
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) if (const UStaticMeshComponent* Part = It->GetStaticMeshComponent()) PutPart(*Part);
	for (TActorIterator<ARoundGame> It(GetWorld()); It; ++It)
	{
		for (const ATowerActor* Tower : It->AllTowers())
			if (IsValid(Tower)) { const float Size = Tower->IsMergedTower() ? 1.7f : 1.f; Put(Still, Tower->GetActorLocation(), FVector::UpVector, 210.f * Size, 480.f * Size, 0.f, 1.f); }
		if (const ATankActor* Tank = It->Tank())
		{
			// Without its invisible helpers, some of which reach far around it
			FBox Box(ForceInit);
			Tank->ForEachComponent<UStaticMeshComponent>(false, [&Box](const UStaticMeshComponent* Part) { if (Part->CastShadow && Part->IsVisible() && Part->Bounds.SphereRadius < 2000.) Box += Part->Bounds.GetBox(); });
			if (Box.IsValid) Put(Still, FVector(Box.GetCenter().X, Box.GetCenter().Y, Tank->GetActorLocation().Z), FVector::UpVector, float(FMath::Min(Box.GetExtent().X, Box.GetExtent().Y)) * 0.8f, float(Box.GetSize().Z) * 0.8f, 0.f, 1.f);
		}
	}
	UE_LOG(LogTemp, Display, TEXT("SoftSpots: %d for things that stand still, a shadow is %.2f times as long as its thing is tall"), Still.Num(), Long);
	Still.End();
}

void USoftSpots::PutMoving()
{
	Moving.Begin();
	const auto PutCar = [this](const AActor& Car)
	{
		FVector At, Up;
		const FVector Mid = Car.GetActorLocation();
		if (!FindGround(Mid + FVector(0, 0, 60), 3000.f, &Car, At, Up)) return;
		const float Above = FMath::Max(float(Mid.Z - At.Z) - 90.f, 0.f);
		if (bOn) { Put(Moving, At, Up, 205.f, 190.f, Above, 1.25f); return; }
		// Only one, right between the wheels and turned with it. Two on top of each other swapped their order from picture to picture, and that flickered. It fades as soon as the wheels leave the ground.
		const float Out = Under * FMath::Clamp(1.f - Above / 350.f, 0.f, 1.f);
		if (Out < 0.03f) return;
		const FQuat Lies = FRotationMatrix::MakeFromZX(Up, Car.GetActorForwardVector()).ToQuat();
		const FTransform Tight(Lies, At + Up * 16.f, FVector(320.f, 230.f, SoftSpotsLocal::DiscRadius) / SoftSpotsLocal::DiscRadius);
		Moving.Add(Tight, Tight, { 0.f, 0.f, Out, 0.f });
	};
	const ABuggyPawn* Me = nullptr;
	for (TActorIterator<ABuggyPawn> It(GetWorld()); It; ++It) { Me = *It; PutCar(*Me); }
	for (TActorIterator<ARaceRival> It(GetWorld()); It; ++It) PutCar(**It);
	if (!bOn) { Moving.End(); return; }
	const FVector Eye = Me ? Me->GetActorLocation() : FVector::ZeroVector;
	const double Far = FMath::Square(double(SurfersUpTo) * 100.);
	const float SurferOut = FMath::Clamp(Dark * 0.9f, 0.f, 0.9f);
	if (SurferOut >= 0.03f)
	{
		const FVector FlatAlong = FVector::VectorPlaneProject(Away, FVector::UpVector).GetSafeNormal();
		const FQuat FlatLies = FRotationMatrix::MakeFromXZ(FlatAlong, FVector::UpVector).ToQuat();
		const FViewCull* OffView = FPhoneUnseen::OffscreenSkip() ? &FViewCull::Current(GetWorld()) : nullptr;
		if (OffView && !OffView->bValid) OffView = nullptr;
		const float InvDisc = 1.f / SoftSpotsLocal::DiscRadius;
		const float DataVals[4] = { 0.f, 0.f, SurferOut, 0.f };
		for (TActorIterator<ACrowd> It(GetWorld()); It; ++It)
			for (const FSurfer& S : It->Surfers)
			{
				if (S.bDead || S.bUnder || !S.Info || FVector::DistSquared2D(S.Pos, Eye) > Far) continue;
				const float Rad = 48.f * S.Size;
				const float Reach = FMath::Min(165.f * S.Size * Long, Rad * 5.f);
				const FVector Mid = S.Pos + FlatAlong * (Reach * 0.5f) + FVector(0.0, 0.0, double(14.f + Reach * 0.04f));
				if (OffView && !OffView->InFrustum(Mid, Rad + Reach * 0.5f + 40.f)) continue;
				const FTransform At(FlatLies, Mid, FVector((Rad + Reach * 0.5f) * InvDisc, Rad * InvDisc, 1.f));
				Moving.Add(At, At, DataVals);
			}
	}
	Moving.End();
}

void USoftSpots::Tick(float Dt)
{
	if (!bOn && (!bCars || bReal)) { if (Holder) Clear(); return; }
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhoneSleep::IsWorldCovered(GetWorld())) return;
	if (!GetWorld()->HasBegunPlay() || !Prepare()) return;
	TRACE_CPUPROFILER_EVENT_SCOPE(SoftSpots);
	// Only the static sun direction and tower/still-shadow checks run at 5 Hz; moving surfer/car spots update every picture so shadows never lag.
	const float LightStep = FPhoneSleep::WeatherLightStep();
	bool bCheckStatic = true;
	float StaticDt = Dt;
	if (LightStep > 0.f && StillFor >= 0)
	{
		SleepAccum += Dt;
		if (SleepAccum < LightStep) bCheckStatic = false;
		else { StaticDt = SleepAccum; SleepAccum = 0.f; }
	}
	if (bCheckStatic)
	{
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
		{
			const FVector Down = It->GetActorForwardVector();
			if (Down.Z > -0.05) continue;
			Away = Down.GetSafeNormal2D(UE_SMALL_NUMBER, FVector::ForwardVector);
			Long = FMath::Min(float(Down.Size2D() / -Down.Z), 2.5f);
			break;
		}
		// Without the surfers' spots only the cars have some, and those are placed below.
		if (bOn)
		{
			int32 Towers = 0;
			for (TActorIterator<ARoundGame> It(GetWorld()); It; ++It) Towers += It->AllTowers().Num();
			NextStill -= StaticDt;
			// Once more after a while, because maps finish loading after they begin
			if (StillFor != Towers || StillDark != Dark || (NextStill <= 0.f && NextStill + StaticDt > 0.f)) { if (StillFor < 0) NextStill = 3.f; StillFor = Towers; StillDark = Dark; PutStill(); }
		}
	}
	PutMoving();
}
