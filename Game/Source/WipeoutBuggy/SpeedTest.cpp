#ifdef __clang__
#pragma clang diagnostic ignored "-Wunreachable-code-loop-increment"
#endif
#include "SpeedTest.h"
#include "SpeedCount.h"
#include "Arsenal.h"
#include "Birds.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FastMode.h"
#include "FxField.h"
#include "FxStrips.h"
#include "GameFramework/GameUserSettings.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Leaves.h"
#include "LootField.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "MergedTowers.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "PuffField.h"
#include "RHIStats.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RenderTimer.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Sea.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "SpeedCam.h"
#include "SpeedMaterials.h"
#include "SpeedPieces.h"
#include "ThreadWork.h"
#include "SpeedSwitches.h"
#include "SunShadows.h"
#include "SharedSettings.h"
#include "PlayLog.h"
#include "Surprises.h"
#include "TankActor.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "WeaponCalm.h"
#include "Wildlife.h"

extern float GMaxWeaponAboveCm;

namespace SpeedTestLocal
{
	static double R1(double Val) { return FMath::RoundToDouble(Val * 10.0) / 10.0; }
	static double R2(double Val) { return FMath::RoundToDouble(Val * 100.0) / 100.0; }

	static FSpeedMetric ComputeMetric(TArray<float>& Values)
	{
		FSpeedMetric Out;
		if (Values.IsEmpty()) return Out;
		double Sum = 0.0;
		for (const float Val : Values) Sum += Val;
		Values.Sort();
		const int32 NumVals = Values.Num();
		Out.AvgMs = float(Sum / NumVals);
		Out.Low1Ms = Values[FMath::Clamp(FMath::FloorToInt(NumVals * 0.99f), 0, NumVals - 1)];
		Out.WorstMs = Values.Last();
		return Out;
	}

	static FName CurrentLevelName(const UWorld* World)
	{
		if (!World) return NAME_None;
		const FString Raw = UWorld::RemovePIEPrefix(World->GetOutermost()->GetName());
		return FName(*FPaths::GetBaseFilename(Raw));
	}

	/** Survives OpenLevel between maps and races during a multi-scene run. */
	struct FSpeedSession
	{
		bool bActive = false;
		bool bFromMenu = false;
		bool bExitWhenDone = false;
		bool bCsv = false;
		bool bDumpDraws = false;
		bool bDumpRdg = false;
		FString Tag = TEXT("last");
		float MeasureSeconds = 20.f;
		float WarmupSeconds = 3.f;
		double StartedAt = 0.0;
		TArray<FName> Plan;
		int32 Index = 0;
		TArray<FSpeedResult> Results;
		TMap<FName, FSpeedResult> ByScene;
		FString Banner;
		TArray<TSharedFuture<FString>> CsvPending;
		FString WeaponShadowShotsDir;
		FString ShadowShotsDir;
		bool bShadowShotsSuite = false;
		bool bShadowShotsModes = false;
		int32 ShadowShotIdx = 0, ShadowShotPhase = 0, ShadowShotWait = 0, ShadowShotModeIdx = 0;
		float ShadowShotClock = 0.f;
		FString FastShotsDir;
		FString SharpFastShotsDir;
		int32 SharpFastModeIdx = 0;
		FString SpeedVideoPath;
		FString SpeedVideoFFmpeg;
		bool bSpeedVideoLockedCam = false;
		int32 ShotStage = 0, ShotPhase = 0, ShotWait = 0;
		float ShotClock = 0.f, ShotNextFire = 0.f;
		float SavedCalmPretend = -1.f;
		bool bSavedCalmPretend = false;
	};
	static FSpeedSession Session;

	static const ASpeedTest::FSceneInfo* FindScene(FName SceneName)
	{
		for (const ASpeedTest::FSceneInfo& Sc : ASpeedTest::Scenes()) if (Sc.Name == SceneName) return &Sc;
		return FSpeedCount::Item(SceneName);
	}

	static TArray<FName> ParsePlan(const FString& Names)
	{
		TArray<FName> Out;
		const auto AddGroup = [&Out](FName GroupName)
		{
			for (const ASpeedTest::FSceneInfo& Sc : ASpeedTest::Scenes())
				if (Sc.Group == GroupName) Out.AddUnique(Sc.Name);
		};
		if (Names.IsEmpty() || Names.Equals(TEXT("all"), ESearchCase::IgnoreCase)) { AddGroup("all"); return Out; }
		if (Names.Equals(TEXT("crowds"), ESearchCase::IgnoreCase)) { AddGroup("crowds"); return Out; }
		if (Names.Equals(TEXT("maps"), ESearchCase::IgnoreCase)) { AddGroup("maps"); return Out; }
		if (Names.Equals(TEXT("packed"), ESearchCase::IgnoreCase)) { AddGroup("packed"); return Out; }
		if (Names.Equals(TEXT("races"), ESearchCase::IgnoreCase)) { AddGroup("races"); return Out; }
		if (Names.Equals(TEXT("everything"), ESearchCase::IgnoreCase))
		{
			for (const ASpeedTest::FSceneInfo& Sc : ASpeedTest::Scenes()) Out.AddUnique(Sc.Name);
			return Out;
		}
		TArray<FString> Parts;
		Names.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& Part : Parts)
		{
			const FString Trimmed = Part.TrimStartAndEnd();
			if (Trimmed.Equals(TEXT("all"), ESearchCase::IgnoreCase)) AddGroup("all");
			else if (Trimmed.Equals(TEXT("crowds"), ESearchCase::IgnoreCase)) AddGroup("crowds");
			else if (Trimmed.Equals(TEXT("maps"), ESearchCase::IgnoreCase)) AddGroup("maps");
			else if (Trimmed.Equals(TEXT("packed"), ESearchCase::IgnoreCase)) AddGroup("packed");
			else if (Trimmed.Equals(TEXT("races"), ESearchCase::IgnoreCase)) AddGroup("races");
			else if (FindScene(FName(*Trimmed))) Out.AddUnique(FName(*Trimmed));
			else FSpeedCount::AddToPlan(Trimmed, Out);
		}
		return Out;
	}

	/** Deterministic weighted pick from a 100-slot enemy mix matching heavy waves. */
	static FName PickEnemy(FName LikeName, int32 Idx)
	{
		const int32 Slot = Idx % 100;
		if (LikeName == "coast_wave")
		{
			if (Slot < 69) return "Surfer";
			if (Slot < 81) return "SmallSurfer";
			if (Slot < 88) return "KiteSurfer";
			if (Slot < 93) return "CrowdCarrier";
			if (Slot < 97) return "TowerBreaker";
			return "CarHunter";
		}
		if (LikeName == "redwater_wave")
		{
			if (Slot < 71) return "Surfer";
			if (Slot < 82) return "SmallSurfer";
			if (Slot < 89) return "CarHunter";
			if (Slot < 94) return "CrowdCarrier";
			if (Slot < 97) return "TowerBreaker";
			return "KiteSurfer";
		}
		if (LikeName == "dam_wave")
		{
			if (Slot < 69) return "Surfer";
			if (Slot < 85) return "SmallSurfer";
			if (Slot < 90) return "CrowdCarrier";
			if (Slot < 94) return "CarHunter";
			if (Slot < 97) return "TowerBreaker";
			return "KiteSurfer";
		}
		if (LikeName == "towers_35")
		{
			if (Slot < 70) return "Surfer";
			if (Slot < 80) return "SmallSurfer";
			if (Slot < 88) return "KiteSurfer";
			if (Slot < 94) return "CrowdCarrier";
			return "TowerBreaker";
		}
		// merged_crowd, endgame, map_scene: full late-round mix
		if (Slot < 64) return "Surfer";
		if (Slot < 78) return "SmallSurfer";
		if (Slot < 85) return "CarHunter";
		if (Slot < 91) return "KiteSurfer";
		if (Slot < 96) return "CrowdCarrier";
		return "TowerBreaker";
	}
}

FString FSpeedResult::ShortText() const
{
	if (!Skipped.IsEmpty()) return Skipped;
	return FString::Printf(TEXT("%.0f fps (1%% %.0f, max %.0f ms | G %.1f D %.1f GPU %.1f)"),
		AvgFps(), Low1Fps(), Frame.WorstMs, Game.AvgMs, Draw.AvgMs, Gpu.AvgMs);
}

FString FSpeedResult::BannerText() const
{
	if (!Skipped.IsEmpty()) return FString::Printf(TEXT("%s: %s"), *DisplayName, *Skipped);
	return FString::Printf(TEXT("%s: avg %.1f fps (%.1f ms) | 1%% %.1f fps (%.1f ms) | max %.1f ms | game %.1f / draw %.1f / gpu %.1f ms"),
		*DisplayName, AvgFps(), Frame.AvgMs, Low1Fps(), Frame.Low1Ms, Frame.WorstMs, Game.AvgMs, Draw.AvgMs, Gpu.AvgMs);
}

FString FSpeedResult::CostText(bool bSlowest) const
{
	const float (&Ms)[FFrameCost::Num] = bSlowest ? SlowCost : Cost;
	TArray<int32> Order;
	for (int32 i = 0; i < FFrameCost::Num; ++i) Order.Add(i);
	Order.Sort([&Ms](int32 A, int32 B) { return Ms[A] > Ms[B]; });
	const float AllMs = bSlowest ? SlowGameMs : Game.AvgMs;
	const float OursMs = bSlowest ? SlowCostMs : CostMs;
	FString Out = FString::Printf(TEXT("%s: game thread %.2f ms, of that Unreal itself and everything unnamed %.2f"),
		bSlowest ? TEXT("slowest 1%") : TEXT("average"), AllMs, FMath::Max(AllMs - OursMs, 0.f));
	for (const int32 Idx : Order) Out += FString::Printf(TEXT(", %s %.2f"), FFrameCost::Name(Idx), Ms[Idx]);
	return Out;
}

