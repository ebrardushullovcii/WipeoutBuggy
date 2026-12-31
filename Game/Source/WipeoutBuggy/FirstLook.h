#pragma once

#include "CoreMinimal.h"

class AActor;
class UStaticMesh;

/**
 * A level's pictures come in small and grow while the first pictures are already shown: Unreal looks at a thirtieth of them per picture and then still has to read them.
 * A car is grey that long, its weapons too, and a sign on it is blank. This asks for them at once, in the two places where nobody is driving yet.
 */
struct FFirstLook
{
	/** From the F1 menu. Off: pictures grow when Unreal gets to them, as before. */
	static inline bool bOn = true;
	/** The same for merged towers, from the moment two towers can become one, so their signs can be read at once. */
	static inline bool bMerged = true;
	/** The loading screen waits at most this long for them. */
	static inline float MostSeconds = 1.5f;
	/** The last time behind a loading screen: how long it took, and how many were still on their way when it gave up. */
	static inline float LastMs = 0.f;
	static inline int32 LastLeft = 0;

	/** Everything this actor shows right now gets its pictures at full size for a while, starting in this picture instead of some picture later. Doesn't wait. */
	static void Wear(const AActor& Who, float Seconds = 12.f);
	/** The same for a model that isn't shown yet. */
	static void Wear(const UStaticMesh& Model, float Seconds);
	/** Behind a loading screen, once the level has shown a picture: everything in view gets the size it needs from here, and the game waits for it. Returns the seconds it took. */
	static double Behind(const FString& Where);
	/** How many of the pictures this actor wears are still smaller than they can be. For tests and the log. */
	static int32 Small(const AActor& Who);
};
