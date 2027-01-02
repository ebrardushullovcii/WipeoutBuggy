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
	/** Only driving counts as a try. A page under a finger runs fast too, and would hide what the last drive brought. */
	static bool bDriving = false;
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

	/** Milliseconds of the three, summed up over some looks. */
	struct FMs
	{
		float X = 0.f, Y = 0.f, Z = 0.f;
		void operator+=(const FMs& B) { X += B.X; Y += B.Y; Z += B.Z; }
		FMs Over(int32 Of) const { const float By = 1.f / float(FMath::Max(Of, 1)); return { X * By, Y * By, Z * By }; }
		bool IsZero() const { return X + Y + Z <= 0.f; }
	};
	/** The last moment of driving, for F1. */
	static struct FSeen { FString Why; double Hz = 0.; float Rate = 0.f, Made = 0.f; int32 Missed = 0; FMs Ms = FMs(); } Seen;
	/** What came of 120 the last time it was asked for. */
	static struct FTry { FString End = TEXT("not tried yet"); double At = 0., Hz = 0.; float Rate = 0.f; int32 Missed = 0; FMs Ms = FMs(); } LastTry;
	/** The same for each way of asking (80..120, exact 120, plain), with 2 and with 3 waiting pictures. Below 0 wasn't tried. */
	static float Brought[3][2] = { { -1.f, -1.f }, { -1.f, -1.f }, { -1.f, -1.f } };
	/** Present-pacing CVar helper (ios.PresentPacing). */
	static bool PresentPacing()
	{
		static IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("ios.PresentPacing"));
		return Var && Var->GetInt() != 0;
	}
	static void SetPresentPacing(bool bOn)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("ios.PresentPacing")))
			Var->Set(bOn ? 1 : 0, ECVF_SetByCode);
	}
	/** Times of the three, summed up since this try began. */
	static FMs TrySum = FMs();
	static int32 TryLooks = 0;
	/** Calls of the display link, ever, and refreshes of the last second for which there was no new picture. */
	static std::atomic<int32> Ticks{ 0 };
	static int32 CountedTicks = 0, Missed = 0;

	static int32 Made()
	{
		static IConsoleVariable* Var = nullptr;
		if (!Var) Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.DoubleMade"));
		return Var ? Var->GetInt() : 0;
	}

	static void CountAnew()
	{
		CountedAt = FPlatformTime::Seconds(); CountedFrames = GFrameCounter; CountedMade = Made(); CountedTicks = Ticks;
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

	static FMs Milliseconds()
	{
		return { float(FPlatformTime::ToMilliseconds(GGameThreadTime)), float(FPlatformTime::ToMilliseconds(GRenderThreadTime)), float(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles())) };
	}

	static void Note(const TCHAR* End)
	{
		LastTry.End = End; LastTry.At = FPlatformTime::Seconds(); LastTry.Hz = FPhoneScreen::Hz(); LastTry.Rate = Rate; LastTry.Missed = Missed;
		LastTry.Ms = TrySum.Over(TryLooks);
		Brought[FMath::Clamp(int32(FPhoneScreen::Ask), 0, 2)][FPhoneScreen::Waiting() == 2 ? 0 : 1] = Rate;
	}

	static void Fail(ESays Who)
	{
		Says = Who;
		Again = FPlatformTime::Seconds() + Wait;
		Note(Who == ESays::Screen ? TEXT("the screen was slow") : TEXT("the phone was slow"));
		UE_LOG(LogTemp, Display, TEXT("PhoneScreen: no 120, the %s. It gave %.0f, the game made %.0f and missed %d. Game, drawing, graphics: %.1f, %.1f, %.1f ms. Tries again in %.0f s"), Who == ESays::Screen ? TEXT("screen doesn't give it") : TEXT("phone can't keep up"), FPhoneScreen::Hz(), Rate, Missed, LastTry.Ms.X, LastTry.Ms.Y, LastTry.Ms.Z, Wait);
		Wait = FMath::Min(Wait * 2., 300.);
		BadScreen = BadPhone = GoodFor = 0.f;
		Since = 0.;
	}

#if !defined(WB_HARNESS)
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([] { bAgain = true; });
		FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { bAgain = true; });
		const TCHAR* const Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("ScreenAskPlain"))) FPhoneScreen::Ask = FPhoneScreen::EAsk::Plain;
		if (FParse::Param(Cmd, TEXT("ScreenNoDoubleWait"))) FPhoneScreen::SetNoDoubleWait(true);
		if (FParse::Param(Cmd, TEXT("ScreenMainLink"))) FPhoneScreen::SetMainLink(true);
		if (FParse::Param(Cmd, TEXT("ScreenDirectLayer"))) FPhoneScreen::SetDirectLayer(true);
		if (FParse::Param(Cmd, TEXT("ScreenPresentPacing"))) SetPresentPacing(true);
	});
