#include "TogetherTest.h"
#include "BuggyPawn.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "MenuScreens.h"
#include "MenuTogether.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Profile.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceRival.h"
#include "RaceScreens.h"
#include "RaceTape.h"
#include "RoundController.h"
#include "UnrealClient.h"
#if !defined(WB_HARNESS)
#include "Misc/DelayedAutoRegister.h"
#endif

bool FTogetherTest::IsOn() { static const bool bIs = [] { FString S; return FParse::Value(FCommandLine::Get(), TEXT("Together="), S); }(); return bIs; }

void FTogetherTest::Say(const FString& What)
{
	if (What == Last) return;
	Last = What; Waited = 0.f;
	UE_LOG(LogTemp, Display, TEXT("Together %.1f: %s"), Time, *What);
	Lines.Add(FString::Printf(TEXT("%.1f %s"), Time, *What));
}

void FTogetherTest::Shot(const TCHAR* Name)
{
#if !defined(WB_HARNESS)
	if (Out.IsEmpty() || Shots.Contains(Name) || FParse::Param(FCommandLine::Get(), TEXT("nullrhi"))) return;
	Shots.Add(Name);
	FScreenshotRequest::RequestScreenshot(Out / (FString(Name) + TEXT(".png")), true, false);
#endif
}

void FTogetherTest::Done(bool bGood, const FString& Why)
{
	Say((bGood ? TEXT("GOOD: ") : TEXT("FAILED: ")) + Why);
	const FRaceNet::FCount& C = FRaceNet::Get().Counts;
	Say(FString::Printf(TEXT("%.0f pictures a second while racing, longest %.0f ms, %.1f kbit/s out, %lld rams sent, %lld heard, %lld counted"), Frames / FMath::Max(Driven, 1.f), WorstFrame * 1000.f, C.BytesOut * 0.008 / FMath::Max(Driven, 1.f), (long long)C.Rams, (long long)C.RamsHeard, (long long)C.RamsCounted));
	if (!Out.IsEmpty()) FFileHelper::SaveStringToFile(FString::Join(Lines, TEXT("\n")) + TEXT("\n"), *(Out / TEXT("together.txt")));
	FRaceNet::Get().Leave();
	if (!PaceMine.IsEmpty()) FFileHelper::SaveStringToFile(TEXT("999999999"), *PaceMine);
#if !defined(WB_HARNESS)
	FPlatformMisc::RequestExitWithStatus(false, bGood ? 0 : 1);
#endif
	Races = -1;
}

/** Nobody is further than the others, by the number of pictures. */
void FTogetherTest::Pace()
{
#if !defined(WB_HARNESS)
	++Steps;
	FFileHelper::SaveStringToFile(LexToString(Steps), *PaceMine);
	for (const double Begin = FPlatformTime::Seconds(); FPlatformTime::Seconds() - Begin < 600.; FPlatformProcess::Sleep(0.002f))
	{
		TArray<FString> Names;
		IFileManager::Get().FindFiles(Names, *(PaceIn / TEXT("*.step")), true, false);
		bool bAll = Names.Num() >= People;
		for (const FString& N : Names) { FString S; bAll &= FFileHelper::LoadFileToString(S, *(PaceIn / N)) && FCString::Atoi64(*S) >= Steps; }
		if (bAll) return;
	}
#endif
}

bool FTogetherTest::Pressed(SMenuScreens& Menu, FName What)
{
	if (!FApp::CanEverRender())
	{
		// Without pictures no page is ever painted, so there are no buttons either.
		FRaceNet& Net = FRaceNet::Get();
		if (!Menu.Friends || !Menu.Friends->Link) return false;
		if (What == "Host") Net.Host(Menu.Friends->Link.ToSharedRef(), FTogether::Who(Menu.Me()), FRaceNet::Settled(FRaceNet::Usual()));
		else if (What == "Near0") { const TArray<IRaceLink::FOpenRace> Near = Menu.Friends->Link->Nearby(); if (Near.IsEmpty()) return false; Menu.JoinTogether(Near[0].Code); }
		else if (What == "Ready") { if (Net.IsHost()) Net.Start(); else Net.SetReady(true); }
		else return false;
		return true;
	}
	if (Menu.Spots.MiddleOf(What).X < 0.f) return false;
	Menu.Spots.Focus(What);
	return Menu.Press(EKeys::Enter);
}

