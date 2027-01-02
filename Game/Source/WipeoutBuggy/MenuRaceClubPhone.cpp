// The race club's page for fingers. The same six parts as in MenuRaceClub.cpp on a sheet of 820 instead of 1080, so no letter is smaller than on the phone's other pages.
#include "MenuRaceClub.h"
#include "Barefoot.h"
#include "MenuScreens.h"
#include "RaceClubSigns.h"

using namespace Sign;
using namespace ClubSigns;
using namespace ClubParts;

namespace
{
	constexpr float Rim = 16.f, RailWide = 250.f, PageX = Rim + RailWide + 18.f, PageTop = 96.f, PhoneList = 370.f, GoHigh = 92.f;
	/** The sheet on the right of a list: where it is, and where its contents start and end. */
	struct FSheet
	{
		FVector2f At, Size, In;
		float Room, GoY;
		FSheet(float W, float H, float X) : At(X, PageTop), Size(W - Rim - X, H - Rim - PageTop), In(At + FVector2f(26, 20)), Room(Size.X - 52), GoY(H - Rim - 22 - GoHigh) {}
	};
	constexpr float DetailX = PageX + PhoneList + 18.f;
}

void FRaceClubPage::PhoneGo(FPainter& P, const FString& Text, TFunction<void()> Act, EPlate Kind)
{
	Menu.Button(P, "Go", Kind, { Menu.W - Rim - 26 - 330 + Menu.ShakeOf("Go"), Menu.H - Rim - 22 - GoHigh }, { 330, GoHigh }, Text, 32, MoveTemp(Act));
}

void FRaceClubPage::PaintPhone(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	UProfile& Me = Menu.Me();
	Menu.Button(P, "Home", EPlate::Cream, { Rim, 12 }, { RailWide, 72 }, TEXT("Main menu"), 27, [this] { Menu.Press(EKeys::Escape); }, nullptr, true);
	P.Text(TEXT("Race club"), { W * .5f, 14 }, EFont::Sign, 50, Mustard, EAlign::Center, 6);
	const FString N = Number(FMath::RoundToInt(Menu.ShownPoints));
	const float NW = Measure(N, Font(EFont::Black, 42)).X;
	P.Plate(EPlate::Navy, { W - Rim - NW - 100, 14 }, { NW + 100, 68 });
	Menu.Bolt(P, { W - Rim - NW - 84, 23 }, 50);
	P.Text(N, { W - Rim - NW - 20, 22 }, EFont::Black, 42);

	const int32 Has = FRaceClub::Stamps(Me), Rank = FRaceClub::RankOf(Has);
	const TArray<FRaceRankRow>& Ranks = FRaceRankRow::All();
	const float CardHigh = 150.f, Gap = 10.f, High = (H - Rim - PageTop - CardHigh - Gap * TabCount) / TabCount;
	const FVector2f Friends(Rim, PageTop + Card * (High + Gap)); // above the card
	Menu.Button(P, "Together", EPlate::Teal, Friends, { RailWide, High }, TEXT("With friends"), 29, [this] { Menu.Sound(TEXT("ui_click"), 3); Menu.OpenTogether(); });
	for (int32 i = 0; i < TabCount; ++i)
	{
		const FName Is = Id(TEXT("Tab"), i);
		const bool bHere = i == Tab, bCard = i == Card;
		const FVector2f At(Rim, PageTop + (bCard ? i + 1 : i) * (High + Gap)), Size(RailWide, bCard ? CardHigh : High);
		const FLinearColor C = bHere ? Ink : Cream;
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(bHere ? EPlate::Mustard : EPlate::Navy, At, Size);
		if (!bCard) Fit(P, Tabs[i], At + FVector2f(20, High * .5f - 21), RailWide - 40, EFont::Sign, 29, C);
		else
		{
			const bool bTop = Rank + 1 >= Ranks.Num();
			const int32 From = Ranks[Rank].Stamps, To = bTop ? FRaceClub::MostStamps() : Ranks[Rank + 1].Stamps;
			P.Text(Tabs[i], At + FVector2f(20, 12), EFont::ExtraBold, 26, C);
			Fit(P, Ranks[Rank].Title, At + FVector2f(20, 44), RailWide - 40, EFont::Sign, 32, bHere ? Ink : Mustard);
			P.Bar(At + FVector2f(20, 90), { RailWide - 130, 30 }, float(Has - From) / FMath::Max(To - From, 1), bHere ? Red : Mustard, 8);
			P.Text(FString::Printf(TEXT("%d/%d"), Has, To), At + FVector2f(RailWide - 20, 86), EFont::ExtraBold, 29, C, EAlign::Right);
		}
		const bool bNews = i == Cups ? FRaceClub::Run(Me).IsOn() : i == Daily && !FRaceClub::DroveToday(Me);
		if (bNews) { P.Circle(At + FVector2f(RailWide - 18, 14), 17, Red, 4, Ink); P.Text(TEXT("!"), At + FVector2f(RailWide - 18, -3), EFont::Sign, 25, Cream, EAlign::Center); }
		Menu.Add(Is, At, Size, [this, i] { Menu.Sound(TEXT("ui_click"), 3); Show(i); }, true);
	}
	switch (Tab)
	{
	case Cups: PhoneCups(P); break;
	case Trials: PhoneTrials(P); break;
	case Duels: PhoneDuels(P); break;
	case Daily: PhoneDaily(P); break;
	case Free: PhoneFree(P); break;
	default: PhoneCard(P); break;
	}
	if (bWelcome) PhoneWelcome(P);
	else if (Won) PhonePrize(P);
}

