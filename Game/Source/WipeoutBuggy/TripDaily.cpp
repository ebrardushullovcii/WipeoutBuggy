// The trip of the day, the long one of the week, and surprise trips. A number makes all of it: route, car, driver, first weapon and headline, the same for everybody who plays that number.
// The headlines are in data/trip_days.csv. TripDares.cpp plays their rules, and nothing bought or won before helps.
#include "TripDaily.h"
#include "Arsenal.h"
#include "GameModes.h"
#include "Passport.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripSigns;

namespace
{
	struct FHeadline { FName Name, Level; FString Title, What, Rules, Stats; TArray<FName> Cars; bool bLong = false; };

	const TArray<FHeadline>& Headlines()
	{
		static TArray<FHeadline> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_days.csv"), [](const FDataRow& R)
		{
			FHeadline H; H.Name = FName(*R.Cells[0]); H.Title = R.Text("DisplayName"); H.What = R.Text("What"); H.Rules = R.Text("Rules"); H.Stats = R.Text("Stats"); H.Level = R.Name("Level"); H.bLong = R.Flag("Long");
			TArray<FString> Each; R.Text("Cars").ParseIntoArray(Each, TEXT("|"));
			for (const FString& E : Each) if (E != TEXT("None")) H.Cars.Add(FName(*E));
			Out.Add(H);
		});
		return Out;
	}

	const TArray<FName>& FirstGuns()
	{
		static TArray<FName> Out;
		if (Out.IsEmpty()) for (const FDataRow& R : FGameData::Get().Table(TEXT("weapons")).Rows)
			if (const FName N(*R.Cells[0]); R.Text("Kind") != TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(N)) Out.Add(N);
		return Out;
	}

	/** Like a deck of cards: everything comes once before anything comes again, and never the same twice in a row. */
	int32 FromDeck(int32 Many, int32 Salt, int32 Number)
	{
		if (Many < 2) return 0;
		const auto Shuffled = [Many, Salt](int32 Round)
		{
			TArray<int32> Deck; for (int32 i = 0; i < Many; ++i) Deck.Add(i);
			FRandomStream Dice(Salt * 7919 + Round * 104729 + 17); Dice.FRand();
			for (int32 i = Many - 1; i > 0; --i) Deck.Swap(i, Dice.RandRange(0, i));
			return Deck;
		};
		const int32 Round = Number / Many, Spot = Number % Many;
		TArray<int32> Deck = Shuffled(Round);
		if (Round > 0 && Many > 2 && Spot < 2 && Deck[0] == Shuffled(Round - 1).Last()) Deck.Swap(0, 1);
		return Deck[Spot];
	}

	/** 2 January from days since 1970. */
	void Calendar(int32 Day, int32& Month, int32& OfMonth)
	{
		const int32 Z = Day + 719468, Era = Z / 146097, Doe = Z - Era * 146097, Yoe = (Doe - Doe / 1460 + Doe / 36524 - Doe / 146096) / 365, Doy = Doe - (365 * Yoe + Yoe / 4 - Yoe / 100), Mp = (5 * Doy + 2) / 153;
		OfMonth = Doy - (153 * Mp + 2) / 5 + 1; Month = Mp < 10 ? Mp + 3 : Mp - 9;
	}

	FString DateOf(int32 Day)
	{
		static const TCHAR* Months[] = { TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") };
		static const TCHAR* Days[] = { TEXT("Thursday"), TEXT("Friday"), TEXT("Saturday"), TEXT("Sunday"), TEXT("Monday"), TEXT("Tuesday"), TEXT("Wednesday") };
		int32 Month, OfMonth; Calendar(Day, Month, OfMonth);
		return FString::Printf(TEXT("%s, %d %s"), Days[Day % 7], OfMonth, Months[Month - 1]);
	}

	FString ShortDay(int32 Day) { const int32 Ago = TripDaily::Day() - Day; return Ago == 0 ? FString(TEXT("Today")) : Ago == 1 ? FString(TEXT("Yesterday")) : DateOf(Day).Left(3); }

	bool Split(FName Name, FString& Kind, int32& Number)
	{
		FString Rest;
		if (!Name.ToString().Split(TEXT("@"), &Kind, &Rest) || (Kind != TEXT("Day") && Kind != TEXT("Week") && Kind != TEXT("Mix"))) return false;
		Number = FMath::Max(FCString::Atoi(*Rest), 0);
		return true;
	}

	constexpr int32 Surprises = 6;
	/** Money for bronze, silver and gold. */
	void PayOf(const FString& Kind, int32 (&Out)[3]) { const bool bMix = Kind == TEXT("Mix"), bWeek = Kind == TEXT("Week"); Out[0] = bWeek ? 400 : bMix ? 60 : 150; Out[1] = bWeek ? 700 : bMix ? 100 : 250; Out[2] = bWeek ? 1200 : bMix ? 180 : 400; }
	int32 Hand() { return FMath::RoundToInt(FTripBook::Get().Note("Mix.Hand")); }
	FName BestKey(FName Name) { return FName(*(Name.ToString() + TEXT(".Best"))); }
	int32 TestMix = 1;

	/** Medals of trips that nobody can play any more. */
	void Forget()
	{
		const int32 Today = TripDaily::Day(), ThisWeek = TripDaily::Week(), FirstMix = Hand() * Surprises;
		FTripBook::Get().Prune([Today, ThisWeek, FirstMix](FName Note)
		{
			FString Of, Rest; int32 N = 0;
			if (!Note.ToString().Split(TEXT("@"), &Of, &Rest)) return false;
			N = FCString::Atoi(*Rest);
			return Of == TEXT("Day") ? N < Today - 7 : Of == TEXT("Week") ? N < ThisWeek - 1 : Of == TEXT("Mix") && N < FirstMix;
		});
	}
}

