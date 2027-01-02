// The race club from its page in the menus to the trophy: play raceclub <repo> <maps> <out folder>. harness/race_club_screens.py makes pictures of what it writes.
// The cup is driven for real, by the robot, in the save of a player. Every level opens like in the game: the menus ask for it, and the next one reads what they left.
#include "Stage.h"
#include "BuggyPawn.h"
#include "CalmScreen.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "MenuRaceClub.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "PhoneApp.h"
#include "RaceClub.h"
#include "RaceClubGhost.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceGameMode.h"
#include "RaceScreens.h"
#include "RaceNet.h"
#include "RaceTrack.h"
#include "RoundController.h"
#include "SignKit.h"
#include "RoundGame.h"
#include <filesystem>
#include <fstream>
#include <functional>
#include <unistd.h>

void DrawTogether(SMenuScreens& M, const std::function<void(const char*)>& Save); // RaceNetPlay.cpp
void EndTogether(ARaceDirector* Race, bool bAll);

namespace
{
	int Bad = 0;
	/** CLUB_PHONE=1: the menus as an iPhone shows them. */
	const bool bPhone2 = std::getenv("CLUB_PHONE") != nullptr;
	const float Wide2 = bPhone2 ? 2340.f : 1920.f;
	void Check(bool b, const FString& What) { std::printf("%s  %s\n", b ? "ok  " : "BAD ", ToUtf8(*What).c_str()); std::fflush(stdout); if (!b) ++Bad; }
	std::string Repo2, Maps2, Out2, Art;

