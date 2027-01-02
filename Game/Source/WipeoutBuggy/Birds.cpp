#include "Birds.h"
#include "PhoneCpu.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameFramework/Pawn.h"
#include "InstancePool.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "Misc/App.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "Sea.h"
#include "ViewCull.h"

namespace
{
	/** What gulls like to sit on, by the start of a piece's name in the art. */
	const TCHAR* Seats[] = { TEXT("Boathouse"), TEXT("Town_house"), TEXT("Net_shed"), TEXT("Channel_float"), TEXT("Reef_runner"), TEXT("Sail_"), TEXT("Course_stake"), TEXT("Drum"), TEXT("Tuff"), TEXT("Link_bollard"), TEXT("Rescue") };
	constexpr float Feet = 35.f; // the sitting gull's middle above what it sits on, in cm
	constexpr float SizeUp = 1.25f;
}

ABirds::ABirds()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	const auto Make = [this](const TCHAR* Name, int32 Floats)
	{
		auto* C = CreateDefaultSubobject<UInstancedStaticMeshComponent>(Name);
		C->SetupAttachment(RootComponent);
		C->bDisableCollision = true;
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		C->bReceivesDecals = false;
		C->bAffectDynamicIndirectLighting = false;
		C->bAffectDistanceFieldLighting = false;
		C->NumCustomDataFloats = Floats;
		C->SetCullDistances(26000, 32000);
		return C;
	};
	Flying = Make(TEXT("Flying"), 3);
	Sitting = Make(TEXT("Sitting"), 3);
}

void ABirds::BeginPlay()
{
	Super::BeginPlay();
	if (FPhoneHeat::On())
	{
		if (Flying) Flying->SetCastShadow(false);
		if (Sitting) Sitting->SetCastShadow(false);
	}
	if (Flying) Flying->SetVisibility(false);
	if (Sitting) Sitting->SetVisibility(false);
	FlyState = FGroupState();
	SitState = FGroupState();
	Sea = ASea::Get(GetWorld());
	Dice.Initialize(FMath::Rand());
	FindPerches();
	if (Flocks.IsEmpty()) return;
	SetCount(Count);
	UE_LOG(LogTemp, Display, TEXT("Birds: %d gulls in %d flocks, %d places to sit"), Birds.Num(), Flocks.Num(), Perches.Num());
}

void ABirds::SetCount(int32 Many)
{
	Count = FMath::Clamp(Many, 0, 400);
	Many = Count;
	if (Flocks.IsEmpty()) return;
	while (Birds.Num() > Many)
	{
		if (Birds.Last().Perch >= 0) Perches[Birds.Last().Perch].By = -1;
		Birds.Pop();
	}
	for (int32 i = Birds.Num(); i < Many; ++i)
	{
		FBird& B = Birds.AddDefaulted_GetRef();
		B.Flock = i % Flocks.Num();
		const FFlock& F = Flocks[B.Flock];
		B.Angle = Dice.FRandRange(0.f, 2.f * PI);
		B.Ring = Dice.FRandRange(.55f, 1.3f);
		B.High = Dice.FRandRange(-350.f, 500.f);
		B.Size = Dice.FRandRange(.88f, 1.15f) * SizeUp;
		B.Pace = Dice.FRandRange(.9f, 1.15f);
		B.Phase = Dice.FRandRange(0.f, 6.f);
		B.Wait = Dice.FRandRange(2.f, 25.f);
		B.Pos = F.Middle + FVector(FMath::Cos(B.Angle), FMath::Sin(B.Angle), 0) * F.Radius * B.Ring + FVector(0, 0, B.High);
		// Two in three start out sitting, so there is someone to startle.
		if (i % 3 && F.Perches.Num())
		{
			const int32 P = F.Perches[Dice.RandHelper(F.Perches.Num())];
			if (Perches[P].By < 0) { B.Perch = P; Perches[P].By = i; B.Mood = EMood::Sit; B.Pos = Perches[P].At; B.Yaw = Dice.FRandRange(0.f, 360.f); B.Wait = Dice.FRandRange(8.f, 45.f); }
		}
	}
	if (Birds.IsEmpty())
	{
		if (Flying) { Flying->ClearInstances(); Flying->SetVisibility(false); }
		if (Sitting) { Sitting->ClearInstances(); Sitting->SetVisibility(false); }
		FlyState = FGroupState();
		SitState = FGroupState();
	}
}

