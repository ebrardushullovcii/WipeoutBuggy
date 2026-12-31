#include "HeightCache.h"
#include "Arsenal.h"
#include "Async/ParallelFor.h"
#include "CollisionQueryParams.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "MapActors.h"
#include "MovingWater.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "RoundGame.h"
#include "Sea.h"
#include "WalkGrid.h"

namespace HeightCacheLocal
{
	/** Same 3 off-grid points as ACrowd::Ground and AArsenal::SampleFloorQuad so bridge plank gaps and posts don't bias a whole metre. */
	static const FVector2f SampleOffsets[3] = { { 11.f, 7.f }, { 31.f, 23.f }, { -17.f, 37.f } };
	/** Approximate median offset of SampleOffsets[3], compensated in TrySurface so single-point splashes sit flush on slopes. */
	static const FVector2f SurfaceOffsetComp(10.f, 22.f);

	static float Median3(const float (&Vals)[3])
	{
		return FMath::Max(FMath::Min(Vals[0], Vals[1]), FMath::Min(FMath::Max(Vals[0], Vals[1]), Vals[2]));
	}

	static TArray<TPair<const UWorld*, FHeightCache*>>& Registry()
	{
		static TArray<TPair<const UWorld*, FHeightCache*>> Active;
		return Active;
	}
}

FHeightCache::~FHeightCache()
{
	Unbind();
}

void FHeightCache::Bind(const UWorld* InWorld)
{
	Unbind();
	if (!InWorld) return;
	BoundWorld = InWorld;
	TArray<TPair<const UWorld*, FHeightCache*>>& Reg = HeightCacheLocal::Registry();
	for (TPair<const UWorld*, FHeightCache*>& Entry : Reg)
	{
		if (Entry.Key == InWorld)
		{
			Entry.Value = this;
			return;
		}
	}
	Reg.Emplace(InWorld, this);
}

void FHeightCache::Unbind()
{
	if (!BoundWorld) return;
	TArray<TPair<const UWorld*, FHeightCache*>>& Reg = HeightCacheLocal::Registry();
	for (int32 Idx = Reg.Num() - 1; Idx >= 0; --Idx)
	{
		if (Reg[Idx].Key == BoundWorld && Reg[Idx].Value == this)
		{
			Reg.RemoveAtSwap(Idx);
		}
	}
	BoundWorld = nullptr;
}

FHeightCache* FHeightCache::For(const UWorld* InWorld)
{
	if (!InWorld) return nullptr;
	const TArray<TPair<const UWorld*, FHeightCache*>>& Reg = HeightCacheLocal::Registry();
	for (const TPair<const UWorld*, FHeightCache*>& Entry : Reg)
	{
		if (Entry.Key == InWorld) return Entry.Value;
	}
	return nullptr;
}

void FHeightCache::AssertNoParallelReaders() const
{
	checkf(ParallelReaders.load(std::memory_order_relaxed) == 0,
		TEXT("FHeightCache mutated while parallel readers are active!"));
}

float FHeightCache::TraceCellExact(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InTopZ, float InFallbackZ, bool& bOutAllHit, int32& OutHitCount, float& OutMaxHit)
{
	float Found[3];
	bOutAllHit = true;
	OutHitCount = 0;
	OutMaxHit = -1e30f;
	if (!InWorld)
	{
		bOutAllHit = false;
		return InFallbackZ;
	}
	const FCollisionObjectQueryParams ObjParams(ECC_WorldStatic);
	const FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(SharedHeight), true);
	for (int32 RayIdx = 0; RayIdx < 3; ++RayIdx)
	{
		FHitResult Hit;
		const double PX = double(InCellX) * 100.0 + double(HeightCacheLocal::SampleOffsets[RayIdx].X);
		const double PY = double(InCellY) * 100.0 + double(HeightCacheLocal::SampleOffsets[RayIdx].Y);
		const bool bHit = InWorld->LineTraceSingleByObjectType(Hit, FVector(PX, PY, double(InTopZ)), FVector(PX, PY, -1200.0), ObjParams, QueryParams);
		if (bHit)
		{
			const float HitZ = float(Hit.ImpactPoint.Z);
			Found[RayIdx] = HitZ;
			++OutHitCount;
			if (HitZ > OutMaxHit) OutMaxHit = HitZ;
		}
		else
		{
			Found[RayIdx] = InFallbackZ;
			bOutAllHit = false;
		}
	}
	return HeightCacheLocal::Median3(Found);
}

bool FHeightCache::TrySeedCell(const FWalkGrid& InGrid, int32 InCellX, int32 InCellY, const FVector2f& InTank, float& OutSeedZ) const
{
	if (!InGrid.IsLoaded() || FMath::Abs(InGrid.CellSize() - 100.f) > 0.5f) return false;
	const FVector2f WorldPt(float(InCellX) * 100.f, float(InCellY) * 100.f);
	// grid.py forces terrain height under the water tank, and it doesn't know the low hump over the garage's logs, which reaches 22 m out
	// (map_shapes.json). Keep the whole ring exact via traces.
	if (FVector2f::DistSquared(WorldPt, InTank) <= FMath::Square(TankRingCm)) return false;

	const int32 GridW = InGrid.Width();
	const int32 GridH = InGrid.Height();
	const float OrigX = InGrid.OriginX();
	const float OrigY = InGrid.OriginY();
	const int32 OrigI = FMath::RoundToInt(OrigX / 100.f);
	const int32 OrigJ = FMath::RoundToInt(OrigY / 100.f);
	if (FMath::Abs(float(OrigI) * 100.f - OrigX) > 0.5f || FMath::Abs(float(OrigJ) * 100.f - OrigY) > 0.5f) return false;

	// All 3 SampleOffsets around (InCellX*100, InCellY*100) fall inside the 2x2 WalkGrid cell quad [BaseI..BaseI+1] x [BaseJ..BaseJ+1].
	const int32 BaseI = InCellX - OrigI - 1;
	const int32 BaseJ = -InCellY - OrigJ - 1;
	if (BaseI < 1 || BaseJ < 1 || BaseI + 2 >= GridW || BaseJ + 2 >= GridH) return false;

	const TArray<int16>& ZCells = InGrid.HeightCells();
	const TArray<uint8>& Blocked = InGrid.BlockedCells();
	if (ZCells.Num() < GridW * GridH || Blocked.Num() < GridW * GridH) return false;

	// Require a clean 4x4 walkable neighborhood (1.5 m clear of walls, curbs, bridge railings, cliffs, deep water, and map edges).
	for (int32 dj = -1; dj <= 2; ++dj)
	{
		const int32 RowOff = (BaseJ + dj) * GridW;
		for (int32 di = -1; di <= 2; ++di)
		{
			const int32 Idx = RowOff + (BaseI + di);
			if (Blocked[Idx] || !InGrid.ReachableCell(Idx)) return false;
		}
	}

	const float Z00 = float(ZCells[BaseJ * GridW + BaseI]);
	const float Z10 = float(ZCells[BaseJ * GridW + BaseI + 1]);
	const float Z01 = float(ZCells[(BaseJ + 1) * GridW + BaseI]);
	const float Z11 = float(ZCells[(BaseJ + 1) * GridW + BaseI + 1]);
	const float MinZ = FMath::Min(FMath::Min(Z00, Z10), FMath::Min(Z01, Z11));
	const float MaxZ = FMath::Max(FMath::Max(Z00, Z10), FMath::Max(Z01, Z11));
	// Reject steep ramps, stairs, or twisted surfaces where 1 m linear interpolation could drift > 5 cm.
	if (MaxZ - MinZ > 35.f) return false;
	if (FMath::Abs((Z00 + Z11) - (Z10 + Z01)) > 2.f) return false;

	// Check 4x4 planarity against the central 2x2 plane so crests, ramp seams, and bridge lips stay trace-verified.
	const float GradX = 0.5f * ((Z10 - Z00) + (Z11 - Z01));
	const float GradY = 0.5f * ((Z01 - Z00) + (Z11 - Z10));
	for (int32 dj = -1; dj <= 2; ++dj)
	{
		const int32 RowOff = (BaseJ + dj) * GridW;
		for (int32 di = -1; di <= 2; ++di)
		{
			const float Expected = Z00 + GradX * float(di) + GradY * float(dj);
			const float Actual = float(ZCells[RowOff + (BaseI + di)]);
			if (FMath::Abs(Actual - Expected) > 4.f) return false;
		}
	}

	// Evaluate the exact same 3 SampleOffsets via bilinear interpolation of the 2x2 WalkGrid quad to match trace XY offsets.
	float Interp[3];
	for (int32 PtIdx = 0; PtIdx < 3; ++PtIdx)
	{
		const float Tx = 0.5f + HeightCacheLocal::SampleOffsets[PtIdx].X * 0.01f;
		const float Ty = 0.5f - HeightCacheLocal::SampleOffsets[PtIdx].Y * 0.01f;
		Interp[PtIdx] = FMath::BiLerp(Z00, Z10, Z01, Z11, Tx, Ty);
	}
	OutSeedZ = HeightCacheLocal::Median3(Interp);
	return true;
}

