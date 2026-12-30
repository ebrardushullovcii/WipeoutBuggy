// Do the keys work in Road Trip as they do in a round? play tripkeys <repo>: presses them through the game's own controller, on the road, in the pause and at the cards.
// Prints one line for each check and returns 1 if one failed.
#include "Stage.h"
#include "BuggyPawn.h"
#include "GameSettings.h"
#include "InputKeyEventArgs.h"
#include "RoadTrip.h"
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
	std::printf("%d failed\n", Failed);
	return Failed ? 1 : 0;
}
