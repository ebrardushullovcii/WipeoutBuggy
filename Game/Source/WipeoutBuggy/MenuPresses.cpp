// -MenuTest=presses: the result takes no press in its first 0.95 seconds, and the pause page leads to the controls and back with a gamepad, the keyboard and the mouse.
#include "Engine/World.h"
#include "InputCoreTypes.h"
#include "MenuScreens.h"
#include "MenuPointer.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"

void AMenuTest::FillPresses()
{
	const auto Is = [this](EMenu P) { return TFunction<bool()>([this, P] { return Menu->Current() == P; }); };
	const auto Keys = [this](TArray<FKey> K) { return TFunction<void()>([this, K] { for (const FKey& One : K) Press(One); }); };
	const auto Click = [this](FName On) { return TFunction<void()>([this, On] { Then([this, On] { Menu->MouseAt = Menu->Spots.MiddleOf(On); }); Press(EKeys::LeftMouseButton); }); };
	const auto Controls = [this] { return Menu->Current() == EMenu::Settings && Menu->Tabs == 2; };
	const auto Back = [this] { return Menu->Current() == EMenu::Pause && Menu->Spots.Is("Controls"); };
	const FKey Down = EKeys::Gamepad_DPad_Down, A = EKeys::Gamepad_FaceButton_Bottom, B = EKeys::Gamepad_FaceButton_Right;
	Stops = {
		{ TEXT("pointer"), 0.f, nullptr, []
		{
			FMenuPointer Pointer;
			Pointer.Open(true);
			const FVector2D Parked(128, 260);
			return !Pointer.Moved(Parked) && !Pointer.Moved(Parked) && Pointer.Moved(Parked + FVector2D(2, 0));
		}, false },
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		// A parked mouse must not take the first selection, even if the pointer rests on Resume.
		{ TEXT("pause"), 1.f, Keys({ EKeys::Gamepad_Special_Right }), [this]
		{
			return Menu->Current() == EMenu::Pause && Player->UsingGamepad() && Menu->Spots.Is("Resume")
				&& Menu->Spots.MiddleOf("Controls").X > 0 && Menu->Spots.MiddleOf("LeaveRound").Y + 41.f < Menu->H;
		} },
		{ TEXT("pad"), 1.f, Keys({ Down, Down, Down, Down, A }), Controls },
		{ TEXT("pad_back"), .8f, Keys({ B }), Back },
		{ TEXT("keys"), .8f, Keys({ EKeys::Enter }), Controls },
		{ TEXT("keys_back"), .8f, Keys({ EKeys::Escape }), Back },
		{ TEXT("mouse"), .8f, Click("Controls"), Controls },
		{ TEXT("mouse_back"), .8f, Click("Leave"), Back },
		{ TEXT("settings"), .8f, Click("Settings"), [this] { return Menu->Current() == EMenu::Settings && Menu->Tabs == 0; }, false },
		{ TEXT("settings_back"), .8f, Keys({ B }), [this] { return Menu->Current() == EMenu::Pause && Menu->Spots.Is("Settings"); }, false },
		{ TEXT("driving"), .8f, Keys({ B }), [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("lost"), 5.f, [this] { Round->SkipTo(4); Round->StartWave(); Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; }, false },
		// Up once more, without a new driver in between. Everything a player may still be pressing comes 0.8 seconds later, when the buttons are drawn already.
		{ TEXT("too_early"), .1f, [this, A, B]
		{
			while (Me().NewDrivers().Num()) Me().Met(Me().NewDrivers()[0]);
			Menu->Open(EMenu::Result);
			Menu->PageAt = Menu->Now - .8;
			Menu->MouseAt = Menu->Spots.MiddleOf("First");
			for (const FKey& K : { A, EKeys::Enter, EKeys::SpaceBar, EKeys::One, EKeys::LeftMouseButton, B }) Menu->Press(K);
		}, Is(EMenu::Result) },
		{ TEXT("later"), 1.5f, [] {}, Is(EMenu::Result) },
		{ TEXT("home"), .8f, Keys({ B }), Is(EMenu::Title), false } };
}
