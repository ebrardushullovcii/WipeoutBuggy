#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "TripGround.h"
#include "TripLaps.h"
#include "TripSettings.h"
#include "TripVacation.h"
#include "TripSquads.h"
#include "TripTables.h"
#include "TripTest.h"

namespace
{
	FVector2f Heading(const ABuggyPawn& Car)
	{
		const FVector V = Car.GetState().Velocity;
		const FVector D = V.SizeSquared2D() > 250. * 250. ? V : Car.GetActorForwardVector();
		return FVector2f(D.X, D.Y).GetSafeNormal();
	}
}

FVector2f ARoadTrip::Ahead(float Metres, float Offset) const
{
	const FVector P = Buggy->GetActorLocation();
	const FVector2f F = Heading(*Buggy);
	return FVector2f(P.X, P.Y) + (F * Metres + FVector2f(-F.Y, F.X) * Offset) * 100.f;
}

FSurfer& ARoadTrip::Send(FName Enemy, const FVector2f& Where, float Tough)
{
	const FEnemyInfo& Info = FGameData::Get().Enemy(Enemy);
	if (!Info.bBoss && Info.Health > 20.f) Tough *= ToughNow();
	else if (Info.Name == "Surfer" || Info.Name == "SmallSurfer") Tough *= FMath::Max(1.f, ToughNow() * (Info.Name == "Surfer" ? 1.f : .4f) * FMath::Clamp(1.f + 2.8f * (Heat() - 1.f), 1.f, 18.f) * TripSettings::Thick); // somebody should be left to see and to drive through, however strong the car is
	if (!Info.bBoss) Tough *= FMath::Max(1.f + Meta.Sum("FoeHealth"), .1f);
	const float Hot = Heat();
	FSurfer& S = Surfers->Spawn(Enemy, 0, 0, 0, Tough, FMath::Max(1.f + Meta.Sum("FoeHits"), .1f) * TripSettings::Contact * Foes.LateHits(*this) * (.3f + .14f * FMath::Min(Hot, 5.f) + .018f * Hot * (Hot + 1.f)) * (Info.bBoss ? FMath::Min(.35f + .06f * BossCount, .55f) : 1.f)); // the first boss teaches, the later ones hurt
	S.Pos = S.Was = FVector(Where.X, Where.Y, FloorAt(Where));
	S.Yaw = S.WasYaw = (Buggy->GetActorLocation() - S.Pos).Rotation().Yaw;
	// They climb out of the ground, so nobody is simply there from one picture to the next.
	S.Mood = Info.bBoss ? ESurferMood::Chase : ESurferMood::GetUp;
	S.MoodTime = 0.f;
	S.Left = FVector::Dist2D(S.Pos, Buggy->GetActorLocation()) * .01f;
	// Whoever is dangerous is also big.
	static const TMap<FName, float> Sizes = { { "SurferNoodles", 1.1f }, { "SurferKitchen", 1.4f }, { "RubberSurfer", 1.15f }, { "CarHunter", 1.3f }, { "MelonDad", 1.5f }, { "TireRoller", 1.35f }, { "TowerBreaker", 1.55f }, { "KiteSurfer", 1.35f }, { "WorriedMum", 1.35f }, { "Beachcomber", 1.3f }, { "Hitchhiker", 1.2f }, { "Sneak", 1.2f }, { "Builder", 1.35f }, { "BalloonSeller", 1.3f }, { "Lullaby", 1.45f }, { "Twins", 1.25f } };
	if (const float* Big = Sizes.Find(Enemy)) S.Size *= 1.f + (*Big - 1.f) * TripSettings::DangerSize;
	Foes.Sent(*this, S);
	return S;
}

float ARoadTrip::ToughNow() const
{
	const float Minutes = Heat();
	// Upgrades multiply each other. From the fourth minute on the crowd has to do the same, or nobody reaches the car any more.
	return 1.f + 4.5f * TripSettings::Tough * Journey.ToughNow() * ((1.f + .2f * Minutes + .13f * Minutes * Minutes) * FMath::Min(FMath::Pow(1.32f, FMath::Max(0.f, Minutes - 3.5f)), 1e20f) - 1.f);
}

FVector ARoadTrip::RamThrow(const FVector2f& V, const FVector2f& Out) const
{
	if (!Buggy || !Buggy->GetState().bBoosting) return Super::RamThrow(V, Out);
	// Boost opens a lane: they fly to the sides, not on ahead where the car would only meet them again.
	const FVector2f Aim = V.GetSafeNormal(), Side(-Aim.Y, Aim.X);
	const FVector2f Throw = V * .3f + Side * (FVector2f::DotProduct(Side, Out) < 0.f ? -1050.f : 1050.f);
	return FVector(Throw.X, Throw.Y, 520.f);
}

float ARoadTrip::CarLasts() const { return TripSettings::Surrounded; }

