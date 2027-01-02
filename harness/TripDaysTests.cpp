// The trip of the day, the one of the week, surprise trips and detours. play tripmore <repo> days
#include "TripMore.h"
#include "Arsenal.h"
#include "TripDaily.h"
#include "TripDares.h"
#include "TripDetours.h"
#include "TripLadders.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSave.h"
#include <set>

static FTripMore Days("days", [](FTripCheck& Say)
{
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	FTripBook& Book = FTripBook::Get();
	const int32 Today = TripDaily::Day();
	// Two years of days, a year of weeks and a thousand surprises: each can be made, and no two days in a row share a headline, a car or a route.
	int Made = 0, Same = 0; std::set<std::string> Heads, Cars, Routes, Guns; FTripDare Was;
	for (int32 i = 0; i < 730; ++i)
	{
		FTripDare D; Made += TripDaily::Make(TripDaily::NameOf(TEXT("Day"), Today + i), D) && D.bFair && D.Seed && D.Medals.Num() == 3 && !D.Car.IsNone() && !D.Gun.IsNone();
		Same += D.Title == Was.Title || D.Route == Was.Route || D.Gun == Was.Gun; Was = D;
		Heads.insert(Str(D.Title)); Cars.insert(Str(D.Car.ToString())); Routes.insert(Str(D.Route.ToString())); Guns.insert(Str(D.Gun.ToString()));
	}
	Say(Made == 730 && !Same, "two years of days, never the same headline, route or weapon twice in a row");
	Say(Heads.size() >= 24 && Cars.size() == size_t(TripLadders::Cars().Num()) && Routes.size() == size_t(TripRoutes::All().Num()) && Guns.size() > 20, std::to_string(Heads.size()) + " headlines, " + std::to_string(Cars.size()) + " cars, " + std::to_string(Routes.size()) + " routes and " + std::to_string(Guns.size()) + " first weapons turn up");
	Made = 0; for (int32 i = 0; i < 52; ++i) { FTripDare D; Made += TripDaily::Make(TripDaily::NameOf(TEXT("Week"), TripDaily::Week() + i), D) && D.Title.Contains(TEXT(" + ")) && D.Count == "Bosses"; }
	for (int32 i = 0; i < 1000; ++i) { FTripDare D; Made += TripDaily::Make(TripDaily::NameOf(TEXT("Mix"), i), D); }
	{ FTripDare D; Made -= TripDaily::Make("Day@", D) ? 0 : 0; Made -= TripDaily::Make("BumperCars", D); }
	Say(Made == 1052, "and so can 52 weeks and a thousand surprise trips");

	// Every headline on the road: the right car, and nothing that was bought or won counts.
	Book.OpenAll(); Book.BuyAll();
	int Good = 0; std::set<std::string> Played;
	for (int32 i = 0; i < 60 && Played.size() < Heads.size(); ++i)
	{
		const FName Name = TripDaily::NameOf(TEXT("Day"), Today + i); FTripDare D; TripDaily::Make(Name, D);
		if (!Played.insert(Str(D.Title)).second) continue;
		TripDares::Want(Name); ARoadTrip* T = Say.Open(0); Say.Drive(T, 6.f);
		TripDares::FOver Is;
		const bool bRight = TripDares::Is(Is) && Is.bDay && T->Setup.Car == D.Car && T->Setup.Driver == D.Driver && T->Journey.Route.Name == D.Route && T->Seed() == D.Seed && !T->IsOver() && Book.Extras(D.Car).IsEmpty() && TripLadders::Rank(D.Car) == 0 && !TripDares::IsOrdinary();
		if (!bRight) std::printf("      wrong: %s\n", Str(D.Title).c_str()); Good += bRight;
	}
	Say(Good == int(Heads.size()), std::to_string(Good) + " headlines start with their own car, driver, route and land, and without anything from the shop");

	// The same driving gives the same trip, for somebody with everything and for somebody with nothing.
	const FName First = TripDaily::NameOf(TEXT("Day"), Today);
	const auto Run = [&]() { TripDares::Want(First); ARoadTrip* T = Say.Open(0); Say.Drive(T, 20.f); return Str(FString::Printf(TEXT("%d %d %.1f %.1f"), T->News.Kills, T->Rank, T->CarMax(), T->Car()->GetActorLocation().X)); };
	const std::string Rich = Run(); const FString Full = Book.Text(); Book.Forget(); const std::string Poor = Run();
	Say(Rich == Poor, "a full garage and an empty one play the very same trip (" + Rich + " and " + Poor + ")");
	Book.Read(Full);

	// Medals.
	Book.Forget(); TripDares::Want(First); ARoadTrip* T = Say.Open(0); Say.Drive(T, .2f);
	FTripDare D; TripDaily::Make(First, D);
	T->Meta.Best("Minutes", 4.1f); Say.Drive(T, .1f); TripDares::FOver Is;
	Say(TripDares::Is(Is) && Is.Medal == 1 && !Is.bMet && !T->bAtFinish, "bronze at 4 minutes, and the trip goes on");
	Say(FTripSave::Keep(*T) || T->News.RoundSeconds < 30.f, "it can be left");
	const int32 Had = Book.Money(); T->Meta.End(*T); const int32 Paid = Book.Money() - Had;
	Say(Paid >= 150 && TripDaily::BestMedal(First) == 1 && Book.Total("Days") == 1.f && Book.Total("DayMedals") == 1.f, "it pays " + std::to_string(Paid) + " and is in the book");
	T = Say.Open(0); Say.Drive(T, .2f); T->Meta.Best("Minutes", 10.f); Say.Drive(T, .1f);
	Say(TripDares::Is(Is) && Is.Medal == 3 && Is.bMet && T->bAtFinish && !T->bWonTrip, "gold at 10 minutes ends it");
	T->Meta.End(*T); Say(TripDaily::BestMedal(First) == 3 && Book.Total("Days") == 1.f && Book.Total("DayMedals") == 3.f && Book.Total("DayGold") == 1.f && Book.Total("Dares") == 0.f && Book.Total("Wins") == 0.f, "the same day counts once, the medals only the new ones, and it's neither a dare nor a win");
	const float Medals = Book.Total("DayMedals"); T = Say.Open(0); Say.Drive(T, .2f); T->Meta.Best("Minutes", 10.f); Say.Drive(T, .1f); T->Meta.End(*T);
	Say(Book.Total("DayMedals") == Medals, "again brings nothing more");
	TripDaily::DaysLater = 9; TripDares::Want(TripDaily::NameOf(TEXT("Day"), TripDaily::Day())); T = Say.Open(0); Say.Drive(T, .2f); T->Meta.Best("Minutes", 4.1f); Say.Drive(T, .1f); T->Meta.End(*T);
	Say(!TripDaily::BestMedal(First) && Book.Total("Days") == 2.f, "nine days later the old one is gone from the book and the count stays"); TripDaily::DaysLater = 0;

	// Left and gone on with.
	Book.Forget(); Book.OpenAll(); Book.BuyAll(); TripDares::Want(First); T = Say.Open(0); Say.Drive(T, 32.f); const float Most = T->CarMax();
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "a trip of the day can be left"); TripDares::Want(NAME_None); FTripSave::GoOnNext(); T = Say.Open(0); Say.Drive(T, .2f);
	Say(TripDares::Is(Is) && Is.Name == First && T->Setup.Car == D.Car && FMath::Abs(T->CarMax() - Most) < 1.f, "and goes on with its car and still without the shop");

	// The page.
	TripDares::Want(NAME_None); FTripTilePage* Page = TheTripDaily().Page(ETripShelf::Daily);
	Say(Page && Page->Tiles(0).Num() == 8 && Page->Tiles(1).Num() == 7, "the page shows seven days, the week and six surprises with a tile for new ones");
	const FString Before = Page->Tiles(1)[0].Title + Page->Tiles(1)[1].Title; Page->Take(*T, Page->Tiles(1)[6]); Say(Before != Page->Tiles(1)[0].Title + Page->Tiles(1)[1].Title, "which deals six others");
	{ const FTripTile Tile = Page->Tiles(1)[2]; Page->Take(*T, Tile); T = Say.Open(0); Say.Drive(T, .2f); Say(TripDares::Is(Is) && Is.Name == Tile.Name, "and Enter drives one"); TripDares::Want(NAME_None); }

	// An ordinary trip afterwards is an ordinary one.
	Book.Forget(); T = Say.Open(0); Say.Drive(T, .5f); Say(!TripDares::Is(Is) && TripDares::Running().IsNone() && T->Setup.Car == Book.Car() && Book.Loan.Seed == 0, "the next trip is an ordinary one again");

	// Detours.
	const FName Road = "CoastRoad";
	Say(!TripDetours::IsOpen(Road) && TripDetours::Tiles().Num() == TripRoutes::All().Num() && !TripDetours::Tiles()[0].bOpen, "detours are shut before a win on hard");
	Book.Pick("Level", "Hard"); T = Say.Open(0); Say.Drive(T, .2f); T->bWonTrip = true; T->Meta.End(*T);
	Say(TripDetours::IsOpen(Road) && !TripDetours::IsOpen("RedDust"), "a win on hard opens those of that route");
	Book.Pick("Level", "Easy"); int Steps = 0; float Crowd = 0.f;
	for (int32 i = 1; i <= TripDetours::Steps(); ++i)
	{
		TripDares::Want(TripDetours::Next(Road)); T = Say.Open(0); Say.Drive(T, 3.f);
		FString Title, Next; const bool bIs = TripDares::Detour(Title, Next) && !TripDares::Is(Is) && T->Journey.Level.Name == "Hard" && T->Setup.Car == Book.Car() && !T->IsOver();
		Crowd = T->Meta.Sum("Crowd"); T->bWonTrip = true; T->Meta.End(*T); T->Meta.End(*T);
		const bool bDone = TripDetours::Done(Road) == i; Steps += bIs && bDone; if (!bIs || !bDone) std::printf("      step %d: started %d, done %d\n", i, bIs, TripDetours::Done(Road));
	}
	Say(Steps == 10 && Crowd > .2f && Book.Total("Detours") == 10.f && Book.Best("DetourTop") == 10.f, "all ten steps can be driven and won one after the other, each counts once");
	Say(TripDetours::Tiles()[0].bPicked && TripDetours::After(TripDetours::NameOf(Road, 10)) == TripDetours::NameOf(Road, 10), "after the last one there is no next");
	TripDares::Want(NAME_None); T = Say.Open(0); Say.Drive(T, .5f); FString A, B; Say(!TripDares::Detour(A, B) && T->Meta.Sum("FoeHealth") <= 0.f && T->Journey.Level.Name == "Easy", "and the next trip has none of their rules");
	// What they open.
	Book.OpenAll(); const int32 Rolls = T->Meta.RollsLeft(); T = Say.Open(0); Say.Drive(T, 3.f); Say(T->Rank > 3 || T->IsPicking(), "a veteran starts three levels up"); Say(T->Meta.RollsLeft() == Rolls + 1, "with one more roll");
	Book.Forget();
});
