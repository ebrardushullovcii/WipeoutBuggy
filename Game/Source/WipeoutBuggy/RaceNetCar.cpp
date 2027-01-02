#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "EngineSound.h"
#include "Engine/StaticMesh.h"
#include "FirstLook.h"
#include "Materials/MaterialInterface.h"
#include "NewCarLooks.h"
#include "PuffField.h"
#include "Sea.h"
#include "CarModels.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "RaceDirector.h"
#include "RaceNet.h"
#include "RaceRival.h"
#include "RaceTape.h"

// Cars in an online race: the tape that remembers where each one was, and the cars of other people, which are racers like the Tank Chasers, only with a car's body, numbers and looks.

void ABuggyPawn::StartTape() { FScopeLock Lock(&Guard); Tape = MakeShared<FRaceTape>(); }
bool ABuggyPawn::LastMoment(FCarMoment& Out) const { FScopeLock Lock(&Guard); return Tape && Tape->Last(Out); }

ABuggyPawn* ABuggyPawn::MakeLook(UWorld* World, const FCarModel& Car, FName Who, const FTransform& At)
{
	// Like the car in the menus: a model without controller, driving or collisions. But it's out on the road, so it gets dust and flames too.
	ABuggyPawn* Look = World->SpawnActorDeferred<ABuggyPawn>(ABuggyPawn::StaticClass(), At, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!Look) return nullptr;
	Look->bPortrait = true;
	Look->bAsyncPhysicsTickEnabled = false;
	Look->Sound->bAutoActivate = false;
	Look->SetActorEnableCollision(false);
	Look->Hull->SetSimulatePhysics(false);
	Look->FinishSpawning(At);
	Look->SetActorTickEnabled(false);
	Look->Shape = &Car;
	Look->DriverNow = Who;
	Look->Dress();
	FNewCarLooks::Wear(Look->NewLooks, *Look, true);
	for (int32 i = 0; i < 4; ++i) { Look->Sim.Mounts[i] = Car.Wheels[i] - FVector(0, 0, Car.HullHeight); Look->Sim.Radii[i] = Car.Radius[i]; }
	const auto Get = [](const TCHAR* Path) { return FSoftObjectPath(Path).TryLoad(); };
	Look->Puffs->SetStaticMesh(Cast<UStaticMesh>(Get(TEXT("/Engine/BasicShapes/Sphere.Sphere"))));
	Look->Dust->SetStaticMesh(Look->Puffs->GetStaticMesh());
	if (UMaterialInterface* M = Cast<UMaterialInterface>(Get(TEXT("/Game/Art/Materials/M_Puff.M_Puff")))) Look->Puffs->SetMaterial(0, M);
	if (UMaterialInterface* M = Cast<UMaterialInterface>(Get(TEXT("/Game/Art/Materials/M_Mist.M_Mist")))) Look->Dust->SetMaterial(0, M);
	Look->Puffs->Prewarm(); Look->Dust->Prewarm();
	Look->Sea = ASea::Get(World);
	FFirstLook::Wear(*Look);
	return Look;
}

void ABuggyPawn::ShowAs(const FTransform& At, const FBuggyState& Does, const UBuggyTuning& Numbers, const FBuggyInput& In, float Dt)
{
	SetActorTransform(FTransform(At.GetRotation(), At.GetLocation()), false, nullptr, ETeleportType::TeleportPhysics);
	State = Does;
	Own = const_cast<UBuggyTuning*>(&Numbers); // the same object, so it stays alive with the car
	bAutoDrive = true;
	AutoInput = Used = In;
	CamClock += Dt;
	MoveParts(Dt);
	MakeEffects(Dt);
}

void ARaceRival::StartTape() { FScopeLock Lock(&Guard); Tape = MakeShared<FRaceTape>(); }
bool ARaceRival::LastMoment(FCarMoment& Out) const { FScopeLock Lock(&Guard); return Tape && Tape->Last(Out); }

