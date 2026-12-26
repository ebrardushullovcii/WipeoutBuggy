#pragma once

#include "CoreMinimal.h"

/**
 * Low and Medium shadow quality draw cascaded shadow maps instead of the dearer virtual ones.
 *
 * DefaultScalability.ini asks for that already (r.Shadow.Virtual.Enable=0), but Unreal ignores it: DefaultEngine.ini sets the same setting, and it is
 * stronger than a quality level. So this says it from code, through FSharedSettings, and only while the shadow quality is Low or Medium.
 * High and Ultra get the virtual ones back. Fast mode chooses its own shadows, so this stays out of the way while it's on.
 *
 * Only counts while look 1 is off, since that brings its own cascades to every quality. Off by default.
 *   F1 > Light & shadows, "Low and Medium without look 1: cheaper cascaded shadows"
 *   -SpeedOn=LowCascades=1
 * docs/speed-light-and-shadows.md says how to measure it.
 */
class FQualityShadows
{
public:
	static inline bool bOn = false;

	static void Set(bool bNow);
	/** Looks at the shadow quality and at Fast mode, and wants cascades or nothing. Happens by itself in every picture. */
	static void Refresh();
};