void FHeightCache::SeedRegion(const FWalkGrid& InGrid, const FVector2f& InTank, int32 InMinX, int32 InMaxX, int32 InMinY, int32 InMaxY)
{
	if (Base.IsEmpty() || !InGrid.IsLoaded()) return;
	const int32 ClampedMinX = FMath::Max(InMinX, BaseMinX);
	const int32 ClampedMaxX = FMath::Min(InMaxX, BaseMinX + BaseW - 1);
	const int32 ClampedMinY = FMath::Max(InMinY, BaseMinY);
	const int32 ClampedMaxY = FMath::Min(InMaxY, BaseMinY + BaseH - 1);
	for (int32 CY = ClampedMinY; CY <= ClampedMaxY; ++CY)
	{
		const int32 RowBase = (CY - BaseMinY) * BaseW;
		for (int32 CX = ClampedMinX; CX <= ClampedMaxX; ++CX)
		{
			const int32 BIdx = RowBase + (CX - BaseMinX);
			if (Base[BIdx].Z != UnknownZ) continue;
			float SeedZ = 0.f;
			if (TrySeedCell(InGrid, CX, CY, InTank, SeedZ))
			{
				Base[BIdx].Z = SeedZ;
				Base[BIdx].ClearTop = SeedZ + WalkGridHeadroomCm;
				BaseSeeded[BIdx] = 1;
			}
		}
	}
}

void FHeightCache::BuildWarmQueue(const FWalkGrid& InGrid, const FRoadMap& InMap)
{
	WarmQueue.Reset();
	WarmCursor = 0;
	if (Base.IsEmpty()) return;

	TArray<uint8> Seen;
	Seen.Init(0, Base.Num());
	const auto Enqueue = [&](int32 CX, int32 CY)
	{
		const int32 BIdx = BaseIndex(CX, CY);
		if (BIdx == INDEX_NONE || Seen[BIdx]) return;
		Seen[BIdx] = 1;
		WarmQueue.Add(BIdx);
	};

	// 1A. Road centerlines (+-4 m) FIRST so calm warming raises ClearTop to SkyTop on roads before anything else
	//     (prevents trace bursts when surfers are thrown high above WalkGrid-seeded road cells).
	for (const FRoad& Road : InMap.Roads)
	{
		const int32 Len = Road.Points.Num();
		for (int32 Step = 0; Step < Len; ++Step)
		{
			const FVector2f P = Road.Points[Step];
			const int32 MidX = FMath::FloorToInt(P.X * 0.01f);
			const int32 MidY = FMath::FloorToInt(P.Y * 0.01f);
			for (int32 dy = -4; dy <= 4; ++dy)
			{
				for (int32 dx = -4; dx <= 4; ++dx)
				{
					Enqueue(MidX + dx, MidY + dy);
				}
			}
		}
	}

	// 1B. Road shoulders (+-5..6 m): bridges, ramps, landings, and wide lanes.
	for (const FRoad& Road : InMap.Roads)
	{
		const int32 Len = Road.Points.Num();
		for (int32 Step = 0; Step < Len; ++Step)
		{
			const FVector2f P = Road.Points[Step];
			const int32 MidX = FMath::FloorToInt(P.X * 0.01f);
			const int32 MidY = FMath::FloorToInt(P.Y * 0.01f);
			for (int32 dy = -6; dy <= 6; ++dy)
			{
				for (int32 dx = -6; dx <= 6; ++dx)
				{
					if (FMath::Abs(dx) <= 4 && FMath::Abs(dy) <= 4) continue;
					Enqueue(MidX + dx, MidY + dy);
				}
			}
		}
	}

	// 2. Water tank ring (everything TrySeedCell leaves to the traces) and every tower site (+-12 m).
	{
		const int32 TankX = FMath::FloorToInt(InMap.Tank.X * 0.01f);
		const int32 TankY = FMath::FloorToInt(InMap.Tank.Y * 0.01f);
		const int32 Ring = FMath::CeilToInt(TankRingCm * 0.01f) + 1;
		for (int32 dy = -Ring; dy <= Ring; ++dy)
		{
			for (int32 dx = -Ring; dx <= Ring; ++dx)
			{
				if (dx * dx + dy * dy <= Ring * Ring) Enqueue(TankX + dx, TankY + dy);
			}
		}
	}
	for (const FTowerSite& Site : InMap.Sites)
	{
		const int32 SiteX = FMath::FloorToInt(float(Site.Where.X) * 0.01f);
		const int32 SiteY = FMath::FloorToInt(float(Site.Where.Y) * 0.01f);
		for (int32 dy = -12; dy <= 12; ++dy)
		{
			for (int32 dx = -12; dx <= 12; ++dx)
			{
				if (dx * dx + dy * dy <= 12 * 12) Enqueue(SiteX + dx, SiteY + dy);
			}
		}
	}

	// 3A. Remaining unseeded cells on reachable walkable ground + their 1-cell bilinear quad corners
	//     (so boundary surfers on walkable ground never miss on an unqueued +1 corner).
	if (InGrid.IsLoaded())
	{
		const int32 GridW = InGrid.Width();
		const int32 GridH = InGrid.Height();
		const int32 OrigI = FMath::RoundToInt(InGrid.OriginX() / 100.f);
		const int32 OrigJ = FMath::RoundToInt(InGrid.OriginY() / 100.f);
		for (int32 gj = 0; gj < GridH; ++gj)
		{
			const int32 RowOff = gj * GridW;
			const int32 CY = -(OrigJ + gj);
			for (int32 gi = 0; gi < GridW; ++gi)
			{
				if (!InGrid.ReachableCell(RowOff + gi)) continue;
				const int32 CX = OrigI + gi;
				for (int32 CornerY = -1; CornerY <= 1; ++CornerY)
				{
					for (int32 CornerX = 0; CornerX <= 1; ++CornerX)
					{
						const int32 CIdx = BaseIndex(CX + CornerX, CY + CornerY);
						if (CIdx != INDEX_NONE && Base[CIdx].Z == UnknownZ)
						{
							Enqueue(CX + CornerX, CY + CornerY);
						}
					}
				}
			}
		}

		// 3B. Also queue WalkGrid-seeded reachable cells after unknowns so Ready parallel warming
		//     lifts their ClearTop from +160 cm up to SkyTop (eliminates AboveClear misses on high throws).
		for (int32 gj = 0; gj < GridH; ++gj)
		{
			const int32 RowOff = gj * GridW;
			const int32 CY = -(OrigJ + gj);
			for (int32 gi = 0; gi < GridW; ++gi)
			{
				if (!InGrid.ReachableCell(RowOff + gi)) continue;
				const int32 CX = OrigI + gi;
				Enqueue(CX, CY);
				Enqueue(CX + 1, CY);
				Enqueue(CX, CY - 1);
				Enqueue(CX + 1, CY - 1);
			}
		}
	}
}

