// The estimate, the coloured ground and the road board all read the same walking trails.
#include "RoundScreens.h"
#include "Crowd.h"
#include "ClamAct.h"
#include "GameData.h"
#include "GameSettings.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

using namespace Sign;

void SRoundScreens::LandingHeat(const FPainter& P) const
{
	if (!bCompare || !bRoadCrowds || Pick.IsNone()) return;
	// One sample per trail per cell. A detour winding round a boulder cannot count as a second person.
	struct FCell { FVector Total = FVector::ZeroVector; int32 People = 0, Last = -1; };
	TMap<FIntPoint, FCell> Density;
	const auto& Routes = Round->Crowd()->Trails(Forecast.Wave);
	for (int32 I = 0; I < Routes.Num(); ++I)
	{
		for (const FVector& V : Routes[I].Points)
		{
			FCell& Cell = Density.FindOrAdd(FIntPoint(FMath::FloorToInt(V.X / 950.), FMath::FloorToInt(V.Y / 950.)));
			if (Cell.Last == I) continue;
			Cell.Last = I; ++Cell.People; Cell.Total += V;
		}
	}
	for (const auto& Pair : Density)
	{
		const FCell& C = Pair.Value;
		if (C.People < 3) continue;
		const FVector Centre = C.Total / C.People;
		FVector2f A, B;
		if (!Project(Centre, A) || !Project(Centre + FVector(780, 0, 0), B)) continue;
		const float Intensity = FMath::Min(C.People / 32.f, 1.f);
		const float Size = FMath::Clamp(FVector2f::Distance(A, B), 6.f, 105.f);
		P.Circle(A, Size * 1.55f, Mustard.CopyWithNewOpacity(.033f + .069f * Intensity));
		P.Circle(A, Size, Mustard.CopyWithNewOpacity(.05f + .15f * Intensity));
	}
}

void SRoundScreens::LinkPairs(const FPainter& P)
{
	Offer.Reset();
	if (!bCompare || !bPairLines || bGroup || !Pick.IsNone() || !MergedTowers::AllowedThisRound(*Round)) return;
	const bool Explain = Spots.Is("MergeIntro") && (!bMouse || bOver);
	const auto Above = [this](const ATowerActor& T, FVector2f Point)
	{
		for (const auto& Button : TowerButtons)
		{
			if (FVector2f::DistSquared(Button.Foot, Point) > .01f) continue;
			const float Tall = 2.f * (Point.Y - Button.Centre.Y) + 12.f;
			return Point - FVector2f(0, Tall + ((T.bFree || T.IsReady() || Sleeping(T) || T.HasGoal() || T.Tier[0] == 6 || T.Tier[1] == 6) ? 36.f : 5.f));
		}
		return Point - FVector2f(0, 95);
	};
	const auto& Towers = Round->AllTowers();
	for (int32 I = 0; I < Towers.Num(); ++I)
	{
		ATowerActor* T = Towers[I];
		if (!T || !T->Site || MergedTowers::IsMerged(*T) || (!Explain && FMath::Max(T->Tier[0], T->Tier[1]) < 4)) continue;
		FVector2f A;
		if (!Project(T->GetActorLocation(), A)) continue;
		for (int32 J = I + 1; J < Towers.Num(); ++J)
		{
			ATowerActor* Other = Towers[J];
			if (!Other || !MergedTowers::GrowingPair(*Round, *T, *Other, Explain)) continue;
			FVector2f B;
			if (!Project(Other->GetActorLocation(), B)) continue;
			const FVector2f Left = Above(*T, A), Right = Above(*Other, B);
			const float Top = FMath::Min(Left.Y, Right.Y) - 18.f;
			const FVector2f Peak((Left.X + Right.X) * .5f + (FMath::Abs(Left.X - Right.X) < 28 ? 34.f : 0.f), Top);
			const TArray<FVector2f> Line{ Left, Peak, Right };
			P.Line(Line, Ink, 12); P.Line(Line, Mustard, 6);
			for (const FVector2f End : { Left, Right }) P.Circle(End, 7.f, Mustard, 3.f, Ink);
			P.Star(Peak, 10, Cream);
			if (Explain) for (const FVector2f End : { A, B })
			{
				// Open outlines keep the tower art visible even when one tower has two partners.
				TArray<FVector2f> Rim;
				for (int32 Segment = 0; Segment <= 24; ++Segment)
				{
					const float Angle = Segment * PI / 12.f;
					Rim.Add(End - FVector2f(0, 34) + FVector2f(34 * FMath::Cos(Angle), 39 * FMath::Sin(Angle)));
				}
				P.Line(Rim, Ink, 6.f); P.Line(Rim, Mustard, 3.f);
			}
		}
		ATowerActor* Mate = nullptr;
		FMergeInfo Recipe;
		if ((!Chosen.IsValid() || Chosen.Get() == T) && !Offer.IsValid() && MergedTowers::Offered(*Round, *T, Mate, Recipe) && !Mate->bTowed && !T->bTowed)
			Offer = T;
	}
}

