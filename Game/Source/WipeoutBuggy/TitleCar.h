#pragma once

#include "CoreMinimal.h"
#include "SignKit.h"

/**
 * The car on the title: rendered pictures of the real model, in layers. The ground with its shadow and puddle and the water behind the car, the car itself, and the
 * water in front of it. Only the car's layer moves, so the water stays in the world. art/screens/work/title-alive.py renders it, title-alive-pack.py packs it.
 */
class FTitleCar
{
public:
	/** False if its pictures aren't there. Then the title draws the still picture. */
	static bool Ready();
	/** Take one picture per chosen pair and angle, never render a second world view every frame. */
	void Prepare(class UWorld* World, FName Car, FName Driver, bool bSide);
	/** A picture of the same car with something more on it, such as Road Trip's decorations, and from another side. */
	struct FDress
	{
		/** Says what is different. A new one takes a new picture. */
		FName Key;
		TFunction<void(class ABuggyPawn&, class FPropArt&)> Wear;
		FRotator View = FRotator(-10, 149, 0);
		/** The middle of the picture, seen from the car, in cm, and how much farther away the camera is than for the car alone. */
		FVector Middle = FVector(0, 0, 38);
		float Farther = 1.f;
	};
	void Prepare(class UWorld* World, FName Car, FName Driver, const FDress& Dress);
	bool DrawPair(const Sign::FPainter& P, FVector2f Feet, FVector2f Room, bool bSide = false, bool bShadow = false) const;
	FVector2f PairSize(FVector2f Room, bool bSide) const;
	/** Once per picture. When bCalm it stands still. */
	void Step(double Now, bool bCalm);
	/** Jumps higher, right away in the air and otherwise as soon as it has ducked, and lands with a bigger splash. */
	void Honk() { bWants = true; }
	/** Pic and Z are the background's corner and scale. Go is 0 to 1 while it charges at the camera after Play, below zero before. */
	void Paint(Sign::FPainter& P, FVector2f Pic, float Z, float Go, const TCHAR* Vehicle) const;

	// F1, page "Title screen"
	static inline bool bTryHonk = false;
	static inline float Speed = 1.f, HonkHeight = .66f, HonkSplash = 1.5f;

private:
	TSharedPtr<struct FMenuVehicle> Pair;
	/** Where it is in its loop, in seconds. */
	float At = -1.f;
	double Last = 0;
	bool bWants = false;
	/** The honk's push: from here to there in the loop, on top of the normal jump. */
	float HighFrom = -1.f, HighTo = -1.f;
	/** Seconds since it landed from a honk. */
	float Splash = -1.f;
};
