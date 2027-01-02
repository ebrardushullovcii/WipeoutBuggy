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
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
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
	/** -PhoneAsk120, never in Shipping. */
	static bool bTries120 = false;
	static std::atomic<int32> Waiting{ 3 }, Wished{ 0 };
	/** Read back from the link: least, most, best, and the old number Unreal looks at before it changes anything. */
	static std::atomic<int32> SaysLow{ 0 }, SaysHigh{ 0 }, SaysBest{ 0 }, SaysOld{ -1 };
	static std::atomic<bool> bWindows{ false };

	static void Ask(CADisplayLink* Of, int32 Fps)
	{
		const int32 As = int32(FPhoneScreen::Ask);
		const float Least = Fps > 60 && FPhoneScreen::Ask == FPhoneScreen::EAsk::From80 ? 80.f : float(Fps);
		[Of setPreferredFrameRateRange:CAFrameRateRangeMake(Least, float(Fps), float(Fps))];
		AskedAs = As; Low = int32(Least); High = Fps;
		const CAFrameRateRange Has = Of.preferredFrameRateRange;
		SaysLow = FMath::RoundToInt(Has.minimum); SaysHigh = FMath::RoundToInt(Has.maximum); SaysBest = FMath::RoundToInt(Has.preferred); SaysOld = int32(Of.preferredFramesPerSecond);
		// From iOS 27 on, Unreal's pacer has one that belongs to the window. It has to be this very one.
		id Pacer = (id)FIOSPlatformRHIFramePacer::FramePacer;
		const Ivar Where = Pacer ? class_getInstanceVariable(object_getClass(Pacer), "SceneDisplayLink") : nullptr;
		const id Window = Where ? object_getIvar(Pacer, Where) : nil;
		bWindows = Window == (id)Of;
		UE_LOG(LogTemp, Display, TEXT("PhoneScreen: asked for %d to %d. The link says %d to %d, best %d, old number %d. It's %s, on the %s thread"), int32(Low), int32(High), int32(SaysLow), int32(SaysHigh), int32(SaysBest), int32(SaysOld),
			!Window ? TEXT("the screen's own") : Window == (id)Of ? TEXT("the pacer's window link") : TEXT("NOT the pacer's window link"), [NSThread isMainThread] ? TEXT("main") : TEXT("pacer's"));
	}

	static void SetNew(id Self, SEL Cmd, NSInteger Fps)
	{
		if (SetOld) SetOld(Self, Cmd, Fps);
		if (Fps <= 0) return;
		Link = (CADisplayLink*)Self;
#if !UE_BUILD_SHIPPING
		// A Mac's screen never gets asked for more than 60. With this it is, to try the whole way there.
		bTries120 = [[NSProcessInfo processInfo].arguments containsObject:@"-PhoneAsk120"] || FParse::Param(FCommandLine::Get(), TEXT("PhoneAsk120"));
		if (bTries120 && Fps == 60) Fps = 120;
#endif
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
				// Unreal only passes a new pace on while the link's old number is above 0. Should it ever get stuck, the link hears it from here.
				static int32 Stuck = 0;
				const int32 Wish = Wished;
				if (Target > 0. && Link && SetOld && Wish > 0 && Wish != High && !bTries120) { if (++Stuck > 10) { Stuck = 0; UE_LOG(LogTemp, Warning, TEXT("PhoneScreen: the pace %d didn't arrive, told the link directly"), Wish); Wanted = Wish; Ask(Link, Wish); FPhoneScreen::Fresh(); } }
				else Stuck = 0;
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

FString FPhoneScreen::Link()
{
	using namespace PhoneDisplayLocal;
	return SaysOld < 0 ? FString(TEXT("never asked")) : FString::Printf(TEXT("%d to %d, best %d, %s"), int32(SaysLow), int32(SaysHigh), int32(SaysBest), bWindows ? TEXT("window") : TEXT("screen"));
}

void FPhoneScreen::Wish(int32 Fps) { PhoneDisplayLocal::Wished = Fps; }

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