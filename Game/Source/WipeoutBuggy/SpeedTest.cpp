#include "SpeedTest.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "FxStrips.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "PuffField.h"
#include "RenderTimer.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SpeedSwitches.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
#include "WeaponCalm.h"

namespace
{
	double R1(double V) { return FMath::RoundToDouble(V * 10.0) / 10.0; }
	double R2(double V) { return FMath::RoundToDouble(V * 100.0) / 100.0; }

	FSpeedMetric ComputeMetric(TArray<float>& Values)
	{
		FSpeedMetric Out;
		if (Values.IsEmpty()) return Out;
		double Sum = 0.0;
		for (const float V : Values) Sum += V;
		Values.Sort();
		const int32 N = Values.Num();
		Out.AvgMs = float(Sum / N);
		Out.Low1Ms = Values[FMath::Clamp(FMath::FloorToInt(N * 0.99f), 0, N - 1)];
		Out.WorstMs = Values.Last();
		return Out;
	}

	/** Survives OpenLevel between maps during a multi-scene run. */
	struct FSpeedSession
	{
		bool bActive = false;
		bool bFromMenu = false;
		bool bExitWhenDone = false;
		bool bCsv = false;
		FString Tag = TEXT("last");
		float MeasureSeconds = 20.f;
		double StartedAt = 0.0;
		TArray<FName> Plan;
		int32 Index = 0;
		TArray<FSpeedResult> Results;
		TMap<FName, FSpeedResult> ByScene;
		FString Banner;
		TArray<TSharedFuture<FString>> CsvPending;
	};
	FSpeedSession Session;

	const ASpeedTest::FSceneInfo* FindScene(FName Name)
	{
		for (const ASpeedTest::FSceneInfo& S : ASpeedTest::Scenes()) if (S.Name == Name) return &S;
		return nullptr;
	}

	TArray<FName> ParsePlan(const FString& Names)
	{
		TArray<FName> Out;
		const bool bCrowds = Names.Equals(TEXT("crowds"), ESearchCase::IgnoreCase);
		if (bCrowds || Names.IsEmpty() || Names.Equals(TEXT("all"), ESearchCase::IgnoreCase))
		{
			for (const ASpeedTest::FSceneInfo& S : ASpeedTest::Scenes()) if (!S.bOptIn && S.bCrowds == bCrowds) Out.Add(S.Name);
			return Out;
		}
		TArray<FString> Parts;
		Names.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts)
		{
			const FName N(*P.TrimStartAndEnd());
			if (FindScene(N)) Out.Add(N);
		}
		return Out;
	}

	/** Deterministic weighted pick from a 100-slot enemy mix matching the heaviest simulated wave on each map. */
	FName PickEnemy(FName Scene, int32 Index)
	{
		const int32 Slot = Index % 100;
		if (Scene == "coast_wave")
		{
			if (Slot < 69) return "Surfer";
			if (Slot < 81) return "SmallSurfer";
			if (Slot < 88) return "KiteSurfer";
			if (Slot < 93) return "CrowdCarrier";
			if (Slot < 97) return "TowerBreaker";
			return "CarHunter";
		}
		if (Scene == "redwater_wave")
		{
			if (Slot < 71) return "Surfer";
			if (Slot < 82) return "SmallSurfer";
			if (Slot < 89) return "CarHunter";
			if (Slot < 94) return "CrowdCarrier";
			if (Slot < 97) return "TowerBreaker";
			return "KiteSurfer";
		}
		if (Scene == "dam_wave")
		{
			if (Slot < 69) return "Surfer";
			if (Slot < 85) return "SmallSurfer";
			if (Slot < 90) return "CrowdCarrier";
			if (Slot < 94) return "CarHunter";
			if (Slot < 97) return "TowerBreaker";
			return "KiteSurfer";
		}
		if (Scene == "towers_35")
		{
			if (Slot < 70) return "Surfer";
			if (Slot < 80) return "SmallSurfer";
			if (Slot < 88) return "KiteSurfer";
			if (Slot < 94) return "CrowdCarrier";
			return "TowerBreaker";
		}
		// merged_crowd: endless mix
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
	const float All = bSlowest ? SlowGameMs : Game.AvgMs, Ours = bSlowest ? SlowCostMs : CostMs;
	FString Out = FString::Printf(TEXT("%s: game thread %.2f ms, of that Unreal itself and everything unnamed %.2f"), bSlowest ? TEXT("slowest 1%") : TEXT("average"), All, FMath::Max(All - Ours, 0.f));
	for (const int32 i : Order) Out += FString::Printf(TEXT(", %s %.2f"), FFrameCost::Name(i), Ms[i]);
	return Out;
}