void FTogetherTest::Step(float Dt)
{
	if (Races < 0) return;
	if (!PaceIn.IsEmpty()) Pace();
	Time += Dt; Waited += Dt;
	UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
	if (!World || Time < 3.f) return;
	FRaceNet& Net = FRaceNet::Get();
	using EState = FRaceNet::EState;
	if (Waited > 300.f) { Done(false, TEXT("nothing happened for five minutes, last: ") + Last); return; }
	if (bNoMenus && !Net.Now())
	{
		APlayerController* C = World->GetFirstPlayerController();
		const UProfile* Mine = C ? UProfile::Get(C) : nullptr;
		if (!Mine) return;
		FTogether::OpensFor(C);
		if (Net.GetState() == EState::Off)
		{
			if (!Net.GetProblem().IsEmpty()) { Done(false, Net.GetProblem()); return; }
			if (!Link) Link = IRaceLink::Make();
			Link->Look(true); Link->Tick();
			if (Role == TEXT("host")) Net.Host(Link.ToSharedRef(), FTogether::Who(*Mine), FRaceNet::Settled(FRaceNet::Usual()));
			else if (Role != TEXT("join")) Net.Join(Link.ToSharedRef(), FTogether::Who(*Mine), Role);
			else if (const TArray<IRaceLink::FOpenRace> Near = Link->Nearby(); !Near.IsEmpty()) Net.Join(Link.ToSharedRef(), FTogether::Who(*Mine), Near[0].Code);
			return;
		}
		if (Net.GetState() != EState::Lobby || Net.GetPeople().Num() < People) return;
		if (!Net.IsHost()) { Net.SetReady(true); return; }
		for (const FRacePerson& X : Net.GetPeople()) if (X.Slot != Net.GetMe() && !X.bReady) return;
		Say(TEXT("everybody is ready"));
		Net.Start();
		return;
	}
	if (ARoundController* C = Cast<ARoundController>(World->GetFirstPlayerController()))
	{
		SMenuScreens* Menu = C->Menu();
		if (!Menu) return;
		if (!FApp::CanEverRender() && Menu->Friends)
		{
			// What the page does whenever it's painted.
			FTogether& F = *Menu->Friends;
			if (Net.GetState() == EState::Off) { if (!F.Link) F.Link = IRaceLink::Make(); F.Link->Look(true); F.Link->Tick(); }
			FTogether::OpensFor(C);
		}
		if (Waited < 1.f) return;
		if (Net.GetState() == EState::Off)
		{
			if (!Net.GetProblem().IsEmpty()) { Done(false, Net.GetProblem()); return; }
			if (Menu->Current() != EMenu::Together)
			{
				// Title, the Race club, and there the button.
				if (Menu->Current() == EMenu::Title) { Shot(TEXT("1-title")); if (Waited > 5.f) { Say(TEXT("opening the Race club")); if (!Pressed(*Menu, "Races")) Menu->OpenTogether(); } return; }
				Shot(TEXT("1b-club"));
				if (Waited > 7.f) { Say(TEXT("opening the page")); if (!Pressed(*Menu, "Together")) Menu->OpenTogether(); }
				return;
			}
			Shot(TEXT("2-doors"));
			if (Role == TEXT("host")) { if (Waited > 5.f) { Pressed(*Menu, "Host"); Say(TEXT("opening a race")); } return; }
			if (Role == TEXT("join")) { if (Pressed(*Menu, "Near0")) Say(TEXT("joining the one nearby")); return; }
			for (const TCHAR Letter : Role) Menu->Press(FKey(FName(*FString::Printf(TEXT("%c"), Letter))));
			Say(TEXT("typed the code"));
			return;
		}
		if (Net.GetState() != EState::Lobby) return;
		const FRacePerson* Me = Net.Person(Net.GetMe());
		Say(FString::Printf(TEXT("in the lobby %s as %s with %d"), *Net.GetCode(), Me ? *Me->Name : TEXT("?"), Net.GetPeople().Num()));
		if (Net.GetPeople().Num() < People || Waited < 3.f) return;
		Shot(TEXT("3-lobby"));
		if (Waited < 5.f) return;
		if (!Net.IsHost()) { if (Me && !Me->bReady) Pressed(*Menu, "Ready"); return; }
		for (const FRacePerson& X : Net.GetPeople()) if (X.Slot != Net.GetMe() && !X.bReady) return;
		Say(TEXT("everybody is ready"));
		Pressed(*Menu, "Ready");
		return;
	}
	ARaceController* C = Cast<ARaceController>(World->GetFirstPlayerController());
	ARaceDirector* Race = C ? C->GetRace() : nullptr;
	if (!Race || !Race->GetPlayer() || !Net.Now()) return;
	const FRacer& Me = *Race->GetPlayer();
	const float Clock = Race->GetClock();
	// A slow computer only draws the world where somebody will look at it.
	if (FilmFor > 0.f) GEngine->GameViewport->bDisableWorldRendering = Race->GetPhase() != ERacePhase::Done && (Ran || Clock < FilmFrom - 0.3f || Clock > FilmFrom + FilmFor + 0.3f);
	if (Race->GetPhase() != ERacePhase::Done)
	{
		bCounted = false;
		if (Clock > 0.f) { Say(FString::Printf(TEXT("race %d is on"), Ran + 1)); ++Frames; Driven += Dt; if (Clock > 1.f) WorstFrame = FMath::Max(WorstFrame, Dt); Waited = 0.f; }
#if !defined(WB_HARNESS)
		if (FilmFor > 0.f && !Ran && Clock >= FilmFrom && Clock < FilmFrom + FilmFor) FScreenshotRequest::RequestScreenshot(Out / FString::Printf(TEXT("film/%05d.png"), Filmed++), true, false); else
#endif
		if (Clock > -2.5f) Shot(TEXT("4-grid"));
		if (Clock > 6.f) Shot(TEXT("5-race"));
		if (Clock > 25.f) Shot(TEXT("6-race"));
		if (Cut > 0.f && Clock > Cut) { if (!PaceMine.IsEmpty()) FFileHelper::SaveStringToFile(TEXT("999999999"), *PaceMine); if (!Out.IsEmpty()) FFileHelper::SaveStringToFile(FString::Join(Lines, TEXT("\n")), *(Out / TEXT("together.txt"))); FPlatformMisc::RequestExit(true); }
		if (Leave > 0.f && Clock > Leave) Done(true, TEXT("left"));
		return;
	}
	Shot(TEXT("7-result"));
	if (Net.AnyoneDriving(*Race)) { Waited = 0.f; return; }
	if (!bCounted)
	{
		bCounted = true; ++Ran;
		FString S;
		TArray<const FRacer*> List; for (const FRacer& X : Race->GetRacers()) List.Add(&X);
		List.Sort([](const FRacer& A, const FRacer& B) { return A.bFinished != B.bFinished ? A.bFinished : A.Time < B.Time; });
		for (const FRacer* X : List) if (X->bFinished) S += FString::Printf(TEXT(" %d:%.2f"), X->Id, X->Time);
		double Off = 0., Most = 0.; int32 N = 0;
		for (const FRacer& X : Race->GetRacers()) if (X.Rival && X.bAway && X.Rival->GetTape()) { Off += X.Rival->GetTape()->OffSum; N += X.Rival->GetTape()->OffCount; Most = FMath::Max(Most, X.Rival->GetTape()->OffMost); }
		Say(FString::Printf(TEXT("result %d, I'm racer %d, every correction moves a car by %.1f cm on average, %.0f at most:%s"), Ran, Me.Id, N ? Off / N : 0., Most, *S));
		return;
	}
	if (Waited < 4.f) return;
	Shot(TEXT("8-all-home"));
	if (Waited < 6.f) return;
	if (Ran >= Races) { if (Waited > 8.f + 2.f * Net.IsHost()) Done(true, TEXT("everything worked")); return; }
	if (Net.IsHost()) { Say(TEXT("once more")); if (FApp::CanEverRender()) { C->Panel->Spots.Focus("Again"); C->Panel->Spots.Act(); } else C->AgainTogether(); }
}

