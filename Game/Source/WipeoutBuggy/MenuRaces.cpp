// The way to a race: from the gate on a map, and from the page for the car to the start line. The race club's own page is in MenuRaceClub.cpp.
#include "MenuScreens.h"
#include "MenuTogether.h"
#include "EndlessScreen.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceFeel.h"
#include "RaceDirector.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"

using namespace Sign;

namespace
{
	const TArray<FRaceTrackRow>& Courses() { return FRaceData::Get().Tracks; }
	const FRaceTrackRow* CourseOf(FName Race) { return Courses().FindByPredicate([Race](const FRaceTrackRow& T) { return T.Name == Race; }); }
}

bool SMenuScreens::IsRaceThere(FName Race)
{
	static TMap<FName, bool> Known;
	if (const bool* Had = Known.Find(Race)) return *Had;
	const FRaceTrackRow* T = CourseOf(Race);
	return Known.Add(Race, T && FPackageName::DoesPackageExist(T->Level()));
}

FName SMenuScreens::RaceTo(FName Map)
{
	const FRaceTrackRow* T = Courses().FindByPredicate([Map](const FRaceTrackRow& X) { return X.OpensMap == Map; });
	return T ? T->Name : NAME_None;
}

/** One piece of advice for every course. */
const TCHAR* SMenuScreens::RaceTip(FName Course)
{
	if (Course == "PipeDream") return TEXT("Steer around the toll booth. It stops your car.");
	if (Course == "DownTheDrain") return TEXT("The flood pushes you. Aim for the moving finish.");
	if (Course == "AbandonShip") return TEXT("Steer uphill when the deck tips.");
	if (Course == "ShortCut") return TEXT("Flatten the corn to open shortcuts.");
	if (Course == "FinalBoardingCall") return TEXT("Boost to the plane before the door shuts.");
	if (Course == "BlackRun") return TEXT("Gravity fades. Line up before each jump.");
	return Fingers::Used() ? TEXT("Press boost just before GO for a fast start.") : TEXT("Hit the gas just before GO for boost."); // with fingers the car gives gas by itself
}

// ---------------------------------------------------------------- and off it goes

/** Any course, the usual way, and then the page for the car. */
void SMenuScreens::PickRace(FName Race)
{
	FRaceStart S;
	S.For = ERaceFor::Free; S.Name = S.Setup.Course = Race;
	if (!CourseOf(Race) || !IsRaceThere(Race) || !FRaceClub::IsCourseOpen(Me(), Race)) { Open(EMenu::Races); return; }
	Keep();
	ClubRace = S; Racing = Race;
	Sound(TEXT("ui_click"), 3);
	Open(EMenu::Ride);
}

// ---------------------------------------------------------------- through the gate

FName SMenuScreens::RaceAtGate(FName Map)
{
	for (const FRaceTrackRow& T : Courses()) if (UProfile::MapBefore(T.OpensMap) == Map) return T.Name;
	return RaceTo(Map);
}

bool SMenuScreens::KeepsRound() const { return CanWait() && FRoundSave::CanKeep(*Round) && !FRoundSave::Get().HasGuest(); }

SMenuScreens::FRaceOffer SMenuScreens::OfferRace() const
{
	FRaceOffer O;
	if (!Round) return O;
	const FName Race = RaceAtGate(Round->MapName());
	const FRaceTrackRow* T = CourseOf(Race);
	O.bOpen = T && IsRaceThere(Race) && FRaceClub::IsCourseOpen(Me(), Race);
	if (!O.bOpen) { O.Title = T ? T->Title + TEXT(" isn't open yet") : FString(TEXT("No race here yet")); O.Line = TEXT("Win here, and the road opens."); return O; }
	O.Title = TEXT("Race: ") + T->Title;
	O.Line = KeepsRound() ? TEXT("Your round is saved first. Go on with it under Continue.") : TEXT("This round ends.");
	return O;
}

FKey SMenuScreens::RaceKey(bool bPad)
{
	if (const FKey Assigned = FGameSettings::Get().KeyOf(EAct::Gate,bPad); Assigned.IsValid()) return Assigned;
	// D-pad left and Tab show all the signs. Keep those and the endless swap button free.
	static const TArray<FKey> Pad = { EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Up,
		EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_LeftThumbstick, EKeys::Gamepad_RightThumbstick, EKeys::Gamepad_FaceButton_Top };
	static const TArray<FKey> Keys = { EKeys::G, EKeys::J, EKeys::K, EKeys::F, EKeys::Q, EKeys::E, EKeys::B, EKeys::R };
	const FKey SwapKey = SEndlessScreen::OpenKey(bPad);
	for (const FKey& K : (bPad ? Pad : Keys)) if (K != SwapKey && FGameSettings::Get().Holder(K, bPad) == EAct::Count) return K;
	// A gamepad has no button left as the game comes. At the sign nobody needs to look behind, so the button for that, X, takes the race there.
	if (const FKey Behind = FGameSettings::Get().KeyOf(EAct::Behind, true); bPad && Behind != SwapKey) return Behind;
	return FKey();
}

void SMenuScreens::TakeRace()
{
	const FRaceOffer O = OfferRace();
	if (IsOpen() || !O.bOpen) return;
	const FName Race = RaceAtGate(Round->MapName());
	if (KeepsRound())
	{
		SaveAndLeave(Race);
		return;
	}
	bWasBuilding = false;
	Open(EMenu::Pause); // the round stands still behind the question
	FAsk Q;
	Q.Title = O.Title + TEXT("?");
	Q.Lose = TEXT("This round: your towers and your XP.");
	Q.Keep = Round->IsEndless() ? TEXT("Your win, and the garage points for your extra waves.") : TEXT("Garage points for the waves you cleared.");
	Q.Yes = TEXT("Go racing"); Q.No = TEXT("Keep driving");
	Q.OnYes = [this, Race] { LeaveRound(); Open(EMenu::Title); PickRace(Race); };
	Q.OnNo = [this] { Resume(); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::GoRace()
{
	if (FRaceNet::Get().GetState() == FRaceNet::EState::Lobby) { OpenTogether(); return; } // only picked a car for it
	const FRaceTrackRow* T = CourseOf(Racing);
	if (!T || !Owner.IsValid() || bGoing) return;
	Keep();
	Sound(TEXT("ui_click"), 3);
	FRaceClub::Next = ClubRace;
	bGoing = true; // the page stays until the race is there, and takes no more keys
	UGameplayStatics::OpenLevel(Owner.Get(), FName(*(ClubRace ? ClubRace->Setup.Level() : T->Level())));
}
