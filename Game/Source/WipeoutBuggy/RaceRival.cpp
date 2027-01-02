#include "RaceRival.h"
#include "PhoneRealCpu.h"
#include "RaceFeel.h"
#include "BuggyPawn.h"
#include "PutBack.h"
#include "SeeCar.h"
#include "FrameCost.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Animation/AnimSequence.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

namespace
{
	template <class T> T* Load(const FString& Folder, const FString& Name) { return Cast<T>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Race/%s/%s.%s"), *Folder, *Name, *Name)).TryLoad()); }

	/** Sizes from the rivals' art notes, in cm. The wheels that carry the physics are wider apart and bigger than the painted ones, so nobody topples. */
	struct FBuild { FVector Box; float Height, Base, Track, Radius, PhysTrack, PhysRadius, Pivot, Lean; FVector Prop; };
	const FBuild& BuildOf(FName Type)
	{
		static const FBuild Board = { FVector(138, 58, 26), 72, 163.8f, 93.6f, 20.2f, 156, 36, 100, 0.42f, FVector::ZeroVector };
		static const FBuild Kart = { FVector(160, 88, 28), 76, 149.4f, 183.2f, 32.0f, 184, 38, 95, 0.12f, FVector::ZeroVector };
		static const FBuild Boat = { FVector(168, 112, 30), 80, 185.6f, 231.0f, 49.0f, 226, 49, 105, 0.05f, FVector::ZeroVector };
		return Type == "Board" ? Board : Type == "Boat" ? Boat : Kart;
	}
}

ARaceRival::ARaceRival()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	bAsyncPhysicsTickEnabled = true;

	Hull = CreateDefaultSubobject<UBoxComponent>("Hull");
	RootComponent = Hull;
	Hull->SetBoxExtent(FVector(150, 80, 28));
	Hull->SetCollisionProfileName("Vehicle");
	Hull->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Hull->BodyInstance.InertiaTensorScale = FVector(1.6f, 1.4f, 1.2f);
	Hull->BodyInstance.bUseCCD = true;
	Hull->SetNotifyRigidBodyCollision(true);
	Hull->SetGenerateOverlapEvents(false);
	Hull->SetCanEverAffectNavigation(false);

	Top = CreateDefaultSubobject<UCapsuleComponent>("Top");
	Top->SetupAttachment(Hull);
	Top->SetCapsuleSize(34, 55);
	Top->SetRelativeLocation(FVector(-10, 0, 60));
	Top->SetCollisionProfileName("Vehicle");
	Top->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Top->SetGenerateOverlapEvents(false);
	Top->SetCanEverAffectNavigation(false);

