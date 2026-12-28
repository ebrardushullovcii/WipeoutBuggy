// Surfers away from the roads. They land at the four places, leave the road somewhere, and walk downhill on the walking grid: first to a gate somewhere around the tank, and from there to it.
#include "Crowd.h"
#include "GameData.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "TowerActor.h"

namespace
{
	/** Everything off the road is switched on together with the new tower ranges, so it starts at nobody. */
	constexpr float SureShare = 0.75f; // the share of basic surfers all numbers were made for
}

float ACrowd::Leaving() { return FreeShare >= 0.f ? FreeShare : FGameData::Get().Rule("LeaveRoadShare"); }

float ACrowd::TurningToCar() { return CarShare >= 0.f ? CarShare : FGameData::Get().Rule("CarDrawShare"); }
float ACrowd::GateToCar() { return CarSide >= 0.f ? CarSide : FGameData::Get().Rule("GateNearCar"); }
float ACrowd::CarReach() { return CarWithin >= 0.f ? CarWithin : FGameData::Get().Rule("CarDrawMeters"); }

void ACrowd::TurnToCar(FSurfer& S, const FVector& CarAt)
{
	if (S.Mood != ESurferMood::Walk && S.Mood != ESurferMood::Roam && S.Mood != ESurferMood::GoHome) return;
	const FVector2f To(CarAt.X - S.Pos.X, CarAt.Y - S.Pos.Y);
	if (FMath::Abs(To.X) > CarDrawCm || FMath::Abs(To.Y) > CarDrawCm || To.SizeSquared() > CarDrawCm * CarDrawCm || FMath::Abs(CarAt.Z - S.Pos.Z) > 600.f) return;
	// Only the ones who walk and hit cars anyway, and always the same ones. So a crowd splits into those who come and those who walk on to the tank.
	const bool bCurious = S.Info->bRoams && !S.Info->bBoss && !S.Info->bFlies && !S.Info->bHuntsCar && S.Info->CarDamage > 0.f && (uint32(S.Id) * 2654435761u >> 16) % 1000 < uint32(CarDrawShare * 1000.f);
	if (!bCurious || S.Lure || InAir(S)) { S.CarAgain = Now + (bCurious ? 1.0 : 6.0); return; }
	// Not if something is in the way. They'd run into it and stand there.
	if (Grid.IsLoaded())
	{
		const float Far = To.Size();
		const FVector2f Step = To / FMath::Max(Far, 1.f) * 300.f;
		FVector2f At = S.Flat();
		for (float Gone = 300.f; Gone < Far; Gone += 300.f) { At += Step; if (!Grid.CanWalk(At)) { S.CarAgain = Now + 1.0; return; } }
	}
	S.AngryUntil = FMath::Max(S.AngryUntil, Now + double(CarDrawSeconds));
	S.CarLeash = CarDrawCm * 0.0125f;
	S.CarAgain = Now + double(CarDrawSeconds + CarDrawRest);
}

void ACrowd::LeaveCar(FSurfer& S)
{
	S.CarLeash = 0.f;
	S.CarAgain = FMath::Max(S.CarAgain, Now + double(CarDrawRest));
	// From wherever the car led them they walk on over the open ground. Back to the road could be through a house.
	if (Grid.IsLoaded() && !S.bFree && Grid.Left(S.Flat()) >= 0.f && FVector2f::Distance(S.Flat(), Map->Roads[S.Road].At(Nearest(S, 60.f))) > 1200.f)
	{
		S.bFree = true; S.LeaveAt = 0.f; S.Gate = INDEX_NONE;
	}
	S.StuckAt = S.Flat(); S.StuckTime = 0.f;
}

