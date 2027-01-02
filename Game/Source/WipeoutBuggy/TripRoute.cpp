// Routes, levels and exits of Road Trip: what a trip is made of from the first stretch to the king.
#include "TripRoute.h"
#include "TripOwnRoute.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "TripSave.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TripSquads.h"
#include "TripTables.h"

namespace
{
	TArray<FTripRoute> Routes;
	TArray<FTripLevel> LevelRows;
}

const TArray<FTripRoute>& TripRoutes::All()
{
	if (Routes.Num()) return Routes;
	TripTables::Read(TEXT("trip_routes.csv"), [](const FDataRow& R)
	{
		FTripRoute& X = Routes.AddDefaulted_GetRef();
		X.Name = R.Name("Name"); X.Title = R.Text("DisplayName"); X.Line = R.Text("Line"); X.Picture = R.Text("Picture");
		X.Start = R.Name("Start"); X.End = R.Name("End"); X.Rule = R.Name("Rule"); X.Opens = R.Name("Opens");
		X.Crowd = R.Num("Crowd"); X.Tough = R.Num("Tough"); X.Money = R.Num("Money");
		TArray<FString> Parts;
		R.Text("Lands").ParseIntoArray(Parts, TEXT("|"));
		for (const FString& Part : Parts) X.Lands.Add(FName(*Part));
	});
	if (Routes.IsEmpty()) { static const TArray<FTripRoute> Only = { FTripRoute() }; return Only; }
	return Routes;
}

const TArray<FTripLevel>& TripRoutes::Levels()
{
	if (LevelRows.Num()) return LevelRows;
	TripTables::Read(TEXT("trip_levels.csv"), [](const FDataRow& R)
	{
		FTripLevel& X = LevelRows.AddDefaulted_GetRef();
		X.Name = R.Name("Name"); X.Title = R.Text("DisplayName"); X.Line = R.Text("Line");
		X.Crowd = R.Num("Crowd"); X.Tough = R.Num("Tough"); X.Hits = R.Num("Hits"); X.Boss = R.Num("Boss"); X.Money = R.Num("Money");
	});
	if (LevelRows.IsEmpty()) { static const TArray<FTripLevel> Only = { FTripLevel() }; return Only; }
	return LevelRows;
}

const FTripRoute& TripRoutes::Route(FName Name)
{
	if (const FTripRoute* Own = TripOwnRoute::Find(Name)) return *Own;
	const FTripRoute* Found = All().FindByPredicate([Name](const FTripRoute& R) { return R.Name == Name; });
	return Found ? *Found : All()[0];
}

const FTripLevel& TripRoutes::Level(FName Name)
{
	const FTripLevel* Found = Levels().FindByPredicate([Name](const FTripLevel& L) { return L.Name == Name; });
	return Found ? *Found : Levels()[FMath::Min(1, Levels().Num() - 1)];
}

void TripRoutes::Reload() { Routes.Reset(); LevelRows.Reset(); }

// ---------------------------------------------------------------- the way

FString FTripJourney::PerkTitle(ETripPerk Perk)
{
	switch (Perk)
	{
	case ETripPerk::Chest: return TEXT("Golden chest");
	case ETripPerk::Repair: return TEXT("Full repair");
	case ETripPerk::Stars: return TEXT("A whole level");
	case ETripPerk::Money: return TEXT("Gas money");
	case ETripPerk::Crowded: return TEXT("Crowded, 40% more XP");
	case ETripPerk::Count: break;
	}
	return FString();
}

const TCHAR* FTripJourney::PerkIcon(ETripPerk Perk)
{
	switch (Perk)
	{
	case ETripPerk::Chest: return TEXT("chest");
	case ETripPerk::Repair: return TEXT("repair");
	case ETripPerk::Stars: return TEXT("xp-star");
	case ETripPerk::Money: return TEXT("garage-bolt");
	case ETripPerk::Crowded: return TEXT("enemy-surfer");
	case ETripPerk::Count: break;
	}
	return TEXT("chest");
}

void FTripJourney::Pick()
{
	*this = FTripJourney();
	const FTripBook& Book = FTripBook::Get();
	FName Asked = Book.Route();
	FParse::Value(FCommandLine::Get(), TEXT("TripRoute="), Asked);
	Route = TripRoutes::Route(Asked);
	Level = TripRoutes::Level(Book.Hardness());
}

int32 FTripJourney::ZoneNamed(const ARoadTrip& Trip, FName Name) const
{
	const int32 At = Trip.Land->AllZones().IndexOfByPredicate([Name](const FLandZone& Z) { return Z.Name == Name; });
	return At;
}

