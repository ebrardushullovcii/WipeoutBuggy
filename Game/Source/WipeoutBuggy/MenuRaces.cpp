// The races on the map page: a row of their own below the maps, and the way from a card to the start line. See MenuScreens.h.
#include "MenuScreens.h"
#include "EndlessScreen.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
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
	/** race-saltrush and so on, from Game/Tools/build_round.py. Salt Rush can also show the picture from the end of a round. Nothing means the card stays plain. */
	FString PictureOf(FName Race)
	{
		const FString Own = TEXT("race-") + Race.ToString().ToLower();
		return HasPicture(Own) ? Own : Race == "SaltRush" ? FString(TEXT("race-start")) : FString();
	}
	FString TimeText(float T) { T = FMath::RoundToFloat(T * 10.f) / 10.f; return FString::Printf(TEXT("%d:%04.1f"), (int32)T / 60, FMath::Fmod(T, 60.f)); }
	/** Shrinks until it fits. */
	void Tight(const FPainter& P, const FString& S, FVector2f At, float Room, float Px, const FLinearColor& C, EAlign Align)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(EFont::Sign, Px)).X, 1.f));
		P.Text(S, At + FVector2f(0, Px * (1.f - K) * .7f), EFont::Sign, Px * K, C, Align);
	}
}

FName SMenuScreens::RaceSpot(FName Race) { return FName(TEXT("Race_") + Race.ToString()); }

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

FName SMenuScreens::NextRace(const UProfile& Who, FName Map)
{
	for (const FRaceTrackRow& T : Courses()) if (!Map.IsNone() && UProfile::RaceFrom(T.OpensMap) == Map && IsRaceThere(T.Name) && Who.CanRace(T.OpensMap)) return T.Name;
	return NAME_None;
}

/** Every race stands below the map it starts from. One without such a map gets a place of its own at the end. */
TArray<FName> SMenuScreens::RacesUnder(const TArray<FName>& Maps)
{
	TArray<FName> Out;
	Out.SetNum(Maps.Num());
	for (const FRaceTrackRow& T : Courses())
	{
		// Before its level is there, a race only shows when the map behind it does, so nobody wonders how to get there.
		if (!IsRaceThere(T.Name) && !Maps.Contains(T.OpensMap)) continue;
		const int32 Column = Maps.Find(UProfile::RaceFrom(T.OpensMap));
		if (Column != INDEX_NONE && Out[Column].IsNone()) Out[Column] = T.Name; else Out.Add(T.Name);
	}
	return Out;
}

// ---------------------------------------------------------------- on the map page

void SMenuScreens::RaceBackdrop(FPainter& P) const
{
	const FString Shot = PictureOf(ShownRace);
	Backdrop(P, Shot.IsEmpty() ? TEXT("race-map") : *Shot, Shot.IsEmpty(), Shot.IsEmpty() ? .3f : 0.f);
}

void SMenuScreens::RaceCard(FPainter& P, FName Race, FVector2f At, float Turn)
{
	const FRaceTrackRow* T = CourseOf(Race);
	if (!T) return;
	const bool bHere = ShownRace == Race, bLocked = !IsRaceThere(Race) || !Me().CanRace(T->OpensMap);
	const FVector2f Size(240, 206);
	const FName Id = RaceSpot(Race);
	const FPainter Q = P.Group(At, Size, 1, bHere ? 0.f : Turn);
	if (On(Id)) Q.FocusRing({ 0, 0 }, Size);
	Q.Plate(EPlate::Red, { 0, 0 }, Size);
	Q.Outlined({ 12, 12 }, { 216, 134 }, Teal, 9, 3);
	if (const FString Shot = PictureOf(Race); !Shot.IsEmpty()) Q.Image(Shot, { 12, 12 }, { 216, 134 }, bLocked ? FLinearColor(.35f, .37f, .42f) : FLinearColor::White);
	// The start line, so nobody takes it for a map.
	for (int32 i = 0; i < 36; ++i) Q.Fill({ 12.f + i % 18 * 12.f, 124.f + i / 18 * 12.f }, { 12, 12 }, (i % 18 + i / 18) % 2 ? Ink : Cream);
	if (bLocked) Lock(Q, { 120, 68 }, 62);
	Tight(Q, T->Title, { 120, 158 }, CardWords, 24, Cream, EAlign::Center);
	P.Layer = Q.Layer;
	Add(Id, At, Size, [this, Race] { PickRace(Race); }, false, .78f);
}

