// Endless laps after the win: every five minutes brings a new named lap with a lasting twist, bosses in pairs from lap two, a lap-only prize choice, a records board, and a trophy for the album.
#include "TripLaps.h"
#include "Arsenal.h"
#include "BossMoves.h"
#include "BuggyPawn.h"
#include "CalmScreen.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	TArray<TripLaps::FLapInfo> LapRows;
	TArray<TripLaps::FPrizeInfo> PrizeRows;
	bool bTablesLoaded = false;

	void LoadLapTables()
	{
		if (bTablesLoaded) return;
		LapRows.Reset();
		PrizeRows.Reset();
		TripTables::Read(TEXT("trip_laps.csv"), [](const FDataRow& Row)
		{
			const FString Kind = Row.Text("Kind");
			if (Kind == TEXT("Lap"))
			{
				TripLaps::FLapInfo L;
				L.Name = FName(*Row.Cells[0]);
				L.Number = Row.Int("Number");
				L.Title = Row.Text("DisplayName");
				L.Icon = Row.Text("Icon");
				L.Trophy = Row.Text("Trophy");
				L.Twist = Row.Name("Twist");
				L.What = Row.Text("What");
				LapRows.Add(MoveTemp(L));
			}
			else if (Kind == TEXT("Prize"))
			{
				TripLaps::FPrizeInfo P;
				P.Name = FName(*Row.Cells[0]);
				P.Title = Row.Text("DisplayName");
				P.Icon = Row.Text("Icon");
				P.Stat = Row.Name("Stat");
				P.Value = Row.Num("Value");
				P.Stat2 = Row.Name("Stat2");
				P.Value2 = Row.Num("Value2");
				P.What = Row.Text("What");
				PrizeRows.Add(MoveTemp(P));
			}
		});
		bTablesLoaded = LapRows.Num() > 0 || PrizeRows.Num() > 0;
	}

	bool HasLapFeature(const TCHAR* FeatName)
	{
		return FTripBook::Get().IsOpen("Feature", FName(FeatName));
	}

	FName CarBestKey(FName Car) { return FName(*(TEXT("LapBest.Car.") + Car.ToString())); }
	FName RouteBestKey(FName Route) { return FName(*(TEXT("LapBest.Route.") + Route.ToString())); }
	FName RouteDoneKey(FName Route) { return FName(*(TEXT("LapRoute.") + Route.ToString())); }
	FName TrophyCountKey(FName LapName) { return FName(*(TEXT("LapTrophy@") + LapName.ToString())); }

	int32 TrophyCountEarned()
	{
		int32 Count = 0;
		const FTripBook& Book = FTripBook::Get();
		for (const TripLaps::FLapInfo& L : TripLaps::AllLaps())
			Count += Book.Total(TrophyCountKey(L.Name)) > 0.f;
		return Count;
	}

	FString TwistLabel(FName TwistName)
	{
		for (const TripLaps::FLapInfo& L : TripLaps::AllLaps())
			if (L.Twist == TwistName) return L.Title;
		return TwistName.ToString();
	}

	int32 TestJumpLap = 0;
	int32 TestGivePrize = 0;
}

const TArray<TripLaps::FLapInfo>& TripLaps::AllLaps() { LoadLapTables(); return LapRows; }
const TArray<TripLaps::FPrizeInfo>& TripLaps::AllPrizes() { LoadLapTables(); return PrizeRows; }

const TripLaps::FLapInfo* TripLaps::FindLap(int32 Number)
{
	const TArray<FLapInfo>& All = AllLaps();
	if (All.IsEmpty() || Number <= 0) return nullptr;
	for (const FLapInfo& L : All) if (L.Number == Number) return &L;
	return &All.Last();
}

const TripLaps::FPrizeInfo* TripLaps::FindPrize(FName PrizeName)
{
	if (PrizeName.IsNone()) return nullptr;
	for (const FPrizeInfo& P : AllPrizes()) if (P.Name == PrizeName) return &P;
	return nullptr;
}

void TripLaps::Reload() { bTablesLoaded = false; LapRows.Reset(); PrizeRows.Reset(); }

int32 TripLaps::BestOverall() { return FMath::RoundToInt(FTripBook::Get().Note("LapBest.Overall")); }
int32 TripLaps::BestForCar(FName Car) { return FMath::RoundToInt(FTripBook::Get().Note(CarBestKey(Car))); }
int32 TripLaps::BestForRoute(FName Route) { return FMath::RoundToInt(FTripBook::Get().Note(RouteBestKey(Route))); }

FString TripLaps::IconOf(FName ItemName)
{
	if (const FPrizeInfo* P = FindPrize(ItemName)) return P->Icon;
	for (const FLapInfo& L : AllLaps()) if (L.Name == ItemName) return L.Icon;
	return FString(TEXT("trophy"));
}

bool TripLaps::Trophy(FName LapName, FString& OutTitle, FString& OutWhat)
{
	for (const FLapInfo& L : AllLaps())
	{
		if (L.Name != LapName) continue;
		OutTitle = L.Trophy;
		OutWhat = FString::Printf(TEXT("Won by finishing lap %d: %s"), L.Number, *L.Title);
		return true;
	}
	return false;
}

struct FTripLaps : FTripExtra
{
	virtual FName Name() const override { return "Laps"; }

	int32 CurrentLap = 0;
	int32 Completed = 0;
	int32 PrizesOwed = 0;
	int32 PairForBoss = 0;
	int32 PairBossCount = 0;
	int32 RamsWas = 0;
	int32 RamCredit = 0;
	int32 PreviousBest = 0;

	float StartAt = -1.f;
	float BannerLeft = 0.f;
	float SlowBurnFor = 0.f;
	float NextBurn = 0.f;
	float NextGust = 0.f;
	float GustWarn = 0.f;
	float GustSide = 1.f;
	float NextWave = 0.f;
	float WaveSide = 1.f;
	float NextElite = 0.f;
	float NextRing = 0.f;
	float NextClear = 0.f;
	float FreeBoostLeft = 0.f;
	float DriftHeld = 0.f;
	double SeenDangerBorn = 0.;

