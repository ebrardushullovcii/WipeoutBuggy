// Keep both next steps visible beside the tower and its range.
#include "Fingers.h"
#include "GameSettings.h"
#include "RoundScreens.h"
#include "BuildFraming.h"
#include "Endless.h"
#include "ClamAct.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "PathLines.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "TowerActor.h"
#include "TowerSquares.h"

using namespace Sign;

namespace
{
	FName TierButton(int32 P, int32 N) { return FName(*FString::Printf(TEXT("Tier%d"), P * 10 + N)); }
	void Caption(const FPainter& P, FString S, FVector2f A, float Width, EFont Face, float Px, FLinearColor Color, EAlign Align = EAlign::Left)
	{
		const float Scaled = Px * FMath::Min(1.f, Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X * 1.045f));
		P.Text(S, A + FVector2f(0, (Px - Scaled) * .5f), Face, Scaled, Color, Align);
	}
}

bool SRoundScreens::MultiSelect(ATowerActor& T)
{
	if (!bCompare || !bGroupGoals || !bExtendSelection || MergedTowers::Whole(*Round, T) || T.NextPath() == INDEX_NONE) return false;
	if (!Chosen.IsValid()) PickTower(T);
	if (Selected.IsEmpty() && Chosen.Get() != &T && Chosen->NextPath() != INDEX_NONE) Selected.Add(Chosen);
	if (Selected.Contains(&T)) Selected.Remove(&T); else Selected.Add(&T);
	if (Selected.IsEmpty()) { bGroup = false; PickTower(T); return true; }
	Chosen = Selected[0]; bGroup = true;
	GroupGoals[0] = GroupGoals[1] = 0;
	Spots.Focus(FName(*FString::Printf(TEXT("Tower%d"), int32(T.Site - Round->Map().Sites.GetData()))));
	return true;
}