float ACrowd::ShareOf(const FEnemyInfo& Who, int32 Road, int32 ForWave) const
{
	const int32 Main = ForWave > 0 ? Round->MainRoad(ForWave) : Round->MainRoad();
	const float OnMain = Road == Main ? (FGameData::bOldNumbers ? 0.f : FGameData::Get().Rule("MainRoadLeaves")) : 1.f; // most of the big crowd stays together, the others come from all sides
	if (OnMain <= 0.f) return 0.f;
	if (!Grid.IsLoaded() || Who.bBoss || Who.bFlies || Who.bHuntsCar || !Who.bRoams) return 0.f;
	// The first waves keep to the roads, so a new player learns those first and a few towers are enough. Then more leave with every wave.
	const float From = FGameData::Get().Rule("LeaveRoadFromWave"), Over = FMath::Max(FGameData::Get().Rule("LeaveRoadOverWaves"), 1.f);
	const float Calm = bCalmStart ? FMath::Clamp(((ForWave > 0 ? ForWave : Round->Wave()) - From + 1.f) / Over, 0.f, 1.f) : 1.f;
	return FMath::Clamp((Who.Name == "SmallSurfer" ? Leaving() / SureShare : Leaving()) * Calm * OnMain, 0.f, 1.f);
}

void ACrowd::PlanWalk(FSurfer& S)
{
	S.bFree = false; S.Gate = INDEX_NONE; S.LeaveAt = 0.f;
	const float Share = ShareOf(*S.Info, S.Road);
	if (Share <= 0.f) return;
	// A handful of the same kind from the same place share one plan and stay together.
	FPlan& P = Plans.FindOrAdd(S.Info->Name.ToString() + FString::FromInt(S.Road));
	if (P.Left <= 0 || Now > P.Until)
	{
		P.Left = FMath::Max(GroupSize, 1); P.Until = Now + 6.0;
		P.bFree = Dice.FRand() < Share;
		// Half of them leave soon behind the landing, before the crowd there gets thick. Not on the first metres, where everybody has just landed.
		P.LeaveAt = FMath::Max(Map->Roads[S.Road].Length() * (Dice.FRand() < .5f ? Dice.FRandRange(0.08f, 0.16f) : Dice.FRandRange(0.08f, 0.5f)), 28.f);
		P.Gate = P.bFree ? PickGate(S.Road, P.LeaveAt, Dice) : INDEX_NONE;
	}
	--P.Left;
	S.bFree = P.bFree; S.Gate = P.Gate;
	S.LeaveAt = FMath::Max(P.LeaveAt + Dice.FRandRange(-4.f, 4.f), S.Along);
}

void ACrowd::Scatter(FSurfer& S, float Seconds)
{
	if (!IsFoe(S) || S.Info->bBoss || S.Info->bFlies) return;
	if (IsWalking(S) && Map->Roads.IsValidIndex(S.Road))
	{
		S.PushRest = 0.;
		Push(S, Dice.FRandRange(4.f, 24.f), Map->Roads[S.Road].Forward(S.Along).GetRotated(Dice.FRandRange(-70.f, 70.f)));
	}
	S.PushRest = FMath::Max(S.PushRest, Now + Seconds);
	S.StopRest = FMath::Max(S.StopRest, Now + Seconds);
	if (!Grid.IsLoaded() || !S.Info->bRoams || S.Info->bHuntsCar || !Map->Roads.IsValidIndex(S.Road)) return;
	S.LeaveAt = S.Along + Dice.FRandRange(0.f, 12.f);
	S.bFree = true; S.Gate = PickGate(S.Road, S.LeaveAt, Dice);
}

