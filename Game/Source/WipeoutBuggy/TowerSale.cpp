// Normal rounds. The share and the exact amount are visible before either button can remove a tower.
#include "TowerSale.h"
#include "BuildUndo.h"
#include "Endless.h"
#include "GameData.h"
#include "GameSettings.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"

using namespace Sign;

void SRoundScreens::SwitchGoalWallet()
{
	FGameSettings::Get().Set("goalwallet", !ARoundGame::bGoalsTakeXp, Round->GetWorld());
	Round->Noise2D("Click");
}

void SRoundScreens::WalletSwitch(const FPainter& P, FVector2f At, float Width)
{
	const bool On = ARoundGame::bGoalsTakeXp;
	const FVector2f Size(Width, 52);
	const FLinearColor C = On ? Mustard : Hex(0x53FFCE);
	P.Outlined(At, Size, Ink, 12, 2, Spots.Is("GoalWallet") ? Cream : C);
	const float KW = P.Key(FGameSettings::Get().Hint(EAct::Wallet), At + FVector2f(9, 9), .75f);
	const FString S = On ? TEXT("Goals use tower + your XP") : TEXT("Goals use tower XP only");
	const float Px = 23.f * FMath::Min(1.f, (Width - KW - 85.f) / FMath::Max(1.f, Measure(S, Font(EFont::Black, 23)).X));
	P.Text(S, At + FVector2f(KW + 19, 24.f - Px * .55f), EFont::Black, Px, C);
	P.Fill(At + FVector2f(Width - 54, 14), { 43, 24 }, On ? Mustard : NavyLight, 12);
	P.Circle(At + FVector2f(Width - (On ? 23.f : 42.f), 26), 9.f, Cream, 1.5f, Ink);
	Spots.Add({ "GoalWallet", At, Size, [this] { SwitchGoalWallet(); }, true });
}

bool SRoundScreens::SellButton(const FPainter& P, FVector2f At, float Width)
{
	if (!Chosen.IsValid() || bGroup) return false;
	const FTowerSale Sale = FTowerSale::Quote(*Round, *Chosen);
	if (!Sale.First) return false;
	const FVector2f Size(Width, 52);
	const bool On = Spots.Is("Sell");
	P.Outlined(At, Size, On ? NavyLight : Ink, 12, 2, On ? Mustard : NavyLight);
	const bool Compact = Width < 200;
	const float KW = Compact ? 0.f : P.Key(FGameSettings::Get().Hint(EAct::Sell), At + FVector2f(12, 9), .75f);
	const FString S = FString::Printf(TEXT("Sell%s  %s XP"), Sale.Whole ? TEXT(" pair") : TEXT(""), *Number(Sale.Refund));
	const float Px = 24.f * FMath::Min(1.f, (Width - KW - (Compact ? 13.f : 42.f)) / FMath::Max(1.f, Measure(S, Font(EFont::ExtraBold, 24)).X));
	P.Text(S, At + FVector2f((Width + KW) * .5f, 24.f - Px * .55f), EFont::ExtraBold, Px, Cream, EAlign::Center);
	Spots.Add({ "Sell", At, Size, [this] { AskSale(); }, true });
	return true;
}

void SRoundScreens::AskSale()
{
	if (!Chosen.IsValid() || bGroup || Selling()) return;
	const FTowerSale Sale = FTowerSale::Quote(*Round, *Chosen);
	if (!Sale.First) { Shake("Sell"); return; }
	SaleTarget = Chosen; SaleQuote = Sale.Refund;
	// The old page's buttons capture the chosen actor. A second click before paint must never hit them.
	Spots.Begin(); Spots.End(); Spots.Focus("CancelSale");
	Round->Noise2D("Click");
}

void SRoundScreens::CancelSale()
{
	SaleTarget.Reset();
	Spots.Begin(); Spots.End(); Spots.Focus("Sell");
}

