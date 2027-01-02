// Bad habits, wrong turns and bucket lists. data/trip_habits.csv, trip_versions.csv and trip_buckets.csv have them, made of the rules at the top of TripDares.cpp and of these, which are played here:
//   Treasure 24            stars are worth nothing, every chest is a level, and one lands every so many seconds
//   Comet .6               this much harder at full speed, and weaker below half of it
//   Sidewinder 1           weapons fire so much faster in a drift and a third slower outside of one
//   Fuse 45                every so many beaten surfers one goes off
//   Purse .6               coins picked up make everything hit up to so much harder, and hits shake some out again
//   Wheel 40               a surprise every so many seconds
//   Breath 7 3.5           weapons sleep for the first number of seconds and go wild for the second
//   Fangs .7               every ram repairs so many percent of the car
//   Potato 38 15 14        a hot potato every so many seconds, so many seconds to get rid of it, by ramming so many
//   Mood 1.1               so much harder the worse the car looks
//   Streak .55             up to so much harder after 30 seconds in which nothing has touched the car
//   Places -3              more or less room for weapons
#include "TripHabits.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CalmScreen.h"
#include "Challenges.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripDetours.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripRoute.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripSigns;
using TripHabits::FHabit;

namespace
{
	TArray<FHabit> Habits;
	TArray<TripHabits::FVersion> Versions;
	struct FDeedRow { FName Car; TripHabits::FDeed Deed; };
	TArray<FDeedRow> DeedRows;
	TArray<TripHabits::FIdea> IdeaRows;
	FTripBook& HabitBook() { return FTripBook::Get(); }
	FName HabitKey(const TCHAR* Front, FName Of) { return FName(*(FString(Front) + Of.ToString())); }
	FName DeedKey(FName Car, int32 i) { return FName(*FString::Printf(TEXT("Deed.%s.%d"), *Car.ToString(), i)); }
	constexpr int32 DeedPays = 250, TurnPays = 800, IdeaPays = 1000;
	int32 TryHabit = 0, TryTurn = 0;
	FString Small(const FString& T) { return T.Left(1).ToLower() + T.RightChop(1); }
}

const TArray<FHabit>& TripHabits::All()
{
	if (Habits.Num()) return Habits;
	TripTables::Read(TEXT("trip_habits.csv"), [](const FDataRow& R)
	{
		FHabit H; H.Name = FName(*R.Cells[0]); H.Title = R.Text("DisplayName"); H.Route = R.Name("Route"); H.Price = R.Int("Price"); H.Icon = R.Text("Icon"); H.What = R.Text("What"); H.Turn = R.Text("Turn"); H.TurnWhat = R.Text("TurnWhat");
		H.Rules = TripRules::In(R.Text("Rules")); H.Stats = TripRules::In(R.Text("Stats")); H.TurnRules = TripRules::In(R.Text("TurnRules")); H.TurnStats = TripRules::In(R.Text("TurnStats"));
		if (H.Route == "None") H.Route = FName();
		Habits.Add(MoveTemp(H));
	});
	TripTables::Read(TEXT("trip_versions.csv"), [](const FDataRow& R) { Versions.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), R.Text("What"), TripRules::In(R.Text("Rules")), TripRules::In(R.Text("Stats")) }); });
	TripTables::Read(TEXT("trip_buckets.csv"), [](const FDataRow& R) { DeedRows.Add({ R.Name("Car"), { R.Name("Count"), FMath::Max(R.Num("Amount"), .01f), R.Text("What") } }); });
	TripTables::Read(TEXT("trip_ideas.csv"), [](const FDataRow& R) { IdeaRows.Add({ FName(*R.Cells[0]), R.Name("Habit1"), R.Name("Habit2"), R.Text("DisplayName"), R.Text("What"), R.Text("Icon") }); });
	return Habits;
}

const TArray<TripHabits::FIdea>& TripHabits::Ideas() { All(); return IdeaRows; }
bool TripHabits::IsHad(const FIdea& I) { return HabitBook().Note(HabitKey(TEXT("Idea."), I.Name)) > 0.f; }
bool TripHabits::IsNature(const FHabit& H) { return !H.Route.IsNone() && TripDetours::Done(H.Route) >= NatureStep; }
const FHabit* TripHabits::Find(FName Name) { return All().FindByPredicate([Name](const FHabit& H) { return H.Name == Name; }); }
const TripHabits::FVersion* TripHabits::Version(FName Car) { All(); return Versions.FindByPredicate([Car](const FVersion& V) { return V.Car == Car; }); }
TArray<TripHabits::FDeed> TripHabits::DeedsOf(FName Car) { All(); TArray<FDeed> Out; for (const FDeedRow& R : DeedRows) if (R.Car == Car || R.Car == "All") Out.Add(R.Deed); return Out; }
void TripHabits::Reload() { Habits.Reset(); Versions.Reset(); DeedRows.Reset(); IdeaRows.Reset(); }