const TArray<ASpeedTest::FSceneInfo>& ASpeedTest::Scenes()
{
	// Group scenes by map when possible to minimize level reloads.
	static const TArray<FSceneInfo> List = {
		// ---- Classic 5 scenes ("all")
		{ "coast_wave",          TEXT("Coast: fullest wave (360 surfers)"),                            "Coast",             101, "coast_wave",    360,  "all",     12, "BoardGiant", false },
		{ "towers_35",           TEXT("35 finished towers in one picture"),                            "Coast",             404, "towers_35",     240,  "all",     35, NAME_None,    false },
		{ "merged_crowd",        TEXT("6 merged weapons in the thickest crowd"),                       "Coast",             505, "merged_crowd",  450,  "all",      8, "BoardGiant", false },
		{ "redwater_wave",       TEXT("Redwater: fullest wave (400 surfers)"),                         "Redwater",          202, "redwater_wave", 400,  "all",     12, "SharkRider", false },
		{ "dam_wave",            TEXT("Giant dam: fullest wave (420 surfers)"),                        "Dam",               303, "dam_wave",      420,  "all",     12, "SurferKing", false },

		// ---- Scaling crowds ("crowds")
		{ "crowd_400",           TEXT("400 surfers and 45 towers"),                                    "Redwater",          202, "redwater_wave", 400,  "crowds",  45, "SharkRider", false },
		{ "crowd_700",           TEXT("700 surfers and 45 towers"),                                    "Redwater",          202, "redwater_wave", 700,  "crowds",  45, "SharkRider", false },
		{ "crowd_1000",          TEXT("1,000 surfers and 45 towers"),                                  "Redwater",          202, "redwater_wave", 1000, "crowds",  45, "SharkRider", false },
		{ "crowd_1500",          TEXT("1,500 surfers and 45 towers"),                                  "Redwater",          202, "redwater_wave", 1500, "crowds",  45, "SharkRider", false },

		// ---- The same late coast wave with more and more surfers right around the car ("packed"): shows what grows faster than their number
		{ "packed_0",            TEXT("Late coast wave (614 surfers), nobody at the car"),              "Coast",             101, "packed",        614,  "packed",  30, NAME_None,    false },
		{ "packed_100",          TEXT("Late coast wave (614 surfers), 100 around the car"),             "Coast",             101, "packed",        614,  "packed",  30, NAME_None,    false },
		{ "packed_200",          TEXT("Late coast wave (614 surfers), 200 around the car"),             "Coast",             101, "packed",        614,  "packed",  30, NAME_None,    false },
		{ "packed_200_chain",    TEXT("Late coast wave (614 surfers), 200 around the car, Chain reaction"), "Coast",         101, "packed",        614,  "packed",  30, NAME_None,    false },
		{ "packed_400",          TEXT("Late coast wave (614 surfers), 400 around the car"),             "Coast",             101, "packed",        614,  "packed",  30, NAME_None,    false },

		// ---- Opt-in worst-case tower stress scene: all 14 merged towers + 45 finished normal towers and 700 surfers
		{ "merged_14",           TEXT("45 towers and all 14 merged towers (700 surfers)"),             "Redwater",          606, "redwater_wave", 700,  "optin",   45, "SharkRider", false },
		// ---- Opt-in 4 mini-evolution light shows (Conga Line, Wall of Sound, Sticky Ball, Roaming Hole) in a full fight
		{ "light_shows",         TEXT("4 mini-evolution light shows in a full fight (450 surfers)"),   "Coast",             506, "light_shows",   450,  "optin",    8, "BoardGiant", false },
		{ "quiet",               TEXT("Quiet moment: Coast with car parked, no surfers or towers"),    "Coast",             101, "quiet",         0,    "optin",    0, NAME_None,    false },
		{ "finds_vista",         TEXT("Driver view facing Coast shrines at 170-260 m (FindsCull check)"), "Coast",          102, "quiet",         0,    "optin",    0, NAME_None,    false },
		{ "towers_8kinds",       TEXT("45 towers across 8 kinds (mixed tiers, 400 surfers)"),          "Coast",             408, "towers_8kinds", 400,  "optin",   45, NAME_None,    false },

		// ---- True endgame: 650 surfers, 45 towers with merges, 6 maxed+merged weapons, last boss, Dustin
		{ "endgame",             TEXT("End of round: 650 surfers, 45 towers (merged), 6 super weapons, boss, Dustin"), "Dam",      606, "endgame",       650,  "endgame", 45, "SurferKing", false },
		{ "endgame_redwater",    TEXT("End of round (Redwater): 650 surfers, 45 towers (merged), 6 super weapons, Dustin"), "Redwater", 607, "endgame", 650, "endgame", 45, "SharkRider", false },

		// ---- All 8 maps ("maps")
		{ "map_coast",           TEXT("Map 1/8: Hilly coast (400 surfers, 16 towers)"),                "Coast",             701, "map_scene",     400,  "maps",    16, "BoardGiant", false },
		{ "map_redwater",        TEXT("Map 2/8: Redwater canyon (400 surfers, 16 towers)"),            "Redwater",          702, "map_scene",     400,  "maps",    16, "SharkRider", false },
		{ "map_dam",             TEXT("Map 3/8: Giant dam (400 surfers, 16 towers)"),                  "Dam",               703, "map_scene",     400,  "maps",    16, "SurferKing", false },
		{ "map_ship",            TEXT("Map 4/8: Unsinkable 7 (400 surfers, 16 towers)"),               "Ship",              704, "map_scene",     400,  "maps",    16, "KiteCaptain",false },
		{ "map_corn",            TEXT("Map 5/8: Crop Circle County (400 surfers, 16 towers)"),         "Corn",              705, "map_scene",     400,  "maps",    16, "SharkRider", false },
		{ "map_airport",         TEXT("Map 6/8: Lost Luggage Intl (400 surfers, 16 towers)"),          "Airport",           706, "map_scene",     400,  "maps",    16, "BoardGiant", false },
		{ "map_ski",             TEXT("Map 7/8: Off-Piste ski valley (400 surfers, 16 towers)"),       "Ski",               707, "map_scene",     400,  "maps",    16, "SurfVan",    false },
		{ "map_moon",            TEXT("Map 8/8: Moon Beach (400 surfers, 16 towers)"),                 "Moon",              708, "map_scene",     400,  "maps",    16, "SurferKing", false },

		// ---- All 7 races ("races")
		{ "race_saltrush",          TEXT("Race 1/7: Salt Rush (8 racers)"),                            "SaltRush",          801, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_pipedream",         TEXT("Race 2/7: Pipe Dream (8 racers)"),                           "PipeDream",         802, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_downthedrain",      TEXT("Race 3/7: Down the Drain (8 racers)"),                       "DownTheDrain",      803, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_abandonship",       TEXT("Race 4/7: Abandon Ship (8 racers)"),                         "AbandonShip",       804, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_shortcut",          TEXT("Race 5/7: Short Cut (8 racers)"),                            "ShortCut",          805, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_finalboardingcall", TEXT("Race 6/7: Final Boarding Call (8 racers)"),                  "FinalBoardingCall", 806, "race_scene",    0,    "races",    0, NAME_None,    true  },
		{ "race_blackrun",          TEXT("Race 7/7: Black Run (8 racers)"),                            "BlackRun",          807, "race_scene",    0,    "races",    0, NAME_None,    true  },

		// ---- The longer tracks for faster races, as levels of their own. The seven above open the usual ones. Add -RaceStretch=1 there to keep Salt Rush at its old length
		{ "race_saltrush_long",     TEXT("Salt Rush, the longer track (8 racers)"),                    "SaltRushLong",      801, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_blackrun_long",     TEXT("Black Run, the longer track (8 racers)"),                    "BlackRunLong",      807, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_pipedream_long",      TEXT("Pipe Dream, the longer track (8 racers)"),               "PipeDreamLong",     802, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_finalboardingcall_long",TEXT("Final Boarding Call, the longer track (8 racers)"),      "FinalBoardingCallLong",806, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_shortcut_long",       TEXT("Short Cut, the longer track (8 racers)"),                "ShortCutLong",      805, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_downthedrain_long",   TEXT("Down the Drain, the longer track (8 racers)"),           "DownTheDrainLong",  803, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
		{ "race_abandonship_long",    TEXT("Abandon Ship, the longer track (8 racers)"),             "AbandonShipLong",   804, "race_scene",    0,    "races_long", 0, NAME_None,  true  },
	};
	return List;
}

ASpeedTest::ASpeedTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ASpeedTest::EndPlay(const EEndPlayReason::Type Reason)
{
	VideoTape.Stop();
	Super::EndPlay(Reason);
}

void ASpeedTest::Start(UWorld* World, const FString& Names)
{
	using namespace SpeedTestLocal;
	if (!World) return;
	if (!Session.bActive)
	{
		Session.Plan = ParsePlan(Names);
		if (Session.Plan.IsEmpty()) return;
		Session.bActive = true;
		Session.bFromMenu = false;
		Session.bExitWhenDone = true;
		Session.bCsv = FParse::Param(FCommandLine::Get(), TEXT("SpeedCsv"));
		Session.bDumpDraws = FParse::Param(FCommandLine::Get(), TEXT("SpeedDumpDraws"));
		Session.bDumpRdg = FParse::Param(FCommandLine::Get(), TEXT("SpeedDumpRdg"));
		if (int32 ViewOpt = 0; FParse::Value(FCommandLine::Get(), TEXT("ViewMode="), ViewOpt))
		{
			FCalmView::bOn = ViewOpt != 1;
			FCalmView::bGrows = ViewOpt != 2;
			FDriversView::bFade = ViewOpt != 3;
		}
		FParse::Value(FCommandLine::Get(), TEXT("ViewLate="), FCalmView::Pretend);
		Session.CsvPending.Reset();
		if (Session.bCsv)
		{
			if (IConsoleVariable* GpuCsv = IConsoleManager::Get().FindConsoleVariable(TEXT("r.GPUCsvStatsEnabled"))) GpuCsv->Set(1, ECVF_SetByCode);
			if (Session.bDumpRdg)
			{
				if (IConsoleVariable* RdgCsv = IConsoleManager::Get().FindConsoleVariable(TEXT("r.RDG.VerboseCSVStats"))) RdgCsv->Set(1, ECVF_SetByCode);
			}
		}
		Session.Tag = TEXT("last");
		FParse::Value(FCommandLine::Get(), TEXT("SpeedTag="), Session.Tag);
		Session.WeaponShadowShotsDir.Reset();
		if (FParse::Value(FCommandLine::Get(), TEXT("WeaponShadowShots="), Session.WeaponShadowShotsDir))
		{
			Session.WeaponShadowShotsDir = Session.WeaponShadowShotsDir.TrimQuotes();
			if (!Session.WeaponShadowShotsDir.IsEmpty()) IFileManager::Get().MakeDirectory(*Session.WeaponShadowShotsDir, true);
		}
		Session.ShadowShotsDir.Reset();
		Session.bShadowShotsSuite = FParse::Param(FCommandLine::Get(), TEXT("ShadowShotsSuite"));
		Session.bShadowShotsModes = FParse::Param(FCommandLine::Get(), TEXT("ShadowShotsModes"));
		if (FParse::Value(FCommandLine::Get(), TEXT("ShadowShots="), Session.ShadowShotsDir))
		{
			Session.ShadowShotsDir = Session.ShadowShotsDir.TrimQuotes();
			if (!Session.ShadowShotsDir.IsEmpty()) IFileManager::Get().MakeDirectory(*Session.ShadowShotsDir, true);
		}
		Session.ShadowShotIdx = 0; Session.ShadowShotPhase = 0; Session.ShadowShotWait = 0; Session.ShadowShotModeIdx = 0; Session.ShadowShotClock = 0.f;
		Session.FastShotsDir.Reset();
		if (FParse::Value(FCommandLine::Get(), TEXT("FastShots="), Session.FastShotsDir))
		{
			Session.FastShotsDir = Session.FastShotsDir.TrimQuotes();
			if (!Session.FastShotsDir.IsEmpty()) IFileManager::Get().MakeDirectory(*Session.FastShotsDir, true);
		}
		Session.SharpFastShotsDir.Reset();
		Session.SharpFastModeIdx = 0;
		if (FParse::Value(FCommandLine::Get(), TEXT("SharpFastShots="), Session.SharpFastShotsDir))
		{
			Session.SharpFastShotsDir = Session.SharpFastShotsDir.TrimQuotes();
			if (!Session.SharpFastShotsDir.IsEmpty()) IFileManager::Get().MakeDirectory(*Session.SharpFastShotsDir, true);
		}
		Session.SpeedVideoPath.Reset();
		Session.SpeedVideoFFmpeg = TEXT("D:/UnrealSetup/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe");
		Session.bSpeedVideoLockedCam = FParse::Param(FCommandLine::Get(), TEXT("SpeedVideoLocked"));
		if (FParse::Value(FCommandLine::Get(), TEXT("SpeedVideo="), Session.SpeedVideoPath))
		{
			Session.SpeedVideoPath = Session.SpeedVideoPath.TrimQuotes();
			if (!Session.SpeedVideoPath.IsEmpty())
			{
				const FString VideoDir = FPaths::GetPath(Session.SpeedVideoPath);
				if (!VideoDir.IsEmpty()) IFileManager::Get().MakeDirectory(*VideoDir, true);
			}
		}
		if (FString CustomFFmpeg; FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), CustomFFmpeg))
		{
			Session.SpeedVideoFFmpeg = CustomFFmpeg.TrimQuotes();
		}
		Session.ShotStage = 0; Session.ShotPhase = 0; Session.ShotWait = 0;
		Session.ShotClock = 0.f; Session.ShotNextFire = 0.f;
		Session.MeasureSeconds = 20.f;
		FParse::Value(FCommandLine::Get(), TEXT("SpeedSeconds="), Session.MeasureSeconds);
		Session.MeasureSeconds = FMath::Clamp(Session.MeasureSeconds, 3.f, 180.f);
		Session.WarmupSeconds = 3.f;
		FParse::Value(FCommandLine::Get(), TEXT("SpeedWarmup="), Session.WarmupSeconds);
		Session.WarmupSeconds = FMath::Clamp(Session.WarmupSeconds, 0.f, 120.f);
		Session.Index = 0;
		Session.Results.Reset();
		Session.StartedAt = FPlatformTime::Seconds();
	}
	// ARaceGameMode::StartPlay calls Super::StartPlay (which starts/resumes ASpeedTest) and then calls Start/Resume again.
	// Guard against spawning a second ASpeedTest in the same world, which otherwise records race 1 under race 2's name.
	for (TActorIterator<ASpeedTest> It(World); It; ++It)
		if (IsValid(*It) && !It->IsActorBeingDestroyed()) return;
	World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::Resume(UWorld* World)
{
	using namespace SpeedTestLocal;
	if (!World || !Session.bActive) return;
	for (TActorIterator<ASpeedTest> It(World); It; ++It)
		if (IsValid(*It) && !It->IsActorBeingDestroyed()) return;
	World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::StartFromMenu(UWorld* World, const FString& Names)
{
	using namespace SpeedTestLocal;
	if (!World) return;
	Stop(World);
	const TArray<FName> Plan = ParsePlan(Names);
	if (Plan.IsEmpty()) return;

	if (Plan.Num() == 1)
	{
		const FSceneInfo* Info = FindScene(Plan[0]);
		if (Info && Info->Map != CurrentLevelName(World) && !ADriveMap::Exists(Info->Map))
		{
			if (UGameInstance* GI = World->GetGameInstance())
				if (UTunePanel* Panel = GI->GetSubsystem<UTunePanel>())
					Panel->Say(FString::Printf(TEXT("%s: map %s is not built yet"), Info->DisplayName, *Info->Map.ToString()), 4.f);
			return;
		}
	}

	Session.bActive = true;
	Session.bFromMenu = true;
	Session.bExitWhenDone = false;
	Session.bCsv = false;
	Session.Tag = TEXT("menu");
	Session.MeasureSeconds = FMath::Clamp(SceneSeconds, 5.f, 60.f);
	Session.WarmupSeconds = 3.f;
	Session.Plan = Plan;
	Session.Index = 0;
	Session.Results.Reset();
	Session.StartedAt = FPlatformTime::Seconds();

	const FSceneInfo* First = FindScene(Session.Plan[0]);
	if (First && First->Map != CurrentLevelName(World) && ADriveMap::Exists(First->Map))
	{
		ADriveMap::Travel(World, First->Map, true);
		return;
	}
	World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::Stop(UWorld* World)
{
	using namespace SpeedTestLocal;
	Session.bActive = false;
	FSpeedSwitches::ResetAll();
	if (!World) return;
	for (TActorIterator<ASpeedTest> It(World); It; ++It)
	{
		It->RestorePlayer();
		It->Destroy();
	}
}

bool ASpeedTest::IsRunning() { return SpeedTestLocal::Session.bActive; }

FString ASpeedTest::StatusText()
{
	using namespace SpeedTestLocal;
	if (!Session.bActive || !Session.Plan.IsValidIndex(Session.Index)) return TEXT("idle");
	const FSceneInfo* Sc = FindScene(Session.Plan[Session.Index]);
	return FString::Printf(TEXT("running %d/%d: %s"), Session.Index + 1, Session.Plan.Num(), Sc ? Sc->DisplayName : TEXT("..."));
}

const FSpeedResult* ASpeedTest::LastResult(FName Scene) { return SpeedTestLocal::Session.ByScene.Find(Scene); }
FString ASpeedTest::LastBanner() { return SpeedTestLocal::Session.Banner; }

ARoundController* ASpeedTest::Player() const { return Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); }

void ASpeedTest::Say(const FString& What, float Seconds) const
{
	if (!SpeedTestLocal::Session.bFromMenu) return;
	if (UGameInstance* GI = GetGameInstance())
		if (UTunePanel* Panel = GI->GetSubsystem<UTunePanel>())
			Panel->Say(What, Seconds);
}

void ASpeedTest::RestorePlayer()
{
	ARoundGame::bFreezeVisuals = false;
	if (UWorld* W = GetWorld()) UGameplayStatics::SetGamePaused(W, false);
	if (SpeedTestLocal::Session.bSavedCalmPretend)
	{
		FCalmView::Pretend = SpeedTestLocal::Session.SavedCalmPretend;
		SpeedTestLocal::Session.bSavedCalmPretend = false;
	}
	if (ARoundController* PC = Player()) PC->Watch.Reset();
	if (Car) { Car->bAutoDrive = false; Car->AutoInput = FBuggyInput(); }
	if (bSavedState)
	{
		ALootField::StaySeconds = SavedLootStay;
		ARoundGame::Mode = SavedMode;
		if (Round)
		{
			Round->bEndlessHealth = bSavedEndless;
			if (Round->Loot()) Round->Loot()->Decide = nullptr;
		}
		bSavedState = false;
	}
}

// ---------------------------------------------------------------- ticking

void ASpeedTest::Tick(float Dt)
{
	using namespace SpeedTestLocal;
	Super::Tick(Dt);
	if (!Session.bActive)
	{
		if (bWaitingExit)
		{
			CsvWait += FApp::GetDeltaTime();
			bool bAllReady = true;
			for (const TSharedFuture<FString>& Fut : Session.CsvPending) if (Fut.IsValid() && !Fut.IsReady()) bAllReady = false;
			if (bAllReady || CsvWait >= 8.f)
			{
				bWaitingExit = false;
				Session.CsvPending.Reset();
				FPlatformMisc::RequestExit(false);
			}
			return;
		}
		SetActorTickEnabled(false);
		return;
	}

	const FSceneInfo* Scene = Session.Plan.IsValidIndex(Session.Index) ? FindScene(Session.Plan[Session.Index]) : nullptr;
	if (!Scene) { AdvanceOrFinish(); return; }

	if (!bSceneReady)
	{
		const FName HereLevel = CurrentLevelName(GetWorld());
		if (Scene->Map == HereLevel)
		{
			if (Scene->bRace)
			{
				if (!Race) { if (TActorIterator<ARaceDirector> It(GetWorld()); It) Race = *It; }
				if (!Race) return;
			}
			else
			{
				if (!Round) if (const ARoundController* PC = Player()) Round = PC->GetRound();
				if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
				if (!Round || !Car || !Round->Crowd() || !Round->Arms()) return;
				if (!bShadersAsked) { bShadersAsked = true; Shaders.Begin(); }
				if (Shaders.Step(HereLevel.ToString())) return;
			}
		}
		if (Rest <= 0.f) Rest = 1.2f;
		Rest -= Dt;
		if (Rest > 0.f) return;
		BeginScene();
		return;
	}

	const float RealDt = FApp::GetDeltaTime();
	Clock += RealDt;

	if (!Session.ShadowShotsDir.IsEmpty())
	{
		// Deterministic pixel-locked VSM vs KeptShadows picture pairs for the owner (exact same frozen frame & camera).
		// On Coast with -ShadowShotsSuite, also captures tower close-up, boss close-up, shoreline water, and full-speed driving.
		// On merged_crowd, captures both default soft weapon shadows and real weapon shadows (WeaponShadows=Real).
		struct FShadowShotSpec
		{
			FString Tag;
			int32 Kind = 0; // 0=scene default, 1=tower closeup, 2=boss closeup, 3=coast water, 4=car fast, 5=merged real weapon shadows
		};
		TArray<FShadowShotSpec> ShotSpecs;
		ShotSpecs.Add({ Scene->Name.ToString(), 0 });
		if (!Scene->bRace && Scene->Like == "merged_crowd")
		{
			ShotSpecs.Add({ TEXT("merged_crowd_real_weapons"), 5 });
		}
		if (!Scene->bRace && Session.bShadowShotsSuite && Scene->Map == "Coast" && (Scene->Name == "map_coast" || Scene->Name == "coast_wave"))
		{
			ShotSpecs.Add({ TEXT("tower_closeup"), 1 });
			ShotSpecs.Add({ TEXT("boss_closeup"), 2 });
			ShotSpecs.Add({ TEXT("water_coast"), 3 });
			ShotSpecs.Add({ TEXT("car_fast"), 4 });
		}

		const auto SetWpnShadowMode = [](int32 ChoiceVal)
		{
			for (FSpeedSwitch& SwItem : FSpeedSwitches::All())
				if (SwItem.Key == "WeaponShadows") { FSpeedSwitches::Set(SwItem, ChoiceVal); break; }
		};
		const auto FinishShadowScene = [&]()
		{
			FSunShadows::SetBigProxies(false);
			FSunShadows::SetMethod(EKeptShadowMethod::Auto);
			FSunShadows::SetKeepStill(false);
			SetWpnShadowMode(0);
			ARoundGame::bFreezeVisuals = false;
			UGameplayStatics::SetGamePaused(GetWorld(), false);
			RecordScene(*Scene);
			++Session.Index;
			bSceneReady = false;
			Rest = 0.6f;
			AdvanceOrFinish();
		};

		if (!ShotSpecs.IsValidIndex(Session.ShadowShotIdx))
		{
			FinishShadowScene();
			return;
		}
		const FShadowShotSpec& CurSpec = ShotSpecs[Session.ShadowShotIdx];
		// Mode slots: 0=vsm, 1=kept, 2=cached, 3=combined, 4=proxies (kept + ShadowBigProxies)
		TArray<int32> ModeList;
		ModeList.Add(0);
		ModeList.Add(1);
		if (Session.bShadowShotsModes && (CurSpec.Kind == 3 || CurSpec.Kind == 0))
		{
			ModeList.Add(2);
			ModeList.Add(3);
		}
		if (Session.bShadowShotsModes && (CurSpec.Kind == 1 || CurSpec.Kind == 2 || CurSpec.Kind == 4 || Scene->Like == "towers_35"))
		{
			ModeList.Add(4);
		}
		static const TCHAR* const ModeSuffixes[5] = { TEXT("vsm"), TEXT("kept"), TEXT("cached"), TEXT("combined"), TEXT("proxies") };

		if (Session.ShadowShotPhase == 0)
		{
			// Unpaused warmup / positioning before freezing for the exact pair.
			if (Scene->bRace)
			{
				if (Race && Race->GetPhase() == ERacePhase::Done) Race->StartFrom(180.f);
				Session.ShadowShotClock += Dt;
				if (Session.ShadowShotClock < 3.6f) return;
			}
			else if (CurSpec.Kind == 4)
			{
				// Full-speed driving shot with the real player driving camera.
				if (ARoundController* ShotPC = Player()) ShotPC->Watch.Reset();
				TopUpCrowd(*Scene);
				const FRoad& MainRd = Round->Map().Roads[0];
				const FVector CarPosNow = Car->GetActorLocation();
				const FVector2f CarFlat(CarPosNow.X, CarPosNow.Y);
				const float AlongNow = MainRd.Closest(CarFlat);
				const float TargetAlong = AlongNow > MainRd.Length() * 0.55f
					? FMath::Max(AlongNow - 32.f, 4.f)
					: FMath::Min(AlongNow + 32.f, MainRd.Length() - 4.f);
				const FVector2f Target2 = MainRd.At(TargetAlong);
				const FVector2f Delta2 = Target2 - CarFlat;
				const float TurnDeg = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Delta2.Y, Delta2.X)));
				FBuggyInput FastIn;
				FastIn.Steer = FMath::Clamp(TurnDeg / 22.f, -1.f, 1.f);
				FastIn.Throttle = 1.f;
				FastIn.bBoost = true;
				Car->AutoInput = FastIn;
				Session.ShadowShotClock += Dt;
				const float CarMps = Car->GetState().Velocity.Size2D() / 100.f;
				if (Session.ShadowShotClock < 1.2f || (CarMps < 18.f && Session.ShadowShotClock < 3.8f)) return;
			}
			else
			{
				TopUpCrowd(*Scene);
				DriveLoop(*Scene, Dt);
				Session.ShadowShotClock += Dt;
				if (ARoundController* ShotPC = Player())
				{
					if (CurSpec.Kind == 1 && Round && Round->AllTowers().Num() > 0)
					{
						// Close-up of a standing Tier-6 tower + its ground shadow.
						const ATowerActor* PickTower = Round->AllTowers()[0];
						const FVector TLoc = PickTower->GetActorLocation();
						FVector SunFwd(0.5f, -0.3f, -0.8f);
						if (TActorIterator<ADirectionalLight> SunIt(GetWorld()); SunIt) { SunFwd = SunIt->GetActorForwardVector(); }
						const FVector ShadowSide = FVector(SunFwd.X, SunFwd.Y, 0.0).GetSafeNormal();
						const FVector SideDir(-ShadowSide.Y, ShadowSide.X, 0.0);
						const FVector CamEye = TLoc + SideDir * 1350.0 + ShadowSide * 550.0 + FVector(0.0, 0.0, 920.0);
						const FVector CamFocus = TLoc + ShadowSide * 380.0 + FVector(0.0, 0.0, 320.0);
						ShotPC->Watch = FTransform((CamFocus - CamEye).Rotation(), CamEye);
					}
					else if (CurSpec.Kind == 2 && Round && Round->Crowd())
					{
						// Close-up of the active Boss + its cast shadow.
						const FSurfer* ActiveBoss = Round->Crowd()->Boss();
						if (ActiveBoss)
						{
							const FVector BLoc = ActiveBoss->Pos;
							FVector SunFwd(0.5f, -0.3f, -0.8f);
							if (TActorIterator<ADirectionalLight> SunIt(GetWorld()); SunIt) { SunFwd = SunIt->GetActorForwardVector(); }
							const FVector ShadowSide = FVector(SunFwd.X, SunFwd.Y, 0.0).GetSafeNormal();
							const FVector SideDir(-ShadowSide.Y, ShadowSide.X, 0.0);
							const FVector CamEye = BLoc + SideDir * 1750.0 + ShadowSide * 450.0 + FVector(0.0, 0.0, 1050.0);
							const FVector CamFocus = BLoc + ShadowSide * 350.0 + FVector(0.0, 0.0, 320.0);
							ShotPC->Watch = FTransform((CamFocus - CamEye).Rotation(), CamEye);
						}
					}
					else if (CurSpec.Kind == 3 && Round && Round->Map().Roads.Num() > 0)
					{
						// Coast beach / shoreline ramp / palms / cliffs / sea stacks / SingleLayerWater view.
						const FRoad& ShoreRd = Round->Map().Roads[0];
						const FVector2f ShorePt = ShoreRd.At(2.f);
						const FVector2f InlandPt = ShoreRd.At(FMath::Min(48.f, ShoreRd.Length() * 0.35f));
						const FVector2f ToSea = (ShorePt - InlandPt).GetSafeNormal();
						const FVector2f SideShore(-ToSea.Y, ToSea.X);
						const float ShoreZ = Round->Crowd()->Ground(InlandPt, 3000.f);
						const FVector CamEye(InlandPt.X + SideShore.X * 1800.f, InlandPt.Y + SideShore.Y * 1800.f, ShoreZ + 2200.f);
						const FVector CamFocus(ShorePt.X + ToSea.X * 2600.f, ShorePt.Y + ToSea.Y * 2600.f, 150.f);
						ShotPC->Watch = FTransform((CamFocus - CamEye).Rotation(), CamEye);
					}
				}
				// Let RoundController::MoveView apply the new Watch camera and settle TSR before freezing.
				const float MinWarmup = (Session.ShadowShotIdx == 0) ? 3.2f : 0.35f;
				if (Session.ShadowShotClock < MinWarmup) return;
			}

			// Log actual sun angle once per level for shadow tuning records.
			if (TActorIterator<ADirectionalLight> SunIt(GetWorld()); SunIt)
			{
				const FVector SunDir = SunIt->GetActorForwardVector();
				const float ElevDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(-SunDir.Z, -1.0, 1.0)));
				const float AzimDeg = FMath::RadiansToDegrees(FMath::Atan2(SunDir.Y, SunDir.X));
				UE_LOG(LogTemp, Display, TEXT("ShadowShots [%s]: map=%s sun_elev=%.1f deg azim=%.1f deg"),
					*CurSpec.Tag, *Scene->Map.ToString(), ElevDeg, AzimDeg);
			}

			SetWpnShadowMode(CurSpec.Kind == 5 ? 1 : 0);
			ARoundGame::bFreezeVisuals = true;
			UGameplayStatics::SetGamePaused(GetWorld(), true);
			Session.ShadowShotModeIdx = 0;
			FSunShadows::SetBigProxies(false);
			FSunShadows::SetMethod(EKeptShadowMethod::Auto);
			FSunShadows::SetKeepStill(false);
			Session.ShadowShotPhase = 1;
			Session.ShadowShotWait = 12;
		}
		else if (Session.ShadowShotPhase == 1)
		{
			if (--Session.ShadowShotWait <= 0)
			{
				const int32 ModeId = ModeList[Session.ShadowShotModeIdx];
				const FString OutPng = Session.ShadowShotsDir / FString::Printf(TEXT("%s_%s.png"), *CurSpec.Tag, ModeSuffixes[ModeId]);
				FScreenshotRequest::RequestScreenshot(OutPng, false, false);
				UE_LOG(LogTemp, Display, TEXT("ShadowShots: saved %s (%s)"), *OutPng, *FSunShadows::ActiveSummary(GetWorld()));
				Session.ShadowShotPhase = 2;
				Session.ShadowShotWait = 4;
			}
		}
		else if (Session.ShadowShotPhase == 2)
		{
			if (--Session.ShadowShotWait <= 0)
			{
				++Session.ShadowShotModeIdx;
				if (Session.ShadowShotModeIdx < ModeList.Num())
				{
					const int32 NextModeId = ModeList[Session.ShadowShotModeIdx];
					FSunShadows::SetBigProxies(NextModeId == 4);
					if (NextModeId == 1 || NextModeId == 4)
					{
						FSunShadows::SetMethod(EKeptShadowMethod::Auto);
						FSunShadows::SetKeepStill(true);
					}
					else if (NextModeId == 2)
					{
						FSunShadows::SetMethod(EKeptShadowMethod::CachedStatic);
						FSunShadows::SetKeepStill(true);
					}
					else
					{
						FSunShadows::SetMethod(EKeptShadowMethod::CombinedTurns);
						FSunShadows::SetKeepStill(true);
					}
					Session.ShadowShotPhase = 1;
					Session.ShadowShotWait = 18; // let staggered cascades + FarInterval=6 + TSR settle completely
				}
				else
				{
					FSunShadows::SetBigProxies(false);
					FSunShadows::SetMethod(EKeptShadowMethod::Auto);
					FSunShadows::SetKeepStill(false);
					SetWpnShadowMode(0);
					ARoundGame::bFreezeVisuals = false;
					UGameplayStatics::SetGamePaused(GetWorld(), false);
					++Session.ShadowShotIdx;
					Session.ShadowShotPhase = 0;
					Session.ShadowShotClock = 0.f;
					if (Session.ShadowShotIdx >= ShotSpecs.Num())
					{
						FinishShadowScene();
					}
				}
			}
		}
		return;
	}

	if (!Session.SharpFastShotsDir.IsEmpty() && !Scene->bRace)
	{
		// Captures exact same-moment Fast 75% comparison PNGs: Low TSR vs FXAA+SGSR vs FXAA+FSR vs FXAA+UE.
		// For map_* scenes: stage 0 = standing (stopped behind car), stage 1 = driving (moving fast).
		// For late_* / wave scenes: stage 0 = fullwave (driving camera in full 35-tower / 600-surfer fight).
		const bool bTwoStage = Scene->Name.ToString().StartsWith(TEXT("map_"));
		const int32 MaxStages = bTwoStage ? 2 : 1;
		const TCHAR* StageTag = bTwoStage ? (Session.ShotStage == 0 ? TEXT("standing") : TEXT("driving")) : TEXT("fullwave");
		struct FSharpFastShotMode { const TCHAR* Tag; int32 SmoothPreset; };
		static const FSharpFastShotMode Modes[] = {
			{ TEXT("fast_tsr"), 0 },
			{ TEXT("fast_fxaa_sgsr"), 5 },
			{ TEXT("fast_fxaa_fsr"), 6 },
			{ TEXT("fast_fxaa_ue"), 3 },
		};
		const int32 NumModes = int32(UE_ARRAY_COUNT(Modes));
		const auto ApplyShotMode = [](int32 Idx)
		{
			FFastMode::SmoothPreset = Modes[Idx].SmoothPreset;
			FFastMode::SetEnabledWithScale(true, 75);
			FFastMode::Refresh();
		};
		if (Session.ShotPhase == 0)
		{
			if (ARoundController* SharpPC = Player()) SharpPC->Watch.Reset();
			TopUpCrowd(*Scene);
			if (bTwoStage && Session.ShotStage == 0)
			{
				Car->AutoInput = FBuggyInput();
			}
			else
			{
				DriveLoop(*Scene, Dt);
			}
			if (!bTwoStage && Session.ShotClock >= Session.ShotNextFire)
			{
				Round->Arms()->FireNow();
				Session.ShotNextFire = Session.ShotClock + 1.1f;
			}
			Session.ShotClock += Dt;
			const float SpeedMps = Car ? Car->GetState().Velocity.Size2D() / 100.f : 0.f;
			const bool bReady = (bTwoStage && Session.ShotStage == 0)
				? (Session.ShotClock >= 4.0f)
				: ((Session.ShotClock >= 3.5f && SpeedMps >= 6.5f) || Session.ShotClock >= 5.5f);
			if (bReady)
			{
				UE_LOG(LogTemp, Display, TEXT("SharpFastShots %s (%s): freezing at t=%.2fs speed=%.1fm/s"),
					*Scene->Name.ToString(), StageTag, Session.ShotClock, SpeedMps);
				ARoundGame::bFreezeVisuals = true;
				UGameplayStatics::SetGamePaused(GetWorld(), true);
				Session.SharpFastModeIdx = 0;
				ApplyShotMode(0);
				Session.ShotPhase = 1;
				Session.ShotWait = 16;
			}
		}
		else if (Session.ShotPhase == 1)
		{
			if (--Session.ShotWait <= 0)
			{
				const FString ShotPath = Session.SharpFastShotsDir / FString::Printf(TEXT("%s_%s_%s.png"),
					*Scene->Name.ToString(), StageTag, Modes[Session.SharpFastModeIdx].Tag);
				FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
				UE_LOG(LogTemp, Display, TEXT("SharpFastShots: requested %s"), *ShotPath);
				Session.ShotPhase = 2;
				Session.ShotWait = 5;
			}
		}
		else if (Session.ShotPhase == 2)
		{
			if (--Session.ShotWait <= 0)
			{
				++Session.SharpFastModeIdx;
				if (Session.SharpFastModeIdx < NumModes)
				{
					ApplyShotMode(Session.SharpFastModeIdx);
					Session.ShotPhase = 1;
					Session.ShotWait = 14;
				}
				else
				{
					FFastMode::SmoothPreset = 0;
					FFastMode::SetEnabled(false);
					ARoundGame::bFreezeVisuals = false;
					UGameplayStatics::SetGamePaused(GetWorld(), false);
					++Session.ShotStage;
					Session.ShotPhase = 0;
					Session.ShotClock = 0.f;
					Session.ShotNextFire = 0.5f;
					if (Session.ShotStage >= MaxStages)
					{
						Session.ShotStage = 0;
						RecordScene(*Scene);
						++Session.Index;
						bSceneReady = false;
						Rest = 0.6f;
						AdvanceOrFinish();
					}
				}
			}
		}
		return;
	}

	if (!Session.FastShotsDir.IsEmpty())
	{
		const int32 MaxStages = Scene->bRace ? 1 : 2; // 0 = fight overview (or race driving), 1 = behind-car driving
		const TCHAR* StageTag = Scene->bRace ? TEXT("drive") : (Session.ShotStage == 0 ? TEXT("fight") : TEXT("drive"));
		if (Session.ShotPhase == 0)
		{
			if (!Scene->bRace)
			{
				TopUpCrowd(*Scene);
				DriveLoop(*Scene, Dt);
				if (Session.ShotClock >= Session.ShotNextFire)
				{
					Round->Arms()->FireNow();
					Session.ShotNextFire = Session.ShotClock + 1.1f;
				}
			}
			else if (Race && Race->GetPhase() == ERacePhase::Done)
			{
				Race->StartFrom(180.f);
			}
			Session.ShotClock += Dt;
			const float SpeedMps = (!Scene->bRace && Car) ? Car->GetState().Velocity.Size2D() / 100.f : 15.f;
			const bool bShotReady = Scene->bRace
				? (Session.ShotClock >= 4.5f)
				: (Session.ShotStage == 0 ? (Session.ShotClock >= 4.0f) : ((Session.ShotClock >= 2.8f && SpeedMps >= 6.5f) || Session.ShotClock >= 4.5f));
			if (bShotReady)
			{
				UE_LOG(LogTemp, Display, TEXT("FastShots %s (%s): freezing at t=%.2fs speed=%.1fm/s"),
					*Scene->Name.ToString(), StageTag, Session.ShotClock, SpeedMps);
				FFastMode::SetEnabled(false);
				ARoundGame::bFreezeVisuals = true;
				UGameplayStatics::SetGamePaused(GetWorld(), true);
				Session.ShotPhase = 1;
				Session.ShotWait = 12;
			}
		}
		else if (Session.ShotPhase == 1)
		{
			if (--Session.ShotWait <= 0)
			{
				const FString ShotPath = Session.FastShotsDir / FString::Printf(TEXT("%s_%s_highest.png"), *Scene->Name.ToString(), StageTag);
				FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
				UE_LOG(LogTemp, Display, TEXT("FastShots: requested %s"), *ShotPath);
				Session.ShotPhase = 2;
				Session.ShotWait = 5;
			}
		}
		else if (Session.ShotPhase == 2)
		{
			if (--Session.ShotWait <= 0)
			{
				FFastMode::SetEnabled(true);
				Session.ShotPhase = 3;
				Session.ShotWait = 18;
			}
		}
		else if (Session.ShotPhase == 3)
		{
			if (--Session.ShotWait <= 0)
			{
				const FString ShotPath = Session.FastShotsDir / FString::Printf(TEXT("%s_%s_fast.png"), *Scene->Name.ToString(), StageTag);
				FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
				UE_LOG(LogTemp, Display, TEXT("FastShots: requested %s"), *ShotPath);
				Session.ShotPhase = 4;
				Session.ShotWait = 5;
			}
		}
		else if (Session.ShotPhase == 4)
		{
			if (--Session.ShotWait <= 0)
			{
				FFastMode::SetEnabled(false);
				ARoundGame::bFreezeVisuals = false;
				UGameplayStatics::SetGamePaused(GetWorld(), false);
				++Session.ShotStage;
				Session.ShotPhase = 0;
				Session.ShotClock = 0.f;
				Session.ShotNextFire = 0.5f;
				if (Session.ShotStage < MaxStages)
				{
					// Stage 1: switch to player third-person driving camera behind the buggy!
					if (ARoundController* FastPC = Player()) FastPC->Watch.Reset();
				}
				else
				{
					Session.ShotStage = 0;
					RecordScene(*Scene);
					++Session.Index;
					bSceneReady = false;
					Rest = 0.6f;
					AdvanceOrFinish();
				}
			}
		}
		return;
	}

	if (!Session.WeaponShadowShotsDir.IsEmpty() && !Scene->bRace)
	{
		static const TCHAR* const StageNames[3] = { TEXT("standing"), TEXT("driving"), TEXT("air") };
		const auto SetWeaponShadowsChoice = [](int32 Choice)
		{
			for (FSpeedSwitch& Sw : FSpeedSwitches::All())
				if (Sw.Key == "WeaponShadows") { FSpeedSwitches::Set(Sw, Choice); break; }
		};
		if (Session.ShotPhase == 0)
		{
			TopUpCrowd(*Scene);
			if (Session.ShotStage == 0) Car->AutoInput = FBuggyInput();
			else DriveLoop(*Scene, Dt);
			Session.ShotClock += Dt;
			if (Session.ShotClock >= Session.ShotNextFire)
			{
				Round->Arms()->FireNow();
				Session.ShotNextFire = Session.ShotClock + 1.1f;
			}
			const float SpeedMps = Car->GetState().Velocity.Size2D() / 100.f;
			bool bReady = false;
			if (Session.ShotStage == 0) bReady = Session.ShotClock >= 3.2f;
			else if (Session.ShotStage == 1) bReady = (Session.ShotClock >= 3.5f && SpeedMps >= 6.5f) || Session.ShotClock >= 5.5f;
			else bReady = (Session.ShotClock >= 0.6f && GMaxWeaponAboveCm >= 350.f) || (Session.ShotClock >= 4.5f && GMaxWeaponAboveCm >= 200.f) || Session.ShotClock >= 9.0f;
			if (bReady)
			{
				UE_LOG(LogTemp, Display, TEXT("WeaponShadowShots stage %s: freezing at t=%.2fs speed=%.1fm/s air=%.0fcm"),
					StageNames[Session.ShotStage], Session.ShotClock, SpeedMps, GMaxWeaponAboveCm);
				SetWeaponShadowsChoice(0);
				ARoundGame::bFreezeVisuals = true;
				UGameplayStatics::SetGamePaused(GetWorld(), true);
				Session.ShotPhase = 1;
				Session.ShotWait = 8;
			}
		}
		else if (Session.ShotPhase == 1)
		{
			if (--Session.ShotWait <= 0)
			{
				const FString Path = Session.WeaponShadowShotsDir / FString::Printf(TEXT("weapon_shadows_%s_on.png"), StageNames[Session.ShotStage]);
				FScreenshotRequest::RequestScreenshot(Path, false, false);
				UE_LOG(LogTemp, Display, TEXT("WeaponShadowShots: requested %s"), *Path);
				Session.ShotPhase = 2;
				Session.ShotWait = 4;
			}
		}
		else if (Session.ShotPhase == 2)
		{
			if (--Session.ShotWait <= 0)
			{
				SetWeaponShadowsChoice(1);
				Session.ShotPhase = 3;
				Session.ShotWait = 10;
			}
		}
		else if (Session.ShotPhase == 3)
		{
			if (--Session.ShotWait <= 0)
			{
				const FString Path = Session.WeaponShadowShotsDir / FString::Printf(TEXT("weapon_shadows_%s_off.png"), StageNames[Session.ShotStage]);
				FScreenshotRequest::RequestScreenshot(Path, false, false);
				UE_LOG(LogTemp, Display, TEXT("WeaponShadowShots: requested %s"), *Path);
				Session.ShotPhase = 4;
				Session.ShotWait = 4;
			}
		}
		else if (Session.ShotPhase == 4)
		{
			if (--Session.ShotWait <= 0)
			{
				SetWeaponShadowsChoice(0);
				ARoundGame::bFreezeVisuals = false;
				UGameplayStatics::SetGamePaused(GetWorld(), false);
				++Session.ShotStage;
				Session.ShotPhase = 0;
				Session.ShotClock = 0.f;
				Session.ShotNextFire = 0.5f;
				if (Session.ShotStage >= 3)
				{
					RecordScene(*Scene);
					++Session.Index;
					bSceneReady = false;
					Rest = 0.6f;
					AdvanceOrFinish();
				}
			}
		}
		return;
	}

	if (Scene->bRace)
	{
		if (Race && Race->GetPhase() == ERacePhase::Done) Race->StartFrom(180.f);
	}
	else
	{
		TopUpCrowd(*Scene);
		DriveLoop(*Scene, Dt);
		FSpeedCam::Frame(Player(), Round, Car, *Scene, Clock, Dt);
		if (Scene->Like == "endgame" && bDustinReady)
		{
			if (ASurprises* Surp = ASurprises::Of(Round))
			{
				if (!Surp->Dustin.IsWaiting() && !Surp->Dustin.IsSucking())
				{
					FDustin::Scatter(*Round, 90);
					Surp->Dustin.PutAhead(*Round);
					Surp->Dustin.FetchNow(*Round);
				}
			}
		}
	}

	if (Clock >= Warmup)
	{
		if (FrameMs.IsEmpty() && Round)
		{
			int32 SkinActive = 0, TotalTowers = 0;
			for (const ATowerActor* Tow : Round->AllTowers())
				if (Tow) { ++TotalTowers; if (Tow->IsUsingSkin()) ++SkinActive; }
			UE_LOG(LogTemp, Display, TEXT("SpeedTest warmup done (%.1fs): %d/%d towers using TowerSkins"),
				Warmup, SkinActive, TotalTowers);
		}
#if CSV_PROFILER
		if (Session.bCsv && !bCsvStarted)
		{
			bCsvStarted = true;
			FCsvProfiler::Get()->BeginCapture(-1, FPaths::ProjectSavedDir() / TEXT("Profiling/CSV"), FString::Printf(TEXT("%s-%s.csv"), *Session.Tag, *Scene->Name.ToString()));
		}
#endif
		if (FSpeedPieces::Wanted()) FSpeedPieces::Sample(GetWorld());
		if (FSpeedMaterials::Wanted()) FSpeedMaterials::Sample(GetWorld(), Session.Tag, Scene->Name.ToString());
		if (FSpeedCount::Wanted()) FSpeedCount::Sample(GetWorld(), Scene->Name);
		if (!Session.SpeedVideoPath.IsEmpty())
		{
			if (!VideoTape.IsOn())
			{
				const FString ClipFile = Session.Plan.Num() > 1
					? FPaths::Combine(FPaths::GetPath(Session.SpeedVideoPath),
						FString::Printf(TEXT("%s-%s.%s"), *FPaths::GetBaseFilename(Session.SpeedVideoPath), *Scene->Name.ToString(), *FPaths::GetExtension(Session.SpeedVideoPath)))
					: Session.SpeedVideoPath;
				VideoTape.Start(ClipFile, Session.SpeedVideoFFmpeg);
				UE_LOG(LogTemp, Display, TEXT("SpeedVideo: recording %s (%.1fs)"), *ClipFile, Measure);
			}
			VideoTape.Frame(GetWorld());
		}
		if ((Session.bDumpDraws || Session.bDumpRdg) && !bDrawsDumped && Clock >= Warmup + 1.5f)
		{
			bDrawsDumped = true;
			if (Session.bDumpDraws) DumpSceneDraws(*Scene);
			if (Session.bDumpRdg && GEngine)
			{
				UWorld* RdgWorld = GetWorld();
				const FString RdgDir = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FString::Printf(TEXT("rdg_%s_%s"), *Session.Tag, *Scene->Name.ToString()));
				IFileManager::Get().MakeDirectory(*RdgDir, true);
				const auto SetRdgInt = [](const TCHAR* InVarName, int32 InVal) { if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(InVarName)) Var->Set(InVal, ECVF_SetByCode); };
				const auto SetRdgFloat = [](const TCHAR* InVarName, float InVal) { if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(InVarName)) Var->Set(InVal, ECVF_SetByCode); };
				SetRdgInt(TEXT("r.ProfileGPU.Sort"), 0);
				SetRdgInt(TEXT("r.ProfileGPU.ShowLeafEvents"), 1);
				SetRdgFloat(TEXT("r.ProfileGPU.ThresholdPercent"), 0.f);
				SetRdgInt(TEXT("r.ProfileGPU.ShowUI"), 0);
				SetRdgInt(TEXT("r.ProfileGPU.ShowStats"), 1);
				SetRdgInt(TEXT("r.ProfileGPU.UnicodeOutput"), 0);
				GEngine->Exec(RdgWorld, TEXT("ProfileGPU"));
				SetRdgInt(TEXT("r.DumpGPU.Texture"), 0);
				SetRdgInt(TEXT("r.DumpGPU.Buffer"), 0);
				SetRdgInt(TEXT("r.DumpGPU.PassParameters"), 0);
				SetRdgInt(TEXT("r.DumpGPU.Explore"), 0);
				SetRdgInt(TEXT("r.DumpGPU.Upload"), 0);
				SetRdgInt(TEXT("r.DumpGPU.Profile"), 1);
				SetRdgInt(TEXT("r.DumpGPU.FrameCount"), 1);
				if (IConsoleVariable* DirVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.DumpGPU.Directory"))) DirVar->Set(*RdgDir, ECVF_SetByCode);
				GEngine->Exec(RdgWorld, TEXT("r.DumpGPU"));
				UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: requested ProfileGPU + lightweight r.DumpGPU to %s"), *Scene->Name.ToString(), *RdgDir);
			}
		}
		const float CurFrameMs = RealDt * 1000.f;
		const float CurGameMs = FPlatformTime::ToMilliseconds(GGameThreadTime);
		const float CurDrawMs = FPlatformTime::ToMilliseconds(GRenderThreadTime);
		const float CurGpuMs = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
		const float CurRhiMs = FPlatformTime::ToMilliseconds(GRHIThreadTime);
		const float CurSwapMs = FPlatformTime::ToMilliseconds(GSwapBufferTime);
		const int32 CurDrawCalls = GNumDrawCallsRHI[0];
		const int32 CurTris = GNumPrimitivesDrawnRHI[0];

		FrameMs.Add(CurFrameMs);
		if (FThreadWork::Wanted()) FThreadWork::Sample(CurFrameMs);
		GameMs.Add(CurGameMs);
		RenderMs.Add(CurDrawMs);
		GpuMs.Add(CurGpuMs);
		RhiMs.Add(CurRhiMs);
		SwapSum += CurSwapMs;
		DrawCallsSum += CurDrawCalls;
		TrisSum += CurTris;
		InstUploadSum += FSpeedLab::LastInstancesUploaded;
		PoolsChangedSum += FSpeedLab::LastPoolsChanged;
		ProxyRebuildSum += FSpeedLab::LastProxiesRebuilt;
		SurfersSeenSum += FSpeedLab::LastSurfersSeen;

		if (Round && Round->Crowd())
		{
			CrowdMoveSum += Round->Crowd()->MoveMs;
			CrowdDrawSum += Round->Crowd()->DrawMs;
		}
		FCosts& CostRow = Costs.AddDefaulted_GetRef();
		float OurPartsMs = 0.f;
		for (int32 i = 0; i < FFrameCost::Num; ++i)
		{
			CostRow.Ms[i] = float(FFrameCost::Last[i]);
			OurPartsMs += CostRow.Ms[i];
		}
		const float CurUnnamedMs = FMath::Max(CurGameMs - OurPartsMs, 0.f);

		if (FSpeedSwitches::IsComparing())
		{
			FSpeedSwitches::CompareFrame(Clock - Warmup, CurFrameMs, CurGameMs, CurDrawMs, CurGpuMs, CurRhiMs, CurUnnamedMs, CurDrawCalls, CurTris);
			FSpeedSwitches::Tick(GetWorld(), RealDt);
		}
	}
	if (Round && Round->Crowd()) Round->Crowd()->MoveMs = Round->Crowd()->DrawMs = 0.0;

	if (Session.bFromMenu && Clock - LastSay >= 1.f)
	{
		LastSay = Clock;
		const float Left = FMath::Max(Warmup + Measure - Clock, 0.f);
		Say(FString::Printf(TEXT("Speed test (%d/%d): %s - %s (%.0f s left)"),
			Session.Index + 1, Session.Plan.Num(), Scene->DisplayName,
			Clock < Warmup ? TEXT("warming up") : TEXT("measuring"), Left), 1.5f);
	}

	if (Clock < Warmup + Measure) return;

	VideoTape.Stop();
