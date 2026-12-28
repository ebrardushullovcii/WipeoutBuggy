#include "RoundScreens.h"
#include "BuildFraming.h"
#include "ClamAct.h"
#include "GameData.h"
#include "GameSettings.h"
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
	const float Width = FMath::Min(960.f, W - 675.f);
	const FVector2f At((W - Width) * .5f, -13.f);
	P.Plate(EPlate::Navy, At, { Width, 139 });
	Fit(P, FString::Printf(TEXT("Wave %d"), Forecast.Wave), At + FVector2f(23, 25), 206, EFont::Sign, 40, Mustard);
	Fit(P, Forecast.MainRoad != INDEX_NONE ? TEXT("Most at ") + Forecast.RoadName : Forecast.RoadName,
		At + FVector2f(24, 80), 208, EFont::ExtraBold, 26, Cream);
	const float Room = Width - 476.f;
	const int32 N = Forecast.Coming.Num();
	const float Gap = Room / FMath::Max(N, 1);
	for (int32 I = 0; I < N; ++I)
	{
		const auto& Arrival = Forecast.Coming[I];
		const FVector2f A = At + FVector2f(240 + I * Gap, 30);
		const float Icon = FMath::Min(58.f, Gap * .45f);
		P.Image(EnemyIcon(Arrival.Name), A, { Icon, Icon });
		Fit(P, Number(Arrival.Many), A + FVector2f(Icon, 5), Gap - Icon - 4, EFont::Black, 33, Cream);
		if (bPurpose) TowerSigns::Draw(P, TowerSigns::Enemy(Arrival.Name), A + FVector2f(Icon * .5f, 72.f), 15.f);
	}
	const FVector2f Edge = At + FVector2f(Width - 222.f, 31);
	P.Fill(Edge, { 3, 78 }, NavyLight);
	const auto Upcoming = [&](int32 Wave, int32 Kind, float Y, const TCHAR* What)
	{
		if (bPurpose) TowerSigns::Draw(P, Kind, Edge + FVector2f(30, Y + 17), 17);
		const FString Line = Wave ? FString::Printf(TEXT("%s %d"), What, Wave) : FString::Printf(TEXT("%s -"), What);
		Fit(P, Line, Edge + FVector2f(53, Y), 92, EFont::Black, 23, Cream);
	};
	Upcoming(Forecast.NextFlyers, TowerSigns::Flyers, 0, TEXT("Flyers"));
	Upcoming(Forecast.NextBoss, TowerSigns::Strong, 43, TEXT("Boss"));
	if (!Forecast.Boss.IsNone()) P.Image(EnemyIcon(Forecast.Boss), Edge + FVector2f(144, 6), { 68, 68 });
}

void SRoundScreens::Census(const FPainter& P)
{
	if (!bCensus || !bPurpose) return;
	const float Width = FMath::Min(655.f, W * .372f);
	const FVector2f At(W - Width - 24, H - 143);
	P.Plate(EPlate::Navy, At, { Width, 118 });
	const float Label = Width * .17f;
	Fit(P, Forecast.RoadName, At + FVector2f(18, 21), Label - 21, EFont::Black, 23, Cream);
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
	const int32 N = Types.Num(), Rows = N > 6 ? 2 : 1, Across = FMath::Max(1, FMath::DivideAndRoundUp(N, Rows));
	const float Right = W - (bCensus && bPurpose ? FMath::Min(655.f, W * .372f) + 65.f : 42.f);
	const float Gap = 12.f, Width = FMath::Min(265.f, (Right - 22.f) / Across - Gap);
	const float Top = H - 24.f - Rows * 121.f;
	for (int32 I = 0; I < N; ++I)
	{
		const FName Type = Types[I];
		const FTowerInfo* Info = FGameData::Get().Tower(Type);
		if (!Info) continue;
		const FName Id(*(TEXT("Card") + Type.ToString()));
		const FVector2f At(31 + (I % Across) * (Width + Gap) + ShakeOf(Id), Top + (I / Across) * 121.f);
		const bool ChosenCard = Pick == Type, Poor = FClam::Purse(*Round) < Info->BuildXp;
		const FLinearColor C = ChosenCard && !Poor ? Ink : Cream;
		if (Spots.Is(Id) && (!bMouse || bOver)) P.FocusRing(At, { Width, 109 });
		P.Plate(Poor ? EPlate::Off : ChosenCard ? EPlate::Mustard : EPlate::Navy, At, { Width, 109 });
		const float ImageW = Width * .29f;
		PanelFigure(P, TowerPicture(Type, 0, 0), At + FVector2f(ImageW * .5f + 7, 98), { ImageW, 115 });
		const float Left = ImageW + 13.f;
		Fit(P, Info->DisplayName, At + FVector2f(Left, 10), Width - Left - 13.f, EFont::Sign, 22, C);
		P.Piece(TEXT("xp-star"), At + FVector2f(Left, 40), { 27, 27 });
		Fit(P, Number(Info->BuildXp), At + FVector2f(Left + 30, 38), Width - Left - 61.f, EFont::Black, 24, C);
		if (I < 10 && !P.bPad)
		{
			P.Fill(At + FVector2f(Width - 37, 43), { 26, 30 }, Ink, 6);
			P.Text(Number((I + 1) % 10), At + FVector2f(Width - 24, 44), EFont::Black, 21, Cream, EAlign::Center);
		}
		if (bPurpose) for (int32 Side : { 0, 1 }) TowerSigns::Draw(P, TowerSigns::Path(*Info, Side), At + FVector2f(Left + 14 + 33 * Side, 84), 14);
		Spots.Add({ Id, At, { Width, 109 }, [this, Type] { ChooseCard(Type); }, true, FVector2f(At.X + Width * .5f, H + 4000.f + (I / Across) * 300.f) });
	}
	return Top;
}

void SRoundScreens::Overview(FPainter& P)
{
	const bool bSold = !Chosen.IsValid() && Now - SoldAt < 2.2;
	const FVector2f WalletAt(28.f + ShakeOf("Wallet"), 26);
	P.Plate(EPlate::Navy, WalletAt, { 272, 96 });
	P.Piece(TEXT("xp-star"), WalletAt + FVector2f(18, 17), { 61, 61 });
	Fit(P, Number(Round->Xp), WalletAt + FVector2f(86, 12), 169, EFont::Black, 55, Cream);
	if (bSold)
	{
		P.Plate(EPlate::Teal, { W * .5f - 320.f, 24.f }, { 640, 76 });
		Fit(P, Goodbye, { W * .5f, 42.f }, 575, EFont::Black, 28, Cream, EAlign::Center);
	}
	else WaveBoard(P);
	const FKeyName Out = FGameSettings::Get().HintOnPage(EAct::Build, { TEXT("Esc"), TEXT("B") });
	const FVector2f Exit(W - 310, 26);
	if (Spots.Is("Leave")) P.FocusRing(Exit, { 285, 72 });
	P.Plate(EPlate::Cream, Exit, { 285, 72 });
	const float KW = P.Key(Out, Exit + FVector2f(16, 13));
	Fit(P, TEXT("Drive again"), Exit + FVector2f(28 + KW, 16), 237 - KW, EFont::Sign, 28, Ink);
	Spots.Add({ "Leave", Exit, { 285, 72 }, [this] { Round->SetBuilding(false); } });
	const float Top = Tray(P);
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
