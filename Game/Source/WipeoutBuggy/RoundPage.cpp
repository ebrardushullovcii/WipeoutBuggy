// The round's page of the F1 menu, and its lines on the sound page.
#include "BuggyPawn.h"
#include "BossMoves.h"
#include "BuildFraming.h"
#include "Crowd.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Endless.h"
#include "MenuPointer.h"
#include "Profile.h"
#include "RaceGameMode.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "SoundBoard.h"
#include "TowerCount.h"
#include "TunePanel.h"

namespace RoundPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static int32 Who = 0;
	/** Everybody in data/enemies.csv, so new ones and bosses show up by themselves. */
	static const TArray<FName>& Enemies() { static const TArray<FName> List = [] { TArray<FName> L; for (const FDataRow& R : FGameData::Get().Table("enemies").Rows) L.Add(R.Name("Name")); return L; }(); return List; }
	static FName Chosen() { return Enemies().IsValidIndex(Who) ? Enemies()[Who] : FName("Surfer"); }
	static int32 Wave = 0, Many = 0, Tower = 0, Main = 0, Tier = 3, Side = 0;
	static const int32 Counts[5] = { 1, 3, 10, 50, 300 };
	/** Every tower that is in the game, so new ones show up by themselves. */
	static TArray<FName> Types() { const FGameData& D = FGameData::Get(); return D.TowerOrder.FilterByPredicate([&D](FName N) { return D.Tower(N) && D.Tower(N)->bReady; }); }
	static FName Picked() { const TArray<FName> L = Types(); return L.IsValidIndex(Tower) ? L[Tower] : FName("WaterCannon"); }

	static FTunePageMaker BuildView(TEXT("Build view"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Towers;
		const auto Refresh = [Me = &Panel]
		{
			const UWorld* W = Me->World();
			const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
			if (C && C->Screens() && C->GetRound() && C->GetRound()->IsBuilding()) C->Screens()->ResetBuildView();
		};
		P.Switch(TEXT("Show the whole map when building starts"), "BuildOverview", [] { return SRoundScreens::bStartWide; }, [Refresh](bool b) { SRoundScreens::bStartWide = b; Refresh(); }).Starts(1);
		P.Number(TEXT("Starting distance with whole map off"), TEXT("m"), "BuildHeight", 20, 70, 520, 0, [] { return SRoundScreens::StartZoom; }, [Refresh](double V) { SRoundScreens::StartZoom = V; Refresh(); }).Starts(260);
		P.Number(TEXT("Overview camera angle down"), TEXT("deg"), "BuildMapPitch", 2, 35, 75, 0, [] { return BuildFraming::OverviewPitch; }, [Refresh](double V) { BuildFraming::OverviewPitch = V; Refresh(); }).Starts(43);
		P.Number(TEXT("Building ground beyond roads and squares"), TEXT("m"), "BuildMapMargin", 5, 0, 350, 0, [] { return BuildFraming::Margin; }, [Refresh](double V) { BuildFraming::Margin = V; Refresh(); }).Starts(15);
		P.Number(TEXT("Room for the fixed side menu"), TEXT("%"), "BuildMenuRoom", 1, 0, 35, 0, [] { return BuildFraming::MenuPercent; }, [Refresh](double V) { BuildFraming::MenuPercent = V; Refresh(); }).Starts(21);
		P.Number(TEXT("Click distance around a tower"), TEXT("px"), "BuildHitRadius", 2, 12, 46, 0, [] { return SRoundScreens::HitRadius; }, [](double V) { SRoundScreens::HitRadius = V; }).Starts(26);
		P.Number(TEXT("Largest range fills this much of the tower view"), TEXT("%"), "BuildRangeFill", 5, 70, 100, 0, [] { return SRoundScreens::RangeFill; }, [](double V) { SRoundScreens::RangeFill = V; }).Starts(100);
		P.Switch(TEXT("Fit both rings beside the upgrade cards"), "BuildFitCompare", [] { return BuildFraming::bFitCompare; }, [](bool V) { BuildFraming::bFitCompare = V; }).Starts(1);
		P.Switch(TEXT("Tower details below the map"), "BuildDetailsBelow", [] { return SRoundScreens::bDetailsBelow; }, [](bool b) { SRoundScreens::bDetailsBelow = b; }).Starts(1);
		P.Switch(TEXT("Clear away clouds and the distant wave"), "BuildClearSky", [] { return SRoundScreens::bClearSky; }, [Me = &Panel](bool b)
		{
			SRoundScreens::bClearSky = b;
			const UWorld* W = Me->World();
			const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
			if (C && C->Screens() && C->GetRound()) C->Screens()->BuildSky(C->GetRound()->IsBuilding());
		}).Starts(1);
		P.Switch(TEXT("Clear the distance haze only while building"), "IslandClearHaze", [] { return SRoundScreens::bClearHaze; }, [Me = &Panel](bool b)
		{
			SRoundScreens::bClearHaze = b;
			const UWorld* W = Me->World();
			const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
			if (C && C->Screens() && C->GetRound()) C->Screens()->BuildSky(C->GetRound()->IsBuilding());
		}).Starts(1);
		P.Number(TEXT("Haze beyond the edge of the map"), TEXT("%"), "BuildMapEdge", 10, 0, 100, 0, [] { return SRoundScreens::EdgeStrength; }, [](double V) { SRoundScreens::EdgeStrength = V; }).Starts(100);
		P.Number(TEXT("Camera speed with keys or stick"), TEXT("%"), "BuildPanSpeed", 5, 5, 100, 0, [] { return SRoundScreens::PanSpeed; }, [](double V) { SRoundScreens::PanSpeed = V; }).Starts(25);
		P.Switch(TEXT("Small tower cards to leave more room for the map"), "BuildShortCards", [] { return SRoundScreens::bShortCards; }, [Refresh](bool b) { SRoundScreens::bShortCards = b; Refresh(); }).Starts(1);
		P.Switch(TEXT("Purple flags on towers with a goal"), "BuildGoalFlags", [] { return SRoundScreens::bGoalFlags; }, [](bool b) { SRoundScreens::bGoalFlags = b; }).Starts(1);
		P.Switch(TEXT("Grow tower figures with their tier"), "BuildGrowth", [] { return SRoundScreens::bGrowFigures; }, [](bool b) { SRoundScreens::bGrowFigures = b; }).Starts(1);
		P.Switch(TEXT("Light up the main road and its landing"), "BuildLanding", [] { return SRoundScreens::bLanding; }, [](bool b) { SRoundScreens::bLanding = b; }).Starts(1);
		P.Switch(TEXT("Show where crowds pass while placing"), "BuildCrowdMap", [] { return SRoundScreens::bRoadCrowds; }, [](bool b) { SRoundScreens::bRoadCrowds = b; }).Starts(1);
		P.Switch(TEXT("Undo purchases during a build visit"), "BuildUndo", [] { return FBuildUndo::bEnabled; }, [](bool b) { FBuildUndo::bEnabled = b; }).Starts(1);
		P.Switch(TEXT("Join nearby merge partners from tier 4"), "BuildPairs", [] { return SRoundScreens::bPairLines; }, [](bool b) { SRoundScreens::bPairLines = b; }).Starts(1);
		P.Switch(TEXT("Wait for first earnings before marking idle in early waves"), "BuildIdleGrace", [] { return SRoundScreens::bIdleGrace; }, [](bool b) { SRoundScreens::bIdleGrace = b; }).Starts(1);
		P.Switch(TEXT("Mark idle towers and cycle with Tab"), "BuildAlerts", [] { return SRoundScreens::bAttention; }, [](bool b) { SRoundScreens::bAttention = b; }).Starts(1);
		P.Switch(TEXT("Gold burst on purchase"), "BuildPulse", [] { return SRoundScreens::bBuyPulse; }, [](bool b) { SRoundScreens::bBuyPulse = b; }).Starts(1);
		P.Switch(TEXT("First steps, goal labels and borrowing hints"), "BuildHelp", [] { return SRoundScreens::bBuildHelp; }, [](bool b) { SRoundScreens::bBuildHelp = b; }).Starts(1);
		P.Switch(TEXT("Darken prices and show the XP still needed"), "BuildPrices", [] { return SRoundScreens::bPrices; }, [](bool b) { SRoundScreens::bPrices = b; }).Starts(1);
		P.Switch(TEXT("Compare two upgrades beside a tower"), "BuildCompare", [] { return SRoundScreens::bCompare; }, [Refresh](bool b) { SRoundScreens::bCompare = b; Refresh(); }).Starts(1);
		P.Switch(TEXT("Show what each path does with symbols"), "BuildPurpose", [] { return SRoundScreens::bPurpose; }, [](bool b) { SRoundScreens::bPurpose = b; }).Starts(1);
		P.Switch(TEXT("Show the next wave on the map"), "BuildForecast", [] { return SRoundScreens::bForecast; }, [](bool b) { SRoundScreens::bForecast = b; }).Starts(1);
		P.Switch(TEXT("Show possible extra riders on the wave board"), "BuildRiderForecast", [] { return SRoundScreens::bRiderForecast; }, [](bool b) { SRoundScreens::bRiderForecast = b; }).Starts(1);
		P.Switch(TEXT("Count towers on the main road and island"), "BuildCensus", [] { return SRoundScreens::bCensus; }, [](bool b) { SRoundScreens::bCensus = b; }).Starts(1);
		P.Switch(TEXT("Show full tower figures on the map"), "IslandFigures", [] { return SRoundScreens::bFigures; }, [](bool b) { SRoundScreens::bFigures = b; }).Starts(1);
		P.Number(TEXT("Height of tower figures on the map"), TEXT("px"), "IslandHeight", 4, 60, 140, 0, [] { return SRoundScreens::FigureHeight; }, [](double V) { SRoundScreens::FigureHeight = V; }).Starts(96);
		P.Number(TEXT("Size of close neighbours when zoomed out"), TEXT("%"), "IslandNeighbourSize", 2, 45, 100, 0,
			[] { return SRoundScreens::NeighbourSize; }, [](double V) { SRoundScreens::NeighbourSize = V; }).Starts(66);
		P.Switch(TEXT("Road arrows pointing to the tank"), "IslandRoads", [] { return SRoundScreens::bDirections; }, [](bool b) { SRoundScreens::bDirections = b; }).Starts(1);
		P.Switch(TEXT("Open the slim tower menu first"), "IslandQuick", [] { return SRoundScreens::bQuick; }, [](bool b) { SRoundScreens::bQuick = b; }).Starts(1);
		P.Number(TEXT("Tower sale refund in normal rounds"), TEXT("%"), "TowerSalePercent", 5, 0, 100, 0,
			[] { return AEndless::SalePercent; }, [](double V) { AEndless::SalePercent = V; }).Starts(30);
		P.Switch(TEXT("Give matching towers a goal together"), "IslandGroup", [] { return SRoundScreens::bGroupGoals; }, [](bool b) { SRoundScreens::bGroupGoals = b; }).Starts(1);
		P.Switch(TEXT("Drag a tower card onto the map"), "IslandDrag", [] { return SRoundScreens::bDragCards; }, [](bool b) { SRoundScreens::bDragCards = b; }).Starts(1);
		P.Switch(TEXT("Keep placing the same tower"), "IslandRepeat", [] { return SRoundScreens::bRepeat; }, [](bool b) { SRoundScreens::bRepeat = b; }).Starts(1);
		P.Number(TEXT("Tower level badge size"), TEXT("%"), "BuildTagSize", 5, 70, 140, 0, [] { return SRoundScreens::TagScale; }, [](double V) { SRoundScreens::TagScale = V; }).Starts(100);
		P.Number(TEXT("Your car marker (0 hides it)"), TEXT("%"), "BuildCarSize", 10, 0, 160, 0, [] { return SRoundScreens::CarScale; }, [](double V) { SRoundScreens::CarScale = V; }).Starts(100);
		P.Switch(TEXT("Preview the extra range of an upgrade"), "BuildRangeGain", [] { return SRoundScreens::bGain; }, [](bool b) { SRoundScreens::bGain = b; }).Starts(1);
		P.Number(TEXT("Time for the range ring to grow"), TEXT("s"), "BuildRangeTime", .05, 0, 2, 2, [] { return SRoundScreens::GrowSeconds; }, [](double V) { SRoundScreens::GrowSeconds = V; }).Starts(.55);
		P.Switch(TEXT("Show what nearby towers need to merge"), "BuildMergeHints", [] { return SRoundScreens::bMergeHints; }, [](bool b) { SRoundScreens::bMergeHints = b; }).Starts(1);
	}, [](UWorld* W) { return Round(W) != nullptr; });

	static FTunePageMaker Page(TEXT("Round"), 40, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Switch(TEXT("Health never runs out"), "EndlessHealth", [] { return ARoundGame::bEndlessHealth; }, [](bool b) { ARoundGame::bEndlessHealth = b; });
		P.Choice(TEXT("Skip to wave (Enter)"), NAME_None, [G] { TArray<FString> L; const ARoundGame* R = G(); for (int32 i = 1; R && i <= R->WaveCount(); ++i) L.Add(FString::FromInt(i)); return L; }, [] { return Wave; }, [](int32 I) { Wave = I; })
			.OnEnter([G, Me] { if (ARoundGame* R = G()) { R->SkipTo(Wave + 1); Me->Say(FString::Printf(TEXT("Wave %d is waiting"), Wave + 1)); } });
		P.Choice(TEXT("Who to drop in"), NAME_None, [] { TArray<FString> L; for (const FName E : Enemies()) L.Add(FGameData::Get().Enemy(E).DisplayName); return L; }, [] { return Who; }, [](int32 I) { Who = I; })
			.OnEnter([G] { if (ARoundGame* R = G()) R->DropSurfers(Counts[Many], Chosen()); });
		P.Choice(TEXT("Drop them in ahead of you (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("1"), TEXT("3"), TEXT("10"), TEXT("50"), TEXT("300") }; }, [] { return Many; }, [](int32 I) { Many = I; })
			.OnEnter([G] { if (ARoundGame* R = G()) R->DropSurfers(Counts[Many], Chosen()); });
		P.Action(TEXT("Send all surfers home"), [G] { if (ARoundGame* R = G()) RoundClock::SendHome(*R->Crowd()); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d on the island"), R && R->Crowd() ? R->Crowd()->Alive() : 0); });
		P.Switch(TEXT("Bosses arrive on time even in a full crowd"), "BossOnTime", [] { return FBossMoves::bOnTime; }, [](bool b) { FBossMoves::bOnTime = b; }).Starts(1);
		P.Switch(TEXT("The final boss ends the round, where the maps table says so"), "BossEndsRound", [] { return ARoundGame::bBossEndsRound; }, [](bool b) { ARoundGame::bBossEndsRound = b; }).Starts(1);
		P.Choice(TEXT("Waves, from the next round on"), "WaveList", [] { return TArray<FString>{ TEXT("5, the short test"), TEXT("30, all enemies") }; }, [] { return ARoundGame::Mode == "Normal" ? 1 : 0; }, [](int32 I) { ARoundGame::Mode = I ? "Normal" : "Playtest"; });
		// How many kinds of towers come along. The picking screen follows at once, a running round keeps what it has.
		P.Switch(TEXT("Remember towers for each map"), "TowerPicksByMap", [] { return UProfile::bMapTowers; }, [](bool V) { UProfile::bMapTowers = V; }).Starts(1);
		P.Number(TEXT("Most kinds of towers you can bring"), TEXT(""), "TowerSpotsMost", 1, 1, 12, 0, [] { return UProfile::MostTowerSpots(); }, [](double V) { UProfile::SpotsAsked = FMath::RoundToInt(V); }).Starts(FGameData::Get().Rule("TowerKinds"));
		P.Switch(TEXT("Every tower spot is open, without stars"), "TowerSpotsOpen", [] { return UProfile::bAllSpots; }, [](bool b) { UProfile::bAllSpots = b; }).Starts(0);
		P.Action(TEXT("Tower spots"), [] {}, [G] { const ARoundGame* R = G(); const UProfile* F = R ? UProfile::Get(R) : nullptr; return F ? FString::Printf(TEXT("%d of %d open, %d kinds in this round"), F->TowerSpots(), UProfile::MostTowerSpots(), R->TowerKinds().Num()) : FString(); });
		// More kinds mean more different parts, and those can't be drawn together. Enter writes the count into the log.
		P.Action(TEXT("Tower parts in view"), [G, Me] { if (const ARoundGame* R = G()) { const FString S = FTowerCount::Of(*R).Text(); UE_LOG(LogTemp, Display, TEXT("TowerCount: %s"), *S); Me->Say(S, 5.f); } },
			[G] { const ARoundGame* R = G(); if (!R) return FString(); const FTowerCount C = FTowerCount::Of(*R); return FString::Printf(TEXT("%d parts, %d different"), C.Shown, C.Different); });
		P.Number(TEXT("Kinds of towers in a round without the menu, from the next one on"), TEXT(""), "TowerKinds", 1, 1, 15, 0, [] { return ARoundGame::KindsInPlay; }, [](double V) { ARoundGame::KindsInPlay = FMath::RoundToInt(V); }).Starts(4);
		P.Choice(TEXT("Tower"), NAME_None, [] { TArray<FString> L; for (const FName N : Types()) L.Add(FGameData::Get().Tower(N)->DisplayName); return L; }, [] { return Tower; }, [](int32 I) { Tower = I; });
		P.Choice(TEXT("Main path"), NAME_None, [] { const FTowerInfo* I = FGameData::Get().Tower(Picked()); return I ? TArray<FString>{ I->Paths[0].ToString(), I->Paths[1].ToString() } : TArray<FString>{}; }, [] { return Main; }, [](int32 I) { Main = I; });
		P.Number(TEXT("Main path tier"), TEXT(""), NAME_None, 1, 0, 6, 0, [] { return Tier; }, [](double V) { Tier = FMath::RoundToInt(V); }).Starts(3);
		P.Number(TEXT("Other path tier"), TEXT(""), NAME_None, 1, 0, 2, 0, [] { return Side; }, [](double V) { Side = FMath::RoundToInt(V); }).Starts(0);
		P.Action(TEXT("Put it on the closest square, for free"), [G] { if (ARoundGame* R = G()) R->FreeTower(Picked(), Main == 0 ? Tier : Side, Main == 0 ? Side : Tier); });
		P.Action(TEXT("500 XP"), [G] { if (ARoundGame* R = G()) R->Xp += 500; }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("You have %d"), R ? R->Xp : 0); });
		P.Number(TEXT("Surfers' speed"), TEXT("%"), "SurferSpeed", 10, 0, 400, 0, [] { return ACrowd::SpeedScale * 100.0; }, [](double V) { ACrowd::SpeedScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("Everybody hits the car when it's close"), "AllHitCar", [] { return ACrowd::bAllHitCar; }, [](bool b) { ACrowd::bAllHitCar = b; });
		P.Switch(TEXT("Kite surfers dive at the car"), "KiteDives", [] { return ACrowd::bKiteDives; }, [](bool b) { ACrowd::bKiteDives = b; }).Starts(1);
		P.Number(TEXT("Kite dive warning"), TEXT("s"), "KiteWarning", .05, .4, 1.1, 2, [] { return ACrowd::KiteWarning; }, [](double V) { ACrowd::KiteWarning = V; }).Starts(.7);
		P.Number(TEXT("How hard surfers hit the car"), TEXT("%"), "CarHitPower", 10, 0, 400, 0, [] { return ACrowd::CarHitPower * 100.0; }, [](double V) { ACrowd::CarHitPower = V / 100.0; }).Starts(100);
		P.Switch(TEXT("Fast driving flattens small surfers"), "FlattenSmall", [] { return ACrowd::bFlattenSmall; }, [](bool b) { ACrowd::bFlattenSmall = b; });
		P.Number(TEXT("Hits on the monster truck while it's fast"), TEXT("%"), "CrusherHits", 10, 0, 200, 0, [] { return ACrowd::CrusherHits * 100.0; }, [](double V) { ACrowd::CrusherHits = V / 100.0; }).Starts(50);
		P.Number(TEXT("Fast means at least"), TEXT("km/h"), "FastFrom", 2, 10, 100, 0, [] { return ACrowd::FastFrom * 3.6; }, [](double V) { ACrowd::FastFrom = V / 3.6; }).Starts(43.2);
		P.Number(TEXT("Geese run at most, compared with your car"), TEXT("%"), "GoosePace", 5, 20, 200, 0, [] { return ACrowd::GoosePace * 100.0; }, [](double V) { ACrowd::GoosePace = V / 100.0; }).Starts(85);
		P.Number(TEXT("Personal wave, how big it looks"), TEXT("%"), "WaveLook", 10, 20, 250, 0, [] { return ARoundGame::WaveSizeShown / 0.75 * 100.0; }, [](double V) { ARoundGame::WaveSizeShown = V / 100.0 * 0.75; }).Starts(100).Looks();
		P.Switch(TEXT("Lit road for the tower you choose"), "ReachShown", [] { return SRoundScreens::bReachShown; }, [](bool b) { SRoundScreens::bReachShown = b; }).Looks();
		P.Switch(TEXT("Lines where surfers will walk, while building"), "TrailsShown", [] { return SRoundScreens::bTrailsShown; }, [](bool b) { SRoundScreens::bTrailsShown = b; }).Starts(0).Looks();
		P.Number(TEXT("Old arrows: boss from this far on"), TEXT("m"), "WarnFrom", 10, 0, 300, 0, [] { return SRoundScreens::WarnFrom; }, [](double V) { SRoundScreens::WarnFrom = V; }).Starts(60).Looks();
		P.Switch(TEXT("Bosses in the preview"), "BossShown", [] { return SRoundScreens::bBossShown; }, [](bool b) { SRoundScreens::bBossShown = b; }).Looks();
		P.Switch(TEXT("Two lines after every wave"), "StoryShown", [] { return SRoundScreens::bStoryShown; }, [](bool b) { SRoundScreens::bStoryShown = b; }).Looks();
		P.Switch(TEXT("Roads under the pictures before a wave"), "RoadsShown", [] { return SRoundScreens::bRoadsShown; }, [](bool b) { SRoundScreens::bRoadsShown = b; }).Looks();
		P.Switch(TEXT("Wave sign shrinks while you drive"), "SlimSign", [] { return SRoundScreens::bSlimSign; }, [](bool b) { SRoundScreens::bSlimSign = b; }).Looks();
		P.Number(TEXT("Calls stay longer for each letter past 20"), TEXT("s"), "CallPerLetter", .01, 0, .2, 2, [] { return SRoundScreens::CallPerLetter; }, [](double V) { SRoundScreens::CallPerLetter = V; }).Starts(.05).Looks();
		P.Number(TEXT("The waiting sign breaks a long wave line in two below this letter size"), TEXT("px"), "WaveLineTwo", 1, 0, 26, 0, [] { return SRoundScreens::WaveLineTwo; }, [](double V) { SRoundScreens::WaveLineTwo = V; }).Starts(20).Looks();
		P.Switch(TEXT("Keep gamepad focus when a menu opens until the mouse moves"), "KeepPadFocus", [] { return FMenuPointer::bKeepPadFocus; }, [](bool b) { FMenuPointer::bKeepPadFocus = b; }).Starts(1).Looks();
		P.Switch(TEXT("3, 2, 1 after a pause"), NAME_None, [] { return ARoundGame::bCountDown; }, [G](bool b) { ARoundGame::bCountDown = b; if (ARoundGame* R = G()) FGameSettings::Get().Set("count", b, R->GetWorld()); }).Looks(); // the same as in the settings
		P.Action(TEXT("Start the round over"), [G] { if (ARoundGame* R = G()) R->Restart(); });
	}, [](UWorld* W) { return Round(W) != nullptr; });

	static FTunePageMaker Volumes(TEXT("Sound"), 51, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Music"), TEXT("%"), "MusicVolume", 10, 0, 200, 0, [] { return USoundBoard::MusicVolume * 100.0; }, [](double V) { USoundBoard::MusicVolume = V / 100.0; }).Starts(100);
		P.Number(TEXT("Surfers, towers, rivals and signals"), TEXT("%"), "EffectVolume", 10, 0, 200, 0, [] { return USoundBoard::EffectVolume * 100.0; }, [](double V) { USoundBoard::EffectVolume = V / 100.0; }).Starts(100);
		P.Number(TEXT("Pause between two lines of a driver"), TEXT("s"), "DriverPause", 0.5, 0, 30, 1, [] { return USoundBoard::DriverPause; }, [](double V) { USoundBoard::DriverPause = V; }).Starts(4);
	}, [](UWorld* W) { return Round(W) || (W && W->GetAuthGameMode<ARaceGameMode>()); });
}