void ABirds::SyncGroup(UInstancedStaticMeshComponent* Comp, TArray<FTransform>& Transforms, const TArray<float>& CustomData, FGroupState& State, int32 MaxBirds, float Dt)
{
	if (!Comp) return;
	// Scale zero marks the slot with INSTANCE_SCENE_DATA_FLAG_HIDDEN in UE's GPUScene so GPU instance culling discards it before vertex shading.
	static const FTransform ZeroHidden(FQuat::Identity, FVector(0, 0, -100000), FVector::ZeroVector);
	const int32 Want = Transforms.Num();
	const double EffectiveIdle = FPhoneCpu::Instances() ? 1.0 : FInstancePool::IdleSeconds;
	if (Want > 0)
	{
		State.LastUsed = FApp::GetCurrentTime();
		if (!Comp->IsVisible()) Comp->SetVisibility(true);
	}
	else if (FViewCull::bHideEmptyPools)
	{
		if (FApp::GetCurrentTime() - State.LastUsed >= EffectiveIdle && Comp->IsVisible()) Comp->SetVisibility(false);
	}
	else if (!Comp->IsVisible())
	{
		Comp->SetVisibility(true);
	}

	int32 Have = Comp->GetInstanceCount();
	if (Want > Have)
	{
		const int32 Target = FMath::Min(MaxBirds, FMath::Max(Want + 4, Have + 4));
		TArray<FTransform> Extra;
		Extra.Init(ZeroHidden, Target - Have);
		Comp->AddInstances(Extra, false, false, false);
		Have = Comp->GetInstanceCount();
		State.Peak = 0;
		State.Quiet = 0.f;
	}
	else if (Have > 0)
	{
		State.Peak = FMath::Max(State.Peak, Want);
		State.Quiet += Dt;
		if (State.Quiet >= 5.0f)
		{
			const int32 Target = State.Peak == 0 ? 0 : FMath::Min(MaxBirds, State.Peak + 4);
			if (Target < Have)
			{
				if (Target == 0)
				{
					Comp->ClearInstances();
					Have = 0;
					State.Shown = 0;
				}
				else
				{
					TArray<int32> Drop;
					Drop.Reserve(Have - Target);
					for (int32 k = Target; k < Have; ++k) Drop.Add(k);
					Comp->RemoveInstances(Drop);
					Have = Comp->GetInstanceCount();
					State.Shown = FMath::Min(State.Shown, Have);
				}
			}
			State.Peak = Want;
			State.Quiet = 0.f;
		}
	}

	const int32 Touch = FMath::Min(Have, FMath::Max(Want, State.Shown));
	if (Touch == 0)
	{
		State.Shown = 0;
		return;
	}
	if (Want > 0) Comp->SetCustomData(0, Want - 1, CustomData, false);
	while (Transforms.Num() < Touch) Transforms.Add(ZeroHidden);
	Comp->BatchUpdateInstancesTransforms(0, Transforms, true, FInstancePool::bRebuild, true);
	State.Shown = Want;
}

