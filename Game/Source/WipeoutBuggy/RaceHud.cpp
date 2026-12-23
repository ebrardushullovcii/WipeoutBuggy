#include "RaceHud.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"

// Plain text for now. The approved signs replace this once the driving and fighting are right.
void ARaceHud::DrawHUD()
{
	Super::DrawHUD();
	const ARaceGameMode* Mode = GetWorld()->GetAuthGameMode<ARaceGameMode>();
	const ARaceDirector* Race = Mode ? Mode->GetDirector() : nullptr;
	const FRacer* Me = Race ? Race->GetPlayer() : nullptr;
	if (!Me || !Canvas) return;
	const float K = Canvas->ClipY / 1080.f;
	UFont* F = GEngine->GetLargeFont();
	const auto Text = [&](const FString& S, float X, float Y, float Size, FLinearColor C) { DrawText(S, C, X * K, Y * K, F, Size * K); };
	Text(FString::Printf(TEXT("%d / %d"), Me->Place, Race->GetRacers().Num()), 40, 30, 5, FLinearColor::White);
	Text(FString::Printf(TEXT("%.1f s   %.0f m to go   style %d"), Race->GetClock(), FMath::Max(Race->GetTrack()->Length - Me->Spot.S, 0.f), Race->GetScore()), 700, 30, 2.4f, FLinearColor::White);
	Text(FString::Printf(TEXT("life %.0f  boost %.0f%%"), Me->Health, Me->State().Boost * 100), 40, 990, 3, FLinearColor::White);
	if (Me->Item != ERaceItem::None) Text(FRaceData::Get().Items[(int32)Me->Item].Title + TEXT(" (E)"), 1450, 990, 3, FLinearColor(1, .7f, .1f));
	if (Race->GetPhase() == ERacePhase::Count) Text(FString::Printf(TEXT("%d"), FMath::CeilToInt(-Race->GetClock())), 930, 300, 12, FLinearColor(1, .7f, .1f));
	else if (Race->GetClock() < 0.8f) Text(TEXT("GO!"), 850, 300, 12, FLinearColor::Green);
	if (Race->GetCallAge() < 1.9f) { Text(Race->GetCall(), 60, 690, 5, FLinearColor(1, .7f, .1f)); Text(Race->GetCallSub(), 60, 770, 2.6f, FLinearColor::White); }
	for (int32 i = 0; i < Race->GetFeed().Num(); ++i) Text(FString::Printf(TEXT("%s +%d"), *Race->GetFeed()[i].Text, Race->GetFeed()[i].Points), 1550, 90 + i * 45, 2.2f, FLinearColor::White);
	for (int32 i = 0; i < Race->GetWarnings().Num(); ++i) Text(FString::Printf(TEXT("! %s (%.0f)"), *Race->GetWarnings()[i].Tag, Race->GetWarnings()[i].Angle), 820, 850 + i * 45, 2.6f, FLinearColor::Red);
	if (Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > 1.2f)
	{
		Text(Me->Place == 1 ? TEXT("FIRST PLACE!") : *FString::Printf(TEXT("PLACE %d"), Me->Place), 1050, 150, 6, FLinearColor(1, .7f, .1f));
		float Y = 260;
		for (const FRaceResultLine& L : Race->GetResultLines()) { Text(FString::Printf(TEXT("%s  %d"), *L.Text, L.Points), 1050, Y, 2.6f, FLinearColor::White); Y += 50; }
		Text(FString::Printf(TEXT("Garage points +%d     Backspace: race again"), Race->GetGaragePoints()), 1050, Y + 20, 2.6f, FLinearColor::White);
	}
	if (Race->GetWipe() > 0.f) DrawRect(FLinearColor(0.75f, 0.95f, 1.f, Race->GetWipe()), 0, 0, Canvas->ClipX, Canvas->ClipY);
}
