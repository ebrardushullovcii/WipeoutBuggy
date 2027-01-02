#include "PhoneScreen.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/ScopeLock.h"
#include "Phone.h"
#include "PhoneHeat.h"
#include "RHI.h"
#include "RenderCore.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"
#include <atomic>

namespace PhoneScreenLocal
{
	/** The display link's own times, written by its thread. */
	static FCriticalSection Lock;
	static constexpr int32 Room = 64;
	static double Times[Room];
	static int32 Num = 0, Skip = 0;
	static double Heard = 0.;

	enum class ESays : uint8 { Trying, Good, Screen, Phone };
	static ESays Says = ESays::Trying;
	static constexpr double Enough = 100.;
	static constexpr float Patience = 2.f;
	static float BadScreen = 0.f, BadPhone = 0.f, GoodFor = 0.f;
	static double Since = 0., Again = 0., Wait = 30.;
	static std::atomic<bool> bAgain{ false };
	/** F1: make up pictures whatever the screen says. */
	static bool bAnyway = false;

	/** Pictures of the last second, and how many of them were made up. */
	static double CountedAt = 0.;
	static uint64 CountedFrames = 0;
	static int32 CountedMade = 0;
	static float Rate = 0.f, MadeRate = 0.f;

	/** The last moment of driving, for F1. */
	static struct FSeen { FString Why; double Hz = 0.; float Rate = 0.f, Made = 0.f, Game = 0.f, Draw = 0.f, Chip = 0.f; } Seen;
	/** What came of 120 the last time it was asked for. */
	static FString Tried = TEXT("not yet");

	static int32 Made()
	{
		static IConsoleVariable* Var = nullptr;
		if (!Var) Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.DoubleMade"));
		return Var ? Var->GetInt() : 0;
	}

	static void CountAnew()
	{
		CountedAt = FPlatformTime::Seconds(); CountedFrames = GFrameCounter; CountedMade = Made();
	}

	static bool Trusts()
	{
#if defined(WB_HARNESS)
		return true;
#else
		static const bool bTold = FParse::Param(FCommandLine::Get(), TEXT("PhoneTrustScreen"));
		if (bTold || bAnyway || FApp::UseFixedTimeStep()) return true;
#if PLATFORM_IOS
		return false;
#else
		static const bool bPretends = FCString::Strifind(FCommandLine::Get(), TEXT("-PhoneScreen=")) != nullptr;
		return !bPretends; // a computer has no such link
#endif
#endif
	}

	static void Fail(ESays Who)
	{
		Says = Who;
		Again = FPlatformTime::Seconds() + Wait;
		UE_LOG(LogTemp, Display, TEXT("PhoneScreen: no 120, the %s. It gave %.0f, the game made %.0f. Tries again in %.0f s"), Who == ESays::Screen ? TEXT("screen doesn't give it") : TEXT("phone can't keep up"), FPhoneScreen::Hz(), Rate, Wait);
		Tried = FString::Printf(TEXT("asked %s, screen %.0f, game %.0f"), *FPhoneScreen::Asked(), FPhoneScreen::Hz(), Rate);
		Wait = FMath::Min(Wait * 2., 300.);
		BadScreen = BadPhone = GoodFor = 0.f;
		Since = 0.;
	}

#if !defined(WB_HARNESS)
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([] { bAgain = true; });
		FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { bAgain = true; });
	});
