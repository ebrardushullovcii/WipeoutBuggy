#include "Phone.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "PhoneScreen.h"
#include "TunePanel.h"
#include <atomic>
#if PLATFORM_IOS
#include "IOS/IOSPlatformFramePacer.h"
#include "IOS/IOSSystemIncludes.h"
#import <CoreHaptics/CoreHaptics.h>
#import <UIKit/UIKit.h>
#endif

namespace Phone
{
	bool WantSwitch(const TCHAR* IniKey, const TCHAR* OnFlag, const TCHAR* OffFlag, const TCHAR* ValueFlag, bool bDefaultOnPhone)
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (OffFlag && FParse::Param(Cmd, OffFlag)) return false;
		int32 Val = -1;
		if (ValueFlag && FParse::Value(Cmd, ValueFlag, Val)) return Val > 0;
		if (OnFlag && FParse::Param(Cmd, OnFlag)) return true;
		bool bIni = false;
		if (IniKey && GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), IniKey, bIni, GGameIni)) return bIni;
		return bDefaultOnPhone && Is();
	}

	bool ShowTools()
	{
		return Is() || FPhoneHeat::On() || Fingers::Has();
	}

	bool bMayShake = true;
	/** -1 asks the phone. */
	static std::atomic<int32> Pretend{ -1 };
	/** -1 asks the phone, 0 off, 1 on. */
	static std::atomic<int32> PretendReduceMotion{ -1 };

	EHeat Heat()
	{
		const int32 Given = Pretend;
		if (Given >= 0) return EHeat(FMath::Min(Given, 3));
#if PLATFORM_IOS
		static std::atomic<int32> Known{ 0 };
		static std::atomic<double> Next{ 0.0 };
		const double Now = FPlatformTime::Seconds();
		if (Now >= Next)
		{
			Next = Now + 1.0;
			@autoreleasepool { Known = FMath::Clamp(int32([NSProcessInfo processInfo].thermalState), 0, 3); }
		}
		return EHeat(int32(Known));
#else
		return EHeat::Cool;
#endif
	}

	bool LowPower()
	{
#if PLATFORM_IOS
		static std::atomic<bool> bKnown{ false };
		static std::atomic<double> Next{ 0.0 };
		const double Now = FPlatformTime::Seconds();
		if (Now >= Next)
		{
			Next = Now + 1.0;
			@autoreleasepool { bKnown = [NSProcessInfo processInfo].lowPowerModeEnabled == YES; }
		}
		return bKnown;
#else
		return false;
#endif
	}

	bool IsPretendingReduceMotion() { return PretendReduceMotion.load() >= 0; }

	void SetPretendReduceMotion(int32 Mode) { PretendReduceMotion.store(FMath::Clamp(Mode, -1, 1)); }

	bool ReduceMotion()
	{
		const int32 Given = PretendReduceMotion;
		if (Given >= 0) return Given != 0;
#if PLATFORM_IOS
		static std::atomic<bool> bKnown{ false };
		static std::atomic<double> Next{ 0.0 };
		const double Now = FPlatformTime::Seconds();
		if (Now >= Next)
		{
			Next = Now + 1.0;
			@autoreleasepool { bKnown = UIAccessibilityIsReduceMotionEnabled() == YES; }
		}
		return bKnown;
#else
		return false;
#endif
	}

	int32 Pace(int32 Wanted)
	{
#if PLATFORM_IOS
		if (Wanted <= 0) return Pace();
		const int32 Most = int32(FPlatformRHIFramePacer::GetMaxRefreshRate());
		if (Most <= 0) return 0;
		// Only whole parts of the screen's own speed run evenly. Rather a bit slower than uneven.
		const int32 Real = Most / FMath::DivideAndRoundUp(Most, FMath::Min(Wanted, Most));
		// The pacer only looks at a new speed while this is on.
		static IConsoleVariable* const Sync = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync"));
		if (Sync && Sync->GetInt() == 0) Sync->Set(1, ECVF_SetByCode);
		const int32 Became = FPlatformRHIFramePacer::SetFramePace(Real);
		FPhoneScreen::Wish(Became);
		return Became;
#else
		return 0;
#endif
	}

	int32 Pace()
	{
#if PLATFORM_IOS
		return FPlatformRHIFramePacer::GetFramePace();
#else
		return 0;
#endif
	}

	int32 MostFrames()
	{
#if PLATFORM_IOS
		return int32(FPlatformRHIFramePacer::GetMaxRefreshRate());
#else
		return 0;
#endif
	}

