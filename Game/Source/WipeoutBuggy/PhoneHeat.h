#pragma once

#include "CoreMinimal.h"

/**
 * Keeps a phone cool. It asks the phone how warm it is and whether it saves power, and then draws fewer dots, fewer specks and fewer surfers.
 * How many pictures a second there are is the player's own choice: always 60, always 30, or by itself (40 when the phone is warm, 30 when it is hot).
 * When iOS calls the heat critical, the picture becomes the simplest there is, and 60 stays 60. See bLastResort.
 * It gets easier at once when the phone warms up, in small steps nobody sees, and richer again only after a cool minute.
 * Only a page on which nothing moves and no finger is down makes fewer than that.
 *
 * Only on an iPhone, or on a PC with -PhoneHeat. Everywhere else nothing here does anything.
 *   Settings > Picture, the big buttons      Save battery, Balanced, Best picture or My own: how rich the picture is
 *   Settings > Picture, "Frames per second"  Automatic, 30, 60 or 120
 *   F1, "Battery and heat"                   what it does right now, and every number
 *   -PhoneWarm=2                             tries it from the command line: 0 cool, 1 warm, 2 hot, 3 critical
 *   -PhoneWant=2                             picks the setting: 0 Cool, 1 Balanced, 2 Best picture
 *   -PhonePace=1                             picks the other one: 0 Automatic, 1 always 60, 2 always 30, 3 always 120
 *   -PhoneMost=60                            pretends to have a screen that shows no more than that
 *   -PhoneHold                               for measuring: leaves the size and the smoothing as they are set by hand
 */
struct FPhoneHeat
{
	enum class EWant : int32 { Cool, Balanced, Best };
	/** What a phone draws. The first one is the richest. */
	struct FStep { const TCHAR* Name; float Dots; int32 Specks, Surfers; /** How far from the camera the sun throws real shadows, in metres. 0 is none. */ float Shadows; };
	static constexpr int32 Num = 6;
	static FStep Steps[Num];

	static bool On();
	/** Enables phone tower shadow saving (TowerShadowVersion=3) once unless -NoPhoneTowerShadow. */
	static void ApplyTowerShadowDefaultOnce();
	static void Choose(EWant To, bool bApplyPreset = true);
	enum class EPace : int32 { Automatic, Always60, Always30, Always120 };
	/** What this screen can show at most, 60 or 120. A PC pretends to be a phone with 120. */
	static int32 MostFrames();
	static void Choose(EPace To);
	/** The player chose 120, whether or not it is reached. */
	static bool Wants120();
	/** A finger is on the screen, or something on a page moves, for so many seconds more. A page is drawn as often as the driving then, and it starts right now. */
	static void Busy(double Seconds = 1.2);
	/** Recomputes idle state and frame pace immediately (for FWorldOff transitions and wake-ups). */
	static void Wake();
	/** "60, because you chose it" */
	static FString Why();
	/** The step it is on right now. */
	static int32 Now();
	/** Later groups wait on the ship while this many are alive. */
	static int32 Surfers();
	/** 0 cool, 1 warm, 2 hot, 3 critical, as Phone::Heat() says. F1 > Phone can pretend. */
	static int32 Warm();
	/** On a page where nothing moves. */
	static inline int32 IdlePictures = 30;
	/** When "120" is chosen, draw the world at 60 and make up the in-between pictures to show an even 120. 60 and below are unaffected. */
	static inline bool bBetween120 = true;
	/** Apply bBetween120 right away (called from F1 and Repace). */
	static void SyncBetween();
	/** Smooth over several pictures on Best picture. Off since what fades has clean edges (PhoneMaterials.cpp): it made everything 11 to 18 % softer while driving and took about half a watt late in a round. */
	static inline bool bSmoothClouds = false;
	/** How much of the road and of the picture all weapons together may cover, compared with the PC. */
	static inline float Calm = 0.75f;
	/** Seconds the phone has to stay cooler before the picture gets richer again. */
	static inline float Patience = 60.f;
	/** Seconds of menus, pause and building after which it tries 60 again, although iOS still says warm. It keeps saying so for long after the chip has recovered. */
	static inline float RestFor = 360.f;
	/** Seconds of driving after which the picture gets this much smaller, with fewer specks, although the phone is still cool. */
	static inline float EarlyAfter = 300.f, EarlyDots = 7.5f;
	/** The brightest white and the brightest blue of the world, 1 as on the PC. */
	static inline float White = 0.94f, Blue = 0.95f;
	/**
	 * Off until the owner has decided: then it's either on, or it goes, together with LastResort() in PhoneHeat.cpp.
	 * On, a critically hot phone that stutters, or stays critical with the simplest picture, shows 40 pictures a second (30 where 40 doesn't run evenly) until it has cooled down.
	 */
	static inline bool bLastResort = false;
	/** For the last resort: seconds it has to be critical, or fall short of its 60. */
	static constexpr float CriticalMost = 60.f, SlowMost = 5.f;
	/** How long the phone was this warm since the game started. */
	static FString Spent();
	/** For tests: what otherwise comes four times a second. */
	static void LookNow();
	static FString Summary();
	/** The same for the player, in the settings. */
	static FString Words();
};

class UPuffField;
struct FPuff;
/** A handful of crumbs in the colour of the level's ground, in place of one soft cloud of dust. For the player's wheels and the rivals'. See FPhoneLook::bSolidDust. */
struct FPhoneDust { static void Crumbs(UPuffField& To, const FPuff& Cloud); };

/** Sizes for a screen that is held at arm's length. Only what is drawn: who gets hit, and from where, stays the same. 1 everywhere but on a phone. */
struct FPhoneLook
{
	static inline float Surfers = 1.f, Bosses = 1.f, Loot = 1.f, Camera = 1.f;
	/** Dust from the wheels is a spray of small crumbs. A phone draws soft dust with a hard edge, and then it is a row of balls. */
	static inline bool bSolidDust = false;
	/** The pieces of the wave around the car are a bit longer where they lean apart on a slope, so no gap opens between them. On for PC and phone. */
	static inline bool bCloseRing = true;
	/** How far a tower or a hit reaches is a ring of dots on the ground. As one flat plate it hung in the air over every slope. */
	static inline bool bDotRings = false;
	/** The sand the shark bursts out of lies along the slope. On for PC and phone. */
	static inline bool bLaySand = true;
};
