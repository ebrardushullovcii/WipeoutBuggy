#pragma once

#include "TripHorizon.h"

class AActor;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;

/** The sun, the sky, the haze and the clouds of one land, a line of data/trip_light.csv. The same numbers as the map it comes from. */
struct FTripSky
{
	float Sun = 6.f, Sky = 1.7f, Haze = .004f, Exposure = .2f, Warmth = 6500.f, Tint = 0.f, Saturation = 1.f, Power = .5f, MiddleAt = .5f;
	FVector Dir = FVector(.5, -.3, -.8);
	FLinearColor SunColor, SkyColor, Bounce, Horizon, Middle, Top, HazeColor;
	/** Which clouds hang there, or -1 for none, and how much of the night sky there is. */
	int32 Clouds = 0;
	float Night = 0.f;
};

/** Every land of the Road Trip has the light of its own map, and one turns into the next while you drive over the border. */
class FTripLight
{
public:
	FTripLight(AActor& InOwner, TSharedPtr<const FEndlessLand> InLand);
	void Follow(const FVector& Car, float Dt);
	/** Another land from one picture to the next, sky and clouds and all. */
	void Change(TSharedPtr<const FEndlessLand> To) { Land = To; Horizon.Change(To); Was = FVector2D(1e12, 1e12); Seen = FLinearColor(-1.f, -1.f, -1.f); Rest = Full = 0.f; bFresh = true; }
	/** Which way the sunlight goes, and its colour, for the sparkle on the water. */
	const FVector& SunDir() const { return Shown.Dir; }
	const FLinearColor& SunColor() const { return Shown.SunColor; }

private:
	FTripSky At(const FVector2D& Place) const;
	void Show(const FTripSky& S);
	void ShowClouds(const FVector& Car, int32 Kind, float Dt);

	AActor& Owner;
	TSharedPtr<const FEndlessLand> Land;
	FTripHorizon Horizon;
	TArray<FTripSky> Skies;
	FTripSky Shown;
	TWeakObjectPtr<AActor> Dome, SunLight, SkyLight, Fog, Volume;
	TWeakObjectPtr<UMaterialInstanceDynamic> Paint;
	TArray<TWeakObjectPtr<UInstancedStaticMeshComponent>> Clouds;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Night;
	/** The sky the sky light last looked at. */
	FLinearColor Seen = FLinearColor(-1.f, -1.f, -1.f);
	FVector2D Was = FVector2D(1e12, 1e12);
	float Rest = 0.f, Full = 0.f, Drift = 0.f;
	int32 Kind = -1, Settings = -1;
	bool bFresh = true;
};
