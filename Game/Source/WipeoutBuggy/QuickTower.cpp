// The small build sign and group orders. No simulated purchases while the map is paused.
#include "RoundScreens.h"
#include "ClamAct.h"
#include "Endless.h"
#include "Finds.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "MaxAct.h"
#include "NameSpelling.h"
#include "RoundGame.h"
#include "TowerActor.h"

using namespace Sign;

namespace
{
	struct FGroupOrder
	{
		TArray<ATowerActor*> Recipients;
		int32 Cost = 0, Saved = 0, Replaced = 0, Waiting = 0;
	};

	bool Eligible(const ATowerActor& T, const int32* Goals)
	{
		if (T.NextPath() == INDEX_NONE) return false;
		if (!Goals || (!Goals[0] && !Goals[1])) return true;
		bool bNext = false;
		for (int32 P : { 0, 1 }) if (Goals[P] > T.Tier[P])
		{
			if (!T.CanReach(P, Goals[P])) return false;
			bNext = true;
		}
		return bNext;
	}

	FGroupOrder OrderFor(ARoundGame& Game, FName Type, const int32* Goals = nullptr)
	{
		FGroupOrder Order;
		const AFinds* Finds = AFinds::Of(&Game);
		const int32 Side = AEndless::SideTiers(&Game, FMath::RoundToInt(Game.Rule("OffPathTiers")));
		for (ATowerActor* T : Game.AllTowers())
		{
			if (!T || T->Info->Name != Type || !Eligible(*T, Goals) || MergedTowers::Whole(Game, *T)) continue;
			Order.Recipients.Add(T);
			if (!Goals) continue;
			Order.Waiting += T->IsKnockedOut();
			int32 Target[2] = { T->Goals[0], T->Goals[1] };
			for (int32 P : { 0, 1 }) if (Goals[P] > T->Tier[P])
			{
				Target[P] = Goals[P];
				if (Goals[P] > Side && Target[1 - P] > Side) Target[1 - P] = Side;
			}
			// Include retained goals, deduct savings once. A temporary coupon can go away.
			int32 Total = 0;
			for (int32 P : { 0, 1 })
			{
				if (T->Goals[P] && T->Goals[P] != Target[P]) ++Order.Replaced;
				for (int32 I = T->Tier[P]; I < Target[P]; ++I)
					Total += ATowerActor::TierPrice[I] >= 0.f ? FMath::RoundToInt(ATowerActor::TierPrice[I]) : T->Info->Upgrades[P][I].XpCost;
			}
			// A waiting dividend buys the final possible step, while a crown moves on.
			if (T->bFree && !(Finds && Finds->IsGift(*T)))
			{
				for (int32 P : { 0, 1 }) if (Target[P] == 6 && T->Tier[1 - P] >= Side)
				{
					Total -= ATowerActor::TierPrice[5] >= 0.f ? FMath::RoundToInt(ATowerActor::TierPrice[5]) : T->Info->Upgrades[P][5].XpCost;
					break;
				}
			}
			const int32 Saved = FMath::Clamp(FMath::FloorToInt(T->Bar), 0, Total);
			Order.Saved += Saved;
			if (Game.bGoalsTakeXp) Order.Cost += Total - Saved;
		}
		return Order;
	}

	FName TierId(int32 Path, int32 Tier) { return FName(*FString::Printf(TEXT("Tier%d"), Path * 10 + Tier)); }
}

bool SRoundScreens::InGroup(const ATowerActor& T) const
{
	return bGroup && Chosen.IsValid() && T.Info == Chosen->Info && Eligible(T, GroupGoals);
}

int32 SRoundScreens::GroupCost() const
{
	return bGroup && Chosen.IsValid() ? OrderFor(*Round, Chosen->Info->Name, GroupGoals).Cost : 0;
}

