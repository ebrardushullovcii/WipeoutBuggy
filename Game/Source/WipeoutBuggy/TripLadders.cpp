// Every car and every driver grows with use: ten steps for a car and seven for a driver, in data/trip_ranks.csv. The miles are kept in the book.
// The rules are in TripCarRules.cpp and the specials in TripDriverRanks.cpp. Here is what counts the miles, gives out the steps, and shows them in the garage.
#include "TripLadders.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "Dom/JsonObject.h"
#include "GameModes.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	constexpr float CarMiles[TripLadders::CarSteps] = { 2.f, 6.f, 12.f, 19.f, 27.f, 36.f, 45.f, 55.f, 65.f, 75.f };
	constexpr float DriverMiles[TripLadders::DriverSteps] = { 3.f, 10.f, 20.f, 31.f, 44.f, 59.f, 75.f };
	TArray<FTripStep> Lines;
	TArray<FName> CarNames, DriverNames;
	/** What the trip that runs has driven and the book doesn't know yet. */
	float Fresh = 0.f;
	FName FreshCar, FreshDriver;

	void ReadAll()
	{
		if (Lines.Num()) return;
		TripTables::Read(TEXT("trip_cars.csv"), [](const FDataRow& R) { CarNames.AddUnique(FName(*R.Cells[0])); });
		TripTables::Read(TEXT("trip_drivers.csv"), [](const FDataRow& R) { DriverNames.AddUnique(FName(*R.Cells[0])); });
		TripTables::Read(TEXT("trip_ranks.csv"), [](const FDataRow& R)
		{
			FTripStep S;
			S.Who = R.Name("Who"); S.Step = int32(R.Num("Step")); S.Kind = R.Name("Kind"); S.What = R.Name("What"); S.Value = R.Num("Value"); S.Title = R.Text("DisplayName"); S.Words = R.Text("Words");
			Lines.Add(S);
		});
	}
	FName Key(const TCHAR* Front, FName Who) { return FName(*(Front + Who.ToString())); }
	bool Feature(const TCHAR* Name) { return FTripBook::Get().IsOpen("Feature", FName(Name)); }
	/** The steps that were really climbed, without F1 and without what everybody gets for free. */
	int32 Earned(FName Who)
	{
		const float Has = TripLadders::Miles(Who); int32 N = 0;
		while (N < TripLadders::Most(Who) && Has >= TripLadders::Needs(Who, N + 1)) ++N;
		return N;
	}
	void Give(TArray<FTripHas>& To, FName Name, int32 Most)
	{
		if (!TripCards::Find(Name)) return;
		if (FTripHas* H = To.FindByPredicate([Name](const FTripHas& X) { return X.Name == Name; })) H->Count = FMath::Min(H->Count + 1, Most);
		else To.Add({ Name, 1 });
	}
}

// ---------------------------------------------------------------- the ladders

