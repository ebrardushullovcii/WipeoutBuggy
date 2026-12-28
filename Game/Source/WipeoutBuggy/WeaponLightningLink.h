#pragma once

#include "CoreMinimal.h"

/** What the lightning link tells the rest of the game, and how it looks. */
struct FLinkLook
{
	/** Where each wire holds on to its tower right now, on the ground. The sign for newcomers waits for the first one. FWeaponTells takes it back. */
	static inline TArray<FVector> Feet;
	/** F1: one kind of lightning for all wires, crooked and flickering. Off, every tower has a wire of its own color, as before. */
	static inline bool bElectric = true;
	/** F1: how thick that lightning is, next to its usual size. */
	static inline float Wide = 1.f;
	/** F1: a bolt jumps from the wire to everybody it hits, and a flash runs from the cat to the tower with every shock. */
	static inline bool bStrikes = true;
	/** F1: a merged tower counts as one and is held at its nearer half. Off, it took up to three wires, one of them to its empty middle. */
	static inline bool bMergedOnce = true;
};
