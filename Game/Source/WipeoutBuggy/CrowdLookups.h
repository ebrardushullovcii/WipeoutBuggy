#pragma once

#include "CoreMinimal.h"

/** Who stands in which square, rebuilt twice a step. Three flat lists instead of a map of lists, so looking into a square costs next to nothing. */
template <int32 StepCm = 300, int32 MinShelves = 1024>
struct FCrowdCells
{
	static constexpr float Step = float(StepCm);
	static int32 Of(float V) { return FMath::FloorToInt(V / Step); }

	void Reset() { Who.Reset(); Where.Reset(); First.Reset(); }

	/** Take(i, Out) says whether number i counts, and where it stands. */
	template <class F> void Fill(int32 Count, F&& Take)
	{
		const int32 Want = FMath::RoundUpToPowerOfTwo(FMath::Max(Count * 2, MinShelves));
		Mask = Want - 1;
		First.Reset(); First.SetNumZeroed(Want + 1);
		Put.Reset();
		for (int32 i = 0; i < Count; ++i)
		{
			FVector2f At;
			if (!Take(i, At)) continue;
			const FIntPoint Cell(Of(At.X), Of(At.Y));
			Put.Add({ Cell, i });
			++First[Shelf(Cell.X, Cell.Y) + 1];
		}
		for (int32 i = 0; i < Want; ++i) First[i + 1] += First[i];
		Who.SetNumUninitialized(Put.Num()); Where.SetNumUninitialized(Put.Num());
		Next.Reset(); Next.Append(First.GetData(), Want);
		// In order, so whoever comes first in the crowd also comes first in the square.
		for (const FPut& P : Put) { const int32 Slot = Next[Shelf(P.Cell.X, P.Cell.Y)]++; Who[Slot] = P.Index; Where[Slot] = P.Cell; }
	}

	template <class F> void In(int32 X, int32 Y, F&& Do) const
	{
		if (Who.IsEmpty()) return;
		const int32 S = Shelf(X, Y);
		for (int32 k = First[S], End = First[S + 1]; k < End; ++k) if (Where[k].X == X && Where[k].Y == Y) Do(Who[k]);
	}

private:
	struct FPut { FIntPoint Cell; int32 Index; };
	/** Squares in a column lie side by side. Different ones can share a shelf, that's why everybody keeps their square. */
	int32 Shelf(int32 X, int32 Y) const { return int32((uint32(X) * 0x9E3779B1u >> 8) + uint32(Y)) & Mask; }
	int32 Mask = 0;
	TArray<int32> First, Next, Who;
	TArray<FIntPoint> Where;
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
	void Add(int32 X, int32 Y, float Height)
	{
		const int32 BX = (X >> 6) + Half, BY = (Y >> 6) + Half;
		if (uint32(BX) >= Side || uint32(BY) >= Side) return; // two kilometres out
		if (Blocks.IsEmpty()) Blocks.SetNum(Side * Side);
		TArray<float>& B = Blocks[BX * Side + BY];
		if (B.IsEmpty()) B.Init(Unknown, 64 * 64);
		B[(X & 63) * 64 + (Y & 63)] = Height;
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