const TArray<FTripStep>& TripLadders::All() { ReadAll(); return Lines; }
const TArray<FName>& TripLadders::Cars() { ReadAll(); return CarNames; }
const TArray<FName>& TripLadders::Drivers() { ReadAll(); return DriverNames; }
const FTripStep* TripLadders::Find(FName Who, int32 Step) { return All().FindByPredicate([&](const FTripStep& S) { return S.Who == Who && S.Step == Step; }); }
bool TripLadders::IsCar(FName Who) { return Cars().Contains(Who); }
int32 TripLadders::Most(FName Who) { return IsCar(Who) ? CarSteps : DriverSteps; }
float TripLadders::Miles(FName Who) { return FTripBook::Get().Note(Key(TEXT("Ladder."), Who)) + (Who == FreshCar || Who == FreshDriver ? Fresh : 0.f); }
float TripLadders::Needs(FName Who, int32 Step) { return Step <= 0 ? 0.f : IsCar(Who) ? CarMiles[FMath::Min(Step, CarSteps) - 1] : DriverMiles[FMath::Min(Step, DriverSteps) - 1]; }
int32 TripLadders::Rank(FName Who)
{
	const bool bCar = IsCar(Who);
	if (const int32 F = bCar ? ForcedCar : ForcedDriver; F != INDEX_NONE) return FMath::Min(F, Most(Who));
	if (FTripBook::Get().Loan.bFair) return 0;
	return FMath::Max(Earned(Who), TripSettings::bChallenges && Feature(TEXT("HeadMechanic")) ? (bCar ? 2 : 1) : 0);
}
void TripLadders::SetRank(FName Who, int32 Rank)
{
	if (Who == FreshCar || Who == FreshDriver) Fresh = 0.f;
	FTripBook::Get().SetNote(Key(TEXT("Ladder."), Who), Needs(Who, Rank));
}
int32 TripLadders::Picked(const TCHAR* What, FName Who) { return FMath::RoundToInt(FTripBook::Get().Note(FName(*(FString(TEXT("Ladder")) + What + TEXT(".") + Who.ToString())))); }
void TripLadders::Pick(const TCHAR* What, FName Who, int32 Value) { FTripBook::Get().SetNote(FName(*(FString(TEXT("Ladder")) + What + TEXT(".") + Who.ToString())), float(Value)); }

// ---------------------------------------------------------------- the page

namespace
{
	const FName Everybody("All");