// The result shortcut skips the picker. Give both routes the same advice.
const TCHAR* SMenuScreens::RaceTip(FName Destination)
{
	if (Destination == "Dam") return TEXT("Steer around the toll booth. It stops your car.");
	if (Destination == "Ship") return TEXT("The flood pushes you. Aim for the moving finish.");
	if (Destination == "Corn") return TEXT("Steer uphill when the deck tips.");
	if (Destination == "Airport") return TEXT("Flatten the corn to open shortcuts.");
	if (Destination == "Ski") return TEXT("Boost to the plane before the door shuts.");
	if (Destination == "Moon") return TEXT("Gravity fades. Line up before each jump.");
	return Fingers::Used() ? TEXT("Press boost just before GO for a fast start.") : TEXT("Hit the gas just before GO for boost."); // with fingers the car gives gas by itself
}

FString SMenuScreens::WhyClosed(FName Race) const
{
	const FRaceTrackRow* T = CourseOf(Race);
	if (!T || !IsRaceThere(Race)) return TEXT("This race is coming soon.");
	if (Me().CanRace(T->OpensMap)) return FString();
	const FName Start = UProfile::RaceFrom(T->OpensMap);
	if (!Me().Owns("Map", Start)) return FString::Printf(TEXT("Open %s first, then win there."), *MapInWords(Start));
	return UProfile::StarsForRace() == 1 ? FString::Printf(TEXT("Win on %s to open it."), *MapInWords(Start)) : FString::Printf(TEXT("Get %d stars on %s to open this race."), UProfile::StarsForRace(), *MapInWords(Start));
}

void SMenuScreens::RaceInfo(FPainter& P)
{
	const FKeyName KeyOn = FKeyName{ FGameSettings::Get().Hint(EAct::Accept).Key, TEXT("Menu") };
	const FRaceTrackRow* T = CourseOf(ShownRace);
	if (!T) return;
	const FName To = T->OpensMap, Start = UProfile::RaceFrom(To);
	const bool bThere = IsRaceThere(ShownRace), bOpen = bThere && Me().CanRace(To);
	FString Words = Start.IsNone() ? FString(TEXT("A race")) : TEXT("The race from ") + MapInWords(Start);
	if (!To.IsNone()) Words += TEXT(" to ") + MapInWords(To);
	Words += TEXT(".");
	if (bOpen && !To.IsNone() && !Me().Owns("Map", To)) Words += TEXT(" Win it to open that map.");
	if (bOpen) Words += FString(TEXT(" ")) + RaceTip(To);
	const FString Closed = WhyClosed(ShownRace);

	const float WordsHigh = P.Faded(0.f).Wrapped(Words, { 0, 0 }, 492, EFont::Bold, 29, Cream, 1.2f), ClosedHigh = bOpen ? 0.f : P.Faded(0.f).Wrapped(Closed, { 0, 0 }, 424, EFont::ExtraBold, 29, Mustard, 1.2f);
	const FName Record = FRaceFeel::RecordOf(ShownRace);
	float* Best = RaceTimes.Find(Record);
	if (!Best) Best = &RaceTimes.Add(Record, Me().RaceTime(Record));
	const int32 Rows = 1 + (*Best > 0.f ? 1 : 0) + (Me().HasWonRace(ShownRace) ? 1 : 0);
	const FVector2f At(W - 590 + ShakeOf("Info"), 128), In = At + FVector2f(34, 26);
	P.Plate(EPlate::Rivets, At, { 560, 26 + 76 + WordsHigh + 22 + (bOpen ? Rows * 68.f : FMath::Max(ClosedHigh, 60.f)) + 34 });
	Tight(P, T->Title, In, 492, 58, Mustard, EAlign::Left);
	P.Wrapped(Words, { In.X, In.Y + 76 }, 492, EFont::Bold, 29, Cream, 1.2f);
	FVector2f L(In.X, In.Y + 76 + WordsHigh + 22);
	if (bOpen)
	{
		L.Y += Dotted(P, L, 492, TEXT("Rivals"), FString::FromInt(ARaceDirector::RivalCount));
		if (*Best > 0.f) L.Y += Dotted(P, L, 492, TEXT("Your best time"), TimeText(*Best));
		if (Me().HasWonRace(ShownRace)) Dotted(P, L, 492, TEXT("Finished first"), TEXT("Yes"));
		if (Fingers::Used()) Button(P, "Go", EPlate::Mustard, { W - 600, H - 134 }, { 586, 110 }, TEXT("Pick a car and race"), 44, [this] { Next(); }, nullptr, true); // where it leads, in words
		else Button(P, "Go", EPlate::Mustard, { W - 410, H - 134 }, { 380, 104 }, TEXT("Race garage"), 38, [this] { Next(); }, &KeyOn);
		return;
	}
	Lock(P, L + FVector2f(27, 24), 54);
	P.Wrapped(Closed, L + FVector2f(68, 4), 424, EFont::ExtraBold, 29, Mustard, 1.2f);
	// On a locked tile, Enter and Menu try the race. Only the focused button plays its map.
	const FKeyName PlayMap = FGameSettings::Get().Hint(EAct::Accept);
	if (bThere && Me().CanUse("Map", Start)) Button(P, "Go", EPlate::Mustard, { W - 510, H - 134 }, { 480, 104 }, TEXT("Play ") + MapTitle(Start), 36, [this, Start] { ShownRace = NAME_None; ShowMap(Start); Next(); }, On("Go") ? &PlayMap : nullptr);
}