bool TripHabits::Has(const FHabit& H) { return !TripSettings::bChallenges || HabitBook().Note(HabitKey(TEXT("Habit.Has."), H.Name)) > 0.f; }
bool TripHabits::IsOn(const FHabit& H) { return Has(H) && HabitBook().Note(HabitKey(TEXT("Habit.On."), H.Name)) > 0.f; }
int32 TripHabits::HowManyOn() { int32 N = 0; for (const FHabit& H : All()) N += IsOn(H); return N; }
int32 TripHabits::Places() { const int32 Won = TurnsWon(); return 1 + int32(Won >= 4) + int32(Won >= 12) + MorePlaces; }
int32 TripHabits::Taken(FName AndThis)
{
	TArray<FName> Have; for (const FHabit& H : All()) if ((IsOn(H) || H.Name == AndThis) && !IsNature(H)) Have.Add(H.Name);
	int32 N = Have.Num();
	// Each of them goes together with one other at most.
	for (const FIdea& I : Ideas()) if (IsHad(I) && Have.Contains(I.One) && Have.Contains(I.Two)) { Have.Remove(I.One); Have.Remove(I.Two); --N; }
	return N;
}
bool TripHabits::Turn(const FHabit& H, bool bOn)
{
	if (bOn && (!Has(H) || IsOn(H))) return false;
	if (bOn && Taken(H.Name) > Places())
	{
		// With only one place the new one simply takes it.
		if (Places() > 1) return false;
		for (const FHabit& X : All()) if (IsOn(X) && !IsNature(X)) HabitBook().SetNote(HabitKey(TEXT("Habit.On."), X.Name), 0.f);
	}
	HabitBook().SetNote(HabitKey(TEXT("Habit.On."), H.Name), bOn ? 1.f : 0.f);
	return true;
}
bool TripHabits::Buy(const FHabit& H)
{
	if (Has(H) || H.Price <= 0 || HabitBook().Money() < H.Price) return false;
	HabitBook().SetNote(HabitKey(TEXT("Habit.Has."), H.Name), 1.f); HabitBook().Pay(-H.Price);
	return true;
}

bool TripHabits::IsTurnWon(const FHabit& H) { return !H.Route.IsNone() && HabitBook().Note(HabitKey(TEXT("Habit.Has."), H.Name)) > 0.f; }
int32 TripHabits::TurnsWon() { int32 N = 0; for (const FHabit& H : All()) N += IsTurnWon(H); return N; }
bool TripHabits::IsTurnOpen(const FHabit& H)
{
	if (H.Route.IsNone()) return false;
	if (!TripSettings::bChallenges || IsTurnWon(H)) return true;
	for (const TCHAR* L : { TEXT("Medium"), TEXT("Hard"), TEXT("Wipeout") }) if (HabitBook().Total(FName(*FString::Printf(TEXT("Route@%s@%s"), *H.Route.ToString(), L))) > 0.f) return true;
	return false;
}
bool TripHabits::IsHere() { for (const FHabit& H : All()) if (IsTurnOpen(H)) return true; return false; }

bool TripHabits::IsDone(FName Car, int32 i) { return HabitBook().Note(DeedKey(Car, i)) > 0.f; }
int32 TripHabits::DoneOf(FName Car) { int32 N = 0; for (int32 i = 0; i < Deeds; ++i) N += IsDone(Car, i); return N; }
bool TripHabits::IsVersionOn(FName Car) { return (DoneOf(Car) >= Deeds || !TripSettings::bChallenges) && HabitBook().Note(HabitKey(TEXT("Version.On."), Car)) > 0.f; }
void TripHabits::SetVersion(FName Car, bool bOn) { HabitBook().SetNote(HabitKey(TEXT("Version.On."), Car), bOn ? 1.f : 0.f); }

FString TripHabits::On(FName Car)
{
	FString Out;
	for (const FHabit& H : All()) if (IsOn(H)) Out += (Out.IsEmpty() ? TEXT("") : TEXT("|")) + H.Name.ToString();
	if (IsVersionOn(Car)) Out += (Out.IsEmpty() ? TEXT("@") : TEXT("|@")) + Car.ToString();
	return Out;
}

void TripHabits::Pack(const FString& Which, TArray<FTripRule>& Rules, TArray<FTripRule>& Stats)
{
	TArray<FString> Each; Which.ParseIntoArray(Each, TEXT("|"));
	for (const FString& E : Each)
	{
		if (E.StartsWith(TEXT("@"))) { if (const FVersion* V = Version(FName(*E.RightChop(1)))) { Rules.Append(V->Rules); Stats.Append(V->Stats); } }
		else if (const FHabit* H = Find(FName(*E))) { Rules.Append(H->Rules); Stats.Append(H->Stats); }
	}
}

FName TripHabits::NameOf(const FHabit& H)
{
	FName Level; { const TGuardValue<FTripBook::FLoan> Own(HabitBook().Loan, FTripBook::FLoan()); Level = HabitBook().Hardness(); }
	return FName(*FString::Printf(TEXT("Wrong@%s@%s"), *H.Route.ToString(), Level == "Easy" ? TEXT("Medium") : *Level.ToString()));
}

bool TripHabits::Make(FName Name, FTripDare& Out)
{
	TArray<FString> Words; Name.ToString().ParseIntoArray(Words, TEXT("@"));
	if (Words.Num() != 3 || Words[0] != TEXT("Wrong")) return false;
	const FHabit* H = All().FindByPredicate([Route = FName(*Words[1])](const FHabit& X) { return X.Route == Route; });
	if (!H || H->Turn.IsEmpty()) return false;
	Out.bWhole = true; Out.Route = H->Route; Out.Level = FName(*Words[2]); Out.Title = H->Turn; Out.What = H->TurnWhat; Out.Icon = H->Icon;
	Out.Rules = H->TurnRules; Out.Stats = H->TurnStats;
	return true;
}

bool TripHabits::Nearest(FTripGoal& Out)
{
	if (!IsHere()) return false;
	const FName Car = HabitBook().Car();
	const int32 Done = DoneOf(Car);
	const FHabit* Next = nullptr;
	for (const FHabit& H : All()) if (!IsTurnWon(H) && IsTurnOpen(H)) { Next = &H; if (H.Route == HabitBook().Route()) break; }
	// The car that is picked comes first once somebody has begun with its list.
	if (const FVersion* V = Version(Car); V && Done < Deeds && (Done >= 2 || !Next))
	{
		const TArray<FDeed> List = DeedsOf(Car);
		Out = FTripGoal(); Out.Name = "BucketList"; Out.Title = TEXT("Bucket list"); Out.Now = float(Done); Out.Need = float(Deeds); Out.Kind = "Car"; Out.Thing = Car; Out.Opens = TEXT("Another version: ") + V->Title;
		for (int32 i = 0; i < List.Num(); ++i) if (!IsDone(Car, i)) { Out.What = List[i].What; break; }
		return true;
	}
	if (!Next) return false;
	Out = FTripGoal(); Out.Name = "WrongTurn"; Out.Title = Next->Turn; Out.What = TEXT("Win the wrong turn of ") + Small(TripRoutes::Route(Next->Route).Title); Out.Opens = TEXT("Bad habit: ") + Next->Title; Out.Kind = "Habit"; Out.Thing = Next->Name; Out.Now = 0.f; Out.Need = 1.f;
	return true;
}

