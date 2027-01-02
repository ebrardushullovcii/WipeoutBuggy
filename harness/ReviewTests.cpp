// What the reviews of January found in the saves of Survival and Tower Defense. Each of these was lost, mixed up or stuck before. play tripmore <repo> review
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "TideBoard.h"
#include "TideMaker.h"
#include "TripDares.h"
#include "TripLadders.h"
#include "TripSave.h"
#include "TripVacation.h"
#include <set>

static ARoadTrip* GoOn(FTripCheck& Say, int Seed = 3) { TripDares::Want(NAME_None); FTripSave::GoOnNext(); return Say.Open(Seed); }

static FTripMore Trips("review", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	// Left in front of the cards of a level.
	ARoadTrip* T = Say.Open(); Say.Drive(T, 32.f);
	T->Meta.Decide = nullptr; T->Pocket = "Bubbles";
	const int32 Rank = T->Rank;
	T->GiveLevel(); Say.World->Step(1.f / 60.f);
	Say(T->IsPicking() && T->Rank == Rank + 1, "a level brings cards");
	FTripSave::Keep(*T); T = GoOn(Say); T->Meta.Decide = nullptr;
	Say(T->Pocket == "Bubbles", "the card in the pocket comes along");
	Say(T->Rank == Rank, "and the level isn't spent");
	for (int i = 0; i < 90 && !T->IsPicking(); ++i) Say.World->Step(1.f / 60.f);
	Say(T->IsPicking() && T->Rank == Rank + 1, "so its cards come again");
	FTripSave::Forget();

	// What a trip has earned on the ladders is paid once.
	const FName Car = Book.Car(), Miles(*(TEXT("Ladder.") + Car.ToString()));
	T = Say.Open(); Say.Drive(T, 22.f);
	Book.SetNote(Miles, TripLadders::Needs(Car, 2) + .1f); Say.Drive(T, 3.f);
	const float Steps = T->Meta.Counts().FindRef("Ranks"), Before = Book.Total("Ranks") - Steps;
	Say(Steps >= 2.f && FTripSave::Keep(*T), "two steps on the ladder, and the trip is left");
	FTripSave::PayOut();
	T = Say.Open(); Say.Drive(T, 3.f); T->Meta.End(*T);
	Say(FMath::Abs(Book.Total("Ranks") - Before - Steps) < .5f, "the steps of a trip that was paid out don't count again");

	// Luggage belongs to the trip it was packed for.
	Book.OpenAll();
	FTripTilePage* Page = TheTripDares().Page(ETripShelf::Dares);
	const auto Pack = [&]() { for (int32 i = 0; i < 3; ++i) Page->Take(*T, Page->Tiles(1)[i]); }; // in, or out again
	T = Say.Open(); Say.Drive(T, 32.f); FTripSave::Keep(*T);
	Pack();
	T = GoOn(Say);
	Say(TripDares::ExtraPay() > 0.f && TripDares::Packed() == 0.f, "bags that are packed later don't get onto a trip that goes on");
	T = Say.Open(); Say.Drive(T, 32.f); const float Pay = TripDares::Packed(); const bool bKept = FTripSave::Keep(*T);
	Pack();
	T = GoOn(Say);
	Say(bKept && Pay > 0.f && FMath::Abs(TripDares::Packed() - Pay) < .01f, "and those it had stay on it, " + std::to_string(Pay) + " and " + std::to_string(TripDares::Packed()));
	FTripSave::Forget();

	// A dare from the garage in the middle of a vacation.
	TripVacation::GoHome(); TripVacation::Begin("LongWeekend", 4); TripDares::Want(NAME_None); TripVacation::Choose(*T, 0); T = Say.Open(0); Say.Drive(T, 2.f);
	Say(TripVacation::IsStop(TripDares::Running()), "a stop of a vacation is on");
	TripDares::Want("BumperCars"); T->Pages.Again(*T);
	Say(T->bStopping && FTripBook::Get().Loan.Dare == "BumperCars", "and a dare picked in the garage starts");
	TripDares::Want(NAME_None); TripVacation::GoHome();
});

static FTripMore Boards("tideboard", [](FTripCheck& Say)
{
	Say.Open();
	const auto Menus = MakeShared<SMenuScreens>(); Menus->Page = EMenu::Defense;
	Menus->Defense = MakeShared<FTideBoard>(); FTideBoard& B = *Menus->Defense; FTideBoard::Live = &B;
	const auto Run = [&](float Seconds) { for (float T = 0; T < Seconds; T += 1 / 60.f) { FApp::Now_ += 1 / 60.; Menus->Now = FApp::Now_; B.Update(*Menus, 1 / 60.f); } };
	const auto Towers = [&](int Many) { B.Game.Coins = 100000; for (int I = 0; I < 4000 && Many > 0; ++I) Many -= B.Game.Build(Tide::Cannon, { 90.f + I * 379 % 1300, 165.f + I * 211 % 790 }) >= 0; return Many == 0; };
	// One game waits on the shelf, and another one is lost before a tower stood.
	B.Begin(0, 0); Say(Towers(2), "two towers"); B.Game.Wave = 15; B.Game.Towers[0].Dealt = 5.e9; B.Keep();
	const FString Was = B.Kept;
	B.Begin(1, 0); B.Game.Send(); Run(.5f); B.Game.Life = 0; Run(.5f);
	Say(B.Game.State == Tide::Phase::Lost && B.Kept == Was && B.Lost.IsEmpty(), "losing at once leaves the other game on the shelf, and \"Try again\" doesn't open it");
	Say(B.Resume() && B.Island == 0 && B.Game.Wave == 15 && B.Game.Towers[0].Dealt > 4.9e9, "it goes on, and no number is too large for it");
	// A damaged file with only ten parts, and the best score of an island somebody drew.
	{ const FString Keep = B.Kept; B.Kept = FString(UTF8_TO_TCHAR(Tide::Islands[0].Name)) + TEXT("|0|3|10|200|0|0|0|0|1,2,3,4,5,6,7,8,9,10,11,12"); B.Resume(); Say(B.Island == 0, "a damaged game is no crash"); B.Kept = Keep; }
	Say(int(std::size(B.HighScore)) == Tide::Places, "every island has a best score, a drawn one too");
	// An island with nobody but bosses.
	Tide::Draft D = Tide::Installed(); D.Invited = 0; D.Kings = 3; D.ByHand.clear();
	Tide::Install(D);
	bool bAll = true; std::set<int> Who;
	for (int N = 1; N < 10; ++N) for (const auto& G : Tide::WaveAt(N, Tide::Homemade).Coming) { bAll &= G.Type >= 0; Who.insert(G.Type); }
	Say(bAll && Who.size() == 2, "only bosses: somebody is in every wave, and they take turns");
	// An egg that lands in the water can be hit.
	B.Begin(0, 0); B.Game.Send(); B.Game.Spawn(Tide::Egg, 1.f, 0);
	Say(B.Game.Pack.back().Along > Tide::Shoreline, "an egg never lies where no tower can hit it");
	FTideBoard::Live = nullptr;
});
