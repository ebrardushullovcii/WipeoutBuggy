#include "TownGuards.h"
#include "PhoneCpu.h"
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

namespace TownGuards
{
	// All in metres, and heights from the top of a roof, which is where the houses and the bridge have their zero.
	/** A house is 12 m wide, and its roof stands out this far from its middle. The walls end inside the roof's edge, so nothing can lie on them. */
	constexpr double RoofEdge = 6.75, UnderRoof = -0.75, Deep = -14.;
	/** The gap under the bridge: half its width with the houses' own walls, and its far end, where the ground has reached the boards. */
	constexpr double GapHalf = 4.5, GapEnd = -5.5;
	/** The bridge's boards end here and are this thick. Above the knee, the wall in the gap leans back to them, so a car that drops off the bridge slides down. */
	constexpr double BoardsEnd = 5., Boards = -0.4, Knee = -6.;
	/** What washed up in the gap, so everybody sees that it's closed. They are copies of things that lie around on the dam anyway, just behind the wall, and nothing touches them. */
	struct FThing { const TCHAR* Mesh; FVector At; double Yaw, Size; };
	static const FThing Things[] = {
		{ TEXT("Drum_sign_slow_down"), { 0., -4.9, -6.7 }, 0., 0.82 },
		{ TEXT("Drum_lost_armchair"), { 3., -5.5, -8.3 }, 165., 1.45 },
		{ TEXT("Drum_lost_chest"), { 1., -5.6, -8.35 }, 192., 1.35 },
		{ TEXT("Drum_lost_piano"), { -1.3, -5.6, -8.35 }, 172., 1.5 },
		{ TEXT("Drum_lost_fridge"), { -3.1, -5.3, -8.35 }, 190., 1.35 },
	};

	const UStaticMeshComponent* Piece(const AStaticMeshActor* A, const TCHAR* Begins)
	{
		const UStaticMeshComponent* C = A->GetStaticMeshComponent();
		return C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().StartsWith(Begins) ? C : nullptr;
	}
}

ATownGuards::ATownGuards()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ATownGuards::AddWall(const FVector& Middle, const FVector& Half, const FRotator& Turn)
{
	UBoxComponent* Wall = NewObject<UBoxComponent>(this);
	Wall->SetBoxExtent(Half * 100.);
	if (FPhoneCpu::Physics())
	{
		if (RootComponent) RootComponent->SetMobility(EComponentMobility::Static);
		Wall->SetMobility(EComponentMobility::Static);
	}
	Wall->SetupAttachment(RootComponent);
	Wall->SetWorldLocationAndRotation(Middle * 100., Turn);
	Wall->SetCollisionObjectType(ECC_WorldStatic);
	Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
	Wall->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	Wall->SetCanEverAffectNavigation(false);
	Wall->SetGenerateOverlapEvents(false);
	Wall->RegisterComponent();
	Walls.Add(Wall);
}

void ATownGuards::AddThings(const FVector& Bridge)
{
	for (const TownGuards::FThing& T : TownGuards::Things)
		for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
		{
			const UStaticMeshComponent* Like = It->GetStaticMeshComponent();
			if (!Like || !Like->GetStaticMesh() || Like->GetStaticMesh()->GetName() != T.Mesh) continue;
			UStaticMeshComponent* Thing = NewObject<UStaticMeshComponent>(this);
			Thing->SetStaticMesh(Like->GetStaticMesh());
			for (int32 i = 0; i < Like->GetNumMaterials(); ++i) Thing->SetMaterial(i, Like->GetMaterial(i));
			if (FPhoneCpu::Physics()) Thing->SetMobility(EComponentMobility::Static);
			Thing->SetupAttachment(RootComponent);
			Thing->SetWorldTransform(FTransform(FRotator(0, T.Yaw, 0), (Bridge + T.At) * 100., FVector(T.Size)));
			Thing->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Thing->SetCanEverAffectNavigation(false);
			Thing->SetGenerateOverlapEvents(false);
			Thing->RegisterComponent();
			Lost.Add(Thing);
			break;
		}
}

