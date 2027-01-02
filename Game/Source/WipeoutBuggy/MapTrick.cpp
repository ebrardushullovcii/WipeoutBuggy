// The shared part of all maps' tricks: the clock of the big event, plain shapes, and handing the car its forces. The guide is docs/map-tricks.md.
#include "MapTrick.h"
#include "Kismet/GameplayStatics.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "FrameCost.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "LootField.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace
{
	const TCHAR* ShapePath[] = { TEXT("/Engine/BasicShapes/Cube.Cube"), TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), TEXT("/Engine/BasicShapes/Cone.Cone"), TEXT("/Engine/BasicShapes/Sphere.Sphere") };
	UStaticMesh* MeshOf(EToyShape Shape) { return Cast<UStaticMesh>(FSoftObjectPath(ShapePath[(int32)Shape]).TryLoad()); }
}

// ---------------------------------------------------------------- what a trick can use

ARoundGame& FMapTrick::Round() const { return *Home->Round; }
ACrowd& FMapTrick::Crowd() const { return *Home->Round->Crowd(); }
ABuggyPawn* FMapTrick::Buggy() const { return Home->Round->Car(); }
float FMapTrick::High(const FVector2f& At) const { return Crowd().Grid.HeightAt(At); }
double FMapTrick::Now() const { return Crowd().Clock(); }
bool FMapTrick::IsEventOn() const { return Home->Clock.Stage == EMapEvent::Now; }
float FMapTrick::EventSeconds() const { return Home->Clock.Seconds; }
float FMapTrick::EventShare() const { return Home->Plan ? FMath::Clamp(Home->Clock.Seconds / FMath::Max(Home->Plan->Seconds, .1f), 0.f, 1.f) : 0.f; }

float FMapTrick::Carry(FVector& At, const FWalkGrid& Grid, float Dt)
{
	if (!Live) return 0.f;
	const FVector2f Was(At.X, At.Y), By = Live->Slide(Was, Dt), New = Was + By;
	// It stops where nobody could reach it any more.
	if (By.IsZero() || !Grid.CanWalk(New)) return 0.f;
	At.X = New.X; At.Y = New.Y;
	return Grid.HeightAt(New) - Grid.HeightAt(Was);
}

FVector2f FMapTrick::Slope(const FVector2f& At) const
{
	constexpr float Apart = 150.f;
	return FVector2f(High(At + FVector2f(Apart, 0)) - High(At - FVector2f(Apart, 0)), High(At + FVector2f(0, Apart)) - High(At - FVector2f(0, Apart))) / (2.f * Apart);
}

bool FMapTrick::IsFree(const FVector2f& At, float FromTank) const
{
	if (!Crowd().Grid.CanWalk(At) || FVector2f::Distance(At, Round().Map().Tank) < FromTank) return false;
	for (const ATowerActor* T : Round().AllTowers()) if (T && FVector::DistSquared2D(T->GetActorLocation(), FVector(At.X, At.Y, 0)) < FMath::Square(900.)) return false;
	return true;
}

void FMapTrick::SlideOn(FVector2f& At, FVector2f& Vel, const FVector2f& Pull, float Rub, float Air, float Dt) const
{
	constexpr float G = 981.f;
	const FVector2f Force = Pull - Slope(At) * G;
	const float Speed = Vel.Size();
	if (Speed < 5.f && Force.Size() < Rub * G) { Vel = FVector2f::ZeroVector; return; }
	Vel += Force * Dt;
	// Rubbing only stops things, it never pushes them back.
	const float Fast = Vel.Size();
	if (Fast > 1.f) Vel *= FMath::Max(Fast - (Rub * G + Air * Fast) * Dt, 0.f) / Fast;
	const FVector2f New = At + Vel * Dt;
	if (Crowd().Grid.CanWalk(New)) At = New; else Vel *= -.35f;
}

bool FMapTrick::Shove(FSurfer& S, const FVector2f& By) const
{
	const FVector2f Was = S.Flat(), New = Was + By;
	if (By.IsZero() || !Crowd().Grid.CanWalk(New)) return false;
	S.Pos.X = New.X; S.Pos.Y = New.Y; S.Pos.Z += High(New) - High(Was);
	return true;
}

