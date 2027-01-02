// What the storm tide and The Drop share. The guide is docs/water-shows.md.
#include "WaterShow.h"
#include "Kismet/GameplayStatics.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DropShow.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameData.h"
#include "MapActors.h"
#include "LootField.h"
#include "TankHats.h"
#include "Misc/PackageName.h"
#include "MovingWater.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "RaceTrack.h"
#include "RoundGame.h"
#include "SoundBoard.h"
#include "StormTide.h"
#include "ViewCull.h"
#include "WaterClock.h"

void UWaterShowStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	bool bMap = false;
	if (TActorIterator<ADriveMap> It(&World); It) bMap = true;
	// A race level doesn't say which map it is, so it counts as the coast.
	if (TActorIterator<ARaceTrack> Race(&World); !bMap || Race) return;
	const FName Name = ADriveMap::NameOf(&World);
	if (Name == "Coast") World.SpawnActor<AStormTide>();
	else if (Name == "Redwater") World.SpawnActor<ADropShow>();
}

AWaterShow::AWaterShow()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true; // to keep drawing. Everything else waits for the round's clock
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

namespace WaterShowLookup
{
	static TWeakObjectPtr<const UWorld> World;
	static TWeakObjectPtr<AWaterShow> Actor;
}

AWaterShow* AWaterShow::Get(const UWorld* World)
{
	if (!World) return nullptr;
	if (WaterShowLookup::World.Get() == World) return WaterShowLookup::Actor.Get();
	AWaterShow* Found = nullptr;
	if (TActorIterator<AWaterShow> It(World); It) Found = *It;
	// A level that is still opening may get its show a moment later.
	if (Found || World->HasBegunPlay()) { WaterShowLookup::World = World; WaterShowLookup::Actor = Found; }
	return Found;
}

void AWaterShow::BeginPlay()
{
	Super::BeginPlay();
	Art.Setup(this, ArtFile); // so its models come along with the round's
	int32 All = 0, Missing = 0;
	Art.Each([&All, &Missing](FName, const FString& Mesh)
	{
		++All;
#if !defined(WB_HARNESS) // which has no models at all
		if (!FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Mesh))) { if (!Missing++) UE_LOG(LogTemp, Warning, TEXT("Water show: it stays away, because %s is missing"), *Mesh); }
#endif
	});
	bHasArt = All > 0 && !Missing;
}

void AWaterShow::EndPlay(const EEndPlayReason::Type Reason)
{
	for (const FName N : Hums) USoundBoard::Extra.Remove(N);
	Hums.Reset();
	Super::EndPlay(Reason);
}

ACrowd& AWaterShow::Crowd() const { return *Round->Crowd(); }

bool AWaterShow::Find()
{
	if (!bHasArt) return false;
	if (!Round) if (TActorIterator<ARoundGame> It(GetWorld()); It) { Round = *It; Round->AddTickPrerequisiteActor(this); }
	if (!Round || !Round->Crowd() || !Round->Crowd()->Grid.IsLoaded()) return false;
	if (!Water) Water = AMovingWater::Get(GetWorld());
	if (!Water || !Water->HasRise() || FGameData::Get().Table(PathFile).Rows.Num() < 3) return false;
	if (Car != Round->Car()) { Car = Round->Car(); if (Car) AddTickPrerequisiteActor(Car); }
	return Car != nullptr;
}

void AWaterShow::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AWaterShow_Tick);
	const FFrameCost::FScope Cost(FFrameCost::MapExtras);
	Super::Tick(Dt);
	if (FPhonePace::SkipBetweenWorld()) return;
	if (!Find()) return;
	Now = Crowd().Clock();
	if (!bPrepared) { bPrepared = true; Prepare(); }
	const float Passed = Seen < 0. || Now < Seen || GetWorld()->IsPaused() ? 0.f : FMath::Min(float(Now - Seen), .1f);
	Seen = Now;
	if (Serial != Round->Serial)
	{
		Serial = Round->Serial;
		bOwes = bUp = false;
		NewRound();
		bAdopts = true;
	}
	// Started over during high water, the sea still stands there for a moment. It isn't this round's.
	if (!Water->InRound(Serial)) return;
	if (bAdopts) { bAdopts = false; bUp = Water->IsUp() || bOwes; bOwes = false; T = Water->Seconds(); }
	Before = T;
	T = Water->Seconds();
	// It turned, or somebody sent it the same way again from the F1 menu.
	if (bUp != Water->IsUp() || T < Before)
	{
		bUp = Water->IsUp();
		Before = -1.f;
		Turned(bUp);
	}
	for (const FName N : Hums) USoundBoard::Extra.Add(N, 0.f);
	Art.Begin();
	Show(Passed);
	Art.End();
}