FString TripHabits::Line()
{
	const int32 N = Places(); int32 Cars = 0; for (const FVersion& V : Versions) Cars += DoneOf(V.Car) >= Deeds;
	const int32 Won = TurnsWon();
	return FString::Printf(TEXT("%d of %d places taken      "), Taken(), N) + FString::Printf(TEXT("%d of 12 wrong turns won"), Won) + (Won < 12 ? FString::Printf(TEXT("  (%d make room for another habit)"), Won < 4 ? 4 : 12) : FString()) + FString::Printf(TEXT("      %d of %d bucket lists      Each habit pays 10%% more"), Cars, Versions.Num());
}

struct FTripHabits : FTripExtra
{
	virtual FName Name() const override { return "Habits"; }

	// ---- this trip
	float Hard = 0.f, Fast = 0.f, HealthWas = 0.f, Safe = 0.f, NextChest = 0.f, NextSpin = 0.f, SpinLeft = 0.f, Cycle = 0.f, NextPotato = 0.f, PotatoLeft = 0.f, NextHop = 0.f, NextDeed = 0.f, Size = 0.f, FlashFor = 0.f;
	int32 XpKept = 0, ChestsWas = 0, KillsWas = 0, RammedWas = 0, FuseAt = 0, PotatoTo = 0, LevelsOwed = 0, Spun = -1, MoneyWas = 0, Pocket = 0, PlacesPut = 0;
	bool bWild = false, bFresh = true, bPaid = false;
	TArray<bool> Done;
	FRandomStream Dice;

	struct FSpin { const TCHAR* Title; float Lasts; };
	static const TArray<FSpin>& Spins()
	{
		static const TArray<FSpin> Of = { { TEXT("Huge!"), 11.f }, { TEXT("Tiny!"), 10.f }, { TEXT("Free boost!"), 8.f }, { TEXT("Everything hits twice as hard!"), 11.f }, { TEXT("Butterfingers"), 5.f }, { TEXT("Good as new!"), 2.5f }, { TEXT("Three important people"), 3.f }, { TEXT("A present!"), 2.5f }, { TEXT("Hop hop hop"), 7.f }, { TEXT("Somebody dropped their wallet"), 2.5f }, { TEXT("Weapons go wild!"), 7.f } };
		return Of;
	}

	static const FTripRule* Rule(FName What) { return TripDares::RuleNow(What); }

	virtual void Leave() override { *this = FTripHabits(); }

	virtual void Start(ARoadTrip& Trip) override
	{
		*this = FTripHabits();
		Dice.Initialize(Trip.Seed() * 71 + 5);
		Room(Trip);
		for (int32 i = 0; i < TripHabits::Deeds; ++i) Done.Add(TripHabits::IsDone(Trip.Setup.Car, i));
	}

	void Room(ARoadTrip& Trip)
	{
		const FTripRule* R = Rule("Places"); const int32 Want = R ? int32(R->Num(0)) : 0;
		int32& More = Trip.Arms()->Load.MoreWeapons; More += Want - PlacesPut; PlacesPut = Want;
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		if (Size != 0.f) Put("CarSize", Size);
		// People pay to see that.
		if (const FString& With = TripDares::Habits(); !With.IsEmpty() && !With.StartsWith(TEXT("@"))) { int32 N = 1; for (const TCHAR C : With) N += C == TEXT('|'); N -= With.Contains(TEXT("@")); Put("Money", TripHabits::Pays * N); }
	}

	void Grown(ARoadTrip& Trip, float To) { if (Size != To) { Size = To; Trip.Meta.Refresh(Trip); } }

	void Spin(ARoadTrip& Trip, int32 What)
	{
		Spun = What; SpinLeft = Spins()[What].Lasts; FlashFor = 1.f;
		Trip.Say(FString(TEXT("The wheel says   /   ")) + Spins()[What].Title, true); Trip.Noise2D("TripSwap");
		const FVector At = Trip.Car()->GetActorLocation();
		Trip.Fx()->Confetti(At + FVector(0, 0, 160), 30);
		Grown(Trip, What == 0 ? .9f : What == 1 ? -.55f : 0.f);
		if (What == 5) Trip.HealCar(Trip.MaxHealth * .35f);
		if (What == 6) for (int32 i = 0; i < 3; ++i) if (Trip.Crowd()->Alive() < TripSettings::Limit) Trip.Foes.SendElite(Trip);
		if (What == 7) { const FVector2f F = Trip.Ahead(28.f); Trip.Loot()->Drop(FVector(F.X, F.Y, Trip.FloorAt(F)), false); }
		if (What == 9) { const FVector2f F = Trip.Ahead(14.f); Trip.Meta.Money.Burst(Trip, FVector(F.X, F.Y, Trip.FloorAt(F)), 12, 8.f); }
	}