bool FMapTrick::IsLight(const FSurfer& S) const
{
	return !S.bDead && !S.bOurs && !S.Info->bBoss && !Crowd().InAir(S) && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly;
}

void FMapTrick::Chests(const FVector2f& At, int32 Count, float Ring, bool bGold)
{
	ALootField* Loot = Round().Loot();
	if (!Loot) return;
	for (int32 i = 0; i < Count; ++i)
	{
		FVector2f Spot = At;
		// Somewhere on a ring around it. After a few tries it lands right there.
		for (int32 Try = 0; Try < 12 && Ring > 0.f; ++Try)
		{
			const float A = 2.f * PI * (i + Dice.FRandRange(-.3f, .3f)) / FMath::Max(Count, 1);
			const FVector2f New = At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring * Dice.FRandRange(.6f, 1.f);
			if (IsFree(New)) { Spot = New; break; }
		}
		const FVector Ground(Spot.X, Spot.Y, Round().Arms()->Floor(Spot, High(Spot) + 400.f));
#if defined(WB_MAP_TRICKS)
		if (bGold) { Loot->DropGold(Ground); continue; }
#endif
		Loot->Drop(Ground, false);
	}
}

void FMapTrick::Put(EToyShape Shape, const FVector& Middle, const FVector& Size, const FLinearColor& Color, const FQuat& Turn, float Glow, TOptional<bool> bShadow)
{
	const float Look[5] = { Color.R, Color.G, Color.B, Glow, 1.f };
	const bool bCast = AMapTricks::ShadowMode == 0
		|| (AMapTricks::ShadowMode == 1 && (bShadow.IsSet() ? bShadow.GetValue() : (Size.GetAbsMin() >= 45. && Size.GetAbsMax() >= 250. && Glow < 1.5f)));
	(bCast ? Home->Shapes : Home->PlainShapes)[(int32)Shape].Add(FTransform(Turn, Middle, Size / 100.), Look);
}

FPropArt& FMapTrick::Art() const { return Home->Pieces; }
bool FMapTrick::Shows(FName Piece) const { return Home->bModels && Home->Pieces.IsHere(Piece); }

UStaticMeshComponent* FMapTrick::Wall(EToyShape Shape, const FVector& Size)
{
	UStaticMeshComponent* C = Wall(MeshOf(Shape));
	C->SetWorldScale3D(Size / 100.);
	return C;
}

UStaticMeshComponent* FMapTrick::Wall(UStaticMesh* Mesh)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Home);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->SetVisibility(false);
	C->SetCanEverAffectNavigation(false);
	C->SetGenerateOverlapEvents(false);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(Home->GetRootComponent());
	C->RegisterComponent();
	Home->Walls.Add(C);
	return C;
}