void SRoundScreens::MergeSign(const FPainter& P)
{
	if (!bPairLines || !Pick.IsNone() || bGroup || bExtendSelection || !MergedTowers::AllowedThisRound(*Round)) return;
	if (!Offer.IsValid())
	{
		if (!Chosen.IsValid() && !Round->IsEndless())
		{
			const FVector2f At(W - 310, 111);
			const bool Explain = Spots.Is("MergeIntro") && (!bMouse || bOver);
			P.Plate(EPlate::Mustard, At, { 285, 60 });
			P.Text(TEXT("Merge round!"), { W - 168, 123 }, EFont::Sign, 25, Ink, EAlign::Center);
			Spots.Add({ "MergeIntro", At, { 285, 60 }, [] {}, true });
			if (Explain)
			{
				P.Plate(EPlate::Navy, { W - 487, 177 }, { 462, 98 });
				P.Text(TEXT("Bring a path to tier 6 on each"), { W - 256, 191 }, EFont::Black, 24, Cream, EAlign::Center);
				P.Text(TEXT("linked tower to merge them."), { W - 256, 224 }, EFont::Black, 24, Mustard, EAlign::Center);
			}
		}
		return;
	}
	if (Chosen.IsValid()) return; // The same action is on the card.
	ATowerActor* Mate = nullptr;
	FMergeInfo Recipe;
	if (!MergedTowers::Offered(*Round, *Offer, Mate, Recipe)) return;
	FVector2f Mid;
	if (!Project((Offer->GetActorLocation() + Mate->GetActorLocation()) * .5, Mid)) return;
	const FVector2f Size(370, 108);
	const FBox2f Limits(FVector2f(22, 155), FVector2f(W - Size.X - 22, MapBottom() - Size.Y - 13));
	// Keep the offer close to the pair, without stealing a click meant for a neighbour.
	TArray<FBox2f> Blocked;
	for (const FBox2f& Box : TagBoxes)
		Blocked.Add(FBox2f(Box.Min - Size - FVector2f(12, 32), Box.Max + FVector2f(12, 12)));
	const FVector2f Want(Mid.X - Size.X * .5f, Mid.Y - 93);
	FVector2f At;
	if (!SignRoom::Nearest(Want, Limits, Blocked, At))
	{
		// In a packed corner a key still works. Buying by mouse remains available in either partner's card.
		return;
	}
	if (Spots.Is("MergeNow")) P.FocusRing(At, Size);
	const int32 Fee = MergedTowers::Price(*Round), Purse = FClam::Purse(*Round);
	const bool Poor = bPrices && Purse < Fee;
	const FLinearColor TextColor = Poor ? Cream : Ink;
	P.Plate(Poor ? EPlate::Navy : EPlate::Mustard, At, Size);
	PanelFigure(P, MergedPicture(Recipe.Name), At + FVector2f(54, 90), { 85, 86 });
	const float Px = 23.f * FMath::Min(1.f, 240.f / FMath::Max(Measure(Recipe.DisplayName, Font(EFont::Black, 23)).X, 1.f));
	P.Text(Recipe.DisplayName, At + FVector2f(103, 13), EFont::Black, Px, TextColor);
	P.Piece(TEXT("xp-star"), At + FVector2f(103, 51), { 34, 34 });
	const FString Price = Poor ? Number(Fee - Purse) + TEXT(" more") :
		bBuildHelp && Fee > 0 && Fee > Round->Xp ? TEXT("Borrow ") + Number(Fee - Round->Xp) : Number(Fee);
	const float PricePx = 27.f * FMath::Min(1.f, (P.bPad ? 100.f : 147.f) / FMath::Max(1.f, Measure(Price, Font(EFont::Black, 27)).X));
	P.Text(Price, At + FVector2f(142, 49), EFont::Black, PricePx, TextColor);
	if (P.bPad) P.Text(FGameSettings::Get().Shortcut(EAct::Merge,true), At + FVector2f(345, 54), EFont::Black, 19, TextColor, EAlign::Right);
	else P.Key(FGameSettings::Get().Hint(EAct::Merge), At + FVector2f(297, 45), .91f);
	Spots.Add({ "MergeNow", At, Size, [this, Recipe] { if (Offer.IsValid()) MergeNow(*Offer, Recipe); }, true });
}

