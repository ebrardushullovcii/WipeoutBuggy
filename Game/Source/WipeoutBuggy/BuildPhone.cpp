// A tower's card on a phone: its two paths as two big halves, and one big button that buys the next step of the one that is lit. On a PC BuildCompare.cpp does this.
#include "RoundScreens.h"
#include "ClamAct.h"
#include "Endless.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "PathLines.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowerSale.h"
#include "TowerSquares.h"

using namespace Sign;

namespace
{
	/** One line that gets smaller instead of longer. */
	void OneLine(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C, EAlign Align = EAlign::Left)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		P.Text(S, At + FVector2f(0.f, Px * (1.f - K) * .6f), Face, Px * K, C, Align);
	}
	/** At most so many lines, smaller if it has to be. */
	void Lines(const FPainter& P, const FString& S, FVector2f At, float Room, float Px, int32 Most, const FLinearColor& C)
	{
		while (Px > 22.f && LineCount(S, Room, Font(EFont::Bold, Px)) > Most) Px -= 1.f;
		P.Wrapped(S, At, Room, EFont::Bold, Px, C, 1.08f, EAlign::Center);
	}
}

void SRoundScreens::PhoneCard(FPainter& P)
{
	ATowerActor& T = *Chosen;
	const FTowerInfo& Info = *T.Info;
	bGroup = false; // goals for many towers at once stay on the PC
	const ATowerActor* Whole = MergedTowers::Whole(*Round, T);
	const ATowerActor& Show = Whole ? *Whole : T;
	const int32 Purse = FClam::Purse(*Round);

	// On the side where the tower isn't, and it stays there.
	const FVector2f Size(FMath::Min(740.f, W * .42f), H - 28.f);
	if (!CompareArea.bIsValid)
	{
		FVector2f Body;
		bCardLeft = Project(Show.GetActorLocation(), Body) && Body.X > W * .5f;
	}
	const FVector2f At(bCardLeft ? 8.f : W - Size.X - 8.f, 14.f);
	CompareArea = FBox2f(At, At + Size);
	P.Plate(EPlate::Navy, At, Size);
	const float Wide = Size.X - 40.f, X = At.X + 20.f;
	const auto Button = [&](FName Id, FVector2f A, FVector2f Box, EPlate Kind, const FString& Text, const FString& Under, float Px, TFunction<void()> Act)
	{
		A.X += ShakeOf(Id);
		if (Spots.Is(Id)) P.FocusRing(A, Box, 16);
		P.Plate(Kind, A, Box);
		const FLinearColor C = Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream;
		const float Mid = A.Y + Box.Y * .5f - (Under.IsEmpty() ? 0.f : 22.f);
		OneLine(P, Text, { A.X + Box.X * .5f, Mid - Px * .7f }, Box.X - 36.f, EFont::Sign, Px, C, EAlign::Center);
		if (!Under.IsEmpty()) OneLine(P, Under, { A.X + Box.X * .5f, Mid + Px * .45f + 9.f }, Box.X - 36.f, EFont::ExtraBold, 31, C, EAlign::Center);
		if (Act) Spots.Add({ Id, A, Box, MoveTemp(Act), true });
	};

	OneLine(P, Show.Info->DisplayName, { X + 6.f, At.Y + 24.f }, Wide - 330.f, EFont::Sign, 42, Cream);
	// What there is to spend. The card may lie over the sign that says it.
	const FString Have = Number(Round->Xp);
	const float HaveX = At.X + Size.X - 142.f, HaveWide = FMath::Min(Measure(Have, Font(EFont::Black, 38)).X, 130.f);
	OneLine(P, Have, { HaveX, At.Y + 28.f }, 130.f, EFont::Black, 38, Cream, EAlign::Right);
	P.Piece(TEXT("xp-star"), { HaveX - HaveWide - 52.f, At.Y + 30.f }, { 44.f, 44.f });
	Button("Close", { At.X + Size.X - 124.f, At.Y + 14.f }, { 108.f, 78.f }, EPlate::Cream, TEXT("X"), FString(), 38, [this] { Close(); });
	if (!Whole)
	{
		// How well it did, as on the PC.
		const auto Earned = [this](const ATowerActor& A) { return Round->GetPhase() == ERoundPhase::Ready ? A.Earned - A.EarnedAtWaveStart : A.EarnedLastWave; };
		int32 Rank = 1, Total = 0;
		for (const ATowerActor* Other : Round->AllTowers()) if (Other && !MergedTowers::IsMerged(*Other)) { ++Total; Rank += Earned(*Other) > Earned(T); }
		if (Earned(T) > 0.f) OneLine(P, FString::Printf(TEXT("#%d of %d last wave"), Rank, Total), { X + 6.f, At.Y + 69.f }, Wide - 330.f, EFont::ExtraBold, 27, Hex(0x53FFCE));
	}
	// What the square under it adds. One line each.
	const auto Squares = [&](float Y)
	{
		if (!TowerSquares::bOn || !Show.Squares) return;
		for (int32 Kind = 0; Kind < TowerSquares::Kinds; ++Kind) if (TowerSquares::Has(Show, Kind))
		{
			TowerSquares::Draw(P, Kind, { X + 22.f, Y + 19.f }, 18);
			OneLine(P, TowerSquares::Says(Kind, Whole ? NAME_None : Info.Name), { X + 50.f, Y + 2.f }, Wide - 56.f, EFont::ExtraBold, 28, Cream);
			Y += 40.f;
		}
	};
	int32 SquareLines = 0;
	if (TowerSquares::bOn && Show.Squares) for (int32 Kind = 0; Kind < TowerSquares::Kinds; ++Kind) SquareLines += TowerSquares::Has(Show, Kind) ? 1 : 0;
	const float Top = At.Y + 106.f, Low = At.Y + Size.Y - 20.f, SmallHigh = 92.f, BuyHigh = 128.f, BuyY = Low - SmallHigh - 14.f - BuyHigh;

	// Below: sell, and save up for the step that is lit.
	const FTowerSale Sale = FTowerSale::Quote(*Round, T);
	const float Half = (Wide - 14.f) * .5f;
	const FVector2f Last(X, Low - SmallHigh);
	if (Sale.First) Button("Sell", Last, { Half, SmallHigh }, EPlate::Navy, TEXT("Sell"), FString::Printf(TEXT("+%s XP"), *Number(Sale.Refund)), 34, [this] { AskSale(); });

	if (Whole)
	{
		PanelFigure(P, TowerPicture(*Whole), { X + Wide * .5f, Top + 300.f }, { 300.f, 290.f });
		Lines(P, Whole->Info->What, { X + 20.f, Top + 324.f }, Wide - 40.f, 34, 4, Cream);
		Squares(Last.Y - 14.f - 40.f * SquareLines);
		return;
	}
	if (T.IsBroken())
	{
		PanelFigure(P, TowerPicture(T), { X + Wide * .5f, Top + 300.f }, { 300.f, 290.f });
		Lines(P, FString::Printf(TEXT("It's broken. Repair it here, or park beside it for %d seconds."), FMath::RoundToInt(Round->Rule("DriveRepairSeconds"))), { X + 20.f, Top + 324.f }, Wide - 40.f, 34, 3, Cream);
		Button("Fix", { X, BuyY }, { Wide, BuyHigh }, EPlate::Red, TEXT("Repair"), FString::Printf(TEXT("%d XP"), Round->RepairPrice(T)), 52, [this, &T] { BuyRepair(T); });
		return;
	}

	// Who it can become one with, and how far both are. Ready, the line is a button.
	ATowerActor* Mate = nullptr; FMergeInfo Recipe;
	const ATowerActor* Pair = MergedTowers::AllowedThisRound(*Round) ? MergedTowers::PreviewPair(*Round, T, Recipe) : nullptr;
	const bool bMerge = MergedTowers::Offered(*Round, T, Mate, Recipe);
	const auto NextOf = [&T](int32 Path) { return FMath::Min(T.Tier[Path] + 1, 6); };
	if (!T.CanUpgrade(SubPath) && T.CanUpgrade(1 - SubPath)) SubPath = 1 - SubPath;
	SubTier = NextOf(SubPath);

	const bool bPairLine = bMerge ? T.CanUpgrade(SubPath) : Pair && bMergeHints;
	const float PairHigh = bPairLine ? 96.f : 0.f, PairY = BuyY - 14.f - PairHigh, SquareY = PairY - (bPairLine ? 10.f : 0.f) - 40.f * SquareLines;
	const float PathHigh = SquareY - (SquareLines ? 8.f : 0.f) - Top;
	Squares(SquareY);
	for (int32 Path : { 0, 1 })
	{
		const int32 Next = NextOf(Path);
		const bool bOpen = T.CanUpgrade(Path), bLit = bOpen && SubPath == Path, bDone = T.Tier[Path] >= 6;
		const FUpgradeInfo& U = Info.Upgrades[Path][Next - 1];
		const FVector2f A(X + Path * (Half + 14.f), Top), Box(Half, PathHigh);
		const float Mid = A.X + Half * .5f;
		P.Outlined(A, Box, bLit ? NavyLight : Hex(0x16293A), 16, bLit ? 7.f : 3.f, bLit ? Mustard : Ink);
		const FPainter Q = bOpen || bDone ? P : P.Faded(.5f);
		OneLine(Q, FPathLines::DisplayName(Info.Paths[Path]), { Mid, A.Y + 14.f }, Half - 28.f, EFont::ExtraBold, 31, Foam, EAlign::Center);
		// How far it is: six steps, the next one glows.
		const float Dot = (Half - 36.f) / 6.f;
		for (int32 N = 1; N <= 6; ++N)
		{
			const FVector2f B(A.X + 18.f + (N - 1) * Dot, A.Y + 60.f);
			Q.Outlined(B, { Dot - 7.f, 26.f }, N <= T.Tier[Path] ? PathColor(Info.Name, Path) : N == Next && bOpen ? Mustard : Ink, 8, T.Goals[Path] == N ? 4.f : 2.f, T.Goals[Path] == N ? Purple : Ink);
		}
		// The picture takes whatever the words leave.
		const float MetersY = A.Y + PathHigh - 104.f, WordsY = MetersY - 158.f, Tall = FMath::Max(WordsY - (A.Y + 98.f), 60.f);
		PanelFigure(Q, TowerPicture(Info.Name, Path, Next), { Mid, WordsY - 4.f }, { FMath::Min(Half - 30.f, Tall * 1.1f), Tall });
		CompareMeters(Q, T, { A.X + 16.f, MetersY }, Path, bDone ? 6 : Next, Half - 32.f);
		// What it's good against, and how many of those come.
		if (const int32 Role = TowerSigns::Path(Info, Path); bPurpose && Role != INDEX_NONE)
		{
			TowerSigns::Draw(Q, Role, { A.X + 42.f, A.Y + 126.f }, 25);
			if (Forecast.Traffic[Role]) Q.Text(Number(Forecast.Traffic[Role]), { A.X + 42.f, A.Y + 152.f }, EFont::Black, 30, Cream, EAlign::Center, 4);
			if (const int32 Also = TowerSigns::Path(Info, Path, true); Also != INDEX_NONE) TowerSigns::Draw(Q, Also, { A.X + Half - 36.f, A.Y + 120.f }, 19);
		}
		OneLine(Q, bOpen || bDone ? U.DisplayName : FString(TEXT("Closed")), { Mid, WordsY + 4.f }, Half - 26.f, EFont::Sign, 35, bLit ? Mustard : Cream, EAlign::Center);
		Lines(Q, bDone ? FString(TEXT("Finished")) : bOpen ? T.UpgradeText(Path, Next) : FString(TEXT("The other path went past step 2.")), { A.X + 14.f, WordsY + 50.f }, Half - 28.f, 30, 3, Cream);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
		if (bOpen) Spots.Add({ Path ? FName("PathB") : FName("PathA"), A, Box, [this, Path, Next] { if (SubPath != Path) Round->Noise2D("Click"); ChooseTier(Path, Next); }, true });
	}

	const bool bOpen = T.CanUpgrade(SubPath);
	const int32 Due = bOpen && !T.bFree ? T.Missing(SubPath) : 0;
	const bool bPoor = Due > Purse, bWaits = T.IsKnockedOut();
	const FVector2f BuyAt(X, BuyY), BuySize(Wide, BuyHigh);
	if (bPairLine && !bMerge)
	{
		// Not yet: with whom, and what both still need.
		const FVector2f A(X, PairY), Box(Wide, PairHigh);
		P.Outlined(A, Box, Ink, 14, 2, Mustard);
		PanelFigure(P, MergedPicture(Recipe.Name), A + FVector2f(54, 89), { 92, 84 });
		OneLine(P, TEXT("Leads to: ") + Recipe.DisplayName, A + FVector2f(108, 9), Box.X - 270.f, EFont::ExtraBold, 31, Mustard);
		OneLine(P, FString::Printf(TEXT("%d/6 + %d/6"), FMath::Max(T.Tier[0], T.Tier[1]), FMath::Max(Pair->Tier[0], Pair->Tier[1])), A + FVector2f(Box.X - 16.f, 9), 140.f, EFont::Black, 31, Cream, EAlign::Right);
		OneLine(P, Pair->bTowed ? FString(TEXT("Set its partner down first")) : Pair->IsBroken() ? FString(TEXT("Repair its partner first")) : FString::Printf(TEXT("With %s, both to step 6"), *Pair->Info->DisplayName), A + FVector2f(108, 51), Box.X - 124.f, EFont::Bold, 29, Cream);
	}
	// From step 3 on only one path goes further, so it's said before it's bought.
	const bool bCloses = bOpen && !AEndless::BothPaths(Round) && T.Tier[SubPath] == 2 && T.Tier[1 - SubPath] <= 2;
	const FString Closes = bCloses ? FString::Printf(TEXT(", and %s ends at step 2"), *FPathLines::DisplayName(Info.Paths[1 - SubPath])) : FString();
	if (bMerge)
	{
		const int32 Fee = MergedTowers::Price(*Round);
		const bool bCan = Purse >= Fee;
		Button("Merge", bPairLine ? FVector2f(X, PairY) : BuyAt, bPairLine ? FVector2f(Wide, PairHigh) : BuySize, bCan ? EPlate::Mustard : EPlate::Off, TEXT("Merge: ") + Recipe.DisplayName, bCan ? FString::Printf(TEXT("%s XP, with %s"), *Number(Fee), *Mate->Info->DisplayName) : Number(Fee - Purse) + TEXT(" XP more"), bPairLine ? 38 : 46, [this, &T, Recipe] { MergeNow(T, Recipe); });
	}
	if (bMerge && !bPairLine) {}
	else if (!bOpen) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("All done"), FString(), 48, nullptr);
	else if (bWaits) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("Not right now"), T.bTowed ? TEXT("Set it down first") : FString(), 48, nullptr);
	else Button("Buy", BuyAt, BuySize, bPoor ? EPlate::Off : EPlate::Mustard, bPoor ? FString::Printf(TEXT("%s XP more"), *Number(Due - Purse)) : FString(TEXT("Buy")),
		bPoor ? FString::Printf(TEXT("It costs %s XP"), *Number(Due)) + Closes : (T.bFree ? FString(TEXT("Free")) : FString::Printf(TEXT("%s XP"), *Number(Due)) + (bBuildHelp && Due > Round->Xp ? FString::Printf(TEXT(", borrows %s"), *Number(Due - FMath::Max(0, Round->Xp))) : FString())) + Closes, bPoor ? 44.f : 56.f, [this, Path = SubPath] { BuyNext(Path); });

	if (bOpen && !T.bFree)
	{
		const bool bGoal = T.Goals[SubPath] == SubTier;
		Button("Goal", Last + FVector2f(Half + 14.f, 0.f), { Half, SmallHigh }, bGoal ? EPlate::Teal : EPlate::Navy, bGoal ? TEXT("Saving up") : TEXT("Save up"), FString::Printf(TEXT("%s XP saved"), *Number(FMath::FloorToInt(T.Bar))), 34,
			[this, &T, Path = SubPath, Tier = SubTier] { Round->ToggleGoal(T, Path, Tier); Round->Noise2D("Click"); });
	}
}
