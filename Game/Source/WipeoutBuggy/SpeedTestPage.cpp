// The speed test page of the F1 menu: start any scene or all five, and read average, worst 1%, longest frame and game/draw/GPU times on screen.
#include "FightBeat.h"
#include "FrameCost.h"
#include "LongPictures.h"
#include "MapActors.h"
#include "MergedArt.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SpeedSwitches.h"
#include "SpeedTest.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "RenderTimer.h"

namespace SpeedTestPage
{
	static bool HasRound(UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C && C->GetRound();
	}

	/** The sum of the last half second, and the text made of it. */
	static bool bShowCost = false;
	static double Spent[FFrameCost::Num] = {}, Whole = 0.0;
	static float Elapsed = 0.f;
	static int32 Frames = 0;

	static void ShowCost(UTunePanel& Panel, float Dt)
	{
		if (!bShowCost || ASpeedTest::IsRunning() || !HasRound(Panel.World())) { Frames = 0; Elapsed = 0.f; return; }
		if (Frames == 0) { Whole = 0.0; Elapsed = 0.f; for (double& Ms : Spent) Ms = 0.0; }
		++Frames;
		Elapsed += Dt;
		Whole += FPlatformTime::ToMilliseconds(GGameThreadTime);
		for (int32 i = 0; i < FFrameCost::Num; ++i) Spent[i] += FFrameCost::Last[i];
		if (Elapsed < 0.5f) return;
		TArray<int32> Order;
		double Ours = 0.0;
		for (int32 i = 0; i < FFrameCost::Num; ++i) { Order.Add(i); Ours += Spent[i]; }
		Order.Sort([](int32 A, int32 B) { return Spent[A] > Spent[B]; });
		FString Text = FString::Printf(TEXT("Game %.1f ms: Unreal %.1f"), Whole / Frames, FMath::Max(Whole - Ours, 0.0) / Frames);
		for (int32 i = 0; i < 6; ++i) Text += FString::Printf(TEXT(", %s %.2f"), *FString(FFrameCost::Name(Order[i])).Replace(TEXT("_"), TEXT(" ")), Spent[Order[i]] / Frames);
		Panel.Say(Text, 2.f);
		Frames = 0;
	}

	static FTunePageMaker Page(TEXT("Speed test"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;

		P.Action(TEXT("Run all 5 scenes (about 2 minutes)"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("all")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

		P.Action(TEXT("Run the 4 crowds, 400 to 1,500 surfers"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("crowds")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });
		P.Action(TEXT("Run the late wave with 0 to 400 surfers around the car"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("packed")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

		P.Action(TEXT("Run end of round (650 surfers, 45 towers, 6 super weapons, Dustin)"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("endgame")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

		P.Action(TEXT("Run all 8 map scenes"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("maps")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

		P.Action(TEXT("Run all 7 race scenes"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("races")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

		P.Switch(TEXT("Show where the time goes"), "SpeedCost", [] { return bShowCost; }, [](bool b) { bShowCost = b; }).EveryCar();
		Panel.EveryFrame([Me](float Dt) { ShowCost(*Me, Dt); });
		P.Choice(TEXT("Try long pictures: the game stops for a quarter of a second"), FName(),
			[] { return TArray<FString>{ TEXT("Never"), TEXT("Every 5 seconds"), TEXT("Every second") }; },
			[] { return LongPictures::Practice(); },
			[](int32 New) { LongPictures::SetPractice(New); }).Starts(0).EveryCar();
		P.Switch(TEXT("Same tower parts are drawn as one group"), FName(),
			[] { return FTowerArt::bEnabled; },
			[](bool b)
			{
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "TowerGroups") { FSpeedSwitches::Set(Sw, b ? 0 : 1); return; }
				FTowerArt::bEnabled = b;
			}).Starts(1).EveryCar();
		P.Switch(TEXT("Each finished tower is one mesh"), "TowerSkins",
			[] { return FTowerSkin::bEnabled; },
			[](bool b)
			{
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "TowerSkins") { FSpeedSwitches::Set(Sw, b ? 0 : 1); return; }
				FTowerSkin::bEnabled = b;
			}).Starts(1).EveryCar();
		P.Switch(TEXT("Merged towers: one paint, lighter far away"), "MergedOne",
			[] { return FMergedArt::OnePaint > 0; },
			[](bool b)
			{
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "MergedOne") { FSpeedSwitches::Set(Sw, b ? 0 : 1); return; }
				FMergedArt::OnePaint = b ? 1 : 0;
			}).Starts(1).EveryCar();
		P.Switch(TEXT("Slow down far tower parts"), FName(),
			[] { return FTowerArt::bThrottleFar; },
			[](bool b)
			{
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "TowerThrottle") { FSpeedSwitches::Set(Sw, b ? 0 : 1); return; }
				FTowerArt::bThrottleFar = b;
			}).Starts(1).EveryCar();

		P.Choice(TEXT("Surfers and towers think"), FName(),
			[] { return TArray<FString>{ TEXT("60 times a second, gliding in between"), TEXT("120 times a second, gliding in between"), TEXT("30 times a second, gliding in between"), TEXT("in every picture, as before") }; },
			[] { const float V = FFightBeat::PerSecond; return V < 1.f ? 3 : V < 45.f ? 2 : V < 90.f ? 0 : 1; },
			[](int32 New)
			{
				const int32 SwChoice = New == 3 ? 1 : New == 2 ? 3 : New == 1 ? 2 : 0;
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "FightBeat") { FSpeedSwitches::Set(Sw, SwChoice); return; }
				FFightBeat::PerSecond = New == 3 ? 0.f : New == 2 ? 30.f : New == 1 ? 120.f : 60.f;
			}).Starts(0).EveryCar();

		for (const ASpeedTest::FSceneInfo& S : ASpeedTest::Scenes())
		{
			const FName Scene = S.Name;
			const FName Map = S.Map;
			P.Action(S.DisplayName,
				[Me, Scene] { ASpeedTest::StartFromMenu(Me->World(), Scene.ToString()); },
				[Me, Scene, Map]
				{
					if (const FSpeedResult* R = ASpeedTest::LastResult(Scene)) return R->ShortText();
					if (Me->World() && Map != ADriveMap::NameOf(Me->World()) && !ADriveMap::Exists(Map)) return FString(TEXT("map not built yet"));
					return FString(TEXT("Enter"));
				});
		}

		P.Action(TEXT("Stop running test"),
			[Me] { ASpeedTest::Stop(Me->World()); Me->Say(TEXT("Speed test stopped")); },
			[] { return ASpeedTest::StatusText(); });

		P.Action(TEXT("Show last result on screen"),
			[Me]
			{
				const FString Text = ASpeedTest::LastBanner();
				Me->Say(Text.IsEmpty() ? TEXT("No speed test finished yet") : Text, 10.f);
			},
			[] { return ASpeedTest::LastBanner().IsEmpty() ? FString(TEXT("none yet")) : FString(TEXT("Enter")); });

		P.Number(TEXT("Seconds per scene"), TEXT("s"), "SpeedSeconds", 5, 5, 60, 0,
			[] { return double(ASpeedTest::SceneSeconds); },
			[](double V) { ASpeedTest::SceneSeconds = float(V); }).Starts(20).EveryCar();

		P.Switch(TEXT("Fixed test camera"), "SpeedLockCam",
			[] { return ASpeedTest::bLockCamera; },
			[](bool b) { ASpeedTest::bLockCamera = b; }).Starts(1).EveryCar();
	}, HasRound);
}
