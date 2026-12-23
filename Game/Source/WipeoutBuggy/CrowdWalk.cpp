// Surfers away from the roads. They land at the four places, leave the road somewhere, and walk downhill on the walking grid: first to a gate somewhere around the tank, and from there to it.
#include "Crowd.h"
#include "GameData.h"
#include "MergedTowers.h"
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
	return FMath::Clamp((Who.Name == "SmallSurfer" ? FreeShare / SureShare : FreeShare) * Calm, 0.f, 1.f);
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
		P.Gate = P.bFree ? PickGate(S.Road, P.LeaveAt, Dice) : INDEX_NONE;
	}
	--P.Left;
	S.bFree = P.bFree; S.Gate = P.Gate;
	S.LeaveAt = FMath::Max(P.LeaveAt + Dice.FRandRange(-4.f, 4.f), S.Along);
}

int32 ACrowd::PickGate(int32 Road, float LeaveAt, FRandomStream& Luck) const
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
	float Pick = Luck.FRand() * Sum;
	for (int32 g = 0; g < FWalkGrid::Gates; ++g) if (Chance[g] > 0.f && (Pick -= Chance[g]) <= 0.f) return g;
	return INDEX_NONE;
}

const TArray<ACrowd::FTrail>& ACrowd::Trails()
{
	Grid.Update(); // the building view stops the clock, but the other thread may be done by now
	const int32 Open = FMath::Clamp(Round->RoadsOpen(), 1, Map->Roads.Num());
	const float Share = ShareOf(FGameData::Get().Enemy("Surfer"));
	uint32 Key = HashCombine(GetTypeHash(Open), GetTypeHash(Share));
	for (const float V : { Around, Detour }) Key = HashCombine(Key, GetTypeHash(V));
	Key = HashCombine(Key, PointerHash(Grid.Version())) | 1u;
	if (Key == GuessedFor) return Guesses;
	GuessedFor = Key;
	Guesses.Reset();
	constexpr int32 People = 100;
	constexpr float Step = 300.f;
	FRandomStream Luck(Round->Seed() + Open); // the same guesses every time you look
	for (int32 i = 0; i < People; ++i)
	{
		FTrail& T = Guesses.AddDefaulted_GetRef();
		T.Road = i % Open;
		const FRoad& Lane = Map->Roads[T.Road];
		// Whoever stays on the road is spread evenly, so the share is right on every road.
		T.bFree = Share > 0.f && FMath::Frac((i / Open + 0.5f) * Share) < Share;
		T.LeaveAt = T.bFree ? Lane.Length() * Luck.FRandRange(0.03f, 0.5f) : Lane.Length();
		for (float M = 0.f; M <= T.LeaveAt; M += Step / 100.f) { const FVector2f P = Lane.At(M); T.Points.Add(FVector(P.X, P.Y, Grid.HeightAt(P) + 45.)); }
		if (!T.bFree) continue;
		int32 Gate = PickGate(T.Road, T.LeaveAt, Luck);
		FVector2f At = Lane.At(T.LeaveAt);
		for (int32 n = 0; n < 500 && FVector2f::Distance(At, Map->Tank) > 1200.f; ++n)
		{
			if (Gate >= 0) if (const float To = Grid.LeftTo(Gate, At); To < 0.f || To < FWalkGrid::GateNear) Gate = INDEX_NONE;
			FVector2f D = Grid.Way(Gate, At);
			// The smoothed way can lead into a wall. Then it's the square beside them, as for anybody who is stuck.
			if (D.IsNearlyZero() || !Grid.CanWalk(At + D * Step)) D = Grid.Escape(Gate, At);
			if (D.IsNearlyZero()) break;
			At += D * Step;
			T.Points.Add(FVector(At.X, At.Y, Grid.HeightAt(At) + 45.));
		}
	}
	return Guesses;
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
		if (!T || T->IsKnockedOut() || MergedTowers::IsMerged(*T)) continue; // a merged tower takes its damage through its two halves
		const FVector At = T->GetActorLocation();
		if (const float D = FVector2f::DistSquared(FVector2f(At.X, At.Y), S.Flat()); D < Least) { Least = D; Best = i; }
	}
	return Best;
}

FVector2f ACrowd::AroundTowers(const FSurfer& S, const FVector2f& Way) const
{
	const FVector2f At = S.Flat();
	const float Wide = Kind(S).Wide;
	bool bAny = false;
	FVector2f Out = FVector2f::ZeroVector;
	float Deep = 0.f;
	for (const ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->Info) continue;
		// Whoever has left his square walks into the crowd, and there is room under him.
		if (T->Site && !MergedTowers::IsMerged(*T) && FVector::Dist2D(T->GetActorLocation(), T->Site->Where) > 100.) continue;
		const FVector2f Middle(T->GetActorLocation().X, T->GetActorLocation().Y);
		if (FVector2f::DistSquared(Middle, At) > FMath::Square(2600.f)) continue;
		// A merged tower is a long one, 30 x 12 m. Sublet's camper van needs 10 x 10, and all others fit on 8 x 8.
		const bool bLong = MergedTowers::IsMerged(*T);
		const FVector F = T->GetActorForwardVector().GetSafeNormal2D();
		const FVector2f Axis(F.X, F.Y), D = At - Middle, From = D - Axis * (bLong ? FMath::Clamp(D | Axis, -900.f, 900.f) : 0.f);
		const float Room = (bLong ? 700.f : T->Info->Name == "HermitCrab" ? 665.f : 560.f) + (Wide - 1.f) * 60.f + 160.f;
		if (const float In = Room - From.Size(); In > Deep && (From | Way) < 0.f) { Deep = In; bAny = true; Out = From.GetSafeNormal(); }
	}
	if (!bAny) return Way;
	// Along its side, the shorter way first. Where that's a wall, the other one, and if there's no way at all, straight on.
	const FVector2f Side = (Way | FVector2f(-Out.Y, Out.X)) >= (S.Look - .5f) * .1f ? FVector2f(-Out.Y, Out.X) : FVector2f(Out.Y, -Out.X);
	const float Turn = FMath::Clamp(Deep / 160.f, 0.f, 1.f);
	for (const float Sign : { 1.f, -1.f })
	{
		const FVector2f New = FMath::Lerp(Way, Side * Sign + Out * (Deep > 200.f ? .5f : 0.f), Turn).GetSafeNormal();
		if (!New.IsNearlyZero() && Grid.CanWalk(At + New * 180.f)) return New;
	}
	return Way;
}

FVector2f ACrowd::Farther(const FSurfer& S, float Far) const
{
	FVector2f P = S.Flat();
	int32 Gate = S.Gate;
	while (Far > 1.f)
	{
		FVector2f Way = Grid.Way(Gate, P);
		if (Way.IsNearlyZero() && Gate >= 0) { Gate = INDEX_NONE; Way = Grid.Way(INDEX_NONE, P); }
		if (Way.IsNearlyZero()) Way = (Map->Tank - P).GetSafeNormal();
		const float Go = FMath::Min(Far, 200.f);
		P += Way * Go;
		Far -= Go;
	}
	return P;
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
	if (bAroundTowers && Now >= S.EscapeUntil) Way = AroundTowers(S, Way);
	return Way;
}
