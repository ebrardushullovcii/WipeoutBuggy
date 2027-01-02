#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * The version of each save file, and how a file from before becomes one of today. Every save file has a "version" number.
 *
 * A file only needs a new version when an old one can no longer be read as it is. A new field never does: whoever reads it takes its usual value when it's missing.
 * When it does, add one line to List() in SaveSteps.cpp with the file's name, the new version and what changes. FSafeFile does the rest, for every kind of file:
 * - An older file is copied to <Name>.before-v<new>-<date>.json first. Then it goes through all steps from its own version on, one after the other.
 * - A file from a newer version of the game is copied to <Name>.from-newer-<date>.json once, and read as well as possible. Its number stays, so the newer game knows it again.
 */
struct FSaveSteps
{
	struct FStep { const TCHAR* File; int32 To; void (*Do)(FJsonObject& Root); };
	/** In the order they happened. */
	static TArray<FStep>& List();
	/** What today's game writes. */
	static int32 Now(const FString& File);
	static int32 Of(const FJsonObject& Root);
	/** Brings it up to today. True when something changed. */
	static bool Lift(const FString& File, FJsonObject& Root);
};
