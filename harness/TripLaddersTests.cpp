// The ladders of cars and drivers: miles, steps, what each step gives, the rules that only one car has, and the second specials. play tripmore <repo> ladders
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripLadders.h"
#include "Dom/JsonObject.h"
#include <set>

static FTripMore Ladders("ladders", [](FTripCheck& Say)
{
	using namespace TripLadders;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	ForcedCar = ForcedDriver = INDEX_NONE; TryRule = 0;
	// The table.
	bool bWhole = Cars().Num() == 15 && Drivers().Num() == 15; std::set<std::string> Rules;
	for (const TArray<FName>* List : { &Cars(), &Drivers() }) for (const FName N : *List) for (int i = 1; i <= Most(N); ++i)
	{
		const FTripStep* S = Find(N, i); if (!S || S->Words.IsEmpty()) { bWhole = false; std::printf("      no step %d for %s\n", i, Str(N.ToString()).c_str()); continue; }
		const bool bWas = bWhole;
		if (S->Kind == "Rule" || S->Kind == "Second") bWhole &= Rules.insert(Str(S->Title)).second;
		if (S->Kind == "Gun") bWhole &= FGameData::Get().TripTable(TEXT("weapons")).Find(S->What) != nullptr && !TripCards::NeedsTowers(S->What);
		if (S->Kind == "Stunt" || S->Kind == "Souvenir") bWhole &= TripCards::Find(S->What) != nullptr;
		if (bWas && !bWhole) std::printf("      wrong: %s %d %s\n", Str(N.ToString()).c_str(), i, Str(S->What.ToString()).c_str());
	}
	Say(bWhole && Rules.size() == 45, "15 cars with ten steps, 15 drivers with seven, and 45 rules and specials that exist only once");
	// Miles.
	ARoadTrip* T = Say.Open(); if (!T) { Say(false, "a trip opens"); return; }
	Say(Rank("Buggy") == 0 && Miles("Buggy") == 0.f, "everybody starts at the bottom");
	for (int i = 0; i < 5; ++i) { Say.Drive(T, 1.f); T->Meta.Count("Metres", 1500.f); } Say.Drive(T, 1.f);
	const int Live = Rank("Buggy"); const float Has = Miles("Buggy");
	Say(Live > 0 && Miles("NanaNitro") == Has && T->Meta.Counts().FindRef("Ranks") >= Live, "driving gives miles to the car and the driver, and steps count for challenges");
	T->Meta.End(*T); Say(FMath::Abs(Book.Note("Ladder.Buggy") - Has) < .01f, "the end of a trip writes them down");
	const float Steps = Book.Total("Ranks"); T->Meta.End(*T); Say(FMath::Abs(Book.Note("Ladder.Buggy") - Has) < .01f && Book.Total("Ranks") == Steps && Steps > 0.f, "and a second end doesn't count them twice");
	// What the steps give at the start.
	Book.OpenAll(); SetRank("Buggy", 9); SetRank("NanaNitro", 7);
	T = Say.Open(); Say(T->Meta.Stunt("BunnyHop") == 1 && T->Meta.Souvenir("Bobblehead") >= 1 && T->Meta.Souvenir("RacingStripes") == 1 && T->Arms()->Load.Weapons[0].Level >= 2 && T->Meta.Special.Charge >= 1.f, "stunt, souvenirs, a better weapon and a full special are there from the start");
	FTripTilePage* Page = TheTripLadders().Page(ETripShelf::Ranks);
	Say(Page && Page->Tiles(0).Num() == 15 && Page->Tiles(1).Num() == 15, "the page shows 15 cars and 15 drivers");
	const auto Tile = [&](int Filter, FName N) { for (const FTripTile& X : Page->Tiles(Filter)) if (X.Name == N) return X; return FTripTile(); };
	Say(Page->Take(*T, Tile(0, "Buggy")) && Page->Take(*T, Tile(1, "NanaNitro")), "another first weapon and the other special can be picked");
	T = Say.Open(); Say(T->Arms()->Load.Weapons[0].Name == "PersonalWave" && T->Meta.Special.Title == TripDriverRanks::SecondTitle("NanaNitro"), "and the next trip has them");
	// Every rule does something, and the numbers come back once it's gone.
	for (const FName Car : Cars())
	{
		TryRule = Cars().IndexOfByKey(Car) + 1;
		T = Say.Open(5);
		for (int i = 0; i < 40 * 60; ++i)
		{
			T->HealCar(T->CarMax()); if (T->IsPicking()) T->Choose(0);
			if (i % 90 == 0) for (int k = 0; k < 6; ++k) T->Send("Surfer", T->Ahead(14.f + 3.f * k, k % 2 ? 3.f : -3.f), 20.f);
			// Everything a driver can do, as if they did it.
			FTripMoves Did; Did.At = T->Car()->GetActorLocation(); Did.C = FVector2f(Did.At.X, Did.At.Y); Did.Way = FVector2f(1, 0); Did.Speed = i % 600 < 60 ? 1.f : 15.f; Did.Pace = Did.Speed / 15.f;
			Did.Rams = i % 6 == 0; Did.Shaves = i % 20 == 0; Did.Stars = i % 30 == 0; Did.Kills = i % 10 == 0; Did.Circles = i % 400 == 399; Did.Levels = i % 900 == 899; Did.bBoost = i % 300 < 100;
			if (i % 250 == 249) { Did.bLanded = Did.bClean = true; Did.Air = .9f; Did.Flips = 1; } Did.bAir = i % 250 > 200; if (i % 280 == 279) Did.Drift = 1.2f;
			// Ice breaker needs somebody cold in front of the car, and which weapons the cards bring is luck.
			if (Car == "SnowCat" && i % 30 == 0) for (FSurfer* S : T->Crowd()->Gather(Did.C, 1500.f)) if (!S->bDead) T->Crowd()->Chill(*S, .2f, 1.f);
			if (Car == "Lawnmower") { const float A = i * .02f; Did.C += FVector2f(FMath::Cos(A), FMath::Sin(A)) * 900.f; }
			for (const auto& R : TheTripCarRules().On) if (R.Car == "LostLuggage" && !R.bBig && R.N) Did.C = R.Spots[0].At;
			PretendTripMoves = &Did; Say.World->Step(1.f / 60.f); PretendTripMoves = nullptr;
		}
		const int A = TheTripCarRules().Went.FindRef(FName(*(Car.ToString() + TEXT("5")))), B = TheTripCarRules().Went.FindRef(FName(*(Car.ToString() + TEXT("10"))));
		Say(A > 0 && B > 0, Str(Car.ToString()) + ": both rules go off (" + std::to_string(A) + " and " + std::to_string(B) + " times), " + std::to_string(int(T->News.DoneBy.FindRef("Ranks"))) + " damage");
	}
	TryRule = 0;
	// Changing numbers in the middle of a trip costs no health.
	T = Say.Open(); T->HurtCar(20.f); const float Share = T->CarHealth() / T->CarMax(); for (int i = 0; i < 50; ++i) T->Meta.Refresh(*T); Say(FMath::Abs(T->CarHealth() / T->CarMax() - Share) < .001f, "asking for the numbers again costs no health");
	// The specials.
	const int Before = Say.Failed;
	for (const FName Driver : Drivers()) for (int Which = 0; Which < 2; ++Which)
	{
		SetRank(Driver, 7); Pick(TEXT("Special"), Driver, Which); Book.Pick("Driver", Driver);
		T = Say.Open(7); Say.Drive(T, 1.f); for (int k = 0; k < 40; ++k) T->Send("Surfer", T->Ahead(6.f + k % 20, k % 2 ? 5.f : -5.f), 20.f);
		const float Was = T->News.DoneBy.FindRef("Special"); const FName Who = T->Meta.Special.Who; T->Meta.Special.Charge = 1.f; const bool bWent = T->Meta.Special.Press(*T, T->Meta); const float Lasts = T->Meta.Special.Left;
		Say.Drive(T, 9.f);
		if (!bWent || Who != Driver || (Which && TripDriverRanks::Seconds() < 1) || (Which && Lasts <= 0.f)) Say(false, Str(Driver.ToString()) + (Which ? ": the second special" : ": the first special"));
		if (Which) std::printf("      %s, %s: %.0f damage\n", Str(Driver.ToString()).c_str(), Str(TripDriverRanks::SecondTitle(Driver)).c_str(), T->News.DoneBy.FindRef("Special") - Was);
	}
	Say(Say.Failed == Before, "both specials of all 15 drivers go off");
	Book.Pick("Driver", "NanaNitro");
	// A borrowed rule and somebody in the back.
	SetRank("TowTruck", 10); SetRank("BigTuna", 7);
	Say(Page->Filters().Num() == 4 && Page->Take(*T, Tile(2, "TowTruck")) && Page->Take(*T, Tile(3, "BigTuna")) && !Page->Take(*T, Tile(2, "SwanBoat")), "only who is at the top lends a rule or rides along");
	T = Say.Open(); Say.Drive(T, 1.f); Say(TheTripCarRules().On.ContainsByPredicate([](const FTripCarRules::FRule& R) { return R.Car == "TowTruck" && !R.bBig; }) && T->Meta.Souvenir("RoofRack") == 1, "and the next trip has both");
	// Left and continued.
	SetRank("StretchLimo", 10); Book.Pick("Car", "StretchLimo"); T = Say.Open(); Say.Drive(T, 2.f);
	for (FTripCarRules::FRule& R : TheTripCarRules().On) if (R.bBig) R.N = 6;
	FJsonObject Kept; TheTripLadders().Keep(Kept); const float Noted = Book.Note("Ladder.StretchLimo"); TheTripLadders().Leave(); T = Say.Open(); TheTripLadders().Resume(*T, Kept); int Guests = 0; for (const FTripCarRules::FRule& R : TheTripCarRules().On) if (R.bBig) Guests = R.N;
	Say(Guests == 6 && Book.Note("Ladder.StretchLimo") == Noted, "whoever leaves a trip and goes on still has their guests, and no mile counts twice");
	TheTripLadders().Leave(); Say(TheTripCarRules().On.Num() == 0, "nothing is left behind for a round");
	Book.Pick("Car", "Buggy");
});