void FRaceClubPage::PhoneCups(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const TArray<FRaceCupRow>& All = FRaceCupRow::All();
	const TArray<FRaceClassRow>& Classes = FRaceClassRow::All();
	const FRaceCupRun Run = FRaceClub::Run(Me);
	for (int32 i = 0; i < All.Num(); ++i) if (Menu.On(Id(TEXT("Cup"), i))) Cup = i;
	Cup = FMath::Clamp(Cup, 0, All.Num() - 1);
	const float Gap = 10.f, Tall = (H - Rim - PageTop - Gap * (All.Num() - 1)) / All.Num();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRaceCupRow& C = All[i];
		const FName Is = Id(TEXT("Cup"), i);
		const bool bOpen = FRaceClub::IsCupOpen(Me, C), bWaits = Run.Cup == C.Name;
		const FVector2f At(PageX, PageTop + i * (Tall + Gap)), Size(PhoneList, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Cup ? EPlate::Red : EPlate::Navy, At, Size);
		const FPainter Q = bOpen ? P : P.Faded(.6f);
		Fit(Q, C.Title, At + FVector2f(22, 12), PhoneList - 44, EFont::Sign, 32, i == Cup ? Cream : Mustard);
		P.Layer = Q.Layer;
		if (!bOpen)
		{
			Menu.Lock(P, At + FVector2f(44, Tall - 42), 42);
			Fit(P, TEXT("Needs a ") + FRaceCupRow::Of(C.Needs)->Title + TEXT(" duck"), At + FVector2f(76, Tall - 60), PhoneList - 96, EFont::Bold, 27);
		}
		else
		{
			Fit(P, bWaits ? Run.IsOver() ? FString(TEXT("Your prize!")) : FString::Printf(TEXT("%d of %d driven"), Run.Done, C.Legs.Num()) : FString::Printf(TEXT("%d races"), C.Legs.Num()), At + FVector2f(22, Tall - 58), 142, EFont::ExtraBold, 27, bWaits ? Mustard : Cream);
			for (int32 k = 0; k < Classes.Num(); ++k) Trophy(P, FRaceClub::Trophy(Me, C.Name, Classes[k].Name), At + FVector2f(PhoneList - 18 - (3 - k) * 60, Tall - 74), 60);
		}
		Menu.Add(Is, At, Size, [this, i] { Cup = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .8f);
	}

	const FRaceCupRow& C = All[Cup];
	const bool bWaits = Run.Cup == C.Name, bOpen = FRaceClub::IsCupOpen(Me, C);
	const FSheet S(W, H, DetailX);
	P.Plate(EPlate::Navy, S.At, S.Size);
	const float Shoes = 276.f;
	Fit(P, C.Title, S.In, S.Room - Shoes - 16, EFont::Sign, 46, Mustard);
	Barefoot::Button(Menu, P, { S.In.X + S.Room - Shoes, S.In.Y - 6 }, { Shoes, 68 }, "Races", C.Name);
	if (bWaits)
	{
		const bool bOver = Run.IsOver();
		const FString ClassName = FRaceClassRow::Of(Run.Class).Title;
		P.Text(bOver ? TEXT("All races driven, ") + ClassName : FString::Printf(TEXT("%d of %d races driven, %s"), Run.Done, C.Legs.Num(), *ClassName), S.In + FVector2f(0, 62), EFont::Bold, 28);
		const float TableTop = S.In.Y + 106, NextHigh = bOver ? 0.f : 112.f, Bottom = S.GoY - 18, TableEnd = Bottom - NextHigh - (bOver ? 0.f : 16.f);
		if (Run.Done > 0) Table(P, FRaceClub::Standings(Run), Me.Loadout().Driver, { S.In.X, TableTop }, { S.Room, TableEnd - TableTop });
		else PaintLegs(P, C, { S.In.X, TableTop + 6 }, S.Room, TableEnd - TableTop - 6, true);
		if (!bOver)
		{
			const FRaceCupRow::FLeg& Leg = C.Legs[Run.Done];
			const FRaceRuleRow& Rule = FRaceRuleRow::Of(Leg.Rule);
			const FVector2f L(S.In.X, Bottom - NextHigh);
			CourseShot(P, Leg.Course, L, { 186, NextHigh });
			Fit(P, TEXT("Next: ") + CourseTitle(Leg.Course), L + FVector2f(208, 4), S.Room - 208, EFont::Sign, 32, Mustard);
			P.Wrapped(Leg.Rule == "Classic" ? Rule.Line : Rule.Title + TEXT(": ") + Rule.Line, L + FVector2f(208, 48), S.Room - 208, EFont::Bold, 27, Cream, 1.08f);
			Menu.Button(P, "Drop", EPlate::Navy, { S.In.X, S.GoY + 6 }, { 230, GoHigh - 12 }, TEXT("Give up"), 28, [this] { Drop(); });
		}
		PhoneGo(P, bOver ? TEXT("Get your prize") : TEXT("To the start"), [this] { StartCup(); }, bOver ? EPlate::Mustard : EPlate::Red);
		return;
	}
	const float LegTop = S.In.Y + 62 + P.Wrapped(C.Line, S.In + FVector2f(0, 62), S.Room, EFont::Bold, 28, Cream, 1.12f) + 14;
	const float ClassHigh = 116.f, ClassY = S.GoY - 16 - ClassHigh;
	PaintLegs(P, C, { S.In.X, LegTop }, S.Room, ClassY - 8 - LegTop, bOpen);
	for (int32 k = 0; k < Classes.Num(); ++k)
	{
		const FRaceClassRow& K = Classes[k];
		const float Wide = (S.Room - 24) / 3.f;
		const FVector2f A(S.In.X + k * (Wide + 12), ClassY), Box(Wide, ClassHigh);
		const FName Is = Id(TEXT("Class"), k);
		if (Menu.On(Is)) P.FocusRing(A, Box);
		P.Plate(K.Name == Class ? EPlate::Mustard : EPlate::Navy, A, Box);
		const FLinearColor Color = K.Name == Class ? Ink : Cream;
		Fit(P, K.Title, A + FVector2f(18, 12), Wide - 36, EFont::Sign, 28, Color);
		P.Wrapped(K.Line, A + FVector2f(18, 48), Wide - 32, EFont::Bold, 25, Color, 1.02f);
		Menu.Add(Is, A, Box, [this, Name = K.Name] { Class = Name; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); });
	}
	if (!bOpen) { Menu.Lock(P, { S.In.X + 28, S.GoY + GoHigh * .5f }, 50); Fit(P, TEXT("Win a duck in the ") + FRaceCupRow::Of(C.Needs)->Title + TEXT(" first."), { S.In.X + 70, S.GoY + GoHigh * .5f - 20 }, S.Room - 70, EFont::ExtraBold, 31, Mustard); return; }
	// What it's worth, next to the button.
	const FRaceClassRow& Chosen = FRaceClassRow::Of(Class);
	const float Each = (S.Room - 330 - 14) / 3.f;
	for (int32 i = 1; i <= 3; ++i)
	{
		const FVector2f L(S.In.X + (i - 1) * Each, S.GoY + 15);
		Trophy(P, 4 - i, L, 60);
		Fit(P, Number(FMath::RoundToInt(C.Prize[i] * Chosen.Prize)), L + FVector2f(62, 10), Each - 68, EFont::Black, 34);
	}
	PhoneGo(P, TEXT("Start this cup"), [this] { StartCup(); });
}