void SRoundScreens::BeginGroup(FName Type)
{
	if (!bQuick || !bGroupGoals) return;
	const FGroupOrder All = OrderFor(*Round, Type);
	if (All.Recipients.IsEmpty()) { Shake("Group"); return; }
	if (!Chosen.IsValid() || Chosen->Info->Name != Type) PickTower(*All.Recipients[0]);
	bGroup = true; GroupGoals[0] = GroupGoals[1] = 0;
	Spots.Focus(TierId(0, 1));
}

void SRoundScreens::ApplyGroup()
{
	if (!bGroup || !Chosen.IsValid() || !HasGroupGoal() || !bGroupGoals) return;
	const FGroupOrder Order = OrderFor(*Round, Chosen->Info->Name, GroupGoals);
	if (Order.Recipients.IsEmpty()) { Shake("ConfirmGroup"); return; }
	for (ATowerActor* T : Order.Recipients)
		for (int32 P : { 0, 1 }) if (GroupGoals[P] > T->Tier[P] && T->Goals[P] != GroupGoals[P])
			Round->ToggleGoal(*T, P, GroupGoals[P]);
	PickTower(*Order.Recipients[0]);
	Round->Noise2D("Click");
}

void SRoundScreens::ChooseTier(int32 Path, int32 Tier)
{
	if (!Chosen.IsValid()) return;
	if (bGroup)
	{
		GroupGoals[Path] = GroupGoals[Path] == Tier ? 0 : Tier;
		const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(Round->Rule("OffPathTiers")));
		if (GroupGoals[Path] > Side && GroupGoals[1 - Path] > Side)
		{
			GroupGoals[1 - Path] = Side;
			GoalNotice = FString::Printf(TEXT("Other goal changed to tier %d"), Side); GoalNoticeAt = Now;
		}
		if (HasGroupGoal()) Spots.Focus("ConfirmGroup");
		return;
	}
	SubPath = Path; SubTier = Tier;
	if (Tier == Chosen->Tier[Path] + 1) Buy();
}

void SRoundScreens::BuyNext(int32 Path)
{
	if (!Chosen.IsValid() || bGroup) return;
	if (!Chosen->CanUpgrade(Path) || Chosen->IsKnockedOut() || MergedTowers::Whole(*Round, *Chosen))
	{
		Shake("Buy"); return;
	}
	ChooseTier(Path, Chosen->Tier[Path] + 1);
}

