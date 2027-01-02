#include "MapGuards.h"
#include "PhoneCpu.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "Serialization/Csv/CsvParser.h"
#include "TuneMenu.h"
#include "TunePanel.h"

namespace MapGuards
{
	// How far the walls go into the ground, in metres.
	constexpr double Below = 1.;

	/** A race course has its walls in the same table, under the name of its track. */
	static const ARaceTrack* RaceOf(const UWorld* World)
	{
		if (!World) return nullptr;
		const TActorIterator<ARaceTrack> It(World);
		return It ? *It : nullptr;
	}
}

AMapGuards::AMapGuards()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void AMapGuards::Add(UShapeComponent* Wall, const FVector& At, const FQuat& Turn)
{
	if (FPhoneCpu::Physics())
	{
		if (RootComponent) RootComponent->SetMobility(EComponentMobility::Static);
		Wall->SetMobility(EComponentMobility::Static);
	}
	Wall->SetupAttachment(RootComponent);
	Wall->SetWorldLocationAndRotation(At * 100., Turn);
	Wall->SetCollisionObjectType(ECC_WorldStatic);
	Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
	Wall->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	Wall->SetCanEverAffectNavigation(false);
	Wall->SetGenerateOverlapEvents(false);
	Wall->RegisterComponent();
	Walls.Add(Wall);
}

void AMapGuards::AddWall(const FVector2D& A, const FVector2D& B, double Depth, double Ground, double Top)
{
	// Upright: a wall that leans over the car presses its nose into the ground, and one that leans back is a ramp. North is -Y in the game.
	const FVector2D Way = (B - A).GetSafeNormal(), Middle = (A + B) * 0.5;
	const FVector Along(Way.X, -Way.Y, 0), Behind(Way.Y, Way.X, 0);
	const double Tall = Top - Ground + MapGuards::Below;
	UBoxComponent* Box = NewObject<UBoxComponent>(this);
	Box->SetBoxExtent(FVector((B - A).Size(), Depth, Tall) * 50.);
	Add(Box, FVector(Middle.X, -Middle.Y, Top - Tall * 0.5) + Behind * Depth * 0.5, FRotationMatrix::MakeFromXZ(Along, FVector::UpVector).ToQuat());
}

void AMapGuards::AddPost(const FVector2D& At, double Radius, double Ground, double Top)
{
	UCapsuleComponent* Post = NewObject<UCapsuleComponent>(this);
	Post->SetCapsuleSize(Radius * 100., (Top - Ground + MapGuards::Below) * 50. + Radius * 100.);
	Add(Post, FVector(At.X, -At.Y, (Top + Ground - MapGuards::Below) * 0.5), FQuat::Identity);
}

void AMapGuards::BeginPlay()
{
	Super::BeginPlay();
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / TEXT("map_guards.csv")))) { UE_LOG(LogTemp, Error, TEXT("Map guards: map_guards.csv is missing")); return; }
	const FCsvParser Csv(MoveTemp(Text));
	const FCsvParser::FRows& Rows = Csv.GetRows();
	const ARaceTrack* Race = MapGuards::RaceOf(GetWorld());
	const FString Map = (Race ? Race->TrackName : ADriveMap::NameOf(GetWorld())).ToString();
	for (int32 i = 1; i < Rows.Num(); ++i)
	{
		const auto Cell = [&](const TCHAR* Column)
		{
			const int32 C = Rows[0].IndexOfByPredicate([Column](const TCHAR* Head) { return FCString::Stricmp(Head, Column) == 0; });
			return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]).TrimStartAndEnd() : FString();
		};
		if (Cell(TEXT("Map")) != Map) continue;
		const auto Num = [&](const TCHAR* Column) { return FCString::Atod(*Cell(Column)); };
		// On a race's road that got longer, they stand beside the same spot as before. The table is in metres and its Y runs the other way.
		double Up = 0.;
		const auto Spot = [&](const TCHAR* X, const TCHAR* Y)
		{
			const FVector2D P(Num(X), Num(Y));
			if (!Race) return P;
			const FVector Now = FRaceFeel::Place(FVector(P.X * 100., -P.Y * 100., 0.));
			Up += Now.Z * .005; // half of each end
			return FVector2D(Now.X * .01, -Now.Y * .01);
		};
		const FVector2D A = Spot(TEXT("X"), TEXT("Y")), B = Spot(TEXT("ToX"), TEXT("ToY"));
		if (A.Equals(B)) AddPost(A, Num(TEXT("Depth")), Num(TEXT("Ground")) + Up, Num(TEXT("Top")) + Up);
		else AddWall(A, B, Num(TEXT("Depth")), Num(TEXT("Ground")) + Up, Num(TEXT("Top")) + Up);
	}
	UE_LOG(LogTemp, Display, TEXT("Map guards: %d invisible walls on %s"), Walls.Num(), *Map);
	Apply();
}

void AMapGuards::Apply()
{
	for (UShapeComponent* Wall : Walls)
	{
		// Physics only: whatever looks for the ground or for a car with a trace goes straight through.
		Wall->SetCollisionEnabled(bOn ? ECollisionEnabled::PhysicsOnly : ECollisionEnabled::NoCollision);
		Wall->SetHiddenInGame(!bShown);
	}
}

void AMapGuards::Refresh(UWorld* World)
{
	if (World) for (TActorIterator<AMapGuards> It(World); It; ++It) It->Apply();
}

void UMapGuardStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (FParse::Param(FCommandLine::Get(), TEXT("NoMapGuards"))) AMapGuards::bOn = false; // for tests that compare
	if (TActorIterator<ADriveMap>(&World) || MapGuards::RaceOf(&World)) World.SpawnActor<AMapGuards>();
}

namespace MapGuardLines
{
	// On the page about driving, after the lines about the walls at the tank, in the dam's town and in the coast's creek.
	static FTunePageMaker Page(TEXT("Driving"), 14, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Smooth walls at other places on this map where cars got caught"), "MapGuards", [] { return AMapGuards::bOn; }, [Me](bool b) { AMapGuards::bOn = b; AMapGuards::Refresh(Me->World()); }).Starts(1).EveryCar();
		P.Switch(TEXT("Show these walls on the map as lines"), "MapGuardsShown", [] { return AMapGuards::bShown; }, [Me](bool b) { AMapGuards::bShown = b; AMapGuards::Refresh(Me->World()); }).Starts(0).EveryCar();
	});
}
