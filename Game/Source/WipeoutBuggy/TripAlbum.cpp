// The album: everything there is to find on trips, and what is still missing. It reads what trips have counted, so nothing has to be written down twice.
// Also the cards that stay at home.
#include "TripAlbum.h"
#include "TripPacking.h"
#include "Challenges.h"
#include "GameData.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripDares.h"
#include "TripLaps.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TripTrims.h"

namespace
{
	FName Of(const TCHAR* Front, FName Name) { return FName(*(Front + Name.ToString())); }
	FString Times(float N) { return FString::Printf(TEXT("%s times so far"), *Sign::Number(FMath::RoundToInt(N))); }

	/** The weapons and effects a trip can offer, without those that need towers. */
	void EachOf(const TCHAR* Table, bool bSupers, TFunctionRef<void(FName, const FDataRow&)> Do)
	{
		for (const FDataRow& R : FGameData::Get().TripTable(Table).Rows)
		{
			const FName Name(*R.Cells[0]);
			if ((!R.Columns->Contains("Ready") || R.Flag("Ready")) && !TripCards::NeedsTowers(Name) && (R.Columns->Contains("Kind") && R.Text("Kind") == TEXT("Super")) == bSupers) Do(Name, R);
		}
	}

	struct FSight { FName Name; FString Title, Where; };
	const TArray<FSight>& Sights()
	{
		static TArray<FSight> Out;
		if (Out.Num()) return Out;
		TMap<FName, FString> Lands;
		TripTables::Read(TEXT("trip_zones.csv"), [&Lands](const FDataRow& R) { Lands.Add(FName(*R.Cells[0]), R.Text("DisplayName")); });
		TripTables::Read(TEXT("trip_scenery.csv"), [&Lands](const FDataRow& R) { if (R.Text("Kind") == TEXT("Sight")) Out.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), Lands.FindRef(R.Name("Zone")) }); });
		return Out;
	}

	struct FAlbumPage : FTripTilePage
	{
		enum EWhat { Everything, Weapons, Effects, Stunts, Souvenirs, Rules, Surfers, Bosses, Places, Garage, Laps };

		virtual TArray<FString> Filters() const override { return { TEXT("All"), TEXT("Weapons"), TEXT("Effects"), TEXT("Stunts"), TEXT("Souvenirs"), TEXT("Rules"), TEXT("Surfers"), TEXT("Bosses"), TEXT("Places"), TEXT("Garage"), TEXT("Laps") }; }
		virtual int32 Columns() const override { return 7; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			const FTripBook& Book = FTripBook::Get();
			// One that was never met is a shadow. Whoever could have it already sees its name, and a locked one says what to do.
			const auto Add = [&](FName Name, const FString& Title, const FString& What, const FString& Icon, float Has, FName Kind, const TCHAR* Where)
			{
				FTripTile T;
				T.Name = Name; T.Title = Title; T.Icon = Icon;
				T.bHidden = Has <= 0.f;
				T.What = T.bHidden ? FString(Where) : What + TEXT(". ") + Times(Has);
				FTripGoal How;
				if (T.bHidden && !Kind.IsNone() && Book.HowToOpen(Kind, Name, How)) { T.bOpen = false; T.How = How.What; T.Now = How.Now; T.Need = How.Need; T.What = TEXT("It has to be opened first"); }
				T.bNew = !Kind.IsNone() && Book.IsNew(Kind, Name);
				Out.Add(T);
			};
			const auto Want = [Filter](EWhat What) { return Filter == Everything || Filter == What; };
			if (Want(Weapons))
			{
				EachOf(TEXT("weapons"), false, [&](FName N, const FDataRow& R) { Add(N, R.Text("DisplayName"), R.Text("What"), FLootScreen::Icon(N), Book.Total(Of(TEXT("Had@"), N)), "Card", TEXT("It turns up on the cards")); });
				EachOf(TEXT("weapons"), true, [&](FName N, const FDataRow& R) { Add(N, R.Text("DisplayName"), R.Text("What"), FLootScreen::Icon(N), Book.Total(Of(TEXT("Super@"), N)), NAME_None, TEXT("Two weapons that fit together become this one")); });
			}
			if (Want(Effects)) EachOf(TEXT("effects"), false, [&](FName N, const FDataRow& R) { Add(N, R.Text("DisplayName"), R.Text("What"), FLootScreen::Icon(N), Book.Total(Of(TEXT("Had@"), N)), "Card", TEXT("It turns up on the cards")); });
			for (const FTripPart& P : TripCards::All())
				if (P.Kind == ETripCard::Stunt ? Want(Stunts) : P.Kind == ETripCard::Souvenir ? Want(Souvenirs) : P.Kind == ETripCard::Rule && Want(Rules))
					Add(P.Name, P.Title, P.What, FLootScreen::Icon(P.Name), Book.Total(Of(TEXT("Had@"), P.Name)), "Card", P.Kind == ETripCard::Stunt ? TEXT("It turns up on the cards") : P.Kind == ETripCard::Souvenir ? TEXT("Somewhere in a chest") : TEXT("A boss leaves it behind"));
			for (const bool bBoss : { false, true })
				if (Want(bBoss ? Bosses : Surfers))
					for (const FDataRow& R : FGameData::Get().Table(TEXT("enemies")).Rows)
						if (const FName N(*R.Cells[0]); (R.Text("Kind") == TEXT("Boss")) == bBoss)
							Add(N, R.Text("DisplayName"), bBoss ? TEXT("Beaten") : TEXT("Sent flying"), SRoundScreens::EnemyIcon(N), Book.Total(Of(TEXT("Beat@"), N)), NAME_None, bBoss ? TEXT("Waits for you at the end of a stretch") : TEXT("Somewhere in the crowd"));
			if (Want(Places))
			{
				TripTables::Read(TEXT("trip_zones.csv"), [&](const FDataRow& R) { const FName N(*R.Cells[0]); Add(N, R.Text("DisplayName"), TEXT("You were here"), TEXT("trip-") + N.ToString().ToLower(), Book.Total(Of(TEXT("Land@"), N)), NAME_None, TEXT("An exit leads there")); });
				for (const FSight& S : Sights()) Add(S.Name, S.Title, S.Where, FString(), Book.Total(Of(TEXT("Sight@"), S.Name)), NAME_None, *FString::Printf(TEXT("Hold your ground at every sight in %s"), *S.Where));
			}
			if (Want(Garage)) for (const bool bCars : { true, false })
				for (const FTripChoice& C : bCars ? Book.Cars() : Book.Drivers())
				{
					FTripTile T;
					T.Name = C.Name; T.Title = C.Title; T.What = C.What; T.How = C.How; T.Now = C.Now; T.Need = C.Need; T.bOpen = C.bOpen; T.bCar = bCars; T.bNew = Book.IsNew(bCars ? "Car" : "Driver", C.Name);
					T.Icon = !bCars ? FChallenges::Icon(C.Name) : C.Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(C.Name);
					Out.Add(T);
				}
			if (Want(Laps))
			{
				for (const TripLaps::FLapInfo& L : TripLaps::AllLaps())
				{
					const FString Desc = FString::Printf(TEXT("Endless lap %d: %s"), L.Number, *L.Title);
					const FString Where = FString::Printf(TEXT("Finish lap %d in endless to win this trophy"), L.Number);
					Add(L.Name, L.Trophy, Desc, L.Icon, Book.Total(Of(TEXT("LapTrophy@"), L.Name)), NAME_None, *Where);
					Out.Last().Color = Sign::Hex(0xB8860B);
				}
			}
			return Out;
		}

		virtual FString Line() const override
		{
			int32 Found = 0, All = 0;
			TripAlbum::Count(Found, All);
			return FString::Printf(TEXT("%d of %d found"), Found, All);
		}
	};

	// ---------------------------------------------------------------- at home

	/** So many of a kind have to stay in, or the cards would run dry. */
	int32 Least(ETripCard Kind) { return Kind == ETripCard::Weapon || Kind == ETripCard::Effect || Kind == ETripCard::Souvenir ? 8 : 3; }

	struct FMine { FName Name; FString Title, What; ETripCard Kind; };
	TArray<FMine> Mine()
	{
		TArray<FMine> Out;
		const FTripBook& Book = FTripBook::Get();
		for (const bool bEffects : { false, true })
			EachOf(bEffects ? TEXT("effects") : TEXT("weapons"), false, [&](FName N, const FDataRow& R) { if (Book.IsOpen("Card", N)) Out.Add({ N, R.Text("DisplayName"), R.Text("What"), bEffects ? ETripCard::Effect : ETripCard::Weapon }); });
		for (const FTripPart& P : TripCards::All()) if (P.Kind != ETripCard::TuneUp && Book.IsOpen("Card", P.Name)) Out.Add({ P.Name, P.Title, P.What, P.Kind });
		return Out;
	}

	struct FHomePage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("All"), TEXT("Weapons"), TEXT("Effects"), TEXT("Stunts"), TEXT("Souvenirs"), TEXT("Rules") }; }
		virtual int32 Columns() const override { return 7; }
		virtual FString Verb(const FTripTile& T) const override { return !T.bOpen ? TEXT("Take along again") : T.bPicked || !CanPin(T.Name) ? TEXT("Leave at home") : TEXT("Always take along"); }

		/** Only where a trip doesn't take all of a kind, and while there is a pin left. */
		static bool CanPin(FName Card)
		{
			const TArray<FMine> Cards = Mine();
			const FMine* It = Cards.FindByPredicate([Card](const FMine& M) { return M.Name == Card; });
			if (!It || TripPacking::Pinned(It->Kind) >= TripPacking::Pins) return false;
			const int32 Most = TripPacking::Most(It->Kind);
			int32 N = 0; for (const FMine& M : Cards) N += M.Kind == It->Kind && !FTripBook::Get().StaysHome(M.Name);
			return Most > 0 && N > Most;
		}

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			static const ETripCard Kinds[] = { ETripCard::Keep, ETripCard::Weapon, ETripCard::Effect, ETripCard::Stunt, ETripCard::Souvenir, ETripCard::Rule };
			TArray<FTripTile> Out;
			for (const FMine& M : Mine())
			{
				if (Filter > 0 && Filter < UE_ARRAY_COUNT(Kinds) && M.Kind != Kinds[Filter]) continue;
				FTripTile T;
				T.Name = M.Name; T.Title = M.Title; T.Icon = FLootScreen::Icon(M.Name);
				T.bOpen = !FTripBook::Get().StaysHome(M.Name); T.bPicked = T.bOpen && TripPacking::IsPinned(M.Name);
				T.Note = !T.bOpen ? FString(TEXT("At home")) : T.bPicked ? FString(TEXT("Always")) : FString();
				T.What = !T.bOpen ? M.What + TEXT(". It stays at home and never turns up") : T.bPicked ? M.What + TEXT(". It always comes along") : M.What;
				T.bNew = FTripBook::Get().IsNew("Card", M.Name);
				Out.Add(T);
			}
			return Out;
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& T) override
		{
			// Enter goes around: comes along when there is room, always comes along, stays at home.
			const TArray<FMine> Cards = Mine();
			const FMine* It = Cards.FindByPredicate([&T](const FMine& M) { return M.Name == T.Name; });
			if (!It) return false;
			if (T.bOpen && !T.bPicked && CanPin(T.Name)) return TripPacking::Pin(T.Name, It->Kind, true);
			if (!FTripBook::Get().LeaveHome(T.Name, T.bOpen)) return T.bPicked && TripPacking::Pin(T.Name, It->Kind, false);
			if (T.bPicked) TripPacking::Pin(T.Name, It->Kind, false);
			return true;
		}

		virtual FString Line() const override
		{
			int32 N = 0, At = 0;
			for (const FMine& M : Mine()) { ++N; At += FTripBook::Get().StaysHome(M.Name); }
			if (TripPacking::Weapons <= 0 && TripPacking::Effects <= 0) return FString::Printf(TEXT("%d of %d cards come along, and 8 of a kind always do"), N - At, N);
			return FString::Printf(TEXT("Every trip packs %d weapons and %d effects that go together. %d pinned, %d at home"), TripPacking::Weapons, TripPacking::Effects, TripPacking::Pinned(ETripCard::Weapon) + TripPacking::Pinned(ETripCard::Effect), At);
		}
	};
}