void SRoundScreens::Compare(FPainter& P)
{
	if (Fingers::Used()) { PhoneCard(P); return; }
	ATowerActor& T = *Chosen;
	const auto& Info = *T.Info;
	const int32 Purse = FClam::Purse(*Round);
	const auto Missing = [](int32 Amount) { return Number(Amount) + TEXT(" more"); };
	const ATowerActor* Whole = MergedTowers::Whole(*Round, T);
	FMergeInfo Recipe;
	const ATowerActor* Mate = !bGroup && !Whole && !T.IsBroken() && MergedTowers::AllowedThisRound(*Round)
		? MergedTowers::PreviewPair(*Round, T, Recipe) : nullptr;
	ATowerActor* BuyWith = nullptr;
	const bool Ready = Mate && MergedTowers::Offered(*Round, T, BuyWith, Recipe);
	const bool ShowPair = Mate && (Ready || bMergeHints);
	const ATowerActor& Standing = Whole ? *Whole : T;
	const bool OnSquare = TowerSquares::bOn && Standing.Squares && !bGroup;
	const float Extra = ShowPair ? (OnSquare ? 95.f : 54.f) : OnSquare ? (Whole ? 64.f : 32.f) : 0.f;
	const float Trim = TwoRows() && !CardAlone() ? Extra : 0.f;
	const FVector2f Size(BuildFraming::CardWidth, 675 + Extra - Trim);
	FVector2f Body;
	if (!Project((Whole ? Whole : &T)->GetActorLocation(), Body)) Body = { W * .5f, H * .5f };
	// The board is anchored to the true foot. The chosen side stays fixed throughout a hover.
	const float Bottom = CardAlone() ? H - 14.f : H - (TwoRows() ? 277.f : 155.f);
	const float Top = CardAlone() ? 108.f : TwoRows() ? 129.f : 142.f;
	const float Y = FMath::Clamp(Body.Y - 360.f, Top, FMath::Max(Top, Bottom - Size.Y));
	float LeftEdge = Body.X - 119.f, RightEdge = Body.X + 119.f;
	if (BuildFraming::bFitCompare && !bGroup && FrameRadius > 0.f)
	{
		// The same maximum on both paths keeps the buttons still under the pointer.
		const FVector Centre = FShore::Middle(T);
		for (int32 I = 0; I < 32; ++I)
		{
			const float A = I * PI / 16.f;
			FVector2f Point;
			if (!Project(Centre + FVector(FMath::Cos(A) * FrameRadius, FMath::Sin(A) * FrameRadius, 0), Point)) continue;
			LeftEdge = FMath::Min(LeftEdge, Point.X - BuildFraming::CardGap);
			RightEdge = FMath::Max(RightEdge, Point.X + BuildFraming::CardGap);
		}
	}
	const auto Candidate = [&](bool Left)
	{
		return FVector2f(FMath::Clamp(Left ? LeftEdge - Size.X : RightEdge, BuildFraming::CardMargin, W - Size.X - BuildFraming::CardMargin), Y);
	};
	const auto Weight = [&](bool Left)
	{
		const FVector2f A = Candidate(Left);
		if (Left ? A.X + Size.X > LeftEdge + 3.f : A.X < RightEdge - 3.f) return 10000;
		int32 Hits = 0;
		for (const auto& B : TowerButtons)
			if (B.Centre.X > A.X - 27 && B.Centre.X < A.X + Size.X + 27 && B.Centre.Y > A.Y - 45 && B.Centre.Y < A.Y + Size.Y + 45) ++Hits;
		return Hits;
	};
	if (!CompareArea.bIsValid || Weight(bCardLeft) == 10000)
	{
		const int32 L = Weight(true), R = Weight(false);
		bCardLeft = L == R ? Body.X > W * .5f : L < R;
	}
	const FVector2f At = Candidate(bCardLeft);
	CompareArea = FBox2f(At, At + Size);
	const float Edge = bCardLeft ? At.X + Size.X : At.X, Dir = bCardLeft ? 1.f : -1.f;
	const float Tip = FMath::Clamp(Body.Y - 44.f, Y + 53.f, Y + Size.Y - 50.f);
	const TArray<FVector2f> Point{ { Edge, Tip - 29.f }, { Edge + Dir * 43.f, Tip }, { Edge, Tip + 29.f } };
	P.Shape(Point, Navy); P.Line(Point, Ink, 7);
	P.Plate(EPlate::Navy, At, Size);
	const auto Button = [&](FName Id, FVector2f A, FVector2f Box, EPlate Kind, FString Label, TFunction<void()> Action)
	{
		if (Spots.Is(Id)) P.FocusRing(A, Box, 11);
		P.Plate(Kind, A, Box);
		Caption(P, Label, A + FVector2f(Box.X * .5f, Box.Y * .5f - 15), Box.X - 18, EFont::Black, 23,
			Kind == EPlate::Cream || Kind == EPlate::Mustard ? Ink : Cream, EAlign::Center);
		Spots.Add({ Id, A, Box, MoveTemp(Action), true });
	};
	const bool bTouch = Fingers::Used();
	Button("Close", At + (bTouch ? FVector2f(462, 10) : FVector2f(505, 17)), bTouch ? FVector2f(92, 58) : FVector2f(46, 45), EPlate::Cream, TEXT("X"), [this] { Close(); });
	// Broken towers cannot buy either path. Use their two price rows for one repair
	// action, leaving the square bonus, wallet and goals in their normal positions.
	const bool bRepair = T.IsBroken() && !bGroup;
	const bool Mixed = bGroup && Selected.ContainsByPredicate([&](const auto& Other) { return Other.IsValid() && Other->Info != T.Info; });
	const FString Who = Mixed ? FString(TEXT("Mixed towers")) : Whole ? Whole->Info->DisplayName : Info.DisplayName;
	Caption(P, Who, At + FVector2f(24, 17), 266, EFont::Sign, 28, Cream);
	const auto Earned = [this](const ATowerActor& A) { return Round->GetPhase() == ERoundPhase::Ready ? A.Earned - A.EarnedAtWaveStart : A.EarnedLastWave; };
	int32 Rank = 1, Total = 0;
	for (const ATowerActor* Other : Round->AllTowers()) if (Other && !MergedTowers::IsMerged(*Other))
	{
		++Total;
		Rank += Earned(*Other) > Earned(T);
	}
	const FLinearColor Mint = Hex(0x53FFCE);
	const bool Explain = bBuildHelp && !bTouch && !bGroup && bPreviewTier && Spots.Is(TierButton(SubPath, SubTier));
	const FString Record = Explain ? (P.bPad ? FGameSettings::Get().Caption(EAct::Goal,true) + TEXT(" sets a goal") : FString(TEXT("Right-click sets a goal"))) : bGroup ? FString::Printf(TEXT("%d selected"), GroupSize()) : Earned(T) > 0.f ?
		FString::Printf(TEXT("#%d of %d last wave"), Rank, Total) : FString::Printf(TEXT("Tiers %d + %d"), T.Tier[0], T.Tier[1]);
	if (!bTouch) Caption(P, Record, At + FVector2f(bGroup ? 382 : 485, 23), bGroup ? 90.f : 193.f, EFont::Black, 21, Explain ? Mustard : Mint, EAlign::Right);

	for (int32 Path : { 0, 1 })
	{
		const FVector2f A = At + FVector2f(23 + 267 * Path, 74);
		const FVector2f Box(259, (bRepair ? 316.f : 373.f) - Trim);
		const bool Open = T.CanUpgrade(Path) && !Whole;
		const int32 Next = FMath::Min(T.Tier[Path] + 1, 6);
		const bool Inspect = bPreviewTier && SubPath == Path && Spots.Is(TierButton(Path, SubTier));
		const int32 Goal = bGroup ? GroupGoals[Path] : T.Goals[Path];
		const int32 Preview = Inspect ? SubTier : bGroup && Goal ? Goal : Next;
		const auto& U = Info.Upgrades[Path][Preview - 1];
		const FName Id = Path ? FName("QuickB") : FName("QuickA");
		const bool Hot = Spots.Is(Id) || Inspect;
		if (Hot) P.Outlined(A - FVector2f(5, 5), Box + FVector2f(10, 10), Mustard, 17, 3);
		P.Outlined(A, Box, NavyLight, 13, 3);
		if (Mixed)
		{
			Caption(P, Path ? TEXT("Right path") : TEXT("Left path"), A + FVector2f(129, 19), 230, EFont::Sign, 27, Cream, EAlign::Center);
			int32 AtRow = 0;
			const float Gap = FMath::Min(39.f, 236.f / FMath::Max(1, Round->TowerKinds().Num()));
			for (FName Kind : Round->TowerKinds())
			{
				int32 Many = 0;
				for (const auto& One : Selected) if (One.IsValid() && One->Info->Name == Kind && InGroup(*One)) ++Many;
				const FTowerInfo* Which = FGameData::Get().Tower(Kind);
				if (!Many || !Which) continue;
				const FVector2f Line = A + FVector2f(10, 71 + Gap * AtRow++);
				if (bPurpose) TowerSigns::Draw(P, TowerSigns::Path(*Which, Path), Line + FVector2f(18, Gap * .4f), FMath::Min(16.f, Gap * .42f));
				Caption(P, FString::Printf(TEXT("%d  %s"), Many, *FPathLines::DisplayName(Which->Paths[Path])), Line + FVector2f(43, 0), 192, EFont::Black, FMath::Min(21.f, Gap * .77f), Cream);
			}
			Caption(P, Goal ? FString::Printf(TEXT("Goal %d"), Goal) : FString(TEXT("Pick a tier")), A + FVector2f(129, 320), 220, EFont::Black, 24, Mint, EAlign::Center);
			continue;
		}
		P.Fill(A, { 259, 129 - Trim }, Hex(0xA9D3EE), 13);
		P.Fill(A + FVector2f(0, 95 - Trim), { 259, 41 }, Hex(0xECD9AD));
		PanelFigure(P, Whole ? TowerPicture(*Whole) : TowerPicture(Info.Name, Path, Preview), A + FVector2f(123, 132 - Trim), { 143, 140 - Trim });
		const bool ShortArt = Trim > 54.f;
		if (!bGroup && !bRepair) P.Key(FGameSettings::Get().Hint(Path ? EAct::Path2 : EAct::Path1), A + FVector2f(9, ShortArt ? 3 : 12), ShortArt ? .7f : .97f);
		const int32 Role = TowerSigns::Path(Info, Path);
		if (bPurpose && Role != INDEX_NONE)
		{
			TowerSigns::Draw(P, Role, A + FVector2f(222, ShortArt ? 20 : 37), ShortArt ? 18 : 28);
			const int32 Also = TowerSigns::Path(Info, Path, true);
			if (Also != INDEX_NONE) TowerSigns::Draw(P, Also, A + FVector2f(181, ShortArt ? 20 : 27), 15);
			if (Forecast.Traffic[Role] && Trim < 80.f)
			{
				const FString Many = Number(Forecast.Traffic[Role]) + (Forecast.Traffic[Role] == 1 ? TEXT(" comes") : TEXT(" come"));
				const float LabelPx = 21.f * FMath::Min(1.f, 124.f / FMath::Max(1.f, Measure(Many, Font(EFont::Black, 21)).X));
				P.Text(Many, A + FVector2f(249, 74 - Trim * .42f), EFont::Black, LabelPx, Cream, EAlign::Right, 3);
			}
		}
		const bool Locks = !bGroup && !AEndless::BothPaths(Round) && T.Tier[1 - Path] == 2 && T.Tier[Path] <= 2;
		if (Locks)
		{
			P.Fill(A + FVector2f(0, 133 - Trim), { 259, 29 }, Ink);
			Caption(P, TEXT("Tier 3 closes if you buy ") + (bTouch ? FString(Path ? TEXT("left") : TEXT("right")) : FGameSettings::Get().Caption(Path ? EAct::Path1 : EAct::Path2, P.bPad)),
				A + FVector2f(129, 134 - Trim), 240, EFont::Black, 19, Cream, EAlign::Center);
		}
		else Caption(P, FPathLines::DisplayName(Info.Paths[Path]), A + FVector2f(129, 136 - Trim), 229, EFont::Black, 19, Foam, EAlign::Center);
		Caption(P, U.DisplayName, A + FVector2f(10, 163 - Trim), 239, EFont::Sign, 24, Cream);
		float Px = 19.f;
		while (Px > 13 && P.Faded(0).Wrapped(U.What, { 0, 0 }, 239, EFont::Bold, Px, Cream, 1.f) > 2.1f * Px) --Px;
		P.Wrapped(U.What, A + FVector2f(10, 198 - Trim), 239, EFont::Bold, Px, Cream, 1.f);
		CompareMeters(P, T, A + FVector2f(10, 242 - Trim), Path, Preview);
		if (bRepair) continue;
		const FVector2f Pay = A + FVector2f(10, 316 - Trim);
		const bool bCan = !bGroup && Open && !T.IsKnockedOut();
		const bool bShownNext = Preview == Next && Open;
		// A fully saved step is payable even when the wallet is negative.
		const int32 Due = bCan && !T.bFree ? T.Missing(Path) : 0;
		const bool Poor = bPrices && Due > 0 && Due > Purse;
		const bool Gold = bCan && bShownNext && !Poor;
		const FString Price = bGroup ? (Goal ? FString::Printf(TEXT("Goal %d"), Goal) : FString(TEXT("Pick a tier"))) :
			!Open ? (T.Tier[Path] >= 6 ? TEXT("Complete") : TEXT("Closed")) : T.IsKnockedOut() ? TEXT("Waiting") :
			!bShownNext ? (Preview <= T.Tier[Path] ? TEXT("Owned") : TEXT("Preview")) : T.bFree ? TEXT("Free") : Poor ? Missing(Due - Purse) :
			bBuildHelp && Due > 0 && Due > Round->Xp ? TEXT("Borrow ") + Number(Due - Round->Xp) : FString::Printf(TEXT("%s XP"), *Number(Due));
		P.Outlined(Pay, { 239, 47 }, Gold ? Mustard : Ink, 11, 2);
		Caption(P, Price, Pay + FVector2f(119, 5), 210, EFont::Black, 28, Gold ? Ink : Cream, EAlign::Center);
		if (bCan) Spots.Add({ Id, A, Box, [this, Path] { BuyNext(Path); }, true });
	}

	if (bRepair) Button("Fix", At + FVector2f(25, 400 - Trim), { 520, 48 }, EPlate::Red,
		FString::Printf(TEXT("Repair for %d XP"), Round->RepairPrice(T)), [this, &T] { BuyRepair(T); });

	const FVector2f Footer = At + FVector2f(22, 459 - Trim);
	P.Fill(Footer, { 528, 100 }, Ink, 12);
	const bool SignsAtGoals = bBuildHelp && bPurpose && !Mixed;
	if (SignsAtGoals)
	{
		for (int32 Path : { 0, 1 }) TowerSigns::Draw(P, TowerSigns::Path(Info, Path), Footer + FVector2f(41, 26 + Path * 46), 18);
	}
	else P.Text(TEXT("Goals"), Footer + FVector2f(10, 31), EFont::Black, 22);
	for (int32 Path : { 0, 1 }) for (int32 N = 1; N <= 6; ++N)
	{
		const FName Id = TierButton(Path, N);
		const FVector2f Tile = Footer + FVector2f(77 + 46 * (N - 1), 8 + Path * 46);
		const bool Goal = (bGroup ? GroupGoals[Path] : T.Goals[Path]) == N, Own = !bGroup && N <= T.Tier[Path];
		P.Outlined(Tile, { 39, 38 }, Goal ? Purple : Own ? PathColor(Info.Name, Path) : NavyLight, 7, 2, Spots.Is(Id) ? Mustard : Ink);
		P.Text(Number(N), Tile + FVector2f(19, 4), EFont::Black, 23, Cream, EAlign::Center);
		if (Goal) P.Star(Tile + FVector2f(35, 0), 8, Mustard);
		Spots.Add({ Id, Tile, { 39, 38 }, [this, Path, N] { ChooseTier(Path, N); }, true });
	}
	if (bGroup)
	{
		// Goals can be assigned ahead of time. They never borrow and leave the chosen reserve untouched.
		const int32 Need = GroupCost(true);
		const int32 Budget = Round->bGoalsTakeXp ? FMath::FloorToInt(Round->Xp - Round->GoalsLeave) : 0;
		const int32 Gap = bPrices && HasGroupGoal() && Need > 0 ? FMath::Max(0, Need - Budget) : 0;
		const bool SaveOnly = bBuildHelp && !Round->bGoalsTakeXp && HasGroupGoal();
		const FString GoalLimit = SaveOnly ? FString(TEXT("Towers still need")) : FString::Printf(TEXT("Up to %s of your XP"), *Number(GroupCost()));
		Caption(P, GoalLimit, Footer + FVector2f(516, Gap || SaveOnly ? 15 : 29), 151, EFont::Black, 21, Mint, EAlign::Right);
		if (Gap || SaveOnly) Caption(P, SaveOnly ? Number(Need) + TEXT(" XP") : Missing(Gap), Footer + FVector2f(516, 47), 150, EFont::Black, 23, Cream, EAlign::Right);
		if (!bTouch) Button("CancelGroup", At + FVector2f(390, 17), { 106, 45 }, EPlate::Cream, TEXT("Cancel"), [this] { Close(); });
		if (HasGroupGoal() && GroupSize()) Button("ConfirmGroup", At + FVector2f(382, 578 - Trim), { 163, 53 }, Gap ? EPlate::Navy : EPlate::Mustard, FString::Printf(TEXT("Apply to %d"), GroupSize()), [this] { ApplyGroup(); });
		else Caption(P, TEXT("Pick a tier"), At + FVector2f(462, 590), 152, EFont::Black, 22, Foam, EAlign::Center);
	}
	else
	{
		Caption(P, FString::Printf(TEXT("%s XP saved"), *Number(FMath::FloorToInt(T.Bar))), Footer + FVector2f(515, 4), 147, EFont::Black, 21, Mint, EAlign::Right);
		SellButton(P, Footer + FVector2f(366, 39), 149);
		if (bGroupGoals) Button("Group", At + FVector2f(382, 578 - Trim), { 163, 53 }, EPlate::Teal, TEXT("Group goals"), [this, Type = Info.Name] { BeginGroup(Type); });
	}
	WalletSwitch(P, At + FVector2f(23, 578 - Trim), 347);
	FVector2f Last = At + FVector2f(25, 636 - Trim);
	if (OnSquare)
	{
		for (int32 Kind = 0; Kind < TowerSquares::Kinds; ++Kind) if (TowerSquares::Has(Standing, Kind))
		{
			const FString Bonus = TowerSquares::Says(Kind, Whole ? NAME_None : Info.Name);
			TowerSquares::Draw(P, Kind, Last + FVector2f(19, 18), 17);
			Caption(P, Bonus, Last + FVector2f(46, 3), 471, EFont::Black, 22, Cream);
			Last.Y += 36;
		}
	}
	if (bRepair) return;
	if (ShowPair)
	{
		const FVector2f Box(522, 71);
		if (Ready && Spots.Is("Merge")) P.FocusRing(Last, Box);
		const int32 Fee = MergedTowers::Price(*Round);
		const bool Poor = bPrices && Ready && Purse < Fee;
		P.Outlined(Last, Box, Ready && !Poor ? Mustard : Ink, 12, 2, Poor ? NavyLight : Mustard);
		PanelFigure(P, MergedPicture(Recipe.Name), Last + FVector2f(40, 65), { 71, 68 });
		const FLinearColor TextColor = Ready && !Poor ? Ink : Cream;
		Caption(P, Recipe.DisplayName, Last + FVector2f(82, 4), 275, EFont::Black, 24, TextColor);
		const int32 A = FMath::Max(T.Tier[0], T.Tier[1]), B = FMath::Max(Mate->Tier[0], Mate->Tier[1]);
		const FString State = Poor ? Missing(Fee - Purse) : Ready && bBuildHelp && Fee > 0 && Fee > Round->Xp ? TEXT("Borrow ") + Number(Fee - Round->Xp) : Ready ? FString::Printf(TEXT("%s XP"), *Number(Fee)) : FString::Printf(TEXT("%d/6  +  %d/6"), A, B);
		Caption(P, State, Last + FVector2f(504, 4), 141, EFont::Black, 24, Ready ? TextColor : Mustard, EAlign::Right);
		const FString Help = Mate->bTowed ? FString(TEXT("Set your partner down first")) : Mate->IsBroken() ? FString(TEXT("Repair your partner first")) :
			Ready && bTouch ? TEXT("Merge with ") + Mate->Info->DisplayName : Ready ? FString::Printf(TEXT("%s   Merge with %s"), *FGameSettings::Get().Shortcut(EAct::Merge,P.bPad), *Mate->Info->DisplayName) :
			FString::Printf(TEXT("With %s, both to tier 6"), *Mate->Info->DisplayName);
		Caption(P, Help, Last + FVector2f(82, 35), 419, EFont::Bold, 22, TextColor);
		if (Ready) Spots.Add({ "Merge", Last, Box, [this, &T, Recipe] { MergeNow(T, Recipe); }, true });
	}
	else Caption(P, Now - GoalNoticeAt < 3. ? GoalNotice : bGroup ? FString(TEXT("Choose a tier on either or both paths")) : FString(), Last, 519, EFont::Bold, 19, Cream);
}
