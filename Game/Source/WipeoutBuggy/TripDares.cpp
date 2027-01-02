// Dares: odd trips with rules of their own, and extra luggage: things to switch on before an ordinary trip that make it harder and pay more.
// The dares are in data/trip_dares.csv and the luggage in data/trip_luggage.csv. Both are made of the same rules:
//   Unarmed                 no weapons and no effects
//   Only A B                no other weapons than these
//   Card Name [level]       something that is there from the start: a weapon, effect, stunt, souvenir or rule
//   Levels 12               so many levels to begin with
//   Glass .2                never more health than this share
//   Fast 45                 slower than this for three seconds hurts
//   Air 5, Drift 6          longer than this without a jump or a drift hurts
//   Hops 7                  the car hops by itself after so many seconds on the ground
//   Gentle .015             everybody the car drives into costs this share of its health
//   Fuel 35 .03             a tank in seconds, and how much each beaten surfer adds
//   Swap 25                 all weapons turn into others every so many seconds
//   Grow .2                 the car gets so much bigger every minute
//   Bosses 50               a boss every so many seconds
//   Boss Name 30            this one after so many seconds
//   Pairs, NoRolls          every boss brings a second one, and no card can be rolled or thrown out
//   Elites 50               somebody important every so many seconds
//   Toll .15                every new land costs this share of a full car
//   Rust .0016              the car loses this share every second, down to a third
// Trips of the day, detours and the stops of a vacation are made of them too, see TripRules.h.
#include "TripDares.h"
#include "Barefoot.h"
#include "TripOwnRoute.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripDaily.h"
#include "TripDetours.h"
#include "TripExtras.h"
#include "TripHabits.h"
#include "TripRules.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TripVacation.h"
#include "TunePanel.h"

using namespace TripSigns;

TArray<FTripRule> TripRules::In(const FString& Text)
{
	TArray<FTripRule> Out;
	TArray<FString> Each; Text.ParseIntoArray(Each, TEXT("|"));
	for (const FString& E : Each)
	{
		TArray<FString> Words; E.ParseIntoArray(Words, TEXT(" "));
		if (Words.IsEmpty() || Words[0] == TEXT("None")) continue;
		FTripRule R; R.What = FName(*Words[0]); Words.RemoveAt(0); R.Args = MoveTemp(Words); Out.Add(MoveTemp(R));
	}
	return Out;
}

namespace
{
	using FDare = FTripDare;

