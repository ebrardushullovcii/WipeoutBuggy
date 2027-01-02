#include "TankGuards.h"
#include "PhoneCpu.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TuneMenu.h"
#include "TunePanel.h"

namespace TankGuards
{
	/** The side a car touches, from A to B, seen from above in metres from the tank's middle. The wall is this deep, on the right of the way from A to B. */
	struct FFace { FVector2D A, B; double Depth, Top; bool bBothEnds; };

	// One quarter of the tank. The others are its mirror images. In the garage the walls end under the ceiling, outside where the tank's belly hangs over them.
	// They stand in front of the feet of the columns, because a front wheel that finds one of those climbs it.
	static const FFace Faces[] = {
		// The mouth of the side room, with its door posts. It reaches across the middle, so there is one per side.
		{ { 4.05, -6. }, { 4.05, 6. }, 2.5, 5.5, false },
		// The entrance is narrower than the garage behind it. This leads a car out to the column there.
		{ { 4.05, 6. }, { 3.25, 12.8 }, 0.6, 5.5, true },
		// Outside: from that column to the foot of the next one, along the foot, on to the third column, and across to the other half.
		{ { 5.18, 13.91 }, { 7.3, 12.1 }, 1.6, 9., true },
		{ { 7.3, 12.1 }, { 9., 10.95 }, 2., 9., true },
		{ { 9., 10.95 }, { 13.5, 4.9 }, 1.6, 9., true },
		{ { 13.5, 4.9 }, { 13.5, -4.9 }, 1.6, 9., false },
	};
	// The column at the entrance gets a round one, a little wider than its foot.
	constexpr double ColumnX = 4.4, ColumnY = 13., ColumnRadius = 1.2, ColumnTop = 9.;
	// The post of the sign beside one entrance, as Unreal counts, and a circle around the whole sign. The other one stands on the opposite side.
	constexpr double SignX = 9.6, SignY = -19.2, SignRadius = 2.3;
	constexpr double Bottom = -1.0; // the ground isn't level everywhere
	// Up to the knee the walls lean over the car, so that one driving straight at them is held down instead of climbing up. The line from A to B is at the height of
	// a bumper. Above the knee they lean back just as much, so that a car falling off the tank slides down and never lands on their upper edge.
	constexpr double Lean = 8., Bumper = 0.5, Knee = 2.5;
}

ATankGuards::ATankGuards()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ATankGuards::BeginPlay()
{
	Super::BeginPlay();
	using namespace TankGuards;
	const bool bStatic = FPhoneCpu::Physics();
	if (bStatic && RootComponent) RootComponent->SetMobility(EComponentMobility::Static);
	const auto Add = [this, bStatic](UShapeComponent* Wall, const FVector& At, const FQuat& Turn)
	{
		if (bStatic) Wall->SetMobility(EComponentMobility::Static);
		Wall->SetupAttachment(RootComponent);
		Wall->SetRelativeLocationAndRotation(At * 100., Turn);
		Wall->SetCollisionObjectType(ECC_WorldStatic);
		Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
		Wall->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
		Wall->SetCanEverAffectNavigation(false);
		Wall->SetGenerateOverlapEvents(false);
		Wall->RegisterComponent();
		Walls.Add(Wall);
	};
	const double S = FMath::Sin(FMath::DegreesToRadians(Lean)), C = FMath::Cos(FMath::DegreesToRadians(Lean));
	for (const double X : { 1.0, -1.0 })
		for (const double Y : { 1.0, -1.0 })
		{
			for (const FFace& F : Faces)
			{
				if (Y < 0 && !F.bBothEnds) continue;
				const FVector2D Way = (F.B - F.A).GetSafeNormal(), Middle = (F.A + F.B) * 0.5;
				const FVector Along(Way.X * X, Way.Y * Y, 0), Behind(Way.Y * X, -Way.X * Y, 0);
				const FVector Edge = FVector(Middle.X * X, Middle.Y * Y, Bumper) - Behind * (Knee - Bumper) * S / C + FVector::UpVector * (Knee - Bumper);
				for (const double Side : { -1.0, 1.0 }) // below the knee and above it
				{
					const FVector Up = FVector::UpVector * C + Behind * S * Side, In = Behind * C - FVector::UpVector * S * Side;
					const double Tall = (Side < 0 ? Knee - Bottom : F.Top - Knee) / C;
					UBoxComponent* Box = NewObject<UBoxComponent>(this);
					Box->SetBoxExtent(FVector((F.B - F.A).Size(), F.Depth, Tall) * 50.);
					Add(Box, Edge + (In * F.Depth + Up * Tall * Side) * 0.5, FRotationMatrix::MakeFromXZ(Along, Up).ToQuat());
				}
			}
			UCapsuleComponent* Column = NewObject<UCapsuleComponent>(this);
			Column->SetCapsuleSize(ColumnRadius * 100., (ColumnTop - Bottom) * 50. + ColumnRadius * 100.);
			Add(Column, FVector(ColumnX * X, ColumnY * Y, (Bottom + ColumnTop) * 0.5), FQuat::Identity);
		}
	Apply();
}