	/** So much of everybody's health within these metres, and the car stays whole. */
	static void Bang(const FVector2f& At, float Metres, float Share, const FLinearColor& Color, float Wait = 0.f)
	{
		FTripPush::FLater L; L.Of = "Habit"; L.Wait = Wait; L.At = At; L.Metres = Metres; L.Share = Share; L.Color = Color;
		TheTripPush().Laters.Add(L);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		const FBuggyState& Car = Trip.Car()->GetState();
		const float Time = Trip.News.RoundSeconds, Power = TripHabits::Strong;
		const bool bHeld = Trip.Moment.HoldLeft > 0.f || Trip.IsPicking();
		if (bFresh) { bFresh = false; XpKept = Trip.Xp; ChestsWas = Trip.Loot()->Opened; KillsWas = Trip.News.Kills; RammedWas = Trip.News.Rammed; HealthWas = Trip.Health; MoneyWas = FMath::FloorToInt(Trip.Meta.Counts().FindRef("Money")); }
		const int32 Kills = Trip.News.Kills - KillsWas, Rams = FMath::Max(Trip.News.Rammed - RammedWas, 0); KillsWas = Trip.News.Kills; RammedWas = Trip.News.Rammed;
		const bool bHit = Trip.Health < HealthWas - Trip.MaxHealth * .004f;
		const float Lost = HealthWas - Trip.Health;
		HealthWas = Trip.Health; FlashFor = FMath::Max(FlashFor - Dt, 0.f);
		Hard = Fast = 0.f;
		Room(Trip);

		if (const FTripRule* R = Rule("Treasure"))
		{
			if (const int32 N = Trip.Loot()->Opened - ChestsWas; N > 0) LevelsOwed += N;
			// What a level costs, and not a star more.
			if (LevelsOwed > 0 && !bHeld && Trip.Xp < Trip.Need()) { --LevelsOwed; Trip.Xp = Trip.Need(); XpKept = 0; }
			else if (Trip.Xp < Trip.Need()) Trip.Xp = FMath::Min(Trip.Xp, XpKept);
			XpKept = FMath::Min(Trip.Xp, XpKept);
			if (NextChest <= 0.f) NextChest = Time + 4.f;
			if (Time >= NextChest && !bHeld)
			{
				NextChest = Time + R->Num(0, 24.f);
				const FVector2f F = Trip.Ahead(Dice.FRandRange(45.f, 80.f), Dice.FRandRange(-45.f, 45.f));
				Trip.Loot()->Drop(FVector(F.X, F.Y, Trip.FloorAt(F)), false, R->Num(0, 24.f) * 2.5f);
			}
		}
		ChestsWas = Trip.Loot()->Opened;

		if (const FTripRule* R = Rule("Comet"))
		{
			const float Top = FMath::Max(Trip.CarInfo.Stats.FindRef("TopSpeed"), 5.f), Pace = float(Car.Velocity.Size2D()) * .01f / Top;
			Hard += FMath::Clamp((Pace - .5f) * 2.f, -.6f, 1.3f) * R->Num(0) * Power;
		}
		if (const FTripRule* R = Rule("Sidewinder")) Fast += Car.bDrifting ? R->Num(0) * Power : -.33f;
		if (const FTripRule* R = Rule("Mood")) Hard += R->Num(0) * Power * (1.f - FMath::Clamp(Trip.Health / FMath::Max(Trip.MaxHealth, 1.f), 0.f, 1.f));
		Safe = bHit ? 0.f : Safe + Dt;
		if (const FTripRule* R = Rule("Streak")) { if (bHit && Shown > .5f) Trip.Noise2D("Denied", .5f); Shown = FMath::Min(Safe / 30.f, 1.f); Hard += R->Num(0) * Power * Shown; }
		const int32 Money = FMath::FloorToInt(Trip.Meta.Counts().FindRef("Money"));
		if (const FTripRule* R = Rule("Purse"))
		{
			Pocket = FMath::Min(Pocket + FMath::Max(Money - MoneyWas, 0), PocketFull);
			if (bHit && Pocket > 0 && Lost > Trip.MaxHealth * .02f) { Pocket = FMath::FloorToInt(Pocket * .8f); FlashFor = .5f; Trip.Noise2D("TripCoin", .6f); }
			Hard += R->Num(0) * Power * Pocket / PocketFull;
		}
		MoneyWas = Money;
		if (const FTripRule* R = Rule("Breath"))
		{
			const float Nap = R->Num(0, 7.f), Wild = R->Num(1, 3.5f);
			if (!bHeld) Cycle += Dt;
			if (Cycle >= Nap + Wild) Cycle -= Nap + Wild;
			const bool bNow = Cycle >= Nap;
			if (bNow != bWild) { bWild = bNow; if (bNow) { Trip.Noise2D("TripWhoosh"); Trip.Fx()->Ring(Trip.Car()->GetActorLocation(), 900.f, FLinearColor(1.f, .6f, .1f), .4f); } }
			Fast += bNow ? 2.1f * Power : -.85f;
		}
		if (const FTripRule* R = Rule("Fangs"); R && Rams > 0 && Trip.Health > 0.f) { Trip.Health = FMath::Min(Trip.Health + Trip.MaxHealth * R->Num(0) * .01f * Power * FMath::Min(Rams, 6), Trip.MaxHealth); HealthWas = Trip.Health; }
		if (const FTripRule* R = Rule("Fuse"))
		{
			FuseAt += Kills;
			const int32 Each = FMath::Max(int32(R->Num(0, 45.f)), 5);
			if (FuseAt >= Each)
			{
				FuseAt = FMath::Min(FuseAt - Each, Each);
				const FVector C = Trip.Car()->GetActorLocation(); const FVector2f Flat(float(C.X), float(C.Y));
				const TArray<FSurfer*> Near = Trip.Crowd()->Gather(Flat, 3200.f);
				if (Near.Num()) Bang(Near[Dice.RandHelper(Near.Num())]->Flat(), 7.f, .55f * Power, FLinearColor(1.f, .55f, .1f));
			}
		}
		if (const FTripRule* R = Rule("Wheel"))
		{
			if (NextSpin <= 0.f) NextSpin = Time + FMath::Min(R->Num(0, 40.f), 15.f);
			if (Time >= NextSpin && !bHeld && !Car.bDrifting) { NextSpin = Time + R->Num(0, 40.f); int32 To = Dice.RandHelper(Spins().Num() - 1); if (To >= Spun) ++To; Spin(Trip, FMath::Min(To, Spins().Num() - 1)); }
		}
		if (SpinLeft > 0.f)
		{
			SpinLeft -= Dt;
			if (Spun == 2) Trip.Car()->AddBoost(Dt * 2.5f);
			if (Spun == 3) Hard += 1.f;
			if (Spun == 4) Fast -= .85f;
			if (Spun == 10) Fast += 1.5f;
			if (Spun == 8 && Time >= NextHop && Car.GroundedWheels >= 3) { NextHop = Time + 1.1f; Trip.Car()->Hop(820.f); Trip.Noise("TripWhoosh", Trip.Car()->GetActorLocation(), .5f, 1.8f); }
			if (SpinLeft <= 0.f) Grown(Trip, 0.f);
		}
		if (const FTripRule* R = Rule("Potato"))
		{
			if (NextPotato <= 0.f) NextPotato = Time + 14.f;
			if (PotatoLeft <= 0.f && Time >= NextPotato && !bHeld)
			{
				PotatoLeft = R->Num(1, 15.f); PotatoTo = int32(R->Num(2, 14.f)); FlashFor = 1.f;
				Trip.Say(FString::Printf(TEXT("Hot potato!   /   Ram %d people to hand it on"), PotatoTo), true); Trip.Noise2D("Denied");
			}
			else if (PotatoLeft > 0.f && !bHeld)
			{
				PotatoTo -= Rams; PotatoLeft -= Dt;
				const FVector C = Trip.Car()->GetActorLocation(); const FVector2f Flat(float(C.X), float(C.Y));
				if (PotatoTo <= 0)
				{
					PotatoLeft = 0.f; NextPotato = Time + R->Num(0, 38.f);
					const FVector2f F = Trip.Ahead(13.f); for (int32 i = 0; i < 3; ++i) Bang(FVector2f(F.X + Dice.FRandRange(-700.f, 700.f), F.Y + Dice.FRandRange(-700.f, 700.f)), 13.f, .8f * Power, FLinearColor(1.f, .4f, .1f), .12f * i);
					Trip.Say(TEXT("Somebody else's problem now"), true); Trip.Noise2D("Win", .6f);
				}
				else if (PotatoLeft <= 0.f)
				{
					PotatoLeft = 0.f; NextPotato = Time + R->Num(0, 38.f); Bang(Flat, 11.f, .4f, FLinearColor(1.f, .3f, .1f));
					Trip.HurtCar(FMath::Min(Trip.MaxHealth * .2f, FMath::Max(Trip.Health - Trip.MaxHealth * .05f, 0.f)) / FMath::Max(Trip.Journey.Level.Hits, .1f), TEXT("Potato"), nullptr);
					Trip.Say(TEXT("It was still hot"), true);
				}
			}
		}

		if ((NextDeed -= Dt) <= 0.f) { NextDeed = .5f; CheckDeeds(Trip); }
	}