	const TArray<FDare>& Dares()
	{
		static TArray<FDare> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_dares.csv"), [](const FDataRow& R)
		{
			FDare D;
			D.Name = FName(*R.Cells[0]); D.Title = R.Text("DisplayName"); D.What = R.Text("What"); D.Needs = R.Int("Needs");
			D.Route = R.Name("Route"); D.Level = R.Name("Level"); D.Car = R.Name("Car"); D.Driver = R.Name("Driver");
			D.Icon = R.Text("Icon"); D.Count = R.Name("Count"); D.Amount = FMath::Max(R.Num("Amount"), .01f); D.Limit = R.Num("Limit") * 60.f;
			D.Trophy = R.Text("Trophy"); D.Prize = R.Name("Prize"); D.Value = R.Num("Value"); D.PrizeWhat = R.Text("PrizeWhat");
			D.Rules = TripRules::In(R.Text("Rules")); D.Stats = TripRules::In(R.Text("Stats"));
			Out.Add(D);
		});
		return Out;
	}
	const FName Bare("Barefoot");
	const FDare* Find(FName Name)
	{
		if (Name.IsNone()) return nullptr;
		static TMap<FName, TSharedPtr<FDare>> Made;
		if (const TSharedPtr<FDare>* Has = Made.Find(Name)) return Has->Get();
		if (const FDare* D = Dares().FindByPredicate([Name](const FDare& X) { return X.Name == Name; })) return D;
		const TSharedPtr<FDare> D = MakeShared<FDare>(); D->Name = Name;
		// An ordinary trip with nothing from the shop, no steps and no trophies.
		if (Name == Bare) { D->bFair = D->bWhole = true; D->Title = TEXT("Barefoot"); }
		else if (!TripDaily::Make(Name, *D) && !TripDetours::Make(Name, *D) && !TripHabits::Make(Name, *D) && !TripVacation::Make(Name, *D)) return nullptr;
		Made.Add(Name, D);
		return D.Get();
	}

	FTripBook::FLoan LoanOf(const FDare* D)
	{
		FTripBook::FLoan L;
		if (D) { L.Dare = D->Name; L.Car = D->Car; L.Driver = D->Driver; L.Route = D->Route; L.Level = D->Level; L.Gun = D->Gun; L.Seed = D->Seed; L.bFair = D->bFair; L.bOwn = D->bWhole; }
		return L;
	}

	struct FBag { FName Name; FString Title, What, Icon; float Pay = 0.f; TArray<FTripRule> Rules, Stats; FName Key() const { return FName(*(TEXT("Luggage.") + Name.ToString())); } };
	const TArray<FBag>& Bags()
	{
		static TArray<FBag> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_luggage.csv"), [](const FDataRow& R)
		{
			Out.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), R.Text("What"), R.Text("Icon"), R.Num("Pay"), TripRules::In(R.Text("Rules")), TripRules::In(R.Text("Stats")) });
		});
		return Out;
	}

	bool IsMet(const FDare& D) { return FTripBook::Get().Total(D.Key()) > 0.f; }
	int32 HowManyMet() { int32 N = 0; for (const FDare& D : Dares()) N += IsMet(D); return N; }
	bool IsPacked(const FBag& B) { return FTripBook::Get().Note(B.Key()) > 0.f; }
	FString Percent(float Share) { return FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Share * 100.f)); }

	/** Trophies have a color by what they're good for, so that the shelf is no wall of the same star. */
	FLinearColor ColorOf(FName Stat)
	{
		static const TMap<FName, FLinearColor> Of = { { "Ram", Hex(0xB23A2A) }, { "Damage", Hex(0xC8361F) }, { "BossDamage", Hex(0x8A2BA8) }, { "MaxHealth", Hex(0x3C8F3F) }, { "Regen", Hex(0x3C8F3F) }, { "DamageTaken", Hex(0x4A6FA5) }, { "Luck", Hex(0x2E9B6B) }, { "Money", Hex(0xB8860B) }, { "TopSpeed", Hex(0xD9620F) }, { "BoostRefill", Hex(0xD9620F) }, { "AirDamage", Hex(0x2FA5B5) }, { "Stunts", Hex(0xC457A0) } };
		const FLinearColor* C = Of.Find(Stat); return C ? *C : Hex(0x2F7DB8);
	}

	int32 TestDare = 0;
}

struct FTripDares : FTripExtra
{
	virtual FName Name() const override { return "Dares"; }

	// ---- this trip
	FName Mine;
	TArray<FTripRule> Rules, Extra;
	/** What is on in this trip, see TripHabits::On, and how many of the rules and numbers are only tried from the F1 menu. */
	FString Habits;
	int32 TriedRules = 0, TriedStats = 0;
	/** Trophies that were on the shelf when the trip began. */
	TMap<FName, float> Won;
	float Pay = 0.f;
	bool bMet = false, bLate = false, bPaid = false;
	int32 Medal = 0, LandsWas = 1;
	float NextElite = 0.f, From = 0.f, Began = 0.f;
	float SlowFor = 0.f, GroundFor = 0.f, StraightFor = 0.f, Fuel = 0.f, FuelMost = 0.f, NextSwap = 0.f, Hurt = 0.f, NextHurt = 0.f, GrownAt = 0.f, NextBoss = 0.f;
	int32 RammedWas = 0, KillsWas = 0, PairFor = 0, LevelsLeft = 0;
	bool bCalled = false;
	FString Shout;

	const FTripRule* Rule(FName What) const { return Rules.FindByPredicate([What](const FTripRule& R) { return R.What == What; }); }

	void Take(const FDare* D, FName Route, const FString& With)
	{
		*this = FTripDares();
		const FTripBook& Book = FTripBook::Get();
		if (!D || !D->bFair) for (const FDare& One : Dares()) if (IsMet(One)) Won.FindOrAdd(One.Prize) += One.Value;
		if (D) { Mine = D->Name; Rules = D->Rules; Extra = D->Stats; }
		if (D && !D->bWhole) return;
		if (!D || !D->bFair) { Habits = With; TripHabits::Pack(Habits, Rules, Extra); }
		// An own route brings one along, and the route itself pays for it.
		const FName Trouble = D ? FName() : TripOwnRoute::Trouble(Route);
		if (!Trouble.IsNone()) for (const FBag& B : Bags()) if (B.Name == Trouble) { Rules.Append(B.Rules); Extra.Append(B.Stats); }
		if (!Book.IsOpen("Feature", "Luggage")) return;
		for (const FBag& B : Bags()) if (B.Name != Trouble && IsPacked(B)) { Rules.Append(B.Rules); Extra.Append(B.Stats); Pay += B.Pay; }
	}