	/** The weapons a car may begin with by now: its own first, and then those of its ladder. */
	TArray<FName> Guns(FName Car)
	{
		TArray<FName> Out; Out.Add(FName());
		const int32 R = TripLadders::Rank(Car);
		for (const FTripStep& S : TripLadders::All()) if (S.Who == Car && S.Kind == "Gun" && S.Step <= R) Out.Add(S.What);
		return Out;
	}
	FName GunOf(FName Car) { const TArray<FName> All = Guns(Car); const int32 i = TripLadders::Picked(TEXT("Gun"), Car); return All.IsValidIndex(i) ? All[i] : FName(); }
	/** The car whose rule goes along with every other one, and the driver in the back. */
	FName Lent() { const int32 i = TripLadders::Picked(TEXT("Lent"), Everybody) - 1; return Feature(TEXT("Borrow")) && TripLadders::Cars().IsValidIndex(i) && Earned(TripLadders::Cars()[i]) >= TripLadders::CarSteps ? TripLadders::Cars()[i] : FName(); }
	FName Rides() { const int32 i = TripLadders::Picked(TEXT("Rides"), Everybody) - 1; return Feature(TEXT("Passenger")) && TripLadders::Drivers().IsValidIndex(i) && Earned(TripLadders::Drivers()[i]) >= TripLadders::DriverSteps ? TripLadders::Drivers()[i] : FName(); }
	FName FirstSouvenir(FName Driver) { FName Out; TripTables::Read(TEXT("trip_drivers.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Driver) Out = R.Name("Souvenir"); }); return Out; }
	FString Number(float Miles) { return FString::Printf(TEXT("%.1f"), FMath::FloorToFloat(Miles * 10.f) * .1f); }

	struct FRanksPage : FTripTilePage
	{
		enum EWhat { Cars, Drivers, Borrowed, Passengers };
		TArray<EWhat> Shows() const
		{
			TArray<EWhat> Out = { Cars, Drivers };
			if (Feature(TEXT("Borrow"))) Out.Add(Borrowed);
			if (Feature(TEXT("Passenger"))) Out.Add(Passengers);
			return Out;
		}
		virtual TArray<FString> Filters() const override
		{
			static const TCHAR* Names[] = { TEXT("Cars"), TEXT("Drivers"), TEXT("Borrowed rule"), TEXT("Back seat") };
			TArray<FString> Out; for (const EWhat W : Shows()) Out.Add(Names[W]); return Out;
		}
		virtual int32 Columns() const override { return 5; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			using namespace TripLadders;
			TArray<FTripTile> Out;
			const TArray<EWhat> Each = Shows();
			const EWhat What = Each[FMath::Clamp(Filter, 0, Each.Num() - 1)];
			const bool bCars = What == Cars || What == Borrowed;
			const FTripBook& Book = FTripBook::Get();
			for (const FTripChoice& C : bCars ? Book.Cars() : Book.Drivers())
			{
				FTripTile T;
				T.Name = C.Name; T.Title = C.Title; T.bCar = bCars; T.bOpen = C.bOpen; T.How = C.How; T.Now = C.Now; T.Need = C.Need;
				T.Icon = !bCars ? FChallenges::Icon(C.Name) : C.Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(C.Name);
				const int32 Has = Rank(C.Name), All = Most(C.Name);
				if (What == Cars || What == Drivers)
				{
					T.Level = Has; T.Most = All; T.Note = Has >= All ? FString(TEXT("Full")) : Has ? FString::Printf(TEXT("Step %d"), Has) : FString();
					const float Miles = TripLadders::Miles(C.Name);
					T.What = Has >= All ? FString::Printf(TEXT("%s miles, and there's nothing left to climb"), *Number(Miles)) : FString::Printf(TEXT("%s of %s miles"), *Number(Miles), *Number(Needs(C.Name, Has + 1)));
					if (const FTripStep* S = Has < All ? Find(C.Name, Has + 1) : nullptr) T.What += FString::Printf(TEXT("\nNext: %s"), *S->Words);
					for (const int32 Big : { 5, bCars ? 10 : 7 }) if (const FTripStep* S = Big == Has + 1 ? nullptr : Find(C.Name, Big)) T.What += FString::Printf(TEXT("\n%s: %s%s"), Has >= Big ? TEXT("Yours") : *FString::Printf(TEXT("Step %d"), Big), S->Title.IsEmpty() ? TEXT("") : *(S->Title + TEXT(". ")), *S->Words);
					if (bCars) { if (const FName Gun = GunOf(C.Name); !Gun.IsNone()) T.What += TEXT("\nStarts with: ") + FTripBook::TitleOf("Card", Gun).ToLower(); }
					else if (Has >= 7) T.What += TEXT("\nTakes along: ") + (Picked(TEXT("Special"), C.Name) ? TripDriverRanks::SecondTitle(C.Name) : FTripSpecial::Say(C.Name).Left(FMath::Max(FTripSpecial::Say(C.Name).Find(TEXT(":")), 0)));
					T.bPicked = C.bPicked;
				}
				else
				{
					// Only who has climbed to the top can help somebody else.
					const bool bFull = Earned(C.Name) >= All;
					T.bPicked = C.Name == (bCars ? Lent() : Rides());
					if (T.bOpen && !bFull) { T.bOpen = false; T.How = bCars ? TEXT("Drive it to step 10 first") : TEXT("Drive to step 7 with them first"); T.Now = float(Earned(C.Name)); T.Need = float(All); }
					if (!bCars) T.What = TEXT("Brings along: ") + FTripBook::TitleOf("Card", FirstSouvenir(C.Name)).ToLower();
					else if (const FTripStep* S = Find(C.Name, 5)) T.What = S->Title + TEXT(". ") + S->Words;
				}
				Out.Add(T);
			}
			return Out;
		}
		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			using namespace TripLadders;
			if (!Tile.bOpen || Verb(Tile).IsEmpty()) return false;
			const bool bFull = !Tile.Most;
			if (bFull) { const bool bCar = IsCar(Tile.Name); Pick(bCar ? TEXT("Lent") : TEXT("Rides"), Everybody, Tile.bPicked ? 0 : (bCar ? TripLadders::Cars() : TripLadders::Drivers()).IndexOfByKey(Tile.Name) + 1); }
			else if (IsCar(Tile.Name)) Pick(TEXT("Gun"), Tile.Name, (Picked(TEXT("Gun"), Tile.Name) + 1) % Guns(Tile.Name).Num());
			else Pick(TEXT("Special"), Tile.Name, Picked(TEXT("Special"), Tile.Name) ? 0 : 1);
			return true;
		}
		virtual FString Verb(const FTripTile& Tile) const override
		{
			using namespace TripLadders;
			if (!Tile.bOpen) return FString();
			if (!Tile.Most) return Tile.bPicked ? TEXT("Give it a rest") : IsCar(Tile.Name) ? TEXT("Borrow this rule") : TEXT("Take along");
			if (IsCar(Tile.Name)) return Guns(Tile.Name).Num() > 1 ? TEXT("Another first weapon") : FString();
			return Rank(Tile.Name) >= 7 ? TEXT("The other special") : FString();
		}
		virtual FString Line() const override
		{
			int32 Has = 0, All = 0;
			for (const TArray<FName>* List : { &TripLadders::Cars(), &TripLadders::Drivers() }) for (const FName N : *List) { Has += Earned(N); All += TripLadders::Most(N); }
			return FString::Printf(TEXT("%d of %d steps climbed"), Has, All);
		}
	};
}

// ---------------------------------------------------------------- in a trip

FTripPush& TheTripPush() { static FTripPush Only; return Only; }
FTripCarRules& TheTripCarRules() { static FTripCarRules Only; return Only; }

struct FTripLadders : FTripExtra
{
	FTripMoves Did;
	FRandomStream Dice;
	FName Car, Driver;
	int32 CarRank = 0, DriverRank = 0;
	/** Miles of a faster car are longer, so that every car takes about as many trips. */
	float Fair = 1.f, MetresWas = 0.f, NextLook = 0.f;
	/** The steps that were counted for challenges before this trip. */
	float Base = 0.f, BaseCars = 0.f, BaseDrivers = 0.f, BaseRules = 0.f;
	FName Borrowed, Back;
	FRanksPage Tiles;

	virtual FName Name() const override { return "Ladders"; }
	static void Tell(ARoadTrip& Trip, const FString& Line) { Trip.Say(Line, true); }

	/** What was driven goes into the book. */
	void Bank()
	{
		if (Fresh <= 0.f || Car.IsNone()) return;
		const float Now = Fresh; Fresh = 0.f;
		FTripBook& Book = FTripBook::Get();
		for (const FName Who : { Car, Driver }) { const FName K = Key(TEXT("Ladder."), Who); Book.SetNote(K, Book.Note(K) + Now); }
	}
	static void CountUp(float& AllSteps, float& FullCars, float& FullDrivers, float& Rules)
	{
		AllSteps = FullCars = FullDrivers = Rules = 0.f;
		for (const FName N : TripLadders::Cars()) { const int32 E = Earned(N); AllSteps += E; FullCars += E >= TripLadders::CarSteps; Rules += E >= 5; }
		for (const FName N : TripLadders::Drivers()) { const int32 E = Earned(N); AllSteps += E; FullDrivers += E >= TripLadders::DriverSteps; }
	}
	/** For the challenges: what is new since the last trip that ended. */
	void Count(ARoadTrip& Trip)
	{
		float S, C, D, R; CountUp(S, C, D, R);
		FTripMeta& Meta = Trip.Meta;
		if (S > Base) Meta.Best("Ranks", S - Base);
		if (C > BaseCars) Meta.Best("FullCars", C - BaseCars);
		if (D > BaseDrivers) Meta.Best("FullDrivers", D - BaseDrivers);
		if (R > BaseRules) Meta.Best("CarRules", R - BaseRules);
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		Fresh = 0.f;
		Car = FreshCar = Trip.CarStats().Name; Driver = FreshDriver = Trip.DriverName();
		Did.Reset(); TheTripPush().Reset(); TheTripCarRules() = FTripCarRules(); MetresWas = NextLook = 0.f;
		Dice.Initialize(Trip.Seed() * 53 + 11);
		const FDataRow* Row = FGameData::Get().Table(TEXT("cars")).Find(Car);
		Fair = 14.f / FMath::Max(Row ? Row->Num("TopSpeed") : 14.f, 5.f);
		const FTripBook& Book = FTripBook::Get();
		Base = Book.Note("LadderSteps"); BaseCars = Book.Note("LadderFullCars"); BaseDrivers = Book.Note("LadderFullDrivers"); BaseRules = Book.Note("LadderRules");
		CarRank = TripLadders::Rank(Car); DriverRank = TripLadders::Rank(Driver);
		Borrowed = Lent(); Back = Rides();
		FTripMeta& Meta = Trip.Meta;
		// Another first weapon, unless one was picked for every car.
		FLoadout& Load = Trip.Arms()->Load;
		if (const FName Gun = GunOf(Car); !Gun.IsNone() && Meta.FirstGun().IsNone() && Load.Weapons.Num() && !TripCards::NeedsTowers(Gun))
		{
			const int32 Level = Meta.FirstLevel(Gun, FMath::Min(Meta.GunRankHere, 2)); const auto Out = Load.ThrownOut;
			Trip.Arms()->Start(Gun); Load.ThrownOut = Out;
			if (Load.Weapons.Num()) Load.Weapons[0].Level = Level;
		}
		for (const FTripStep& S : TripLadders::All())
		{
			if (S.Step > (S.Who == Car ? CarRank : S.Who == Driver ? DriverRank : 0)) continue;
			if (S.Kind == "Stunt") Give(Meta.Stunted, S.What, FTripMeta::StuntLevels);
			else if (S.Kind == "Souvenir") Give(Meta.Souvenirs, S.What, 99);
			else if (S.Kind == "Tune") Give(Meta.TuneUps, S.What, 99);
			else if (S.Kind != "Start") continue;
			else if (S.What == "Stars") Trip.Xp += FMath::RoundToInt(S.Value * Trip.Need());
			else if (S.What == "Money") Meta.Count("Money", S.Value);
			else if (S.What == "Charge") Meta.Special.Charge = FMath::Max(Meta.Special.Charge, S.Value);
			else if (S.What == "Gun" && Load.Weapons.Num()) Load.Weapons[0].Level = FMath::Min(Load.Weapons[0].Level + int32(S.Value), 5);
		}
		if (!Back.IsNone() && Back != Driver) Give(Meta.Souvenirs, FirstSouvenir(Back), 99);
		TripDriverRanks::Start(Trip, DriverRank);
		Rules(); TheTripCarRules().TakeNews();
	}

	void Rules()
	{
		TArray<FTripCarRules::FRule> Want;
		const auto Put = [&Want](FName Of, bool bBig, bool bLent = false)
		{
			if (Of.IsNone() || Want.ContainsByPredicate([&](const FTripCarRules::FRule& R) { return R.Car == Of && R.bBig == bBig; })) return;
			FTripCarRules::FRule R; R.Car = Of; R.bBig = bBig; R.bLent = bLent; Want.Add(R);
		};
		if (CarRank >= 5) Put(Car, false);
		if (CarRank >= 10) Put(Car, true);
		Put(Borrowed, false, true);
		if (TripLadders::Cars().IsValidIndex(TripLadders::TryRule - 1)) { Put(TripLadders::Cars()[TripLadders::TryRule - 1], false, true); Put(TripLadders::Cars()[TripLadders::TryRule - 1], true, true); }
		for (const FTripCarRules::FRule& R : TheTripCarRules().On) if (R.Car == "LostLuggage" && R.bBig && !R.Label.IsNone()) Put(R.Label, false, true);
		TheTripCarRules().Set(Want);
	}

	void Climbed(ARoadTrip& Trip, FName Who, int32& Was, int32 Now)
	{
		if (Now == Was) return;
		const FTripStep* S = Now > Was ? TripLadders::Find(Who, Now) : nullptr;
		Was = Now; Trip.Meta.Refresh(Trip);
		if (!S) return;
		const FString What = S->Title.IsEmpty() ? S->Words : S->Title + TEXT(". ") + S->Words;
		Tell(Trip, FString::Printf(TEXT("%s: step %d!   /   %s"), *FTripBook::TitleOf(TripLadders::IsCar(Who) ? "Car" : "Driver", Who), Now, *What));
		Trip.Noise2D("LootEpic");
		const FVector At = Trip.Car()->GetActorLocation();
		Trip.Fx()->Ring(At, 1000.f, FLinearColor(1.f, .82f, .15f), .6f); Trip.Fx()->Confetti(At + FVector(0, 0, 180), 40);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		Did.Read(Trip, Dt);
		const FTripMoves& Moves = PretendTripMoves ? *PretendTripMoves : Did;
		const float Metres = Trip.Meta.Counts().FindRef("Metres");
		if (Metres > MetresWas) Fresh += (Metres - MetresWas) / 1609.34f * Fair * TripLadders::MileRate * (TripSettings::bChallenges && Feature(TEXT("LongWay")) ? 1.25f : 1.f);
		MetresWas = Metres;
		if ((NextLook -= Dt) <= 0.f)
		{
			NextLook = .5f;
			Climbed(Trip, Car, CarRank, TripLadders::Rank(Car)); Climbed(Trip, Driver, DriverRank, TripLadders::Rank(Driver));
			Count(Trip);
		}
		Rules();
		TheTripPush().Step(Trip, Dt);
		TheTripCarRules().Step(Trip, TheTripPush(), Moves, Dice, Dt);
		TripDriverRanks::Step(Trip, TheTripPush(), Moves, Dice, Dt);
		if (TheTripCarRules().TakeNews()) Trip.Meta.Refresh(Trip);
	}
	virtual void BossDown(ARoadTrip& Trip, FName Who) override { Bank(); }
	virtual void End(ARoadTrip& Trip) override
	{
		Count(Trip); Bank();
		Settle();
	}
	static void Settle()
	{
		float S, C, D, R; CountUp(S, C, D, R);
		FTripBook& Book = FTripBook::Get();
		Book.SetNote("LadderSteps", S); Book.SetNote("LadderFullCars", C); Book.SetNote("LadderFullDrivers", D); Book.SetNote("LadderRules", R);
	}
	virtual void Leave() override
	{
		Bank();
		Car = Driver = FreshCar = FreshDriver = FName(); Fresh = 0.f;
		TheTripPush().Reset(); TheTripCarRules() = FTripCarRules(); TripDriverRanks::Leave();
	}
	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		for (const FTripStep& S : TripLadders::All()) if (S.Kind == "Number" && S.Step <= (S.Who == Car ? CarRank : S.Who == Driver ? DriverRank : 0)) Put(S.What, S.Value);
		TheTripCarRules().Stats(Trip, Put);
		if (!TripSettings::bChallenges) return;
		if (Feature(TEXT("Fleet"))) { int32 Full = 0; for (const FName N : TripLadders::Cars()) Full += Earned(N) >= TripLadders::CarSteps; Put("Damage", .01f * Full); }
		if (Feature(TEXT("Carpool"))) Put("SpecialRate", .1f);
	}
	virtual void Keep(FJsonObject& Out) const override
	{
		const_cast<FTripLadders*>(this)->Bank();
		Out.SetNumberField(TEXT("ladderBase"), Base); Out.SetNumberField(TEXT("ladderBaseCars"), BaseCars); Out.SetNumberField(TEXT("ladderBaseDrivers"), BaseDrivers); Out.SetNumberField(TEXT("ladderBaseRules"), BaseRules);
		TheTripCarRules().Keep(Out);
	}
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		const auto Num = [&From](const TCHAR* Of, float& To) { double V = 0.; if (From.TryGetNumberField(Of, V)) To = float(V); };
		Num(TEXT("ladderBase"), Base); Num(TEXT("ladderBaseCars"), BaseCars); Num(TEXT("ladderBaseDrivers"), BaseDrivers); Num(TEXT("ladderBaseRules"), BaseRules);
		MetresWas = Trip.Meta.Counts().FindRef("Metres"); Did.Reset();
		TheTripCarRules().Resume(From); Rules();
	}