float ARoadTrip::Heat() const
{
	const float Goal = FMath::Max(TripSettings::GoalSeconds, 60.f), X = News.RoundSeconds / Goal * 20.f;
	if (X <= 5.f) return .8f * X;
	return X <= 20.f ? 4.f + .57f * (X - 5.f) : 12.55f + TripLaps::LateHeat * (News.RoundSeconds - Goal) / 60.f;
}

float ARoadTrip::BossTime(int32 Turn) const
{
	const float First = TripSettings::BossPeriod, Goal = TripSettings::GoalSeconds;
	const int32 Steps = TripSettings::BossGoal - 1;
	return Steps > 0 && Goal > First ? First + Turn * (Goal - First) / Steps : First * (Turn + 1);
}

FName ARoadTrip::NextHunter()
{
	// The small ones never get tougher, so you feel how strong you've become. The others do, and the minute's theme says who comes.
	return Foes.Pick(*this);
}

void FTripFoes::ReadTables()
{
	const auto Pairs = [](const FString& Text, TArray<TPair<FName, float>>& Out)
	{
		TArray<FString> Parts;
		Text.ParseIntoArray(Parts, TEXT("|"));
		for (const FString& Part : Parts)
		{
			FString Who, Much;
			if (Part.TrimStartAndEnd().Split(TEXT(" "), &Who, &Much)) Out.Emplace(FName(*Who), FCString::Atof(*Much));
		}
	};
	TripTables::Read(TEXT("trip_minutes.csv"), [&](const FDataRow& R)
	{
		FTripMinute& M = Minutes.AddDefaulted_GetRef();
		M.Name = R.Name("Name"); M.Title = R.Text("Title"); M.Land = R.Name("Land"); M.From = R.Int("From"); M.To = R.Int("To");
		M.Crowd = R.Num("Crowd"); M.Rate = R.Num("Rate");
		Pairs(R.Text("Mix"), M.Mix); Pairs(R.Text("Events"), M.Events);
	});
	TripTables::Read(TEXT("trip_bosses.csv"), [&](const FDataRow& R)
	{
		FTripBossInfo& B = Bosses.AddDefaulted_GetRef();
		B.Name = R.Name("Name"); B.Land = R.Name("Land"); B.From = R.Int("From"); B.Health = R.Num("Health"); B.Pace = R.Num("Pace"); B.Size = FMath::Max(R.Num("Size"), .1f); B.Lasts = FMath::Max(R.Num("Lasts"), .1f); B.Line = R.Text("Line");
		TArray<FString> Parts;
		R.Text("Moves").ParseIntoArray(Parts, TEXT("/"));
		for (const FString& Act : Parts)
		{
			TArray<FString> Each;
			Act.ParseIntoArray(Each, TEXT("|"));
			TArray<FName>& Moves = B.Acts.AddDefaulted_GetRef();
			for (const FString& Part : Each) Moves.Add(FName(*Part));
		}
	});
}

float FTripFoes::PaceOf(const FSurfer& S, double Clock) const
{
	const float EliteDrum = Clock < DrumUntil && FVector2f::DistSquared(S.Flat(), Drum) < 1500.f * 1500.f ? 1.45f : 1.f;
	return FMath::Max(EliteDrum, TripSquads::PaceOf(S, Clock));
}

int32 FTripFoes::Most(FName Who, int32 Minute)
{
	if (Who == "CarHunter") return FMath::Min(3 + 3 * Minute, 27);
	if (Who == "MelonDad" || Who == "WorriedMum") return 2 + Minute / 4;
	if (Who == "TireRoller" || Who == "TowerBreaker" || Who == "KiteSurfer") return 3 + Minute / 3;
	if (Who == "Builder" || Who == "BalloonSeller" || Who == "Lullaby") return 1 + Minute / 6;
	if (Who == "Twins") return 2 + 2 * (Minute / 4);
	if (Who == "Hitchhiker" || Who == "CrowdCarrier") return 4;
	return Who == "Sneak" ? 16 : 100000;
}

FName FTripFoes::Pick(ARoadTrip& Trip) const
{
	const FName Who = PickAny(Trip);
	if (Who != "Surfer" || !Minute() || Minute()->Land == "Any") return Who;
	// A land can come early or late. Late in the trip its plain surfers wear something over their shirts.
	const float Now = Trip.Heat(), Roll = Trip.Dice.FRand();
	return Roll < FMath::Clamp((Now - 9.f) * .03f, 0.f, .1f) ? FName("SurferKitchen") : Roll < FMath::Clamp((Now - 2.5f) * .06f, 0.f, .45f) ? FName("SurferNoodles") : Who;
}

