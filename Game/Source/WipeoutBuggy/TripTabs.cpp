#include "TripTabs.h"
#include "Challenges.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripGarageLook.h"
#include "TripScrapbook.h"
#include "TripScreens.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	const TCHAR* const Names[] = { TEXT("Routes"), TEXT("Cars"), TEXT("Drivers"), TEXT("Weapons"), TEXT("Badges"), TEXT("Freight"), TEXT("Dares"), TEXT("Daily"), TEXT("Vacation"), TEXT("Shop"), TEXT("Trims"), TEXT("Ranks"), TEXT("Home"), TEXT("Goals"), TEXT("Album"), TEXT("Secrets"), TEXT("Scrapbook"), TEXT("Records") };
	static_assert(UE_ARRAY_COUNT(Names) == FTripPages::Count);

	/** One line of the table: a page, and one that comes along without a word. */
	struct FTab { int32 Page = INDEX_NONE, With = INDEX_NONE, From = 1, Latest = 8; FName Fills; FString Name, Line; };

	int32 PageOf(const FString& Name) { for (int32 i = 0; i < UE_ARRAY_COUNT(Names); ++i) if (Name == Names[i]) return i; return INDEX_NONE; }

	TArray<FTab> Tabs()
	{
		TArray<FTab> Out;
		TripTables::Read(TEXT("trip_tabs.csv"), [&Out](const FDataRow& R)
		{
			FTab T; T.Page = PageOf(R.Text("Page")); T.With = PageOf(R.Text("With")); T.From = R.Int("From"); T.Latest = R.Int("Latest"); T.Fills = R.Name("Fills"); T.Line = R.Text("Line"); T.Name = R.Text("DisplayName");
			if (T.Page != INDEX_NONE) Out.Add(T);
		});
		return Out;
	}

	FTripBook& Book() { return FTripBook::Get(); }
	FName Key(int32 Page) { return FName(*(FString(TEXT("Tab.")) + Names[Page])); }
	const FName All("Tab.All"), Began("Tab.Began"), Trips("Tab.Trips");

	/** Somebody who has played before there was this keeps everything. Asked before the first trip of a new book is counted. */
	void Settle()
	{
		if (Book().Note(Began) > 0.f) return;
		if (Book().Total("Trips") > 0.f) Book().SetNote(All, 1.f);
		Book().SetNote(Began, 1.f);
	}

	bool Has(const FTab& T)
	{
		const auto Open = [](const TArray<FTripChoice>& From) { int32 N = 0; for (const FTripChoice& C : From) N += C.bOpen && !C.Name.IsNone(); return N; };
		if (T.Fills == "Ware") return Book().Shop().ContainsByPredicate([](const FTripWare& X) { return X.bCanBuy && !X.IsFull(); });
		if (T.Fills == "Driver") return Open(Book().Drivers()) > 1;
		if (T.Fills == "Weapon") return Open(Book().Weapons()) > 0;
		if (T.Fills == "Badge") return Open(Book().Badges()) > 0;
		if (T.Fills == "Rank") return Book().Total("Ranks") >= 1.f;
		if (T.Fills == "Scrap") return TripScrapbook::News() > 0 || TripScrapbook::PlatesFound() > 0;
		if (T.Fills == "Feature") { FTripGoal How; return !Book().HowToOpen("Feature", TripGarage::Pages[T.Page].Feature, How); }
		return true;
	}

	bool bGrown = false;
	TArray<int32> New;
}

bool TripTabs::IsHere(int32 Page)
{
	if (bAll || Page == FTripPages::Routes || Page == FTripPages::Cars) return true;
	Settle();
	return Book().Note(All) > 0.f || Book().Note(Key(Page)) > 0.f;
}

bool TripTabs::IsMore(int32 Part) { for (const FTab& T : Tabs()) if (TripGarage::Pages[T.Page].Part == Part && !IsHere(T.Page)) return true; return false; }

void TripTabs::Begin() { Settle(); bGrown = false; New.Reset(); }

void TripTabs::Grow(const ARoadTrip& Trip)
{
	if (bGrown || Trip.News.RoundSeconds < Least) return;
	bGrown = true;
	GrowNow();
}

