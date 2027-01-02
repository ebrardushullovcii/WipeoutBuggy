#include "CoreMinimal.h"

/**
 * Asks the iPhone's screen for a rate, and hears what it gives.
 *
 * Unreal's FIOSFramePacer only sets the old preferredFramesPerSecond. Up to 60 that is made exact here (60/60/60, 40/40/40, 30/30/30), or ProMotion could run the
 * screen at 120 Hz while the game makes 60, which burns 0.1 to 0.3 W for nothing. For more than 60 it asks for 80 to 120, as Apple suggests for fast games, or for
 * exactly 120, see FPhoneScreen::Ask. Nobody can force a rate, so every call of the display link is counted too.
 *
 * Off with -NoPhoneDisplayRange (or WB_NO_DISPLAY_RANGE=1), for comparing.
 */
#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "PhoneScreen.h"
#include "IOS/IOSAppDelegate.h"
#include "IOS/IOSPlatformFramePacer.h"
#include "IOS/IOSSystemIncludes.h"
#include "IOS/IOSView.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#import <QuartzCore/QuartzCore.h>
#import <objc/runtime.h>
#include <atomic>
#include <stdlib.h>

namespace PhoneDisplayLocal
{
	static void (*SetOld)(id, SEL, NSInteger) = nullptr;
	/** The pacer's link lives as long as the game. Only its own thread touches it. */
	static CADisplayLink* Link = nil;
	static std::atomic<int32> Wanted{ 0 }, Low{ 0 }, High{ 0 };
	static int32 AskedAs = -1;
	static std::atomic<int32> Waiting{ 3 };

	static void Ask(CADisplayLink* Of, int32 Fps)
	{
		const int32 As = int32(FPhoneScreen::Ask);
		const float Least = Fps > 60 && FPhoneScreen::Ask == FPhoneScreen::EAsk::From80 ? 80.f : float(Fps);
		[Of setPreferredFrameRateRange:CAFrameRateRangeMake(Least, float(Fps), float(Fps))];
		AskedAs = As; Low = int32(Least); High = Fps;
	}

	static void SetNew(id Self, SEL Cmd, NSInteger Fps)
	{
		if (SetOld) SetOld(Self, Cmd, Fps);
		if (Fps <= 0) return;
		Link = (CADisplayLink*)Self;
		Wanted = int32(Fps);
		Ask(Link, int32(Fps));
		FPhoneScreen::Fresh();
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddLambda([]
		{
			if (!FIOSPlatformRHIFramePacer::IsEnabled() || !FIOSPlatformRHIFramePacer::FramePacer) return;
			FIOSPlatformRHIFramePacer::AddHandler(^(uint32, double Target, double)
			{
				FPhoneScreen::Tick(Target);
				// F1 chose the other way of asking. This is the link's own thread, so it can be told right here.
				if (Target > 0. && Link && SetOld && AskedAs != int32(FPhoneScreen::Ask)) { Ask(Link, Wanted); FPhoneScreen::Fresh(); }
			});
		});
	});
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
	PhoneDisplayLocal::SetOld = reinterpret_cast<void (*)(id, SEL, NSInteger)>(method_getImplementation(M));
	method_setImplementation(M, reinterpret_cast<IMP>(&PhoneDisplayLocal::SetNew));
}
@end

FString FPhoneScreen::Asked()
{
	using namespace PhoneDisplayLocal;
	if (High <= 0) return TEXT("Unreal's own way");
	return Low == High ? FString::Printf(TEXT("exactly %d"), int32(High)) : FString::Printf(TEXT("%d to %d"), int32(Low), int32(High));
}

int32 FPhoneScreen::Waiting() { return PhoneDisplayLocal::Waiting; }

void FPhoneScreen::SetWaiting(int32 Num)
{
	PhoneDisplayLocal::Waiting = FMath::Clamp(Num, 2, 3);
	dispatch_async(dispatch_get_main_queue(), ^{
		CAMetalLayer* const Layer = (CAMetalLayer*)[IOSAppDelegate GetDelegate].IOSView.layer;
		if ([Layer isKindOfClass:[CAMetalLayer class]]) Layer.maximumDrawableCount = NSUInteger(int32(PhoneDisplayLocal::Waiting));
	});
}
#endif