FName FTripFoes::PickAny(ARoadTrip& Trip) const
{
	const FTripMinute* M = TripSettings::bThemes ? Minute() : nullptr;
	if (!M || M->Mix.IsEmpty()) return Trip.Dice.FRand() < .3f ? "SmallSurfer" : "Surfer";
	// The weights count people. A big group is picked less often than somebody alone, so the mix stays what the table says.
	const auto Weight = [&](const TPair<FName, float>& Each) { return Each.Value / GroupSize(Trip, InGroups(Each.Key) ? Each.Key : NAME_None); };
	float All = 0.f;
	for (const auto& Each : M->Mix) All += Weight(Each);
	float Roll = Trip.Dice.FRand() * All;
	for (const auto& Each : M->Mix) if ((Roll -= Weight(Each)) <= 0.f)
	{
		// A handful of those with a job is a puzzle. Twenty are only noise, however many are allowed in at once.
		const int32* Here = Working.Find(Each.Key);
		return Here && *Here >= Most(Each.Key, int32(Trip.Heat())) ? M->Mix[0].Key == Each.Key ? FName("Surfer") : M->Mix[0].Key : Each.Key;
	}
	return M->Mix[0].Key;
}

void FTripFoes::SetTheme(ARoadTrip& Trip, int32 Index)
{
	if (!Minutes.IsValidIndex(Index)) return;
	Theme = Index;
	Played.Add(Index);
	Queue.Reset();
	const float Begins = FMath::FloorToFloat(Trip.News.RoundSeconds / 60.f) * 60.f;
	for (const auto& E : Minutes[Index].Events) if (Begins + E.Value >= Trip.News.RoundSeconds) Queue.Emplace(Begins + E.Value, E.Key);
	if (Trip.News.RoundSeconds > 1.f) { Trip.Say(Minutes[Index].Title); if (!Trip.BossId) Trip.Noise2D("trip_minute"); }
}

TConstArrayView<FName> FTripFoes::Events()
{
	static const FName All[] = { "Row", "Wall", "Packs", "Stampede", "Link", "Ring", "Rollers", "Bulls", "Dads", "Kites", "Hitchers", "Boxes", "Castles", "Balloons", "Lullaby", "Twins", "Comber", "Flood", "Elite", "Thief", "BigWaves", "OpenGates", "Rockfall", "Broadside", "Popcorn", "Landing", "Avalanche", "Meteors",
		"ShieldWall", "DrumLine", "MapDivers", "TugOfWar", "HelmetBus", "BowlingAlley", "BullRing", "AnchorTrap", "BoxAmbush", "PinballPack", "PincerFlock", "BeachBully" };

	return All;
}

