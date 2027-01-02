// Dares: odd trips with rules of their own, and extra luggage: things to switch on before an ordinary trip that make it harder and pay more.
// The dares are in data/trip_dares.csv and the luggage in data/trip_luggage.csv. Both are made of the same rules:
//   Unarmed                 no weapons and no effects
//   Only A B                no other weapons than these
//   Card Name [level]       something that is there from the start: a weapon, effect, stunt, souvenir or rule
//   Levels 12               so many levels to begin with
//   Glass .2                never more health than this share
//   Fast 45                 slower than this for three seconds hurts
//   Air 5, Drift 6          longer than this without a jump or a drift hurts
//   Gentle .015             everybody the car drives into costs this share of its health
//   Fuel 35 .03             a tank in seconds, and how much each beaten surfer adds
//   Swap 25                 all weapons turn into others every so many seconds
//   Grow .2                 the car gets so much bigger every minute
//   Bosses 50               a boss every so many seconds
//   Boss Name 30            this one after so many seconds
//   Pairs, NoRolls          every boss brings a second one, and no card can be rolled or thrown out
#include "TripDares.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripSound.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripSigns;

namespace
{
	struct FTripRule { FName What; TArray<FString> Args; float Num(int32 I, float Else = 0.f) const { return Args.IsValidIndex(I) ? FCString::Atof(*Args[I]) : Else; } };

	TArray<FTripRule> RulesIn(const FString& Text)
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

