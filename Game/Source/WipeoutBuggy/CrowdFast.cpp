#include "CrowdFast.h"
#include "HeightOccluder.h"
#include "PhoneCpu.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhonePoseCache.h"
#include "PhoneUnseen.h"
#include "GameSettings.h"
#include "Async/ParallelFor.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Camera/PlayerCameraManager.h"
#include "Crowd.h"
#include "CrowdWorkers.h"
#include "DamFinale.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "MapTrick.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "SeeCar.h"
#include "SoftSpots.h"
#include "SpeedSwitches.h"
#include "ViewCull.h"
#include "WeaponClear.h"
#include "WeaponMapShow.h"

namespace CrowdSpacing
{
	using FItem = FCrowdFast::FSepItem;
	constexpr uint8 Active = 1, Flying = 2, Boss = 4, NeedsPush = 8, Dead = 16, GridChanged = 32;

	static FItem Read(const FSurfer& S, float HalfRoom)
	{
		uint8 Flags = 0;
		if (ACrowd::IsFoe(S)) Flags |= Active;
		if (S.Info->bFlies) Flags |= Flying;
		if (S.Info->bBoss) Flags |= Boss;
		if (S.bDead) Flags |= Dead;
		return { float(S.Pos.X), float(S.Pos.Y), HalfRoom, S.Id, Flags };
	}

	static void AddPush(const FItem& Me, const FItem& Other, float& SumX, float& SumY)
	{
		const float MeX = Me.X, MeY = Me.Y;
		const int32 MeId = Me.Id;
		const float DX = MeX - Other.X;
		const float DY = MeY - Other.Y;
		const float Room = Me.HalfRoom + Other.HalfRoom;
		const float D2 = DX * DX + DY * DY;
		if (D2 >= Room * Room) return;
		if (D2 < 1.f)
		{
			const float FX = float((int64(MeId) * 7919) % 13 - 6);
			const float FY = float((int64(MeId) * 104729) % 13 - 6);
			const float F2 = FX * FX + FY * FY;
			if (F2 > UE_SMALL_NUMBER)
			{
				const float Scale = (1.f - FMath::Sqrt(D2) / Room) * FMath::InvSqrt(F2);
				SumX += FX * Scale;
				SumY += FY * Scale;
			}
			return;
		}
		const float L = FMath::Sqrt(D2);
		const float Scale = (1.f - L / Room) / L;
		SumX += DX * Scale;
		SumY += DY * Scale;
	}

	// The grid always visits neighbours in the same order. Leave the sum unclamped until bosses join in.
	// Reading PackedPtr indexed by contiguous cell slot keeps every inner-loop scan sequential in L1 cache.
	static FVector2f SumNearbyPacked(const FItem& Me, const FItem* PackedPtr, float MaxHalfRoom, const FCrowdCells<300>& CellGrid)
	{
		const float QueryR = Me.HalfRoom + MaxHalfRoom;
		const float R2Pad = (QueryR + 1.f) * (QueryR + 1.f);
		const float MeX = Me.X, MeY = Me.Y;
		const int32 MeId = Me.Id;
		const uint8 MeFlyBit = Me.Flags & Flying;
		float SumX = 0.f, SumY = 0.f;
		const int32 X0 = FCrowdCells<300>::Of(MeX - QueryR);
		const int32 X1 = FCrowdCells<300>::Of(MeX + QueryR);
		const int32 Y0 = FCrowdCells<300>::Of(MeY - QueryR);
		const int32 Y1 = FCrowdCells<300>::Of(MeY + QueryR);
		constexpr float CellStep = FCrowdCells<300>::Step;
		for (int32 cx = X0; cx <= X1; ++cx)
		{
			const float EdgeX = FMath::Max(cx * CellStep - MeX, FMath::Max(MeX - (cx + 1) * CellStep, 0.f));
			const float Rem = R2Pad - EdgeX * EdgeX;
			if (Rem < 0.f) continue;
			for (int32 cy = Y0; cy <= Y1; ++cy)
			{
				const float EdgeY = FMath::Max(cy * CellStep - MeY, FMath::Max(MeY - (cy + 1) * CellStep, 0.f));
				if (EdgeY * EdgeY > Rem) continue;
				CellGrid.InSlots(cx, cy, [&](int32 Slot)
				{
					const FItem& Other = PackedPtr[Slot];
					if ((Other.Flags & (Active | Boss)) != Active || Other.Id == MeId || (Other.Flags & Flying) != MeFlyBit) return;
					AddPush(Me, Other, SumX, SumY);
				});
			}
		}

		return FVector2f(SumX, SumY);
	}

	static void PackCellItems(const FItem* ItemsPtr, int32 Count, const FCrowdCells<300>& CellGrid, TArray<FItem>& OutPacked)
	{
		const int32 NumSlots = CellGrid.NumEntries();
		OutPacked.SetNumUninitialized(NumSlots, EAllowShrinking::No);
		FItem* PackedPtr = OutPacked.GetData();
		for (int32 Slot = 0; Slot < NumSlots; ++Slot)
		{
			const int32 OtherIdx = CellGrid.EntryIndex(Slot);
			PackedPtr[Slot] = OtherIdx < Count ? ItemsPtr[OtherIdx] : FItem{ 0.f, 0.f, 0.f, -1, 0 };
		}
	}
}

void FCrowdFast::PrepareSpacing(ACrowd& Crowd, float Personal)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Snapshot);
	++StatJobs;
	FSpacing Copy;
	Copy.MaxHalfRoom = Personal * 0.5f;
	Copy.Items.Reserve(Crowd.Surfers.Num());
	for (const FSurfer& S : Crowd.Surfers)
	{
		const float HalfRoom = Personal * 0.5f * Crowd.Kind(S).Wide;
		Copy.Items.Add(CrowdSpacing::Read(S, HalfRoom));
		if (!S.bDead && !S.Info->bBoss) Copy.MaxHalfRoom = FMath::Max(Copy.MaxHalfRoom, HalfRoom);
	}
	Crowd.SpacingWork = UE::Tasks::Launch(TEXT("Prepare crowd spacing"), [Data = MoveTemp(Copy)]() mutable
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_PrepareSpacing);
		Data.Calculate();
		return MoveTemp(Data);
	});
}

void FCrowdFast::FSpacing::Calculate()
{
	const auto Take = [this](int32 i, FVector2f& At)
	{
		At = FVector2f(Items[i].X, Items[i].Y);
		return !(Items[i].Flags & CrowdSpacing::Dead);
	};
	Cells.Fill(Items.Num(), Take);
	WideCells.Fill(Items.Num(), Take);
	TArray<FSepItem> Packed;
	CrowdSpacing::PackCellItems(Items.GetData(), Items.Num(), Cells, Packed);
	const FSepItem* PackedPtr = Packed.GetData();
	Redo.SetNumZeroed(Items.Num());
	Sums.SetNumUninitialized(Items.Num());
	for (int32 i = 0; i < Items.Num(); ++i)
	{
		const FSepItem& Me = Items[i];
		if (Me.Flags & (CrowdSpacing::Dead | CrowdSpacing::Boss)) Redo[i] = 1;
		else Sums[i] = CrowdSpacing::SumNearbyPacked(Me, PackedPtr, MaxHalfRoom, Cells);
	}
}

bool FCrowdFast::FSpacing::TakeGrids(ACrowd& Crowd)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_CheckGrids);
	bUsedGrids = Items.Num() == Crowd.Surfers.Num();
	const int32 Common = FMath::Min(Items.Num(), Crowd.Surfers.Num());
	for (int32 i = 0; i < Common; ++i)
	{
		FSepItem& Was = Items[i];
		const FSurfer& S = Crowd.Surfers[i];
		if (S.bDead == bool(Was.Flags & CrowdSpacing::Dead) &&
			(S.bDead || (Was.X == float(S.Pos.X) && Was.Y == float(S.Pos.Y)))) continue;
		// Special enemies can move again between the grid fill and the separation snapshot.
		Was.Flags |= CrowdSpacing::GridChanged;
		bUsedGrids = false;
	}
	for (int32 i = Common; i < Items.Num(); ++i) Items[i].Flags |= CrowdSpacing::GridChanged;
	if (bUsedGrids)
	{
		Swap(Cells, Crowd.Cells);
		Swap(WideCells, Crowd.WideCells);
	}
	return bUsedGrids;
}

