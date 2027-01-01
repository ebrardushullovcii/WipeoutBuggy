#include "RoundScreens.h"
#include "BuildFraming.h"
#include "ClamAct.h"
#include "Crowd.h"
#include "Fingers.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Profile.h"
#include "RoundGame.h"
#include "TowerActor.h"

using namespace Sign;

namespace
{
	void Fit(const FPainter& P, const FString& S, FVector2f At, float Width, EFont Face, float Px, FLinearColor Color, EAlign Align = EAlign::Left)
	{
		const float Size = Px * FMath::Min(1.f, Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X * 1.04f));
		P.Text(S, At + FVector2f(0, (Px - Size) * .55f), Face, Size, Color, Align);
	}
}

void SRoundScreens::WaveBoard(const FPainter& P)
{
	if (!bForecast || !Forecast.Wave) return;
	const float Width = FMath::Min(1120.f, W - 655.f);
	const FVector2f At((W - Width) * .5f, -13.f);
	P.Plate(EPlate::Navy, At, { Width, 139 });
	const bool bRiders = bRiderForecast && Forecast.ExtraRiders > 0;
	Fit(P, FString::Printf(TEXT("Wave %d"), Forecast.Wave), At + FVector2f(23, bRiders ? 17 : 25), 206, EFont::Sign, bRiders ? 34 : 40, Mustard);
	Fit(P, Forecast.MainRoad != INDEX_NONE ? TEXT("Most at ") + Forecast.RoadName : Forecast.RoadName,
		At + FVector2f(24, bRiders ? 57 : 80), 208, EFont::ExtraBold, 26, Cream);
	if (bRiders)
	{
		const FString Note = Forecast.ExtraRiders == 1 ? TEXT("One extra rider possible") :
			TEXT("Up to ") + Number(Forecast.ExtraRiders) + TEXT(" extra riders");
		Fit(P, Note, At + FVector2f(24, 91), 208, EFont::ExtraBold, 22, Foam);
	}
	int32 Special = 0;
	for (const auto& Arrival : Forecast.Coming)
	{
		const auto& Enemy = FGameData::Get().Enemy(Arrival.Name);
		if (Enemy.bBoss || Enemy.bFlies) ++Special;
	}
	const int32 N = FMath::Min(Forecast.Coming.Num(), FMath::Max(Special, Forecast.Coming.Num() > 5 ? 4 : 5));
	const int32 Extra = Forecast.Coming.Num() - N;
	const float EdgeWidth = bBuildHelp ? 283.f : 222.f;
	const float Room = Width - EdgeWidth - 254.f - (Extra ? 84.f : 0.f);
	const float Gap = Room / FMath::Max(N, 1);
	if (Extra)
	{
		Fit(P, FString::Printf(TEXT("+%d"), Extra), At + FVector2f(Width - EdgeWidth - 52, 34), 68, EFont::Black, 31, Mustard, EAlign::Center);
		Fit(P, TEXT("more"), At + FVector2f(Width - EdgeWidth - 52, 72), 69, EFont::Bold, 22, Cream, EAlign::Center);
	}
	for (int32 I = 0; I < N; ++I)
	{
		const auto& Arrival = Forecast.Coming[I];
		const FVector2f A = At + FVector2f(240 + I * Gap, 30);
		const float Icon = FMath::Min(62.f, Gap * .46f);
		P.Image(EnemyIcon(Arrival.Name), A, { Icon, Icon });
		Fit(P, Number(Arrival.Many), A + FVector2f(Icon - 5, 23), Gap - Icon + 1, EFont::Black, 32, Cream);
		if (bPurpose) TowerSigns::Draw(P, TowerSigns::Enemy(Arrival.Name), A + FVector2f(Icon * .5f, 72.f), 18.f);
	}
	if (bBuildHelp && N == 1 && !Chosen.IsValid() && !bHeld && Pick.IsNone())
	{
		if (const UProfile* Me = UProfile::Get(Round))
		{
			const bool Place = Round->AllTowers().IsEmpty();
			const auto Lesson = Place ? UProfile::EBuildLesson::Place : UProfile::EBuildLesson::Select;
			if (!Me->KnowsBuild(Lesson))
			{
				const FString Hint = Place ? (P.bPad ? TEXT("Pick a tower, then press ") + FGameSettings::Get().Caption(EAct::Accept,true) + TEXT(" on the ground.") : FString(Fingers::Used() ? TEXT("Pick a tower, then tap the ground.") : TEXT("Pick a tower, then click the ground."))) :
					(P.bPad ? TEXT("Press ") + FGameSettings::Get().Caption(EAct::Accept,true) + TEXT(" on a tower to upgrade it.") : FString(Fingers::Used() ? TEXT("Tap a tower to upgrade it.") : TEXT("Click a tower to upgrade it.")));
				Fit(P, Hint, At + FVector2f(392, 54), Room - 159, EFont::ExtraBold, 24, Cream);
			}
		}
	}
	const FVector2f Edge = At + FVector2f(Width - EdgeWidth, 31);
	P.Fill(Edge, { 3, 78 }, NavyLight);
	const auto Upcoming = [&](int32 Wave, int32 Kind, float Y, const TCHAR* What)
	{
		if (bPurpose) TowerSigns::Draw(P, Kind, Edge + FVector2f(30, Y + 17), 17);
		const FString Line = !Wave ? FString::Printf(TEXT("%s -"), What) : !bBuildHelp ? FString::Printf(TEXT("%s %d"), What, Wave) :
			Wave == Forecast.Wave ? FString::Printf(TEXT("%s now"), What) : FString::Printf(TEXT("%s: wave %d"), What, Wave);
		Fit(P, Line, Edge + FVector2f(53, Y), EdgeWidth - 130, EFont::Black, 23, Cream);
	};
	Upcoming(Forecast.NextFlyers, TowerSigns::Flyers, 0, TEXT("Flyers"));
	Upcoming(Forecast.NextBoss, TowerSigns::Strong, 43, TEXT("Boss"));
	if (!Forecast.Boss.IsNone()) P.Image(EnemyIcon(Forecast.Boss), Edge + FVector2f(EdgeWidth - 78, 6), { 68, 68 });
}