int32 TripDaily::Day() { return FMath::Max(int32(FDateTime::Now().ToUnixTimestamp() / 86400) + DaysLater, 7); }
int32 TripDaily::Week() { return (Day() + 3) / 7; } // from Monday to Sunday
FName TripDaily::NameOf(const TCHAR* Kind, int32 Number) { return FName(*FString::Printf(TEXT("%s@%d"), Kind, Number)); }
int32 TripDaily::BestMedal(FName Name) { return FMath::Clamp(FMath::RoundToInt(FTripBook::Get().Note(Name)), 0, 3); }
FString TripDaily::MedalTitle(int32 Medal) { return Medal <= 0 ? FString() : Medal == 1 ? FString(TEXT("Bronze")) : Medal == 2 ? FString(TEXT("Silver")) : FString(TEXT("Gold")); }
FLinearColor TripDaily::MedalColor(int32 Medal) { return Medal <= 1 ? Hex(0xC07A3E) : Medal == 2 ? Hex(0xCBD5DC) : Mustard; }

bool TripDaily::Make(FName Name, FTripDare& Out)
{
	FString Kind; int32 Number = 0;
	const TArray<FHeadline>& All = Headlines();
	if (!Split(Name, Kind, Number) || All.IsEmpty()) return false;
	const bool bWeek = Kind == TEXT("Week"), bMix = Kind == TEXT("Mix");
	const int32 Salt = bWeek ? 40 : bMix ? 80 : 0;
	TArray<const FHeadline*> Those;
	if (bWeek)
	{
		TArray<const FHeadline*> Long; for (const FHeadline& H : All) if (H.bLong) Long.Add(&H);
		if (Long.Num() < 2) return false;
		// Two headlines at once. They come from one deck, so they're never the same.
		const int32 A = FromDeck(Long.Num(), Salt + 1, Number), B = (A + 1 + FromDeck(Long.Num() - 1, Salt + 2, Number)) % Long.Num();
		Those = { Long[A], Long[B] };
	}
	else Those = { &All[FromDeck(All.Num(), Salt + 1, Number)] };
	const TArray<FName>& Cars = Those[0]->Cars.Num() ? Those[0]->Cars : TripLadders::Cars();
	Out.bFair = true;
	Out.Seed = 1 + (Number * 7919 + Salt * 1009 + 13) % 1000003;
	Out.Car = Cars[FromDeck(Cars.Num(), Salt + 3, Number)];
	Out.Driver = TripLadders::Drivers()[FromDeck(TripLadders::Drivers().Num(), Salt + 4, Number)];
	Out.Route = TripRoutes::All()[FromDeck(TripRoutes::All().Num(), Salt + 5, Number)].Name;
	Out.Gun = FirstGuns()[FromDeck(FirstGuns().Num(), Salt + 6, Number)];
	Out.Level = bWeek ? FName("Hard") : Those[0]->Level;
	for (const FHeadline* H : Those)
	{
		if (Out.Title.Len()) { Out.Title += TEXT(" + "); Out.What += TEXT(". "); }
		Out.Title += H->Title; Out.What += H->What;
		Out.Rules.Append(TripRules::In(H->Rules.Replace(TEXT("Only Gun"), *(TEXT("Only ") + Out.Gun.ToString())))); Out.Stats.Append(TripRules::In(H->Stats));
	}
	Out.Icon = TEXT("trophy");
	if (bWeek) { Out.Count = "Bosses"; Out.Medals = { 2.f, 4.f, 6.f }; }
	else { Out.Count = "Minutes"; Out.Medals = { 4.f, 7.f, 10.f }; }
	Out.Amount = Out.Medals.Last();
	return true;
}

