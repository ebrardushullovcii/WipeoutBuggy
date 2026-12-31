#include "TideCrew.h"
#include "Components/BoxComponent.h"
#include "Components/MeshComponent.h"
#include "CarModels.h"
#include "Crowd.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Components/StaticMeshComponent.h"
#include "FxField.h"
#include "FxStrips.h"
#include "PuffField.h"
#include "StripFx.h"
#include "GlareAct.h"
#include "Materials/MaterialInterface.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "ShownCar.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace
{
	const TCHAR* const TideTowerNames[Tide::Kinds] = { TEXT("WaterCannon"), TEXT("Freezer"), TEXT("GiantFan"), TEXT("LightningTower"), TEXT("Decoy"), TEXT("Whirlpool"), TEXT("RampTower"), TEXT("Lighthouse"),
		TEXT("LifeguardPost"), TEXT("MaxVolume"), TEXT("UrchinNursery"), TEXT("HermitCrab"), TEXT("ShirtCannon"), TEXT("Signpost"), TEXT("Bank") };
	/** Castles and eggs aren't people. They come another way. */
	const TCHAR* const TideRiderNames[Tide::Riders] = { TEXT("Surfer"), TEXT("SmallSurfer"), TEXT("TowerBreaker"), TEXT("KiteSurfer"), TEXT("RubberSurfer"), TEXT("SurferLeader"), TEXT("WorriedMum"), TEXT("CrowdCarrier"),
		TEXT("SurferNoodles"), TEXT("SurferKitchen"), TEXT("Sneak"), TEXT("Twins"), TEXT("BalloonSeller"), TEXT("TireRoller"), TEXT("Lullaby"), TEXT("Builder"), TEXT("MelonDad"), TEXT("Beachcomber"), TEXT("ChainSurfer"),
		TEXT(""), TEXT(""), TEXT("SurfVan"), TEXT("KiteCaptain"), TEXT("SharkRider"), TEXT("BoardGiant"), TEXT("LordThermidor"), TEXT("BigBrenda"), TEXT("ExcessBaggage"), TEXT("CuckooKlaus"), TEXT("PlanetGouda"), TEXT("SurferKing") };
	/** Nobody falls from a tower's own hits. That's for the match to say. */
	constexpr float TideUnbeaten = 1.e6f;
	/** The models look along +Y, and the camera stands in the south. */
	constexpr float TideFacing = 90.f;
	constexpr float TideKite = 620.f, TideCastleSize = 1.3f;
	/** In the order of Tide::Cast. */
	const TCHAR* const TideHeroNames[Tide::Heroes] = { TEXT("NanaNitro"), TEXT("DJCoconut"), TEXT("CaptainCrumbs"), TEXT("ProfessorPuddle"), TEXT("Pinchy"), TEXT("Brrnard"), TEXT("ScaredyCrow"), TEXT("AuntieGravity"), TEXT("Kevin") };
	/** What each of them drives here, in the same order. From above nobody sees who's at the wheel, but everybody can tell a swan from a snow cat. */
	const TCHAR* const TideHeroCars[Tide::Heroes] = { TEXT("Buggy"), TEXT("StretchLimo"), TEXT("IceCreamTruck"), TEXT("SwanBoat"), TEXT("BumperCar"), TEXT("SnowCat"), TEXT("PopcornHarvester"), TEXT("FlyingSaucer"), TEXT("Lawnmower") };
	/** Long cars a bit smaller and tiny ones a bit bigger, so that everybody needs about the same room. */
	float TideCarFit(int32 Hero) { return FMath::Clamp(190.f / FMath::Max(FCarModel::Of(TideHeroCars[Hero]).Box.X, 1.f), .5f, 1.5f); }
}

ATideCrew::ATideCrew()
{
	Floor = CreateDefaultSubobject<UBoxComponent>("Floor");
	RootComponent = Floor;
	Floor->SetMobility(EComponentMobility::Movable);
	Floor->SetBoxExtent(FVector(40000.f, 40000.f, 100.f));
	Floor->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Floor->SetCollisionObjectType(ECC_WorldStatic);
	Floor->SetCollisionResponseToAllChannels(ECR_Ignore);
	Floor->SetGenerateOverlapEvents(false);
	Floor->SetCanEverAffectNavigation(false);
	Floor->SetHiddenInGame(true);
}

void ATideCrew::Setup(const Tide::Match* InMatch, float InUnit, FPlace InPlace)
{
	Clear();
	Match = InMatch; Unit = InUnit; Place = MoveTemp(InPlace);
	if (!Match || !Place || Match->Roads.empty()) return;
	const FVector Tank = At(Match->Roads[0].At(Match->Roads[0].Length));
	// As high as the road, so whatever lands there lies on it.
	SetActorLocation(FVector(Tank.X, Tank.Y, Tank.Z - 100.f));
	if (!bTook) { bTook = true; WasNear = FSpeedSwitches::CrowdNear; WasMerged = FSpeedSwitches::MergedNear; WasFar = FViewCull::FxMaxDistM; bWasThrottled = FTowerArt::bThrottleFar; bWasCulled = FTowerArt::bCullSmall; WasReach = AFxStrips::Reach; WasPuffs = FViewCull::MaxGlobalPuffs; }
	// The camera is as far away as a driver never is. Everything still moves, down to the smallest piece.
	FViewCull::FxMaxDistM = 1500.f;
	AFxStrips::Reach = 150000.f;
	FViewCull::MaxGlobalPuffs = FMath::Max(WasPuffs, 900);
	FTowerArt::bThrottleFar = FTowerArt::bCullSmall = false;

	FGameData::Reload();
	// Every level has a round, for the menus. In this one it never begins (bStage), and here it gets its crowd and its towers.
	const ARoundController* Player = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
	Round = Player ? Player->GetRound() : nullptr;
	if (!Round || !Round->bStage) { Round = nullptr; UE_LOG(LogTemp, Error, TEXT("Tide: there's no stage for the towers")); return; }
	Round->RoundSeed = 1 + Match->Map;
	Round->Dice.Initialize(Round->RoundSeed);
	Round->Phase = ERoundPhase::Fighting;
	Round->WaveNow = 1;
	Round->Waves = FGameData::Get().Waves("Normal", "Coast");
	Round->UsualWaves = Round->Waves.Num();
	Round->TankMax = Round->TankHealth = 1000.f;
	Round->Heights.Bind(GetWorld());
	MakeRoads();
	Round->Surfers = GetWorld()->SpawnActor<ACrowd>();
	Round->Effects = GetWorld()->SpawnActor<AFxField>();
	Round->WaterTank = GetWorld()->SpawnActor<ATankActor>(Tank, FRotator(0, TideFacing, 0));
	Round->Surfers->Setup(Round, &Round->Roads);
	// There's no walking grid for these islands, and nobody needs one: the match knows the way.
	FWalkGrid None;
	Round->Surfers->Grid.SwapWith(None);
	// Nobody shoots with it. Some of the crowd and the merged towers ask it for models and for the ground.
	Round->Weapons = GetWorld()->SpawnActor<AArsenal>();
	Round->Weapons->Setup(Round);
	Life = Match->Life;
	// It looks at the player instead of the sea.
	Round->News.TankHitFrom = Tank - FVector(10000, 0, 0);
	Round->News.TankHit = 1.e9;
}