bool FHeightCache::TryCellReadOnly(int32 InCellX, int32 InCellY, float InFromZ, int32 InLevel, float& OutZ) const
{
	const int32 BIdx = BaseIndex(InCellX, InCellY);
	if (BIdx != INDEX_NONE)
	{
		const FCell& CellRef = Base[BIdx];
		if (CellRef.Z != UnknownZ && CellRef.Z != MultiZ)
		{
			if (InFromZ >= CellRef.Z - MinBelowBaseCm && InFromZ < CellRef.ClearTop)
			{
				OutZ = CellRef.Z;
				return true;
			}
			if (InFromZ >= CellRef.ClearTop) MissAboveClear.fetch_add(1, std::memory_order_relaxed);
			else MissBelowBase.fetch_add(1, std::memory_order_relaxed);
			return false;
		}
		if (CellRef.Z == UnknownZ)
		{
			MissUnknown.fetch_add(1, std::memory_order_relaxed);
			return false;
		}
		// Multi-level cell: purely const lookup in SparseCells.
		const uint64 Key = PackSparseKey(InCellX, InCellY, InLevel);
		if (const float* FoundH = SparseCells.Find(Key))
		{
			OutZ = *FoundH;
			return true;
		}
		if (SparseHoles.Contains(Key)) MissMultiHole.fetch_add(1, std::memory_order_relaxed);
		else MissMultiNoLevel.fetch_add(1, std::memory_order_relaxed);
		return false;
	}
	// Outside Base bounds: purely const lookup in SparseCells.
	if (const float* FoundH = SparseCells.Find(PackSparseKey(InCellX, InCellY, InLevel)))
	{
		OutZ = *FoundH;
		return true;
	}
	MissOutsideBase.fetch_add(1, std::memory_order_relaxed);
	return false;
}

bool FHeightCache::TryQuad(int32 InCellI, int32 InCellJ, float InFromZ,
	float& OutH00, float& OutH10, float& OutH01, float& OutH11) const
{
	const int32 RelX = InCellI - BaseMinX;
	const int32 RelY = InCellJ - BaseMinY;
	if (BaseW > 1 && BaseH > 1 && uint32(RelX) < uint32(BaseW - 1) && uint32(RelY) < uint32(BaseH - 1))
	{
		const FCell* Row0 = Base.GetData() + RelY * BaseW + RelX;
		const FCell* Row1 = Row0 + BaseW;
		const FCell& C00 = Row0[0];
		const FCell& C10 = Row0[1];
		const FCell& C01 = Row1[0];
		const FCell& C11 = Row1[1];
		const auto FastOk = [InFromZ](const FCell& C)
		{
			return C.Z != UnknownZ && C.Z != MultiZ && InFromZ >= C.Z - MinBelowBaseCm && InFromZ < C.ClearTop;
		};
		if (FastOk(C00) && FastOk(C10) && FastOk(C01) && FastOk(C11))
		{
			OutH00 = C00.Z;
			OutH10 = C10.Z;
			OutH01 = C01.Z;
			OutH11 = C11.Z;
			return true;
		}
	}

	const int32 Level = LevelOf(InFromZ);
	return TryCellReadOnly(InCellI, InCellJ, InFromZ, Level, OutH00)
		&& TryCellReadOnly(InCellI + 1, InCellJ, InFromZ, Level, OutH10)
		&& TryCellReadOnly(InCellI, InCellJ + 1, InFromZ, Level, OutH01)
		&& TryCellReadOnly(InCellI + 1, InCellJ + 1, InFromZ, Level, OutH11);
}

bool FHeightCache::TryHeightReadOnly(const FVector2f& InAt, float InFromZ, bool bBed, float& OutZ) const
{
	const float GridX = InAt.X * 0.01f;
	const float GridY = InAt.Y * 0.01f;
	const int32 CellI = FMath::FloorToInt(GridX);
	const int32 CellJ = FMath::FloorToInt(GridY);
	float H00 = 0.f, H10 = 0.f, H01 = 0.f, H11 = 0.f;
	if (!TryQuad(CellI, CellJ, InFromZ, H00, H10, H01, H11)) return false;
	const float Bed = FMath::BiLerp(H00, H10, H01, H11, GridX - float(CellI), GridY - float(CellJ));
	OutZ = bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
	return true;
}

void FHeightCache::Setup(const FWalkGrid& InGrid, const FRoadMap& InMap, float InSkyTop, bool bInSeed)
{
	AssertNoParallelReaders();
	SkyTop = InSkyTop;
	SparseCells.Reset();
	SparseHoles.Reset();
	WarmQueue.Reset();
	WarmCursor = 0;

	if (InGrid.IsLoaded() && FMath::Abs(InGrid.CellSize() - 100.f) <= 0.5f)
	{
		const int32 OrigI = FMath::RoundToInt(InGrid.OriginX() / 100.f);
		const int32 OrigJ = FMath::RoundToInt(InGrid.OriginY() / 100.f);
		BaseMinX = OrigI - 1;
		BaseW = InGrid.Width() + 3;
		// WalkGrid Y maps to game Y = -(OriginY + j * 100) -> [-(OrigJ + H), -OrigJ].
		BaseMinY = -(OrigJ + InGrid.Height()) - 1;
		BaseH = InGrid.Height() + 3;
		Base.Init(FCell(), BaseW * BaseH);
		BaseSeeded.Init(0, BaseW * BaseH);
		if (bInSeed) SeedRegion(InGrid, InMap.Tank, BaseMinX, BaseMinX + BaseW - 1, BaseMinY, BaseMinY + BaseH - 1);
		BuildWarmQueue(InGrid, InMap);
	}
	else
	{
		BaseMinX = BaseMinY = BaseW = BaseH = 0;
		Base.Reset();
		BaseSeeded.Reset();
	}
}

void FHeightCache::ForgetAll(const FWalkGrid* InGrid, const FVector2f& InTank)
{
	AssertNoParallelReaders();
	SparseCells.Reset();
	SparseHoles.Reset();
	for (FCell& CellRef : Base)
	{
		CellRef.Z = UnknownZ;
		CellRef.ClearTop = -1e30f;
	}
	for (uint8& Flag : BaseSeeded) Flag = 0;
	if (InGrid && InGrid->IsLoaded() && !Base.IsEmpty())
	{
		SeedRegion(*InGrid, InTank, BaseMinX, BaseMinX + BaseW - 1, BaseMinY, BaseMinY + BaseH - 1);
	}
}

void FHeightCache::ForgetArea(const FVector2f& InCenter, float InRadiusCm, const FWalkGrid* InGrid, const FVector2f& InTank)
{
	AssertNoParallelReaders();
	if (InRadiusCm <= 0.f)
	{
		ForgetAll(InGrid, InTank);
		return;
	}
	const int32 MinX = FMath::FloorToInt((InCenter.X - InRadiusCm) * 0.01f) - 1;
	const int32 MaxX = FMath::CeilToInt((InCenter.X + InRadiusCm) * 0.01f) + 1;
	const int32 MinY = FMath::FloorToInt((InCenter.Y - InRadiusCm) * 0.01f) - 1;
	const int32 MaxY = FMath::CeilToInt((InCenter.Y + InRadiusCm) * 0.01f) + 1;
	const float RadSq = FMath::Square(InRadiusCm + 150.f);

	for (int32 CY = MinY; CY <= MaxY; ++CY)
	{
		const float WorldY = float(CY) * 100.f;
		for (int32 CX = MinX; CX <= MaxX; ++CX)
		{
			const float WorldX = float(CX) * 100.f;
			if (FVector2f::DistSquared(FVector2f(WorldX, WorldY), InCenter) > RadSq) continue;
			const int32 BIdx = BaseIndex(CX, CY);
			if (BIdx != INDEX_NONE)
			{
				Base[BIdx].Z = UnknownZ;
				Base[BIdx].ClearTop = -1e30f;
				BaseSeeded[BIdx] = 0;
			}
		}
	}

	for (auto It = SparseCells.CreateIterator(); It; ++It)
	{
		int32 SX = 0, SY = 0;
		UnpackSparseXY(It.Key(), SX, SY);
		if (FVector2f::DistSquared(FVector2f(float(SX) * 100.f, float(SY) * 100.f), InCenter) <= RadSq)
		{
			It.RemoveCurrent();
		}
	}
	for (auto It = SparseHoles.CreateIterator(); It; ++It)
	{
		int32 SX = 0, SY = 0;
		UnpackSparseXY(It.Key(), SX, SY);
		if (FVector2f::DistSquared(FVector2f(float(SX) * 100.f, float(SY) * 100.f), InCenter) <= RadSq)
		{
			It.RemoveCurrent();
		}
	}

	if (InGrid && InGrid->IsLoaded() && !Base.IsEmpty())
	{
		SeedRegion(*InGrid, InTank, MinX, MaxX, MinY, MaxY);
	}
}

