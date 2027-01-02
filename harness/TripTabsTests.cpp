// The garage that starts small: play tripmore <repo> tabs.
#include "TripMore.h"
#include "Challenges.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripScreens.h"
#include "TripSets.h"
#include "TripTables.h"
#include "TripTabs.h"

static FTripMore Tabs("tabs", [](FTripCheck& Say)
{
	using P = FTripPages;
	const TGuardValue<bool> Locks(TripSettings::bChallenges, true), Small(TripTabs::bAll, false);
	FTripBook& Book = FTripBook::Get(); const FString Kept = Book.Text();
	const auto Here = [] { int32 N = 0; for (int32 i = 0; i < P::Count; ++i) N += P::Exists(P::EPage(i)); return N; };
	const auto Trip = [&Book](TMap<FName, float> Did) { Book.Begin(); TripTabs::Begin(); Did.Add("Trips", 1.f); for (FTripGoal G; Book.Look(Did, G);) {} Book.Finish(Did, "Buggy", "NanaNitro", false); TripTabs::GrowNow(); };

	Book.Forget(); ARoadTrip* T = Say.Open(3); T->Pages.Open(*T, P::Shop);
	Say(Here() == 2 && P::Exists(P::Routes) && P::Exists(P::Cars) && T->Pages.Page == P::Routes, "the first visit has Route and Car, also for whoever asks for the shop");
	T->Press(EKeys::E); const bool bCar = T->Pages.Page == P::Cars; T->Press(EKeys::E); Say(bCar && T->Pages.Page == P::Routes, "E goes from Route to Car and back");
	Say(!P::HasBare() && T->Pages.Many() == TripRoutes::All().Num() + 2 + TripRoutes::Levels().Num(), "without a shop there is no switch for a trip with nothing bought");
	bool bOn = true; for (int i = 0; i < 60; ++i) { T->Press(i % 3 ? EKeys::Right : EKeys::Down); bOn &= T->Pages.Selected < T->Pages.Many(); } for (int i = 0; i < 9; ++i) { T->Press(EKeys::Up); bOn &= T->Pages.Selected >= 0; } Say(bOn && T->Pages.Selected < T->Pages.Columns(), "the arrows never leave the page of routes");
	T->Pages.bOpen = false;

	// A trip that wins a driver and a few coins.
	TMap<FName, float> Did; Did.Add("Bosses", 1.f); Did.Add("Money", 150.f); Did.Add("Minutes", 6.f); Trip(Did);
	Say(P::Exists(P::Shop) && P::Exists(P::Drivers) && TripTabs::Came().Num() == 2 && TripTabs::News().Contains(TEXT("shop")), "the first coins bring the shop, and a driver who was won can be picked at once");
	Say(P::NewOr(P::Routes) == P::Shop && TripTabs::IsNew(P::Shop), "the way back into the garage leads to what is new");
	T->Pages.Open(*T, P::NewOr(P::Shop)); Say(T->Pages.Landing.Contains(P::Shop) && T->Pages.Landing.Contains(P::Drivers) && !TripTabs::IsNew(P::Shop) && TripTabs::IsNew(P::Drivers), "its tab comes down, and the other one keeps its dot until somebody looks");
	T->Pages.TurnTo(P::Drivers); Say(Book.Drivers()[T->Pages.Selected].bOpen && !Book.Drivers()[T->Pages.Selected].bPicked, "the page of drivers begins with the new one"); T->Pages.bOpen = false;

	// Dares are won in the second trip, but another page comes first.
	Trip({ { FName("Bosses"), 2.f }, { FName("Money"), 50.f } });
	bool bHeld = false; for (const FTripGoal& G : Book.Fresh()) bHeld |= TripTabs::IsHeldBack(G); bool bTold = false; for (const FTripGoal& G : P::Opened()) bTold |= G.Thing == "Dares";
	Say(bHeld && !bTold && P::Exists(P::Goals) && P::Exists(P::Records) && !P::Exists(P::Dares), "what has to wait for its turn isn't promised yet");
	// Little by little everything is found. No page comes empty, and none goes away.
	const auto Empty = [] { for (const int32 i : TripTabs::Came()) { FTripGoal How; FString What; if (P::IsLocked(P::EPage(i), How, What)) return true; } return false; };
	TArray<int32> Was; bool bKeeps = true, bFull = true; int32 Trips = 2; Book.LearnedTrick("SquirtGun"); Book.SetNote("Scrap.News", 1.f);
	const FName Badge(*(TEXT("Set@") + FTripSets::All()[0].Name.ToString()));
	while (Here() < P::Count && Trips < 20)
	{
		Was.Reset(); for (int32 i = 0; i < P::Count; ++i) if (P::Exists(P::EPage(i))) Was.Add(i);
		++Trips; if (Trips == 8) Say(!P::Exists(P::Freight) && !P::Exists(P::Badges), "what has nothing in it waits");
		Trip({ { FName("Bosses"), 1.f }, { FName("Souvenirs"), 20.f }, { FName("Ranks"), 1.f }, { FName("Jobs"), Trips == 9 ? 3.f : 0.f }, { Badge, Trips == 10 ? 6.f : 1.f } });
		for (const int32 i : Was) bKeeps &= P::Exists(P::EPage(i)); bFull &= !Empty();
		if (Trips == 9) Say(TripTabs::Came().Contains(int32(P::Freight)) && TripTabs::News().Contains(TEXT("Three people")), "freight comes right after the third job");
	}
	Say(bKeeps && bFull, "no page comes empty, and nothing goes away"); Say(Trips == 10, "the last one is there after the trip that fills it: " + std::to_string(Trips));
	Trip({}); Say(TripTabs::Came().IsEmpty() && TripTabs::News().IsEmpty(), "and then nothing more is announced");

	// The worst driver of all: no boss, no coin.
	Book.Forget(); for (Trips = 0; Trips < 12; ++Trips) Trip({}); Say(!P::Exists(P::Dares) && !P::Exists(P::Vacation) && !P::Exists(P::Shop) && P::Exists(P::Goals) && P::Exists(P::Album) && P::Exists(P::Daily), "somebody who never beats a boss sees no locked page");
	// Somebody from before.
	Book.Read(TEXT("{\"Totals\":{\"Trips\":4}}")); Say(Here() == P::Count && !TripTabs::IsNew(P::Shop), "who has played before keeps everything");
	Book.Forget(); Say(Here() == 2, "and a new book starts small again"); { const TGuardValue<bool> Every(TripTabs::bAll, true); Say(Here() == P::Count, "F1 shows all of it"); } Say(Here() == 2, "and takes it back");
	Trip({}); Say(Here() > 2, "a book that began small grows"); { const FString Mid = Book.Text(); const int32 N = Here(); Book.Forget(); Book.Read(Mid); Say(Here() == N, "and comes back from the disk as it was"); }

	// A real trip: too short, long enough, and only once.
	Book.Forget(); T = Say.Open(4); T->News.RoundSeconds = 20.f; T->Meta.End(*T); Say(Here() == 2, "twenty seconds are no trip"); T->News.RoundSeconds = 90.f; T->Meta.End(*T); const int32 Once = Here(); T->Meta.End(*T); Say(Once > 2 && Here() == Once, "a trip that ends twice brings its pages once");
	Book.OpenAll(); Say(Here() == P::Count, "opening everything opens the garage too");

	// Every line of the table is a page with something to say.
	int32 Lines = 0; bool bGood = true; TripTables::Read(TEXT("trip_tabs.csv"), [&](const FDataRow& R) { ++Lines; bGood &= !R.Text("Line").IsEmpty() && !R.Text("DisplayName").IsEmpty(); }); Say(bGood && Lines == 14, "the table has all pages");
	Book.Forget(); Book.Read(Kept);
});
