#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * What the graphics card has to draw, model by model: how many of each are really shown, how many triangles that makes, and how small they are on the screen.
 * It counts by itself, so it says the same on every computer, with or without a graphics card. Starts with -SpeedPieces next to -SpeedTest=...,
 * and writes Saved/SpeedTests/<tag>-<scene>-pieces.csv, the most triangles first.
 * -SpeedPicture=<file.png> also saves one picture early in the scene. With -SpeedPair=<switch>+<switch> it stops the world there instead and saves
 * one picture per choice of each switch, then ends the game, so nothing but the switch is different between them.
 */
struct FSpeedPieces
{
	static bool Wanted();
	static void Begin();
	/** Once per measured picture. It only looks at every tenth one. */
	static void Sample(UWorld* World);
	static void End(const FString& Tag, const FString& Scene);

private:
	static void Picture(UWorld* World, const FString& Shot);
	struct FRow { FString Kind; int32 Triangles = 0, Sections = 0; double Shown = 0., Drawn = 0., Shadow = 0., Pixels = 0.; };
	static inline TMap<FString, FRow> Rows;
	static inline int32 Frames = 0, Samples = 0;
};
