#include "CalmScreen.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "SpeedSwitches.h"

namespace CalmKeys
{
	/** Free unless the player gave it to something else. */
	static bool IsFree(const FKey& K, bool bPad) { return FGameSettings::Get().Holder(K, bPad) == EAct::Count; }
}

bool FCalmScreen::IsOn()
{
	if (FSpeedLab::bForceAllSigns) return false;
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
	bPeek = bAsTab || FApp::GetCurrentTime() < AllUntil || (bDriving && Who && ((CalmKeys::IsFree(EKeys::Tab, false) && Who->IsInputKeyDown(EKeys::Tab)) || (CalmKeys::IsFree(EKeys::Gamepad_DPad_Left, true) && Who->IsInputKeyDown(EKeys::Gamepad_DPad_Left))));
	for (int32 i = 0; i < Count; ++i)
	{
		const bool bShow = bPeek || When[i] == Always || (When[i] == WhenItMatters && Clock < Until[i]);
		// In quickly, out slowly, so nothing blinks.
		Alpha[i] = FMath::FInterpConstantTo(Alpha[i], bShow ? 1.f : 0.f, Dt, bShow ? 7.f : 2.5f);
	}
}

Sign::FKeyName FCalmScreen::Key()
{
	return { CalmKeys::IsFree(EKeys::Tab, false) ? TEXT("Tab") : TEXT(""), CalmKeys::IsFree(EKeys::Gamepad_DPad_Left, true) ? TEXT("D-pad left") : TEXT("") };
}

void FCalmScreen::Reset()
{
	for (int32 i = 0; i < Count; ++i) { Until[i] = 0.; Seen[i] = 0; bKnown[i] = false; }
	Clock = 0.;
}