	static constexpr int32 PocketFull = 60;
	float Shown = 0.f;

	static bool Counts(const ARoadTrip& Trip) { return TripDares::IsOrdinary() && !HabitBook().Loan.bFair && Trip.Journey.Level.Name != "Easy"; }

	void CheckDeeds(ARoadTrip& Trip)
	{
		if (Done.Num() < TripHabits::Deeds || !TripHabits::IsHere() || !Counts(Trip)) return;
		const FName Car = Trip.Setup.Car;
		const TripHabits::FVersion* V = TripHabits::Version(Car);
		if (!V) return;
		const TArray<TripHabits::FDeed> List = TripHabits::DeedsOf(Car);
		for (int32 i = 0; i < List.Num() && i < Done.Num(); ++i)
		{
			if (Done[i] || Trip.Meta.Counts().FindRef(List[i].Count) < List[i].Amount) continue;
			Done[i] = true;
			HabitBook().SetNote(DeedKey(Car, i), 1.f); HabitBook().SetNote("Habit.News", 1.f);
			Trip.Meta.Count("Deeds", 1.f); Trip.Meta.Count("Money", float(DeedPays));
			const int32 N = TripHabits::DoneOf(Car);
			if (N >= TripHabits::Deeds) { Trip.Meta.Count("BucketLists", 1.f); TripHabits::SetVersion(Car, false); }
			Trip.Say(FString::Printf(TEXT("Bucket list: %d of %d   /   "), N, TripHabits::Deeds) + (N >= TripHabits::Deeds ? TEXT("There is another version of this car now: ") + V->Title : List[i].What), true);
			Trip.Noise2D("LootEpic"); Trip.Fx()->Confetti(Trip.Car()->GetActorLocation() + FVector(0, 0, 180), 50);
		}
	}

	virtual void End(ARoadTrip& Trip) override
	{
		if (!Trip.bWonTrip || bPaid) return;
		bPaid = true;
		if (!Counts(Trip) || TripDares::Running().ToString().StartsWith(TEXT("Stop@"))) return;
		const bool bHard = Trip.Journey.Level.Name == "Hard" || Trip.Journey.Level.Name == "Wipeout";
		Trip.Meta.Count("WonMedium", 1.f);
		if (TripDares::Running().ToString().StartsWith(TEXT("Wrong@"))) Trip.Meta.Count("WonTurn", 1.f);
		// What was on when the trip began, and not what is on now.
		FString With = TripDares::Habits(); if (int32 At; With.FindChar(TEXT('@'), At)) With = With.Left(At);
		if (!With.IsEmpty()) { Trip.Meta.Count("HabitWins", 1.f); if (bHard) Trip.Meta.Count("WonHabit", 1.f); }
		CheckDeeds(Trip);
		TArray<FString> On; With.ParseIntoArray(On, TEXT("|"));
		for (const TripHabits::FIdea& I : TripHabits::Ideas())
		{
			if (TripHabits::IsHad(I) || !On.Contains(I.One.ToString()) || !On.Contains(I.Two.ToString())) continue;
			HabitBook().SetNote(HabitKey(TEXT("Idea."), I.Name), 1.f); Trip.Meta.Count("Ideas", 1.f); Trip.Meta.Count("Money", float(IdeaPays));
			Trip.Say(TEXT("Terrible idea: ") + I.Title + TEXT("   /   These two share one place from now on"), true);
		}
	}

