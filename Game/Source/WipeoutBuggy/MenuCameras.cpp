// -MenuTest=cameras, on its own because the list in MenuTest.cpp is as long as the compiler takes.
#include "MenuTest.h"

#include "BuggyPawn.h"
#include "Crowd.h"
#include "DriveCamera.h"
#include "GameSettings.h"
#include "InputKeyEventArgs.h"
#include "Items.h"
#include "MenuScreens.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"

void AMenuTest::FillCameras()
{
	// The other cameras for driving: their keys, the mouse, everything that has to keep the mouse for itself, and whether the crowd really is in the picture.
	const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
	const auto Move = [this](float Right, float Higher) { if (Player.IsValid()) { Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis, Right, 1)); Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY, IE_Axis, Higher, 1)); } };
	const auto Drive = [this](float Throttle, float Steer) { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Throttle; Car->AutoInput.Steer = Steer; };
	const auto Turned = [this] { return Round->Car()->View.Turned(); };
	const auto Pick = [this](int32 Which) { FGameSettings::Get().Set("cam", Which, GetWorld()); };
	// The car on the first road, looking so many degrees away from it, and forty people on it who come up from behind when that is 0.
	const auto Place = [this, Drive](float Degrees, float Metres)
	{
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		Drive(0.f, 0.f);
		Round->Crowd()->Clear();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0).RotateAngleAxis(Degrees, FVector::UpVector));
		for (int32 i = 0; i < 40; ++i) Round->Crowd()->Spawn("Surfer", 0, From - Metres - i / 5 * 1.6f, (i % 5 - 2) * 95.f, 1.f, 0.f);
	};
	const auto Seen = [this](const FVector2f& P, const TCHAR* What)
	{
		const ABuggyPawn* Car = Round->Car(); const FTransform Lens = Car->CameraPlace();
		const float Half = Car->CameraFov() * .5f, Off = FMath::FindDeltaAngleDegrees(float(Lens.Rotator().Yaw), float((FVector(P.X, P.Y, 0) - Lens.GetLocation()).Rotation().Yaw));
		UE_LOG(LogTemp, Display, TEXT("MENU: %s is %.0f degrees from the middle, the edge is at %.0f, turned %.0f, %d watched"), What, Off, Half, Car->View.Turned(), Car->View.Watched());
		return FMath::Abs(Off) < Half * .9f;
	};
	const auto CarSeen = [this, Seen] { const FVector C = Round->Car()->GetActorLocation(); return Seen(FVector2f(C.X, C.Y), TEXT("the car")); };
	const auto CrowdSeen = [this, Seen] { return Round->Car()->View.Watched() >= 10 && Seen(Round->Car()->View.WatchedAt(), TEXT("the crowd")); };
	const auto IsHome = [Turned] { return FMath::Abs(Turned()) < 1.f; };
	Stops = {
		{ TEXT("comes_with"), .1f, nullptr, [] { const FGameSettings& S = FGameSettings::Get(); return S.Num("cam") == 1 && S.Num("camback") == 15 && S.Num("camspeed") == 40 && S.Num("camstick") == 100 && S.Num("view") == 90; }, false },
		{ TEXT("start"), 1.5f, [this, Pick] { Pick(0); FGameSettings::Get().Set("camback", 15, GetWorld()); FGameSettings::Get().Set("camspeed", 100, GetWorld()); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("behind"), 1.f, [this, Place, Move] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Place(75.f, 14.f); Move(400.f, 0.f); }, [this, Turned] { return Turned() == 0.f && Round->Car()->View.Lifted() == 0.f && FMath::IsNearlyEqual(Round->Car()->View.Away(), 1.f + FDriveCamera::ThickFarther * Round->Car()->View.LiftedForCrowd(), .001f) && !Round->Car()->View.Watched(); } },
		// Free look
		{ TEXT("key_c"), .3f, [this, Send] { Send(EKeys::C, true); Send(EKeys::C, false); }, [] { return FGameSettings::Get().Num("cam") == 1; }, false },
		{ TEXT("look_side"), .6f, [Place, Move] { Place(75.f, 14.f); Move(-500.f, -100.f); }, [this, Turned, CarSeen] { return FMath::IsNearlyEqual(Turned(), -60.f, 6.f) && Round->Car()->View.Lifted() > 5.f && CarSeen(); } },
		{ TEXT("look_pad"), .5f, [this] { Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX, IE_Axis, 1.f, 1)); ChestTime = Round->Car()->View.Turned(); }, [this, Turned] { Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX, IE_Axis, 0.f, 1)); return Turned() > ChestTime + 20.f; }, false },
		{ TEXT("look_back"), 3.2f, nullptr, IsHome, false },
		// A mouse that was only bumped turns nothing, and a hand that takes the view on its way home gets it from where it is.
		{ TEXT("look_bumped"), .3f, [Move] { Move(15.f, 10.f); }, [this, Turned] { return Turned() == 0.f && Round->Car()->View.Lifted() == 0.f; }, false },
		{ TEXT("look_far"), 1.95f, [Move] { Move(1100.f, 0.f); }, [this, Turned] { ChestTime = Turned(); return ChestTime > 40.f && ChestTime < 128.f; }, false },
		{ TEXT("look_caught"), .15f, [Move] { Move(40.f, 0.f); }, [this, Turned] { UE_LOG(LogTemp, Display, TEXT("MENU: on its way home at %.0f, caught at %.0f"), ChestTime, Turned()); return Turned() > 15.f; }, false },
		{ TEXT("look_home"), 3.2f, nullptr, IsHome, false },
		{ TEXT("look_waits"), .9f, [this, Send, Move] { Move(300.f, 0.f); Then([this, Send] { Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); }); }, [this, Turned, Move] { ChestTime = Turned(); Move(500.f, 0.f); return Round->Items()->IsAiming() && ChestTime > 25.f; }, false },
		// The mouse keeps turning the view, the ring goes along, and the view doesn't swing back before the item is gone.
		{ TEXT("look_aims"), 1.9f, nullptr, [this, Turned]
		{
			const FVector To = Round->Items()->Spot() - Round->Car()->GetActorLocation();
			const float Now = Turned(), Ring = FMath::FindDeltaAngleDegrees(float(Round->Car()->GetActorRotation().Yaw), float(To.Rotation().Yaw));
			UE_LOG(LogTemp, Display, TEXT("MENU: aiming, the view went from %.0f to %.0f, the ring is at %.0f"), ChestTime, Now, Ring);
			return Now > ChestTime + 40.f && FMath::Abs(FMath::FindDeltaAngleDegrees(Now, Ring)) < 25.f;
		} },
		{ TEXT("look_aims_back"), .5f, [Move] { Move(700.f, 0.f); }, [this, Send] { const FVector To = Round->Items()->Spot() - Round->Car()->GetActorLocation(); const bool bBack = (To | Round->Car()->GetActorForwardVector()) < 0.; Send(EKeys::LeftMouseButton, false); return bBack; } },
		{ TEXT("look_aimed_home"), 5.f, nullptr, [this, Turned, IsHome] { UE_LOG(LogTemp, Display, TEXT("MENU: after the throw the view is at %.1f"), Turned()); return IsHome(); }, false },
		// The old way, from F1: the mouse moves the ring and the view waits.
		{ TEXT("look_old_way"), .9f, [this, Send, Move] { AItemThrower::bFreeLook = false; Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); }, [this, Turned, Move] { ChestTime = Turned(); Move(500.f, 0.f); return Round->Items()->IsAiming(); }, false },
		{ TEXT("look_waited"), .6f, nullptr, [this, Turned, Send] { const float Now = Turned(); Send(EKeys::LeftMouseButton, false); AItemThrower::bFreeLook = true; return FMath::Abs(FMath::FindDeltaAngleDegrees(Now, ChestTime)) < 2.f; }, false },
		{ TEXT("look_paused"), .6f, [this, Move] { Press(EKeys::Escape); Then([Move] { Move(700.f, 0.f); }); }, [this, Turned] { return Menu->Current() == EMenu::Pause && Turned() < 60.f; }, false },
		{ TEXT("look_goes_on"), 5.f, [this] { Press(EKeys::Escape); }, [this, IsHome] { return !Menu->IsOpen() && IsHome(); }, false },
		// Looking behind: at once with the key, the mouse wheel or the gamepad, over free look, with the crowd in the picture and the car behind the lens
		{ TEXT("behind_key"), .25f, [Place, Send, Move] { Place(0.f, 14.f); Move(-500.f, 0.f); Send(EKeys::X, true); }, [this] { const FVector C = Round->Car()->GetActorLocation(); const FTransform Lens = Round->Car()->CameraPlace(); return Round->Car()->View.IsBehind() && (Lens.GetUnitAxis(EAxis::X) | Round->Car()->GetActorForwardVector()) < -.9 && ((C - Lens.GetLocation()) | Lens.GetUnitAxis(EAxis::X)) < 0.; } },
		{ TEXT("behind_throws"), .5f, [this, Send] { Round->Items()->Fill(); Send(EKeys::LeftMouseButton, true); }, [this] { const FVector C = Round->Car()->GetActorLocation(); return Round->Items()->IsAiming() && ((Round->Items()->Spot() - C) | Round->Car()->GetActorForwardVector()) < 0.; } },
		{ TEXT("behind_let_go"), .1f, [Send] { Send(EKeys::LeftMouseButton, false); Send(EKeys::X, false); }, [this, Turned] { return Turned() == 0.f && (Round->Car()->CameraPlace().GetUnitAxis(EAxis::X) | Round->Car()->GetActorForwardVector()) > .8; } },
		{ TEXT("behind_wheel"), .15f, [Send] { Send(EKeys::MiddleMouseButton, true); }, [this] { return Round->Car()->View.IsBehind(); }, false },
		{ TEXT("behind_pad"), .15f, [Send] { Send(EKeys::MiddleMouseButton, false); Send(EKeys::Gamepad_FaceButton_Left, true); }, [this] { return Round->Car()->View.IsBehind(); }, false },
		{ TEXT("behind_over"), .15f, [Send] { Send(EKeys::Gamepad_FaceButton_Left, false); }, [this] { return !Round->Car()->View.IsBehind(); }, false },
		// The crowd camera, first for as long as its key is down
		{ TEXT("hold_v"), 2.2f, [Place, Pick, Send] { Pick(0); Place(90.f, 14.f); Send(EKeys::V, true); }, [Turned, CarSeen, CrowdSeen] { return FMath::Abs(Turned()) > 15.f && CarSeen() && CrowdSeen(); } },
		{ TEXT("let_go"), 2.5f, [Send] { Send(EKeys::V, false); }, [this, Turned] { return Turned() == 0.f && FMath::IsNearlyEqual(Round->Car()->View.Away(), 1.f + FDriveCamera::ThickFarther * Round->Car()->View.LiftedForCrowd(), .001f); }, false },
		{ TEXT("crowd_side"), 2.5f, [Place, Pick] { Pick(2); Place(-90.f, 18.f); }, [CarSeen, CrowdSeen] { return CarSeen() && CrowdSeen(); } },
		{ TEXT("crowd_behind"), 2.5f, [Place] { Place(0.f, 16.f); }, [Turned, CarSeen, CrowdSeen] { const bool bCar = CarSeen(), bCrowd = CrowdSeen(); return FMath::Abs(Turned()) > 10.f && bCar && bCrowd; } }, // how far it has to turn for both depends on how far back the camera is
		{ TEXT("crowd_drive"), 1.8f, [Drive] { Drive(1.f, 0.f); }, [CarSeen, CrowdSeen] { return CarSeen() && CrowdSeen(); } },
		{ TEXT("crowd_gone"), 4.f, [this, Drive] { Drive(0.f, 0.f); Round->Crowd()->Clear(); }, [this, IsHome] { return !Round->Car()->View.Watched() && IsHome(); }, false },
		{ TEXT("over"), .3f, [Pick] { Pick(0); }, nullptr, false } };
}
