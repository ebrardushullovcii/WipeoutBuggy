// The title and every page of Tower Defense around the fight as web pages, to look at them without Unreal: play menushots <repo> <out folder> [only these],
// or harness/menu_shots.py for pictures. Road Trip's pages are in TripScreenShots.cpp.
#include "Stage.h"
#include "EngineUtils.h"
#include "FirstHour.h"
#include "GameModes.h"
#include "MenuScreens.h"
#include "MenuWay.h"
#include "RaceClub.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "PassportGifts.h"
#include "TideBoard.h"
#include "RaceLink.h"
#include "TideFriends.h"
#include "TideMakerShow.h"
#include "Trophies.h"
#include <filesystem>
#include <fstream>
#include <unistd.h>

int DrawMenuShots(const std::string& Repo, const std::string& Out, const std::string& Only)
{
	namespace fs = std::filesystem; fs::create_directories(Out);
	const std::string Art = fs::absolute(Repo).string() + "/art/";
	const auto Look = [](const fs::path& P, const std::string& Front)
	{
		if (!fs::exists(P)) return;
		for (const auto& F : fs::directory_iterator(P))
		{
			if (F.path().extension() != ".png") continue;
			std::ifstream In(F.path(), std::ios::binary); unsigned char H[24]; In.read((char*)H, 24);
			FSlateTape::Pictures[Front + F.path().stem().string()] = { fs::absolute(F.path()).string(), H[18] * 256 + H[19], H[22] * 256 + H[23] };
		}
	};
	for (const char* D : { "screens/img/props", "screens/img/icons", "screens/unreal", "screens/unreal/icons", "screens/unreal/towers", "tank-hats/icons" }) Look(Art + D, "");
	Look(Art + "screens/img/drivers", "driver-"); Look(Art + "screens/cars", "car-");
	// Photos: the list beside this run says which file each one is and how big, since a jpg doesn't say it so easily.
	{ std::ifstream In(Out + "/photos.txt"); std::string Name, File; int W, H; while (In >> Name >> File >> W >> H) FSlateTape::Pictures[Name] = { File, W, H }; }
	{ std::ifstream In(Out + "/widths.txt"); for (int i = 0; i < 4; ++i) { for (float& W : FSlateTape::Wide[i]) In >> W; In >> FSlateTape::Up[i] >> FSlateTape::Down[i]; } }
	FHarnessFiles::Saved = "/tmp/menus/" + std::to_string(getpid()) + "/"; FStage::Wake(Repo);
	for (const char* F : { "BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black" }) FHarnessFiles::Put(FHarnessFiles::Project + "/Content/UI/Fonts/" + F + ".ttf", "");
	if (!FStage::LoadMap(Repo + "/harness/maps", TEXT("Coast"))) return 1;
	UWorld* W = FStage::Open(Only == "phone" ? TEXT("-faketouches -RoundTest=mixed -Waves=Normal -Difficulty=Medium -Seed=1") : TEXT("-RoundTest=mixed -Waves=Normal -Difficulty=Medium -Seed=1"), 1);
	ARoundGame* G = nullptr; for (TActorIterator<ARoundGame> It(W); It; ++It) G = *It;
	APlayerController* C = W->GetFirstPlayerController(); C->GetLocalPlayer()->ViewportClient = NewObject<UGameViewportClient>(W);
	ARoundController* PC = Cast<ARoundController>(C); if (!G || !PC) return 1;
	const TSharedRef<SMenuScreens> Menu = SNew(SMenuScreens, PC); PC->Menus = Menu; G->bQuiet = false;
	// Every button has to be within reach of arrows and a stick, from wherever the page starts.
	int Lost = 0, Walked = 0;
	const auto Walk = [&](const std::string& Name)
	{
		Sign::FSpots Spots = Menu->Spots; if (!Spots.All.Num()) return;
		if (!Spots.Get()) Spots.Current = Spots.All[0].Id;
		TArray<FName> Seen = { Spots.Current };
		for (int i = 0; i < Seen.Num(); ++i) for (const FVector2f D : { FVector2f(1, 0), FVector2f(-1, 0), FVector2f(0, 1), FVector2f(0, -1) }) { Spots.Current = Seen[i]; Spots.Step(D); Seen.AddUnique(Spots.Current); }
		for (const auto& S : Spots.All) if (++Walked; !Seen.Contains(S.Id)) { ++Lost; printf("out of reach on %s: %s\n", Name.c_str(), TCHAR_TO_UTF8(*S.Id.ToString())); }
	};
	const auto Save = [&](const std::string& Name, float Seconds = 2.f, FVector2D Sheet = FVector2D(1920, 1080))
	{
		if (!Only.empty() && Name.find(Only) == std::string::npos) return;
		FSlateTape Tape; FSlateTape::On = &Tape; const FGeometry Geo = FGeometry::MakeRoot(FVector2f(Sheet), FSlateLayoutTransform(1.f)); FSlateWindowElementList List;
		for (int i = 0; i < int(Seconds * 60); ++i) { FApp::Now_ += 1. / 60.; Menu->Tick(Geo, FApp::Now_, 1.f / 60.f); Tape.Items.clear(); Menu->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, Sheet.X, Sheet.Y), List, 0, FWidgetStyle(), true); }
		Walk(Name);
		std::ofstream F(Out + "/" + Name + ".html"); F << "<meta charset=utf-8><style>body{margin:0}"; const char* Faces[] = { "Sign", "BowlbyOne-Regular", "Bold", "BarlowSemiCondensed-Bold", "ExtraBold", "BarlowSemiCondensed-ExtraBold", "Black", "BarlowSemiCondensed-Black" };
		for (int i = 0; i < 8; i += 2) F << "@font-face{font-family:" << Faces[i] << ";src:url(" << Art << "screens/fonts/" << Faces[i + 1] << ".ttf)}";
		F << "</style>" << Tape.Page(std::string(), int(Sheet.X)); FSlateTape::On = nullptr;
	};
	const auto Sizes = [&](const std::string& Name) { Save(Name); Save("laptop-" + Name, 1.f, { 1728, 1080 }); Save("square-" + Name, 1.f, { 1440, 1080 }); Save("wide-" + Name, 1.f, { 2560, 1080 }); };

	Menu->Open(EMenu::Title); Save("title-first", 3.f);
	Menu->Me().SkipTutorial(); Menu->Me().SetPoints(1640); Menu->Me().Played = 9;
	Menu->Open(EMenu::Title); Save("title", 3.f); Menu->Spots.Focus("TowerDefense"); Sizes("title-ways"); Menu->Spots.Focus("Races"); Save("title-races", 1.f);
	// The passport with two gifts to pick, then with some of them taken, and the page for today.
	const auto Pages = [&](const auto& Each)
	{
		FTrophies::Get().Add("PlaySeconds", 15000); FTrophies::Get().Look();
		PassportGifts::Pretend = 1;
		Menu->OpenPassport(); Each("passport-pick");
		for (int i = 0; i < 9; ++i) { if (!PassportGifts::Waiting()) PassportGifts::Pretend = 1; if (const TArray<FName> Three = PassportGifts::Offers(); Three.Num()) PassportGifts::Take(Three[i % Three.Num()]); }
		PassportGifts::Pretend = 0;
		for (int i = 0; i < 4; ++i) { Menu->OpenPassport(); Menu->ShowGifts(i); Each("passport-shelf" + std::to_string(i)); }
		Menu->OpenToday(); Each("today");
	};
	if (Only == "phone") { Pages([&](const std::string& N) { Save("phone-" + N, 1.f, { 2556, 1179 }); }); Menu->Open(EMenu::Title); Menu->Spots.Focus("Races"); }
	if (Only == "phone") { Save("phone-title", 1.f, { 2556, 1179 }); Save("phone-title-169", 1.f, { 1920, 1080 }); Save("phone-title-43", 1.f, { 1440, 1080 }); Menu->Spots.Act(); Save("phone-leaving", 1.f, { 2556, 1179 }); printf("%d of %d buttons out of reach\n", Lost, Walked); return Lost > 0; } // the filter "phone" plays with a finger from the start
	Pages(Sizes);
	for (const FPassportGift& Who : PassportGifts::All()) if (Who.Kind == EGift::Title) { PassportGifts::Try[int32(EGift::Title)] = Who.Name; Menu->Open(EMenu::Title); Save("guest-" + std::string(TCHAR_TO_UTF8(*Who.Name.ToString())), 1.f); }
	PassportGifts::Try[int32(EGift::Title)] = NAME_None;
	// On the way: the postcard grows, and then the level loads. Stopped just before that.
	for (const char* Name : { "RoadTrip", "TowerDefense" }) { Menu->Open(EMenu::Title); Menu->Spots.Focus(Name); Save(std::string("way-before-") + Name, .7f); Menu->Spots.Act(); Save(std::string("way-first-") + Name, .017f); Save(std::string("way-growing-") + Name, .15f); Save(std::string("way-leaving-") + Name, .7f); }
	FMenuWay::Forget();

	Menu->Open(EMenu::Defense); FTideBoard& B = *Menu->Defense;
	Sizes("tide-new");
	for (int i = 0; i < 7; ++i) { B.Best[i][0] = 3; B.Best[i][1] = i % 3 + 1; B.Farthest[i][1] = 20; } B.Best[0][2] = 2; B.Gifted = 30; B.JobsDone[1] = 5; B.Medals[0] = 22; B.Toll[0] = 400; B.Toll[1] = 90; B.Toll[3] = 20; B.Crew = Tide::Kinds;
	B.Island = 1; B.Level = 1;
	Sizes("tide-islands");
	Menu->Spots.Focus("StartTide"); B.Island = 3; Save("tide-islands-cactus"); B.Island = 1; // a description over two lines leaves the jobs the least room
	Menu->PageAt = Menu->Now; Save("tide-islands-arriving", .2f);
	using EView = FTideBoard::EView;
	for (const auto& [View, Name] : { std::pair<EView, const char*>{ EView::Workshop, "tide-workshop" }, { EView::Souvenirs, "tide-souvenirs" }, { EView::Today, "tide-today" }, { EView::Book, "tide-book" } }) { B.View = View; Menu->PageAt = Menu->Now; Save(Name); }
	for (int i = 1; i < 5; ++i) { B.View = EView::Book; B.Chapter = i; B.Entry = 1; Save("tide-book-" + std::to_string(i)); }
	{
		// Playing with a friend: the page, the code on the island, and somebody there.
		struct FPaperLink : IRaceLink
		{
			virtual FString Name() const override { return TEXT("Paper"); } virtual void Host() override {} virtual void Join(const FString&) override {} virtual void Stop() override {}
			virtual EState State() const override { return EState::Open; } virtual FString GetCode() const override { return TEXT("HKTR"); } virtual FString HostAddress() const override { return TEXT("p0"); }
			virtual void Send(const FString&, const TArray<uint8>&) override {} virtual bool Receive(FString&, TArray<uint8>&) override { return false; }
			virtual TArray<FOpenRace> Nearby() const override { return { { TEXT("WMPQ"), TEXT("Tower defense: Turtle Bay, Medium"), 1 }, { TEXT("KXRA"), TEXT("Tower defense: Coconut Cay, Hard"), 2 }, { TEXT("AAAA"), TEXT("Salt Rush"), 3 } }; }
		};
		B.View = EView::Friend; B.FriendLine = MakeShared<FPaperLink>(); B.FriendCode = TEXT("HK"); Menu->PageAt = Menu->Now; Sizes("tide-friend");
		B.OpenForFriend(*Menu, 0); Save("tide-friend-waits");
		B.Game.Join(3); B.Friends->Is = FTideFriends::EState::Together; B.Friends->Heard = B.Friends->Link->Now() + 1000.; Save("tide-friend-here");
		B.Game.Wave = 20; B.Game.State = Tide::Phase::Won; B.Ended = 0; Save("tide-friend-won", 3.f); B.LeaveFriend(); B.bSetup = true;
	}
	B.View = EView::Islands; B.Island = 0; B.bRules = true; Save("tide-rules"); B.bRules = false;
	B.bPretend = true; B.Begin(0, 1); Save("tide-game"); B.Game.Coins = 90000; for (const auto& [K, At, N] : { std::tuple<int, Tide::Point, int>{ 0, { 700, 330 }, 812 }, { 1, { 520, 620 }, 377 }, { 3, { 940, 560 }, 291 } }) if (B.Game.Build(K, At)) B.Game.Towers.back().Kills = N; B.NewJobs = 5; B.ShellsBefore = B.ShellsEarned() - 4; B.Game.Wave = 20; B.Game.Popped = 1480; B.Game.State = Tide::Phase::Won; B.Ended = 0; Save("tide-won", 3.f);
	B.Begin(0, 1); B.Game.Wave = 13; B.Game.Popped = 801; B.Game.Life = 0; B.Game.State = Tide::Phase::Lost; B.Ended = 0; Save("tide-lost", 3.f);
	// Islands of their own: the workbench, the page with all of them, a friend's, and how a game there ends.
	B.bSetup = true; B.bPretend = false; B.Island = 0; B.OpenMaker(*Menu); FTideMaker& T = *B.Maker;
	for (int i = 0; i < 5; ++i) { T.Tab = FTideMaker::ETab(i); Save("own-bench-" + std::to_string(i)); }
	for (const int i : { 1, 2, 3, 5, 6, 7 }) { T.Mine.Add(Tide::Pattern(i)); T.Mine.Last().bProven = i == 3; }
	T.Mine[2].Knob[int(Tide::Dial::Lives)] = 0; T.Mine[2].bNonstop = T.Mine[2].bBoxes = true; T.Mine[2].By = "Somebody";
	T.Back(*Menu); Menu->Spots.Focus("Mine2"); Sizes("own-islands");
	Menu->Spots.Focus("Share"); Menu->Spots.Act(); Sizes("own-share"); Menu->Spots.Focus("Done"); Menu->Spots.Act();
	Menu->Spots.Focus("PasteCode"); Menu->Spots.Act(); Save("own-friend");
	for (const bool bWon : { true, false }) { B.Begin(Tide::Homemade, 0); B.Game.Wave = 13; B.Game.Popped = 801; B.Game.Life = bWon ? 7 : 0; B.Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; B.Ended = 0; Save(bWon ? "own-won" : "own-lost", 3.f); }
	// After the last wave: three bargains, a fight with a row of curses, and what it was worth.
	B.Begin(1, 1); B.bPretend = true; B.Game.Skip(B.Game.Last() + 1); B.Game.Wave = B.Game.Last(); B.Game.State = Tide::Phase::Won; B.Game.GoOn(); B.Ended = 0; Save("tide-bargains");
	B.Game.Take(1); for (const auto& [C, Rank] : { std::pair<Tide::Curse, int>{ Tide::Curse::Union, 3 }, { Tide::Curse::Kites, 2 }, { Tide::Curse::Boxes, 1 }, { Tide::Curse::Rings, 2 } }) B.Game.Hex(C, Rank);
	B.Game.Wave += 23; B.Game.More.Bargains = 5; B.Game.More.Carried = 90; Save("tide-cursed"); B.Game.Popped = 9120; B.Game.Life = 0; B.Game.State = Tide::Phase::Lost; B.Ended = 0; Save("tide-endless-over", 3.f);
	// Back on the title, as somebody who has been everywhere: what is there for today only.
	printf("tower defense today: %s, and for somebody new: %s\n", TCHAR_TO_UTF8(*B.DayWaits()), FTideBoard().DayWaits().IsEmpty() ? "nothing" : "something"); // a test reads no saves, so its sign stays plain here
	 FRaceClub::SetMark(Menu->Me(), TEXT("met"), 1);
	// The journey: who drives, the map, everything that lies between two islands, and how it ends.
	B.Game.Life = 20; B.bSetup = true; B.View = EView::Journey; B.ToursWon = 3; B.TourStep = 2; B.Driver = 1; Menu->PageAt = Menu->Now; Save("tour-start");
	B.Tour = Tide::SetOut(7, 0, 1); B.bOnTour = true; B.Tour.Cash = 130; Sizes("tour-map");
	for (int I = 0; I < 3; ++I) { int L = 0; while (!(B.Tour.Open() >> L & 1)) ++L; B.Tour.Path.push_back(L); ++B.Tour.Done; } B.Tour.Level = 8; B.Tour.Lives = 13; B.Tour.Taken = 0x8A51; Save("tour-halfway");
	{
		int L = 0; while (!(B.Tour.Open() >> L & 1)) ++L;
		const Tide::Journey Was = B.Tour;
		// Seeds are tried until the next island has what the picture is about.
		for (const auto& [Before, Name] : { std::pair<Tide::Way, const char*>{ Tide::Way::Shop, "tour-shop" }, { Tide::Way::Repair, "tour-repair" }, { Tide::Way::Event, "tour-event" } })
			for (unsigned Seed = 7; Seed < 400; ++Seed) { B.Tour = Was; B.Tour.Seed = Seed; if (B.Tour.At(3, L).Before != Before) continue; B.Tour.Path.push_back(L); B.Tour.Now = Tide::Journey::Stage::Visit; if (Before == Tide::Way::Shop) { B.Tour.Buy(0); B.Tour.Cash = 32; } Menu->PageAt = Menu->Now; Save(Name); break; }
		B.Tour.Answer(0); if (B.Tour.Answered < 0) B.Tour.Answer(1); Save("tour-answered");
		B.Tour.Leave(); B.Land(*Menu); B.Game.Wave = B.Game.Last(); B.Game.Popped = 420; B.Game.State = Tide::Phase::Won; B.bPretend = false; B.EndStop(*Menu); B.Ended = 0; Save("tour-held", 3.f);
		B.bSetup = true; B.Tour.Path = { 0, 1, 1, 2, 1, 1, 1 }; B.Tour.Done = 7; B.Tour.Waves = 68; B.Tour.Popped = 8127; B.Tour.Now = Tide::Journey::Stage::Won; Save("tour-won"); Menu->PageAt = Menu->Now - 5; Save("tour-won", 2.f);
		B.Tour.Path.resize(5); B.Tour.Done = 4; B.Tour.Now = Tide::Journey::Stage::Lost; Save("tour-lost", 2.f);
		B.bOnTour = false; B.View = EView::Islands;
	}
	// Puzzles: the list, one to solve, and one that is solved.
	if (!Tide::Puzzles.empty())
	{
		for (int I = 0; I < 17; ++I) B.Solved.Add(uint8(I % 5 == 3 ? 0 : 1 + I % 3));
		B.View = EView::Puzzles; B.Puzzling = 17; Menu->PageAt = Menu->Now; Sizes("puzzle-list");
		B.StartPuzzle(*Menu, 17); Save("puzzle-empty"); B.bHint = true; B.Tried = Tide::Puzzles[17].Best; B.PlanPuzzle(); Save("puzzle-built");
		B.Spare = B.Game.Coins; B.Game.State = Tide::Phase::Won; B.Ended = 0; Save("puzzle-solved", 3.f);
		B.Back(*Menu); B.View = EView::Islands;
	}
	printf("%d of %d buttons out of reach\n", Lost, Walked);
	// Last, because leaving Tower Defense throws the board away that B stands for.
	for (const char* Name : { "Races" }) { Menu->Open(EMenu::Title); Menu->Spots.Focus(Name); Save(std::string("title-today-") + Name); }
	return Lost ? 1 : 0;
}