	/** F1. */
	void Try(ARoadTrip& Trip, const TArray<FTripRule>& More, const TArray<FTripRule>& Numbers)
	{
		Rules.SetNum(Rules.Num() - TriedRules); Extra.SetNum(Extra.Num() - TriedStats);
		Rules.Append(More); Extra.Append(Numbers); TriedRules = More.Num(); TriedStats = Numbers.Num();
		if (const FTripRule* R = More.Num() ? Rule("Levels") : nullptr) LevelsLeft = int32(R->Num(0));
		if (More.Num() && Rule("Unarmed")) { Trip.Weapons->Load.Clear(); Trip.Weapons->Refresh(); }
		Trip.Meta.Refresh(Trip);
	}

	virtual void Leave() override { *this = FTripDares(); }

	virtual void Start(ARoadTrip& Trip) override
	{
		const FDare* D = Find(FTripBook::Get().Loan.Dare);
		Take(D, Trip.Journey.Route.Name, TripHabits::On(Trip.Setup.Car));
		// Some cars begin with a weapon that needs a hand, and nobody has bought anything here.
		if (D && D->bFair && Trip.Weapons->Load.Weapons.Num()) Trip.Weapons->Load.Weapons[0].Level = FMath::Max(Trip.Weapons->Load.Weapons[0].Level, 2);
		if (const FTripRule* R = Rule("Fuel")) Fuel = FuelMost = R->Num(0, 30.f);
		if (const FTripRule* R = Rule("Levels")) LevelsLeft = int32(R->Num(0));
		if (Rule("NoRolls")) Trip.Meta.Rolls = Trip.Meta.Throws = 0;
		FLoadout& Load = Trip.Weapons->Load;
		if (Rule("Unarmed")) Load.Clear();
		for (const FTripRule& R : Rules)
		{
			if (R.What == "Only") { for (const FCarried& C : TArray<FCarried>(Load.Weapons)) if (!Allows(C.Name)) Load.Give(C.Name, 0); }
			else if (R.What == "Card" && R.Args.Num())
			{
				const FName Card(*R.Args[0]);
				if (TripCards::Find(Card)) Trip.Meta.Give(Trip, Card); else Load.Give(Card, FMath::Max(int32(R.Num(1, 1.f)), 1));
			}
		}
	}

	virtual bool Allows(FName Card) const override
	{
		if (Rules.IsEmpty()) return true;
		const bool bGun = FGameData::Get().TripTable(TEXT("weapons")).Find(Card) != nullptr, bEffect = !bGun && FGameData::Get().Table(TEXT("effects")).Find(Card) != nullptr;
		if (!bGun && !bEffect) return true;
		if (Rule("Unarmed")) return false;
		const FTripRule* Only = Rule("Only");
		return !Only || bEffect || Only->Args.Contains(Card.ToString());
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		for (const TPair<FName, float>& S : Won) Put(S.Key, S.Value);
		for (const FTripRule& S : Extra) Put(S.What, S.Num(0));
		if (Pay > 0.f) Put("Money", Pay);
		if (const FTripRule* R = Rule("Grow")) Put("CarSize", R->Num(0) * GrownAt);
	}