void FHeightCache::StoreSparseLevels(int32 InCellX, int32 InCellY, int32 InLevel, float InTopZ, float InMidZ, float InMaxHit) const
{
	AssertNoParallelReaders();
	const uint64 MainKey = PackSparseKey(InCellX, InCellY, InLevel);
	SparseCells.Add(MainKey, InMidZ);
	SparseHoles.Remove(MainKey);

	// Every lower level whose Top lies strictly above InMaxHit traversed proven empty air on all 3 rays.
	if (InMaxHit <= InTopZ)
	{
		const int32 MinL = FMath::Max(FMath::CeilToInt((InMaxHit + 5.f - LevelMarginCm) / LevelStepCm) - 1, InLevel - 8);
		for (int32 LowerL = MinL; LowerL < InLevel; ++LowerL)
		{
			const uint64 Key = PackSparseKey(InCellX, InCellY, LowerL);
			if (!SparseCells.Contains(Key)) SparseCells.Add(Key, InMidZ);
		}
	}
}

void FHeightCache::PromoteToMulti(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InOldZ, float InOldClearTop, bool bOldSeeded, int32 InNewLevel, float InNewTopZ, float InNewMidZ, float InNewMaxHit, bool bNewAllHit) const
{
	AssertNoParallelReaders();
	const int32 BIdx = BaseIndex(InCellX, InCellY);
	const bool bOldKnown = InOldZ != UnknownZ && InOldZ != MultiZ;
	// A value from the walking grid was never measured, and a ray has just contradicted it. Either something is above that ground (a deck, a roof),
	// or the grid is simply wrong there (a low solid shape it doesn't know). So the old value is measured from its own height before anything is kept.
	bool bOldAllHit = false;
	float OldMidZ = InOldZ, OldMaxHit = -1e30f;
	const int32 SeedLevel = bOldKnown ? LevelOf(InOldZ) : 0;
	const bool bMeasured = bOldSeeded && bOldKnown && InWorld != nullptr;
	if (bMeasured)
	{
		int32 OldHits = 0;
		OldMidZ = TraceCellExact(InWorld, InCellX, InCellY, TopOfLevel(SeedLevel), InOldZ, bOldAllHit, OldHits, OldMaxHit);
		// The same single surface from both heights: the grid was a little off and the sky is open. It stays an ordinary cell, now with the real height.
		if (BIdx != INDEX_NONE && bOldAllHit && bNewAllHit && InNewTopZ >= TopOfLevel(SeedLevel) && FMath::Abs(OldMidZ - InNewMidZ) <= 4.f && InNewMaxHit <= InNewMidZ + 5.f)
		{
			Base[BIdx].Z = InNewMidZ;
			Base[BIdx].ClearTop = FMath::Max(InNewMidZ, MaxProvenFromZ(InNewTopZ));
			BaseSeeded[BIdx] = 0;
			return;
		}
	}
	if (BIdx != INDEX_NONE)
	{
		Base[BIdx].Z = MultiZ;
		Base[BIdx].ClearTop = -1e30f;
		BaseSeeded[BIdx] = 0;
	}
	if (bMeasured)
	{
		// Where a ray didn't hit, whoever asks from that height measures for himself (SampleSparse).
		if (bOldAllHit) StoreSparseLevels(InCellX, InCellY, SeedLevel, TopOfLevel(SeedLevel), OldMidZ, OldMaxHit);
	}
	// Preserve the previously known surface strictly within its proven exclusive ClearTop bound (never bleeding into the level above!).
	else if (bOldKnown)
	{
		const int32 OldLvl = LevelOf(InOldZ);
		const int32 OldMaxLvl = FMath::Min(FMath::Max(OldLvl, LevelOf(InOldClearTop - 0.1f)), OldLvl + 8);
		for (int32 L = OldLvl; L <= OldMaxLvl; ++L)
		{
			const uint64 Key = PackSparseKey(InCellX, InCellY, L);
			if (!SparseCells.Contains(Key)) SparseCells.Add(Key, InOldZ);
		}
	}
	if (bNewAllHit)
	{
		StoreSparseLevels(InCellX, InCellY, InNewLevel, InNewTopZ, InNewMidZ, InNewMaxHit);
	}
}

float FHeightCache::SampleSparse(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InFromZ, int32 InLevel, float InTopZ, bool* bOutHit) const
{
	AssertNoParallelReaders();
	const uint64 Key = PackSparseKey(InCellX, InCellY, InLevel);
	if (const float* FoundH = SparseCells.Find(Key))
	{
		if (bOutHit) *bOutHit = true;
		return *FoundH;
	}

	if (const FGroundHeights::FHoles* OldHole = SparseHoles.Find(Key); OldHole && InFromZ <= OldHole->From)
	{
		float Seen[3];
		bool bSame = true;
		int32 Hits = 0;
		for (int32 i = 0; i < 3; ++i)
		{
			if (OldHole->bHit[i]) ++Hits;
			Seen[i] = OldHole->bHit[i] ? OldHole->Found[i] : InFromZ;
			bSame &= !OldHole->bHit[i] || OldHole->Found[i] < InTopZ;
		}
		if (bSame)
		{
			if (bOutHit) *bOutHit = (Hits >= 2);
			return HeightCacheLocal::Median3(Seen);
		}
	}

	float Found[3];
	FGroundHeights::FHoles Holes;
	Holes.From = InFromZ;
	bool bAllHit = true;
	int32 HitCount = 0;
	float MaxHit = -1e30f;
	if (InWorld)
	{
		const FCollisionObjectQueryParams ObjParams(ECC_WorldStatic);
		const FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(SharedHeight), true);
		for (int32 RayIdx = 0; RayIdx < 3; ++RayIdx)
		{
			FHitResult Hit;
			const double PX = double(InCellX) * 100.0 + double(HeightCacheLocal::SampleOffsets[RayIdx].X);
			const double PY = double(InCellY) * 100.0 + double(HeightCacheLocal::SampleOffsets[RayIdx].Y);
			const bool bHit = InWorld->LineTraceSingleByObjectType(Hit, FVector(PX, PY, double(InTopZ)), FVector(PX, PY, -1200.0), ObjParams, QueryParams);
			Found[RayIdx] = bHit ? float(Hit.ImpactPoint.Z) : InFromZ;
			Holes.Found[RayIdx] = Found[RayIdx];
			Holes.bHit[RayIdx] = bHit;
			if (bHit)
			{
				++HitCount;
				if (Found[RayIdx] > MaxHit) MaxHit = Found[RayIdx];
			}
			else
			{
				bAllHit = false;
			}
		}
	}
	else
	{
		Found[0] = Found[1] = Found[2] = InFromZ;
		bAllHit = false;
	}
	const float Mid = HeightCacheLocal::Median3(Found);
	if (bOutHit) *bOutHit = (HitCount >= 2);
	if (bAllHit)
	{
		StoreSparseLevels(InCellX, InCellY, InLevel, InTopZ, Mid, MaxHit);
	}
	else
	{
		SparseHoles.Add(Key, Holes);
	}
	return Mid;
}