	Body = CreateDefaultSubobject<UStaticMeshComponent>("Body");
	Body->SetupAttachment(Hull);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetGenerateOverlapEvents(false);
	Body->SetCanEverAffectNavigation(false);
	Rider = CreateDefaultSubobject<USkeletalMeshComponent>("Rider");
	Rider->SetupAttachment(Body);
	Rider->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Rider->SetGenerateOverlapEvents(false);
	Rider->SetCanEverAffectNavigation(false);
	Rider->bUseAttachParentBound = true;
	Rider->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	Rider->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
	Prop = CreateDefaultSubobject<UStaticMeshComponent>("Prop");
	Prop->SetupAttachment(Body);
	Prop->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Prop->SetGenerateOverlapEvents(false);
	Prop->SetCanEverAffectNavigation(false);
	Prop->bUseAttachParentBound = true;
	for (int32 i = 0; i < 4; ++i)
	{
		Wheels[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Wheel%d"), i));
		Wheels[i]->SetupAttachment(Hull);
		Wheels[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Wheels[i]->SetGenerateOverlapEvents(false);
		Wheels[i]->SetCanEverAffectNavigation(false);
	}
}

void ARaceRival::Setup(const FRaceRivalRow& Who, const FRaceType& What)
{
	const FBuild& B = BuildOf(What.Name);
	const FString Slot = Who.Name.ToString();
	HullHeight = B.Height; WheelRadius = B.Radius; PivotHeight = B.Pivot; LeanAmount = B.Lean;

	Hull->SetBoxExtent(B.Box);
	Hull->BodyInstance.bUseCCD = !FPhoneRealCpu::RaceRivalLean();
	UPhysicalMaterial* Slick = NewObject<UPhysicalMaterial>(this);
	Slick->Friction = 0.12f;
	Slick->bOverrideFrictionCombineMode = true;
	Slick->FrictionCombineMode = EFrictionCombineMode::Min;
	Slick->Restitution = 0.2f;
	Hull->SetPhysMaterialOverride(Slick);
	Hull->SetSimulatePhysics(true);
	Hull->SetMassOverrideInKg(NAME_None, What.Mass);
	Hull->SetLinearDamping(0.f);
	Hull->SetAngularDamping(0.05f);
	Hull->SetCenterOfMass(FVector(0, 0, -20));
	Hull->BodyInstance.SetMaxAngularVelocityInRadians(14.f, false);
	Hull->OnComponentHit.AddDynamic(this, &ARaceRival::Touched);

	Body->SetRelativeLocationAndRotation(FVector(0, 0, -HullHeight), FRotator(0, -90, 0));
	Body->SetStaticMesh(Load<UStaticMesh>(TEXT("Rivals"), Slot + TEXT("_Body")));
	for (int32 i = 0; i < 4; ++i)
	{
		static const int32 Art[4] = { 1, 0, 3, 2 }; // the export lists front right, front left, rear right, rear left
		Wheels[i]->SetStaticMesh(Load<UStaticMesh>(TEXT("Rivals"), FString::Printf(TEXT("%s_Wheel%d"), *Slot, Art[i])));
	}
	if (What.Name == "Kart") Prop->SetStaticMesh(Load<UStaticMesh>(TEXT("Rivals"), Slot + TEXT("_Prop")));
	Prop->SetRelativeLocation(FVector(0, -157.2, 79));
	if (USkeletalMesh* Mesh = Load<USkeletalMesh>(TEXT("Riders/") + Slot, TEXT("Rider"))) Rider->SetSkeletalMeshAsset(Mesh);
	RideClip = Load<UAnimSequence>(TEXT("Riders/") + Slot, TEXT("Ride"));
	WipeClip = Load<UAnimSequence>(TEXT("Riders/") + Slot, TEXT("Wipeout"));
	if (RideClip) { Rider->PlayAnimation(RideClip, true); Rider->SetPosition(FMath::FRandRange(0.f, 2.f)); }

	Tuning = NewObject<UBuggyTuning>(this);
	Tuning->SpringHz = 1.9f; Tuning->DampingIn = 0.4f; Tuning->DampingOut = 0.34f;
	TuneTo(What, UBuggyTuning::Get());

	const float X = B.Base * 0.5f, Y = B.PhysTrack * 0.5f, Z = B.PhysRadius - HullHeight;
	FScopeLock Lock(&Guard);
	Sim.Mounts[0] = FVector(X, -Y, Z); Sim.Mounts[1] = FVector(X, Y, Z);
	Sim.Mounts[2] = FVector(-X, -Y, Z); Sim.Mounts[3] = FVector(-X, Y, Z);
	for (float& R : Sim.Radii) R = B.PhysRadius;
	Sim.World = GetWorld();
	Sim.Self = this;
	Sim.WaterLevel = 2.f;
	Sim.State.Boost = 0.4f;
	bReady = true;
}

void ARaceRival::TuneTo(const FRaceType& What, const UBuggyTuning& Car)
{
	FScopeLock Lock(&Guard);
	BaseTop = What.TopSpeed * Car.TopSpeed;
	BaseBoost = What.BoostSpeed * Car.BoostTopSpeed;
	Tuning->TopSpeed = BaseTop;
	Tuning->BoostTopSpeed = BaseBoost;
	Tuning->EngineAccel = BaseAccel = What.Accel * Car.EngineAccel;
	Tuning->BoostAccel = What.Accel * Car.BoostAccel;
	Tuning->BoostSeconds = What.BoostSeconds;
	Tuning->DriftHoldSpeed = Car.DriftHoldSpeed;
	Tuning->SideGrip = What.SideGrip;
}

void ARaceRival::EndPlay(const EEndPlayReason::Type Reason)
{
	{
		FScopeLock Lock(&Guard);
		bReady = false;
		Sim.World = nullptr;
		Sim.Self = nullptr;
		Sim.Others.Reset();
	}
	Super::EndPlay(Reason);
}

void ARaceRival::AsyncPhysicsTickActor(float Dt, float SimTime)
{
	Super::AsyncPhysicsTickActor(Dt, SimTime);
	FScopeLock Lock(&Guard);
	if (!bReady) return;
	if (FBodyInstanceAsyncPhysicsTickHandle Handle = Hull->GetBodyInstanceAsyncPhysicsTickHandle()) Sim.Step(Dt, *Handle.operator->(), Shared, *Tuning);
}

void ARaceRival::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ARaceRival_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Race);
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f); // as far as its physics came
	TArray<FBuggyLanding> Landed;
	{
		FScopeLock Lock(&Guard);
		State = Sim.State;
		for (FBuggyLanding L; Sim.TakeLanding(L);) Landed.Add(L);
		if (!bManualLatch)
		{
			Shared = bHold || bDown ? FBuggyInput() : Input;
			Tuning->TopSpeed = NowTop;
			Tuning->BoostTopSpeed = NowBoost;
		}
	}
	for (const FBuggyLanding& L : Landed) OnLand.ExecuteIfBound(this, L);
	const bool bLeanRival = FPhoneRealCpu::RaceRivalLean();
	const bool bWantCcd = !bLeanRival;
	if (bool(Hull->BodyInstance.bUseCCD) != bWantCcd)
	{
#if !defined(WB_HARNESS)
		Hull->BodyInstance.SetUseCCD(bWantCcd);
#else
		Hull->BodyInstance.bUseCCD = bWantCcd;
#endif
	}
	if (!bDown)
	{
		bool bNearOther = false;
		if (bLeanRival)
		{
			const FVector MyLoc = GetActorLocation();
			const double NearSq = FMath::Square(1500.0);
			for (const AActor* Other : Racers)
			{
				if (Other && Other != this && FVector::DistSquared(MyLoc, Other->GetActorLocation()) < NearSq)
				{
					bNearOther = true;
					break;
				}
			}
		}
		const bool bNeedTop = !bLeanRival || bNearOther || GetActorUpVector().Z < 0.72 || State.GroundedWheels < 2;
		const ECollisionEnabled::Type WantTop = bNeedTop ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision;
		if (Top->GetCollisionEnabled() != WantTop) Top->SetCollisionEnabled(WantTop);
	}
	// On its roof or side: hop, and the car rights itself in the air, the same as the player's buggy.
	const bool bLying = !bHold && !bDown && State.GroundedWheels < 2 && State.Velocity.Size() < 350.f && !ABuggyPawn::InBounce(State, GetActorUpVector().Z);
	LyingTime = bLying ? LyingTime + Dt : 0.f;
	if (LyingTime > 0.55f)
	{
		LyingTime = -0.6f;
		Hull->AddImpulse(FVector(0, 0, 520.f), NAME_None, true);
		FScopeLock Lock(&Guard);
		Sim.ClearAir();
	}
	MoveParts(Dt);
	MakeJets();
}

