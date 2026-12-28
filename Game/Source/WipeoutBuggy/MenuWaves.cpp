// -MenuTest=wavesigns: what the screen says while the car drives through the end of a wave and the start of the next one.
// It plays the full 30 waves, also on an empty save, and every stop needs the round to be running. In the new way half of the stops after a wave need a plate in the picture.
//   -WaveNotes=old shows the signs of version 13, for comparing. -WaveFrom=6 is the wave that ends. -WaveStep=1.5 seconds between two pictures.
// Every message has to stay in the corner: left of a third of the screen, and above its middle.
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FirstHour.h"
#include "InputKeyEventArgs.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"

void AMenuTest::FillWaveSigns()
{
	FString How;
	int32 From = 6;
	float Every = 1.5f;
	FParse::Value(FCommandLine::Get(), TEXT("WaveNotes="), How);
	FParse::Value(FCommandLine::Get(), TEXT("WaveFrom="), From);
	FParse::Value(FCommandLine::Get(), TEXT("WaveStep="), Every);
	const bool bOld = How == TEXT("old");
	// Along the first road towards the tank and round again, as somebody who fetches XP would drive.
	const auto Follow = [this]
	{
		ABuggyPawn* Car = Round->Car();
		if (!Car) return;
		const FRoad& R = Round->Map().Roads[0];
		const FVector2f Here(Car->GetActorLocation().X, Car->GetActorLocation().Y);
		float Along = 0.f, Closest = 1e9f;
		for (float A = 0.f; A < R.Length(); A += 4.f) if (const float D = FVector2f::Distance(R.At(A), Here); D < Closest) { Closest = D; Along = A; }
		if (Along > R.Length() * .8f)
		{
			const float A = R.Length() * .35f; const FVector2f P = R.At(A), F = R.Forward(A);
			Car->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 60.f), FVector(F.X, F.Y, 0), 12.f);
			return;
		}
		const FVector2f To = R.At(FMath::Min(Along + 16.f, R.Length())) - Here;
		const float Turn = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		Car->AutoInput.Throttle = .6f; Car->AutoInput.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f);
	};
	const auto Runs = [this] { return !Round->IsOver() && Round->WaveCount() >= 30 && !Menu->IsOpen(); };
	const auto InCorner = [this, bOld, Runs] { return Runs() && (bOld || Player->Screens()->NoteLowest() <= Player->Screens()->SheetHigh() * .5f); };
	const TSharedRef<int32> Seen = MakeShared<int32>(0);
	Stops = {
		{ TEXT("start"), 1.5f, [this, bOld] { SRoundScreens::bCorner = !bOld; FFirstHour::AskedOn = 0; const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, Runs },
		{ TEXT("first_drive"), 3.f, [this, Follow] { Always = Follow; }, InCorner },
		{ TEXT("wave"), 8.f, [this, From] { Round->bEndlessHealth = true; Round->SkipTo(From); Round->StartWave(); }, [this, From, Runs] { return Runs() && Round->Wave() == From; }, false },
		{ TEXT("ends"), .2f, [this] { Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); }, nullptr, false } };
	for (int32 i = 1; i * Every <= 24.f; ++i) Stops.Add({ FString::Printf(TEXT("after_%04.1f"), i * Every), Every, nullptr, [this, InCorner, Seen] { *Seen += Player->Screens()->NoteLowest() > 0.f; return InCorner(); } });
	Stops.Add({ TEXT("plates_seen"), .1f, nullptr, [bOld, Seen, Every] { return bOld || *Seen * Every >= 12.f; }, false });
	Stops.Append(TArray<FStop>{
		{ TEXT("next"), .1f, [this, From] { if (Round->Wave() == From) Round->StartWave(); }, [this, From, Runs] { return Runs() && Round->Wave() > From; }, false },
		{ TEXT("next_1"), 1.f, nullptr, InCorner }, { TEXT("next_4"), 3.f, nullptr, InCorner }, { TEXT("next_8"), 4.f, nullptr, InCorner } });
	if (bOld) return;
	// Each kind of message once, also those this round doesn't bring, and then where the whole story is.
	for (int32 i = 0; i < 10; ++i) Stops.Add({ FString::Printf(TEXT("kind_%02d"), i), .8f, [] { SRoundScreens::ShowNextNote(); }, [this, InCorner] { return Player->Screens()->NoteLowest() > 0.f && InCorner(); } });
	if (From >= 29) return; // after the last wave the round is won, and the winner's screen is no part of this
	const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
	Stops.Append(TArray<FStop>{
		{ TEXT("over_again"), 5.5f, [this] { Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); }, nullptr, false },
		{ TEXT("tab"), .8f, [Send] { Send(EKeys::Tab, true); }, Runs },
		{ TEXT("build"), .9f, [this, Send] { Send(EKeys::Tab, false); Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } },
		{ TEXT("pause"), .9f, [this] { Round->SetBuilding(false); Menu->PauseGame(); }, [this] { return Menu->Current() == EMenu::Pause; } } });
}