void FMapTrick::Place(UStaticMeshComponent* Solid, const FTransform& At, bool bThere)
{
	if (!Solid) return;
	const bool bWas = Solid->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
	if (bThere && FPhoneCpu::Physics())
	{
		if (const APawn* Car = UGameplayStatics::GetPlayerPawn(Solid->GetWorld(), 0))
		{
			const FBoxSphereBounds WorldBounds = Solid->GetStaticMesh()
				? Solid->GetStaticMesh()->GetBounds().TransformBy(At)
				: FBoxSphereBounds(At.GetLocation(), FVector::ZeroVector, Solid->Bounds.SphereRadius);
			const double MaxD = (bWas ? 5500.0 : 4500.0) + WorldBounds.SphereRadius;
			if (FVector::DistSquared(Car->GetActorLocation(), WorldBounds.Origin) > MaxD * MaxD) bThere = false;
		}
	}
	if (!bThere && !bWas) return;
	// It moves like something solid while it is there, and only jumps to where it appears.
	if (bThere) Solid->SetWorldLocationAndRotation(At.GetLocation(), At.GetRotation(), false, nullptr, bWas ? ETeleportType::None : ETeleportType::TeleportPhysics);
	if (bThere != bWas) Solid->SetCollisionEnabled(bThere ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

// ---------------------------------------------------------------- the actor

void UMapTrickStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	bool bMap = false;
	if (TActorIterator<ADriveMap> It(&World); It) bMap = true;
	if (!bMap) return;
	const FName Name = ADriveMap::NameOf(&World);
	if (!FMapTrickMaker::All().ContainsByPredicate([Name](const FMapTrickMaker* M) { return Name == M->Map; })) return;
	if (AMapTricks* Is = World.SpawnActor<AMapTricks>()) Is->Open(Name);
}

AMapTricks::AMapTricks()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true; // to keep drawing. Everything else waits for the round's clock
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

namespace MapTricksLookup
{
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<AMapTricks> CachedActor;
	static bool bHasCached = false;
}

AMapTricks* AMapTricks::Get(const UWorld* World)
{
	if (!World) return nullptr;
	if (FViewCull::bWorldFast && MapTricksLookup::bHasCached && MapTricksLookup::CachedWorld.Get() == World)
	{
		return MapTricksLookup::CachedActor.Get();
	}
	AMapTricks* Found = nullptr;
	if (TActorIterator<AMapTricks> It(World); It) Found = *It;
	MapTricksLookup::CachedWorld = World;
	MapTricksLookup::CachedActor = Found;
	MapTricksLookup::bHasCached = true;
	return Found;
}

bool AMapTricks::IsOn(const UWorld* World, const TCHAR* Map) { return World && ADriveMap::NameOf(World) == FName(Map) && Get(World); }

FMapTrick* AMapTricks::On(UTunePanel* Panel)
{
	const AMapTricks* Me = Panel ? Get(Panel->World()) : nullptr;
	return Me && Me->bBegun ? Me->Trick.Get() : nullptr;
}

void AMapTricks::Open(FName Map)
{
	MapTricksLookup::CachedWorld = GetWorld();
	MapTricksLookup::CachedActor = this;
	MapTricksLookup::bHasCached = true;
	MapName = Map;
	bModels = !PlainMaps.Contains(Map);
	Plan = FMapTables::Event(Map);
	for (const FMapTrickMaker* M : FMapTrickMaker::All()) if (Map == M->Map) { Trick = M->Make(); break; }
	if (Trick) { Trick->Home = this; Trick->Dice.Initialize(GetTypeHash(Map.ToString())); }
	if (const FString File = FString::Printf(TEXT("pieces-%s.json"), *Map.ToString()); FPropArt::Exists(File))
	{
		Pieces.Setup(this, *File);
		// The default round loader prepares every pool. Other loading modes may defer it to the first Put.
		if (RoundPreload::How != RoundPreload::EHow::Round) Pieces.PrewarmAll();
	}
	UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	for (int32 i = 0; i < (int32)EToyShape::Num; ++i)
	{
		UStaticMesh* Mesh = MeshOf((EToyShape)i);
		if (!Mesh) continue;
		Shapes[i].Mesh = FInstancePool::Make(this, Mesh, 5, true);
		PlainShapes[i].Mesh = FInstancePool::Make(this, Mesh, 5, false);
		if (Paint) { Shapes[i].Mesh->SetMaterial(0, Paint); PlainShapes[i].Mesh->SetMaterial(0, Paint); }
		Meshes.Add(Shapes[i].Mesh);
		Meshes.Add(PlainShapes[i].Mesh);
	}
}

void AMapTricks::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Trick && FMapTrick::Live == Trick.Get()) FMapTrick::Live = nullptr;
	Super::EndPlay(Reason);
}

void AMapTricks::HandOver()
{
#if defined(WB_MAP_TRICKS)
	if (ABuggyPawn* Car = Round->Car()) Car->SetPlace(Trick->Car);
#endif
}

