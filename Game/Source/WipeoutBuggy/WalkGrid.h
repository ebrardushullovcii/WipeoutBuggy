#pragma once

#include "CoreMinimal.h"
#include "Tasks/Task.h"

/**
 * Where surfers can walk on a map, and how far every place is from the water tank. Whoever wants to get there only has to step to lower numbers.
 * Read from data/ground-<map>.bin.gz, see "Walking grids" in data/README.md. All places going in and out are in the game's own axes, in cm.
 */
class FWalkGrid
{
public:
	/** Ways into the tank, spread around it on a ring. Surfers pick one, so they come from all sides. */
	static constexpr int32 Gates = 16;
	/** At this distance from its gate somebody turns towards the tank, in metres. */
	static constexpr float GateNear = 14.f;
	static constexpr uint16 None = MAX_uint16;

	~FWalkGrid() { Wait(); }
	bool Load(FName Map, const FVector2f& InTank);
	/** Switch layouts without reallocating cells. The gate worker owns copies of its inputs, so its handle follows its grid. */
	void SwapWith(FWalkGrid& Other);
	bool IsLoaded() const { return Fine.W > 0 && Stages.Num() > 0; }
	/** On some maps the water falls with the waves. Works out the ways to the gates again when it does, on another thread. */
	void UseWave(int32 Wave);
	/** Picks up finished ways. Call it once per step, before anyone walks. */
	void Update();
	bool HasGates() const { return Ways.IsValid(); }
	/** Changes whenever the ways do. */
	const void* Version() const { return Ways.Get(); }

	bool CanWalk(const FVector2f& At) const;
	bool IsInside(const FVector2f& At) const { return Fine.Of(At) != INDEX_NONE; }
	/** Single-lookup walkability + ground height check (avoids calling Of() twice). */
	FORCEINLINE bool SampleWalk(const FVector2f& At, float& OutZ) const
	{
		const int32 i = Fine.Of(At);
		if (i == INDEX_NONE || !Fine.Dry.IsValidIndex(i) || !Fine.Dry[i]) return false;
		OutZ = Fine.Z[i];
		return true;
	}
	/** How high the water stands right now, in cm. */
	float Water() const { return Stages.IsValidIndex(Now) ? Stages[Now].Water : -1e6f; }
	/** How high the ground is, in cm. Zero outside of the map. */
	float HeightAt(const FVector2f& At) const { const int32 i = Fine.Of(At); return i == INDEX_NONE ? 0.f : Fine.Z[i]; }
	/** Metres to walk from here to the tank. Negative where there's no way. */
	float Left(const FVector2f& At) const;
	/** Metres to walk to a gate. Negative where there's no way. */
	float LeftTo(int32 Gate, const FVector2f& At) const;
	/** The direction to walk from here: to the gate, or to the tank for a gate below zero. Smoothed, so nobody walks in zigzags. Zero when there's no way. */
	FVector2f Way(int32 Gate, const FVector2f& At) const;
	/** For whoever is stuck: towards the middle of the lowest square next to this one. That one can always be reached. */
	FVector2f Escape(int32 Gate, const FVector2f& At) const;
	/** The closest place from which a way leads to the tank, at most Reach cm away. For whoever ended up in the water or behind a fence. */
	bool Nearest(const FVector2f& At, float Reach, FVector2f& Out) const;
	FVector2f GateAt(int32 Gate) const { return Ways ? Ways->At[Gate] : Tank; }
	/** How long the longest way on the map is, in metres. */
	float Longest() const { return Farthest; }

	// ---- read-only grid geometry accessors for FHeightCache pre-seeding
	int32 Width() const { return Fine.W; }
	int32 Height() const { return Fine.H; }
	float CellSize() const { return Fine.Cell; }
	float OriginX() const { return Fine.X0; }
	float OriginY() const { return Fine.Y0; }
	const TArray<int16>& HeightCells() const { return Fine.Z; }
	const TArray<uint8>& BlockedCells() const { return Solid; }
	bool ReachableCell(int32 CellIdx) const
	{
		if (Stages.IsEmpty()) return false;
		const TArray<uint16>& LowStage = Stages.Last().Far;
		return LowStage.IsValidIndex(CellIdx) && LowStage[CellIdx] != None;
	}

private:
	struct FLayer
	{
		int32 W = 0, H = 0;
		float Cell = 100.f, X0 = 0.f, Y0 = 0.f; // in the map's axes: Y points the other way than in the game
		TArray<int16> Z;
		TArray<uint8> Dry;

		FORCEINLINE int32 Of(const FVector2f& At) const
		{
			const int32 X = FMath::FloorToInt((At.X - X0) / Cell), Y = FMath::FloorToInt((-At.Y - Y0) / Cell);
			return X < 0 || Y < 0 || X >= W || Y >= H ? INDEX_NONE : Y * W + X;
		}
		FVector2f Middle(int32 i) const;
		bool Linked(int32 A, int32 B, float Long) const { return Dry[A] && Dry[B] && FMath::Abs(Z[A] - Z[B]) <= FMath::Max(0.84f * Long, 35.f); }
		/** Every neighbour that can be reached from a cell without cutting a corner. */
		template <class F> void Around(int32 i, F&& Do) const;
		/** Walking distances to these cells, in units of 10 cm. */
		TArray<uint16> Spread(const TArray<int32>& Seeds) const;
		FVector2f Down(const TArray<uint16>& Far, const FVector2f& At) const;
		FVector2f Lowest(const TArray<uint16>& Far, const FVector2f& At) const;
	};
	struct FStage { int32 FromWave = 0; float Water = 0.f; TArray<uint16> Far; };
	struct FWays { FLayer Rough; TArray<uint16> Far[Gates]; FVector2f At[Gates]; };

	void Dry(int32 Stage);
	static TSharedPtr<FWays> FindWays(const FLayer& From, const FVector2f& Tank);
	void Wait() { if (Work.IsValid()) Work.Wait(); }

	FLayer Fine;
	TArray<uint8> Solid;
	TArray<FStage> Stages;
	int32 Now = INDEX_NONE;
	FVector2f Tank = FVector2f::ZeroVector;
	float Farthest = 0.f;
	TSharedPtr<FWays> Ways;
	UE::Tasks::TTask<TSharedPtr<FWays>> Work;
};