void SRoundScreens::ConfirmSale()
{
	if (!Selling()) return;
	AEndless* Ledger = AEndless::Of(Round);
	const FTowerSale Sale = FTowerSale::Quote(*Round, *Chosen);
	if (!Ledger || !Sale.First || Sale.Refund != SaleQuote) { CancelSale(); Shake("Sell"); return; }
	const FString Name = (Sale.Whole ? Sale.Whole : Sale.First)->Info->DisplayName;
	const int32 Site = int32(Sale.First->Site - Round->Map().Sites.GetData());
	auto Prior = Purchases.Before(*Round, FBuildUndo::EAction::Sell, *Sale.First);
	if (!Ledger->SellInBuild(*Sale.First, SaleQuote)) { CancelSale(); return; }
	Purchases.Done(MoveTemp(Prior));
	Goodbye = FString::Printf(TEXT("%s went on holiday!   +%s XP"), *Name, *Number(Sale.Refund));
	SoldAt = Now;
	SaleTarget.Reset(); Chosen.Reset(); Growing.Reset();
	bAllTiers = bReturnQuick = bGroup = bHeld = bCentre = bFollow = bOver = false;
	Pad = INDEX_NONE; Pick = NAME_None;
	TowerButtons.Reset();
	Spots.Begin(); Spots.End();
	Spots.Focus(FName(*FString::Printf(TEXT("Pad%d"), Site)));
	if (bOverview) MeasureMap();
}

void SRoundScreens::SalePrompt(const FPainter& P)
{
	Spots.Begin(); // only the two choices below receive input while the question is open
	const FTowerSale Sale = FTowerSale::Quote(*Round, *Chosen);
	if (!Sale.First || Sale.Refund != SaleQuote) { CancelSale(); return; }
	const ATowerActor& Show = Sale.Whole ? *Sale.Whole : *Sale.First;
	const FVector2f At((W - 770) * .5f, (H - 392) * .5f);
	P.Fill({ 0, 0 }, { W, H }, Ink.CopyWithNewOpacity(.42f));
	P.Plate(EPlate::Navy, At, { 770, 392 });
	PanelFigure(P, TowerPicture(Show), At + FVector2f(107, 233), { 147, 188 });
	const FString Title = FString::Printf(TEXT("Sell %s?"), *Show.Info->DisplayName);
	const float Px = 34.f * FMath::Min(1.f, 530.f / FMath::Max(1.f, Measure(Title, Font(EFont::Sign, 34)).X));
	P.Text(Title, At + FVector2f(210, 32), EFont::Sign, Px);
	P.Text(FString::Printf(TEXT("+%s XP"), *Number(Sale.Refund)), At + FVector2f(210, 87), EFont::Sign, 41, Mustard);
	P.Text(FString::Printf(TEXT("%d%% of the %s XP you paid"), FMath::RoundToInt(AEndless::SalePercent), *Number(Sale.Paid)),
		At + FVector2f(210, 150), EFont::ExtraBold, 25);
	FString Loss;
	if (Sale.Second) Loss = Sale.First->Info->DisplayName + TEXT(" and ") + Sale.Second->Info->DisplayName + TEXT(" both go. ");
	if (Sale.Vault) Loss += FString::Printf(TEXT("Vault returns another %s XP. "), *Number(Sale.Vault));
	if (Sale.bFree) Loss += TEXT("Unused free upgrade lost. ");
	if (Sale.bGoal) Loss += TEXT("Goals removed. ");
	Loss += TEXT("Tower savings are lost.");
	if (!FBuildUndo::bEnabled) Loss += TEXT(" No undo.");
	P.Wrapped(Loss, At + FVector2f(210, 193), 514, EFont::Bold, 22, Cream, 1.06f);
	const auto Button = [&](FName Id, float X, EPlate Kind, FKeyName Key, const FString& S, TFunction<void()> Act)
	{
		const FVector2f A = At + FVector2f(X, 284), Size(335, 76);
		if (Spots.Is(Id)) P.FocusRing(A, Size, 13);
		P.Plate(Kind, A, Size);
		const float KW = P.Key(Key, A + FVector2f(16, 17), .9f);
		P.Text(S, A + FVector2f(28 + KW, 20), EFont::ExtraBold, 26, Kind == EPlate::Cream ? Ink : Cream);
		Spots.Add({ Id, A, Size, MoveTemp(Act), true });
	};
	Button("CancelSale", 34, EPlate::Cream, FGameSettings::Get().Hint(EAct::Back), TEXT("Keep tower"), [this] { CancelSale(); });
	Button("ConfirmSale", 400, EPlate::Red, FGameSettings::Get().Hint(EAct::Sell), TEXT("Confirm sale"), [this] { ConfirmSale(); });
}
