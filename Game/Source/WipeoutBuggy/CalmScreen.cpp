#include "CalmScreen.h"
#include "Fingers.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "SpeedSwitches.h"

bool FCalmScreen::IsOn()
{
	if (FSpeedLab::bForceAllSigns) return false;
	if (Fingers::Used()) return true; // a phone has no room for all of them
	// For pictures of a robot's round, which has no settings of its own
	static const bool bAll = FParse::Param(FCommandLine::Get(), TEXT("AllSigns"));
	return FGameSettings::Live.bFewSigns && !bAll;
}

void FCalmScreen::ShowAll(float Seconds) { AllUntil = FApp::GetCurrentTime() + Seconds; }

void FCalmScreen::Watch(EPiece Piece, uint32 Value)
{
	if (bKnown[Piece] && Seen[Piece] != Value) Want(Piece, true);
	bKnown[Piece] = true;
	Seen[Piece] = Value;
}

void FCalmScreen::Step(const APlayerController* Who, float Dt, bool bDriving)
{
	// For pictures: as if Tab was held
	static const bool bAsTab = FParse::Param(FCommandLine::Get(), TEXT("PeekSigns"));
	if (bDriving) Clock += Dt;
	bPeek = bAsTab || FApp::GetCurrentTime() < AllUntil;
	if (bDriving && Who) for (int32 D = 0; D < FGameSettings::Devices; ++D)
		if (const FKey K = FGameSettings::Get().KeyOf(EAct::Signs,D); K.IsValid() && Who->IsInputKeyDown(K)) bPeek = true;
	for (int32 i = 0; i < Count; ++i)
	{
		const bool bShow = bPeek || When[i] == Always || (When[i] == WhenItMatters && Clock < Until[i]);
		// In quickly, out slowly, so nothing blinks.
		Alpha[i] = FMath::FInterpConstantTo(Alpha[i], bShow ? 1.f : 0.f, Dt, bShow ? 7.f : 2.5f);
	}
}

Sign::FKeyName FCalmScreen::Key()
{
	return FGameSettings::Get().Hint(EAct::Signs);
}

void FCalmScreen::Reset()
{
	for (int32 i = 0; i < Count; ++i) { Until[i] = 0.; Seen[i] = 0; bKnown[i] = false; }
	Clock = 0.;
}