	bool bWasAir = false;
	bool bNewBest = false;

	TArray<FName> Twists;
	TArray<FName> Prizes;

	bool HasTwist(FName TwistName) const { return Twists.Contains(TwistName); }
	bool HasPrize(FName PrizeName) const { return Prizes.Contains(PrizeName); }

	static float LapLengthSeconds() { return FMath::Max(TripLaps::LapMinutes * 60.f, 15.f); }

	virtual void Start(ARoadTrip& Trip) override
	{
		*this = FTripLaps();
		PreviousBest = TripLaps::BestOverall();
		RamsWas = Trip.News.Rammed;
		SeenDangerBorn = Trip.Surfers ? Trip.Surfers->Clock() : 0.;
	}

	virtual void Leave() override
	{
		*this = FTripLaps();
	}

	void RecordLapBest(const ARoadTrip& Trip, int32 LapNum)
	{
		FTripBook& Book = FTripBook::Get();
		if (LapNum > TripLaps::BestOverall()) Book.SetNote("LapBest.Overall", float(LapNum));
		const FName CarKey = CarBestKey(Trip.Setup.Car);
		if (LapNum > FMath::RoundToInt(Book.Note(CarKey))) Book.SetNote(CarKey, float(LapNum));
		const FName RouteKey = RouteBestKey(Trip.Journey.Route.Name);
		if (LapNum > FMath::RoundToInt(Book.Note(RouteKey))) Book.SetNote(RouteKey, float(LapNum));
		bNewBest = LapNum > PreviousBest && LapNum >= TripLaps::BestOverall();
	}

	void CompleteLap(ARoadTrip& Trip, int32 DoneLap)
	{
		++Completed;
		Trip.Meta.Count("LapDone", 1.f);
		if (const TripLaps::FLapInfo* Info = TripLaps::FindLap(DoneLap); Info && Info->Number == DoneLap)
		{
			const FName Key = TrophyCountKey(Info->Name);
			const bool bFirst = FTripBook::Get().Total(Key) <= 0.f;
			Trip.Meta.Count(Key, 1.f);
			if (bFirst) Trip.Meta.Count("LapTrophies", 1.f);
		}
		const FName RKey = RouteDoneKey(Trip.Journey.Route.Name);
		if (FTripBook::Get().Note(RKey) <= 0.f)
		{
			FTripBook::Get().SetNote(RKey, 1.f);
			Trip.Meta.Count("LapRoutes", 1.f);
			FTripSave::Soon();
		}
		if (HasLapFeature(TEXT("LapSpare")))
		{
			Trip.HealCar(Trip.MaxHealth * .5f);
			const FVector2f Spot = Trip.Ahead(26.f, 0.f);
			Trip.Chests->DropGold(FVector(Spot.X, Spot.Y, Trip.FloorAt(Spot)));
		}
		if (HasLapFeature(TEXT("LapBounty")))
		{
			const float Purse = 50.f * float(DoneLap);
			Trip.Meta.Count("Money", Purse);
			Trip.Meta.Money.Burst(Trip, Trip.Buggy->GetActorLocation(), FMath::Min(12 + DoneLap * 2, 28), 10.f);
		}
	}

	void EnterLap(ARoadTrip& Trip, int32 NextLap, bool bSilent)
	{
		CurrentLap = NextLap;
		Trip.Meta.Best("BestLap", float(CurrentLap));
		RecordLapBest(Trip, CurrentLap);

		const TripLaps::FLapInfo* Info = TripLaps::FindLap(CurrentLap);
		if (Info && !Info->Twist.IsNone() && Info->Twist != "None") Twists.AddUnique(Info->Twist);

		if (CurrentLap == 1 && !bSilent)
		{
			if (HasLapFeature(TEXT("LapHeadStart")))
			{
				Trip.Meta.Special.Charge = 1.f;
				Trip.Buggy->AddBoost(1.f);
			}
			if (HasLapFeature(TEXT("LapTurbo")))
			{
				FreeBoostLeft = FMath::Max(FreeBoostLeft, 10.f);
				Trip.Buggy->AddBoost(1.f);
			}
		}

		if (!bSilent)
		{
			++PrizesOwed;
			BannerLeft = 7.5f;
			if (HasLapFeature(TEXT("LapVeto")))
			{
				++Trip.Meta.Rolls;
				++Trip.Meta.Throws;
			}
			const FString Title = Info ? (CurrentLap <= TripLaps::AllLaps().Num() ? Info->Title : FString::Printf(TEXT("%s +%d"), *Info->Title, CurrentLap - TripLaps::AllLaps().Num())) : FString::Printf(TEXT("Lap %d"), CurrentLap);
			const FString TwistLine = Info ? Info->What : FString(TEXT("The road hits harder than before"));
			Trip.Say(FString::Printf(TEXT("Lap %d: %s   /   %s"), CurrentLap, *Title, *TwistLine), true);
			Trip.Noise2D("RoundStart");
			const FVector CarAt = Trip.Buggy->GetActorLocation();
			Trip.Effects->Ring(CarAt, 1400.f, FLinearColor(1.f, .82f, .18f), .7f);
			Trip.Effects->Confetti(CarAt + FVector(0, 0, 180), 45);
		}
		Trip.Meta.Refresh(Trip);
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		if (!TripLaps::bEnabled) return;
		// Earned album trophy shelf bonus (only when opened by a challenge and trophies exist).
		if (TripSettings::bChallenges && HasLapFeature(TEXT("LapSouvenir")))
		{
			if (const int32 Earned = TrophyCountEarned(); Earned > 0) Put("BossDamage", .02f * float(Earned));
		}
		if (CurrentLap <= 0) return;

		// Active lap-only prizes.
		for (const FName PName : Prizes)
		{
			const TripLaps::FPrizeInfo* P = TripLaps::FindPrize(PName);
			if (!P) continue;
			Put(P->Stat, P->Value);
			Put(P->Stat2, P->Value2);
			if (PName == "AllGasNoFenders") Put("MaxHealth", -.20f);
			else if (PName == "RoadHog") Put("PickupRadius", 10.f);
		}

		// Lasting lap twists (never increases crowd size).
		if (HasTwist("ThinRepairs")) Put("Repairs", -.33f);
		if (HasTwist("NoBreather")) { Put("Repairs", -.25f); Put("DamageTaken", .35f * TripLaps::LapBite); }
		if (CurrentLap >= 2 && TripLaps::LapBite > 0.f)
		{
			const float Over = float(CurrentLap - 1);
			Put("FoeHealth", (.16f * Over + .03f * Over * Over) * TripLaps::LapBite);
			if (CurrentLap >= 7) Put("DamageTaken", .12f * float(CurrentLap - 6) * TripLaps::LapBite);
		}
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		if (!TripLaps::bEnabled || CurrentLap <= 0) return;
		Trip.Meta.Count("LapBosses", 1.f);
		const FVector CarAt = Trip.Buggy->GetActorLocation();
		if (HasPrize("NitroOverdrive"))
		{
			FreeBoostLeft = FMath::Max(FreeBoostLeft, 6.f);
			Trip.Buggy->AddBoost(1.f);
		}
		if (HasPrize("BossBuster"))
		{
			Trip.HealCar(Trip.MaxHealth * .15f);
			for (int32 i = 0; i < 20; ++i)
			{
				const float Ang = float(i) * UE_TWO_PI / 20.f;
				const FVector2f Spot(float(CarAt.X) + FMath::Cos(Ang) * 700.f, float(CarAt.Y) + FMath::Sin(Ang) * 700.f);
				const FVector At(Spot.X, Spot.Y, Trip.FloorAt(Spot) + 40.f);
				Trip.Drops.Add({ At, 8.f, 0.f, -1.f, At });
			}
		}
		if (HasTwist("TwinBoss") && HasLapFeature(TEXT("LapTwinBounty")))
		{
			++PairBossCount;
			if (PairBossCount % 2 == 0)
			{
				const FVector2f Spot = Trip.Ahead(24.f, 0.f);
				Trip.Chests->DropGold(FVector(Spot.X, Spot.Y, Trip.FloorAt(Spot)));
				Trip.Buggy->AddBoost(1.f);
			}
		}
	}