	/** In shares of the whole car. Twice a second, or the screen would never stop shaking. */
	void Costs(float Share) { Hurt += Share; }

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		const FDare* D = Find(Mine);
		if (Rules.IsEmpty() && !D) return;
		const FBuggyState& Car = Trip.Buggy->GetState();
		const float Time = Trip.News.RoundSeconds, Kmh = float(Car.Velocity.Size2D()) * .036f;
		Shout.Reset();
		if (const FTripRule* R = Rule("Fast"))
		{
			SlowFor = Time < 6.f || Kmh >= R->Num(0) || Trip.Moment.HoldLeft > 0.f ? 0.f : SlowFor + Dt;
			if (SlowFor > .8f) Shout = TEXT("Faster!");
			if (SlowFor > 3.f) Costs(.05f * Dt);
		}
		if (const FTripRule* R = Rule("Air"))
		{
			GroundFor = Time < 6.f || Car.GroundedWheels == 0 ? 0.f : GroundFor + Dt;
			if (GroundFor > R->Num(0) - 1.5f) Shout = TEXT("Jump!");
			if (GroundFor > R->Num(0)) Costs(.06f * Dt);
		}
		if (const FTripRule* R = Rule("Hops"))
		{
			GroundFor = Time < 4.f || Car.GroundedWheels < 3 || Trip.Moment.HoldLeft > 0.f ? 0.f : GroundFor + Dt;
			if (GroundFor > R->Num(0)) { GroundFor = 0.f; Trip.Car()->Hop(900.f); Trip.Noise("TripWhoosh", Trip.Car()->GetActorLocation(), .6f, 1.7f); }
		}
		if (const FTripRule* R = Rule("Drift"))
		{
			StraightFor = Time < 6.f || Car.bDrifting ? 0.f : StraightFor + Dt;
			if (StraightFor > R->Num(0) - 1.5f) Shout = TEXT("Drift!");
			if (StraightFor > R->Num(0)) Costs(.06f * Dt);
		}
		if (const FTripRule* R = Rule("Gentle"); R && Trip.News.Rammed > RammedWas) { Costs(R->Num(0) * FMath::Min(Trip.News.Rammed - RammedWas, 6)); if (Time > 1.f) Shout = TEXT("Ouch!"); }
		RammedWas = Trip.News.Rammed;
		if (const FTripRule* R = Rule("Fuel"))
		{
			Fuel = FMath::Min(Fuel - Dt + R->Num(1) * (Trip.News.Kills - KillsWas), FuelMost);
			if (Fuel < 8.f) Shout = TEXT("Fuel!");
			if (Fuel <= 0.f) { Fuel = 0.f; Costs(.1f * Dt); }
		}
		KillsWas = Trip.News.Kills;
		if (const FTripRule* R = Rule("Glass")) Trip.Health = FMath::Min(Trip.Health, Trip.MaxHealth * R->Num(0));
		if (const FTripRule* R = Rule("Grow"); R && Time / 60.f > GrownAt + .25f) { GrownAt = Time / 60.f; Trip.Meta.Refresh(Trip); }
		if (const FTripRule* R = Rule("Swap"))
		{
			if (NextSwap <= 0.f) NextSwap = Time + R->Num(0);
			if (Time >= NextSwap && !Trip.IsPicking()) { NextSwap = Time + R->Num(0); Swap(Trip); }
		}
		if (LevelsLeft > 0 && Time > .5f && Trip.Xp < Trip.Need()) { --LevelsLeft; Trip.Xp = Trip.Need(); }
		if (const FTripRule* R = Rule("Bosses"); R && LevelsLeft <= 0)
		{
			if (NextBoss <= 0.f) NextBoss = Time + R->Num(0) * .5f;
			if (Trip.BossId) NextBoss = FMath::Max(NextBoss, Time + 6.f);
			else if (Time >= NextBoss && Trip.Moment.HoldLeft <= 0.f) { NextBoss = Time + R->Num(0); Trip.SkipToBoss(); }
		}
		if (const FTripRule* R = Rule("Boss"); R && !bCalled && R->Args.Num() && Time >= R->Num(1) && !Trip.BossId) { bCalled = true; Trip.CallBoss(FName(*R->Args[0])); }
		if (Rule("Pairs"))
		{
			if (Trip.BossId && PairFor != Trip.BossId) { PairFor = Trip.BossId; Trip.Foes.SendBoss(Trip, 70.f); }
		}
		if (const FTripRule* R = Rule("Elites"))
		{
			if (NextElite <= 0.f) NextElite = Time + R->Num(0);
			if (Time >= NextElite && !Trip.IsPicking()) { NextElite = Time + R->Num(0); if (Trip.Surfers->Alive() < TripSettings::Limit) Trip.Foes.SendElite(Trip); }
		}
		if (const FTripRule* R = Rule("Toll"); R && Trip.Journey.Lands.Num() > LandsWas)
		{
			Trip.Health = FMath::Min(Trip.Health, FMath::Max(Trip.Health - Trip.MaxHealth * R->Num(0), Trip.MaxHealth * .1f));
			Trip.Say(FString::Printf(TEXT("Toll booth   /   That's %d%% of a car, please"), FMath::RoundToInt(R->Num(0) * 100.f)), true);
			Trip.Noise2D("Denied");
		}
		LandsWas = Trip.Journey.Lands.Num();
		if (const FTripRule* R = Rule("Rust"); R && Trip.Health > Trip.MaxHealth / 3.f && Trip.Moment.HoldLeft <= 0.f) Trip.Health -= Trip.MaxHealth * R->Num(0) * Dt;
		if (Hurt > 0.f && Time >= NextHurt) { NextHurt = Time + .5f; Trip.HurtCar(Hurt * Trip.MaxHealth, TEXT("Dare"), nullptr); Hurt = 0.f; }
		if (!D || D->bWhole || bMet || bLate || Trip.IsOver()) return;
		while (D->Medals.IsValidIndex(Medal) && Now(Trip, *D) >= D->Medals[Medal])
		{
			++Medal;
			if (Medal >= D->Medals.Num()) break;
			Trip.Say(TripDaily::MedalTitle(Medal) + TEXT("!   /   ") + TripDaily::MedalTitle(Medal + 1) + (D->Count == "Minutes" ? FString::Printf(TEXT(" at %d minutes"), FMath::RoundToInt(D->Medals[Medal])) : FString::Printf(TEXT(" for %d bosses"), FMath::RoundToInt(D->Medals[Medal]))), true);
			Trip.Noise2D("TripGoal");
			Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 40);
		}
		if (Now(Trip, *D) - From >= D->Amount) Meet(Trip, *D);
		else if (D->Limit > 0.f && Time >= D->Limit) { bLate = true; Trip.bAtFinish = true; Trip.Noise2D("Denied"); }
	}

	static float Now(const ARoadTrip& Trip, const FDare& D) { return D.Count == "King" ? float(Trip.bWonTrip) : Trip.Meta.Counts().FindRef(D.Count); }

	void Meet(ARoadTrip& Trip, const FDare& D)
	{
		bMet = true;
		if (D.Medals.IsEmpty() && !D.bStop)
		{
			Trip.Meta.Count(D.Key(), 1.f);
			if (!IsMet(D)) Trip.Meta.Count("Dares", 1.f);
		}
		Trip.Noise2D(D.bStop ? "trip_stop_sign" : "Win");
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 90);
		Trip.bAtFinish = true;
	}

	/** Every weapon turns into one the car doesn't have, at the same level. */
	void Swap(ARoadTrip& Trip)
	{
		FLoadout& Load = Trip.Weapons->Load;
		TArray<FName> Can;
		for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows)
			if (const FName N(*R.Cells[0]); R.Text("Kind") != TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(N) && !Load.WeaponLevel(N) && Allows(N)) Can.Add(N);
		const TArray<FCarried> Were = Load.Weapons;
		for (const FCarried& C : Were) Load.Give(C.Name, 0);
		for (const FCarried& C : Were)
		{
			if (Can.IsEmpty()) break;
			const int32 i = Trip.Meta.Dice.RandHelper(Can.Num());
			Load.Give(Can[i], FMath::Clamp(C.Level, 1, FLoadout::MostWeaponLevel(Can[i]))); Can.RemoveAtSwap(i);
		}
		Trip.Weapons->Refresh();
		Trip.Say(TEXT("New weapons!"), true);
		Trip.Noise2D("TripSwap");
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 40);
	}

	virtual void End(ARoadTrip& Trip) override
	{
		if (Pay > 0.f && Trip.bWonTrip) { Trip.Meta.Best("LuggageWin", Pay * 100.f); }
		const FDare* D = Find(Mine);
		if (!D || bPaid) return;
		if (D->bStop) { bPaid = true; bMet = bMet || (D->Count == "King" && Trip.bWonTrip); TripVacation::Arrive(Trip, *D, bMet); }
		else if (D->Medals.Num()) { bPaid = true; TripDaily::Bank(Trip, *D, Medal, Now(Trip, *D)); }
		else if (Mine == Bare) { if (Trip.bWonTrip) { bPaid = true; if (Trip.Journey.Level.Name != "Easy" && !TripOwnRoute::IsOwn(Trip.Journey.Route.Name)) Barefoot::Win("Survival", Trip.Journey.Route.Name); } }
		else if (D->bWhole && Trip.bWonTrip) { bPaid = true; TripDetours::Won(Trip, *D); TripHabits::Won(Trip, *D); }
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		Out.SetStringField(TEXT("dare"), Mine.ToString()); Out.SetStringField(TEXT("dareHabits"), Habits);
		Out.SetNumberField(TEXT("dareFuel"), Fuel); Out.SetNumberField(TEXT("dareLevels"), LevelsLeft); Out.SetBoolField(TEXT("dareCalled"), bCalled); Out.SetNumberField(TEXT("dareBoss"), NextBoss); Out.SetNumberField(TEXT("dareSwap"), NextSwap); Out.SetNumberField(TEXT("dareGrown"), GrownAt); Out.SetBoolField(TEXT("dareMet"), bMet);
		Out.SetNumberField(TEXT("dareMedal"), Medal); Out.SetNumberField(TEXT("dareElite"), NextElite); Out.SetBoolField(TEXT("darePaid"), bPaid); Out.SetNumberField(TEXT("dareFrom"), From);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From_) override
	{
		FString Which; From_.TryGetStringField(TEXT("dare"), Which);
		const FDare* D = Find(FName(*Which));
		FString With; From_.TryGetStringField(TEXT("dareHabits"), With);
		Take(D, Trip.Journey.Route.Name, With);
		FTripBook::Get().Loan = LoanOf(D);
		const auto Num = [&From_](const TCHAR* Of) { double V = 0.; From_.TryGetNumberField(Of, V); return float(V); };
		if (const FTripRule* R = Rule("Fuel")) FuelMost = R->Num(0, 30.f);
		Fuel = Num(TEXT("dareFuel")); LevelsLeft = int32(Num(TEXT("dareLevels"))); NextBoss = Num(TEXT("dareBoss")); NextSwap = Num(TEXT("dareSwap")); GrownAt = Num(TEXT("dareGrown"));
		From_.TryGetBoolField(TEXT("dareCalled"), bCalled); From_.TryGetBoolField(TEXT("dareMet"), bMet);
		Medal = int32(Num(TEXT("dareMedal"))); NextElite = Num(TEXT("dareElite")); From_.TryGetBoolField(TEXT("darePaid"), bPaid); LandsWas = Trip.Journey.Lands.Num();
		RammedWas = Trip.News.Rammed; KillsWas = Trip.News.Kills; From = Num(TEXT("dareFrom"));
		// A stop that begins, and not one that goes on.
		if (bool bFresh = false; From_.TryGetBoolField(TEXT("dareFresh"), bFresh) && bFresh) Fuel = FuelMost;
		Began = Trip.News.RoundSeconds;
	}

	virtual void Paint(const FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		if (!Shout.IsEmpty())
		{
			const float Big = 1.f + (FGameSettings::Live.bCalm ? 0.f : .06f * FMath::Sin(Trip.News.RoundSeconds * 14.f));
			P.Text(Shout, { W * .5f, H * .24f }, EFont::Sign, 64.f * Big, Mustard, EAlign::Center, 6);
		}
		const FDare* D = Find(Mine);
		if (!D) return;
		if (D->bWhole)
		{
			const float Wide = Measure(D->Title, Font(EFont::Sign, 22)).X + 36.f;
			const FVector2f At(30.f, TripExtras::PlaceLeft(50.f));
			P.Plate(EPlate::Navy, At, { Wide, 50.f });
			P.Text(D->Title, At + FVector2f(18.f, 12.f), EFont::Sign, 22, Mustard);
			TripExtras::Cover(At, { Wide, 50.f });
			return;
		}
		const bool bFuel = FuelMost > 0.f;
		const float Stars = D->Medals.Num() ? 30.f : 0.f;
		const FVector2f Size(330.f, (bFuel ? 128.f : 98.f) + Stars), At(30.f, TripExtras::PlaceLeft(Size.Y));
		TripExtras::Cover(At, Size);
		P.Plate(EPlate::Navy, At, Size);
		P.Text(D->Title, At + FVector2f(18, 12), EFont::Sign, Fit(D->Title, EFont::Sign, 22, D->Limit > 0.f ? 212.f : 294.f), Mustard);
		if (D->Limit > 0.f) { const float Left = FMath::Max(D->Limit - Trip.News.RoundSeconds, 0.f); P.Text(Watch(Left), At + FVector2f(312, 8), EFont::Black, 28, Left < 30.f ? Red : Cream, EAlign::Right); }
		const float Has = FMath::Max(Now(Trip, *D) - From, 0.f);
		P.Bar(At + FVector2f(18, 50), { 294, 26 }, Has / D->Amount, Mustard, 9, true);
		const FString Line = D->Count == "Minutes" ? Watch(Has * 60.f) + TEXT(" / ") + Watch(D->Amount * 60.f) : Number(FMath::FloorToInt(Has)) + TEXT(" / ") + Number(FMath::RoundToInt(D->Amount));
		P.Text(Line, At + FVector2f(165, 50), EFont::Black, 21, Cream, EAlign::Center, 3);
		for (int32 i = 0; i < D->Medals.Num(); ++i) 
		{
			// Each star stands under the place on the bar where it's earned.
			const FVector2f S = At + FVector2f(18.f + 294.f * D->Medals[i] / D->Amount - (i + 1 == D->Medals.Num() ? 12.f : 0.f), 94.f);
			P.Star(S, 15.f, Cream); P.Star(S, 11.f, i < Medal ? TripDaily::MedalColor(i + 1) : Hex(0x33465C));
		}
		if (bFuel) { P.Text(TEXT("Fuel"), At + FVector2f(18, 86 + Stars), EFont::ExtraBold, 20, Cream); P.Bar(At + FVector2f(70, 88 + Stars), { 242, 18 }, Fuel / FuelMost, Fuel < 8.f ? Red : Teal, 7, true); }
	}

	static void Go(ARoadTrip& Trip) { Trip.Pages.Again(Trip); }

	// ---------------------------------------------------------------- the page

	struct FPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("Dares"), TEXT("Extra luggage"), TEXT("Trophies"), TEXT("Detours") }; }
		virtual int32 Columns() const override { return 5; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			const FTripBook& Book = FTripBook::Get();
			if (Filter == 1)
			{
				FTripGoal How; const bool bShut = Book.HowToOpen("Feature", "Luggage", How);
				for (const FBag& B : Bags())
				{
					FTripTile T; T.Name = B.Name; T.Title = B.Title; T.Icon = B.Icon; T.What = B.What + TEXT(". Pays ") + Percent(B.Pay) + TEXT(" more"); T.Note = TEXT("+") + Percent(B.Pay); T.Color = Hex(0x8A5A2B); T.bPicked = !bShut && IsPacked(B);
					if (bShut) { T.bOpen = false; T.How = How.What; T.Now = How.Now; T.Need = How.Need; }
					Out.Add(T);
				}
				return Out;
			}
			if (Filter == 3) return TripDetours::Tiles();
			const int32 Met = HowManyMet();
			for (const FDare& D : Dares())
			{
				FTripTile T; T.Name = D.Name; const bool bDone = IsMet(D);
				if (Filter == 2)
				{
					T.Title = D.Trophy; T.Icon = D.Icon; T.What = D.PrizeWhat + TEXT(". From the dare ") + D.Title; T.Color = ColorOf(D.Prize); T.bHidden = !bDone;
					if (!bDone) T.What = TEXT("A dare brings it home: ") + D.Title;
					Out.Add(T); continue;
				}
				T.Title = D.Title; T.bCar = true; T.Icon = D.Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(D.Car);
				T.What = D.What + TEXT(". ") + TripRoutes::Route(D.Route).Title + TEXT(", ") + TripRoutes::Level(D.Level).Title.ToLower() + TEXT(". You win: ") + D.Trophy + TEXT(". ") + D.PrizeWhat;
				T.bPicked = bDone;
				if (Met < D.Needs && TripSettings::bChallenges) { T.bOpen = false; T.How = FString::Printf(TEXT("Win %d dares"), D.Needs); T.Now = float(Met); T.Need = float(D.Needs); }
				Out.Add(T);
			}
			return Out;
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			if (const FBag* B = Bags().FindByPredicate([&Tile](const FBag& X) { return X.Name == Tile.Name; }))
			{
				if (!FTripBook::Get().IsOpen("Feature", "Luggage")) return false;
				FTripBook::Get().SetNote(B->Key(), IsPacked(*B) ? 0.f : 1.f);
				return true;
			}
			const FDare* D = Find(Tile.Name);
			if (!D || !Tile.bOpen || Tile.bHidden) return false;
			TripDares::Want(D->Name);
			Go(Trip);
			return true;
		}

		virtual FString Verb(const FTripTile& Tile) const override
		{
			if (const FBag* B = Bags().FindByPredicate([&Tile](const FBag& X) { return X.Name == Tile.Name; })) return !Tile.bOpen ? FString() : IsPacked(*B) ? TEXT("Take out") : TEXT("Pack it");
			if (const FDare* D = Find(Tile.Name); D && D->bWhole) return Tile.bOpen ? FString(TEXT("Drive it")) : FString();
			return Tile.bOpen && Tile.bCar ? FString(TEXT("I dare")) : FString();
		}

		virtual FString Line() const override
		{
			const float More = TripDares::ExtraPay();
			return FString::Printf(TEXT("%d of %d dares won      "), HowManyMet(), Dares().Num()) + TripDetours::Line() + (More > 0.f ? TEXT("      Extra luggage pays ") + Percent(More) + TEXT(" more") : FString());
		}
	} Shown;

	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Dares && Dares().Num() ? &Shown : nullptr; }
};