void ATankGuards::Apply()
{
	for (UShapeComponent* Wall : Walls)
	{
		// Physics only: things that look for the ground or for a car with a trace go straight through.
		Wall->SetCollisionEnabled(bOn ? ECollisionEnabled::PhysicsOnly : ECollisionEnabled::NoCollision);
		Wall->SetHiddenInGame(!bShown);
	}
}

float ATankGuards::PastSign(const FHitResult& Hit, const FVector& From, const FVector& To)
{
	const UStaticMeshComponent* Tank = bPastSigns ? Cast<UStaticMeshComponent>(Hit.GetComponent()) : nullptr;
	if (!Tank || !Tank->GetStaticMesh() || Tank->GetStaticMesh()->GetName() != TEXT("Water_tank")) return -1.f;
	for (const double Side : { 1.0, -1.0 })
	{
		const FVector2D Post = FVector2D(Tank->Bounds.Origin) + FVector2D(TankGuards::SignX, TankGuards::SignY) * Side * 100.;
		const double R = TankGuards::SignRadius * 100.;
		if (FVector2D::Distance(FVector2D(Hit.ImpactPoint), Post) > R) continue;
		// Where the line leaves the circle around the post.
		const FVector2D A = FVector2D(From) - Post, D = FVector2D(To - From);
		const double Long = FMath::Max(D | D, 1.), Half = (A | D) / Long, Rest = Half * Half - ((A | A) - R * R) / Long;
		return Rest > 0. ? float(FMath::Clamp(-Half + FMath::Sqrt(Rest), 0., 1.)) : 0.f;
	}
	return -1.f;
}

namespace TankGuards
{
	/** The same as ATankGuards::Behind, in metres from the tank's middle and foot. */
	static bool BehindAt(const FVector& At)
	{
		const double X = FMath::Abs(At.X), Y = FMath::Abs(At.Y);
		if (At.Z < Bottom || At.Z > Faces[0].Top) return false;
		// The lane through the middle is open, and so is everything beyond the tank's two ends.
		const FFace& Entrance = Faces[1];
		const double Lane = Y <= Entrance.A.Y ? Entrance.A.X : FMath::Lerp(Entrance.A.X, Entrance.B.X, FMath::Min((Y - Entrance.A.Y) / (Entrance.B.Y - Entrance.A.Y), 1.));
		if (X <= Lane) return false;
		// The outside walls, from the tank's end to its middle: the first one that reaches this far along the tank says how far out the closed space goes.
		for (int32 i = 2; i < UE_ARRAY_COUNT(Faces); ++i)
		{
			const FFace& F = Faces[i];
			const double From = FMath::Min(F.A.Y, F.B.Y), To = FMath::Max(F.A.Y, F.B.Y);
			if (Y > To || (Y < From && From > 0.)) continue;
			return X < (F.A.Y == F.B.Y ? FMath::Max(F.A.X, F.B.X) : FMath::Lerp(F.A.X, F.B.X, FMath::Clamp((Y - F.A.Y) / (F.B.Y - F.A.Y), 0., 1.)));
		}
		return false;
	}
}

bool ATankGuards::Behind(const UWorld* World, const FVector& Where)
{
	if (!bOn || !World) return false;
	for (TActorIterator<ATankGuards> It(World); It; ++It)
		if (TankGuards::BehindAt((Where - It->GetActorLocation()) / 100.)) return true;
	return false;
}

void ATankGuards::Refresh(UWorld* World)
{
	if (World) for (TActorIterator<ATankGuards> It(World); It; ++It) It->Apply();
}

void UTankGuardStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoTankGuards"))) ATankGuards::bOn = false; // for tests that compare
	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (!C || !C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("Water_tank")) continue;
		// The model was made where it stands on the coast, so its own zero is far away. Its middle and its foot are the same on every map.
		const FBox Box = C->Bounds.GetBox();
		World.SpawnActor<ATankGuards>(FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z), FRotator::ZeroRotator);
		return;
	}
}

namespace TankGuardLines
{
	// On the page about driving, after its own lines.
	static FTunePageMaker Page(TEXT("Driving"), 11, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Smooth walls at the tank, so no car gets caught"), "TankGuards", [] { return ATankGuards::bOn; }, [Me](bool b) { ATankGuards::bOn = b; ATankGuards::Refresh(Me->World()); }).Starts(1).EveryCar();
		P.Switch(TEXT("Show these walls as lines"), "TankGuardsShown", [] { return ATankGuards::bShown; }, [Me](bool b) { ATankGuards::bShown = b; ATankGuards::Refresh(Me->World()); }).Starts(0).EveryCar();
		P.Switch(TEXT("The camera looks past the two signs at the tank"), "TankSigns", [] { return ATankGuards::bPastSigns; }, [](bool b) { ATankGuards::bPastSigns = b; }).Starts(1).EveryCar();
	});
}
