#include "PhoneApp.h"
#include "Phone.h"
#include "PhoneQuickStart.h"
#include "Dom/JsonObject.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "HAL/CriticalSection.h"
#include "HAL/PlatformTime.h"
#include "MenuScreens.h"
#include "Misc/CoreDelegates.h"
#include "Misc/ScopeLock.h"
#include "Profile.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TunePanel.h"
#include <atomic>

#if !defined(WB_HARNESS)
#include "Async/TaskGraphInterfaces.h"
#include "AudioDevice.h"
#include "AudioThread.h"
#include "ContentStreaming.h"
#include "CoreGlobals.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/PlatformApplicationMisc.h"
#include "HAL/PlatformMemory.h"
#include "HAL/PlatformMisc.h"
#include "RenderingThread.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectThreadContext.h"
#endif

#if PLATFORM_IOS
#include "IOS/IOSAppDelegate.h"
#import <AVFoundation/AVFoundation.h>
#import <GameController/GameController.h>
#import <UIKit/UIKit.h>
#endif

// ============================================================================
// FRaceResume: interrupted race -> Continue returns to start of that race
// ============================================================================

namespace
{
	/** ERaceFor, as the file says it. */
	const TArray<FString>& Kinds() { static const TArray<FString> K = { TEXT("nothing"), TEXT("cup"), TEXT("trial"), TEXT("duel"), TEXT("daily"), TEXT("free") }; return K; }
}

FRaceResume& FRaceResume::Get()
{
	static FRaceResume One;
	return One;
}

void FRaceResume::Reset()
{
	bRead = false;
	Race = NAME_None;
	LastFolder.Reset();
}

void FRaceResume::Open()
{
	const FString Folder = FSafeFile::Folder();
	const bool bTest = FSafeFile::IsTest();
	if (bRead && Folder == LastFolder && bTest == bLastTest) return;
	bRead = true;
	LastFolder = Folder;
	bLastTest = bTest;
	File = FSafeFile(TEXT("Race"), bTest);
	FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
	const TSharedPtr<FJsonObject> Root = File.Load(Found);
	FString Name;
	if (Root && Root->TryGetStringField(TEXT("race"), Name) && !Name.IsEmpty() && Name.Len() < NAME_SIZE)
		Race = FName(*Name);
	else
		Race = NAME_None;
	What = FRaceStart();
	What.For = ERaceFor::Free; What.Name = What.Setup.Course = Race;
	FString Kind, For, Setup;
	FRaceSetup Was;
	if (Race.IsNone() || !Root->TryGetStringField(TEXT("for"), Kind) || !Root->TryGetStringField(TEXT("name"), For) || !Root->TryGetStringField(TEXT("setup"), Setup)) return;
	const int32 Found2 = Kinds().IndexOfByKey(Kind);
	if (Found2 <= 0 || For.IsEmpty() || For.Len() >= NAME_SIZE || !FRaceSetup::FromText(Setup, Was) || Was.Course != Race) return;
	What.For = ERaceFor(Found2); What.Name = FName(*For); What.Setup = Was;
}

void FRaceResume::Keep(FName InRace)
{
	if (InRace.IsNone()) { Clear(); return; }
	Open();
	FRaceStart Is = FRaceClub::Now;
	if (!FRaceClub::IsOn() || Is.Setup.Course != InRace) { Is = FRaceStart(); Is.For = ERaceFor::Free; Is.Name = Is.Setup.Course = InRace; }
	if (Race == InRace && What.For == Is.For && What.Name == Is.Name && What.Setup == Is.Setup) return;
	Race = InRace; What = Is;
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("version"), 1);
	Root->SetStringField(TEXT("race"), InRace.ToString());
	Root->SetStringField(TEXT("for"), Kinds()[int32(Is.For)]);
	Root->SetStringField(TEXT("name"), Is.Name.ToString());
	Root->SetStringField(TEXT("setup"), Is.Setup.ToText());
	File.Save(Root);
}

void FRaceResume::Clear()
{
	Open();
	if (Race.IsNone()) return;
	Race = NAME_None;
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("version"), 1);
	File.Save(Root);
}

FName FRaceResume::Pending()
{
	Open();
	return Race;
}