	void Save(SWidget& Screen, const std::string& Name, const char* Behind = "")
	{
		if (FSlateTape::Pictures.empty()) return;
		FSlateTape Tape; const FGeometry Geo = FGeometry::MakeRoot(FVector2f(Wide2, 1080), FSlateLayoutTransform(1.f)); FSlateWindowElementList List;
		FSlateTape::On = &Tape;
		for (int i = 0; i < 150; ++i) { FApp::Now_ += 1. / 60.; Screen.Tick(Geo, FApp::Now_, 1.f / 60.f); Tape.Items.clear(); Screen.OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, Wide2, 1080), List, 0, FWidgetStyle(), true); }
		std::ofstream F(Out2 + "/" + Name + ".html"); F << "<meta charset=utf-8><style>body{margin:0}"; const char* Faces[] = { "Sign", "BowlbyOne-Regular", "Bold", "BarlowSemiCondensed-Bold", "ExtraBold", "BarlowSemiCondensed-ExtraBold", "Black", "BarlowSemiCondensed-Black" };
		for (int i = 0; i < 8; i += 2) F << "@font-face{font-family:" << Faces[i] << ";src:url(" << Art << "screens/fonts/" << Faces[i + 1] << ".ttf)}";
		F << "</style>" << Tape.Page(*Behind ? Art + "screens/img/bg/" + Behind + ".jpg" : std::string(), int(Wide2)); FSlateTape::On = nullptr;
	}
	/** Screens paint once without a tape too, so that their buttons are there. */
	void Look(SWidget& Screen) { const FGeometry Geo = FGeometry::MakeRoot(FVector2f(Wide2, 1080), FSlateLayoutTransform(1.f)); FSlateWindowElementList List; FApp::Now_ += 1. / 60.; Screen.Tick(Geo, FApp::Now_, 1.f / 60.f); Screen.OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, Wide2, 1080), List, 0, FWidgetStyle(), true); }

	void Pictures()
	{
		namespace fs = std::filesystem;
		const auto One = [](const fs::path& F, const std::string& Name) { if (!fs::exists(F)) return; int X = 1600, Y = 1000; if (F.extension() == ".png") { std::ifstream In(F, std::ios::binary); unsigned char H[24]; In.read((char*)H, 24); X = H[18] * 256 + H[19]; Y = H[22] * 256 + H[23]; } FSlateTape::Pictures[Name] = { fs::absolute(F).string(), X, Y }; };
		const auto All = [&](const std::string& Folder, const std::string& Front) { if (fs::exists(Art + Folder)) for (const auto& F : fs::directory_iterator(Art + Folder)) One(F.path(), Front + F.path().stem().string()); };
		All("screens/img/props", ""); All("screens/img/icons", ""); All("screens/cars", ""); All("screens/unreal", ""); All("screens/img/bg", ""); All("race-club/icons", "");
		// The faces as circles and the courses' starts are made by race_club_screens.py, like Game/Tools/build_round.py does for the game.
		if (fs::exists(Out2 + "/pictures")) for (const auto& F : fs::directory_iterator(Out2 + "/pictures")) One(F.path(), F.path().stem().string());
		std::ifstream In(Out2 + "/widths.txt"); if (!In) { FSlateTape::Pictures.clear(); return; }
		for (int i = 0; i < 4; ++i) { for (float& W : FSlateTape::Wide[i]) In >> W; In >> FSlateTape::Up[i] >> FSlateTape::Down[i]; }
		for (const char* F : { "BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black" }) FHarnessFiles::Put(FHarnessFiles::Project + "/Content/UI/Fonts/" + F + ".ttf", "");
	}

	UWorld* OpenCoast(SMenuScreens*& Menu, TSharedPtr<SMenuScreens>& Hold)
	{
		FStage::LoadMap(Maps2, TEXT("Coast"));
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=mixed -Waves=Normal -Difficulty=Medium%s -ProfileDir=%sprofile"), bPhone2 ? TEXT(" -faketouches") : TEXT(""), *FString(FHarnessFiles::Saved.c_str())), 1);
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		for (int i = 0; i < 5; ++i) W->Step(1.f / 60.f);
		if (!PC) return nullptr;
		PC->Menus = MakeShared<SMenuScreens>(); PC->Menus->Construct(SMenuScreens::FArguments(), PC); Hold = PC->Menus; Menu = Hold.Get(); Menu->bWorldShown = true;
		for (TActorIterator<ARoundGame> It(W); It; ++It) It->bQuiet = false; // a round for tests shows no signs
		Menu->Open(EMenu::Title);
		return W;
	}
	ARaceDirector* RaceIn(UWorld* W) { for (TActorIterator<ARaceDirector> It(W); It; ++It) return *It; return nullptr; }

	/** Opens the level that the menus asked for, and drives the race in it as the player's own. */
	ARaceDirector* OpenRace(UWorld*& W, const char* Player = "good")
	{
		FString Level = FStage::Wanted.ToString(); int32 Cut = INDEX_NONE; if (Level.FindLastChar(TEXT('/'), Cut)) Level = Level.Mid(Cut + 1); Level.RemoveFromEnd(TEXT("Long"));

		if (!FStage::LoadMap(Maps2, Level)) return nullptr;
		W = FStage::Open(FString::Printf(TEXT("-RaceTest=1 -RaceTag=club -RacePlayer=%s -ProfileDir=%sprofile"), *FString(Player), *FString(FHarnessFiles::Saved.c_str())), 7);
		FCommandLine::Set(FString(FCommandLine::Get()) + TEXT(" -RaceTrip"));
		ARaceDirector* Race = RaceIn(W); if (Race) Race->Restart(); return Race;
	}
	static void Hide() {}
	void DriveOut(UWorld* W, ARaceDirector* Race, TFunction<void(ARaceDirector*)> Each = {}) { for (int i = 0; i < 60 * 400 && !(Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > 3.f); ++i) { W->Step(1.f / 60.f); if (Each) Each(Race); } }
	TSharedPtr<SRaceScreens> Signs(ARaceController* PC) { PC->Panel = MakeShared<SRaceScreens>(); PC->Panel->Construct(SRaceScreens::FArguments(), PC); return PC->Panel; }
	void Words(const ARaceDirector* Race) { for (const FRaceResultLine& L : Race->GetResultLines()) std::printf("        %s  %s\n", ToUtf8(*L.Text).c_str(), ToUtf8(L.Plain.IsEmpty() ? *FString::FromInt(L.Points) : *L.Plain).c_str()); }
}

