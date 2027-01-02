// Fingers that play by themselves: -faketouches -FingerPlay=<file>. A mouse is only one finger, and two thumbs have to be tried together.
// One order per line, places as shares of the picture: "wait 3", "down 0 .2 .7", "move 0 .3 .7 .5" (in half a second), "up 0", "tap .5 .5", "shot name", "log name" (only the numbers), "set straight .3", "set hints 0", "shove 8 0" (m/s to the right and up), "film name 6" (seconds), "lose 0" (the end of a touch gets lost), "chest" (opens one), "stand 185 125 90" (metres and degrees), "lost 20" (somebody loses one 20 m after the closest landing), "away" (another app comes in front), "quit".
// Pictures go to Saved/Fingers.
#include "CoreMinimal.h"
#if !UE_BUILD_SHIPPING
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "LootField.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TouchControls.h"
#include "Engine/GameInstance.h"
#include "TunePanel.h"
#include "UnrealClient.h"

struct FFingerPlay
{
	TArray<FString> Lines;
	int32 At = 0, Finger = 0;
	float Wait = 0.f, Took = 0.f, Long = 0.f;
	FVector2D From = FVector2D::ZeroVector, To = FVector2D::ZeroVector;
	TMap<int32, FVector2D> Down;
	bool bMoves = false, bTapped = false;
	FString Film; int32 Frame = 0, Frames = 0;