void ATownGuards::BeginPlay()
{
	Super::BeginPlay();
	using namespace TownGuards;
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
	{
		if (const UStaticMeshComponent* House = Piece(*It, TEXT("Lake_house_")))
			AddWall(House->GetComponentLocation() / 100. + FVector(0, 0, (UnderRoof + Deep) * 0.5), FVector(RoofEdge, RoofEdge, (UnderRoof - Deep) * 0.5));
		else if (const UStaticMeshComponent* Bridge = Piece(*It, TEXT("Roof_bridge")))
		{
			// The street is north of it, which is -Y here. Below the knee the wall is level with the ones of the houses on both sides.
			const FVector At = Bridge->GetComponentLocation() / 100.;
			AddWall(At + FVector(0, -(RoofEdge + GapEnd) * 0.5, (Knee + Deep) * 0.5), FVector(GapHalf, (RoofEdge - GapEnd) * 0.5, (Knee - Deep) * 0.5));
			AddWall(At + FVector(0, -(BoardsEnd + GapEnd) * 0.5, (Boards + Knee) * 0.5), FVector(GapHalf, (BoardsEnd - GapEnd) * 0.5, (Boards - Knee) * 0.5));
			const FVector2D Face(RoofEdge - BoardsEnd, Boards - Knee); // from the knee: how far back, and how far up
			const FVector2D Way = Face.GetSafeNormal(), Middle = FVector2D(RoofEdge, Knee) + FVector2D(-Face.X, Face.Y) * 0.5 - FVector2D(Way.Y, Way.X) * 0.5;
			AddWall(At + FVector(0, -Middle.X, Middle.Y), FVector(GapHalf, 0.5, Face.Size() * 0.5), FRotationMatrix::MakeFromXZ(FVector::ForwardVector, FVector(0, Way.X, Way.Y)).Rotator());
			AddThings(At);
		}
	}
	Apply();
}

void ATownGuards::Apply()
{
	for (UShapeComponent* Wall : Walls)
	{
		// Physics only: whatever looks for the ground or for a car with a trace goes straight through.
		Wall->SetCollisionEnabled(bOn ? ECollisionEnabled::PhysicsOnly : ECollisionEnabled::NoCollision);
		Wall->SetHiddenInGame(!bShown);
	}
	for (UStaticMeshComponent* Thing : Lost) Thing->SetHiddenInGame(!bOn || !bThings);
}

void ATownGuards::Refresh(UWorld* World)
{
	if (World) for (TActorIterator<ATownGuards> It(World); It; ++It) It->Apply();
}

void UTownGuardStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoTownGuards"))) ATownGuards::bOn = false; // for tests that compare
	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
		if (TownGuards::Piece(*It, TEXT("Lake_house_"))) { World.SpawnActor<ATownGuards>(); return; }
}

namespace TownGuardLines
{
	// On the page about driving, after the lines about the walls at the tank.
	static FTunePageMaker Page(TEXT("Driving"), 12, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Smooth walls between the dam's houses, so no car gets caught"), "TownGuards", [] { return ATownGuards::bOn; }, [Me](bool b) { ATownGuards::bOn = b; ATownGuards::Refresh(Me->World()); }).Starts(1).EveryCar();
		P.Switch(TEXT("Piano, armchair and sign in the closed gap between the dam's houses"), "TownGuardThings", [] { return ATownGuards::bThings; }, [Me](bool b) { ATownGuards::bThings = b; ATownGuards::Refresh(Me->World()); }).Starts(1).EveryCar();
		P.Switch(TEXT("Show the walls between the houses as lines"), "TownGuardsShown", [] { return ATownGuards::bShown; }, [Me](bool b) { ATownGuards::bShown = b; ATownGuards::Refresh(Me->World()); }).Starts(0).EveryCar();
	});
}
