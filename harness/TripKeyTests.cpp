// Do the keys work in Road Trip as they do in a round? play tripkeys <repo>: presses them through the game's own controller, on the road, in the pause and at the cards.
// Prints one line for each check and returns 1 if one failed.
#include "Stage.h"
#include "BuggyPawn.h"
#include "GameSettings.h"
#include "LootField.h"
#include "MapMusic.h"
#include "InputKeyEventArgs.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripTips.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripCards.h"
#include "TripSettings.h"
#include <cstdio>
#include <unistd.h>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

int TestTripKeys(const std::string& Repo)
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const char* What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What); std::fflush(stdout); };
	FHarnessFiles::Saved = "/tmp/tripkeys/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	UWorld* W = FStage::Open(TEXT("-TripSeed=1"), 1); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	APlayerController* C = W->GetFirstPlayerController(); ABuggyPawn* Car = T->Car();
	Say(Cast<ATripController>(C) != nullptr, "a trip has its own controller"); if (!Car) return 1;
	FGameSettings::Get().DefaultKeys();
	ATripHud* Hud = W->SpawnActor<ATripHud>(); Hud->SetOwner(C); const TSharedRef<SWidget> Screen = TripScreen(Hud);
	const FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
	const auto Step = [&](float Seconds) { for (float S = 0.f; S < Seconds; S += 1.f / 60.f) { T->HealCar(T->CarMax()); W->Step(1.f / 60.f); FSlateWindowElementList List; Screen->Tick(Geo, FApp::Now_, 1.f / 60.f); Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true); } };
	const auto Key = [&](const FKey& K, bool bDown) { C->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
	const auto Tap = [&](const FKey& K) { Key(K, true); Key(K, false); };
	Step(1.f);

	Key(EKeys::X, true); Step(.05f); Say(Car->View.IsBehind(), "X looks behind"); Key(EKeys::X, false); Step(.05f); Say(!Car->View.IsBehind(), "and back again");

	Key(EKeys::W, true); Step(.5f);
	Tap(EKeys::Escape); Step(.2f); const float Clock = T->News.RoundSeconds; Step(.5f);
	Say(T->Pages.WantsMouse(*T) && T->News.RoundSeconds == Clock, "Esc stops the trip");
	Key(EKeys::X, true); Step(.1f); Say(!Car->View.IsBehind(), "on a page X doesn't look behind"); Key(EKeys::X, false);
	Tap(EKeys::Escape); Step(.3f); Say(!T->Pages.WantsMouse(*T) && T->News.RoundSeconds > Clock, "Esc drives on");
	Say(Car->GetInput().Throttle > .9f, "W held through the pause still drives");
	Key(EKeys::W, false); Step(.1f); Say(Car->GetInput().Throttle < .1f, "and stops when it's let go");

	Tap(EKeys::Escape); Step(.2f); for (int i = 0; i < 4; ++i) { Tap(EKeys::Down); Step(.05f); } Tap(EKeys::Enter); Step(.1f);
	Say(ARoadTrip::In(W) == T && T->Pages.WantsMouse(*T), "Start over asks first"); Tap(EKeys::Escape); Step(.1f); Say(T->Pages.WantsMouse(*T), "Esc takes the question back, not the pause");
	Tap(EKeys::Escape); Step(.2f); Say(!T->Pages.WantsMouse(*T), "and then the pause");

	Key(EKeys::W, true); Step(.2f); T->Xp += T->Need(); for (int i = 0; i < 600 && !T->IsPicking(); ++i) Step(1.f / 60.f);
	Say(T->IsPicking(), "a level brings cards"); const int32 Was = T->Meta.Dealt;
	Tap(EKeys::One); Say(T->IsPicking() && T->Meta.Dealt == Was, "a key pressed too early takes no card");
	Step(.6f); Say(T->IsPicking(), "the cards wait");
	Tap(EKeys::One); Step(1.f / 60.f); Say(!T->IsPicking() || T->Meta.Dealt > Was, "1 takes the first card");
	for (int i = 0; i < 40 && T->IsPicking(); ++i) { Step(.8f); Tap(EKeys::One); } Step(.2f);
	Say(!T->IsPicking() && Car->GetInput().Throttle > .9f, "W held through the cards still drives");

	// Tips: each one once, and never one for what somebody has done already.
	FTripTips::ForgetAll(); FTripTips Tips; Say(FTripTips::Known() == 0, "no tip is known at first");
	T->News.Kills = 0; T->Rank = 1; T->Meta.Stunted.Reset(); T->Trick.Used = 0; T->Loot()->Opened = 0; T->News.RoundSeconds = 1.f;
	const auto Wait = [&](float Seconds) { for (float S = 0.f; S < Seconds; S += .05f) Tips.Step(*T, .05f, true); };
	Wait(2.f); Say(Tips.Now().Title.Contains(TEXT("surfers")), "the first tip says how to fight"); T->News.Kills = 20; Wait(4.f); Say(Tips.Now().Title.Contains(TEXT("star")), "the second one explains the star");
	Wait(10.f); Say(Tips.Now().IsEmpty(), "it goes by itself"); T->News.RoundSeconds = 31.f; T->Trick.MakeReady(); Wait(3.f); Say(Tips.Now().Key == EAct::Trick, "then comes the trick's key");
	T->Trick.Used = 1; Wait(6.f); Say(Tips.Now().IsEmpty(), "and it goes once the trick was used"); T->Meta.Give(*T, "Doughnut"); Wait(1.f); Say(Tips.Now().Title.Contains(TEXT("Doughnut")), "a new stunt says how it is done");
	Wait(12.f); FTripTips Again; for (int i = 0; i < 100; ++i) Again.Step(*T, .05f, true); Say(Again.Now().IsEmpty(), "nothing comes twice");
	// Whole minutes with somebody who takes his time: the cards stay up for a while and are answered by key. The robot of the other tests answers at once and never saw a trip that stood still.
	for (int Seed = 21; Seed < 25; ++Seed)
	{
		UWorld* V = FStage::Open(*FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* R = ARoadTrip::In(V); if (!R) { Say(false, "a second trip opens"); break; }
		APlayerController* His = V->GetFirstPlayerController(); ATripHud* Board = V->SpawnActor<ATripHud>(); Board->SetOwner(His); const TSharedRef<SWidget> Paper = TripScreen(Board);
		FTripBot Bot; float Still = 0.f, Read = 0.f, Clock = 0.f; int32 Answered = 0, Chests = 0; bool bStuck = false;
		for (float S = 0.f; S < 400.f && R->News.RoundSeconds < 150.f && !R->IsOver() && !bStuck; S += 1.f / 60.f)
		{
			R->HealCar(R->CarMax());
			if (!R->IsPicking()) { Bot.Drive(*R, 1.f / 60.f); Read = 0.f; }
			else if ((Read += 1.f / 60.f) > 1.2f) { Read = 0.f; ++Answered; Chests += R->Meta.About() == ETripPick::Chest; for (const bool bDown : { true, false }) His->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Enter, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); }
			V->Step(1.f / 60.f); FSlateWindowElementList List; Paper->Tick(Geo, FApp::Now_, 1.f / 60.f);
			const bool bCards = R->IsPicking() && R->Meta.Cards(*R).Num() > 0;
			Still = R->News.RoundSeconds == Clock && !bCards ? Still + 1.f / 60.f : 0.f; Clock = R->News.RoundSeconds;
			if (Still > 2.f) { bStuck = true; std::printf("      seed %d stands still at %.1f s: picking %d, cards %d, loot freeze %d, paused %d, asks %d, about %d, chests %d\n", Seed, Clock, R->IsPicking(), R->Meta.Cards(*R).Num(), R->bLooting, V->IsPaused(), R->Loot()->Asks().Num(), int(R->Meta.About()), Chests); }
		}
		Say(!bStuck && Answered > 5, "a slow reader's trip goes on after every card");
	}
	{	// The web page asked for the unlocks before the game knew its folder. The cards then stayed an empty list, and the first chest held a trip still for good.
		const FString Was = FCommandLine::Get(); FCommandLine::Set(TEXT("-DataDir=/nowhere")); TripCards::Reload(); FTripBook::Get().Reload(); (void)TripCards::All(); (void)FTripBook::Get().Goals(); FCommandLine::Set(Was);
		Say(TripCards::All().Num() > 30 && FTripBook::Get().Goals().Num() > 30, "tables that weren't there yet are read again"); TripCards::Reload(); FTripBook::Get().Reload();
		UWorld* V = FStage::Open(TEXT("-TripSeed=25"), 25); ARoadTrip* R = ARoadTrip::In(V); const auto Go = [&](float S) { for (; S > 0.f; S -= 1.f / 60.f) { R->HealCar(R->CarMax()); V->Step(1.f / 60.f); } };
		Go(1.f); TripSettings::Prizes = -9; R->Loot()->Incoming = 1; Go(1.f); const float At = R->News.RoundSeconds; const bool bCards = R->Meta.Cards(*R).Num() > 0; if (bCards) R->Choose(0); Go(1.f); TripSettings::Prizes = 1;
		const FName First = R->SoundPlace(); int32 Other = 0; while (R->Land->AllZones()[Other].Name == First) ++Other; R->Visit(Other); Go(2.f); Say(R->SoundPlace() == First, "a short look at another land doesn't change the music"); Go(4.f);
		Say(R->SoundPlace() == R->Land->AllZones()[Other].Name && R->SongTurn() == 1 && FMapMusic::PieceFor(R->SoundPlace(), 1, false) != FMapMusic::PieceFor(First, 1, false), "but staying there does, and it is that land's own");
		Say(bCards || At > 1.5f, "a chest with nothing in it offers a level's cards instead"); Say(R->News.RoundSeconds > At + .5f, "and the trip drives on");
		for (int i = 0; i < 40 && R->IsPicking(); ++i) { Go(1.f); R->Choose(0); }
		R->Chain = 0; Go(.1f); const float Earned = R->News.XpEarned; R->News.Rammed += 26; R->FeelRams(26, .01f); R->Chain = 26; R->FeelRams(1, .01f); Say(R->Feel.Step == 2 && R->Feel.Call == TEXT("Beach cleaner") && R->News.XpEarned > Earned + 10.f, "a long streak of hits is called out and pays");
		R->Chain = 0; R->FeelRams(0, .01f); Say(R->Feel.Step == 0, "and the next streak starts over");
		R->Feel.StarAt = -10.; for (int i = 0; i < 7; ++i) R->HearStar(); Say(R->Feel.Note == 6, "stars in a row climb"); R->Feel.StarAt -= 1.; R->HearStar(); Say(R->Feel.Note == 0, "and start over after a pause");
		const float Whole = R->Health; R->Breathe(); R->HurtCar(5.f, TEXT("Surfer"), nullptr); Say(R->Health == Whole, "nothing hurts right after the cards"); R->Feel.SafeUntil = -1.; R->HurtCar(5.f, TEXT("Surfer"), nullptr); Say(R->Health < Whole, "and then it does again");
	}
	std::printf("%d failed\n", Failed);
	return Failed ? 1 : 0;
}
