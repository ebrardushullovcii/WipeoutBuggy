// A tower's card on a phone: all steps of both paths to tap, what the tapped one does, and two buttons: buy it, or let the tower upgrade itself to there. On a PC BuildCompare.cpp does this.
// What the PC calls a goal is called auto-upgrade here.
#include "RoundScreens.h"
#include "ClamAct.h"
#include "Endless.h"
#include "GameData.h"
#include "GameSettings.h"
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
	int32 StepPrice(const ATowerActor& T, int32 Path, int32 N)
	{
		if (N == T.Tier[Path] + 1) return T.Price(Path);
		return ATowerActor::TierPrice[N - 1] >= 0.f ? FMath::RoundToInt(ATowerActor::TierPrice[N - 1]) : T.Info->Upgrades[Path][N - 1].XpCost;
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
	bGroup = bPhoneAll = false; // many at once have a page of their own, PhoneAll
	const ATowerActor* Whole = MergedTowers::Whole(*Round, T);
	const ATowerActor& Show = Whole ? *Whole : T;
	const int32 Purse = FClam::Purse(*Round);

	// On the side where the tower isn't, and it stays there.
	const FVector2f Size(FMath::Min(880.f, W * .5f), H - 28.f);
	if (!CompareArea.bIsValid)
	{
		FVector2f Body;
		bCardLeft = Project(Show.GetActorLocation(), Body) && Body.X > W * .5f;
	}
	const FVector2f At(bCardLeft ? 8.f : W - Size.X - 8.f, 14.f);
	CompareArea = FBox2f(At, At + Size);
	P.Plate(EPlate::Navy, At, Size);
	Spots.Add({ "PhoneCardPanel", At, Size, [] {}, true }); // a tap on the card never falls through to Undo, Leave, or towers behind it
	const float Wide = Size.X - 40.f, X = At.X + 20.f;
	const auto Button = [&](FName Id, FVector2f A, FVector2f Box, EPlate Kind, const FString& Text, const FString& Under, float Px, TFunction<void()> Act)
	{
		A.X += ShakeOf(Id);
		if (Spots.Is(Id)) P.FocusRing(A, Box, 16);
		P.Plate(Kind, A, Box);
		const FLinearColor C = Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream;
		const bool bLow = Box.Y < 96.f && !Under.IsEmpty(); // two lines in a low button: both a bit smaller, and neither on its edge
		if (bLow) Px = FMath::Min(Px, 30.f);
		const float Mid = A.Y + Box.Y * .5f - (Under.IsEmpty() ? 0.f : bLow ? 14.f : 19.f);
		if (!bLow && !Under.IsEmpty()) Px = FMath::Min(Px, 42.f);
		OneLine(P, Text, { A.X + Box.X * .5f, Mid - Px * .7f }, Box.X - 36.f, EFont::Sign, Px, C, EAlign::Center);
		if (!Under.IsEmpty()) OneLine(P, Under, { A.X + Box.X * .5f, Mid + Px * .45f + (bLow ? 2.f : 4.f) }, Box.X - 36.f, EFont::ExtraBold, bLow ? 27.f : 30.f, C, EAlign::Center);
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
	const float Top = At.Y + 106.f, Low = At.Y + Size.Y - 20.f, SmallHigh = 92.f, BuyHigh = 104.f, BuyY = Low - SmallHigh - 14.f - BuyHigh;

	// Below: sell it.
	const FTowerSale Sale = FTowerSale::Quote(*Round, T);
	const FVector2f Last(X, Low - SmallHigh);
	if (Sale.First) Button("Sell", Last, { 220.f, SmallHigh }, EPlate::Navy, TEXT("Sell"), FString::Printf(TEXT("+%s XP"), *Number(Sale.Refund)), 34, [this] { AskSale(); });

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
	// A new tower on the card, or one that got a step: the next step is what anybody wants to see first. After that it's what was tapped.
	if (const int32 Steps = T.Tier[0] * 10 + T.Tier[1]; PhoneFor != &T || PhoneSteps != Steps)
	{
		PhoneFor = &T; PhoneSteps = Steps;
		if (!T.CanUpgrade(SubPath) && T.CanUpgrade(1 - SubPath)) SubPath = 1 - SubPath;
		SubTier = NextOf(SubPath);
	}
	SubPath = FMath::Clamp(SubPath, 0, 1); SubTier = FMath::Clamp(SubTier, 1, 6);
	const int32 GoalNext = T.GoalPath();

	// ---- the steps of both paths, all of them to tap
	const bool bFull = Pair || bMerge || SquareLines; // more to say, so the steps are a little lower
	const float TitleHigh = bFull ? 36.f : 39.f, TileHigh = bFull ? 86.f : 98.f;
	float Y = Top - 4.f;
	for (int32 Path : { 0, 1 })
	{
		const int32 Goal = T.Goals[Path];
		float TitleX = X + 6.f;
		if (const int32 Role = TowerSigns::Path(Info, Path); bPurpose && Role != INDEX_NONE)
		{
			TowerSigns::Draw(P, Role, { TitleX + 17.f, Y + 18.f }, 17);
			TitleX += 44.f;
			if (Forecast.Traffic[Role]) { const FString Come = Number(Forecast.Traffic[Role]) + TEXT(" of these coming"); P.Text(Come, { X + Wide - 6.f, Y + 1.f }, EFont::ExtraBold, 27, Hex(0xC9D2D6), EAlign::Right); }
		}
		OneLine(P, FPathLines::DisplayName(Info.Paths[Path]), { TitleX, Y - 2.f }, Wide - 260.f, EFont::ExtraBold, 31, Foam);
		Y += TitleHigh;
		const float Tile = (Wide + 8.f) / 6.f;
		for (int32 N = 1; N <= 6; ++N)
		{
			const bool bOwn = N <= T.Tier[Path], bCan = T.CanReach(Path, N), bHere = SubPath == Path && SubTier == N, bPlan = Goal && N > T.Tier[Path] && N <= Goal;
			const FVector2f A(X + (N - 1) * Tile, Y), Box(Tile - 8.f, TileHigh);
			const FPainter Q = bOwn || bCan ? P : P.Faded(.42f);
			Q.Outlined(A, Box, bOwn ? Teal : bPlan ? Purple : NavyLight, 13, bHere ? 7.f : 3.f, bHere ? Mustard : Ink);
			Q.Text(FString::FromInt(N), A + FVector2f(Box.X * .5f, bFull ? 0.f : 5.f), EFont::Black, 44, Cream, EAlign::Center);
			if (bOwn) Q.Piece(TEXT("check"), A + FVector2f(Box.X * .5f - 16.f, TileHigh - 39.f), { 32.f, 32.f });
			else OneLine(Q, Number(StepPrice(T, Path, N)), A + FVector2f(Box.X * .5f, TileHigh - 40.f), Box.X - 14.f, EFont::ExtraBold, 28, Cream, EAlign::Center);
			P.Layer = FMath::Max(P.Layer, Q.Layer);
			if (bPlan) P.Star(A + FVector2f(Box.X - 20.f, 20.f), N == Goal ? 19.f : 12.f, Mustard);
			Spots.Add({ FName(*FString::Printf(TEXT("Tier%d"), Path * 10 + N)), A, Box, [this, Path, N] { Round->Noise2D("Click"); ChooseTier(Path, N); }, true });
		}
		Y += TileHigh + (bFull ? 6.f : 10.f);
	}

	// ---- from the bottom up: sell and who pays, the two buttons, what it's going to do, a merge, the square
	const float SellWide = 220.f, PayX = X + (Sale.First ? SellWide + 14.f : 0.f), PayWide = X + Wide - PayX;
	PayerSwitch(P, { PayX, Last.Y }, { PayWide, SmallHigh });
	const bool bPairLine = bMerge ? T.CanUpgrade(0) || T.CanUpgrade(1) : Pair && bMergeHints;
	const float BuyAtY = Last.Y - 12.f - BuyHigh, SaysY = BuyAtY - 52.f, PairHigh = bPairLine ? 64.f : 0.f, PairY = SaysY - PairHigh - (bPairLine ? 4.f : 0.f), SquareY = PairY - 40.f * SquareLines;
	Squares(SquareY);
	if (bPairLine && !bMerge)
	{
		// Not yet: with whom, and what both still need.
		const FVector2f A(X, PairY), Box(Wide, PairHigh);
		P.Outlined(A, Box, Ink, 14, 2, Mustard);
		PanelFigure(P, MergedPicture(Recipe.Name), A + FVector2f(38, 60), { 62, 56 });
		OneLine(P, FString::Printf(TEXT("%d/6 + %d/6"), FMath::Max(T.Tier[0], T.Tier[1]), FMath::Max(Pair->Tier[0], Pair->Tier[1])), A + FVector2f(Box.X - 14.f, 12), 130.f, EFont::Black, 29, Cream, EAlign::Right);
		OneLine(P, TEXT("Leads to ") + Recipe.DisplayName + (Pair->bTowed ? FString(TEXT(": set its partner down")) : Pair->IsBroken() ? FString(TEXT(": repair its partner")) : TEXT(", with ") + Pair->Info->DisplayName), A + FVector2f(78, 12), Box.X - 222.f, EFont::ExtraBold, 29, Mustard);
	}

	// ---- the step that was tapped
	{
		const float Tall = SquareY - 8.f - Y, MeterWide = 270.f, PictureWide = FMath::Min(Tall * .95f, 190.f);
		const FUpgradeInfo& U = Info.Upgrades[SubPath][SubTier - 1];
		P.Fill({ X, Y }, { Wide, Tall }, Hex(0x16293A), 14);
		PanelFigure(P, TowerPicture(Info.Name, SubPath, SubTier), { X + PictureWide * .5f + 6.f, Y + Tall - 8.f }, { PictureWide, Tall - 16.f });
		const float WordsX = X + PictureWide + 20.f, WordsWide = Wide - PictureWide - MeterWide - 46.f;
		const bool bTight = Tall < 150.f;
		OneLine(P, U.DisplayName, { WordsX, Y + (bTight ? 3.f : 10.f) }, bTight ? WordsWide : WordsWide + MeterWide, EFont::Sign, bTight ? 30.f : 34.f, Mustard);
		const FString What = T.UpgradeText(SubPath, SubTier);
		float Px = 29.f;
		while (Px > 21.f && LineCount(What, WordsWide, Font(EFont::Bold, Px)) * Px * 1.08f > Tall - (bTight ? 44.f : 64.f)) Px -= 1.f;
		P.Wrapped(What, { WordsX, Y + (bTight ? 41.f : 56.f) }, WordsWide, EFont::Bold, Px, Cream, 1.08f);
		CompareMeters(P, T, { X + Wide - MeterWide - 12.f, Y + (bTight ? (Tall - 92.f) * .5f : FMath::Max(52.f, (Tall - 96.f) * .5f + 14.f)) }, SubPath, SubTier, MeterWide);
	}

	// ---- what it's going to do by itself
	{
		FString Says = TEXT("Auto-upgrade: it buys its steps by itself while you drive.");
		if (Now - GoalNoticeAt < 4.) Says = GoalNotice;
		else if (GoalNext != INDEX_NONE)
		{
			const FString Steps = T.Goals[0] && T.Goals[1] ? FString::Printf(TEXT("%s to step %d, %s to step %d"), *FPathLines::DisplayName(Info.Paths[0]), T.Goals[0], *FPathLines::DisplayName(Info.Paths[1]), T.Goals[1]) : FString::Printf(TEXT("Upgrades itself to step %d"), T.Goals[GoalNext]);
			const int32 Has = FMath::FloorToInt(T.Bar);
			Says = Steps + FString::Printf(TEXT(". Next upgrade at %s XP"), *Number(T.Price(GoalNext))) + (Has > 0 ? FString::Printf(TEXT(" (has %s)"), *Number(Has)) : FString());
		}
		if (GoalNext != INDEX_NONE) P.Star({ X + 20.f, SaysY + 20.f }, 17, Mustard);
		OneLine(P, Says, { X + (GoalNext != INDEX_NONE ? 46.f : 6.f), SaysY + 2.f }, Wide - (GoalNext != INDEX_NONE ? 52.f : 12.f), EFont::ExtraBold, 30, GoalNext != INDEX_NONE ? Mustard : Hex(0xC9D2D6));
	}

	// ---- buy it, or let the tower do it
	const int32 Fee = MergedTowers::Price(*Round);
	const bool bCanMerge = Purse >= Fee;
	if (bMerge) Button("Merge", bPairLine ? FVector2f(X, PairY) : FVector2f(X, BuyAtY), { Wide, bPairLine ? PairHigh : BuyHigh }, bCanMerge ? EPlate::Mustard : EPlate::Off, TEXT("Merge: ") + Recipe.DisplayName,
		bCanMerge ? FString::Printf(TEXT("%s XP, with %s"), *Number(Fee), *Mate->Info->DisplayName) : Number(Fee - Purse) + TEXT(" XP more"), bPairLine ? 30 : 46, [this, &T, Recipe] { MergeNow(T, Recipe); });
	if (bMerge && !bPairLine) return;
	const bool bOwned = SubTier <= T.Tier[SubPath], bReach = T.CanReach(SubPath, SubTier), bStep = SubTier == T.Tier[SubPath] + 1 && T.CanUpgrade(SubPath), bIsGoal = !bOwned && T.Goals[SubPath] == SubTier;
	const float BuyWide = Wide * .42f, AutoWide = Wide - BuyWide - 12.f;
	const FVector2f BuyAt(X, BuyAtY), BuySize(BuyWide, BuyHigh), AutoAt(X + BuyWide + 12.f, BuyAtY), AutoSize(AutoWide, BuyHigh);
	// From step 3 on only one path goes further, so it's said before it's bought.
	const bool bCloses = bReach && !AEndless::BothPaths(Round) && SubTier > 2 && T.Tier[SubPath] <= 2 && T.Tier[1 - SubPath] <= 2;
	const FString Closes = bCloses ? FPathLines::DisplayName(Info.Paths[1 - SubPath]) + TEXT(" ends at step 2") : FString();
	if (bOwned) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("You have it"), FString(), 42, nullptr);
	else if (!bReach) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("Closed"), TEXT("The other path is past 2"), 42, nullptr);
	else if (!bStep) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("Buy"), FString::Printf(TEXT("Step %d comes first"), T.Tier[SubPath] + 1), 46, nullptr);
	else if (T.IsKnockedOut()) Button("Buy", BuyAt, BuySize, EPlate::Off, TEXT("Not right now"), T.bTowed ? TEXT("Set it down first") : FString(), 42, nullptr);
	else
	{
		const int32 Due = T.bFree ? 0 : T.Missing(SubPath);
		const bool bPoor = Due > Purse;
		const FString Pays = T.bFree ? FString(TEXT("Free")) : bPoor ? Number(Due - Purse) + TEXT(" XP more") : Number(Due) + TEXT(" XP") + (bBuildHelp && Due > Round->Xp ? FString::Printf(TEXT(", borrows %s"), *Number(Due - FMath::Max(0, Round->Xp))) : FString());
		Button("Buy", BuyAt, BuySize, bPoor ? EPlate::Off : EPlate::Mustard, TEXT("Buy"), Pays, 46, [this, Path = SubPath] { BuyNext(Path); });
	}
	if (bOwned || !bReach) Button("Goal", AutoAt, AutoSize, EPlate::Off, TEXT("Auto-upgrade"), TEXT("Tap a step that's still open"), 40, nullptr);
	else if (bIsGoal) Button("Goal", AutoAt, AutoSize, EPlate::Navy, TEXT("Stop auto-upgrade"), TEXT("Upgrades itself up to here"), 40, [this] { ToggleGoal(); });
	else
	{
		int32 All = 0;
		for (int32 N = T.Tier[SubPath] + 1; N <= SubTier; ++N) All += StepPrice(T, SubPath, N);
		Button("Goal", AutoAt, AutoSize, EPlate::Teal, TEXT("Auto-upgrade to here"), !Closes.IsEmpty() ? Closes : FString::Printf(TEXT("%s XP in all"), *Number(All)), 40, [this] { ToggleGoal(); });
	}
}