bool FRaceResume::Has(const UProfile& Me)
{
	const FName PendingRace = Pending();
	if (PendingRace.IsNone()) return false;
	const FRaceTrackRow& Track = FRaceData::Get().Track(PendingRace);
	if (Track.Name != PendingRace || Track.Level().IsEmpty()) return false;
	if (!SMenuScreens::IsRaceThere(PendingRace)) return false;
	if (What.For == ERaceFor::Cup) { const FRaceCupRun Run = FRaceClub::Run(Me); return Run.IsOn() && Run.Cup == What.Name && !Run.IsOver(); }
	return What.For == ERaceFor::Duel || What.For == ERaceFor::Daily || FRaceClub::IsCourseOpen(Me, PendingRace);
}

FRaceStart FRaceResume::Start(const UProfile& Me)
{
	Open();
	if (What.For == ERaceFor::Cup) return FRaceClub::CupRace(FRaceClub::Run(Me));
	return What.For == ERaceFor::Daily ? FRaceClub::DailyRace(FRaceClub::Today() + FRaceClub::DayOff) : What;
}

// ============================================================================
// FPhoneApp: iOS app citizenship (screen lock, audio, memory, pad, rotation)
// ============================================================================

namespace FPhoneApp
{
	bool bPretendOtherMusic = false;
	int32 PretendPad = -1;

	namespace
	{
		std::atomic<bool> bInitialized{ false };
		std::atomic<bool> bOtherAudioActive{ false };
		std::atomic<bool> bKeepAwake{ false };
		std::atomic<int32> OrientCount{ 0 };
		std::atomic<int32> MemWarnCount{ 0 };
#if !defined(WB_HARNESS)
		std::atomic<bool> bInMapLoad{ false };
#endif
		double LastMemWarnSec = -100.0;
		FCriticalSection AudioRouteLock;
		FString LastAudioRoute = TEXT("Default");
		TFunction<void()> SaveHook;

#if PLATFORM_IOS
		static FString RefreshOtherAudioAndRoute()
		{
			FString RouteText;
			@autoreleasepool
			{
				AVAudioSession* Session = [AVAudioSession sharedInstance];
				const bool bSilenceMusic = Session.secondaryAudioShouldBeSilencedHint == YES;
				bOtherAudioActive.store(bSilenceMusic, std::memory_order_relaxed);

				AVAudioSessionRouteDescription* Route = Session.currentRoute;
				if (Route && Route.outputs.count > 0)
				{
					AVAudioSessionPortDescription* Out = Route.outputs.firstObject;
					const FString PortName = FString(Out.portName);
					const FString PortType = FString(Out.portType);
					RouteText = FString::Printf(TEXT("%s (%s)"), *PortName, *PortType);
				}
			}
			FScopeLock Lock(&AudioRouteLock);
			if (!RouteText.IsEmpty()) LastAudioRoute = RouteText;
			return LastAudioRoute;
		}

		static std::atomic<bool> bNeedAudioResume{ false };

		static void ResumeAudioContextOnGameThread()
		{
#if !defined(WB_HARNESS)
			if (FTaskGraphInterface::IsRunning())
			{
				FFunctionGraphTask::CreateAndDispatchWhenReady([]()
				{
					if (GEngine && GEngine->GetMainAudioDevice())
					{
						FAudioThread::RunCommandOnAudioThread([]()
						{
							if (GEngine && GEngine->GetMainAudioDevice())
							{
								GEngine->GetMainAudioDevice()->ResumeContext();
							}
						}, TStatId());
					}
				}, TStatId(), nullptr, ENamedThreads::GameThread);
			}
#endif
		}

		static void EnsureAudioAliveOnGameThread(bool bReactivateSession)
		{
			if (bReactivateSession)
			{
				dispatch_async(dispatch_get_main_queue(), ^{
					const bool bActive = ([UIApplication sharedApplication].applicationState == UIApplicationStateActive);
					if (bActive)
					{
						bNeedAudioResume.store(false, std::memory_order_release);
						[[IOSAppDelegate GetDelegate] ToggleAudioSession:true];
					}
					else
					{
						// Interruption ended while still Inactive (e.g. call sheet animating away): finish waking audio on Reactivated.
						bNeedAudioResume.store(true, std::memory_order_release);
					}
					RefreshOtherAudioAndRoute();
					// Resume the audio device only after AVAudioSession reactivation completes on the main queue.
					if (bActive)
					{
						ResumeAudioContextOnGameThread();
					}
				});
				return;
			}
			ResumeAudioContextOnGameThread();
		}
#endif
	}

