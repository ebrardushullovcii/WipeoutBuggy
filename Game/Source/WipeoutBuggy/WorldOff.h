#pragma once

#include "CoreMinimal.h"

class APlayerController;
class UWorld;
struct FSlateBrush;

/**
 * What nobody sees isn't drawn. While a page covers the world, Unreal's whole 3D world renderer rests,
 * and on a phone translucent overlays (pause, chest cards, results, race pause, race finish) sit over a
 * single captured still of the world instead of re-rendering the 3D scene every frame.
 *
 * Several parts of the game want that at different times, so nobody sets bDisableWorldRendering directly:
 * each says what it wants here, and the world stays off while anybody wants it off.
 * Call from ticks, input, and menu transitions, never mid-draw: WildPicture (60 drawn / 120 shown) uses
 * the same viewport switch inside a draw and restores it in End().
 */
struct FWorldOff
{
	enum class EWho : uint8 { Menus, Race, Count };

	/** True on iPhone or when phone mode (-PhoneHeat / -Fingers) is active. */
	static bool Enabled();
	/** Opaque full-screen page covers the world completely (no still snapshot needed). */
	static void Want(UWorld* World, EWho Who, bool bOff);
	/**
	 * Translucent overlay over the world on a phone: captures one still of the world when nothing else
	 * had it off, then disables 3D world rendering.
	 * bSoft: false keeps the still at sharp viewport resolution (pause, race pause, victory, race finish,
	 * runaway chest); true renders a smaller, softly blurred still (regular chest, loss/endless result).
	 */
	static void Cover(APlayerController* Who, EWho As, bool bOff, bool bSoft);
	/** True while the 3D world is currently turned off by any caller (opaque page or still cover). */
	static bool Is();
	/** True while a captured still picture is covering the disabled 3D world. */
	static bool HasStill();
	/** True while the active still cover wants a soft blur rather than a sharp still. */
	static bool IsSoft();
	/** True when menu wallpapers should be pre-blurred once on a phone instead of every frame. */
	static bool SoftBackdropsOn();
	/** Re-syncs bDisableWorldRendering after a live F1 toggle. */
	static void Sync(UWorld* World = nullptr);
	/** A level ends: nobody wants anything any more, and the viewport is restored. */
	static void Reset();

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
};