void FRaceClubPage::PhoneTrials(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const int32 Count = Courses().Num();
	for (int32 i = 0; i < Count; ++i) if (Menu.On(Id(TEXT("Course"), i))) Course = i;
	Course = FMath::Clamp(Course, 0, Count - 1);
	const float Gap = 9.f, Tall = (H - Rim - PageTop - Gap * (Count - 1)) / Count;
	for (int32 i = 0; i < Count; ++i)
	{
		const FRaceTrackRow& T = Courses()[i];
		const FName Is = Id(TEXT("Course"), i);
		const bool bOpen = FRaceClub::IsCourseOpen(Me, T.Name);
		const FVector2f At(PageX, PageTop + i * (Tall + Gap)), Size(PhoneList, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Course ? EPlate::Red : EPlate::Navy, At, Size);
		const FVector2f Shot(84, Tall - 24);
		CourseShot(P, T.Name, At + FVector2f(14, 12), Shot, !bOpen);
		if (!bOpen) Menu.Lock(P, At + FVector2f(14, 12) + Shot * .5f, 44);
		const int32 Medals = FRaceClub::Medal(Me, T.Name);
		const float Room = PhoneList - 112 - (Medals ? 62 : 14);
		const float Lines = P.Faded(0.f).Wrapped(T.Title, { 0, 0 }, Room, EFont::Sign, 26, Cream, 1.02f);
		P.Wrapped(T.Title, At + FVector2f(112, (Tall - Lines) * .5f - 3), Room, EFont::Sign, 26, Cream, 1.02f);
		if (Medals) Medal(P, Medals, At + FVector2f(PhoneList - 40, Tall * .5f + 8), 22);
		Menu.Add(Is, At, Size, [this, i] { Course = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .75f);
	}
	const FRaceTrackRow& T = Courses()[Course];
	const bool bOpen = FRaceClub::IsCourseOpen(Me, T.Name);
	const FSheet S(W, H, DetailX);
	const float Best = FRaceClub::TrialBest(Me, T.Name);
	P.Plate(EPlate::Navy, S.At, S.Size);
	Fit(P, T.Title, S.In, S.Room, EFont::Sign, 46, Mustard);
	const float Y = S.In.Y + 62 + P.Wrapped(TEXT("You and the road. Your best drive comes along under a bedsheet."), S.In + FVector2f(0, 62), S.Room, EFont::Bold, 28, Cream, 1.12f) + 14;
	const float MedalY = S.GoY - 16 - 84, BestY = MedalY - 14 - 70;
	CourseShot(P, T.Name, { S.In.X, Y }, { S.Room, BestY - 14 - Y }, !bOpen);
	P.Fill({ S.In.X, BestY }, { S.Room, 70 }, Ink, 12);
	P.Text(TEXT("Your best"), { S.In.X + 22, BestY + 15 }, EFont::Sign, 31);
	P.Text(Best > 0.f ? FRaceClub::ClockText(Best) : FString(TEXT("Not driven yet")), { S.In.X + S.Room - 22, BestY + 10 }, EFont::Black, 41, Best > 0.f ? Mustard : Cream, EAlign::Right);
	const int32 Has = FRaceClub::Medal(Me, T.Name);
	for (int32 M = 3; M >= 1; --M)
	{
		const float Secs = FRaceClub::MedalSeconds(T.Name, M), X = S.In.X + (3 - M) * S.Room / 3.f;
		Medal(P, M, { X + 32, MedalY + 52 }, 25);
		P.Text(Secs > 0.f ? FRaceClub::ClockText(Secs) : FString(TEXT("-")), { X + 74, MedalY + 20 }, EFont::Black, 39);
		if (Has >= M) P.Piece(TEXT("check"), { X + S.Room / 3.f - 54, MedalY + 24 }, { 40, 40 });
	}
	if (bOpen) PhoneGo(P, TEXT("Pick a car"), [this] { Start(FRaceClub::TrialRace(Courses()[Course].Name)); });
	else { Menu.Lock(P, { S.In.X + 28, S.GoY + GoHigh * .5f }, 50); Fit(P, TEXT("Race here once, in a cup or on the way to a map."), { S.In.X + 70, S.GoY + GoHigh * .5f - 20 }, S.Room - 70, EFont::ExtraBold, 31, Mustard); }
}

void FRaceClubPage::PhoneDuels(FPainter& P)
{
	const float W = Menu.W, H = Menu.H;
	const UProfile& Me = Menu.Me();
	const TArray<FRaceDuelRow>& All = FRaceDuelRow::All();
	for (int32 i = 0; i < All.Num(); ++i) if (Menu.On(Id(TEXT("Duel"), i))) Duel = i;
	const float Gap = 9.f, Tall = (H - Rim - PageTop - Gap * (All.Num() - 1)) / All.Num();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRaceDuelRow& D = All[i];
		const FName Is = Id(TEXT("Duel"), i);
		const bool bOpen = FRaceClub::IsDuelOpen(Me, i), bBeaten = FRaceClub::HasBeaten(Me, D.Rival);
		const FVector2f At(PageX, PageTop + i * (Tall + Gap)), Size(PhoneList, Tall);
		if (Menu.On(Is)) P.FocusRing(At, Size);
		P.Plate(i == Duel ? EPlate::Red : EPlate::Navy, At, Size);
		Face(P, D.Rival, NAME_None, At + FVector2f(58, Tall * .5f), Tall * .4f, i == Duel, !bOpen);
		P.Text(bOpen ? D.Rival.ToString() : FString(TEXT("???")), At + FVector2f(110, Tall * .5f - 39), EFont::Sign, 30, i == Duel ? Cream : Mustard);
		Fit(P, CourseTitle(D.Course), At + FVector2f(110, Tall * .5f + 1), PhoneList - 110 - 76, EFont::Bold, 27);
		if (bBeaten) P.Piece(TEXT("check"), At + FVector2f(PhoneList - 66, Tall * .5f - 24), { 48, 48 });
		else if (!bOpen) Menu.Lock(P, At + FVector2f(PhoneList - 44, Tall * .5f), 44);
		else { P.Text(FString::FromInt(D.Stake), At + FVector2f(PhoneList - 56, Tall * .5f - 36), EFont::Black, 34, Cream, EAlign::Right); Menu.Bolt(P, At + FVector2f(PhoneList - 52, Tall * .5f - 32), 32); }
		Menu.Add(Is, At, Size, [this, i] { Duel = i; Menu.Sound(TEXT("ui_click"), 3); Menu.Spots.Focus("Go"); }, false, .7f);
	}
	const FRaceDuelRow& D = All[Duel];
	const bool bOpen = FRaceClub::IsDuelOpen(Me, Duel), bBeaten = FRaceClub::HasBeaten(Me, D.Rival);
	const FSheet S(W, H, DetailX);
	P.Plate(EPlate::Navy, S.At, S.Size);
	Fit(P, bOpen ? TEXT("You against ") + D.Rival.ToString() : FString(TEXT("Somebody is waiting")), S.In, S.Room, EFont::Sign, 46, Mustard);
	const float FaceR = 106.f, Cy = S.In.Y + 72 + FaceR;
	Face(P, D.Rival, NAME_None, { S.In.X + FaceR, Cy }, FaceR, true, !bOpen);
	const FString Says = bOpen ? bBeaten ? D.Won : D.Dare : FString(TEXT("Beat the one above me first."));
	const float Bx = S.In.X + FaceR * 2 + 44, Bw = S.In.X + S.Room - Bx, Bh = P.Faded(0.f).Wrapped(Says, { 0, 0 }, Bw - 52, EFont::ExtraBold, 33, Ink, 1.15f) + 48;
	const FVector2f Tip[3] = { { Bx - 30, Cy + 6 }, { Bx + 8, Cy - 22 }, { Bx + 8, Cy + 22 } };
	P.Plate(EPlate::Cream, { Bx, Cy - Bh * .5f }, { Bw, Bh });
	P.Shape(MakeArrayView(Tip, 3), Cream);
	P.Wrapped(Says, { Bx + 26, Cy - Bh * .5f + 20 }, Bw - 52, EFont::ExtraBold, 33, Ink, 1.15f);
	const float Y = Cy + FaceR + 24, Half = S.Room - 330 - 24;
	// The picture goes down to the bottom, beside the button.
	CourseShot(P, D.Course, { S.In.X, Y }, { Half, S.GoY + GoHigh - Y }, !bOpen);
	const FVector2f L(S.In.X + Half + 24, Y);
	Fit(P, CourseTitle(D.Course), L, 330, EFont::Sign, 32);
	P.Wrapped(FRaceRuleRow::Of("Duel").Line, L + FVector2f(0, 44), 330, EFont::Bold, 27, Cream, 1.1f);
	if (!bBeaten) { P.Text(FString::FromInt(D.Stake), L + FVector2f(0, 112), EFont::Black, 42, Mustard); const float X = Measure(FString::FromInt(D.Stake), Font(EFont::Black, 42)).X; Menu.Bolt(P, L + FVector2f(8 + X, 118), 38); P.Text(TEXT("for the first win"), L + FVector2f(58 + X, 121), EFont::Bold, 27); }
	else P.Wrapped(TEXT("You beat them. Once more?"), L + FVector2f(0, 112), 330, EFont::ExtraBold, 28, Mustard);
	if (bOpen) PhoneGo(P, TEXT("Race ") + D.Rival.ToString(), [this] { Start(FRaceClub::DuelRace(FRaceDuelRow::All()[Duel])); });
	else Menu.Lock(P, { S.In.X + S.Room - 36, S.GoY + GoHigh * .5f }, 56);
}