struct FTripDaily : FTripExtra
{
	virtual FName Name() const override { return "Daily"; }

	virtual void Start(ARoadTrip& Trip) override
	{
		// Whoever has been out on the trip of the day finds breakfast on the seat all day long.
		if (!TripDares::IsOrdinary() || !TripSettings::bChallenges || !FTripBook::Get().IsOpen("Feature", "Breakfast") || !TripDaily::BestMedal(TripDaily::NameOf(TEXT("Day"), TripDaily::Day()))) return;
		if (const FTripPart* P = Trip.Meta.RandomSouvenir(0.f, false)) Trip.Meta.Give(Trip, P->Name);
	}

	static void Go(ARoadTrip& Trip) { Trip.Pages.Again(Trip); }

	static void Bank(ARoadTrip& Trip, const FTripDare& D, int32 Medal, float Has)
	{
		FString Kind; int32 Number = 0;
		if (!Split(D.Name, Kind, Number)) return;
		FTripBook& Book = FTripBook::Get();
		if (const FName Key = BestKey(D.Name); Has > Book.Note(Key)) Book.SetNote(Key, Has);
		const int32 Had = TripDaily::BestMedal(D.Name);
		if (Medal > 0 && Kind != TEXT("Mix") && !TripDaily::DaysLater) Passport::DayDone("Survival"); // one of the last days is as good as today's
		if (Medal <= Had) return;
		Book.SetNote(D.Name, float(Medal));
		int32 Pays[3]; PayOf(Kind, Pays);
		float Money = 0.f;
		for (int32 i = Had; i < FMath::Min(Medal, 3); ++i) Money += Pays[i];
		Trip.Meta.Count("Money", Money * (Book.IsOpenAlways("Feature", "PostCard") ? 1.5f : 1.f));
		Trip.Meta.Count("DayMedals", float(Medal - Had));
		if (Medal == 3) Trip.Meta.Count("DayGold", 1.f);
		if (Had > 0) return Forget();
		if (Kind == TEXT("Week")) Trip.Meta.Count("Weeks", 1.f);
		else if (Kind == TEXT("Mix")) Trip.Meta.Count("Mixes", 1.f);
		else Trip.Meta.Count("Days", 1.f);
		Forget();
	}

	struct FDays : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("This week"), TEXT("Surprise trips") }; }
		virtual int32 Columns() const override { return 4; }

		static FTripTile Tile(FName Name, const FString& When, const FString& Note)
		{
			FTripTile T; FTripDare D;
			if (!TripDaily::Make(Name, D)) return T;
			T.Name = Name; T.Title = D.Title; T.Note = Note; T.bCar = true;
			T.Icon = D.Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(D.Car);
			T.Most = 3; T.Level = TripDaily::BestMedal(Name); T.bPicked = T.Level == 3;
			const float Best = FTripBook::Get().Note(BestKey(Name));
			const int32 BestBosses = FMath::FloorToInt(Best);
			T.What = (When.IsEmpty() ? FString() : When + TEXT("\n")) + D.What + TEXT("\n") + TripRoutes::Route(D.Route).Title + TEXT(", ") + TripRoutes::Level(D.Level).Title.ToLower() + TEXT(". ") + FTripBook::TitleOf("Driver", D.Driver) + TEXT(" drives")
				+ (D.Rules.ContainsByPredicate([](const FTripRule& R) { return R.What == "Unarmed"; }) ? FString() : TEXT(" and starts with ") + FTripBook::TitleOf("Card", D.Gun))
				+ (D.Count == "Bosses" ? TEXT("\nMedals for 2, 4 and 6 bosses. Nothing from the shop counts") : TEXT("\nMedals at 4, 7 and 10 minutes. Nothing from the shop counts"))
				+ (Best <= 0.f ? FString() : D.Count == "Bosses" ? FString::Printf(TEXT("\nYour best: %d %s"), BestBosses, BestBosses == 1 ? TEXT("boss") : TEXT("bosses")) : TEXT("\nYour best: ") + Watch(Best * 60.f));
			return T;
		}

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			if (Filter == 1)
			{
				FTripGoal How; const bool bShut = FTripBook::Get().HowToOpen("Feature", "Surprise", How);
				for (int32 i = 0; i < Surprises; ++i)
				{
					FTripTile T = Tile(TripDaily::NameOf(TEXT("Mix"), Hand() * Surprises + i), FString(), FString());
					if (bShut) { T.bOpen = false; T.How = How.What; T.Now = How.Now; T.Need = How.Need; }
					Out.Add(T);
				}
				FTripTile T; T.Name = "Deal"; T.Title = TEXT("Six new ones"); T.Icon = TEXT("fuzzy-dice"); T.What = TEXT("Nothing here you like? Deal six others. There is no end to them");
				if (bShut) { T.bOpen = false; T.How = How.What; T.Now = How.Now; T.Need = How.Need; }
				Out.Add(T);
				return Out;
			}
			const int32 Today = TripDaily::Day();
			Out.Add(Tile(TripDaily::NameOf(TEXT("Day"), Today), DateOf(Today), TEXT("Today")));
			Out.Add(Tile(TripDaily::NameOf(TEXT("Week"), TripDaily::Week()), TEXT("The long one, all week until Sunday"), TEXT("This week")));
			for (int32 i = 1; i < 7; ++i) Out.Add(Tile(TripDaily::NameOf(TEXT("Day"), Today - i), DateOf(Today - i), ShortDay(Today - i)));
			return Out;
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			if (!Tile.bOpen) return false;
			if (Tile.Name == "Deal") { FTripBook::Get().SetNote("Mix.Hand", float((Hand() + 1) % 100000)); return true; }
			TripDares::Want(Tile.Name);
			Go(Trip);
			return true;
		}

		virtual FString Verb(const FTripTile& Tile) const override { return !Tile.bOpen ? FString() : Tile.Name == "Deal" ? FString(TEXT("Deal")) : FString(TEXT("Drive this one")); }

		virtual FString Line() const override
		{
			const FTripBook& Book = FTripBook::Get();
			const int32 Left = 86400 - int32(FDateTime::Now().ToUnixTimestamp() % 86400), Days = FMath::RoundToInt(Book.Total("Days")), Medals = FMath::RoundToInt(Book.Total("DayMedals"));
			return FString::Printf(TEXT("New in %d h %d min      %d %s on %d %s"), Left / 3600, Left / 60 % 60, Medals, Medals == 1 ? TEXT("medal") : TEXT("medals"), Days, Days == 1 ? TEXT("day") : TEXT("days"));
		}
	} Shown;

	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Daily && Headlines().Num() ? &Shown : nullptr; }
};