void AMapTricks::Tick(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::MapExtras);
	Super::Tick(Dt);
	if (!Trick) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (!Round) if (TActorIterator<ARoundGame> It(GetWorld()); It) { Round = *It; AddTickPrerequisiteActor(Round); }
	if (!Round || !Round->Crowd() || !Round->Crowd()->Grid.IsLoaded()) return;
	if (!bBegun) { bBegun = true; Trick->Begin(); FMapTrick::Live = Trick.Get(); }

	const double Time = Round->Crowd()->Clock();
	const float Passed = Seen < 0. || Time < Seen ? 0.f : FMath::Min(float(Time - Seen), .25f);
	Seen = Time;
	// A round that was put back before the ground was loaded is picked up now, with what the map kept.
	if (bKeptWaits && KeptFor == Round->Serial) PickUp(*Round);
	else if (Serial != Round->Serial)
	{
		Serial = Round->Serial;
		SeenWave = -1; bFought = bByHand = false;
		Clock.Reset();
		Trick->Car = FMapForces();
		Trick->NewRound();
	}
	Run(Passed);
	HandOver();

	for (FInstancePool& P : Shapes) P.Begin();
	for (FInstancePool& P : PlainShapes) P.Begin();
	Pieces.Begin();
	Trick->Draw();
	for (FInstancePool& P : Shapes) P.End();
	for (FInstancePool& P : PlainShapes) P.End();
	Pieces.End();
}

void AMapTricks::Run(float Dt)
{
	const bool bFighting = Round->GetPhase() == ERoundPhase::Fighting, bAsked = Clock.IsAsked();
	const int32 N = Round->GetPhase() == ERoundPhase::Ready ? Round->Wave() + 1 : Round->Wave();
	if (N != SeenWave)
	{
		SeenWave = N; Trick->NewWave(N);
		// The race's Defend button skips the map picker.
		if (N == 1 && !Round->Wave() && Round->HasSetup() && Plan)
		{
			Round->News.Trick = Round->Crowd()->Clock();
			Round->News.TrickText = MapName == "Ship" ? TEXT("Tilting deck") : MapName == "Corn" ? TEXT("Corn lanes")
				: MapName == "Airport" ? TEXT("Luggage belts") : MapName == "Ski" ? TEXT("Avalanches") : TEXT("Low gravity");
			Round->News.TrickWorth = MapName == "Ship" ? TEXT("Steer uphill as it tips")
				: MapName == "Corn" ? TEXT("Surfers follow your tracks")
				: MapName == "Airport" ? TEXT("Hit the buttons to reverse them")
				: MapName == "Ski" ? TEXT("Land a long jump on a full slope")
				: TEXT("Leave room to land");
		}
	}
	// Whoever runs in a wave is over with it. One that was started by hand between two waves has its full time.
	if (bFought && !bFighting && !bByHand) Clock.StopNow();
	bFought = bFighting;
	if (Dt > 0.f) Trick->Step(Dt);
	if (!Plan || (Dt <= 0.f && !bAsked)) return;
	if (bAsked && Clock.Stage == EMapEvent::Now) Trick->EventEnds();
	switch (Clock.Move(*Plan, N, Round->WaveCount(), Round->IsEndless(), bFighting, Dt))
	{
	case EMapEventNews::Soon:
		Trick->EventSoon();
		// Race winners can arrive without seeing the map card. Use the existing short callout.
		Round->News.Trick = Round->Crowd()->Clock();
		Round->News.TrickText = Plan->Title;
		Round->News.TrickWorth = MapName == "Ship" ? TEXT("Watch the bow for sliding ice")
			: MapName == "Corn" ? TEXT("Dodge the combine's front")
			: MapName == "Airport" ? TEXT("Clear the runway")
			: MapName == "Ski" ? TEXT("Watch for the rolling head")
			: TEXT("Get ready to float");
		break;
	case EMapEventNews::Began: bByHand = bAsked; Trick->EventBegins(); break;
	case EMapEventNews::Ended: Trick->EventEnds(); break;
	case EMapEventNews::Past: Trick->EventPast(); break;
	default: break;
	}
	if (Clock.Stage == EMapEvent::Now && Dt > 0.f) Trick->EventStep(Dt);
}