void ATideCrew::MakeRoads()
{
	FRoadMap& Map = Round->Roads;
	Map.Name = "Coast"; // the clothes they wear
	Map.Roads.Reset(); Map.Sites.Reset(); Map.OwnSites = 0;
	Map.Sites.Reserve(256); // towers point into it
	for (const Tide::Trail& T : Match->Roads)
	{
		FRoad& R = Map.Roads.AddDefaulted_GetRef();
		R.Id = Map.Roads.Num();
		const FVector Start = At(T.At(0));
		R.StartZ = Start.Z / 100.f + 1.f;
		const int32 N = FMath::Max(FMath::RoundToInt(T.Length * Unit / 100.f), 2);
		for (int32 i = 0; i <= N; ++i) { const FVector P = At(T.At(T.Length * i / N)); R.Points.Add(FVector2f(P.X, P.Y)); }
		R.ForwardDir.SetNumUninitialized(N + 1);
		for (int32 i = 0; i <= N; ++i)
		{
			const FVector2f F = (R.Points[FMath::Min(i + 2, N)] - R.Points[FMath::Max(i - 2, 0)]).GetSafeNormal();
			R.Side.Add(FVector2f(-F.Y, F.X));
			R.ForwardDir[i] = F;
		}
	}
	const FRoad& First = Map.Roads[0];
	Map.Tank = First.Points.Last();
}

void ATideCrew::Clear()
{
	if (Ghostly) Ghostly->Destroy();
	Ghostly = nullptr; GhostTool = -1;
	if (Round)
	{
		for (TPair<unsigned, FTowerShown>& T : Towers) if (T.Value.Car.IsValid()) T.Value.Car->Destroy();
		// The merged ones come last in the list and go first, because they hold on to two others.
		while (!Round->Towers.IsEmpty()) if (ATowerActor* T = Round->Towers.Pop()) T->Destroy();
		if (Round->Surfers) { Round->Surfers->Clear(); Round->Surfers->Destroy(); }
		if (Round->Effects) Round->Effects->Destroy();
		if (Round->WaterTank) Round->WaterTank->Destroy();
		if (Round->Weapons) Round->Weapons->Destroy();
		Round->Weapons = nullptr; Round->Surfers = nullptr; Round->Effects = nullptr; Round->WaterTank = nullptr;
		// Nothing of this island may roll on into the next one, which can have fewer roads.
		Round->Waters.Reset(); Round->Tornadoes.Reset(); Round->Jets.Reset(); Round->Snow.Reset(); Round->Drops.Reset();
		Round = nullptr;
	}
	Towers.Reset(); Riders.Reset(); Eggs.Reset(); Castles.Reset(); Tosses.Reset(); Beacons.Reset(); Laters.Reset(); Rumble = 0.f;
	Match = nullptr; Clock = 0; Heard = -1; Turn = 0;
	if (bTook) { bTook = false; FSpeedSwitches::CrowdNear = WasNear; FSpeedSwitches::MergedNear = WasMerged; FViewCull::FxMaxDistM = WasFar; FTowerArt::bThrottleFar = bWasThrottled; FTowerArt::bCullSmall = bWasCulled; AFxStrips::Reach = WasReach; AFxStrips::Bigger = UPuffField::Bigger = 1.f; FViewCull::MaxGlobalPuffs = WasPuffs; }
}

void ATideCrew::EndPlay(const EEndPlayReason::Type Reason)
{
	Clear();
	Super::EndPlay(Reason);
}

ATowerActor* ATideCrew::TowerOf(unsigned Id) const { const FTowerShown* T = Towers.Find(Id); return T ? T->Actor.Get() : nullptr; }

FSurfer* ATideCrew::SurferOf(FRiderShown& R) const { return Round->Surfers->Find(R.Id); }

// ---------------------------------------------------------------- towers

ATowerActor* ATideCrew::Raise(FName Name, const FVector& Where, int32 A, int32 B)
{
	const FTowerInfo* Info = FGameData::Get().Tower(Name);
	const int32 Site = Info ? Round->Roads.AddSite(Where, TideFacing, 0.f) : INDEX_NONE;
	if (Site == INDEX_NONE) return nullptr;
	ATowerActor* T = GetWorld()->SpawnActor<ATowerActor>(Where, FRotator(0, TideFacing, 0));
	T->Build(Round, Name, &Round->Roads.Sites[Site], Round->Towers.Num());
	Round->Towers.Add(T);
	T->Squash = 0.f;
	if (A || B) Grow(*T, Name, A, B);
	return T;
}

void ATideCrew::Grow(ATowerActor& T, FName Name, int32 A, int32 B)
{
	T.Tier[0] = A; T.Tier[1] = B;
	T.Stats = FGameData::Get().TowerStats(Name, A, B);
	T.CacheStats();
	T.ShowTiers(A, B);
	T.Squash = 0.f;
}

void ATideCrew::Enlarge(ATowerActor& T)
{
	static const FName Merged("TideMerged");
	const FVector Size(TowerSize * (T.ActorHasTag(Merged) ? MergedSize : 1.f));
	if (T.Foot.GetScale3D().Equals(Size)) return;
	T.SetActorScale3D(Size);
	T.Foot.SetScale3D(Size);
	T.Squash = FMath::Max(T.Squash, .02f); // everything finds its place again
}

void ATideCrew::Fell(ATowerActor* T)
{
	if (!T) return;
	const int32 Index = Round->Towers.Find(T);
	Round->Effects->ForgetTower(*T);
	if (Index != INDEX_NONE)
	{
		Round->Towers.RemoveAt(Index);
		for (int32 i = Index; i < Round->Towers.Num(); ++i) Round->Towers[i]->Index = i;
		Round->Surfers->ForgetTower(Index);
	}
	T->Destroy();
}

void ATideCrew::SetTowers()
{
	TSet<unsigned> Here;
	// Whoever was merged and no longer is has been undone: that one starts afresh as well.
	for (const Tide::Structure& S : Match->Towers) if (const FTowerShown* Was = Towers.Find(S.Id); !Was || Was->Merge < 0 || S.Merge >= 0) Here.Add(S.Id);
	for (auto It = Towers.CreateIterator(); It; ++It)
	{
		if (Here.Contains(It.Key())) continue;
		FTowerShown& Gone = It.Value();
		if (const AActor* Any = Gone.Car.IsValid() ? Gone.Car.Get() : Gone.Actor.Get()) Round->Effects->Foam(Any->GetActorLocation() + FVector(0, 0, 300), 1.6f);
		Fell(Gone.Actor.Get()); // a merged one before the two inside it
		for (TWeakObjectPtr<ATowerActor>& Half : Gone.Halves) Fell(Half.Get());
		if (Gone.Car.IsValid()) Gone.Car->Destroy();
		It.RemoveCurrent();
	}
	for (const Tide::Structure& S : Match->Towers)
	{
		if (S.Star >= 0 || S.Type < 0 || S.Type >= Tide::Kinds) continue;
		FTowerShown& Shown = Towers.FindOrAdd(S.Id);
		ATowerActor* T = Shown.Actor.Get();
		const FName Name(TideTowerNames[S.Type]);
		const FVector Where = At(S.Pos);
		if (S.Merge >= 0)
		{
			if (Shown.Merge != S.Merge)
			{
				Fell(T);
				const FVector Beside(0, 900, 0);
				ATowerActor* One = Raise(Name, Where - Beside, S.A, S.B);
				ATowerActor* Two = Raise(FName(TideTowerNames[S.Mate.Type]), Where + Beside, S.Mate.A, S.Mate.B);
				Shown.Merge = S.Merge; Shown.Halves[0] = One; Shown.Halves[1] = Two; Shown.Special = S.Special;
				Shown.Actor = T = One && Two ? MergedTowers::Merge(*Round, *One, *Two, true) : nullptr;
				if (T) { T->Cooldown = 1.e6f; T->Tags.AddUnique("TideMerged"); }
			}
		}
		else if (!T)
		{
			T = Raise(Name, Where, S.A, S.B);
			if (!T) continue;
			Round->Effects->Foam(Where + FVector(0, 0, 60), 1.4f);
			Shown.Actor = T; Shown.Name = Name; Shown.A = S.A; Shown.B = S.B;
		}
		else if (S.A != Shown.A || S.B != Shown.B)
		{
			Shown.A = S.A; Shown.B = S.B;
			Grow(*T, Name, S.A, S.B);
			Round->Effects->Confetti(T->GetActorLocation() + FVector(0, 0, 1500), 14);
		}
		if (!T) continue;
		// Its own numbers say what a shot looks like. How far and how often it shoots comes from the match.
		if (S.Merge < 0) T->Reach = T->CachedRangeBase > 0.f ? S.Reach() * Unit / T->CachedRangeBase : 1.f;
		T->Rate = S.Fast * (S.Hurry > 0 ? 2.f : 1.f);
		const bool bAsleep = S.Asleep > 0;
		if (bAsleep != Shown.bAsleep)
		{
			Shown.bAsleep = T->bOut = bAsleep;
			T->OutTime = 0.f;
			if (T->Act) T->Act->KnockedOut(bAsleep);
			if (!bAsleep) T->Squash = .3f;
		}
	}
}