	void Win(ARoadTrip& Trip, const FTripDare& D)
	{
		const FHabit* H = TripHabits::All().FindByPredicate([&D](const FHabit& X) { return X.Route == D.Route; });
		if (!H || !D.Name.ToString().StartsWith(TEXT("Wrong@")) || TripHabits::IsTurnWon(*H)) return;
		const int32 Were = TripHabits::Places();
		HabitBook().SetNote(HabitKey(TEXT("Habit.Has."), H->Name), 1.f); HabitBook().SetNote("Habit.News", 1.f);
		Trip.Meta.Count("WrongTurns", 1.f); Trip.Meta.Count("Money", float(TurnPays));
		Trip.Say(TEXT("New bad habit: ") + H->Title + (TripHabits::Places() > Were ? FString::Printf(TEXT("   /   And room for %d at once"), TripHabits::Places()) : TEXT("   /   ") + H->What), true);
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		const TPair<const TCHAR*, float> All[] = { { TEXT("habitSafe"), Safe }, { TEXT("habitChest"), NextChest }, { TEXT("habitSpin"), NextSpin }, { TEXT("habitCycle"), Cycle }, { TEXT("habitPotato"), NextPotato }, { TEXT("habitPocket"), float(Pocket) }, { TEXT("habitOwed"), float(LevelsOwed) }, { TEXT("habitFuse"), float(FuseAt) } };
		for (const auto& A : All) Out.SetNumberField(A.Key, A.Value);
		Out.SetBoolField(TEXT("habitPaid"), bPaid);
	}
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		const auto Num = [&From](const TCHAR* Of) { double V = 0.; From.TryGetNumberField(Of, V); return float(V); };
		Safe = Num(TEXT("habitSafe")); NextChest = Num(TEXT("habitChest")); NextSpin = Num(TEXT("habitSpin")); Cycle = Num(TEXT("habitCycle")); NextPotato = Num(TEXT("habitPotato")); Pocket = int32(Num(TEXT("habitPocket"))); LevelsOwed = int32(Num(TEXT("habitOwed"))); FuseAt = int32(Num(TEXT("habitFuse")));
		From.TryGetBoolField(TEXT("habitPaid"), bPaid); bFresh = true; Room(Trip);
	}

	virtual void Paint(const FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		if (!TripHabits::bShow) return;
		struct FBar { FString Say; float Full; FLinearColor Color; };
		TArray<FBar, TInlineAllocator<4>> Bars;
		if (Rule("Comet")) Bars.Add({ TEXT("Speed is power"), FMath::Clamp(float(Trip.Car()->GetState().Velocity.Size2D()) * .01f / FMath::Max(Trip.CarInfo.Stats.FindRef("TopSpeed"), 5.f), 0.f, 1.f), Mustard });
		if (const FTripRule* R = Rule("Breath")) { const float Nap = R->Num(0, 7.f), Wild = R->Num(1, 3.5f); Bars.Add(bWild ? FBar{ TEXT("Wild!"), 1.f - (Cycle - Nap) / Wild, Red } : FBar{ TEXT("Breathing in"), Cycle / Nap, Teal }); }
		if (Rule("Streak")) Bars.Add({ Shown >= 1.f ? TEXT("Perfect!") : TEXT("Not a scratch"), Shown, Mustard });
		if (Rule("Purse")) Bars.Add({ FString::Printf(TEXT("%d coins in your pocket"), Pocket), float(Pocket) / PocketFull, FlashFor > 0.f ? Red : Mustard });
		if (Rule("Mood")) { const float Bad = 1.f - FMath::Clamp(Trip.Health / FMath::Max(Trip.MaxHealth, 1.f), 0.f, 1.f); Bars.Add({ Bad < .2f ? TEXT("Mood: fine") : Bad < .5f ? TEXT("Mood: grumpy") : Bad < .8f ? TEXT("Mood: bad") : TEXT("Mood: leave me alone"), Bad, Red }); }
		if (const FTripRule* R = Rule("Wheel")) Bars.Add(SpinLeft > 0.f && Spun >= 0 ? FBar{ Spins()[Spun].Title, SpinLeft / Spins()[Spun].Lasts, Mustard } : FBar{ TEXT("Next spin"), 1.f - FMath::Clamp((NextSpin - Trip.News.RoundSeconds) / R->Num(0, 40.f), 0.f, 1.f), Teal });
		if (const FTripRule* R = Rule("Fuse")) Bars.Add({ TEXT("Next one pops"), FMath::Min(FuseAt / FMath::Max(R->Num(0, 45.f), 1.f), 1.f), Mustard });
		if (const FTripRule* R = Rule("Potato"); R && PotatoLeft > 0.f) Bars.Add({ FString::Printf(TEXT("Hot potato: ram %d"), FMath::Max(PotatoTo, 0)), PotatoLeft / R->Num(1, 15.f), Red });
		if (const FTripRule* R = Rule("Treasure")) Bars.Add({ TEXT("Next chest"), 1.f - FMath::Clamp((NextChest - Trip.News.RoundSeconds) / R->Num(0, 24.f), 0.f, 1.f), Teal });
		if (Bars.IsEmpty()) return;
		const FVector2f Plate(300.f, 16.f + 46.f * Bars.Num()), At(30.f, TripExtras::PlaceLeft(Plate.Y));
		TripExtras::Cover(At, Plate);
		P.Plate(EPlate::Navy, At, Plate);
		for (int32 i = 0; i < Bars.Num(); ++i)
		{
			const FVector2f B = At + FVector2f(16.f, 9.f + 46.f * i);
			P.Text(Bars[i].Say, B, EFont::ExtraBold, Fit(Bars[i].Say, EFont::ExtraBold, 20.f, 268.f), Cream);
			P.Bar(B + FVector2f(0.f, 25.f), { 268.f, 13.f }, FMath::Clamp(Bars[i].Full, 0.f, 1.f), Bars[i].Color, 5, true);
		}
	}

	// ---------------------------------------------------------------- the page

	static FString CarIcon(FName Car) { return Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Car); }

	struct FPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("Bad habits"), TEXT("Wrong turns"), TEXT("Bucket lists"), TEXT("Terrible ideas") }; }
		virtual int32 Columns() const override { return 5; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			if (Filter == 2)
			{
				for (const FTripChoice& C : HabitBook().Cars())
				{
					const TripHabits::FVersion* V = TripHabits::Version(C.Name); if (!V) continue;
					FTripTile T; T.Name = C.Name; T.Title = C.Title; T.bCar = true; T.Icon = CarIcon(C.Name); T.bOpen = C.bOpen; T.How = C.How; T.Now = C.Now; T.Need = C.Need;
					T.Level = TripHabits::DoneOf(C.Name); T.Most = TripHabits::Deeds; T.bPicked = TripHabits::IsVersionOn(C.Name);
					const bool bDone = T.Level >= T.Most || !TripSettings::bChallenges;
					T.What = bDone ? V->Title + TEXT(": ") + V->What : FString::Printf(TEXT("All five bring another version of it: %s"), *V->Title);
					const TArray<TripHabits::FDeed> List = TripHabits::DeedsOf(C.Name);
					if (!bDone) for (int32 i = 0; i < List.Num(); ++i) T.What += (TripHabits::IsDone(C.Name, i) ? TEXT("\nDone: ") : TEXT("\n")) + List[i].What;
					Out.Add(T);
				}
				return Out;
			}
			if (Filter == 3)
			{
				for (const TripHabits::FIdea& I : TripHabits::Ideas())
				{
					const FHabit* A = TripHabits::Find(I.One); const FHabit* B = TripHabits::Find(I.Two); if (!A || !B) continue;
					FTripTile T; T.Name = I.Name; T.Title = I.Title; T.Icon = I.Icon; T.bDisc = true; T.Color = Hex(0xB8860B); T.bPicked = TripHabits::IsHad(I);
					T.What = A->Title + TEXT(" and ") + Small(B->Title) + TEXT("\n") + I.What + (T.bPicked ? TEXT("\nThese two share one place") : TEXT("\nWin with both on and they share one place from then on"));
					const bool bA = TripHabits::Has(*A), bB = TripHabits::Has(*B);
					if (!bA || !bB) { T.bOpen = false; T.How = TEXT("Get ") + (bA ? FString() : Small(A->Title)) + (!bA && !bB ? TEXT(" and ") : TEXT("")) + (bB ? FString() : Small(B->Title)) + TEXT(" first"); T.Now = float(bA + bB); T.Need = 2.f; }
					Out.Add(T);
				}
				return Out;
			}
			for (const FHabit& H : TripHabits::All())
			{
				if (Filter == 1 && H.Route.IsNone()) continue;
				FTripTile T; T.Name = H.Name; T.Icon = H.Icon; T.bDisc = true; T.Color = Hex(Filter == 1 ? 0x8A2BA8 : H.Route.IsNone() ? 0x2F7DB8 : 0xC8361F);
				const FString Road = H.Route.IsNone() ? FString() : TripRoutes::Route(H.Route).Title;
				if (Filter == 1)
				{
					T.Title = H.Turn; T.What = Road + TEXT("\n") + H.TurnWhat + TEXT("\nYou win the bad habit ") + H.Title; T.bPicked = TripHabits::IsTurnWon(H);
					if (!TripHabits::IsTurnOpen(H)) { T.bOpen = false; T.How = TEXT("Win ") + Small(Road) + TEXT(" on medium"); }
					Out.Add(T); continue;
				}
				T.Title = H.Title; T.What = H.What;
				if (TripHabits::Has(H))
				{
					T.bPicked = TripHabits::IsOn(H);
					if (TripHabits::IsNature(H)) { T.Note = TEXT("Free"); T.What += TEXT("\nSecond nature by now. It takes no place"); }
					else if (!H.Route.IsNone()) T.What += FString::Printf(TEXT("\nDo detour step %d of "), TripHabits::NatureStep) + Small(Road) + TEXT(" and it takes no place");
				}
				else if (!H.Route.IsNone()) { T.bOpen = false; T.How = TEXT("Win the wrong turn of ") + Small(Road) + TEXT(": ") + H.Turn; }
				else
				{
					T.Note = Number(H.Price); T.bCosts = true; T.bFaint = HabitBook().Money() < H.Price;
					if (T.bFaint) T.What += FString::Printf(TEXT("\n\n%s gas money is still missing"), *Number(H.Price - HabitBook().Money()));
				}
				Out.Add(T);
			}
			return Out;
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			if (Tile.bCar) { if (!Tile.bOpen || Verb(Tile).IsEmpty()) return false; TripHabits::SetVersion(Tile.Name, !Tile.bPicked); return true; }
			if (const TripHabits::FIdea* I = IdeaOf(Tile.Name))
			{
				if (!Tile.bOpen || Verb(Tile).IsEmpty()) return false;
				for (const FHabit& X : TripHabits::All()) if (!TripHabits::IsNature(X)) TripHabits::Turn(X, false);
				for (const FName N : { I->One, I->Two }) if (const FHabit* X = TripHabits::Find(N); X && !TripHabits::IsOn(*X)) TripHabits::Turn(*X, true);
				return true;
			}
			const FHabit* H = TripHabits::Find(Tile.Name);
			if (!H || !Tile.bOpen) return false;
			if (IsTurn(Tile, *H)) { TripDares::Want(TripHabits::NameOf(*H)); Trip.Pages.Again(Trip); return true; }
			if (TripHabits::Has(*H)) return TripHabits::Turn(*H, !Tile.bPicked);
			return TripHabits::Buy(*H);
		}
		static const TripHabits::FIdea* IdeaOf(FName Name) { return TripHabits::Ideas().FindByPredicate([Name](const TripHabits::FIdea& I) { return I.Name == Name; }); }
		static bool IsTurn(const FTripTile& Tile, const FHabit& H) { return !H.Route.IsNone() && Tile.Title == H.Turn; }
		virtual FString Verb(const FTripTile& Tile) const override
		{
			if (!Tile.bOpen) return FString();
			if (Tile.bCar) return Tile.Level >= Tile.Most || !TripSettings::bChallenges ? (Tile.bPicked ? TEXT("The usual one") : TEXT("Drive this version")) : FString();
			if (const TripHabits::FIdea* I = IdeaOf(Tile.Name)) { const FHabit* A = TripHabits::Find(I->One); const FHabit* B = TripHabits::Find(I->Two); return !A || !B || (TripHabits::IsOn(*A) && TripHabits::IsOn(*B)) || (TripHabits::Places() < 2 && !Tile.bPicked && !TripHabits::IsNature(*A) && !TripHabits::IsNature(*B)) ? FString() : FString(TEXT("Switch both on")); }
			const FHabit* H = TripHabits::Find(Tile.Name); if (!H) return FString();
			if (IsTurn(Tile, *H)) return TEXT("Take the wrong turn");
			if (!TripHabits::Has(*H)) return TEXT("Buy it for ") + Number(H->Price);
			return Tile.bPicked ? TEXT("Behave") : TripHabits::Taken(H->Name) > TripHabits::Places() && TripHabits::Places() > 1 ? FString() : FString(TEXT("Switch it on"));
		}
		virtual bool CanDriveOff(int32 Filter) const override { return true; }
		virtual FString Line() const override { return TripHabits::Line(); }
	} Pages;
	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Habits && TripHabits::All().Num() ? &Pages : nullptr; }
};

