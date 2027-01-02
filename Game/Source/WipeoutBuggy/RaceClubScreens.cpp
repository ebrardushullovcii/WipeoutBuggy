// What hangs on the screen in the race club's own races, and what their end leads to. Everything else is in RaceScreens.cpp.
#include "RaceScreens.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RaceClubGhost.h"
#include "RaceClubSigns.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceSound.h"
#include "RaceTrack.h"

using namespace Sign;

void SRaceScreens::ClubHud(const FPainter& P) const
{
	if (!Race->GetSetup() || Race->GetPhase() == ERacePhase::Done) return;
	if (const float Out = Race->GetNextOut(); Out >= 0.f)
	{
		const bool bMe = Me->Place == Race->GetRacers().Num() - Race->GetRacers().FilterByPredicate([](const FRacer& X) { return X.bGone; }).Num(), bSoon = Out < 6.f;
		const FString Line = bMe ? TEXT("You're last. Overtake somebody!") : TEXT("Last one swims in");
		const float Wide = FMath::Max(Measure(Line, Font(EFont::ExtraBold, 28)).X + 150.f, 380.f);
		const float Jump = bSoon && !FGameSettings::Live.bCalm ? 1.f + .05f * FMath::Max(FMath::Sin(Out * 2.f * PI), 0.f) : 1.f;
		const FPainter Q = P.Group({ (W - Wide) * .5f, 28 }, { Wide, 92 }, Jump);
		Q.Plate(bMe ? EPlate::Red : EPlate::Navy, { 0, 0 }, { Wide, 92 });
		Q.Text(Line, { 26, 29 }, EFont::ExtraBold, 28);
		Q.Text(FString::FromInt(FMath::CeilToInt(Out)), { Wide - 24, 12 }, EFont::Sign, 48, Mustard, EAlign::Right);
		P.Layer = Q.Layer;
	}
	if (Race->GetRacers().Num() > 1) return;
	// Alone against the clock: the time, the next medal, and where the ghost is.
	const float T = FMath::Max(Race->GetClock(), 0.f);
	float Lead = 0.f;
	const ARaceClubGhost* Ghost = ARaceClubGhost::Get(Race->GetWorld());
	const bool bGhost = Ghost && FRaceClub::bGhost && Ghost->Lead(Lead) && T > 2.f;
	float Aim = 0.f; int32 Which = 0;
	for (int32 M = 3; M >= 1 && !Which; --M) if (const float Most = FRaceClub::MedalSeconds(Race->Course().Name, M); Most > T) { Aim = Most; Which = M; }
	P.Plate(EPlate::Navy, { 30, 28 }, { 330, Which ? 168.f : 112.f });
	P.Text(FRaceClub::ClockText(T), { 54, 36 }, EFont::Black, 72, Mustard);
	if (Which) { ClubSigns::Medal(P, Which, { 76, 158 }, 18); P.Text(FRaceClub::ClockText(Aim), { 110, 138 }, EFont::ExtraBold, 32); }
	if (!bGhost) return;
	const FString Says = FString::Printf(TEXT("%s%.1f"), Lead >= 0.f ? TEXT("-") : TEXT("+"), FMath::Abs(Lead));
	P.Plate(Lead >= 0.f ? EPlate::Teal : EPlate::Red, { 30, Which ? 208.f : 152.f }, { 190, 72 });
	P.Text(Says, { 125, Which ? 217.f : 161.f }, EFont::Black, 44, Cream, EAlign::Center);
}

FString SRaceScreens::ClubHead() const
{
	if (Me->bGone) return TEXT("SPLASH!");
	if (Race->GetRacers().Num() < 2 && Me->bFinished) return Race->IsNewBest() ? TEXT("NEW RECORD!") : TEXT("HOME AND DRY");
	return FString();
}

FString SRaceScreens::ClubWords() const
{
	const bool bHome = Me->bFinished, bWon = bHome && Me->Place == 1;
	const FRaceStart& Now2 = FRaceClub::Now;
	if (Me->bGone) return TEXT("You were last when the whistle blew. The water is lovely though.");
	switch (Now2.For)
	{
	case ERaceFor::Cup:
		return !bHome ? TEXT("Time ran out. Last place still brings a point.") : bWon ? TEXT("Ten points for you. The others say it was the wind.") : FString::Printf(TEXT("%d points for the cup. Every one of them counts."), FRaceClub::PointsFor(Me->Place));
	case ERaceFor::Trial:
		return !bHome ? TEXT("Time ran out. The bedsheet got there without you.") : Race->IsNewBest() ? TEXT("From now on this drive is the one under the bedsheet.") : TEXT("The bedsheet was quicker. It doesn't even have eyes.");
	case ERaceFor::Duel:
		if (const FRaceDuelRow* D = FRaceDuelRow::Of(Now2.Name)) return D->Rival.ToString() + TEXT(": ") + (bWon ? D->Won : D->Dare);
		break;
	case ERaceFor::Daily: return bWon ? TEXT("Today is yours. Tomorrow starts from zero.") : TEXT("You can try again until midnight, as often as you like.");
	default: break;
	}
	return bWon ? TEXT("You won it. Just for fun, which is the best reason.") : TEXT("Nobody writes this one down. Once more?");
}

void SRaceScreens::TurnClub(int32 To)
{
	ClubSheet = To; ClubSheetAt = Now;
	Spots.ForgetButtons(); Spots.Focus("Onward");
	if (Race && Race->GetSound()) Race->GetSound()->Say("ui_click");
}