void ABirds::FindPerches()
{
	const FCollisionObjectQueryParams Fixed(ECC_WorldStatic);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BirdPerch), true);
	const float Level = Began = Sea ? Sea->GetActorLocation().Z : 0.f;
	FBox Land(ForceInit);

	// ---- Tops of roofs, posts, ships and floats
	const auto Consider = [&](const UStaticMesh* Mesh, const FTransform& At, bool bSolid)
	{
		if (!Mesh) return;
		const FString Name = Mesh->GetName();
		bool bSeat = false;
		for (const TCHAR* S : Seats) bSeat |= Name.StartsWith(S);
		if (!bSeat) return;
		const bool bSways = AMovingWater::Floats(Name);
		const FBox Box = Mesh->GetBoundingBox().TransformBy(At);
		Land += Box;
		const bool bSmall = Box.GetSize().Size2D() < 250.f || !bSolid;
		// Thin things: only now and then, right on top. Big ones: a few tries over the roof.
		if (bSmall) { if (Dice.FRand() < .3f) Perches.Add({ FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Max.Z), 0, false, -1, bSways }); return; }
		for (int32 k = 0; k < 7; ++k)
		{
			const FVector P(Dice.FRandRange(Box.Min.X, Box.Max.X), Dice.FRandRange(Box.Min.Y, Box.Max.Y), Box.Max.Z + 60.f);
			FHitResult Hit;
			if (GetWorld()->LineTraceSingleByObjectType(Hit, P, P - FVector(0, 0, Box.GetSize().Z * .7f + 60.f), Fixed, Q) && Hit.ImpactNormal.Z > .72f && Hit.ImpactPoint.Z > Level + 120.f) Perches.Add({ Hit.ImpactPoint, 0, false, -1, bSways });
		}
	};
	for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
		for (const UInstancedStaticMeshComponent* C : All)
			for (int32 i = 0; i < C->GetInstanceCount(); ++i) { FTransform T; C->GetInstanceTransform(i, T, true); Consider(C->GetStaticMesh(), T, C->GetCollisionEnabled() != ECollisionEnabled::NoCollision); }
	}

	// Houses stand on their own, so the camera can look through one of them.
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
		if (const UStaticMeshComponent* C = It->GetStaticMeshComponent(); C && C->ComponentHasTag("Fades") && C->GetStaticMesh()) Consider(C->GetStaticMesh(), C->GetComponentTransform(), true);

	// ---- Beaches and calm water, in small parties
	if (Sea && Land.IsValid)
	{
		Land = Land.ExpandBy(3000.f);
		for (int32 Party = 0, Try = 0; Party < 34 && Try < 6000; ++Try)
		{
			const FVector P(Dice.FRandRange(FMath::Max(Land.Min.X, Sea->AreaMin.X), FMath::Min(Land.Max.X, Sea->AreaMax.X)), Dice.FRandRange(FMath::Max(Land.Min.Y, Sea->AreaMin.Y), FMath::Min(Land.Max.Y, Sea->AreaMax.Y)), Level);
			const float S = Sea->ShoreAt(P), G = Sea->GroundAt(P);
			const bool bWater = S > 9.f && S < 34.f && Party % 3 == 0;
			if (!bWater && (S > -1.5f || S < -9.f || G > 170.f)) continue;
			++Party;
			for (int32 k = Dice.RandRange(4, 9); k > 0; --k)
			{
				FVector A = P + FVector(Dice.FRandRange(-420.f, 420.f), Dice.FRandRange(-420.f, 420.f), 0);
				if (bWater) { if (Sea->ShoreAt(A) < 5.f) continue; A.Z = Level - Feet * .78f; }
				else
				{
					FHitResult Hit;
					if (!GetWorld()->LineTraceSingleByObjectType(Hit, A + FVector(0, 0, 900), A - FVector(0, 0, 200), Fixed, Q) || Hit.ImpactPoint.Z < Level + 4.f || Hit.ImpactNormal.Z < .8f) continue;
					A = Hit.ImpactPoint;
				}
				Perches.Add({ A, 0, bWater, -1 });
			}
		}
	}
	if (Perches.IsEmpty()) return;

	// ---- Flocks: spread over the places to sit, each with its own patch of sky
	const int32 Want = FMath::Clamp(Count / 7, 1, 12);
	for (int32 f = 0; f < Want; ++f)
	{
		int32 Best = 0; double Far = -1;
		for (int32 k = 0; k < 40; ++k)
		{
			const int32 P = Dice.RandHelper(Perches.Num());
			double Near = 1e12;
			for (const FFlock& O : Flocks) Near = FMath::Min(Near, FVector::DistSquared2D(O.Middle, Perches[P].At));
			if (Near > Far) { Far = Near; Best = P; }
		}
		FFlock& F = Flocks.AddDefaulted_GetRef();
		F.Middle = Perches[Best].At + FVector(0, 0, Dice.FRandRange(1500.f, 2600.f));
		F.Radius = Dice.FRandRange(1500.f, 2900.f);
		F.Turn = Dice.FRand() < .5f ? -1.f : 1.f;
	}
	for (int32 i = 0; i < Perches.Num(); ++i)
	{
		Perches[i].At.Z += Feet * SizeUp;
		int32 Best = 0; double Near = 1e15;
		for (int32 f = 0; f < Flocks.Num(); ++f) if (const double D = FVector::DistSquared2D(Flocks[f].Middle, Perches[i].At); D < Near) { Near = D; Best = f; }
		Perches[i].Group = Best;
		if (Near < FMath::Square(8500.0)) Flocks[Best].Perches.Add(i);
	}
}

int32 ABirds::CountSitting() const
{
	int32 N = 0;
	for (const FBird& B : Birds) N += B.Mood == EMood::Sit;
	return N;
}