#if CSV_PROFILER
	if (bCsvStarted)
	{
		bCsvStarted = false;
		Session.CsvPending.Add(FCsvProfiler::Get()->EndCapture());
	}
#endif
	FSpeedSwitches::EndCompare(Session.Tag);
	RecordScene(*Scene);
	++Session.Index;
	bSceneReady = false;
	Rest = 0.6f;
	AdvanceOrFinish();
}

// ---------------------------------------------------------------- setup

void ASpeedTest::BeginScene()
{
	using namespace SpeedTestLocal;
	while (Session.Index < Session.Plan.Num())
	{
		const FSceneInfo* Scene = FindScene(Session.Plan[Session.Index]);
		if (!Scene) { ++Session.Index; continue; }

		const FName HereLevel = CurrentLevelName(GetWorld());
		if (Scene->Map != HereLevel)
		{
			if (!ADriveMap::Exists(Scene->Map))
			{
				FSpeedResult Skip;
				Skip.Name = Scene->Name;
				Skip.DisplayName = Scene->DisplayName;
				Skip.Map = Scene->Map;
				Skip.Seed = Scene->Seed;
				Skip.bRace = Scene->bRace;
				Skip.Skipped = TEXT("map not built yet");
				Session.Results.Add(Skip);
				Session.ByScene.Add(Scene->Name, Skip);
				UE_LOG(LogTemp, Display, TEXT("SpeedTest: skipped %s (level %s not built yet)"), *Scene->Name.ToString(), *Scene->Map.ToString());
				++Session.Index;
				continue;
			}
			ADriveMap::Travel(GetWorld(), Scene->Map, Session.bFromMenu);
			SetActorTickEnabled(false);
			return;
		}

		if (Scene->bRace) SetupRaceScene(*Scene);
		else SetupRoundScene(*Scene);
		return;
	}
	AdvanceOrFinish();
}

