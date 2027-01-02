#include "CoreMinimal.h"

/**
 * Locks ProMotion CADisplayLink to an exact CAFrameRateRange (120/120/120, 60/60/60, 40/40/40, or 30/30/30)
 * whenever Unreal's FIOSFramePacer sets deprecated preferredFramesPerSecond.
 *
 * Without preferredFrameRateRange, ProMotion on iPhone 16 Pro Max can run the display at 120 Hz
 * while the game renders 60 fps (burning 0.1-0.3 W for nothing), or drop to 80 Hz when 120 fps is wanted.
 * Swizzling setPreferredFramesPerSecond: keeps Phone::Pace(120/60/40/30) and menu/heat throttling locked to
 * exact hardware refresh rates without modifying the installed engine. Disable with -NoPhoneDisplayRange
 * (or WB_NO_DISPLAY_RANGE=1) for A/B tests.
 */
#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "IOS/IOSSystemIncludes.h"
#import <QuartzCore/QuartzCore.h>
#import <objc/runtime.h>
#include <stdlib.h>

static void (*GOrigSetPreferredFPS)(id, SEL, NSInteger) = nullptr;

static void WB_SetPreferredFramesPerSecond(id Self, SEL Cmd, NSInteger Fps)
{
	if (GOrigSetPreferredFPS) GOrigSetPreferredFPS(Self, Cmd, Fps);
	if (@available(iOS 15.0, *))
	{
		if (Fps > 0)
		{
			const float Target = float(Fps);
			[(CADisplayLink*)Self setPreferredFrameRateRange:CAFrameRateRangeMake(Target, Target, Target)];
		}
	}
}

@interface WipeoutPhoneDisplayRange : NSObject
@end

@implementation WipeoutPhoneDisplayRange
+ (void)load
{
	const char* const Off = getenv("WB_NO_DISPLAY_RANGE");
	if (Off && *Off == '1') return;
	// Also check process arguments for -NoPhoneDisplayRange so A/B tests work from command line.
	for (NSString* Arg in [NSProcessInfo processInfo].arguments)
	{
		if ([Arg caseInsensitiveCompare:@"-NoPhoneDisplayRange"] == NSOrderedSame
			|| [Arg caseInsensitiveCompare:@"-NoPhoneSleep"] == NSOrderedSame)
		{
			return;
		}
	}
	Method M = class_getInstanceMethod([CADisplayLink class], @selector(setPreferredFramesPerSecond:));
	if (!M) return;
	GOrigSetPreferredFPS = reinterpret_cast<void (*)(id, SEL, NSInteger)>(method_getImplementation(M));
	method_setImplementation(M, reinterpret_cast<IMP>(&WB_SetPreferredFramesPerSecond));
}
@end
#endif