/** A driver of the game in their buggy. It turns to whoever they hit and jumps when they do. */
void ATideCrew::SetHero(const Tide::Structure& S, FTowerShown& Shown, float Dt)
{
	const FVector Where = At(S.Pos);
	const int32 Who = FMath::Clamp(S.Star, 0, Tide::Heroes - 1);
	const float Big = CarSize * TideCarFit(Who);
	if (!Shown.Car.IsValid())
	{
		Shown.Car = FShownCar::Make(GetWorld(), TideHeroCars[Who], TideHeroNames[Who], FTransform(FRotator(0, Shown.Yaw, 0), Where, FVector(Big)));
		Round->Effects->Foam(Where + FVector(0, 0, 60), 1.2f);
	}
	AActor* Car = Shown.Car.Get();
	if (!Car) return;
	if (S.Kick > Shown.Kick + .001f)
	{
		for (const Tide::Effect& E : Match->Effects)
			if (E.What == Tide::Cue::Shot && Tide::Distance(E.From, S.Pos) < 1.f)
			{
				const FVector To = At(E.To) - Where;
				Shown.Name = "Aim"; Shown.Special = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
			}
		Shown.Jump = 1.f;
	}
	Shown.Kick = S.Kick;
	if (!Shown.Name.IsNone()) Shown.Yaw += FMath::FindDeltaAngleDegrees(Shown.Yaw, Shown.Special) * FMath::Min(9.f * Dt, 1.f);
	Shown.Jump = FMath::Max(Shown.Jump - Dt * 3.2f, 0.f);
	// Their big moves are a leap with a whole turn.
	Shown.Leap = FMath::Max(Shown.Leap - Dt * 1.1f, 0.f);
	const float Leap = FMath::Sin(Shown.Leap * PI), Spin = 360.f * FMath::SmoothStep(0.f, 1.f, 1.f - Shown.Leap);
	const float Up = FMath::Sin(Shown.Jump * PI) + 3.2f * Leap, Asleep = S.Asleep > 0 ? 1.f : 0.f;
	Car->SetActorScale3D(FVector(Big));
	Car->SetActorLocationAndRotation(Where + FVector(0, 0, (FCarModel::Of(TideHeroCars[Who]).HullHeight + 60.f * Up) * Big + 2.f * FMath::Sin(float(Clock) * 31.f) * (1.f - Asleep)), FRotator(10.f * FMath::Min(Up, 1.f), Shown.Yaw + (Shown.Leap > 0.f ? Spin : 0.f), Asleep * 6.f));
}

void ATideCrew::Fight(float Dt)
{
	ACrowd& Crowd = *Round->Surfers;
	for (const Tide::Structure& S : Match->Towers)
	{
		FTowerShown* Shown = Towers.Find(S.Id);
		ATowerActor* T = Shown ? Shown->Actor.Get() : nullptr;
		if (!T) continue;
		if (S.Merge >= 0)
		{
			// The big trick of a merged tower, whenever the match does it.
			if (S.Special > Shown->Special + 1.f && bTowerShots && T->Act) static_cast<FMergedAct*>(T->Act.Get())->Attack();
			Shown->Special = S.Special;
			T->Cooldown = 1.e6f;
			T->Think(Dt);
			continue;
		}
		const bool bFired = S.Kick > Shown->Kick + .001f;
		Shown->Kick = S.Kick;
		if (!bTowerShots) continue;
		// Whoever the match has just hit is the one it aims at: closer to the tank and stronger than anybody else for a moment.
		FSurfer* Target = nullptr;
		if (bFired)
		{
			const Tide::Effect* Shot = nullptr;
			for (const Tide::Effect& E : Match->Effects)
				if (E.What == Tide::Cue::Shot && E.Type == S.Type && Tide::Distance(E.From, S.Pos) < 1.f && (!Shot || E.Total - E.Life < Shot->Total - Shot->Life)) Shot = &E;
			if (Shot)
			{
				const FVector To = At(Shot->To);
				float Best = FMath::Square(Unit * 60.f);
				Crowd.Near(FVector2f(To.X, To.Y), Unit * 60.f, [&](FSurfer& K) { const float D = FVector::DistSquared2D(K.Pos, To); if (D < Best) { Best = D; Target = &K; } });
			}
		}
		const float Left = Target ? Target->Left : 0.f;
		if (Target) { Target->Left = -1.f; Target->Health = TideUnbeaten * 2.f; }
		const int32 TargetId = Target ? Target->Id : 0;
		T->Cooldown = bFired ? 0.f : 1.e3f;
		T->Think(Dt);
		if (FSurfer* K = TargetId ? Crowd.Find(TargetId) : nullptr) { K->Left = Left; K->Health = TideUnbeaten; }
	}
	Round->MoveWaters(Dt);
	Round->MoveTornadoes(Dt);
	for (ARoundGame::FJet& J : Round->Jets) J.Time += Dt;
	Round->Jets.RemoveAll([](const ARoundGame::FJet& J) { return J.Time > .3f; });
	for (ARoundGame::FSnowRow& S : Round->Snow) S.Time += Dt;
	Round->Snow.RemoveAll([](const ARoundGame::FSnowRow& S) { return S.Time > S.Seconds; });
	Round->Effects->Advance(Dt);
}

// ---------------------------------------------------------------- surfers