/** Left and right stay in their row, also where a card is still beyond the edge. False at the end of a row. */
bool SMenuScreens::StepColumn(int32 Way)
{
	for (int32 n = 0; n < MapRow.Num(); ++n)
	{
		const bool bRace = Spots.Is(MapRow[n].Race);
		if (Spots.Current.IsNone() || (!bRace && !Spots.Is(MapRow[n].Map))) continue;
		for (int32 k = n + Way; MapRow.IsValidIndex(k); k += Way)
			if (const FName To = bRace ? MapRow[k].Race : MapRow[k].Map; !To.IsNone()) { Spots.Focus(To); bFollow = true; Hop(); return true; }
		return false;
	}
	return false;
}

// ---------------------------------------------------------------- and off it goes

void SMenuScreens::PickRace(FName Race)
{
	const FRaceTrackRow* T = CourseOf(Race);
	ShownRace = Race;
	if (!T || !IsRaceThere(Race) || !Me().CanRace(T->OpensMap)) { Shake("Info"); return; }
	Racing = Race; ClubRace.Reset();
	Sound(TEXT("ui_click"), 3);
	Keep();
	Open(EMenu::Ride);
}

// ---------------------------------------------------------------- through the gate

FName SMenuScreens::RaceAtGate(FName Map)
{
	for (const FRaceTrackRow& T : Courses()) if (UProfile::RaceFrom(T.OpensMap) == Map) return T.Name;
	return RaceTo(Map);
}

bool SMenuScreens::KeepsRound() const { return CanWait() && FRoundSave::CanKeep(*Round) && !FRoundSave::Get().HasGuest(); }

SMenuScreens::FRaceOffer SMenuScreens::OfferRace() const
{
	FRaceOffer O;
	if (!Round) return O;
	const FName Race = RaceAtGate(Round->MapName());
	const FRaceTrackRow* T = CourseOf(Race);
	const FString Closed = WhyClosed(Race);
	O.bOpen = T && Closed.IsEmpty();
	if (!O.bOpen) { O.Title = T ? T->Title + TEXT(" isn't open yet") : FString(TEXT("No race here yet")); O.Line = Closed; return O; }
	O.Title = T->OpensMap == Round->MapName() ? FString::Printf(TEXT("Drive %s again"), *T->Title) : FString::Printf(TEXT("Race to %s"), *MapInWords(T->OpensMap));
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
	const FRaceTrackRow* T = CourseOf(Racing);
	if (!T || !Owner.IsValid() || bGoing) return;
	Keep();
	Sound(TEXT("ui_click"), 3);
	FRaceClub::Next = ClubRace; // none for a race between two maps
	bGoing = true; // the page stays until the race is there, and takes no more keys
	UGameplayStatics::OpenLevel(Owner.Get(), FName(*(ClubRace ? ClubRace->Setup.Level() : T->Level())));
}