namespace { FTripHabits& Mine() { static FTripHabits One; return One; } }
FTripExtra& TheTripHabits() { return Mine(); }
float TripHabits::Harder() { return Mine().Hard; }
float TripHabits::Faster() { return Mine().Fast; }
void TripHabits::Won(ARoadTrip& Trip, const FTripDare& D) { Mine().Win(Trip, D); }

namespace
{
	FTunePageMaker HabitsTunePage(TEXT("Survival bad habits"), 56, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		const auto Titles = [] { TArray<FString> Out; for (const FHabit& H : TripHabits::All()) Out.Add(H.Title + TEXT(" / ") + H.What); return Out; };
		P.Choice(TEXT("Try this bad habit right now (Enter)"), NAME_None, Titles, [] { return TryHabit; }, [](int32 I) { TryHabit = I; })
			.OnEnter([Me] { ARoadTrip* T = ARoadTrip::In(Me->World()); if (!T || !TripHabits::All().IsValidIndex(TryHabit)) return; const FHabit& H = TripHabits::All()[TryHabit]; TripDares::TryNow(*T, H.Rules, H.Stats); Me->Say(H.Title + TEXT(" is on")); }).When(OnTrip);
		P.Action(TEXT("Try the other version of this car right now"), [Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) if (const TripHabits::FVersion* V = TripHabits::Version(FTripMeta::OnRoad(*T))) { TripDares::TryNow(*T, V->Rules, V->Stats); Me->Say(V->Title + TEXT(" is on")); } }).When(OnTrip);
		P.Action(TEXT("Stop what was tried here"), [Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) TripDares::TryNow(*T, {}, {}); }).When(OnTrip);
		P.Choice(TEXT("Take this wrong turn (Enter)"), NAME_None, [] { TArray<FString> Out; for (const FHabit& H : TripHabits::All()) if (!H.Route.IsNone()) Out.Add(H.Turn + TEXT(" / ") + H.TurnWhat); return Out; }, [] { return TryTurn; }, [](int32 I) { TryTurn = I; })
			.OnEnter([Me] { if (!ARoadTrip::In(Me->World())) return; int32 N = 0; for (const FHabit& H : TripHabits::All()) if (!H.Route.IsNone() && N++ == TryTurn) { TripDares::Want(TripHabits::NameOf(H)); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); return; } }).When(OnTrip);
		P.Number(TEXT("How much habits do"), TEXT("x"), "TripHabitPower", .1, 0, 3, 1, [] { return TripHabits::Strong; }, [](double V) { TripHabits::Strong = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("More habits at once"), TEXT(""), "TripHabitPlaces", 1, 0, 5, 0, [] { return float(TripHabits::MorePlaces); }, [](double V) { TripHabits::MorePlaces = int32(V); }).Starts(0).EveryCar();
		P.Switch(TEXT("Habits show what they're doing"), "TripHabitPlate", [] { return TripHabits::bShow; }, [](bool b) { TripHabits::bShow = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Get all bad habits"), [] { for (const FHabit& H : TripHabits::All()) HabitBook().SetNote(HabitKey(TEXT("Habit.Has."), H.Name), 1.f); }, [] { int32 N = 0; for (const FHabit& H : TripHabits::All()) N += TripHabits::Has(H); return FString::Printf(TEXT("%d of %d"), N, TripHabits::All().Num()); }).Live();
		P.Action(TEXT("Finish the bucket list of the picked car"), [] { for (int32 i = 0; i < TripHabits::Deeds; ++i) HabitBook().SetNote(DeedKey(HabitBook().Car(), i), 1.f); }, [] { return FString::Printf(TEXT("%d of %d"), TripHabits::DoneOf(HabitBook().Car()), TripHabits::Deeds); }).Live();
		P.Action(TEXT("Forget habits, wrong turns and bucket lists"), [] { HabitBook().Prune([](FName K) { const FString S = K.ToString(); return S.StartsWith(TEXT("Habit.")) || S.StartsWith(TEXT("Deed.")) || S.StartsWith(TEXT("Version.")) || S.StartsWith(TEXT("Idea.")); }); }).Live();
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