void FRaceClubPage::PhoneDaily(FPainter& P)
{
	const UProfile& Me = Menu.Me();
	const int32 Day = FRaceClub::Today() + FRaceClub::DayOff;
	const FRaceStart Race = FRaceClub::DailyRace(Day);
	const FRaceSetup& R = Race.Setup;
	const FRaceRuleRow& Rule = R.Rules();
	const FSheet S(Menu.W, Menu.H, PageX);
	P.Plate(EPlate::Navy, S.At, S.Size);
	const float ShotW = S.Room * .5f, ShotH = S.Size.Y - 42;
	CourseShot(P, R.Course, S.In, { ShotW, ShotH });
	if (!R.FixedCar.IsNone())
	{
		const float Big = 130.f;
		const FVector2f C = S.In + FVector2f(Big + 20, ShotH - Big - 20);
		P.Circle(C, Big + 11, Ink); P.Circle(C, Big + 4, Mustard); P.Circle(C, Big - 6, Teal);
		P.Image(CarIcon(R.FixedCar), C - FVector2f(Big, Big) * .92f, FVector2f(Big, Big) * 1.84f);
	}
	const FVector2f L(S.In.X + ShotW + 30, S.In.Y);
	const float Room = S.In.X + S.Room - L.X;
	P.Text(TEXT("TODAY, FOR EVERYBODY"), L, EFont::ExtraBold, 26, Mustard);
	Fit(P, CourseTitle(R.Course), L + FVector2f(0, 30), Room, EFont::Sign, 44);
	float Y = L.Y + 100;
	const auto Fact = [&](const TCHAR* What, const FString& Is, const FString& More)
	{
		P.Text(What, { L.X, Y }, EFont::ExtraBold, 26, Mustard);
		Fit(P, Is, { L.X, Y + 29 }, Room, EFont::Sign, 32);
		Y += 72;
		if (!More.IsEmpty()) Y += P.Wrapped(More, { L.X, Y }, Room, EFont::Bold, 27, Cream, 1.08f);
		Y += 14;
	};
	Fact(TEXT("RULES"), Rule.Title, Rule.Line);
	Fact(TEXT("YOUR CAR TODAY"), CarTitle(R.FixedCar), TEXT("The club lends it out, with every part."));
	const bool bDrove = FRaceClub::Mark(Me, TEXT("daily.day")) == Day;
	// Sits on the button, so a long line above has the room it needs.
	const float BoxHigh = 104.f, Box = FMath::Max(Y, S.GoY - 18 - BoxHigh);
	P.Fill({ L.X, Box }, { Room, BoxHigh }, Ink, 12);
	if (bDrove)
	{
		const int32 Place = FRaceClub::Mark(Me, TEXT("daily.place"));
		static const TCHAR* Ends[] = { TEXT(""), TEXT("1st"), TEXT("2nd"), TEXT("3rd"), TEXT("4th"), TEXT("5th"), TEXT("6th"), TEXT("7th"), TEXT("8th") };
		P.Text(TEXT("Your best today"), { L.X + 20, Box + 8 }, EFont::Bold, 27);
		P.Text(Ends[FMath::Clamp(Place, 0, 8)], { L.X + 20, Box + 40 }, EFont::Sign, 40, Mustard);
		P.Text(FRaceClub::ClockText(FRaceClub::Number(Me, TEXT("marks"), TEXT("daily.time"))), { L.X + Room - 20, Box + 42 }, EFont::Black, 42, Cream, EAlign::Right);
	}
	else
	{
		Fit(P, TEXT("60 for finishing, 60 more for winning"), { L.X + 20, Box + 14 }, Room - 40, EFont::Bold, 27);
		P.Text(TEXT("You haven't driven it yet"), { L.X + 20, Box + 54 }, EFont::ExtraBold, 29, Mustard);
	}
	P.Text(TEXT("Next one in"), { L.X, S.GoY + 12 }, EFont::Bold, 26);
	Fit(P, UntilTomorrow(), { L.X, S.GoY + 44 }, Room - 330 - 14, EFont::ExtraBold, 28);
	PhoneGo(P, bDrove ? TEXT("Race again") : TEXT("Race"), [this, Race] { Start(Race); });
}

