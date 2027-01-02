// The garage between trips: challenges that open things, cards that stay at home, the album, and that no piece leaves something behind. Part of: play tripmore <repo>
#include "TripMore.h"
#include "TripTabs.h"
#include "TripAlbum.h"
#include <algorithm>
#include <chrono>
#include <unistd.h>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

int TestTripMore(const std::string& Repo, const std::string& Only)
{
	FHarnessFiles::Saved = "/tmp/tripmore/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	TripTabs::bAll = true; // only the piece "tabs" begins with a small garage
	std::vector<FTripMore*> List = FTripMore::All(); std::sort(List.begin(), List.end(), [](FTripMore* A, FTripMore* B) { return A->Name < B->Name; });
	// No world is ever given back, so all pieces together need more memory than a small machine has. Each gets a process of its own, two at a time.
	if (const char* Self = "/proc/self/exe"; Only.empty() && access(Self, X_OK) == 0)
	{
		char Path[4096] = {}; if (readlink(Self, Path, sizeof Path - 1) > 0)
		{
			int Bad = 0; std::vector<std::pair<std::string, FILE*>> Going;
			const auto Finish = [&]() { char Line[4096]; int Failed = -1; while (std::fgets(Line, sizeof Line, Going[0].second)) { const std::string L = Line; if (L.find(" failed\n") != std::string::npos && std::isdigit(L[0]) && L.find(' ') == L.size() - 8) Failed = std::atoi(Line); else std::fputs(Line, stdout); } const int Code = pclose(Going[0].second); if (Failed < 0) { std::printf("FAIL  %s stopped in the middle, code %d\n", Going[0].first.c_str(), Code); Failed = 1; } Bad += Failed; std::fflush(stdout); Going.erase(Going.begin()); };
			for (FTripMore* M : List) { if (Going.size() == 2) Finish(); Going.emplace_back(M->Name, popen(("'" + std::string(Path) + "' tripmore '" + Repo + "' " + M->Name + " 2>&1").c_str(), "r")); }
			while (!Going.empty()) Finish();
			std::printf("%d failed\n", Bad); return Bad ? 1 : 0;
		}
	}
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
	Did.Add("Sights", 1000.f); while (Book.Look(Did, Goal)) {} Say(Book.IsOpen("Card", "SnowGlobe") && Book.IsNew("Card", "SnowGlobe"), "meeting it opens the card, and it is marked as new"); // plenty, whatever the table asks for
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
	// Every page is drawn in every frame, also with a full book.
	{
		Book.Forget(); Book.OpenAll(); T = Say.Open(7); ATripHud* Hud = Say.World->SpawnActor<ATripHud>(); Hud->SetOwner(Say.World->GetFirstPlayerController()); const TSharedRef<SWidget> Screen = TripScreen(Hud); const FGeometry Geo = FGeometry::MakeRoot({ 1440, 1080 }, FSlateLayoutTransform(1.f)); T->Pages.bOpen = true;
		float Slowest = 0.f; int Page = 0; bool bKeys = true;
		for (int i = 0; i < FTripPages::Count; ++i)
		{
			if (!FTripPages::Exists(FTripPages::EPage(i))) continue; T->Pages.TurnTo(FTripPages::EPage(i));
			const auto Paint = [&] { FSlateWindowElementList List; Screen->Tick(Geo, FApp::Now_ += 1. / 60., 1.f / 60.f); Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1440, 1080), List, 0, FWidgetStyle(), true); };
			Paint(); const auto From = std::chrono::steady_clock::now(); for (int k = 0; k < 10; ++k) Paint(); const float Ms = std::chrono::duration<float, std::milli>(std::chrono::steady_clock::now() - From).count() / 10.f; if (Ms > Slowest) { Slowest = Ms; Page = i; }
			// The arrows reach every line and never leave the list.
			const int Many = T->Pages.Many(); if (i != FTripPages::Routes) for (int k = 0; k < Many + 3; ++k) { T->Pages.Press(*T, EKeys::Right); bKeys &= !Many || (T->Pages.Selected >= 0 && T->Pages.Selected < Many); }
		}
		Say(Slowest < 4.f, "no page takes long to draw: " + std::to_string(Slowest) + " ms at most, page " + std::to_string(Page)); Say(bKeys, "the arrows stay in every list"); Say(T->Pages.Smaller < .8f, "on a square screen the pages get smaller");
		// The mouse still hits what it points at.
		T->Pages.TurnTo(FTripPages::Cars); { FSlateWindowElementList List; Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1440, 1080), List, 0, FWidgetStyle(), true); }
		T->Pages.MouseMoved(*T, T->Pages.Spots.MiddleOf("Tile7") * T->Pages.Smaller); Say(T->Pages.Selected == 7, "and the mouse still hits what it points at"); T->Pages.bOpen = false;
	}
	// The album fills by itself.
	Book.Forget(); int32 Found = 0, Whole = 0, Before = 0; TripAlbum::Count(Before, Whole); T = Say.Open(5); Say.Drive(T, 60.f); T->Meta.End(*T); TripAlbum::Count(Found, Whole); Say(Found > Before + 3 && Whole > 150, "a minute on the road fills the album: " + std::to_string(Found) + " of " + std::to_string(Whole));
	// Nothing stays from one trip to the next.
	const auto Sum = [](ARoadTrip* Of) { float S = 0.f; for (const TPair<FName, float>& X : Of->Meta.Sums) S += FMath::Abs(X.Value); return S; };
	Book.Forget(); T = Say.Open(9); const float First = Sum(T); Say.Drive(T, 90.f); T = Say.Open(9); Say(FMath::IsNearlyEqual(Sum(T), First, .001f), "the next trip starts with the same numbers as the first");
});