float FHeightCache::SampleCell(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InFromZ, bool* bOutHit, bool* bOutSeeded, bool bInUpToGround) const
{
	AssertNoParallelReaders();
	const int32 Level = LevelOf(InFromZ);
	const float TopZ = TopOfLevel(Level);
	const int32 BIdx = BaseIndex(InCellX, InCellY);
	// The same way out of a mountain where a square metre has several levels: with nothing at all below, the lowest ground above counts.
	const auto UpToGround = [&](float InSampledZ)
	{
		if (!bInUpToGround) return InSampledZ;
		const FGroundHeights::FHoles* Hole = SparseHoles.Find(PackSparseKey(InCellX, InCellY, Level));
		if (!Hole || Hole->bHit[0] || Hole->bHit[1] || Hole->bHit[2]) return InSampledZ;
		// Every level is only traced the first time. Where the sky finds nothing either, beyond the edge of the map, there's no ground to go to.
		const int32 SkyLevel = LevelOf(MaxProvenFromZ(SkyTop));
		bool bGround = false;
		if (Level < SkyLevel) SampleSparse(InWorld, InCellX, InCellY, float(SkyLevel) * LevelStepCm, SkyLevel, TopOfLevel(SkyLevel), &bGround);
		for (int32 Above = Level + 1; bGround && Above <= SkyLevel; ++Above)
		{
			bool bHere = false;
			const float FoundZ = SampleSparse(InWorld, InCellX, InCellY, float(Above) * LevelStepCm, Above, TopOfLevel(Above), &bHere);
			if (bHere) return FoundZ;
		}
		return InSampledZ;
	};

	if (BIdx != INDEX_NONE)
	{
		FCell& CellRef = Base[BIdx];
		// Fast O(1) hit on a single-surface cell (covers ~98%+ of all queries).
		if (CellRef.Z != UnknownZ && CellRef.Z != MultiZ)
		{
			if (InFromZ >= CellRef.Z - MinBelowBaseCm && InFromZ < CellRef.ClearTop)
			{
				if (bOutHit) *bOutHit = true;
				if (bOutSeeded) *bOutSeeded = (BaseSeeded[BIdx] != 0);
				return CellRef.Z;
			}
			// From inside a mountain there is often nothing further down. That's no second surface: the cell keeps its ground for everybody else.
			const bool bBelow = InFromZ < CellRef.Z - MinBelowBaseCm;
			const uint64 HoleKey = PackSparseKey(InCellX, InCellY, Level);
			if (const FGroundHeights::FHoles* Old = bBelow ? SparseHoles.Find(HoleKey) : nullptr; Old && !Old->bHit[0] && !Old->bHit[1] && !Old->bHit[2])
			{
				if (bOutHit) *bOutHit = false;
				if (bOutSeeded) *bOutSeeded = false;
				return bInUpToGround ? CellRef.Z : InFromZ;
			}
			bool bAllHit = false;
			int32 HitCount = 0;
			float MaxHit = -1e30f;
			const float TracedMid = TraceCellExact(InWorld, InCellX, InCellY, TopZ, InFromZ, bAllHit, HitCount, MaxHit);
			if (bOutHit) *bOutHit = (HitCount >= 2);
			if (bOutSeeded) *bOutSeeded = false;

			if (bBelow && HitCount == 0)
			{
				// The rays started at the top of this level, so nobody on it finds anything.
				FGroundHeights::FHoles Nothing;
				Nothing.From = TopZ;
				SparseHoles.Add(HoleKey, Nothing);
				return bInUpToGround ? CellRef.Z : InFromZ;
			}
			if (bAllHit && FMath::Abs(TracedMid - CellRef.Z) <= 4.f && MaxHit <= TracedMid + 5.f)
			{
				// Proven empty air up to TopZ: update to exact traced Z and widen ClearTop with zero boundary dead zone!
				CellRef.Z = TracedMid;
				BaseSeeded[BIdx] = 0;
				const float ProvenFromZ = MaxProvenFromZ(TopZ);
				if (ProvenFromZ > CellRef.ClearTop) CellRef.ClearTop = ProvenFromZ;
				return TracedMid;
			}
			// Genuine second surface (bridge/roof/overhang) or void below an overhang -> promote this cell to multi-level!
			PromoteToMulti(InWorld, InCellX, InCellY, CellRef.Z, CellRef.ClearTop, BaseSeeded[BIdx] != 0, Level, TopZ, TracedMid, MaxHit, bAllHit);
			return TracedMid;
		}
		if (CellRef.Z == UnknownZ)
		{
			bool bAllHit = false;
			int32 HitCount = 0;
			float MaxHit = -1e30f;
			const float TracedMid = TraceCellExact(InWorld, InCellX, InCellY, TopZ, InFromZ, bAllHit, HitCount, MaxHit);
			if (bOutHit) *bOutHit = (HitCount >= 2);
			if (bOutSeeded) *bOutSeeded = false;

			if (bAllHit && MaxHit <= TopZ)
			{
				CellRef.Z = TracedMid;
				CellRef.ClearTop = FMath::Max(TracedMid, MaxProvenFromZ(TopZ));
				BaseSeeded[BIdx] = 0;
				return TracedMid;
			}
			CellRef.Z = MultiZ;
			CellRef.ClearTop = -1e30f;
			return UpToGround(SampleSparse(InWorld, InCellX, InCellY, InFromZ, Level, TopZ, bOutHit));
		}
	}

	if (bOutSeeded) *bOutSeeded = false;
	return UpToGround(SampleSparse(InWorld, InCellX, InCellY, InFromZ, Level, TopZ, bOutHit));
}

void FHeightCache::WarmStep(const UWorld* InWorld, bool bCalmFrame, int32 InMaxCells)
{
	if (!bCalmFrame || InMaxCells <= 0) return;
	WarmParallel(InWorld, 1.0, InMaxCells);
}

void FHeightCache::WarmParallel(const UWorld* InWorld, double InBudgetSec, int32 InMaxCellsPerFrame)
{
	AssertNoParallelReaders();
	if (!bEnabled || !InWorld || InMaxCellsPerFrame <= 0 || Base.IsEmpty() || BaseW <= 0) return;
	if (WarmCursor >= WarmQueue.Num())
	{
		if (!WarmQueue.IsEmpty()) WarmQueue.Empty();
		return;
	}
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Heights_Warm);

	struct FWarmItem
	{
		int32 BIdx = INDEX_NONE;
		int32 CX = 0;
		int32 CY = 0;
		float MidZ = 0.f;
		float MaxHit = -1e30f;
		bool bAllHit = false;
	};

	const double StartSec = FPlatformTime::Seconds();
	const float ProvenSkyFromZ = MaxProvenFromZ(SkyTop);
	const int32 SkyLevel = LevelOf(ProvenSkyFromZ);
	constexpr int32 BatchSize = 128;

	TArray<FWarmItem> Batch;
	Batch.Reserve(BatchSize);
	int32 TotalTraced = 0;

	while (WarmCursor < WarmQueue.Num() && TotalTraced < InMaxCellsPerFrame)
	{
		if (TotalTraced > 0 && InBudgetSec > 0.0 && (FPlatformTime::Seconds() - StartSec) >= InBudgetSec)
		{
			break;
		}
		Batch.Reset();
		const int32 TargetCount = FMath::Min(BatchSize, InMaxCellsPerFrame - TotalTraced);
		while (WarmCursor < WarmQueue.Num() && Batch.Num() < TargetCount)
		{
			const int32 BIdx = WarmQueue[WarmCursor++];
			if (!Base.IsValidIndex(BIdx)) continue;
			const FCell& CellRef = Base[BIdx];
			if (CellRef.Z == MultiZ || (CellRef.Z != UnknownZ && CellRef.ClearTop >= ProvenSkyFromZ - 200.f)) continue;
			FWarmItem Item;
			Item.BIdx = BIdx;
			Item.CX = BaseMinX + (BIdx % BaseW);
			Item.CY = BaseMinY + (BIdx / BaseW);
			Batch.Add(Item);
		}
		if (Batch.IsEmpty()) break;

		// Read-only static-scene line traces run in parallel across worker threads; zero cache writes here.
		ParallelFor(Batch.Num(), [&](int32 ItemIdx)
		{
			FWarmItem& Item = Batch[ItemIdx];
			int32 HitCount = 0;
			Item.MidZ = TraceCellExact(InWorld, Item.CX, Item.CY, SkyTop, -1200.f, Item.bAllHit, HitCount, Item.MaxHit);
		});

		// Commit all writes sequentially on the game thread after ParallelFor completes.
		for (const FWarmItem& Item : Batch)
		{
			if (!Item.bAllHit) continue;
			FCell& CellRef = Base[Item.BIdx];
			if (CellRef.Z == UnknownZ)
			{
				CellRef.Z = Item.MidZ;
				CellRef.ClearTop = FMath::Max(Item.MidZ, ProvenSkyFromZ);
				BaseSeeded[Item.BIdx] = 0;
			}
			else if (CellRef.Z != MultiZ && FMath::Abs(Item.MidZ - CellRef.Z) <= 4.f && Item.MaxHit <= Item.MidZ + 5.f)
			{
				CellRef.Z = Item.MidZ;
				CellRef.ClearTop = FMath::Max(CellRef.ClearTop, ProvenSkyFromZ);
				BaseSeeded[Item.BIdx] = 0;
			}
			else if (CellRef.Z != MultiZ)
			{
				// Discovered an upper bridge/roof/deck above the WalkGrid ground floor: split cleanly to multi-level!
				PromoteToMulti(InWorld, Item.CX, Item.CY, CellRef.Z, CellRef.ClearTop, BaseSeeded[Item.BIdx] != 0, SkyLevel, SkyTop, Item.MidZ, Item.MaxHit, true);
			}
		}
		TotalTraced += Batch.Num();
	}

	if (WarmCursor >= WarmQueue.Num()) WarmQueue.Empty();
}