void ASpeedTest::BuildFinishedTowers(int32 Count, const FVector2f& NearPoint, bool bAllSites, int32 WantMerged)
{
	const TArray<FTowerSite>& Sites = Round->Map().Sites;
	TArray<int32> Order;
	for (int32 i = 0; i < Round->Map().OwnSites; ++i) Order.Add(i);
	if (!bAllSites)
	{
		Order.Sort([&](int32 A, int32 B)
		{
			const float Da = FVector2f::DistSquared(FVector2f(Sites[A].Where.X, Sites[A].Where.Y), NearPoint);
			const float Db = FVector2f::DistSquared(FVector2f(Sites[B].Where.X, Sites[B].Where.Y), NearPoint);
			return FMath::IsNearlyEqual(Da, Db, 1.f) ? Sites[A].Id < Sites[B].Id : Da < Db;
		});
	}
	static const FName Core[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
	static const FName Five[5] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "RampTower" };

	Round->Xp = 9000000;
	for (int32 k = 0; k < Order.Num() && Round->AllTowers().Num() < Count; ++k)
	{
		const int32 Site = Order[k];
		FName Type = Five[k % 5];
		if (!Round->Fits(Site, Type)) Type = Core[k % 4];
		ATowerActor* T = Round->Build(Site, Type);
		if (!T) continue;
		const int32 MainPath = k % 2, OffPath = 1 - MainPath;
		while (T->Tier[OffPath] < 2 && T->CanUpgrade(OffPath)) T->Upgrade(OffPath);
		while (T->Tier[MainPath] < 6 && T->CanUpgrade(MainPath)) T->Upgrade(MainPath);
	}

	const TGuardValue<int32> MostGuard(FBuildRules::MostTowers, FMath::Max(FBuildRules::MostTowers, Count + WantMerged * 2));
	const TGuardValue<bool> AnywhereGuard(FBuildRules::bAnywhere, true);
	for (int32 Ring = 28, k = 0; Ring <= 130 && Round->AllTowers().Num() < Count; Ring += 4)
	{
		for (int32 i = 0; i < Ring && Round->AllTowers().Num() < Count; ++i)
		{
			const float Ang = 2.f * PI * i / Ring;
			const FName Type = Core[k % 4];
			const FBuildSpot Spot = FBuildRules::Check(*Round, NearPoint + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Ring * 100.f, Type);
			ATowerActor* T = Spot.bOk ? Round->BuildAt(Spot, Type) : nullptr;
			if (!T) continue;
			const int32 MainPath = k % 2, OffPath = 1 - MainPath;
			while (T->Tier[OffPath] < 2 && T->CanUpgrade(OffPath)) T->Upgrade(OffPath);
			while (T->Tier[MainPath] < 6 && T->CanUpgrade(MainPath)) T->Upgrade(MainPath);
			++k;
		}
	}
	Round->LinkTowers();

	if (WantMerged > 0)
	{
		const TGuardValue<bool> AnyRoundGuard(FMerged::bAnyRound, true);
		const TGuardValue<bool> FreeMergeGuard(FMerged::bFree, true);
		int32 MadeMerges = 0;
		TArray<ATowerActor*> Snapshot;
		for (ATowerActor* T : Round->AllTowers()) Snapshot.Add(T);
		for (ATowerActor* One : Snapshot)
		{
			if (MadeMerges >= WantMerged) break;
			if (!IsValid(One) || MergedTowers::IsMerged(*One) || MergedTowers::Whole(*Round, *One)) continue;
			FMergeInfo MergeInfo;
			ATowerActor* PartnerTower = MergedTowers::Partner(*Round, *One, &MergeInfo);
			if (PartnerTower && !MergedTowers::Whole(*Round, *PartnerTower))
			{
				if (MergedTowers::Merge(*Round, *One, *PartnerTower)) ++MadeMerges;
			}
		}
		if (MadeMerges < WantMerged)
		{
			for (int32 a = 0; a < Snapshot.Num() && MadeMerges < WantMerged; ++a)
			{
				ATowerActor* One = Snapshot[a];
				if (!IsValid(One) || !One->Info || MergedTowers::IsMerged(*One) || MergedTowers::Whole(*Round, *One)) continue;
				ATowerActor* BestTwo = nullptr;
				float BestDistSq = FMath::Square(3200.f);
				for (int32 b = a + 1; b < Snapshot.Num(); ++b)
				{
					ATowerActor* Two = Snapshot[b];
					if (!IsValid(Two) || !Two->Info || MergedTowers::IsMerged(*Two) || MergedTowers::Whole(*Round, *Two)) continue;
					if (!MergedTowers::Of(One->Info->Name, Two->Info->Name).IsSet()) continue;
					const float D2 = float(FVector::DistSquared2D(One->GetActorLocation(), Two->GetActorLocation()));
					if (D2 < BestDistSq) { BestDistSq = D2; BestTwo = Two; }
				}
				if (BestTwo && MergedTowers::Merge(*Round, *One, *BestTwo)) ++MadeMerges;
			}
		}
		UE_LOG(LogTemp, Display, TEXT("SpeedTest: created %d merged towers (total towers now %d)"), MadeMerges, Round->AllTowers().Num());
	}
}