bool FTripFoes::Event(ARoadTrip& Trip, FName What)
{
	const int32 Now = int32(Trip.Heat());
	const auto Room = [&Trip] { return Trip.Surfers->Alive() < TripSettings::Limit + 60; };
	const auto Dozen = [&](FName Who, int32 Count, float Far, float Wide)
	{
		for (int32 i = 0; i < Count && Room(); ++i) Trip.Send(Who, Trip.Ahead(Far + Trip.Dice.FRandRange(-5.f, 5.f), Count > 1 ? FMath::Lerp(-Wide, Wide, i / float(Count - 1)) : 0.f));
	};
	const float Drive = float(Trip.Buggy->GetState().Velocity.Size2D() * .01);
	if (What == "Row" || What == "Wall" || What == "Packs") Trip.CrossKind(What == "Row" ? 0 : What == "Wall" ? 1 : 2);
	else if (What == "Elite") { if (TripSettings::bElites) SendElite(Trip); }
	else if (What == "Thief") Trip.SendPrize();
	else if (What == "Rollers") Dozen("TireRoller", FMath::Min(2 + Now / 3, 5), 42.f, 24.f);
	else if (What == "Bulls") Dozen("TowerBreaker", FMath::Min(2 + Now / 4, 4), 40.f, 20.f);
	else if (What == "Dads") Dozen("MelonDad", FMath::Min(2 + Now / 3, 5), 44.f, 22.f);
	else if (What == "Kites") Dozen("KiteSurfer", FMath::Min(2 + Now / 3, 6), 46.f, 26.f);
	else if (What == "Hitchers") Dozen("Hitchhiker", 5, 38.f, 12.f);
	else if (What == "Castles") Dozen("Builder", FMath::Min(1 + Now / 4, 3), 50.f, 11.f);
	else if (What == "Balloons") Dozen("BalloonSeller", FMath::Min(1 + Now / 6, 3), 36.f, 16.f);
	else if (What == "Lullaby") Dozen("Lullaby", FMath::Min(1 + Now / 7, 2), 34.f, 14.f);
	else if (What == "Twins") Dozen("Twins", FMath::Min(1 + Now / 4, 4), 40.f, 18.f);
	else if (What == "Comber") Dozen("Beachcomber", 1 + Now / 6, 26.f, 14.f);
	else if (What == "Boxes") Dozen("Sneak", FMath::Min(7 + Now, 16), 40.f, 26.f);
	else if (What == "Flood")
	{
		if (TripSettings::bGroups) for (int32 i = 0, Rows = 2 + Now / 3; i < Rows && Room(); ++i) SendGroup(Trip, "SmallSurfer", Trip.Ahead(40.f, (i - (Rows - 1) * .5f) * 13.f), 20 + Now, true);
		else for (int32 i = 0, Many = 40 + 8 * Now; i < Many && Room(); ++i)
			Trip.Send("SmallSurfer", Trip.Ahead(34.f + Trip.Dice.FRandRange(0.f, 14.f), Trip.Dice.FRandRange(-24.f, 24.f)));
		Trip.Say(TEXT("School's out!")); Trip.Noise2D("TripGang");
	}
	else if (What == "Stampede")
	{
		// They cross where you will be. The lane shows it early enough to brake, turn or race through before them.
		const float When = 2.3f, Pace = 1900.f, From = Trip.Dice.FRand() < .5f ? -1.f : 1.f;
		const FVector2f Meet = Trip.Ahead(FMath::Max(Drive * When, 14.f)), F = (Trip.Ahead(10.f) - Trip.Ahead(0.f)).GetSafeNormal();
		const FVector2f Way = (FVector2f(-F.Y, F.X) * From + F * Trip.Dice.FRandRange(-.35f, .35f)).GetSafeNormal(), Start = Meet - Way * Pace * When, Out(-Way.Y, Way.X);
		const int32 Wings = FMath::Min(4 + Now, 11);
		Lane(Trip, Start + Way * 1200.f, Way, 5600.f, 330.f, 1.7f, "Stampede", 0);
		for (int32 i = -Wings; i <= Wings && Room(); ++i)
		{
			FSurfer& Goose = Trip.Send("CarHunter", Start + Out * (i * 90.f) - Way * (FMath::Abs(i) * 170.f));
			FTripMind& M = Give(Goose, ETripJob::Run);
			M.Way = Way; M.Pace = Pace; M.Next = 5.2f;
			Goose.Mood = ESurferMood::Chase;
		}
		Trip.Noise2D("GooseHonk");
		Trip.Say(TEXT("Goose stampede!"));
	}
	else if (What == "Link")
	{
		const int32 Id = ++LastGroup, Many = FMath::Min(9 + Now, 19);
		FTripLine& L = Lines.Add(Id);
		L.At = Trip.Ahead(FMath::Max(Drive * 2.8f, 36.f), Trip.Dice.FRandRange(-10.f, 10.f));
		L.Way = (Trip.Ahead(0.f) - L.At).GetSafeNormal();
		TArray<int32> Who;
		for (int32 i = 0; i < Many && Room(); ++i)
		{
			FSurfer& S = Trip.Send("ChainSurfer", L.At + FVector2f(-L.Way.Y, L.Way.X) * ((i - (Many - 1) * .5f) * 165.f));
			Give(S, ETripJob::Link).Group = Id;
			Who.Add(S.Id);
		}
		L.Who = MoveTemp(Who);
		Trip.Say(TEXT("They're holding hands!   /   Boost through or go around")); Trip.Noise2D("TripGang");
	}
	else if (What == "Ring")
	{
		const int32 Many = FMath::Min(38 + 3 * Now, 66), Rows = Now > 5 ? 2 : 1;
		const float Radius = 2500.f, Gap = Trip.Dice.FRand() * UE_TWO_PI;
		const FVector2f Middle = Soon(Trip, .9f);
		for (int32 Row = 0; Row < Rows; ++Row) for (int32 i = 0; i < Many && Room(); ++i)
		{
			const float A = i * UE_TWO_PI / Many;
			if (FMath::Abs(FMath::FindDeltaAngleRadians(A, Gap)) < .33f) continue;
			FSurfer& S = Trip.Send(Row || (Now > 3 && i % 3 == 0) ? "SurferNoodles" : "Surfer", Middle + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (Radius + Row * 260.f));
			Give(S, ETripJob::Ring).Aim = Middle;
		}
		Trip.Say(TEXT("Surrounded!   /   Find the gap")); Trip.Noise2D("TripGang");
	}
	else if (TripSquads::IsSquad(What)) { TripSquads::Send(Trip, What); return true; }
	else return StartShow(Trip, What);
	return true;
}

void ARoadTrip::CrossRoad() { CrossKind(News.RoundSeconds < 40.f ? 0 : Dice.RandRange(0, 2)); }