void ARaceRival::LatchInput()
{
	FScopeLock Lock(&Guard);
	Shared = bHold || bDown ? FBuggyInput() : Input;
	Tuning->TopSpeed = NowTop;
	Tuning->BoostTopSpeed = NowBoost;
}

void ARaceRival::SetSpeed(float InTop, float InBoostTop, float InPull)
{
	NowTop = InTop; NowBoost = InBoostTop;
	FScopeLock Lock(&Guard);
	Tuning->EngineAccel = BaseAccel * InPull;
}

void ARaceRival::AddBoost(float Amount)
{
	FScopeLock Lock(&Guard);
	Sim.AddBoost(Amount);
}

void ARaceRival::SetOthers(const TArray<const AActor*>& InRacers)
{
	Racers = InRacers;
	FScopeLock Lock(&Guard);
	Sim.Others = InRacers;
}

void ARaceRival::ResetState()
{
	Input = FBuggyInput();
	for (float& WT : WheelTurn) WT = 0.f;
	PropTurn = Lean = Dive = 0.f;
	LyingTime = 0.f;
	FScopeLock Lock(&Guard);
	Sim.ResetAll();
	Shared = FBuggyInput();
	State = Sim.State;
}

void ARaceRival::PlaceAt(const FVector& Where, const FVector& Heading, float Speed)
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(RivalPlace), true, this);
	Q.AddIgnoredActors(Racers);
	FVector Ground = Where, Up = FVector::UpVector;
	PutBack::Floor(*GetWorld(), Where, 3000.f, HullHeight + 115.f, Q, Ground, Up); // 115: the top's middle and its half height
	const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Heading.GetSafeNormal2D()).ToQuat();
	const FVector Vel = Turn.GetForwardVector() * Speed * 100.f;
	SetActorLocationAndRotation(Ground + Up * (HullHeight + 10.f), Turn, false, nullptr, ETeleportType::ResetPhysics);
	Hull->SetPhysicsLinearVelocity(Vel);
	Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	{
		FScopeLock Lock(&Guard);
		Sim.ResetMotion(Vel, Speed * 100.f);
		State = Sim.State;
	}
	LyingTime = 0.f;
}

