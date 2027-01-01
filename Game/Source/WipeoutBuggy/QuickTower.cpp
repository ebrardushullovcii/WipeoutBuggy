// The small build sign and group orders. No simulated purchases while the map is paused.
#include "GameSettings.h"
#include "Fingers.h"
#include "RoundScreens.h"
#include "ClamAct.h"
#include "Endless.h"
#include "Finds.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "MaxAct.h"
#include "PathLines.h"
#include "RoundGame.h"
#include "RoundController.h"
#include "TowerActor.h"

using namespace Sign;

namespace
{
	struct FGroupOrder
	{
		TArray<ATowerActor*> Recipients;
		int32 Cost = 0, StillNeeded = 0, Saved = 0, Replaced = 0, Waiting = 0;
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

	FGroupOrder OrderFor(ARoundGame& Game, FName Type, const int32* Goals = nullptr, const TArray<TWeakObjectPtr<ATowerActor>>* Selected = nullptr)
	{
		FGroupOrder Order;
		const AFinds* Finds = AFinds::Of(&Game);
		const int32 Side = AEndless::SideTiers(&Game, FMath::RoundToInt(Game.Rule("OffPathTiers")));
		for (ATowerActor* T : Game.AllTowers())
		{
			if (!T || (Selected && Selected->Num() ? !Selected->Contains(T) : T->Info->Name != Type) || !Eligible(*T, Goals) || MergedTowers::Whole(Game, *T)) continue;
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
			Order.StillNeeded += Total - Saved;
			if (Game.bGoalsTakeXp) Order.Cost += Total - Saved;
		}
		return Order;
	}

	FName TierId(int32 Path, int32 Tier) { return FName(*FString::Printf(TEXT("Tier%d"), Path * 10 + Tier)); }
}

bool SRoundScreens::InGroup(const ATowerActor& T) const
{
	if (bPhoneAll) return (PhoneKind.IsNone() || T.Info->Name == PhoneKind) && HasGroupGoal() && Eligible(T, GroupGoals);
	return bGroup && Chosen.IsValid() && (Selected.IsEmpty() ? T.Info == Chosen->Info : Selected.ContainsByPredicate([&T](const auto& Member) { return Member.Get() == &T; })) && Eligible(T, GroupGoals);
}

SRoundScreens::FPhoneOrder SRoundScreens::PhoneOrder(FName Kind, bool bSteps) const
{
	TArray<TWeakObjectPtr<ATowerActor>> Every;
	FPhoneOrder Out;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || (!Kind.IsNone() && T->Info->Name != Kind) || MergedTowers::Whole(*Round, *T) || MergedTowers::IsMerged(*T)) continue;
		Every.Add(T);
		Out.Planned += T->HasGoal();
	}
	if (Every.IsEmpty()) return Out;
	const FGroupOrder Order = OrderFor(*Round, Kind, bSteps && HasGroupGoal() ? GroupGoals : nullptr, &Every);
	Out.Towers = Order.Recipients.Num(); Out.Needs = Order.StillNeeded;
	return Out;
}

void SRoundScreens::PickGroupStep(int32 Path, int32 Tier)
{
	GroupGoals[Path] = GroupGoals[Path] == Tier ? 0 : Tier;
	GoalNoticeAt = -100.; // what the last order did is old news
	const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(Round->Rule("OffPathTiers")));
	if (GroupGoals[Path] > Side && GroupGoals[1 - Path] > Side)
	{
		GroupGoals[1 - Path] = Side;
		GoalNotice = FString::Printf(TEXT("Only one path goes past step %d, so the other stops there."), Side); GoalNoticeAt = Now;
	}
}

void SRoundScreens::ApplyPhoneAll()
{
	int32 Many = 0;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !InGroup(*T) || MergedTowers::Whole(*Round, *T) || MergedTowers::IsMerged(*T)) continue;
		++Many;
		for (int32 P : { 0, 1 }) if (GroupGoals[P] > T->Tier[P] && T->Goals[P] != GroupGoals[P]) Round->ToggleGoal(*T, P, GroupGoals[P]);
	}
	if (!Many) { Shake("AllGo"); return; }
	GoalNotice = Many == 1 ? FString(TEXT("Done! It upgrades itself now.")) : FString::Printf(TEXT("Done! %d towers upgrade themselves now."), Many); GoalNoticeAt = Now;
	Round->Noise2D("Click");
}

