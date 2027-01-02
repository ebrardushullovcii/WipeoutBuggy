// The race club's page: cups, time trials, duels, the race of the day, any race you like, and the card with everything you did. See RaceClub.h and docs/race-club.md.
#include "MenuRaceClub.h"
#include "Barefoot.h"
#include "CarModels.h"
#include "GameData.h"
#include "Fingers.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "RaceClubSigns.h"
#include "RaceData.h"
#include "RaceFeel.h"
#include "RoundController.h"

using namespace Sign;
using namespace ClubSigns;

using namespace ClubParts;

namespace
{
	constexpr float Left = 366.f, ListWide = 560.f, TopY = 128.f;
}

void FRaceClubPage::Show(int32 To)
{
	Tab = (To + TabCount) % TabCount;
	Menu.Spots.ForgetButtons();
	const UProfile& Me = Menu.Me();
	const FRaceCupRun Run = FRaceClub::Run(Me);
	if (Tab == Cups && Run.IsOn()) { Cup = FRaceCupRow::All().IndexOfByPredicate([&](const FRaceCupRow& C) { return C.Name == Run.Cup; }); Menu.Spots.Focus("Go"); return; }
	if (Tab == Duels) { Duel = 0; for (int32 i = 0; i < FRaceDuelRow::All().Num(); ++i) if (FRaceClub::IsDuelOpen(Me, i)) Duel = i; }
	Menu.Spots.Focus(Tab == Cups ? Id(TEXT("Cup"), Cup) : Tab == Trials ? Id(TEXT("Course"), Course) : Tab == Duels ? Id(TEXT("Duel"), Duel) : Tab == Free ? FName("Row0") : Tab == Card ? Id(TEXT("Tab"), Tab) : FName("Go"));
}

void FRaceClubPage::Start(const FRaceStart& Race)
{
	if (!SMenuScreens::IsRaceThere(Race.Setup.Course)) { Menu.Shake("Go"); return; }
	Menu.ClubRace = Race;
	Menu.Racing = Race.Setup.Course;
	Menu.Sound(TEXT("ui_click"), 3);
	// With a car that the club lends out there is nothing to pick.
	if (!Race.Setup.FixedCar.IsNone()) Menu.GoRace(); else Menu.Open(EMenu::Ride);
}

void FRaceClubPage::StartCup()
{
	UProfile& Me = Menu.Me();
	const FRaceCupRow& C = FRaceCupRow::All()[Cup];
	const FRaceCupRun Run = FRaceClub::Run(Me);
	if (Run.IsOn() && Run.Cup == C.Name) { if (Run.IsOver()) Prize(); else Start(FRaceClub::CupRace(Run)); return; }
	if (!FRaceClub::IsCupOpen(Me, C)) { Menu.Shake("Go"); return; }
	const auto Begin = [this, &C] { FRaceClub::BeginCup(Menu.Me(), C.Name, Class); Start(FRaceClub::CupRace(FRaceClub::Run(Menu.Me()))); };
	if (!Run.IsOn()) { Begin(); return; }
	SMenuScreens::FAsk Q;
	Q.Title = TEXT("Leave the other cup?");
	Q.Lose = FString::Printf(TEXT("%s, after %d of its races."), *FRaceCupRow::Of(Run.Cup)->Title, Run.Done);
	Q.Keep = TEXT("All points and trophies you already have.");
	Q.Yes = TEXT("Start this one"); Q.No = TEXT("Keep the other");
	Q.OnYes = Begin;
	Menu.Ask(MoveTemp(Q));
}

void FRaceClubPage::Drop()
{
	const FRaceCupRun Run = FRaceClub::Run(Menu.Me());
	SMenuScreens::FAsk Q;
	Q.Title = TEXT("Give up this cup?");
	Q.Lose = FString::Printf(TEXT("%d of its races."), Run.Done);
	Q.Keep = TEXT("The garage points you got for them.");
	Q.Yes = TEXT("Give up"); Q.No = TEXT("Keep going");
	Q.OnYes = [this] { FRaceClub::DropCup(Menu.Me()); Show(Cups); };
	Menu.Ask(MoveTemp(Q));
}

void FRaceClubPage::Prize()
{
	Won = FRaceClub::TakePrize(Menu.Me());
	if (!Won) return;
	WonAt = Menu.Now;
	Menu.Spots.ForgetButtons(); Menu.Spots.Focus("Thanks");
	Menu.Sound(Won->Trophy ? TEXT("unlock_new") : TEXT("ui_back"), 1);
	if (Won->Trophy) Menu.Confetti({ Menu.W * .5f, Menu.H * .4f }, 70);
}

bool FRaceClubPage::Press(bool bBack, int32 Way)
{
	if (bWelcome) { if (bBack) Welcomed(); return bBack; }
	if (Won) { if (bBack) { Won.Reset(); Show(Cups); return true; } return false; }
	if (Way) { Menu.Sound(TEXT("ui_click"), 3); Show(Tab + Way); return true; }
	return false;
}

/** Left and right change a row of your own race. */
bool FRaceClubPage::Step(FVector2f D)
{
	if (bWelcome || Won || Tab != Free || D.X == 0.f) return false;
	for (int32 i = 0; i < 4; ++i) if (Menu.On(Id(TEXT("Row"), i))) { Change(i, D.X > 0.f ? 1 : -1); return true; }
	return false;
}

void FRaceClubPage::Change(int32 Row, int32 Way)
{
	const auto Turn = [Way](auto& Rows, FName& Is, auto&& May) { const int32 n = Rows.Num(); int32 At = FMath::Max(Rows.IndexOfByPredicate([&](const auto& R) { return R.Name == Is; }), 0); for (int32 k = 0; k < n; ++k) { At = (At + Way + n) % n; if (May(Rows[At])) break; } Is = Rows[At].Name; };
	FRaceSetup& S = Own;
	if (Row == 0) Turn(Courses(), S.Course, [this](const FRaceTrackRow& T) { return FRaceClub::IsCourseOpen(Menu.Me(), T.Name); });
	if (Row == 1) Turn(FRaceRuleRow::All(), S.Rule, [](const FRaceRuleRow& R) { return R.Rivals == 7; });
	if (Row == 2) Turn(FRaceClassRow::All(), S.Class, [](const FRaceClassRow&) { return true; });
	if (Row == 3) S.Rivals = (S.Rivals - 1 + Way + 7) % 7 + 1;
	Menu.Hop();
}