#if PLATFORM_IOS
	// Everything below here only runs on the main thread, where Apple wants it.
	static UIImpactFeedbackGenerator* Impacts[5] = {};
	static CHHapticEngine* Engine = nil;
	static id<CHHapticPatternPlayer> Player = nil;

	static void DropHapticEngine()
	{
		if (Player) { [Player stopAtTime:0 error:nil]; [Player release]; Player = nil; }
		if (Engine) { Engine.resetHandler = ^{}; [Engine release]; Engine = nil; }
	}

	static bool EnsureHapticEngine()
	{
		if (Engine) return true;
		Engine = [[CHHapticEngine alloc] initAndReturnError:nil];
		if (!Engine) return false;
		Engine.playsHapticsOnly = YES;     // leaves the game's sound alone
		Engine.autoShutdownEnabled = YES;  // and sleeps when nothing shakes
		void* const DeadPtr = (void*)Engine; // raw identity only (no MRC retain cycle)
		Engine.resetHandler = ^{
			dispatch_async(dispatch_get_main_queue(), ^{
				if ((void*)Engine == DeadPtr) DropHapticEngine();
			});
		};
		return true;
	}

	static void ShakeNow(float Strength, float Sharp, float Seconds)
	{
		if (Player) { [Player stopAtTime:0 error:nil]; [Player release]; Player = nil; }
		if (Seconds <= 0.f || Strength <= 0.f || !CHHapticEngine.capabilitiesForHardware.supportsHaptics) return;
		if ([UIApplication sharedApplication].applicationState != UIApplicationStateActive) return;
		if (!EnsureHapticEngine()) return;
		// Starting a running one does nothing. After a phone call or media-server reset, rebuild the engine once if start fails.
		if (![Engine startAndReturnError:nil])
		{
			DropHapticEngine();
			if (!EnsureHapticEngine() || ![Engine startAndReturnError:nil])
			{
				DropHapticEngine();
				return;
			}
		}
		CHHapticEventParameter* const How = [[[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticIntensity value:Strength] autorelease];
		CHHapticEventParameter* const Edge = [[[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticSharpness value:Sharp] autorelease];
		CHHapticEvent* const Event = [[[CHHapticEvent alloc] initWithEventType:CHHapticEventTypeHapticContinuous parameters:@[How, Edge] relativeTime:0 duration:Seconds] autorelease];
		CHHapticPattern* const Pattern = [[[CHHapticPattern alloc] initWithEvents:@[Event] parameters:@[] error:nil] autorelease];
		if (!Pattern) return;
		Player = [[Engine createPlayerWithPattern:Pattern error:nil] retain];
		[Player startAtTime:0 error:nil];
	}
#endif

	void Tap(ETap Which, float Strength)
	{
#if PLATFORM_IOS
		if (!bMayShake) return;
		static std::atomic<double> Next{ 0.0 };
		const double Now = FPlatformTime::Seconds();
		if (Now < Next) return;
		Next = Now + 1.0 / 30.0;
		const float Much = FMath::Clamp(Strength, 0.f, 1.f);
		dispatch_async(dispatch_get_main_queue(), ^{
			if ([UIApplication sharedApplication].applicationState != UIApplicationStateActive) return;
			if (Which <= ETap::Hard)
			{
				static const UIImpactFeedbackStyle Styles[] = { UIImpactFeedbackStyleLight, UIImpactFeedbackStyleMedium, UIImpactFeedbackStyleHeavy, UIImpactFeedbackStyleSoft, UIImpactFeedbackStyleRigid };
				UIImpactFeedbackGenerator*& One = Impacts[int32(Which)];
				if (!One) One = [[UIImpactFeedbackGenerator alloc] initWithStyle:Styles[int32(Which)]];
				[One impactOccurredWithIntensity:Much];
			}
			else if (Which == ETap::Tick)
			{
				static UISelectionFeedbackGenerator* const Ticks = [[UISelectionFeedbackGenerator alloc] init];
				[Ticks selectionChanged];
			}
			else
			{
				static UINotificationFeedbackGenerator* const News = [[UINotificationFeedbackGenerator alloc] init];
				[News notificationOccurred:Which == ETap::Good ? UINotificationFeedbackTypeSuccess : Which == ETap::Careful ? UINotificationFeedbackTypeWarning : UINotificationFeedbackTypeError];
			}
		});
#endif
	}

	void Shake(float Strength, float Sharp, float Seconds)
	{
#if PLATFORM_IOS
		if (!bMayShake && Seconds > 0.f) return;
		const float Much = FMath::Clamp(Strength, 0.f, 1.f), Edge = FMath::Clamp(Sharp, 0.f, 1.f), Long = FMath::Clamp(Seconds, 0.f, 10.f);
		dispatch_async(dispatch_get_main_queue(), ^{ ShakeNow(Much, Edge, Long); });
#endif
	}

	/** F1: what the phone says about itself, and every tap to feel. */
	static FTunePageMaker Page(TEXT("Phone"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Picture;
		static const TCHAR* const Heats[] = { TEXT("Cool"), TEXT("Warm"), TEXT("Hot"), TEXT("Critical") };
		P.Action(TEXT("How warm the phone is"), [] {}, [] { return FString(Heats[int32(Heat())]); }).OnlyShown();
		P.Action(TEXT("Low Power Mode"), [] {}, [] { return FString(LowPower() ? TEXT("On") : TEXT("Off")); }).OnlyShown();
		P.Action(TEXT("Reduce Motion"), [] {}, [] { return FString(ReduceMotion() ? TEXT("On") : TEXT("Off")); }).OnlyShown();
		P.Number(TEXT("Pretend it's this warm (-1 asks the phone, 0 cool to 3 critical)"), TEXT(""), "PhoneHeat", 1, -1, 3, 0, [] { return double(int32(Pretend)); }, [](double V) { Pretend = int32(V); }).Starts(-1).EveryCar();
		P.Number(TEXT("Pretend Reduce Motion (-1 asks the phone, 0 off, 1 on)"), TEXT(""), "PhoneReduceMotion", 1, -1, 1, 0, [] { return double(int32(PretendReduceMotion)); }, [](double V) { SetPretendReduceMotion(int32(V)); }).Starts(-1).EveryCar();
		P.Action(TEXT("Ask about flashing lights again, on the title"), [] { SMenuScreens::bFlashesAnyway = true; FGameSettings::Get().Tell(SMenuScreens::FlashHint, false); },
			[] { return FString(FGameSettings::Get().WasTold(SMenuScreens::FlashHint) ? TEXT("Answered") : TEXT("Asks on the title")); }).Looks();
		P.Action(TEXT("Try 120, 60, 40 and 30 pictures a second"), [] { const int32 Now = Pace(); const int32 Top = MostFrames() >= 120 ? 120 : 60; Pace(Now > 60 ? 60 : Now > 40 ? 40 : Now > 30 ? 30 : Top); }, [] { const int32 Now = Pace(); return Now ? FString::Printf(TEXT("%d now"), Now) : FString(TEXT("Only on the phone")); });
		static const TCHAR* const Taps[] = { TEXT("light"), TEXT("medium"), TEXT("heavy"), TEXT("soft"), TEXT("hard"), TEXT("tick"), TEXT("good news"), TEXT("careful"), TEXT("bad news") };
		for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Taps)); ++i)
			P.Action(*FString::Printf(TEXT("Feel a tap: %s"), Taps[i]), [i] { Tap(ETap(i)); }, [] { return FString(); });
		P.Action(TEXT("Feel a rumble for a second"), [] { Shake(.7f, .2f, 1.f); }, [] { return FString(); });
	}, [](UWorld*) { return ShowTools(); });
}