TArray<SRaceScreens::FResultButton> SRaceScreens::ClubButtons() const
{
	SRaceScreens* Self = const_cast<SRaceScreens*>(this);
	ARaceController* C = Owner.Get();
	TArray<FResultButton> Out;
	const UProfile* Mine = UProfile::Get(C);
	const int32 Again = C ? C->AgainLeft() : 99;
	const FRaceCupRun Cup = Mine ? FRaceClub::Run(*Mine) : FRaceCupRun();
	if (ClubSheet == 2) { Out.Add({ "Onward", TEXT("Back to the club"), [C] { C->Leave(); } }); return Out; }
	if (FRaceClub::Now.For == ERaceFor::Cup && Cup.IsOn())
	{
		if (ClubSheet == 0) Out.Add({ "Onward", TEXT("The table"), [Self] { Self->TurnClub(1); } });
		else if (Cup.IsOver()) Out.Add({ "Onward", TEXT("Get your prize"), [Self, C] { if (UProfile* P = UProfile::Get(C)) { Self->ClubPrize = FRaceClub::TakePrize(*P); if (Self->ClubPrize) Self->TurnClub(2); } } });
		else Out.Add({ "Onward", TEXT("Next: ") + FRaceData::Get().Track(FRaceClub::CupRace(Cup).Setup.Course).Title, [C, Cup] { C->GoClub(FRaceClub::CupRace(Cup)); } });
	}
	if (FRaceClub::Now.For == ERaceFor::Duel && Me->bFinished && Me->Place == 1 && Mine)
	{
		const TArray<FRaceDuelRow>& All = FRaceDuelRow::All();
		const int32 Next = All.IndexOfByPredicate([](const FRaceDuelRow& D) { return D.Rival == FRaceClub::Now.Name; }) + 1;
		if (All.IsValidIndex(Next) && FRaceClub::IsDuelOpen(*Mine, Next) && SMenuScreens::IsRaceThere(All[Next].Course)) Out.Add({ "Onward", TEXT("Next: ") + All[Next].Rival.ToString(), [C, Next] { C->GoClub(FRaceClub::DuelRace(FRaceDuelRow::All()[Next])); } });
	}
	if (Again > 0) Out.Add({ "Again", Again < 99 ? FString::Printf(TEXT("Again (%d)"), Again) : FString(TEXT("Race again")), [C] { C->Again(); } });
	Out.Add({ "Menu", TEXT("Club"), [C] { C->Leave(); } });
	return Out;
}

void SRaceScreens::ClubTable(const FPainter& P) const
{
	const UProfile* Mine = UProfile::Get(Owner.Get());
	if (!Mine) return;
	const float T = float(Now - ClubSheetAt);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .55f));
	const FVector2f Size(980, 940), At((W - Size.X) * .5f, 64);
	P.Rope(At.X + 130, At.Y); P.Rope(At.X + Size.X - 148, At.Y);
	P.Plate(EPlate::Navy, At, Size);
	const float ButtonY = At.Y + Size.Y - 92 - 34;
	if (ClubSheet == 2 && ClubPrize)
	{
		ClubSigns::Fit(P, ClubSigns::PrizeTitle(*ClubPrize), At + FVector2f(Size.X * .5f, 26), Size.X - 80, EFont::Sign, 76, Mustard, EAlign::Center);
		P.Wrapped(ClubSigns::PrizeText(*ClubPrize), At + FVector2f(60, 136), Size.X - 120, EFont::Bold, 31, Cream, 1.18f, EAlign::Center);
		ClubSigns::Podium(P, *ClubPrize, Race->GetDriver(), At + FVector2f(60, 220), { Size.X - 120, 500 }, T);
		const FString N = TEXT("+") + Number(ClubPrize->Points);
		P.Text(N, { At.X + 60, ButtonY + 8 }, EFont::Black, 64, Mustard);
		P.Piece(TEXT("garage-bolt"), { At.X + 72 + Measure(N, Font(EFont::Black, 64)).X, ButtonY + 20 }, { 58, 53 });
	}
	else
	{
		const FRaceCupRun Cup = FRaceClub::Run(*Mine);
		const FRaceCupRow* C = FRaceCupRow::Of(Cup.Cup);
		if (!C) return;
		ClubSigns::Fit(P, C->Title, At + FVector2f(52, 26), Size.X - 104, EFont::Sign, 64, Mustard);
		const int32 Left = C->Legs.Num() - Cup.Done;
		P.Text(Left ? FString::Printf(TEXT("After %d of %d races"), Cup.Done, C->Legs.Num()) : FString(TEXT("That was the last race")), At + FVector2f(52, 112), EFont::ExtraBold, 31);
		ClubSigns::Table(P, FRaceClub::Standings(Cup), Race->GetDriver(), At + FVector2f(44, 168), { Size.X - 88, ButtonY - At.Y - 168 - 74 });
	}
	const TArray<FResultButton> Buttons = ClubButtons();
	static const float Wides[3] = { 440, 250, 154 };
	float X = At.X + Size.X - 52;
	for (int32 i = Buttons.Num() - 1; i >= 0; --i)
	{
		const FVector2f S(Wides[FMath::Min(i, 2)], 92), A(X -= S.X, ButtonY);
		X -= 16;
		if (Spots.Is(Buttons[i].Id)) P.FocusRing(A, S);
		P.Plate(i ? EPlate::Cream : EPlate::Mustard, A, S);
		ClubSigns::Fit(P, Buttons[i].Text, A + FVector2f(S.X * .5f, 28), S.X - 36, EFont::Sign, i ? 26 : 32, Ink, EAlign::Center);
		Spots.Add({ Buttons[i].Id, A, S, Buttons[i].Act });
	}
}