void FHeightCache::SampleQuad(const UWorld* InWorld, const FVector2f& InAt, float InFromZ,
	float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy, bool bInUpToGround) const
{
	const float GridX = InAt.X * 0.01f;
	const float GridY = InAt.Y * 0.01f;
	const int32 CellI = FMath::FloorToInt(GridX);
	const int32 CellJ = FMath::FloorToInt(GridY);
	OutFx = GridX - float(CellI);
	OutFy = GridY - float(CellJ);

	const int32 RelX = CellI - BaseMinX;
	const int32 RelY = CellJ - BaseMinY;
	if (BaseW > 1 && BaseH > 1 && uint32(RelX) < uint32(BaseW - 1) && uint32(RelY) < uint32(BaseH - 1))
	{
		const FCell* Row0 = Base.GetData() + RelY * BaseW + RelX;
		const FCell* Row1 = Row0 + BaseW;
		const FCell& C00 = Row0[0];
		const FCell& C10 = Row0[1];
		const FCell& C01 = Row1[0];
		const FCell& C11 = Row1[1];
		const auto FastOk = [InFromZ](const FCell& C)
		{
			return C.Z != UnknownZ && C.Z != MultiZ && InFromZ >= C.Z - MinBelowBaseCm && InFromZ < C.ClearTop;
		};
		if (FastOk(C00) && FastOk(C10) && FastOk(C01) && FastOk(C11))
		{
			OutH00 = C00.Z;
			OutH10 = C10.Z;
			OutH01 = C01.Z;
			OutH11 = C11.Z;
			return;
		}
	}

	OutH00 = SampleCell(InWorld, CellI, CellJ, InFromZ, nullptr, nullptr, bInUpToGround);
	OutH10 = SampleCell(InWorld, CellI + 1, CellJ, InFromZ, nullptr, nullptr, bInUpToGround);
	OutH01 = SampleCell(InWorld, CellI, CellJ + 1, InFromZ, nullptr, nullptr, bInUpToGround);
	OutH11 = SampleCell(InWorld, CellI + 1, CellJ + 1, InFromZ, nullptr, nullptr, bInUpToGround);
}

float FHeightCache::Height(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, bool bBed, bool bInUpToGround) const
{
	float H00, H10, H01, H11, FracX, FracY;
	SampleQuad(InWorld, InAt, InFromZ, H00, H10, H01, H11, FracX, FracY, bInUpToGround);
	const float Bed = FMath::BiLerp(H00, H10, H01, H11, FracX, FracY);
	return bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
}

float FHeightCache::HeightAndSlope(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, FQuat& OutSlope, bool bBed) const
{
	float H00, H10, H01, H11, FracX, FracY;
	SampleQuad(InWorld, InAt, InFromZ, H00, H10, H01, H11, FracX, FracY);
	const float Bed = FMath::BiLerp(H00, H10, H01, H11, FracX, FracY);
	const float Ground = bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
	if (!bBed)
	{
		H00 = FMath::Max(H00, AMovingWater::SwimZ);
		H10 = FMath::Max(H10, AMovingWater::SwimZ);
		H01 = FMath::Max(H01, AMovingWater::SwimZ);
		H11 = FMath::Max(H11, AMovingWater::SwimZ);
	}
	const float SlopeX = FMath::Lerp(H10 - H00, H11 - H01, FracY);
	const float SlopeY = FMath::Lerp(H01 - H00, H11 - H10, FracX);
	if (FMath::Abs(SlopeX) > 125.f || FMath::Abs(SlopeY) > 125.f)
	{
		OutSlope = FQuat::Identity;
	}
	else
	{
		const FVector UpVec = FVector(-SlopeX, -SlopeY, 100.f).GetSafeNormal();
		OutSlope = FQuat(-UpVec.Y, UpVec.X, 0.0, 1.0 + UpVec.Z).GetNormalized();
	}
	return Ground;
}

bool FHeightCache::TrySurface(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, float& OutZ, bool* bOutUneven) const
{
	// Compensate the (+10, +22) cm centroid of SampleOffsets[3] so point splashes sit flush on sloped ground.
	const FVector2f CompAt = InAt - HeightCacheLocal::SurfaceOffsetComp;
	const float GridX = CompAt.X * 0.01f;
	const float GridY = CompAt.Y * 0.01f;
	const int32 CellI = FMath::FloorToInt(GridX);
	const int32 CellJ = FMath::FloorToInt(GridY);
	const float FracX = GridX - float(CellI);
	const float FracY = GridY - float(CellJ);

	bool bH00 = false, bH10 = false, bH01 = false, bH11 = false;
	const float H00 = SampleCell(InWorld, CellI, CellJ, InFromZ, &bH00);
	const float H10 = SampleCell(InWorld, CellI + 1, CellJ, InFromZ, &bH10);
	const float H01 = SampleCell(InWorld, CellI, CellJ + 1, InFromZ, &bH01);
	const float H11 = SampleCell(InWorld, CellI + 1, CellJ + 1, InFromZ, &bH11);
	if (!bH00 && !bH10 && !bH01 && !bH11) return false;
	OutZ = FMath::BiLerp(H00, H10, H01, H11, FracX, FracY);
	if (bOutUneven) *bOutUneven = FMath::Max(FMath::Max(H00, H10), FMath::Max(H01, H11)) - FMath::Min(FMath::Min(H00, H10), FMath::Min(H01, H11)) > UnevenCm;
	return true;
}

FHeightCache::FSeedCheck FHeightCache::CheckSeeds(const UWorld* InWorld, const FRoadMap& InMap) const
{
	FSeedCheck Out;
	if (!InWorld || Base.IsEmpty()) return Out;
	TArray<uint8> NearRoad;
	NearRoad.Init(0, Base.Num());
	for (const FRoad& Road : InMap.Roads)
	{
		for (const FVector2f& P : Road.Points)
		{
			const int32 MidX = FMath::FloorToInt(P.X * 0.01f);
			const int32 MidY = FMath::FloorToInt(P.Y * 0.01f);
			for (int32 dy = -3; dy <= 3; ++dy)
			{
				for (int32 dx = -3; dx <= 3; ++dx)
				{
					const int32 RoadIdx = BaseIndex(MidX + dx, MidY + dy);
					if (RoadIdx != INDEX_NONE) NearRoad[RoadIdx] = 1;
				}
			}
		}
	}
	for (int32 BIdx = 0; BIdx < Base.Num(); ++BIdx)
	{
		if (!BaseSeeded[BIdx]) continue;
		const int32 CX = BaseMinX + (BIdx % BaseW);
		const int32 CY = BaseMinY + (BIdx / BaseW);
		const float SeedZ = Base[BIdx].Z;
		if (FVector2f::DistSquared(FVector2f(float(CX) * 100.f, float(CY) * 100.f), InMap.Tank) <= FMath::Square(TankRingCm - 100.f)) ++Out.NearTank;
		bool bAllHit = false;
		int32 HitCount = 0;
		float MaxHit = -1e30f;
		const float RealZ = TraceCellExact(InWorld, CX, CY, TopOfLevel(LevelOf(SeedZ)), SeedZ, bAllHit, HitCount, MaxHit);
		if (!bAllHit) continue;
		++Out.Checked;
		const float Diff = FMath::Abs(RealZ - SeedZ);
		if (Diff > Out.WorstCm) Out.WorstCm = Diff;
		if (Diff > 5.f)
		{
			++Out.Over5Cm;
			if (NearRoad[BIdx]) ++Out.Over5CmOnRoads;
		}
	}
	return Out;
}

int32 FHeightCache::CountRaised(const UWorld* InWorld, const FVector2f& InCenter, float InRadiusCm, float InMoreThanCm, float& OutMostCm) const
{
	OutMostCm = 0.f;
	int32 Raised = 0;
	if (!InWorld) return 0;
	for (int32 BIdx = 0; BIdx < Base.Num(); ++BIdx)
	{
		const FCell& CellRef = Base[BIdx];
		if (CellRef.Z == UnknownZ || CellRef.Z == MultiZ) continue;
		const int32 CX = BaseMinX + (BIdx % BaseW);
		const int32 CY = BaseMinY + (BIdx / BaseW);
		if (FVector2f::DistSquared(FVector2f(float(CX) * 100.f, float(CY) * 100.f), InCenter) > FMath::Square(InRadiusCm)) continue;
		bool bAllHit = false;
		int32 HitCount = 0;
		float MaxHit = -1e30f;
		const float SkyZ = TraceCellExact(InWorld, CX, CY, SkyTop, -1200.f, bAllHit, HitCount, MaxHit);
		if (!bAllHit || CellRef.Z - SkyZ <= InMoreThanCm) continue;
		++Raised;
		if (CellRef.Z - SkyZ > OutMostCm) OutMostCm = CellRef.Z - SkyZ;
	}
	return Raised;
}