void SRoundScreens::Census(const FPainter& P)
{
	if (!bCensus || !bPurpose || Fingers::Used()) return;
	const float Width = FMath::Min(655.f, W * .372f);
	const FVector2f At(W - Width - 24, H - 143);
	P.Plate(EPlate::Navy, At, { Width, 118 });
	const float Label = Width * .17f;
	if (bBuildHelp) Fit(P, TEXT("In range"), At + FVector2f(18, 13), Label - 21, EFont::Black, 21, Cream);
	Fit(P, Forecast.RoadName, At + FVector2f(18, bBuildHelp ? 38 : 21), Label - 21, EFont::Black, bBuildHelp ? 18 : 23, Cream);
	Fit(P, TEXT("Island"), At + FVector2f(18, 71), Label - 21, EFont::ExtraBold, 21, Foam);
	const float Gap = (Width - Label - 16.f) / float(TowerSigns::Count);
	for (int32 I = 0; I < TowerSigns::Count; ++I)
	{
		const FVector2f A = At + FVector2f(Label + I * Gap, 13);
		const FName Id = TowerSigns::Button(I);
		if (I == HoverRole) P.Outlined(A, { Gap - 3.f, 92 }, Ink, 12, 3, TowerSigns::Color(I));
		TowerSigns::Draw(P, I, A + FVector2f(Gap * .26f, 26), FMath::Min(24.f, Gap * .25f));
		Fit(P, Number(Forecast.Road[I]), A + FVector2f(Gap * .71f, 3), Gap * .4f, EFont::Black, 34, Cream, EAlign::Center);
		Fit(P, FString::Printf(TEXT("%s  %d"), TowerSigns::Name(I), Forecast.Island[I]), A + FVector2f(Gap * .49f, 55), Gap - 7.f, EFont::ExtraBold, 21, Foam, EAlign::Center);
		Spots.Add({ Id, A, { Gap - 3.f, 92 }, [] {}, true });
	}
}