// ---------------------------------------------------------------- painting

void FRaceClubPage::Paint(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	UProfile& Me = Menu.Me();
	FName Behind = FRaceCupRow::All().IsValidIndex(Cup) ? FRaceCupRow::All()[Cup].Legs[0].Course : FName("SaltRush");
	if (Tab == Trials) Behind = Courses()[FMath::Clamp(Course, 0, Courses().Num() - 1)].Name;
	if (Tab == Duels) Behind = FRaceDuelRow::All()[Duel].Course;
	if (Tab == Daily) Behind = FRaceClub::DailyRace(FRaceClub::Today() + FRaceClub::DayOff).Setup.Course;
	if (Tab == Free) Behind = Own.Course;
	const FString Shot = CoursePicture(Behind);
	Menu.Backdrop(P, Shot.IsEmpty() ? TEXT("race-map") : *Shot, true, .42f);
	if (Fingers::Used()) { PaintPhone(P); return; }

	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	Menu.Button(P, "Home", EPlate::Cream, { 30, 30 }, { 300, 66 }, TEXT("Main menu"), 26, [this] { Menu.Press(EKeys::Escape); }, &KeyBack, true, true);
	P.Text(TEXT("Race club"), { W * .5f, 20 }, EFont::Sign, 56, Mustard, EAlign::Center, 6);
	const FString N = Number(FMath::RoundToInt(Menu.ShownPoints));
	const float NW = Measure(N, Font(EFont::Black, 46)).X;
	P.Plate(EPlate::Navy, { W - 30 - NW - 108, 26 }, { NW + 108, 74 });
	Menu.Bolt(P, { W - 30 - NW - 92, 36 }, 54);
	P.Text(N, { W - 30 - NW - 20, 36 }, EFont::Black, 46);

	float Y = TopY;
	for (int32 i = 0; i < TabCount - 1; ++i)
	{
		const FName Is = Id(TEXT("Tab"), i);
		const FVector2f At(30, Y), Size(300, 84);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Tab ? EPlate::Mustard : EPlate::Navy, At, Size);
		Fit(P, Tabs[i], At + FVector2f(24, 24), 226, EFont::Sign, 28, i == Tab ? Ink : Cream);
		// Something waits there: a cup in the middle, or today's race.
		const bool bNews = i == Cups ? FRaceClub::Run(Me).IsOn() : i == Daily && !FRaceClub::DroveToday(Me);
		if (bNews) { P.Circle(At + FVector2f(284, 12), 15, Red, 4, Ink); P.Text(TEXT("!"), At + FVector2f(284, -3), EFont::Sign, 22, Cream, EAlign::Center); }
		Menu.Add(Is, At, Size, [this, i] { Menu.Sound(TEXT("ui_click"), 3); Show(i); }, true);
		Y += 98;
	}
	const FGameSettings& Set = FGameSettings::Get();
	const float K1 = P.Key(Set.Hint(EAct::Previous), { 40, Y + 2 });
	P.Key(Set.Hint(EAct::Next), { 52 + K1, Y + 2 });

	Menu.Button(P, "Together", EPlate::Teal, { 30, H - 30 - 236 - 22 - 84 }, { 300, 84 }, TEXT("With friends"), 30, [this] { Menu.Sound(TEXT("ui_click"), 3); Menu.OpenTogether(); });

	// Who you are here, and how far it is to the next rank.
	const int32 Has = FRaceClub::Stamps(Me), Rank = FRaceClub::RankOf(Has);
	const TArray<FRaceRankRow>& Ranks = FRaceRankRow::All();
	const FVector2f R(30, H - 30 - 236);
	const FName CardTab = Id(TEXT("Tab"), Card);
	if (Menu.On(CardTab)) P.FocusRing(R, { 300, 236 });
	P.Plate(Tab == Card ? EPlate::Mustard : EPlate::Rivets, R, { 300, 236 });
	const FLinearColor C = Tab == Card ? Ink : Cream;
	P.Text(TEXT("YOUR CARD"), R + FVector2f(28, 24), EFont::ExtraBold, 24, C);
	Fit(P, Ranks[Rank].Title, R + FVector2f(28, 56), 244, EFont::Sign, 36, Tab == Card ? Ink : Mustard);
	const bool bTop = Rank + 1 >= Ranks.Num();
	const int32 From = Ranks[Rank].Stamps, To = bTop ? FRaceClub::MostStamps() : Ranks[Rank + 1].Stamps;
	P.Bar(R + FVector2f(28, 122), { 244, 26 }, float(Has - From) / FMath::Max(To - From, 1), Tab == Card ? Red : Mustard, 8);
	P.Text(FString::Printf(TEXT("%d of %d ribbons"), Has, To), R + FVector2f(28, 156), EFont::Bold, 26, C);
	Fit(P, bTop ? FString(TEXT("for the whole card")) : TEXT("to ") + Ranks[Rank + 1].Title, R + FVector2f(28, 186), 244, EFont::Bold, 26, C);
	Menu.Add(CardTab, R, { 300, 236 }, [this] { Menu.Sound(TEXT("ui_click"), 3); Show(Card); }, true);

	switch (Tab)
	{
	case Cups: PaintCups(P); break;
	case Trials: PaintTrials(P); break;
	case Duels: PaintDuels(P); break;
	case Daily: PaintDaily(P); break;
	case Free: PaintFree(P); break;
	default: PaintCard(P); break;
	}
	if (bWelcome) PaintWelcome(P);
	else if (Won) PaintPrize(P);
}

/** The red button at the bottom right of every page. */
void FRaceClubPage::Go(FPainter& P, const FString& Text, TFunction<void()> Act, EPlate Kind)
{
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	Menu.Button(P, "Go", Kind, { Menu.W - 30 - 34 - 460 + Menu.ShakeOf("Go"), Menu.H - 30 - 30 - 96 }, { 460, 96 }, Text, 36, MoveTemp(Act), Menu.On("Go") ? &Key : nullptr);
}