	void Init()
	{
		if (bInitialized.exchange(true)) return;

#if !defined(WB_HARNESS)
		FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&)
		{
			bInMapLoad.store(true, std::memory_order_release);
		});
		FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([](UWorld*)
		{
			bInMapLoad.store(false, std::memory_order_release);
		});
		FCoreDelegates::ApplicationReceivedScreenOrientationChangedNotificationDelegate.AddLambda([](int32)
		{
			NoteOrientationChanged();
		});
		FCoreDelegates::OnSafeFrameChangedEvent.AddLambda([]()
		{
			NoteOrientationChanged();
		});
		FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([]()
		{
#if PLATFORM_IOS
			RefreshOtherAudioAndRoute();
			SyncPadStyle();
			if (bNeedAudioResume.exchange(false, std::memory_order_acq_rel))
			{
				EnsureAudioAliveOnGameThread(true);
			}
#endif
		});
		FCoreDelegates::AudioInterruptionDelegate.AddLambda([](bool bInterrupted)
		{
#if PLATFORM_IOS
			if (!bInterrupted)
			{
				// Guarantee CoreAudio resumes even when iOS omits AVAudioSessionInterruptionOptionShouldResume.
				EnsureAudioAliveOnGameThread(true);
			}
#else
			(void)bInterrupted;
#endif
		});
#endif

#if PLATFORM_IOS
		RefreshOtherAudioAndRoute();
		SyncPadStyle();

		// Secondary audio hint: Spotify / Apple Music / Podcasts started or stopped.
		[[NSNotificationCenter defaultCenter] addObserverForName:AVAudioSessionSilenceSecondaryAudioHintNotification object:nil queue:nil usingBlock:^(NSNotification* Note)
		{
			NSNumber* TypeNum = Note.userInfo[AVAudioSessionSilenceSecondaryAudioHintTypeKey];
			if (TypeNum)
			{
				const bool bBegin = TypeNum.unsignedIntegerValue == AVAudioSessionSilenceSecondaryAudioHintTypeBegin;
				bOtherAudioActive.store(bBegin, std::memory_order_relaxed);
				UE_LOG(LogTemp, Display, TEXT("PhoneApp: other app audio %s -> game music %s (effects stay on)"),
					bBegin ? TEXT("started") : TEXT("stopped"),
					bBegin ? TEXT("muted") : TEXT("restored"));
			}
			else
			{
				RefreshOtherAudioAndRoute();
			}
		}];

		// Route changes: headphones plugged/unplugged, Bluetooth/AirPods connect or run out of battery.
		[[NSNotificationCenter defaultCenter] addObserverForName:AVAudioSessionRouteChangeNotification object:nil queue:nil usingBlock:^(NSNotification* Note)
		{
			const NSUInteger Reason = [Note.userInfo[AVAudioSessionRouteChangeReasonKey] unsignedIntegerValue];
			const FString RouteSummary = RefreshOtherAudioAndRoute();
			UE_LOG(LogTemp, Display, TEXT("PhoneApp: audio route changed (reason=%lu) -> %s"), (unsigned long)Reason, *RouteSummary);
			if (Reason == AVAudioSessionRouteChangeReasonOldDeviceUnavailable
				|| Reason == AVAudioSessionRouteChangeReasonNewDeviceAvailable
				|| Reason == AVAudioSessionRouteChangeReasonRouteConfigurationChange
				|| Reason == AVAudioSessionRouteChangeReasonCategoryChange)
			{
				EnsureAudioAliveOnGameThread(true);
			}
		}];

		// Rare iOS audio daemon reset: re-establish Ambient category and wake Unreal audio.
		[[NSNotificationCenter defaultCenter] addObserverForName:AVAudioSessionMediaServicesWereResetNotification object:nil queue:nil usingBlock:^(NSNotification*)
		{
			UE_LOG(LogTemp, Warning, TEXT("PhoneApp: AVAudioSession media services reset -> restoring audio"));
			EnsureAudioAliveOnGameThread(true);
		}];

		// Low-memory warning: Unreal's built-in handler only logs; free reloadable caches on GameThread.
		[[NSNotificationCenter defaultCenter] addObserverForName:UIApplicationDidReceiveMemoryWarningNotification object:nil queue:nil usingBlock:^(NSNotification*)
		{
			if (FTaskGraphInterface::IsRunning())
			{
				FFunctionGraphTask::CreateAndDispatchWhenReady([]()
				{
					HandleMemoryWarning(nullptr);
				}, TStatId(), nullptr, ENamedThreads::GameThread);
			}
		}];