	void BlastCrowd(ARoadTrip& Trip, float RadiusCm, float DamageMul, bool bPullStars)
	{
		const FVector CarAt = Trip.Buggy->GetActorLocation();
		const FVector2f FlatAt(float(CarAt.X), float(CarAt.Y));
		const float HitDmg = FMath::Max(Trip.CarInfo.RamDamage * DamageMul, 40.f * Trip.ToughNow());
		for (FSurfer* O : Trip.Surfers->Gather(FlatAt, RadiusCm))
		{
			if (O->bDead || O->Info->bBoss) continue;
			const FVector2f Out = (O->Flat() - FlatAt).GetSafeNormal() * 950.f;
			O->Kick = FVector(Out.X, Out.Y, 680.);
			Trip.Surfers->Hurt(*O, HitDmg, { INDEX_NONE, "LapPrize" });
			O->Kick = FVector::ZeroVector;
		}
		Trip.Effects->Ring(CarAt + FVector(0, 0, 25), RadiusCm, FLinearColor(.25f, .85f, 1.f), .45f);
		Trip.Noise2D("PersonalWave");
		if (bPullStars)
		{
			for (FXpDrop& D : Trip.Drops) if (D.Fly < 0.f) D.Fly = 0.f;
		}
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (!TripLaps::bEnabled) return;
		if (!Trip.bWonTrip || Trip.bAtFinish) return;

		const float Time = Trip.News.RoundSeconds;
		const float LapLen = LapLengthSeconds();

		if (CurrentLap == 0)
		{
			StartAt = Trip.Foes.WonAt >= 0.f ? Trip.Foes.WonAt : Time;
			EnterLap(Trip, 1, false);
		}
		else
		{
			const int32 Target = 1 + FMath::Max(0, FMath::FloorToInt((Time - StartAt) / LapLen));
			while (Target > CurrentLap)
			{
				CompleteLap(Trip, CurrentLap);
				EnterLap(Trip, CurrentLap + 1, false);
			}
		}

		if (BannerLeft > 0.f) BannerLeft = FMath::Max(0.f, BannerLeft - Dt);

		const FBuggyState& Car = Trip.Buggy->GetState();
		const float RateMult = HasTwist("FinalStorm") ? 2.f : 1.f;
		// Shorter warnings (QuickWarn) come to all of them at one place below.
		const float LapPressure = 1.f + .24f * float(FMath::Max(CurrentLap - 1, 0)) * TripLaps::LapBite;

		// ---- Active lap-only prizes
		if (FreeBoostLeft > 0.f)
		{
			FreeBoostLeft = FMath::Max(0.f, FreeBoostLeft - Dt);
			Trip.Buggy->AddBoost(Dt * 2.5f);
		}
		if (HasPrize("IronBumper") && Trip.News.Rammed > RamsWas)
		{
			RamCredit += Trip.News.Rammed - RamsWas;
			while (RamCredit >= 12)
			{
				RamCredit -= 12;
				Trip.HealCar(Trip.MaxHealth * .02f);
			}
		}
		RamsWas = Trip.News.Rammed;

		if (HasPrize("ShockwaveTires"))
		{
			const bool bAirNow = Car.GroundedWheels == 0;
			if (bWasAir && !bAirNow) BlastCrowd(Trip, 1100.f, 2.f, false);
			bWasAir = bAirNow;
			if (Car.bDrifting) DriftHeld += Dt;
			else
			{
				if (DriftHeld >= 1.2f) BlastCrowd(Trip, 1100.f, 2.2f, false);
				DriftHeld = 0.f;
			}
		}
		else
		{
			bWasAir = Car.GroundedWheels == 0;
			DriftHeld = 0.f;
		}

		if (HasPrize("ClearTheRoad"))
		{
			if (NextClear <= 0.f) NextClear = Time + 18.f;
			if (Time >= NextClear)
			{
				NextClear = Time + 18.f;
				BlastCrowd(Trip, 1500.f, 2.5f, true);
			}
		}

		// ---- Lasting lap twists
		// Lap 1 (HotTail): stay above 40 km/h or the ground beneath you burns.
		if (HasTwist("HotTail"))
		{
			const float Kmh = float(Car.Velocity.Size2D()) * .036f;
			if (Kmh < 40.f && Trip.Moment.HoldLeft <= 0.f && Car.GroundedWheels > 0) SlowBurnFor += Dt;
			else SlowBurnFor = 0.f;
			if (SlowBurnFor > 2.5f && Time >= NextBurn)
			{
				NextBurn = Time + 1.6f / RateMult;
				const FVector CarAt = Trip.Buggy->GetActorLocation();
				Trip.Foes.Mark(Trip, FTripDanger::EKind::Circle, FVector2f(float(CarAt.X), float(CarAt.Y)), 380.f, 1.05f, 11.f * LapPressure, "HotTail", 0);
			}
		}

		// Lap 2 (TwinBoss): bosses arrive in pairs from lap 2 onward.
		if (HasTwist("TwinBoss") && Trip.BossId && PairForBoss != Trip.BossId)
		{
			PairForBoss = Trip.BossId;
			if (Trip.Foes.BossesAlive() < 2) Trip.Foes.SendBoss(Trip, 72.f);
		}

		// Lap 3 (QuickWarn): newly spawned ground warnings fill 20% faster and hit slightly wider.
		if (HasTwist("QuickWarn"))
		{
			double MaxSeen = SeenDangerBorn;
			for (FTripDanger& D : Trip.Foes.Dangers)
			{
				if (D.Born <= SeenDangerBorn || D.bToy) continue;
				MaxSeen = FMath::Max(MaxSeen, D.Born);
				const double Span = D.Lands - D.Born;
				const double Tail = D.Ends - D.Lands;
				if (Span > .25)
				{
					D.Lands = D.Born + Span * .8;
					D.Ends = D.Lands + Tail;
					D.Radius *= 1.12f;
				}
			}
			SeenDangerBorn = MaxSeen;
		}
		else if (Trip.Surfers)
		{
			SeenDangerBorn = Trip.Surfers->Clock();
		}

		// Lap 4 (Gusts): telegraphed sideways beach gusts shove the car.
		if (HasTwist("Gusts"))
		{
			if (NextGust <= 0.f) NextGust = Time + 6.5f / RateMult;
			if (GustWarn > 0.f)
			{
				GustWarn -= Dt;
				const FVector CarAt = Trip.Buggy->GetActorLocation();
				const FVector Right = Trip.Buggy->GetActorRightVector() * GustSide;
				if (FMath::Fmod(GustWarn * 10.f, 1.f) < .35f) Trip.Effects->Puff(CarAt - Right * 450. + FVector(0, 0, 90), 180.f, FLinearColor(.88f, .96f, 1.f), .35f);
				if (GustWarn <= 0.f && Car.GroundedWheels > 0)
				{
					const FVector Vel = Car.Velocity;
					Trip.Buggy->Toss(FVector(Vel.X + Right.X * 520., Vel.Y + Right.Y * 520., Vel.Z + 40.));
					Trip.Buggy->Shake(.25f);
				}
			}
			else if (Time >= NextGust)
			{
				NextGust = Time + 7.5f / RateMult;
				GustWarn = .95f;
				GustSide = -GustSide;
			}
		}

		// Lap 6 (WaveWall): alternating tall waves sweep across your path.
		if (HasTwist("WaveWall"))
		{
			if (NextWave <= 0.f) NextWave = Time + 9.f / RateMult;
			if (Time >= NextWave)
			{
				NextWave = Time + 12.f / RateMult;
				WaveSide = -WaveSide;
				const FVector Fwd = Trip.Buggy->GetActorForwardVector();
				const FVector2f Across = FVector2f(-float(Fwd.Y) * WaveSide, float(Fwd.X) * WaveSide).GetSafeNormal();
				const FVector2f TargetSpot = Trip.Foes.Soon(Trip, 2.f);
				const FVector2f Origin = TargetSpot - Across * 4400.f;
				FBossWave Wave;
				Wave.Boss = "RedTide";
				Wave.At = Origin;
				Wave.Way = Across;
				Wave.Speed = 21.f;
				Wave.Reach = 95.f;
				Wave.Width = 24.f;
				Wave.Pos = FVector(Origin.X, Origin.Y, Trip.FloorAt(Origin));
				Wave.CarDamage = 11.f * TripSettings::Danger * (.72f + .078f * Trip.Heat()) * Trip.Foes.LateHits(Trip) * LapPressure;
				Trip.Surfers->SendWave(Wave);
				Trip.Foes.Lane(Trip, Origin, Across, 9500.f, 1200.f, 1.4f, "RedTide", 0);
			}
		}

		// Lap 7 (EliteSurge): elites join without ever exceeding today's crowd limit.
		if (HasTwist("EliteSurge"))
		{
			if (NextElite <= 0.f) NextElite = Time + 11.f / RateMult;
			if (Time >= NextElite)
			{
				NextElite = Time + 14.f / RateMult;
				if (TripSettings::bElites && Trip.Surfers->Alive() < TripSettings::Limit - 20) Trip.Foes.SendElite(Trip);
			}
		}

		// Lap 8 (MeteorRing): rings of falling beach balls with one escape gap.
		if (HasTwist("MeteorRing"))
		{
			if (NextRing <= 0.f) NextRing = Time + 7.f / RateMult;
			if (Time >= NextRing)
			{
				NextRing = Time + 9.5f / RateMult;
				const float Flight = 1.35f;
				const FVector2f Mid = Trip.Foes.Soon(Trip, Flight);
				const int32 GapSlot = Trip.Dice.RandHelper(7);
				const float BaseAng = Trip.Dice.FRand() * UE_TWO_PI;
				for (int32 i = 0; i < 7; ++i)
				{
					if (i == GapSlot) continue;
					const float Ang = BaseAng + float(i) * UE_TWO_PI / 7.f;
					const FVector2f Spot = Mid + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * 880.f;
					Trip.Foes.Throw(Trip, FVector(Spot.X, Spot.Y, Trip.FloorAt(Spot) + 2800.f), Spot, Flight / FMath::Max(TripSettings::Warning, .1f), 390.f, 11.f * LapPressure, "Sunstroke", 0);
				}
			}
		}

		// Lap 9 (NoBreather): bosses come back sooner.
		if (HasTwist("NoBreather") && !Trip.BossId && Trip.Moment.HoldLeft <= 0.f && Time - Trip.LastBoss >= 42.f)
		{
			Trip.SkipToBoss();
		}
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		if (CurrentLap <= 0) return;
		Out.SetNumberField(TEXT("lap"), CurrentLap);
		Out.SetNumberField(TEXT("completed"), Completed);
		Out.SetNumberField(TEXT("owed"), PrizesOwed);
		Out.SetNumberField(TEXT("startAt"), StartAt);
		Out.SetNumberField(TEXT("pairFor"), PairForBoss);
		Out.SetNumberField(TEXT("pairCount"), PairBossCount);
		Out.SetNumberField(TEXT("freeBoost"), FreeBoostLeft);
		Out.SetNumberField(TEXT("prevBest"), PreviousBest);
		TArray<TSharedPtr<FJsonValue>> TwistArr, PrizeArr;
		for (const FName T : Twists) TwistArr.Add(MakeShared<FJsonValueString>(T.ToString()));
		for (const FName P : Prizes) PrizeArr.Add(MakeShared<FJsonValueString>(P.ToString()));
		Out.SetArrayField(TEXT("twists"), TwistArr);
		Out.SetArrayField(TEXT("prizes"), PrizeArr);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		*this = FTripLaps();
		PreviousBest = TripLaps::BestOverall();
		RamsWas = Trip.News.Rammed;
		SeenDangerBorn = Trip.Surfers ? Trip.Surfers->Clock() : 0.;
		int32 SavedLap = 0;
		if (!From.TryGetNumberField(TEXT("lap"), SavedLap) || SavedLap <= 0) return;
		CurrentLap = SavedLap;
		double V = 0.;
		if (From.TryGetNumberField(TEXT("completed"), V)) Completed = int32(V);
		if (From.TryGetNumberField(TEXT("owed"), V)) PrizesOwed = int32(V);
		if (From.TryGetNumberField(TEXT("startAt"), V)) StartAt = float(V);
		if (From.TryGetNumberField(TEXT("pairFor"), V)) PairForBoss = 0; // the bosses have other numbers now, and who came back is counted
		if (From.TryGetNumberField(TEXT("pairCount"), V)) PairBossCount = int32(V);
		if (From.TryGetNumberField(TEXT("freeBoost"), V)) FreeBoostLeft = float(V);
		if (From.TryGetNumberField(TEXT("prevBest"), V)) PreviousBest = int32(V);
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		FString S;
		if (From.TryGetArrayField(TEXT("twists"), Arr)) for (const auto& E : *Arr) if (E.IsValid() && E->TryGetString(S) && !S.IsEmpty()) Twists.AddUnique(FName(*S));
		if (From.TryGetArrayField(TEXT("prizes"), Arr)) for (const auto& E : *Arr) if (E.IsValid() && E->TryGetString(S) && !S.IsEmpty()) Prizes.AddUnique(FName(*S));
		bNewBest = CurrentLap > PreviousBest;
	}

