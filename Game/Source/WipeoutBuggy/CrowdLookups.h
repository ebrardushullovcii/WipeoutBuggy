#pragma once

#include "CoreMinimal.h"

/** Who stands in which square, rebuilt twice a step. Three flat lists instead of a map of lists, so looking into a square costs next to nothing. */
template <int32 StepCm = 300, int32 MinShelves = 1024, int32 ShelfDiv = 1>
struct FCrowdCells
{
	static constexpr float Step = float(StepCm);
	static int32 Of(float V) { return FMath::FloorToInt(V / Step); }

	void Reset() { Entries.Reset(); First.Reset(); }

	/** Take(i, Out) says whether number i counts, and where it stands. */
	template <class F> void Fill(int32 Count, F&& Take)
	{
		if (!Count) { Reset(); return; }
		const int32 Scaled = ShelfDiv > 1 ? (Count * 2) / ShelfDiv : Count * 2;
		const int32 Want = FMath::RoundUpToPowerOfTwo(FMath::Max(Scaled, MinShelves));
		Mask = Want - 1;
		First.SetNumUninitialized(Want + 1, EAllowShrinking::No);
		int32* FirstPtr = First.GetData();
		FMemory::Memzero(FirstPtr, (Want + 1) * sizeof(int32));
		Put.SetNumUninitialized(Count, EAllowShrinking::No);
		FPut* PutPtr = Put.GetData();
		int32 Used = 0;
		for (int32 i = 0; i < Count; ++i)
		{
			FVector2f At;
			if (!Take(i, At)) continue;
			const int32 CX = Of(At.X), CY = Of(At.Y);
			const int32 S = Shelf(CX, CY);
			PutPtr[Used++] = { Pack(CX, CY), i, S };
			++FirstPtr[S + 1];
		}
		// First[s + 1] starts as the insertion cursor for shelf s. Filling in
		// crowd order advances it to the end of s, which is the start of s + 1.
		int32 Sum = 0;
		for (int32 i = 1; i <= Want; ++i)
		{
			const int32 C = FirstPtr[i];
			FirstPtr[i] = Sum;
			Sum += C;
		}
		Entries.SetNumUninitialized(Used, EAllowShrinking::No);
		FEntry* EntryPtr = Entries.GetData();
		// In order, so whoever comes first in the crowd also comes first in the square.
		for (int32 i = 0; i < Used; ++i)
		{
			const FPut& P = PutPtr[i];
			const int32 Slot = FirstPtr[P.Shelf + 1]++;
			EntryPtr[Slot] = { P.Key, P.Index };
		}
	}

	int32 NumEntries() const { return Entries.Num(); }
	int32 EntryIndex(int32 Slot) const { return Entries[Slot].Index; }

	template <class F> void InSlots(int32 X, int32 Y, F&& Do) const
	{
		if (Entries.IsEmpty()) return;
		const int32 S = Shelf(X, Y);
		const int32* FirstPtr = First.GetData();
		const int32 End = FirstPtr[S + 1];
		int32 k = FirstPtr[S];
		if (k == End) return;
		const uint64 Key = Pack(X, Y);
		const FEntry* EntryPtr = Entries.GetData();
		for (; k < End; ++k) if (EntryPtr[k].Key == Key) Do(k);
	}

	template <class F> void In(int32 X, int32 Y, F&& Do) const
	{
		if (Entries.IsEmpty()) return;
		const int32 S = Shelf(X, Y);
		const int32* FirstPtr = First.GetData();
		const int32 End = FirstPtr[S + 1];
		int32 k = FirstPtr[S];
		if (k == End) return;
		const uint64 Key = Pack(X, Y);
		const FEntry* EntryPtr = Entries.GetData();
		for (; k < End; ++k) if (EntryPtr[k].Key == Key) Do(EntryPtr[k].Index);
	}