int32 AWaterShow::WavesToGo() const
{
	constexpr int32 Never = 1000;
	if (!AMovingWater::Wish.bOn) return Never;
	const int32 N = Round->GetPhase() == ERoundPhase::Ready ? Round->Wave() + 1 : Round->Wave();
	for (int32 i = 0; i < 30; ++i) if (Water->GetRise()->IsUp(N + i, Round->WaveCount(), Round->IsEndless())) return i;
	return Never;
}

double AWaterShow::WaterZ() const { return ADriveMap::WaterAt(GetWorld()); }
double AWaterShow::Floor(const FVector& At) const { return FMath::Max(WaterZ(), (double)Crowd().GroundHere(FVector2f(At.X, At.Y))); }
void AWaterShow::Sound(FName Name, float Volume) const { Round->Noise2D(Name, Volume); }
void AWaterShow::SoundAt(FName Name, const FVector& At, float Volume, float Pitch) const { Round->Noise(Name, At, Volume, Pitch); }

void AWaterShow::Hum(FName Loop, float Volume)
{
	Hums.Add(Loop);
	float& V = USoundBoard::Extra.FindOrAdd(Loop);
	V = FMath::Max(V, FMath::Clamp(Volume, 0.f, 1.f));
}

float AWaterShow::Loudness(const FVector& At, float Metres) const
{
	const float A = 1.f - float(FVector::Dist(At, FViewCull::Current(GetWorld()).Eye)) / (Metres * 100.f);
	return A > 0.f ? A * A : 0.f;
}

TArray<UStaticMeshComponent*> AWaterShow::MapPieces(TFunctionRef<bool(const FString&)> Match) const
{
	TArray<UStaticMeshComponent*> Out;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (*It == this) continue;
		TInlineComponentArray<UStaticMeshComponent*> All(*It);
		// Not the hidden copies that only cast the scenery's shadows: they'd count as a second piece, in plain grey.
		for (UStaticMeshComponent* C : All) if (C->GetStaticMesh() && !(C->bHiddenInGame && C->bCastHiddenShadow) && Match(C->GetStaticMesh()->GetName())) Out.Add(C);
	}
	return Out;
}

UStaticMeshComponent* AWaterShow::Solid(const TCHAR* Mesh)
{
	UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(Mesh).TryLoad());
	if (!M) UE_LOG(LogTemp, Warning, TEXT("Water show: %s is missing, so the car drives through it"), Mesh);
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetVisibility(false);
	C->SetCastShadow(false);
	C->SetCanEverAffectNavigation(false);
	C->SetGenerateOverlapEvents(false);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(GetRootComponent());
	C->RegisterComponent();
	Solids.Add(C);
	return C;
}

