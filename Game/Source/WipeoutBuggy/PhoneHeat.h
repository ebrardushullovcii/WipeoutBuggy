#pragma once

#include "CoreMinimal.h"

/**
 * Keeps a phone cool. It asks the phone how warm it is and whether it saves power, and then draws fewer dots, fewer specks and fewer surfers, and when it's hot fewer pictures a second.
 * It gets easier at once when the phone warms up, in small steps nobody sees, and richer again only after a cool minute.
 * In menus, in the pause and in the building view 30 pictures a second are enough.
 *
 * Only on an iPhone, or on a PC with -PhoneHeat. Everywhere else nothing here does anything.
 *   Settings > Picture, "Battery and heat"   Cool, Balanced or Best picture
 *   F1, "Battery and heat"                   what it does right now, and a pretend warm or hot phone
 *   -PhoneWarm=2                             the same from the command line: 0 cool, 1 warm, 2 hot
 */
struct FPhoneHeat
{
	enum class EWant : int32 { Cool, Balanced, Best };
	/** What a phone draws. The first one is the richest. */
	struct FStep { const TCHAR* Name; float Dots; int32 Specks, Surfers, Pictures; };
	static constexpr int32 Num = 4;
	static FStep Steps[Num];

	static bool On();
	static void Choose(EWant To);
	/** The step it is on right now. */
	static int32 Now();
	/** Later groups wait on the ship while this many are alive. */
	static int32 Surfers();
	/** 0 cool, 1 warm, 2 hot, as the phone says or as F1 pretends. */
	static int32 Warm();
	/** Below 0 the phone itself says it. */
	static inline int32 Pretend = -1;
	static inline int32 IdlePictures = 30;
	/** Seconds the phone has to stay cooler before the picture gets richer again. */
	static inline float Patience = 60.f;
	static FString Summary();
};

/** Sizes for a screen that is held at arm's length. Only what is drawn: who gets hit, and from where, stays the same. 1 everywhere but on a phone. */
struct FPhoneLook
{
	static inline float Surfers = 1.f, Bosses = 1.f, Loot = 1.f, Camera = 1.f;
};