void ARoadTrip::CrossKind(int32 Kind)
{
	// A row that rides across, a wall that stands in the way, or two packs that close in from both sides. All of them stay where they were sent:
	// read them, then swerve, jump or boost.
	const float Pace = float(Buggy->GetState().Velocity.Size2D() * .01);
	const float Side = Dice.FRand() < .5f ? -1.f : 1.f;
	const FVector2f F = Heading(*Buggy), Across(-F.Y * Side, F.X * Side);
	const auto Room = [this] { return Surfers->Alive() < TripSettings::Limit; };
	if (Kind == 0)
	{
		const int32 Wide = FMath::Min(5 + WaveNow, 14);
		const float Far = FMath::Max(Pace * 2.f, 18.f);
		const int32 Gap = Dice.RandRange(-Wide + 1, Wide - 1);
		for (int32 i = -Wide; i <= Wide && Room(); ++i)
		{
			if (FMath::Abs(i - Gap) <= 1) continue;
			FSurfer& Rider = Send("Surfer", Ahead(Far, Side * (i * 2.1f - 27.f)));
			Rider.Mood = ESurferMood::Chase;
			Rider.Vel = FVector(Across.X * 1350., Across.Y * 1350., 0.);
			Rider.SoftUntil = Surfers->Clock() + 3.8;
			Rider.bRodeToCar = true;
		}
		Say(TEXT("Crossing wave   /   Aim for the gap or jump it")); Noise2D("TripGang");
	}
	else if (Kind == 1)
	{
		// Bent around the car, so turning late doesn't help. The gap is on one side.
		const int32 Wide = FMath::Min(9 + WaveNow, 20), Gap = Dice.RandRange(-Wide + 3, Wide - 3);
		const float Far = FMath::Max(Pace * 2.6f, 34.f);
		for (int32 Row = 0; Row < (WaveNow > 3 ? 3 : 2); ++Row) for (int32 i = -Wide; i <= Wide && Room(); ++i)
		{
			if (FMath::Abs(i - Gap) <= 2) continue;
			const float Angle = i * 1.7f / Far, R = Far + Row * 1.8f;
			FSurfer& Linked = Send(Row == 1 && WaveNow > 2 ? "SurferNoodles" : "Surfer", Ahead(R * FMath::Cos(Angle), R * FMath::Sin(Angle)));
			Linked.StopUntil = Surfers->Clock() + 2.8;
			Linked.StopClip = ESurferClip::Cheer;
		}
		Say(TEXT("Human wall   /   Boost straight through")); Noise2D("TripGang");
	}
	else
	{
		const int32 Each = FMath::Min(5 + 4 * WaveNow, 50);
		const float Far = FMath::Max(Pace * 2.3f, 26.f);
		if (TripSettings::bGroups)
		{
			for (const float Aside : { -19.f, 19.f }) if (Room()) Foes.SendGroup(*this, "Surfer", Ahead(Far, Aside), FMath::Min(Each, 30), true);
			if (WaveNow > 2) Foes.SendGroup(*this, "CarHunter", Ahead(Far + 14.f), 5, true);
		}
		else for (int32 i = 0; i < Each * 2 && Room(); ++i)
		{
			const float R = 7.f * FMath::Sqrt(Dice.FRand()), A = Dice.FRand() * 2.f * UE_PI;
			Send(i % 9 == 8 && WaveNow > 2 ? "CarHunter" : "Surfer", Ahead(Far + R * FMath::Cos(A), (i % 2 ? 1.f : -1.f) * 17.f + R * FMath::Sin(A)));
		}
		Say(TEXT("They're closing in from both sides")); Noise2D("TripGang");
	}
}

void ARoadTrip::CallBoss(FName Who)
{
	if (IsOver()) return;
	const int32 Id = Foes.SendBoss(*this, 58.f, Who).Id;
	if (!BossId) { BossId = Id; LastBoss = News.RoundSeconds; }
}

void ARoadTrip::SkipToBoss()
{
	if (BossId || IsOver()) return;
	BossId = Foes.SendBoss(*this).Id;
	LastBoss = News.RoundSeconds;
}

void ARoadTrip::SendPrize()
{
	const FVector2f P = Ahead(34.f, Dice.FRand() < .5f ? 9.f : -9.f);
	if (TripSettings::bChases && !Surfers->Find(HuntId) && Surfers->Alive() < TripSettings::Limit)
	{
		FSurfer& Runner = Send("SurferLeader", P, .14f + .02f * WaveNow);
		Runner.bChestCarrier = true;
		HuntId = Runner.Id;
		RushLeft = 16.f;
		Say(TEXT("Catch the chest thief!"));
		Noise2D("TripThief");
	}
	else Chests->DropGold(FVector(P.X, P.Y, FloorAt(P)));
}