	struct FBoardEntry
	{
		FString Label;
		int32 Lap = 0;
		bool bCurrent = false;
	};

	TArray<FBoardEntry> BuildRecords(const ARoadTrip& Trip) const
	{
		TArray<FBoardEntry> Out;
		const FTripBook& Book = FTripBook::Get();
		for (const FTripChoice& C : Book.Cars())
		{
			const int32 Best = FMath::RoundToInt(Book.Note(CarBestKey(C.Name)));
			if (Best > 0) Out.Add({ C.Title, Best, C.Name == Trip.Setup.Car });
		}
		Out.Sort([](const FBoardEntry& A, const FBoardEntry& B) { return A.Lap != B.Lap ? A.Lap > B.Lap : A.bCurrent && !B.bCurrent; });
		if (Out.Num() > 4) Out.SetNum(4);
		return Out;
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (!TripLaps::bEnabled || !TripLaps::bShowBoard || CurrentLap <= 0 || !Trip.bWonTrip) return;

		const TripLaps::FLapInfo* Info = TripLaps::FindLap(CurrentLap);
		const FString LapTitle = Info ? Info->Title : FString::Printf(TEXT("Lap %d"), CurrentLap);
		const float LapLen = LapLengthSeconds();
		const float Left = TripLaps::SecondsLeft(Trip);
		const float Share = FMath::Clamp(1.f - Left / LapLen, 0.f, 1.f);

		// Top right compact lap plate, clear of clock (top left) and weapons (bottom right).
		const FVector2f At(W - 356.f, TripExtras::PlaceRight(88.f));
		const FVector2f Size(326.f, 88.f);
		P.Plate(CurrentLap >= 6 ? EPlate::Red : EPlate::Teal, At, Size);
		P.Text(FString::Printf(TEXT("LAP %d"), CurrentLap), At + FVector2f(20.f, 10.f), EFont::Sign, 30.f, Mustard);
		P.Text(Watch(Left), At + FVector2f(Size.X - 20.f, 10.f), EFont::Black, 30.f, Cream, EAlign::Right);
		const FString Sub = FString::Printf(TEXT("%s   %d %s"), *LapTitle, Twists.Num(), Twists.Num() == 1 ? TEXT("twist") : TEXT("twists"));
		P.Text(Sub, At + FVector2f(20.f, 48.f), EFont::ExtraBold, Fit(Sub, EFont::ExtraBold, 21.f, Size.X - 40.f), Cream);
		P.Fill(At + FVector2f(16.f, 76.f), { Size.X - 32.f, 5.f }, Hex(0x0B1620), 2.5f);
		P.Fill(At + FVector2f(16.f, 76.f), { (Size.X - 32.f) * Share, 5.f }, Mustard, 2.5f);

		// Expand to show the lap board for the first seconds of a new lap or while peeking all signs.
		const bool bShowFull = BannerLeft > 0.f || !FCalmScreen::IsOn();
		if (!bShowFull) return;

		const TArray<FBoardEntry> Entries = BuildRecords(Trip);
		const float BoardW = 360.f;
		const float BoardH = 112.f + float(FMath::Max(Entries.Num(), 1)) * 30.f;
		const FVector2f BAt(W - 30.f - BoardW, TripExtras::PlaceRight(BoardH));
		P.Plate(EPlate::Navy, BAt, { BoardW, BoardH });
		P.Text(bNewBest ? TEXT("LAP BOARD  NEW BEST!") : TEXT("LAP BOARD"), BAt + FVector2f(20.f, 12.f), EFont::Sign, Fit(bNewBest ? TEXT("LAP BOARD  NEW BEST!") : TEXT("LAP BOARD"), EFont::Sign, 24.f, BoardW - 40.f), Mustard);
		if (Info) P.Text(Info->What, BAt + FVector2f(20.f, 44.f), EFont::Bold, Fit(Info->What, EFont::Bold, 19.f, BoardW - 40.f), Cream);
		float RowY = BAt.Y + 76.f;
		if (Entries.IsEmpty())
		{
			P.Text(TEXT("You are setting the first mark"), { BAt.X + 20.f, RowY }, EFont::Bold, 20.f, Foam);
		}
		else
		{
			for (int32 i = 0; i < Entries.Num(); ++i)
			{
				const FBoardEntry& E = Entries[i];
				const FLinearColor Col = E.bCurrent ? Mustard : Cream;
				P.Text(FString::Printf(TEXT("%d. %s"), i + 1, *E.Label), { BAt.X + 20.f, RowY }, EFont::ExtraBold, Fit(E.Label, EFont::ExtraBold, 20.f, BoardW - 120.f), Col);
				P.Text(FString::Printf(TEXT("Lap %d"), E.Lap), { BAt.X + BoardW - 20.f, RowY }, EFont::Black, 20.f, Col, EAlign::Right);
				RowY += 30.f;
			}
		}
	}