void FRaceClubPage::PhoneFree(FPainter& P)
{
	if (!FRaceClub::IsCourseOpen(Menu.Me(), Own.Course)) Own.Course = Courses()[0].Name;
	const FSheet S(Menu.W, Menu.H, PageX);
	P.Plate(EPlate::Navy, S.At, S.Size);
	const float Wide = 610.f, Gap = 12.f, Tall = (S.Size.Y - 42 - 3 * Gap) / 4.f, Arrow = 96.f;
	const struct { const TCHAR* What; FString Is, More; } Rows[] = {
		{ TEXT("COURSE"), CourseTitle(Own.Course), FString() },
		{ TEXT("RULES"), Own.Rules().Title, Own.Rules().Line },
		{ TEXT("RIVALS"), Own.Speed().Title, Own.Speed().Line },
		{ TEXT("HOW MANY"), Own.Rivals == 7 ? FString(TEXT("All seven")) : FString::FromInt(Own.Rivals), FString() } };
	for (int32 i = 0; i < 4; ++i)
	{
		const FName Is = Id(TEXT("Row"), i);
		const FVector2f A(S.In.X, S.In.Y + i * (Tall + Gap)), Box(Wide, Tall);
		if (Menu.On(Is)) P.FocusRing(A, Box);
		P.Plate(EPlate::Navy, A, Box);
		const float Down = Rows[i].More.IsEmpty() ? Tall * .5f - 43 : 10.f;
		P.Text(Rows[i].What, A + FVector2f(Wide * .5f, Down), EFont::ExtraBold, 26, Mustard, EAlign::Center);
		Fit(P, Rows[i].Is, A + FVector2f(Wide * .5f, Down + 30), Wide - Arrow * 2 - 20, EFont::Sign, 36, Cream, EAlign::Center);
		if (!Rows[i].More.IsEmpty()) P.Wrapped(Rows[i].More, A + FVector2f(Arrow, Down + 78), Wide - Arrow * 2, EFont::Bold, 26, Cream, 1.02f, EAlign::Center);
		// A finger on the left third goes back, anywhere else goes on.
		const bool bBack = Menu.MouseAt.X < A.X + Wide * .33f;
		Menu.Add(Is, A, Box, [this, i, bBack] { Change(i, bBack ? -1 : 1); }, false, .9f);
		P.Piece(TEXT("arrow-left"), A + FVector2f(14, Tall * .5f - 38), { 76, 76 });
		P.Piece(TEXT("arrow-right"), A + FVector2f(Wide - 90, Tall * .5f - 38), { 76, 76 });
	}
	const FVector2f L(S.In.X + Wide + 26, S.In.Y);
	const float Room = S.In.X + S.Room - L.X, ShotHigh = Room * .56f;
	CourseShot(P, Own.Course, L, { Room, ShotHigh });
	const float Y = L.Y + ShotHigh + 16 + P.Wrapped(TEXT("No cup, no trophy. Just a race, and it pays like one."), L + FVector2f(0, ShotHigh + 16), Room, EFont::Bold, 28, Cream, 1.12f) + 14;
	P.Text(TEXT("THIS RACE IN ONE LINE"), { L.X, Y }, EFont::ExtraBold, 26, Mustard);
	P.Fill({ L.X, Y + 36 }, { Room, 58 }, Ink, 10);
	Fit(P, Own.ToText(), { L.X + 16, Y + 47 }, Room - 32, EFont::Bold, 27);
	PhoneGo(P, TEXT("Pick a car"), [this] { FRaceStart Race; Race.For = ERaceFor::Free; Race.Name = Own.Course; Race.Setup = Own; Start(Race); });
}