/** Who pays for what towers buy by themselves. It counts for all of them, as on the PC. */
void SRoundScreens::PayerSwitch(const FPainter& P, FVector2f At, FVector2f Size)
{
	const bool bMine = ARoundGame::bGoalsTakeXp;
	P.Fill(At, Size, Ink, 13);
	const float Half = (Size.X - 14.f) * .5f;
	for (int32 i = 0; i < 2; ++i)
	{
		const bool bIs = bMine == (i == 1);
		const FVector2f A = At + FVector2f(4.f + i * (Half + 6.f), 3.f), Box(Half, Size.Y - 6.f);

		P.Outlined(A, Box, bIs ? Mustard : NavyLight, 11, 3);
		OneLine(P, TEXT("All auto-upgrades:"), A + FVector2f(Box.X * .5f, 7.f), Box.X - 16.f, EFont::Bold, 25, bIs ? Ink : Hex(0xC9D2D6), EAlign::Center);
		OneLine(P, i ? TEXT("May use my XP too") : TEXT("Tower's own XP only"), A + FVector2f(Box.X * .5f, Box.Y - 46.f), Box.X - 16.f, EFont::Black, 30, bIs ? Ink : Cream, EAlign::Center);
		Spots.Add({ i ? FName("PayMine") : FName("PayTower"), { A.X, At.Y }, { Half, Size.Y }, [this, bIs] { if (!bIs) SwitchGoalWallet(); }, true });
	}
}