bool FCrowdFast::FSpacing::CheckNeighbours(const ACrowd& Crowd, const TArray<FSepItem>& Live)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_CheckNeighbours);
	using namespace CrowdSpacing;
	// An unchanged ordinary surfer can only lose or gain a push within the sum of the two radii.
	// Look in the original grid at BOTH locations, so a teleport also wakes the neighbours left behind.
	const auto& Original = bUsedGrids ? Crowd.Cells : Cells;
	// Bound the repair work even if a whole packed group got pushed at once.
	int32 VisitsLeft = Items.Num();
	const auto Invalidate = [&](const FSepItem& Changed)
	{
		if ((Changed.Flags & (Active | Boss)) != Active) return;
		const float R = Changed.HalfRoom + MaxHalfRoom + 1.f;
		const int32 X1 = Original.Of(Changed.X + R), Y1 = Original.Of(Changed.Y + R);
		for (int32 x = Original.Of(Changed.X - R); x <= X1; ++x)
			for (int32 y = Original.Of(Changed.Y - R); y <= Y1; ++y)
				Original.In(x, y, [this, &VisitsLeft](int32 Other) { Redo[Other] = 1; --VisitsLeft; });
	};
	for (int32 i = 0; i < FMath::Max(Items.Num(), Live.Num()); ++i)
	{
		if (VisitsLeft <= 0) return false;
		if (!Items.IsValidIndex(i)) { Invalidate(Live[i]); continue; }
		const FSepItem& Was = Items[i];
		if (!Live.IsValidIndex(i)) { Invalidate(Was); continue; }
		const FSepItem& Now = Live[i];
		if (Was.Id == Now.Id && Was.X == Now.X && Was.Y == Now.Y && Was.HalfRoom == Now.HalfRoom
			&& Was.Flags == (Now.Flags & ~NeedsPush)) continue;
		Redo[i] = 1;
		Invalidate(Was);
		Invalidate(Now);
	}
	return true;
}