	void PaintLapPrizeBoard(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) const
	{
		using namespace TripSigns;
		if (CurrentLap <= 0) return;

		const TripLaps::FLapInfo* Info = TripLaps::FindLap(CurrentLap);
		const FString LapTitle = Info ? Info->Title : FString::Printf(TEXT("Lap %d"), CurrentLap);
		const FString TwistWhat = Info ? Info->What : FString(TEXT("The road hits harder than before"));
		const float RoomW = FMath::Clamp(W - 690.f, 720.f, 1210.f);
		const float Gap = 20.f;
		const float LeftW = RoomW * .52f - Gap * .5f;
		const float RightW = RoomW - LeftW - Gap;
		const float Tall = 192.f;
		const FVector2f LeftAt(30.f, H - 28.f - Tall);
		const FVector2f RightAt(LeftAt.X + LeftW + Gap, LeftAt.Y);

		// Left plate: new lap name, lasting twist, and list of active twists.
		P.Plate(EPlate::Navy, LeftAt, { LeftW, Tall });
		const FString Head = FString::Printf(TEXT("LAP %d: %s"), CurrentLap, *LapTitle.ToUpper());
		P.Text(Head, LeftAt + FVector2f(24.f, 14.f), EFont::Sign, Fit(Head, EFont::Sign, 30.f, LeftW - 48.f), Mustard);
		Block(P, TwistWhat, LeftAt + FVector2f(24.f, 54.f), { LeftW - 48.f, 66.f }, EFont::Bold, 24.f, Cream, EAlign::Left);
		FString Active;
		for (int32 i = 0; i < Twists.Num(); ++i)
		{
			if (i) Active += TEXT(", ");
			Active += TwistLabel(Twists[i]);
		}
		const FString TwistLine = FString::Printf(TEXT("Active twists (%d): %s"), Twists.Num(), *Active);
		P.Text(TwistLine, LeftAt + FVector2f(24.f, Tall - 42.f), EFont::ExtraBold, Fit(TwistLine, EFont::ExtraBold, 20.f, LeftW - 48.f), Foam);

		// Right plate: own records board showing how far cars and routes got.
		P.Plate(bNewBest ? EPlate::Teal : EPlate::Navy, RightAt, { RightW, Tall });
		const FString BoardTitle = bNewBest ? TEXT("YOUR LAP RECORDS  NEW BEST!") : TEXT("HOW FAR OTHERS GOT");
		P.Text(BoardTitle, RightAt + FVector2f(24.f, 14.f), EFont::Sign, Fit(BoardTitle, EFont::Sign, 28.f, RightW - 48.f), Mustard);
		const TArray<FBoardEntry> Entries = BuildRecords(Trip);
		const int32 RouteBest = TripLaps::BestForRoute(Trip.Journey.Route.Name);
		const FString RouteLine = FString::Printf(TEXT("This route (%s): best lap %d"), *Trip.Journey.Route.Title, FMath::Max(RouteBest, CurrentLap));
		P.Text(RouteLine, RightAt + FVector2f(24.f, 50.f), EFont::Bold, Fit(RouteLine, EFont::Bold, 20.f, RightW - 48.f), Foam);

		const float RowTop = RightAt.Y + 82.f;
		const int32 ShowCount = FMath::Min(Entries.Num(), 3);
		for (int32 i = 0; i < ShowCount; ++i)
		{
			const FBoardEntry& E = Entries[i];
			const FLinearColor Col = E.bCurrent ? Mustard : Cream;
			const float Y = RowTop + float(i) * 32.f;
			P.Text(FString::Printf(TEXT("%d. %s"), i + 1, *E.Label), { RightAt.X + 24.f, Y }, EFont::ExtraBold, Fit(E.Label, EFont::ExtraBold, 22.f, RightW - 140.f), Col);
			P.Text(FString::Printf(TEXT("Lap %d"), E.Lap), { RightAt.X + RightW - 24.f, Y }, EFont::Black, 22.f, Col, EAlign::Right);
		}
		if (ShowCount == 0)
		{
			P.Text(FString::Printf(TEXT("1. %s (now)"), *FTripBook::TitleOf("Car", Trip.Setup.Car)), { RightAt.X + 24.f, RowTop }, EFont::ExtraBold, 22.f, Mustard);
			P.Text(FString::Printf(TEXT("Lap %d"), CurrentLap), { RightAt.X + RightW - 24.f, RowTop }, EFont::Black, 22.f, Mustard, EAlign::Right);
		}
	}