void ATideCrew::SetRiders(float Dt)
{
	ACrowd& Crowd = *Round->Surfers;
	++Turn;
	const double Now = Crowd.Now;
	// How many walk close to each of them, on foot and in the air apart.
	TMap<unsigned, int32> Near;
	for (const Tide::Unit& U : Match->Pack)
	{
		int32& N = Near.Add(U.Id, 0);
		for (const Tide::Unit& O : Match->Pack) N += O.Way == U.Way && O.Aloft() == U.Aloft() && FMath::Abs(O.Along - U.Along) < 36.f;
	}
	for (const Tide::Unit& U : Match->Pack)
	{
		const FName Name(TideRiderNames[U.Type]);
		if (Name.IsNone()) continue;
		FRiderShown& R = Riders.FindOrAdd(U.Id);
		R.Seen = Turn;
		const Tide::Trail& Road = Match->Roads[U.Way];
		const float Metres = U.Along * Unit / 100.f;
		if (!R.Id)
		{
			FSurfer& New = Crowd.Spawn(Name, U.Way, Metres, 0.f, 1.f, 1.f);
			R.Size = New.Size;
			New.bWhole = true; // the match sends whoever jumps out of a coat
			R.Id = New.Id; R.Along = U.Along;
		}
		FSurfer* Its = SurferOf(R);
		if (!Its) continue;
		FSurfer& S = *Its;
		// Those who are big already grow less, and so does everybody in a crowd. Otherwise a thick wave is one heap.
		const float Fit = U.Boss() ? 1.f : (U.Is(Tide::Flies) ? KiteSize : U.Is(Tide::Large) ? .62f : 1.f) * FMath::Lerp(1.f, CrowdSize, FMath::Clamp((Near.FindRef(U.Id) - 1) / 5.f, 0.f, 1.f));
		R.Fit = R.bNew ? Fit : FMath::FInterpTo(R.Fit, Fit, Dt, 2.5f);
		// The match took some of his health: he flashes and jumps a little, a lot if it was a lot.
		R.Rested = FMath::Max(R.Rested - Dt, 0.f);
		if (bHitsShow && !R.bNew && U.Health < R.Health - U.Max * .004f && R.Rested <= 0.f)
		{
			const float Much = FMath::Clamp((R.Health - U.Health) / FMath::Max(U.Max, 1.f) * 3.f, .35f, 1.f);
			S.Flash = FMath::Max(S.Flash, Much); R.Hit = FMath::Max(R.Hit, U.Boss() ? Much * .3f : Much);
			R.Rested = U.Boss() ? .3f : .16f; // or whoever stands in a jet of water is white all the time
			if (Much > .6f && !U.Boss()) AFxStrips::Play(this, FStrip("Spark_Burst", S.Pos + FVector(0, 0, 90.f * S.Size), 1.1f, "Gold"));
			R.Health = U.Health;
		}
		else if (R.bNew || U.Health > R.Health) R.Health = U.Health;
		R.Hit = FMath::Max(R.Hit - Dt * 6.f, 0.f);
		S.Size = R.Size * (U.Boss() ? BossSize : SurferSize) * R.Fit * (1.f + .22f * R.Hit);

		// A tower may just have thrown him up. He comes down again wherever the match has him by then.
		if (S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held)
		{
			if (R.Hop <= 0.f && S.Mood == ESurferMood::Fly) R.HopSpeed = FMath::Max(S.Vel.Z, 300.f) * 1.4f;
			R.Hop = FMath::Max(R.Hop, 1.f);
		}
		S.Mood = ESurferMood::Walk;
		S.Vel = FVector::ZeroVector;
		if (R.Hop > 0.f)
		{
			R.HopSpeed -= 2100.f * Dt;
			R.Hop += R.HopSpeed * Dt;
			if (R.Hop <= 0.f) { R.Hop = 0.f; R.Lying = FMath::Max(R.Lying, .35f); Round->FoamPuff(S.Pos, .5f); }
		}

		const float Moved = U.Along - R.Along;
		if (Dt > 0.f)
		{
			R.Pace = FMath::Lerp(R.Pace, FMath::Max(Moved, 0.f) * Unit / Dt, 1.f - FMath::Exp(-10.f * Dt));
			if (Moved < -90.f * Dt && !U.Boss()) R.Lying = .3f; // pushed back, on the seat of his pants
			else R.Lying = FMath::Max(R.Lying - Dt, 0.f);
		}
		R.Along = U.Along;

		const Tide::Point Ahead = Road.At(FMath::Min(U.Along + 14.f, Road.Length)), Behind = Road.At(FMath::Max(U.Along - 14.f, 0.f));
		const FVector Way = At(Ahead) - At(Behind);
		const float Want = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
		R.Yaw = R.bNew ? Want : R.Yaw + FMath::FindDeltaAngleDegrees(R.Yaw, Want) * FMath::Min(8.f * Dt, 1.f);
		S.WasYaw = S.Yaw; S.Yaw = R.Yaw;
		const float High = U.Aloft() ? TideKite : 0.f;
		S.Lift = R.bNew ? High : FMath::FInterpTo(S.Lift, High + (High > 0.f ? 50.f * FMath::Sin(float(Now) * 1.3f + S.Look * 20.f) : 0.f), Dt, High > 0.f ? 1.8f : 7.f);
		S.Was = S.Pos;
		// The road is wider than the match uses. Only the picture spreads them out, always the same way for the same surfer.
		const FVector Aside = FVector(-Way.Y, Way.X, 0).GetSafeNormal2D() * (U.Boss() ? 0.f : (float(U.Id * 7 % 11) / 5.f - 1.f) * Spread * Unit * FMath::Clamp((Road.Length - U.Along) / 90.f, 0.f, 1.f));
		S.Pos = At(U.Pos) + Aside + FVector(0, 0, S.Lift + R.Hop);
		if (R.bNew) S.Was = S.Pos;
		S.Road = U.Way; S.Along = Metres; S.Left = (Road.Length - U.Along) * Unit / 100.f;
		S.Health = TideUnbeaten;
		S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
		S.MoodTime += Dt;
		S.StopUntil = S.StaggerUntil = S.HoldUntil = S.FlatUntil = 0;
		S.StopRest = S.PushRest = S.StaggerRest = 0; // every hit may show
		S.Burn = 0.f;

		// What the match knows about him.
		S.bUnder = U.Under > 0;
		S.bOurs = false;
		S.WetUntil = U.Wet > 0 ? Now + 1. : 0.;
		S.Slow = U.SlowBy; S.SlowUntil = U.Slow > 0 ? Now + 1. : 0.;
		if (!U.Aloft() && U.Is(Tide::Flies)) S.DownUntil = Now + 1.;
		const bool bIce = U.Held > 0 && Now < S.FrozenUntil;
		if (U.Held <= 0) S.FrozenUntil = 0;
		else if (bIce) S.FrozenUntil = Now + U.Held;

		if (R.Hop > 0.f) Crowd.Play(S, ESurferClip::Spun);
		else if (bIce) { Crowd.Play(S, ESurferClip::Run); S.ClipRate = 0.f; }
		else if (R.Lying > .15f) Crowd.Play(S, ESurferClip::Slide);
		else if (R.Lying > 0.f) Crowd.Play(S, ESurferClip::GetUp, 2.2f);
		else if (U.Held > 0 && !U.Boss()) Crowd.Play(S, ESurferClip::Dazed);
		else if (!U.Boss() || S.Clip != ESurferClip::Attack)
		{
			// Feet keep hold of the ground at the speed the move is made for, times how big he is.
			const ACrowd::FKind& K = Crowd.Kind(S);
			const float Stride = (K.Stride > 0.f ? K.Stride * 100.f : S.Kind ? S.Info->Speed * 100.f : 400.f) * S.Size;
			Crowd.Play(S, ESurferClip::Run, FMath::Clamp(R.Pace / Stride, .45f, 1.6f));
		}
		R.bNew = false;
	}
	for (auto It = Riders.CreateIterator(); It; ++It)
		if (It.Value().Seen != Turn) { Wipe(It.Value(), It.Key()); It.RemoveCurrent(); }
	Crowd.FillCells();
}

void ATideCrew::Pose(float Share, float Clothes)
{
	if (Round && Round->Surfers) for (FSurfer& S : Round->Surfers->Surfers)
	{
		const ACrowd::FClip& C = Round->Surfers->Kind(S).Clips[int32(S.Clip)];
		S.ClipTime = Share * FMath::Max(C.Count - 1.f, 1.f) / FMath::Max(C.Fps, 1.f);
		S.ClipBlend = 1.f;
		S.Look = Clothes;
		// The nth of the clothes there are here.
		const auto& Looks = Round->Surfers->Kind(S).Looks;
		TArray<int32> Has; for (int32 I = 0; I < Looks.Num(); ++I) if (Looks[I].Pools[0].Mesh) Has.Add(I);
		if (Has.Num()) S.Model = Has[FMath::Min(int32(Clothes * Has.Num()), Has.Num() - 1)];
	}
}

