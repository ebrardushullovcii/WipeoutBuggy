#pragma once

#include "CoreMinimal.h"

class AActor;
class UInstancedStaticMeshComponent;
class UStaticMesh;

/**
 * The water at the foot of the Tsunami's waves. Their models end in a steep plain skirt that was meant to stay under the ground. A wave is up to 35 metres deep
 * and lies on the ground under its middle, so on a slope the skirt stood in the open as a blue box, with cut ends.
 * This is the water that runs down over it: it swells over the foot, falls outwards in round lobes and gets lighter on the way, all around the wave and its two ends.
 * The ground hides whatever isn't needed. The shapes are made here in code, once, and wear the wave's own picture on the towers' plain water (M_AtlasWater).
 * FPropArt draws one with every BigWave, BigWaveEnd and FloWave, in the same place and size, so the calm view and the camera treat both as one thing.
 */
class FWaveFoot
{
public:
	/** The foot for this piece, ready to be drawn. Null for everything that isn't one of these waves. */
	static UInstancedStaticMeshComponent* Make(AActor* Owner, FName Piece, const UStaticMesh* Wave, bool bPrevTransforms);
	/** A roll of foam, 100 cm long along X and as thick as Thick, for the line where the water meets the ground. */
	static UInstancedStaticMeshComponent* MakeRoll(AActor* Owner);
	static constexpr float Thick = 84.f;
	/**
	 * A piece of the closed wave around the car, without anybody on it: one RingParts-th of a ring with a radius of RingWide, 100 cm high. It casts no shadow, like the Big One.
	 * It stands like FloWave: its place is the ground under its middle, and the car is at +Y. Scale X and Y with the ring and Z with the wave's height.
	 */
	static UInstancedStaticMeshComponent* MakeRing(AActor* Owner);
	static constexpr int32 RingParts = 20;
	static constexpr float RingWide = 1000.f;
	/** The wave is this high at size 1, in cm. Everything about the foot is measured in it. */
	static constexpr float Unit = 330.f;
	/** Around an end the wave's foot is half an ellipse: this far along the wave, in cm at size 1, and FootOut units to its front and back. */
	static constexpr float EndLong = 960.f, FootOut = 1.05f;
	/** How far from the wave's middle line the water's surface is, when the ground lies Down below the wave's foot. Both in units. */
	static float OutAt(float Down);
	/** How deep it reaches, in units. */
	static float Deepest();

	/** F1: all of it. Off, the waves look as they did before. */
	static inline bool bOn = true;
	/** F1: how thick the foam is where the Big One meets the ground. 0 leaves it out. */
	static inline float Foam = 1.f;
};
