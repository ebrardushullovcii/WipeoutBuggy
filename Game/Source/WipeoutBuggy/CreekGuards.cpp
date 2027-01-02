#include "CreekGuards.h"
#include "PhoneCpu.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TuneMenu.h"
#include "TunePanel.h"

namespace CreekGuards
{
	// All in metres and as Unreal counts, so south is +Y. The zero is the middle of the map.
	/** The foot of each bank under the bridge, from its north side to its south side. The walls stand there and reach up to the boards. */
	static const FVector2D West[] = { { -5.2, 13.9 }, { -5.2, 22. }, { -7.5, 26.5 }, { -7.5, 28.2 } };
	static const FVector2D East[] = { { 10.6, 13.9 }, { 10.4, 19.5 }, { 7.9, 23. }, { 7.9, 28.2 } };
	constexpr double Deep = 4., Bottom = -2., Top = 11.7;
	/** Below the south edge of the bridge there's a shelf in the east bank. This closes it, level with the wall beside it, so no car driving along there runs into a corner. */
	const FVector2D ShelfFrom(11.9, 26.6), ShelfTo(17., 28.2);
	/** The slope beside the geyser: from the rock to the wall under the bridge along the water, and as steep as the bank behind it. */
	const FVector SlopeFrom(10., 7.2, -0.2), SlopeTo(11., 13.9, 0.8);
	constexpr double SlopeAngle = 56., SlopeLong = 7.5, SlopeThick = 1.5;

	bool HasBridge(const AActor* A)
	{
		TInlineComponentArray<UStaticMeshComponent*> Pieces(A);
		return Pieces.ContainsByPredicate([](const UStaticMeshComponent* C) { return C->GetStaticMesh() && C->GetStaticMesh()->GetName() == TEXT("The_stitch_causeway"); });
	}
}

ACreekGuards::ACreekGuards()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ACreekGuards::AddWall(const FVector& Middle, const FVector& Half, const FQuat& Turn)
{
	UBoxComponent* Wall = NewObject<UBoxComponent>(this);
	Wall->SetBoxExtent(Half * 100.);
	if (FPhoneCpu::Physics())
	{
		if (RootComponent) RootComponent->SetMobility(EComponentMobility::Static);
		Wall->SetMobility(EComponentMobility::Static);
	}
	Wall->SetupAttachment(RootComponent);
	Wall->SetRelativeLocationAndRotation(Middle * 100., Turn);
	Wall->SetCollisionObjectType(ECC_WorldStatic);
	Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
	Wall->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	Wall->SetCanEverAffectNavigation(false);
	Wall->SetGenerateOverlapEvents(false);
	Wall->RegisterComponent();
	Walls.Add(Wall);
}

void ACreekGuards::BeginPlay()
{
	Super::BeginPlay();
	using namespace CreekGuards;
	const auto Bank = [this](TConstArrayView<FVector2D> Foot, double Side)
	{
		for (int32 i = 0; i + 1 < Foot.Num(); ++i)
		{
			const FVector A(Foot[i], (Bottom + Top) * 0.5), B(Foot[i + 1], (Bottom + Top) * 0.5), Along = (B - A).GetSafeNormal();
			const FVector Into = FVector::CrossProduct(Along, FVector::UpVector) * Side;
			AddWall((A + B) * 0.5 + Into * Deep * 0.5, FVector((B - A).Size(), Deep, Top - Bottom) * 0.5, FRotationMatrix::MakeFromXZ(Along, FVector::UpVector).ToQuat());
		}
	};
	Bank(West, -1.);
	Bank(East, 1.);
	AddWall(FVector((ShelfFrom + ShelfTo) * 0.5, (Bottom + Top) * 0.5), FVector(ShelfTo - ShelfFrom, Top - Bottom) * 0.5, FQuat::Identity);

	const FVector Along = (SlopeTo - SlopeFrom).GetSafeNormal(), Level = FVector::CrossProduct(Along, FVector::UpVector).GetSafeNormal();
	const double Angle = FMath::DegreesToRadians(SlopeAngle);
	const FVector Uphill = Level * FMath::Cos(Angle) + FVector::CrossProduct(Level, Along).GetSafeNormal() * FMath::Sin(Angle), Out = FVector::CrossProduct(Uphill, Along).GetSafeNormal();
	AddWall((SlopeFrom + SlopeTo) * 0.5 + Uphill * SlopeLong * 0.5 - Out * SlopeThick * 0.5, FVector((SlopeTo - SlopeFrom).Size(), SlopeLong, SlopeThick) * 0.5, FRotationMatrix::MakeFromXY(Along, Uphill).ToQuat());
	Apply();
}

void ACreekGuards::Apply()
{
	for (UBoxComponent* Wall : Walls)
	{
		// Physics only: whatever looks for the ground or for a car with a trace goes straight through.
		Wall->SetCollisionEnabled(bOn ? ECollisionEnabled::PhysicsOnly : ECollisionEnabled::NoCollision);
		Wall->SetHiddenInGame(!bShown);
	}
}

void ACreekGuards::Refresh(UWorld* World)
{
	if (World) for (TActorIterator<ACreekGuards> It(World); It; ++It) It->Apply();
}

void UCreekGuardStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoCreekGuards"))) ACreekGuards::bOn = false; // for tests that compare
	for (TActorIterator<AActor> It(&World); It; ++It) // the coast's pieces share one actor, others have one each
		if (CreekGuards::HasBridge(*It)) { World.SpawnActor<ACreekGuards>(); return; }
}

namespace CreekGuardLines
{
	// On the page about driving, after the lines about the dam's houses.
	static FTunePageMaker Page(TEXT("Driving"), 13, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Smooth walls in the coast's creek, so no car gets caught under the bridge"), "CreekGuards", [] { return ACreekGuards::bOn; }, [Me](bool b) { ACreekGuards::bOn = b; ACreekGuards::Refresh(Me->World()); }).Starts(1).EveryCar();
		P.Switch(TEXT("Show the walls in the creek as lines"), "CreekGuardsShown", [] { return ACreekGuards::bShown; }, [Me](bool b) { ACreekGuards::bShown = b; ACreekGuards::Refresh(Me->World()); }).Starts(0).EveryCar();
	});
}