bool ABirds::Dry(const FPerch& P) const
{
	if (!Sea) return true;
	if (P.bWater || P.bSways) return FMath::Abs(Sea->GetActorLocation().Z - Began) < 20.;
	return P.At.Z - Feet * SizeUp >= AMovingWater::DryZ;
}

void ABirds::Leave(FBird& B, const FVector& From)
{
	if (B.Perch >= 0) { Perches[B.Perch].By = -1; B.Perch = -1; }
	B.Mood = EMood::Burst;
	B.Clock = 0.f;
	B.Wait = Dice.FRandRange(1.7f, 2.9f);
	const FVector Away = ((B.Pos - From).GetSafeNormal2D() + Dice.GetUnitVector() * .55f).GetSafeNormal2D();
	B.Vel = Away * Dice.FRandRange(420.f, 760.f) + FVector(0, 0, Dice.FRandRange(420.f, 760.f));
	B.Yaw = Away.Rotation().Yaw;
	if (Sea && B.Pos.Z < Sea->GetActorLocation().Z + 40.f && Sea->ShoreAt(B.Pos) > 0.f) Sea->Splash(B.Pos, FVector::ZeroVector, .45f, 7);
}

void ABirds::Scare(const FVector& From, float Reach)
{
	for (FBird& B : Birds) if ((B.Mood == EMood::Sit || B.Mood == EMood::Land) && FVector::DistSquared(B.Pos, From) < FMath::Square(Reach)) Leave(B, From);
}

void ABirds::Fly(FBird& B, const FVector& Want, float Speed, float Agile, float Dt)
{
	const FVector Goal = (Want - B.Pos).GetSafeNormal() * Speed;
	B.Vel += (Goal - B.Vel) * (1.f - FMath::Exp(-Agile * Dt));
	const FVector Was = B.Pos;
	B.Pos += B.Vel * Dt;
	const float Yaw = B.Vel.Rotation().Yaw;
	const float Turn = FMath::FindDeltaAngleDegrees(B.Yaw, Yaw) / FMath::Max(Dt, .001f);
	B.Yaw = Yaw;
	B.Bank = FMath::FInterpTo(B.Bank, FMath::Clamp(Turn * .85f, -52.f, 52.f), Dt, 3.5f);
	B.Pitch = FMath::FInterpTo(B.Pitch, FMath::Clamp((float)B.Vel.Rotation().Pitch, -40.f, 45.f), Dt, 5.f);
}

