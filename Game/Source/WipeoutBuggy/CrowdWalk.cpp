// Surfers away from the roads. They land at the four places, leave the road somewhere, and walk downhill on the walking grid: first to a gate somewhere around the tank, and from there to it.
#include "Crowd.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	/** Everything off the road is switched on together with the new tower ranges, so it starts at nobody. */
	constexpr float SureShare = 0.75f; // the share of basic surfers all numbers were made for
}

float ACrowd::ShareOf(const FEnemyInfo& Who) const
{
	if (!Grid.IsLoaded() || Who.bBoss || Who.bFlies || Who.bHuntsCar || !Who.bRoams) return 0.f;
	// The first waves mostly keep to the roads, so a new player learns those first.
	const int32 Wave = Round->Wave();
	const float Calm = bCalmStart && Wave < 5 ? 0.25f + 0.1f * FMath::Max(Wave, 1) : 1.f;
	return FMath::Clamp((Who.Kind == "Small" ? FreeShare / SureShare : FreeShare) * Calm, 0.f, 1.f);
}

void ACrowd::PlanWalk(FSurfer& S)
{
	S.bFree = false; S.Gate = INDEX_NONE; S.LeaveAt = 0.f;
	const float Share = ShareOf(*S.Info);
	if (Share <= 0.f) return;
	// A handful of the same kind from the same place share one plan and stay together.
	FPlan& P = Plans.FindOrAdd(S.Info->Name.ToString() + FString::FromInt(S.Road));
	if (P.Left <= 0 || Now > P.Until)
	{
		P.Left = FMath::Max(GroupSize, 1); P.Until = Now + 6.0;
		P.bFree = Dice.FRand() < Share;
		P.LeaveAt = Map->Roads[S.Road].Length() * Dice.FRandRange(0.03f, 0.5f);
		P.Gate = P.bFree ? PickGate(S.Road, P.LeaveAt) : INDEX_NONE;
	}
	--P.Left;
	S.bFree = P.bFree; S.Gate = P.Gate;
	S.LeaveAt = FMath::Max(P.LeaveAt + Dice.FRandRange(-4.f, 4.f), S.Along);
}

int32 ACrowd::PickGate(int32 Road, float LeaveAt)
{
	const FVector2f From = Map->Roads[Road].At(LeaveAt);
	const float Direct = Grid.Left(From);
	if (Direct < 0.f || !Grid.HasGates()) return INDEX_NONE;
	const auto Side = [this](const FVector2f& P) { const FVector2f D = P - Map->Tank; return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); };
	const float Mine = Side(From);
	float Chance[FWalkGrid::Gates], Sum = 0.f;
	for (int32 g = 0; g < FWalkGrid::Gates; ++g)
	{
		const FVector2f At = Grid.GateAt(g);
		const float There = Grid.LeftTo(g, From), Rest = Grid.Left(At), Turn = FMath::Abs(FMath::FindDeltaAngleDegrees(Mine, Side(At)));
		// Nearer sides are likelier, and nobody walks a ridiculous way round.
		Chance[g] = There < 0.f || Rest < 0.f || Turn > Around || There + Rest > Direct * Detour + 40.f ? 0.f : 1.f - 0.6f * Turn / 180.f;
		Sum += Chance[g];
	}
	if (Sum <= 0.f) return INDEX_NONE;
	float Pick = Dice.FRand() * Sum;
	for (int32 g = 0; g < FWalkGrid::Gates; ++g) if (Chance[g] > 0.f && (Pick -= Chance[g]) <= 0.f) return g;
	return INDEX_NONE;
}

void ACrowd::MeasureLeft(FSurfer& S) const
{
	const float Direct = FVector2f::Distance(S.Flat(), Map->Tank) / 100.f;
	const float OnGrid = S.Info->bFlies ? -1.f : S.Gate >= 0 && S.Mood == ESurferMood::Roam ? Grid.LeftTo(S.Gate, S.Flat()) : Grid.Left(S.Flat());
	// On the way to a gate, the part behind it counts too.
	if (OnGrid >= 0.f) S.Left = OnGrid + (S.Gate >= 0 && S.Mood == ESurferMood::Roam ? FMath::Max(Grid.Left(Grid.GateAt(S.Gate)), 0.f) : 0.f);
	else if (S.Info->bFlies) S.Left = Direct;
	else if (S.Mood == ESurferMood::Walk) S.Left = Map->Roads[S.Road].Length() - S.Along;
	else S.Left = FMath::Max(S.Left, Direct); // off the grid for a moment, like in the air: what they had before
}

FVector2f ACrowd::Uphill(const FSurfer& S) const
{
	if (!S.bFree || S.Mood == ESurferMood::Walk || !Grid.IsLoaded()) return -Map->Roads[S.Road].Forward(S.Along);
	const FVector2f Down = Grid.Way(S.Gate, S.Flat());
	return Down.IsNearlyZero() ? (S.Flat() - Map->Tank).GetSafeNormal() : -Down;
}

int32 ACrowd::TowerNear(const FSurfer& S) const
{
	const float Reach = S.Info->TowerAggro * AggroScale * 100.f;
	int32 Best = INDEX_NONE;
	float Least = Reach * Reach;
	for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
	{
		const ATowerActor* T = Round->AllTowers()[i];
		if (!T || T->IsKnockedOut()) continue;
		const FVector At = T->GetActorLocation();
		if (const float D = FVector2f::DistSquared(FVector2f(At.X, At.Y), S.Flat()); D < Least) { Least = D; Best = i; }
	}
	return Best;
}

FVector2f ACrowd::Heading(FSurfer& S, float Dt)
{
	const FVector2f At = S.Flat();
	if (S.Gate >= 0)
	{
		const float To = Grid.LeftTo(S.Gate, At);
		if (To >= 0.f && To < FWalkGrid::GateNear) S.Gate = INDEX_NONE;
	}
	// Stuck at a step the smoothed way leads across: to the middle of the lowest square beside them, which always works.
	S.StuckTime += Dt;
	if (S.StuckTime > 3.f)
	{
		const bool bStuck = FVector2f::Distance(At, S.StuckAt) < S.Info->Speed * 100.f * 0.25f * S.StuckTime && Now >= S.SlowUntil && Now >= S.StopUntil;
		S.EscapeUntil = bStuck ? Now + 1.2 : 0.0;
		S.StuckAt = At; S.StuckTime = 0.f;
	}
	FVector2f Way = Now < S.EscapeUntil ? Grid.Escape(S.Gate, At) : Grid.Way(S.Gate, At);
	if (Way.IsNearlyZero() && S.Gate >= 0) { S.Gate = INDEX_NONE; Way = Grid.Way(INDEX_NONE, At); }
	// Off the grid, for example after a landing on a roof: towards the tank, and falling off does the rest.
	if (Way.IsNearlyZero()) return (Map->Tank - At).GetSafeNormal();
	if (Now >= S.EscapeUntil && S.Left > 25.f)
	{
		const FVector2f Sway = Way.GetRotated(Weave * FMath::Sin(Now * 0.45 + S.Look * 40.f));
		if (Grid.CanWalk(At + Sway * 180.f)) Way = Sway;
	}
	return Way;
}