void ATideCrew::Wipe(FRiderShown& R, unsigned Id)
{
	ACrowd& Crowd = *Round->Surfers;
	FSurfer* S = SurferOf(R);
	if (!S) return;
	const Tide::Trail& Road = Match->Roads[FMath::Clamp(S->Road, 0, int32(Match->Roads.size()) - 1)];
	S->bUnder = false;
	if (R.Along >= Road.Length - 12.f)
	{
		// He made it. In he goes.
		Round->News.TankHitFrom = S->Pos;
		Round->Effects->Splash(S->Pos + FVector(0, 0, 200), S->Info->bBoss ? 2.6f : 1.4f);
		Crowd.Leave(*S, .05f);
		return;
	}
	if (!bWipeouts) { Crowd.Leave(*S, .05f); return; }
	// Away from the closest tower that works.
	FDamageFrom From;
	float Best = MAX_flt;
	for (int32 i = 0; i < Round->Towers.Num(); ++i)
		if (const float D = FVector::DistSquared2D(Round->Towers[i]->GetActorLocation(), S->Pos); D < Best) { Best = D; From.Tower = i; }
	const FVector2f Dir = (S->Flat() - Round->SourceOf(From)).GetSafeNormal();
	const FRandomStream Luck(int32(Id) * 7919);
	if (!S->Info->bBoss) S->Kick = FVector(Dir.X * Luck.FRandRange(500.f, 1100.f) + Luck.FRandRange(-250.f, 250.f), Dir.Y * Luck.FRandRange(500.f, 1100.f) + Luck.FRandRange(-250.f, 250.f), Luck.FRandRange(800.f, 1250.f));
	S->Mood = ESurferMood::Walk;
	S->FrozenUntil = 0;
	Crowd.Beat(*S, From);
}

void ATideCrew::Fall(float Dt)
{
	ACrowd& Crowd = *Round->Surfers;
	for (FSurfer& S : Crowd.Surfers) if (S.bDead) { S.Was = S.Pos; S.WasYaw = S.Yaw; S.MoodTime += Dt; S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f); Crowd.MoveFlying(S, Dt); }
	for (int32 i = Crowd.Surfers.Num() - 1; i >= 0; --i)
	{
		if (!Crowd.Surfers[i].bDead || Crowd.Now < Crowd.Surfers[i].GoneAt) continue;
		Round->FoamPuff(Crowd.Surfers[i].Pos, 1.6f);
		Crowd.IdIndex.Remove(Crowd.Surfers[i].Id);
		Crowd.Surfers.RemoveAtSwap(i, EAllowShrinking::No);
		if (i < Crowd.Surfers.Num()) Crowd.IdIndex.Add(Crowd.Surfers[i].Id, i);
	}
	Crowd.Bosses.Reset();
	for (int32 i = 0; i < Crowd.Surfers.Num(); ++i) if (Crowd.Surfers[i].Info->bBoss && !Crowd.Surfers[i].bDead) Crowd.Bosses.Add(i);
	Crowd.Births.Reset();
}

// ---------------------------------------------------------------- what the match reports

namespace
{
	/** The colour of each kind of tower's tricks, and the heroes' after them. */
	const FLinearColor TideTrickColors[Tide::Kinds] = { { .05f, .45f, 1.f }, { .45f, .85f, 1.f }, { .75f, 1.f, .95f }, { .55f, .25f, 1.f }, { 1.f, .2f, .12f }, { .03f, .7f, .75f }, { 1.f, .5f, .06f }, { 1.f, .85f, .3f },
		{ 1.f, .12f, .06f }, { 1.f, .15f, .6f }, { .35f, .08f, .55f }, { 1.f, .35f, .1f }, { .2f, .9f, .35f }, { 1.f, .75f, .1f }, { 1.f, .7f, .1f } };
	const FLinearColor TideHeroColors[Tide::Heroes] = { { 1.f, .12f, .1f }, { 1.f, .2f, .75f }, { 1.f, .8f, .25f }, { .2f, .75f, 1.f }, { 1.f, .3f, .08f }, { .6f, .9f, 1.f }, { .5f, .2f, .9f }, { .45f, 1.f, .4f }, { 1.f, .65f, .1f } };
	const FVector TideUp(0, 0, 1);
}

void ATideCrew::ShowCues(float Dt)
{
	if (Dt <= 0.f) return;
	for (int32 i = Laters.Num() - 1; i >= 0; --i) if ((Laters[i].Wait -= Dt) <= 0.f) { const TFunction<void()> Do = MoveTemp(Laters[i].Do); Laters.RemoveAt(i); Do(); }
	Rumble = FMath::Max(Rumble - Dt * 1.6f, 0.f);
	AFxField& Fx = *Round->Effects;
	if (Match->Time == Heard) return; // the game is over, and only the picture goes on
	Heard = Match->Time;
	const auto Owner = [this](const Tide::Point& P) -> const Tide::Structure* { for (const Tide::Structure& S : Match->Towers) if (Tide::Distance(S.Pos, P) < 1.f) return &S; return nullptr; };
	for (const Tide::Effect& E : Match->Effects)
	{
		// Whatever began in this very picture still has nearly all of its life.
		if (E.Total - E.Life >= Dt - .001f) continue;
		switch (E.What)
		{
		case Tide::Cue::Pop:
		{
			if (!bPopsShow || E.Type < 0 || E.Type >= Tide::Riders) break;
			const Tide::Visitor& V = Tide::Visitors[E.Type];
			const bool bBoss = V.Is(Tide::Chief), bLarge = V.Is(Tide::Large), bFlew = V.Is(Tide::Flies) && !bBoss;
			const FVector Where = At(E.To) + TideUp * (bFlew ? TideKite : 260.);
			AFxStrips::Play(this, FStrip("Foam_Pop", Where - TideUp * 200., bLarge ? 1.5f : 1.f));
			AFxStrips::Play(this, FStrip("Spark_Burst", Where, bLarge ? 1.7f : 1.2f, "Gold"));
			const int32 Stars = bBoss ? 12 : bLarge ? 3 : 1;
			for (int32 i = 0; i < Stars; ++i)
			{
				FToss T;
				T.From = Where;
				T.To = Where + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), bFlew ? -200.f : 100.f) * (bBoss ? 5.f : 1.f);
				T.Flight = FMath::FRandRange(.5f, .7f) * (bBoss ? 1.7f : 1.f); T.High = bBoss ? 1500.f : 620.f; T.Size = bBoss ? 5.f : bLarge ? 4.f : 3.2f; T.Star = bBoss || bLarge ? 2 : 1; T.Lands = "Twinkle"; T.Landing = 2.f;
				Tosses.Add(T);
			}
			if (!bBoss) break;
			Rumble = 1.f;
			Beacons.Add({ Where, 0.f, 1.4f, 900.f, FLinearColor(1.f, .75f, .2f) });
			for (int32 i = 0; i < 6; ++i) Laters.Add({ i * .16f, [this, Where, i]
			{
				const float A = i * 2.4f;
				StripFx::Explode(this, Where + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (i ? 520. : 0.), i ? 1.1f : 2.f);
				Round->Effects->Confetti(Where + TideUp * 500., 26);
			} });
			break;
		}
		case Tide::Cue::Shot:
			if (const Tide::Structure* By = bTowerShots && E.Type == Tide::Kinds ? Owner(E.From) : nullptr; By && By->Star >= 0) ShowHeroShot(E, *By);
			// Lightning from the sky, out of nobody's coil.
			else if (bTricksShow && E.Type == Tide::Zap && !Owner(E.From) && FMath::Abs(E.From.X - E.To.X) < 1.f) StripFx::Strike(this, At(E.To), .75f);
			break;
		case Tide::Cue::Blast: case Tide::Cue::Horn: if (bTricksShow) ShowTrick(E, Owner(E.From)); break;
		case Tide::Cue::Merge:
			if (!bTricksShow || E.Total < .6f) break;
			Beacons.Add({ At(E.To), 0.f, 1.2f, 700.f, FLinearColor(1.f, .8f, .3f) });
			Fx.Confetti(At(E.To) + TideUp * 1500., 40);
			AFxStrips::Play(this, FStrip("Shock_Ring", At(E.To) + TideUp * 30., 1.1f, "Gold"));
			break;
		case Tide::Cue::Build:
			AFxStrips::Play(this, FStrip("Twinkle", At(E.To) + TideUp * 1500., 3.f));
			if (E.Total > .5f) Beacons.Add({ At(E.To), 0.f, .7f, 300.f, FLinearColor(1.f, .85f, .35f) }); // a hero learned something
			break;
		case Tide::Cue::Leak: Rumble = FMath::Max(Rumble, .35f); break;
		default: break;
		}
	}
}