void ARaceRival::Knock(const FVector& Push, float SpinSeconds, float Side)
{
	Hull->AddImpulse(Push, NAME_None, true);
	FScopeLock Lock(&Guard);
	if (SpinSeconds > 0.f) Sim.SpinOut(SpinSeconds, FMath::Max(1, FMath::RoundToInt(SpinSeconds * 1.6f)), Side);
}

bool ARaceRival::Hides(const FVector& Eye, const FVector& To) const
{
	const FVector Ahead = GetActorForwardVector().GetSafeNormal2D();
	FSeeCar::FBody Is;
	Is.At = GetActorLocation() - FVector(0, 0, HullHeight); Is.Way = FVector2f(FVector2D(Ahead));
	Is.Long = 140.f * Shown; Is.Wide = 60.f * Shown; Is.Tall = (bDown ? 80.f : 180.f) * Shown;
	if (FSeeCar::FreeOf(Is, Eye, To, 0.f) < 1.f) return true;
	if (!bDown) return false;
	Is.At = FlyPos - FVector(0, 0, 80.f * RiderShown); Is.Long = Is.Wide = 40.f * RiderShown; Is.Tall = 160.f * RiderShown;
	return FSeeCar::FreeOf(Is, Eye, To, 0.f) < 1.f;
}

FVector ARaceRival::RiderAt() const { return bDown ? FlyPos : GetActorLocation() + FVector(0, 0, 40); }