	struct FDare
	{
		FName Name, Route, Level, Car, Driver, Count, Prize;
		FString Title, What, Trophy, PrizeWhat;
		int32 Needs = 0;
		FString Icon;
		float Amount = 1.f, Limit = 0.f, Value = 0.f;
		TArray<FTripRule> Rules, Stats;
		FName Key() const { return FName(*(TEXT("Dare@") + Name.ToString())); }
	};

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
			D.Rules = RulesIn(R.Text("Rules")); D.Stats = RulesIn(R.Text("Stats"));
			Out.Add(D);
		});
		return Out;
	}
	const FDare* Find(FName Name) { return Name.IsNone() ? nullptr : Dares().FindByPredicate([Name](const FDare& D) { return D.Name == Name; }); }

	struct FBag { FName Name; FString Title, What, Icon; float Pay = 0.f; TArray<FTripRule> Rules, Stats; FName Key() const { return FName(*(TEXT("Luggage.") + Name.ToString())); } };
	const TArray<FBag>& Bags()
	{
		static TArray<FBag> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_luggage.csv"), [](const FDataRow& R)
		{
			Out.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), R.Text("What"), R.Text("Icon"), R.Num("Pay"), RulesIn(R.Text("Rules")), RulesIn(R.Text("Stats")) });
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
	/** Trophies that were on the shelf when the trip began. */
	TMap<FName, float> Won;
	float Pay = 0.f;
	bool bMet = false, bLate = false;
	float SlowFor = 0.f, GroundFor = 0.f, StraightFor = 0.f, Fuel = 0.f, FuelMost = 0.f, NextSwap = 0.f, Hurt = 0.f, NextHurt = 0.f, GrownAt = 0.f, NextBoss = 0.f;
	int32 RammedWas = 0, KillsWas = 0, PairFor = 0, LevelsLeft = 0;
	bool bCalled = false;
	FString Shout;

	const FTripRule* Rule(FName What) const { return Rules.FindByPredicate([What](const FTripRule& R) { return R.What == What; }); }

	void Take(const FDare* D)
	{
		const FName Was = Mine;
		*this = FTripDares();
		const FTripBook& Book = FTripBook::Get();
		for (const FDare& One : Dares()) if (IsMet(One)) Won.FindOrAdd(One.Prize) += One.Value;
		if (D) { Mine = D->Name; Rules = D->Rules; Extra = D->Stats; return; }
		if (!Book.IsOpen("Feature", "Luggage")) return;
		for (const FBag& B : Bags()) if (IsPacked(B)) { Rules.Append(B.Rules); Extra.Append(B.Stats); Pay += B.Pay; }
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		Take(Find(FTripBook::Get().Loan.Dare));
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
		const bool bGun = FGameData::Get().Table(TEXT("weapons")).Find(Card) != nullptr, bEffect = !bGun && FGameData::Get().Table(TEXT("effects")).Find(Card) != nullptr;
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
		if (Hurt > 0.f && Time >= NextHurt) { NextHurt = Time + .5f; Trip.HurtCar(Hurt * Trip.MaxHealth, TEXT("Dare"), nullptr); Hurt = 0.f; }
		if (!D || bMet || bLate || Trip.IsOver()) return;
		if (Now(Trip, *D) >= D->Amount) Meet(Trip, *D);
		else if (D->Limit > 0.f && Time >= D->Limit) { bLate = true; Trip.bAtFinish = true; Trip.Noise2D("Denied"); }
	}

	static float Now(const ARoadTrip& Trip, const FDare& D) { return Trip.Meta.Counts().FindRef(D.Count); }

	void Meet(ARoadTrip& Trip, const FDare& D)
	{
		bMet = true;
		Trip.Meta.Count(D.Key(), 1.f);
		if (!IsMet(D)) Trip.Meta.Count("Dares", 1.f);
		Trip.Noise2D("Win");
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 90);
		Trip.bAtFinish = true;
	}

	/** Every weapon turns into one the car doesn't have, at the same level. */
	void Swap(ARoadTrip& Trip)
	{
		FLoadout& Load = Trip.Weapons->Load;
		TArray<FName> Can;
		for (const FDataRow& R : FGameData::Get().Table(TEXT("weapons")).Rows)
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
		TripSound::Play2D(Trip, "DareSwap");
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 40);
	}

	virtual void End(ARoadTrip& Trip) override
	{
		if (Pay > 0.f && Trip.bWonTrip) { Trip.Meta.Best("LuggageWin", Pay * 100.f); }
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		Out.SetStringField(TEXT("dare"), Mine.ToString());
		Out.SetNumberField(TEXT("dareFuel"), Fuel); Out.SetNumberField(TEXT("dareLevels"), LevelsLeft); Out.SetBoolField(TEXT("dareCalled"), bCalled); Out.SetNumberField(TEXT("dareBoss"), NextBoss); Out.SetNumberField(TEXT("dareSwap"), NextSwap); Out.SetNumberField(TEXT("dareGrown"), GrownAt); Out.SetBoolField(TEXT("dareMet"), bMet);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		FString Which; From.TryGetStringField(TEXT("dare"), Which);
		const FDare* D = Find(FName(*Which));
		Take(D);
		FTripBook::Get().Loan = D ? FTripBook::FLoan{ D->Name, D->Car, D->Driver, D->Route, D->Level } : FTripBook::FLoan();
		const auto Num = [&From](const TCHAR* Of) { double V = 0.; From.TryGetNumberField(Of, V); return float(V); };
		if (const FTripRule* R = Rule("Fuel")) FuelMost = R->Num(0, 30.f);
		Fuel = Num(TEXT("dareFuel")); LevelsLeft = int32(Num(TEXT("dareLevels"))); NextBoss = Num(TEXT("dareBoss")); NextSwap = Num(TEXT("dareSwap")); GrownAt = Num(TEXT("dareGrown"));
		From.TryGetBoolField(TEXT("dareCalled"), bCalled); From.TryGetBoolField(TEXT("dareMet"), bMet);
		RammedWas = Trip.News.Rammed; KillsWas = Trip.News.Kills;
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
		const bool bFuel = FuelMost > 0.f;
		const FVector2f At(20.f, 82.f), Size(330.f, bFuel ? 128.f : 98.f);
		P.Plate(EPlate::Navy, At, Size);
		P.Text(D->Title, At + FVector2f(18, 12), EFont::Sign, Fit(D->Title, EFont::Sign, 22, D->Limit > 0.f ? 212.f : 294.f), Mustard);
		if (D->Limit > 0.f) { const float Left = FMath::Max(D->Limit - Trip.News.RoundSeconds, 0.f); P.Text(Watch(Left), At + FVector2f(312, 8), EFont::Black, 28, Left < 30.f ? Red : Cream, EAlign::Right); }
		const float Has = Now(Trip, *D);
		P.Bar(At + FVector2f(18, 50), { 294, 26 }, Has / D->Amount, Mustard, 9, true);
		const FString Line = D->Count == "Minutes" ? Watch(Has * 60.f) + TEXT(" / ") + Watch(D->Amount * 60.f) : Number(FMath::FloorToInt(Has)) + TEXT(" / ") + Number(FMath::RoundToInt(D->Amount));
		P.Text(Line, At + FVector2f(165, 50), EFont::Black, 21, Cream, EAlign::Center, 3);
		if (bFuel) { P.Text(TEXT("Fuel"), At + FVector2f(18, 86), EFont::ExtraBold, 20, Cream); P.Bar(At + FVector2f(70, 88), { 242, 18 }, Fuel / FuelMost, Fuel < 8.f ? Red : Teal, 7, true); }
	}

	static void Go(ARoadTrip& Trip) { Trip.Pages.Again(Trip); }

	// ---------------------------------------------------------------- the page

	struct FPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("Dares"), TEXT("Extra luggage"), TEXT("Trophies") }; }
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
			return Tile.bOpen && Tile.bCar ? FString(TEXT("I dare")) : FString();
		}

		virtual FString Line() const override
		{
			const float More = TripDares::ExtraPay();
			return FString::Printf(TEXT("%d of %d dares won"), HowManyMet(), Dares().Num()) + (More > 0.f ? TEXT("      Extra luggage pays ") + Percent(More) + TEXT(" more") : FString());
		}
	} Shown;

	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Dares && Dares().Num() ? &Shown : nullptr; }
};