/** What a driver throws. The match only says where it lands. */
void ATideCrew::ShowHeroShot(const Tide::Effect& E, const Tide::Structure& Hero)
{
	const FVector From = At(E.From) + TideUp * 420., To = At(E.To) + TideUp * 200.;
	FToss T;
	T.From = From; T.To = To; T.Flight = .24f; T.High = 350.f;
	switch (Hero.Role)
	{
	case 0: T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.9f, .05f, .06f); T.Size = .55f; T.Lands = "Boom"; T.Landing = .55f; break;
	case 1: T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.22f, .09f, .03f); T.Size = .4f; T.High = 700.f; T.Lands = "Spark_Burst"; T.Landing = 1.f; break;
	case 2: T.Strip = "Foam_Pop"; T.Size = .3f; T.High = 520.f; T.Lands = "Foam_Pop"; T.Landing = .6f; break;
	case 3: T.Strip = "Bubble"; T.Size = 2.2f; T.High = 260.f; T.Lands = "Water_Splash"; T.Landing = 1.1f; break;
	case 4: T.Strip = "Spark_Burst"; T.Paint = "Red"; T.Size = .8f; T.High = 80.f; T.Flight = .14f; T.Lands = "Spark_Burst"; T.Landing = Hero.Shots % 6 == 0 ? 2.4f : 1.1f; break;
	case 5: T.Strip = "Slush_Bits"; T.Paint = "Snow"; T.Size = 2.5f; T.High = 60.f; T.Lands = "Slush_Splat"; T.Landing = 1.2f; break;
	case 6: T.Strip = "Smoke_Puff"; T.Paint = "DarkSmoke"; T.Size = .6f; T.High = 120.f; T.Lands = "Shock_Ring"; T.Landing = .35f; break;
	default: T.Strip = "Shock_Ball"; T.Size = .7f; T.High = 500.f; T.Lands = "Shock_Ring"; T.Landing = .4f; break;
	}
	Tosses.Add(T);
}

/** An ability, or a boss who does what they're known for. */
void ATideCrew::ShowTrick(const Tide::Effect& E, const Tide::Structure* By)
{
	AFxField& Fx = *Round->Effects;
	const FVector Where = At(E.To), From = At(E.From);
	const bool bHero = E.Type == Tide::Kinds && By && By->Star >= 0;
	if (E.What == Tide::Cue::Horn)
	{
		if (E.Size <= 0.f || !By)
		{
			// A boss.
			if (E.Type < Tide::Van || E.Type >= Tide::Riders) return;
			Rumble = FMath::Max(Rumble, .5f);
			AFxStrips::Play(this, FStrip("Shock_Ring", Where + TideUp * 30., 1.1f, "Red"));
			Fx.Foam(Where + TideUp * 100., 1.6f);
			for (TPair<unsigned, FRiderShown>& R : Riders) if (FSurfer* S = SurferOf(R.Value); S && S->Info->bBoss && FVector::Dist2D(S->Pos, Where) < 400.f) Round->Surfers->Play(*S, ESurferClip::Attack, 1.f, true);
			return;
		}
		// Somebody uses an ability: light from above, and a ring that runs out as far as it works.
		const FLinearColor C = bHero ? TideHeroColors[By->Star] : TideTrickColors[FMath::Clamp(E.Type, 0, Tide::Kinds - 1)];
		Beacons.Add({ Where, 0.f, bHero ? 1.5f : 1.f, bHero ? 800.f : 550.f, C });
		Fx.Ring(Where + TideUp * 40., FMath::Min(E.Size, 620.f) * Unit, C, .7f);
		AFxStrips::Play(this, FStrip("Shock_Ring", Where + TideUp * 30., bHero ? 1.2f : .9f).Tinted(C));
		Rumble = FMath::Max(Rumble, bHero ? .5f : .3f);
		if (bHero) Fx.Confetti(Where + TideUp * 700., 30);
		if (FTowerShown* Shown = Towers.Find(By->Id)) { Shown->Jump = 1.f; Shown->Leap = 1.f; if (ATowerActor* T = Shown->Actor.Get()) T->Squash = FMath::Max(T->Squash, .35f); }
		return;
	}
	const float Wide = E.Size * Unit;
	switch (E.Type)
	{
	case Tide::Ice:
		AFxStrips::Play(this, FStrip("Slush_Splat", Where, 1.8f, "Ice"));
		Fx.Splash(Where + TideUp * 80., 2.2f, EFxLook::Ice); Fx.Ring(Where + TideUp * 40., Wide, FLinearColor(.6f, .92f, 1.f), .4f);
		break;
	case Tide::Zap: StripFx::Strike(this, Where, 1.2f); Rumble = FMath::Max(Rumble, .5f); break;
	case Tide::Decoy: case Tide::Ramp:
	{
		// It's thrown from the tower and goes off where it lands.
		const float Later = E.Type == Tide::Ramp ? FMath::FRandRange(0.f, .7f) : 0.f;
		Laters.Add({ Later, [this, From, Where, bBig = E.Type == Tide::Decoy]
		{
			FToss T; T.From = From + TideUp * 900.; T.To = Where + TideUp * 100.; T.Flight = .45f; T.High = 1600.f; T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.22f, .09f, .03f); T.Size = bBig ? .8f : .5f; T.Lands = "Boom"; T.Landing = bBig ? 1.6f : .95f;
			Tosses.Add(T);
		} });
		break;
	}
	case Tide::Whirlpool:
		for (int32 i = 0; i < 9; ++i) { const float A = i * .7f; AFxStrips::Play(this, FStrip("Water_Splash", Where + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Wide * .6, 1.4f).Later(i * .07f)); }
		break;
	case Tide::Urchin: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 2.4f, "Red")); Fx.Burst(Where + TideUp * 150., 12, 1.2f, FLinearColor(.12f, .02f, .2f), FLinearColor(.5f, .1f, .7f)); break;
	case Tide::Bank: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 2.6f, "Gold")); StripFx::Burn(this, Where, 1.4f, 1.2f); break;
	case Tide::Crab: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 1.8f, "Red")); break;
	case Tide::Kinds:
		if (!bHero) // the numbers a hero's trick picks out
		{
			const Tide::Structure* Hero = nullptr;
			for (const Tide::Structure& S : Match->Towers) if (S.Star >= 0) Hero = &S;
			if (Hero && Hero->Role == 3) AFxStrips::Play(this, FStrip("Bubble", Where + TideUp * 260., 3.f).Lasting(1.6f).AnySize());
			else { AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 3.f, "Red")); Rumble = FMath::Max(Rumble, .4f); }
		}
		break;
	default: break;
	}
}