void ABirds::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ABirds_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Nature);
	Super::Tick(Dt);
	if (FSpeedLab::bNoAnimals || Birds.IsEmpty() || ARoundGame::bFreezeVisuals || FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(this, 0); PlayerPawn && TickPrereqPawn.Get() != PlayerPawn)
	{
		AddTickPrerequisiteActor(PlayerPawn);
		TickPrereqPawn = PlayerPawn;
	}
	Dt = FMath::Min(Dt, .05f);
	if (FPhoneCpu::Instances())
	{
		PhoneDt += Dt;
		if ((GFrameCounter % 3) != 0) return;
		Dt = FMath::Min(PhoneDt, .1f);
		PhoneDt = 0.f;
	}
	else PhoneDt = 0.f;
	Time += double(Dt);

	const bool bFastWorld = FViewCull::bWorldFast;
	// ---- Cars scare them: the faster, the sooner. Rivals and the player alike.
	if (bFastWorld)
	{
		if (Time >= PawnRefreshAt)
		{
			PawnRefreshAt = Time + 0.5f;
			CachedPawns.Reset();
			for (TActorIterator<APawn> It(GetWorld()); It; ++It) CachedPawns.Add(*It);
		}
		if (Shy > 0.f)
		{
			for (const TWeakObjectPtr<APawn>& PawnPtr : CachedPawns)
				if (const APawn* PawnRef = PawnPtr.Get()) Scare(PawnRef->GetActorLocation(), Shy * (500.f + PawnRef->GetVelocity().Size() * .52f));
		}
	}
	else
	{
		for (TActorIterator<APawn> It(GetWorld()); It; ++It) if (Shy > 0.f) Scare(It->GetActorLocation(), Shy * (500.f + It->GetVelocity().Size() * .52f));
	}

	for (FFlock& F : Flocks) F.Clock += Dt;
	const FViewCull& View = FViewCull::Current(GetWorld());
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip() && FViewCull::bNatureCull && View.bValid;
	const bool bCastShadow = !FPhoneHeat::On();
	const int32 NumBirds = Birds.Num();
	UpBuf.Reset();
	DownBuf.Reset();
	FlyDataBuf.Reset();
	SitDataBuf.Reset();
	for (int32 i = 0; i < NumBirds; ++i)
	{
		FBird& B = Birds[i];
		const FFlock& F = Flocks[B.Flock];
		B.Clock += Dt;
		// Phone: off-screen sitting or circling birds advance analytically from the clock and skip steering, ground probes, and wing/head animation.
		if (bPhoneOff && (B.Mood == EMood::Sit || B.Mood == EMood::Circle) && !View.InViewOrShadow(B.Pos, 240.f * B.Size, bCastShadow ? 240.f * B.Size : 0.f))
		{
			if (B.Mood == EMood::Circle)
			{
				B.Angle += F.Turn * B.Pace * 760.f / (F.Radius * B.Ring) * Dt;
				const FVector Mid = F.Middle + FVector(FMath::Sin(F.Clock * .05f + B.Flock), FMath::Cos(F.Clock * .043f), 0) * 900.f;
				B.Pos = Mid + FVector(FMath::Cos(B.Angle) * F.Radius * B.Ring, FMath::Sin(B.Angle) * F.Radius * B.Ring * .8f, B.High);
				B.Yaw = FMath::RadiansToDegrees(B.Angle + F.Turn * (PI * 0.5f));
				B.Phase = FMath::Fmod(Time * 9.f * B.Pace + i * 1.3f, 2.f * PI);
			}
			else if (B.Clock > B.Wait || !Dry(Perches[B.Perch]))
			{
				Leave(B, B.Pos + Dice.GetUnitVector() * 300.f);
				B.Vel *= .7f;
			}
			continue;
		}
		float Beat = 0.f;
		switch (B.Mood)
		{
		case EMood::Circle:
		{
			// Rides the wind around the flock's patch of sky, which itself drifts.
			B.Angle = FMath::Fmod(B.Angle + F.Turn * B.Pace * 760.f / (F.Radius * B.Ring) * Dt, UE_TWO_PI);
			const FVector Mid = F.Middle + FVector(FMath::Sin(float(FMath::Fmod(F.Clock * .05, UE_DOUBLE_TWO_PI)) + B.Flock), FMath::Cos(float(FMath::Fmod(F.Clock * .043, UE_DOUBLE_TWO_PI))), 0) * 900.f;
			const float Lead = B.Angle + F.Turn * .35f;
			const FVector Want = Mid + FVector(FMath::Cos(Lead) * F.Radius * B.Ring, FMath::Sin(Lead) * F.Radius * B.Ring * .8f, B.High + 260.f * FMath::Sin(float(FMath::Fmod(Time * .31, UE_DOUBLE_TWO_PI)) + i * 1.7f));
			Fly(B, Want, 820.f * B.Pace, 1.3f, Dt);
			// Mostly gliding, with a few beats now and then and when climbing
			Beat = FMath::SmoothStep(.35f, .8f, FMath::Sin(float(FMath::Fmod(Time * .55, UE_DOUBLE_TWO_PI)) + i * 2.4f)) * .75f + FMath::Clamp((float)B.Vel.Z / 260.f, 0.f, .7f);
			if (B.Clock > B.Wait && F.Perches.Num())
			{
				const int32 P = F.Perches[Dice.RandHelper(F.Perches.Num())];
				bool bQuiet = Perches[P].By < 0 && Dry(Perches[P]);
				if (bFastWorld)
				{
					for (const TWeakObjectPtr<APawn>& PawnPtr : CachedPawns)
						if (const APawn* PawnRef = PawnPtr.Get(); PawnRef && bQuiet) bQuiet = FVector::DistSquared(PawnRef->GetActorLocation(), Perches[P].At) > FMath::Square(3200.f);
				}
				else
				{
					for (TActorIterator<APawn> It(GetWorld()); It && bQuiet; ++It) bQuiet = FVector::DistSquared(It->GetActorLocation(), Perches[P].At) > FMath::Square(3200.f);
				}
				B.Clock = 0.f; B.Wait = 1.5f;
				if (bQuiet) { B.Mood = EMood::Land; B.Perch = P; Perches[P].By = i; }
			}
			break;
		}
		case EMood::Land:
		{
			const FVector To = Perches[B.Perch].At - B.Pos;
			const float Far = To.Size();
			// Comes in high, sinks, and brakes with big wing beats just before it touches down.
			const FVector Want = Perches[B.Perch].At + FVector(0, 0, FMath::Clamp((float)To.Size2D() * .28f - 60.f, 0.f, 900.f));
			Fly(B, Want, FMath::Clamp(Far * 1.25f, 130.f, 900.f), Far < 700.f ? 4.5f : 1.7f, Dt);
			const float Brake = FMath::Clamp(1.f - Far / 520.f, 0.f, 1.f);
			B.Pitch = FMath::Lerp(B.Pitch, 38.f, Brake * .5f);
			Beat = Brake * 1.2f;
			if (Far < 26.f) { B.Mood = EMood::Sit; B.Clock = 0.f; B.Wait = Dice.FRandRange(12.f, 55.f); B.Pos = Perches[B.Perch].At; }
			else if (B.Clock > 22.f) Leave(B, B.Pos - B.Vel);
			break;
		}
		case EMood::Sit:
			B.Vel = FVector::ZeroVector;
			B.Bank = B.Pitch = 0.f;
			// Looks around in quick turns, pecks, and shuffles on the spot
			if (Dice.FRand() < Dt * .9f) B.LookAt = Dice.FRandRange(-1.f, 1.f);
			if (Dice.FRand() < Dt * .22f) B.Nod = 1.f;
			if (Dice.FRand() < Dt * .10f) B.Yaw += Dice.FRandRange(-70.f, 70.f);
			B.Nod = FMath::Max(B.Nod - Dt * 1.6f, 0.f);
			if (B.Clock > B.Wait || !Dry(Perches[B.Perch])) { Leave(B, B.Pos + Dice.GetUnitVector() * 300.f); B.Vel *= .7f; }
			break;
		case EMood::Burst:
		{
			B.Vel.Z = FMath::FInterpTo(B.Vel.Z, 330.f, Dt, .8f);
			const FVector Flat = B.Vel.GetSafeNormal2D();
			Fly(B, B.Pos + Flat * 1000.f + FVector(0, 0, FMath::Max(B.Vel.Z, 0.0)), 930.f, 1.1f, Dt);
			Beat = 1.25f;
			if (B.Clock > B.Wait)
			{
				B.Mood = EMood::Circle;
				B.Clock = 0.f;
				B.Wait = Dice.FRandRange(9.f, 32.f);
				const FVector D = B.Pos - F.Middle;
				B.Angle = FMath::Atan2(D.Y, D.X);
			}
			break;
		}
		}
		// Never through the ground
		if (B.Mood != EMood::Sit && B.Mood != EMood::Land && Sea) B.Pos.Z = FMath::Max(B.Pos.Z, (double)Sea->GetActorLocation().Z + FMath::Max(Sea->GroundAt(B.Pos), 0.f) + 90.f);

		B.Beat = FMath::FInterpTo(B.Beat, Beat, Dt, 6.f);
		B.Phase = FMath::Fmod(B.Phase + Dt * (7.f + 11.f * B.Beat) * B.Pace, 2.f * PI);
		const bool bSit = B.Mood == EMood::Sit;
		if (FViewCull::bNatureCull && !View.InViewOrShadow(B.Pos, 160.f * B.Size, bCastShadow ? 180.f * B.Size : 0.f))
		{
			continue;
		}
		const FVector Bob(0, 0, bSit && Perches[B.Perch].bWater ? 5.f * FMath::Sin(float(FMath::Fmod(Time * 1.4, UE_DOUBLE_TWO_PI)) + i) : 0.f);
		const FTransform T(FRotator(B.Pitch, B.Yaw, B.Bank), B.Pos + Bob, FVector(B.Size));
		if (bSit)
		{
			DownBuf.Add(T);
			SitDataBuf.Add(B.LookAt);
			SitDataBuf.Add(FMath::Sin(B.Nod * PI));
			SitDataBuf.Add((float)i);
		}
		else
		{
			UpBuf.Add(T);
			FlyDataBuf.Add(B.Phase);
			FlyDataBuf.Add(B.Beat);
			FlyDataBuf.Add((float)i);
		}
	}
	SyncGroup(Flying, UpBuf, FlyDataBuf, FlyState, NumBirds, Dt);
	SyncGroup(Sitting, DownBuf, SitDataBuf, SitState, NumBirds, Dt);
}