#endif

	static FTunePageMaker Page(TEXT("Real 120"), 11, [](FTunePage& P, UTunePanel&)
	{
		using S = FPhoneScreen;
		P.Group = ETuneGroup::Picture;
		// F1 is opened from a page on which nothing moves, so these are from the last drive.
		P.Action(TEXT("Driving: pictures a second, and why"), [] {}, [] { return Seen.Why.IsEmpty() ? FPhoneHeat::Why() : Seen.Why; }).OnlyShown();
		// A slow screen: it gives 60 and nothing is missed. A slow phone: the screen gives 120, and every second refresh is missed.
		P.Action(TEXT("Driving: screen gave, game made, missed"), [] {}, [] { return FString::Printf(TEXT("%.1f, %.0f, %d"), Seen.Hz, Seen.Rate, Seen.Missed); }).OnlyShown();
		P.Action(TEXT("Driving: drawn, made up"), [] {}, [] { return FString::Printf(TEXT("%.0f, %.0f"), FMath::Max(Seen.Rate - Seen.Made, 0.f), Seen.Made); }).OnlyShown();
		P.Action(TEXT("Driving: ms for game, drawing, graphics"), [] {}, [] { return FString::Printf(TEXT("%.1f, %.1f, %.1f"), Seen.Ms.X, Seen.Ms.Y, Seen.Ms.Z); }).OnlyShown();
		P.Action(TEXT("Last try of 120"), [] {}, [] { return LastTry.At > 0. ? FString::Printf(TEXT("%.0f s ago, %s"), FPlatformTime::Seconds() - LastTry.At, *LastTry.End) : LastTry.End; }).OnlyShown();
		P.Action(TEXT("Last try: screen gave, game made, missed"), [] {}, [] { return LastTry.At > 0. ? FString::Printf(TEXT("%.1f, %.0f, %d"), LastTry.Hz, LastTry.Rate, LastTry.Missed) : FString(TEXT("?")); }).OnlyShown();
		P.Action(TEXT("Last try: ms for game, drawing, graphics"), [] {}, [] { return LastTry.At > 0. ? FString::Printf(TEXT("%.1f, %.1f, %.1f"), LastTry.Ms.X, LastTry.Ms.Y, LastTry.Ms.Z) : FString(TEXT("?")); }).OnlyShown();
		P.Action(TEXT("The display link says"), [] {}, []
		{
			const FString Base = S::Link();
			return S::MainLink() ? FString::Printf(TEXT("%s, main %.1f"), *Base, S::MainHz()) : Base;
		}).OnlyShown();
		P.Action(TEXT("The Metal layer"), [] {}, [] { return S::LayerInfo(); }).OnlyShown();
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
			static IConsoleVariable* const MaxFps = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"));
			static IConsoleVariable* const PresPace = IConsoleManager::Get().FindConsoleVariable(TEXT("ios.PresentPacing"));
			static IConsoleVariable* const GtSync = IConsoleManager::Get().FindConsoleVariable(TEXT("r.GTSyncType"));
			static IConsoleVariable* const Lag = IConsoleManager::Get().FindConsoleVariable(TEXT("r.OneFrameThreadLag"));
			return FString::Printf(TEXT("%d, %d, %d (max %.0f, pp %d, gt %d, lag %d)"),
				Sync ? Sync->GetInt() : -1, Step ? Step->GetInt() : -1, Phone::Pace(),
				MaxFps ? MaxFps->GetFloat() : -1.f, PresPace ? PresPace->GetInt() : -1,
				GtSync ? GtSync->GetInt() : -1, Lag ? Lag->GetInt() : -1);
		}).OnlyShown();
		P.Action(TEXT("Try 120 again now"), [] { S::TryAgain(); });
		static const TCHAR* const BroughtLabels[3] = {
			TEXT("80 to 120 brought, with 2 and 3 waiting"),
			TEXT("Exactly 120 brought, with 2 and 3 waiting"),
			TEXT("Unreal's own brought, with 2 and 3 waiting")
		};
		for (int32 i = 0; i < 3; ++i)
			P.Action(BroughtLabels[i], [] {}, [i]
			{
				const auto Say = [](float Of) { return Of < 0.f ? FString(TEXT("?")) : FString::Printf(TEXT("%.0f"), Of); };
				return Say(Brought[i][0]) + TEXT(", ") + Say(Brought[i][1]);
			}).OnlyShown();
		P.Choice(TEXT("How the screen is asked for 120"), "ScreenAsk", [] { return TArray<FString>{ TEXT("80 to 120"), TEXT("Exactly 120"), TEXT("Unreal's own (no range)") }; }, [] { return int32(S::Ask); }, [](int32 I) { S::Ask = S::EAsk(FMath::Clamp(I, 0, 2)); S::SyncDisplay(); S::TryAgain(); }).Starts(0.0);
		P.Choice(TEXT("Pictures that may wait for the screen"), "ScreenWaiting", [] { return TArray<FString>{ TEXT("2"), TEXT("3") }; }, [] { return S::Waiting() == 2 ? 0 : 1; }, [](int32 I) { S::SetWaiting(I == 0 ? 2 : 3); S::TryAgain(); }).Starts(1.0);
		P.Switch(TEXT("Skip double-wait at 120 (Metal paces directly)"), "ScreenNoDoubleWait", [] { return S::NoDoubleWait(); }, [](bool b) { S::SetNoDoubleWait(b); S::TryAgain(); }).Starts(0.0);
		P.Switch(TEXT("Present with minimum duration (ios.PresentPacing)"), "ScreenPresentPacing", [] { return PresentPacing(); }, [](bool b) { SetPresentPacing(b); S::TryAgain(); }).Starts(0.0);
		P.Switch(TEXT("Main-thread ProMotion link (common modes)"), "ScreenMainLink", [] { return S::MainLink(); }, [](bool b) { S::SetMainLink(b); S::TryAgain(); }).Starts(0.0);
		P.Switch(TEXT("Direct Metal layer (framebufferOnly)"), "ScreenDirectLayer", [] { return S::DirectLayer(); }, [](bool b) { S::SetDirectLayer(b); S::TryAgain(); }).Starts(0.0);
		P.Switch(TEXT("Make up pictures even when the screen only gives 60"), "ScreenAnyway", [] { return bAnyway; }, [](bool b) { bAnyway = b; S::TryAgain(); }).Starts(0.0);
	}, [](UWorld*) { return FPhoneHeat::On(); });
}