#endif
	}

	void SetPlaying(bool bPlaying)
	{
		if (!Fingers::Has()) return;
		const bool bPrev = bKeepAwake.exchange(bPlaying, std::memory_order_relaxed);
		if (bPrev == bPlaying) return;
#if !defined(WB_HARNESS)
		// Disable screensaver (idleTimerDisabled = YES) while playing; re-enable on menus/pause so screen dims after a few minutes.
		FPlatformApplicationMisc::ControlScreensaver(bPlaying
			? FPlatformApplicationMisc::EScreenSaverAction::Disable
			: FPlatformApplicationMisc::EScreenSaverAction::Enable);
#endif
		UE_LOG(LogTemp, Display, TEXT("PhoneApp: screen auto-lock %s"), bPlaying ? TEXT("disabled (playing)") : TEXT("enabled (menu/pause)"));
	}

	bool IsKeepingAwake()
	{
		return bKeepAwake.load(std::memory_order_relaxed);
	}

	bool IsOtherMusicPlaying()
	{
		return bPretendOtherMusic || bOtherAudioActive.load(std::memory_order_relaxed);
	}

	float MusicScale()
	{
		return IsOtherMusicPlaying() ? 0.f : 1.f;
	}

	bool HasPad()
	{
		if (PretendPad >= 0) return PretendPad > 0;
#if PLATFORM_IOS
		@autoreleasepool
		{
			if ([GCController controllers].count > 0) return true;
		}
#endif
#if !defined(WB_HARNESS)
		return FSlateApplication::IsInitialized() && FSlateApplication::Get().IsGamepadAttached();
#else
		return false;
#endif
	}

	void SyncPadStyle()
	{
		if (PretendPad > 0)
		{
			FGameSettings::ActiveStyle = EPadStyle::PlayStation;
			return;
		}
#if PLATFORM_IOS
		@autoreleasepool
		{
			for (GCController* Pad in [GCController controllers])
			{
				if (!Pad || !Pad.extendedGamepad) continue;
				const FString Category = Pad.productCategory ? FString(Pad.productCategory) : FString();
				if ([Pad.extendedGamepad isKindOfClass:[GCDualSenseGamepad class]]
					|| [Pad.extendedGamepad isKindOfClass:[GCDualShockGamepad class]]
					|| Category.Contains(TEXT("DualSense")) || Category.Contains(TEXT("DualShock")))
				{
					FGameSettings::ActiveStyle = EPadStyle::PlayStation;
					return;
				}
				if ([Pad.extendedGamepad isKindOfClass:[GCXboxGamepad class]] || Category.Contains(TEXT("Xbox")))
				{
					FGameSettings::ActiveStyle = EPadStyle::Xbox;
					return;
				}
				if (Category.Contains(TEXT("Nintendo")) || Category.Contains(TEXT("Switch")) || Category.Contains(TEXT("Joy-Con")))
				{
					FGameSettings::ActiveStyle = EPadStyle::Switch;
					return;
				}
			}
		}
#endif
	}

	int32 OrientationEpoch()
	{
		return OrientCount.load(std::memory_order_relaxed);
	}

	void NoteOrientationChanged()
	{
		OrientCount.fetch_add(1, std::memory_order_relaxed);
	}

	void SetSaveHook(TFunction<void()> Hook)
	{
		SaveHook = MoveTemp(Hook);
	}

	int32 MemoryWarningCount()
	{
		return MemWarnCount.load(std::memory_order_relaxed);
	}

	void HandleMemoryWarning(UWorld* World)
	{
		const double Now = FPlatformTime::Seconds();
		if (Now - LastMemWarnSec < 2.0) return;
		LastMemWarnSec = Now;
		const int32 Count = MemWarnCount.fetch_add(1, std::memory_order_relaxed) + 1;

#if !defined(WB_HARNESS)
		const FPlatformMemoryStats Before = FPlatformMemory::GetStats();
#endif
		// 1. Proactively save progress first in case iOS Jetsam still terminates us right after the warning.
		if (SaveHook) SaveHook();

		// 2. Release all reloadable quick-start caches (extra maps, crowds, portraits, UI sound & screen textures).
		FPhoneQuickStart::ReleaseMemoryCache(TEXT("PhoneApp memory warning"));
		Sign::LetGo();

#if !defined(WB_HARNESS)
		// 3. Drop unneeded streamed mips and flush GC + RHI + OS allocator pages back to iOS.
		// Never run TrimMemory() during map/async loading or PostLoad: TrimMemory calls synchronous
		// CollectGarbage(..., true), which flushes the async loading queue into RAM right during a Jetsam warning.
		IStreamingManager::Get().StreamAllResources(0.f);
		const bool bSafeForGc = GEngine && !IsGarbageCollecting() && !IsAsyncLoading() && !bInMapLoad.load(std::memory_order_acquire) && !FUObjectThreadContext::Get().IsRoutingPostLoad;
		if (bSafeForGc)
		{
			GEngine->TrimMemory();
		}
		else
		{
			FlushRenderingCommands();
		}
		FMemory::Trim(true);

		const FPlatformMemoryStats After = FPlatformMemory::GetStats();
		UE_LOG(LogTemp, Warning, TEXT("PhoneApp: memory warning #%d handled (used %.1f -> %.1f MB, avail %.1f -> %.1f MB)"),
			Count,
			Before.UsedPhysical / 1048576.0, After.UsedPhysical / 1048576.0,
			Before.AvailablePhysical / 1048576.0, After.AvailablePhysical / 1048576.0);
#else
		(void)World;
		(void)Count;
#endif
	}

	FString AudioRouteSummary()
	{
		FString RouteCopy;
		{
			FScopeLock Lock(&AudioRouteLock);
			RouteCopy = LastAudioRoute;
		}
		return FString::Printf(TEXT("%s, other music: %s"),
			*RouteCopy,
			IsOtherMusicPlaying() ? TEXT("yes (ours muted)") : TEXT("no"));
	}

	FString StatusSummary()
	{
		return FString::Printf(TEXT("Screen: %s | Pad: %s | Mem warnings: %d | Flips: %d"),
			IsKeepingAwake() ? TEXT("awake") : TEXT("can sleep"),
			HasPad() ? TEXT("attached") : TEXT("none"),
			MemoryWarningCount(),
			OrientationEpoch());
	}

	namespace
	{
		static struct FBootInit
		{
			FBootInit()
			{
				FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { if (Phone::Is() || Fingers::Has()) Init(); });
			}
		} BootInitInstance;

		/** F1 > Phone app: test every iOS lifecycle case right in the running game. */
		static FTunePageMaker Page(TEXT("Phone app"), 57, [](FTunePage& P, UTunePanel& Panel)
		{
			UTunePanel* Me = &Panel;
			P.Group = ETuneGroup::Picture;
			P.Action(TEXT("Status right now"), [] {}, [] { return StatusSummary(); }).OnlyShown();
			P.Action(TEXT("Audio route & other music"), [] {}, [] { return AudioRouteSummary(); }).OnlyShown();
			P.Action(TEXT("Saved race to continue"), [] {}, []
			{
				const FName R = FRaceResume::Get().Pending();
				return R.IsNone() ? FString(TEXT("None")) : R.ToString();
			}).OnlyShown();
			P.Action(TEXT("Simulate call / switch to another app"), [Me]
			{
				FCoreDelegates::ApplicationWillDeactivateDelegate.Broadcast();
				FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Broadcast();
				Me->Say(TEXT("Paused and saved as if leaving the app"), 3.f);
			});
			P.Action(TEXT("Simulate iOS low-memory warning"), [Me]
			{
				LastMemWarnSec = -100.0;
				HandleMemoryWarning(Me->World());
				Me->Say(FString::Printf(TEXT("Trimmed reloadable caches (warning #%d)"), MemoryWarningCount()), 3.f);
			});
			P.Switch(TEXT("Pretend another app is playing music (mutes ours, keeps FX)"), NAME_None,
				[] { return bPretendOtherMusic; },
				[](bool b) { bPretendOtherMusic = b; })
				.Starts(0.0).EveryCar();
			P.Choice(TEXT("Pretend PS5 controller"), NAME_None,
				[] { return TArray<FString>{ TEXT("Ask device"), TEXT("None (fingers)"), TEXT("PS5 connected") }; },
				[] { return PretendPad + 1; },
				[Me](int32 V)
				{
					const bool bWas = HasPad();
					PretendPad = V - 1;
					SyncPadStyle();
					const bool bNow = HasPad();
					if (UWorld* W = Me->World())
					{
						if (bWas && !bNow)
						{
							if (ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController())) C->PauseForPad();
							if (ARaceController* C = Cast<ARaceController>(W->GetFirstPlayerController())) C->PauseForPad();
						}
					}
				})
				.Starts(0.0).EveryCar();
			P.Action(TEXT("Simulate 180-degree phone flip"), [Me]
			{
				NoteOrientationChanged();
				Me->Say(FString::Printf(TEXT("Flip #%d absorbed"), OrientationEpoch()), 2.f);
			});
		}, [](UWorld*) { return Phone::ShowTools(); });
	}
}