void ATideCrew::DrawCues(float Dt)
{
	AFxField& Fx = *Round->Effects;
	for (int32 i = Tosses.Num() - 1; i >= 0; --i)
	{
		FToss& T = Tosses[i];
		T.Time += Dt;
		if (T.Time >= T.Flight)
		{
			if (!T.Lands.IsNone()) AFxStrips::Play(this, FStrip(T.Lands, T.To, T.Landing));
			Tosses.RemoveAtSwap(i, EAllowShrinking::No);
			continue;
		}
		const float A = T.Time / T.Flight;
		const FVector Where = FMath::Lerp(T.From, T.To, double(A)) + TideUp * (T.High * 4.f * A * (1.f - A));
		if (T.Star) { Fx.Star(Where, float(Clock) * 400.f + i * 40.f, T.Size * FMath::Min(A * 5.f, 1.f), T.Star > 1); continue; }
		FStrip S(T.Strip, Where, T.Size, T.Paint);
		S.Look = 0; S.bAnySize = true; S.Way = T.To - T.From;
		if (T.Color.IsSet()) S.Tinted(*T.Color);
		AFxStrips::Hold(this, S, FMath::Min(T.Time, .12f));
	}
	for (int32 i = Beacons.Num() - 1; i >= 0; --i)
	{
		FBeacon& B = Beacons[i];
		B.Time += Dt;
		if (B.Time >= B.Lasts) { Beacons.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const float A = B.Time / B.Lasts, On = FMath::Min(A * 8.f, 1.f) * (1.f - A);
		Fx.LightBeam(B.At, B.At + TideUp * 5200., B.Wide * (.5f + .5f * On) / FMath::Max(ShowSize, .1f), B.Color, 2.5f * On, .55f * On);
	}
	// Towers in a hurry, and the boss, so that nobody loses sight of them.
	for (const Tide::Structure& S : Match->Towers) if (bTricksShow && S.Hurry > 0) Fx.Disc(At(S.Pos) + TideUp * 25., 480.f + 60.f * FMath::Sin(float(Clock) * 12.f), FLinearColor(1.f, .65f, .08f), .55f * FMath::Min(S.Hurry, 1.f));
	for (const Tide::Unit& U : Match->Pack) if (bTricksShow && U.Boss() && U.Under <= 0) Fx.Disc(At(U.Pos) + TideUp * 20., 620.f + 50.f * FMath::Sin(float(Clock) * 5.f), FLinearColor(1.f, .1f, .04f), .4f);
}

// ---------------------------------------------------------------- every picture

void ATideCrew::Show(float Dt)
{
	if (!Match || !Round) return;
	AFxStrips::Bigger = UPuffField::Bigger = ShowSize;
	SetTowers();
	if (Match->Life != Life)
	{
		if (Match->Life < Life) { Round->News.TankHit += 1.; Round->Noise("TankHit", Round->WaterTank->GetActorLocation()); }
		Life = Match->Life;
	}
	Round->TankHealth = Round->TankMax * FMath::Clamp(float(Life) / FMath::Max(Match->Full, 1), 0.f, 1.f);
	Round->WaterTank->SetLook(Round->TankLook());
	// At three times the speed one picture is a long time for something that flies.
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dt * 60.f - .01f), 1, 12);
	for (int32 i = 0; i < Steps; ++i)
	{
		const float Part = Dt / Steps;
		Round->Surfers->PassTime(Part);
		SetRiders(Part);
		if (Part > 0.f) { Fight(Part); Fall(Part); }
	}
	// The towers have pushed them around in the meantime. Only the match may do that.
	SetRiders(0.f);
	Clock += Dt;
	ShowCues(Dt);
	for (const Tide::Structure& S : Match->Towers) if (S.Star >= 0) SetHero(S, Towers.FindOrAdd(S.Id), Dt);
	Draw(Dt);
}

void ATideCrew::Ghost(int32 Tool, Tide::Point Where, bool bGood)
{
	if (!Round || !Match) return;
	if (Tool != GhostTool)
	{
		GhostTool = Tool;
		if (Ghostly) Ghostly->Destroy();
		Ghostly = nullptr;
		if (Tool < 0 || Tool >= Tide::Kinds + Tide::Heroes) return;
		const FVector Here = At(Where);
		if (Tool < Tide::Kinds)
		{
			GhostSite = FTowerSite(); GhostSite.Where = Here; GhostSite.Yaw = TideFacing; GhostSite.bAdded = true;
			ATowerActor* T = GetWorld()->SpawnActor<ATowerActor>(Here, FRotator(0, TideFacing, 0));
			T->Build(Round, FName(TideTowerNames[Tool]), &GhostSite, INDEX_NONE);
			Ghostly = T;
		}
		else Ghostly = FShownCar::Make(GetWorld(), TideHeroCars[Tool - Tide::Kinds], TideHeroNames[Tool - Tide::Kinds], FTransform(FRotator(0, 180, 0), Here, FVector(CarSize * TideCarFit(Tool - Tide::Kinds))));
		bGhostGood = !bGood;
	}
	if (!Ghostly) return;
	const FVector Here = At(Where);
	ATowerActor* T = Cast<ATowerActor>(Ghostly);
	if (T) T->MoveTo(FTransform(FRotator(0, TideFacing, 0), Here));
	else Ghostly->SetActorLocation(Here + FVector(0, 0, FCarModel::Of(TideHeroCars[Tool - Tide::Kinds]).HullHeight * CarSize * TideCarFit(Tool - Tide::Kinds)));
	if (bGood == bGhostGood) return;
	bGhostGood = bGood;
	if (T) { T->SetGhost(true, bGood); return; }
	UMaterialInterface* Tint = LoadObject<UMaterialInterface>(nullptr, bGood ? TEXT("/Game/Art/Materials/MI_GhostYes.MI_GhostYes") : TEXT("/Game/Art/Materials/MI_GhostNo.MI_GhostNo"));
	TInlineComponentArray<UMeshComponent*> Parts(Ghostly);
	for (UMeshComponent* Part : Parts) { Part->SetOverlayMaterial(Tint); Part->SetCastShadow(false); }
}

/** Sandcastles full of nippers, and the eggs Brenda leaves behind. For the match they're surfers who never move. */
void ATideCrew::DrawNests()
{
	constexpr float Mine = 1.e5f; // how long it stays, and how to tell it from the crowd's own things
	const double Now = Round->Surfers->Now;
	TArray<FSpecialEnemies::FShow>& Shows = Round->Surfers->Special.Shows;
	Shows.RemoveAll([Now](const FSpecialEnemies::FShow& X) { return X.Seconds == Mine || Now > X.Since + X.Seconds; });
	TSet<unsigned> Here;
	TArray<FTransform> Laid;
	for (const Tide::Unit& U : Match->Pack)
	{
		if (U.Type != Tide::Castle && U.Type != Tide::Egg) continue;
		Here.Add(U.Id);
		const FVector Where = At(U.Pos);
		if (U.Type == Tide::Castle)
		{
			FSpecialEnemies::FShow X;
			X.Since = Castles.FindOrAdd(U.Id, Now);
			X.Piece = "CastleOpen"; X.Seconds = Mine;
			X.Clip = Now - X.Since < 1. ? "Hotel_Rise" : "Hotel_Open";
			X.At = FTransform(FRotator(0, TideFacing, 0), Where, FVector(TideCastleSize));
			Shows.Add(X);
			continue;
		}
		const float Big = SurferSize * 1.1f;
		Eggs.Add(U.Id, Where + FVector(0, 0, 90.f * Big));
		Laid.Add(FTransform(FRotator(0, 0, 9.f * FMath::Sin(float(Now) * 11.f + U.Id)), Where + FVector(0, 0, 90.f * Big), FVector(Big)));
	}
	Round->Surfers->Fresh.Staged.Reset();
	if (Laid.Num()) Round->Surfers->Fresh.Staged.Add("Brenda_Egg", MoveTemp(Laid));
	for (auto It = Castles.CreateIterator(); It; ++It) if (!Here.Contains(It.Key())) It.RemoveCurrent();
	for (auto It = Eggs.CreateIterator(); It; ++It)
	{
		if (Here.Contains(It.Key())) continue;
		Round->Effects->Burst(It.Value(), 14, 1.5f, FLinearColor(.95f, .88f, .75f), FLinearColor(1.f, .55f, .08f));
		It.RemoveCurrent();
	}
}