/** The races of a cup, one below the other. */
void FRaceClubPage::PaintLegs(FPainter& P, const FRaceCupRow& C, FVector2f At, float Room, float High, bool bOpen)
{
	// Many races in little room: two next to each other.
	const int32 Columns = High / C.Legs.Num() < 50.f ? 2 : 1, Lines = (C.Legs.Num() + Columns - 1) / Columns;
	const float LegHigh = FMath::Min(High / Lines, 112.f), Column = (Room - (Columns - 1) * 20.f) / Columns;
	for (int32 i = 0; i < C.Legs.Num(); ++i)
	{
		const FVector2f L(At.X + i / Lines * (Column + 20.f), At.Y + i % Lines * LegHigh);
		const FRaceRuleRow& Rule = FRaceRuleRow::Of(C.Legs[i].Rule);
		const bool bClassic = C.Legs[i].Rule == "Classic";
		const float Inner = LegHigh - 10, Wide = Inner * 1.65f, X = L.X + Wide + 22, Rest = Column - Wide - 22;
		CourseShot(P, C.Legs[i].Course, L, { Wide, Inner }, !bOpen);
		if (LegHigh > 80.f)
		{
			Fit(P, CourseTitle(C.Legs[i].Course), { X, L.Y + Inner * .5f - 44 }, Rest, EFont::Sign, 31);
			Fit(P, bClassic ? Rule.Title : Rule.Title + TEXT(": ") + Rule.Line, { X, L.Y + Inner * .5f + 6 }, Rest, EFont::Bold, 27, bClassic ? Cream : Mustard);
		}
		else
		{
			const float RuleWide = bClassic || Columns > 1 ? 0.f : Measure(Rule.Title, Font(EFont::Bold, 27)).X + 16.f;
			Fit(P, CourseTitle(C.Legs[i].Course), { X, L.Y + Inner * .5f - 20 }, Rest - RuleWide, EFont::Sign, 28);
			if (RuleWide > 0.f) P.Text(Rule.Title, { L.X + Column, L.Y + Inner * .5f - 18 }, EFont::Bold, 27, Mustard, EAlign::Right);
		}
	}
}

void FRaceClubPage::PaintCups(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const TArray<FRaceCupRow>& All = FRaceCupRow::All();
	const TArray<FRaceClassRow>& Classes = FRaceClassRow::All();
	const FRaceCupRun Run = FRaceClub::Run(Me);
	for (int32 i = 0; i < All.Num(); ++i) if (Menu.On(Id(TEXT("Cup"), i))) Cup = i;
	Cup = FMath::Clamp(Cup, 0, All.Num() - 1);
	const float Gap = 14.f, Tall = (H - 30 - TopY - Gap * (All.Num() - 1)) / All.Num();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRaceCupRow& C = All[i];
		const FName Is = Id(TEXT("Cup"), i);
		const bool bOpen = FRaceClub::IsCupOpen(Me, C);
		const FVector2f At(Left, TopY + i * (Tall + Gap)), Size(ListWide, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Cup ? EPlate::Red : EPlate::Navy, At, Size);
		const FPainter Q = bOpen ? P : P.Faded(.55f);
		Fit(Q, C.Title, At + FVector2f(28, 20), ListWide - 56, EFont::Sign, 38, i == Cup ? Cream : Mustard);
		P.Layer = Q.Layer;
		if (!bOpen)
		{
			Menu.Lock(P, At + FVector2f(54, Tall - 48), 46);
			P.Wrapped(TEXT("First a duck from the ") + FRaceCupRow::Of(C.Needs)->Title, At + FVector2f(92, Tall - 68), ListWide - 130, EFont::Bold, 25, Cream, 1.1f);
		}
		else
		{
			const bool bWaits = Run.Cup == C.Name;
			P.Text(bWaits ? Run.IsOver() ? FString(TEXT("Your prize waits")) : FString::Printf(TEXT("Race %d of %d is next"), Run.Done + 1, C.Legs.Num()) : FString::Printf(TEXT("%d races"), C.Legs.Num()), At + FVector2f(28, 80), EFont::ExtraBold, 29, bWaits ? Mustard : Cream);
			for (int32 k = 0; k < Classes.Num(); ++k) Trophy(P, FRaceClub::Trophy(Me, C.Name, Classes[k].Name), At + FVector2f(ListWide - 24 - (3 - k) * 78, Tall - 92), 76);
		}
		Menu.Add(Is, At, Size, [this, i] { Cup = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .8f);
	}

	const FRaceCupRow& C = All[Cup];
	const bool bWaits = Run.Cup == C.Name, bOpen = FRaceClub::IsCupOpen(Me, C);
	const FVector2f At(Left + ListWide + 24, TopY), Size(W - 30 - At.X, H - 30 - TopY), In = At + FVector2f(34, 24);
	const float Room = Size.X - 68;
	P.Plate(EPlate::Rivets, At, Size);
	// During a cup "Give up" is below, so the switch goes up beside the title.
	const bool bUp = bWaits && !Run.IsOver();
	Fit(P, C.Title, In, Room - (bUp ? 324.f : 0.f), EFont::Sign, 56, Mustard);
	Barefoot::Button(Menu, P, bUp ? FVector2f(In.X + Room - 300.f, In.Y) : FVector2f(In.X, H - 30 - 30 - 84), { 300, 72 }, "Races", C.Name, !bUp);
	if (bWaits)
	{
		const bool bOver = Run.IsOver();
		const FString ClassName = FRaceClassRow::Of(Run.Class).Title;
		P.Text(bOver ? TEXT("All races driven, ") + ClassName : FString::Printf(TEXT("%d of %d races driven, %s"), Run.Done, C.Legs.Num(), *ClassName), In + FVector2f(0, 76), EFont::Bold, 29);
		const float Bottom = H - 30 - 30 - 96 - 52, TableTop = In.Y + 124, NextHigh = bOver ? 0.f : 132.f;
		if (Run.Done > 0) Table(P, FRaceClub::Standings(Run), Me.Loadout().Driver, { In.X, TableTop }, { Room, Bottom - TableTop - NextHigh - (bOver ? 0.f : 20.f) });
		else
		{
			const float Down = P.Wrapped(C.Line, { In.X, TableTop }, Room, EFont::Bold, 32, Cream, 1.2f) + 24;
			PaintLegs(P, C, { In.X, TableTop + Down }, Room, Bottom - NextHigh - 24 - TableTop - Down, true);
		}
		if (!bOver)
		{
			const FRaceCupRow::FLeg& Leg = C.Legs[Run.Done];
			const FRaceRuleRow& Rule = FRaceRuleRow::Of(Leg.Rule);
			const FVector2f N(In.X, Bottom - NextHigh);
			CourseShot(P, Leg.Course, N, { 220, NextHigh });
			P.Text(TEXT("NEXT"), N + FVector2f(244, 0), EFont::ExtraBold, 24, Mustard);
			Fit(P, CourseTitle(Leg.Course), N + FVector2f(244, 26), Room - 244, EFont::Sign, 36);
			Fit(P, Leg.Rule == "Classic" ? Rule.Line : Rule.Title + TEXT(": ") + Rule.Line, N + FVector2f(244, 82), Room - 244, EFont::Bold, 28);
			Menu.Button(P, "Drop", EPlate::Navy, { In.X, H - 30 - 30 - 84 }, { 270, 72 }, TEXT("Give up"), 28, [this] { Drop(); });
		}
		Go(P, bOver ? TEXT("Get your prize") : TEXT("To the start"), [this] { StartCup(); }, bOver ? EPlate::Mustard : EPlate::Red);
		return;
	}
	const float LineHigh = P.Wrapped(C.Line, In + FVector2f(0, 76), Room, EFont::Bold, 29, Cream, 1.18f);
	const float ClassY = H - 30 - 30 - 96 - 24 - 128, PrizeY = ClassY - 92, LegTop = In.Y + 76 + LineHigh + 16;
	PaintLegs(P, C, { In.X, LegTop }, Room, PrizeY - 12 - LegTop, bOpen);
	// What it's worth. A better trophy than before pays the difference.
	const FRaceClassRow& Chosen = FRaceClassRow::Of(Class);
	for (int32 i = 1; i <= 3; ++i)
	{
		const FVector2f L(In.X + (i - 1) * Room / 3.f, PrizeY);
		Trophy(P, 4 - i, L, 78);
		P.Text(Number(FMath::RoundToInt(C.Prize[i] * Chosen.Prize)), L + FVector2f(90, 14), EFont::Black, 42);
		Menu.Bolt(P, L + FVector2f(98 + Measure(Number(FMath::RoundToInt(C.Prize[i] * Chosen.Prize)), Font(EFont::Black, 42)).X, 22), 36);
	}
	for (int32 k = 0; k < Classes.Num(); ++k)
	{
		const FRaceClassRow& K = Classes[k];
		const float Wide = (Room - 32) / 3.f;
		const FVector2f A(In.X + k * (Wide + 16), ClassY), S(Wide, 120);
		const FName Is = Id(TEXT("Class"), k);
		if (Menu.On(Is)) P.FocusRing(A, S);
		P.Plate(K.Name == Class ? EPlate::Mustard : EPlate::Navy, A, S);
		const FLinearColor Color = K.Name == Class ? Ink : Cream;
		Fit(P, K.Title, A + FVector2f(20, 16), Wide - 92, EFont::Sign, 28, Color);
		P.Wrapped(K.Line, A + FVector2f(20, 56), Wide - 96, EFont::Bold, 22, Color, 1.05f);
		Trophy(P, FRaceClub::Trophy(Me, C.Name, K.Name), A + FVector2f(Wide - 80, 26), 68);
		Menu.Add(Is, A, S, [this, Name = K.Name] { Class = Name; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); });
	}
	if (bOpen) Go(P, TEXT("Start this cup"), [this] { StartCup(); });
	else { Menu.Lock(P, { In.X + 30, H - 30 - 30 - 48 }, 54); Fit(P, TEXT("Win a duck in the ") + FRaceCupRow::Of(C.Needs)->Title + TEXT(" first."), { In.X + 76, H - 30 - 30 - 68 }, Room - 76, EFont::ExtraBold, 31, Mustard); }
}