namespace { FTripDares& Only() { static FTripDares One; return One; } }
FTripExtra& TheTripDares() { return Only(); }

bool TripDares::Is(FOver& Out)
{
	const FDare* D = Find(Only().Mine);
	if (!D || D->bWhole) return false;
	Out.Name = D->Name; Out.Title = D->Title; Out.bMet = Only().bMet; Out.bLate = Only().bLate;
	Out.bStop = D->bStop;
	if (D->bStop) { Out.Line = D->What; return true; }
	if (D->Medals.Num())
	{
		Out.bDay = true; Out.Medal = Only().Medal;
		Out.Line = Out.Medal ? TripDaily::MedalTitle(Out.Medal) + TEXT(" medal") : D->What;
		return true;
	}
	Out.Line = Out.bMet ? TEXT("You won: ") + D->Trophy + TEXT(". ") + D->PrizeWhat : D->What;
	return true;
}

void TripDares::Want(FName Dare)
{
	const FDare* D = Find(Dare);
	FTripBook::Get().Loan = LoanOf(D);
}

bool TripDares::GiveUpStop(ARoadTrip& Trip)
{
	const FDare* D = Find(Only().Mine);
	if (!D || !D->bStop || Only().bPaid || Only().bMet || Trip.News.RoundSeconds - Only().Began < 1.f) return false;
	Only().bPaid = true;
	TripVacation::Arrive(Trip, *D, false);
	return true;
}