bool SRoundScreens::Sleeping(const ATowerActor& T) const { return IdleAfterWave(*Round, T); }

bool SRoundScreens::IdleAfterWave(const ARoundGame& Game, const ATowerActor& T)
{
	// Use the last complete wave. A tower built after the start never had a full chance.
	const bool Between = Game.GetPhase() != ERoundPhase::Fighting;
	const int32 Completed = Game.Wave() - (Between ? 0 : 1);
	if (Completed <= T.PlacedIn || !T.bSaves || T.IsKnockedOut() || T.bFree || !T.Info) return false;
	// In the opening, a tower can be waiting for its first landing on a road that is still closed.
	if (bIdleGrace && Completed < Game.Rule("MainRoadFromWave") && (Between ? T.Earned : T.EarnedAtWaveStart) <= 0.f) return false;
	const FName Type = T.Info->Name;
	if (Type == "Bank" || Type == "MaxVolume" || Type == "Signpost" || Type == "LifeguardPost" || Type == "Decoy" ||
		Type == "ShirtCannon" || (Type == "GiantFan" && T.Tier[1] > T.Tier[0])) return false;
	return (Between ? T.Earned - T.EarnedAtWaveStart : T.EarnedLastWave) <= 0.f;
}

void SRoundScreens::NextAlert()
{
	const int32 N = Round->AllTowers().Num(), Start = Chosen.IsValid() ? Chosen->Index : -1;
	for (int32 I = 1; I <= N; ++I)
	{
		ATowerActor* T = Round->Tower((Start + I) % N);
		if (!T || T->bTowed || MergedTowers::IsMerged(*T) || MergedTowers::Whole(*Round, *T)) continue;
		ATowerActor* Mate = nullptr; FMergeInfo Recipe;
		if (T->IsBroken() || T->bFree || T->IsReady() || Sleeping(*T) || MergedTowers::Offered(*Round, *T, Mate, Recipe))
		{
			FVector2f Body;
			if (!Project(T->GetActorLocation(), Body) || Body.X < 60 || Body.X > W - 60 || Body.Y < 225 || Body.Y > MapBottom() - 40)
			{
				bOverview = false;
				LookAt = T->GetActorLocation();
			}
			PickTower(*T); Round->Noise2D("DuckHop", .6f);
			return;
		}
	}
	Round->Noise2D("Click");
}

void SRoundScreens::Celebrate(ATowerActor& T)
{
	CelebrateAt = Now;
	Celebrated = &T;
}

void SRoundScreens::BuyRepair(ATowerActor& T)
{
	auto Prior = Purchases.Before(*Round, FBuildUndo::EAction::Fix, T);
	if (!Round->PayRepair(T)) { Shake("Fix"); return; }
	Purchases.Done(MoveTemp(Prior));
	Celebrate(T);
}

void SRoundScreens::UndoBuild()
{
	ATowerActor* Back = nullptr;
	if (!Purchases.Restore(*Round, Back)) { Shake("Undo"); return; }
	// Forget every action capturing an actor that may just have been removed.
	Spots.Begin(); Spots.End(); TowerButtons.Reset(); Selected.Reset(); Offer.Reset();
	Chosen.Reset(); Growing.Reset(); Celebrated.Reset(); SaleTarget.Reset(); PhoneFor.Reset();
	CompareArea = FBox2f(ForceInit); Forecast = TowerSigns::FBoard();
	bGroup = bAllTiers = bReturnQuick = bHeld = bCentre = bPinned = bFollow = bOver = bDraggingCard = bExtendSelection = bPhoneAll = false;
	Pad = INDEX_NONE; Pick = NAME_None; SixAt = SoldAt = GoalNoticeAt = -100.;
	if (Back) PickTower(*Back);
	if (bOverview) MeasureMap();
	Round->Noise2D("Click");
}