int32 ACrowd::PickGate(int32 Road, float LeaveAt, FRandomStream& Luck) const
{
	const FVector2f From = Map->Roads[Road].At(LeaveAt);
	const float Direct = Grid.Left(From);
	if (Direct < 0.f || !Grid.HasGates()) return INDEX_NONE;
	const auto Side = [this](const FVector2f& P) { const FVector2f D = P - Map->Tank; return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); };
	const float Mine = Side(From);
	// The car's side of the tank is likelier, so whoever comes over the open ground passes where the player is. Every side still gets somebody.
	const float ToCar = Round->Wave() >= FGameData::Get().Rule("CarDrawFromWave") ? GateToCar() : 0.f, Cars = Side(Round->CarHaunt());
	float Chance[FWalkGrid::Gates], Sum = 0.f;
	for (int32 g = 0; g < FWalkGrid::Gates; ++g)
	{
		const FVector2f At = Grid.GateAt(g);
		const float There = Grid.LeftTo(g, From), Rest = Grid.Left(At), Turn = FMath::Abs(FMath::FindDeltaAngleDegrees(Mine, Side(At)));
		// Nearer sides are likelier, and nobody walks a ridiculous way round.
		Chance[g] = There < 0.f || Rest < 0.f || Turn > Around || There + Rest > Direct * Detour + 40.f ? 0.f : 1.f - 0.6f * Turn / 180.f;
		if (ToCar > 0.f) Chance[g] *= 1.f + ToCar * FMath::Square(1.f - FMath::Abs(FMath::FindDeltaAngleDegrees(Cars, Side(At))) / 180.f);
		Sum += Chance[g];
	}
	if (Sum <= 0.f) return INDEX_NONE;
	float Pick = Luck.FRand() * Sum;
	for (int32 g = 0; g < FWalkGrid::Gates; ++g) if (Chance[g] > 0.f && (Pick -= Chance[g]) <= 0.f) return g;
	return INDEX_NONE;
}

const TArray<ACrowd::FTrail>& ACrowd::Trails(int32 ForWave)
{
	Grid.Update(); // the building view stops the clock, but the other thread may be done by now
	const auto& Schedule = Round->AllWaves();
	const bool bPreview = Schedule.IsValidIndex(ForWave - 1);
	const int32 Open = FMath::Clamp(bPreview ? Schedule[ForWave - 1].RoadsOpen : Round->RoadsOpen(), 1, Map->Roads.Num());
	const int32 Main = Open > 1 ? (bPreview ? Round->MainRoad(ForWave) : Round->MainRoad()) : INDEX_NONE;
	const auto& Walker = FGameData::Get().Enemy("Surfer");
	const float Share = ShareOf(Walker, INDEX_NONE - 1, ForWave);
	const float MainShare = Main == INDEX_NONE ? Share : ShareOf(Walker, Main, ForWave);
	const float Most = Main == INDEX_NONE ? 0.f : ARoundGame::MainRoadShare();
	uint32 Key = HashCombine(HashCombine(GetTypeHash(Open), GetTypeHash(Share)), HashCombine(GetTypeHash(Main), GetTypeHash(Most)));
	for (const float V : { Around, Detour, MainShare }) Key = HashCombine(Key, GetTypeHash(V));
	Key = HashCombine(Key, PointerHash(Grid.Version())) | 1u;
	if (Key == GuessedFor) return Guesses;
	GuessedFor = Key;
	Guesses.Reset();
	constexpr int32 People = 100;
	constexpr float Step = 300.f;
	FRandomStream Luck(Round->Seed() + Open); // the same guesses every time you look
	TArray<int32> Landed;
	Landed.Init(0, Open);
	for (int32 i = 0; i < People; ++i)
	{
		FTrail& T = Guesses.AddDefaulted_GetRef();
		const bool bMain = Main != INDEX_NONE && i < Most * People;
		T.Road = bMain ? Main : Main != INDEX_NONE ? (Main + 1 + i % (Open - 1)) % Open : i % Open;
		const FRoad& Lane = Map->Roads[T.Road];
		// Spread the walkers evenly within each landing, including people leaving the main road.
		const float Leave = bMain ? MainShare : Share;
		const int32 N = Landed[T.Road]++;
		T.bFree = FMath::RoundToInt((N + 1) * Leave) > FMath::RoundToInt(N * Leave);
		T.LeaveAt = T.bFree ? FMath::Max(Lane.Length() * (Luck.FRand() < .5f ? Luck.FRandRange(.08f, .16f) : Luck.FRandRange(.08f, .5f)), 28.f) : Lane.Length();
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

void ACrowd::RebuildTowers() const
{
	bTowersDirty = false;
	const TArray<TObjectPtr<ATowerActor>>& All = Round->AllTowers();
	BuiltForTowers = All.Num();
	TowerSnaps.Reset();
	TowerSnaps.Reserve(All.Num());
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const ATowerActor* T = All[i];
		if (!T || !T->Info) continue;
		const FVector Loc = T->GetActorLocation();
		const bool bLong = MergedTowers::IsMerged(*T);
		const bool bAway = T->Site && !bLong && FVector::Dist2D(Loc, T->Site->Where) > 100.;
		const FVector Fwd = T->GetActorForwardVector().GetSafeNormal2D();
		FTowerSnap Snap;
		Snap.Index = i;
		Snap.Middle = FVector2f(float(Loc.X), float(Loc.Y));
		Snap.Axis = FVector2f(float(Fwd.X), float(Fwd.Y));
		Snap.BaseRoom = bLong ? 700.f : T->Info->Name == "HermitCrab" ? 665.f : 560.f;
		Snap.bLong = bLong;
		Snap.bBlocks = !bAway && !T->bTowed;
		Snap.bTargetable = !bLong && !T->IsKnockedOut();
		TowerSnaps.Add(Snap);
	}
	TowerCells.Fill(TowerSnaps.Num(), [this](int32 i, FVector2f& At) { At = TowerSnaps[i].Middle; return true; });

	const int32 RoadCount = Map ? Map->Roads.Num() : 0;
	RoadTowers.SetNum(RoadCount);
	for (int32 r = 0; r < RoadCount; ++r)
	{
		const int32 Buckets = FMath::Max(FMath::FloorToInt(Map->Roads[r].Length() / 10.f) + 2, 1);
		TArray<TArray<FRoadTower>>& BySpot = RoadTowers[r];
		BySpot.SetNum(Buckets);
		for (TArray<FRoadTower>& B : BySpot) B.Reset();
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const ATowerActor* T = All[i];
			if (!T || T->IsKnockedOut()) continue;
			const FVector2f N = FShore::Beside(*T, r);
			if (N.X >= 20.f) continue;
			const int32 B0 = FMath::Clamp(FMath::FloorToInt((N.Y - 3.f) / 10.f), 0, Buckets - 1);
			const int32 B1 = FMath::Clamp(FMath::FloorToInt((N.Y + 3.f) / 10.f), 0, Buckets - 1);
			for (int32 b = B0; b <= B1; ++b) BySpot[b].Add({ i, N.Y });
		}
	}
}

