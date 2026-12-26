// -MenuTest=newcomer: pictures of everything that tells somebody new how to play, on an empty save. The menus, the settings, both lists of keys with keyboard and gamepad,
// and the signs of the first ten waves of the map it's started on.
#include "FirstHour.h"
#include "InputCoreTypes.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"

void AMenuTest::FillNewcomer()
{
	const auto Is = [this](EMenu P) { return TFunction<bool()>([this, P] { return Menu->Current() == P; }); };
	const auto Keys = [this](TArray<FKey> K) { return TFunction<void()>([this, K] { for (const FKey& One : K) Press(One); }); };
	const auto Driving = [this] { return !Menu->IsOpen() && Round->HasSetup(); };
	const auto Wait = [] {};
	const FName Map = Round->MapName();
	Stops = {
		{ TEXT("map"), 1.5f, [this] { Me().StartFresh(); Menu->Open(EMenu::Map); }, Is(EMenu::Map) },
		{ TEXT("map_pad"), .8f, Keys({ EKeys::Gamepad_DPad_Left }), Is(EMenu::Map) },
		{ TEXT("how_hard"), 1.f, [this] { Menu->Open(EMenu::Hard); }, Is(EMenu::Hard) },
		{ TEXT("driver_locked"), 1.f, [this] { Menu->Open(EMenu::Ride); Then([this] { Point("Driver3"); }); }, Is(EMenu::Ride) },
		{ TEXT("car_for_sale"), 1.f, [this] { Me().SetPoints(180); Point("Car1"); }, [this] { return Menu->Current() == EMenu::Ride && Menu->bCarInfo; } },
		{ TEXT("towers"), 1.f, [this] { Menu->Open(EMenu::Towers); }, Is(EMenu::Towers) },
		{ TEXT("garage"), 1.f, [this] { Me().SetPoints(24); Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) },
		{ TEXT("garage_dear"), .8f, [this] { while (Me().Level("Buggy", "Engine") < 8) { Me().SetPoints(100000); if (!Me().Buy("Buggy", "Engine")) break; } Me().SetPoints(3); }, Is(EMenu::Garage) },
		{ TEXT("map_one_star"), 1.f, [this] { Me().SetStars(1); Menu->Open(EMenu::Map); }, Is(EMenu::Map) },
		{ TEXT("enemies"), 1.f, [this] { Menu->OpenBook(6); }, Is(EMenu::Book) },
		{ TEXT("settings_0"), 1.f, [this] { Me().StartFresh(); Menu->Open(EMenu::Title); Menu->OpenSettings(); }, Is(EMenu::Settings) } };
	for (int32 i = 1; i < 5; ++i) Stops.Add({ FString::Printf(TEXT("settings_%d"), i), .8f, Keys({ EKeys::E }), [this, i] { return Menu->Current() == EMenu::Settings && Menu->Tabs == i; } });
	Stops.Append({
		{ TEXT("start"), 4.f, [this, Map] { Menu->Pick.Map = Map; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, Driving },
		{ TEXT("start_pad"), 1.f, Keys({ EKeys::Gamepad_DPad_Up }), Driving },
		{ TEXT("all_keys"), 1.f, Keys({ EKeys::H }), Driving },
		{ TEXT("pause"), 1.f, Keys({ EKeys::Escape }), Is(EMenu::Pause) },
		{ TEXT("pause_pad"), 1.f, Keys({ EKeys::Gamepad_DPad_Up }), Is(EMenu::Pause) },
		// The short first round has only five waves, so the ten come from the usual list.
		{ TEXT("usual_round"), 2.f, [this] { FFirstHour::AskedOn = 0; Menu->StartRound(); }, [this, Driving] { FFirstHour::AskedOn = -1; return Driving() && Round->WaveCount() >= 10; }, false } });
	for (int32 i = 1; i <= 10; ++i)
		Stops.Append({
			{ FString::Printf(TEXT("wave_%02d_next"), i), 4.f, [this, i] { Round->SkipTo(i); }, [this, i] { return Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == i - 1; } },
			{ FString::Printf(TEXT("wave_%02d_starts"), i), 1.2f, [this] { Round->bEndlessHealth = true; Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } },
			{ FString::Printf(TEXT("wave_%02d_new"), i), 4.f, Wait, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } },
			{ FString::Printf(TEXT("wave_%02d_later"), i), 12.f, Wait, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } } });
}