	template <class F> bool InUntil(int32 X, int32 Y, F&& Do) const
	{
		if (Entries.IsEmpty()) return false;
		const int32 S = Shelf(X, Y);
		const int32* FirstPtr = First.GetData();
		const int32 End = FirstPtr[S + 1];
		int32 k = FirstPtr[S];
		if (k == End) return false;
		const uint64 Key = Pack(X, Y);
		const FEntry* EntryPtr = Entries.GetData();
		for (; k < End; ++k) if (EntryPtr[k].Key == Key && Do(EntryPtr[k].Index)) return true;
		return false;
	}

private:
	struct FPut { uint64 Key; int32 Index; int32 Shelf; };
	struct FEntry { uint64 Key; int32 Index; };
	static uint64 Pack(int32 X, int32 Y) { return (uint64(uint32(X)) << 32) | uint64(uint32(Y)); }
	/** Squares in a column lie side by side. Different ones can share a shelf, that's why everybody keeps their square. */
	int32 Shelf(int32 X, int32 Y) const { return int32((uint32(X) * 0x9E3779B1u >> 8) + uint32(Y)) & Mask; }
	int32 Mask = 0;
	TArray<int32> First;
	TArray<FEntry> Entries;
	TArray<FPut> Put;
};

/** The ground's height once per metre. Kept in blocks of 64 x 64 m that appear when somebody walks there. */
struct FGroundHeights
{
	/** What three looks down found from one height, for places where at least one of them found nothing. */
	struct FHoles { float From = 0.f, Found[3] = {}; bool bHit[3] = {}; };

	/** None where nobody has looked yet. */
	const float* Find(int32 X, int32 Y) const
	{
		const int32 BX = (X >> 6) + Half, BY = (Y >> 6) + Half;
		if (uint32(BX) >= Side || uint32(BY) >= Side || Blocks.IsEmpty()) return nullptr;
		const TArray<float>& B = Blocks[BX * Side + BY];
		if (B.IsEmpty()) return nullptr;
		const float* H = &B[(X & 63) * 64 + (Y & 63)];
		return *H == Unknown ? nullptr : H;
	}
	/** Fast-path bilinear quad lookup when all four corners are already cached in one block (or across a border). */
	bool FindQuad(int32 X, int32 Y, float& H00, float& H10, float& H01, float& H11) const
	{
		const int32 LX = X & 63, LY = Y & 63;
		if (LX < 63 && LY < 63)
		{
			const int32 BX = (X >> 6) + Half, BY = (Y >> 6) + Half;
			if (uint32(BX) >= Side || uint32(BY) >= Side || Blocks.IsEmpty()) return false;
			const TArray<float>& B = Blocks[BX * Side + BY];
			if (B.IsEmpty()) return false;
			const float* Base = B.GetData() + LX * 64 + LY;
			H00 = Base[0]; H01 = Base[1]; H10 = Base[64]; H11 = Base[65];
			return H00 != Unknown && H10 != Unknown && H01 != Unknown && H11 != Unknown;
		}
		const float* P00 = Find(X, Y);
		const float* P10 = P00 ? Find(X + 1, Y) : nullptr;
		const float* P01 = P10 ? Find(X, Y + 1) : nullptr;
		const float* P11 = P01 ? Find(X + 1, Y + 1) : nullptr;
		if (!P11) return false;
		H00 = *P00; H10 = *P10; H01 = *P01; H11 = *P11;
		return true;
	}
	void Add(int32 X, int32 Y, float Height)
	{
		const int32 BX = (X >> 6) + Half, BY = (Y >> 6) + Half;
		if (uint32(BX) >= Side || uint32(BY) >= Side) return; // two kilometres out
		if (Blocks.IsEmpty()) Blocks.SetNum(Side * Side);
		TArray<float>& B = Blocks[BX * Side + BY];
		if (B.IsEmpty()) B.Init(Unknown, 64 * 64);
		B[(X & 63) * 64 + (Y & 63)] = Height;
	}
	void ClearCell(int32 X, int32 Y)
	{
		Holes.Remove(FIntPoint(X, Y));
		const int32 BX = (X >> 6) + Half, BY = (Y >> 6) + Half;
		if (uint32(BX) >= Side || uint32(BY) >= Side || Blocks.IsEmpty()) return;
		TArray<float>& B = Blocks[BX * Side + BY];
		if (!B.IsEmpty()) B[(X & 63) * 64 + (Y & 63)] = Unknown;
	}
	void Reset()
	{
		Blocks.Reset();
		Holes.Reset();
	}
	int32 BlockCount() const
	{
		int32 Count = 0;
		for (const TArray<float>& B : Blocks) if (!B.IsEmpty()) ++Count;
		return Count;
	}
	size_t MemoryBytes() const
	{
		size_t Bytes = size_t(Blocks.Num()) * sizeof(TArray<float>);
		for (const TArray<float>& B : Blocks) Bytes += size_t(B.Num()) * sizeof(float);
		Bytes += size_t(Holes.Num()) * (sizeof(FIntPoint) + sizeof(FHoles) + 16);
		return Bytes;
	}
	TMap<FIntPoint, FHoles> Holes;

private:
	static constexpr uint32 Side = 64;
	static constexpr int32 Half = 32;
	static constexpr float Unknown = 1e30f;
	TArray<TArray<float>> Blocks;
};