void FRaceClubPage::PaintTrials(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const int32 Count = Courses().Num(), Rows = (Count + 1) / 2;
	for (int32 i = 0; i < Count; ++i) if (Menu.On(Id(TEXT("Course"), i))) Course = i;
	const float Gap = 14.f, Wide = (ListWide - Gap) * .5f, Tall = (H - 30 - TopY - Gap * (Rows - 1)) / Rows;
	for (int32 i = 0; i < Count; ++i)
	{
		const FRaceTrackRow& T = Courses()[i];
		const FName Is = Id(TEXT("Course"), i);
		const bool bOpen = FRaceClub::IsCourseOpen(Me, T.Name);
		const FVector2f At(Left + i % 2 * (Wide + Gap), TopY + i / 2 * (Tall + Gap)), Size(Wide, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Course ? EPlate::Red : EPlate::Navy, At, Size);
		CourseShot(P, T.Name, At + FVector2f(14, 14), { Wide - 28, Tall - 76 }, !bOpen);
		if (!bOpen) Menu.Lock(P, At + FVector2f(Wide * .5f, Tall * .5f - 26), 56);
		const int32 Has = FRaceClub::Medal(Me, T.Name);
		if (Has) Medal(P, Has, At + FVector2f(Wide - 46, 64), 27);
		Fit(P, T.Title, At + FVector2f(Wide * .5f, Tall - 50), Wide - 36, EFont::Sign, 25, Cream, EAlign::Center);
		Menu.Add(Is, At, Size, [this, i] { Course = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .75f);
	}
	const FRaceTrackRow& T = Courses()[FMath::Clamp(Course, 0, Count - 1)];
	const bool bOpen = FRaceClub::IsCourseOpen(Me, T.Name);
	const FVector2f At(Left + ListWide + 24, TopY), Size(W - 30 - At.X, H - 30 - TopY), In = At + FVector2f(34, 24);
	const float Room = Size.X - 68, Best = FRaceClub::TrialBest(Me, T.Name);
	P.Plate(EPlate::Rivets, At, Size);
	Fit(P, T.Title, In, Room, EFont::Sign, 56, Mustard);
	float Y = In.Y + 76 + P.Wrapped(TEXT("You and the road, in any car you own with every part on it. Your best drive comes along under a bedsheet."), In + FVector2f(0, 76), Room, EFont::Bold, 29, Cream, 1.18f) + 20;
	const float ShotHigh = FMath::Max(H - 30 - 30 - 96 - 30 - 3 * 76 - 84 - 20 - Y, 80.f);
	CourseShot(P, T.Name, { In.X, Y }, { Room, ShotHigh }, !bOpen);
	Y += ShotHigh + 20;
	if (!bOpen) { Menu.Lock(P, { In.X + 30, H - 30 - 30 - 48 }, 54); Fit(P, TEXT("Race here once, in a cup or on the way to a map."), { In.X + 76, H - 30 - 30 - 68 }, Room - 76, EFont::ExtraBold, 31, Mustard); }
	P.Fill({ In.X, Y }, { Room, 72 }, Ink, 12);
	P.Text(TEXT("Your best"), { In.X + 24, Y + 17 }, EFont::Sign, 30);
	P.Text(Best > 0.f ? FRaceClub::ClockText(Best) : FString(TEXT("Not driven yet")), { In.X + Room - 24, Y + 12 }, EFont::Black, 42, Best > 0.f ? Mustard : Cream, EAlign::Right);
	Y += 84;
	const int32 Has = FRaceClub::Medal(Me, T.Name);
	for (int32 M = 3; M >= 1; --M, Y += 76)
	{
		const float Secs = FRaceClub::MedalSeconds(T.Name, M);
		Medal(P, M, { In.X + 46, Y + 42 }, 24);
		P.Text(FRaceClub::MedalWord(M), { In.X + 96, Y + 18 }, EFont::ExtraBold, 34);
		P.Text(Secs > 0.f ? FRaceClub::ClockText(Secs) : FString(TEXT("-")), { In.X + Room - 80, Y + 14 }, EFont::Black, 40, Cream, EAlign::Right);
		if (Has >= M) P.Piece(TEXT("check"), { In.X + Room - 56, Y + 20 }, { 40, 40 });
	}
	if (bOpen) Go(P, TEXT("Pick a car"), [this] { Start(FRaceClub::TrialRace(Courses()[Course].Name)); });
}

void FRaceClubPage::PaintDuels(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const TArray<FRaceDuelRow>& All = FRaceDuelRow::All();
	for (int32 i = 0; i < All.Num(); ++i) if (Menu.On(Id(TEXT("Duel"), i))) Duel = i;
	const float Gap = 12.f, Tall = (H - 30 - TopY - Gap * (All.Num() - 1)) / All.Num();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRaceDuelRow& D = All[i];
		const FName Is = Id(TEXT("Duel"), i);
		const bool bOpen = FRaceClub::IsDuelOpen(Me, i), bBeaten = FRaceClub::HasBeaten(Me, D.Rival);
		const FVector2f At(Left, TopY + i * (Tall + Gap)), Size(ListWide, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Duel ? EPlate::Red : EPlate::Navy, At, Size);
		Face(P, D.Rival, NAME_None, At + FVector2f(72, Tall * .5f), Tall * .4f, i == Duel, !bOpen);
		P.Text(bOpen ? D.Rival.ToString() : FString(TEXT("???")), At + FVector2f(144, Tall * .5f - 44), EFont::Sign, 34, i == Duel ? Cream : Mustard);
		Fit(P, CourseTitle(D.Course), At + FVector2f(144, Tall * .5f + 4), 290, EFont::Bold, 28);
		if (bBeaten) P.Piece(TEXT("check"), At + FVector2f(ListWide - 84, Tall * .5f - 27), { 54, 54 });
		else if (!bOpen) Menu.Lock(P, At + FVector2f(ListWide - 58, Tall * .5f), 48);
		else { P.Text(FString::FromInt(D.Stake), At + FVector2f(ListWide - 74, Tall * .5f - 27), EFont::Black, 40, Cream, EAlign::Right); Menu.Bolt(P, At + FVector2f(ListWide - 66, Tall * .5f - 20), 36); }
		Menu.Add(Is, At, Size, [this, i] { Duel = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .7f);
	}
	const FRaceDuelRow& D = All[Duel];
	const bool bOpen = FRaceClub::IsDuelOpen(Me, Duel), bBeaten = FRaceClub::HasBeaten(Me, D.Rival);
	const FVector2f At(Left + ListWide + 24, TopY), Size(W - 30 - At.X, H - 30 - TopY), In = At + FVector2f(34, 24);
	const float Room = Size.X - 68;
	P.Plate(EPlate::Rivets, At, Size);
	Fit(P, bOpen ? TEXT("You against ") + D.Rival.ToString() : FString(TEXT("Somebody is waiting")), In, Room, EFont::Sign, 56, Mustard);
	const float FaceR = 150.f, Cy = In.Y + 100 + FaceR;
	Face(P, D.Rival, NAME_None, { In.X + FaceR, Cy }, FaceR, true, !bOpen);
	// What they have to say, in a bubble that points at them.
	const FString Says = bOpen ? bBeaten ? D.Won : D.Dare : FString(TEXT("Beat the one above me first."));
	const float Bx = In.X + FaceR * 2 + 50, Bw = In.X + Room - Bx, Bh = P.Faded(0.f).Wrapped(Says, { 0, 0 }, Bw - 60, EFont::ExtraBold, 36, Ink, 1.15f) + 56;
	const FVector2f Tip[3] = { { Bx - 34, Cy + 6 }, { Bx + 8, Cy - 24 }, { Bx + 8, Cy + 24 } };
	P.Plate(EPlate::Cream, { Bx, Cy - Bh * .5f }, { Bw, Bh });
	P.Shape(MakeArrayView(Tip, 3), Cream);
	P.Wrapped(Says, { Bx + 30, Cy - Bh * .5f + 24 }, Bw - 60, EFont::ExtraBold, 36, Ink, 1.15f);
	const float Y = Cy + FaceR + 40, ShotHigh = H - 30 - 30 - 96 - 30 - Y;
	CourseShot(P, D.Course, { In.X, Y }, { Room * .5f, ShotHigh }, !bOpen);
	const FVector2f L(In.X + Room * .5f + 30, Y);
	Fit(P, CourseTitle(D.Course), L, Room * .5f - 30, EFont::Sign, 36);
	P.Wrapped(FRaceRuleRow::Of("Duel").Line, L + FVector2f(0, 56), Room * .5f - 30, EFont::Bold, 29, Cream, 1.18f);
	if (!bBeaten) { P.Text(FString::FromInt(D.Stake), L + FVector2f(0, 138), EFont::Black, 50, Mustard); Menu.Bolt(P, L + FVector2f(12 + Measure(FString::FromInt(D.Stake), Font(EFont::Black, 50)).X, 146), 44); P.Text(TEXT("for the first win"), L + FVector2f(0, 196), EFont::Bold, 28); }
	else P.Text(TEXT("You beat them. Once more?"), L + FVector2f(0, 138), EFont::ExtraBold, 29, Mustard);
	if (bOpen) Go(P, TEXT("Race ") + D.Rival.ToString(), [this] { Start(FRaceClub::DuelRace(FRaceDuelRow::All()[Duel])); });
	else Menu.Lock(P, { Menu.W - 30 - 34 - 40, H - 30 - 30 - 48 }, 60);
}

void FRaceClubPage::PaintDaily(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const int32 Day = FRaceClub::Today() + FRaceClub::DayOff;
	const FRaceStart Race = FRaceClub::DailyRace(Day);
	const FRaceSetup& S = Race.Setup;
	const FRaceRuleRow& Rule = S.Rules();
	const FVector2f At(Left, TopY), Size(W - 30 - Left, H - 30 - TopY), In = At + FVector2f(34, 30);
	P.Plate(EPlate::Rivets, At, Size);
	const float ShotW = Size.X * .56f, ShotH = Size.Y - 60;
	CourseShot(P, S.Course, In, { ShotW, ShotH });
	if (!S.FixedCar.IsNone()) 
	{
		const float R = FMath::Min(ShotH * .24f, 190.f);
		const FVector2f C = In + FVector2f(R + 26, ShotH - R - 26);
		P.Circle(C, R + 12, Ink); P.Circle(C, R + 5, Mustard); P.Circle(C, R - 6, Teal);
		P.Image(CarIcon(S.FixedCar), C - FVector2f(R, R) * .92f, FVector2f(R, R) * 1.84f);
	}
	const FVector2f L(In.X + ShotW + 40, In.Y);
	const float Room = W - 30 - 34 - L.X;
	P.Text(TEXT("TODAY, FOR EVERYBODY"), L, EFont::ExtraBold, 27, Mustard);
	Fit(P, CourseTitle(S.Course), L + FVector2f(0, 30), Room, EFont::Sign, 52, Cream);
	float Y = L.Y + 116;
	const auto Fact = [&](const TCHAR* What, const FString& Is, const FString& More)
	{
		P.Text(What, { L.X, Y }, EFont::ExtraBold, 24, Mustard);
		Fit(P, Is, { L.X, Y + 26 }, Room, EFont::Sign, 34);
		Y += 76;
		if (!More.IsEmpty()) Y += P.Wrapped(More, { L.X, Y }, Room, EFont::Bold, 27, Cream, 1.15f);
		Y += 22;
	};
	Fact(TEXT("RULES"), Rule.Title, Rule.Line);
	Fact(TEXT("YOUR CAR TODAY"), CarTitle(S.FixedCar), TEXT("The club lends it out, with every part."));
	const bool bDrove = FRaceClub::Mark(Me, TEXT("daily.day")) == Day;
	P.Fill({ L.X, Y }, { Room, 132 }, Ink, 12);
	if (bDrove)
	{
		const int32 Place = FRaceClub::Mark(Me, TEXT("daily.place"));
		static const TCHAR* Ends[] = { TEXT(""), TEXT("1st"), TEXT("2nd"), TEXT("3rd"), TEXT("4th"), TEXT("5th"), TEXT("6th"), TEXT("7th"), TEXT("8th") };
		P.Text(TEXT("Your best today"), { L.X + 24, Y + 14 }, EFont::Bold, 28);
		P.Text(Ends[FMath::Clamp(Place, 0, 8)], { L.X + 24, Y + 50 }, EFont::Sign, 48, Mustard);
		P.Text(FRaceClub::ClockText(FRaceClub::Number(Me, TEXT("marks"), TEXT("daily.time"))), { L.X + Room - 24, Y + 52 }, EFont::Black, 48, Cream, EAlign::Right);
	}
	else
	{
		P.Text(TEXT("60 for finishing, 60 more for winning"), { L.X + 24, Y + 20 }, EFont::Bold, 28);
		P.Text(TEXT("You haven't driven it yet"), { L.X + 24, Y + 66 }, EFont::ExtraBold, 31, Mustard);
	}
	Y += 150;
	P.Text(TEXT("Next one in ") + UntilTomorrow(), { L.X, Y }, EFont::Bold, 27);
	Go(P, bDrove ? TEXT("Race again") : TEXT("Race"), [this, Race] { Start(Race); });
}

void FRaceClubPage::PaintFree(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	if (!FRaceClub::IsCourseOpen(Menu.Me(), Own.Course)) Own.Course = Courses()[0].Name;
	const FVector2f At(Left, TopY), Size(W - 30 - Left, H - 30 - TopY), In = At + FVector2f(34, 30);
	P.Plate(EPlate::Rivets, At, Size);
	const float Wide = 700.f;
	const struct { const TCHAR* What; FString Is, More; } Rows[] = {
		{ TEXT("COURSE"), CourseTitle(Own.Course), FString() },
		{ TEXT("RULES"), Own.Rules().Title, Own.Rules().Line },
		{ TEXT("RIVALS"), Own.Speed().Title, Own.Speed().Line },
		{ TEXT("HOW MANY"), Own.Rivals == 7 ? FString(TEXT("All seven")) : FString::FromInt(Own.Rivals), Own.Rivals == 1 ? FString(TEXT("Cozy.")) : Own.Rivals == 7 ? FString(TEXT("They share one towel.")) : FString(TEXT("The others watch from the beach.")) } };
	const float Tall = (Size.Y - 60 - 3 * 18) / 4.f;
	for (int32 i = 0; i < 4; ++i)
	{
		const FName Is = Id(TEXT("Row"), i);
		const FVector2f A(In.X, In.Y + i * (Tall + 18)), S(Wide, Tall);
		if (Menu.On(Is)) P.FocusRing(A, S);
		P.Plate(EPlate::Navy, A, S);
		P.Text(Rows[i].What, A + FVector2f(Wide * .5f, 24), EFont::ExtraBold, 25, Mustard, EAlign::Center);
		Fit(P, Rows[i].Is, A + FVector2f(Wide * .5f, 56), Wide - 230, EFont::Sign, 42, Cream, EAlign::Center);
		if (!Rows[i].More.IsEmpty()) P.Wrapped(Rows[i].More, A + FVector2f(110, 118), Wide - 220, EFont::Bold, 26, Cream, 1.12f, EAlign::Center);
		Menu.Add(Is, A, S, [this, i] { Change(i, 1); }, false, .9f);
		for (const int32 Way : { -1, 1 })
		{
			const FVector2f B(Way < 0 ? A.X + 20 : A.X + Wide - 92, A.Y + Tall * .5f - 36);
			P.Piece(Way < 0 ? TEXT("arrow-left") : TEXT("arrow-right"), B, { 72, 72 });
			// On top of the row for the mouse, and no stop for keys: those use left and right on the row itself.
			if (Way < 0 && B.X < Menu.MouseAt.X && Menu.MouseAt.X < B.X + 72 && Menu.MouseAt.Y > B.Y && Menu.MouseAt.Y < B.Y + 72) Menu.Add(Is, A, S, [this, i] { Change(i, -1); }, false, .9f);
		}
	}
	const FVector2f L(In.X + Wide + 40, In.Y);
	const float Room = W - 30 - 34 - L.X;
	CourseShot(P, Own.Course, L, { Room, Room * .6f });
	const float Y = L.Y + Room * .6f + 26 + P.Wrapped(TEXT("No cup, no trophy. Just a race, and it pays like one."), L + FVector2f(0, Room * .6f + 26), Room, EFont::Bold, 30, Cream, 1.18f) + 22;
	// The same race for a friend: everything about it in one line.
	P.Text(TEXT("THIS RACE IN ONE LINE"), { L.X, Y }, EFont::ExtraBold, 24, Mustard);
	P.Fill({ L.X, Y + 34 }, { Room, 60 }, Ink, 10);
	Fit(P, Own.ToText(), { L.X + 18, Y + 48 }, Room - 36, EFont::Bold, 27);
	Go(P, TEXT("Pick a car"), [this] { FRaceStart S; S.For = ERaceFor::Free; S.Name = Own.Course; S.Setup = Own; Start(S); });
}

void FRaceClubPage::PaintCard(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const FVector2f At(Left, TopY), Size(W - 30 - Left, H - 30 - TopY), In = At + FVector2f(34, 26);
	P.Plate(EPlate::Rivets, At, Size);
	const TArray<FRaceRankRow>& Ranks = FRaceRankRow::All();
	const int32 Has = FRaceClub::Stamps(Me), Rank = FRaceClub::RankOf(Has);
	// The ranks, from the bottom up.
	const float Wide = 560.f, Row = (Size.Y - 52 - 64) / Ranks.Num();
	P.Text(TEXT("Ranks"), In, EFont::Sign, 40, Mustard);
	for (int32 i = 0; i < Ranks.Num(); ++i)
	{
		const FRaceRankRow& R = Ranks[i];
		const FVector2f A(In.X, In.Y + 64 + (Ranks.Num() - 1 - i) * Row);
		const bool bHere = i == Rank, bGot = i <= Rank;
		P.Fill(A, { Wide, Row - 8 }, bHere ? Mustard : Hex(0x0E1B28, bGot ? .5f : .25f), 12);
		const FLinearColor C = bHere ? Ink : bGot ? Cream : Hex(0xFBF0D0, .6f);
		Fit(P, R.Title, A + FVector2f(20, 10), Wide - 130, EFont::Sign, 32, C);
		P.Wrapped(R.Line, A + FVector2f(20, 52), Wide - 130, EFont::Bold, 24, C, 1.05f);
		P.Text(FString::FromInt(R.Stamps), A + FVector2f(Wide - 24, 12), EFont::Black, 38, C, EAlign::Right);
		P.Text(TEXT("ribbons"), A + FVector2f(Wide - 24, 54), EFont::Bold, 22, C, EAlign::Right);
	}
	// The shelf: every cup in every class.
	const FVector2f S(In.X + Wide + 40, In.Y);
	const float Room = W - 30 - 34 - S.X;
	P.Text(TEXT("Ducks"), S, EFont::Sign, 40, Mustard);
	const TArray<FRaceCupRow>& CupRows = FRaceCupRow::All();
	const TArray<FRaceClassRow>& Classes = FRaceClassRow::All();
	const float Cell = 92.f, CupHigh = 82.f;
	for (int32 k = 0; k < Classes.Num(); ++k) Fit(P, Classes[k].Title, { S.X + Room - (Classes.Num() - k - .5f) * 130.f, S.Y + 20 }, 122, EFont::ExtraBold, 24, Cream, EAlign::Center);
	for (int32 i = 0; i < CupRows.Num(); ++i)
	{
		const float Y = S.Y + 58 + i * CupHigh;
		P.Fill({ S.X, Y + CupHigh - 10 }, { Room, 8 }, Hex(0xC99B55), 3);
		Fit(P, CupRows[i].Title, { S.X + 6, Y + 26 }, Room - 410, EFont::ExtraBold, 30);
		for (int32 k = 0; k < Classes.Num(); ++k) Trophy(P, FRaceClub::Trophy(Me, CupRows[i].Name, Classes[k].Name), { S.X + Room - (Classes.Num() - k - .5f) * 130.f - Cell * .42f, Y - 4 }, Cell * .84f);
	}
	// Times: the race between the maps and the time trial.
	float Y = S.Y + 58 + CupRows.Num() * CupHigh + 20;
	P.Text(TEXT("Times"), { S.X, Y }, EFont::Sign, 40, Mustard);
	P.Text(TEXT("In a race"), { S.X + Room - 300, Y + 18 }, EFont::ExtraBold, 24, Cream, EAlign::Right); P.Text(TEXT("Time trial"), { S.X + Room - 90, Y + 18 }, EFont::ExtraBold, 24, Cream, EAlign::Right);
	Y += 54;
	const float Line = (H - 30 - 26 - 46 - Y) / Courses().Num();
	for (const FRaceTrackRow& T : Courses())
	{
		const float Race = RaceTime(T.Name), Trial = FRaceClub::TrialBest(Me, T.Name);
		Fit(P, T.Title, { S.X + 6, Y + 2 }, Room - 480, EFont::Bold, 27);
		P.Text(Race > 0.f ? FRaceClub::ClockText(Race) : FString(TEXT("-")), { S.X + Room - 300, Y }, EFont::Black, 29, Cream, EAlign::Right);
		P.Text(Trial > 0.f ? FRaceClub::ClockText(Trial) : FString(TEXT("-")), { S.X + Room - 90, Y }, EFont::Black, 29, Cream, EAlign::Right);
		if (const int32 M = FRaceClub::Medal(Me, T.Name)) Medal(P, M, { S.X + Room - 36, Y + Line * .5f + 2 }, FMath::Min(Line * .36f, 14.f));
		Y += Line;
	}
	P.Text(FString::Printf(TEXT("Races: %d   Won: %d   Cups: %d   Days: %d"), FRaceClub::Mark(Me, TEXT("count.races")), FRaceClub::Mark(Me, TEXT("count.wins")), FRaceClub::Mark(Me, TEXT("count.cups")), FRaceClub::Mark(Me, TEXT("count.days"))), { S.X, H - 30 - 26 - 30 }, EFont::ExtraBold, 27, Mustard);
}

/** Reading a record asks the save, so once for each visit is enough. */
float FRaceClubPage::RaceTime(FName Of)
{
	const FName Record = FRaceFeel::RecordOf(Of);
	if (const float* Is = Times.Find(Record)) return *Is;
	return Times.Add(Record, Menu.Me().RaceTime(Record));
}

void FRaceClubPage::PaintPrize(FPainter& P)
{
	// Nothing below can be pressed while the podium is up.
	Menu.Spots.Begin();
	const float W = Menu.W, H = Menu.H;
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .7f));
	const FVector2f Size(980, 920), At((W - Size.X) * .5f, 80);
	P.Plate(EPlate::Rivets, At, Size);
	Fit(P, PrizeTitle(*Won), At + FVector2f(Size.X * .5f, 26), Size.X - 80, EFont::Sign, 76, Mustard, EAlign::Center);
	P.Wrapped(PrizeText(*Won), At + FVector2f(60, 136), Size.X - 120, EFont::Bold, 31, Cream, 1.18f, EAlign::Center);
	Podium(P, *Won, Menu.Me().Loadout().Driver, At + FVector2f(60, 230), { Size.X - 120, 480 }, float(Menu.Now - WonAt));
	const FString N = TEXT("+") + Number(Won->Points);
	P.Text(N, At + FVector2f(330, 756), EFont::Black, 64, Mustard, EAlign::Right);
	Menu.Bolt(P, At + FVector2f(344, 768), 56);
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	Menu.Button(P, "Thanks", EPlate::Mustard, At + FVector2f(Size.X - 60 - 420, 756), { 420, 96 }, Won->Trophy ? TEXT("Put it on the shelf") : TEXT("Fine"), 32, [this] { const bool bShelf = Won->Trophy > 0; Won.Reset(); Menu.Sound(TEXT("ui_click"), 3); Show(bShelf ? Card : Cups); }, &Key);
}