const TArray<ASpeedTest::FSceneInfo>& ASpeedTest::Scenes()
{
	// Coast scenes first so all three run without reloading the map, then Redwater and Dam.
	static const TArray<FSceneInfo> List = {
		{ "coast_wave",    TEXT("Coast: fullest wave (360 surfers)"),             "Coast",    101, "coast_wave",    360 },
		{ "towers_35",     TEXT("35 finished towers in one picture"),             "Coast",    404, "towers_35",     240 },
		{ "merged_crowd",  TEXT("6 merged weapons in the thickest crowd"),        "Coast",    505, "merged_crowd",  450 },
		{ "redwater_wave", TEXT("Redwater: fullest wave (400 surfers)"),          "Redwater", 202, "redwater_wave", 400 },
		{ "dam_wave",      TEXT("Giant dam: fullest wave (420 surfers)"),         "Dam",      303, "dam_wave",      420 },
		// Only the number of surfers differs, so these four say what each surfer costs.
		{ "crowd_400",     TEXT("400 surfers and 45 towers"),                     "Redwater", 202, "redwater_wave", 400,  true, 45 },
		{ "crowd_700",     TEXT("700 surfers and 45 towers"),                     "Redwater", 202, "redwater_wave", 700,  true, 45 },
		{ "crowd_1000",    TEXT("1,000 surfers and 45 towers"),                   "Redwater", 202, "redwater_wave", 1000, true, 45 },
		{ "crowd_1500",    TEXT("1,500 surfers and 45 towers"),                   "Redwater", 202, "redwater_wave", 1500, true, 45 },
		// Opt-in worst-case tower stress scene: all 14 merged towers plus 45 finished normal towers and 700 surfers.
		{ "merged_14",     TEXT("45 towers and all 14 merged towers (700 surfers)"), "Redwater", 606, "redwater_wave", 700, false, 45, true },
	};
	return List;
}

