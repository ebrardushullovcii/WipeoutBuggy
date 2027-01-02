// The dares and the extra luggage: each one starts with its own car and rules, can be won and lost, and leaves nothing behind for an ordinary trip. play tripmore <repo> dares
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "TripDares.h"
#include "TripSave.h"
#include "TripTables.h"

static FTripMore Dares("dares", [](FTripCheck& Say)
{
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	FTripBook& Book = FTripBook::Get();
	const FName Car = Book.Car(), Driver = Book.Driver(), Route = Book.Route(), Level = Book.Hardness();
	int Good = 0, Won = 0, Lost = 0, Timed = 0, All = 0;
	// Copied, since a new trip reads the tables again.
	struct FRow { FString Id; FName Car, Driver, Route, Level, Count; float Amount, Limit; };
	TArray<FRow> Rows; TripTables::Read(TEXT("trip_dares.csv"), [&Rows](const FDataRow& R) { Rows.Add({ R.Cells[0], R.Name("Car"), R.Name("Driver"), R.Name("Route"), R.Name("Level"), R.Name("Count"), R.Num("Amount"), R.Num("Limit") }); });
	for (const FRow& R : Rows)
	{
		++All;
		const FName Name(*R.Id);
		TripDares::Want(Name);
		ARoadTrip* T = Say.Open(3 + All); if (!T) { Say(false, "a dare opens"); return; }
		Say.Drive(T, 8.f);
		TripDares::FOver Is; const bool bIs = TripDares::Is(Is) && Is.Name == Name && !Is.bMet && !Is.bLate;
		const bool bRight = bIs && T->Setup.Car == R.Car && T->Setup.Driver == R.Driver && T->Journey.Route.Name == R.Route && T->Journey.Level.Name == R.Level && !T->IsOver() && !T->bAtFinish;
		Good += bRight; if (!bRight) std::printf("      wrong start: %s, over %d, at the finish %d\n", Str(R.Id).c_str(), T->IsOver(), T->bAtFinish);
		if (R.Limit > 0.f) { ++Timed; }
		if (R.Limit > 0.f && All % 2) // half of those with a clock run out of time, and are won at the second try
		{
			T->News.ExactSeconds = R.Limit * 60.f + 1.f; Say.Drive(T, .1f);
			if (TripDares::Is(Is) && Is.bLate && !Is.bMet && T->bAtFinish && !T->bWonTrip) ++Lost; else std::printf("      not lost: %s\n", Str(R.Id).c_str());
			TripDares::SameAgain(); T = Say.Open(3 + All); Say.Drive(T, .2f);
		}
		else ++Lost;
		const float Had = Book.Total("Dares");
		T->Meta.Best(R.Count, R.Amount); T->Meta.Count(R.Count, R.Amount); Say.Drive(T, .1f);
		const bool bMet = TripDares::Is(Is) && Is.bMet && T->bAtFinish && !T->bWonTrip;
		T->Meta.End(*T);
		if (bMet && Book.Total("Dares") == Had + 1.f && Book.Total(FName(*(TEXT("Dare@") + R.Id))) > 0.f) ++Won; else std::printf("      not won: %s, met %d, dares %.0f after %.0f\n", Str(R.Id).c_str(), bMet, Book.Total("Dares"), Had);
	}
	Say(All == 40 && Good == All, std::to_string(Good) + " of " + std::to_string(All) + " dares start with their own car, driver, route and level, and eight seconds later the car still drives");
	Say(Lost == All, "those with a clock are lost when it runs out (" + std::to_string(Timed) + " have one)");
	Say(Won == All, std::to_string(Won) + " can be won, each counts once and has its trophy");
	// Winning the same one again isn't a second dare.
	TripDares::Want("BumperCars"); ARoadTrip* T = Say.Open(); Say.Drive(T, .2f); T->Meta.Count("Rammed", 9999.f); Say.Drive(T, .1f); T->Meta.End(*T);
	Say(Book.Total("Dares") == 40.f, "the same dare a second time doesn't count again");
	// What was picked in the garage is still there, and the next trip is an ordinary one.
	TripDares::Want(NAME_None);
	Say(Book.Car() == Car && Book.Driver() == Driver && Book.Route() == Route && Book.Hardness() == Level, "the garage still has what was picked");
	T = Say.Open(); Say.Drive(T, .5f);
	TripDares::FOver Is; Say(!TripDares::Is(Is) && T->Setup.Car == Car && T->Arms()->Load.Weapons.Num() > 0, "and the next trip is an ordinary one");
	Say(T->Meta.Sum("Ram") > 0.f && T->Meta.Sum("Luck") > 0.f, "with all trophies on the shelf making it a little easier");
	// A dare that is left and gone on with.
	TripDares::Want("OnFumes"); T = Say.Open(7); Say.Drive(T, 32.f); Say(FTripSave::Keep(*T) && FTripSave::Has(), "a dare can be left");
	TripDares::Want(NAME_None); FTripSave::GoOnNext(); T = Say.Open(7); Say.Drive(T, .2f);
	Say(TripDares::Is(Is) && Is.Name == "OnFumes" && T->Setup.Car == "Motorcycle" && Book.Car() == "Motorcycle", "and gone on with, with its car");
	TripDares::Want(NAME_None);
	// Luggage.
	Book.OpenAll();
	FTripTilePage* Page = TheTripDares().Page(ETripShelf::Dares);
	Say(Page && Page->Tiles(0).Num() == 40 && Page->Tiles(1).Num() == 12 && Page->Tiles(2).Num() == 40, "the page shows 40 dares, 12 bags and 40 trophies");
	T = Say.Open(); const float Health = T->CarMax(), Money = T->Meta.Sum("Money");
	for (const FTripTile& Bag : Page->Tiles(1)) Page->Take(*T, Bag);
	const float Pay = TripDares::ExtraPay(); T = Say.Open(); Say.Drive(T, 1.f);
	Say(Pay > 2.f && FMath::Abs(T->Meta.Sum("Money") - Money - Pay) < .01f && T->CarMax() < Health * .8f && T->Meta.Sum("Crowd") > .3f, "all twelve bags together pay " + std::to_string(int(Pay * 100.f + .5f)) + "% more, and the trip is harder");
	for (const FTripTile& Bag : Page->Tiles(1)) Page->Take(*T, Bag);
	T = Say.Open(); Say(TripDares::ExtraPay() == 0.f && FMath::Abs(T->CarMax() - Health) < 1.f, "unpacked again, nothing of it stays");
});