void ARoadTrip::Hunt(float Dt)
{
	const float Time = News.RoundSeconds;
	const float InMinute = FMath::Fmod(Time, 60.f);
	const bool bBreath = InMinute > 54.f;
	if (BossId && !Surfers->Find(BossId))
	{
		BossId = 0; ++BossCount;
		HealCar(MaxHealth * (bWonTrip ? .1f : .3f));
		const TCHAR* Fixed = bWonTrip ? TEXT("Repairs +10%") : TEXT("Repairs +30%");
		Say(FString(TEXT("Boss down   /   ")) + Fixed);
		BossFalls(Moment.Name, bWonTrip || BossCount > TripSettings::BossGoal ? FString(Fixed) : FString::Printf(TEXT("%s. That was boss %d of %d"), Fixed, BossCount, TripSettings::BossGoal));
	}
	const int32 Cards = FMath::CountBits64(uint64(SeenZones));
	if (!bWonTrip && !TripVacation::HoldsTheKing() && Moment.HoldLeft <= 0.f && Time >= TripSettings::GoalSeconds && BossCount >= TripSettings::BossGoal &&
		Cards >= FMath::Min(TripSettings::CardsGoal, Land->AllZones().Num()))
	{
		bWonTrip = bAtFinish = true;
		Noise2D("Win");
		return;
	}
	if (Moment.HoldLeft > 0.f) { NextRow = FMath::Max(NextRow, Time + 4.f); return; } // the moment after a boss belongs to whoever beat him
	if (!BossId && (bWonTrip ? Time - LastBoss >= 70.f : Time >= BossTime(BossCount))) SkipToBoss();
	// After the finish they come in pairs, and nobody has to wait three minutes for them.
	if (bWonTrip && BossId && Foes.BossesAlive() < 1 + Foes.Curses.FindRef("Bosses") && Time - LastBoss > 25.f) { Foes.SendBoss(*this); LastBoss = Time; }
	Foes.Plan(*this, bBreath);
	if (Time >= NextRow && !bBreath && !BossId)
	{
		CrossRoad();
		NextRow = Time + TripSettings::RowTime * Dice.FRandRange(.8f, 1.2f);
	}
	if (Time >= NextPrize && !bBreath)
	{
		SendPrize();
		NextPrize = Time + TripSettings::PrizeTime;
	}
	if (RushLeft > 0.f && (RushLeft -= Dt) <= 0.f) HuntId = 0;
	const float Minute = Heat();
	const FTripMinute* Theme = TripSettings::bThemes ? Foes.Minute() : nullptr;
	const bool bStress = Test && Test->Crowd > 0;
	// A boss has the stage. The others keep coming, but fewer.
	const float Busy = (BossId ? .4f : 1.f) * (Meta.Rule("WildAnimals") ? 1.33f : 1.f) * Journey.CrowdNow() * FMath::Max(1.f + Meta.Sum("Crowd"), .1f)
		// After a boss there is time to look for the way on. Whoever stays too long gets company.
		* (Journey.IsOpen() ? FMath::Clamp(.45f + Journey.OpenFor * .02f, .45f, 1.3f) : 1.f);
	const int32 Target = bStress ? Test->Crowd : FMath::Min(TripSettings::Limit, int32((75.f + 34.f * Minute + 23.4f * Minute * Minute) * TripSettings::Density * Busy * (Theme ? Theme->Crowd : 1.f)));
	float Rate = bStress ? 450.f : FMath::Min(TripSettings::MostNew, 8.5f + 7.2f * Minute + .9f * Minute * Minute) * TripSettings::Density * Busy * (Theme ? Theme->Rate : 1.f);
	if (!bStress && Target > 0) Rate *= FMath::Lerp(FMath::Max(TripSettings::Refill, 1.f), 1.f, FMath::Clamp(Surfers->Alive() * 2.f / Target, 0.f, 1.f));
	AddTime = FMath::Min(60.f, AddTime + Dt * Rate * (bBreath ? .12f : 1.f));
	while (AddTime >= 1.f && Surfers->Alive() < Target)
	{
		if (Foes.Sends.IsNone()) Foes.Sends = NextHunter();
		if (FTripFoes::InGroups(Foes.Sends))
		{
			// They come together or not at all.
			const int32 Many = Foes.GroupSize(*this, Foes.Sends);
			if (AddTime < Many) break;
			AddTime -= Many;
			const bool bFirst = News.RoundSeconds < 8.f;
			Foes.SendGroup(*this, Foes.Sends, Foes.Opening(*this, bFirst ? 26.f : 42.f, bFirst ? 36.f : 62.f), Many);
			Foes.Sends = NAME_None;
			continue;
		}
		AddTime -= 1.f;
		// A fan ahead of a moving car, a circle around one that stops. Keep the little ones coming.
		const float Drive = Buggy->GetState().Velocity.Size2D();
		const float Arc = Drive < 450.f || Dice.FRand() < .2f ? 180.f : 48.f;
		const float Angle = Dice.FRandRange(-Arc, Arc) * UE_PI / 180.f;
		const float R = Dice.FRandRange(30.f, 52.f) + FMath::Min(Drive * .01f, 25.f);
		const FName Kind = Foes.Sends;
		Foes.Sends = NAME_None;
		Send(Kind, Ahead(R * FMath::Cos(Angle), R * FMath::Sin(Angle)));
	}
}