void ASpeedTest::BuildMerged14AndTowers(int32 NormalCount, const FVector2f& NearPoint)
{
	Round->Xp = 50000000;
	const TGuardValue<int32> Most(FBuildRules::MostTowers, 160);
	const TGuardValue<bool> Anywhere(FBuildRules::bAnywhere, true);
	const TGuardValue<bool> NoSnap(FBuildRules::bSnap, false);
	const TGuardValue<bool> AnyRound(FMerged::bAnyRound, true);

	auto MaxOut = [](ATowerActor* T, int32 Variant)
	{
		if (!T) return;
		const int32 MainPath = Variant % 2, OffPath = 1 - MainPath;
		while (T->Tier[OffPath] < 2 && T->CanUpgrade(OffPath)) T->Upgrade(OffPath);
		while (T->Tier[MainPath] < 6 && T->CanUpgrade(MainPath)) T->Upgrade(MainPath);
	};

	int32 MergedBuilt = 0;
	int32 MergeIdx = 0;
	for (const FName MergeName : MergedTowers::Names())
	{
		const TOptional<FMergeInfo> Info = MergedTowers::Info(MergeName);
		if (!Info) continue;
		const double MinDist = FBuildRules::Between(Info->From[0], Info->From[1]) * 100.0 + 20.0;
		ATowerActor* Merged = nullptr;
		for (int32 Ring = 28; Ring <= 155 && !Merged; Ring += 5)
		{
			const int32 Steps = FMath::Max(Ring, 24);
			for (int32 StepIdx = 0; StepIdx < Steps && !Merged; ++StepIdx)
			{
				const float Angle = 2.f * PI * (StepIdx + (MergeIdx * 0.37f)) / Steps;
				const FVector2f PosA = NearPoint + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Ring * 100.f;
				const FBuildSpot SpotA = FBuildRules::Check(*Round, PosA, Info->From[0]);
				if (!SpotA.bOk) continue;

				FBuildSpot ChosenB;
				for (int32 DirIdx = 0; DirIdx < 8; ++DirIdx)
				{
					const float SideAngle = Angle + HALF_PI + DirIdx * (PI * 0.25f);
					const FVector2f PosB = FVector2f(SpotA.Where.X, SpotA.Where.Y) + FVector2f(FMath::Cos(SideAngle), FMath::Sin(SideAngle)) * 1800.f;
					const FBuildSpot SpotB = FBuildRules::Check(*Round, PosB, Info->From[1]);
					if (!SpotB.bOk) continue;
					const double DistAB = FVector::Dist2D(SpotA.Where, SpotB.Where);
					if (DistAB < MinDist || DistAB > 2150.0) continue;
					ChosenB = SpotB;
					break;
				}
				if (!ChosenB.bOk) continue;

				ATowerActor* HalfA = Round->BuildAt(SpotA, Info->From[0]);
				if (!HalfA) continue;
				const FBuildSpot SpotBNow = FBuildRules::Check(*Round, FVector2f(ChosenB.Where.X, ChosenB.Where.Y), Info->From[1]);
				ATowerActor* HalfB = SpotBNow.bOk ? Round->BuildAt(SpotBNow, Info->From[1]) : nullptr;
				if (!HalfB) break;
				MaxOut(HalfA, MergeIdx);
				MaxOut(HalfB, MergeIdx + 1);
				Merged = MergedTowers::Merge(*Round, *HalfA, *HalfB);
			}
		}
		if (Merged) ++MergedBuilt;
		++MergeIdx;
	}

	static const FName Variety[] = {
		"WaterCannon", "Freezer", "GiantFan", "LightningTower", "RampTower",
		"Decoy", "Whirlpool", "Lighthouse", "UrchinNursery", "HermitCrab", "ShirtCannon", "Signpost", "Bank"
	};
	static const FName Core[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
	int32 NormalBuilt = 0;
	for (int32 Site = 0; Site < Round->Map().OwnSites && NormalBuilt < NormalCount; ++Site)
	{
		FName Type = Variety[NormalBuilt % UE_ARRAY_COUNT(Variety)];
		if (!Round->CanBuild(Site, Type)) Type = Core[NormalBuilt % 4];
		ATowerActor* T = Round->Build(Site, Type);
		if (!T) continue;
		MaxOut(T, NormalBuilt);
		++NormalBuilt;
	}
	for (int32 Ring = 28, TryIdx = 0; Ring <= 165 && NormalBuilt < NormalCount; Ring += 4)
	{
		for (int32 StepIdx = 0; StepIdx < Ring && NormalBuilt < NormalCount; ++StepIdx)
		{
			const float Angle = 2.f * PI * StepIdx / Ring;
			const FVector2f Pos = NearPoint + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Ring * 100.f;
			FName Type = Variety[TryIdx % UE_ARRAY_COUNT(Variety)];
			FBuildSpot Spot = FBuildRules::Check(*Round, Pos, Type);
			if (!Spot.bOk) { Type = Core[TryIdx % 4]; Spot = FBuildRules::Check(*Round, Pos, Type); }
			ATowerActor* T = Spot.bOk ? Round->BuildAt(Spot, Type) : nullptr;
			++TryIdx;
			if (!T) continue;
			MaxOut(T, NormalBuilt);
			++NormalBuilt;
		}
	}
	Round->LinkTowers();
	UE_LOG(LogTemp, Display, TEXT("SpeedTest merged_14: built %d/14 merged towers and %d/%d normal towers (%d actors total)"),
		MergedBuilt, NormalBuilt, NormalCount, Round->AllTowers().Num());
}

void ASpeedTest::SetupRaceScene(const FSceneInfo& Scene)
{
	using namespace SpeedTestLocal;
	Dice.Initialize(Scene.Seed * 7919 + 17);
	if (Race)
	{
		Race->Seed = Scene.Seed;
		Race->Restart();
		Race->StartFrom(180.f);
	}
	LoopDir = 1;
	SpawnCounter = 0;
	Clock = 0.f;
	bCsvStarted = false;
	bDrawsDumped = false;
	bDustinReady = false;
	LastSay = -10.f;
	Warmup = Session.WarmupSeconds;
	Measure = Session.MeasureSeconds;
	if (Session.bExitWhenDone && FSpeedSwitches::StartCompare(Scene.Name.ToString())) Measure = FSpeedSwitches::CompareSeconds();
	CrowdMoveSum = CrowdDrawSum = 0.0;
	SwapSum = DrawCallsSum = TrisSum = 0.0;
	InstUploadSum = PoolsChangedSum = ProxyRebuildSum = SurfersSeenSum = 0.0;
	Costs.Reset(); Costs.Reserve(3000);
	FrameMs.Reset(); GameMs.Reset(); RenderMs.Reset(); GpuMs.Reset(); RhiMs.Reset();
	FrameMs.Reserve(3000); GameMs.Reserve(3000); RenderMs.Reserve(3000); GpuMs.Reserve(3000); RhiMs.Reserve(3000);
	bSceneReady = true;
	Session.ShadowShotIdx = 0; Session.ShadowShotPhase = 0; Session.ShadowShotWait = 0; Session.ShadowShotModeIdx = 0; Session.ShadowShotClock = 0.f;
	if (!Session.FastShotsDir.IsEmpty())
	{
		Session.ShotStage = 0; Session.ShotPhase = 0; Session.ShotWait = 0;
		Session.ShotClock = 0.f; Session.ShotNextFire = 0.6f;
		FFastMode::SetEnabled(false);
	}
	FSpeedPieces::Begin();
	UE_LOG(LogTemp, Display, TEXT("SpeedTest: starting race scene %s on %s (seed %d)"),
		*Scene.Name.ToString(), *Scene.Map.ToString(), Scene.Seed);
}

void ASpeedTest::SetupRoundScene(const FSceneInfo& Scene)
{
	using namespace SpeedTestLocal;
	if (!bSavedState)
	{
		SavedLootStay = ALootField::StaySeconds;
		SavedMode = ARoundGame::Mode;
		bSavedEndless = Round->bEndlessHealth;
		bSavedState = true;
	}

	Dice.Initialize(Scene.Seed * 7919 + 17);
	FSpeedCount::Begin(Scene);
	ARoundGame::Mode = "Normal";
	Round->SetDifficulty("Hard");
	Round->Restart();
	Round->bEndlessHealth = true;
	ALootField::StaySeconds = 0.1f;
	Round->Loot()->Clear();
	Round->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };

	const bool bAvoidFinale = (Scene.Map == "Dam" || Scene.Map == "Redwater");
	const int32 TargetWave = bAvoidFinale ? Round->WaveCount() - (Round->WaveCount() > 15 ? 2 : 1) : Round->WaveCount();
	Round->SkipTo(FMath::Min(TargetWave, Round->WaveCount()));
	Round->StartWave();
	Round->SkipQueue();

	const TArray<FRoad>& Ways = Round->Map().Roads;
	const FVector2f Tank = Round->Map().Tank;
	const float TankZ = Round->Crowd()->Ground(Tank, 3000.f);
	const FRoad& Road0 = Ways[0];

	// ---- towers and weapons
	FLoadout& Load = Round->Arms()->Load;
	Load.Clear();
	if (FSpeedCount::IsItem(Scene.Name)) FSpeedCount::Build(Scene, *Round);
	else if (Scene.Like == "quiet")
	{
		// Quiet moment: no towers, no weapons, no crowd.
	}
	else if (Scene.Like == "towers_35")
	{
		BuildFinishedTowers(35, Tank, true, 0);
		Load.Give("PersonalWave", 1);
	}
	else if (Scene.Like == "towers_8kinds")
	{
		// Realistic late-round 8-kind layout: 45 towers across 8 distinct tower kinds at mixed tiers, spanning near to far.
		static const FName EightKinds[8] = {
			"WaterCannon", "Freezer", "GiantFan", "LightningTower",
			"Lighthouse", "MaxVolume", "ShirtCannon", "HermitCrab"
		};
		const TArray<FTowerSite>& AllSites = Round->Map().Sites;
		TArray<int32> SiteOrder;
		for (int32 SiteIdx = 0; SiteIdx < Round->Map().OwnSites; ++SiteIdx) SiteOrder.Add(SiteIdx);
		SiteOrder.Sort([&](int32 A, int32 B)
		{
			const float Da = FVector2f::DistSquared(FVector2f(AllSites[A].Where.X, AllSites[A].Where.Y), Tank);
			const float Db = FVector2f::DistSquared(FVector2f(AllSites[B].Where.X, AllSites[B].Where.Y), Tank);
			return FMath::IsNearlyEqual(Da, Db, 1.f) ? AllSites[A].Id < AllSites[B].Id : Da < Db;
		});
		const auto Upgrade8 = [](ATowerActor* Tow, int32 Seq)
		{
			const int32 MainPath = (Seq / 8) % 2, OffPath = 1 - MainPath;
			const int32 MainMax = (Seq % 3 == 0) ? 3 : 6;
			const int32 OffMax = (Seq % 3 == 0) ? 1 : 2;
			while (Tow->Tier[OffPath] < OffMax && Tow->CanUpgrade(OffPath)) Tow->Upgrade(OffPath);
			while (Tow->Tier[MainPath] < MainMax && Tow->CanUpgrade(MainPath)) Tow->Upgrade(MainPath);
		};
		Round->Xp = 9000000;
		const TGuardValue<int32> MostGuard(FBuildRules::MostTowers, FMath::Max(FBuildRules::MostTowers, 60));
		const TGuardValue<bool> AnywhereGuard(FBuildRules::bAnywhere, true);
		int32 Built8 = 0;
		for (int32 Idx = 0; Idx < SiteOrder.Num() && Round->AllTowers().Num() < Scene.Towers; ++Idx)
		{
			const int32 Site = SiteOrder[Idx];
			FName KindName = EightKinds[Built8 % 8];
			if (!Round->Fits(Site, KindName)) KindName = EightKinds[Built8 % 4];
			if (ATowerActor* BuiltTow = Round->Build(Site, KindName))
			{
				Upgrade8(BuiltTow, Built8);
				++Built8;
			}
		}
		for (int32 Ring = 24; Ring <= 140 && Round->AllTowers().Num() < Scene.Towers; Ring += 5)
		{
			for (int32 StepIdx = 0; StepIdx < Ring && Round->AllTowers().Num() < Scene.Towers; ++StepIdx)
			{
				const float Ang = 2.f * PI * StepIdx / Ring;
				const FName KindName = EightKinds[Built8 % 8];
				const FBuildSpot BuiltSpot = FBuildRules::Check(*Round, Tank + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Ring * 100.f, KindName);
				if (ATowerActor* BuiltTow = BuiltSpot.bOk ? Round->BuildAt(BuiltSpot, KindName) : nullptr)
				{
					Upgrade8(BuiltTow, Built8);
					++Built8;
				}
			}
		}
		Round->LinkTowers();
		Load.Give("PersonalWave", 5);
		Load.Give("SharkPack", 5);
		Load.Give("BeachBall", 5);
		Load.Give("CoconutMortar", 5);
	}
	else if (Scene.Like == "merged_crowd")
	{
		const FVector2f Mid = Road0.At(Road0.Length() * 0.42f);
		BuildFinishedTowers(8, Mid, false, 0);
		for (const FName W : { FName("Tsunami"), FName("Pinball"), FName("StormGrid"), FName("GhostArmy"), FName("MeteorShower"), FName("Sharknado") })
			Load.Give(W, 1);
		for (const FName E : { FName("MoreAtOnce"), FName("BiggerArea"), FName("FasterFiring"), FName("LongerLasting"), FName("Bounce"), FName("ChainReaction") })
			Load.Give(E, 3);
	}
	else if (Scene.Like == "light_shows")
	{
		const FVector2f Mid = Road0.At(Road0.Length() * 0.42f);
		BuildFinishedTowers(8, Mid, false, 0);
		for (const FName W : { FName("DiscoBall"), FName("LoudSpeakers"), FName("BeachBall"), FName("BlackHoleDrain") })
			Load.Give(W, 6);
		Load.Give("PersonalWave", 5);
		Load.Give("SharkPack", 5);
		for (const FName E : { FName("MoreAtOnce"), FName("BiggerArea"), FName("FasterFiring"), FName("LongerLasting"), FName("Bounce"), FName("ChainReaction") })
			Load.Give(E, 3);
	}
	else if (Scene.Like == "endgame" || Scene.Like == "packed")
	{
		BuildFinishedTowers(Scene.Towers, Tank, false, Scene.Like == "packed" ? 0 : 5);
		for (const FName W : { FName("Tsunami"), FName("Pinball"), FName("StormGrid"), FName("GhostArmy"), FName("MeteorShower"), FName("Sharknado") })
			Load.Give(W, 1);
		for (const FName E : { FName("MoreAtOnce"), FName("BiggerArea"), FName("FasterFiring"), FName("LongerLasting"), FName("Bounce"), FName("ChainReaction") })
			if (E != "ChainReaction" || Scene.Like != "packed" || Scene.Name == "packed_200_chain") Load.Give(E, 3);
	}
	else
	{
		if (Scene.Name == "merged_14") BuildMerged14AndTowers(Scene.Towers, Tank);
		else BuildFinishedTowers(Scene.Towers, Tank, false, 0);
		Load.Give("PersonalWave", 5);
		Load.Give("SharkPack", 5);
		Load.Give("BeachBall", 5);
		Load.Give("CoconutMortar", 5);
		Load.Give("Tsunami", 1);
		Load.Give("Pinball", 1);
		Load.Give("MoreAtOnce", 2);
		Load.Give("BiggerArea", 2);
		Load.Give("FasterFiring", 2);
	}
	Round->Arms()->Refresh();

	// ---- fixed car place and fixed camera
	FVector Eye = FVector::ZeroVector, Focus = FVector::ZeroVector;
	if (FSpeedCount::IsItem(Scene.Name)) FSpeedCount::Place(Scene, *Round, *Car, Eye, Focus);
	else if (Scene.Like == "towers_35")
	{
		const FVector2f Park = Tank + FVector2f(0.f, 1800.f);
		Car->PlaceAt(FVector(Park.X, Park.Y, Round->Arms()->Floor(Park, 3000.f) + 60.f), FVector(0, -1, 0), 0.f);
		FVector MinP(1e9, 1e9, 1e9), MaxP(-1e9, -1e9, -1e9);
		for (const ATowerActor* T : Round->AllTowers())
		{
			const FVector Pos = T->GetActorLocation();
			MinP.X = FMath::Min(MinP.X, Pos.X); MinP.Y = FMath::Min(MinP.Y, Pos.Y); MinP.Z = FMath::Min(MinP.Z, Pos.Z);
			MaxP.X = FMath::Max(MaxP.X, Pos.X); MaxP.Y = FMath::Max(MaxP.Y, Pos.Y); MaxP.Z = FMath::Max(MaxP.Z, Pos.Z);
		}
		if (Round->AllTowers().IsEmpty()) { MinP = FVector(Tank.X - 15000.f, Tank.Y - 15000.f, TankZ); MaxP = FVector(Tank.X + 15000.f, Tank.Y + 15000.f, TankZ); }
		const FVector Mid = (MinP + MaxP) * 0.5;
		const float SpanX = float(MaxP.X - MinP.X), SpanY = float(MaxP.Y - MinP.Y);
		const float Need = FMath::Max(FMath::Max(SpanX * 0.65f, SpanY * 0.95f), 14000.f);
		Focus = FVector(Mid.X, Mid.Y, Mid.Z);
		Eye = FVector(Mid.X, Mid.Y + Need * 0.85f, Mid.Z + Need * 0.72f);
	}
	else if (Scene.Like == "merged_crowd" || Scene.Like == "light_shows")
	{
		const float Along = Road0.Length() * 0.42f;
		const FVector2f Pos2 = Road0.At(Along), Fwd2 = Road0.Forward(Along);
		const float GroundZ = Round->Arms()->Floor(Pos2, 3000.f);
		Car->PlaceAt(FVector(Pos2.X, Pos2.Y, GroundZ + 60.f), FVector(Fwd2.X, Fwd2.Y, 0), Session.WeaponShadowShotsDir.IsEmpty() ? 8.f : 0.f);
		Focus = FVector(Pos2.X, Pos2.Y, GroundZ + 250.f);
		Eye = FVector(Pos2.X - 2200.f, Pos2.Y - 3200.f, GroundZ + 2400.f);
	}
	else if (Scene.Like == "quiet")
	{
		if (Scene.Name == "finds_vista")
		{
			const FVector2f Park = Tank + FVector2f(4500.f, 2500.f);
			const float ParkZ = Round->Arms()->Floor(Park, 3000.f);
			Car->PlaceAt(FVector(Park.X, Park.Y, ParkZ + 60.f), FVector(0.12f, -0.99f, 0.f).GetSafeNormal(), 0.f);
			Focus = FVector(6500.f, -15500.f, 1300.f);
			Eye = FVector(Park.X - 150.f, Park.Y + 1100.f, ParkZ + 520.f);
		}
		else
		{
			const FVector2f Park = Tank + FVector2f(200.f, -1800.f);
			Car->PlaceAt(FVector(Park.X, Park.Y, Round->Arms()->Floor(Park, 3000.f) + 60.f), FVector(0.2f, 1.f, 0.f).GetSafeNormal(), 0.f);
			Focus = FVector(Tank.X + 600.f, Tank.Y + 1800.f, TankZ + 400.f);
			Eye = FVector(Tank.X - 1200.f, Tank.Y - 7200.f, TankZ + 4200.f);
		}
	}
	else
	{
		const float Along = Road0.Length() * 0.78f;
		const FVector2f Pos2 = Road0.At(Along), Fwd2 = Road0.Forward(Along);
		Car->PlaceAt(FVector(Pos2.X, Pos2.Y, Round->Arms()->Floor(Pos2, 3000.f) + 60.f), FVector(Fwd2.X, Fwd2.Y, 0), 6.f);
		if (Scene.Map == "Dam")
		{
			Focus = FVector(Tank.X, Tank.Y - 4500.f, TankZ + 300.f);
			Eye = FVector(Tank.X, Tank.Y + 7200.f, TankZ + 4800.f);
		}
		else if (Scene.Map == "Redwater")
		{
			Focus = FVector(Tank.X, Tank.Y + 2000.f, TankZ + 400.f);
			Eye = FVector(Tank.X, Tank.Y - 7200.f, TankZ + 4400.f);
		}
		else if (Scene.Map == "Coast")
		{
			Focus = FVector(Tank.X + 600.f, Tank.Y + 1800.f, TankZ + 400.f);
			Eye = FVector(Tank.X - 1200.f, Tank.Y - 7200.f, TankZ + 4200.f);
		}
		else
		{
			const FVector2f LookDir = (Road0.At(Road0.Length() * 0.55f) - Tank).GetSafeNormal();
			const FVector2f Dir2 = LookDir.IsNearlyZero() ? FVector2f(0.f, 1.f) : LookDir;
			Focus = FVector(Tank.X + Dir2.X * 2600.f, Tank.Y + Dir2.Y * 2600.f, TankZ + 400.f);
			Eye = FVector(Tank.X - Dir2.X * 7200.f, Tank.Y - Dir2.Y * 7200.f, TankZ + 4600.f);
		}
	}

	if (ARoundController* PC = Player())
	{
		const bool bFreeVideoCam = !Session.SpeedVideoPath.IsEmpty() && !Session.bSpeedVideoLockedCam && Scene.Like != "towers_35";
		if (!Session.WeaponShadowShotsDir.IsEmpty() || bFreeVideoCam) PC->Watch.Reset();
		else if ((bLockCamera || !Session.bFromMenu) && !FParse::Param(FCommandLine::Get(), TEXT("SpeedOwnCamera"))) PC->Watch = FTransform((Focus - Eye).Rotation(), Eye);
		else PC->Watch.Reset();
	}
	if (!Session.FastShotsDir.IsEmpty())
	{
		Session.ShotStage = 0; Session.ShotPhase = 0; Session.ShotWait = 0;
		Session.ShotClock = 0.f; Session.ShotNextFire = 0.6f;
		FFastMode::SetEnabled(false);
	}
	if (!Session.WeaponShadowShotsDir.IsEmpty())
	{
		if (!Session.bSavedCalmPretend)
		{
			Session.SavedCalmPretend = FCalmView::Pretend;
			Session.bSavedCalmPretend = true;
		}
		FCalmView::Pretend = 1.f;
		Session.ShotStage = 0; Session.ShotPhase = 0; Session.ShotWait = 0;
		Session.ShotClock = 0.f; Session.ShotNextFire = 0.6f;
		for (FSpeedSwitch& Sw : FSpeedSwitches::All())
			if (Sw.Key == "WeaponShadows") { FSpeedSwitches::Set(Sw, 0); break; }
	}

	bDustinReady = false;
	if (Scene.Like == "endgame")
	{
		if (ASurprises* Surp = ASurprises::Of(Round))
		{
			FDustin::Scatter(*Round, 120);
			Surp->Dustin.PutAhead(*Round);
			Surp->Dustin.FetchNow(*Round);
			bDustinReady = true;
		}
	}

	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	LoopDir = 1;
	SpawnCounter = 0;
	Clock = 0.f;
	bCsvStarted = false;
	bDrawsDumped = false;
	LastSay = -10.f;
	Warmup = Session.WarmupSeconds;
	Measure = Session.MeasureSeconds;
	if (Session.bExitWhenDone && FSpeedSwitches::StartCompare(Scene.Name.ToString())) Measure = FSpeedSwitches::CompareSeconds();
	CrowdMoveSum = CrowdDrawSum = 0.0;
	PackedSum = 0.0; PackedCount = 0;
	SwapSum = DrawCallsSum = TrisSum = 0.0;
	InstUploadSum = PoolsChangedSum = ProxyRebuildSum = SurfersSeenSum = 0.0;
	Costs.Reset(); Costs.Reserve(3000);
	FrameMs.Reset(); GameMs.Reset(); RenderMs.Reset(); GpuMs.Reset(); RhiMs.Reset();
	FrameMs.Reserve(3000); GameMs.Reserve(3000); RenderMs.Reserve(3000); GpuMs.Reserve(3000); RhiMs.Reserve(3000);

	TopUpCrowd(Scene);
	bSceneReady = true;
	Session.ShadowShotIdx = 0; Session.ShadowShotPhase = 0; Session.ShadowShotWait = 0; Session.ShadowShotModeIdx = 0; Session.ShadowShotClock = 0.f;
	FSpeedPieces::Begin();
	UE_LOG(LogTemp, Display, TEXT("SpeedTest: starting %s on %s (seed %d, %d towers, %d weapons)"),
		*Scene.Name.ToString(), *Scene.Map.ToString(), Scene.Seed, Round->AllTowers().Num(), Round->Arms()->Load.Weapons.Num());
}