#if !defined(WB_HARNESS)
struct FTogetherTestStart
{
	static void Begin()
	{
		if (!FTogetherTest::IsOn()) return;
		static FTogetherTest Test;
		const TCHAR* Line = FCommandLine::Get();
		FParse::Value(Line, TEXT("Together="), Test.Role); FParse::Value(Line, TEXT("TogetherOut="), Test.Out);
		FParse::Value(Line, TEXT("TogetherPeople="), Test.People); FParse::Value(Line, TEXT("TogetherRaces="), Test.Races);
		FParse::Value(Line, TEXT("TogetherLeave="), Test.Leave); FParse::Value(Line, TEXT("TogetherCut="), Test.Cut);
		Test.bNoMenus = FParse::Param(Line, TEXT("TogetherNoMenus"));
		if (FString Film; FParse::Value(Line, TEXT("TogetherFilm="), Film, false)) { FString A, B; if (Film.Split(TEXT(","), &A, &B)) { Test.FilmFrom = FCString::Atof(*A); Test.FilmFor = FCString::Atof(*B); } }
		if (FParse::Value(Line, TEXT("TogetherPace="), Test.PaceIn))
		{
			Test.PaceMine = Test.PaceIn / FString::Printf(TEXT("%u.step"), FPlatformProcess::GetCurrentProcessId());
			FApp::SetUseFixedTimeStep(true);
			FApp::SetFixedDeltaTime(1. / 30.);
			IRaceLink::Clock = [] { return 1000. + Test.Steps / 30.; };
		}
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float Dt) { Test.Step(Dt); return true; }));
	}
};
static FDelayedAutoRegisterHelper StartTogether(EDelayedRegisterRunPhase::EndOfEngineInit, [] { FTogetherTestStart::Begin(); });
#endif