void SRoundScreens::StopPhoneAll()
{
	for (ATowerActor* T : Round->AllTowers()) if (T && (PhoneKind.IsNone() || T->Info->Name == PhoneKind) && !MergedTowers::Whole(*Round, *T) && !MergedTowers::IsMerged(*T)) T->DropGoal();
	GoalNotice = TEXT("Stopped. They wait for you again."); GoalNoticeAt = Now;
	Round->Noise2D("Click");
}

int32 SRoundScreens::GroupSize() const
{
	return bGroup && Chosen.IsValid() ? OrderFor(*Round, Chosen->Info->Name, GroupGoals, &Selected).Recipients.Num() : 0;
}

int32 SRoundScreens::GroupCost(bool bAllSavings) const
{
	if (!bGroup || !Chosen.IsValid()) return 0;
	const FGroupOrder Order = OrderFor(*Round, Chosen->Info->Name, GroupGoals, &Selected);
	return bAllSavings ? Order.StillNeeded : Order.Cost;
}

void SRoundScreens::BeginGroup(FName Type)
{
	if (!bQuick || !bGroupGoals) return;
	const FGroupOrder All = OrderFor(*Round, Type);
	if (All.Recipients.IsEmpty()) { Shake("Group"); return; }
	if (!Chosen.IsValid() || Chosen->Info->Name != Type) PickTower(*All.Recipients[0]);
	Selected.Reset(); bGroup = true; GroupGoals[0] = GroupGoals[1] = 0;
	Spots.Focus(TierId(0, 1));
}

void SRoundScreens::ApplyGroup()
{
	if (!bGroup || !Chosen.IsValid() || !HasGroupGoal() || !bGroupGoals) return;
	const FGroupOrder Order = OrderFor(*Round, Chosen->Info->Name, GroupGoals, &Selected);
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
	// Number tiles are safe to compare, even when the tier is affordable.
	SubPath = Path; SubTier = Tier;
}

void SRoundScreens::BuyNext(int32 Path)
{
	if (!Chosen.IsValid() || bGroup) return;
	if (!Chosen->CanUpgrade(Path) || Chosen->IsKnockedOut() || MergedTowers::Whole(*Round, *Chosen))
	{
		Shake("Buy"); return;
	}
	SubPath = Path; SubTier = Chosen->Tier[Path] + 1;
	Buy();
}