void FRaceClubPage::PhoneCard(FPainter& P)
{
	const UProfile& Me = Menu.Me();
	const FSheet S(Menu.W, Menu.H, PageX);
	P.Plate(EPlate::Navy, S.At, S.Size);
	const TArray<FRaceRankRow>& Ranks = FRaceRankRow::All();
	const int32 Rank = FRaceClub::RankOf(FRaceClub::Stamps(Me));
	// The ranks, from the bottom up. Only the one you have tells its line.
	const float Wide = 430.f, Top = S.In.Y + 54, Here = 128.f, Row = (S.At.Y + S.Size.Y - 22 - Top - Here) / FMath::Max(Ranks.Num() - 1, 1);
	P.Text(TEXT("Ranks"), S.In, EFont::Sign, 36, Mustard);
	P.Text(TEXT("ribbons"), S.In + FVector2f(Wide - 18, 12), EFont::Bold, 26, Cream, EAlign::Right);
	float Y = Top;
	for (int32 i = Ranks.Num() - 1; i >= 0; --i)
	{
		const FRaceRankRow& R = Ranks[i];
		const bool bHere = i == Rank, bGot = i <= Rank;
		const float High = bHere ? Here : Row;
		P.Fill({ S.In.X, Y }, { Wide, High - 8 }, bHere ? Mustard : Hex(0x0E1B28, bGot ? .5f : .25f), 12);
		const FLinearColor C = bHere ? Ink : bGot ? Cream : Hex(0xFBF0D0, .7f);
		const float Line = bHere ? 8.f : (Row - 8) * .5f - 22;
		Fit(P, R.Title, { S.In.X + 18, Y + Line }, Wide - 110, EFont::Sign, 30, C);
		P.Text(FString::FromInt(R.Stamps), { S.In.X + Wide - 18, Y + Line }, EFont::Black, 34, C, EAlign::Right);
		if (bHere) P.Wrapped(R.Line, { S.In.X + 18, Y + 50 }, Wide - 36, EFont::Bold, 27, C, 1.02f);
		Y += High;
	}
	const FVector2f A(S.In.X + Wide + 30, S.In.Y);
	const float Room = S.In.X + S.Room - A.X, Col = 112.f;
	const TArray<FRaceCupRow>& CupRows = FRaceCupRow::All();
	const TArray<FRaceClassRow>& Classes = FRaceClassRow::All();
	P.Text(TEXT("Ducks"), A, EFont::Sign, 36, Mustard);
	for (int32 k = 0; k < Classes.Num(); ++k) P.Wrapped(Classes[k].Title, { A.X + Room - (Classes.Num() - k) * Col, A.Y - 6 + (Measure(Classes[k].Title, Font(EFont::ExtraBold, 25)).X > Col ? 0.f : 15.f) }, Col, EFont::ExtraBold, 25, Cream, .98f, EAlign::Center);
	const float CupTop = A.Y + 60, TimesEnd = S.At.Y + S.Size.Y - 58, Line = (TimesEnd - CupTop - 56) / (CupRows.Num() * 1.45f + Courses().Num()), CupHigh = Line * 1.45f;
	for (int32 i = 0; i < CupRows.Num(); ++i)
	{
		const float At = CupTop + i * CupHigh;
		P.Fill({ A.X, At + CupHigh - 6 }, { Room, 5 }, Hex(0xC99B55), 2);
		Fit(P, CupRows[i].Title, { A.X + 4, At + CupHigh * .5f - 20 }, Room - Col * 3 - 16, EFont::ExtraBold, 29);
		for (int32 k = 0; k < Classes.Num(); ++k) Trophy(P, FRaceClub::Trophy(Me, CupRows[i].Name, Classes[k].Name), { A.X + Room - (Classes.Num() - k - .5f) * Col - CupHigh * .46f, At - 2 }, CupHigh * .92f);
	}
	Y = CupTop + CupRows.Num() * CupHigh + 8;
	P.Text(TEXT("Times"), { A.X, Y }, EFont::Sign, 36, Mustard);
	P.Text(TEXT("In a race"), { A.X + Room - 210, Y + 12 }, EFont::ExtraBold, 26, Cream, EAlign::Right); P.Text(TEXT("Time trial"), { A.X + Room - 46, Y + 12 }, EFont::ExtraBold, 26, Cream, EAlign::Right);
	Y += 48;
	for (const FRaceTrackRow& T : Courses())
	{
		const float Race = RaceTime(T.Name), Trial = FRaceClub::TrialBest(Me, T.Name);
		Fit(P, T.Title, { A.X + 4, Y }, Room - 340, EFont::Bold, 27);
		P.Text(Race > 0.f ? FRaceClub::ClockText(Race) : FString(TEXT("-")), { A.X + Room - 210, Y }, EFont::Black, 28, Cream, EAlign::Right);
		P.Text(Trial > 0.f ? FRaceClub::ClockText(Trial) : FString(TEXT("-")), { A.X + Room - 46, Y }, EFont::Black, 28, Cream, EAlign::Right);
		if (const int32 M = FRaceClub::Medal(Me, T.Name)) Medal(P, M, { A.X + Room - 20, Y + 20 }, 13);
		Y += Line;
	}
	Fit(P, FString::Printf(TEXT("Races: %d   Won: %d   Cups: %d   Days: %d"), FRaceClub::Mark(Me, TEXT("count.races")), FRaceClub::Mark(Me, TEXT("count.wins")), FRaceClub::Mark(Me, TEXT("count.cups")), FRaceClub::Mark(Me, TEXT("count.days"))), { A.X, S.At.Y + S.Size.Y - 52 }, Room, EFont::ExtraBold, 27, Mustard);
}