void AMapTricks::KeepAll(FMapKeep& K)
{
	// The map's dice decide things in play, like the round's own. Without them a round that was picked up rolls differently.
	int32 Seed = Trick->Dice.GetCurrentSeed();
	K(TEXT("dice"), Seed, MIN_int32, MAX_int32);
	if (K.Reads() && K.Has(TEXT("dice"))) Trick->Dice.Initialize(Seed);
	K(TEXT("byHand"), bByHand);
	// Physics runs before this actor. The first step must already feel the deck, belt, ice or Moon.
	FMapForces& Forces = Trick->Car;
	K(TEXT("pull"), Forces.Pull); K(TEXT("carry"), Forces.Carry);
	K(TEXT("grip"), Forces.Grip, .01f, 10.f); K(TEXT("flipAfter"), Forces.FlipMinAir, 0.f, 60.f);
	K(TEXT("airGravity"), Forces.AirGravity, 0.f, 10.f); K(TEXT("groundGravity"), Forces.GroundGravity, 0.f, 10.f);
	K(TEXT("surferGravity"), Trick->SurferGravity, .01f, 10.f);
	K(TEXT("float"), Forces.bFloat); K(TEXT("floatZ"), Forces.FloatZ, -1e6f, 1e6f);
	if (K.Reads())
	{
		Forces.Pull = Forces.Pull.GetClampedToMaxSize(10000.);
		Forces.Carry = Forces.Carry.GetClampedToMaxSize(10000.);
	}
	Trick->Keep(K);
}

void AMapTricks::KeepClock(FMapKeep& K)
{
	int32 Stage = int32(Clock.Stage);
	K(TEXT("eventStage"), Stage, 0, int32(EMapEvent::Now));
	if (K.Reads()) Clock.Stage = EMapEvent(Stage);
	K(TEXT("eventTime"), Clock.Seconds, 0.f, 10000.f);
	K(TEXT("eventWait"), Clock.Wait, -1.f, 10000.f);
	K(TEXT("eventServed"), Clock.Served, INDEX_NONE, 100000);
	K(TEXT("eventPast"), Clock.bHappened);
	K(TEXT("eventAsked"), Clock.bAsked); K(TEXT("eventEnding"), Clock.bEnough);
}

TSharedRef<FJsonObject> AMapTricks::Kept(const TMap<int32, int32>* Who)
{
	const TSharedRef<FJsonObject> Own = MakeShared<FJsonObject>();
	if (!Trick || !bBegun) return Own;
	FMapKeep K(Own, false, Who);
	// A warning and an event started from F1 can both be live between waves.
	// Fighting moments carry their own clock and restore it after StartWave.
	if (Plan && Round && Round->GetPhase() == ERoundPhase::Ready) KeepClock(K);
	KeepAll(K);
	return Own;
}

void AMapTricks::PickedUp(ARoundGame& InRound, const TSharedPtr<FJsonObject>& Own, const TArray<int32>& Ids)
{
	AMapTricks* Me = Get(InRound.GetWorld());
	if (!Me) return;
	Me->LastKept = Own;
	Me->KeptIds.Reset();
	for (int32 i = 0; i < Ids.Num(); ++i) if (Ids[i]) Me->KeptIds.Add(i, Ids[i]);
	// A level that has just opened may still be loading its ground. Then the map's first step with this round picks it up.
	Me->KeptFor = InRound.Serial; Me->bKeptWaits = true;
	if (Me->Trick && InRound.Crowd() && InRound.Crowd()->Grid.IsLoaded()) Me->PickUp(InRound);
}

void AMapTricks::PickUp(ARoundGame& InRound)
{
	// Pick up the clock before the map chooses its stage. Old checkpoints only know the wave.
	Clock.Reset();
	const int32 N = InRound.GetPhase() == ERoundPhase::Ready ? InRound.Wave() + 1 : InRound.Wave();
	if (Plan && Plan->IsPast(N, InRound.WaveCount())) Clock.bHappened = true;
	ApplyRestored(InRound, InRound.Crowd()->Clock(), LastKept, &KeptIds);
	KeptIds.Reset();
}

