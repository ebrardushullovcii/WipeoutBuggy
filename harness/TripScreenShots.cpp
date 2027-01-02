// Road Trip's screens and those of a normal round as web pages, to look at them side by side without Unreal: play tripscreens <repo> <out folder>, or harness/trip_screens.py for pictures.
// The game paints, exactly as it does on the PC, and engine/SlateTape.cpp writes down what it paints.
#include "Settle.h"
#include "TripOwnRoute.h"
#include "TripFreight.h"
#include "Stage.h"
#include "TripPacking.h"
#include "TripSquads.h"
#include "TripBot.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "EngineUtils.h"
#include "CalmScreen.h"
#include "RoadTrip.h"
#include "RoundController.h"
#include "RoundScreens.h"
#include "SignKit.h"
#include "TripCurios2.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripDeals.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripLaps.h"
#include "TripSave.h"
#include "TripSettings.h"
#include "TripTips.h"
#include "TripTabs.h"
#include "TripPerson.h"
#include "TripRules.h"
#include "TripVacation.h"
#include <filesystem>
#include <fstream>
#include <map>
#include <unistd.h>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

int DrawTripScreens(const std::string& Repo, const std::string& Out, const std::string& Only)
{
	namespace fs = std::filesystem; fs::create_directories(Out); const std::string Art = fs::absolute(Repo).string() + "/art/";
	const auto Look = [](const fs::path& P, const std::string& Front) { if (!fs::exists(P)) return; for (const auto& F : fs::directory_iterator(P)) if (F.path().extension() == ".png") { std::ifstream In(F.path(), std::ios::binary); unsigned char H[24]; In.read((char*)H, 24); FSlateTape::Pictures[Front + F.path().stem().string()] = { fs::absolute(F.path()).string(), H[18] * 256 + H[19], H[22] * 256 + H[23] }; } };
	Look(Art + "screens/img/props", ""); Look(Art + "screens/img/icons", ""); Look(Art + "screens/img/drivers", "driver-"); Look(Art + "screens/cars", "car-"); Look(Art + "screens/unreal", "");
	if (const auto Is = FSlateTape::Pictures.find("chest"); FSlateTape::Pictures.count("chest-big") == 0) Look(Art + "screens/img/props", "big-"), FSlateTape::Pictures["chest-big"] = FSlateTape::Pictures["big-chest"];
	Look(Art + "screens/img/icons", "");
	// The pictures on the two big cards at the end. Unreal has them in one size.
	for (const char* N : { "attack", "late", "buggy-side", "race-start", "drive-open" }) FSlateTape::Pictures[N] = { fs::absolute(Art + "screens/img/bg/" + N + ".jpg").string(), 1600, 1000 };
	{ std::ifstream In(Out + "/photos.txt"); std::string Name, File; int W, H; while (In >> Name >> File >> W >> H) if (!FSlateTape::Pictures.count(Name)) FSlateTape::Pictures[Name] = { File, W, H }; }
	bool bGarage = false;
	{ std::ifstream In(Out + "/widths.txt"); for (int i = 0; i < 4; ++i) { for (float& W : FSlateTape::Wide[i]) In >> W; In >> FSlateTape::Up[i] >> FSlateTape::Down[i]; } }
	FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/"; FStage::Wake(Repo);
	for (const char* F : { "BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black" }) FHarnessFiles::Put(FHarnessFiles::Project + "/Content/UI/Fonts/" + F + ".ttf", "");
	// Every button of the garage has to be within reach of arrows and a stick.
	Sign::FSpots* Garage = nullptr; int Lost = 0, Walked = 0;
	const auto Walk = [&](const char* Name)
	{
		Sign::FSpots Spots = *Garage; if (!Spots.All.Num()) return;
		if (!Spots.Get()) Spots.Current = Spots.All[0].Id;
		TArray<FName> Seen = { Spots.Current };
		for (int i = 0; i < Seen.Num(); ++i) for (const FVector2f D : { FVector2f(1, 0), FVector2f(-1, 0), FVector2f(0, 1), FVector2f(0, -1) }) { Spots.Current = Seen[i]; Spots.Step(D); Seen.AddUnique(Spots.Current); }
		for (const auto& S : Spots.All) if (++Walked; !Seen.Contains(S.Id)) { ++Lost; printf("out of reach on %s: %s\n", Name, TCHAR_TO_UTF8(*S.Id.ToString())); }
	};
	const auto Save = [&](SWidget& Screen, const char* Name, const char* Behind = "drive", FVector2D Sheet = FVector2D(1920, 1080), int Frames = 90)
	{
		if (!Only.empty() && !bGarage) return;
		FSlateTape Tape; FSlateTape::On = &Tape; const FGeometry Geo = FGeometry::MakeRoot(FVector2f(Sheet), FSlateLayoutTransform(1.f)); FSlateWindowElementList List;
		// A second of the clock, so that everything is where it comes to rest.
		for (int i = 0; i < Frames; ++i) { FApp::Now_ += 1. / 60.; Screen.Tick(Geo, FApp::Now_, 1.f / 60.f); Tape.Items.clear(); Screen.OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true); }
		std::ofstream F(Out + "/" + Name + ".html"); F << "<meta charset=utf-8><style>body{margin:0}"; const char* Faces[] = { "Sign", "BowlbyOne-Regular", "Bold", "BarlowSemiCondensed-Bold", "ExtraBold", "BarlowSemiCondensed-ExtraBold", "Black", "BarlowSemiCondensed-Black" };
		for (int i = 0; i < 8; i += 2) F << "@font-face{font-family:" << Faces[i] << ";src:url(" << Art << "screens/fonts/" << Faces[i + 1] << ".ttf)}";
		F << "</style>" << Tape.Page(*Behind ? Art + "screens/img/bg/" + Behind + ".jpg" : std::string(), int(Sheet.X)); FSlateTape::On = nullptr;
		if (Garage) Walk(Name);
	};
	const auto Eyes = [](UWorld* W) { APlayerController* C = W->GetFirstPlayerController(); C->GetLocalPlayer()->ViewportClient = NewObject<UGameViewportClient>(W); return C; };
	FStage::LoadMap("", TEXT("Blank")); FTripBook::Get().Pick("Car", "Buggy");
	if (Only == "arrive")
	{
		// The loading screen: only the first level of a run can say that somebody plays.
		FSettle::SmoothFor = FSettle::Most = 1000.f;
		UWorld* A = FStage::Open(TEXT("-TripSeed=3 -Settle"), 3); ATripHud* Board = A->SpawnActor<ATripHud>(); Board->SetOwner(Eyes(A)); const TSharedRef<SWidget> Paper = TripScreen(Board);
		bGarage = true; Save(*Paper, "arrive"); Save(*Paper, "arrive-small", "drive", { 1280, 800 }); return 0;
	}
	if (Only == "newcomer")
	{
		// Somebody who has never played, trip after trip with the same book: how each one ends, and what the garage looks like then.
		TripSettings::bChallenges = true; FTripBook& Book = FTripBook::Get(); Book.Forget(); bGarage = true;
		const char* Who = std::getenv("TRIP_WHO") ? std::getenv("TRIP_WHO") : "evening"; const int Many = std::getenv("TRIP_MANY") ? std::atoi(std::getenv("TRIP_MANY")) : 8; const float Longest = std::getenv("TRIP_SECONDS") ? std::atof(std::getenv("TRIP_SECONDS")) : 1290.f;
		for (int Trip = 1; Trip <= Many; ++Trip)
		{
			FStage::LoadMap("", TEXT("Blank")); UWorld* A = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Trip + 20), Trip + 20); ARoadTrip* R = ARoadTrip::In(A); if (!R) return 1;
			ATripHud* Board = A->SpawnActor<ATripHud>(); Board->SetOwner(Eyes(A)); const TSharedRef<SWidget> Paper = TripScreen(Board); const std::string N = "new" + std::to_string(Trip);
			if (Trip == 1) { Garage = &R->Pages.Spots; R->Pages.Open(*R); Save(*Paper, "new0-garage"); R->Pages.TurnTo(FTripPages::Cars); Save(*Paper, "new0-car"); R->Pages.bOpen = false; UGameplayStatics::SetGamePaused(R, false); Garage = nullptr; }
			FTripPerson Person; Person.Reset(FName(Who), Trip + 20);
			while (R->News.RoundSeconds < Longest && !R->IsOver() && !R->bAtFinish) { Person.Drive(*R, 1.f / 60.f); A->Step(1.f / 60.f); }
			if (!R->IsOver() && !R->bAtFinish) { R->Meta.End(*R); R->Phase = ERoundPhase::Lost; }
			const auto Did = [&](const char* Of) { return R->Meta.Counts().FindRef(FName(Of)); }; printf("trip %d: %.0f s, %d bosses, level %d, %d gas money, %.0f evolved, %.0f merged, %.0f souvenirs, %.0f chests. New:", Trip, R->News.RoundSeconds, R->BossCount, R->Rank, Book.Money(), Did("Evolutions"), Did("Merges"), Did("Souvenirs"), Did("Chests")); for (const int32 i : TripTabs::Came()) printf(" %s", TCHAR_TO_UTF8(*TripTabs::Title(i))); printf(". Here:"); for (int i = 0; i < FTripPages::Count; ++i) if (TripTabs::IsHere(i)) printf(" %s", TCHAR_TO_UTF8(*TripTabs::Title(i)));
			int Most = 0; for (const auto& [Of, N] : R->Meta.Counts()) if (Of.ToString().StartsWith(TEXT("Set@"))) Most = FMath::Max(Most, int(N)); printf(". Most of a set: %d", Most); printf(". Opened:"); for (const FTripGoal& G : Book.Fresh()) if (G.Kind != "Money") printf(" %s", TCHAR_TO_UTF8(*G.Opens)); printf("\n"); std::fflush(stdout);
			if (R->Pages.HasReveal(*R)) { Save(*Paper, (N + "-a-won").c_str(), "wipeout"); R->Pages.EndReveal(); }
			Save(*Paper, (N + "-b-end").c_str(), "wipeout");
			Garage = &R->Pages.Spots; R->Pages.Spots.Focus("Second"); R->Pages.Spots.Act(); if (Trip < 3) Save(*Paper, (N + "-c-comes").c_str(), "drive", FVector2D(1920, 1080), 40); Save(*Paper, (N + "-c-garage").c_str()); R->Pages.TurnTo(FTripPages::Routes); Save(*Paper, (N + "-d-route").c_str());
			for (int i = 0; i < FTripPages::Count; ++i) if (FTripPages::Exists(FTripPages::EPage(i)) && TripTabs::IsNew(i)) { R->Pages.TurnTo(FTripPages::EPage(i)); Save(*Paper, (N + "-e-" + std::to_string(i)).c_str()); }
			Garage = nullptr;
			// Whoever has money spends it, and takes the newest car.
			for (bool bMore = FTripPages::Exists(FTripPages::Shop); bMore;) { bMore = false; for (const FTripWare& X : Book.Shop()) if (X.bCanBuy && !X.IsFull() && Book.Buy(X.Key)) { bMore = true; break; } }
			R->Pages.bOpen = false; UGameplayStatics::SetGamePaused(R, false);
		}
		printf("%d of %d buttons out of reach\n", Lost, Walked); return 0;
	}
	TripTabs::bAll = true;
	UWorld* W = FStage::Open(TEXT("-TripSeed=3"), 3); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	APlayerController* C = Eyes(W); FTripBot Bot; bool bPad = false;
	ATripHud* Hud = W->SpawnActor<ATripHud>(); Hud->SetOwner(C); const TSharedRef<SWidget> Screen = TripScreen(Hud);
	std::map<int, bool> Seen; int Levels = 0;
	T->Meta.Decide = [&](const TArray<FTripCard>& Cards)
	{
		const int K = int(T->Meta.About()) * 10 + (T->Meta.TakesAll() ? Cards.Num() : 0);
		const bool bMerge = T->Meta.About() == ETripPick::Merge; if (T->Meta.About() == ETripPick::Level) ++Levels;
		if (!Seen[K] || Levels == 9)
		{
			const bool bAgain = Levels == 9; if (bAgain) { ++Levels; T->Pocket = Cards[0].Name; }
			Seen[K] = true; T->SelectedCard = FMath::Min(1, Cards.Num() - 1); Save(*Screen, ("cards-" + std::to_string(K) + (bAgain ? "b" : "")).c_str()); T->Pocket = NAME_None; T->SelectedCard = 0;
		}
		if (bMerge) return 0; for (int32 i = 0; i < Cards.Num(); ++i) if (Cards[i].Kind == ETripCard::Stunt || Cards[i].bEvolves) return i; return 0;
	};
	const auto DriveTo = [&](float Until, TFunction<bool()> Now) { if (!Only.empty()) return; while (T->News.RoundSeconds < Until && !T->IsOver() && !T->bAtFinish) { T->Health = FMath::Max(T->Health, T->MaxHealth * .6f); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f); if (Now && Now()) return; } };
	DriveTo(1.5f, nullptr); Save(*Screen, "tip-first"); DriveTo(12.f, nullptr); Save(*Screen, "tip-soon");
	DriveTo(40.f, nullptr); Save(*Screen, "drive-early");
	for (int i = 0; i < 7; ++i) { FTripTips::ShowNext(); Save(*Screen, ("tip-" + std::to_string(i)).c_str()); }
	T->Meta.Souvenirs.Reset(); T->Meta.Give(*T, "HotSauce"); T->bPauseTrip = true; Save(*Screen, "pause-early"); T->bPauseTrip = false;
	{ const TGuardValue<FString> Name(T->StopName, FString("Big duck")); const TGuardValue<float> Far(T->StopMetres, 252.f), Turn(T->StopTurn, -140.f); FCalmScreen::ShowAll(1000.f); Save(*Screen, "small-arrow", "drive", { 1000, 1080 }); T->StopTurn = -100.f; Save(*Screen, "small-arrow2", "drive", { 1000, 1000 }); T->StopTurn = -165.f; Save(*Screen, "small-arrow3", "drive", { 1920, 1080 }); T->StopTurn = 180.f; FTripTips::ShowNext(); Save(*Screen, "tip-arrow"); { const TGuardValue<int32> Row(T->Chain, 4); const TGuardValue<float> Left(T->ChainLeft, 3.f); T->StopTurn = -110.f; Save(*Screen, "row-arrow"); } FCalmScreen::ShowAll(-1.f); }
	DriveTo(400.f, [&] { return T->Crowd()->Boss() != nullptr && T->NoticeLeft > 2.f; }); Save(*Screen, "drive-boss");
	DriveTo(620.f, [&] { return T->News.RoundSeconds > 560.f && T->Hurts.Num() > 0 && T->Chain > 1; }); Save(*Screen, "drive-late");
	{ const TGuardValue<int32> Limo(TripLadders::TryRule, TripLadders::Cars().IndexOfByKey(FName("StretchLimo")) + 1); DriveTo(T->News.RoundSeconds + 1.f, nullptr); for (FTripCarRules::FRule& R : TheTripCarRules().On) if (R.bBig) R.N = 6; Save(*Screen, "drive-rule"); FCalmScreen::ShowAll(1000.f); Save(*Screen, "drive-rule-all"); FCalmScreen::ShowAll(-1.f); }
	{ const TGuardValue<int32> None(T->BossId, 0); T->Moment.SignLeft = 0.f; T->Merged = "DanceFloor"; T->MergeLands(); T->Moment.SignLeft = 1.4f; Save(*Screen, "merge-sign"); T->Moment.SignLeft = 0.f; T->Moment.Wave = -1.f; }
	{
		// The souvenirs and rules with the longest words, as cards, and what they say while driving.
		TArray<FName> Long[2]; for (const FName N : TripCurios2::Names()) Long[TripCurios2::IsRule(N)].Add(N);
		for (const bool bRule : { false, true })
		{
			Long[bRule].Sort([](FName A, FName B) { return TripCards::Find(A)->What.Len() > TripCards::Find(B)->What.Len(); });
			T->Meta.Deck.Reset(); for (int32 i = 0; i < (bRule ? 3 : 5); ++i) T->Meta.Deck.Add(T->Meta.Card(*TripCards::Find(Long[bRule][i])));
			T->Meta.Now = bRule ? ETripPick::Rule : ETripPick::Chest; ++T->Meta.Dealt; T->SelectedCard = 1; const TGuardValue<bool> Open(T->Loot()->bPicking, true), Loot(T->bLooting, true); Save(*Screen, bRule ? "cards-curios-rules" : "cards-curios"); T->Meta.Close(); T->SelectedCard = 0;
		}
		const TArray<FTripHas> Was = T->Meta.Souvenirs, Rules = T->Meta.Rules; for (const FName N : { FName("SundaeDash"), FName("GlassDuck"), FName("FortuneCookie"), FName("PawnShark"), FName("HolidayTraffic"), FName("TrafficLight") }) T->Meta.Give(*T, N);
		DriveTo(T->News.RoundSeconds + 15.f, nullptr); Save(*Screen, "drive-curios"); T->Meta.Souvenirs = Was; T->Meta.Rules = Rules; T->Meta.Refresh(*T);
	}
	FCalmScreen::ShowAll(1000.f); Save(*Screen, "drive-all"); FCalmScreen::ShowAll(-1.f);
	T->bPauseTrip = true; Save(*Screen, "pause"); T->Press(EKeys::Down); T->Press(EKeys::Down); T->Press(EKeys::Down); T->Press(EKeys::Enter); Save(*Screen, "pause-settings"); T->Pages.Settings.Close();
	Save(*Screen, "pause"); T->Press(EKeys::Down); T->Press(EKeys::Enter); Save(*Screen, "pause-ask"); T->Press(EKeys::Escape); Save(*Screen, "pause"); T->bPauseTrip = false;
	{
		// What a trip has opened: one thing, a few and far too many.
		const TGuardValue<bool> Locks(TripSettings::bChallenges, true); FTripBook& Book = FTripBook::Get(); const FString Kept = Book.Text(); Book.Forget(); Book.Begin(); T->bAtFinish = true; FTripGoal Met; TMap<FName, float> Did;
		Did.Add("Sights", 15.f); Did.Add("Souvenirs", 40.f); Book.Look(Did, Met); Save(*Screen, "new-one"); while (Book.Look(Did, Met)) {} for (int i = 0; i < 2; ++i) Book.MeetNext(); Save(*Screen, "new-few"); for (int i = 0; i < 9; ++i) Book.MeetNext(); Save(*Screen, "new-many");
		Book.Forget(); Book.Begin(); T->Pages.Shown.Reset(); Did.Reset(); Did.Add("Beat@SharkRider", 1.f); Did.Add("Beat@Sneak", 1e6f); Did.Add("With@SquirtGun", 1e6f); Did.Add("Kills@Coast", 1e6f); while (Book.Look(Did, Met)) {} Save(*Screen, "new-kinds");
		T->bAtFinish = false; Book.Read(Kept); Book.Begin(); T->Pages.Shown.Reset();
	}
	{
		// A dare on the road, left for a moment, won and lost.
		const auto Dare = [&](const char* Which, bool bMet) { FJsonObject O; O.SetStringField(TEXT("dare"), Which); O.SetNumberField(TEXT("dareFuel"), 7.); O.SetBoolField(TEXT("dareMet"), bMet); TheTripDares().Resume(*T, O); };
		Dare("OnFumes", false); DriveTo(T->News.RoundSeconds + .3f, nullptr); T->bAtFinish = false; Dare("OnFumes", false); Save(*Screen, "dare-drive"); T->bPauseTrip = true; Save(*Screen, "dare-pause"); T->bPauseTrip = false;
		T->bAtFinish = true; Dare("LostAndFound", true); T->Pages.EndReveal(); Save(*Screen, "dare-won"); Dare("LostAndFound", false); Save(*Screen, "dare-late"); T->bAtFinish = false; TripDares::Want(NAME_None); TheTripDares().Leave(); FJsonObject None; TheTripDares().Resume(*T, None);
		// A trip of the day with its first medal, wrecked and with gold, and a detour.
		const auto Day = [&](const char* Which, int Medal, bool bMet) { FJsonObject O; O.SetStringField(TEXT("dare"), Which); O.SetNumberField(TEXT("dareMedal"), Medal); O.SetBoolField(TEXT("dareMet"), bMet); TheTripDares().Resume(*T, O); };
		Day("Day@20820", 1, false); Save(*Screen, "day-drive"); { const auto Was = T->Phase; T->Phase = ERoundPhase::Lost; Save(*Screen, "day-wreck", "wipeout"); T->Phase = Was; }
		T->bAtFinish = true; Day("Day@20820", 3, true); T->Pages.EndReveal(); Save(*Screen, "day-won"); T->bAtFinish = false;
		FTripBook::Get().SetNote("Detour.CoastRoad", 3.f); Day("Detour@CoastRoad@3", 0, false); Save(*Screen, "detour-drive"); T->bAtFinish = true; Save(*Screen, "detour-won"); T->bAtFinish = false;
		TripDares::Want(NAME_None); TheTripDares().Leave(); TheTripDares().Resume(*T, None);
	}
	{
		// A vacation: the map at the start and in the middle, a prize, somebody at the roadside, the motel, the gift shop, the road and the three ends of a stop.
		const TGuardValue<bool> Locks(TripSettings::bChallenges, false);
		TripVacation::Begin("LongWeekend", 11); T->Pages.Open(*T, FTripPages::Vacation); Save(*Screen, "vacation-map", "");
		TripVacation::GoHome(); Save(*Screen, "vacation-list", "");
		const auto At = [&](TripVacation::EPhase Phase, const char* Name) { for (int Seed = 1; Seed < 60; ++Seed) { TripVacation::Begin("LongWeekend", Seed); FRandomStream Dice(Seed); for (int i = 0; i < 24 && TripVacation::IsOn(); ++i) { if (TripVacation::Phase() == Phase && i > 4) { Save(*Screen, Name, ""); return; } const bool bWay = TripVacation::Phase() == TripVacation::EPhase::Way; TripVacation::Choose(*T, Dice.RandHelper(TripVacation::Choices())); if (bWay && !FTripBook::Get().Loan.Dare.IsNone()) { FTripDare D; TripVacation::Make(FTripBook::Get().Loan.Dare, D); D.Name = FTripBook::Get().Loan.Dare; TripVacation::Arrive(*T, D, true); } TripDares::Want(NAME_None); } } };
		At(TripVacation::EPhase::Prize, "vacation-prize"); At(TripVacation::EPhase::Meet, "vacation-meet"); At(TripVacation::EPhase::Inn, "vacation-inn"); At(TripVacation::EPhase::Shop, "vacation-shop"); At(TripVacation::EPhase::Way, "vacation-way"); At(TripVacation::EPhase::Done, "vacation-home");
		TripVacation::GoHome(); T->Pages.Shown.Reset(); T->bGivesUp = T->bStopping = false;
	}
	{
		// Endless laps: driving with the lap board, choosing a lap-only prize, and lap trophies in the album.
		FTripBook& Book = FTripBook::Get(); Book.SetNote("Day@20820", 2.f); Book.SetNote("Day@20820.Best", 8.3f); Book.SetNote("Day@20819", 3.f);
		Book.SetNote("LapBest.Overall", 4.f); Book.SetNote("LapBest.Car.MonsterTruck", 4.f); Book.SetNote("LapBest.Car.Dragster", 2.f); Book.SetNote("LapBest.Route.CoastRoad", 4.f);
		const bool bWasWon = T->bWonTrip;
		TripLaps::JumpToLap(*T, 3);
		T->Meta.Decide = nullptr;
		Save(*Screen, "lap-drive");
		T->Loot()->Open(); T->Show(ETripPick::Lap); T->SelectedCard = 1;
		Save(*Screen, "lap-cards");
		T->Choose(0);
		T->Meta.End(*T);
		T->bWonTrip = bWasWon; TheTripLaps().Leave();
		// Deals at the roadside: an offer sign on the road, and active deal timers with curses.
		TripDeals::ClearNow(*T); TripDeals::OfferNow(*T, "BloodChest", true); Save(*Screen, "deal-offer");
		TripDeals::AcceptNow(*T); TripDeals::OfferNow(*T, "CursedCard", true); TripDeals::AcceptNow(*T);
		TripDeals::OfferNow(*T, "EliteBet", true); TripDeals::AcceptNow(*T);
		TripDeals::OfferNow(*T, "RushHour", true); TripDeals::AcceptNow(*T);
		TripDeals::OfferNow(*T, "EarlyBoss", true); Save(*Screen, "deal-active");
		TripDeals::ClearNow(*T);
	}
	T->SaveTrip(); T->bAtFinish = true; Save(*Screen, "end-won"); T->bAtFinish = false;
	{ const auto Was = T->Phase; T->Phase = ERoundPhase::Lost; Save(*Screen, "end-wreck", "wipeout"); T->Phase = Was; }
	TripSettings::bChallenges = true; const char* Names[] = { "routes", "cars", "drivers", "weapons", "badges", "freight", "dares", "daily", "vacation", "shop", "carstuff", "ranks", "home", "goals", "album", "secrets", "scrapbook", "records" }; T->Pages.bOpen = bGarage = true; Garage = &T->Pages.Spots;
	TripLadders::SetRank("Buggy", 7); TripLadders::SetRank("NanaNitro", 7); TripLadders::SetRank("BigTuna", 3); TripLadders::SetRank("Lawnmower", 10);
	for (int i = 0; i < FTripPages::Count; ++i) { if (!FTripPages::Exists(FTripPages::EPage(i))) continue; T->Pages.TurnTo(FTripPages::EPage(i)); T->Pages.Selected = i == 1 ? 8 : i == FTripPages::Ranks ? 0 : 3; Save(*Screen, Names[i]); if (i == FTripPages::Dares) for (int f = 1; f < 4; ++f) { T->Pages.Filter = f; T->Pages.Selected = f == 3 ? 0 : 2; Save(*Screen, f == 1 ? "dares-luggage" : f == 2 ? "dares-trophies" : "dares-detours"); } if (i == FTripPages::Scrapbook) { T->Pages.Filter = 1; T->Pages.Selected = 1; Save(*Screen, "scrapbook-plates"); T->Pages.Filter = 2; Save(*Screen, "scrapbook-recipes"); } if (i == FTripPages::Daily) { T->Pages.Selected = 0; Save(*Screen, "daily-today"); T->Pages.Filter = 1; T->Pages.Selected = 6; Save(*Screen, "daily-surprise"); } if (i == FTripPages::Ranks) { T->Pages.Filter = 1; T->Pages.Selected = 1; Save(*Screen, "ranks-drivers"); } if (i == FTripPages::Album) { T->Pages.Filter = 10; T->Pages.Selected = 0; Save(*Screen, "album-laps"); } }
	// Car stuff: something that is worn, something that costs money, and something that has to be won. And the bosses in the scrapbook.
	{
		FTripBook& Book = FTripBook::Get(); Book.Meet("LooksPlain"); Book.Pay(4000); for (const TCHAR* N : { TEXT("Trim.Own.TopCob"), TEXT("Trim.On.TopCob"), TEXT("Trim.Own.TowShark"), TEXT("Trim.On.TowShark"), TEXT("Trim.Own.AirGull"), TEXT("Photo.SurfVan.0"), TEXT("Photo.SurfVan.1"), TEXT("Photo.BigBrenda.2") }) Book.SetNote(N, 1.f);
		T->Pages.TurnTo(FTripPages::Trims); const int At[] = { 13, 5, 16, 3, 9 }; const char* Called[] = { "stuff-antenna", "stuff-air", "stuff-string", "stuff-falls", "stuff-horns" };
		for (int f = 0; f < 5; ++f) { T->Pages.Filter = f; T->Pages.Selected = At[f]; Save(*Screen, Called[f]); }
		T->Pages.TurnTo(FTripPages::Scrapbook); T->Pages.Filter = 3; T->Pages.Selected = 1; Save(*Screen, "bosses-has"); T->Pages.Selected = 4; Save(*Screen, "bosses-open");
	}
	// Freight: three offers with one picked, signs with one on the door and one of them golden, and everything there is.
	{
		FTripBook& Book = FTripBook::Get(); Book.Meet("FirstBoard"); int32 i = 2; for (const TCHAR* N : { TEXT("Grandma"), TEXT("Snow"), TEXT("Zoo"), TEXT("Museum"), TEXT("Party") }) Book.SetNote(FName(*(FString(TEXT("Freight.For.")) + N)), float(i++ * 2 - 3));
		for (const TCHAR* N : { TEXT("Piano"), TEXT("Eggs"), TEXT("Cow"), TEXT("Bomb") }) Book.SetNote(FName(*(FString(TEXT("Freight.Best.")) + N)), .87f);
		TripFreight::Pick(TripFreight::Board()[1]); TripFreight::WearSign("Museum");
		T->Pages.TurnTo(FTripPages::Freight); T->Pages.Selected = 1; Save(*Screen, "freight-board"); T->Pages.Selected = 2; Save(*Screen, "freight-other");
		T->Pages.Filter = 1; T->Pages.Selected = 3; Save(*Screen, "freight-signs"); T->Pages.Selected = 5; Save(*Screen, "freight-nosign"); T->Pages.Filter = 2; T->Pages.Selected = 1; Save(*Screen, "freight-all"); TripFreight::WearSign(NAME_None); TripFreight::Pick(NAME_None);
		// The plate while driving, in the middle of the way and with a piece that is almost gone.
		TripFreight::FNow& On = const_cast<TripFreight::FNow&>(TripFreight::Now()); T->Pages.bOpen = false; UGameplayStatics::SetGamePaused(T, false);
		On.Piece = "Piano"; On.Whole = .82f; On.ToGo = 2; Save(*Screen, "freight-road"); On.Piece = "Snowman"; On.Whole = .24f; On.ToGo = 1; Save(*Screen, "freight-melts"); On = TripFreight::FNow();
		T->Pages.bOpen = true; UGameplayStatics::SetGamePaused(T, true);
	}
	// An own route: on the page of routes, and on the desk with each of the three things to choose.
	{
		FTripOwnMap Map; const int32 Way[] = { 3, 0, 5, 8, 1, 2 }; for (int32 i = 0; i < 6; ++i) Map.Lands[i] = Way[i]; Map.Good = 1; Map.Bad = 2;
		FTripBook::Get().OpenAll(); TripOwnRoute::Set(0, Map); T->Pages.TurnTo(FTripPages::Routes); T->Pages.Selected = TripRoutes::All().Num(); Save(*Screen, "own-tile");
		const auto Desk = [&](const char* Name, int32 Slot, const TCHAR* Spot, const FVector2D& Sheet = FVector2D(1920, 1080)) { T->Pages.Desk.Open(T->Pages.Spots); T->Pages.Desk.Slot = Slot; Save(*Screen, Name, "drive", Sheet); T->Pages.Spots.Focus(Spot); Save(*Screen, Name, "drive", Sheet); };
		Desk("own-map", 2, TEXT("Pick4")); Desk("own-good", 6, TEXT("Pick2")); Desk("own-bad", 7, TEXT("Pick6")); Desk("own-square", 2, TEXT("Pick4"), FVector2D(1440, 1080)); Desk("own-square-good", 6, TEXT("Pick2"), FVector2D(1440, 1080)); Desk("own-wide", 5, TEXT("Stop5"), FVector2D(2560, 1080)); T->Pages.Desk.Close();
	}
	{
		// The packing of somebody who has opened everything, and the pause of a trip that has only just begun.
		const FString Kept = FTripBook::Get().Text(); FTripBook::Get().OpenAll(); for (const FName N : { FName("SharkPack"), FName("UFO") }) TripPacking::Pin(N, ETripCard::Weapon, true); FTripBook::Get().LeaveHome("CoconutMortar", true);
		T->Pages.TurnTo(FTripPages::Home); T->Pages.Selected = 1; Save(*Screen, "packing");
		const auto Gifts = T->Meta.Souvenirs, Rules = T->Meta.Rules; T->Meta.Souvenirs.Reset(); T->Meta.Rules.Reset(); TheTripPacking().Start(*T); T->Pages.bOpen = false; T->bPauseTrip = true; Save(*Screen, "pause-trunk");
		T->bPauseTrip = false; T->Pages.bOpen = true; T->Meta.Souvenirs = Gifts; T->Meta.Rules = Rules; TheTripPacking().Leave(); FTripBook::Get().Forget(); FTripBook::Get().Read(Kept);
	}
	// The sign of a mixed squad.
	{ T->Pages.bOpen = false; TripSquads::Send(*T, "AnchorTrap"); Save(*Screen, "squad"); TripSquads::LeaveLand(); T->Pages.bOpen = true; }
	// A trip that was left waits in front of the garage.
	{ const float Was = T->News.RoundSeconds; T->News.RoundSeconds = FMath::Max(Was, 754.f); FTripSave::Keep(*T); T->News.RoundSeconds = Was; T->Pages.bWaiting = true; T->Pages.Spots.Focus("GoOn"); Save(*Screen, "waiting"); T->Pages.bWaiting = false; }
	// A laptop's 16:10 and an old 4:3 screen: nothing may stick out on the sides. And an ultrawide one.
	for (const auto& [Called, Sheet] : { std::pair<const char*, FVector2D>{ "laptop", FVector2D(1728, 1080) }, { "square", FVector2D(1440, 1080) }, { "wide", FVector2D(2560, 1080) } })
		for (const int i : { int(FTripPages::Routes), int(FTripPages::Cars), int(FTripPages::Album), int(FTripPages::Goals) }) { T->Pages.TurnTo(FTripPages::EPage(i)); Save(*Screen, (std::string(Called) + "-" + Names[i]).c_str(), "drive", Sheet); }
	Garage = nullptr; printf("%d of %d buttons out of reach\n", Lost, Walked);
	if (!Only.empty()) return 0;
	// The same moments of a normal round, to hold against the trip's.
	if (!FStage::LoadMap(Repo + "/harness/maps", TEXT("Coast"))) return 0;
	W = FStage::Open(TEXT("-RoundTest=mixed -Waves=Normal -Difficulty=Medium -Seed=1"), 1); ARoundGame* G = nullptr; for (TActorIterator<ARoundGame> It(W); It; ++It) G = *It;
	ARoundController* PC = Cast<ARoundController>(Eyes(W)); if (!G || !PC) return 0;
	const auto Play = [&](TFunction<bool()> Now, float Most) { for (float S = 0; S < Most && !G->IsOver() && !Now(); S += 1.f / 60.f) { G->Health = FMath::Max(G->Health, G->MaxHealth * .6f); W->Step(1.f / 60.f); } };
	PC->Panel = SNew(SRoundScreens, PC); SRoundScreens& Signs = *PC->Panel; Signs.bHelp = false;
	const TSharedRef<SMenuScreens> Menu = SNew(SMenuScreens, PC);
	// A round for tests shows no signs, and with the menus there it has those that a player sees.
	const auto Show = [&](const char* Name) { TGuardValue<bool> Loud(G->bQuiet, false); PC->Menus = Menu; Save(Signs, Name); PC->Menus.Reset(); };
	Play([&] { return G->Wave() >= 4; }, 900.f); { TGuardValue Mine(G->Loot()->Decide, {}); G->Loot()->Open(); Show("round-cards"); G->Loot()->Close(); }
	Play([&] { return G->Crowd()->Boss() != nullptr; }, 1500.f); Play([] { return false; }, 4.f); Show("round-boss"); FCalmScreen::ShowAll(1000.f); Show("round-all"); FCalmScreen::ShowAll(-1.f);
	Menu->Open(EMenu::Pause); Save(*Menu, "round-pause");
	{ const auto Was = G->Phase; G->Phase = ERoundPhase::Lost; Menu->PayResult(); Menu->Page = EMenu::Result; Menu->PageAt = Menu->Now; Save(*Menu, "round-wreck", "wipeout"); G->Phase = ERoundPhase::Won; Menu->bPaidOut = false; Menu->PayResult(); Menu->PageAt = Menu->Now; Save(*Menu, "round-won"); G->Phase = Was; }
	return 0;
}