void ARaceRival::Wipeout(const FVector& Push, float SpinSide)
{
	if (bDown) return;
	Knock(Push * 0.35f + FVector(0, 0, 180), 2.f, SpinSide != 0.f ? SpinSide : (FMath::RandBool() ? 1.f : -1.f));
	bDown = true;
	Rider->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	RiderShown = FRaceFeel::LensRoom > 0.f ? Shown : 1.f; // the ride may be small in front of the lens, and the rider grows back as they fly away from it
	Rider->SetWorldScale3D(FVector(RiderShown));
	if (WipeClip) Rider->PlayAnimation(WipeClip, false);
	FlyTurn = Rider->GetComponentQuat();
	FlyPos = Rider->GetComponentLocation() + FlyTurn.RotateVector(FVector(0, 0, PivotHeight));
	FlyVel = State.Velocity * 0.75f + Push * 0.6f + FVector(FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(720.f, 980.f));
	FlyAxis = (FlyTurn.GetRightVector() + FMath::VRand() * 0.6f).GetSafeNormal();
	FlySpin = FMath::FRandRange(7.f, 11.f) * (FMath::RandBool() ? 1.f : -1.f);
	Top->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ARaceRival::ClimbBackOn()
{
	if (!bDown) return;
	bDown = false;
	LyingTime = 0.f;
	Rider->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	Rider->SetRelativeTransform(FTransform::Identity);
	if (RideClip) Rider->PlayAnimation(RideClip, true);
	Top->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void ARaceRival::SetGhost(bool bGhost)
{
	const ECollisionResponse R = bGhost ? ECR_Ignore : ECR_Block;
	if (Hull->GetCollisionResponseToChannel(ECC_Vehicle) == R) return;
	Hull->SetCollisionResponseToChannel(ECC_Vehicle, R);
	Top->SetCollisionResponseToChannel(ECC_Vehicle, R);
}

bool ARaceRival::HasRoom() const
{
	const FTransform Me(GetActorQuat(), GetActorLocation()); const FVector Half = Hull->GetScaledBoxExtent();
	for (const AActor* Other : Racers)
	{
		const UBoxComponent* Box = Other ? Cast<UBoxComponent>(Other->GetRootComponent()) : nullptr;
		if (!Box || Box->GetCollisionResponseToChannel(ECC_Vehicle) != ECR_Block) continue; // two ghosts pass through each other
		// The other car's box as wide as it is from here, however it's turned. A little more than touching, so they also have room to steer.
		const FQuat Turn = Me.GetRotation().Inverse() * Other->GetActorQuat(); const FVector Its = Box->GetScaledBoxExtent(), Off = Me.InverseTransformPositionNoScale(Other->GetActorLocation());
		const FVector Wide = Turn.GetAxisX().GetAbs() * Its.X + Turn.GetAxisY().GetAbs() * Its.Y + Turn.GetAxisZ().GetAbs() * Its.Z;
		if (FMath::Abs(Off.X) < Half.X + Wide.X + 10. && FMath::Abs(Off.Y) < Half.Y + Wide.Y + 10. && FMath::Abs(Off.Z) < Half.Z + Wide.Z + 90.) return false; // 90: the riders and roofs on top
	}
	return true;
}

void ARaceRival::Touched(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, FVector, const FHitResult& Hit)
{
	const FVector N(Hit.ImpactNormal);
	const FVector Away = ((GetActorLocation() - Hit.ImpactPoint) | N) >= 0 ? N : -N; // from what it hit towards this rival
	if (Racers.Contains(Other)) { OnTouch.ExecuteIfBound(this, Other, Hit.ImpactPoint, -Away); return; }
	FScopeLock Lock(&Guard);
	Sim.Scrape(Away);
}

void ARaceRival::MakeJets()
{
	if (bDown || (!State.bBoosting && !ABuggyPawn::bJetsAlways) || ABuggyPawn::KickShown <= 0.f) return;
	const FTransform Seen = Drawn();
	const int32 Ride = LeanAmount > 0.3f ? 0 : LeanAmount < 0.1f ? 2 : 1;
	for (const float Side : { 1.f, -1.f })
	{
		if (Ride == 1 && Side < 0.f) break; // the sled has one engine, in the middle
		ABuggyPawn::Jet(this, Seen.TransformPosition(PipeAt(Ride, Side)), -Seen.GetUnitAxis(EAxis::X), float(GetWorld()->GetTimeSeconds()) + Side * 0.1f, 0.f, 0.9f * FMath::Min(ABuggyPawn::KickShown, 1.f));
	}
}

FTransform ARaceRival::Drawn() const { return FTransform(FRotator(0, -90, 0), FVector(0, 0, -HullHeight)).Inverse() * Body->GetComponentTransform(); }

void ARaceRival::MoveParts(float Dt)
{
	const FQuat Art(FRotator(0, -90, 0));
	const FBuild& B = BuildOf(LeanAmount > 0.3f ? FName("Board") : LeanAmount < 0.1f ? FName("Boat") : FName("Kart"));
	const float Speed = State.Velocity.Size() * 0.01f;
	const float Droop = Tuning->TravelDown * 100.f, Travel = (Tuning->TravelDown + Tuning->TravelUp) * 100.f + 4.f;

	// Boards lean into turns like surfers do; heavier rides roll out a little.
	const float Turning = State.GroundedWheels ? FMath::Clamp((float)State.AngularVelocity.Z * Speed / 28.f, -1.f, 1.f) : 0.f;
	Lean = FMath::FInterpTo(Lean, (LeanAmount > 0.3f ? 1.f : -1.f) * Turning * LeanAmount, Dt, 7.f);
	Dive = FMath::FInterpTo(Dive, State.bBoosting ? 0.10f : 0.f, Dt, 6.f);
	const FQuat Tilt = FQuat(FVector::ForwardVector, -Lean) * FQuat(FVector::RightVector, -Dive);
	Body->SetRelativeLocationAndRotation(FVector(0, 0, -HullHeight), Tilt * Art);
	// Only the picture gets smaller, around where the ride touches the ground.
	const float WasShown = Shown;
	const float Fits = FRaceFeel::RivalSize(GetActorLocation());
	const FVector Foot = GetActorLocation() - GetActorUpVector() * HullHeight;
	Shown = FMath::FInterpTo(Shown, Fits, Dt, Fits < Shown ? 16.f : 9.f); // out of the way faster than back
	Shown = FMath::Min(Shown, FRaceFeel::FitLens(Foot, Foot + GetActorUpVector() * (bDown ? 80.f : 190.f), 170.f));
	if (Shown > 0.999f) Shown = 1.f;
	if (Shown != WasShown)
	{
		Body->SetRelativeScale3D(FVector(Shown));
		for (const TObjectPtr<UStaticMeshComponent>& Wheel : Wheels) Wheel->SetRelativeScale3D(FVector(Shown));
	}

	for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		WheelTurn[i] = FMath::Fmod(WheelTurn[i] + W.SpinSpeed * B.PhysRadius / WheelRadius * Dt, 2.f * PI);
		const FQuat Steer(FVector::UpVector, i < 2 ? FMath::DegreesToRadians(State.SteerAngle) : 0.f);
		const FVector At((i < 2 ? 0.5f : -0.5f) * B.Base, (i % 2 ? 0.5f : -0.5f) * B.Track, WheelRadius - HullHeight + FMath::Clamp(W.Lift, 0.f, Travel) - Droop);
		Wheels[i]->SetRelativeLocationAndRotation(FVector(0, 0, -HullHeight) + (At + FVector(0, 0, HullHeight)) * Shown, Steer * FQuat(FVector::RightVector, WheelTurn[i]) * Art);
	}
	if (Prop->GetStaticMesh())
	{
		PropTurn = FMath::Fmod(PropTurn + (6.f + Speed * 1.6f + (State.bBoosting ? 30.f : 0.f)) * Dt, 2.f * PI);
		Prop->SetRelativeRotation(FQuat(FVector::RightVector, PropTurn));
	}

	if (bDown)
	{
		FlyVel.Z -= 1500.f * Dt; // a bit heavier than real, so it reads as slapstick
		FVector Next = FlyPos + FlyVel * Dt;
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(RiderFly), false, this);
		Q.AddIgnoredActors(Racers);
		if (GetWorld()->SweepSingleByChannel(Hit, FlyPos, Next, FQuat::Identity, ECC_Vehicle, FCollisionShape::MakeSphere(38.f), Q) && !Hit.bStartPenetrating)
		{
			Next = Hit.Location + Hit.ImpactNormal * 1.f;
			const float In = FlyVel | Hit.ImpactNormal;
			FlyVel -= Hit.ImpactNormal * (In * 1.45f);
			FlyVel *= 0.68f;
			FlySpin *= 0.72f;
		}
		else if (Next.Z < 20.f) { Next.Z = 20.f; FlyVel *= 0.3f; FlyVel.Z = 60.f; FlySpin *= 0.5f; }
		FlyPos = Next;
		FlyTurn = FQuat(FlyAxis, FlySpin * Dt) * FlyTurn;
		FlyTurn.Normalize();
		// The rider can fly right into the lens, and one who fills the picture hides everything.
		RiderShown = FMath::Min(FMath::FInterpTo(RiderShown, FRaceFeel::LensRoom > 0.f ? FRaceFeel::RivalSize(FlyPos) : 1.f, Dt, 9.f), FRaceFeel::FitLens(FlyPos, FlyPos, 150.f));
		if (RiderShown > 0.999f) RiderShown = 1.f;
		Rider->SetWorldScale3D(FVector(RiderShown));
		Rider->SetWorldLocationAndRotation(FlyPos - FlyTurn.RotateVector(FVector(0, 0, PivotHeight * RiderShown)), FlyTurn);
	}
}