#endif

	static FTunePageMaker Page(TEXT("Real 120"), 11, [](FTunePage& P, UTunePanel&)
	{
		using S = FPhoneScreen;
		P.Group = ETuneGroup::Picture;
		// F1 is opened from a page on which nothing moves, so these are from the last drive.
		P.Action(TEXT("Driving: pictures a second, and why"), [] {}, [] { return Seen.Why.IsEmpty() ? FPhoneHeat::Why() : Seen.Why; }).OnlyShown();
		P.Action(TEXT("Driving: the screen gave, measured"), [] {}, [] { return FString::Printf(TEXT("%s of %d"), Seen.Hz > 0. ? *FString::Printf(TEXT("%.1f"), Seen.Hz) : TEXT("?"), FPhoneHeat::MostFrames()); }).OnlyShown();
		P.Action(TEXT("Driving: the game made"), [] {}, [] { return FString::Printf(TEXT("%.0f: %.0f drawn, %.0f made up"), Seen.Rate, FMath::Max(Seen.Rate - Seen.Made, 0.f), Seen.Made); }).OnlyShown();
		P.Action(TEXT("Driving: ms for game, drawing, graphics"), [] {}, [] { return FString::Printf(TEXT("%.1f, %.1f, %.1f"), Seen.Game, Seen.Draw, Seen.Chip); }).OnlyShown();
		P.Action(TEXT("The last try of 120"), [] {}, [] { return Tried; }).OnlyShown();
		P.Action(TEXT("Right now: screen, game"), [] {}, [] { return FString::Printf(TEXT("%.1f, %.0f"), S::Hz(), Rate); }).OnlyShown();
		P.Action(TEXT("The phone"), [] {}, []
		{
			static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot"), TEXT("very hot") };
			static IConsoleVariable* const Size = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
			return FString::Printf(TEXT("%s, Low Power Mode %s, size %.0f %%"), Names[FMath::Min(int32(Phone::Heat()), 3)], Phone::LowPower() ? TEXT("on") : TEXT("off"), Size ? Size->GetFloat() : 0.f);
		}).OnlyShown();
		P.Action(TEXT("The engine: sync, interval, pace"), [] {}, []
		{
			static IConsoleVariable* const Sync = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync"));
			static IConsoleVariable* const Step = IConsoleManager::Get().FindConsoleVariable(TEXT("rhi.SyncInterval"));
			return FString::Printf(TEXT("%d, %d, %d"), Sync ? Sync->GetInt() : -1, Step ? Step->GetInt() : -1, Phone::Pace());
		}).OnlyShown();
		P.Action(TEXT("Try 120 again now"), [] { S::TryAgain(); });
		P.Choice(TEXT("How the screen is asked for 120"), "ScreenAsk", [] { return TArray<FString>{ TEXT("80 to 120"), TEXT("Exactly 120") }; }, [] { return int32(S::Ask); }, [](int32 I) { S::Ask = S::EAsk(FMath::Clamp(I, 0, 1)); S::TryAgain(); });
		P.Choice(TEXT("Pictures that may wait for the screen"), "ScreenWaiting", [] { return TArray<FString>{ TEXT("2"), TEXT("3") }; }, [] { return S::Waiting() == 2 ? 0 : 1; }, [](int32 I) { S::SetWaiting(I == 0 ? 2 : 3); S::TryAgain(); }).Starts(1.0);
		P.Switch(TEXT("Make up pictures even when the screen only gives 60"), "ScreenAnyway", [] { return bAnyway; }, [](bool b) { bAnyway = b; S::TryAgain(); });
	}, [](UWorld*) { return FPhoneHeat::On(); });
}

void FPhoneScreen::Tick(double Target)
{
	using namespace PhoneScreenLocal;
	if (Target <= 0.) return;
	FScopeLock Held(&Lock);
	Heard = FPlatformTime::Seconds();
	if (Skip > 0) { --Skip; return; }
	Times[Num++ % Room] = Target;
}

void FPhoneScreen::Fresh()
{
	using namespace PhoneScreenLocal;
	FScopeLock Held(&Lock);
	Num = 0;
	Skip = 3; // the first ones still come at the old rate
}

double FPhoneScreen::Hz()
{
	using namespace PhoneScreenLocal;
#if !UE_BUILD_SHIPPING && !defined(WB_HARNESS)
	static const double Given = [] { float N = 0.f; FParse::Value(FCommandLine::Get(), TEXT("PhoneScreen="), N); return double(N); }();
	if (Given > 0.) return Given;
#endif
	FScopeLock Held(&Lock);
	if (Num < 12 || FPlatformTime::Seconds() - Heard > .5) return 0.;
	const double Last = Times[(Num - 1) % Room];
	int32 Steps = 0;
	double First = Last;
	for (int32 i = 1; i < FMath::Min(Num, Room); ++i)
	{
		const double At = Times[(Num - 1 - i) % Room];
		if (Last - At > .5) break;
		First = At; Steps = i;
	}
	return Last > First ? Steps / (Last - First) : 0.;
}

int32 FPhoneScreen::Allow(int32 Wanted)
{
	using namespace PhoneScreenLocal;
	if (Wanted <= 60 || Trusts() || Says == ESays::Trying || Says == ESays::Good) return Wanted;
	if (FPlatformTime::Seconds() < Again) return 60;
	Says = ESays::Trying;
	return Wanted;
}

