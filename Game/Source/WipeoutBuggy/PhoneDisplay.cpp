#include "CoreMinimal.h"

/**
 * Asks the iPhone's screen for a rate, and hears what it gives.
 *
 * Unreal's FIOSFramePacer only sets the old preferredFramesPerSecond. Up to 60 that is made exact here (60/60/60, 40/40/40, 30/30/30), or ProMotion could run the
 * screen at 120 Hz while the game makes 60, which burns 0.1 to 0.3 W for nothing. For more than 60 it asks for 80 to 120, as Apple suggests for fast games, or for
 * exactly 120, or leaves the range unset (Plain), see FPhoneScreen::Ask. Nobody can force a rate, so every call of the display link is counted too.
 *
 * Also hosts live F1 > Real 120 diagnostic repairs (all OFF by default):
 *   - ScreenNoDoubleWait: skips the extra post-present frame-pacer wait at 120 so the present commits immediately and Metal's swapchain paces directly.
 *   - ScreenMainLink: attaches a lightweight main-thread scene display link in NSRunLoopCommonModes while 120 is wanted, measuring its own Hz.
 *   - ScreenDirectLayer: toggles CAMetalLayer.framebufferOnly live for Core Animation's direct display path.
 *
 * Off with -NoPhoneDisplayRange (or WB_NO_DISPLAY_RANGE=1), for comparing.
 */
#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "PhoneScreen.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "IOS/IOSAppDelegate.h"
#include "IOS/IOSPlatformFramePacer.h"
#include "IOS/IOSSystemIncludes.h"
#include "IOS/IOSView.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/ScopeLock.h"
#include "RHI.h"
#include "RHICommandList.h"
#include "Rendering/SlateRenderer.h"
#include "RenderingThread.h"
#import <QuartzCore/QuartzCore.h>
#import <UIKit/UIKit.h>
#import <objc/runtime.h>
#include <atomic>
#include <stdlib.h>