float SRoundScreens::Tray(FPainter& P)
{
	const auto& Types = Round->TowerKinds();
	const int32 Purse = FClam::Purse(*Round);
	const bool bTouch = Fingers::Used();
	const int32 N = Types.Num(), Rows = TwoRows() ? 2 : 1, Across = FMath::Max(1, FMath::DivideAndRoundUp(N, Rows));
	const float Right = W - (bCensus && bPurpose && !bTouch ? FMath::Min(655.f, W * .372f) + 65.f : 42.f);
	const float Gap = 12.f, Width = FMath::Min(bTouch ? 330.f : 265.f, (Right - 22.f) / Across - Gap);
	const float Top = H - (bTouch ? 46.f : 24.f) - Rows * 121.f; // the phone's own bar is at the bottom
	for (int32 I = 0; I < N; ++I)
	{
		const FName Type = Types[I];
		const FTowerInfo* Info = FGameData::Get().Tower(Type);
		if (!Info) continue;
		const FName Id(*(TEXT("Card") + Type.ToString()));
		const FVector2f At(31 + (I % Across) * (Width + Gap) + ShakeOf(Id), Top + (I / Across) * 121.f);
		const bool ChosenCard = Pick == Type, Poor = Purse < Info->BuildXp;
		const FLinearColor C = ChosenCard && !Poor ? Ink : Cream;
		if (Spots.Is(Id) && (!bMouse || bOver)) P.FocusRing(At, { Width, 109 });
		P.Plate(Poor ? EPlate::Off : ChosenCard ? EPlate::Mustard : EPlate::Navy, At, { Width, 109 });
		const float ImageW = Width * .29f;
		PanelFigure(P, TowerPicture(Type, 0, 0), At + FVector2f(ImageW * .5f + 7, 98), { ImageW, 115 });
		const float Left = ImageW + 13.f;
		Fit(P, Info->DisplayName, At + FVector2f(Left, 10), Width - Left - 13.f, EFont::Sign, 22, C);
		const float Wide = Width - Left - (I < 10 && !P.bPad && !bTouch ? 44.f : 12.f);
		if (bPrices)
		{
			const FString Label = Poor ? Number(Info->BuildXp - Purse) + TEXT(" more") :
				bBuildHelp && Info->BuildXp > Round->Xp ? TEXT("Borrow ") + Number(Info->BuildXp - Round->Xp) : Number(Info->BuildXp);
			P.Fill(At + FVector2f(Left, 39), { Wide, 31 }, Poor ? Ink : Mustard, 7);
			const float Icon = Wide >= 86 ? 27.f : 0.f;
			if (Icon) P.Piece(TEXT("xp-star"), At + FVector2f(Left + 3, 41), { Icon, Icon });
			Fit(P, Label, At + FVector2f(Left + (Wide + Icon) * .5f, 40), Wide - Icon - 8, EFont::Black, 22, Poor ? Cream : Ink, EAlign::Center);
		}
		else
		{
			P.Piece(TEXT("xp-star"), At + FVector2f(Left, 40), { 27, 27 });
			Fit(P, Number(Info->BuildXp), At + FVector2f(Left + 30, 38), Width - Left - 61.f, EFont::Black, 24, C);
		}
		if (I < 10 && !P.bPad && !bTouch)
		{
			P.Fill(At + FVector2f(Width - 37, 43), { 26, 30 }, Ink, 6);
			Fit(P, FGameSettings::Get().Caption((EAct)((int32)EAct::Slot1 + I), false), At + FVector2f(Width - 24, 44), 25, EFont::Black, 21, Cream, EAlign::Center);
		}
		if (bPurpose) for (int32 Side : { 0, 1 }) TowerSigns::Draw(P, TowerSigns::Path(*Info, Side), At + FVector2f(Left + 14 + 33 * Side, 84), 14);
		Spots.Add({ Id, At, { Width, 109 }, [this, Type] { ChooseCard(Type); }, true, FVector2f(At.X + Width * .5f, H + 4000.f + (I / Across) * 300.f) });
	}
	return Top;
}