void TripDares::SameAgain() { Want(TripDetours::After(Only().Mine)); }
void TripDares::Restore() { Want(Only().Mine); }
const FTripRule* TripDares::RuleNow(FName What) { return Only().Rule(What); }
const FString& TripDares::Habits() { return Only().Habits; }
void TripDares::TryNow(ARoadTrip& Trip, const TArray<FTripRule>& Rules, const TArray<FTripRule>& Stats) { Only().Try(Trip, Rules, Stats); }
FName TripDares::Running() { return Only().Mine; }
bool TripDares::IsOrdinary() { const FDare* D = Find(FTripBook::Get().Loan.Dare); return !D || D->bWhole; }
bool TripDares::HasRule(FName What) { const FDare* D = Find(FTripBook::Get().Loan.Dare); return D ? D->Rules.ContainsByPredicate([What](const FTripRule& R) { return R.What == What; }) : Only().Rule(What) != nullptr; }
bool TripDares::Detour(FString& Title, FString& Next) { const FDare* D = Find(Only().Mine); if (!D || !D->bWhole || D->Name == Bare) return false; Title = D->Title; const FDare* N = Find(TripDetours::After(D->Name)); Next = N && N != D ? N->Title + TEXT(": ") + N->What : FString(); return true; }

float TripDares::Packed() { return Only().Pay; }
float TripDares::ExtraPay() { float More = 0.f; if (FTripBook::Get().IsOpen("Feature", "Luggage")) for (const FBag& B : Bags()) if (IsPacked(B)) More += B.Pay; return More; }