int32 ACrowd::TowerBeside(int32 Road, float Along) const
{
	if (bTowersDirty || BuiltForTowers != Round->AllTowers().Num()) RebuildTowers();
	if (!RoadTowers.IsValidIndex(Road)) return INDEX_NONE;
	const TArray<TArray<FRoadTower>>& BySpot = RoadTowers[Road];
	if (BySpot.IsEmpty()) return INDEX_NONE;
	const int32 Bucket = FMath::Clamp(FMath::FloorToInt(Along / 10.f), 0, BySpot.Num() - 1);
	for (const FRoadTower& E : BySpot[Bucket])
	{
		if (FMath::Abs(E.Along - Along) >= 3.f) continue;
		const ATowerActor* T = Round->Tower(E.Index);
		if (T && !T->IsKnockedOut()) return E.Index;
	}
	return INDEX_NONE;
}

int32 ACrowd::TowerNear(const FSurfer& S) const
{
	if (bTowersDirty || BuiltForTowers != Round->AllTowers().Num()) RebuildTowers();
	if (TowerSnaps.IsEmpty()) return INDEX_NONE;
	const float Reach = S.Info->TowerAggro * AggroScale * 100.f;
	if (Reach <= 0.f) return INDEX_NONE;
	const FVector2f At = S.Flat();
	int32 Best = INDEX_NONE;
	float Least = Reach * Reach;
	const auto Consider = [&](int32 EntryIdx)
	{
		const FTowerSnap& E = TowerSnaps[EntryIdx];
		if (!E.bTargetable) return;
		const ATowerActor* T = Round->Tower(E.Index);
		if (!T || T->IsKnockedOut()) return;
		const float D = FVector2f::DistSquared(E.Middle, At);
		if (D < Least || (Best != INDEX_NONE && D == Least && E.Index < Best)) { Least = D; Best = E.Index; }
	};
	const int32 X0 = TowerCells.Of(At.X - Reach), X1 = TowerCells.Of(At.X + Reach), Y0 = TowerCells.Of(At.Y - Reach), Y1 = TowerCells.Of(At.Y + Reach);
	if ((int64)(X1 - X0 + 1) * (Y1 - Y0 + 1) <= TowerSnaps.Num())
	{
		for (int32 x = X0; x <= X1; ++x) for (int32 y = Y0; y <= Y1; ++y) TowerCells.In(x, y, Consider);
	}
	else for (int32 i = 0; i < TowerSnaps.Num(); ++i) Consider(i);
	return Best;
}