void FPhoneScreen::Tick(double Target)
{
	using namespace PhoneScreenLocal;
	if (Target <= 0.) return;
	++Ticks;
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
	if (!bDriving || FPlatformTime::Seconds() < Again) return 60;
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
		Missed = FMath::Max(FMath::RoundToInt((double(Ticks - CountedTicks) - double(GFrameCounter - CountedFrames)) / Took), 0);
		bCounted = Took < 1.5; // after a longer one the game was away or loading
		CountAnew();
	}
	if (bDrives)
	{
		// The average of each whole second, and shown one second late: opening a page takes the game a moment itself, and that isn't driving.
		static FMs Sum = FMs(), Before = FMs();
		static int32 Looks = 0;
		Sum += Milliseconds();
		++Looks;
		if (bCounted)
		{
			if (!Before.IsZero()) Seen.Ms = Before;
			Before = Sum.Over(Looks);
			Sum = FMs(); Looks = 0;
		}
		if (bCounted) { Seen.Why = FPhoneHeat::Why(); Seen.Hz = Hz(); Seen.Rate = Rate; Seen.Made = MadeRate; Seen.Missed = Missed; }
	}
	bDriving = bDrives;
	if (Pictures <= 60 || !bDrives || Trusts()) { Since = 0.; BadScreen = BadPhone = GoodFor = 0.f; return; }
	if (Since <= 0.) { Since = Now; TrySum = FMs(); TryLooks = 0; return; }
	TrySum += Milliseconds(); ++TryLooks;
	const double Gives = Hz();
	if (Gives <= 0.) return;
	BadScreen = Gives < Enough ? BadScreen + Dt : 0.f;
	if (BadScreen >= Patience) { Fail(ESays::Screen); return; }
	if (!bMakesUp || !bCounted) return;
	if (Rate < Enough) { GoodFor = 0.f; if ((BadPhone += 1.f) >= Patience) Fail(ESays::Phone); return; }
	BadPhone = 0.f;
	Says = ESays::Good;
	Note(TEXT("it came"));
	TrySum = FMs(); TryLooks = 0;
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
namespace PhoneScreenStub
{
	static int32 StubWaiting = 3;
	static bool bStubNoDoubleWait = false;
	static bool bStubMainLink = false;
	static bool bStubDirectLayer = false;
}
FString FPhoneScreen::Asked() { return TEXT("nothing, this isn't an iPhone"); }
FString FPhoneScreen::Link() { return TEXT("?"); }
void FPhoneScreen::Wish(int32) {}
int32 FPhoneScreen::Waiting() { return PhoneScreenStub::StubWaiting; }
void FPhoneScreen::SetWaiting(int32 Num) { PhoneScreenStub::StubWaiting = FMath::Clamp(Num, 2, 3); }
bool FPhoneScreen::NoDoubleWait() { return PhoneScreenStub::bStubNoDoubleWait; }
void FPhoneScreen::SetNoDoubleWait(bool bOn) { PhoneScreenStub::bStubNoDoubleWait = bOn; }
bool FPhoneScreen::MainLink() { return PhoneScreenStub::bStubMainLink; }
void FPhoneScreen::SetMainLink(bool bOn) { PhoneScreenStub::bStubMainLink = bOn; }
double FPhoneScreen::MainHz() { return 0.; }
bool FPhoneScreen::DirectLayer() { return PhoneScreenStub::bStubDirectLayer; }
void FPhoneScreen::SetDirectLayer(bool bOn) { PhoneScreenStub::bStubDirectLayer = bOn; }
FString FPhoneScreen::LayerInfo()
{
	return FString::Printf(TEXT("waiting %d, fbOnly %s, desktop"),
		PhoneScreenStub::StubWaiting, PhoneScreenStub::bStubDirectLayer ? TEXT("on") : TEXT("off"));
}
int32 FPhoneScreen::OldNumber() { return -1; }
void FPhoneScreen::SyncDisplay() {}
#endif