bool FPhoneScreen::MayMakeUp()
{
	using namespace PhoneScreenLocal;
	return Trusts() || (Says != ESays::Screen && Says != ESays::Phone && Hz() >= Enough);
}

bool FPhoneScreen::Failed() { using namespace PhoneScreenLocal; return Says == ESays::Screen || Says == ESays::Phone; }

const TCHAR* FPhoneScreen::Why()
{
	return PhoneScreenLocal::Says == PhoneScreenLocal::ESays::Screen ? TEXT("your iPhone only gives 60 right now") : TEXT("your iPhone can't keep up with 120 here");
}

void FPhoneScreen::TryAgain()
{
	using namespace PhoneScreenLocal;
	Says = ESays::Trying;
	Again = Since = 0.;
	Wait = 30.;
	BadScreen = BadPhone = GoodFor = 0.f;
	Fresh();
}

void FPhoneScreen::Look(float Dt, int32 Pictures, bool bMakesUp, bool bDrives)
{
	using namespace PhoneScreenLocal;
	if (bAgain.exchange(false)) TryAgain();
	const double Now = FPlatformTime::Seconds();
	static bool bMade = false;
	static int32 Were = 0;
	if (Pictures != Were) { Were = Pictures; Fresh(); CountAnew(); }
	if (bMade != bMakesUp) { bMade = bMakesUp; BadPhone = 0.f; CountAnew(); }
	bool bCounted = false;
	if (Now - CountedAt >= 1.)
	{
		const double Took = Now - CountedAt;
		Rate = float(double(GFrameCounter - CountedFrames) / Took);
		MadeRate = float(double(Made() - CountedMade) / Took);
		bCounted = Took < 1.5; // after a longer one the game was away or loading
		CountAnew();
	}
	if (bDrives)
	{
		// The average of each whole second, and shown one second late: opening a page takes the game a moment itself, and that isn't driving.
		static FVector3f Sum = FVector3f::ZeroVector, Before = FVector3f::ZeroVector;
		static int32 Looks = 0;
		Sum += FVector3f(float(FPlatformTime::ToMilliseconds(GGameThreadTime)), float(FPlatformTime::ToMilliseconds(GRenderThreadTime)), float(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles())));
		++Looks;
		if (bCounted)
		{
			if (!Before.IsZero()) { Seen.Game = Before.X; Seen.Draw = Before.Y; Seen.Chip = Before.Z; }
			Before = Sum / float(Looks);
			Sum = FVector3f::ZeroVector; Looks = 0;
		}
		if (bCounted) { Seen.Why = FPhoneHeat::Why(); Seen.Hz = Hz(); Seen.Rate = Rate; Seen.Made = MadeRate; }
	}
	if (Pictures <= 60 || Trusts()) { Since = 0.; BadScreen = BadPhone = GoodFor = 0.f; return; }
	if (Since <= 0.) { Since = Now; return; }
	const double Gives = Hz();
	if (Gives <= 0.) return;
	BadScreen = Gives < Enough ? BadScreen + Dt : 0.f;
	if (BadScreen >= Patience) { Fail(ESays::Screen); return; }
	if (!bMakesUp || !bCounted) return;
	if (Rate < Enough) { GoodFor = 0.f; if ((BadPhone += 1.f) >= Patience) Fail(ESays::Phone); return; }
	BadPhone = 0.f;
	Says = ESays::Good;
	Tried = FString::Printf(TEXT("asked %s, screen %.0f, game %.0f"), *Asked(), Gives, Rate);
	if ((GoodFor += 1.f) >= 20.f) Wait = 30.;
}

FString FPhoneScreen::Counter(float FrameTime)
{
	using namespace PhoneScreenLocal;
	const int32 Now = FMath::RoundToInt(1.f / FMath::Max(FrameTime, .001f));
	if (!FPhoneHeat::On() || !FPhoneHeat::Wants120()) return FString::FromInt(Now);
	return FString::Printf(TEXT("%d, screen %.0f, %.0f made up"), Now, Hz(), MadeRate);
}

#if !PLATFORM_IOS || defined(WB_HARNESS)
FString FPhoneScreen::Asked() { return TEXT("nothing, this isn't an iPhone"); }
int32 FPhoneScreen::Waiting() { return 0; }
void FPhoneScreen::SetWaiting(int32) {}
#endif