void AMapTricks::ApplyRestored(ARoundGame& InRound, double Now, const TSharedPtr<FJsonObject>& Own, const TMap<int32, int32>* Who)
{
	Round = &InRound;
	if (Trick && !bBegun) { bBegun = true; Trick->Begin(); FMapTrick::Live = Trick.Get(); }
	bKeptWaits = false;
	Serial = InRound.Serial;
	if (InRound.GetPhase() == ERoundPhase::Ready && Plan && Own && Own->HasField(TEXT("eventStage")))
	{
		FMapKeep Read(Own.ToSharedRef(), true);
		KeepClock(Read);
		bool bManual = false;
		Read(TEXT("byHand"), bManual);
		// A checkpoint can precede the map tick that ends a natural event.
		if (!bManual) Clock.StopNow();
	}
	Seen = Now;
	bFought = InRound.GetPhase() == ERoundPhase::Fighting;
	bByHand = false;
	if (Trick) { Trick->Car = FMapForces(); Trick->NewRound(); }
	const int32 N = InRound.GetPhase() == ERoundPhase::Ready ? InRound.Wave() + 1 : InRound.Wave();
	SeenWave = N;
	if (Trick)
	{
		Trick->NewWave(N);
		if (Clock.bHappened && Clock.Stage == EMapEvent::Quiet) Trick->EventPast();
		// The clock alone brings back when the event ends, but not the event. A save from before maps kept their things has no Own.
		if (Clock.Stage == EMapEvent::Now) Trick->EventResumes();
		// Whatever announces the event is put up again, like the crowd around the moon's lever.
		else if (Clock.Stage == EMapEvent::Soon) Trick->EventSoon();
		if (Own.IsValid()) { FMapKeep K(Own.ToSharedRef(), true, Who); KeepAll(K); }
		Trick->Restored();
		HandOver();
	}
}

FString AMapTricks::EventText() const
{
	if (!Plan) return TEXT("-");
	if (Clock.Stage == EMapEvent::Now) return FString::Printf(TEXT("%.0f of %.0f s"), Clock.Seconds, Plan->Seconds);
	return Clock.Stage == EMapEvent::Soon ? FString::Printf(TEXT("Comes in wave %d"), Plan->Wave) : FString(TEXT("Enter"));
}

void AMapTricks::EventLines(FTunePage& P, UTunePanel& Panel, const TCHAR* Map)
{
	UTunePanel* Me = &Panel;
	const FMapEventPlan* Event = FMapTables::Event(FName(Map));
	if (!Event) return;
	P.Action(*(TEXT("Start the big event now: ") + Event->Title), [Me] { if (AMapTricks* T = Get(Me->World())) T->StartEvent(); },
		[Me] { const AMapTricks* T = Get(Me->World()); return T ? T->EventText() : FString(TEXT("-")); });
	const FName Which(Map);
	P.Switch(TEXT("The map's own models (off: plain shapes)"), FName(*(FString(Map) + TEXT("Models"))), [Which] { return !PlainMaps.Contains(Which); }, [Me, Which](bool b)
	{
		if (b) PlainMaps.Remove(Which); else PlainMaps.Add(Which);
		if (AMapTricks* T = Get(Me->World()); T && T->MapName == Which) T->bModels = b;
	}).Starts(1);
}

void AMapTricks::WaveLines(FTunePage& P, const TCHAR* Map)
{
	FMapEventPlan* Event = FMapTables::Event(FName(Map));
	if (!Event) return;
	const FString Key(Map);
	P.Number(*(Event->Title + TEXT(" comes in wave (0 is never)")), TEXT(""), FName(*(Key + TEXT("EventWave"))), 1, 0, 30, 0, [Event] { return (double)Event->Wave; }, [Event](double V) { Event->Wave = FMath::RoundToInt(V); }).Starts(Event->Wave).EveryCar();
	P.Number(TEXT("Seconds into the wave before it starts"), TEXT("s"), FName(*(Key + TEXT("EventDelay"))), 1, 0, 120, 0, [Event] { return (double)Event->Start; }, [Event](double V) { Event->Start = V; }).Starts(Event->Start).EveryCar();
	P.Number(TEXT("How long it lasts at most"), TEXT("s"), FName(*(Key + TEXT("EventSeconds"))), 5, 5, 600, 0, [Event] { return (double)Event->Seconds; }, [Event](double V) { Event->Seconds = V; }).Starts(Event->Seconds).EveryCar();
	P.Number(TEXT("Chests from it"), TEXT(""), FName(*(Key + TEXT("EventChests"))), 1, 0, 12, 0, [Event] { return (double)Event->Chests; }, [Event](double V) { Event->Chests = FMath::RoundToInt(V); }).Starts(Event->Chests).EveryCar();
}