void FRaceClubPage::PhonePrize(FPainter& P)
{
	// Nothing below can be pressed while the podium is up.
	Menu.Spots.Begin();
	const float W = Menu.W, H = Menu.H;
	P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28, .7f));
	const FVector2f Size(980, H - Rim * 2), At((W - Size.X) * .5f, Rim);
	const float ButtonY = At.Y + Size.Y - 26 - GoHigh, Top = At.Y + 184;
	P.Plate(EPlate::Navy, At, Size);
	Fit(P, PrizeTitle(*Won), At + FVector2f(Size.X * .5f, 16), Size.X - 80, EFont::Sign, 64, Mustard, EAlign::Center);
	P.Wrapped(PrizeText(*Won), At + FVector2f(50, 104), Size.X - 100, EFont::Bold, 30, Cream, 1.12f, EAlign::Center);
	Podium(P, *Won, Menu.Me().Loadout().Driver, { At.X + 60, Top }, { Size.X - 120, ButtonY - 22 - Top }, float(Menu.Now - WonAt));
	const FString N = TEXT("+") + Number(Won->Points);
	P.Text(N, { At.X + 60, ButtonY + 8 }, EFont::Black, 60, Mustard);
	Menu.Bolt(P, { At.X + 74 + Measure(N, Font(EFont::Black, 60)).X, ButtonY + 20 }, 54);
	Menu.Button(P, "Thanks", EPlate::Mustard, { At.X + Size.X - 50 - 460, ButtonY }, { 460, GoHigh }, Won->Trophy ? TEXT("Put it on the shelf") : TEXT("Fine"), 32, [this] { const bool bShelf = Won->Trophy > 0; Won.Reset(); Menu.Sound(TEXT("ui_click"), 3); Show(bShelf ? Card : Cups); });
}

