#pragma once

#include "CoreMinimal.h"

/**
 * Storm grid's round effect: a tower with nobody around shoots out of another tower, through the lightning wool.
 * The weapon picks the way out, the towers ask for it in ATowerActor::Think, see docs/merge-effects.md.
 */
struct FPluggedIn
{
	/** Seconds a shot needs through the wool. The pop in storm_lump comes at that moment. */
	static constexpr float Travel = 0.62f;
	struct FLump { int32 From = INDEX_NONE, To = INDEX_NONE; };

	/** Out of which tower each idle one shoots right now. */
	static inline TMap<int32, int32> Exits;
	/** Shots that have just gone in. The weapon takes them from here to show them. */
	static inline TArray<FLump> Sent;
	static inline float DamageShare = 1.f;

	static int32 ExitOf(int32 Tower) { const int32* To = Exits.Find(Tower); return To ? *To : INDEX_NONE; }
	/** Where the shots of this tower come from. */
	static int32 Through(int32 Tower) { const int32* To = Exits.Find(Tower); return To ? *To : Tower; }
	static float ShareOf(int32 Tower) { return Exits.Contains(Tower) ? DamageShare : 1.f; }
	static void Unplug() { Exits.Reset(); Sent.Reset(); }
};
