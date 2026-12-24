// More lines for the speed test page of the F1 menu: what the world asks of the processor right now, one scene per tower, merged tower and weapon, and the late round of every map.
#include "RoundController.h"
#include "RoundGame.h"
#include "SpeedCount.h"
#include "SpeedTest.h"
#include "TunePanel.h"

namespace SpeedCountPage
{
	static float Waited = 0.f;

	static void ShowNow(UTunePanel& Panel, float Dt)
	{
		if (!FSpeedCount::bShowNow || ASpeedTest::IsRunning() || !Panel.World()) { Waited = 0.f; return; }
		Waited += Dt;
		if (Waited < 0.5f) return;
		Waited = 0.f;
		Panel.Say(FSpeedCount::Text(FSpeedCount::Now(Panel.World())), 2.f);
	}

	static FString State() { return ASpeedTest::IsRunning() ? ASpeedTest::StatusText() : FString(TEXT("Enter")); }

	// The same name as the page in SpeedTestPage.cpp, so these lines join it.
	static FTunePageMaker Page(TEXT("Speed test"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Show draw orders, parts and ticks of this moment"), "SpeedCountShow", [] { return FSpeedCount::bShowNow; }, [](bool b) { FSpeedCount::bShowNow = b; }).Starts(0).EveryCar();
		Panel.EveryFrame([Me](float Dt) { ShowNow(*Me, Dt); });
		P.Switch(TEXT("Speed tests also count (file <tag>-counts.json)"), "SpeedCountOn", [] { return FSpeedCount::bFromMenu; }, [](bool b) { FSpeedCount::bFromMenu = b; }).Starts(0).EveryCar();
		P.Action(TEXT("Run every tower by itself, both paths"), [Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("towers")); }, State);
		P.Action(TEXT("Run every merged tower by itself"), [Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("merged_towers")); }, State);
		P.Action(TEXT("Run every weapon by itself, evolved"), [Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("weapons")); }, State);
		P.Action(TEXT("Run the late round of this map: 600 surfers, 35 towers, boss and big event"),
			[Me] { if (const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; C && C->GetRound()) ASpeedTest::StartFromMenu(Me->World(), TEXT("late_") + C->GetRound()->MapName().ToString().ToLower()); }, State);
		P.Action(TEXT("Run the late round of every map, one after the other"), [Me] { ASpeedTest::StartFromMenu(Me->World(), TEXT("late")); }, State);
		P.Action(TEXT("Show last count on screen"),
			[Me] { Me->Say(FSpeedCount::Last.IsEmpty() ? TEXT("Nothing counted yet. Switch counting on and run a speed test") : FSpeedCount::Last, 10.f); },
			[] { return FSpeedCount::Last.IsEmpty() ? FString(TEXT("none yet")) : FString(TEXT("Enter")); });
	}, [](UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C && C->GetRound();
	});
}