void TripDaily::Bank(ARoadTrip& Trip, const FTripDare& D, int32 Medal, float Has) { FTripDaily::Bank(Trip, D, Medal, Has); }

FTripExtra& TheTripDaily() { static FTripDaily Only; return Only; }

namespace
{
	FTunePageMaker DaysPage(TEXT("Survival days"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		const auto Play = [Me](FName Which) { if (!ARoadTrip::In(Me->World())) return; TripDares::Want(Which); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); };
		const auto TitleOf = [](FName Which) { FTripDare D; return TripDaily::Make(Which, D) ? D.Title + TEXT(", ") + FTripBook::TitleOf("Car", D.Car) : FString(); };
		P.Number(TEXT("Play as if it were so many days later"), TEXT("days"), NAME_None, 1, -30, 400, 0, [] { return float(TripDaily::DaysLater); }, [](double V) { TripDaily::DaysLater = int32(V); }).Starts(0);
		P.Action(TEXT("Start the trip of the day"), [Play] { Play(TripDaily::NameOf(TEXT("Day"), TripDaily::Day())); }, [TitleOf] { return TitleOf(TripDaily::NameOf(TEXT("Day"), TripDaily::Day())); }).When(OnTrip);
		P.Action(TEXT("Start the trip of the week"), [Play] { Play(TripDaily::NameOf(TEXT("Week"), TripDaily::Week())); }, [TitleOf] { return TitleOf(TripDaily::NameOf(TEXT("Week"), TripDaily::Week())); }).When(OnTrip);
		P.Number(TEXT("Surprise trip number"), TEXT(""), NAME_None, 1, 1, 99999, 0, [] { return float(TestMix); }, [](double V) { TestMix = int32(V); }).Starts(1);
		P.Action(TEXT("Start that surprise trip"), [Play] { Play(TripDaily::NameOf(TEXT("Mix"), TestMix)); }, [TitleOf] { return TitleOf(TripDaily::NameOf(TEXT("Mix"), TestMix)); }).When(OnTrip);
		P.Action(TEXT("Forget the medals of this week"), [] { FTripBook::Get().Prune([](FName N) { const FString S = N.ToString(); return S.StartsWith(TEXT("Day@")) || S.StartsWith(TEXT("Week@")) || S.StartsWith(TEXT("Mix@")); }); }, [] { return FString::Printf(TEXT("%d today"), TripDaily::BestMedal(TripDaily::NameOf(TEXT("Day"), TripDaily::Day()))); });
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