void FCrowdFast::StepCrowd(ACrowd& Crowd, float Dt, float Personal, float TankRing, bool bHasCar, const FVector& CarAt, bool bHasChains, bool bHasNorbert, TArray<FSepItem>& Scratch, TArray<FVector2f>& OutAway, TArray<uint8>& OutSerial, FSpacing* Prepared)
{
	const int32 Count = Crowd.Surfers.Num();
	Scratch.SetNumUninitialized(Count, EAllowShrinking::No);
	OutAway.SetNumUninitialized(Count, EAllowShrinking::No);
	OutSerial.SetNumUninitialized(Count, EAllowShrinking::No);
	if (Count == 0) return;

	const float HalfPersonal = Personal * 0.5f;
	const double CrowdNow = Crowd.Now;
	FSurfer* SurferPtr = Crowd.Surfers.GetData();
	const ACrowd::FKind* KindPtr = Crowd.Kinds.GetData();

	for (int32 Idx = 0; Idx < Count; ++Idx)
	{
		const FSurfer& S = SurferPtr[Idx];
		FSepItem& Item = Scratch[Idx];
		Item = CrowdSpacing::Read(S, HalfPersonal * KindPtr[S.Kind].Wide);
		if (!S.bDead
			&& S.Mood != ESurferMood::Fly && S.Mood != ESurferMood::Cheer && S.Mood != ESurferMood::Held
			&& S.Mood != ESurferMood::Ride && S.Mood != ESurferMood::Slide && S.Mood != ESurferMood::GetUp
			&& CrowdNow >= S.StopUntil && !(S.Info->bBoss && CrowdNow < S.StaggerUntil))
		{
			Item.Flags |= CrowdSpacing::NeedsPush;
		}
	}

	const float MaxHalfRoom = HalfPersonal * Crowd.Widest;
	if (Prepared && (Prepared->MaxHalfRoom != MaxHalfRoom || !Prepared->CheckNeighbours(Crowd, Scratch))) Prepared = nullptr;
	const FCrowdCells<300>& CellGrid = Crowd.Cells;
	const TArray<int32>& BossList = Crowd.Bosses;
	const FSepItem* ItemsPtr = Scratch.GetData();
	static thread_local TArray<FSepItem> PackedScratch;
	CrowdSpacing::PackCellItems(ItemsPtr, Count, CellGrid, PackedScratch);
	const FSepItem* PackedPtr = PackedScratch.GetData();
	FVector2f* AwayPtr = OutAway.GetData();
	uint8* SerialPtr = OutSerial.GetData();

	const FRoadMap* MapPtr = Crowd.Map;
	const FVector2f TankPos = MapPtr ? MapPtr->Tank : FVector2f::ZeroVector;
	const float TankStopSq = (TankRing + 260.f) * (TankRing + 260.f);
	const FRoad* RoadPtr = MapPtr ? MapPtr->Roads.GetData() : nullptr;
	const int32 RoadCount = MapPtr ? MapPtr->Roads.Num() : 0;
	const TArray<float>* RoomsPtr = Crowd.Rooms.GetData();
	const FWalkGrid& GridRef = Crowd.Grid;
	const FGroundHeights& HeightsRef = Crowd.Heights;
	const FTowerSnap* TowerSnapPtr = Crowd.TowerSnaps.GetData();
	const int32 TowerSnapCount = Crowd.TowerSnaps.Num();
	const FCrowdCells<2400, 128>& TowerCellRef = Crowd.TowerCells;
	const TArray<TArray<FRoadTower>>* RoadTowerPtr = Crowd.RoadTowers.GetData();
	const int32 RoadTowerCount = Crowd.RoadTowers.Num();
	const float SpeedScaleVal = ACrowd::SpeedScale;
	const float WeaveVal = ACrowd::Weave;
	const bool bAroundVal = ACrowd::bAroundTowers;
	const float AggroScaleVal = ACrowd::AggroScale;
	const bool bAllHitCarVal = ACrowd::bAllHitCar;
	const float SwimZVal = AMovingWater::SwimZ;
	const bool bGridHasGates = GridRef.HasGates();
	float GateRest[FWalkGrid::Gates] = {};
	if (bGridHasGates)
	{
		for (int32 g = 0; g < FWalkGrid::Gates; ++g) GateRest[g] = FMath::Max(GridRef.Left(GridRef.GateAt(g)), 0.f);
	}
	const bool bHasMapTrick = FMapTrick::Get() != nullptr;
	const bool bHasSpecial = Crowd.Special.HasJobs();
	const FFightBeat* BeatPtr = Crowd.Round ? &Crowd.Round->Beat : nullptr;
	static const FName ChainSurferName("ChainSurfer");

	Crowd.Workers.Run(TEXT("WB_Crowd_StepWorkers"), Count, FCrowdWorkers::Step, [&](int32 Idx)
	{
		const FSepItem& Me = ItemsPtr[Idx];
		FVector2f AwayVec = FVector2f::ZeroVector;
		if (Me.Flags & CrowdSpacing::NeedsPush)
		{
			FVector2f Sum = Prepared && Prepared->Redo.IsValidIndex(Idx) && !Prepared->Redo[Idx]
				? Prepared->Sums[Idx] : CrowdSpacing::SumNearbyPacked(Me, PackedPtr, MaxHalfRoom, CellGrid);
			for (const int32 BossIdx : BossList)
			{
				if (BossIdx < 0 || BossIdx >= Count) continue;
				const FSepItem& Boss = ItemsPtr[BossIdx];
				if (!(Boss.Flags & CrowdSpacing::Active) || Boss.Id == Me.Id || ((Boss.Flags ^ Me.Flags) & CrowdSpacing::Flying)) continue;
				CrowdSpacing::AddPush(Me, Boss, Sum.X, Sum.Y);
			}
			AwayVec = Sum.GetClampedToMaxSize(1.6f) * 210.f;
		}
		AwayPtr[Idx] = AwayVec;
		SerialPtr[Idx] = 1;
		if (bHasMapTrick) return;

		// Step 2: lock-free fast path for ordinary walking/roaming surfers (falls back to serial on any transition or cache miss).
		FSurfer& S = SurferPtr[Idx];
		if (!MapPtr || S.bDead || (S.Mood != ESurferMood::Roam && S.Mood != ESurferMood::Walk)) return;
		if ((S.Burn > 0.f && CrowdNow - Dt < S.BurnUntil) || CrowdNow < S.StopUntil) return;
		if (S.Info->bBoss || S.Info->bFlies || S.Info->bHuntsCar) return;
		if (bHasSpecial && Crowd.Special.HasJob(S.Id)) return;
		if (bHasChains && S.Info->Name == ChainSurferName) return;
		if (bHasNorbert || CrowdNow < S.DizzyUntil || S.BackLeft > 0.f || CrowdNow < S.WrongUntil || S.Lure != 0) return;
		if (bHasCar && S.Info->CarDamage > 0.f)
		{
			if (CrowdNow < S.AngryUntil) return;
			if (bAllHitCarVal && (S.bSwinging || (FMath::Abs((float)(CarAt.X - S.Pos.X)) < 1500.f && FMath::Abs((float)(CarAt.Y - S.Pos.Y)) < 1500.f))) return;
		}

		const FVector2f At((float)S.Pos.X, (float)S.Pos.Y);
		const ACrowd::FKind& KindRef = KindPtr[S.Kind];
		const float Pace = S.Info->Speed * 100.f * SpeedScaleVal * S.WalkShare(CrowdNow);
		const float Stride = KindRef.Stride > 0.f ? KindRef.Stride * 100.f : S.Kind ? S.Info->Speed * 100.f : 400.f;
		const float WalkRateVal = FMath::Clamp(Pace / Stride, 0.25f, 1.6f);

		const auto ApplyPlay = [&S, &KindRef, CrowdNow, WalkRateVal]()
		{
			ESurferClip WantClip = ESurferClip::Run;
			float WantRate = WalkRateVal;
			if (CrowdNow < S.GroggyUntil && KindRef.Clips[(int32)ESurferClip::WhichWay].bReal) { WantClip = ESurferClip::WhichWay; WantRate = 1.f; }
			else if (CrowdNow < S.HotUntil && KindRef.Clips[(int32)ESurferClip::HotFeet].bReal) { WantClip = ESurferClip::HotFeet; WantRate = 1.f; }
			S.ClipRate = WantRate;
			if (S.Clip != WantClip)
			{
				S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f;
				S.Clip = WantClip;
				S.ClipTime = KindRef.Clips[(int32)WantClip].bLoop ? S.Look * 1.7f : 0.f;
			}
		};

		if (S.Mood == ESurferMood::Roam)
		{
			if (S.Info->TowerAggro > 0.f && TowerSnapCount > 0)
			{
				const float Reach = S.Info->TowerAggro * AggroScaleVal * 100.f;
				if (Reach > 0.f)
				{
					const float ReachSq = Reach * Reach;
					bool bFoundTower = false;
					const auto TestTower = [&](int32 SnapIdx)
					{
						const FTowerSnap& Snap = TowerSnapPtr[SnapIdx];
						if (Snap.bTargetable && FVector2f::DistSquared(Snap.Middle, At) < ReachSq) bFoundTower = true;
					};
					const int32 TX0 = TowerCellRef.Of(At.X - Reach), TX1 = TowerCellRef.Of(At.X + Reach);
					const int32 TY0 = TowerCellRef.Of(At.Y - Reach), TY1 = TowerCellRef.Of(At.Y + Reach);
					if ((int64)(TX1 - TX0 + 1) * (TY1 - TY0 + 1) <= TowerSnapCount)
					{
						for (int32 tx = TX0; tx <= TX1 && !bFoundTower; ++tx)
							for (int32 ty = TY0; ty <= TY1 && !bFoundTower; ++ty)
								TowerCellRef.InUntil(tx, ty, [&](int32 SnapIdx) { TestTower(SnapIdx); return bFoundTower; });
					}
					else
					{
						for (int32 ti = 0; ti < TowerSnapCount && !bFoundTower; ++ti) TestTower(ti);
					}
					if (bFoundTower) return;
				}
			}
			if (FVector2f::DistSquared(At, TankPos) < TankStopSq) return;

			int32 NewGate = S.Gate;
			if (NewGate >= 0)
			{
				const float ToGate = GridRef.LeftTo(NewGate, At);
				if (ToGate >= 0.f && ToGate < FWalkGrid::GateNear) NewGate = INDEX_NONE;
			}
			float NewStuckTime = S.StuckTime + Dt;
			FVector2f NewStuckAt = S.StuckAt;
			double NewEscapeUntil = S.EscapeUntil;
			if (NewStuckTime > 3.f)
			{
				const float NeedMove = S.Info->Speed * 100.f * 0.25f * NewStuckTime;
				const bool bStuck = FVector2f::DistSquared(At, NewStuckAt) < NeedMove * NeedMove && !S.IsSlowed(CrowdNow) && CrowdNow >= S.StopUntil;
				NewEscapeUntil = bStuck ? CrowdNow + 1.2 : 0.0;
				NewStuckAt = At;
				NewStuckTime = 0.f;
			}
			const bool bOnGrid = GridRef.CanWalk(At);
			const auto Safe = [&](const FVector2f& D) { return !D.IsNearlyZero() && (!bOnGrid || (GridRef.CanWalk(At + D * 50.f) && GridRef.CanWalk(At + D * 100.f))); };
			FVector2f Way = CrowdNow < NewEscapeUntil ? GridRef.Escape(NewGate, At) : GridRef.Way(NewGate, At);
			if (!Safe(Way)) Way = GridRef.Escape(NewGate, At);
			if (!Safe(Way) && NewGate >= 0) { NewGate = INDEX_NONE; Way = GridRef.Way(INDEX_NONE, At); }
			if (!Safe(Way)) Way = GridRef.Escape(INDEX_NONE, At);
			if (Way.IsNearlyZero())
			{
				Way = (TankPos - At).GetSafeNormal();
			}
			else
			{
				if (CrowdNow >= NewEscapeUntil && S.Left > 25.f)
				{
					const FVector2f Sway = Way.GetRotated(WeaveVal * FMath::Sin(CrowdNow * 0.45 + S.Look * 40.f));
					if (GridRef.CanWalk(At + Sway * 180.f)) Way = Sway;
				}
				if (bAroundVal && CrowdNow >= NewEscapeUntil && TowerSnapCount > 0)
				{
					const float WideVal = KindRef.Wide;
					bool bAnyTower = false;
					FVector2f PushOut = FVector2f::ZeroVector;
					float Deepest = 0.f;
					constexpr float CheckRad = 2600.f, CheckRadSq = CheckRad * CheckRad;
					const auto CheckAvoid = [&](int32 SnapIdx)
					{
						const FTowerSnap& Snap = TowerSnapPtr[SnapIdx];
						if (!Snap.bBlocks || FVector2f::DistSquared(Snap.Middle, At) > CheckRadSq) return;
						const FVector2f Rel = At - Snap.Middle;
						const FVector2f FromT = Rel - Snap.Axis * (Snap.bLong ? FMath::Clamp(Rel | Snap.Axis, -900.f, 900.f) : 0.f);
						const float NeedRoom = Snap.BaseRoom + (WideVal - 1.f) * 60.f + 160.f;
						const float FromSq = FromT.SizeSquared();
						if (FromSq >= NeedRoom * NeedRoom || (FromT | Way) >= 0.f) return;
						const float FromLen = FMath::Sqrt(FromSq);
						const float Pen = NeedRoom - FromLen;
						if (Pen > Deepest)
						{
							Deepest = Pen;
							bAnyTower = true;
							PushOut = FromLen > UE_SMALL_NUMBER ? FromT / FromLen : FVector2f::ZeroVector;
						}
					};
					const int32 AX0 = TowerCellRef.Of(At.X - CheckRad), AX1 = TowerCellRef.Of(At.X + CheckRad);
					const int32 AY0 = TowerCellRef.Of(At.Y - CheckRad), AY1 = TowerCellRef.Of(At.Y + CheckRad);
					for (int32 ax = AX0; ax <= AX1; ++ax)
						for (int32 ay = AY0; ay <= AY1; ++ay)
							TowerCellRef.In(ax, ay, CheckAvoid);
					if (bAnyTower)
					{
						const FVector2f SideVec = (Way | FVector2f(-PushOut.Y, PushOut.X)) >= (S.Look - .5f) * .1f ? FVector2f(-PushOut.Y, PushOut.X) : FVector2f(PushOut.Y, -PushOut.X);
						const float TurnAlpha = FMath::Clamp(Deepest / 160.f, 0.f, 1.f);
						for (const float SideSign : { 1.f, -1.f })
						{
							const FVector2f Cand = FMath::Lerp(Way, SideVec * SideSign + PushOut * (Deepest > 200.f ? .5f : 0.f), TurnAlpha).GetSafeNormal();
							if (!Cand.IsNearlyZero() && GridRef.CanWalk(At + Cand * 180.f)) { Way = Cand; break; }
						}
					}
				}
			}

			FVector2f MoveVec = Way * Pace + AwayVec;
			if (!GridRef.CanWalk(At + MoveVec.GetSafeNormal() * 70.f)) MoveVec = Way * Pace;
			const double NewX = S.Pos.X + (double)(MoveVec.X * Dt);
			const double NewY = S.Pos.Y + (double)(MoveVec.Y * Dt);
			const float GX = (float)NewX / 100.f, GY = (float)NewY / 100.f;
			const int32 GI = FMath::FloorToInt(GX), GJ = FMath::FloorToInt(GY);
			float H00, H10, H01, H11;
			if (!HeightsRef.FindQuad(GI, GJ, H00, H10, H01, H11)) { SerialPtr[Idx] = 2; return; }
			const float FloorZ = FMath::Max(FMath::BiLerp(H00, H10, H01, H11, GX - GI, GY - GJ), SwimZVal);
			if (S.Pos.Z - FloorZ > 130.f) return;

			S.Was = S.Pos; S.WasYaw = S.Yaw;
			if (BeatPtr) BeatPtr->Moves(S, Dt);
			S.MoodTime += Dt;
			S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
			S.Gate = NewGate; S.StuckTime = NewStuckTime; S.StuckAt = NewStuckAt; S.EscapeUntil = NewEscapeUntil;
			if (!Way.IsNearlyZero())
			{
				const float WantYaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
				S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, WantYaw) * FMath::Min(6.f * Dt, 1.f);
			}
			ApplyPlay();
			S.Pos.X = NewX; S.Pos.Y = NewY;
			S.Pos.Z = FMath::FInterpTo(S.Pos.Z, (double)FloorZ + (double)S.Lift, (double)Dt, 16.0);

			const FVector2f NewFlat((float)NewX, (float)NewY);
			const float OnGrid = NewGate >= 0 ? GridRef.LeftTo(NewGate, NewFlat) : GridRef.Left(NewFlat);
			if (OnGrid >= 0.f) S.Left = OnGrid + (NewGate >= 0 && bGridHasGates ? GateRest[NewGate] : 0.f);
			else S.Left = FMath::Max(S.Left, FVector2f::Distance(NewFlat, TankPos) / 100.f);
			SerialPtr[Idx] = 0;
			return;
		}

		// S.Mood == ESurferMood::Walk
		if (S.Road < 0 || S.Road >= RoadCount) return;
		if (S.Info->TowerAttackChance > 0.f && S.Road < RoadTowerCount)
		{
			const TArray<TArray<FRoadTower>>& BySpot = RoadTowerPtr[S.Road];
			if (!BySpot.IsEmpty())
			{
				const int32 BucketIdx = FMath::Clamp(FMath::FloorToInt(S.Along / 10.f), 0, BySpot.Num() - 1);
				for (const FRoadTower& RT : BySpot[BucketIdx])
				{
					if (FMath::Abs(RT.Along - S.Along) < 3.f)
					{
						if (RT.Index != S.CheckedTower) return;
						break;
					}
				}
			}
		}
		if (S.bFree && S.Along >= S.LeaveAt) return;
		const FRoad& RoadRef = RoadPtr[S.Road];
		const FVector2f Fwd = RoadRef.Forward(S.Along);
		const FVector2f SideDir(-Fwd.Y, Fwd.X);
		const float NewAlong = S.Along + (Pace + FVector2f::DotProduct(AwayVec, Fwd) * 0.6f) * Dt / 100.f;
		const TArray<float>& RoomArr = RoomsPtr[S.Road];
		const float RoomVal = RoomArr[FMath::Clamp(FMath::RoundToInt(NewAlong), 0, RoomArr.Num() - 1)];
		const float NewOff = FMath::Clamp(S.Off + (FVector2f::DotProduct(AwayVec, SideDir) + (S.WantOff - S.Off) * 0.25f) * Dt, -RoomVal, RoomVal);
		if (NewAlong >= RoadRef.Length() - 3.f || FVector2f::DistSquared(At, TankPos) < TankStopSq) return;

		const FVector2f Spot = RoadRef.At(NewAlong, NewOff);
		const FVector2f Delta = Spot - At;
		const FVector2f Vel2D = Delta / FMath::Max(Dt, 0.001f) * FMath::Min(12.f * Dt, 1.f);
		const double NewX = S.Pos.X + (double)(Vel2D.X * Dt);
		const double NewY = S.Pos.Y + (double)(Vel2D.Y * Dt);
		const float GX = (float)NewX / 100.f, GY = (float)NewY / 100.f;
		const int32 GI = FMath::FloorToInt(GX), GJ = FMath::FloorToInt(GY);
		float H00, H10, H01, H11;
		if (!HeightsRef.FindQuad(GI, GJ, H00, H10, H01, H11)) { SerialPtr[Idx] = 2; return; }
		const float FloorZ = FMath::Max(FMath::BiLerp(H00, H10, H01, H11, GX - GI, GY - GJ), SwimZVal);

		S.Was = S.Pos; S.WasYaw = S.Yaw;
		if (BeatPtr) BeatPtr->Moves(S, Dt);
		S.MoodTime += Dt;
		S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
		S.Along = NewAlong; S.Off = NewOff;
		S.Pos.X = NewX; S.Pos.Y = NewY;
		S.Pos.Z = FMath::FInterpTo(S.Pos.Z, (double)FloorZ + (double)S.Lift, (double)Dt, 16.0);
		const FVector2f FaceDir = Fwd + Delta * 0.002f;
		if (!FaceDir.IsNearlyZero())
		{
			const float WantYaw = FMath::RadiansToDegrees(FMath::Atan2(FaceDir.Y, FaceDir.X));
			S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, WantYaw) * FMath::Min(7.f * Dt, 1.f);
		}
		ApplyPlay();

		const FVector2f NewFlat((float)NewX, (float)NewY);
		const float OnGrid = GridRef.Left(NewFlat);
		S.Left = OnGrid >= 0.f ? OnGrid : RoadRef.Length() - NewAlong;
		SerialPtr[Idx] = 0;
	});

	if (Prepared) ++StatPreparedSteps;
	if (!bCounts) return;
	uint64 SerialInStep = 0;
	uint64 HeightMissInStep = 0;
	for (int32 i = 0; i < Count; ++i)
	{
		if (Prepared && Prepared->Redo.IsValidIndex(i) && !Prepared->Redo[i] && (ItemsPtr[i].Flags & CrowdSpacing::NeedsPush)) ++StatReusedPushes;
		if (SerialPtr[i])
		{
			++SerialInStep;
			if (SerialPtr[i] == 2) ++HeightMissInStep;
		}
	}
	++StatStepCount;
	StatSurferSteps += uint64(Count);
	StatSerialSteps += SerialInStep;
	StatHeightMisses += HeightMissInStep;
}