int TestRaceClub(const std::string& Repo, const std::string& Maps, const std::string& Out)
{
	Repo2 = Repo; Maps2 = Maps; Out2 = Out; Art = std::filesystem::absolute(Repo).string() + "/art/"; std::filesystem::create_directories(Out);
	FHarnessFiles::Saved = "/tmp/raceclub/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); Pictures(); Sign::bMeasureCache = false; // widths without a tape are zero, and must not stay


	// ---- somebody who already has something
	SMenuScreens* M = nullptr; TSharedPtr<SMenuScreens> Hold;
	UWorld* W = OpenCoast(M, Hold); if (!W) return 1;
	Save(*M, "00-title-new");
	// ---- the setup as one line of text
	{
		FRaceSetup A, B; A.Course = "PipeDream"; A.Rule = "LastOneSwims"; A.Class = "Storm"; A.Rivals = 3; A.Seed = 99; A.FixedCar = "TowTruck"; A.bFullCar = true;
		Check(FRaceSetup::FromText(A.ToText(), B) && A == B, TEXT("a race goes through its one line: ") + A.ToText());
		const FRaceSetup Was = B;
		for (const TCHAR* Junk : { TEXT(""), TEXT("WB1"), TEXT("WB9-SaltRush-L-7-Any-0-Classic-Salty-Any-O"), TEXT("WB1-Nowhere-L-7-Any-0-Classic-Salty-Any-O"), TEXT("WB1-SaltRush-L-70-Any-0-Classic-Salty-Any-O") }) Check(!FRaceSetup::FromText(Junk, B) && B == Was, FString(TEXT("refuses ")) + Junk);
	}
	// ---- every table says something that is there
	for (const FRaceCupRow& C : FRaceCupRow::All()) for (const FRaceCupRow::FLeg& L : C.Legs) Check(FRaceData::Get().Track(L.Course).Name == L.Course && FRaceRuleRow::Of(L.Rule).Name == L.Rule, C.Title + TEXT(": ") + L.Course.ToString() + TEXT(", ") + L.Rule.ToString());
	for (const FRaceDuelRow& D : FRaceDuelRow::All()) Check(FRaceData::Get().Rivals.ContainsByPredicate([&](const FRaceRivalRow& R) { return R.Name == D.Rival; }) && FRaceData::Get().Track(D.Course).Name == D.Course, TEXT("duel ") + D.Rival.ToString());
	{
		TSet<FName> Seen; bool bTwice = false; FRaceSetup Last;
		for (int32 Day = 20400; Day < 20500; ++Day) { const FRaceSetup S = FRaceClub::DailyRace(Day).Setup; bTwice |= S.Course == Last.Course; Last = S; Seen.Add(S.Course); Seen.Add(S.Rule); }
		Check(!bTwice && Seen.Num() >= 12, FString::Printf(TEXT("a hundred days: no course twice in a row, %d courses and rules"), Seen.Num()));
	}

	UProfile* Me = UProfile::Get(W);
	// ---- the maps, without a race between them
	const auto Maps3 = [&](const std::string& Name) { M->Open(EMenu::Map); Save(*M, Name); M->Spots.Focus("Map1"); Save(*M, Name + "-next"); };
	Maps3("80-maps-new");
	{
		// A whole win, paid like any other: it opens the next map at once.
		ARoundGame* R = nullptr; for (TActorIterator<ARoundGame> It(W); It; ++It) R = *It;
		M->Round = R; M->Pick.Map = "Coast"; M->Pick.Difficulty = "Easy"; M->BeginDefense(); Look(*M);
		R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won; M->Watch(.01f); for (int i = 0; i < 400 && M->Current() != EMenu::Result; ++i) { while (Me->NewDrivers().Num()) Me->Met(Me->NewDrivers()[0]); if (M->Current() == EMenu::Meet) M->Open(EMenu::Result); M->Watch(.05f); Look(*M); }
		Check(Me->Owns("Map", "Redwater") && M->Pay.Opened.Contains("Map_Redwater") && M->Current() == EMenu::Result, FString::Printf(TEXT("winning Sunbreak Cay opens Redwater at once, %d points"), M->Pay.Points));
		Save(*M, "82-result");
	}
	Maps3("81-maps-won");
	Me->Unlock("Map", "Dam"); // Dam: a map that somebody opened with a race, before races left the main game
	Me->FinishRace("SaltRush", true, 3, "SaltRushFast", 123.4f);
	const int32 HadPoints = Me->Points(); const float HadTime = Me->RaceTime("SaltRushFast");
	Check(Me->HasWonRace("SaltRush") && Me->Owns("Map", "Redwater") && Me->Owns("Map", "Dam"), TEXT("the old save has a won race, and maps from a win and from a race"));
	M->Open(EMenu::Title); Save(*M, "01-title"); Look(*M);
	M->Spots.Focus("Races"); M->Spots.Act(); Look(*M);
	Check(M->Current() == EMenu::Races, TEXT("the title's sign leads to the club"));
	FRaceClubPage& P = *M->ClubPage;
	Check(P.bWelcome, TEXT("the first visit starts with a welcome")); Save(*M, "02-welcome"); Look(*M); M->Spots.Focus("Thanks"); M->Spots.Act();
	M->Open(EMenu::Title); M->Open(EMenu::Races); Check(!P.bWelcome, TEXT("and the next one doesn't"));
	Save(*M, "02-cups");
	P.Show(FRaceClubPage::Trials); Save(*M, "03-trials"); P.Show(FRaceClubPage::Duels); Save(*M, "04-duels"); P.Show(FRaceClubPage::Daily); Save(*M, "05-daily"); P.Show(FRaceClubPage::Free); Save(*M, "06-free"); P.Show(FRaceClubPage::Card); Save(*M, "07-card");
	P.Show(FRaceClubPage::Cups); FRaceClubPage::Cup = 0; Look(*M); M->Spots.Focus("Go"); M->Spots.Act(); Look(*M);
	Check(M->Current() == EMenu::Ride && FRaceClub::Run(*Me).Cup == "SaltyCup", TEXT("starting the cup leads to the cars, and the cup is in the save"));
	Save(*M, "08-ride");
	M->BackOne(); Look(*M); Check(M->Current() == EMenu::Races, TEXT("back from the cars is back at the club")); Save(*M, "09-cup-waits");

	if (std::getenv("CLUB_MENUS")) { std::printf(Bad ? "%d BAD\n" : "all good\n", Bad); std::fflush(stdout); _exit(Bad ? 1 : 0); } // only the pictures of the menus
	// ---- the whole cup
	Look(*M); M->Spots.Focus("Go"); M->Spots.Act(); Look(*M); FStage::Wanted = NAME_None; M->Spots.Focus("Go"); M->Spots.Act();
	Check(FStage::Wanted.ToString().Contains(TEXT("SaltRush")) && FRaceClub::Next.IsSet(), TEXT("the menus ask for ") + FStage::Wanted.ToString());
	int32 Before = Me->Points(), Races = 0;
	while (Races < 3)
	{
		ARaceDirector* Race = OpenRace(W); if (!Race) { Check(false, TEXT("no such level ") + FStage::Wanted.ToString()); return 1; }
		ARaceController* PC = Cast<ARaceController>(W->GetFirstPlayerController()); Me = UProfile::Get(W);
		Check(!Race->IsTest() && FRaceClub::Now.For == ERaceFor::Cup && Race->GetSetup(), TEXT("race ") + FString::FromInt(Races + 1) + TEXT(" is the cup's: ") + Race->GetTrack()->TrackName.ToString());
		const TSharedPtr<SRaceScreens> Screen = Signs(PC);
		DriveOut(W, Race); ++Races;
		const FRacer* Mine = Race->GetPlayer();
		std::printf("    place %d in %.1f s, %d garage points\n", Mine->Place, Mine->Time, Race->GetGaragePoints()); Words(Race);
		const FRaceCupRun Run = FRaceClub::Run(*Me);
		Check(Run.Done == Races && Run.Places["You"].Last() == Mine->Place, TEXT("its place is in the cup"));
		Check(Me->Points() == Before + Race->GetGaragePoints(), FString::Printf(TEXT("the sign says what was paid: %d + %d = %d"), Before, Race->GetGaragePoints(), Me->Points()));
		Look(*Screen); Save(*Screen, "1" + std::to_string(Races) + "-result", "race-finish");
		if (Races == 1)
		{
			// Once more, and then it's as if the first try never was.
			const int32 Paid = Me->Points(); PC->Again(); Check(FRaceClub::Run(*Me).Done == 0 && FRaceClub::Run(*Me).Again == 1 && Race->GetPhase() == ERacePhase::Count, TEXT("driving it again takes it out of the cup and costs one of two"));
			DriveOut(W, Race); Check(FRaceClub::Run(*Me).Done == 1 && Me->Points() >= Paid, TEXT("and puts the second try in")); Look(*Screen);
		}
		Before = Me->Points();
		Look(*Screen); Screen->Spots.Focus("Onward"); Screen->Spots.Act(); Look(*Screen); Save(*Screen, "2" + std::to_string(Races) + "-table", "race-finish");
		Check(Screen->ClubSheet == 1, TEXT("the table is up"));
		Look(*Screen); Screen->Spots.Focus("Onward"); FStage::Wanted = NAME_None; Screen->Spots.Act();
		if (Races < 3) Check(!FStage::Wanted.IsNone(), TEXT("on to ") + FStage::Wanted.ToString());
		else
		{
			Look(*Screen); Save(*Screen, "30-podium", "race-finish");
			Check(Screen->ClubPrize.IsSet() && !FRaceClub::Run(*Me).IsOn(), TEXT("the prize is taken and the cup is over"));
			if (Screen->ClubPrize) { std::printf("    place %d in the cup, trophy %d, %d points\n", Screen->ClubPrize->Place, Screen->ClubPrize->Trophy, Screen->ClubPrize->Points); Check(Me->Points() == Before + Screen->ClubPrize->Points && FRaceClub::Trophy(*Me, "SaltyCup", "Salty") == Screen->ClubPrize->Trophy, TEXT("trophy and points are in the save")); }
			Check(!FRaceClub::TakePrize(*Me).IsSet(), TEXT("nobody gets it twice"));
		}
	}
	// ---- what was there before is still there
	Check(Me->Points() >= HadPoints && Me->HasWonRace("SaltRush") && Me->Owns("Map", "Redwater"), TEXT("old points, the won race and the map are all still there"));
	Check(Me->RaceTime("SaltRushFast") > 0.f && Me->RaceTime("SaltRushFast") <= HadTime, FString::Printf(TEXT("the old record still stands or was beaten: %.1f"), Me->RaceTime("SaltRushFast")));

	// ---- leaving a race of a cup: second tries first, then last place. A game that's closed costs nothing
	FRaceClub::BeginCup(*Me, "SaltyCup", "Salty");
	for (int32 Time = 0; Time < 4; ++Time)
	{
		FRaceClub::Next = FRaceClub::CupRace(FRaceClub::Run(*Me)); FStage::Wanted = FName(*FRaceClub::Next->Setup.Level());
		ARaceDirector* Race = OpenRace(W); if (!Race) { Check(false, TEXT("no race to leave")); break; }
		Me = UProfile::Get(W); ARaceController* PC = Cast<ARaceController>(W->GetFirstPlayerController()); const TSharedPtr<SRaceScreens> Screen = Signs(PC);
		const int32 Left = FRaceClub::Run(*Me).Again;
		if (Time > 0) for (int i = 0; i < 60 * 30 && Race->GetClock() < 5.f; ++i) W->Step(1.f / 60.f);
		PC->PhoneLeaves(true); Check(FRaceClub::Run(*Me).Again == Left && FRaceResume::Get().Has(*Me), TEXT("a closed game keeps the second tries, and the race waits"));
		PC->Stop(true); Look(*Screen); Screen->Spots.Focus("Leave"); Screen->Spots.Act(); Look(*Screen); Save(*Screen, "3" + std::to_string(5 + Time) + "-leave", "race-finish");
		Screen->Spots.Focus("Leave"); Screen->Spots.Act();
		const FRaceCupRun Run = FRaceClub::Run(*Me);
		if (Time == 0) Check(Run.Again == 2 && Run.Done == 0, TEXT("leaving before GO is free"));
		else if (Time < 3) Check(Run.Again == 2 - Time && Run.Done == 0, FString::Printf(TEXT("leaving costs a second try, %d left"), Run.Again));
		else
		{
			TSet<int32> Places; for (const TPair<FName, TArray<int32>>& X : Run.Places) Places.Add(X.Value.Last());
			Check(Run.Again == 0 && Run.Done == 1 && Run.Places["You"].Last() == 8 && Places.Num() == 8, TEXT("with none left it counts as last place, and everybody has a place of their own"));
		}
	}
	FRaceClub::DropCup(*Me);

	// ---- a time trial, and its ghost
	// The maps here are the shorter ones, and on those a time only counts with the cars as they come.
	FRaceFeel::bFast = false; FRaceClub::Next = FRaceClub::TrialRace("SaltRush"); FStage::Wanted = "SaltRush";
	if (ARaceDirector* Race = OpenRace(W))
	{
		Me = UProfile::Get(W); ARaceController* PC = Cast<ARaceController>(W->GetFirstPlayerController()); const TSharedPtr<SRaceScreens> Screen = Signs(PC);
		Check(Race->GetRacers().Num() == 1, TEXT("alone on the road")); DriveOut(W, Race); Words(Race);
		const float First = FRaceClub::TrialBest(*Me, "SaltRush"); ARaceClubGhost* G = ARaceClubGhost::Get(W);
		Check(First > 0.f && G && G->Mine.Num() > int32(First * 9.f), FString::Printf(TEXT("the time is kept (%.1f s) with %d moments"), First, G ? G->Mine.Num() : 0));
		Look(*Screen); Save(*Screen, "40-trial-result", "race-finish");
		Race->Restart(); bool bPainted = false; float Lead = 99.f; for (int i = 0; i < 60 * 25; ++i) W->Step(1.f / 60.f);
		if (G) { bPainted = G->HasGhost() && G->Lead(Lead); Check(bPainted && FMath::Abs(Lead) < 20.f, FString::Printf(TEXT("the ghost drives along, %.1f s apart"), Lead)); }
		Look(*Screen); Save(*Screen, "41-trial", "race");
		TArray<ARaceClubGhost::FMoment> Back; Check(G && ARaceClubGhost::Unpack(ARaceClubGhost::Pack(G->Old), Back) && Back.Num() == G->Old.Num() && FVector::Dist(Back[50].At, G->Old[50].At) < 10.f && !ARaceClubGhost::Unpack(TEXT("zz"), Back), TEXT("a ghost goes through its file"));
	}
	// ---- the last one swims, all the way
	FRaceFeel::bFast = true; FRaceClub::ClassPace = .8f;
	{ FRaceStart S; S.For = ERaceFor::Free; S.Setup.Rule = "LastOneSwims"; FRaceClub::Next = S; FStage::Wanted = "SaltRush"; }
	if (ARaceDirector* Race = OpenRace(W))
	{
		ARaceController* PC = Cast<ARaceController>(W->GetFirstPlayerController()); const TSharedPtr<SRaceScreens> Screen = Signs(PC);
		bool bShot = false; int32 Most = 0; DriveOut(W, Race, [&](ARaceDirector* R) { int32 Gone = 0; for (const FRacer& X : R->GetRacers()) Gone += X.bGone; Most = FMath::Max(Most, Gone); if (!bShot && Gone == 1 && R->GetNextOut() < 5.f) { bShot = true; Look(*Screen); Save(*Screen, "50-swims", "race"); } });
		Check(Most >= 2, FString::Printf(TEXT("%d went for a swim"), Most));
		bool bOrder = true; const TArray<int32>& F = Race->GetFinal(); for (int32 i = 1; i < F.Num(); ++i) bOrder &= !(Race->GetRacers()[F[i - 1]].bGone && !Race->GetRacers()[F[i]].bGone);
		Check(bOrder, TEXT("and they are behind everybody who stayed dry")); Words(Race); Look(*Screen); Save(*Screen, "51-swims-result", "race-finish");
	}
	FRaceClub::ClassPace = 1.f;
	// ---- a duel with two on the grid
	FRaceClub::Next = FRaceClub::DuelRace(FRaceDuelRow::All()[0]); FStage::Wanted = "SaltRush";
	if (ARaceDirector* Race = OpenRace(W))
	{
		Me = UProfile::Get(W); ARaceController* PC = Cast<ARaceController>(W->GetFirstPlayerController()); const TSharedPtr<SRaceScreens> Screen = Signs(PC);
		Check(Race->GetRacers().Num() == 2 && Race->GetRacers()[0].Row.Name == "Lime", TEXT("only Lime")); DriveOut(W, Race); Words(Race);
		Check(FRaceClub::HasBeaten(*Me, "Lime") == (Race->GetPlayer()->Place == 1), TEXT("the duel is written down as it ended")); Look(*Screen); Save(*Screen, "60-duel-result", "race-finish");
	}
	// ---- the club with a lot on its shelf
	W = OpenCoast(M, Hold); Me = UProfile::Get(W);
	{
		const char* Classes[] = { "Beach", "Salty", "Storm" }; int n = 5; for (const FRaceCupRow& C : FRaceCupRow::All()) for (const char* K : Classes) { FRaceClub::SetMark(*Me, TEXT("cup.") + C.Name.ToString() + TEXT(".") + FString(K), n % 4); n += 2 + n % 3; }
		for (int i = 0; i < 4; ++i) { FRaceClub::SetMark(*Me, TEXT("duel.") + FRaceDuelRow::All()[i].Rival.ToString(), 1); const FName T = FRaceData::Get().Tracks[i].Name; FRaceClub::SetMark(*Me, TEXT("medal.") + T.ToString(), 3 - i % 3); FRaceClub::SetNumber(*Me, TEXT("trials"), FRaceClub::TrialRecord(T).ToString(), 140 + i * 7.3); }
		FRaceClub::BeginCup(*Me, "OddCup", "Salty"); FRaceCupRun Run = FRaceClub::Run(*Me); Run.Done = 2; const int Pl[8][2] = { { 2, 1 }, { 1, 4 }, { 3, 2 }, { 4, 3 }, { 6, 5 }, { 5, 7 }, { 8, 6 }, { 7, 8 } }; int k = 0; for (auto& X : Run.Places) { X.Value = { Pl[k][0], Pl[k][1] }; ++k; } FRaceClub::KeepRun(*Me, Run); Me->Keep();
		const FRaceCupRun Again = FRaceClub::Run(*Me); Check(Again.Done == 2 && Again.Cup == "OddCup" && FRaceClub::Standings(Again)[0].Who == "You", TEXT("a cup in the middle comes back from the save"));
	}
	M->Open(EMenu::Races); Save(*M, "70-cup-waits"); M->ClubPage->Show(FRaceClubPage::Trials); Save(*M, "71-trials"); M->ClubPage->Show(FRaceClubPage::Duels); Save(*M, "72-duels"); M->ClubPage->Show(FRaceClubPage::Card); Save(*M, "73-card"); M->Open(EMenu::Title); Save(*M, "74-title");
	FStage::Wanted = NAME_None;
	DrawTogether(*M, [&](const char* Name) { Look(*M); Save(*M, Name); });
	Check(FStage::Wanted.ToString().Contains(TEXT("SaltRush")), TEXT("starting with friends opens the course"));
	if (ARaceDirector* Race = OpenRace(W))
	{
		const TSharedPtr<SRaceScreens> Screen = Signs(Cast<ARaceController>(W->GetFirstPlayerController()));
		Check(Race->GetRacers().Num() == 8 && FRaceNet::Now(), TEXT("eight friends on the grid"));
		EndTogether(Race, false); Look(*Screen); Save(*Screen, "82-friends-waiting", "race-finish");
		EndTogether(Race, true); Look(*Screen); Save(*Screen, "83-friends-result", "race-finish");
		FRaceNet::Get().Leave();
	}
	std::printf(Bad ? "%d BAD\n" : "all good\n", Bad); std::fflush(stdout); _exit(Bad ? 1 : 0);
}