	/** What the car's own rule is at: a few words and lights, on the right above the weapons. */
	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (!TripLadders::bShow) return;
		float Y = H - 272.f; // right above the stunts when everything shows
		for (const FTripCarRules::FSay& S : TheTripCarRules().Say())
		{
			const float Lights = S.Most ? S.Most * 20.f + 10.f : 0.f, Text = FMath::Min(float(Measure(S.Words, Font(EFont::ExtraBold, 24.f)).X), 360.f), Long = Text + Lights + 36.f;
			const FVector2f At(W - 28.f - Long, Y);
			P.Fill(At, { Long, 42.f }, Ink.CopyWithNewOpacity(.78f), 12.f);
			P.Text(S.Words, At + FVector2f(18.f, 8.f), EFont::ExtraBold, Fit(S.Words, EFont::ExtraBold, 24, 360.f), S.Most ? Cream : S.Color);
			for (int32 i = 0; i < S.Most; ++i) P.Circle(At + FVector2f(Text + 36.f + i * 20.f, 21.f), 7.f, i < S.Level ? S.Color : Foam.CopyWithNewOpacity(.22f));
			Y -= 48.f;
		}
	}
	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Ranks && TripLadders::All().Num() ? &Tiles : nullptr; }
};

void TripLadders::Tell(ARoadTrip& Trip, const FString& Line) { FTripLadders::Tell(Trip, Line); }
void TripLadders::Settle() { FTripLadders::Settle(); }
FTripExtra& TheTripLadders() { static FTripLadders Only; return Only; }