void FTripFoes::Plan(ARoadTrip& Trip, bool bBreath)
{
	const int32 Now = int32(Trip.News.RoundSeconds / 60.f);
	if (Now != PlannedMinute && Minutes.Num() && TripSettings::bThemes)
	{
		PlannedMinute = Now;
		// A theme that fits this minute and hasn't been there. After the last minute of the table everything from the later ones may come again.
		TArray<int32> Can;
		// Most minutes belong to the land of this leg, as long as it has one that hasn't been there.
		const FName Here = Trip.Land->AllZones()[Trip.Land->MainLand()].Name;
		const int32 Like = FMath::Min(int32(Now * 1200.f / FMath::Max(TripSettings::GoalSeconds, 60.f)), 19);
		if (Trip.Dice.FRand() < TripSettings::LandMinutes) for (int32 i = 0; i < Minutes.Num(); ++i) if (Minutes[i].Land == Here && Minutes[i].From <= Like && !Played.Contains(i)) Can.Add(i);
		for (int32 Again = 0; Again < 2 && Can.IsEmpty(); ++Again)
		{
			for (int32 i = 0; i < Minutes.Num(); ++i) if ((Minutes[i].Land == "Any" || Minutes[i].Land == Here) && Minutes[i].From <= Like && Like <= Minutes[i].To && (Again || !Played.Contains(i))) Can.Add(i);
			if (Can.IsEmpty()) Played.Reset();
		}
		if (Can.Num()) SetTheme(Trip, Can[Trip.Dice.RandRange(0, Can.Num() - 1)]);
	}
	for (int32 i = Queue.Num() - 1; i >= 0; --i)
	{
		if (Trip.News.RoundSeconds < Queue[i].Key || bBreath) continue;
		const FName What = Queue[i].Value;
		Queue.RemoveAt(i);
		// With a boss around, only what he can share the stage with.
		if (Trip.BossId && What != "Elite" && What != "Thief" && What != "Comber" && What != "Flood" && What != "Row") continue;
		Event(Trip, What);
		break;
	}
}

void ARoadTrip::CrowdStep(float Dt)
{
	ACrowd& C = *Surfers;
	const FVector Here = Buggy->GetActorLocation(), Motion = Buggy->GetState().Velocity;
	C.Swinging = 0;
	C.Bosses.Reset();
	// Remove spent bodies before rebuilding the spatial index. Retiring a straggler never pays XP.
	for (int32 i = C.Surfers.Num() - 1; i >= 0; --i)
	{
		FSurfer& S = C.Surfers[i];
		if (!S.bDead || C.Clock() < S.GoneAt) continue;
		C.IdIndex.Remove(S.Id);
		C.Surfers.RemoveAtSwap(i, EAllowShrinking::No);
		if (i < C.Surfers.Num()) C.IdIndex.Add(C.Surfers[i].Id, i);
	}
	for (int32 i = 0; i < C.Surfers.Num(); ++i)
	{
		const FSurfer& S = C.Surfers[i];
		if (!S.bDead && S.Info->bBoss) C.Bosses.Add(i);
		if (!S.bDead && S.bSwinging) ++C.Swinging;
	}
	// Whoever was still inside a van or a coat jumps out.
	for (int32 i = C.Births.Num() - 1; i >= 0; --i)
	{
		if (C.Clock() < C.Births[i].When) continue;
		const auto B = C.Births[i];
		C.Births.RemoveAtSwap(i, EAllowShrinking::No);
		if (C.Surfers.Num() > TripSettings::Limit + 300) continue;
		FSurfer& S = Send(B.Enemy, FVector2f(B.At.X, B.At.Y));
		const float A = Dice.FRand() * 2.f * UE_PI, V = Dice.FRandRange(260.f, 620.f);
		C.KnockDown(S, FVector(FMath::Cos(A) * V, FMath::Sin(A) * V, Dice.FRandRange(450.f, 800.f)));
	}
	C.MoveWaves(Dt);
	C.FillCells();
	for (FSurfer& S : C.Surfers)
	{
		S.Was = S.Pos; S.WasYaw = S.Yaw;
		Beat.Moves(S, Dt);
		S.MoodTime += Dt;
		S.Flash = FMath::Max(0.f, S.Flash - Dt * 5.f);
		if (!S.bDead && S.Burn > 0.f && S.BurnUntil > C.Clock() - Dt)
			C.Hurt(S, S.Burn * FMath::Min(Dt, float(S.BurnUntil - C.Clock() + Dt)), { S.BurnBy, "Burning" });
		if (S.bDead || S.Mood == ESurferMood::Fly) { C.MoveFlying(S, Dt); continue; }
		if (S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Ride)
		{
			C.Move(S, Dt);
			continue;
		}
		MoveHunter(S, Dt, Here, Motion);
	}
	C.FillCells();
}