	void DealLapPrizes(ARoadTrip& Trip, TArray<FTripCard>& Deck)
	{
		Deck.Reset();
		TArray<const TripLaps::FPrizeInfo*> Pool;
		for (const TripLaps::FPrizeInfo& P : TripLaps::AllPrizes())
		{
			if (!HasPrize(P.Name)) Pool.Add(&P);
		}
		// If every unique lap prize was already taken, allow repeatable tactical picks.
		if (Pool.Num() < 3)
		{
			for (const TripLaps::FPrizeInfo& P : TripLaps::AllPrizes())
				if ((P.Name == "EmergencyPatch" || P.Name == "GoldenTouch") && !Pool.Contains(&P)) Pool.Add(&P);
		}
		const int32 Want = HasLapFeature(TEXT("LapChoice4")) ? 4 : 3;
		while (Deck.Num() < Want && Pool.Num() > 0)
		{
			const int32 PickIdx = Trip.Meta.Dice.RandHelper(Pool.Num());
			const TripLaps::FPrizeInfo* Chosen = Pool[PickIdx];
			Pool.RemoveAtSwap(PickIdx);
			FTripCard Card;
			Card.Name = Chosen->Name;
			Card.Kind = ETripCard::Lap;
			Card.Title = Chosen->Title;
			Card.What = Chosen->What;
			Card.Detail = TEXT("Lap prize");
			Card.Rarity = 2;
			Card.Level = 1;
			Card.From = HasPrize(Chosen->Name) ? 1 : 0;
			Deck.Add(MoveTemp(Card));
		}
		// Owed until one is taken, so whoever leaves in front of the cards gets them again.
		if (Deck.IsEmpty()) PrizesOwed = FMath::Max(PrizesOwed - 1, 0);
	}