void ASpeedTest::TopUpCrowd(const FSceneInfo& Scene)
{
	using namespace SpeedTestLocal;
	const TArray<FRoad>& Ways = Round->Map().Roads;
	if (Ways.IsEmpty()) return;
	if (FSpeedCount::IsItem(Scene.Name)) { FSpeedCount::TopUp(Scene, *Round, Dice, SpawnCounter, Clock); return; }

	const int32 Target = Scene.Surfers;
	if (Scene.Like == "packed") { PackAroundCar(Scene); return; }

	if (!Round->Crowd()->Boss())
	{
		if (Scene.Like == "merged_crowd")
		{
			Round->Crowd()->Spawn("BoardGiant", 0, Ways[0].Length() * 0.40f, -200.f, 30.f, 1.f);
			Round->Crowd()->Spawn("SurfVan", 0, Ways[0].Length() * 0.46f, 200.f, 30.f, 1.f);
		}
		else if (!Scene.Boss.IsNone())
		{
			const int32 BossRoad = (Scene.Map == "Dam") ? FMath::Min(3, Ways.Num() - 1) : 0;
			Round->Crowd()->Spawn(Scene.Boss, BossRoad, Ways[BossRoad].Length() * 0.74f, 0.f, 25.f, 1.f);
		}
	}

	const float HealthScale = (Scene.Like == "merged_crowd" || Scene.Like == "endgame") ? 14.f : Scene.Like == "towers_35" ? 10.f : 6.f;
	for (int32 i = Round->Crowd()->Alive(); i < Target; ++i)
	{
		const int32 Idx = SpawnCounter++;
		const FName Enemy = PickEnemy(Scene.Like, Idx);
		int32 Road = Idx % Ways.Num();
		float Along = 0.f;
		if (Scene.Like == "merged_crowd" && (Idx % 2 == 0))
		{
			Road = 0;
			const float Mid = Ways[0].Length() * 0.42f;
			Along = FMath::Clamp(Mid + Dice.FRandRange(-34.f, 34.f), 4.f, Ways[0].Length() - 16.f);
		}
		else if (Scene.Like == "towers_35")
		{
			Along = Ways[Road].Length() * Dice.FRandRange(0.12f, 0.92f);
		}
		else
		{
			const bool bFront = (Idx % 10) < 4;
			Along = Ways[Road].Length() * (bFront ? Dice.FRandRange(0.65f, 0.94f) : Dice.FRandRange(0.15f, 0.65f));
		}
		Round->Crowd()->Spawn(Enemy, Road, Along, Dice.FRandRange(-450.f, 450.f), HealthScale, 1.f);
	}
}

void ASpeedTest::PackAroundCar(const FSceneInfo& Scene)
{
	constexpr float Close = 1500.f; // as far as they look for the car
	ACrowd& C = *Round->Crowd();
	const TArray<FRoad>& Ways = Round->Map().Roads;
	const FVector CarAt = Car->GetActorLocation();
	const FVector2f Me(CarAt.X, CarAt.Y);
	const int32 Wanted = FCString::Atoi(*Scene.Name.ToString().RightChop(7));
	int32 Here = 0;
	for (const FSurfer& S : C.Surfers) Here += !S.bDead && FVector2f::DistSquared(S.Flat(), Me) < Close * Close;
	const auto Pack = [&](FSurfer& S)
	{
		const float A = Dice.FRandRange(0.f, 2.f * PI);
		const FVector2f At = Me + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Dice.FRandRange(500.f, Close - 100.f);
		S.Pos = S.Was = FVector(At.X, At.Y, C.Ground(At, CarAt.Z + 300.f) + S.Lift);
		S.AngryUntil = C.Clock() + 1000.;
		++Here;
	};
	// With Chain reaction they do die, by the hundred. There the beaten ones count too until they're gone, because a real wave doesn't replace them.
	for (int32 i = Scene.Name == "packed_200_chain" ? C.Surfers.Num() : C.Alive(); i < Scene.Surfers; ++i)
	{
		const int32 Idx = SpawnCounter++, Road = Idx % Ways.Num();
		const bool bPack = Here < Wanted;
		FSurfer& S = C.Spawn(SpeedTestLocal::PickEnemy("coast_wave", Idx), Road, Ways[Road].Length() * Dice.FRandRange(0.1f, 0.6f), Dice.FRandRange(-450.f, 450.f), 5000.f, 1.f); // nobody dies, or the refilling would cover the map with thousands of beaten ones
		if (bPack) Pack(S);
	}
	// The car drives, so whoever falls behind is put in front of it again.
	for (FSurfer& S : C.Surfers)
	{
		if (Here >= Wanted) break;
		if (!S.bDead && !S.Info->bBoss && FVector2f::DistSquared(S.Flat(), Me) >= Close * Close) Pack(S);
	}
	PackedSum += Here; ++PackedCount;
}

void ASpeedTest::DriveLoop(const FSceneInfo& Scene, float Dt)
{
	if (Scene.Like == "towers_35" || Scene.Like == "quiet")
	{
		Car->AutoInput = FBuggyInput();
		return;
	}
	const FRoad& Rd = Round->Map().Roads[0];
	const FVector CarLoc = Car->GetActorLocation();
	const FVector2f Me(CarLoc.X, CarLoc.Y);
	const float Mid = Rd.Length() * ((Scene.Like == "merged_crowd" || Scene.Like == "light_shows") ? 0.42f : 0.77f);
	const float HalfSpan = (Scene.Like == "merged_crowd" || Scene.Like == "light_shows") ? 22.f : 18.f;
	const float Here = Rd.Closest(Me);
	if (Here < Mid - HalfSpan) LoopDir = 1;
	else if (Here > Mid + HalfSpan) LoopDir = -1;
	const FVector2f To = Rd.At(FMath::Clamp(Here + LoopDir * 14.f, 2.f, Rd.Length() - 4.f), 200.f * FMath::Sin(Clock * 0.9f));
	const FVector2f Delta = To - Me;
	const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Delta.Y, Delta.X)));
	const float Speed = Car->GetState().Velocity.Size2D() / 100.f;
	FBuggyInput In;
	In.Steer = FMath::Clamp(Turn / 20.f, -1.f, 1.f);
	In.Throttle = Speed > 13.f ? 0.1f : FMath::Abs(Turn) > 75.f && Speed > 8.f ? 0.15f : 0.85f;
	In.bDrift = Car->GetState().GroundedWheels > 2 && FMath::Abs(Turn) > 55.f && Speed > 9.f;
	Car->AutoInput = In;
}

// ---------------------------------------------------------------- reporting

