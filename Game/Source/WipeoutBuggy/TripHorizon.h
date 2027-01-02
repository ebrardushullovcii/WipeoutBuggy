#pragma once

#include "EndlessLand.h"

class AActor;
class UMaterialInstanceDynamic;
class UPrimitiveComponent;

/**
 * What lies behind the land: the far mountains, buttes and wrecks of the map it comes from, and the sea around it. Lines of data/trip_horizon.csv.
 * It goes along with the car and is never reached. At a border one sinks away while the next one rises.
 */
class FTripHorizon
{
public:
	FTripHorizon(AActor& InOwner, TSharedPtr<const FEndlessLand> InLand);
	void Follow(const FVector& Car, float Dt, const FVector& SunDir, const FLinearColor& SunColor);
	void Change(TSharedPtr<const FEndlessLand> To) { Land = To; bFresh = true; }

private:
	struct FPiece
	{
		int32 Zone = 0;
		float Z = 0.f;
		bool bSea = false;
		TWeakObjectPtr<UPrimitiveComponent> Shape;
	};
	AActor& Owner;
	TSharedPtr<const FEndlessLand> Land;
	TArray<FPiece> Pieces;
	/** How much of each land's horizon is up. */
	TArray<float> Up;
	TWeakObjectPtr<UMaterialInstanceDynamic> Water;
	FVector SunWas = FVector::ZeroVector;
	bool bFresh = true;
};