	void ApplyLapPrize(ARoadTrip& Trip, const FTripCard& Card)
	{
		const TripLaps::FPrizeInfo* P = TripLaps::FindPrize(Card.Name);
		if (!P) return;
		Prizes.AddUnique(P->Name);
		Trip.Meta.Count("LapPrizes", 1.f);
		if (P->Name == "EmergencyPatch")
		{
			Trip.Meta.Give(Trip, "SecondSpare", 1);
			Trip.HealCar(Trip.MaxHealth);
		}
		else if (P->Name == "GoldenTouch")
		{
			const TArray<FCarried> Guns = Trip.Weapons->Load.Weapons;
			for (const FCarried& G : Guns) Trip.Meta.GiveGold(Trip, G.Name);
		}
		else if (P->Name == "NitroOverdrive")
		{
			FreeBoostLeft = FMath::Max(FreeBoostLeft, 6.f);
			Trip.Buggy->AddBoost(1.f);
		}
		Trip.Meta.Refresh(Trip);
	}

	void JumpTo(ARoadTrip& Trip, int32 TargetLap)
	{
		TargetLap = FMath::Max(TargetLap, 1);
		if (!Trip.bWonTrip)
		{
			Trip.bWonTrip = true;
			Trip.bAtFinish = false;
		}
		if (CurrentLap == 0)
		{
			StartAt = Trip.Foes.WonAt >= 0.f ? Trip.Foes.WonAt : Trip.News.RoundSeconds;
			EnterLap(Trip, 1, false);
		}
		while (CurrentLap < TargetLap)
		{
			CompleteLap(Trip, CurrentLap);
			EnterLap(Trip, CurrentLap + 1, false);
		}
		const float LapLen = LapLengthSeconds();
		StartAt = Trip.News.RoundSeconds - float(CurrentLap - 1) * LapLen;
	}
};

namespace { FTripLaps& OnlyLaps() { static FTripLaps One; return One; } }
FTripExtra& TheTripLaps() { return OnlyLaps(); }

int32 TripLaps::LapNow() { return OnlyLaps().CurrentLap; }
int32 TripLaps::CompletedNow() { return OnlyLaps().Completed; }
TArray<FName> TripLaps::ActiveTwists() { return OnlyLaps().Twists; }
TArray<FName> TripLaps::TakenPrizes() { return OnlyLaps().Prizes; }
bool TripLaps::OwesPrize() { return bEnabled && OnlyLaps().PrizesOwed > 0; }

float TripLaps::SecondsLeft(const ARoadTrip& Trip)
{
	const FTripLaps& Mine = OnlyLaps();
	if (Mine.CurrentLap <= 0 || Mine.StartAt < 0.f) return 0.f;
	const float LapLen = FTripLaps::LapLengthSeconds();
	const float NextAt = Mine.StartAt + float(Mine.CurrentLap) * LapLen;
	return FMath::Max(0.f, NextAt - Trip.News.RoundSeconds);
}