void FRaceClubPage::Welcomed()
{
	bWelcome = false;
	FRaceClub::SetMark(Menu.Me(), TEXT("met"), 1);
	Menu.Me().Keep();
	Menu.Sound(TEXT("ui_click"), 3);
	Show(Cups);
}

TArray<TPair<FString, FString>> FRaceClubPage::WelcomeLines() const
{
	bool bRaced = false;
	for (const FRaceTrackRow& T : Courses()) bRaced |= Menu.Me().HasWonRace(T.Name);
	return {
		{ TEXT("Cups"), TEXT("A few races in a row. Every place brings points, and the best three get a trophy.") },
		{ TEXT("Time trials"), TEXT("Just you and the ghost of your best time. Medals for the quick.") },
		{ TEXT("Duels"), TEXT("One rival at a time, for garage points and bragging rights.") },
		{ TEXT("Courses"), bRaced ? TEXT("The races you've won and your best times came along. More courses open with every new map.") : TEXT("The first one is open. Every new map you reach brings its own course.") } };
}

void FRaceClubPage::PaintWelcome(FPainter& P)
{
	Menu.Spots.Begin();
	const float W = Menu.W, H = Menu.H;
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .7f));
	const FVector2f Size(1120, 850), At((W - Size.X) * .5f, 115);
	P.Plate(EPlate::Rivets, At, Size);
	Fit(P, TEXT("Welcome to the Race club"), At + FVector2f(Size.X * .5f, 30), Size.X - 100, EFont::Sign, 66, Mustard, EAlign::Center);
	P.Wrapped(WelcomeLine, At + FVector2f(60, 128), Size.X - 120, EFont::Bold, 32, Cream, 1.18f, EAlign::Center);
	float Y = At.Y + 200;
	for (const auto& L : WelcomeLines())
	{
		P.Plate(EPlate::Navy, { At.X + 50, Y }, { Size.X - 100, 110 });
		Fit(P, L.Key, { At.X + 82, Y + 34 }, 250, EFont::Sign, 34, Mustard);
		P.Wrapped(L.Value, { At.X + 350, Y + 20 }, Size.X - 100 - 330, EFont::Bold, 28, Cream, 1.15f);
		Y += 122;
	}
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	Menu.Button(P, "Thanks", EPlate::Mustard, { At.X + (Size.X - 520) * .5f, At.Y + Size.Y - 130 }, { 520, 96 }, TEXT("Show me the cups"), 34, [this] { Welcomed(); }, &Key);
}

