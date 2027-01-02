#pragma once

#include "CoreMinimal.h"

/**
 * Where a brand new buggy gets to from the tank and back, without a boost and without a jump, and where something that lies there is easy to fetch.
 * FWalkGrid only knows where surfers walk, and they also come over railings and up ramps where no car ever gets.
 * Read from data/reach-<map>.bin.gz, which the real game measures with its own collision: see "Car ground" in data/README.md.
 * All places going in and out are in the game's own axes, in cm.
 */
class FCarGround
{
public:
	/** Good is part of Main, and Main of Drives. */
	static constexpr uint8 Drives = 1, Good = 2, Main = 4;
	static constexpr uint16 None = MAX_uint16;

	bool Load(FName Map);
	bool IsLoaded() const { return W > 0; }
	/** A car gets here somehow, also steeply or through a narrow gap. */
	bool CanDrive(const FVector2f& At) const { const int32 i = Of(At); return i != INDEX_NONE && (Kind[i] & Drives); }
	/** A new car gets here easily, and it isn't one of the gangways on which surfers land or the outside of a railing. */
	bool IsMain(const FVector2f& At) const { const int32 i = Of(At); return i != INDEX_NONE && (Kind[i] & Main); }
	/** Something that lies here is easy to fetch: there is room all around, and it isn't steep, deep or close to the border. */
	bool IsGood(const FVector2f& At) const { const int32 i = Of(At); return i != INDEX_NONE && (Kind[i] & Good); }
	/** Metres to drive from the tank. Negative where no car gets. */
	float Far(const FVector2f& At) const { const int32 i = Of(At); return i == INDEX_NONE || Way[i] == None ? -1.f : float(Way[i]); }
	/** The good place closest to this one, also from far outside of the map. Ok: whether a place may be taken right now. Home: how much farther it may lie for each metre that it is closer to the tank. */
	bool Nearest(const FVector2f& At, FVector2f& Out, TFunctionRef<bool(const FVector2f&)> Ok, float Home = 0.f) const;
	/** On the dam the lake runs dry during a round. Only what is above the water and connected with the tank right now counts as good. Height: the ground at a place, in cm. */
	void UseWater(float Water, TFunctionRef<float(const FVector2f&)> Height);
	/** Good at the lowest water, and dry and connected right now. */
	bool IsOpen(const FVector2f& At) const { const int32 i = Of(At); return i != INDEX_NONE && (Kind[i] & Good) && (Open.IsEmpty() || Open[i]); }
	int32 Count(uint8 What) const { int32 N = 0; for (const uint8 K : Kind) N += (K & What) != 0; return N; }
	float Farthest() const { uint16 Most = 0; for (int32 i = 0; i < Way.Num(); ++i) if (Kind[i] & Good) Most = FMath::Max(Most, Way[i]); return Most; }

	// Written by the test that measures it
	bool Save(const FString& File) const;
	int32 Of(const FVector2f& At) const
	{
		const int32 X = FMath::FloorToInt((At.X - X0) / Cell), Y = FMath::FloorToInt((At.Y - Y0) / Cell);
		return X < 0 || Y < 0 || X >= W || Y >= H ? INDEX_NONE : Y * W + X;
	}
	FVector2f Middle(int32 i) const { return FVector2f(X0 + (i % W + 0.5f) * Cell, Y0 + (i / W + 0.5f) * Cell); }
	int32 W = 0, H = 0;
	float Cell = 200.f, X0 = 0.f, Y0 = 0.f;
	TArray<uint8> Kind, Open;
	/** Metres to drive from the tank. */
	TArray<uint16> Way;
};