void SRoundScreens::Overview(FPainter& P)
{
	const bool bSold = !Chosen.IsValid() && Now - SoldAt < 2.2;
	const bool bUndo = Purchases.Available() && !bExtendSelection;
	// Keep Undo and its hit area above a card on either side, even with two tray rows.
	const FVector2f WalletAt(28.f + ShakeOf("Wallet"), bUndo ? 7.f : 26.f);
	P.Plate(EPlate::Navy, WalletAt, { 272, bUndo ? 61.f : 96.f });
	const float Star = bUndo ? 44.f : 61.f;
	P.Piece(TEXT("xp-star"), WalletAt + FVector2f(18, bUndo ? 8.f : 17.f), { Star, Star });
	Fit(P, Number(Round->Xp), WalletAt + (bUndo ? FVector2f(78, 4) : FVector2f(86, 12)), 169, EFont::Black, bUndo ? 42 : 55, Cream);
	if (bUndo)
	{
		const FVector2f A(28, 76), Size(272, 43);
		P.Outlined(A, Size, Navy, 12, 4, Spots.Is("Undo") ? Mustard : Ink);
		Fit(P, (Fingers::Used() ? FString() : FGameSettings::Get().Shortcut(EAct::Undo,P.bPad) + TEXT("   ")) + TEXT("Undo"), A + FVector2f(136, 6), 226, EFont::Black, 24, Cream, EAlign::Center);
		Spots.Add({ "Undo", A, Size, [this] { UndoBuild(); }, true });
	}
	if (bSold)
	{
		P.Plate(EPlate::Teal, { W * .5f - 320.f, 24.f }, { 640, 76 });
		Fit(P, Goodbye, { W * .5f, 42.f }, 575, EFont::Black, 28, Cream, EAlign::Center);
	}
	else if (!CardAlone() && !bPhoneAll) WaveBoard(P);
	const FKeyName Out = FGameSettings::Get().HintOnPage(EAct::Build, FGameSettings::Get().Hint(EAct::Back));
	const FVector2f Exit(W - 310, 26);
	if (Spots.Is("Leave")) P.FocusRing(Exit, { 285, 72 });
	P.Plate(EPlate::Cream, Exit, { 285, 72 });
	const float KW = P.Key(Out, Exit + FVector2f(16, 13));
	const bool bTouch = Fingers::Used(), bStep = bTouch && HasSomethingOpen();
	Fit(P, bStep ? TEXT("Close") : TEXT("Drive again"), Exit + (bTouch ? FVector2f(142.5f, 16) : FVector2f(28 + KW, 16)), 237 - KW, EFont::Sign, 28, Ink, bTouch ? EAlign::Center : EAlign::Left);
	Spots.Add({ "Leave", Exit, { 285, 72 }, [this, bStep] { if (bStep) Close(); else Round->SetBuilding(false); } });
	const float Top = CardAlone() || bPhoneAll ? H : Tray(P);
	if (Fingers::Used() && bPhoneAll && !Chosen.IsValid()) PhoneAll(P);
	else if (Fingers::Used() && !CardAlone() && Pick.IsNone() && Round->AllTowers().Num())
	{
		// Many at once. It stands under the way out, where nothing else is.
		const FVector2f A(W - 310, 112), Size(285, 84);
		P.Plate(EPlate::Teal, A, Size);
		P.Star(A + FVector2f(36, 42), 20, Mustard);
		Fit(P, TEXT("Auto-upgrade"), A + FVector2f(68, 12), 204, EFont::Sign, 26, Cream);
		Fit(P, TEXT("many at once"), A + FVector2f(68, 44), 204, EFont::ExtraBold, 25, Cream);
		Spots.Add({ "ManyAtOnce", A, Size, [this] { bPhoneAll = true; PhoneKind = NAME_None; GoalNoticeAt = -100.; GroupGoals[0] = GroupGoals[1] = 0; Pad = INDEX_NONE; bHeld = false; Round->Noise2D("Click"); }, true });
		if (!FGameSettings::Get().Num("autoseen") && !bSold)
		{
			// Once, when the first tower stands.
			const FString Says = TEXT("Tap your tower: it can upgrade itself while you drive.");
			const float Wide = Measure(Says, Font(EFont::ExtraBold, 30)).X + 110.f;
			const FVector2f B((W - Wide) * .5f, Top - (!TowerDetail.IsEmpty() && bDetailsBelow ? 150.f : 84.f)); // above what the picked tower says
			P.Plate(EPlate::Mustard, B, { Wide, 66 });
			P.Star(B + FVector2f(42, 33), 18, Purple);
			P.Text(Says, B + FVector2f(76, 14), EFont::ExtraBold, 30, Ink);
		}
	}
	Census(P);
	if (!TowerDetail.IsEmpty() && !Chosen.IsValid() && bDetailsBelow)
	{
		const float Width = FMath::Min(W - 60.f, Measure(TowerDetail, Font(EFont::Bold, 25)).X + 62.f);
		const FVector2f Bar((W - Width) * .5f, Top - 71.f);
		P.Plate(EPlate::Navy, Bar, { Width, 50 });
		Fit(P, TowerDetail, Bar + FVector2f(Width * .5f, 9), Width - 44.f, EFont::Bold, 25, Cream, EAlign::Center);
	}
	if (Chosen.IsValid() && !bExtendSelection) Compare(P);
}

