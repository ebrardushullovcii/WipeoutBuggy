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
#include "TimerManager.h"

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
	if (FParse::Param(FCommandLine::Get(), TEXT("ThrowKeys")))
	{
		// -ThrowKeys: aiming with a gamepad, with only a keyboard, and with each of the three cameras.
		const auto Stick = [this](float Right) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX, IE_Axis, Right, 1)); };
		const auto Pick = [this](int32 Which) { FGameSettings::Get().Set("cam", Which, GetWorld()); };
		// Which way the ring lies, in degrees from the car's nose, and in the world
		const auto Beside = [this] { const FVector To = Round->Items()->Spot() - Round->Car()->GetActorLocation(); return FMath::FindDeltaAngleDegrees(float(Round->Car()->GetActorRotation().Yaw), float(To.Rotation().Yaw)); };
		const auto Says = [this, Beside](const TCHAR* What) { UE_LOG(LogTemp, Display, TEXT("MENU: %s: aiming %d, the view is at %.0f, the ring at %.0f"), What, Round->Items()->IsAiming(), Round->Car()->View.Turned(), Beside()); return Round->Items()->IsAiming(); };
		const auto Turn = [this](float Degrees) { ABuggyPawn* Car = Round->Car(); Car->PlaceAt(Car->GetActorLocation(), Car->GetActorForwardVector().RotateAngleAxis(Degrees, FVector::UpVector), 0.f, false); };
		const TSharedRef<float> Was = MakeShared<float>(0.f);
		const auto World = [this, Beside] { return Beside() + float(Round->Car()->GetActorRotation().Yaw); };
		Stops = {
			{ TEXT("start"), 1.5f, [this, Pick] { Pick(1); FGameSettings::Get().Set("camspeed", 100, GetWorld()); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("nobody"), 1.f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); Round->Crowd()->Spawn("Surfer", 0, 1.f, 0.f, 1.f, 0.f); Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput(); AItemThrower::bReal = false; Round->Items()->Fill(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			// Gamepad: LB held, and the right stick turns the view and the ring
			{ TEXT("pad_holds"), .5f, [Send] { Send(EKeys::Gamepad_LeftShoulder, true); }, [Says] { return Says(TEXT("LB held")); }, false },
			{ TEXT("pad_looks"), .7f, [Stick] { Stick(1.f); }, [this, Says, Beside, Stick] { const bool bAims = Says(TEXT("the stick to the right")); Stick(0.f); const float View = Round->Car()->View.Turned(); return bAims && View > 40.f && FMath::Abs(FMath::FindDeltaAngleDegrees(View, Beside())) < 25.f; } },
			{ TEXT("pad_throws"), 1.6f, [Send] { Send(EKeys::Gamepad_LeftShoulder, false); }, [this] { return !Round->Items()->IsHeld() && Round->Items()->Left(0) == 0; }, false },
			{ TEXT("pad_home"), 5.f, nullptr, [this] { return FMath::Abs(Round->Car()->View.Turned()) < 1.f; }, false },
			// Only a keyboard: E aims by itself, X looks behind, and the ring goes there
			{ TEXT("keys_hold"), .6f, [Send] { Send(EKeys::E, true); }, [Says, Beside] { return Says(TEXT("E held")) && FMath::Abs(Beside()) < 40.f; }, false },
			{ TEXT("keys_behind"), .5f, [Send] { Send(EKeys::X, true); }, [Says, Beside] { return Says(TEXT("E and X held")) && FMath::Abs(Beside()) > 140.f; } },
			{ TEXT("keys_throw"), 1.f, [Send] { Send(EKeys::E, false); Send(EKeys::X, false); }, [this] { return Round->Items()->Left(1) == 0; }, false },
			// Each camera: the car turns 25 degrees under a ring that was moved, and the ring stays where it is in the world.
			{ TEXT("free_turned"), .5f, [this, Send, Move, Was, World] { Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Move] { Move(200.f, 0.f); }, .3f, false); }, [Was, World, Turn, Says] { *Was = World(); const bool bAims = Says(TEXT("free look")); Turn(25.f); return bAims; }, false },
			{ TEXT("free_stays"), .3f, nullptr, [Was, World, Says, Send] { const bool bAims = Says(TEXT("free look, the car turned 25")); Send(EKeys::RightMouseButton, true); Send(EKeys::RightMouseButton, false); Send(EKeys::LeftMouseButton, false); return bAims && FMath::Abs(FMath::FindDeltaAngleDegrees(*Was, World())) < 4.f; } },
			{ TEXT("behind_turned"), .5f, [this, Send, Pick] { Pick(0); Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); }, [Was, World, Turn, Says] { *Was = World(); const bool bAims = Says(TEXT("behind the car")); Turn(25.f); return bAims; }, false },
			{ TEXT("behind_stays"), .3f, nullptr, [Was, World, Says, Send] { const bool bAims = Says(TEXT("behind the car, turned 25")); Send(EKeys::RightMouseButton, true); Send(EKeys::RightMouseButton, false); Send(EKeys::LeftMouseButton, false); return bAims && FMath::Abs(FMath::FindDeltaAngleDegrees(*Was, World())) < 4.f; } },
			{ TEXT("crowd_aims"), .6f, [this, Send, Pick] { Pick(2); Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); }, [Says, Send] { const bool bAims = Says(TEXT("watching the crowd")); Send(EKeys::LeftMouseButton, false); return bAims; } },
			{ TEXT("over"), .3f, [Pick] { Pick(1); AItemThrower::bReal = true; }, nullptr, false } };
		return;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("ThrowDrive")))
	{
		// -ThrowDrive: a real wave with nobody put anywhere. The car drives up and down the first road all the time, throws ahead, then looks back while driving and throws there.
		float Waits = 28.f; FParse::Value(FCommandLine::Get(), TEXT("ThrowWait="), Waits);
		const TSharedRef<int32> Next = MakeShared<int32>(1);
		const auto Drive = [this, Next]
		{
			if (Round->IsPicking()) { Picking += FApp::GetDeltaTime(); if (Picking > .8) { Picking = 0.; Press(EKeys::Enter); } }
			ABuggyPawn* Car = Round->Car(); if (!Car) return;
			static const float Shares[] = { .8f, .7f, .6f, .5f, .4f, .3f, .4f, .5f, .6f, .7f };
			const FRoad& R = Round->Map().Roads[0];
			const FVector Here = Car->GetActorLocation();
			const auto Goal = [&] { return R.At(R.Length() * Shares[*Next % UE_ARRAY_COUNT(Shares)]); };
			if (FVector2f::Distance(Goal(), FVector2f(Here.X, Here.Y)) < 1000.f) ++*Next;
			const FVector2f D = Goal() - FVector2f(Here.X, Here.Y);
			const float Turn = FMath::FindDeltaAngleDegrees((float)Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)));
			Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
			Car->AutoInput.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f); Car->AutoInput.Throttle = FMath::Abs(Turn) > 60.f ? .45f : .75f;
		};
		// Where the ring lies, seen from the car's nose, how fast the car is and where the view looks
		const auto Says = [this](const TCHAR* What)
		{
			const ABuggyPawn* Car = Round->Car(); const FVector To = Round->Items()->Spot() - Car->GetActorLocation();
			UE_LOG(LogTemp, Display, TEXT("MENU: film second %.1f, %s: %.0f km/h, the view is at %.0f, the ring at %.0f and %.0f m away, %d surfers"), Film, What, Car->GetVelocity().Size() * .036, Car->View.Turned(),
				FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), float(To.Rotation().Yaw)), To.Size2D() / 100., Round->Crowd()->Alive());
			return Round->Items()->IsAiming();
		};
		const auto Behind = [this] { return ((Round->Items()->Spot() - Round->Car()->GetActorLocation()) | Round->Car()->GetActorForwardVector()) < 0.; };
		Stops = {
			{ TEXT("start"), 1.5f, [this, CamFar, CamHigh] { FDriveCamera::TestFar = CamFar; FDriveCamera::TestHigh = CamHigh; if (FParse::Param(FCommandLine::Get(), TEXT("ThrowAllSigns"))) FGameSettings::Get().Set("signs", 1, GetWorld()); FGameSettings::Get().Set("cam", 1, GetWorld()); FGameSettings::Get().Set("camspeed", 100, GetWorld()); const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("drives"), Waits, [this, Wave, Drive]
				{
					Round->bEndlessHealth = true; Round->SkipTo(Wave); Round->StartWave();
					const FRoad& R = Round->Map().Roads[0]; const FVector2f P = R.At(R.Length() * .8f), F = -R.Forward(R.Length() * .8f);
					Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
					Always = Drive;
				}, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("ahead_film"), 1.5f, [this] { Round->Items()->Fill(); FString Video, FFmpeg; if (FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Film = 0.; Since = 0.; Sign::FilmTime = 0; } }, nullptr, false },
			{ TEXT("ahead_aims"), 1.f, [Send] { Send(EKeys::LeftMouseButton, true); }, [Says] { return Says(TEXT("Grandpa ahead")); } },
			{ TEXT("ahead_flies"), 2.4f, [Send] { Send(EKeys::LeftMouseButton, false); }, nullptr },
			{ TEXT("ahead_shouts"), .7f, nullptr, nullptr },
			{ TEXT("ahead_told"), 2.f, nullptr, [Told] { Told(0); return true; } },
			{ TEXT("back_aims"), .6f, [Send] { Send(EKeys::RightMouseButton, true); }, [Says] { return Says(TEXT("the goats, before looking back")); } },
			{ TEXT("back_looks"), .8f, [Move] { Move(1450.f, 0.f); }, [Says, Behind] { const bool bAims = Says(TEXT("the goats, looking back")); return bAims && Behind(); } },
			// The car goes on driving and turning for more than a second, and the ring stays behind it.
			{ TEXT("back_holds"), 1.2f, [Move] { Move(60.f, -80.f); }, [Says, Behind] { const bool bAims = Says(TEXT("the goats, still looking back")); return bAims && Behind(); } },
			{ TEXT("back_flies"), 1.6f, [Send] { Send(EKeys::RightMouseButton, false); }, nullptr },
			{ TEXT("back_runs"), 2.f, [Move] { Move(0.f, 0.f); }, [Told] { Told(1); return true; } },
			{ TEXT("back_told"), 3.f, nullptr, [Told] { Told(1); return true; } },
			// And Grandpa to the back as well, a tap that lands right behind the car
			{ TEXT("tap"), .15f, [this, Send] { Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); Then([Send] { Send(EKeys::LeftMouseButton, false); }); }, nullptr, false },
			{ TEXT("tap_shouts"), 3.f, nullptr, [Told] { Told(0); return true; } } };
		return;
	}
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
		{ TEXT("start"), 1.5f, [this, CamFar, CamHigh] { FDriveCamera::TestFar = CamFar; FDriveCamera::TestHigh = CamHigh; if (FParse::Param(FCommandLine::Get(), TEXT("ThrowAllSigns"))) FGameSettings::Get().Set("signs", 1, GetWorld()); FGameSettings::Get().Set("cam", 1, GetWorld()); FGameSettings::Get().Set("camspeed", 100, GetWorld()); const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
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