void SRoundScreens::QuickPreview()
{
	const ATowerActor& T = *Chosen;
	bPreviewTier = false;
	if (CardAlone()) return; // on the phone's card a tap picks the path, and it stays picked until Buy
	// Mouse focus can still name a previous tile after leaving the panel.
	const FSpot* Hit = Spots.Get();
	const FVector2f Pointer = ToSheet(MousePx);
	const bool Pointing = !bMouse || (bOver && Hit && Pointer.X >= Hit->At.X && Pointer.Y >= Hit->At.Y &&
		Pointer.X <= Hit->At.X + Hit->Size.X && Pointer.Y <= Hit->At.Y + Hit->Size.Y);
	if (Pointing) for (int32 Path : { 0, 1 })
	{
		if (Spots.Is(Path ? "QuickB" : "QuickA"))
		{
			SubPath = Path; SubTier = FMath::Min(T.Tier[Path] + 1, 6); bPreviewTier = true; return;
		}
		for (int32 N = 1; N <= 6; ++N) if (Spots.Is(TierId(Path, N)))
		{
			SubPath = Path; SubTier = N; bPreviewTier = true; return;
		}
	}
	if (bGroup && HasGroupGoal())
	{
		SubPath = GroupGoals[0] >= GroupGoals[1] ? 0 : 1; SubTier = GroupGoals[SubPath]; bPreviewTier = true;
	}
	else if (const int32 Goal = T.GoalPath(); Goal != INDEX_NONE) { SubPath = Goal; SubTier = T.Goals[Goal]; }
	else if (const int32 Next = T.NextPath(); Next != INDEX_NONE) { SubPath = Next; SubTier = T.Tier[Next] + 1; }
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
		Label(Title, X + Wide * .5f, Y + High * .5f - (Wide < 155 ? 14.f : 17.f), Wide - 18, 23, Wide < 155 ? EFont::Black : EFont::Sign, Kind == EPlate::Cream || Kind == EPlate::Mustard ? Ink : Cream, EAlign::Center);
		Spots.Add({ Id, A, Size, MoveTemp(Act), true });
	};
	P.Plate(EPlate::Navy, At, { 406, 942 });
	const ATowerActor* Whole = MergedTowers::Whole(*Round, T);
	const ATowerActor& Display = Whole ? *Whole : T;
	const auto Wrap = [&](const FString& Line, float X, float Y, float Width, float Px, int32 Lines, FLinearColor Color)
	{
		while (Px > 13 && P.Faded(0.f).Wrapped(Line, { 0, 0 }, Width, EFont::Bold, Px, Color, 1.f) > (Lines + .1f) * Px) --Px;
		P.Wrapped(Line, At + FVector2f(X, Y), Width, EFont::Bold, Px, Color, 1.f);
	};

	// The header, meters and range ring follow the same focus. The map keeps showing the owned model.
	const bool bTier = bPreviewTier && !Whole;
	const FString Pic = bTier ? TowerPicture(I.Name, SubPath, SubTier) : TowerPicture(Display);
	PanelFigure(P, Pic, At + FVector2f(84, 157), { 139, 157 });
	Label(Display.Info->DisplayName, 160, 21, 182, 27, EFont::Sign, Cream);
	Button("Close", 343, 18, 44, 46, EPlate::Cream, TEXT("X"), [this] { Close(); });
	Label(bGroup ? FString::Printf(TEXT("%d selected   /   %d total"), Order.Recipients.Num(), All.Recipients.Num()) :
		FString::Printf(TEXT("Level %d   /   %d%% health"), T.Tier[0] + T.Tier[1], FMath::RoundToInt(100.f * Display.Health / FMath::Max(1.f, Display.MaxHealth))),
		160, 65, 220, 22, EFont::ExtraBold, Cream);
	if (bGroup)
	{
		const FString CostText = !HasGroupGoal() ? TEXT("Pick one or two goals") :
			Order.Cost ? FString::Printf(TEXT("Up to %s of your XP"), *Number(Order.Cost)) : TEXT("0 of your XP");
		Label(CostText, 160, 101, 219, 25, EFont::Black, Mint);
	}
	else
	{
		const float Cost = T.BarSize();
		Label(T.bFree && !Whole ? FString(TEXT("Free upgrade")) : FString::Printf(TEXT("%s XP saved"), *Number(FMath::FloorToInt(T.Bar))),
			160, 98, 213, 24, EFont::Black, Mint);
		P.Bar(At + FVector2f(160, 134), { 215, 8 }, Cost > 0.f ? FMath::Clamp(T.Bar / Cost, 0.f, 1.f) : 0.f, Mint, 4.f, false);
	}
	WalletSwitch(P, At + FVector2f(21, 164), 364);

	for (int32 Path : { 0, 1 })
	{
		const float Y = 228.f + Path * 137.f;
		const FName BuyId = Path ? FName("QuickB") : FName("QuickA");
		const bool bOpen = !Whole && T.CanUpgrade(Path);
		const int32 Next = FMath::Min(T.Tier[Path] + 1, 6);
		const int32 Goal = bGroup ? GroupGoals[Path] : T.Goals[Path];
		const int32 Show = bGroup ? (Goal ? Goal : 1) : Next;
		const bool bCanBuy = bOpen && !T.IsKnockedOut() && !bGroup;
		const bool bHot = bCanBuy && SubPath == Path && SubTier == Next && bTier;
		const FVector2f A = At + FVector2f(21 + (SubPath == Path ? ShakeOf("Buy") : 0.f), Y), Size(364, 76);
		P.Plate(bHot ? EPlate::Mustard : bGroup || bCanBuy ? EPlate::Teal : EPlate::Off, A, Size);
		const FLinearColor C = bHot ? Ink : Cream;
		const float Begin = bCanBuy ? 82 : 39;
		Label(FPathLines::DisplayName(I.Paths[Path]).ToUpper(), Begin, Y + 7, 167, 18, EFont::Black, C);
		const FString Price = bGroup ? (Goal ? FString::Printf(TEXT("Goal %d"), Goal) : FString(TEXT("Choose"))) :
			!bOpen ? (T.Tier[Path] == 6 ? TEXT("Complete") : TEXT("Closed")) : !bCanBuy ? TEXT("Waiting") : T.bFree ? TEXT("Free") :
			FString::Printf(TEXT("%s XP"), *Number(T.Missing(Path)));
		Label(Price, 368, Y + 7, 100, 23, EFont::Black, bHot ? Ink : Mint, EAlign::Right);
		if (bCanBuy)
		{
			P.Key(FGameSettings::Get().Hint(Path ? EAct::Path2 : EAct::Path1), A + FVector2f(13, 19), .78f);
			Spots.Add({ BuyId, A, Size, [this, Path] { BuyNext(Path); }, true });
		}
		Label(!bOpen && !bGroup && T.Tier[Path] < 6 ? FString(TEXT("Path closed")) : I.Upgrades[Path][Show - 1].DisplayName,
			Begin, Y + 26, 368 - Begin, 24, EFont::Sign, C);
		for (int32 N = 1; N <= 6; ++N)
		{
			const FName Id = TierId(Path, N);
			const FVector2f Tile = At + FVector2f(24 + 61 * (N - 1), Y + 83);
			const bool bOwn = !bGroup && N <= T.Tier[Path], bGoal = Goal == N;
			const bool bNext = !bGroup && bOpen && Next == N;
			const bool bLight = Spots.Is(Id) && (bTier || !bMouse);
			P.Outlined(Tile, { 53, 39 }, bGoal ? Purple : bOwn ? PathColor(I.Name, Path) : bLight ? Mustard : Ink, 9, 2, bLight ? Cream : bNext ? Mustard : NavyLight);
			P.Text(FString::FromInt(N), Tile + FVector2f(26, 3), EFont::Black, 24, bLight && !bGoal && !bOwn ? Ink : Cream, EAlign::Center);
			if (bGoal) P.Star(Tile + FVector2f(48, 4), 8, Mustard);
			Spots.Add({ Id, Tile, { 53, 39 }, [this, Path, N] { ChooseTier(Path, N); }, true });
		}
	}

	const bool HasPlan = bGroup ? HasGroupGoal() : T.HasGoal();
	FString Guide;
	if (Now - GoalNoticeAt < 3.) Guide = GoalNotice;
	else if (bGroup) Guide = TEXT("Choose a tier on one or both paths");
	else if (!HasPlan) Guide = P.bPad ? FGameSettings::Get().Caption(EAct::Goal,true) + TEXT(" sets the tier as a goal") : FString(TEXT("Right-click a tier on each path for goals"));
	else for (int32 Path : { 0, 1 }) if (T.Goals[Path])
	{
		if (!Guide.IsEmpty()) Guide += TEXT("    /    ");
		Guide += FString::Printf(TEXT("%s %d"), *FPathLines::DisplayName(I.Paths[Path]), T.Goals[Path]);
	}
	Label(Guide, 203, 497, 354, 21, EFont::ExtraBold, HasPlan ? Hex(0xE0BCFF) : Cream, EAlign::Center);

	const int32 NextPath = T.NextPath();
	const bool NextPreview = !bTier && !Whole && !bGroup && NextPath != INDEX_NONE;
	const int32 PathShown = NextPreview ? NextPath : SubPath;
	const int32 TierShown = NextPreview ? T.Tier[NextPath] + 1 : SubTier;
	const FUpgradeInfo& U = I.Upgrades[PathShown][TierShown - 1];
	P.Fill(At + FVector2f(21, 528), { 364, 216 }, Ink, 13);
	Label(bTier || NextPreview ? U.DisplayName : Display.Info->DisplayName, 37, 536, 332, 25, EFont::Sign, Mustard);
	Wrap(bTier || NextPreview ? (bGroup ? U.What : T.UpgradeText(PathShown, TierShown)) : Display.Info->What, 37, 572, 332, 21, 3, Cream);
	if (!Whole) TierStats(P, T, At + FVector2f(37, 640), true, bTier || NextPreview, PathShown, TierShown);

	if (bGroup)
	{
		const bool Any = HasGroupGoal() && !Order.Recipients.IsEmpty();
		Label(!HasGroupGoal() ? TEXT("No changes until you confirm") : !Any ? TEXT("No tower can reach that tier") :
			FString::Printf(TEXT("%d skipped   /   %d waiting for repair or drop"), All.Recipients.Num() - Order.Recipients.Num(), Order.Waiting),
			203, 759, 351, 21, EFont::Bold, Cream, EAlign::Center);
		Label(FString::Printf(TEXT("%d saved   /   %d goals replaced"), Order.Saved, Order.Replaced), 203, 796, 342, 22, EFont::ExtraBold, Mint, EAlign::Center);
		Button("CancelGroup", 20, 848, 134, 69, EPlate::Cream, TEXT("Cancel"), [this] { Close(); });
		if (Any) Button("ConfirmGroup", 163, 848, 222, 69, EPlate::Mustard, FString::Printf(TEXT("Apply to %d"), Order.Recipients.Num()), [this] { ApplyGroup(); });
		return;
	}
	ATowerActor* Mate = nullptr; FMergeInfo Recipe;
	if (T.bTowed) Label(TEXT("Set it down to upgrade or sell"), 203, 779, 344, 23, EFont::ExtraBold, Cream, EAlign::Center);
	else if (T.IsBroken())
	{
		Button("Fix", 22, 756, 362, 53, EPlate::Red, FString::Printf(TEXT("Repair   %d XP"), Round->RepairPrice(T)), [this, &T] { BuyRepair(T); });
		Label(FString::Printf(TEXT("Or park beside it for %d s"), FMath::RoundToInt(Round->Rule("DriveRepairSeconds"))), 203, 811, 336, 20, EFont::Bold, Cream, EAlign::Center);
	}
	else if (MergedTowers::Offered(*Round, T, Mate, Recipe))
	{
		Label(Recipe.DisplayName, 203, 749, 338, 22, EFont::Sign, Mustard, EAlign::Center);
		Button("Merge", 22, 782, 362, 54, EPlate::Mustard, FString::Printf(TEXT("Merge   %s XP"), *Number(MergedTowers::Price(*Round))), [this, &T, Recipe] { MergeNow(T, Recipe); });
	}
	else
	{
		FString Line = bMergeHints ? MergedTowers::Hint(*Round, T) : FString();
		if (bTier && SubTier > T.Tier[SubPath] && !T.CanReach(SubPath, SubTier)) Line = TEXT("This tier is closed on this path.");
		else if (bTier && SubTier == 3 && T.Tier[SubPath] == 2 && !AEndless::BothPaths(Round)) Line = TEXT("Buying tier 3 limits the other path to tier 2.");
		else if (Line.IsEmpty() && bTier && SubTier > T.Tier[SubPath] + 1)
			Line = FString::Printf(TEXT("Tier %d costs %d XP. Buy tier %d first."), SubTier, U.XpCost, SubTier - 1);
		if (Line.IsEmpty()) Line = Whole ? FString(TEXT("Merged tower")) : I.What;
		Wrap(Line, 26, 755, 354, 21, 4, Cream);
	}
	const bool Group = bGroupGoals && All.Recipients.Num() > 1 && !Whole;
	const bool Sale = SellButton(P, At + FVector2f(Group ? 277 : 194, 854), Group ? 108 : 191);
	Button("Details", 21, 851, Group ? 91 : 163, 58, EPlate::Cream, TEXT("All tiers"), [this] { bAllTiers = bReturnQuick = true; Spots.Focus(TierId(SubPath, SubTier)); });
	if (Group) Button("Group", 120, 851, Sale ? 149 : 264, 58, EPlate::Teal, FString::Printf(TEXT("Goals for %d"), All.Recipients.Num()), [this, Type = I.Name] { BeginGroup(Type); });
}