void ASpeedTest::DumpSceneDraws(const FSceneInfo& InScene)
{
	using namespace SpeedTestLocal;
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return;
	if (GEngine)
	{
		const FString DumpTag = FString::Printf(TEXT("%s_%s"), *Session.Tag, *InScene.Name.ToString());
		GEngine->Exec(WorldPtr, *FString::Printf(TEXT("r.MeshDrawCommands.DumpStats %s"), *DumpTag));
		UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: requested r.MeshDrawCommands.DumpStats %s"), *InScene.Name.ToString(), *DumpTag);
	}

	struct FDrawCatStat
	{
		int32 Comps = 0, Visible = 0, Hidden = 0, Ismcs = 0, Hisms = 0;
		int32 EmptyIsmcs = 0, EmptyOrHiddenIsmcs = 0, SingleInstIsmcs = 0, Instances = 0, HiddenZInst = 0;
		int32 VisSections = 0, ShadowSections = 0, WpoSections = 0, PrevTfComps = 0;
		int32 MovableVis = 0, StaticVis = 0, VsmStaticCacheVis = 0;
	};
	struct FMeshBucket
	{
		FString Category;
		int32 Comps = 0, VisibleComps = 0, EmptyIsmcs = 0, SingleInstIsmcs = 0;
		int32 Instances = 0, Materials = 0, VisSections = 0, ShadowSections = 0;
		bool bIsIsm = false, bIsHism = false, bMovable = false, bHasPrev = false;
	};

	TMap<FString, FDrawCatStat> CatStats;
	TMap<FString, FMeshBucket> MeshBuckets;
	TMap<FString, int32> NonSmClasses;

	auto ClassifyDraw = [](const UStaticMeshComponent& InComp, const FString& InPath, const FString& InName) -> FString
	{
		const AActor* OwnerActor = InComp.GetOwner();
		if (InName.StartsWith(TEXT("TowerBase_"))) return TEXT("TowerBases");
		if (InComp.IsA<UPuffField>()) return TEXT("Puffs");
		if (OwnerActor)
		{
			if (OwnerActor->IsA<ABuggyPawn>()) return TEXT("Buggy");
			if (OwnerActor->IsA<ATankActor>()) return TEXT("Tank");
			if (OwnerActor->IsA<AFxStrips>()) return TEXT("Strips");
			if (OwnerActor->IsA<AFxField>()) return TEXT("FxField");
			if (OwnerActor->IsA<ATowerActor>()) return TEXT("Towers");
			if (OwnerActor->IsA<ASea>()) return TEXT("Water");
			if (OwnerActor->IsA<ABirds>() || OwnerActor->IsA<AWildlife>()) return TEXT("Animals");
			if (OwnerActor->IsA<ALeaves>()) return TEXT("Plants");
		}
		if (InPath.StartsWith(TEXT("/Game/Art/Effects/"))) return TEXT("Strips");
		if (InPath.StartsWith(TEXT("/Game/Art/Crowd/"))) return TEXT("Surfers");
		if (InPath.StartsWith(TEXT("/Game/Art/Merged/"))) return TEXT("MergedTowers");
		if (InPath.StartsWith(TEXT("/Game/Art/TowerSkins/"))) return TEXT("TowerSkins");
		if (InPath.StartsWith(TEXT("/Game/Art/Towers/"))) return TEXT("Towers");
		if (InName.StartsWith(TEXT("Find_"))) return TEXT("MapFinds");
		if (InPath.StartsWith(TEXT("/Game/Art/Props/")) || InPath.StartsWith(TEXT("/Game/Art/Items/"))) return TEXT("Weapons");
		if (InPath.StartsWith(TEXT("/Game/Art/Pieces/"))) return TEXT("MapTrick");
		if (InName.Contains(TEXT("SkySphere")) || InPath.Contains(TEXT("SM_SkySphere"))) return TEXT("Sky");

		const UMaterialInterface* MatIface = InComp.GetMaterial(0);
		const UMaterial* BaseMat = MatIface ? MatIface->GetMaterial() : nullptr;
		if (BaseMat)
		{
			const FString MatStr = BaseMat->GetName();
			if (MatStr.Contains(TEXT("M_Sky"))) return TEXT("Sky");
			if (BaseMat->GetShadingModels().HasShadingModel(MSM_SingleLayerWater) || MatStr.Contains(TEXT("M_Sea")) || MatStr.Contains(TEXT("Falls")) || MatStr.Contains(TEXT("Pool"))) return TEXT("Water");
			if (MatStr.StartsWith(TEXT("M_Plant"))) return TEXT("Plants");
		}
		if (InComp.ComponentHasTag(TEXT("Fades")) || InName.Contains(TEXT("House")) || InName.Contains(TEXT("Shack")) || InName.Contains(TEXT("Cabin"))
			|| InName.Contains(TEXT("Building")) || InName.Contains(TEXT("Roof")) || InName.Contains(TEXT("Barn")) || InName.Contains(TEXT("Hangar"))
			|| InName.Contains(TEXT("Dock")) || InName.Contains(TEXT("Pier")) || InName.Contains(TEXT("Shop")) || InName.Contains(TEXT("Cafe")))
			return TEXT("Houses");
		if (InName.Contains(TEXT("Ground")) || InName.Contains(TEXT("Terrain")) || InName.Contains(TEXT("Island")) || InName.Contains(TEXT("Canyon"))
			|| InName.Contains(TEXT("Basin")) || InName.Contains(TEXT("Floor")) || InName.Contains(TEXT("Cliff")) || InName.Contains(TEXT("Road"))
			|| InName.Contains(TEXT("Sand")) || InName.Contains(TEXT("Dam_Wall")) || InName.Contains(TEXT("DamWall")))
			return TEXT("Terrain");
		if (InComp.IsSimulatingPhysics() || (OwnerActor && OwnerActor->IsA<AArtInstances>())
			|| InPath.StartsWith(TEXT("/Game/Art/Map")) || InPath.StartsWith(TEXT("/Game/Art/Maps/")))
			return TEXT("LooseProps");
		return TEXT("Other");
	};

	for (TObjectIterator<UPrimitiveComponent> PrimIt; PrimIt; ++PrimIt)
	{
		const UPrimitiveComponent* PrimComp = *PrimIt;
		if (PrimComp->GetWorld() != WorldPtr || !PrimComp->IsRegistered()) continue;
		const UStaticMeshComponent* SmComp = Cast<UStaticMeshComponent>(PrimComp);
		if (!SmComp)
		{
			if (PrimComp->IsVisible() && !PrimComp->bHiddenInGame)
			{
				NonSmClasses.FindOrAdd(PrimComp->GetClass()->GetName()) += 1;
			}
			continue;
		}
		const UStaticMesh* MeshObj = SmComp->GetStaticMesh();
		if (!MeshObj) continue;

		const FString MeshPath = MeshObj->GetPathName();
		const FString MeshName = MeshObj->GetName();
		const FString CatKey = ClassifyDraw(*SmComp, MeshPath, MeshName);
		FDrawCatStat& Stat = CatStats.FindOrAdd(CatKey);
		++Stat.Comps;

		const bool bVis = SmComp->IsVisible() && !SmComp->bHiddenInGame;
		if (bVis) ++Stat.Visible;
		else ++Stat.Hidden;

		const UInstancedStaticMeshComponent* IsmComp = Cast<UInstancedStaticMeshComponent>(SmComp);
		const bool bIsHism = SmComp->IsA<UHierarchicalInstancedStaticMeshComponent>();
		int32 InstCount = 1;
		int32 HiddenZCount = 0;
		bool bEmptyIsm = false;
		bool bSingleIsm = false;
		bool bHasPrev = false;
		if (IsmComp)
		{
			++Stat.Ismcs;
			if (bIsHism) ++Stat.Hisms;
			InstCount = IsmComp->GetInstanceCount();
			if (InstCount == 0) { ++Stat.EmptyIsmcs; bEmptyIsm = true; }
			else if (InstCount == 1) { ++Stat.SingleInstIsmcs; bSingleIsm = true; }
			Stat.Instances += InstCount;
			for (int32 InstIdx = 0; InstIdx < InstCount; ++InstIdx)
			{
				FTransform InstTf;
				if (IsmComp->GetInstanceTransform(InstIdx, InstTf, true) && InstTf.GetLocation().Z < -50000.0) ++HiddenZCount;
			}
			Stat.HiddenZInst += HiddenZCount;
			if (bEmptyIsm || !bVis || HiddenZCount >= InstCount) ++Stat.EmptyOrHiddenIsmcs;
			bHasPrev = IsmComp->PerInstancePrevTransform.Num() > 0;
			if (bVis && bHasPrev) ++Stat.PrevTfComps;
		}
		else
		{
			Stat.Instances += 1;
		}

		const int32 MatCount = FMath::Max(SmComp->GetNumMaterials(), 1);
		if (bVis)
		{
			Stat.VisSections += MatCount;
			if (SmComp->CastShadow) Stat.ShadowSections += MatCount;
			if (SmComp->bEvaluateWorldPositionOffset) Stat.WpoSections += MatCount;
			if (SmComp->Mobility == EComponentMobility::Movable) ++Stat.MovableVis;
			else if (SmComp->Mobility == EComponentMobility::Static) ++Stat.StaticVis;
			if (SmComp->ShadowCacheInvalidationBehavior == EShadowCacheInvalidationBehavior::Static) ++Stat.VsmStaticCacheVis;
		}

		FMeshBucket& Bucket = MeshBuckets.FindOrAdd(MeshName);
		Bucket.Category = CatKey;
		++Bucket.Comps;
		if (bVis)
		{
			++Bucket.VisibleComps;
			Bucket.VisSections += MatCount;
			if (SmComp->CastShadow) Bucket.ShadowSections += MatCount;
		}
		if (bEmptyIsm) ++Bucket.EmptyIsmcs;
		if (bSingleIsm) ++Bucket.SingleInstIsmcs;
		Bucket.Instances += InstCount;
		Bucket.Materials = FMath::Max(Bucket.Materials, MatCount);
		Bucket.bIsIsm |= (IsmComp != nullptr);
		Bucket.bIsHism |= bIsHism;
		Bucket.bMovable |= (SmComp->Mobility == EComponentMobility::Movable);
		Bucket.bHasPrev |= bHasPrev;
	}

	TSharedRef<FJsonObject> OutRoot = MakeShared<FJsonObject>();
	OutRoot->SetStringField(TEXT("scene"), InScene.Name.ToString());
	OutRoot->SetStringField(TEXT("map"), InScene.Map.ToString());

	TArray<TPair<FString, FDrawCatStat>> SortedCats;
	for (const TPair<FString, FDrawCatStat>& Pair : CatStats) SortedCats.Add(Pair);
	SortedCats.Sort([](const TPair<FString, FDrawCatStat>& A, const TPair<FString, FDrawCatStat>& B) { return A.Value.VisSections > B.Value.VisSections; });

	TArray<TSharedPtr<FJsonValue>> OutCats;
	int32 TotalVisComps = 0, TotalVisSections = 0, TotalEmptyIsmcs = 0, TotalEmptyOrHiddenIsmcs = 0, TotalIsmcs = 0, TotalSingleIsmcs = 0, TotalHisms = 0;
	for (const TPair<FString, FDrawCatStat>& Pair : SortedCats)
	{
		const FDrawCatStat& S = Pair.Value;
		TotalVisComps += S.Visible;
		TotalVisSections += S.VisSections;
		TotalIsmcs += S.Ismcs;
		TotalEmptyIsmcs += S.EmptyIsmcs;
		TotalEmptyOrHiddenIsmcs += S.EmptyOrHiddenIsmcs;
		TotalSingleIsmcs += S.SingleInstIsmcs;
		TotalHisms += S.Hisms;
		TSharedPtr<FJsonObject> RowObj = MakeShared<FJsonObject>();
		RowObj->SetStringField(TEXT("category"), Pair.Key);
		RowObj->SetNumberField(TEXT("comps"), S.Comps);
		RowObj->SetNumberField(TEXT("visible"), S.Visible);
		RowObj->SetNumberField(TEXT("hidden"), S.Hidden);
		RowObj->SetNumberField(TEXT("ismcs"), S.Ismcs);
		RowObj->SetNumberField(TEXT("hisms"), S.Hisms);
		RowObj->SetNumberField(TEXT("empty_ismcs"), S.EmptyIsmcs);
		RowObj->SetNumberField(TEXT("empty_or_hidden_ismcs"), S.EmptyOrHiddenIsmcs);
		RowObj->SetNumberField(TEXT("single_inst_ismcs"), S.SingleInstIsmcs);
		RowObj->SetNumberField(TEXT("instances"), S.Instances);
		RowObj->SetNumberField(TEXT("hidden_z_instances"), S.HiddenZInst);
		RowObj->SetNumberField(TEXT("vis_sections"), S.VisSections);
		RowObj->SetNumberField(TEXT("shadow_sections"), S.ShadowSections);
		RowObj->SetNumberField(TEXT("wpo_sections"), S.WpoSections);
		RowObj->SetNumberField(TEXT("prev_tf_comps"), S.PrevTfComps);
		RowObj->SetNumberField(TEXT("movable_vis"), S.MovableVis);
		RowObj->SetNumberField(TEXT("static_vis"), S.StaticVis);
		RowObj->SetNumberField(TEXT("vsm_static_cache_vis"), S.VsmStaticCacheVis);
		OutCats.Add(MakeShared<FJsonValueObject>(RowObj));
		UE_LOG(LogTemp, Display, TEXT("DrawAudit %s | %-12s vis=%4d sec=%4d shad=%4d ism=%4d (empty=%3d single=%3d hism=%2d) inst=%5d (hidZ=%4d) mov=%4d stat=%3d vsmStat=%3d prev=%3d"),
			*InScene.Name.ToString(), *Pair.Key, S.Visible, S.VisSections, S.ShadowSections, S.Ismcs, S.EmptyIsmcs, S.SingleInstIsmcs, S.Hisms, S.Instances, S.HiddenZInst, S.MovableVis, S.StaticVis, S.VsmStaticCacheVis, S.PrevTfComps);
	}
	OutRoot->SetNumberField(TEXT("total_visible_comps"), TotalVisComps);
	OutRoot->SetNumberField(TEXT("total_visible_sections"), TotalVisSections);
	OutRoot->SetNumberField(TEXT("total_ismcs"), TotalIsmcs);
	OutRoot->SetNumberField(TEXT("total_empty_ismcs"), TotalEmptyIsmcs);
	OutRoot->SetNumberField(TEXT("total_empty_or_hidden_ismcs"), TotalEmptyOrHiddenIsmcs);
	OutRoot->SetNumberField(TEXT("pools_changed_last"), FSpeedLab::LastPoolsChanged);
	OutRoot->SetNumberField(TEXT("total_single_inst_ismcs"), TotalSingleIsmcs);
	OutRoot->SetNumberField(TEXT("total_hisms"), TotalHisms);
	OutRoot->SetArrayField(TEXT("categories"), OutCats);

	TArray<TPair<FString, FMeshBucket>> SortedMeshes;
	for (const TPair<FString, FMeshBucket>& Pair : MeshBuckets) SortedMeshes.Add(Pair);
	SortedMeshes.Sort([](const TPair<FString, FMeshBucket>& A, const TPair<FString, FMeshBucket>& B)
	{
		return A.Value.VisSections != B.Value.VisSections ? A.Value.VisSections > B.Value.VisSections : A.Value.Comps > B.Value.Comps;
	});
	TArray<TSharedPtr<FJsonValue>> OutTop;
	const int32 TopLimit = FMath::Min(SortedMeshes.Num(), 50);
	for (int32 TopIdx = 0; TopIdx < TopLimit; ++TopIdx)
	{
		const FMeshBucket& B = SortedMeshes[TopIdx].Value;
		TSharedPtr<FJsonObject> MeshObjJson = MakeShared<FJsonObject>();
		MeshObjJson->SetStringField(TEXT("mesh"), SortedMeshes[TopIdx].Key);
		MeshObjJson->SetStringField(TEXT("category"), B.Category);
		MeshObjJson->SetNumberField(TEXT("comps"), B.Comps);
		MeshObjJson->SetNumberField(TEXT("visible_comps"), B.VisibleComps);
		MeshObjJson->SetNumberField(TEXT("empty_ismcs"), B.EmptyIsmcs);
		MeshObjJson->SetNumberField(TEXT("single_inst_ismcs"), B.SingleInstIsmcs);
		MeshObjJson->SetNumberField(TEXT("instances"), B.Instances);
		MeshObjJson->SetNumberField(TEXT("materials"), B.Materials);
		MeshObjJson->SetNumberField(TEXT("vis_sections"), B.VisSections);
		MeshObjJson->SetNumberField(TEXT("shadow_sections"), B.ShadowSections);
		MeshObjJson->SetBoolField(TEXT("is_ism"), B.bIsIsm);
		MeshObjJson->SetBoolField(TEXT("is_hism"), B.bIsHism);
		MeshObjJson->SetBoolField(TEXT("movable"), B.bMovable);
		MeshObjJson->SetBoolField(TEXT("has_prev"), B.bHasPrev);
		OutTop.Add(MakeShared<FJsonValueObject>(MeshObjJson));
	}
	OutRoot->SetArrayField(TEXT("top_meshes"), OutTop);

	TSharedPtr<FJsonObject> NonSmObj = MakeShared<FJsonObject>();
	for (const TPair<FString, int32>& Pair : NonSmClasses) NonSmObj->SetNumberField(Pair.Key, Pair.Value);
	OutRoot->SetObjectField(TEXT("other_visible_primitives"), NonSmObj);

	FString JsonOut;
	FJsonSerializer::Serialize(OutRoot, TJsonWriterFactory<>::Create(&JsonOut));
	const FString FileName = FString::Printf(TEXT("%s-%s-draws.json"), *Session.Tag, *InScene.Name.ToString());
	const FString PrimaryFile = FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FileName;
	FFileHelper::SaveStringToFile(JsonOut, *PrimaryFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	if (Session.bExitWhenDone && FPaths::ShouldSaveToUserDir())
	{
		const FString LocalFile = FPaths::ProjectDir() / TEXT("Saved/SpeedTests") / FileName;
		if (FPaths::ConvertRelativePathToFull(LocalFile) != FPaths::ConvertRelativePathToFull(PrimaryFile))
			FFileHelper::SaveStringToFile(JsonOut, *LocalFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: wrote draw audit (%d vis comps, %d vis sections) to %s"),
		*InScene.Name.ToString(), TotalVisComps, TotalVisSections, *PrimaryFile);
}

void ASpeedTest::RecordScene(const FSceneInfo& Scene)
{
	using namespace SpeedTestLocal;
	FSpeedResult Res;
	Res.Name = Scene.Name;
	Res.DisplayName = Scene.DisplayName;
	Res.Map = Scene.Map;
	Res.Seed = Scene.Seed;
	Res.bRace = Scene.bRace;
	Res.Seconds = FMath::Max(Clock - Warmup, 0.f);
	Res.Frames = FrameMs.Num();
	// Once per scene and outside the timed loop. A later map may choose another shadow profile.
	FSharedSettings::Picture(Res.Picture, Res.Requested);
	Res.bLookOne = FSunShadows::bLookOne;
	Res.bFastMode = FFastMode::IsEnabled();
	if (Round && Round->Crowd() && Round->Arms())
	{
		Res.Alive = Round->Crowd()->Alive();
		Res.Towers = Round->AllTowers().Num();
		for (const ATowerActor* T : Round->AllTowers()) if (T && MergedTowers::IsMerged(*T)) ++Res.MergedCount;
		Res.Weapons = Round->Arms()->Load.Weapons.Num();
	}
	if (const int32 Count = FMath::Min(Costs.Num(), GameMs.Num()); Count > 0)
	{
		TArray<int32> Slow;
		for (int32 i = 0; i < Count; ++i)
		{
			Slow.Add(i);
			for (int32 k = 0; k < FFrameCost::Num; ++k) Res.Cost[k] += Costs[i].Ms[k] / Count;
		}
		Slow.Sort([this](int32 A, int32 B) { return FrameMs[A] > FrameMs[B]; });
		Slow.SetNum(FMath::Min(Count, FMath::Max(Count / 100, 1)));
		for (const int32 i : Slow)
		{
			Res.SlowGameMs += GameMs[i] / Slow.Num();
			for (int32 k = 0; k < FFrameCost::Num; ++k) Res.SlowCost[k] += Costs[i].Ms[k] / Slow.Num();
		}
		for (int32 k = 0; k < FFrameCost::Num; ++k) { Res.CostMs += Res.Cost[k]; Res.SlowCostMs += Res.SlowCost[k]; }
	}
	Res.Frame = ComputeMetric(FrameMs);
	Res.Game = ComputeMetric(GameMs);
	Res.Draw = ComputeMetric(RenderMs);
	Res.Gpu = ComputeMetric(GpuMs);
	Res.Rhi = ComputeMetric(RhiMs);
	const double Inv = 1.0 / FMath::Max(Res.Frames, 1);
	Res.SwapAvgMs = float(SwapSum * Inv);
	Res.CrowdMoveMs = float(CrowdMoveSum * Inv);
	if (PackedCount > 0) UE_LOG(LogTemp, Display, TEXT("SpeedTest: %.0f surfers within 15 m of the car on average"), PackedSum / PackedCount);
	Res.CrowdDrawMs = float(CrowdDrawSum * Inv);
	Res.DrawCallsAvg = float(DrawCallsSum * Inv);
	Res.TrisAvg = float(TrisSum * Inv);
	Res.InstancesUploadedAvg = float(InstUploadSum * Inv);
	Res.PoolsChangedAvg = float(PoolsChangedSum * Inv);
	Res.ProxiesRebuiltAvg = float(ProxyRebuildSum * Inv);
	Res.SurfersSeenAvg = float(SurfersSeenSum * Inv);

	Session.Results.Add(Res);
	if (FSpeedPieces::Wanted()) FSpeedPieces::End(Session.Tag, Scene.Name.ToString());
	if (FThreadWork::Wanted()) FThreadWork::End(Session.Tag, Scene.Name.ToString());
	if (FSpeedCount::Wanted()) FSpeedCount::End(GetWorld(), Session.Tag, Scene);
	Session.ByScene.Add(Scene.Name, Res);
	Session.Banner = Res.BannerText();
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %d frames in %.1f s | avg %.1f fps (%.1f ms) | 1%% %.1f fps (%.1f ms) | worst %.1f ms | game %.1f/%.1f/%.1f | draw %.1f/%.1f/%.1f | gpu %.1f/%.1f/%.1f | rhi %.1f | dc %.0f tris %.0f | inst %.0f pools_chg %.1f proxies %.1f"),
		*Res.Name.ToString(), Res.Frames, Res.Seconds, Res.AvgFps(), Res.Frame.AvgMs, Res.Low1Fps(), Res.Frame.Low1Ms, Res.Frame.WorstMs,
		Res.Game.AvgMs, Res.Game.Low1Ms, Res.Game.WorstMs, Res.Draw.AvgMs, Res.Draw.Low1Ms, Res.Draw.WorstMs,
		Res.Gpu.AvgMs, Res.Gpu.Low1Ms, Res.Gpu.WorstMs, Res.Rhi.AvgMs, Res.DrawCallsAvg, Res.TrisAvg, Res.InstancesUploadedAvg, Res.PoolsChangedAvg, Res.ProxiesRebuiltAvg);
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %d surfers (%.0f seen), %d towers (%d merged) | %s"),
		*Res.Name.ToString(), Res.Alive, Res.SurfersSeenAvg, Res.Towers, Res.MergedCount, *Res.CostText(false));
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %s"), *Res.Name.ToString(), *Res.CostText(true));

	{
		int32 PropInst = 0, PropShad = 0, FxInst = 0, FxShad = 0, StripInst = 0, PuffInst = 0, CrowdInst = 0, CrowdShad = 0, HiddenInst = 0;
		for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
		{
			const UInstancedStaticMeshComponent* Comp = *It;
			if (Comp->GetWorld() != GetWorld() || !Comp->IsRegistered() || !Comp->GetStaticMesh()) continue;
			const int32 NumInst = Comp->GetInstanceCount();
			if (NumInst <= 0) continue;
			const bool bSh = Comp->CastShadow != 0;
			const FString MeshPath = Comp->GetStaticMesh()->GetPathName();
			for (int32 k = 0; k < NumInst; ++k)
			{
				FTransform InstTf;
				if (Comp->GetInstanceTransform(k, InstTf, true) && InstTf.GetLocation().Z < -50000.0) ++HiddenInst;
			}
			if (Comp->IsA<UPuffField>()) PuffInst += NumInst;
			else if (Comp->GetOwner() && Comp->GetOwner()->IsA<AFxStrips>()) StripInst += NumInst;
			else if (Comp->GetOwner() && Comp->GetOwner()->IsA<AFxField>()) { FxInst += NumInst; if (bSh) FxShad += NumInst; }
			else if (MeshPath.StartsWith(TEXT("/Game/Art/Props/")) || MeshPath.StartsWith(TEXT("/Game/Art/Items/"))) { PropInst += NumInst; if (bSh) PropShad += NumInst; }
			else if (MeshPath.StartsWith(TEXT("/Game/Art/Crowd/"))) { CrowdInst += NumInst; if (bSh) CrowdShad += NumInst; }
		}
		UE_LOG(LogTemp, Display, TEXT("SpeedTest %s ISM slots: props %d (shad %d) | fxfield %d (shad %d) | strips %d | puffs %d | crowd %d (shad %d) | hidden_slots %d | calm wants %.2f takes %.2f"),
			*Res.Name.ToString(), PropInst, PropShad, FxInst, FxShad, StripInst, PuffInst, CrowdInst, CrowdShad, HiddenInst, FCalmView::Wants, FCalmView::Takes);
	}
	Say(Session.Banner, 10.f);
}