void ARaceRival::Mirror(const FCarMoment& Is, const FBuggyInput& Does, float Boost, bool bFresh)
{
	Input = Does;
	FScopeLock Lock(&Guard);
	Sim.State.Boost = Boost;
	if (bFresh) Sim.ResetMotion(Is.V, float(Is.V | Is.R.GetForwardVector()));
	if (Tape) Tape->Aim(Is, bFresh);
}

void ARaceRival::PushAway(const FVector& Push, float SpinSeconds, float Side, float DeafFor)
{
	Knock(Push, SpinSeconds, Side);
	FScopeLock Lock(&Guard);
	if (FCarMoment Is; Tape && Tape->Last(Is)) Tape->Deaf = Is.T + DeafFor;
}

void ARaceRival::BeCar(const FCarModel& Shape, FName Driver, TFunctionRef<void(UBuggyTuning&)> Numbers)
{
	Car = Shape.Name;
	HullHeight = Shape.HullHeight;
	Hull->SetBoxExtent(Shape.Hull);
	Hull->BodyInstance.InertiaTensorScale = Shape.Inertia;
	Hull->SetMassOverrideInKg(NAME_None, Shape.Mass);
	Hull->SetCenterOfMass(FVector(0, 0, Shape.CentreOfMass));
	Top->SetCapsuleSize(Shape.RoofSize.X, Shape.RoofSize.Y);
	Top->SetRelativeLocationAndRotation(Shape.Roof, FRotator(0, 0, 90));
	UBuggyTuning* T = DuplicateObject(&UBuggyTuning::Plain(), this);
	Numbers(*T);
	{
		FScopeLock Lock(&Guard);
		Tuning = T;
		BaseTop = NowTop = T->TopSpeed; BaseBoost = NowBoost = T->BoostTopSpeed; BaseAccel = T->EngineAccel;
		for (int32 i = 0; i < 4; ++i) { Sim.Mounts[i] = Shape.Wheels[i] - FVector(0, 0, Shape.HullHeight); Sim.Radii[i] = Shape.Radius[i]; }
	}
	// Its own ride stays at home. A car that only shows itself goes along instead, as in the menus, with everything that moves on it.
	TArray<UStaticMeshComponent*> Own = { Body, Prop, Wheels[0], Wheels[1], Wheels[2], Wheels[3] };
	for (UStaticMeshComponent* C : Own) { C->SetStaticMesh(nullptr); C->SetVisibility(false); }
	Rider->SetVisibility(false);
	if (ABuggyPawn* Look = ABuggyPawn::MakeLook(GetWorld(), Shape, Driver, GetActorTransform())) { CarLook = Look; Look->SetOwner(this); }
}

void ARaceRival::MoveCar(float Dt) { if (ABuggyPawn* Look = CarLook.Get()) Look->ShowAs(GetActorTransform(), State, *Tuning, Shared, Dt); }

void FRaceNet::Ghost(FRacer& X, bool bOn)
{
	if (!X.Car) return;
	const ECollisionResponse How = bOn ? ECR_Ignore : ECR_Block;
	UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(X.Car->GetRootComponent());
	if (!Root || Root->GetCollisionResponseToChannel(ECC_Vehicle) == How) return;
	Root->SetCollisionResponseToChannel(ECC_Vehicle, How);
	TArray<UCapsuleComponent*> Roofs;
	X.Car->GetComponents(Roofs);
	for (UCapsuleComponent* C : Roofs) C->SetCollisionResponseToChannel(ECC_Vehicle, How);
}

bool FRaceNet::EndGhost(const ARaceDirector& Race, FRacer& X)
{
	for (const FRacer& O : Race.Racers) if (O.Id != X.Id && O.Ghost <= 0.f && !O.bFinished && FVector::DistSquared(O.Pos, X.Pos) < FMath::Square(450.)) return false;
	Ghost(X, false);
	return true;
}