size_t FHeightCache::MemoryBytes() const
{
	return size_t(Base.Num()) * sizeof(FCell)
		+ size_t(BaseSeeded.Num()) * sizeof(uint8)
		+ size_t(WarmQueue.Num()) * sizeof(int32)
		+ size_t(SparseCells.Num()) * (sizeof(uint64) + sizeof(float) + 12)
		+ size_t(SparseHoles.Num()) * (sizeof(uint64) + sizeof(FGroundHeights::FHoles) + 12);
}

FHeightCache::FStats FHeightCache::Stats() const
{
	FStats Out;
	Out.BaseCells = Base.Num();
	Out.WarmPending = FMath::Max(0, WarmQueue.Num() - WarmCursor);
	Out.SparseCellCount = SparseCells.Num();
	Out.SparseHoleCount = SparseHoles.Num();
	for (int32 i = 0; i < Base.Num(); ++i)
	{
		if (Base[i].Z == MultiZ) ++Out.MultiCells;
		else if (Base[i].Z != UnknownZ)
		{
			if (BaseSeeded.IsValidIndex(i) && BaseSeeded[i]) ++Out.SeededCells;
			else ++Out.TracedBaseCells;
		}
	}
	Out.Bytes = MemoryBytes();
	return Out;
}

FHeightCache::FMissReasons FHeightCache::MissReasons() const
{
	FMissReasons Out;
	Out.Unknown = MissUnknown.load(std::memory_order_relaxed);
	Out.AboveClear = MissAboveClear.load(std::memory_order_relaxed);
	Out.BelowBase = MissBelowBase.load(std::memory_order_relaxed);
	Out.MultiNoLevel = MissMultiNoLevel.load(std::memory_order_relaxed);
	Out.MultiHole = MissMultiHole.load(std::memory_order_relaxed);
	Out.OutsideBase = MissOutsideBase.load(std::memory_order_relaxed);
	return Out;
}

void FHeightCache::ResetMissReasons() const
{
	MissUnknown.store(0, std::memory_order_relaxed);
	MissAboveClear.store(0, std::memory_order_relaxed);
	MissBelowBase.store(0, std::memory_order_relaxed);
	MissMultiNoLevel.store(0, std::memory_order_relaxed);
	MissMultiHole.store(0, std::memory_order_relaxed);
	MissOutsideBase.store(0, std::memory_order_relaxed);
}