void TripTabs::GrowNow()
{
	const TGuardValue<FTripBook::FLoan> Own(Book().Loan, FTripBook::FLoan()); // a fair trip hides what is there
	Settle(); New.Reset();
	const int32 Trip = FMath::RoundToInt(Book().Note(Trips)) + 1;
	Book().SetNote(Trips, float(Trip));
	// What has something in it comes first, then what has waited long enough. If there's nothing at all, the one that would wait the shortest comes, because every trip brings something.
	TArray<FTab> Full, Late, Rest;
	for (const FTab& T : Tabs()) if (!IsHere(T.Page)) (Trip >= T.From && Has(T) ? Full : Trip >= T.Latest ? Late : Rest).Add(T);
	Full.Append(Late);
	Rest.StableSort([](const FTab& A, const FTab& B) { return A.Latest < B.Latest; });
	if (Full.IsEmpty() && Rest.Num()) Full.Add(Rest[0]);
	// A driver who was just won can be picked right away, so that page never waits for its turn.
	int32 Places = Trip < 3 ? 1 : Trip < 8 ? 2 : 3;
	for (int32 i = 0; i < Full.Num(); ++i)
	{
		if (Full[i].Fills == "Driver" && Has(Full[i])) { if (Trip > 2) --Places; }
		else if (--Places < 0) continue;
		New.Add(Full[i].Page); Book().SetNote(Key(Full[i].Page), 1.f);
		if (Full[i].With != INDEX_NONE) Book().SetNote(Key(Full[i].With), 2.f);
	}
}

bool TripTabs::IsNew(int32 Page) { return !bAll && Book().Note(Key(Page)) == 1.f; }
void TripTabs::Seen(int32 Page) { if (Book().Note(Key(Page)) == 1.f) Book().SetNote(Key(Page), 2.f); }
const TArray<int32>& TripTabs::Came() { static const TArray<int32> None; return bAll ? None : New; }
FString TripTabs::Line(int32 Page) { for (const FTab& T : Tabs()) if (T.Page == Page) return T.Line; return FString(); }
FString TripTabs::News()
{
	if (Came().IsEmpty()) return FString();
	const auto Small = [](int32 Page) { const FString T = Title(Page); return T.Left(1).ToLower() + T.RightChop(1); };
	FString Out = TEXT("New in the garage: ") + Small(Came()[0]);
	for (int32 i = 1; i < Came().Num(); ++i) Out += (i + 1 < Came().Num() ? TEXT(", ") : TEXT(" and ")) + Small(Came()[i]);
	// What has come without anything in it says what to do for it.
	FTripGoal How; const TCHAR* Feature = TripGarage::Pages[Came()[0]].Feature;
	if (Feature && Book().HowToOpen("Feature", Feature, How)) return Out + TEXT(". ") + How.What + TEXT(" and it's yours.");
	return Out + TEXT(". ") + Line(Came()[0]) + TEXT(".");
}
FString TripTabs::Title(int32 Page) { for (const FTab& T : Tabs()) if (T.Page == Page) return T.Name; return TripGarage::Pages[Page].Title; }
FString TripTabs::Icon(int32 Page)
{
	// Whoever wants to drive now.
	if (Page == FTripPages::Drivers) for (const FTripChoice& C : Book().Drivers()) if (C.bOpen && (!C.bPicked && Book().IsNew("Driver", C.Name))) return FChallenges::Icon(C.Name);
	return Page == FTripPages::Drivers ? FChallenges::Icon(Book().Driver()) : FString(TripGarage::Pages[Page].Icon);
}

bool TripTabs::IsHeldBack(const FTripGoal& Goal)
{
	if (Goal.Kind != "Feature") return false;
	for (int32 i = 0; i < FTripPages::Count; ++i) if (TripGarage::Pages[i].Feature && Goal.Thing == FName(TripGarage::Pages[i].Feature)) return !IsHere(i);
	return false;
}

void TripTabs::StartSmall()
{
	Book().Prune([](FName K) { return K.ToString().StartsWith(TEXT("Tab.")); });
	Book().SetNote(Began, 1.f); New.Reset();
}

namespace
{
	FTunePageMaker TabsTunePage(TEXT("Survival garage"), 55, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		P.Switch(TEXT("All pages of the garage at once"), "TripAllTabs", [] { return TripTabs::bAll; }, [](bool b) { TripTabs::bAll = b; }).Starts(0).EveryCar();
		P.Action(TEXT("As if a trip had just ended"), [] { TripTabs::GrowNow(); }, [] { int32 N = 0; for (int32 i = 0; i < FTripPages::Count; ++i) N += TripTabs::IsHere(i); return FString::Printf(TEXT("%d of %d pages are there"), N, int32(FTripPages::Count)); }).Live();
		P.Action(TEXT("Only Route and Car, like on the first day"), [] { TripTabs::StartSmall(); }).Live();
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