void SRoundScreens::LandingCard(const FPainter& P) const
{
	const auto* Info = FGameData::Get().Tower(NearKind);
	if (Nearby < 0 || !Info || Pick.IsNone() || !SpotSays.Text.IsEmpty()) return;
	const FVector2f Size(351, bPurpose ? 175 : 105);
	// Stay below Drive again. Only cross to the other corner if the cursor itself enters that area.
	const bool Opposite = NearPoint.X > W - Size.X - 96.f && NearPoint.Y < 180.f + Size.Y;
	const FVector2f At(Opposite ? 26.f : W - Size.X - 26.f, 142.f);
	P.Outlined(At, Size, Ink, 21, 4, Cream);
	P.Outlined(At + FVector2f(7, 7), Size - FVector2f(14, 14), Nearby >= 45 ? Hex(0x215D36) : Nearby >= 20 ? Hex(0x956012) : Hex(0x913A29), 16, 3, Cream);
	P.Text(Number(Nearby), At + FVector2f(73, 14), EFont::Black, Nearby < 100 ? 62 : 50, Cream, EAlign::Center);
	P.Text(TEXT("of 100 surfers"), At + FVector2f(142, 22), EFont::Black, 24, Cream);
	P.Text(TEXT("pass here"), At + FVector2f(142, 51), EFont::Bold, 23, Cream);
	if (!bPurpose) return;
	P.Fill(At + FVector2f(25, 96), { 301, 2 }, Cream.CopyWithNewOpacity(.6f));
	for (int32 Path : { 0, 1 })
	{
		const FVector2f A = At + FVector2f(50 + Path * 123, 131);
		TowerSigns::Draw(P, TowerSigns::Path(*Info, Path), A, 23);
		const int32 Also = TowerSigns::Path(*Info, Path, true);
		if (Also != INDEX_NONE) TowerSigns::Draw(P, Also, A + FVector2f(42, 0), 19);
	}
	P.Text(TEXT("or"), At + FVector2f(111, 116), EFont::Black, 21, Cream);
	P.Text(TEXT("later"), At + FVector2f(253, 116), EFont::Black, 22, Cream);
}

void SRoundScreens::Landing(const FPainter& P, bool bSign)
{
	const int32 Lane = Forecast.MainRoad;
	if (!Round->Map().Roads.IsValidIndex(Lane) || !Forecast.LandingCount) return;
	const FRoad& Road = Round->Map().Roads[Lane];
	if (!bSign)
	{
		TArray<FVector2f> Points;
		const auto Flush = [&]
		{
			if (Points.Num() > 1)
			{
				P.Line(Points, Ink.CopyWithNewOpacity(.39f), 29.f);
				P.Line(Points, Hex(0xF66A29).CopyWithNewOpacity(.72f), 23.f);
			}
			Points.Reset();
		};
		for (int32 I = 0; I < Road.Points.Num(); I += 3)
		{
			const FVector2f A = Road.Points[I];
			FVector2f Screen;
			if (Project(FVector(A.X, A.Y, Round->Crowd()->RoadGround(Lane, float(I)) + 45.f), Screen)) Points.Add(Screen);
			else Flush();
		}
		Flush();
		return;
	}
	const FVector2f Beach = Road.At(0.f);
	FVector2f At;
	if (!Project(FVector(Beach.X, Beach.Y, Round->Crowd()->RoadGround(Lane, 0.f) + 45.f), At)) return;
	if (At.X < 0 || At.X > W || At.Y < 0 || At.Y > MapBottom() + 20) return;
	// Prefer the outward continuation of the road when its first few metres are already occupied.
	const FVector2f Where = At;
	const FBox2f Limits(FVector2f(65, 194), FVector2f(W - 65.f, MapBottom() - 65.f));
	TArray<FBox2f> Blocked;
	for (const FBox2f& Box : TagBoxes) Blocked.Add(FBox2f(Box.Min - FVector2f(56, 58), Box.Max + FVector2f(56, 58)));
	FVector2f In;
	const FVector2f Inland = Road.At(18.f);
	if (!SignRoom::IsFree(At, Blocked) && Project(FVector(Inland.X, Inland.Y, Round->Crowd()->RoadGround(Lane, 18.f)), In))
		At += (Where - In).GetSafeNormal() * 64.f;
	const FVector2f Want = At;
	if (!SignRoom::Nearest(Want, Limits, Blocked, At)) At = Where;
	TagBoxes.Add(FBox2f(At - FVector2f(55, 58), At + FVector2f(55, 58)));
	if (FVector2f::Distance(At, Where) > 50)
	{
		P.Line(TArray<FVector2f>{ Where, At }, Ink, 12);
		P.Line(TArray<FVector2f>{ Where, At }, Mustard, 6);
	}
	P.Circle(At, 52, Red, 7, Ink);
	P.Circle(At, 49, Red, 3, Cream);
	if (Forecast.Coming.Num()) P.Image(EnemyIcon(Forecast.Coming[0].Name), At - FVector2f(42, 58), { 84, 84 });
	const FString Many = Number(Forecast.LandingCount);
	const float Px = 34.f * FMath::Min(1.f, 95.f / FMath::Max(1.f, Measure(Many, Font(EFont::Black, 34)).X));
	P.Text(Many, At + FVector2f(0, 14), EFont::Black, Px, Cream, EAlign::Center, 4);
}