FVector2f ACrowd::AroundTowers(const FSurfer& S, const FVector2f& Way) const
{
	if (bTowersDirty || BuiltForTowers != Round->AllTowers().Num()) RebuildTowers();
	if (TowerSnaps.IsEmpty()) return Way;
	const FVector2f At = S.Flat();
	const float Wide = Kind(S).Wide;
	bool bAny = false;
	FVector2f Out = FVector2f::ZeroVector;
	float Deep = 0.f;
	constexpr float CheckRadius = 2600.f, CheckR2 = CheckRadius * CheckRadius;
	const auto Consider = [&](int32 EntryIdx)
	{
		const FTowerSnap& E = TowerSnaps[EntryIdx];
		if (!E.bBlocks || FVector2f::DistSquared(E.Middle, At) > CheckR2) return;
		const FVector2f D = At - E.Middle, From = D - E.Axis * (E.bLong ? FMath::Clamp(D | E.Axis, -900.f, 900.f) : 0.f);
		const float Need = E.BaseRoom + (Wide - 1.f) * 60.f + 160.f;
		if (const float In = Need - From.Size(); In > Deep && (From | Way) < 0.f) { Deep = In; bAny = true; Out = From.GetSafeNormal(); }
	};
	const int32 X0 = TowerCells.Of(At.X - CheckRadius), X1 = TowerCells.Of(At.X + CheckRadius), Y0 = TowerCells.Of(At.Y - CheckRadius), Y1 = TowerCells.Of(At.Y + CheckRadius);
	for (int32 x = X0; x <= X1; ++x) for (int32 y = Y0; y <= Y1; ++y) TowerCells.In(x, y, Consider);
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
	const bool bOnGrid = Grid.CanWalk(At);
	const auto Safe = [&](const FVector2f& D) { return !D.IsNearlyZero() && (!bOnGrid || (Grid.CanWalk(At + D * 50.f) && Grid.CanWalk(At + D * 100.f))); };
	FVector2f Way = Now < S.EscapeUntil ? Grid.Escape(S.Gate, At) : Grid.Way(S.Gate, At);
	if (!Safe(Way)) Way = Grid.Escape(S.Gate, At);
	if (!Safe(Way) && S.Gate >= 0) { S.Gate = INDEX_NONE; Way = Grid.Way(INDEX_NONE, At); }
	if (!Safe(Way)) Way = Grid.Escape(INDEX_NONE, At);
	// Off the grid, for example after a landing on a roof: towards the tank, and falling off does the rest.
	if (Way.IsNearlyZero()) return (Map->Tank - At).GetSafeNormal();
	if (Now >= S.EscapeUntil)
	{
		const FVector2f Trick = FMapTrick::WayFor(S, Way);
		if (Safe(Trick)) Way = Trick;
	}
	if (Now >= S.EscapeUntil && S.Left > 25.f)
	{
		const FVector2f Sway = Way.GetRotated(Weave * FMath::Sin(Now * 0.45 + S.Look * 40.f));
		if (Grid.CanWalk(At + Sway * 180.f)) Way = Sway;
	}
	if (bAroundTowers && Now >= S.EscapeUntil) Way = AroundTowers(S, Way);
	return Way;
}
