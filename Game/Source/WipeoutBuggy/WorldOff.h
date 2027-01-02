#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FSlateBrush;

/**
 * What nobody sees isn't drawn. While a page covers the world, Unreal's whole 3D world renderer rests,
 * and on a phone translucent overlays (pause, chest cards, results, race pause, race finish) sit over a
 * single captured still of the world instead of re-rendering the 3D scene every frame.
 *
 * Stateless by design: nobody holds a sticky off-switch that a closing page can forget to clear.
 * Inspect(World) derives the exact desired mode fresh from the pages that are really open in World
 * right now, and Update(World) runs on menu/race transitions as well as right before every viewport draw.
 */
struct FWorldOff
{
	enum class EMode : uint8 { Live, Opaque, StillSharp, StillSoft };

	/** True on iPhone or when phone mode (-PhoneHeat / -Fingers) is active. */
	static bool Enabled();
	/** Derives what the world renderer should do right now from the pages actually open in World. */
	static EMode Inspect(UWorld* World);
	/** Re-evaluates Inspect(World), captures or drops the still if needed, and applies bDisableWorldRendering. */
	static void Update(UWorld* World = nullptr);
	/** Re-syncs after a live F1 toggle. */
	static void Sync(UWorld* World = nullptr) { Update(World); }
	/** Called on iOS deactivate/background/reactivate so CaptureScene never runs in the background. */
	static void SetBackground(bool bInBackground);
	/** True while the app is deactivated or in the background. */
	static bool IsBackgrounded();
	/** A level ends or starts loading: drop any still and restore live world rendering. */
	static void Reset();

	/** True while the 3D world is currently turned off (opaque page or captured still). */
	static bool Is();
	/** True while a captured still picture is covering the disabled 3D world. */
	static bool HasStill();
	/** True while the active still cover wants a soft blur rather than a sharp still. */
	static bool IsSoft();
	/** True when menu wallpapers should be pre-blurred once on a phone instead of every frame. */
	static bool SoftBackdropsOn();

	/**
	 * One of the big menu pictures out of focus, made once and small. A full-screen 31-tap blur costs a
	 * phone more than the page itself. Null until its source texture has arrived.
	 */
	static const FSlateBrush* Soft(UWorld* World, const FString& Name);

	// ---- how often a resting menu page is drawn
	/** Something moves on the page for so many seconds, or a finger is on it. Call as often as needed. */
	static void Busy(double Seconds);
	/** Nothing has moved for a while and the world is off: so many pictures a second are enough. 0: no wish. */
	static int32 Pictures();
	/** Live diagnostic string shown in F1 > Menus on a phone. */
	static FString Summary();

	// ---- F1, page "Menus on a phone" (all start ON)
	/** Capture one still picture and stop drawing the 3D world behind pause, chests, and results. */
	static inline bool bStill = true;
	/** Pre-blur menu wallpapers once instead of running a full-screen Slate blur every frame. */
	static inline bool bSoftBackdrops = true;
	/** Frame rate when a static menu has stopped moving and the 3D world is off (0 disables extra slowdown). */
	static inline int32 RestPictures = 10;
	/** Test-only override: -1 = platform default, 0 = force PC, 1 = force phone. */
	static inline int32 ForcePhone = -1;
};
