// Something to deliver (TripFreight.cpp): the board, what each piece can't stand, what it pays, and the signs of who sends it.
#include "TripMore.h"
#include "BuggyPawn.h"
#include "PropArt.h"
#include "TripDares.h"
#include "TripFreight.h"
#include "TripSave.h"
#include "TripTrims.h"
#include <filesystem>

static FTripMore Freight("freight", [](FTripCheck& Say)
{
	using namespace TripFreight;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const FString Was = Book.Text();
	Book.Forget(); FTripSave::Forget(); Reload();
	const auto Page = [] { return TripExtras::Page(ETripShelf::Freight); };

	// The tables.
	ARoadTrip* T = Say.Open(3); Say.Drive(T, .5f);
	FPropArt Art; Art.Setup(T, TEXT("props.json"), true);
	for (const FPiece& P : All())
	{
		if (!Art.Has(P.Trim.Piece, P.Trim.Clip)) Say(false, Str(P.Name.ToString()) + " is a model with that move");
		if (!Customer(P.Customer) || P.Rules.IsEmpty() || P.Stats.IsEmpty() || P.Pay <= 0 || P.Stops > 5) Say(false, Str(P.Name.ToString()) + " is complete");
	}
	Say(All().Num() == 18 && Customers().Num() == 6, "18 things from 6 customers");
	Say(!IsOpen() && Now().Piece.IsNone(), "a new player has no freight");

	// The board.
	Book.Meet("FirstBoard");
	const TArray<FName> First = Board();
	TSet<FName> Who; for (const FName N : First) Who.Add(Find(N)->Customer);
	Say(First.Num() == Offers && Who.Num() == Offers && Board() == First, "three offers from three customers, and they stay");
	Say(Page() && Page()->Tiles(0).Num() == 3 && Page()->Tiles(1).Num() == 6 && Page()->Tiles(2).Num() == 18, "the page has the board, the signs and everything there is");
	for (const FPiece& P : All()) if (!First.Contains(P.Name)) { Say(!Pick(P.Name), "nothing else can be picked"); break; }
	Say(Page()->Take(*T, Page()->Tiles(0)[1]) && Picked() == First[1] && Page()->Tiles(0)[1].bPicked, "one of them comes along");
	TSet<FName> Seen; for (int32 i = 0; i < 300; ++i) { NewBoard(); for (const FName N : Board()) Seen.Add(N); }
	Say(Seen.Num() == 6, "each customer begins with one thing");
	for (const FCustomer& C : Customers()) Book.SetNote(FName(*(TEXT("Freight.For.") + C.Name.ToString())), 3.f);
	Seen.Reset(); for (int32 i = 0; i < 300; ++i) { NewBoard(); for (const FName N : Board()) Seen.Add(N); }
	Say(Seen.Num() == 18 && Picked().IsNone(), "after three deliveries they send everything");

	// What each of them can't stand, one at a time.
	const auto With = [&](const TCHAR* Name, float Seconds = 1.f) { Try = Name; T = Say.Open(5); Say.Drive(T, Seconds); Try = NAME_None; };
	With(TEXT("Piano"));
	Say(Now().Piece == FName("Piano") && Now().Whole == 1.f && Now().ToGo == 3 && T->Upgrades().Sum("Ram") > .4f, "the piano is on the string and makes ramming harder");
	Say(TripTrims::Now().Rope > 0.f && TripTrims::Drawn > 0, "and it can be seen");
	With(TEXT("Egg"), 2.f); T->HurtCar(T->CarMax() * .2f / FMath::Max(T->Journey.Level.Hits, .1f)); Say.Drive(T, .1f, false);
	Say(Now().Whole < .98f && Now().Whole > .5f, "a hit cracks the egg");
	const float Cracked = Now().Whole; Say.Drive(T, 2.f); Say(Now().Whole <= Cracked, "and repairs don't mend it");
	With(TEXT("Eggs"), 10.f); Say(Now().Whole < .99f && Now().Whole > .9f, "eggs get cold");
	With(TEXT("Snowman"), 7.f); T->Car()->bAutoDrive = true; T->Car()->AutoInput = FBuggyInput(); Say.Drive(T, 12.f); Say(Now().Whole < .95f, "a snowman melts in a car that stands");
	With(TEXT("Booth"), 20.f); Say(Now().Whole == 1.f, "nobody is bored in the first half minute");
	With(TEXT("Handbag"), 3.f); Say(Now().Piece == FName("Handbag") && Now().Whole > .5f, "the handbag says nothing about what's in it");
	// The bomb.
	With(TEXT("Bomb"), 8.f);
	{ const TGuardValue<float> Fast(Fragile, 60.f); T->Car()->bAutoDrive = true; T->Car()->AutoInput = FBuggyInput(); const float Health = T->CarHealth(); float Least = Health; for (int i = 0; i < 300 && !Now().bLost; ++i) { Say.Drive(T, 1.f / 60.f, false); Least = FMath::Min(Least, T->CarHealth()); } Say(Now().bLost && !T->IsOver() && Least < Health, "the bomb goes off in a slow car, and the car survives"); }
	Say(T->Upgrades().Sum("Damage") < .12f && T->Upgrades().Counts().FindRef("FreightLost") == 1.f, "what's gone helps nobody");

	// On the road: three bosses, and then the money.
	Book.Forget(); Book.Meet("FirstBoard");
	for (int32 i = 0; i < 200 && !Board().Contains(FName("Eggs")); ++i) NewBoard();
	Pick("Eggs");
	const auto Arrive = [&] { TripExtras::BossDown(*T, "Gary"); };
	T = Say.Open(5); Say.Drive(T, 1.f); Arrive();
	Say(Now().ToGo == 1 && !Now().bDelivered, "after one boss it isn't there yet");
	// Away and back.
	{ FJsonObject Kept; TripExtras::Keep(Kept); const FNow Before = Now(); TripExtras::Start(*T); Say(Now().Piece.IsNone(), "a new trip knows nothing of it"); TripExtras::Resume(*T, Kept); Say(Now().Piece == Before.Piece && Now().ToGo == 1 && FMath::IsNearlyEqual(Now().Whole, Before.Whole, .001f), "a trip that goes on still has it"); }
	const float Purse = T->Upgrades().Counts().FindRef("Money"); Arrive();
	Say(Now().bDelivered && Now().Paid > 400 && T->Upgrades().Counts().FindRef("Money") == Purse + Now().Paid, "all of it pays a quarter more");
	Say(For("Grandma") == 1 && Best("Eggs") > .9f && T->Upgrades().Counts().FindRef("Freight") == 1.f && T->Upgrades().Counts().FindRef("FreightWhole") == 1.f, "Grandma remembers it");
	const int32 Paid = Now().Paid; Arrive(); Say(Now().Paid == Paid && For("Grandma") == 1, "only once");
	TripExtras::End(*T); TripExtras::End(*T);
	Say(Picked().IsNone() && Book.Note("Freight.Board") > 0.f, "and then there are three new offers");
	// Wrecked on the way.
	Pick(Board()[0]); { const TArray<FName> Board0 = Board(); T = Say.Open(5); Say.Drive(T, 1.f); TripExtras::End(*T); Say(Picked() == Board0[0] && Board() == Board0, "whoever wrecks can try the same one again"); }

	// The signs.
	Say(!WearSign("Zoo"), "a sign has to be earned");
	Book.SetNote("Freight.For.Zoo", 4.f); Pick(NAME_None); WearSign("Zoo"); T = Say.Open(5); Say.Drive(T, .5f);
	const float Soft = T->Upgrades().Sum("FoeHits"), Slow = T->Upgrades().Sum("TopSpeed");
	Say(TripFreight::Sign() == FName("Zoo") && Soft < -.09f && Slow < -.03f, "the zoo's sign has a good and a bad side");
	Book.SetNote("Freight.For.Zoo", 10.f); T = Say.Open(5); Say.Drive(T, .5f);
	Say(T->Upgrades().Sum("FoeHits") < Soft - .04f && T->Upgrades().Sum("TopSpeed") > Slow + .01f, "and a golden one is better on both");

	// Fair trips and the switch.
	Pick(Board()[0]); TripDares::Want("Barefoot"); T = Say.Open(5); Say.Drive(T, .5f);
	Say(Now().Piece.IsNone() && T->Upgrades().Sum("FoeHits") == 0.f, "nothing comes along on a fair trip");
	Book.Loan = FTripBook::FLoan();
	bFreight = false; T = Say.Open(5); Say.Drive(T, .5f); Say(Now().Piece.IsNone() && !Page(), "the switch in F1 takes all of it away"); bFreight = true;

	Book.Read(Was);
});