void FRaceClubPage::PhoneWelcome(FPainter& P)
{
	Menu.Spots.Begin();
	const float W = Menu.W, H = Menu.H;
	P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28, .7f));
	const FVector2f Size(1240, FMath::Min(H - Rim * 2, 788.f)), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Navy, At, Size);
	Fit(P, TEXT("Welcome to the Race club"), At + FVector2f(Size.X * .5f, 20), Size.X - 100, EFont::Sign, 58, Mustard, EAlign::Center);
	P.Text(WelcomeLine, At + FVector2f(Size.X * .5f, 100), EFont::Bold, 31, Cream, EAlign::Center);
	float Y = At.Y + 156;
	for (const auto& L : WelcomeLines())
	{
		P.Plate(EPlate::Teal, { At.X + 40, Y }, { Size.X - 80, 112 });
		Fit(P, L.Key, { At.X + 70, Y + 34 }, 240, EFont::Sign, 34, Mustard);
		const float Lines = P.Faded(0.f).Wrapped(L.Value, { 0, 0 }, Size.X - 80 - 320, EFont::Bold, 30, Cream, 1.1f);
		P.Wrapped(L.Value, { At.X + 330, Y + (112 - Lines) * .5f - 2 }, Size.X - 80 - 320, EFont::Bold, 30, Cream, 1.1f);
		Y += 122;
	}
	Menu.Button(P, "Thanks", EPlate::Mustard, { At.X + (Size.X - 520) * .5f, At.Y + Size.Y - 22 - GoHigh }, { 520, GoHigh }, TEXT("Show me the cups"), 34, [this] { Welcomed(); });
}
