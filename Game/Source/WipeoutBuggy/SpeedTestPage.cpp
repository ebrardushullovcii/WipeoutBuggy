// The speed test page of the F1 menu: start any scene or all five, and read average, worst 1%, longest frame and game/draw/GPU times on screen.
#include "MapActors.h"
#include "RoundController.h"
#include "SpeedTest.h"
#include "TunePanel.h"

namespace SpeedTestPage
{
	static bool HasRound(UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C && C->GetRound();
	}

	static FTunePageMaker Page(TEXT("Speed test"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;

		P.Action(TEXT("Run all 5 scenes (about 2 minutes)"),
			[Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("all")); },
			[] { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); });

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