@interface WipeoutMainDisplayAnchor : NSObject
-(void)tick:(CADisplayLink*)Sender;
@end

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

	/** F1 diagnostic repair toggles (all OFF by default). */
	static std::atomic<bool> bNoDoubleWait{ false };
	static std::atomic<bool> bMainLink{ false };
	static std::atomic<bool> bDirectLayer{ false };
	static std::atomic<bool> bBackgrounded{ false };
	static FDelegateHandle PresentHandle;

	/** Readback of the Metal layer's live properties, updated on the main thread. */
	static std::atomic<int32> LayerWaiting{ 3 }, ScreenMaxHz{ 0 };
	static std::atomic<bool> bLayerFbOnly{ false }, bLayerAsync{ true };

	/** Main-thread ProMotion anchor link state (main thread owns Anchor and MainDisplayLink). */
	static WipeoutMainDisplayAnchor* Anchor = nil;
	static CADisplayLink* MainDisplayLink = nil;
	static FCriticalSection MainLock;
	static constexpr int32 MainRoom = 64;
	static double MainTimes[MainRoom];
	static int32 MainNum = 0, MainSkip = 0;
	static double MainHeard = 0.;

	static void RecordMainTick(double Target)
	{
		if (Target <= 0.) return;
		FScopeLock Held(&MainLock);
		MainHeard = FPlatformTime::Seconds();
		if (MainSkip > 0) { --MainSkip; return; }
		MainTimes[MainNum++ % MainRoom] = Target;
	}

	static void ResetMainTicks()
	{
		FScopeLock Held(&MainLock);
		MainNum = 0;
		MainSkip = 3;
		MainHeard = 0.;
	}

	static void RefreshLayerInfoOnMain()
	{
		FIOSView* const View = [IOSAppDelegate GetDelegate].IOSView;
		CAMetalLayer* const Layer = View ? (CAMetalLayer*)View.layer : nil;
		if ([Layer isKindOfClass:[CAMetalLayer class]])
		{
			LayerWaiting = int32(Layer.maximumDrawableCount);
			bLayerFbOnly = Layer.framebufferOnly == YES;
			bLayerAsync = Layer.drawsAsynchronously == YES;
		}
		UIScreen* const Screen = [IOSAppDelegate GetScreen];
		if (Screen) ScreenMaxHz = int32(Screen.maximumFramesPerSecond);
	}

	static void SyncMainLinkOnMain()
	{
		const int32 Wish = Wished.load(std::memory_order_relaxed);
		const bool bWant = bMainLink.load(std::memory_order_relaxed) && !bBackgrounded.load(std::memory_order_relaxed) && Wish > 60;
		if (!bWant)
		{
			if (MainDisplayLink)
			{
				[MainDisplayLink invalidate];
				[MainDisplayLink release];
				MainDisplayLink = nil;
				ResetMainTicks();
			}
			return;
		}

		if (!Anchor) Anchor = [[WipeoutMainDisplayAnchor alloc] init];
		if (!MainDisplayLink)
		{
			UIScreen* const Screen = [IOSAppDelegate GetScreen];
			CADisplayLink* const Created = Screen
				? [Screen displayLinkWithTarget:Anchor selector:@selector(tick:)]
				: [CADisplayLink displayLinkWithTarget:Anchor selector:@selector(tick:)];
			if (!Created) return;
			MainDisplayLink = [Created retain];
			[MainDisplayLink addToRunLoop:[NSRunLoop mainRunLoop] forMode:NSRunLoopCommonModes];
			ResetMainTicks();
		}

		const FPhoneScreen::EAsk Mode = FPhoneScreen::Ask;
		if (Mode == FPhoneScreen::EAsk::Plain)
		{
			[MainDisplayLink setPreferredFrameRateRange:CAFrameRateRangeDefault];
			if (SetOld) SetOld(MainDisplayLink, @selector(setPreferredFramesPerSecond:), Wish);
			else MainDisplayLink.preferredFramesPerSecond = Wish;
		}
		else
		{
			const float Least = Mode == FPhoneScreen::EAsk::From80 ? 80.f : float(Wish);
			[MainDisplayLink setPreferredFrameRateRange:CAFrameRateRangeMake(Least, float(Wish), float(Wish))];
		}
	}

	static void ScheduleSyncMainLink()
	{
		dispatch_async(dispatch_get_main_queue(), ^{
			SyncMainLinkOnMain();
			RefreshLayerInfoOnMain();
		});
	}

	static void EnsurePresentHook()
	{
		if (PresentHandle.IsValid() || !FSlateApplication::IsInitialized()) return;
		FSlateRenderer* const Renderer = FSlateApplication::Get().GetRenderer();
		if (!Renderer) return;
		PresentHandle = Renderer->OnBackBufferReadyToPresent().AddLambda([](SWindow&, ISlateViewportProvider&)
		{
			if (!bNoDoubleWait.load(std::memory_order_relaxed) || bBackgrounded.load(std::memory_order_relaxed)) return;
			if (Wished.load(std::memory_order_relaxed) <= 60) return;
			if (!FIOSPlatformRHIFramePacer::IsEnabled() || !FIOSPlatformRHIFramePacer::FramePacer) return;
			if (FIOSPlatformRHIFramePacer::FrameInterval != 1) return;
			static TConsoleVariableData<int32>* const SyncIntervalRT = IConsoleManager::Get().FindTConsoleVariableDataInt(TEXT("rhi.syncinterval"));
			if (!SyncIntervalRT || SyncIntervalRT->GetValueOnRenderThread() != 1) return;
			// Enqueued on RHI thread immediately before EndDrawingViewport so FrameReadyEvent is already signaled
			// and the present command buffer is finalized and committed without waiting an extra display-link tick.
			FRHICommandListImmediate& RHICmdList = FRHICommandListImmediate::Get();
			RHICmdList.EnqueueLambda([SyncIntervalRT](FRHICommandListImmediate&)
			{
				if (!IsEngineExitRequested()
					&& bNoDoubleWait.load(std::memory_order_relaxed)
					&& !bBackgrounded.load(std::memory_order_relaxed)
					&& Wished.load(std::memory_order_relaxed) > 60
					&& FIOSPlatformRHIFramePacer::FrameInterval == 1
					&& SyncIntervalRT->GetValueOnRenderThread() == 1)
				{
					FIOSPlatformRHIFramePacer::Suspend();
				}
			});
		});
	}

	static void Ask(CADisplayLink* Of, int32 Fps)
	{
		const int32 As = int32(FPhoneScreen::Ask);
		if (Fps > 60 && FPhoneScreen::Ask == FPhoneScreen::EAsk::Plain)
		{
			[Of setPreferredFrameRateRange:CAFrameRateRangeDefault];
			if (SetOld) SetOld(Of, @selector(setPreferredFramesPerSecond:), Fps);
			AskedAs = As; Low = 0; High = Fps;
		}
		else
		{
			const float Least = Fps > 60 && FPhoneScreen::Ask == FPhoneScreen::EAsk::From80 ? 80.f : float(Fps);
			[Of setPreferredFrameRateRange:CAFrameRateRangeMake(Least, float(Fps), float(Fps))];
			AskedAs = As; Low = int32(Least); High = Fps;
		}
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
			EnsurePresentHook();
			ScheduleSyncMainLink();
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
		FCoreDelegates::ApplicationWillDeactivateDelegate.AddLambda([] { bBackgrounded = true; ScheduleSyncMainLink(); });
		FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([] { bBackgrounded = true; ScheduleSyncMainLink(); });
		FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([] { bBackgrounded = false; ScheduleSyncMainLink(); });
		FCoreDelegates::OnEnginePreExit.AddLambda([]
		{
			bBackgrounded = true;
			if (PresentHandle.IsValid() && FSlateApplication::IsInitialized())
			{
				if (FSlateRenderer* const Renderer = FSlateApplication::Get().GetRenderer())
					Renderer->OnBackBufferReadyToPresent().Remove(PresentHandle);
			}
			PresentHandle.Reset();
		});
	});
}

