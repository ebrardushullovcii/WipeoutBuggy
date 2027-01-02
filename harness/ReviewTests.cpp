// What the reviews of January found in the saves of Survival and Tower Defense. Each of these was lost, mixed up or stuck before. play tripmore <repo> review
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "TideBoard.h"
#include "TideMakerShow.h"
#include "TideMaker.h"
#include "TripDares.h"
#include "Finds.h"
#include "TripLadders.h"
#include "TripLaps.h"
#include "TripScreens.h"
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

/** What comes along, what it costs to leave, and what a long trip does. */
static FTripMore Ways("waits", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get(); Book.OpenAll(); FTripSave::Forget(); TripDares::Want(NAME_None);
	// Prizes come on top of a hard hit and of the car's size, never in their place.
	ARoadTrip* T = Say.Open(); Say.Drive(T, 2.f);
	FLoadout& L = T->Arms()->Load; const auto Had = AFinds::Blessings; L.AddUp();
	const float Hard = L.Power.CritDamage, Size = L.Power.CarSize;
	AFinds::Blessings.FindOrAdd("CritDamage") += .04f; AFinds::Blessings.FindOrAdd("CarSize") += -.1f; L.AddUp();
	Say(FMath::Abs(L.Power.CritDamage - Hard - .04f) < .001f && FMath::Abs(L.Power.CarSize - Size + .1f) < .001f, "a prize for hard hits makes them harder, and one for a smaller car a little smaller");
	AFinds::Blessings = Had; L.AddUp();

	// The ground of the last land is forgotten, and what lies around comes along even when somebody leaves between two lands.
	Say.Drive(T, 30.f);
	FTripJourney& J = T->Journey; J.Exits.SetNum(2); for (FTripExit& E : J.Exits) { E.Zone = (T->Land->MainLand() + 1) % T->Land->AllZones().Num(); E.Perk = ETripPerk::Chest; }
	T->Chests->Boxes.Reset(); T->Chests->Incoming = 0; T->Chests->DropGold(T->Car()->GetActorLocation() + FVector(9000, 0, 0));
	J.Take(*T, 0);
	const auto Left = [&]() { double N = 0; FTripSave::Picture(*T)->TryGetNumberField(TEXT("goldChests"), N); return int(N); };
	Say(Left() == 1, "a golden chest lies there");
	for (int i = 0; i < 200 && !J.bMoved; ++i) Say.World->Step(1.f / 60.f);
	Say(J.IsBetween() && J.bMoved && T->Chests->Boxes.IsEmpty() && Left() == 2, "between two lands it is kept with the one the exit promised");
	Say(T->Arms()->Floors.IsEmpty() && T->Arms()->FloorsUnder.IsEmpty(), "and the weapons measure the new ground");

	// A key in the garage doesn't end a trip by itself.
	for (int i = 0; i < 900 && J.IsBetween(); ++i) Say.World->Step(1.f / 60.f);
	T->PauseTrip(); T->Pages.Open(*T, FTripPages::Shop); T->Pages.Press(*T, EKeys::SpaceBar);
	Say(!T->bStopping && !T->bGivesUp && bool(T->Pages.Asked.Yes) && !T->Pages.IsOpen(), "a new trip from the pause asks first");
	T->Pages.Tick(*T, T->Pages.Now + .1); Say(bool(T->Pages.Asked.Yes), "and the question stays");
	T->Pages.Asked.Yes(); Say(T->bStopping, "and then it starts");

	// Hours later every number is still one.
	T = Say.Open(); Say.Drive(T, 1.f); T->Rank = 400; Say(T->Need() > 100000000, "level 400 still costs something"); T->Rank = 1;
	T->News.RoundSeconds = 20 * 3600.f; Say(FMath::IsFinite(T->ToughNow()) && FMath::IsFinite(TripLaps::HitScale(1200.f)) && FMath::IsFinite(float(T->ToughNow() * 1e6f)), "after twenty hours nobody is endlessly strong");

	// A stop that was left and not continued costs its day.
	FTripSave::Forget(); TripVacation::GoHome(); TripVacation::Begin("LongWeekend", 4); TripDares::Want(NAME_None); TripVacation::Choose(*T, 0); T = Say.Open(0); Say.Drive(T, 2.f);
	const auto Spare = []() { const FString S = TripVacation::State(); return FCString::Atoi(*S.Mid(S.Find(TEXT("spare ")) + 6)); };
	const int Days = Spare(); while (T->News.RoundSeconds < 21.f) Say.Drive(T, 1.f);
	Say(FTripSave::Keep(*T) && TripVacation::IsStop(FTripSave::WaitingDare()), "a stop is left and waits");
	TripDares::Want(NAME_None); T = Say.Open(5); TripVacation::Choose(*T, 0);
	Say(Spare() == Days - 1 && !FTripSave::Has(), "starting it again instead costs a spare day, " + std::to_string(Days) + " and " + std::to_string(Spare()));
	TripVacation::GoHome(); TripDares::Want(NAME_None); FTripSave::Forget();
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
	// Won, and on it goes without an end. Whoever leaves at the first bargain finds the game again.
	B.Begin(0, 0); Say(Towers(2), "two towers again"); B.Game.Wave = Tide::WavesOn(0, 0); B.Game.State = Tide::Phase::Won; B.bKeptMine = true; B.Forget(); B.GoOn(*Menus);
	Say(!B.Kept.IsEmpty() && B.Resume() && B.Game.Endless && B.Game.Wave == Tide::WavesOn(0, 0) && B.Asks() == FTideBoard::EAsk::Bargain, "an endless game is kept before its first bargain, and asks it again");
	// There are 33 kinds of surfers, and the last one is not the first.
	B.Met = 0; B.Card = 0; B.Seen(); Say(B.Met == 1, "the first surfer is met"); B.Card = Tide::King; B.Seen();
	Say((B.Met >> Tide::King & 1) && (B.Met & 1), "and the king is met by himself"); B.Met = 0; B.Card = -1;
	// Keys behind an open page do nothing, and Escape closes it.
	B.Begin(0, 0); B.bBag = true; const int Pace = B.Speed; B.Press(*Menus, EKeys::Tab); B.Press(*Menus, EKeys::SpaceBar);
	Say(B.Speed == Pace && B.Game.State == Tide::Phase::Ready && B.bBag, "with the bag open no wave starts"); B.bBag = false;
	B.bCourses = true; B.Press(*Menus, EKeys::Escape); Say(!B.bCourses && !Menus->bAsking, "Escape closes the courses first");
	// Somebody looks at another window: the wave waits, and no key stays down.
	B.Begin(0, 0); Towers(1); B.Game.Send(); Run(.3f); B.Pressed.Add(EKeys::W); Menus->HoldDefense();
	const float Then = B.Game.WaveAge; Run(.5f); Say(B.bPaused && B.Pressed.IsEmpty() && B.Game.WaveAge == Then, "a wave waits while nobody looks");
	B.bPaused = false;
	// What came out of the bag in a wave goes back into it when the wave starts again.
	B.Begin(0, 0); Towers(2); B.Keep(); B.Bag[0] = B.Bag[1] = B.Bag[2] = B.Bag[3] = B.Bag[4] = B.Bag[5] = 2; B.Game.Send(); Run(.5f);
	int Used = -1; for (int I = 0; I < Tide::Helpers && Used < 0; ++I) { B.UseHelper(*Menus, I); if (B.Bag[I] == 1) Used = I; }
	Say(Used >= 0, "a helper comes out of the bag"); B.Back(*Menus); Say(Menus->bAsking, "leaving asks"); Menus->Asked.OnYes(); Menus->bAsking = false;
	Say(B.bSetup && Used >= 0 && B.Bag[Used] == 2, "and it is back in the bag, because the wave starts again");
	// Far into an endless game.
	B.Begin(0, 0); B.Game.Endless = true; B.Game.Wave = 2000; B.Game.Spawn(Tide::King, 1.f, 0);
	Say(std::isfinite(B.Game.Steep()) && std::isfinite(B.Game.Pack.back().Health), "nobody in wave 2000 is endlessly strong");
	// A gamepad chooses among the cards, and goes through the buttons around the island with the D-pad.
	B.Begin(0, 0); B.bBag = true; Menus->Spots.Begin();
	for (int I = 0; I < 2; ++I) Menus->Spots.Add({ FName(*FString::Printf(TEXT("Helper%d"), I)), { 100.f + 300 * I, 300 }, { 200, 100 }, [] {} });
	Menus->Spots.Add({ "Send", { 1000, 300 }, { 200, 100 }, [] {} });
	Menus->Spots.End(); Menus->Spots.Focus("Helper0"); Menus->Press(EKeys::Gamepad_DPad_Right, false); const bool bNext = Menus->Spots.Is("Helper1"); Menus->Press(EKeys::Gamepad_DPad_Right, false);
	Say(bNext && Menus->Spots.Is("Helper1"), "the D-pad chooses a helper and stays in the bag");
	B.bBag = false; Menus->Press(EKeys::Gamepad_DPad_Right, false); Say(Menus->Spots.Is("Send") && B.bButtons, "and without it goes on to the buttons");
	B.bButtons = false;
	// A corner that is pulled across another one doesn't take it along.
	if (!B.Maker) B.Maker = MakeShared<FTideMaker>(B);
	FTideMaker& Mk = *B.Maker; Mk.D = Tide::Draft(); Mk.D.Roads = { { { 40, 500 }, { 300, 500 }, { 500, 300 }, { 800, 300 }, { 1000, 600 } } }; Mk.D.Water.push_back({ { 650, 500 }, 52 });
	Mk.Laid.clear(); Mk.Laid.emplace_back(); Mk.Laid.back().Lay(Mk.D.Roads[0]); Mk.Page = FTideMaker::EPage::Bench; Mk.Tool = FTideMaker::ETool::Bend;
	const auto Was_ = Mk.D.Roads[0][3]; Mk.Pen = { 500, 300 }; Mk.Begin(*Menus);
	for (const float X : { 600.f, 700.f, 800.f, 800.f, 820.f }) { Mk.Pen = { X, X < 750 ? 420.f : X > 810 ? 420.f : 300.f }; Mk.Go(*Menus); }
	Say(Mk.HeldCorner == 2 && Mk.D.Roads[0][3].X == Was_.X && Mk.D.Roads[0][3].Y == Was_.Y && Mk.D.Roads[0][2].X > 810, "a corner passes over another one and leaves it alone");
	Mk.bDown = false; Mk.Here = -1;
	FTideBoard::Live = nullptr;
});
