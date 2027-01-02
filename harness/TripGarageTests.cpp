// The garage between trips: challenges that open things, cards that stay at home, the album, and that no piece leaves something behind. Part of: play tripmore <repo>
#include "TripMore.h"
#include "TripAlbum.h"
#include <algorithm>
#include <unistd.h>

int TestTripMore(const std::string& Repo, const std::string& Only)
{
	FHarnessFiles::Saved = "/tmp/tripmore/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	std::vector<FTripMore*> List = FTripMore::All(); std::sort(List.begin(), List.end(), [](FTripMore* A, FTripMore* B) { return A->Name < B->Name; });
	FTripCheck Say; int Ran = 0; if (!Say.Open()) return 1; // the tables are there once a level is open
	for (FTripMore* M : List)
	{
		if (!Only.empty() && M->Name != Only) continue;
		std::printf("---- %s\n", M->Name.c_str()); ++Ran;
		FTripBook::Get().Forget(); const bool bLocks = TripSettings::bChallenges; TripSettings::bChallenges = true;
		M->Run(Say);
		TripSettings::bChallenges = bLocks; FTripBook::Get().Forget();
	}
	if (!Ran) { Say(false, "there is no piece called " + Only); }
	std::printf("%d failed\n", Say.Failed);
	return Say.Failed ? 1 : 0;
}

static FTripMore Garage("garage", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get(); FTripGoal Goal; TMap<FName, float> Did;
	// What a challenge opens.
	Book.Begin(); Say(!Book.IsOpen("Card", "SnowGlobe") && !Book.IsOpen("Feature", "Home"), "a new player has to earn cards and parts of the garage");
	Say(Book.HowToOpen("Card", "SnowGlobe", Goal) && !Goal.What.IsEmpty(), "and is told how");
	Did.Add("Sights", 10.f); while (Book.Look(Did, Goal)) {} Say(Book.IsOpen("Card", "SnowGlobe") && Book.IsNew("Card", "SnowGlobe"), "meeting it opens the card, and it is marked as new");
	Book.Seen("Card", "SnowGlobe"); Say(!Book.IsNew("Card", "SnowGlobe"), "until somebody looks at it");
	const FString Text = Book.Text(); Book.Forget(); Say(!Book.IsOpen("Card", "SnowGlobe"), "a new book is empty"); Book.Read(Text); Say(Book.IsOpen("Card", "SnowGlobe"), "and the old one still has it");
	// Somebody who played before most cards had to be found.
	Book.Forget(); Book.Read(TEXT("{\"Totals\":{\"Trips\":6}}")); Say(Book.IsOpen("Card", "Sunroof") && Book.IsOpen("Card", "SnowGlobe"), "whoever has played before keeps what was open");
	// Cards at home.
	Book.OpenAll(); ARoadTrip* T = Say.Open(); if (!T) { Say(false, "a trip opens"); return; }
	Say(T->Meta.Allowed("SnowGlobe") && Book.LeaveHome("SnowGlobe", true) && !T->Meta.Allowed("SnowGlobe"), "a card that stays at home doesn't turn up"); Book.LeaveHome("SnowGlobe", false); Say(T->Meta.Allowed("SnowGlobe"), "and does again when it may come along");
	int Left = 0, All = 0; for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir) { ++All; Left += !Book.LeaveHome(P.Name, true); } Say(Left >= 8 && Left < All, "eight souvenirs always come along"); Book.AllAlong(); Say(Book.AtHome() == 0, "one line in F1 brings all of them back");
	// The board at the end.
	Book.Forget(); T = Say.Open(7); T->bAtFinish = true; Say.Drive(T, .1f); Say(!T->Pages.HasReveal(*T), "a trip that opened nothing has no board for it"); Say(Book.MeetNext() && T->Pages.HasReveal(*T), "one that opened something shows it first");
	T->Pages.PageAt = T->Pages.Now - 2.; T->Press(EKeys::Enter); Say(!T->Pages.HasReveal(*T) && T->bAtFinish, "one press goes on to the numbers and not past them"); T->bAtFinish = false;
	// The album fills by itself.
	Book.Forget(); int32 Found = 0, Whole = 0, Before = 0; TripAlbum::Count(Before, Whole); T = Say.Open(5); Say.Drive(T, 60.f); T->Meta.End(*T); TripAlbum::Count(Found, Whole); Say(Found > Before + 3 && Whole > 150, "a minute on the road fills the album: " + std::to_string(Found) + " of " + std::to_string(Whole));
	// Nothing stays from one trip to the next.
	const auto Sum = [](ARoadTrip* Of) { float S = 0.f; for (const TPair<FName, float>& X : Of->Meta.Sums) S += FMath::Abs(X.Value); return S; };
	Book.Forget(); T = Say.Open(9); const float First = Sum(T); Say.Drive(T, 90.f); T = Say.Open(9); Say(FMath::IsNearlyEqual(Sum(T), First, .001f), "the next trip starts with the same numbers as the first");
});