void TripLaps::Deal(ARoadTrip& Trip, TArray<FTripCard>& Deck) { OnlyLaps().DealLapPrizes(Trip, Deck); }
void TripLaps::Paid() { int32& N = OnlyLaps().PrizesOwed; N = FMath::Max(N - 1, 0); }
void TripLaps::Take(ARoadTrip& Trip, const FTripCard& Card) { OnlyLaps().ApplyLapPrize(Trip, Card); }

FString TripLaps::Heading()
{
	const int32 N = OnlyLaps().CurrentLap;
	const FLapInfo* Info = FindLap(N);
	return Info ? FString::Printf(TEXT("Lap %d: %s"), N, *Info->Title) : FString::Printf(TEXT("Lap %d prize"), FMath::Max(N, 1));
}

void TripLaps::PaintBoard(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H)
{
	OnlyLaps().PaintLapPrizeBoard(P, Trip, W, H);
}

float TripLaps::HitScale(float LateMin)
{
	if (LateMin <= 0.f) return 1.f;
	// After some hours it would be more than a number can hold, and then a touch takes everything from every car.
	constexpr float Most = 1e20f;
	if (!bEnabled) return FMath::Min(FMath::Pow(1.15f, LateMin), Most);
	const float LapF = LateMin / FMath::Max(LapMinutes, .5f);
	const float LateF = FMath::Max(0.f, LapF - 3.f);
	return FMath::Min(FMath::Pow(1.f + .24f * LapBite, LapF) * FMath::Pow(1.f + .08f * LapBite, LateF * LateF * .35f), Most);
}

void TripLaps::JumpToLap(ARoadTrip& Trip, int32 TargetLap) { OnlyLaps().JumpTo(Trip, TargetLap); }

void TripLaps::OfferPrize(ARoadTrip& Trip)
{
	FTripLaps& Mine = OnlyLaps();
	if (Mine.CurrentLap == 0) JumpToLap(Trip, 1);
	else ++Mine.PrizesOwed;
}

// ---------------------------------------------------------------- F1

namespace
{
	FTunePageMaker LapsPage(TEXT("Survival laps"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };

		P.Switch(TEXT("Endless laps after the win"), "TripLapsOn", [] { return TripLaps::bEnabled; }, [](bool b) { TripLaps::bEnabled = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Minutes per lap"), TEXT("min"), "TripLapMinutes", .5, .5, 15, 1, [] { return TripLaps::LapMinutes; }, [](double V) { TripLaps::LapMinutes = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("How fast the crowd gets tougher after the win"), TEXT("a minute"), "TripLateHeat", .05, 0, 2, 2, [] { return TripLaps::LateHeat; }, [](double V) { TripLaps::LateHeat = float(V); }).Starts(.4).EveryCar();
		P.Number(TEXT("How hard laps escalate"), TEXT("x"), "TripLapBite", .1, 0, 4, 1, [] { return TripLaps::LapBite; }, [](double V) { TripLaps::LapBite = float(V); }).Starts(.6).EveryCar();
		P.Switch(TEXT("Show lap counter and records board"), "TripLapBoard", [] { return TripLaps::bShowBoard; }, [](bool b) { TripLaps::bShowBoard = b; }).Starts(1).EveryCar();

		P.Action(TEXT("Jump to the next lap now"), [Trip] { if (ARoadTrip* T = Trip()) TripLaps::JumpToLap(*T, TripLaps::LapNow() + 1); }, []
		{
			const int32 N = TripLaps::LapNow();
			return N > 0 ? FString::Printf(TEXT("Lap %d"), N) : FString(TEXT("Not in endless"));
		}).Live().When(OnTrip);

		P.Choice(TEXT("Jump straight to lap (Enter)"), NAME_None, []
		{
			TArray<FString> Out;
			for (const TripLaps::FLapInfo& L : TripLaps::AllLaps()) Out.Add(FString::Printf(TEXT("Lap %d: %s"), L.Number, *L.Title));
			return Out;
		}, [] { return TestJumpLap; }, [](int32 I) { TestJumpLap = I; })
			.OnEnter([Trip] { if (ARoadTrip* T = Trip()) TripLaps::JumpToLap(*T, TestJumpLap + 1); }).When(OnTrip);

		P.Action(TEXT("Offer a lap prize right now"), [Trip] { if (ARoadTrip* T = Trip()) TripLaps::OfferPrize(*T); }, []
		{
			return FString::Printf(TEXT("%d taken"), TripLaps::TakenPrizes().Num());
		}).Live().When(OnTrip);

		P.Choice(TEXT("Give a lap prize right now (Enter)"), NAME_None, []
		{
			TArray<FString> Out;
			for (const TripLaps::FPrizeInfo& Pr : TripLaps::AllPrizes()) Out.Add(Pr.Title);
			return Out;
		}, [] { return TestGivePrize; }, [](int32 I) { TestGivePrize = I; })
			.OnEnter([Trip]
			{
				const auto& All = TripLaps::AllPrizes();
				if (ARoadTrip* T = Trip(); T && All.IsValidIndex(TestGivePrize))
				{
					if (TripLaps::LapNow() == 0) TripLaps::JumpToLap(*T, 1);
					FTripCard Card; Card.Name = All[TestGivePrize].Name; Card.Kind = ETripCard::Lap;
					TripLaps::Take(*T, Card);
				}
			}).When(OnTrip);

		P.Action(TEXT("Reset lap records"), []
		{
			FTripBook& Book = FTripBook::Get();
			Book.SetNote("LapBest.Overall", 0.f);
			for (const FTripChoice& C : Book.Cars()) Book.SetNote(CarBestKey(C.Name), 0.f);
			for (const FTripChoice& R : Book.Routes()) { Book.SetNote(RouteBestKey(R.Name), 0.f); Book.SetNote(RouteDoneKey(R.Name), 0.f); }
		}, []
		{
			const int32 Best = TripLaps::BestOverall();
			return Best > 0 ? FString::Printf(TEXT("Best lap %d"), Best) : FString(TEXT("None yet"));
		}).Live();
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