FHeightCache::FTestReport FHeightCache::RunAccuracyTest(UWorld* InWorld, ARoundGame* InRound, int32 InNumRandom, int32 InSeed)
{
	FTestReport Report;
	if (!InWorld || !InRound || !InRound->Crowd()) return Report;

	Report.MapName = InRound->MapName();
	const ACrowd& CrowdRef = *InRound->Crowd();
	const FWalkGrid& GridRef = CrowdRef.Grid;
	const FRoadMap& MapRef = InRound->Map();

	// Build an isolated fresh cache seeded from the walking grid, then run a realistic batch of calm-frame warms.
	FHeightCache TestCache;
	TestCache.Setup(GridRef, MapRef);
	{
		const FSeedCheck Seeds = TestCache.CheckSeeds(InWorld, MapRef);
		Report.SeedsChecked = Seeds.Checked;
		Report.SeedsOver5Cm = Seeds.Over5Cm;
		Report.SeedsOver5CmOnRoads = Seeds.Over5CmOnRoads;
		Report.SeedsNearTank = Seeds.NearTank;
		Report.SeedWorstCm = Seeds.WorstCm;
	}
	TestCache.WarmStep(InWorld, true, 512);

	struct FProbe
	{
		FString Category;
		FVector2f At;
		float FromZ = 0.f;
		bool bBed = true;
		bool bCrowdCompare = false;
	};
	TArray<FProbe> Probes;
	Probes.Reserve(InNumRandom * 2 + 4096);

	FRandomStream Rng(InSeed);
	const float MinX = GridRef.IsLoaded() ? GridRef.OriginX() : -30000.f;
	const float MaxX = GridRef.IsLoaded() ? (GridRef.OriginX() + float(GridRef.Width()) * GridRef.CellSize()) : 30000.f;
	const float MinY = GridRef.IsLoaded() ? -(GridRef.OriginY() + float(GridRef.Height()) * GridRef.CellSize()) : -30000.f;
	const float MaxY = GridRef.IsLoaded() ? -GridRef.OriginY() : 30000.f;

	// 1. Random spots across the whole map (including 15 m outside edges), at ground level and elevated shadow/flyer levels.
	for (int32 i = 0; i < InNumRandom; ++i)
	{
		const float Rx = Rng.FRandRange(MinX - 1500.f, MaxX + 1500.f);
		const float Ry = Rng.FRandRange(MinY - 1500.f, MaxY + 1500.f);
		const FVector2f Pt(Rx, Ry);
		const bool bIn = GridRef.IsInside(Pt);
		const float GridZ = bIn ? GridRef.HeightAt(Pt) : 3000.f;
		Probes.Add({ bIn ? TEXT("random_ground") : TEXT("random_edge_out"), Pt, GridZ, false, bIn });
		if ((i & 3) == 0)
		{
			Probes.Add({ TEXT("random_shadow"), Pt, GridZ + 220.f, false, false });
		}
		if ((i & 7) == 0)
		{
			Probes.Add({ TEXT("random_high"), Pt, 3500.f, true, false });
		}
	}

	// 2. Roads: landings/ship starts (first 20 m), ramps/steep stretches, bridges (above and below), and road sides.
	for (const FRoad& Road : MapRef.Roads)
	{
		const int32 Len = Road.Points.Num();
		for (int32 Step = 0; Step < Len; Step += 3)
		{
			const FVector2f P = Road.Points[Step];
			const float GZ = GridRef.IsInside(P) ? GridRef.HeightAt(P) : Road.StartZ * 100.f;
			const bool bLanding = (Step <= 20);
			const float NeighZ = (Step + 3 < Len && GridRef.IsInside(Road.Points[Step + 3])) ? GridRef.HeightAt(Road.Points[Step + 3]) : GZ;
			const bool bRamp = FMath::Abs(NeighZ - GZ) > 45.f;
			const FString Cat = bLanding ? TEXT("landing_ship") : (bRamp ? TEXT("ramp") : TEXT("road"));
			Probes.Add({ Cat, P, GZ, false, true });
			Probes.Add({ Cat + TEXT("_side"), Road.At(float(Step), 300.f), GZ, false, true });
			if (GZ > 400.f)
			{
				Probes.Add({ TEXT("under_bridge"), P, GZ - 380.f, true, false });
			}
		}
	}

	// 3. Map edges (inside and outside the 4 perimeter borders).
	for (float T = 0.f; T <= 1.f; T += 0.01f)
	{
		const float X = FMath::Lerp(MinX, MaxX, T);
		const float Y = FMath::Lerp(MinY, MaxY, T);
		const FVector2f EdgePts[8] = {
			{ X, MinY + 300.f }, { X, MinY - 800.f },
			{ X, MaxY - 300.f }, { X, MaxY + 800.f },
			{ MinX + 300.f, Y }, { MinX - 800.f, Y },
			{ MaxX - 300.f, Y }, { MaxX + 800.f, Y },
		};
		for (int32 e = 0; e < 8; ++e)
		{
			const float GZ = GridRef.IsInside(EdgePts[e]) ? GridRef.HeightAt(EdgePts[e]) : 2500.f;
			Probes.Add({ TEXT("edge"), EdgePts[e], GZ, false, false });
		}
	}

	// 4. Tower sites and water tank ring.
	for (const FTowerSite& Site : MapRef.Sites)
	{
		const FVector2f SFlat(float(Site.Where.X), float(Site.Where.Y));
		Probes.Add({ TEXT("tower_site"), SFlat, float(Site.Where.Z) + 150.f, false, false });
	}
	for (int32 a = 0; a < 24; ++a)
	{
		const float Ang = float(a) * (2.f * PI / 24.f);
		for (const float Rad : { 400.f, 1000.f, 1500.f })
		{
			const FVector2f Pt = MapRef.Tank + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Rad;
			const float GZ = GridRef.IsInside(Pt) ? GridRef.HeightAt(Pt) : 2000.f;
			Probes.Add({ TEXT("tank_ring"), Pt, GZ, false, true });
		}
	}

	const auto ExactQuadHeight = [InWorld](const FVector2f& AtPt, float TopZ, float FallbackZ, bool bBed, float* OutCornerSpanCm = nullptr) -> float
	{
		const float GX = AtPt.X * 0.01f;
		const float GY = AtPt.Y * 0.01f;
		const int32 CI = FMath::FloorToInt(GX);
		const int32 CJ = FMath::FloorToInt(GY);
		const float FX = GX - float(CI);
		const float FY = GY - float(CJ);
		bool bAll = false;
		int32 Hits = 0;
		float MaxH = 0.f;
		const float Q00 = TraceCellExact(InWorld, CI, CJ, TopZ, FallbackZ, bAll, Hits, MaxH);
		const float Q10 = TraceCellExact(InWorld, CI + 1, CJ, TopZ, FallbackZ, bAll, Hits, MaxH);
		const float Q01 = TraceCellExact(InWorld, CI, CJ + 1, TopZ, FallbackZ, bAll, Hits, MaxH);
		const float Q11 = TraceCellExact(InWorld, CI + 1, CJ + 1, TopZ, FallbackZ, bAll, Hits, MaxH);
		if (OutCornerSpanCm)
		{
			const float MinQ = FMath::Min(FMath::Min(Q00, Q10), FMath::Min(Q01, Q11));
			const float MaxQ = FMath::Max(FMath::Max(Q00, Q10), FMath::Max(Q01, Q11));
			*OutCornerSpanCm = MaxQ - MinQ;
		}
		const float Bed = FMath::BiLerp(Q00, Q10, Q01, Q11, FX, FY);
		return bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
	};

	TArray<float> AllDiffs;
	AllDiffs.Reserve(Probes.Num());

	for (const FProbe& P : Probes)
	{
		const int32 Lvl = LevelOf(P.FromZ);
		const float TopZ = TopOfLevel(Lvl);

		const int32 CI = FMath::FloorToInt(P.At.X * 0.01f);
		const int32 CJ = FMath::FloorToInt(P.At.Y * 0.01f);
		bool bAnySeeded = false;
		for (int32 dj = 0; dj <= 1; ++dj)
		{
			for (int32 di = 0; di <= 1; ++di)
			{
				const int32 BIdx = TestCache.BaseIndex(CI + di, CJ + dj);
				if (BIdx != INDEX_NONE && TestCache.BaseSeeded[BIdx] != 0) bAnySeeded = true;
			}
		}

		float CornerSpanCm = 0.f;
		const float NewZ = TestCache.Height(InWorld, P.At, P.FromZ, P.bBed);
		const float RefZ = ExactQuadHeight(P.At, TopZ, P.FromZ, P.bBed, &CornerSpanCm);

		// Exclude non-walkable steep rock cliffs (> 1 m vertical drop across a 1 m cell, e.g. Tuff_05 walls)
		// where nobody can walk or build and adjacent 2 m height levels clip different ledges of the cliff face.
		if (GridRef.IsLoaded() && !GridRef.CanWalk(P.At) && CornerSpanCm > 100.f)
		{
			++Report.SkippedSteepCliffs;
			continue;
		}

		const float Diff = FMath::Abs(NewZ - RefZ);

		++Report.TotalSpots;
		if (bAnySeeded) ++Report.SeededHits; else ++Report.TracedHits;
		AllDiffs.Add(Diff);
		if (Diff > Report.MaxDiffCm) Report.MaxDiffCm = Diff;
		if (Diff > 5.f)
		{
			++Report.Over5Cm;
			Report.WorstDiffs.Add({ P.Category, P.At, P.FromZ, RefZ, NewZ, Diff, bAnySeeded });
		}

		if (P.bCrowdCompare)
		{
			const float OldCrowdZ = ExactQuadHeight(P.At, P.FromZ + 300.f, P.FromZ, false);
			const float CrowdDiff = FMath::Abs(NewZ - OldCrowdZ);
			++Report.CrowdSpots;
			if (CrowdDiff > Report.CrowdMaxDiffCm) Report.CrowdMaxDiffCm = CrowdDiff;
			if (CrowdDiff > 5.f)
			{
				++Report.CrowdOver5Cm;
				Report.OldCrowdDiffs.Add({ P.Category, P.At, P.FromZ, OldCrowdZ, NewZ, CrowdDiff, bAnySeeded });
			}
		}
	}

	// 5. Splash ground check (StripFx::Standing cache path vs raw StripFoot single raycast on walkable spots).
	const ASea* Sea = ASea::Get(InWorld);
	const double SeaZ = Sea ? Sea->GetActorLocation().Z : 0.0;
	for (int32 s = 0; s < 500; ++s)
	{
		const float Rx = Rng.FRandRange(MinX, MaxX);
		const float Ry = Rng.FRandRange(MinY, MaxY);
		const FVector2f Pt(Rx, Ry);
		if (GridRef.IsLoaded() && !GridRef.CanWalk(Pt)) continue;
		const float BaseZ = TestCache.Height(InWorld, Pt, GridRef.IsInside(Pt) ? GridRef.HeightAt(Pt) : 2000.f, true);
		const FVector At(double(Pt.X), double(Pt.Y), double(BaseZ) + 60.0);

		FHitResult RawHit;
		bool bRawFound = InWorld->LineTraceSingleByObjectType(RawHit, At + FVector(0, 0, 100), At - FVector(0, 0, 250),
			FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(StripFoot), false));
		const bool bRawHit = bRawFound;
		double RawFootZ = bRawFound ? RawHit.ImpactPoint.Z : At.Z;
		if (Sea && FMath::Abs(At.Z - SeaZ) < 250.0 && (!bRawFound || SeaZ > RawFootZ)) { RawFootZ = SeaZ; bRawFound = true; }

		// The same as StripFx::Standing: the map where the ground is even, a ray where it isn't.
		float CacheSurfZ = 0.f;
		bool bUneven = false;
		bool bCacheFound = TestCache.TrySurface(InWorld, Pt, float(At.Z), CacheSurfZ, &bUneven);
		if (bCacheFound ? (bUneven || CacheSurfZ < float(At.Z) - 250.f || CacheSurfZ > float(At.Z) + 100.f) : float(At.Z) - 250.f < DeepestCm)
		{
			bCacheFound = bRawHit;
			CacheSurfZ = bRawHit ? float(RawHit.ImpactPoint.Z) : 0.f;
		}
		double CacheFootZ = bCacheFound ? double(CacheSurfZ) : At.Z;
		if (Sea && FMath::Abs(At.Z - SeaZ) < 250.0 && (!bCacheFound || SeaZ > CacheFootZ)) { CacheFootZ = SeaZ; bCacheFound = true; }

		const float SplashDiff = float(FMath::Abs(CacheFootZ - RawFootZ));
		++Report.SplashSpots;
		if (SplashDiff > Report.SplashMaxDiffCm) Report.SplashMaxDiffCm = SplashDiff;
		if (SplashDiff > 5.f) ++Report.SplashOver5Cm;
	}

	if (!AllDiffs.IsEmpty())
	{
		AllDiffs.Sort();
		Report.P99DiffCm = AllDiffs[FMath::Clamp(FMath::FloorToInt(float(AllDiffs.Num()) * 0.99f), 0, AllDiffs.Num() - 1)];
	}
	Report.WorstDiffs.Sort([](const FDiffRecord& A, const FDiffRecord& B) { return A.DiffCm > B.DiffCm; });
	if (Report.WorstDiffs.Num() > 40) Report.WorstDiffs.SetNum(40);
	Report.OldCrowdDiffs.Sort([](const FDiffRecord& A, const FDiffRecord& B) { return A.DiffCm > B.DiffCm; });
	if (Report.OldCrowdDiffs.Num() > 20) Report.OldCrowdDiffs.SetNum(20);
	Report.CacheStats = TestCache.Stats();
	return Report;
}
