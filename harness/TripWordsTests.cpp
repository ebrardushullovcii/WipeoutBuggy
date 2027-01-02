// Regression tests for Road Trip text and code-vs-text bugs (List 4, Job 9).
// Run with: play tripmore <repo> words
#include "TripMore.h"
#include "TripAlbum.h"
#include "TripDaily.h"
#include "TripShop.h"
#include "TripTables.h"
#include "TripVacation.h"
#include "TripDares.h"
#include "TripSecrets.h"

namespace
{
	void RunTripWordsTests(FTripCheck& Say)
	{
		FTripBook& Book = FTripBook::Get();
		const FString Was = Book.Text();
		const bool bWasChallenges = TripSettings::bChallenges;
		TripSettings::bChallenges = true;

		// 1. GoldenTicket souvenir must actually grant +1 roll (TripMeta.cpp:559).
		{
			Book.Forget();
			ARoadTrip* T = Say.Open(7);
			Say(T != nullptr, "words: trip opened");
			if (T)
			{
				const int32 Before = T->Meta.RollsLeft();
				T->Meta.Give(*T, "GoldenTicket", 1);
				const int32 AfterGolden = T->Meta.RollsLeft();
				Say(AfterGolden == Before + 1, "words: GoldenTicket grants +1 roll");
				T->Meta.Give(*T, "SpareKey", 1);
				Say(T->Meta.RollsLeft() == AfterGolden + 2, "words: SpareKey still grants +2 rolls");
			}
		}

		// 2. WorldTour route unlock text and Need must match TripTables::Lands().Num() (9, not 8) (TripBook.cpp:589).
		{
			Book.Forget();
			const int32 Lands = TripTables::Lands().Num();
			const TArray<FTripChoice> Routes = Book.Routes();
			const FTripChoice* WorldTour = Routes.FindByPredicate([](const FTripChoice& C) { return C.Name == "WorldTour"; });
			Say(WorldTour != nullptr, "words: WorldTour route found");
			if (WorldTour)
			{
				Say(FMath::RoundToInt(WorldTour->Need) == Lands, "words: WorldTour unlock Need matches actual land count");
				Say(!WorldTour->How.Contains(TEXT("eight")), "words: WorldTour unlock text does not say eight lands");
			}
		}

		// 3. TripSecrets garage page must not show raw CamelCase Look identifiers (TripSecrets.cpp:125).
		{
			Book.Forget();
			Book.SetNote("Secret.Done.Ship", 1.f);
			Book.SetNote("Secret.Done.Airport", 1.f);
			FTripTilePage* SecPage = TripExtras::Page(ETripShelf::Secrets);
			Say(SecPage != nullptr, "words: Secrets page available");
			if (SecPage)
			{
				bool bHasRawCamel = false;
				for (const FTripTile& Tile : SecPage->Tiles(0))
				{
					if (Tile.What.Contains(TEXT("DeckCaptain")) || Tile.What.Contains(TEXT("RunwayLights"))) bHasRawCamel = true;
				}
				Say(!bHasRawCamel, "words: Secrets page uses readable Look names instead of raw CamelCase IDs");
			}
		}

		// 4. TripAlbum: shop icon from CSV, Target says Weapons (not Everything), singular '1 time', accurate Home line.
		{
			Book.Forget();
			const FTripTile Ware = TripAlbum::TileOf("Ware", "RoadMap");
			Say(Ware.Icon == TEXT("scenic-route"), "words: Album Ware tile uses trip_shop.csv Icon");

			const FTripTile Target = TripAlbum::TileOf("Target", "Surfer");
			Say(Target.What.Contains(TEXT("Weapons")) && !Target.What.Contains(TEXT("Everything")), "words: Album Target tile says Weapons not Everything");

			// Visit Coast once and check for '1 times'
			Book.Totals.Add("Land@Coast", 1.f);
			bool bOneTimes = false;
			for (const FTripTile& Tile : TripAlbum::Album().Tiles(0))
			{
				if (Tile.Name == "Coast" && Tile.What.Contains(TEXT("1 times"))) bOneTimes = true;
			}
			Say(!bOneTimes, "words: Album does not print '1 times so far'");

			const FString HomeLine = TripAlbum::Home().Line();
			Say(!HomeLine.Contains(TEXT("8 of a kind always do")), "words: Home page line does not falsely claim 8 of every kind");
		}

		// 5. TripDaily: no 'starts with the ', no '1 bosses', no '1 medals'.
		{
			Book.Forget();
			const FName Week = TripDaily::NameOf(TEXT("Week"), TripDaily::Week());
			Book.SetNote(FName(*(Week.ToString() + TEXT(".Best"))), 1.f);
			Book.Totals.Add("DayMedals", 1.f);
			Book.Totals.Add("Days", 1.f);
			FTripTilePage* DailyPage = TripExtras::Page(ETripShelf::Daily);
			Say(DailyPage != nullptr, "words: Daily page available");
			if (DailyPage)
			{
				bool bBadThe = false, bOneBosses = false;
				for (const FTripTile& Tile : DailyPage->Tiles(0))
				{
					if (Tile.What.Contains(TEXT("starts with the "))) bBadThe = true;
					if (Tile.What.Contains(TEXT("1 bosses"))) bOneBosses = true;
				}
				Say(!bBadThe, "words: Daily tiles do not use awkward 'starts with the ' prefix");
				Say(!bOneBosses, "words: Daily weekly tile does not print '1 bosses'");
				Say(!DailyPage->Line().Contains(TEXT("1 medals")), "words: Daily footer does not print '1 medals'");
			}
		}

		// 6. TripShop: no '1 are still missing'.
		{
			Book.Forget();
			const TArray<FTripWare> Wares = Book.Shop();
			const FTripWare* First = Wares.FindByPredicate([](const FTripWare& W) { return !W.IsFull() && W.Price > 1; });
			Say(First != nullptr, "words: found buyable shop ware");
			if (First)
			{
				Book.Pay(First->Price - 1);
				bool bOneAre = false;
				for (const FTripTile& Tile : TripShop::Page().Tiles(0))
				{
					if (Tile.What.Contains(TEXT("1 are still missing"))) bOneAre = true;
				}
				Say(!bOneAre, "words: Shop tile does not print '1 are still missing'");
			}
		}

		TripSettings::bChallenges = bWasChallenges;
		Book.Read(Was);
	}

	static FTripMore WordsTests("words", RunTripWordsTests);
}