	void Touch(int32 Index, ETouchType::Type Type, const FVector2D& Share)
	{
		UGameViewportClient* V = GEngine->GameViewport;
		const FVector2D Size(V->Viewport->GetSizeXY());
		// A real finger meets the F1 menu before the game does.
		bool bTaken = false;
		if (UTunePanel* F1 = V->GetWorld() && V->GetWorld()->GetGameInstance() ? V->GetWorld()->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr) F1->PretendFinger(Type, Index, Share, bTaken);
		if (!bTaken) V->InputTouch(V->Viewport, FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), (ETouchIndex::Type)Index), Type, Share * Size, 1.f, FPlatformTime::Cycles64());
		if (Type == ETouchType::Ended) Down.Remove(Index); else Down.Add(Index, Share);
	}
	bool Tick(float Dt)
	{
		if (!GEngine || !GEngine->GameViewport || !GEngine->GameViewport->Viewport || !GEngine->GameViewport->GetWorld()) return true;
		if (bTapped) { bTapped = false; Touch(0, ETouchType::Ended, To); }
		if (bMoves)
		{
			Took += Dt;
			Touch(Finger, ETouchType::Moved, FMath::Lerp(From, To, FMath::Clamp(Took / FMath::Max(Long, .01f), 0.f, 1.f)));
			bMoves = Took < Long;
			return true;
		}
		if (Frame < Frames)
		{
			// One picture for every frame. Run it with -benchmark -UseFixedTimeStep -FPS=30.
			FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Fingers") / Film / FString::Printf(TEXT("%04d.png"), Frame++), true, false);
			return true;
		}
		if ((Wait -= Dt) > 0.f) return true;
		if (!Lines.IsValidIndex(At)) return false;
		TArray<FString> W;
		Lines[At++].ParseIntoArrayWS(W);
		const auto Num = [&W](int32 i) { return W.IsValidIndex(i) ? FCString::Atod(*W[i]) : 0.; };
		if (W.IsEmpty()) return true;
		if (W[0] == TEXT("wait")) Wait = Num(1);
		else if (W[0] == TEXT("down")) Touch(int32(Num(1)), ETouchType::Began, { Num(2), Num(3) });
		else if (W[0] == TEXT("up")) Touch(int32(Num(1)), ETouchType::Ended, Down.FindRef(int32(Num(1))));
		else if (W[0] == TEXT("tap")) { To = { Num(1), Num(2) }; Touch(0, ETouchType::Began, To); bTapped = true; Wait = .1f; }
		else if (W[0] == TEXT("move")) { Finger = int32(Num(1)); From = Down.FindRef(Finger); To = { Num(2), Num(3) }; Long = Num(4); Took = 0.f; bMoves = true; }
		else if (W[0] == TEXT("shove"))
		{
			// So many metres a second to the right, as if something had hit it.
			const APlayerController* PC = GEngine->GameViewport->GetWorld()->GetFirstPlayerController();
			if (ABuggyPawn* Car = PC ? Cast<ABuggyPawn>(PC->GetPawn()) : nullptr) Car->Knock(Car->GetActorRightVector().GetSafeNormal2D() * Num(1) * 100. + FVector(0., 0., Num(2) * 100.));
		}
		else if (W[0] == TEXT("film") && W.Num() > 2) { Film = W[1]; Frames = FMath::RoundToInt(Num(2) * 30.); Frame = 0; }
		else if (W[0] == TEXT("set") && W.Num() > 2)
		{
			// To compare how it feels to drive within one run.
			using T = STouchControls;
			float* const Is = W[1] == TEXT("straight") ? &T::Straightens : W[1] == TEXT("curve") ? &T::SteerCurve : W[1] == TEXT("calm") ? &T::CalmFast : W[1] == TEXT("dead") ? &T::Dead : W[1] == TEXT("ahead") ? &T::AheadSeconds : nullptr;
			if (Is) *Is = Num(2);
			else if (W[1] == TEXT("hints")) T::TellAgain(Num(2) != 0.);
		}
		else if ((W[0] == TEXT("shot") || W[0] == TEXT("log")) && W.Num() > 1)
		{
			const bool bPicture = W[0] == TEXT("shot");
			if (bPicture) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Fingers") / W[1] + TEXT(".png"), true, false);
			const APlayerController* PC = GEngine->GameViewport->GetWorld()->GetFirstPlayerController();
			if (const ABuggyPawn* Car = PC ? Cast<ABuggyPawn>(PC->GetPawn()) : nullptr)
			{
				const FBuggyInput In = Car->GetInput();
				FVector2D Is(0, 0); int32 X = 1, Y = 1;
				PC->GetViewportSize(X, Y);
				PC->ProjectWorldLocationToScreen(Car->GetActorLocation(), Is);
				Is.X /= FMath::Max(X, 1);
				Is.Y /= FMath::Max(Y, 1);
				UE_LOG(LogTemp, Display, TEXT("FINGERS: %s: %.1f m/s, gas %.2f, steer %.2f, boost %d, drift %d, view %.0f, turns %.0f deg/s, slides %.0f deg, %d wheels, car at %.2f %.2f, air %.2f, flips %.2f, time for one %.2f, up %.2f"), *W[1], Car->GetState().Velocity.Size() / 100., In.Throttle, In.Steer, In.bBoost, In.bDrift, Car->View.Turned(), FMath::RadiansToDegrees(Car->GetState().AngularVelocity.Z), Car->GetState().SlipAngle, Car->GetState().GroundedWheels, Is.X, Is.Y, Car->GetState().AirTime, Car->GetState().AirFlips, Car->FlipTimeLeft(), Car->GetActorUpVector().Z);
			}
			Wait = bPicture ? .4f : 0.f;
		}
		else if (W[0] == TEXT("stand"))
		{
			// The car stands here, in metres, and looks this way, in degrees.
			const APlayerController* PC = GEngine->GameViewport->GetWorld()->GetFirstPlayerController();
			if (ABuggyPawn* Car = PC ? Cast<ABuggyPawn>(PC->GetPawn()) : nullptr) if (const ARoundController* C = Cast<ARoundController>(PC); C && C->GetRound())
			{
				const FVector2f P(Num(1) * 100., Num(2) * 100.);
				Car->PlaceAt(FVector(P.X, P.Y, C->GetRound()->Crowd()->Grid.HeightAt(P) + 90.), FRotator(0., Num(3), 0.).Vector(), 0.f);
			}
		}
		else if (W[0] == TEXT("lost"))
		{
			// Somebody is beaten so many metres after the landing closest to the car, and loses a chest.
			if (ARoundController* C = Cast<ARoundController>(GEngine->GameViewport->GetWorld()->GetFirstPlayerController())) if (ARoundGame* R = C->GetRound(); R && R->Car())
			{
				const FVector2f Here(R->Car()->GetActorLocation().X, R->Car()->GetActorLocation().Y);
				const FRoad* Near = nullptr;
				for (const FRoad& Road : R->Map().Roads) if (Road.Points.Num() && (!Near || FVector2f::Distance(Road.Points[0], Here) < FVector2f::Distance(Near->Points[0], Here))) Near = &Road;
				if (Near) { const FVector2f P = Near->Points[FMath::Clamp(int32(Num(1)), 0, Near->Points.Num() - 1)]; R->Loot()->Drop(FVector(P.X, P.Y, R->Arms()->Floor(P, R->Crowd()->Grid.HeightAt(P) + 200.f, true)), false); }
			}
		}
		else if (W[0] == TEXT("chest"))
		{
			if (ARoundController* C = Cast<ARoundController>(GEngine->GameViewport->GetWorld()->GetFirstPlayerController())) if (C->GetRound()) C->GetRound()->Loot()->Open();
		}
		else if (W[0] == TEXT("lose")) Down.Remove(int32(Num(1))); // its end never arrives
		else if (W[0] == TEXT("away"))
		{
			if (ARoundController* C = Cast<ARoundController>(GEngine->GameViewport->GetWorld()->GetFirstPlayerController())) C->PauseForWindow(TEXT("went away in a trial"));
		}
		else if (W[0] == TEXT("defend") || W[0] == TEXT("king") || W[0] == TEXT("beat"))
		{
			// A round on this map from the menu, the last wave with the king at this share of his health, and the last hit for him and everybody else.
			UWorld* World = GEngine->GameViewport->GetWorld();
			ARoundController* C = Cast<ARoundController>(World->GetFirstPlayerController());
			ARoundGame* R = C ? C->GetRound() : nullptr;
			ADamFinale* F = ADamFinale::Get(World);
			if (R && W[0] == TEXT("defend") && C->Menu())
			{
				SMenuScreens& M = *C->Menu();
				M.Me().Unlock("Map", R->MapName());
				M.Pick.Map = R->MapName(); M.Pick.Difficulty = "Easy";
				M.StartRound();
			}
			else if (R && F && W[0] == TEXT("king")) { R->bEndlessHealth = true; F->TryKing(Num(1)); }
			else if (R && W[0] == TEXT("beat")) { R->SkipQueue(); for (FSurfer& S : R->Crowd()->Surfers) R->Crowd()->Hurt(S, S.MaxHealth * 100.f, { INDEX_NONE, "SquirtGun" }); }
			UE_LOG(LogTemp, Display, TEXT("FINGERS: %s: %s"), *W[0], F ? *F->Where() : TEXT("no finale here"));
		}
		else if (W[0] == TEXT("finale")) { const ADamFinale* F = ADamFinale::Get(GEngine->GameViewport->GetWorld()); UE_LOG(LogTemp, Display, TEXT("FINGERS: %s, choice %d, passengers and rings %d points"), F ? *F->Where() : TEXT("-"), F ? F->Choice() : 0, F ? F->PointsForRide() : 0); }
		else if (W[0] == TEXT("quit")) FPlatformMisc::RequestExit(false);
		return true;
	}
};

namespace
{
	FDelayedAutoRegisterHelper StartFingerPlay(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		FString File;
		if (!FParse::Value(FCommandLine::Get(), TEXT("FingerPlay="), File)) return;
		const TSharedRef<FFingerPlay> Play = MakeShared<FFingerPlay>();
		FFileHelper::LoadFileToStringArray(Play->Lines, *File);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Play](float Dt) { return Play->Tick(Dt); }));
	});
}
#endif