/** One line for every race: play raceclubdrives <repo> <maps> <good|average|careful> <races per setup> <a setup as FRaceSetup::ToText writes it>... Its seed is the first one. */
int DriveRaceClub(const std::string& Repo, const std::string& Maps, const std::string& Player, int Times, const std::vector<std::string>& Setups)
{
	Maps2 = Maps; FHarnessFiles::Saved = "/tmp/raceclub/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, TEXT("Coast"))) return 1; // the tables come with the first level
	FStage::Open(TEXT("-RoundTest=mixed"), 1);
	for (const std::string& Text : Setups)
	{
		FRaceStart S; S.For = ERaceFor::Free;
		if (!FRaceSetup::FromText(FString(Text.c_str()), S.Setup)) { std::printf("no such race: %s\n", Text.c_str()); return 1; }
		const int32 First = FMath::Max(S.Setup.Seed, 1);
		for (int i = 0; i < Times; ++i)
		{
			S.Setup.Seed = First + i; FRaceClub::Next = S; FStage::Wanted = S.Setup.Course; UWorld* W = nullptr;
			ARaceDirector* Race = OpenRace(W, Player.c_str()); if (!Race) return 1;
			DriveOut(W, Race); const FRacer& Me = *Race->GetPlayer();
			int32 Gone = 0, Wipe = 0; float Best = 9999.f, Last = 0.f; for (const FRacer& X : Race->GetRacers()) if (!X.bPlayer) { Gone += X.bGone; Wipe += X.Wipeouts; if (X.bFinished && !X.bGone) { Best = FMath::Min(Best, X.Time); Last = FMath::Max(Last, X.Time); } }
			std::printf("%s,%s,%d,%d,%.1f,%d,%d,%d,%d,%.1f,%.1f,%d,%d,%.2f\n", Text.c_str(), Player.c_str(), S.Setup.Seed, Me.Place, Me.Time, Me.bFinished, Me.bGone, Me.Wipeouts, Me.HitsTaken, Best, Last, Gone, Wipe, FRaceFeel::LongerNow); std::fflush(stdout);
		}
	}
	_exit(0);
}