void FTripJourney::Begin(ARoadTrip& Trip)
{
	Lands = { Trip.Land->MainLand() };
	if (!Route.Rule.IsNone() && Route.Rule != "None") Trip.Meta.Give(Trip, Route.Rule);
}

void FTripJourney::Step(ARoadTrip& Trip, float Dt)
{
	const int32 Bosses = Trip.BossCount;
	if (Bosses > BossesWas) { BossesWas = Bosses; if (bExits) OpenIn = OpensAfter; }
	// A jump, a card or the next boss can wait for them, they wait for none of these.
	if (OpenIn >= 0.f && Trip.Moment.HoldLeft <= 0.f && (OpenIn -= Dt) < 0.f) { OpenIn = -1.f; if (!Trip.BossId) Open(Trip); }
	if (Exits.IsEmpty()) return;
	OpenFor += Dt;
	if (Trip.BossId) { Close(Trip); return; }
	// The gates themselves say when the car is through, and stand ahead again when it has driven somewhere else.
	if (const int32 Through = Trip.Exits.Taken(); Through >= 0) { Take(Trip, Through); return; }
	for (int32 i = 0; i < Exits.Num(); ++i) Exits[i].At = Trip.Exits.Where(i);
}

void FTripJourney::Open(ARoadTrip& Trip)
{
	const int32 Here = Lands.Num() ? Lands.Last() : Trip.Land->MainLand();
	if (Exits.IsEmpty())
	{
		TArray<int32> Can, Old;
		const bool bLast = !Trip.bWonTrip && Trip.BossCount == TripSettings::BossGoal - 1;
		if (bLast) Can = { ZoneNamed(Trip, Route.End), ZoneNamed(Trip, Route.End) };
		else if (!Trip.bWonTrip && Route.Order.IsValidIndex(Trip.BossCount) && ZoneNamed(Trip, Route.Order[Trip.BossCount]) >= 0) Can = { ZoneNamed(Trip, Route.Order[Trip.BossCount]) };
		else
		{
			TArray<FName> From = Route.Lands;
			if (Trip.bWonTrip || From.IsEmpty()) { From.Reset(); for (const FLandZone& Z : Trip.Land->AllZones()) From.Add(Z.Name); }
			for (const FName N : From) if (const int32 Z = ZoneNamed(Trip, N); Z >= 0 && Z != Here) (Lands.Contains(Z) ? Old : Can).Add(Z);
			for (TArray<int32>* L : { &Can, &Old }) for (int32 i = L->Num() - 1; i > 0; --i) L->Swap(i, Trip.Dice.RandRange(0, i));
			Can.Append(Old);
		}
		Can.RemoveAll([](int32 Z) { return Z < 0; });
		if (Can.IsEmpty()) return;
		// A car in bad shape always finds a repair on one side. The other side is never the same.
		const bool bHurt = Trip.Health < Trip.MaxHealth * .5f;
		const ETripPerk One = bHurt ? ETripPerk::Repair : ETripPerk(Trip.Dice.RandRange(0, int32(ETripPerk::Count) - 1));
		const ETripPerk Two = ETripPerk((int32(One) + Trip.Dice.RandRange(1, int32(ETripPerk::Count) - 1)) % int32(ETripPerk::Count));
		const bool bSwap = Trip.Dice.FRand() < .5f;
		Exits.SetNum(2);
		for (int32 i = 0; i < 2; ++i) { Exits[i].Zone = Can[FMath::Min(i, Can.Num() - 1)]; Exits[i].Perk = (i == 1) == bSwap ? One : Two; }
		Trip.Say(bLast ? FString(TEXT("The last exit   /   The king waits behind it")) : FString(TEXT("Two exits   /   Drive through one to go on")), true);
		if (bLast) Trip.Noise2D("TripLastExit");
	}
	OpenFor = 0.f;
	Trip.Exits.Open(Trip, Exits[0].Zone, Exits[1].Zone, PerkTitle(Exits[0].Perk).ToUpper(), PerkTitle(Exits[1].Perk).ToUpper());
	for (int32 i = 0; i < 2; ++i) Exits[i].At = Trip.Exits.Where(i);
}

void FTripJourney::Close(ARoadTrip& Trip) { Exits.Reset(); Trip.Exits.Close(); OpenIn = -1.f; }

void FTripJourney::Take(ARoadTrip& Trip, int32 Exit)
{
	if (!Exits.IsValidIndex(Exit) || IsBetween()) return;
	Next = Exits[Exit];
	Close(Trip);
	Cover = 0.f; Leave = -1.f; bMoved = false; StretchNow = FMath::Max(Trip.BossCount, Lands.Num());
	UGameplayStatics::SetGamePaused(&Trip, true);
}