/** Many towers at once: which ones, how far on each path, and one button. */
void SRoundScreens::PhoneAll(FPainter& P)
{
	const FVector2f Size(FMath::Min(880.f, W * .5f), H - 28.f), At(W - Size.X - 8.f, 14.f);
	const float X = At.X + 20.f, Wide = Size.X - 40.f;
	P.Plate(EPlate::Navy, At, Size);
	Spots.Add({ "AllPanel", At, Size, [] {}, true }); // a tap between the buttons isn't for the map
	const auto Button = [&](FName Id, FVector2f A, FVector2f Box, EPlate Kind, const FString& Text, const FString& Under, float Px, TFunction<void()> Act)
	{
		A.X += ShakeOf(Id);
		P.Plate(Kind, A, Box);
		const FLinearColor C = Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream;
		const float Mid = A.Y + Box.Y * .5f - (Under.IsEmpty() ? 0.f : 14.f);
		if (!Under.IsEmpty()) Px = FMath::Min(Px, Box.Y < 90.f ? 30.f : 38.f);
		OneLine(P, Text, { A.X + Box.X * .5f, Mid - Px * .7f }, Box.X - 28.f, EFont::Sign, Px, C, EAlign::Center);
		if (!Under.IsEmpty()) OneLine(P, Under, { A.X + Box.X * .5f, Mid + Px * .45f + (Box.Y < 90.f ? 1.f : -1.f) }, Box.X - 28.f, EFont::ExtraBold, 27, C, EAlign::Center);
		if (Act) Spots.Add({ Id, A, Box, MoveTemp(Act), true });
	};
	OneLine(P, TEXT("Auto-upgrade many"), { X + 6.f, At.Y + 26.f }, Wide - 140.f, EFont::Sign, 42, Mustard);
	Button("Close", { At.X + Size.X - 124.f, At.Y + 14.f }, { 108.f, 78.f }, EPlate::Cream, TEXT("X"), FString(), 38, [this] { Close(); });
	float Y = At.Y + 98.f;

	// Which ones
	TArray<FName> Kinds = { NAME_None };
	for (const FName Kind : Round->TowerKinds()) if (PhoneOrder(Kind, false).Towers) Kinds.Add(Kind);
	if (!Kinds.Contains(PhoneKind)) PhoneKind = NAME_None;
	const int32 Across = Kinds.Num() > 5 ? FMath::DivideAndRoundUp(Kinds.Num(), 2) : Kinds.Num();
	const float ChipWide = (Wide + 8.f) / FMath::Max(Across, 1), ChipHigh = Kinds.Num() > 5 ? 74.f : 84.f;
	for (int32 i = 0; i < Kinds.Num(); ++i)
	{
		const FTowerInfo* Info = FGameData::Get().Tower(Kinds[i]);
		const bool bIs = PhoneKind == Kinds[i];
		const FVector2f A(X + i % Across * ChipWide, Y + i / Across * (ChipHigh + 8.f)), Box(ChipWide - 8.f, ChipHigh);
		P.Outlined(A, Box, bIs ? Mustard : NavyLight, 13, 3);
		OneLine(P, Info ? Info->DisplayName : FString(TEXT("All kinds")), A + FVector2f(Box.X * .5f, 3.f), Box.X - 14.f, EFont::ExtraBold, 29, bIs ? Ink : Cream, EAlign::Center);
		OneLine(P, FString::FromInt(PhoneOrder(Kinds[i], false).Towers), A + FVector2f(Box.X * .5f, ChipHigh - 42.f), Box.X - 14.f, EFont::Black, 31, bIs ? Ink : Cream, EAlign::Center);
		Spots.Add({ FName(*FString::Printf(TEXT("Kind%d"), i)), A, Box, [this, Kind = Kinds[i]] { PhoneKind = Kind; GoalNoticeAt = -100.; Round->Noise2D("Click"); }, true });
	}
	Y += FMath::DivideAndRoundUp(Kinds.Num(), FMath::Max(Across, 1)) * (ChipHigh + 8.f) + 4.f;

	// How far
	const FTowerInfo* One = FGameData::Get().Tower(PhoneKind);
	const float TileHigh = Kinds.Num() > 5 ? 68.f : 82.f;
	for (int32 Path : { 0, 1 })
	{
		OneLine(P, One ? FPathLines::DisplayName(One->Paths[Path]) : FString(Path ? TEXT("Bottom path") : TEXT("Top path")), { X + 6.f, Y }, Wide * .5f, EFont::ExtraBold, 31, Foam);
		P.Text(GroupGoals[Path] ? FString::Printf(TEXT("to step %d"), GroupGoals[Path]) : FString(TEXT("stays as it is")), { X + Wide - 6.f, Y + 2.f }, EFont::ExtraBold, 28, GroupGoals[Path] ? Mustard : Hex(0xC9D2D6), EAlign::Right);
		Y += 38.f;
		const float Tile = (Wide + 8.f) / 6.f;
		for (int32 N = 1; N <= 6; ++N)
		{
			const FVector2f A(X + (N - 1) * Tile, Y), Box(Tile - 8.f, TileHigh);
			const bool bPlan = N <= GroupGoals[Path];
			P.Outlined(A, Box, bPlan ? Purple : NavyLight, 13, N == GroupGoals[Path] ? 7.f : 3.f, N == GroupGoals[Path] ? Mustard : Ink);
			P.Text(FString::FromInt(N), A + FVector2f(Box.X * .5f, TileHigh * .5f - 30.f), EFont::Black, 44, Cream, EAlign::Center);
			if (bPlan) P.Star(A + FVector2f(Box.X - 19.f, 19.f), N == GroupGoals[Path] ? 17.f : 11.f, Mustard);
			Spots.Add({ FName(*FString::Printf(TEXT("All%d"), Path * 10 + N)), A, Box, [this, Path, N] { Round->Noise2D("Click"); PickGroupStep(Path, N); }, true });
		}
		Y += TileHigh + 8.f;
	}

	const FPhoneOrder Order = PhoneOrder(PhoneKind, true);
	const float Low = At.Y + Size.Y - 20.f, PayY = Low - 88.f, NewY = PayY - 96.f, DoY = NewY - 108.f;
	const FString Says = Now - GoalNoticeAt < 4. ? GoalNotice : !HasGroupGoal() ? FString(TEXT("Tap how far they should go, on one path or both.")) :
		FString::Printf(TEXT("They still need %s XP together, and buy it step by step while you drive."), *Number(Order.Needs));
	Lines(P, Says, { X + 10.f, Y + 2.f }, Wide - 20.f, 28, DoY - Y > 72.f ? 2 : 1, Now - GoalNoticeAt < 4. ? Mustard : Cream);
	const bool bCan = HasGroupGoal() && Order.Towers > 0;
	const float DoWide = Order.Planned ? Wide * .62f : Wide;
	Button("AllGo", { X, DoY }, { DoWide, 98.f }, bCan ? EPlate::Mustard : EPlate::Off, !HasGroupGoal() ? FString(TEXT("Auto-upgrade all of these")) : Order.Towers == 1 ? FString(TEXT("Auto-upgrade this one")) : FString::Printf(TEXT("Auto-upgrade these %d"), Order.Towers), FString(), 42,
		bCan ? TFunction<void()>([this] { ApplyPhoneAll(); }) : nullptr);
	if (Order.Planned) Button("AllStop", { X + DoWide + 12.f, DoY }, { Wide - DoWide - 12.f, 98.f }, EPlate::Navy, TEXT("Stop"), FString::Printf(TEXT("%d upgrade now"), Order.Planned), 38, [this] { StopPhoneAll(); });
	// Every new tower can start with it.
	const int32 Code = GroupGoals[0] * 10 + GroupGoals[1], Is = FGameSettings::Get().Num("autonew");
	const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(Round->Rule("OffPathTiers")));
	const auto ShownSteps = [Side](int32 Steps) { const int32 L = Steps / 10, R = Steps % 10; return L * 10 + (L > Side && R > Side ? Side : R); };
	const auto InWords = [](int32 Steps) { return Steps / 10 && Steps % 10 ? FString::Printf(TEXT("top path to %d, bottom path to %d"), Steps / 10, Steps % 10) : Steps / 10 ? FString::Printf(TEXT("top path to %d"), Steps / 10) : FString::Printf(TEXT("bottom path to %d"), Steps % 10); };
	Button("AllNew", { X, NewY }, { Wide, 88.f }, Is ? EPlate::Teal : EPlate::Navy, Is ? TEXT("New towers do it too") : TEXT("New towers too?"),
		Is ? InWords(ShownSteps(Is)) + (Code && Code != Is ? TEXT(". Tap to change") : TEXT(". Tap to turn off")) : Code ? TEXT("Tap: every tower you build starts with these steps") : TEXT("Pick the steps first"), 32,
		[this, Code, Is] { if (!Code && !Is) { Shake("AllNew"); return; } FGameSettings::Get().Set("autonew", Code == Is ? 0 : Code, Round->GetWorld()); Round->Noise2D("Click"); });
	PayerSwitch(P, { X, PayY }, { Wide, 88.f });
}