@implementation WipeoutMainDisplayAnchor
-(void)tick:(CADisplayLink*)Sender
{
	PhoneDisplayLocal::RecordMainTick(Sender ? Sender.targetTimestamp : 0.);
}
@end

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
	if (High <= 0 || Low <= 0) return TEXT("Unreal's own way");
	return Low == High ? FString::Printf(TEXT("exactly %d"), int32(High)) : FString::Printf(TEXT("%d to %d"), int32(Low), int32(High));
}

FString FPhoneScreen::Link()
{
	using namespace PhoneDisplayLocal;
	return SaysOld < 0 ? FString(TEXT("never asked")) : FString::Printf(TEXT("%d to %d, best %d, old %d, %s"), int32(SaysLow), int32(SaysHigh), int32(SaysBest), int32(SaysOld), bWindows ? TEXT("window") : TEXT("screen"));
}

void FPhoneScreen::Wish(int32 Fps)
{
	PhoneDisplayLocal::Wished = Fps;
	PhoneDisplayLocal::ScheduleSyncMainLink();
}

int32 FPhoneScreen::Waiting() { return PhoneDisplayLocal::Waiting; }

void FPhoneScreen::SetWaiting(int32 Num)
{
	PhoneDisplayLocal::Waiting = FMath::Clamp(Num, 2, 3);
	dispatch_async(dispatch_get_main_queue(), ^{
		CAMetalLayer* const Layer = (CAMetalLayer*)[IOSAppDelegate GetDelegate].IOSView.layer;
		if ([Layer isKindOfClass:[CAMetalLayer class]]) Layer.maximumDrawableCount = NSUInteger(int32(PhoneDisplayLocal::Waiting));
		PhoneDisplayLocal::RefreshLayerInfoOnMain();
	});
}

bool FPhoneScreen::NoDoubleWait() { return PhoneDisplayLocal::bNoDoubleWait; }

void FPhoneScreen::SetNoDoubleWait(bool bOn)
{
	PhoneDisplayLocal::bNoDoubleWait = bOn;
	if (bOn) PhoneDisplayLocal::EnsurePresentHook();
}

bool FPhoneScreen::MainLink() { return PhoneDisplayLocal::bMainLink; }

void FPhoneScreen::SetMainLink(bool bOn)
{
	PhoneDisplayLocal::bMainLink = bOn;
	PhoneDisplayLocal::ScheduleSyncMainLink();
}

double FPhoneScreen::MainHz()
{
	using namespace PhoneDisplayLocal;
	FScopeLock Held(&MainLock);
	if (MainNum < 12 || FPlatformTime::Seconds() - MainHeard > .5) return 0.;
	const double Last = MainTimes[(MainNum - 1) % MainRoom];
	int32 Steps = 0;
	double First = Last;
	for (int32 i = 1; i < FMath::Min(MainNum, MainRoom); ++i)
	{
		const double At = MainTimes[(MainNum - 1 - i) % MainRoom];
		if (Last - At > .5) break;
		First = At; Steps = i;
	}
	return Last > First ? Steps / (Last - First) : 0.;
}

bool FPhoneScreen::DirectLayer() { return PhoneDisplayLocal::bDirectLayer; }

void FPhoneScreen::SetDirectLayer(bool bOn)
{
	PhoneDisplayLocal::bDirectLayer = bOn;
	dispatch_async(dispatch_get_main_queue(), ^{
		CAMetalLayer* const Layer = (CAMetalLayer*)[IOSAppDelegate GetDelegate].IOSView.layer;
		if ([Layer isKindOfClass:[CAMetalLayer class]]) Layer.framebufferOnly = bOn ? YES : NO;
		PhoneDisplayLocal::RefreshLayerInfoOnMain();
	});
}

FString FPhoneScreen::LayerInfo()
{
	using namespace PhoneDisplayLocal;
	return FString::Printf(TEXT("waiting %d, fbOnly %s, async %s, max %d Hz"),
		int32(LayerWaiting), bLayerFbOnly ? TEXT("on") : TEXT("off"), bLayerAsync ? TEXT("on") : TEXT("off"), int32(ScreenMaxHz));
}

int32 FPhoneScreen::OldNumber() { return PhoneDisplayLocal::SaysOld; }

void FPhoneScreen::SyncDisplay() { PhoneDisplayLocal::ScheduleSyncMainLink(); }
#endif