void SRoundScreens::QuickBoard(FPainter& P)
{
	ATowerActor& T = *Chosen;
	const FTowerInfo& I = *T.Info;
	if (!bGroupGoals) bGroup = false;
	const FVector2f At(W - 422.f, 119.f);
	const FLinearColor Mint = Hex(0x53FFCE);
	const FGroupOrder All = OrderFor(*Round, I.Name);
	const FGroupOrder Order = bGroup ? OrderFor(*Round, I.Name, GroupGoals) : FGroupOrder();
	const auto Label = [&](FString S, float X, float Y, float Width, float Px, EFont Face, FLinearColor Color, EAlign Align = EAlign::Left)
	{
		const float Fit = FMath::Min(1.f, Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X * 1.055f));
		P.Text(S, At + FVector2f(X, Y), Face, Px * Fit, Color, Align);
	};
	const auto Button = [&](FName Id, float X, float Y, float Wide, float High, EPlate Kind, const FString& Title, TFunction<void()> Act)
	{
		const FVector2f A = At + FVector2f(X + ShakeOf(Id), Y), Size(Wide, High);
		if (Spots.Is(Id)) P.FocusRing(A, Size, 16);
		P.Plate(Kind, A, Size);
		Label(Title, X + Wide * .5f, Y + High * .5f - 17.f, Wide - 28, 23, EFont::Sign, Kind == EPlate::Cream || Kind == EPlate::Mustard ? Ink : Cream, EAlign::Center);
		Spots.Add({ Id, A, Size, MoveTemp(Act), true });
	};
	P.Plate(EPlate::Navy, At, { 406, 942 });
	PanelFigure(P, TowerPicture(T), At + FVector2f(62, 105), { 84, 91 });
	Label(I.DisplayName, 118, 22, 218, 30, EFont::Sign, Cream);
	Label(bGroup ? FString::Printf(TEXT("%d selected  /  %d total"), Order.Recipients.Num(), All.Recipients.Num()) :
		FString::Printf(TEXT("Level %d   /   %d%% health"), T.Tier[0] + T.Tier[1], FMath::RoundToInt(100.f * T.Health / FMath::Max(1.f, T.MaxHealth))),
		118, 64, 254, 24, EFont::ExtraBold, Cream);
	Button("Close", 340, 19, 50, 52, EPlate::Cream, TEXT("X"), [this] { Close(); });
	WalletSwitch(P, At + FVector2f(20, 112), 366);
	P.Fill(At + FVector2f(22, 175), { 362, 47 }, Ink, 11);
	if (bGroup)
	{
		const FString CostText = !HasGroupGoal() ? TEXT("Pick a tier on either or both paths") :
			Order.Cost ? FString::Printf(TEXT("Up to %s of your XP"), *Number(Order.Cost)) : TEXT("0 of your XP");
		Label(CostText, 203, 182, 336, 24, EFont::Black, Mint, EAlign::Center);
	}
	else
	{
		const float Cost = T.BarSize();
		Label(FString::Printf(TEXT("%s XP saved"), *Number(FMath::FloorToInt(T.Bar))), 36, 179, 168, 22, EFont::Black, Mint);
		Label(T.bFree ? TEXT("Free upgrade") : Cost > 0 ? FString::Printf(TEXT("Next  %d XP"), FMath::RoundToInt(Cost)) : TEXT("Finished"),
			369, 179, 162, 22, EFont::ExtraBold, Cream, EAlign::Right);
		P.Bar(At + FVector2f(36, 209), { 332, 7 }, Cost > 0.f ? FMath::Clamp(T.Bar / Cost, 0.f, 1.f) : 0.f, Mint, 3.f, false);
	}
	const bool bMerged = MergedTowers::Whole(*Round, T) != nullptr;
	for (int32 Path : { 0, 1 })
	{
		const float Y = 231.f + Path * 202.f;
		const FName BuyId = Path ? FName("QuickB") : FName("QuickA");
		const bool bOpen = !bMerged && T.CanUpgrade(Path);
		const int32 Next = FMath::Min(T.Tier[Path] + 1, 6);
		for (int32 N = 1; N <= 6; ++N)
			if (Spots.Is(TierId(Path, N))) { SubPath = Path; SubTier = N; }
		if (Spots.Is(BuyId)) { SubPath = Path; SubTier = Next; }
		const bool bActive = bGroup ? GroupGoals[Path] != 0 : SubPath == Path;
		const int32 Show = bGroup ? (bActive ? GroupGoals[Path] : 1) : Next;
		const FUpgradeInfo& StepInfo = I.Upgrades[Path][Show - 1];
		P.Outlined(At + FVector2f(24, Y), { 164, 37 }, PathColor(I.Name, Path), 9, 2);
		Label(FSpelled::Of(I.Paths[Path]), 106, Y + 4, 151, 21, EFont::Sign, Cream, EAlign::Center);
		const float Gain = !bGroup && bOpen ? (TierRadius(T, Path, Next) - FMax::Reach(T)) * .01f : 0.f;
		const int32 Goal = bGroup ? GroupGoals[Path] : T.Goals[Path];
		const FString Status = bGroup ? (Goal ? FString::Printf(TEXT("Goal %d"), Goal) : FString(TEXT("Choose a tier"))) : !bOpen ? (T.Tier[Path] == 6 ? TEXT("Complete") : TEXT("Closed")) :
			Gain > .05f ? FString::Printf(TEXT("+%.1f m range"), Gain) : Next == 3 && !AEndless::BothPaths(Round) ? TEXT("Locks other at 2") : FString::Printf(TEXT("Tier %d of 6"), Next);
		const FString Caption = Goal && !bGroup ? FString::Printf(TEXT("Goal %d   /   %s"), Goal, *Status) : Status;
		Label(Caption, 376, Y + 3, 180, 23, EFont::ExtraBold, Goal ? Hex(0xDFB9FF) : Gain > .05f ? Mint : Cream, EAlign::Right);
		const bool bCanBuy = bOpen && !T.IsKnockedOut() && !bGroup;
		const bool bHot = bCanBuy && bActive && SubTier == Next;
		const FVector2f A = At + FVector2f(20 + (bActive ? ShakeOf("Buy") : 0.f), Y + 45), Size(366, 96);
		P.Plate(bHot ? EPlate::Mustard : bGroup || bCanBuy ? EPlate::Teal : EPlate::Off, A, Size);
		const FLinearColor C = bHot ? Ink : Cream;
		if (bCanBuy)
		{
			P.Key(Path ? FKeyName{ TEXT("E"), TEXT("RB") } : FKeyName{ TEXT("Q"), TEXT("LB") }, A + FVector2f(14, 27), .78f);
			Label(T.bFree ? TEXT("Free") : FString::Printf(TEXT("%s XP"), *Number(T.Missing(Path))), 366, Y + 63, 88, 24, EFont::Black, C, EAlign::Right);
			Spots.Add({ BuyId, A, Size, [this, Path] { BuyNext(Path); }, true });
		}
		const float Begin = bCanBuy ? 82 : 41;
		Label(!bOpen && !bGroup ? Status : StepInfo.DisplayName, Begin, Y + 60, bCanBuy ? 187 : 321, 24, EFont::Sign, C);
		const FString What = !bOpen && !bGroup ? (bMerged ? TEXT("Part of a merged tower") : T.Tier[Path] == 6 ? TEXT("Top tier reached") : TEXT("Other path is the main path")) : StepInfo.What;
		const float Room = 366 - Begin;
		if (Measure(What, Font(EFont::Bold, 21)).X <= Room)
			Label(What, Begin, Y + 96, Room, 21, EFont::Bold, C);
		else
		{
			float Px = 18;
			while (Px > 12 && P.Faded(0.f).Wrapped(What, { 0, 0 }, Room, EFont::Bold, Px, C, 1.f) > 2.1f * Px) --Px;
			P.Wrapped(What, At + FVector2f(Begin, Y + 91), Room, EFont::Bold, Px, C, 1.f);
		}
		for (int32 N = 1; N <= 6; ++N)
		{
			const FName Id = TierId(Path, N);
			const FVector2f Tile = At + FVector2f(24 + 61 * (N - 1), Y + 147);
			const bool bOwn = !bGroup && N <= T.Tier[Path], bGoal = Goal == N;
			const bool bNext = !bGroup && bOpen && Next == N;
			const bool bLight = Spots.Is(Id) || bNext;
			P.Outlined(Tile, { 53, 45 }, bGoal ? Purple : bOwn ? PathColor(I.Name, Path) : bLight ? Mustard : Ink, 9, 2, Spots.Is(Id) ? Cream : bNext ? Mustard : NavyLight);
			P.Text(FString::FromInt(N), Tile + FVector2f(26, 5), EFont::Black, 26, bLight && !bGoal && !bOwn ? Ink : Cream, EAlign::Center);
			Spots.Add({ Id, Tile, { 53, 45 }, [this, Path, N] { ChooseTier(Path, N); }, true });
		}
	}
	const float Action = 669;
	if (bGroup)
	{
		const bool Any = HasGroupGoal() && !Order.Recipients.IsEmpty();
		Label(!HasGroupGoal() ? TEXT("No XP spent until you resume") : !Any ? TEXT("No tower can reach that tier") :
			FString::Printf(TEXT("%d skipped   /   %d waiting for repair or drop"), All.Recipients.Num() - Order.Recipients.Num(), Order.Waiting),
			203, 637, 350, 21, EFont::Bold, Cream, EAlign::Center);
		Label(FString::Printf(TEXT("%d saved   /   %d goals replaced"), Order.Saved, Order.Replaced), 203, 683, 342, 22, EFont::ExtraBold, Cream, EAlign::Center);
		Label(Now - GoalNoticeAt < 3. ? GoalNotice : TEXT("Buying starts when you resume"), 203, 738, 344, 23, EFont::Bold, Mustard, EAlign::Center);
		Button("CancelGroup", 20, 819, 134, 84, EPlate::Cream, TEXT("Cancel"), [this] { Close(); });
		if (Any) Button("ConfirmGroup", 161, 819, 224, 84, EPlate::Mustard, FString::Printf(TEXT("Apply to %d"), Order.Recipients.Num()), [this] { ApplyGroup(); });
		return;
	}
	Label(Now - GoalNoticeAt < 3. ? GoalNotice : FString(P.bPad ? TEXT("D-pad picks a tier. X sets its goal") : TEXT("Right-click a tier on each path for goals")), 203, 636, 356, 22, EFont::Bold, Cream, EAlign::Center);
	ATowerActor* Mate = nullptr; FMergeInfo Recipe;
	if (T.bTowed) Label(TEXT("Set it down to upgrade"), 203, 706, 344, 24, EFont::ExtraBold, Cream, EAlign::Center);
	else if (T.IsBroken())
	{
		Button("Fix", 22, Action, 362, 79, EPlate::Red, FString::Printf(TEXT("Repair   %d XP"), Round->RepairPrice(T)), [this, &T] { if (!Round->PayRepair(T)) Shake("Fix"); });
		Label(FString::Printf(TEXT("Or park beside it for %d s"), FMath::RoundToInt(Round->Rule("DriveRepairSeconds"))), 203, 759, 336, 22, EFont::Bold, Cream, EAlign::Center);
	}
	else if (MergedTowers::Offered(*Round, T, Mate, Recipe))
	{
		Label(Recipe.DisplayName, 203, 673, 338, 25, EFont::Sign, Mustard, EAlign::Center);
		Button("Merge", 22, 713, 362, 73, EPlate::Mustard, FString::Printf(TEXT("Merge   %s XP"), *Number(MergedTowers::Price(*Round))), [this, &T, Recipe] { MergeNow(T, Recipe); });
	}
	else
	{
		FString Line = bMergeHints ? MergedTowers::Hint(*Round, T) : FString();
		if (Spots.Is(TierId(SubPath, SubTier)) && SubTier > T.Tier[SubPath] + 1 && !bMerged)
		{
			const FUpgradeInfo& U = I.Upgrades[SubPath][SubTier - 1];
			Line = U.DisplayName + TEXT("  /  ") + (T.CanReach(SubPath, SubTier) ? U.What : FString(TEXT("This path is closed")));
		}
		if (Line.IsEmpty())
		{
			for (int32 Path : { 0, 1 }) if (T.Goals[Path])
			{
				if (!Line.IsEmpty()) Line += TEXT("   /   ");
				Line += I.Upgrades[Path][T.Goals[Path] - 1].DisplayName;
			}
			if (Line.IsEmpty()) Line = I.What;
		}
		P.Fill(At + FVector2f(23, Action), { 360, 123 }, Ink, 12);
		P.Wrapped(Line, At + FVector2f(38, Action + 11), 329, EFont::ExtraBold, 21, Cream, 1.04f);
	}
	const bool Sale = SellButton(P, At + FVector2f(21, 864), 364);
	const float RowY = Sale ? 804 : 829, RowH = Sale ? 52 : 79;
	const bool Group = bGroupGoals && All.Recipients.Num() > 1 && !bMerged;
	Button("Details", 20, RowY, Group ? 166 : 366, RowH, EPlate::Cream, TEXT("All tiers"), [this] { bAllTiers = bReturnQuick = true; Spots.Focus(TierId(SubPath, SubTier)); });
	if (Group) Button("Group", 192, RowY, 193, RowH, EPlate::Teal, FString::Printf(TEXT("Select all %d"), All.Recipients.Num()), [this, Type = I.Name] { BeginGroup(Type); });
}