namespace { FTripDares& Only() { static FTripDares One; return One; } }
FTripExtra& TheTripDares() { return Only(); }

bool TripDares::Is(FOver& Out)
{
	const FDare* D = Find(Only().Mine);
	if (!D) return false;
	Out.Name = D->Name; Out.Title = D->Title; Out.bMet = Only().bMet; Out.bLate = Only().bLate;
	Out.Line = Out.bMet ? TEXT("You won: ") + D->Trophy + TEXT(". ") + D->PrizeWhat : D->What;
	return true;
}

void TripDares::Want(FName Dare)
{
	const FDare* D = Find(Dare);
	FTripBook::Get().Loan = D ? FTripBook::FLoan{ D->Name, D->Car, D->Driver, D->Route, D->Level } : FTripBook::FLoan();
}

void TripDares::SameAgain() { Want(Only().Mine); }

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
	FTunePageMaker DaresPage(TEXT("Road Trip dares"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Maps;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Choice(TEXT("Start this dare (Enter)"), NAME_None, [] { TArray<FString> All; for (const FDare& D : Dares()) All.Add(D.Title + TEXT(" / ") + D.What); return All; }, [] { return TestDare; }, [](int32 I) { TestDare = I; })
			.OnEnter([Me] { ARoadTrip* R = ARoadTrip::In(Me->World()); if (!R || !Dares().IsValidIndex(TestDare)) return; TripDares::Want(Dares()[TestDare].Name); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); }).When(OnTrip);
		P.Action(TEXT("Win the running dare now"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) if (const FDare* D = Find(Only().Mine)) Only().Meet(*R, *D); }, [] { const FDare* D = Find(Only().Mine); return D ? D->Title : FString(TEXT("No dare")); }).When(OnTrip);
		P.Action(TEXT("Turn all weapons into other ones now"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) Only().Swap(*R); }).When(OnTrip);
		for (const FBag& B : Bags()) P.Switch(*(TEXT("Luggage: ") + B.Title), NAME_None, [Key = B.Key()] { return FTripBook::Get().Note(Key) > 0.f; }, [Key = B.Key()](bool b) { FTripBook::Get().SetNote(Key, b ? 1.f : 0.f); }).Starts(0);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