ASpeedTest::ASpeedTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ASpeedTest::Start(UWorld* World, const FString& Names)
{
	if (!World) return;
	if (!Session.bActive)
	{
		Session.Plan = ParsePlan(Names);
		if (Session.Plan.IsEmpty()) return;
		Session.bActive = true;
		Session.bFromMenu = false;
		Session.bExitWhenDone = true;
		Session.bCsv = FParse::Param(FCommandLine::Get(), TEXT("SpeedCsv"));
		if (int32 View = 0; FParse::Value(FCommandLine::Get(), TEXT("ViewMode="), View)) { FCalmView::bOn = View != 1; FCalmView::bGrows = View != 2; FDriversView::bFade = View != 3; }
		FParse::Value(FCommandLine::Get(), TEXT("ViewLate="), FCalmView::Pretend);
		Session.CsvPending.Reset();
		if (Session.bCsv)
		{
			if (IConsoleVariable* GpuCsv = IConsoleManager::Get().FindConsoleVariable(TEXT("r.GPUCsvStatsEnabled"))) GpuCsv->Set(1, ECVF_SetByCode);
		}
		Session.Tag = TEXT("last");
		FParse::Value(FCommandLine::Get(), TEXT("SpeedTag="), Session.Tag);
		Session.MeasureSeconds = 20.f;
		FParse::Value(FCommandLine::Get(), TEXT("SpeedSeconds="), Session.MeasureSeconds);
		Session.MeasureSeconds = FMath::Clamp(Session.MeasureSeconds, 3.f, 120.f);
		Session.Index = 0;
		Session.Results.Reset();
		Session.StartedAt = FPlatformTime::Seconds();
	}
	World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::Resume(UWorld* World)
{
	if (World && Session.bActive) World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::StartFromMenu(UWorld* World, const FString& Names)
{
	if (!World) return;
	Stop(World);
	const TArray<FName> Plan = ParsePlan(Names);
	if (Plan.IsEmpty()) return;

	// If the user picked one scene whose map isn't built yet, tell them right away.
	if (Plan.Num() == 1)
	{
		const FSceneInfo* Info = FindScene(Plan[0]);
		if (Info && Info->Map != ADriveMap::NameOf(World) && !ADriveMap::Exists(Info->Map))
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
	Session.Tag = TEXT("menu");
	Session.MeasureSeconds = FMath::Clamp(SceneSeconds, 5.f, 60.f);
	Session.Plan = Plan;
	Session.Index = 0;
	Session.Results.Reset();
	Session.StartedAt = FPlatformTime::Seconds();

	const FSceneInfo* First = FindScene(Session.Plan[0]);
	if (First && First->Map != ADriveMap::NameOf(World) && ADriveMap::Exists(First->Map))
	{
		ADriveMap::Travel(World, First->Map, true);
		return;
	}
	World->SpawnActor<ASpeedTest>();
}

void ASpeedTest::Stop(UWorld* World)
{
	Session.bActive = false;
	if (!World) return;
	for (TActorIterator<ASpeedTest> It(World); It; ++It)
	{
		It->RestorePlayer();
		It->Destroy();
	}
}

bool ASpeedTest::IsRunning() { return Session.bActive; }

FString ASpeedTest::StatusText()
{
	if (!Session.bActive || !Session.Plan.IsValidIndex(Session.Index)) return TEXT("idle");
	const FSceneInfo* S = FindScene(Session.Plan[Session.Index]);
	return FString::Printf(TEXT("running %d/%d: %s"), Session.Index + 1, Session.Plan.Num(), S ? S->DisplayName : TEXT("..."));
}

const FSpeedResult* ASpeedTest::LastResult(FName Scene) { return Session.ByScene.Find(Scene); }
FString ASpeedTest::LastBanner() { return Session.Banner; }

ARoundController* ASpeedTest::Player() const { return Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); }

void ASpeedTest::Say(const FString& What, float Seconds) const
{
	if (!Session.bFromMenu) return;
	if (UGameInstance* GI = GetGameInstance())
		if (UTunePanel* Panel = GI->GetSubsystem<UTunePanel>())
			Panel->Say(What, Seconds);
}

void ASpeedTest::RestorePlayer()
{
	if (ARoundController* P = Player()) P->Watch.Reset();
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
	Super::Tick(Dt);
	if (!Session.bActive)
	{
		if (bWaitingExit)
		{
			CsvWait += FApp::GetDeltaTime();
			bool bReady = true;
			for (const TSharedFuture<FString>& F : Session.CsvPending) if (F.IsValid() && !F.IsReady()) bReady = false;
			if (bReady || CsvWait >= 8.f)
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
	if (!Round) if (const ARoundController* P = Player()) Round = P->GetRound();
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Round || !Car || !Round->Crowd() || !Round->Arms()) return;

	if (!bSceneReady)
	{
		if (Rest <= 0.f) Rest = 1.2f;
		Rest -= Dt;
		if (Rest > 0.f) return;
		BeginScene();
		return;
	}

	const FSceneInfo* Scene = Session.Plan.IsValidIndex(Session.Index) ? FindScene(Session.Plan[Session.Index]) : nullptr;
	if (!Scene) { AdvanceOrFinish(); return; }

	const float RealDt = FApp::GetDeltaTime();
	Clock += RealDt;
	TopUpCrowd(*Scene);
	DriveLoop(*Scene, Dt);

	if (Clock >= Warmup)
	{
#if CSV_PROFILER
		if (Session.bCsv && !bCsvStarted)
		{
			bCsvStarted = true;
			FCsvProfiler::Get()->BeginCapture(-1, FPaths::ProjectSavedDir() / TEXT("Profiling/CSV"), FString::Printf(TEXT("%s-%s.csv"), *Session.Tag, *Scene->Name.ToString()));
		}
#endif
		FrameMs.Add(RealDt * 1000.f);
		GameMs.Add(FPlatformTime::ToMilliseconds(GGameThreadTime));
		RenderMs.Add(FPlatformTime::ToMilliseconds(GRenderThreadTime));
		GpuMs.Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
		CrowdMoveSum += Round->Crowd()->MoveMs;
		CrowdDrawSum += Round->Crowd()->DrawMs;
		FCosts& C = Costs.AddDefaulted_GetRef();
		for (int32 i = 0; i < FFrameCost::Num; ++i) C.Ms[i] = float(FFrameCost::Last[i]);
		if (FSpeedSwitches::IsComparing())
		{
			FSpeedSwitches::CompareFrame(Clock - Warmup, FrameMs.Last(), GameMs.Last(), RenderMs.Last(), GpuMs.Last());
			FSpeedSwitches::Tick(GetWorld(), RealDt);
		}
	}
	Round->Crowd()->MoveMs = Round->Crowd()->DrawMs = 0.0;

	if (Session.bFromMenu && Clock - LastSay >= 1.f)
	{
		LastSay = Clock;
		const float Left = FMath::Max(Warmup + Measure - Clock, 0.f);
		Say(FString::Printf(TEXT("Speed test (%d/%d): %s - %s (%.0f s left)"),
			Session.Index + 1, Session.Plan.Num(), Scene->DisplayName,
			Clock < Warmup ? TEXT("warming up") : TEXT("measuring"), Left), 1.5f);
	}

	if (Clock < Warmup + Measure) return;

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
	while (Session.Index < Session.Plan.Num())
	{
		const FSceneInfo* Scene = FindScene(Session.Plan[Session.Index]);
		if (!Scene) { ++Session.Index; continue; }

		const FName Here = ADriveMap::NameOf(GetWorld());
		if (Scene->Map != Here)
		{
			if (!ADriveMap::Exists(Scene->Map))
			{
				FSpeedResult Skip;
				Skip.Name = Scene->Name;
				Skip.DisplayName = Scene->DisplayName;
				Skip.Map = Scene->Map;
				Skip.Seed = Scene->Seed;
				Skip.Skipped = TEXT("map not built yet");
				Session.Results.Add(Skip);
				Session.ByScene.Add(Scene->Name, Skip);
				UE_LOG(LogTemp, Display, TEXT("SpeedTest: skipped %s (map %s not built yet)"), *Scene->Name.ToString(), *Scene->Map.ToString());
				++Session.Index;
				continue;
			}
			// Travel to the map needed by this scene; Start/Resume continues from Session.Index once loaded.
			ADriveMap::Travel(GetWorld(), Scene->Map, Session.bFromMenu);
			SetActorTickEnabled(false);
			return;
		}

		SetupScene(*Scene);
		return;
	}
	AdvanceOrFinish();
}

void ASpeedTest::BuildFinishedTowers(int32 Count, const FVector2f& NearPoint, bool bAllSites)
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

	Round->Xp = 5000000;
	for (int32 k = 0; k < Order.Num() && Round->AllTowers().Num() < Count; ++k)
	{
		const int32 Site = Order[k];
		FName Type = Five[k % 5];
		if (!Round->Fits(Site, Type)) Type = Core[k % 4];
		ATowerActor* T = Round->Build(Site, Type);
		if (!T) continue;
		// Off-path to 2 first, then main path to 6, alternating paths so every tier-6 look and effect is active.
		const int32 Main = k % 2, Off = 1 - Main;
		while (T->Tier[Off] < 2 && T->CanUpgrade(Off)) T->Upgrade(Off);
		while (T->Tier[Main] < 6 && T->CanUpgrade(Main)) T->Upgrade(Main);
	}
	// More than there are squares: wherever there is room, from the tank outwards.
	const TGuardValue<int32> Most(FBuildRules::MostTowers, FMath::Max(FBuildRules::MostTowers, Count));
	const TGuardValue<bool> Anywhere(FBuildRules::bAnywhere, true);
	for (int32 Ring = 28, k = 0; Ring <= 120 && Round->AllTowers().Num() < Count; Ring += 4) for (int32 i = 0; i < Ring && Round->AllTowers().Num() < Count; ++i)
	{
		const float A = 2.f * PI * i / Ring;
		const FName Type = Core[k % 4];
		const FBuildSpot Spot = FBuildRules::Check(*Round, NearPoint + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring * 100.f, Type);
		ATowerActor* T = Spot.bOk ? Round->BuildAt(Spot, Type) : nullptr;
		if (!T) continue;
		const int32 Main = k % 2, Off = 1 - Main;
		while (T->Tier[Off] < 2 && T->CanUpgrade(Off)) T->Upgrade(Off);
		while (T->Tier[Main] < 6 && T->CanUpgrade(Main)) T->Upgrade(Main);
		++k;
	}
	Round->LinkTowers();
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
		const int32 Main = Variant % 2, Off = 1 - Main;
		while (T->Tier[Off] < 2 && T->CanUpgrade(Off)) T->Upgrade(Off);
		while (T->Tier[Main] < 6 && T->CanUpgrade(Main)) T->Upgrade(Main);
	};

	// First place and merge all 14 merged towers so LifeguardPost and flat RampTower spots are guaranteed.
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

				// Find a verified partner spot before building HalfA so we never leave orphan towers behind.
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

	// Next place 45 finished normal towers across all archetypes around the map.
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

void ASpeedTest::SetupScene(const FSceneInfo& Scene)
{
	if (!bSavedState)
	{
		SavedLootStay = ALootField::StaySeconds;
		SavedMode = ARoundGame::Mode;
		bSavedEndless = Round->bEndlessHealth;
		bSavedState = true;
	}

	Dice.Initialize(Scene.Seed * 7919 + 17);
	ARoundGame::Mode = "Normal";
	Round->SetDifficulty("Hard");
	Round->Restart();
	Round->bEndlessHealth = true;
	// Chests dropped during a speed test must never pause the game.
	ALootField::StaySeconds = 0.1f;
	Round->Loot()->Clear();
	Round->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };

	// Skip to a late wave (the one before the last two on Dam avoids the finale cutscene while opening all four roads and dry sites).
	const int32 TargetWave = Scene.Like == "dam_wave" || Scene.Like == "redwater_wave" ? Round->WaveCount() - (Round->WaveCount() > 15 ? 2 : 1) : Round->WaveCount();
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
	if (Scene.Like == "towers_35")
	{
		BuildFinishedTowers(35, Tank, true);
		Load.Give("PersonalWave", 1);
	}
	else if (Scene.Like == "merged_crowd")
	{
		const FVector2f Mid = Road0.At(Road0.Length() * 0.42f);
		BuildFinishedTowers(8, Mid, false);
		// Six merged (super) weapons covering waves, bouncing projectiles, lightning links, ghost army, meteors and sharknadoes.
		for (const FName W : { FName("Tsunami"), FName("Pinball"), FName("StormGrid"), FName("GhostArmy"), FName("MeteorShower"), FName("Sharknado") })
			Load.Give(W, 1);
		for (const FName E : { FName("MoreAtOnce"), FName("BiggerArea"), FName("FasterFiring"), FName("LongerLasting"), FName("Bounce"), FName("ChainReaction") })
			Load.Give(E, 3);
	}
	else
	{
		if (Scene.Name == "merged_14") BuildMerged14AndTowers(Scene.Towers, Tank);
		else BuildFinishedTowers(Scene.Towers, Tank, false);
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
	if (Scene.Like == "towers_35")
	{
		const FVector2f Park = Tank + FVector2f(0.f, 1800.f);
		Car->PlaceAt(FVector(Park.X, Park.Y, Round->Arms()->Floor(Park, 3000.f) + 60.f), FVector(0, -1, 0), 0.f);
		FVector MinP(1e9, 1e9, 1e9), MaxP(-1e9, -1e9, -1e9);
		for (const ATowerActor* T : Round->AllTowers())
		{
			const FVector P = T->GetActorLocation();
			MinP.X = FMath::Min(MinP.X, P.X); MinP.Y = FMath::Min(MinP.Y, P.Y); MinP.Z = FMath::Min(MinP.Z, P.Z);
			MaxP.X = FMath::Max(MaxP.X, P.X); MaxP.Y = FMath::Max(MaxP.Y, P.Y); MaxP.Z = FMath::Max(MaxP.Z, P.Z);
		}
		if (Round->AllTowers().IsEmpty()) { MinP = FVector(Tank.X - 15000.f, Tank.Y - 15000.f, TankZ); MaxP = FVector(Tank.X + 15000.f, Tank.Y + 15000.f, TankZ); }
		const FVector Mid = (MinP + MaxP) * 0.5;
		const float SpanX = float(MaxP.X - MinP.X), SpanY = float(MaxP.Y - MinP.Y);
		const float Need = FMath::Max(FMath::Max(SpanX * 0.65f, SpanY * 0.95f), 14000.f);
		Focus = FVector(Mid.X, Mid.Y, Mid.Z);
		Eye = FVector(Mid.X, Mid.Y + Need * 0.85f, Mid.Z + Need * 0.72f);
	}
	else if (Scene.Like == "merged_crowd")
	{
		const float Along = Road0.Length() * 0.42f;
		const FVector2f P = Road0.At(Along), F = Road0.Forward(Along);
		const float GroundZ = Round->Arms()->Floor(P, 3000.f);
		Car->PlaceAt(FVector(P.X, P.Y, GroundZ + 60.f), FVector(F.X, F.Y, 0), 8.f);
		Focus = FVector(P.X, P.Y, GroundZ + 250.f);
		Eye = FVector(P.X - 2200.f, P.Y - 3200.f, GroundZ + 2400.f);
	}
	else
	{
		const float Along = Road0.Length() * 0.78f;
		const FVector2f P = Road0.At(Along), F = Road0.Forward(Along);
		Car->PlaceAt(FVector(P.X, P.Y, Round->Arms()->Floor(P, 3000.f) + 60.f), FVector(F.X, F.Y, 0), 6.f);
		if (Scene.Like == "dam_wave")
		{
			// On Dam all four roads arrive from map north (-Y in Unreal), so look north across the tank into the drained basin.
			Focus = FVector(Tank.X, Tank.Y - 4500.f, TankZ + 300.f);
			Eye = FVector(Tank.X, Tank.Y + 7200.f, TankZ + 4800.f);
		}
		else if (Scene.Like == "redwater_wave")
		{
			Focus = FVector(Tank.X, Tank.Y + 2000.f, TankZ + 400.f);
			Eye = FVector(Tank.X, Tank.Y - 7200.f, TankZ + 4400.f);
		}
		else
		{
			Focus = FVector(Tank.X + 600.f, Tank.Y + 1800.f, TankZ + 400.f);
			Eye = FVector(Tank.X - 1200.f, Tank.Y - 7200.f, TankZ + 4200.f);
		}
	}

	if (ARoundController* P = Player())
	{
		if (bLockCamera || !Session.bFromMenu) P->Watch = FTransform((Focus - Eye).Rotation(), Eye);
		else P->Watch.Reset();
	}

	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	LoopDir = 1;
	SpawnCounter = 0;
	Clock = 0.f;
	bCsvStarted = false;
	LastSay = -10.f;
	Warmup = 3.f;
	Measure = Session.MeasureSeconds;
	if (Session.bExitWhenDone && FSpeedSwitches::StartCompare(Scene.Name.ToString())) Measure = FSpeedSwitches::CompareSeconds();
	CrowdMoveSum = CrowdDrawSum = 0.0;
	Costs.Reset(); Costs.Reserve(3000);
	FrameMs.Reset(); GameMs.Reset(); RenderMs.Reset(); GpuMs.Reset();
	FrameMs.Reserve(3000); GameMs.Reserve(3000); RenderMs.Reserve(3000); GpuMs.Reserve(3000);

	TopUpCrowd(Scene);
	bSceneReady = true;
	UE_LOG(LogTemp, Display, TEXT("SpeedTest: starting %s on %s (seed %d, %d towers, %d weapons)"),
		*Scene.Name.ToString(), *Scene.Map.ToString(), Scene.Seed, Round->AllTowers().Num(), Round->Arms()->Load.Weapons.Num());
}

void ASpeedTest::TopUpCrowd(const FSceneInfo& Scene)
{
	const TArray<FRoad>& Ways = Round->Map().Roads;
	if (Ways.IsEmpty()) return;

	const int32 Target = Scene.Surfers;

	// Ensure the scene's fixed boss(es) are present with high health so they stay active for the full measurement.
	if (Scene.Like == "coast_wave" && !Round->Crowd()->Boss())
		Round->Crowd()->Spawn("BoardGiant", 0, Ways[0].Length() * 0.74f, 0.f, 20.f, 1.f);
	else if (Scene.Like == "redwater_wave" && !Round->Crowd()->Boss())
		Round->Crowd()->Spawn("SharkRider", 0, Ways[0].Length() * 0.74f, 0.f, 20.f, 1.f);
	else if (Scene.Like == "dam_wave" && !Round->Crowd()->Boss())
		Round->Crowd()->Spawn("SurferKing", FMath::Min(3, Ways.Num() - 1), Ways[FMath::Min(3, Ways.Num() - 1)].Length() * 0.74f, 0.f, 20.f, 1.f);
	else if (Scene.Like == "merged_crowd" && !Round->Crowd()->Boss())
	{
		Round->Crowd()->Spawn("BoardGiant", 0, Ways[0].Length() * 0.40f, -200.f, 30.f, 1.f);
		Round->Crowd()->Spawn("SurfVan", 0, Ways[0].Length() * 0.46f, 200.f, 30.f, 1.f);
	}

	const float HealthScale = Scene.Like == "merged_crowd" ? 12.f : Scene.Like == "towers_35" ? 10.f : 6.f;
	for (int32 i = Round->Crowd()->Alive(); i < Target; ++i)
	{
		const int32 Idx = SpawnCounter++;
		const FName Enemy = PickEnemy(Scene.Like, Idx);
		int32 Road = Idx % Ways.Num();
		float Along = 0.f;
		if (Scene.Like == "merged_crowd" && (Idx % 2 == 0))
		{
			// Half of the 450 surfers packed tightly around the car's stretch on Road 0.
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

void ASpeedTest::DriveLoop(const FSceneInfo& Scene, float Dt)
{
	if (Scene.Like == "towers_35")
	{
		Car->AutoInput = FBuggyInput();
		return;
	}
	const FRoad& R = Round->Map().Roads[0];
	const FVector C = Car->GetActorLocation();
	const FVector2f Me(C.X, C.Y);
	const float Mid = R.Length() * (Scene.Like == "merged_crowd" ? 0.42f : 0.77f);
	const float HalfSpan = Scene.Like == "merged_crowd" ? 22.f : 18.f;
	const float Here = R.Closest(Me);
	if (Here < Mid - HalfSpan) LoopDir = 1;
	else if (Here > Mid + HalfSpan) LoopDir = -1;
	const FVector2f To = R.At(FMath::Clamp(Here + LoopDir * 14.f, 2.f, R.Length() - 4.f), 200.f * FMath::Sin(Clock * 0.9f));
	const FVector2f D = To - Me;
	const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)));
	const float Speed = Car->GetState().Velocity.Size2D() / 100.f;
	FBuggyInput In;
	In.Steer = FMath::Clamp(Turn / 20.f, -1.f, 1.f);
	In.Throttle = Speed > 13.f ? 0.1f : FMath::Abs(Turn) > 75.f && Speed > 8.f ? 0.15f : 0.85f;
	In.bDrift = Car->GetState().GroundedWheels > 2 && FMath::Abs(Turn) > 55.f && Speed > 9.f;
	Car->AutoInput = In;
}

// ---------------------------------------------------------------- reporting

void ASpeedTest::RecordScene(const FSceneInfo& Scene)
{
	FSpeedResult R;
	R.Name = Scene.Name;
	R.DisplayName = Scene.DisplayName;
	R.Map = Scene.Map;
	R.Seed = Scene.Seed;
	R.Seconds = FMath::Max(Clock - Warmup, 0.f);
	R.Frames = FrameMs.Num();
	R.Alive = Round->Crowd()->Alive();
	R.Towers = Round->AllTowers().Num();
	R.Weapons = Round->Arms()->Load.Weapons.Num();
	if (const int32 Count = FMath::Min(Costs.Num(), GameMs.Num()); Count > 0)
	{
		// Before the lists get sorted: what was different in the slowest frames
		TArray<int32> Slow;
		for (int32 i = 0; i < Count; ++i)
		{
			Slow.Add(i);
			for (int32 k = 0; k < FFrameCost::Num; ++k) R.Cost[k] += Costs[i].Ms[k] / Count;
		}
		Slow.Sort([this](int32 A, int32 B) { return FrameMs[A] > FrameMs[B]; });
		Slow.SetNum(FMath::Min(Count, FMath::Max(Count / 100, 1)));
		for (const int32 i : Slow)
		{
			R.SlowGameMs += GameMs[i] / Slow.Num();
			for (int32 k = 0; k < FFrameCost::Num; ++k) R.SlowCost[k] += Costs[i].Ms[k] / Slow.Num();
		}
		for (int32 k = 0; k < FFrameCost::Num; ++k) { R.CostMs += R.Cost[k]; R.SlowCostMs += R.SlowCost[k]; }
	}
	R.Frame = ComputeMetric(FrameMs);
	R.Game = ComputeMetric(GameMs);
	R.Draw = ComputeMetric(RenderMs);
	R.Gpu = ComputeMetric(GpuMs);
	const double Inv = 1.0 / FMath::Max(R.Frames, 1);
	R.CrowdMoveMs = float(CrowdMoveSum * Inv);
	R.CrowdDrawMs = float(CrowdDrawSum * Inv);

	Session.Results.Add(R);
	Session.ByScene.Add(Scene.Name, R);
	Session.Banner = R.BannerText();
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %d frames in %.1f s | avg %.1f fps (%.1f ms) | 1%% %.1f fps (%.1f ms) | worst %.1f ms | game %.1f/%.1f/%.1f | draw %.1f/%.1f/%.1f | gpu %.1f/%.1f/%.1f ms | crowd move %.2f draw %.2f ms"),
		*R.Name.ToString(), R.Frames, R.Seconds, R.AvgFps(), R.Frame.AvgMs, R.Low1Fps(), R.Frame.Low1Ms, R.Frame.WorstMs,
		R.Game.AvgMs, R.Game.Low1Ms, R.Game.WorstMs, R.Draw.AvgMs, R.Draw.Low1Ms, R.Draw.WorstMs, R.Gpu.AvgMs, R.Gpu.Low1Ms, R.Gpu.WorstMs,
		R.CrowdMoveMs, R.CrowdDrawMs);
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %d surfers, %d towers | %s"), *R.Name.ToString(), R.Alive, R.Towers, *R.CostText(false));
	UE_LOG(LogTemp, Display, TEXT("SpeedTest %s: %s"), *R.Name.ToString(), *R.CostText(true));
	{
		int32 PropInst = 0, PropShad = 0, FxInst = 0, FxShad = 0, StripInst = 0, PuffInst = 0, CrowdInst = 0, CrowdShad = 0;
		for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
		{
			const UInstancedStaticMeshComponent* C = *It;
			if (C->GetWorld() != GetWorld() || !C->IsRegistered() || !C->GetStaticMesh()) continue;
			const int32 N = C->GetInstanceCount();
			if (N <= 0) continue;
			const bool bSh = C->CastShadow;
			const FString Path = C->GetStaticMesh()->GetPathName();
			if (C->IsA<UPuffField>()) PuffInst += N;
			else if (C->GetOwner() && C->GetOwner()->IsA<AFxStrips>()) StripInst += N;
			else if (C->GetOwner() && C->GetOwner()->IsA<AFxField>()) { FxInst += N; if (bSh) FxShad += N; }
			else if (Path.StartsWith(TEXT("/Game/Art/Props/")) || Path.StartsWith(TEXT("/Game/Art/Items/"))) { PropInst += N; if (bSh) PropShad += N; }
			else if (Path.StartsWith(TEXT("/Game/Art/Crowd/"))) { CrowdInst += N; if (bSh) CrowdShad += N; }
		}
		UE_LOG(LogTemp, Display, TEXT("SpeedTest %s ISM slots: props %d (shadow %d) | fxfield %d (shadow %d) | strips %d | puffs %d | crowd %d (shadow %d) | calm wants %.2f takes %.2f"),
			*R.Name.ToString(), PropInst, PropShad, FxInst, FxShad, StripInst, PuffInst, CrowdInst, CrowdShad, FCalmView::Wants, FCalmView::Takes);
	}
	Say(Session.Banner, 10.f);
}

void ASpeedTest::AdvanceOrFinish()
{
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
		for (const FSpeedResult& R : Session.Results) if (R.Skipped.IsEmpty()) { ++Ran; SumFps += R.AvgFps(); Worst = FMath::Max(Worst, R.Frame.WorstMs); }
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
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FSpeedResult& R : Session.Results)
	{
		TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("name"), R.Name.ToString());
		O->SetStringField(TEXT("display_name"), R.DisplayName);
		O->SetStringField(TEXT("map"), R.Map.ToString());
		O->SetNumberField(TEXT("seed"), R.Seed);
		if (!R.Skipped.IsEmpty())
		{
			O->SetStringField(TEXT("skipped"), R.Skipped);
			List.Add(MakeShared<FJsonValueObject>(O));
			continue;
		}
		O->SetNumberField(TEXT("seconds"), R1(R.Seconds));
		O->SetNumberField(TEXT("frames"), R.Frames);
		O->SetNumberField(TEXT("alive"), R.Alive);
		O->SetNumberField(TEXT("towers"), R.Towers);
		O->SetNumberField(TEXT("weapons"), R.Weapons);
		O->SetNumberField(TEXT("avg_fps"), R1(R.AvgFps()));
		O->SetNumberField(TEXT("low_1_fps"), R1(R.Low1Fps()));
		O->SetNumberField(TEXT("avg_ms"), R2(R.Frame.AvgMs));
		O->SetNumberField(TEXT("low_1_ms"), R2(R.Frame.Low1Ms));
		O->SetNumberField(TEXT("worst_ms"), R2(R.Frame.WorstMs));
		O->SetNumberField(TEXT("game_avg_ms"), R2(R.Game.AvgMs));
		O->SetNumberField(TEXT("game_low_1_ms"), R2(R.Game.Low1Ms));
		O->SetNumberField(TEXT("game_worst_ms"), R2(R.Game.WorstMs));
		O->SetNumberField(TEXT("draw_avg_ms"), R2(R.Draw.AvgMs));
		O->SetNumberField(TEXT("draw_low_1_ms"), R2(R.Draw.Low1Ms));
		O->SetNumberField(TEXT("draw_worst_ms"), R2(R.Draw.WorstMs));
		O->SetNumberField(TEXT("gpu_avg_ms"), R2(R.Gpu.AvgMs));
		O->SetNumberField(TEXT("gpu_low_1_ms"), R2(R.Gpu.Low1Ms));
		O->SetNumberField(TEXT("gpu_worst_ms"), R2(R.Gpu.WorstMs));
		O->SetNumberField(TEXT("crowd_move_ms"), R2(R.CrowdMoveMs));
		O->SetNumberField(TEXT("crowd_draw_ms"), R2(R.CrowdDrawMs));
		TSharedPtr<FJsonObject> Parts = MakeShared<FJsonObject>(), Slow = MakeShared<FJsonObject>();
		for (int32 i = 0; i < FFrameCost::Num; ++i) { Parts->SetNumberField(FFrameCost::Name(i), R2(R.Cost[i])); Slow->SetNumberField(FFrameCost::Name(i), R2(R.SlowCost[i])); }
		Parts->SetNumberField(TEXT("unreal_and_unnamed"), R2(FMath::Max(R.Game.AvgMs - R.CostMs, 0.f)));
		Slow->SetNumberField(TEXT("unreal_and_unnamed"), R2(FMath::Max(R.SlowGameMs - R.SlowCostMs, 0.f)));
		Slow->SetNumberField(TEXT("game_thread"), R2(R.SlowGameMs));
		O->SetObjectField(TEXT("game_parts_ms"), Parts);
		O->SetObjectField(TEXT("game_parts_slowest_1_ms"), Slow);
		List.Add(MakeShared<FJsonValueObject>(O));
	}
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("tag"), Session.Tag);
	Root->SetNumberField(TEXT("total_seconds"), R1(FPlatformTime::Seconds() - Session.StartedAt));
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
		FString Summary;
		for (const FSpeedResult& R : Session.Results)
		{
			if (!R.Skipped.IsEmpty()) Summary += FString::Printf(TEXT("SpeedTest %s: skipped (%s)\n"), *R.Name.ToString(), *R.Skipped);
			else Summary += FString::Printf(TEXT("SpeedTest %s: %d frames in %.1f s | avg %.1f fps (%.1f ms) | 1%% %.1f fps (%.1f ms) | worst %.1f ms | game %.1f/%.1f/%.1f | draw %.1f/%.1f/%.1f | gpu %.1f/%.1f/%.1f ms\n"),
				*R.Name.ToString(), R.Frames, R.Seconds, R.AvgFps(), R.Frame.AvgMs, R.Low1Fps(), R.Frame.Low1Ms, R.Frame.WorstMs,
				R.Game.AvgMs, R.Game.Low1Ms, R.Game.WorstMs, R.Draw.AvgMs, R.Draw.Low1Ms, R.Draw.WorstMs, R.Gpu.AvgMs, R.Gpu.Low1Ms, R.Gpu.WorstMs);
		}
		IFileManager::Get().MakeDirectory(*FPaths::GetPath(AbsLog), true);
		FFileHelper::SaveStringToFile(Summary, *AbsLog, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	}
#endif
	UE_LOG(LogTemp, Display, TEXT("SpeedTest: done, %d scenes saved to Saved/SpeedTests/%s.json"), Session.Results.Num(), *Session.Tag);
}