/** What lies and runs on the road, apart from what the towers put there themselves. */
void ATideCrew::DrawThings()
{
	AFxField& Fx = *Round->Effects;
	for (const Tide::Thing& X : Match->Things)
	{
		const Tide::Trail& Road = Match->Roads[X.Way];
		const FVector Where = At(X.Pos), Way = At(Road.At(FMath::Min(X.Along + 10.f, Road.Length))) - At(Road.At(FMath::Max(X.Along - 10.f, 0.f)));
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Way.Y, -Way.X)); // towards whoever comes
		const float Wide = X.Size * Unit;
		switch (X.What)
		{
		case Tide::Item::Snowman: case Tide::Item::Fridge: Fx.Snowman(Where, Yaw, SurferSize); break;
		case Tide::Item::Tornado: // slim, because from above a wide one hides who's in it
			Fx.Tornado(Where, Wide * .36f, Wide * 2.2f, float(Clock));
			break;
		case Tide::Item::Cloud: if (Turn % 6 == 0) Fx.Cloud(Where + FVector(0, 0, 1300), .45f); break; // each puff stays for a second
		case Tide::Item::Wave: { FFxWave W; W.At = Where; W.Yaw = Yaw; W.Size = Wide / 420.f; W.Rise = FMath::Min(1.f, 3.f * X.Life / FMath::Max(X.Total, .1f)); Fx.Wave(W); break; }
		default: break;
		}
	}
}

void ATideCrew::Draw(float Dt)
{
	FTowerView View;
	View.Frame = GFrameCounter;
	const FViewCull& Live = FViewCull::Current(GetWorld());
	if (Live.bHasCamera)
	{
		View.CamLoc = Live.Eye; View.CamForward = Live.Forward; View.CamRight = Live.Right; View.CamUp = Live.Up; View.bCameraCut = Live.bCameraCut;
		const double Tan = FMath::Max(FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(Live.CamFov, 5., 140.) * .5)), .04);
		double Aspect = 16. / 9.;
		if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
			if (const FIntPoint Size = GEngine->GameViewport->Viewport->GetSizeXY(); Size.X > 0 && Size.Y > 0) Aspect = FMath::Max(double(Size.X) / Size.Y, 1.);
		View.TanHalfH = Tan * 1.5 * FMath::Max(Aspect / (16. / 9.), 1.); View.TanHalfV = Tan * 1.2;
		const double Finer = FMath::Max(Fine, 10.f) / 100.;
		// A lens this long makes everything look closer than it is, so the finer models have to last farther.
		View.LodDistScale = Aspect / Tan / 2.19 * Finer;
		View.bHasCam = true;
		FSpeedSwitches::CrowdNear = float(1.2 / Tan * Finer * SurferSize);
		FSpeedSwitches::MergedNear = float(View.LodDistScale); // without it they were boxes with a few corners
	}
	for (ATowerActor* T : Round->Towers) { Enlarge(*T); T->Animate(Dt, Dt <= 0.f, &View); }
	if (ATowerActor* T = Cast<ATowerActor>(Ghostly)) { Enlarge(*T); T->Animate(Dt, true); }
	FGlare::FlushSharedShorts(*Round);
	if (Round->TowerArt) Round->TowerArt->EndFrame();
	Round->WaterTank->SetActorScale3D(FVector(TankSize));
	Round->WaterTank->Animate(Dt, *Round, &View);
	DrawNests();
	Round->Surfers->Draw(Dt);
	Round->Tornadoes.Reset(); // the match has its own, and DrawThings draws those
	Round->DrawWater();
	DrawThings();
	DrawCues(Dt);
	Round->Effects->Draw();
}

void ATideCrew::Tuning(FTunePage& P)
{
	P.Number(TEXT("Surfers, times their real size"), TEXT("x"), "TideSurferSize", .1, 1, 8, 1, [] { return double(SurferSize); }, [](double V) { SurferSize = float(V); }).Starts(4.4);
	P.Number(TEXT("Surfers in a crowd, compared to one alone"), TEXT("%"), "TideCrowdSize", 5, 20, 100, 0, [] { return double(CrowdSize) * 100.; }, [](double V) { CrowdSize = float(V / 100.); }).Starts(60);
	P.Number(TEXT("Kite flyers, compared to the others"), TEXT("%"), "TideKiteSize", 5, 10, 100, 0, [] { return double(KiteSize) * 100.; }, [](double V) { KiteSize = float(V / 100.); }).Starts(45);
	P.Number(TEXT("Surfers spread to each side of the road"), TEXT("m"), "TideSpread", .1, 0, 4, 1, [] { return double(Spread) * .12; }, [](double V) { Spread = float(V / .12); }).Starts(1.2);
	P.Number(TEXT("Bosses, times their real size"), TEXT("x"), "TideBossSize", .1, .5, 5, 1, [] { return double(BossSize); }, [](double V) { BossSize = float(V); }).Starts(1.2);
	P.Number(TEXT("Merged towers, times the size of the others"), TEXT("x"), "TideMergedSize", .05, .5, 2.5, 2, [] { return double(MergedSize); }, [](double V) { MergedSize = float(V); }).Starts(1.18);
	P.Number(TEXT("Towers, times their real size"), TEXT("x"), "TideTowerSize", .05, .5, 2.5, 2, [] { return double(TowerSize); }, [](double V) { TowerSize = float(V); }).Starts(1.15);
	P.Number(TEXT("Water tank, times its real size"), TEXT("x"), "TideTankSize", .05, .2, 1.5, 2, [] { return double(TankSize); }, [](double V) { TankSize = float(V); }).Starts(.55);
	P.Number(TEXT("Heroes' cars, times their real size"), TEXT("x"), "TideCarSize", .1, 1, 4, 1, [] { return double(CarSize); }, [](double V) { CarSize = float(V); }).Starts(3);
	P.Number(TEXT("Fine models from afar"), TEXT("%"), "TideFine", 10, 50, 400, 0, [] { return double(Fine); }, [](double V) { Fine = float(V); }).Starts(150);
	P.Number(TEXT("Splashes, sparks and shots, compared to a round"), TEXT("x"), "TideShowSize", .1, .5, 6, 1, [] { return double(ShowSize); }, [](double V) { ShowSize = float(V); }).Starts(2.6);
	P.Switch(TEXT("Surfers flash when they're hit"), "TideHitsShow", [] { return bHitsShow; }, [](bool b) { bHitsShow = b; }).Starts(1);
	P.Switch(TEXT("Stars and a pop for everybody beaten"), "TidePopsShow", [] { return bPopsShow; }, [](bool b) { bPopsShow = b; }).Starts(1);
	P.Switch(TEXT("Light and rings for abilities, heroes and bosses"), "TideTricksShow", [] { return bTricksShow; }, [](bool b) { bTricksShow = b; }).Starts(1);
	P.Switch(TEXT("Beaten surfers fly off"), "TideWipeouts", [] { return bWipeouts; }, [](bool b) { bWipeouts = b; }).Starts(1);
	P.Switch(TEXT("Towers shoot in 3D"), "TideShots", [] { return bTowerShots; }, [](bool b) { bTowerShots = b; }).Starts(1);
}