FTripTile TripAlbum::TileOf(FName Kind, FName Name)
{
	FTripTile T;
	T.Name = Name; T.Title = FTripBook::TitleOf(Kind, Name);
	if (Kind == "Car" || Kind == "Driver")
	{
		T.bCar = Kind == "Car";
		for (const FTripChoice& C : T.bCar ? FTripBook::Get().Cars() : FTripBook::Get().Drivers()) if (C.Name == Name) T.What = C.What;
		T.Icon = !T.bCar ? FChallenges::Icon(Name) : Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Name);
		return T;
	}
	if (Kind == "Feature") { TripTables::Read(TEXT("trip_features.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Name) T.What = R.Text("What"); }); T.Color = Sign::Hex(0x2F7DB8); return T; }
	if (Kind == "Look") { T.Icon = TEXT("air-freshener"); T.What = TEXT("Something for the car to wear. It is on the page of secrets"); T.Color = Sign::Hex(0xD4A024); return T; }
	if (Kind == "Trim") { if (const TripTrims::FTrim* X = TripTrims::Find(Name)) { T.Icon = X->Icon; T.What = X->What; } T.Color = Sign::Hex(0x1A7F8C); T.bDisc = true; return T; }
	if (Kind == "Trophy") { if (TripDares::Trophy(Name, T.Title, T.What)) T.Icon = TripDares::Icon(Name); else if (TripLaps::Trophy(Name, T.Title, T.What)) T.Icon = TripLaps::IconOf(Name); T.Color = Sign::Hex(0xB8860B); return T; }
	if (Kind == "Ware") { TripTables::Read(TEXT("trip_shop.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Name) T.What = R.Text("What"); }); T.Icon = TEXT("shop-") + FLootScreen::Icon(Name); T.Color = Sign::Hex(0x2E8B57); return T; }
	if (Kind == "Target") { T.Icon = SRoundScreens::EnemyIcon(Name); T.What = FString::Printf(TEXT("You know this one. Everything hits %d%% harder"), FMath::RoundToInt(FTripBook::TargetMore * 100.f)); return T; }
	if (Kind == "Local") { T.Icon = TEXT("trip-") + Name.ToString().ToLower(); T.What = FString::Printf(TEXT("You know your way around. %d%% more XP and money here"), FMath::RoundToInt(FTripBook::LocalMore * 100.f)); return T; }
	if (Kind == "Skill" || Kind == "Skill3") { T.Icon = FLootScreen::Icon(Name); T.What = Kind == "Skill" ? TEXT("Comes at level 2 whenever it is new on a trip") : TEXT("Comes at level 3 whenever it is new on a trip"); return T; }
	if (Kind == "Badge") { T.What = TEXT("Wear it and start every trip with one card of this set"); T.Color = Sign::Hex(0xB23A48); return T; }
	if (Kind == "Ware") { TripTables::Read(TEXT("trip_shop.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Name) { T.What = R.Text("What"); T.Icon = R.Text("Icon"); } }); return T; }
	if (Kind == "Target") { T.Icon = SRoundScreens::EnemyIcon(Name); T.What = FString::Printf(TEXT("You know how they move by now. Weapons hit them %d%% harder"), FMath::RoundToInt(FTripBook::TargetMore * 100.f)); return T; }
	if (Kind == "Local") { T.Icon = TEXT("trip-") + Name.ToString().ToLower(); T.What = FString::Printf(TEXT("People wave at you here. %d%% more XP and money in this land"), FMath::RoundToInt(FTripBook::LocalMore * 100.f)); return T; }
	T.Icon = FLootScreen::Icon(Name);
	if (Kind == "Skill" || Kind == "Skill3") { T.What = Kind == "Skill" ? TEXT("You know how to use it now. It starts at level 2 when it comes onto the car") : TEXT("Nobody is better with it. It starts at level 3 when it comes onto the car"); return T; }
	if (const FTripPart* P = TripCards::Find(Name)) { T.What = P->What; return T; }
	for (const TCHAR* Table : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().Table(Table).Find(Name)) { T.What = R->Text("What"); return T; }
	return T;
}

FTripTilePage& TripAlbum::Album() { static FAlbumPage Page; return Page; }
FTripTilePage& TripAlbum::Home() { static FHomePage Page; return Page; }

void TripAlbum::Count(int32& Found, int32& All)
{
	const TArray<FTripTile> Tiles = Album().Tiles(0);
	All = Tiles.Num(); Found = 0;
	for (const FTripTile& T : Tiles) Found += T.bOpen && !T.bHidden;
}

bool FTripBook::LeaveHome(FName Card, bool bHome)
{
	if (!bHome) { Home.Remove(Card); Save(); return true; }
	const TArray<FMine> Cards = Mine();
	const FMine* It = Cards.FindByPredicate([Card](const FMine& M) { return M.Name == Card; });
	if (!It) return false;
	int32 Left = 0;
	for (const FMine& M : Cards) Left += M.Kind == It->Kind && !Home.Contains(M.Name);
	if (Left <= Least(It->Kind)) return false;
	Home.Add(Card);
	Save();
	return true;
}