void ARoadTrip::MoveHunter(FSurfer& S, float Dt, const FVector& CarAt, const FVector& Motion)
{
	ACrowd& C = *Surfers;
	const double Now = C.Clock();
	if (S.Mood == ESurferMood::Slide)
	{
		S.Pos += S.Vel * Dt;
		S.Pos.Z = FloorAt(S.Flat());
		S.Vel = S.Vel.GetSafeNormal2D() * FMath::Max(0., S.Vel.Size2D() - 1500. * Dt);
		if (S.Vel.IsNearlyZero()) C.SetMood(S, ESurferMood::GetUp);
		return;
	}
	if (S.Mood == ESurferMood::GetUp && S.MoodTime < .42f) { C.Play(S, ESurferClip::GetUp); return; }
	if (Now < S.StopUntil || Now < S.FrozenUntil || Now < S.StaggerUntil) { C.Play(S, S.StopClip); return; }
	if (S.Mood != ESurferMood::Chase) C.SetMood(S, ESurferMood::Chase);
	const FVector2f To(CarAt.X - S.Pos.X, CarAt.Y - S.Pos.Y);
	const float Dist = To.Size();
	S.Left = Dist * .01f;
	// Whoever the car has left behind turns up ahead of it again.
	const bool bBehind = Dist > 6500.f && To.X * Motion.X + To.Y * Motion.Y > 0. && Motion.SizeSquared2D() > 700. * 700.;
	if (!S.Info->bBoss && S.Id != HuntId && !Foes.Keeps(S) && (Dist > 12800.f || bBehind))
	{
		if (FTripFoes::InGroups(S.Info->Name)) { Foes.Rejoin(*this, S); return; }
		const FVector2f P = Ahead(Dice.FRandRange(50.f, 80.f), Dice.FRandRange(-38.f, 38.f));
		C.SetMood(S, ESurferMood::GetUp);
		S.Pos = S.Was = FVector(P.X, P.Y, FloorAt(P));
		S.bSwinging = false;
		return;
	}
	if (!S.Info->bBoss && S.Id != HuntId && !Foes.Keeps(S)) Foes.StepBack(*this, S, Dist * .01f);
	const bool bRunner = S.Id == HuntId && RushLeft > 0.f;
	if (S.Info->bBoss) { Foes.MoveBoss(*this, S, Dt); return; }
	if (Foes.Move(*this, S, Dt)) return;
	if (!bRunner && Foes.March(*this, S, Dt)) return;
	const bool bRides = S.bRodeToCar && S.SoftUntil > Now;
	if (!bRunner && !bRides && !S.Info->bHuntsCar && !S.Info->bFlies && TripSettings::Keep > 0.f)
	{
		if (Foes.Mob(*this, S, Dt)) return;
	}
	else if (S.bSwinging || (!bRunner && Now >= S.NextAttack && Dist < 650.f && GapToCar(S.Pos) < S.Info->AttackRange * 100.f))
	{
		const bool bWas = S.bSwinging;
		C.Swing(S, Dt, true);
		// A goose bites and wheels away, and comes back for more. A flock would never let go otherwise.
		if (bWas && !S.bSwinging && S.Info->bHuntsCar) S.WrongUntil = Now + 1.1;
		return;
	}
	const FVector2f Travel(Motion.X, Motion.Y);
	const float Lead = S.Info->bHuntsCar ? 1.1f : S.Look * .85f;
	FVector2f Way = (To + Travel * FMath::Min(Lead, Dist / 2400.f)).GetSafeNormal();
	float Pace = S.Info->Speed * 100.f * S.WalkShare(Now) * TripSettings::Speed;
	const bool bRow = S.bRodeToCar && S.SoftUntil > Now;
	if (bRow)
	{
		Way = FVector2f(S.Vel.X, S.Vel.Y).GetSafeNormal();
		Pace = 1350.f;
	}
	else if (bRunner)
	{
		Way = -To.GetSafeNormal().GetRotated(30.f * FMath::Sin(News.RoundSeconds * 2.f));
		Pace = FMath::Clamp(float(Motion.Size2D()) * .73f, 520.f, 1450.f);
	}
	else
	{
		Pace *= (S.Info->bHuntsCar ? 1.18f : 1.f) * Foes.PaceOf(S, Now);
		if (Now < S.WrongUntil || S.BackLeft > 0.f) { Way *= -1.f; S.BackLeft -= Pace * Dt * .01f; }
		FVector2f Apart = FVector2f::ZeroVector;
		C.Near(S.Flat(), 125.f, [&](const FSurfer& Other)
		{
			if (Other.Id == S.Id) return;
			const FVector2f Gap = S.Flat() - Other.Flat();
			const float Len = FMath::Max(1.f, Gap.Size());
			Apart += Gap * ((125.f - Len) / (125.f * Len));
		});
		Way = (Way + Apart * 1.8f).GetSafeNormal();
	}
	S.Vel = FVector(Way.X * Pace, Way.Y * Pace, 0.);
	// Belts carry the crowd too, and nobody walks through a house.
	if (TripSettings::bPowers && Dist < 9000.f)
	{
		const FVector2f Belt = Land->Belt(FVector2D(S.Pos)) * TripSettings::Belts * 100.f;
		S.Vel.X += Belt.X;
		S.Vel.Y += Belt.Y;
	}
	S.Pos += S.Vel * Dt;
	Ground->PushOut(S.Pos, S.Info->bBoss ? 200.f : 60.f);
	S.Pos.Z = FloorAt(S.Flat());
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	C.Play(S, bRow ? ESurferClip::Ride : ESurferClip::Run, FMath::Clamp(Pace / 600.f, .5f, 1.8f));
}
