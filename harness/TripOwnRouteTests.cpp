// Own routes (TripOwnRoute.cpp): the code goes there and back and refuses what isn't one, a trip really goes that way and pays for it, a break keeps it, and the page works with keys alone.
#include "TripMore.h"
#include "HAL/PlatformApplicationMisc.h"
#include "TripOwnRoute.h"
#include "TripDares.h"
#include "TripSave.h"
#include "TripTables.h"

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

static FTripMore OwnRoute("ownroute", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	const FString Was = Book.Text();
	Book.Forget(); Book.OpenAll(); FTripSave::Forget();
	const TArray<FName> Lands = TripTables::Lands();

	// The lists, because codes count on their places.
	int32 Rules = 0, Bags = 0;
	for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Rule) { ++Rules; if (!TripOwnRoute::Good().ContainsByPredicate([&P](const TripOwnRoute::FRule& R) { return R.Name == P.Name; })) Say(false, std::string(TCHAR_TO_UTF8(*P.Name.ToString())) + " is missing in trip_own_rules.csv"); }
	TripTables::Read(TEXT("trip_luggage.csv"), [&](const FDataRow& R) { ++Bags; });
	bool bWords = true;
	for (const TArray<TripOwnRoute::FRule>* L : { &TripOwnRoute::Good(), &TripOwnRoute::Bad() }) for (const TripOwnRoute::FRule& R : *L) bWords = bWords && !R.Title.IsEmpty() && !R.What.IsEmpty();
	Say(bWords && TripOwnRoute::Good().Num() == Rules && TripOwnRoute::Bad().Num() == Bags && Rules < 32 && Bags < 16 && Lands.Num() <= 16, "every rule and every piece of luggage can be used, and fits into a code");

	// Codes.
	FRandomStream Dice(5);
	int32 Good = 0, Wrong = 0, Same = 0; TSet<FString> All;
	for (int32 i = 0; i < 3000; ++i)
	{
		FTripOwnMap M, N;
		for (int32& L : M.Lands) L = Dice.RandHelper(Lands.Num());
		M.Good = Dice.RandHelper(Rules + 1); M.Bad = Dice.RandHelper(Bags + 1); M.Level = Dice.RandHelper(4); M.Called = Dice.RandHelper(16);
		const FString Code = TripOwnRoute::Code(M);
		All.Add(Code);
		Good += Code.Len() == 11 && TripOwnRoute::Read(TEXT("try this one: ") + Code.ToLower() + TEXT("! see you"), N) && N == M;
		// One letter wrong.
		FString Bad = Code; const int32 At = Dice.RandHelper(3); Bad[At] = Bad[At] == TEXT('7') ? TEXT('8') : TEXT('7');
		if (TripOwnRoute::Read(Bad, N)) { ++Wrong; Same += N == M; }
	}
	Say(Good == 3000 && All.Num() > 2990, "3,000 codes come back as what they were");
	Say(Wrong < 60 && !Same, "a typing mistake is noticed");
	FTripOwnMap Not;
	Say(!TripOwnRoute::Read(TEXT(""), Not) && !TripOwnRoute::Read(TEXT("hello friend, something wonderful happened yesterday"), Not) && !TripOwnRoute::Find("Own-AAAAAAAAA") && !TripOwnRoute::Find("CoastRoad"), "ordinary words are no code");

	// The shelf.
	FTripOwnMap Mine = TripOwnRoute::Get(0);
	const int32 Way[] = { 3, 0, 5, 3, 1, 2 };
	for (int32 i = 0; i < 6; ++i) Mine.Lands[i] = Way[i];
	Mine.Good = 1 + TripOwnRoute::Good().IndexOfByPredicate([](const TripOwnRoute::FRule& R) { return R.Name == "TollRoad"; });
	Mine.Bad = 1 + TripOwnRoute::Bad().IndexOfByPredicate([](const TripOwnRoute::FRule& R) { return R.Name == "Vitamins"; });
	TripOwnRoute::Set(0, Mine); TripOwnRoute::Look(0);
	const FTripOwnMap Second = TripOwnRoute::Get(1);
	Say(TripOwnRoute::Get(0) == Mine && !(Second == Mine), "the shelf keeps it, and the others stay");
	const FString Kept = Book.Text(); Book.Forget(); Book.Read(Kept);
	Say(TripOwnRoute::Get(0) == Mine, "also in the saved book");
	FTripOwnMap Plain = Mine; Plain.Bad = 0; for (int32& L : Plain.Lands) L = 0;
	Say(TripOwnRoute::Pays(Plain) == 1.f && TripOwnRoute::Pays(Mine) > 1.3f, "a bad rule and many lands pay more");

	// The trip.
	const FName Route = TripOwnRoute::NameOf(Mine);
	Say(Book.Pick("Route", Route) && Book.Route() == Route, "the book takes it as a route");
	ARoadTrip* T = Say.Open(4); Say.Drive(T, 1.f);
	const auto Here = [&] { return Lands.IndexOfByKey(T->Land->AllZones()[T->Journey.Lands.Last()].Name); };
	Say(Here() == Way[0] && T->Meta.Rule("TollRoad") && T->Meta.Sums.FindRef("FoeHealth") > .39f && !T->Meta.Rule("SlipperyRoad"), "it starts in the first land with both rules");
	bool bWay = true;
	for (int32 i = 1; i < 6; ++i)
	{
		T->BossCount = i; T->Journey.Open(*T);
		bWay = bWay && T->Journey.Exits.Num() == 2 && T->Journey.Exits[0].Zone == T->Journey.Exits[1].Zone && T->Journey.Exits[0].Perk != T->Journey.Exits[1].Perk;
		T->Journey.Take(*T, i % 2); for (int k = 0; k < 400 && T->Journey.IsBetween(); ++k) T->Journey.Between(*T, 1.f / 30.f);
		bWay = bWay && Here() == Way[i];
		if (i == 3)
		{
			// A break in the middle, and somebody changes the map on the shelf meanwhile.
			T->News.ExactSeconds = 400.; Say.Drive(T, .1f);
			Say(FTripSave::Keep(*T), "a trip on it can be left");
			TripOwnRoute::Set(0, Second); Book.Pick("Route", "CoastRoad");
			FTripSave::GoOnNext(); T = Say.Open(0);
			Say(T->Journey.Route.Name == Route && T->Journey.Route.Order.Num() == 6 && T->Meta.Rule("TollRoad") && T->Meta.Sums.FindRef("FoeHealth") > .39f, "and goes on the same way with the same rules");
			TripOwnRoute::Set(0, Mine); Book.Pick("Route", Route);
		}
	}
	Say(bWay, "both exits lead to the land of the next stretch, six times");
	T->bWonTrip = true; T->Meta.End(*T); T->Meta.End(*T);
	Say(Book.Total("OwnRoutes") == 1.f && Book.Total("OwnBad") == 1.f && Book.Total("OwnSix") == 0.f && Book.Total("OwnFriend") == 0.f, "it counts once");
	T->BossCount = 6; T->Journey.Open(*T);
	Say(T->Journey.Exits.Num() == 2 && T->Journey.Exits[0].Zone != T->Journey.Exits[1].Zone, "after the king the exits go anywhere again");
	// An ordinary trip afterwards has nothing of it.
	Book.Pick("Route", "CoastRoad"); T = Say.Open(4);
	Say(T->Journey.Route.Name == "CoastRoad" && T->Meta.Sums.FindRef("FoeHealth") < .1f && !T->Meta.Rule("TollRoad"), "an ordinary trip has none of it");

	// The page, with keys alone.
	FTripSave::Forget();
	ATripHud* Hud = nullptr; TSharedPtr<SWidget> Screen; const FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
	const auto Paint = [&] { if (!Hud) { Hud = Say.World->SpawnActor<ATripHud>(); Hud->SetOwner(Say.World->GetFirstPlayerController()); Screen = TripScreen(Hud); } FSlateWindowElementList List; Screen->Tick(Geo, FApp::Now_ += 1. / 60., 1.f / 60.f); Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true); };
	const auto Press = [&](const FKey& K) { T->Pages.Press(*T, K); if (T->Pages.IsOpen()) Paint(); };
	T->Pages.Open(*T, FTripPages::Routes); Paint();
	T->Pages.Selected = TripRoutes::All().Num(); Press(EKeys::Enter);
	Say(T->Pages.Desk.IsOpen() && T->Pages.Spots.Is("Stop0"), "Enter opens the map");
	Press(EKeys::Down); Press(EKeys::Enter);
	Say(T->Pages.Desk.Slot == 1, "a land goes to the first stop, and the next one is asked for");
	TSet<FName> Reached; TArray<FName> Ask = { T->Pages.Spots.Current };
	static const FKey Ways[] = { EKeys::Left, EKeys::Right, EKeys::Up, EKeys::Down };
	while (Ask.Num()) { const FName At = Ask.Pop(); if (Reached.Contains(At)) continue; Reached.Add(At); for (const FKey& K : Ways) { T->Pages.Spots.Focus(At); Press(K); if (!Reached.Contains(T->Pages.Spots.Current)) Ask.Add(T->Pages.Spots.Current); } }
	bool bAll = true;
	for (const TCHAR* N : { TEXT("Stop0"), TEXT("Stop5"), TEXT("Pick0"), TEXT("Pick8"), TEXT("Good"), TEXT("Bad"), TEXT("Level"), TEXT("Copy"), TEXT("Paste"), TEXT("Mix"), TEXT("Go"), TEXT("Name"), TEXT("Map0"), TEXT("Map4"), TEXT("Back") }) if (!Reached.Contains(N)) { bAll = false; Say(false, std::string("no key leads to ") + TCHAR_TO_UTF8(N)); }
	Say(bAll, "the arrow keys reach everything");
	T->Pages.Spots.Focus("Copy"); Press(EKeys::Enter);
	FString Clip; FPlatformApplicationMisc::ClipboardPaste(Clip);
	Say(Clip.Contains(TripOwnRoute::Code(TripOwnRoute::Get(0))), "the code can be copied");
	FTripOwnMap Friend = Mine; for (int32 i = 0; i < 6; ++i) Friend.Lands[i] = i;
	FPlatformApplicationMisc::ClipboardCopy(*(TEXT("Hey, drive this: ") + TripOwnRoute::Code(Friend) + TEXT(" :)")));
	T->Pages.Spots.Focus("Paste"); Press(EKeys::Enter);
	Say(TripOwnRoute::Get(0) == Friend && TripOwnRoute::IsFromFriend(TripOwnRoute::NameOf(Friend)), "a friend's message becomes the route");
	FPlatformApplicationMisc::ClipboardCopy(TEXT("no code in here")); Press(EKeys::Enter);
	Say(TripOwnRoute::Get(0) == Friend, "anything else changes nothing");
	Press(EKeys::SpaceBar);
	Say(Book.Route() == TripOwnRoute::NameOf(Friend) && !T->Pages.IsOpen(), "and Space drives off on it");
	T = Say.Open(4); Hud = nullptr; Say.Drive(T, .5f); T->bWonTrip = true; T->Meta.End(*T);
	Say(Book.Total("OwnFriend") == 1.f && Book.Total("OwnSix") == 1.f, "a friend's route with six lands counts for both");

	// The grid of routes with keys: every tile, every level and the barefoot switch at the end, up and down.
	T->Pages.Open(*T, FTripPages::Routes); T->Pages.bWaiting = false; Paint();
	const int32 Many = T->Pages.Many(), Levels = TripRoutes::Levels().Num(); bool bGrid = true;
	for (int32 i = 0; i < Many; ++i)
	{
		T->Pages.Selected = i; for (int k = 0; k < 4; ++k) Press(EKeys::Down); bGrid = bGrid && T->Pages.Selected >= Many - 1 - Levels && T->Pages.Selected < Many - 1;
		Press(EKeys::Up); bGrid = bGrid && (T->Pages.Selected < Many - 1 - Levels || T->Pages.Selected == Many - 1);
	}
	Say(bGrid, "down leads to the levels from everywhere, and up leads back");
	Book.Forget(); Book.Read(Was); FTripSave::Forget();
});