void AWaterShow::Place(UStaticMeshComponent* Piece, const FTransform& At, bool bThere) const
{
	if (!Piece) return;
	const bool bWas = Piece->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
	if (bThere && FPhoneCpu::Physics())
	{
		// Only blocks ECC_Vehicle: keep off Chaos's broadphase while the car is far away.
		if (const APawn* PlayerCar = UGameplayStatics::GetPlayerPawn(GetWorld(), 0))
		{
			const FBoxSphereBounds WorldBounds = Piece->GetStaticMesh()
				? Piece->GetStaticMesh()->GetBounds().TransformBy(At)
				: FBoxSphereBounds(At.GetLocation(), FVector::ZeroVector, Piece->Bounds.SphereRadius);
			const double MaxD = (bWas ? 5500.0 : 4500.0) + WorldBounds.SphereRadius;
			if (FVector::DistSquared(PlayerCar->GetActorLocation(), WorldBounds.Origin) > MaxD * MaxD) bThere = false;
		}
	}
	if (!bThere && !bWas) return;
	if (bThere) Piece->SetWorldTransform(At, false, nullptr, bWas ? ETeleportType::None : ETeleportType::TeleportPhysics);
	if (bThere != bWas) Piece->SetCollisionEnabled(bThere ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

// ---------------------------------------------------------------- the rest of the game

TSharedRef<FJsonObject> AWaterShow::Picture(const ARoundGame& Game)
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	if (const AWaterShow* S = Get(Game.GetWorld()); S && S->Round == &Game && S->Serial == Game.Serial)
	{
		S->Keep(*O);
		// The show ticks before the fight. Account for the time since it last moved its riders.
		if (S->Seen >= 0. && Game.Crowd()->Clock() > S->Seen)
			O->SetNumberField(TEXT("elapsed"), Game.Crowd()->Clock() - S->Seen);
		// The round is kept as soon as a wave is beaten, a moment before the show sees that. What it still has to give comes when the round goes on.
		const bool bJustEnded = S->bUp && Game.GetPhase() == ERoundPhase::Ready && !S->Water->GetRise()->IsUp(Game.Wave() + 1, Game.WaveCount(), Game.IsEndless());
		if (S->bAdopts ? S->bOwes : bJustEnded)
			O->SetBoolField(TEXT("owes"), true);
	}
	return O;
}

void AWaterShow::Load(ARoundGame& Game, const TSharedPtr<FJsonObject>& From)
{
	AWaterShow* S = Get(Game.GetWorld());
	if (!S || !S->Find() || S->Round != &Game)
	{
		// A save from a complete install may owe loot even when the show cannot run here.
		if (!From) return;
		const auto Count = [&From](const TCHAR* Field, double Limit)
		{
			double V = 0.;
			return From->TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::RoundToInt32(FMath::Clamp(V, 0., Limit)) : 0;
		};
		if (Game.MapName() == "Redwater" && Game.Loot())
		{
			for (int32 N = Count(TEXT("chests"), 8.); N > 0; --N) Game.Loot()->DropAhead();
		}
		else if (Game.MapName() == "Coast")
		{
			const FStormWishes& W = AStormTide::Wish;
			bool bDue = false;
			int32 Pieces = Count(TEXT("popDue"), 100.);
			if (From->TryGetBoolField(TEXT("owes"), bDue) && bDue)
			{
				const int32 Score = AStormTide::PointsFor(Count(TEXT("swept"), 1e6));
				const int32 Eligible = Count(From->HasField(TEXT("hatSwept")) ? TEXT("hatSwept") : TEXT("swept"), 1e6);
				if (Eligible) FTankHats::Cheese = FMath::Max(FTankHats::Cheese, AStormTide::PointsFor(Eligible));
				if (W.bPopcorn) Pieces += FMath::RoundToInt32(Score * W.PerPoint);
			}
			if (Pieces > 0 && Game.Car()) Game.DropXp(Game.Car()->GetActorLocation(), Pieces * W.Worth);
		}
		return;
	}
	if (!S->bPrepared) { S->bPrepared = true; S->Prepare(); }
	S->Serial = Game.Serial;
	double Elapsed = 0.;
	if (From) From->TryGetNumberField(TEXT("elapsed"), Elapsed);
	S->Now = S->Seen = Game.Crowd()->Clock() - FMath::Clamp(FMath::IsFinite(Elapsed) ? Elapsed : 0., 0., FMath::Min(.1, Game.Crowd()->Clock()));
	S->bUp = false;
	S->NewRound();
	S->bAdopts = true; // the water gets its own saved state after this
	// A round from an older version knows nothing of the shows, and that is fine.
	S->bOwes = false;
	if (From) { S->Return(*From); From->TryGetBoolField(TEXT("owes"), S->bOwes); }
}

void AWaterShow::DrawWith(const ARoundGame* Game, FPropArt& Props)
{
	AWaterShow* S = Game ? Get(Game->GetWorld()) : nullptr;
	if (S && S->bPrepared && S->Round == Game) S->DrawBorrowed(Props);
}
