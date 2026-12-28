// The film of the two throwables in a late wave: -MenuTest=throwfilm.
#include "MenuTest.h"

#include "BuggyPawn.h"
#include "Crowd.h"
#include "DriveCamera.h"
#include "GameSettings.h"
#include "InputKeyEventArgs.h"
#include "Items.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"

void AMenuTest::FillThrows()
{
	// A film of Grandpa and the goat in a late wave, from the player's own camera: held while the mouse looks around, let go, and what is left of the crowd.
	// -ThrowWave=25, -ThrowCrowd=800, -ThrowFar=1.27 and -ThrowHigh=1.45 for a camera farther away. With -Waves=Normal, -MenuVideo and -FFmpeg as for the riders.
	int32 Wave = 25, Crowd = 800; float CamFar = 1.f, CamHigh = 1.f;
	FParse::Value(FCommandLine::Get(), TEXT("ThrowWave="), Wave); FParse::Value(FCommandLine::Get(), TEXT("ThrowCrowd="), Crowd);
	FParse::Value(FCommandLine::Get(), TEXT("ThrowFar="), CamFar); FParse::Value(FCommandLine::Get(), TEXT("ThrowHigh="), CamHigh);
	const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
	const auto Move = [this](float Right, float Higher) { if (Player.IsValid()) { Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis, Right, 1)); Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY, IE_Axis, Higher, 1)); } };
	const auto Told = [this](int32 Slot) { UE_LOG(LogTemp, Display, TEXT("MENU: film second %.1f, %s hit %d, %d surfers left, step %d"), Film, Slot ? TEXT("the goats") : TEXT("Grandpa"), Round->Items()->Told(Slot), Round->Crowd()->Alive(), AItemThrower::StepOf(Slot)); };
	// The car in the middle of the first road, and people ahead of it and behind it, 14 side by side, on the real health of that wave.
	const auto Place = [this, Crowd]
	{
		Round->Crowd()->Clear();
		const FRoad& R = Round->Map().Roads[0]; const float At = R.Length() * .5f; const FVector2f P = R.At(At), F = -R.Forward(At);
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		for (int32 i = 0; i < Crowd; ++i)
		{
			const float Row = 6.f + i / 28 * 1.5f;
			Round->Crowd()->Spawn("Surfer", 0, FMath::Clamp(At + (i % 2 ? Row : -Row), 4.f, R.Length() - 4.f), (i / 2 % 14 - 6.5f) * 130.f, 1.f, 0.f);
		}
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this, CamFar, CamHigh] { FDriveCamera::TestFar = CamFar; FDriveCamera::TestHigh = CamHigh; FGameSettings::Get().Set("cam", 1, GetWorld()); FGameSettings::Get().Set("camspeed", 100, GetWorld()); const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), 3.f, [this, Wave, Place]
			{
				Round->bEndlessHealth = true;
				Round->SkipTo(Wave); Round->StartWave();
				Place();
				FString Video, FFmpeg;
				if (FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Film = 0.; Since = 0.; Sign::FilmTime = 0; }
			}, [this] { return Round->GetPhase() == ERoundPhase::Fighting && Round->Items()->Left(0) && Round->Items()->Left(1); } },
		{ TEXT("grandpa_aims"), 1.2f, [Send] { Send(EKeys::LeftMouseButton, true); }, [this] { return Round->Items()->IsAiming(); } },
		{ TEXT("grandpa_looks"), 1.2f, [Move] { Move(150.f, 0.f); }, [this] { return Round->Items()->IsAiming(); } },
		{ TEXT("grandpa_flies"), .7f, [Send] { Send(EKeys::LeftMouseButton, false); }, nullptr },
		{ TEXT("grandpa_lands"), 1.6f, nullptr, nullptr },
		{ TEXT("grandpa_shouts"), .55f, nullptr, nullptr },
		{ TEXT("grandpa_shouted"), .6f, nullptr, [Told] { Told(0); return true; } },
		{ TEXT("grandpa_hole"), 1.2f, nullptr, [this, Told] { Told(0); return Round->Items()->Told(0) >= 20; } },
		{ TEXT("grandpa_after"), 1.5f, nullptr, nullptr },
		{ TEXT("goat_aims"), 1.2f, [Place, Send] { Place(); Send(EKeys::RightMouseButton, true); }, [this] { return Round->Items()->IsAiming(); } },
		// All the way round, to the crowd behind the car
		{ TEXT("goat_back"), 1.4f, [Move] { Move(1200.f, 0.f); }, [this] { return Round->Items()->IsAiming() && ((Round->Items()->Spot() - Round->Car()->GetActorLocation()) | Round->Car()->GetActorForwardVector()) < 0.; } },
		{ TEXT("goat_flies"), .7f, [Send] { Send(EKeys::RightMouseButton, false); }, nullptr },
		{ TEXT("goat_lands"), 1.5f, nullptr, nullptr },
		{ TEXT("goat_1"), 1.5f, nullptr, [Told] { Told(1); return true; } },
		{ TEXT("goat_2"), 2.f, nullptr, [Told] { Told(1); return true; } },
		{ TEXT("goat_3"), 3.f, nullptr, [this, Told] { Told(1); return Round->Items()->Told(1) >= 20; } } };
}