void ASpeedTest::AdvanceOrFinish()
{
	using namespace SpeedTestLocal;
	if (Session.Index < Session.Plan.Num()) return;

	WriteReport();
	RestorePlayer();
	const bool bExit = Session.bExitWhenDone;
	Session.bActive = false;
	SetActorTickEnabled(false);

	if (Session.bFromMenu && Session.Results.Num() > 1)
	{
		int32 Ran = 0;
		double SumFps = 0.0;
		float Worst = 0.f;
		for (const FSpeedResult& Res : Session.Results) if (Res.Skipped.IsEmpty()) { ++Ran; SumFps += Res.AvgFps(); Worst = FMath::Max(Worst, Res.Frame.WorstMs); }
		Session.Banner = FString::Printf(TEXT("Speed test done (%d scenes): avg %.1f fps, longest frame %.1f ms - open F1 > Speed test for every scene"),
			Ran, Ran ? SumFps / Ran : 0.0, Worst);
		Say(Session.Banner, 12.f);
	}
	if (bExit)
	{
		if (Session.CsvPending.Num() > 0)
		{
			bWaitingExit = true;
			CsvWait = 0.f;
			SetActorTickEnabled(true);
			return;
		}
		FPlatformMisc::RequestExit(false);
	}
}

void ASpeedTest::WriteReport()
{
	using namespace SpeedTestLocal;
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FSpeedResult& Res : Session.Results)
	{
		TSharedPtr<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetStringField(TEXT("name"), Res.Name.ToString());
		Obj->SetStringField(TEXT("display_name"), Res.DisplayName);
		Obj->SetStringField(TEXT("map"), Res.Map.ToString());
		Obj->SetNumberField(TEXT("seed"), Res.Seed);
		Obj->SetBoolField(TEXT("race"), Res.bRace);
		if (!Res.Skipped.IsEmpty())
		{
			Obj->SetStringField(TEXT("skipped"), Res.Skipped);
			List.Add(MakeShared<FJsonValueObject>(Obj));
			continue;
		}
		Obj->SetNumberField(TEXT("seconds"), R1(Res.Seconds));
		Obj->SetNumberField(TEXT("frames"), Res.Frames);
		const TSharedRef<FJsonObject> Live = MakeShared<FJsonObject>(), Requested = MakeShared<FJsonObject>();
		for (const auto& Pair : Res.Picture) Live->SetStringField(Pair.Key, Pair.Value);
		for (const auto& Pair : Res.Requested) Requested->SetStringField(Pair.Key, Pair.Value);
		Obj->SetObjectField(TEXT("picture"), Live);
		Obj->SetObjectField(TEXT("requested"), Requested);
		Obj->SetBoolField(TEXT("look_one"), Res.bLookOne);
		Obj->SetBoolField(TEXT("fast_mode"), Res.bFastMode);
		Obj->SetNumberField(TEXT("alive"), Res.Alive);
		Obj->SetNumberField(TEXT("surfers_seen_avg"), R1(Res.SurfersSeenAvg));
		Obj->SetNumberField(TEXT("towers"), Res.Towers);
		Obj->SetNumberField(TEXT("merged_towers"), Res.MergedCount);
		Obj->SetNumberField(TEXT("weapons"), Res.Weapons);
		Obj->SetNumberField(TEXT("avg_fps"), R1(Res.AvgFps()));
		Obj->SetNumberField(TEXT("low_1_fps"), R1(Res.Low1Fps()));
		Obj->SetNumberField(TEXT("avg_ms"), R2(Res.Frame.AvgMs));
		Obj->SetNumberField(TEXT("low_1_ms"), R2(Res.Frame.Low1Ms));
		Obj->SetNumberField(TEXT("worst_ms"), R2(Res.Frame.WorstMs));
		Obj->SetNumberField(TEXT("game_avg_ms"), R2(Res.Game.AvgMs));
		Obj->SetNumberField(TEXT("game_low_1_ms"), R2(Res.Game.Low1Ms));
		Obj->SetNumberField(TEXT("game_worst_ms"), R2(Res.Game.WorstMs));
		Obj->SetNumberField(TEXT("draw_avg_ms"), R2(Res.Draw.AvgMs));
		Obj->SetNumberField(TEXT("draw_low_1_ms"), R2(Res.Draw.Low1Ms));
		Obj->SetNumberField(TEXT("draw_worst_ms"), R2(Res.Draw.WorstMs));
		Obj->SetNumberField(TEXT("gpu_avg_ms"), R2(Res.Gpu.AvgMs));
		Obj->SetNumberField(TEXT("gpu_low_1_ms"), R2(Res.Gpu.Low1Ms));
		Obj->SetNumberField(TEXT("gpu_worst_ms"), R2(Res.Gpu.WorstMs));
		Obj->SetNumberField(TEXT("rhi_avg_ms"), R2(Res.Rhi.AvgMs));
		Obj->SetNumberField(TEXT("rhi_low_1_ms"), R2(Res.Rhi.Low1Ms));
		Obj->SetNumberField(TEXT("swap_avg_ms"), R2(Res.SwapAvgMs));
		Obj->SetNumberField(TEXT("draw_calls_avg"), R1(Res.DrawCallsAvg));
		Obj->SetNumberField(TEXT("tris_avg"), FMath::RoundToDouble(Res.TrisAvg));
		Obj->SetNumberField(TEXT("instances_uploaded_avg"), R1(Res.InstancesUploadedAvg));
		Obj->SetNumberField(TEXT("pools_changed_avg"), R1(Res.PoolsChangedAvg));
		Obj->SetNumberField(TEXT("proxies_rebuilt_avg"), R2(Res.ProxiesRebuiltAvg));
		Obj->SetNumberField(TEXT("crowd_move_ms"), R2(Res.CrowdMoveMs));
		Obj->SetNumberField(TEXT("crowd_draw_ms"), R2(Res.CrowdDrawMs));

		TSharedPtr<FJsonObject> Parts = MakeShared<FJsonObject>(), Slow = MakeShared<FJsonObject>();
		for (int32 i = 0; i < FFrameCost::Num; ++i)
		{
			Parts->SetNumberField(FFrameCost::Name(i), R2(Res.Cost[i]));
			Slow->SetNumberField(FFrameCost::Name(i), R2(Res.SlowCost[i]));
		}
		Parts->SetNumberField(TEXT("unreal_and_unnamed"), R2(FMath::Max(Res.Game.AvgMs - Res.CostMs, 0.f)));
		Slow->SetNumberField(TEXT("unreal_and_unnamed"), R2(FMath::Max(Res.SlowGameMs - Res.SlowCostMs, 0.f)));
		Slow->SetNumberField(TEXT("game_thread"), R2(Res.SlowGameMs));
		Obj->SetObjectField(TEXT("game_parts_ms"), Parts);
		Obj->SetObjectField(TEXT("game_parts_slowest_1_ms"), Slow);
		List.Add(MakeShared<FJsonValueObject>(Obj));
	}

	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("tag"), Session.Tag);
#if UE_BUILD_SHIPPING
	const TCHAR* BuildCfgName = TEXT("Shipping");
#elif UE_BUILD_TEST
	const TCHAR* BuildCfgName = TEXT("Test");
#elif UE_BUILD_DEBUG
	const TCHAR* BuildCfgName = TEXT("Debug");
#else
	const TCHAR* BuildCfgName = TEXT("Development");
#endif
	Root->SetStringField(TEXT("build_config"), BuildCfgName);
	Root->SetStringField(TEXT("version"), UPlayLog::GameVersion());
	Root->SetBoolField(TEXT("friends"), UPlayLog::ForFriends());
	Root->SetBoolField(TEXT("tune_keys"), UTunePanel::KeysOn());
	Root->SetBoolField(TEXT("is_editor"), GIsEditor);
	Root->SetNumberField(TEXT("total_seconds"), R1(FPlatformTime::Seconds() - Session.StartedAt));
	Root->SetBoolField(TEXT("offscreen"), FParse::Param(FCommandLine::Get(), TEXT("RenderOffscreen")));
	Root->SetBoolField(TEXT("nosound"), FParse::Param(FCommandLine::Get(), TEXT("nosound")));
	Root->SetBoolField(TEXT("fullscreen"), FParse::Param(FCommandLine::Get(), TEXT("fullscreen")));
	int32 ViewW = 0, ViewH = 0;
	if (const UGameViewportClient* VP = GetWorld() ? GetWorld()->GetGameViewport() : nullptr)
	{
		FVector2D VSize = FVector2D::ZeroVector;
		VP->GetViewportSize(VSize);
		ViewW = FMath::RoundToInt(VSize.X);
		ViewH = FMath::RoundToInt(VSize.Y);
		Root->SetNumberField(TEXT("res_x"), ViewW);
		Root->SetNumberField(TEXT("res_y"), ViewH);
	}
	const IConsoleVariable* ResQualVar = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ResolutionQuality"));
	const IConsoleVariable* ScreenPctVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
	const IConsoleVariable* TsrHistVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.TSR.History.ScreenPercentage"));
	const float LiveResQual = ResQualVar ? ResQualVar->GetFloat() : -1.f;
	const float LiveScreenPct = ScreenPctVar ? ScreenPctVar->GetFloat() : -1.f;
	const float LiveTsrHist = TsrHistVar ? TsrHistVar->GetFloat() : -1.f;
	const float EffectivePct = LiveScreenPct > 0.f ? LiveScreenPct : (LiveResQual > 0.f ? LiveResQual : 0.f);
	Root->SetNumberField(TEXT("resolution_quality"), R1(LiveResQual));
	Root->SetNumberField(TEXT("screen_percentage"), R1(LiveScreenPct));
	Root->SetNumberField(TEXT("tsr_history_pct"), R1(LiveTsrHist));
	if (ViewW > 0 && ViewH > 0 && EffectivePct > 0.f)
	{
		Root->SetNumberField(TEXT("internal_res_x"), FMath::RoundToInt(ViewW * EffectivePct / 100.f));
		Root->SetNumberField(TEXT("internal_res_y"), FMath::RoundToInt(ViewH * EffectivePct / 100.f));
	}
	Root->SetArrayField(TEXT("scenes"), List);
	FString Json;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	const FString PrimaryPath = FPaths::ProjectSavedDir() / TEXT("SpeedTests") / Session.Tag + TEXT(".json");
	FFileHelper::SaveStringToFile(Json, *PrimaryPath);
	if (Session.bExitWhenDone && FPaths::ShouldSaveToUserDir())
	{
		const FString LocalPath = FPaths::ProjectDir() / TEXT("Saved/SpeedTests") / Session.Tag + TEXT(".json");
		if (FPaths::ConvertRelativePathToFull(LocalPath) != FPaths::ConvertRelativePathToFull(PrimaryPath))
			FFileHelper::SaveStringToFile(Json, *LocalPath);
	}
#if UE_BUILD_SHIPPING
	FString AbsLog;
	if (Session.bExitWhenDone && FParse::Value(FCommandLine::Get(), TEXT("abslog="), AbsLog) && !AbsLog.IsEmpty())
	{
		AbsLog = AbsLog.TrimQuotes();
		FString Summary = FString::Printf(
			TEXT("SpeedTestMeta: build=%s viewport=%dx%d sg.ResolutionQuality=%.1f r.ScreenPercentage=%.1f r.TSR.History.ScreenPercentage=%.1f\n"),
			BuildCfgName, ViewW, ViewH, LiveResQual, LiveScreenPct, LiveTsrHist);
		for (const FSpeedResult& Res : Session.Results)
		{
			if (!Res.Skipped.IsEmpty()) Summary += FString::Printf(TEXT("SpeedTest %s: skipped (%s)\n"), *Res.Name.ToString(), *Res.Skipped);
			else Summary += FString::Printf(TEXT("SpeedTest %s: %d frames in %.1f s | avg %.1f fps (%.1f ms) | 1%% %.1f fps (%.1f ms) | worst %.1f ms | game %.1f/%.1f/%.1f | draw %.1f/%.1f/%.1f | gpu %.1f/%.1f/%.1f ms\n"),
				*Res.Name.ToString(), Res.Frames, Res.Seconds, Res.AvgFps(), Res.Frame.AvgMs, Res.Low1Fps(), Res.Frame.Low1Ms, Res.Frame.WorstMs,
				Res.Game.AvgMs, Res.Game.Low1Ms, Res.Game.WorstMs, Res.Draw.AvgMs, Res.Draw.Low1Ms, Res.Draw.WorstMs, Res.Gpu.AvgMs, Res.Gpu.Low1Ms, Res.Gpu.WorstMs);
		}
		IFileManager::Get().MakeDirectory(*FPaths::GetPath(AbsLog), true);
		FFileHelper::SaveStringToFile(Summary, *AbsLog, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	}
#endif
	UE_LOG(LogTemp, Display, TEXT("SpeedTestMeta: build=%s viewport=%dx%d sg.ResolutionQuality=%.1f r.ScreenPercentage=%.1f r.TSR.History.ScreenPercentage=%.1f"),
		BuildCfgName, ViewW, ViewH, LiveResQual, LiveScreenPct, LiveTsrHist);
	UE_LOG(LogTemp, Display, TEXT("SpeedTest: done, %d scenes saved to Saved/SpeedTests/%s.json"), Session.Results.Num(), *Session.Tag);
}
