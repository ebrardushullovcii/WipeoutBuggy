#pragma once

#include "CoreMinimal.h"

/** What only an iPhone can tell or do. On every other computer the questions answer "all is well" and the rest does nothing, so nobody has to ask for the platform first. */
namespace Phone
{
	/** True on an iPhone/iPad, false on PC/Mac. The single place to ask "is this a phone?". */
	inline constexpr bool Is() { return bool(PLATFORM_IOS); }
	/** Shared default check for phone-only feature blocks: CLI (-No* / -*=0/1 / -*) > IOSGame.ini > Is(). */
	bool WantSwitch(const TCHAR* IniKey, const TCHAR* OnFlag, const TCHAR* OffFlag, const TCHAR* ValueFlag, bool bDefaultOnPhone = true);
	/** True when phone-only F1 test pages should be shown (on an iPhone, or on PC with -PhoneHeat or -faketouches). */
	bool ShowTools();

	/** Apple's own four steps. From Hot on, iOS slows the chip down by itself, so get lighter at Warm already. */
	enum class EHeat : uint8 { Cool, Warm, Hot, Critical };
	/** Any thread, as often as you like: it looks once a second. F1 > Phone can pretend another one, also on the PC. */
	EHeat Heat();
	/** The player switched on Low Power Mode, the yellow battery. */
	bool LowPower();
	/** iOS Accessibility > Motion > Reduce Motion. False off-iPhone unless simulated in F1. */
	bool ReduceMotion();
	/** True while F1 or a test explicitly overrides ReduceMotion() (0 or 1). */
	bool IsPretendingReduceMotion();
	/** For F1 and tests: -1 asks the phone, 0 pretends off, 1 pretends on. */
	void SetPretendReduceMotion(int32 Mode);

	/** Pictures a second, from the game thread: 60, 40 or 30 on a screen with 120 Hz. A phone with 60 Hz makes 30 out of 40. Gives back what it became, 0 where it can't be set. */
	int32 Pace(int32 Wanted);
	int32 Pace();
	/** The most pictures a second this screen can show: 120 on an iPhone with ProMotion, 60 on the others. 0 where it isn't a phone. */
	int32 MostFrames();

	enum class ETap : uint8 { Light, Medium, Heavy, Soft, Hard, Tick, Good, Careful, Bad };
	/** One short tap in the hand, from any thread. Strength from 0 to 1 counts for the first five. More than 30 a second are left out. */
	void Tap(ETap Which, float Strength = 1.f);
	/** Shakes for a while, from any thread. Sharp 0 is a dull rumble, 1 a hard buzz. A new one replaces the one before, Seconds 0 stops it. */
	void Shake(float Strength, float Sharp, float Seconds);
	/** The player's wish. Off means both do nothing. */
	extern bool bMayShake;
}