/** Cached geometry of one tower for walking surfers so they never scan every tower or touch merged-tower tables. */
struct FTowerSnap
{
	int32 Index = INDEX_NONE;
	FVector2f Middle = FVector2f::ZeroVector;
	FVector2f Axis = FVector2f(1.f, 0.f);
	float BaseRoom = 560.f;
	bool bLong = false;
	bool bBlocks = true;
	bool bTargetable = true;
};

/** One tower standing within 20 m of a road, for TowerBeside(). */
struct FRoadTower
{
	int32 Index = INDEX_NONE;
	float Along = 0.f;
};

/** Flat 10 m buckets along each road, rebuilt on demand so rolling and bowling waves skip surfers far away. */
struct FRoadBuckets
{
	static constexpr float Step = 10.f;

	void Reset() { RoadStart.Reset(); RoadBins.Reset(); First.Reset(); Next.Reset(); Who.Reset(); Put.Reset(); }

	template <class FBinCount, class F> void Fill(int32 NumRoads, FBinCount&& BinsFor, int32 Count, F&& Take)
	{
		RoadStart.SetNumUninitialized(NumRoads);
		RoadBins.SetNumUninitialized(NumRoads);
		int32 TotalBins = 0;
		for (int32 r = 0; r < NumRoads; ++r)
		{
			RoadStart[r] = TotalBins;
			RoadBins[r] = FMath::Max(BinsFor(r), 1);
			TotalBins += RoadBins[r];
		}
		First.Reset(); First.SetNumZeroed(TotalBins + 1);
		Put.Reset();
		if (TotalBins == 0) { Who.Reset(); return; }
		for (int32 i = 0; i < Count; ++i)
		{
			int32 Road = 0; float Along = 0.f;
			if (!Take(i, Road, Along)) continue;
			if (Road < 0 || Road >= NumRoads) continue;
			const int32 Bin = RoadStart[Road] + FMath::Clamp(FMath::FloorToInt(Along / Step), 0, RoadBins[Road] - 1);
			Put.Add({ Bin, i });
			++First[Bin + 1];
		}
		for (int32 i = 0; i < TotalBins; ++i) First[i + 1] += First[i];
		Who.SetNumUninitialized(Put.Num());
		Next.Reset(); Next.Append(First.GetData(), TotalBins);
		for (const FPut& P : Put) Who[Next[P.Bin]++] = P.Index;
	}

	template <class F> void In(int32 Road, float MinAlong, float MaxAlong, F&& Do) const
	{
		if (Who.IsEmpty() || !RoadStart.IsValidIndex(Road) || MinAlong > MaxAlong) return;
		const int32 Base = RoadStart[Road], Bins = RoadBins[Road];
		const int32 B0 = FMath::Clamp(FMath::FloorToInt(MinAlong / Step), 0, Bins - 1);
		const int32 B1 = FMath::Clamp(FMath::FloorToInt(MaxAlong / Step), 0, Bins - 1);
		for (int32 k = First[Base + B0], End = First[Base + B1 + 1]; k < End; ++k) Do(Who[k]);
	}

private:
	struct FPut { int32 Bin; int32 Index; };
	TArray<int32> RoadStart, RoadBins, First, Next, Who;
	TArray<FPut> Put;
};