FString TripDares::Icon(FName Dare) { const FDare* D = Find(Dare); return D ? D->Icon : FString(); }

bool TripDares::Trophy(FName Dare, FString& Title, FString& What)
{
	const FDare* D = Find(Dare);
	if (!D) return false;
	Title = D->Trophy; What = D->PrizeWhat;
	return true;
}

namespace
{
	FTunePageMaker DaresPage(TEXT("Survival dares"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Choice(TEXT("Start this dare (Enter)"), NAME_None, [] { TArray<FString> All; for (const FDare& D : Dares()) All.Add(D.Title + TEXT(" / ") + D.What); return All; }, [] { return TestDare; }, [](int32 I) { TestDare = I; })
			.OnEnter([Me] { ARoadTrip* R = ARoadTrip::In(Me->World()); if (!R || !Dares().IsValidIndex(TestDare)) return; TripDares::Want(Dares()[TestDare].Name); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); }).When(OnTrip);
		P.Action(TEXT("Win the running dare now"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) if (const FDare* D = Find(Only().Mine)) Only().Meet(*R, *D); }, [] { const FDare* D = Find(Only().Mine); return D ? D->Title : FString(TEXT("No dare")); }).When(OnTrip);
		P.Action(TEXT("Turn all weapons into other ones now"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) Only().Swap(*R); }).When(OnTrip);
		for (const FBag& B : Bags()) P.Switch(*(TEXT("Luggage: ") + B.Title), NAME_None, [Key = B.Key()] { return FTripBook::Get().Note(Key) > 0.f; }, [Key = B.Key()](bool b) { FTripBook::Get().SetNote(Key, b ? 1.f : 0.f); }).Starts(0);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