// ---------------------------------------------------------------- F1

namespace
{
	FTunePageMaker RanksPage(TEXT("Survival ranks"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		using namespace TripLadders;
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Steps = [&](const TCHAR* Line, const TCHAR* Key, int32& Of, int32 Most)
		{
			TArray<FString> Names = { TEXT("as driven") };
			for (int32 i = 0; i <= Most; ++i) Names.Add(FString::FromInt(i));
			P.Choice(Line, Key, [Names] { return Names; }, [&Of] { return Of + 1; }, [&Of](int32 I) { Of = I - 1; }).Starts(0);
		};
		Steps(TEXT("Step of every car (weapon and stunt from the next trip on)"), TEXT("TripCarStep"), ForcedCar, CarSteps);
		Steps(TEXT("Step of every driver (souvenir and special from the next trip on)"), TEXT("TripDriverStep"), ForcedDriver, DriverSteps);
		P.Choice(TEXT("Also both rules of"), TEXT("TripTryRule"), [] { TArray<FString> Out = { TEXT("nobody") }; for (const FName N : Cars()) Out.Add(FTripBook::TitleOf("Car", N)); return Out; }, [] { return TryRule; }, [](int32 I) { TryRule = I; }).Starts(0);
		P.Number(TEXT("How strong the rules of cars and second specials are"), TEXT("%"), "TripRulePower", 10, 0, 400, 0, [] { return RulePower * 100.f; }, [](double V) { RulePower = float(V) * .01f; }).Starts(100);
		P.Number(TEXT("Miles count"), TEXT("x"), "TripMileRate", .5, .5, 50, 1, [] { return MileRate; }, [](double V) { MileRate = float(V); }).Starts(1);
		P.Switch(TEXT("Sign with what the car's rule is at"), "TripRuleSign", [] { return bShow; }, [](bool b) { bShow = b; }).Starts(1);
		P.Action(TEXT("The special is ready right now"), [Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) T->Upgrades().Special.Charge = 1.f; }, [Me] { const ARoadTrip* T = ARoadTrip::In(Me->World()); return T ? FString::Printf(TEXT("%.0f%%"), const_cast<ARoadTrip*>(T)->Upgrades().Special.Charge * 100.f) : FString(); });
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
