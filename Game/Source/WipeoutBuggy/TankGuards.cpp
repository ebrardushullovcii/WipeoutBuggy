#include "TankGuards.h"
#include "Components/BoxComponent.h"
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
	static const FFace Faces[] = {
		// The mouth of the side room, with its door posts. It reaches across the middle, so there is one per side.
		{ { 4.05, -6.5 }, { 4.05, 6.5 }, 2.5, 5.5, false },
		// The entrance is narrower than the garage behind it. This leads a car out past that edge.
		{ { 4.05, 6.5 }, { 3.7, 9.8 }, 0.6, 5.5, true },
		// Outside from column to column: from the entrance to the next one, on to the third, and across to the other half.
		{ { 4.94, 13.59 }, { 7.97, 11.16 }, 1.6, 9., true },
		{ { 7.97, 11.16 }, { 13.05, 4.45 }, 1.4, 9., true },
		{ { 13.05, 4.45 }, { 13.05, -4.45 }, 1.4, 9., false },
	};
	constexpr double Bottom = -1.0; // the ground isn't level everywhere
}

ATankGuards::ATankGuards()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ATankGuards::BeginPlay()
{
	Super::BeginPlay();
	using namespace TankGuards;
	for (const FFace& F : Faces)
		for (const double X : { 1.0, -1.0 })
			for (const double Y : { 1.0, -1.0 })
			{
				if (Y < 0 && !F.bBothEnds) continue;
				const FVector2D Along = (F.B - F.A).GetSafeNormal(), Behind(Along.Y, -Along.X);
				const FVector2D Middle = (F.A + F.B) * 0.5 + Behind * F.Depth * 0.5;
				UBoxComponent* Box = NewObject<UBoxComponent>(this);
				Box->SetupAttachment(RootComponent);
				Box->SetRelativeLocation(FVector(Middle.X * X, Middle.Y * Y, (Bottom + F.Top) * 0.5) * 100.);
				Box->SetRelativeRotation(FVector(Along.X * X, Along.Y * Y, 0).Rotation());
				Box->SetBoxExtent(FVector((F.B - F.A).Size(), F.Depth, F.Top - Bottom) * 50.);
				Box->SetCollisionObjectType(ECC_WorldStatic);
				Box->SetCollisionResponseToAllChannels(ECR_Ignore);
				Box->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
				Box->SetCanEverAffectNavigation(false);
				Box->SetGenerateOverlapEvents(false);
				Box->RegisterComponent();
				Walls.Add(Box);
			}
	Apply();
}

void ATankGuards::Apply()
{
	for (UBoxComponent* Box : Walls)
	{
		// Physics only: things that look for the ground or for a car with a trace go straight through.
		Box->SetCollisionEnabled(bOn ? ECollisionEnabled::PhysicsOnly : ECollisionEnabled::NoCollision);
		Box->SetHiddenInGame(!bShown);
	}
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
	});
}