void FCrowdFast::DrawCrowd(ACrowd& Crowd, float Dt, TArray<FDrawPrep>& Scratch)
{
	if (Crowd.Kinds.IsEmpty() || Crowd.Kinds[0].Looks.IsEmpty()) return;
	if (FPhoneUnseen::IsWorldCovered(Crowd.GetWorld())) return;

	const FViewCull& CamCull = FViewCull::Current(Crowd.GetWorld());
	FVector Eye = FVector::ZeroVector;
	FVector EyeFwd = FVector::ForwardVector;
	bool bHaveCam = false;
	if (FViewCull::bCutSafe && CamCull.bHasCamera)
	{
		Eye = CamCull.Eye;
		EyeFwd = CamCull.Forward;
		bHaveCam = true;
	}
	else if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(&Crowd, 0))
	{
		Eye = Cam->GetCameraLocation();
		EyeFwd = Cam->GetCameraRotation().Vector();
		bHaveCam = true;
	}
	const bool bNoAnim = FSpeedLab::bNoSurferAnim;
	const bool bStill = Crowd.GetWorld()->IsPaused() || bNoAnim;
	const bool bCullBehind = FSpeedLab::bCullBehindCam;
	const bool bCullFar = FSpeedLab::bCullFarAway;
	const double FarCutoffSq = double(FSpeedLab::FarCutoffCm) * double(FSpeedLab::FarCutoffCm);
	const double NearScale = (double)FMath::Max(FSpeedSwitches::CrowdNear, 0.1f);
	const bool bDoCrowdCull = FViewCull::bCrowdCull && CamCull.bValid;
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip();
	const bool bPhoneOcc = bHaveCam && FPhoneUnseen::HeightOcclude() && CamCull.bValid && !CamCull.bCameraCut;
	if (bPhoneOcc) FHeightOccluder::BeginCrowdFrame(Crowd.GetWorld(), Crowd, Eye, EyeFwd, CamCull.bCameraCut);
	const bool bPhoneRate = bHaveCam && FPhoneUnseen::DistantRate() && CamCull.bValid && !CamCull.bCameraCut && !bStill && !bNoAnim;
	const uint32 PoseWorldHash = FPhonePoseCache::HashWorld(Crowd.GetWorld());
	const uint64 PoseFrameNow = FPhonePace::IsPacing() ? FPhonePace::FullFrameCount() : GFrameCounter;
	const double PoseTanV = CamCull.TanV;

	FMapTrick* MapTrick = FMapTrick::Get();
	const bool bHasMapTrick = MapTrick != nullptr;
	const bool bPhoneInst = FPhoneCpu::Instances();
	const bool bHoldFar = bPhoneInst && !CamCull.bCameraCut && !bStill && !bHasMapTrick && !FSpeedLab::bStandInCrowdCards;
	Crowd.BeginCrowdDrawPools(bHoldFar);
	const bool bNoBoss = FSpeedLab::bNoBosses;
	const bool bNoGear = FSpeedLab::bNoCrowdGear;
	const bool bBlobShadows = FSpeedLab::bStandInCrowdBlobs && Crowd.StandInBlobs.Mesh != nullptr;
	const bool bFarCards = FSpeedLab::bStandInCrowdCards && Crowd.StandInCards.Mesh != nullptr;

	const int32 Count = Crowd.Surfers.Num();
	Scratch.SetNumUninitialized(Count, EAllowShrinking::No);

	const bool bHasSpecial = Crowd.Special.HasJobs();
	const bool bHasChains = Crowd.Newer.Chains.HasMembers();
	const bool bHasBoings = Crowd.Newer.Dress.HasBoings();
	const bool bHasFresh = Crowd.Fresh.HasMinds();
	const double FloodZ = ADamFinale::FloodZ;
	const double GooseZ = (double)AMovingWater::GooseZ;
	const double SwimZ = (double)AMovingWater::SwimZ;
	const double CrowdNow = Crowd.Now;
	// How icy the frozen and the cold ones look. Asked once, not for everybody.
	const bool bNoHitFlash = FGameSettings::Live.bCalm;
	const float IceFrozen = FClearFight::Frozen(), IceCold = FClearFight::Chilled();
	static const FQuat ArtQ(FRotator(0, -90, 0));
	static const FQuat ArtInv = ArtQ.Inverse();

	const auto FastFrame = [](const ACrowd::FClip& ClipInfo, float Time) -> float
	{
		const float Last = FMath::Max(ClipInfo.Count - 1.f, 0.f);
		const float Scaled = Time * ClipInfo.Fps;
		if (!ClipInfo.bLoop) return ClipInfo.Start + FMath::Min(Scaled, Last);
		const float Span = FMath::Max(Last, 1.f);
		const float Mod = Scaled >= 0.f ? Scaled - FMath::FloorToFloat(Scaled / Span) * Span : FMath::Fmod(Scaled, Span);
		return ClipInfo.Start + Mod;
	};

	FSurfer* SurferPtr = Crowd.Surfers.GetData();
	const ACrowd::FKind* KindPtr = Crowd.Kinds.GetData();
	FDrawPrep* PrepPtr = Scratch.GetData();
	const FSeeCar::FView CarView = FSeeCar::Look(Crowd.GetWorld());
	int32 InTheWay = 0;

	Crowd.Workers.Run(TEXT("WB_Crowd_DrawWorkers"), Count, bStill ? INDEX_NONE : FCrowdWorkers::Draw, [&](int32 Idx)
	{
		FSurfer& S = SurferPtr[Idx];
		FDrawPrep& P = PrepPtr[Idx];
		if (CrowdNow < S.FlatUntil || (S.bUnder && S.Boss.Act == EBossAct::Under) || (bNoBoss && S.Info->bBoss))
		{
			const bool bFarHeld = bHoldFar && !S.Info->bBoss && ((GFrameCounter + uint64((S.Kind % 250) + 1)) % 3 != 0);
			if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
			P.bSkip = true;
			P.bFront = false;
			P.bHeldBlob = false;
			return;
		}
		P.bSkip = false;
		P.bHeldBlob = false;
		const ACrowd::FKind& K = KindPtr[S.Kind];
		const bool bStiff = CrowdNow < S.FrozenUntil && !(S.StopClip >= ESurferClip::Lick && S.StopClip <= ESurferClip::LickFree && K.Clips[(int32)S.StopClip].bReal);
		if (!bStill)
		{
			S.ClipTime += Dt * (bStiff && !ACrowd::InIcePop(S) ? 0.f : S.ClipRate);
		}
		const bool bNeedsSpecialPos = bHasSpecial && Crowd.Special.HasJob(S.Id);
		const bool bFarHeld = bHoldFar && !S.Info->bBoss && ((GFrameCounter + uint64((S.Kind % 250) + 1)) % 3 != 0);
		const bool bCanHold = bFarHeld && !bNeedsSpecialPos && !bHasMapTrick && !bFarCards
			&& !ACrowd::InIcePop(S) && !S.Wears && !(S.Kit & 2) && CrowdNow >= S.ShrunkUntil && S.Clip != ESurferClip::Stuffed;
		if (bCanHold && S.DrawLod >= 2)
		{
			// Instance already sits untouched in its held 20 Hz far pool: skip transform & custom-data work on held frames.
			P.bSkip = true;
			P.bFront = true;
			P.bHeldBlob = bBlobShadows && S.HeldBlobAlpha > 0.f && S.DrawLod >= USoftSpots::CrowdFrom;
			return;
		}
		const ACrowd::FClip& C = K.Clips[(int32)S.Clip];
		FVector At = S.Pos;
		if (!S.Info->bBoss)
		{
			At.Z = FMath::Max(At.Z, FloodZ);
			At.Z = FMath::Max(At.Z, S.Info->bHuntsCar ? GooseZ : SwimZ);
		}
		At.Z += FCrowdHop::Lift(S, CrowdNow);

		P.bSpecialJob = bNeedsSpecialPos;
		const int32 ModelIdx = FMath::Min(S.Model, K.Looks.Num() - 1);
		const FInstancePool* Pools = K.Looks[ModelIdx].Pools;
		if (bDoCrowdCull && !S.Info->bBoss && !bNeedsSpecialPos && !bHasMapTrick)
		{
			const FVector VisCenter(At.X, At.Y, At.Z + 90.f * S.Size);
			const float SurferCullRad = FMath::Max(180.f, K.Wide * 150.f) * S.Size;
			const double ShadowLim = 6000.0 * double(FMath::Clamp(K.Wide, 0.7f, 1.8f)) * NearScale;
			const bool bSurferShadow = !Pools[3].Mesh || FVector::DistSquared(Eye, VisCenter) < ShadowLim * ShadowLim;
			const float SurferCullH = bSurferShadow ? FMath::Max(240.f, K.Wide * 190.f) * S.Size : 0.f;
			if (!CamCull.InViewOrShadow(VisCenter, SurferCullRad, SurferCullH))
			{
				if (bPhoneOff)
				{
					S.ClipBlend = 1.f;
					S.WasFrame = -1.f;
				}
				else
				{
					if (!bStill)
					{
						S.LastClipTime += Dt;
						S.ClipBlend = FMath::Min(S.ClipBlend + Dt * 7.f, 1.f);
					}
					if (!bPhoneInst) S.WasFrame = bNoAnim ? 0.f : FastFrame(C, S.ClipTime);
				}
				if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
				P.bSkip = true;
				P.bFront = false;
				return;
			}
		}
		if (bPhoneOcc && !S.bDead && !S.Info->bBoss && !bNeedsSpecialPos && !S.Info->bFlies && !bHasMapTrick
			&& FHeightOccluder::IsSurferHidden(Crowd.GetWorld(), S.Id, CrowdNow))
		{
			S.ClipBlend = 1.f;
			S.WasFrame = -1.f;
			if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
			P.bSkip = true;
			P.bFront = false;
			return;
		}
		if (!bStill)
		{
			S.LastClipTime += Dt;
			S.ClipBlend = FMath::Min(S.ClipBlend + Dt * 7.f, 1.f);
		}

		const double DistSq = FVector::DistSquared(Eye, S.Pos);
		if (bPhoneRate && !S.bDead && !S.Info->bBoss && !bNeedsSpecialPos && !bHasMapTrick)
		{
			const int32 Stride = FPhonePoseCache::SurferStride(DistSq, S.Size, PoseTanV);
			if (const FPhonePoseCache::FEntry* Cached = FPhonePoseCache::TryReuse(S.Id, PoseWorldHash, PoseFrameNow, Stride))
			{
				const FVector ScaleVec(S.Size * FPhoneLook::Surfers);
				P.Tf = FTransform(Cached->FinalRot, At, ScaleVec);
				P.Was = FTransform(Cached->FinalRot, bStill ? At : At - (S.Pos - S.Was), ScaleVec);
				P.bFront = !bHaveCam || FSpeedLab::IsInFrontOfCamera(Eye, EyeFwd, S.Pos, 350.f, 0.22f);
				if ((bCullBehind && !P.bFront) || (bCullFar && DistSq > FarCutoffSq))
				{
					if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
					P.bSkip = true;
					return;
				}
				int32 CachedLod = Cached->Lod;
				while (CachedLod > 0 && !Pools[CachedLod].Mesh) --CachedLod;
				if (bFarHeld && CachedLod >= 2)
				{
					// Never promote unseen or already-held far surfers to shadow-casting LOD 1; wait 1-2 frames for the refresh.
					if (S.DrawLod < 0 || S.DrawLod >= 2)
					{
						P.bSkip = true;
						P.bHeldBlob = bBlobShadows && S.DrawLod >= 2 && S.DrawLod >= USoftSpots::CrowdFrom && S.HeldBlobAlpha > 0.f;
						return;
					}
					CachedLod = Pools[1].Mesh ? 1 : 0;
				}
				P.Model = ModelIdx;
				P.Lod = CachedLod;
				const float Ice = bStiff ? IceFrozen : CrowdNow < S.FrozenUntil || S.IsSlowed(CrowdNow) ? IceCold : 0.f;
				P.Data[0] = Cached->FrameA;
				P.Data[1] = Cached->FrameB;
				P.Data[2] = Cached->BlendVal;
				P.Data[3] = Cached->FrameB;
				P.Data[4] = bNoHitFlash ? 0.f : S.Flash;
				P.Data[5] = Ice;
				P.Data[6] = CrowdNow < S.WetUntil ? 1.f : 0.f;
				P.Data[7] = CachedLod < (bPhoneInst ? 1 : 2) ? Cached->Face : 0.f;
				P.Data[8] = 1.f;
				P.Keep = Cached->Keep;
				P.bFixup = false;
				return;
			}
		}

		const bool bHasTilt = S.Tilt != 0.f;
		const bool bTumbleClip = !C.bReal && S.Clip != ESurferClip::Run && S.Clip != ESurferClip::Idle && S.Clip != ESurferClip::Attack && S.Clip != ESurferClip::Cheer;
		if (((S.Clip >= ESurferClip::Spun && S.Clip <= ESurferClip::Blasted) || S.Clip == ESurferClip::Shaken || S.Clip == ESurferClip::Flying) && C.bReal) At.Z += 85.f * S.Size;

		const bool bExtraRot = bHasTilt
			|| (bTumbleClip && (S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || (S.Mood == ESurferMood::GetUp && !K.Clips[(int32)ESurferClip::Slide].bReal)))
			|| (!bTumbleClip && S.Mood == ESurferMood::Fly);

		FQuat FinalRot;
		if (!bExtraRot)
		{
			double SinH, CosH;
			FMath::SinCos(&SinH, &CosH, FMath::DegreesToRadians((double)S.Yaw - 90.0) * 0.5);
			FinalRot = FQuat(0.0, 0.0, SinH, CosH);
		}
		else
		{
			double SinY, CosY;
			FMath::SinCos(&SinY, &CosY, FMath::DegreesToRadians((double)S.Yaw) * 0.5);
			FQuat Turn(0.0, 0.0, SinY, CosY);
			if (bHasTilt) Turn = Turn * FQuat(S.Clip == ESurferClip::Baled ? FVector::ForwardVector : FVector::RightVector, FMath::DegreesToRadians(S.Tilt));
			if (bTumbleClip)
			{
				if (S.Mood == ESurferMood::Fly) { Turn = Turn * FQuat(FVector::RightVector, FMath::DegreesToRadians(S.Spin)); At.Z += 40.f; }
				else if (S.Mood == ESurferMood::Slide) { Turn = Turn * FQuat(FVector::RightVector, -1.35f); At.Z += 25.f; }
				else if (S.Mood == ESurferMood::GetUp && !K.Clips[(int32)ESurferClip::Slide].bReal) Turn = Turn * FQuat(FVector::RightVector, -1.35f * FMath::Clamp(1.f - S.MoodTime / 0.4f, 0.f, 1.f));
			}
			else if (S.Mood == ESurferMood::Fly) Turn = Turn * FQuat(FVector::UpVector, FMath::DegreesToRadians(S.Spin * 0.35f));
			FinalRot = Turn * ArtQ;
		}

		const FVector ScaleVec(S.Size * (S.Info->bBoss ? FPhoneLook::Bosses : FPhoneLook::Surfers));
		P.Tf = FTransform(FinalRot, At, ScaleVec);
		P.Was = FTransform(FinalRot, bStill ? At : At - (S.Pos - S.Was), ScaleVec);

		P.bFront = !bHaveCam || FSpeedLab::IsInFrontOfCamera(Eye, EyeFwd, S.Pos, 350.f, 0.22f);
		if (!bNeedsSpecialPos && ((bCullBehind && !P.bFront) || (bCullFar && DistSq > FarCutoffSq)))
		{
			if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
			P.bSkip = true;
			return;
		}
		const double WideScaled = (double)FMath::Clamp(K.Wide, 0.7f, 1.8f) * NearScale;
		const double T0 = 1200.0 * WideScaled, T1 = 3000.0 * WideScaled, T2 = 6000.0 * WideScaled;
		int32 Lod = DistSq < T0 * T0 ? 0 : DistSq < T1 * T1 ? 1 : DistSq < T2 * T2 ? 2 : 3;
		while (Lod > 0 && !Pools[Lod].Mesh) --Lod;
		if (!bNeedsSpecialPos && bFarHeld && Lod >= 2)
		{
			// Never promote unseen or already-held far surfers to shadow-casting LOD 1; wait 1-2 frames for the refresh.
			if (S.DrawLod < 0 || S.DrawLod >= 2)
			{
				P.bSkip = true;
				P.bHeldBlob = bBlobShadows && S.DrawLod >= 2 && S.DrawLod >= USoftSpots::CrowdFrom && S.HeldBlobAlpha > 0.f;
				return;
			}
			Lod = Pools[1].Mesh ? 1 : 0;
		}
		P.Model = ModelIdx;
		P.Lod = Lod;

		const float FrameA = bNoAnim ? 0.f : FastFrame(K.Clips[(int32)S.LastClip], S.LastClipTime);
		const float FrameB = bNoAnim ? 0.f : FastFrame(C, S.ClipTime);
		const float BlendVal = bNoAnim ? 1.f : S.ClipBlend;
		const float Fade = S.bDead ? FMath::Clamp((float)(S.GoneAt - CrowdNow) * 5.f, 0.f, 1.f) : 1.f;
		const float Ice = bStiff ? IceFrozen : CrowdNow < S.FrozenUntil || S.IsSlowed(CrowdNow) ? IceCold : 0.f;
		P.Data[0] = FrameA;
		P.Data[1] = FrameB;
		P.Data[2] = BlendVal;
		P.Data[3] = (bPhoneOff && S.WasFrame < 0.f) ? FrameB : S.WasFrame;
		P.Data[4] = bNoHitFlash ? 0.f : S.Flash;
		P.Data[5] = Ice;
		P.Data[6] = CrowdNow < S.WetUntil ? 1.f : 0.f;
		P.Data[7] = (Lod < (bPhoneInst ? 1 : 2) || bNeedsSpecialPos) ? Crowd.FaceOf(S) : 0.f;
		P.Data[8] = Fade;
		P.Keep = FSeeCar::Keep(CarView, S, At, K.Wide, bStill ? 0.f : Dt);
		P.bFixup = bHasMapTrick || bNeedsSpecialPos || (!bNoAnim && ((bHasFresh && S.Info->bBoss) || bHasChains || (bHasBoings && S.Kind != 0)));
	});

	const bool bShrinks = FClearFight::Shrinks();
	int32 RateReusedCount = 0;
	for (int32 Idx = 0; Idx < Count; ++Idx)
	{
		FDrawPrep& P = PrepPtr[Idx];
		FSurfer& S = SurferPtr[Idx];
		if (P.bSkip)
		{
			if (!S.bDead && P.bFront && CrowdNow >= S.FlatUntil && !(S.bUnder && S.Boss.Act == EBossAct::Under)) ++FSpeedLab::CurSurfersSeen;
			if (P.bHeldBlob)
			{
				const ACrowd::FKind& HeldK = Crowd.Kinds[S.Kind];
				const float BlobScale = HeldK.Wide * S.Size * 0.36f;
				const FTransform BlobTf(FQuat::Identity, FVector(S.HeldBlobPos.X, S.HeldBlobPos.Y, S.HeldBlobPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
				Crowd.StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, S.HeldBlobAlpha, 0.f });
			}
			continue;
		}
		ACrowd::FKind& K = Crowd.Kinds[S.Kind];
		if (P.bFixup)
		{
			if (MapTrick)
			{
				const float ExtraLift = MapTrick->Lift(S, CrowdNow);
				if (ExtraLift != 0.f)
				{
					FVector At = P.Tf.GetLocation();
					At.Z += ExtraLift;
					P.Tf.SetLocation(At);
					P.Was.SetLocation(bStill ? At : At - (S.Pos - S.Was));
				}
			}
			if (bDoCrowdCull && !S.Info->bBoss && (P.bSpecialJob || bHasMapTrick))
			{
				const FVector CurAt = P.Tf.GetLocation();
				const FVector SurferSeenPos = P.bSpecialJob ? Crowd.Special.SeenAt(S) : CurAt;
				const FVector VisCenter(SurferSeenPos.X, SurferSeenPos.Y, FMath::Max(SurferSeenPos.Z, CurAt.Z) + 90.f * S.Size);
				const float SurferCullRad = FMath::Max(180.f, K.Wide * 150.f) * S.Size;
				const float SurferFarEst = float(FVector::Dist(Eye, VisCenter) / (double(FMath::Clamp(K.Wide, 0.7f, 1.8f)) * NearScale));
				const FInstancePool* SurferPools = K.Looks[P.Model].Pools;
				const bool bSurferShadow = SurferFarEst < 6000.f || !SurferPools[3].Mesh;
				const float SurferCullH = bSurferShadow ? FMath::Max(240.f, K.Wide * 190.f) * S.Size : 0.f;
				if (!CamCull.InViewOrShadow(VisCenter, SurferCullRad, SurferCullH))
				{
					S.WasFrame = P.Data[1];
					S.DrawLod = -1;
					S.HeldBlobAlpha = 0.f;
					continue;
				}
			}
			if (P.bSpecialJob)
			{
				FQuat Turn = P.Tf.GetRotation() * ArtInv;
				FVector At = P.Tf.GetLocation();
				Crowd.Special.Stand(S, Turn, At);
				const FQuat FinalRot = Turn * ArtQ;
				const FVector ScaleVec(S.Size * (S.Info->bBoss ? FPhoneLook::Bosses : FPhoneLook::Surfers));
				P.Tf = FTransform(FinalRot, At, ScaleVec);
				P.Was = FTransform(FinalRot, bStill ? At : At - (S.Pos - S.Was), ScaleVec);

				const FVector SeenPos = Crowd.Special.SeenAt(S);
				P.bFront = !bHaveCam || FSpeedLab::IsInFrontOfCamera(Eye, EyeFwd, SeenPos, 350.f, 0.22f);
				const double DistSq = FVector::DistSquared(Eye, SeenPos);
				if (!S.bDead && P.bFront) ++FSpeedLab::CurSurfersSeen;
				if ((bCullBehind && !P.bFront) || (bCullFar && DistSq > FarCutoffSq)) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; continue; }

				const double WideScaled = (double)FMath::Clamp(K.Wide, 0.7f, 1.8f) * NearScale;
				const double T0 = 1200.0 * WideScaled, T1 = 3000.0 * WideScaled, T2 = 6000.0 * WideScaled;
				int32 Lod = DistSq < T0 * T0 ? 0 : DistSq < T1 * T1 ? 1 : DistSq < T2 * T2 ? 2 : 3;
				const FInstancePool* Pools = K.Looks[P.Model].Pools;
				while (Lod > 0 && !Pools[Lod].Mesh) --Lod;
				if (bHoldFar && !S.Info->bBoss && Lod >= 2 && Pools[Lod].IsFarHeld(true))
				{
					if (S.DrawLod < 0 || S.DrawLod >= 2)
					{
						if (bBlobShadows && S.DrawLod >= 2 && S.DrawLod >= USoftSpots::CrowdFrom && S.HeldBlobAlpha > 0.f)
						{
							const float BlobScale = K.Wide * S.Size * 0.36f;
							const FTransform BlobTf(FQuat::Identity, FVector(S.HeldBlobPos.X, S.HeldBlobPos.Y, S.HeldBlobPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
							Crowd.StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, S.HeldBlobAlpha, 0.f });
						}
						continue;
					}
					Lod = Pools[1].Mesh ? 1 : 0;
				}
				P.Lod = Lod;
				if (Lod >= (bPhoneInst ? 1 : 2)) P.Data[7] = 0.f;

				if (!bNoAnim) Crowd.Special.Pose(S, P.Data[0], P.Data[1], P.Data[2]);
			}
			else if (!S.bDead && P.bFront)
			{
				++FSpeedLab::CurSurfersSeen;
			}
			if (!bNoAnim)
			{
				if (bHasBoings && S.Kind != 0) Crowd.Newer.Dress.Jiggle(S, CrowdNow, P.Data[1]);
				if (bHasChains) Crowd.Newer.Chains.Pose(S, P.Data[0], P.Data[1], P.Data[2]);
				if (bHasFresh && S.Info->bBoss) Crowd.Fresh.Pose(S, P.Data[0], P.Data[1], P.Data[2]);
			}
		}
		else if (!S.bDead && P.bFront)
		{
			++FSpeedLab::CurSurfersSeen;
		}

		if (bPhoneRate && !S.bDead && !S.Info->bBoss && !P.bSpecialJob && !bHasMapTrick)
		{
			const int32 StoreStride = FPhonePoseCache::SurferStride(FVector::DistSquared(Eye, S.Pos), S.Size, PoseTanV);
			if (StoreStride > 1)
			{
				if (FPhonePoseCache::TryReuse(S.Id, PoseWorldHash, PoseFrameNow, StoreStride) != nullptr)
				{
					++RateReusedCount;
				}
				else
				{
					FPhonePoseCache::Store(S.Id, PoseWorldHash, PoseFrameNow, P.Tf.GetRotation(), P.Data[0], P.Data[1], P.Data[2], P.Data[7], P.Keep, P.Lod);
				}
			}
		}

		// Floor sampling can fill the height cache. Keep it on the game thread, after the workers.
		if (S.bDead) Crowd.RestWipeout(S, P.Tf, P.Was);
		const float Left = P.Data[8];
		if (Left < 1.f && bShrinks) FClearFight::Shrink(P.Data[8], P.Tf, &P.Was);
		if (const float Fits = FSeeCar::Fit(CarView, S, P.Tf.GetLocation()); Fits < 1.f) { P.Tf.SetScale3D(P.Tf.GetScale3D() * Fits); P.Was.SetScale3D(P.Was.GetScale3D() * Fits); }
		if (P.Keep < 1.f || S.ViewHold > 0.f) { FSeeCar::Apply(S, P.Keep, P.Tf, P.Was, P.Data[8]); InTheWay += S.ViewHold > 0.f && !S.bDead && !S.Info->bBoss; }
		const TConstArrayView<float> Nums(P.Data, 9);
		const FVector AtPos = P.Tf.GetLocation();
		const float DistSqF = bBlobShadows || bFarCards ? float(FVector::DistSquared(Eye, AtPos)) : 0.f;
		if (bBlobShadows && P.Lod >= USoftSpots::CrowdFrom && S.Mood != ESurferMood::Fly && !S.Info->bBoss && DistSqF < 9000.f * 9000.f)
		{
			const float BlobScale = K.Wide * S.Size * 0.36f;
			const float BlobAlpha = Left * USoftSpots::CrowdDark;
			const FTransform BlobTf(FQuat::Identity, FVector(AtPos.X, AtPos.Y, AtPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
			Crowd.StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, BlobAlpha, 0.f });
			S.HeldBlobPos = FVector3f(AtPos);
			S.HeldBlobAlpha = BlobAlpha;
		}
		else
		{
			S.HeldBlobAlpha = 0.f;
		}
		if (bFarCards && !S.Info->bBoss && DistSqF > 2800.f * 2800.f)
		{
			const FVector ToEye = (Eye - AtPos).GetSafeNormal2D();
			const float YawToEye = FMath::RadiansToDegrees(FMath::Atan2(ToEye.Y, ToEye.X));
			const FQuat CardRot = FQuat(FRotator(0.f, YawToEye, 0.f)) * FQuat(FRotator(90.f, 0.f, 0.f));
			const float W = K.Wide * S.Size * 1.05f, H = S.Size * 1.75f;
			const FTransform CardTf(CardRot, FVector(AtPos.X, AtPos.Y, AtPos.Z + 90.f * S.Size), FVector(H, W, 1.f));
			const float Cr = 0.25f + 0.65f * FMath::Frac(S.Look * 3.17f);
			const float Cg = 0.30f + 0.55f * FMath::Frac(S.Look * 7.31f);
			const float Cb = 0.35f + 0.55f * FMath::Frac(S.Look * 11.73f);
			Crowd.StandInCards.Add(CardTf, CardTf, { Cr, Cg, Cb });
			S.WasFrame = P.Data[1];
			continue;
		}
		K.Looks[P.Model].Pools[P.Lod].Add(P.Tf, P.Was, Nums);
		S.DrawLod = int8(P.Lod);
		// Add copies the data. Gear can borrow the body's material, but has its own UVs.
		P.Data[7] = 0.f;
		if (!bNoGear && S.Kind == 0 && FEnemyDress::bGear) Crowd.Newer.Dress.Add(S, P.Lod, P.Tf, P.Was, Nums);
		if (!bNoGear && P.bSpecialJob) Crowd.Special.Carry(S, P.Lod, P.Tf, P.Was, Nums);
		if (ACrowd::bShadowStandIns && P.Lod < 3 && K.Shade.Mesh) K.Shade.Add(P.Tf, P.Tf, Nums);

		if (!bNoGear && S.Clip == ESurferClip::Stuffed && S.Kind == 0)
		{
			const float SuitNums[9] = { P.Data[0], P.Data[1], S.ClipBlend, P.Data[3], P.Data[4], P.Data[5], P.Data[6], P.Data[7], P.Data[8] };
			Crowd.Suit.Add(P.Tf, P.Was, SuitNums);
		}
		if (!bNoGear && ACrowd::InIcePop(S))
		{
			FInstancePool& Pop = Crowd.PopSuits[ACrowd::FlavorOf(S.Pop)][P.Lod > 0 && Crowd.PopSuits[ACrowd::FlavorOf(S.Pop)][1].Mesh ? 1 : 0];
			const float PopNums[9] = { P.Data[0], P.Data[1], S.ClipBlend, P.Data[3], P.Data[4], 0.f, 0.f, P.Data[7], P.Data[8] };
			if (Pop.Mesh) Pop.Add(P.Tf, P.Was, PopNums);
		}
		if (!bNoGear && S.Wears && S.Kind == 0)
		{
			const float WornNums[9] = { P.Data[0], P.Data[1], S.ClipBlend, P.Data[3], 0.f, 0.f, 0.f, P.Data[7], P.Data[8] };
			for (int32 BitIdx = 0; BitIdx < UE_ARRAY_COUNT(Crowd.WornBits); ++BitIdx)
			{
				if (S.Wears & (1 << BitIdx)) Crowd.WornBits[BitIdx].Add(P.Tf, P.Was, WornNums);
			}
		}
		if (!bNoGear && S.Props && S.Kind == 0)
		{
			const float PropNums[9] = { P.Data[0], P.Data[1], P.Data[2], P.Data[3], P.Data[4], P.Data[5], 0.f, P.Data[7], P.Data[8] };
			for (int32 PropIdx = 0; PropIdx < 3; ++PropIdx)
			{
				if (S.Props & (SmallCrowd::Sandwich << PropIdx))
				{
					int32 PropLod = FMath::Min(P.Lod, 2);
					while (PropLod > 0 && !Crowd.PropBits[PropIdx][PropLod].Mesh) --PropLod;
					Crowd.PropBits[PropIdx][PropLod].Add(P.Tf, P.Was, PropNums);
				}
			}
		}
		if (!bNoGear && (S.Kit || CrowdNow < S.ShrunkUntil))
		{
			int32 KitLod = FMath::Min(P.Lod, 2);
			while (KitLod > 0 && !K.Kit[KitLod].Mesh) --KitLod;
			if (S.Kit & 1) K.Kit[KitLod].Add(P.Tf, P.Was, Nums);
			if (S.Kit & 2) K.Kit[3].Add(P.Tf, P.Was, Nums);
			if (CrowdNow < S.ShrunkUntil) K.Kit[4].Add(P.Tf, P.Was, Nums);
		}
		S.WasFrame = P.Data[1];
	}

	if (bPhoneRate) FPhoneUnseen::StatRateReused = RateReusedCount;
	FSeeCar::Now = InTheWay;
	if (!bNoBoss) Crowd.Fresh.Draw();
	Crowd.EndCrowdDrawPools(bHoldFar);
}

void FCrowdWorkers::Run(const TCHAR* Name, int32 Count, int32 Helpers, TFunctionRef<void(int32)> Body) const
{
	const int32 MinBatch = Minimum(Count, Helpers);
	if (MinBatch <= 1)
	{
		// Preserve the original overload for the default and for small crowds.
		ParallelFor(Count, Body, MinBatch == 0);
		return;
	}
	ParallelFor(Name, Count, MinBatch, Body, EParallelForFlags::None);
}