float FTripJourney::Shown() const { return Cover < 0.f ? 0.f : FMath::Clamp(Cover / .3f, 0.f, 1.f) * (Leave < 0.f ? 1.f : FMath::Clamp(1.f - Leave / .35f, 0.f, 1.f)); }

void FTripJourney::Between(ARoadTrip& Trip, float RealDt)
{
	Cover += RealDt;
	if (!bMoved) { if (Cover >= .35f) { bMoved = true; Arrive(Trip); } return; }
	if (Leave < 0.f) { if (Cover >= CoverLasts && (Trip.Ground->IsWhole() || Cover > 8.f)) Leave = 0.f; return; }
	if ((Leave += RealDt) < .35f) return;
	Cover = Leave = -1.f; bMoved = false;
	if (!Trip.Pages.WantsMouse(Trip) && !Trip.Pages.Settings.IsOpen()) UGameplayStatics::SetGamePaused(&Trip, false);
	// It comes out of the exit as it went in: at full speed and with a full tank.
	const FTransform To = Trip.Land->Start();
	Trip.Buggy->PlaceAt(To.GetLocation(), To.GetRotation().GetForwardVector(), 17.f);
	Trip.Buggy->AddBoost(1.f);
	Reward(Trip);
	FTripSave::Keep(Trip);
}

/** Nobody from here comes along, and they don't count as beaten. */
void ARoadTrip::LeaveLand(int32& Left, int32& LeftGold)
{
	Left = LeftGold = 0;
	for (const FChest& C : Chests->Boxes) if (!C.bLeaving) ++(C.bGold ? LeftGold : Left);
	Chests->Boxes.Reset();
	Foes.LeaveLand();
	TripSquads::LeaveLand();
	ACrowd& C = *Surfers;
	C.ForgetStep();
	C.Surfers.Reset(); C.Bosses.Reset(); C.IdIndex.Reset(); C.Births.Reset(); C.Waves.Reset(); C.Pieces.Reset();
	C.AliveCount = C.Swinging = 0; C.bHasDyingBoss = false;
	C.FillCells();
	HuntId = 0; RushLeft = 0.f;
	Effects->Clear();
}

void FTripJourney::Arrive(ARoadTrip& Trip)
{
	// What lies around comes along: stars right away, and chests stand at the start of the next stretch.
	float Worth = 0.f;
	for (const FXpDrop& D : Trip.Drops) Worth += D.Xp;
	if (Worth > 0.f) Trip.TakeStars(Worth, Trip.Drops.Num());
	Trip.Drops.Reset();
	Trip.Meta.Money.Collect(Trip, Trip.Meta);
	Trip.LeaveLand(Chests, GoldChests);
	Trip.Jobs.LeaveLand();
	Trip.Visit(Next.Zone);
	// Whoever passed by an exit had another stretch in the same land.
	while (Lands.Num() < Trip.BossCount) Lands.Add(Lands.Last());
	Lands.Add(Next.Zone);
	bCrowded = Next.Perk == ETripPerk::Crowded;
}

void FTripJourney::Reward(ARoadTrip& Trip)
{
	const auto Put = [&Trip](float Metres, float Side, bool bGold)
	{
		const FVector2f P = Trip.Ahead(Metres, Side);
		const FVector At(P.X, P.Y, Trip.FloorAt(P));
		if (bGold) Trip.Chests->DropGold(At); else Trip.Chests->Drop(At, false, 0.f, true);
	};
	for (int32 i = 0; i < FMath::Min(GoldChests, 4); ++i) Put(60.f + 10.f * i, 7.f, true);
	for (int32 i = 0; i < FMath::Min(Chests, 6); ++i) Put(60.f + 10.f * i, -7.f, false);
	switch (Next.Perk)
	{
	case ETripPerk::Chest: Put(45.f, 0.f, true); break;
	case ETripPerk::Repair: Trip.HealCar(Trip.MaxHealth); break;
	case ETripPerk::Stars: Trip.TakeStars(float(FMath::Max(Trip.Need() - Trip.Xp, 1)), 0); break;
	case ETripPerk::Money: Trip.Meta.Money.Burst(Trip, Trip.Buggy->GetActorLocation() + Trip.Buggy->GetActorForwardVector() * 3500., 24, 9.f); break;
	case ETripPerk::Crowded: case ETripPerk::Count: break;
	}
	Trip.Say(Trip.Land->AllZones()[Next.Zone].DisplayName + TEXT("   /   ") + PerkTitle(Next.Perk), true);
}