// ---------------------------------------------------------------- hooked into the menus

void SMenuScreens::OpenRaceClub()
{
	if (!ClubPage) ClubPage = MakeShared<FRaceClubPage>(*this);
	ClubPage->Times.Reset();
	ClubPage->Won.Reset();
	ClubPage->Show(ClubPage->Tab);
	ClubPage->bWelcome = !FRaceClub::Mark(Me(), TEXT("met"));
	if (ClubPage->bWelcome) { Spots.ForgetButtons(); Spots.Focus("Thanks"); }
}
void SMenuScreens::RaceClub(FPainter& P) { if (ClubPage) ClubPage->Paint(P); }

/** The course of the race of the day, as long as nobody has driven it and the club isn't new. */
FString FRaceClubPage::DayWaits(const UProfile& P) { return FRaceClub::Mark(P, TEXT("met")) && !FRaceClub::DroveToday(P) ? CourseTitle(FRaceClub::DailyRace(FRaceClub::Today() + FRaceClub::DayOff).Setup.Course) : FString(); }

FString FRaceClubPage::News(const UProfile& P)
{
	const FRaceCupRun Run = FRaceClub::Run(P);
	if (Run.IsOn()) return FRaceCupRow::Of(Run.Cup)->Title + (Run.IsOver() ? FString(TEXT(": your prize waits")) : FString::Printf(TEXT(": race %d of %d"), Run.Done + 1, FRaceCupRow::Of(Run.Cup)->Legs.Num()));
	if (const FString Day = DayWaits(P); !Day.IsEmpty()) return TEXT("Today: ") + Day;
	return TEXT("Cups, time trials and duels");
}
