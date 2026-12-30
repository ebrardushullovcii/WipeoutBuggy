#include "TideCrew.h"
#include "Components/BoxComponent.h"
#include "Crowd.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "FxField.h"
#include "GlareAct.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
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
	constexpr float TideKite = 620.f;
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
	if (!bTook) { bTook = true; WasNear = FSpeedSwitches::CrowdNear; WasFar = FViewCull::FxMaxDistM; }
	FViewCull::FxMaxDistM = 1500.f;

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
	MakeRoads();
	Round->Surfers = GetWorld()->SpawnActor<ACrowd>();
	Round->Effects = GetWorld()->SpawnActor<AFxField>();
	Round->WaterTank = GetWorld()->SpawnActor<ATankActor>(Tank, FRotator(0, TideFacing, 0));
	Round->Surfers->Setup(Round, &Round->Roads);
	// There's no walking grid for these islands, and nobody needs one: the match knows the way.
	FWalkGrid None;
	Round->Surfers->Grid.SwapWith(None);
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
	if (Round)
	{
		for (ATowerActor* T : Round->Towers) if (T) T->Destroy();
		Round->Towers.Reset();
		if (Round->Surfers) { Round->Surfers->Clear(); Round->Surfers->Destroy(); }
		if (Round->Effects) Round->Effects->Destroy();
		if (Round->WaterTank) Round->WaterTank->Destroy();
		Round->Surfers = nullptr; Round->Effects = nullptr; Round->WaterTank = nullptr;
		Round->Jets.Reset(); Round->Snow.Reset();
		Round = nullptr;
	}
	Towers.Reset(); Riders.Reset();
	Match = nullptr; Clock = 0; Turn = 0;
	if (bTook) { bTook = false; FSpeedSwitches::CrowdNear = WasNear; FViewCull::FxMaxDistM = WasFar; }
}

void ATideCrew::EndPlay(const EEndPlayReason::Type Reason)
{
	Clear();
	Super::EndPlay(Reason);
}

ATowerActor* ATideCrew::TowerOf(unsigned Id) const { const FTowerShown* T = Towers.Find(Id); return T ? T->Actor.Get() : nullptr; }

FSurfer* ATideCrew::SurferOf(FRiderShown& R) const { return Round->Surfers->Find(R.Id); }

// ---------------------------------------------------------------- towers

void ATideCrew::SetTowers()
{
	TSet<unsigned> Here;
	for (const Tide::Structure& S : Match->Towers) Here.Add(S.Id);
	for (auto It = Towers.CreateIterator(); It; ++It)
	{
		if (Here.Contains(It.Key())) continue;
		if (ATowerActor* T = It.Value().Actor.Get())
		{
			const int32 Index = T->Index;
			Round->Effects->ForgetTower(*T);
			Round->Effects->Foam(T->GetActorLocation() + FVector(0, 0, 300), 1.6f);
			Round->Towers.RemoveAt(Index);
			for (int32 i = Index; i < Round->Towers.Num(); ++i) Round->Towers[i]->Index = i;
			Round->Surfers->ForgetTower(Index);
			T->Destroy();
		}
		It.RemoveCurrent();
	}
	for (const Tide::Structure& S : Match->Towers)
	{
		if (S.Star >= 0 || S.Merge >= 0 || S.Type < 0 || S.Type >= Tide::Kinds) continue; // heroes and merged towers are next
		FTowerShown& Shown = Towers.FindOrAdd(S.Id);
		ATowerActor* T = Shown.Actor.Get();
		const FName Name(TideTowerNames[S.Type]);
		if (!T)
		{
			const FTowerInfo* Info = FGameData::Get().Tower(Name);
			if (!Info) continue;
			const FVector Where = At(S.Pos);
			const int32 Site = Round->Roads.AddSite(Where, TideFacing, 0.f);
			if (Site == INDEX_NONE) continue;
			T = GetWorld()->SpawnActor<ATowerActor>(Where, FRotator(0, TideFacing, 0));
			T->Build(Round, Name, &Round->Roads.Sites[Site], Round->Towers.Num());
			Round->Towers.Add(T);
			T->Squash = 0.f;
			Round->Effects->Foam(Where + FVector(0, 0, 60), 1.4f);
			Shown.Actor = T; Shown.Name = Name; Shown.A = Shown.B = 0;
		}
		if (S.A != Shown.A || S.B != Shown.B)
		{
			Shown.A = S.A; Shown.B = S.B;
			T->Tier[0] = S.A; T->Tier[1] = S.B;
			T->Stats = FGameData::Get().TowerStats(Name, S.A, S.B);
			T->CacheStats();
			T->ShowTiers(S.A, S.B);
			T->Squash = 0.f;
			Round->Effects->Confetti(T->GetActorLocation() + FVector(0, 0, 1500), 14);
		}
		// Its own numbers say what a shot looks like. How far and how often it shoots comes from the match.
		T->Reach = T->CachedRangeBase > 0.f ? S.Reach() * Unit / T->CachedRangeBase : 1.f;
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

void ATideCrew::Fight(float Dt)
{
	ACrowd& Crowd = *Round->Surfers;
	for (const Tide::Structure& S : Match->Towers)
	{
		FTowerShown* Shown = Towers.Find(S.Id);
		ATowerActor* T = Shown ? Shown->Actor.Get() : nullptr;
		if (!T) continue;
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
			New.Size *= U.Boss() ? BossSize : SurferSize;
			New.bWhole = true; // the match sends whoever jumps out of a coat
			R.Id = New.Id; R.Along = U.Along;
		}
		FSurfer* Its = SurferOf(R);
		if (!Its) continue;
		FSurfer& S = *Its;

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
		S.Pos = At(U.Pos) + FVector(0, 0, S.Lift + R.Hop);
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

// ---------------------------------------------------------------- every picture

void ATideCrew::Show(float Dt)
{
	if (!Match || !Round) return;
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
	Draw(Dt);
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
	}
	for (ATowerActor* T : Round->Towers) T->Animate(Dt, Dt <= 0.f, &View);
	FGlare::FlushSharedShorts(*Round);
	if (Round->TowerArt) Round->TowerArt->EndFrame();
	Round->WaterTank->Animate(Dt, *Round, &View);
	Round->Surfers->Draw(Dt);
	Round->DrawWater();
	Round->Effects->Draw();
}

void ATideCrew::Tuning(FTunePage& P)
{
	P.Number(TEXT("Surfers, times their real size"), TEXT("x"), "TideSurferSize", .1, 1, 5, 1, [] { return double(SurferSize); }, [](double V) { SurferSize = float(V); }).Starts(3);
	P.Number(TEXT("Bosses, times their real size"), TEXT("x"), "TideBossSize", .1, .5, 3, 1, [] { return double(BossSize); }, [](double V) { BossSize = float(V); }).Starts(1.7);
	P.Number(TEXT("Fine models from afar"), TEXT("%"), "TideFine", 10, 50, 400, 0, [] { return double(Fine); }, [](double V) { Fine = float(V); }).Starts(150);
	P.Switch(TEXT("Beaten surfers fly off"), "TideWipeouts", [] { return bWipeouts; }, [](bool b) { bWipeouts = b; }).Starts(1);
	P.Switch(TEXT("Towers shoot in 3D"), "TideShots", [] { return bTowerShots; }, [](bool b) { bTowerShots = b; }).Starts(1);
}
