#include "ProofTest.h"
#include "MapTables.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "CollisionQueryParams.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameData.h"
#include "HAL/FileManager.h"
#include "HeightCache.h"
#include "ImageUtils.h"
#include "InTheWay.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "SpeedSwitches.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "UnrealClient.h"
#include "ViewCull.h"

namespace
{
	double Round2(double Val) { return FMath::RoundToDouble(Val * 100.0) / 100.0; }
	double Round3(double Val) { return FMath::RoundToDouble(Val * 1000.0) / 1000.0; }

	void MaxOutTower(ATowerActor* InTower, int32 InMain, int32 InMainTier, int32 InOffTier)
	{
		if (!InTower) return;
		const int32 Off = 1 - InMain;
		while (InTower->Tier[Off] < InOffTier && InTower->CanUpgrade(Off)) InTower->Upgrade(Off);
		while (InTower->Tier[InMain] < InMainTier && InTower->CanUpgrade(InMain)) InTower->Upgrade(InMain);
	}

	void ApplyWatchCam(ARoundController* InCtrl, const ABuggyPawn* InCar, const FTransform& InCam)
	{
		if (!InCtrl) return;
		InCtrl->Watch = InCam;
		if (AActor* ViewTarget = InCtrl->GetViewTarget(); ViewTarget && ViewTarget != InCar)
		{
			ViewTarget->SetActorTransform(InCam);
		}
	}

	struct FHeightSession
	{
		bool bInitialized = false;
		TArray<FName> Maps;
		int32 MapIndex = 0;
		int32 RandomPerMap = 4000;
		TArray<FHeightCache::FTestReport> Reports;
		/** On the airport: pictures still to wait until Flight 9 stands. -1 when nobody waits. */
		int32 PlaneWait = -1;
		/** Pieces the camera looks through that a look for the ground would find. Must be 0. */
		int32 LooseGround = 0;
	};

	FHeightSession& HeightSession()
	{
		static FHeightSession Session;
		return Session;
	}
}

AProofTest::AProofTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

ARoundController* AProofTest::Player() const
{
	return GetWorld() ? Cast<ARoundController>(GetWorld()->GetFirstPlayerController()) : nullptr;
}

void AProofTest::Begin(const FString& InMode)
{
	Mode = InMode.TrimStartAndEnd().ToLower();
	const TCHAR* Cmd = FCommandLine::Get();
	FParse::Value(Cmd, TEXT("ProofTag="), Tag);
	FParse::Value(Cmd, TEXT("ProofSwitch="), SwitchFilter);
	FParse::Value(Cmd, TEXT("Seed="), TestSeed);
	FParse::Value(Cmd, TEXT("ProofSeconds="), PlaySeconds);
	PlaySeconds = FMath::Clamp(PlaySeconds, 10.f, 300.f);
	int32 SeedGlob = 0;
	if (FParse::Value(Cmd, TEXT("ProofSeedGlobal="), SeedGlob)) bSeedGlobal = SeedGlob != 0;

	OutDir = FPaths::ProjectSavedDir() / TEXT("ProofTests") / Tag;
	IFileManager::Get().MakeDirectory(*OutDir, true);

	if (Mode == TEXT("play"))
	{
		FString PassArg = TEXT("on_a+on_b+off+back");
		FParse::Value(Cmd, TEXT("ProofPasses="), PassArg);
		TArray<FString> Tokens;
		PassArg.ParseIntoArray(Tokens, TEXT("+"));
		for (const FString& RawTok : Tokens)
		{
			const FString Tok = RawTok.TrimStartAndEnd().ToLower();
			if (Tok.IsEmpty()) continue;
			FPlayPass& Pass = PlayPasses.AddDefaulted_GetRef();
			Pass.Name = Tok;
			Pass.bPerfOff = Tok.Contains(TEXT("off"));
			Pass.bBackwards = Tok.Contains(TEXT("back"));
		}
		if (PlayPasses.IsEmpty())
		{
			PlayPasses.Add({ TEXT("on_a"), false, false });
			PlayPasses.Add({ TEXT("on_b"), false, false });
			PlayPasses.Add({ TEXT("off"), true, false });
			PlayPasses.Add({ TEXT("back"), false, true });
		}
		UE_LOG(LogTemp, Display, TEXT("ProofTest play: starting %d passes (%.0f s each, seed=%d, seed_global=%d, render=%d)"),
			PlayPasses.Num(), PlaySeconds, TestSeed, bSeedGlobal ? 1 : 0, FApp::CanEverRender() ? 1 : 0);
	}
	else if (Mode == TEXT("look") || Mode == TEXT("skins"))
	{
		if (Mode == TEXT("skins"))
		{
			if (!FParse::Value(Cmd, TEXT("ProofSwitch="), SwitchFilter)) SwitchFilter = TEXT("TowerSkins");
			bWantNormal = true;
			bWantMerged = false;
			bWantPan = false;
			bWantCut = false;
		}
		else
		{
			FString PartsArg = TEXT("normal+merged+pan");
			FParse::Value(Cmd, TEXT("ProofParts="), PartsArg);
			const FString LowerParts = PartsArg.ToLower();
			bWantNormal = LowerParts.Contains(TEXT("normal")) || LowerParts == TEXT("all");
			bWantMerged = LowerParts.Contains(TEXT("merged")) || LowerParts == TEXT("all");
			bWantPan = LowerParts.Contains(TEXT("pan")) || LowerParts == TEXT("all");
			bWantCut = LowerParts.Contains(TEXT("cut")) || LowerParts == TEXT("all");
		}
		IFileManager::Get().MakeDirectory(*(OutDir / TEXT("pairs")), true);
		IFileManager::Get().MakeDirectory(*(OutDir / TEXT("compare")), true);
		IFileManager::Get().MakeDirectory(*(OutDir / TEXT("worst")), true);
		if (FApp::CanEverRender())
		{
			ShotHandle = UGameViewportClient::OnScreenshotCaptured().AddUObject(this, &AProofTest::OnShotCaptured);
		}
		UE_LOG(LogTemp, Display, TEXT("ProofTest %s: tag=%s switch=%s seed=%d"), *Mode, *Tag, *SwitchFilter, TestSeed);
	}
	else if (Mode == TEXT("heights"))
	{
		FHeightSession& HS = HeightSession();
		if (!HS.bInitialized)
		{
			HS.bInitialized = true;
			HS.Maps.Reset();
			HS.MapIndex = 0;
			HS.Reports.Reset();
			HS.LooseGround = 0;
			FParse::Value(Cmd, TEXT("ProofRandom="), HS.RandomPerMap);
			HS.RandomPerMap = FMath::Clamp(HS.RandomPerMap, 200, 20000);
			FString MapsArg;
			if (FParse::Value(Cmd, TEXT("ProofMaps="), MapsArg) && !MapsArg.IsEmpty())
			{
				TArray<FString> Parts;
				MapsArg.ParseIntoArray(Parts, TEXT("+"));
				for (const FString& Part : Parts)
				{
					const FString Clean = Part.TrimStartAndEnd();
					if (!Clean.IsEmpty()) HS.Maps.Add(FName(*Clean));
				}
			}
			if (HS.Maps.IsEmpty())
			{
				HS.Maps = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
			}
		}
		HeightWaitFrames = 0;
		UE_LOG(LogTemp, Display, TEXT("ProofTest heights: map %d/%d (%s, random=%d, seed=%d)"),
			HS.MapIndex + 1, HS.Maps.Num(), *ADriveMap::NameOf(GetWorld()).ToString(), HS.RandomPerMap, TestSeed);
	}
	else
	{
		UE_LOG(LogTemp, Error, TEXT("ProofTest: unknown mode '%s' (expected 'play', 'look', 'skins', or 'heights')"), *Mode);
		FinishAndExit();
	}
}

void AProofTest::ApplyProofOff(bool bOff) const
{
	if (Mode == TEXT("skins") && LookJobs.IsValidIndex(LookJobIdx) && LookJobs[LookJobIdx].bCompareSkinShadows)
	{
		for (FSpeedSwitch& Sw : FSpeedSwitches::All())
		{
			if (Sw.Key == "TowerSkins") FSpeedSwitches::Set(Sw, 0);
			else if (Sw.Key == "SkinShadows") FSpeedSwitches::Set(Sw, bOff ? 1 : 0);
		}
		return;
	}
	if (SwitchFilter.IsEmpty() || SwitchFilter.Equals(TEXT("all"), ESearchCase::IgnoreCase))
	{
		FSpeedSwitches::SetAllPerfOff(bOff);
		return;
	}
	TArray<FString> Items;
	SwitchFilter.ParseIntoArray(Items, TEXT("+"));
	for (const FString& RawItem : Items)
	{
		const FString Item = RawItem.TrimStartAndEnd();
		for (FSpeedSwitch& Sw : FSpeedSwitches::All())
		{
			if (Sw.Key.ToString().Equals(Item, ESearchCase::IgnoreCase))
			{
				FSpeedSwitches::Set(Sw, bOff ? 1 : 0);
				break;
			}
		}
	}
}

void AProofTest::EndPlay(const EEndPlayReason::Type Reason)
{
	ARoundGame::bFreezeVisuals = false;
	if (ShotHandle.IsValid())
	{
		UGameViewportClient::OnScreenshotCaptured().Remove(ShotHandle);
		ShotHandle.Reset();
	}
	if (bSavedGlobals)
	{
		FMerged::bAnyRound = bWasAnyRound;
		FMerged::bFree = bWasFree;
		ALootField::StaySeconds = SavedLootStay;
		bSavedGlobals = false;
	}
	FSpeedSwitches::SetAllPerfOff(false);
	Super::EndPlay(Reason);
}

void AProofTest::FinishAndExit()
{
	if (bDone) return;
	bDone = true;
	ARoundGame::bFreezeVisuals = false;
	if (Player()) Player()->Watch.Reset();
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}

void AProofTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bDone) return;
	if (!Round) if (const ARoundController* Ctrl = Player()) Round = Ctrl->GetRound();
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Round || !Car || !Round->Crowd() || !Round->Arms()) return;

	if (!bSavedGlobals)
	{
		bWasAnyRound = FMerged::bAnyRound;
		bWasFree = FMerged::bFree;
		SavedLootStay = ALootField::StaySeconds;
		bSavedGlobals = true;
	}

	if (Mode == TEXT("play"))
	{
		if (PlayPassIdx < 0) StartPlayPass();
		else TickPlay(Dt);
	}
	else if (Mode == TEXT("look") || Mode == TEXT("skins"))
	{
		if (!FApp::CanEverRender())
		{
			UE_LOG(LogTemp, Error, TEXT("ProofTest %s: requires rendering (cannot run with -nullrhi)"), *Mode);
			FinishAndExit();
			return;
		}
		if (bInPan) TickPan(Dt);
		else if (bInCut) TickCut(Dt);
		else if (LookJobIdx < 0)
		{
			BuildLookJobs();
			StartLookJob();
		}
		else TickLook(Dt);
	}
	else if (Mode == TEXT("heights"))
	{
		TickHeights();
	}
}

// ================================================================ Proof #1: Gameplay invariance

void AProofTest::SetupPlayLayout(TArray<FString>& OutLabels)
{
	OutLabels.Reset();
	Round->Xp = 50000000;
	const TGuardValue<int32> GuardMost(FBuildRules::MostTowers, 120);
	const TGuardValue<bool> GuardAny(FBuildRules::bAnywhere, true);
	const TGuardValue<bool> GuardSnap(FBuildRules::bSnap, false);
	FMerged::bAnyRound = true;
	FMerged::bFree = false;

	const FVector2f TankPos = Round->Map().Tank;

	// 1) Build 4 merged towers first so pair placement never collides with normal towers.
	static const FName MergeList[] = { "SlushieMachine", "CarWash", "SnowGlobe", "DunkTank" };
	for (int32 MIdx = 0; MIdx < int32(UE_ARRAY_COUNT(MergeList)); ++MIdx)
	{
		const TOptional<FMergeInfo> MInfo = MergedTowers::Info(MergeList[MIdx]);
		if (!MInfo) continue;
		const double MinDist = FBuildRules::Between(MInfo->From[0], MInfo->From[1]) * 100.0 + 20.0;
		ATowerActor* BuiltMerge = nullptr;
		for (int32 Ring = 30; Ring <= 145 && !BuiltMerge; Ring += 5)
		{
			const int32 Steps = FMath::Max(Ring, 24);
			for (int32 SIdx = 0; SIdx < Steps && !BuiltMerge; ++SIdx)
			{
				const float Ang = 2.f * PI * (SIdx + MIdx * 0.31f) / Steps;
				const FVector2f PosA = TankPos + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Ring * 100.f;
				const FBuildSpot SpotA = FBuildRules::Check(*Round, PosA, MInfo->From[0]);
				if (!SpotA.bOk) continue;
				FBuildSpot ChosenB;
				for (int32 Dir = 0; Dir < 8; ++Dir)
				{
					const float SideAng = Ang + HALF_PI + Dir * (PI * 0.25f);
					const FVector2f PosB = FVector2f(SpotA.Where.X, SpotA.Where.Y) + FVector2f(FMath::Cos(SideAng), FMath::Sin(SideAng)) * 1800.f;
					const FBuildSpot SpotB = FBuildRules::Check(*Round, PosB, MInfo->From[1]);
					if (!SpotB.bOk) continue;
					const double DistAB = FVector::Dist2D(SpotA.Where, SpotB.Where);
					if (DistAB < MinDist || DistAB > 2150.0) continue;
					ChosenB = SpotB;
					break;
				}
				if (!ChosenB.bOk) continue;
				ATowerActor* HalfA = Round->BuildAt(SpotA, MInfo->From[0]);
				if (!HalfA) continue;
				const FBuildSpot SpotBNow = FBuildRules::Check(*Round, FVector2f(ChosenB.Where.X, ChosenB.Where.Y), MInfo->From[1]);
				ATowerActor* HalfB = SpotBNow.bOk ? Round->BuildAt(SpotBNow, MInfo->From[1]) : nullptr;
				if (!HalfB) break;
				MaxOutTower(HalfA, MIdx % 2, 6, 2);
				MaxOutTower(HalfB, (MIdx + 1) % 2, 6, 2);
				BuiltMerge = MergedTowers::Merge(*Round, *HalfA, *HalfB);
			}
		}
	}

	// 2) Build normal towers across all archetypes on the map's sites.
	static const FName Archetypes[] = {
		"WaterCannon", "Freezer", "GiantFan", "LightningTower", "RampTower",
		"Decoy", "Whirlpool", "Lighthouse", "LifeguardPost", "MaxVolume",
		"UrchinNursery", "HermitCrab", "ShirtCannon", "Signpost", "Bank"
	};
	static const FName CoreFour[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };

	const int32 OwnSites = Round->Map().OwnSites;
	int32 BuiltNormal = 0;
	for (int32 SiteIdx = 0; SiteIdx < OwnSites && BuiltNormal < 16; ++SiteIdx)
	{
		FName Kind = Archetypes[BuiltNormal % UE_ARRAY_COUNT(Archetypes)];
		if (!Round->CanBuild(SiteIdx, Kind)) Kind = CoreFour[BuiltNormal % 4];
		if (!Round->CanBuild(SiteIdx, Kind)) continue;
		ATowerActor* Built = Round->Build(SiteIdx, Kind);
		if (!Built) continue;
		const int32 MainTier = (BuiltNormal % 3 == 0) ? 6 : 4;
		const int32 OffTier = 2;
		MaxOutTower(Built, BuiltNormal % 2, MainTier, OffTier);
		++BuiltNormal;
	}

	Round->LinkTowers();
	// Reset XP to a clean baseline after construction so XP gains measure combat accurately.
	Round->Xp = 500;
	Round->News.XpEarned = 0.f;

	for (int32 Idx = 0; Idx < Round->AllTowers().Num(); ++Idx)
	{
		const ATowerActor* Tow = Round->Tower(Idx);
		const FString NameStr = (Tow && Tow->Info) ? Tow->Info->Name.ToString() : TEXT("Unknown");
		OutLabels.Add(FString::Printf(TEXT("#%d %s"), Idx, *NameStr));
	}
}

void AProofTest::StartPlayPass()
{
	if (++PlayPassIdx >= PlayPasses.Num())
	{
		FinishPlay();
		return;
	}

	FPlayPass& Pass = PlayPasses[PlayPassIdx];
	ARoundGame::bFreezeVisuals = false;
	ApplyProofOff(Pass.bPerfOff);

	if (bSeedGlobal)
	{
		FMath::SRandInit(TestSeed);
		FMath::RandInit(TestSeed);
	}

	ARoundGame::Mode = "Normal";
	Round->SetDifficulty("Hard");
	Round->Restart();
	Round->bEndlessHealth = false;
	ALootField::StaySeconds = 0.1f;
	Round->Loot()->Clear();
	Round->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };

	const int32 StartWaveNum = FMath::Min(8, Round->WaveCount());
	Round->SkipTo(StartWaveNum);

	SetupPlayLayout(Pass.TowerLabels);

	// Deterministic parked car with fixed weapons so weapons & towers both participate cleanly.
	const FVector2f TankPos = Round->Map().Tank;
	const float TankZ = Round->Crowd()->Ground(TankPos, 3000.f);
	const FVector2f ParkAt = TankPos + FVector2f(0.f, 2200.f);
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.bDrift = true;
	Car->PlaceAt(FVector(ParkAt.X, ParkAt.Y, Round->Arms()->Floor(ParkAt, 3000.f) + 60.f), FVector(0, -1, 0), 0.f);

	FLoadout& Load = Round->Arms()->Load;
	Load.Clear();
	Load.Give("PersonalWave", 3);
	Load.Give("BeachBall", 2);
	Load.Give("CoconutMortar", 2);
	Round->Arms()->Refresh();

	// Place camera either looking at the entire battlefield or far behind looking 180 deg away.
	if (ARoundController* Ctrl = Player())
	{
		if (Ctrl->Screens()) Ctrl->Screens()->SetVisibility(EVisibility::Hidden);
		if (Pass.bBackwards)
		{
			const FVector Eye(TankPos.X, TankPos.Y - 12000.f, TankZ + 5500.f);
			const FVector Aim(TankPos.X, TankPos.Y - 22000.f, TankZ + 4500.f);
			Ctrl->Watch = FTransform((Aim - Eye).Rotation(), Eye);
		}
		else
		{
			const FVector Eye(TankPos.X, TankPos.Y - 9000.f, TankZ + 5500.f);
			const FVector Aim(TankPos.X, TankPos.Y + 1500.f, TankZ + 300.f);
			Ctrl->Watch = FTransform((Aim - Eye).Rotation(), Eye);
		}
	}

	Round->StartWave();
	PlayClock = 0.f;
	NextSnapSecond = 1;
	PlayWarmFrames = 0;

	UE_LOG(LogTemp, Display, TEXT("ProofTest play: pass '%s' started (perf_off=%d, backwards=%d, towers=%d, wave=%d)"),
		*Pass.Name, Pass.bPerfOff ? 1 : 0, Pass.bBackwards ? 1 : 0, Round->AllTowers().Num(), Round->Wave());
}

void AProofTest::RecordPlaySnap(int32 InSecond)
{
	FPlayPass& Pass = PlayPasses[PlayPassIdx];
	FPlaySnap& Snap = Pass.Snaps.AddDefaulted_GetRef();
	Snap.Second = InSecond;
	Snap.Wave = Round->Wave();
	Snap.Kills = Round->News.Kills;
	Snap.Xp = Round->Xp;
	Snap.Alive = Round->Crowd()->Alive();
	Snap.TankHealth = Round->TankNow();
	Snap.CarHealth = Round->CarHealth();
	Snap.TotalTowerDamage = Round->News.TowerDamage;
	Snap.TotalCarDamage = Round->News.CarDamage;

	const FTowerView& View = Round->LastTowerView();
	Snap.bViewHasCam = View.bHasCam;
	Snap.CamForward = View.CamForward;
	Pass.bEverHadCam |= View.bHasCam;

	const int32 NumTowers = Round->AllTowers().Num();
	Snap.TowerDamage.SetNumZeroed(NumTowers);
	int32 CulledNow = 0;
	for (int32 Idx = 0; Idx < NumTowers; ++Idx)
	{
		Snap.TowerDamage[Idx] = Round->News.DamageByTowerIndex.FindRef(Idx);
		if (const ATowerActor* Tow = Round->Tower(Idx); Tow && Tow->IsVisualCulled()) ++CulledNow;
	}
	Snap.CulledTowers = CulledNow;
	Pass.MaxCulledTowers = FMath::Max(Pass.MaxCulledTowers, CulledNow);
}

void AProofTest::TickPlay(float Dt)
{
	if (Round->CanStartWave()) Round->StartWave();

	// Keep the car parked deterministically at its fixed spot.
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.bDrift = true;

	PlayClock += Dt;
	++PlayWarmFrames;

	if (PlayWarmFrames >= 2)
	{
		int32 CulledNow = 0;
		for (const ATowerActor* Tow : Round->AllTowers()) if (Tow && Tow->IsVisualCulled()) ++CulledNow;
		PlayPasses[PlayPassIdx].MaxCulledTowers = FMath::Max(PlayPasses[PlayPassIdx].MaxCulledTowers, CulledNow);
		PlayPasses[PlayPassIdx].bEverHadCam |= Round->LastTowerView().bHasCam;
	}

	while (PlayClock >= float(NextSnapSecond) && NextSnapSecond <= FMath::RoundToInt(PlaySeconds))
	{
		RecordPlaySnap(NextSnapSecond);
		++NextSnapSecond;
	}

	if (PlayClock >= PlaySeconds || Round->IsOver())
	{
		if (PlayPasses[PlayPassIdx].Snaps.IsEmpty() || PlayPasses[PlayPassIdx].Snaps.Last().Second < NextSnapSecond)
		{
			RecordPlaySnap(FMath::RoundToInt(PlayClock));
		}
		const FPlayPass& Pass = PlayPasses[PlayPassIdx];
		const FPlaySnap& Last = Pass.Snaps.Last();
		UE_LOG(LogTemp, Display, TEXT("ProofTest play: pass '%s' done | wave=%d kills=%d xp=%d tank=%.2f tower_dmg=%.2f car_dmg=%.2f has_cam=%d max_culled=%d"),
			*Pass.Name, Last.Wave, Last.Kills, Last.Xp, Last.TankHealth, Last.TotalTowerDamage, Last.TotalCarDamage,
			Pass.bEverHadCam ? 1 : 0, Pass.MaxCulledTowers);
		StartPlayPass();
	}
}

AProofTest::FPlayDiff AProofTest::ComparePlayPasses(const FPlayPass& A, const FPlayPass& B)
{
	FPlayDiff Out;
	Out.PassA = A.Name;
	Out.PassB = B.Name;
	constexpr float FloatTol = 0.05f;

	const int32 Count = FMath::Min(A.Snaps.Num(), B.Snaps.Num());
	for (int32 SIdx = 0; SIdx < Count && Out.bIdentical; ++SIdx)
	{
		const FPlaySnap& SA = A.Snaps[SIdx];
		const FPlaySnap& SB = B.Snaps[SIdx];
		const auto Fail = [&](const FString& InWhat, const FString& ValA, const FString& ValB)
		{
			Out.bIdentical = false;
			Out.FirstSecond = SA.Second;
			Out.What = InWhat;
			Out.ValueA = ValA;
			Out.ValueB = ValB;
		};
		if (SA.Wave != SB.Wave) { Fail(TEXT("wave"), FString::FromInt(SA.Wave), FString::FromInt(SB.Wave)); break; }
		if (SA.Kills != SB.Kills) { Fail(TEXT("kills"), FString::FromInt(SA.Kills), FString::FromInt(SB.Kills)); break; }
		if (SA.Xp != SB.Xp) { Fail(TEXT("xp"), FString::FromInt(SA.Xp), FString::FromInt(SB.Xp)); break; }
		if (FMath::Abs(SA.TankHealth - SB.TankHealth) > FloatTol)
		{
			Fail(TEXT("tank_health"), FString::Printf(TEXT("%.2f"), SA.TankHealth), FString::Printf(TEXT("%.2f"), SB.TankHealth));
			break;
		}
		if (FMath::Abs(SA.TotalTowerDamage - SB.TotalTowerDamage) > FloatTol)
		{
			// Pinpoint the first individual tower whose damage diverged on this second.
			const int32 NumT = FMath::Min(SA.TowerDamage.Num(), SB.TowerDamage.Num());
			int32 BadTower = INDEX_NONE;
			float BestDelta = 0.f;
			for (int32 TIdx = 0; TIdx < NumT; ++TIdx)
			{
				const float Delta = FMath::Abs(SA.TowerDamage[TIdx] - SB.TowerDamage[TIdx]);
				if (Delta > FloatTol && Delta > BestDelta) { BestDelta = Delta; BadTower = TIdx; }
			}
			if (BadTower != INDEX_NONE)
			{
				const FString Label = A.TowerLabels.IsValidIndex(BadTower) ? A.TowerLabels[BadTower] : FString::Printf(TEXT("#%d"), BadTower);
				Fail(FString::Printf(TEXT("tower %s damage"), *Label),
					FString::Printf(TEXT("%.2f"), SA.TowerDamage[BadTower]),
					FString::Printf(TEXT("%.2f"), SB.TowerDamage[BadTower]));
			}
			else
			{
				Fail(TEXT("total_tower_damage"), FString::Printf(TEXT("%.2f"), SA.TotalTowerDamage), FString::Printf(TEXT("%.2f"), SB.TotalTowerDamage));
			}
			break;
		}
		const int32 NumT = FMath::Min(SA.TowerDamage.Num(), SB.TowerDamage.Num());
		for (int32 TIdx = 0; TIdx < NumT; ++TIdx)
		{
			if (FMath::Abs(SA.TowerDamage[TIdx] - SB.TowerDamage[TIdx]) > FloatTol)
			{
				const FString Label = A.TowerLabels.IsValidIndex(TIdx) ? A.TowerLabels[TIdx] : FString::Printf(TEXT("#%d"), TIdx);
				Fail(FString::Printf(TEXT("tower %s damage"), *Label),
					FString::Printf(TEXT("%.2f"), SA.TowerDamage[TIdx]),
					FString::Printf(TEXT("%.2f"), SB.TowerDamage[TIdx]));
				break;
			}
		}
		if (!Out.bIdentical) break;
		if (FMath::Abs(SA.TotalCarDamage - SB.TotalCarDamage) > FloatTol)
		{
			Fail(TEXT("car_damage"), FString::Printf(TEXT("%.2f"), SA.TotalCarDamage), FString::Printf(TEXT("%.2f"), SB.TotalCarDamage));
			break;
		}
	}

	if (Out.bIdentical && A.Snaps.Num() != B.Snaps.Num())
	{
		Out.bIdentical = false;
		Out.FirstSecond = Count;
		Out.What = TEXT("snapshot_count");
		Out.ValueA = FString::FromInt(A.Snaps.Num());
		Out.ValueB = FString::FromInt(B.Snaps.Num());
	}

	if (A.Snaps.Num() && B.Snaps.Num())
	{
		const FPlaySnap& EA = A.Snaps.Last();
		const FPlaySnap& EB = B.Snaps.Last();
		Out.EndSummary = FString::Printf(TEXT("end wave %d vs %d | kills %d vs %d | xp %d vs %d | tank %.1f vs %.1f | tower_dmg %.1f vs %.1f"),
			EA.Wave, EB.Wave, EA.Kills, EB.Kills, EA.Xp, EB.Xp, EA.TankHealth, EB.TankHealth, EA.TotalTowerDamage, EB.TotalTowerDamage);
	}
	return Out;
}

void AProofTest::FinishPlay()
{
	const auto FindPass = [this](const FString& InName) -> const FPlayPass*
	{
		for (const FPlayPass& Pass : PlayPasses) if (Pass.Name == InName) return &Pass;
		return nullptr;
	};

	TArray<FPlayDiff> Diffs;
	const FPlayPass* Base = PlayPasses.Num() ? &PlayPasses[0] : nullptr;
	if (Base)
	{
		for (int32 Idx = 1; Idx < PlayPasses.Num(); ++Idx)
		{
			Diffs.Add(ComparePlayPasses(*Base, PlayPasses[Idx]));
		}
	}

	// Verify that backwards pass actually had camera view computed and put towers to sleep.
	bool bBackVerified = true;
	FString BackNote = TEXT("n/a");
	if (const FPlayPass* Back = FindPass(TEXT("back")))
	{
		bBackVerified = Back->bEverHadCam && Back->MaxCulledTowers > 0;
		BackNote = FString::Printf(TEXT("has_cam=%d, max_culled_towers=%d/%d"),
			Back->bEverHadCam ? 1 : 0, Back->MaxCulledTowers, Back->TowerLabels.Num());
	}

	bool bAllPassed = bBackVerified;
	TArray<FString> Lines;
	Lines.Add(FString::Printf(TEXT("ProofTest play (tag=%s, seed=%d, seconds=%.0f, seed_global=%d, render=%d)"),
		*Tag, TestSeed, PlaySeconds, bSeedGlobal ? 1 : 0, FApp::CanEverRender() ? 1 : 0));
	Lines.Add(FString::Printf(TEXT("Backwards camera check: %s (%s)"), bBackVerified ? TEXT("OK") : TEXT("FAIL"), *BackNote));
	Lines.Add(TEXT(""));

	for (const FPlayPass& Pass : PlayPasses)
	{
		const FPlaySnap Last = Pass.Snaps.Num() ? Pass.Snaps.Last() : FPlaySnap();
		Lines.Add(FString::Printf(TEXT("PASS %-6s | perf_off=%d back=%d | wave=%d kills=%d xp=%d tank=%.2f tower_dmg=%.2f car_dmg=%.2f | has_cam=%d max_culled=%d"),
			*Pass.Name, Pass.bPerfOff ? 1 : 0, Pass.bBackwards ? 1 : 0,
			Last.Wave, Last.Kills, Last.Xp, Last.TankHealth, Last.TotalTowerDamage, Last.TotalCarDamage,
			Pass.bEverHadCam ? 1 : 0, Pass.MaxCulledTowers));
	}
	Lines.Add(TEXT(""));

	for (const FPlayDiff& D : Diffs)
	{
		if (!D.bIdentical) bAllPassed = false;
		if (D.bIdentical)
		{
			Lines.Add(FString::Printf(TEXT("COMPARE %s vs %s : IDENTICAL (%s)"), *D.PassA, *D.PassB, *D.EndSummary));
		}
		else
		{
			Lines.Add(FString::Printf(TEXT("COMPARE %s vs %s : DIFFER at t=%ds | %s: %s vs %s | %s"),
				*D.PassA, *D.PassB, D.FirstSecond, *D.What, *D.ValueA, *D.ValueB, *D.EndSummary));
		}
	}
	Lines.Add(FString::Printf(TEXT("\nVERDICT: %s"), bAllPassed ? TEXT("PASS") : TEXT("FAIL")));

	const FString TxtPath = OutDir / TEXT("play-summary.txt");
	FFileHelper::SaveStringArrayToFile(Lines, *TxtPath);

	// Also save JSON report for automation.
	const TSharedPtr<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("tag"), Tag);
	Root->SetNumberField(TEXT("seed"), TestSeed);
	Root->SetNumberField(TEXT("seconds"), PlaySeconds);
	Root->SetBoolField(TEXT("seed_global"), bSeedGlobal);
	Root->SetBoolField(TEXT("can_render"), FApp::CanEverRender());
	Root->SetBoolField(TEXT("back_camera_verified"), bBackVerified);
	Root->SetStringField(TEXT("back_camera_note"), BackNote);
	Root->SetBoolField(TEXT("all_passed"), bAllPassed);

	TArray<TSharedPtr<FJsonValue>> PassArr;
	for (const FPlayPass& Pass : PlayPasses)
	{
		const TSharedPtr<FJsonObject> PO = MakeShared<FJsonObject>();
		PO->SetStringField(TEXT("name"), Pass.Name);
		PO->SetBoolField(TEXT("perf_off"), Pass.bPerfOff);
		PO->SetBoolField(TEXT("backwards"), Pass.bBackwards);
		PO->SetBoolField(TEXT("ever_had_cam"), Pass.bEverHadCam);
		PO->SetNumberField(TEXT("max_culled_towers"), Pass.MaxCulledTowers);
		if (Pass.Snaps.Num())
		{
			const FPlaySnap& Last = Pass.Snaps.Last();
			PO->SetNumberField(TEXT("wave"), Last.Wave);
			PO->SetNumberField(TEXT("kills"), Last.Kills);
			PO->SetNumberField(TEXT("xp"), Last.Xp);
			PO->SetNumberField(TEXT("tank_health"), Round2(Last.TankHealth));
			PO->SetNumberField(TEXT("tower_damage"), Round2(Last.TotalTowerDamage));
			PO->SetNumberField(TEXT("car_damage"), Round2(Last.TotalCarDamage));
		}
		PassArr.Add(MakeShared<FJsonValueObject>(PO));
	}
	Root->SetArrayField(TEXT("passes"), PassArr);

	TArray<TSharedPtr<FJsonValue>> DiffArr;
	for (const FPlayDiff& D : Diffs)
	{
		const TSharedPtr<FJsonObject> DO = MakeShared<FJsonObject>();
		DO->SetStringField(TEXT("pass_a"), D.PassA);
		DO->SetStringField(TEXT("pass_b"), D.PassB);
		DO->SetBoolField(TEXT("identical"), D.bIdentical);
		DO->SetNumberField(TEXT("first_second"), D.FirstSecond);
		DO->SetStringField(TEXT("what"), D.What);
		DO->SetStringField(TEXT("value_a"), D.ValueA);
		DO->SetStringField(TEXT("value_b"), D.ValueB);
		DO->SetStringField(TEXT("end_summary"), D.EndSummary);
		DiffArr.Add(MakeShared<FJsonValueObject>(DO));
	}
	Root->SetArrayField(TEXT("comparisons"), DiffArr);

	FString JsonStr;
	FJsonSerializer::Serialize(Root.ToSharedRef(), TJsonWriterFactory<>::Create(&JsonStr));
	FFileHelper::SaveStringToFile(JsonStr, *(OutDir / TEXT("play-summary.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	for (const FString& Line : Lines) UE_LOG(LogTemp, Display, TEXT("%s"), *Line);
	FinishAndExit();
}

// ================================================================ Proof #2: Visual invariance

int32 AProofTest::PickFlatSite(FName InTowerType) const
{
	int32 BestSite = INDEX_NONE;
	float BestScore = -1e9f;
	const TArray<FTowerSite>& Sites = Round->Map().Sites;
	for (int32 Idx = 0; Idx < Sites.Num(); ++Idx)
	{
		if (!Round->Fits(Idx, InTowerType)) continue;
		int32 Front = 0, Back = 0;
		TowerFit::Room(*Round, Idx, InTowerType, Front, Back);
		const float Score = float(FMath::Min(Front, Back) * 10 + Front + Back) - Sites[Idx].Base * 0.05f;
		if (Score > BestScore) { BestScore = Score; BestSite = Idx; }
	}
	if (BestSite == INDEX_NONE && Sites.Num() > 0) BestSite = 0;
	return BestSite;
}

float AProofTest::PickClearAzimuth(const FVector& InCenter, float InBaseYaw) const
{
	const UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return InBaseYaw + 90.f + 28.f;
	static const float Offsets[] = { 28.f, -35.f, 70.f, -75.f, 120.f, -120.f, 155.f, 0.f };
	const float ElevRad = FMath::DegreesToRadians(24.f);
	const float Horiz200 = 20000.f * FMath::Cos(ElevRad);
	const float Up200 = 20000.f * FMath::Sin(ElevRad);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(ProofSight), false);
	for (const float Off : Offsets)
	{
		const float Az = InBaseYaw + 90.f + Off;
		const FVector Dir = FRotator(0.f, Az, 0.f).Vector();
		const FVector Start = InCenter + Dir * 1800.f + FVector(0.0, 0.0, 1200.0);
		const FVector End = InCenter + Dir * Horiz200 + FVector(0.0, 0.0, 900.0 + Up200);
		FHitResult Hit;
		if (!WorldPtr->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params)) return Az;
	}
	return InBaseYaw + 90.f + 28.f;
}

FTransform AProofTest::ComputeTowerCamera(const FVector& InTowerLoc, float InAzimuthDeg, int32 InDistMeters, bool bMerged, float InTallScale, FVector& OutFocus) const
{
	const float FocusZ = InDistMeters <= 15 ? (720.f * InTallScale) : (bMerged ? (1200.f * InTallScale) : (900.f * InTallScale));
	OutFocus = InTowerLoc + FVector(0.0, 0.0, double(FocusZ));
	const float ElevDeg = InDistMeters <= 15 ? 12.f : (InDistMeters <= 50 ? 20.f : 24.f);
	const float DistCm = float(InDistMeters) * 100.f;
	const float Horiz = DistCm * FMath::Cos(FMath::DegreesToRadians(ElevDeg));
	const float Up = DistCm * FMath::Sin(FMath::DegreesToRadians(ElevDeg));
	const FVector Dir = FRotator(0.f, InAzimuthDeg, 0.f).Vector();
	const FVector Eye = OutFocus + Dir * Horiz + FVector(0.0, 0.0, double(Up));
	return FTransform((OutFocus - Eye).Rotation(), Eye);
}

FIntRect AProofTest::ProjectBoxToScreen(const FTransform& InCamTf, double InFovDeg, int32 InW, int32 InH, const FBox& InWorldBox)
{
	if (InW <= 0 || InH <= 0 || !InWorldBox.IsValid) return FIntRect(0, 0, InW, InH);
	const FVector CamLoc = InCamTf.GetLocation();
	const FRotationMatrix RotM(InCamTf.GetRotation().Rotator());
	const FVector Fwd = RotM.GetScaledAxis(EAxis::X);
	const FVector Right = RotM.GetScaledAxis(EAxis::Y);
	const FVector Up = RotM.GetScaledAxis(EAxis::Z);
	const double TanHalfH = FMath::Tan(FMath::DegreesToRadians(InFovDeg * 0.5));
	const double Aspect = double(InW) / double(InH);
	const double TanHalfV = TanHalfH / Aspect;

	FVector Corners[8];
	InWorldBox.GetVertices(Corners);
	int32 MinX = InW, MinY = InH, MaxX = 0, MaxY = 0;
	bool bAny = false;
	for (const FVector& Corner : Corners)
	{
		const FVector Rel = Corner - CamLoc;
		const double Z = FVector::DotProduct(Rel, Fwd);
		if (Z <= 50.0) continue;
		const double X = FVector::DotProduct(Rel, Right);
		const double Y = FVector::DotProduct(Rel, Up);
		const double NdcX = X / (Z * TanHalfH);
		const double NdcY = Y / (Z * TanHalfV);
		const int32 Px = FMath::Clamp(FMath::RoundToInt((NdcX * 0.5 + 0.5) * double(InW)), 0, InW - 1);
		const int32 Py = FMath::Clamp(FMath::RoundToInt((0.5 - NdcY * 0.5) * double(InH)), 0, InH - 1);
		MinX = FMath::Min(MinX, Px); MaxX = FMath::Max(MaxX, Px);
		MinY = FMath::Min(MinY, Py); MaxY = FMath::Max(MaxY, Py);
		bAny = true;
	}
	if (!bAny || MaxX <= MinX || MaxY <= MinY) return FIntRect(InW / 4, InH / 5, (InW * 3) / 4, (InH * 4) / 5);
	const int32 PadX = FMath::Max((MaxX - MinX) / 5, 24);
	const int32 PadY = FMath::Max((MaxY - MinY) / 5, 24);
	return FIntRect(
		FMath::Clamp(MinX - PadX, 0, InW - 1),
		FMath::Clamp(MinY - PadY, 0, InH - 1),
		FMath::Clamp(MaxX + PadX, 1, InW),
		FMath::Clamp(MaxY + PadY, 1, InH));
}

bool AProofTest::SavePng(const FString& InPath, int32 InW, int32 InH, const TArray<FColor>& InPixels)
{
	if (InW <= 0 || InH <= 0 || InPixels.Num() < InW * InH) return false;
	TArray64<uint8> PngBytes;
	FImageUtils::PNGCompressImageArray(InW, InH, TArrayView64<const FColor>(InPixels.GetData(), InW * InH), PngBytes);
	return FFileHelper::SaveArrayToFile(PngBytes, *InPath);
}

void AProofTest::BuildCompareSheet(const TArray<FColor>& InOff, const TArray<FColor>& InOn, int32 InW, int32 InH, const FIntRect& InCrop, TArray<FColor>& OutSheet, int32& OutW, int32& OutH)
{
	const int32 CropW = FMath::Clamp(InCrop.Width(), 16, InW);
	const int32 CropH = FMath::Clamp(InCrop.Height(), 16, InH);
	const int32 StartX = FMath::Clamp(InCrop.Min.X, 0, InW - CropW);
	const int32 StartY = FMath::Clamp(InCrop.Min.Y, 0, InH - CropH);

	// Target each panel to a readable size (~420 px wide) so 100 m / 200 m towers zoom cleanly.
	const int32 PanelW = FMath::Clamp(CropW < 360 ? CropW * 2 : CropW, 240, 560);
	const int32 PanelH = FMath::Clamp(FMath::RoundToInt(double(PanelW) * double(CropH) / double(CropW)), 180, 480);
	constexpr int32 Gap = 6;
	OutW = PanelW * 3 + Gap * 2;
	OutH = PanelH;
	OutSheet.SetNumUninitialized(OutW * OutH);
	for (FColor& Pix : OutSheet) Pix = FColor(32, 32, 32, 255);

	for (int32 Py = 0; Py < PanelH; ++Py)
	{
		const int32 Sy = StartY + FMath::Clamp((Py * CropH) / PanelH, 0, CropH - 1);
		for (int32 Px = 0; Px < PanelW; ++Px)
		{
			const int32 Sx = StartX + FMath::Clamp((Px * CropW) / PanelW, 0, CropW - 1);
			const int32 SrcIdx = Sy * InW + Sx;
			const FColor COff = InOff[SrcIdx];
			const FColor COn = InOn[SrcIdx];
			const int32 Dr = FMath::Abs(int32(COn.R) - int32(COff.R));
			const int32 Dg = FMath::Abs(int32(COn.G) - int32(COff.G));
			const int32 Db = FMath::Abs(int32(COn.B) - int32(COff.B));
			const int32 DMax = FMath::Max3(Dr, Dg, Db);
			const uint8 Amp = uint8(FMath::Clamp(DMax * 6, 0, 255));
			const FColor Heat(Amp, uint8(FMath::Clamp((Dr + Dg + Db) * 2, 0, 255)), uint8(DMax > 12 ? 40 : 0), 255);

			OutSheet[Py * OutW + Px] = COff;
			OutSheet[Py * OutW + PanelW + Gap + Px] = COn;
			OutSheet[Py * OutW + (PanelW + Gap) * 2 + Px] = Heat;
		}
	}
}

void AProofTest::BuildLookJobs()
{
	LookJobs.Reset();
	const TCHAR* Cmd = FCommandLine::Get();
	FString TierMode = TEXT("all");
	FParse::Value(Cmd, TEXT("ProofTiers="), TierMode);
	const bool bFastTiers = TierMode.Equals(TEXT("fast"), ESearchCase::IgnoreCase);

	FString TowerFilter = TEXT("all");
	FParse::Value(Cmd, TEXT("ProofTowers="), TowerFilter);
	TArray<FString> FilterList;
	if (!TowerFilter.Equals(TEXT("all"), ESearchCase::IgnoreCase)) TowerFilter.ParseIntoArray(FilterList, TEXT("+"));

	const TArray<FIntPoint> TierMixes = bFastTiers
		? TArray<FIntPoint>{ {0, 0}, {3, 0}, {6, 2}, {2, 6} }
		: TArray<FIntPoint>{ {0, 0}, {1, 0}, {2, 0}, {3, 0}, {4, 0}, {5, 0}, {6, 0}, {6, 2}, {0, 1}, {0, 2}, {0, 3}, {0, 4}, {0, 5}, {0, 6}, {2, 6} };

	if (Mode == TEXT("skins"))
	{
		FString SkinTierArg = TEXT("62");
		FParse::Value(Cmd, TEXT("ProofSkinTiers="), SkinTierArg);
		const TArray<FIntPoint> SkinMixes = SkinTierArg.Equals(TEXT("both"), ESearchCase::IgnoreCase)
			? TArray<FIntPoint>{ {6, 2}, {2, 6} }
			: TArray<FIntPoint>{ {6, 2} };
		int32 SkinDistM = 10;
		FParse::Value(Cmd, TEXT("ProofDist="), SkinDistM);
		SkinDistM = FMath::Clamp(SkinDistM, 8, 200);
		static const TCHAR* StateNames[3] = { TEXT("idle"), TEXT("aim"), TEXT("shoot") };
		const FGameData& Data = FGameData::Get();
		for (const FName Kind : Data.TowerOrder)
		{
			if (Kind == "Gnorman" || MergedTowers::Info(Kind).IsSet()) continue;
			const FTowerInfo* TInfo = Data.Tower(Kind);
			if (!TInfo || !TInfo->bReady) continue;
			if (FilterList.Num() && !FilterList.ContainsByPredicate([Kind](const FString& Item) { return Item.Equals(Kind.ToString(), ESearchCase::IgnoreCase); })) continue;
			for (const FIntPoint& Mix : SkinMixes)
			{
				for (int32 StIdx = 0; StIdx < 3; ++StIdx)
				{
					FLookJob& Job = LookJobs.AddDefaulted_GetRef();
					Job.Category = StateNames[StIdx];
					Job.TowerType = Kind;
					Job.TierA = Mix.X;
					Job.TierB = Mix.Y;
					Job.DistMeters = SkinDistM;
					Job.bMerged = false;
					Job.ActionState = StIdx;
					Job.Id = FString::Printf(TEXT("%s_%d%d_%dm_%s"), *Kind.ToString(), Mix.X, Mix.Y, SkinDistM, StateNames[StIdx]);
				}
			}
		}
		// Add dedicated 28 m ground-shadow checks: HermitCrab (TowerSkins ON vs OFF) and turning/spinning turrets (SkinShadows ON vs OFF).
		if (FilterList.IsEmpty())
		{
			auto AddShadowCheck = [&](FName KindName, const TCHAR* Suffix, int32 StIdx, bool bFlipSkinShadows)
			{
				FLookJob& SJob = LookJobs.AddDefaulted_GetRef();
				SJob.Category = TEXT("shadow");
				SJob.TowerType = KindName;
				SJob.TierA = 6;
				SJob.TierB = 2;
				SJob.DistMeters = 28;
				SJob.bMerged = false;
				SJob.ActionState = StIdx;
				SJob.bCompareSkinShadows = bFlipSkinShadows;
				SJob.Id = FString::Printf(TEXT("%s_62_28m_%s"), *KindName.ToString(), Suffix);
			};
			AddShadowCheck("HermitCrab", TEXT("shadow"), 2, false);
			AddShadowCheck("WaterCannon", TEXT("turn_shadow"), 1, true);
			AddShadowCheck("GiantFan", TEXT("spin_shadow"), 2, true);
			AddShadowCheck("Lighthouse", TEXT("spin_shadow"), 2, true);
		}
		UE_LOG(LogTemp, Display, TEXT("ProofTest skins: queued %d close-up & shadow ON/OFF pairs (dist=%dm)"), LookJobs.Num(), SkinDistM);
		return;
	}

	if (bWantNormal)
	{
		const FGameData& Data = FGameData::Get();
		for (const FName Kind : Data.TowerOrder)
		{
			if (Kind == "Gnorman" || MergedTowers::Info(Kind).IsSet()) continue;
			const FTowerInfo* TInfo = Data.Tower(Kind);
			if (!TInfo || !TInfo->bReady) continue;
			if (FilterList.Num() && !FilterList.ContainsByPredicate([Kind](const FString& Item) { return Item.Equals(Kind.ToString(), ESearchCase::IgnoreCase); })) continue;

			for (const FIntPoint& Mix : TierMixes)
			{
				const bool bTall = (Kind == "Decoy" && Mix.X >= 4) || Mix.X >= 6 || Mix.Y >= 6;
				const int32 CloseM = bTall ? 36 : 28;
				const int32 Dists[3] = { CloseM, 100, 200 };
				for (int32 DIdx = 0; DIdx < 3; ++DIdx)
				{
					FLookJob& Job = LookJobs.AddDefaulted_GetRef();
					Job.Category = TEXT("normal");
					Job.TowerType = Kind;
					Job.TierA = Mix.X;
					Job.TierB = Mix.Y;
					Job.DistMeters = Dists[DIdx];
					Job.bMerged = false;
					const TCHAR* DistTag = DIdx == 0 ? TEXT("close") : (DIdx == 1 ? TEXT("100m") : TEXT("200m"));
					Job.Id = FString::Printf(TEXT("%s_%d%d_%s"), *Kind.ToString(), Mix.X, Mix.Y, DistTag);
				}
			}
		}
	}

	if (bWantMerged)
	{
		for (const FName MName : MergedTowers::Names())
		{
			if (FilterList.Num() && !FilterList.ContainsByPredicate([MName](const FString& Item) { return Item.Equals(MName.ToString(), ESearchCase::IgnoreCase); })) continue;
			const int32 CloseM = (MName == "WackyWalter") ? 55 : 44;
			const int32 Dists[3] = { CloseM, 100, 200 };
			for (int32 DIdx = 0; DIdx < 3; ++DIdx)
			{
				FLookJob& Job = LookJobs.AddDefaulted_GetRef();
				Job.Category = TEXT("merged");
				Job.TowerType = MName;
				Job.TierA = 6;
				Job.TierB = 2;
				Job.DistMeters = Dists[DIdx];
				Job.bMerged = true;
				const TCHAR* DistTag = DIdx == 0 ? TEXT("close") : (DIdx == 1 ? TEXT("100m") : TEXT("200m"));
				Job.Id = FString::Printf(TEXT("Merged_%s_%s"), *MName.ToString(), DistTag);
			}
		}
	}

	UE_LOG(LogTemp, Display, TEXT("ProofTest look: queued %d static ON/OFF pairs (+ pan=%d)"), LookJobs.Num(), bWantPan ? 1 : 0);
}

void AProofTest::StartLookJob()
{
	ARoundGame::bFreezeVisuals = false;
	ApplyProofOff(false);

	if (++LookJobIdx >= LookJobs.Num())
	{
		if (bWantPan) BeginPanPhase();
		else if (bWantCut) BeginCutPhase();
		else FinishLook();
		return;
	}

	const FLookJob& Job = LookJobs[LookJobIdx];
	if (ARoundController* Ctrl = Player(); Ctrl && Ctrl->Screens()) Ctrl->Screens()->SetVisibility(EVisibility::Hidden);

	const bool bSameNormalMonotonic = !Job.bMerged && !bActiveMerged && ActiveTower
		&& !ActiveTower->IsActorBeingDestroyed()
		&& ActiveTowerType == Job.TowerType
		&& ActiveTierA <= Job.TierA && ActiveTierB <= Job.TierB
		&& ((ActiveTierA == 0 && ActiveTierB == 0) || (ActiveTierB == 0 && Job.TierB == 0) || (ActiveTierA == 0 && Job.TierA == 0) || (ActiveTierA == Job.TierA && ActiveTierB == Job.TierB) || (ActiveTierA == 6 && Job.TierA == 6) || (ActiveTierB == 6 && Job.TierB == 6));

	const bool bSameMerged = Job.bMerged && bActiveMerged && ActiveTower
		&& !ActiveTower->IsActorBeingDestroyed()
		&& ActiveTowerType == Job.TowerType;

	bool bRebuilt = false;
	if (bSameMerged)
	{
		// Same merged tower, only moving camera distance (close -> 100 m -> 200 m).
	}
	else if (bSameNormalMonotonic)
	{
		if (ActiveTierA != Job.TierA || ActiveTierB != Job.TierB)
		{
			Round->Xp = 500000;
			const int32 FirstPath = Job.TierA <= Job.TierB ? 0 : 1;
			const int32 Want[2] = { Job.TierA, Job.TierB };
			for (const int32 Path : { FirstPath, 1 - FirstPath })
				while (ActiveTower->Tier[Path] < Want[Path] && ActiveTower->CanUpgrade(Path)) ActiveTower->Upgrade(Path);
			Round->LinkTowers();
			ActiveTierA = Job.TierA;
			ActiveTierB = Job.TierB;
			bRebuilt = true;
		}
	}
	else
	{
		ARoundGame::Mode = "Normal";
		Round->SetDifficulty("Hard");
		Round->Restart();
		Round->bEndlessHealth = true;
		Round->Crowd()->Clear();
		ALootField::StaySeconds = 0.1f;
		Round->Xp = 5000000;
		FMerged::bAnyRound = true;
		FMerged::bFree = false;
		ActiveTower = nullptr;

		if (!Job.bMerged)
		{
			ActiveSite = PickFlatSite(Job.TowerType);
			ActiveTower = Round->Build(ActiveSite, Job.TowerType);
			if (ActiveTower)
			{
				const int32 FirstPath = Job.TierA <= Job.TierB ? 0 : 1;
				const int32 Want[2] = { Job.TierA, Job.TierB };
				for (const int32 Path : { FirstPath, 1 - FirstPath })
					while (ActiveTower->Tier[Path] < Want[Path] && ActiveTower->CanUpgrade(Path)) ActiveTower->Upgrade(Path);
				Round->LinkTowers();
				ActiveAzimuth = PickClearAzimuth(ActiveTower->GetActorLocation(), ActiveTower->GetActorRotation().Yaw);
			}
		}
		else
		{
			const TOptional<FMergeInfo> MInfo = MergedTowers::Info(Job.TowerType);
			if (MInfo)
			{
				const TGuardValue<int32> GuardMost(FBuildRules::MostTowers, 60);
				const TGuardValue<bool> GuardAny(FBuildRules::bAnywhere, true);
				const TGuardValue<bool> GuardSnap(FBuildRules::bSnap, false);
				const double MinDist = FBuildRules::Between(MInfo->From[0], MInfo->From[1]) * 100.0 + 20.0;
				const FVector2f TankPos = Round->Map().Tank;
				for (int32 Ring = 28; Ring <= 150 && !ActiveTower; Ring += 5)
				{
					const int32 Steps = FMath::Max(Ring, 24);
					for (int32 SIdx = 0; SIdx < Steps && !ActiveTower; ++SIdx)
					{
						const float Ang = 2.f * PI * SIdx / Steps;
						const FVector2f PosA = TankPos + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Ring * 100.f;
						const FBuildSpot SpotA = FBuildRules::Check(*Round, PosA, MInfo->From[0]);
						if (!SpotA.bOk) continue;
						FBuildSpot ChosenB;
						for (int32 Dir = 0; Dir < 8; ++Dir)
						{
							const float SideAng = Ang + HALF_PI + Dir * (PI * 0.25f);
							const FVector2f PosB = FVector2f(SpotA.Where.X, SpotA.Where.Y) + FVector2f(FMath::Cos(SideAng), FMath::Sin(SideAng)) * 1800.f;
							const FBuildSpot SpotB = FBuildRules::Check(*Round, PosB, MInfo->From[1]);
							if (!SpotB.bOk) continue;
							const double DistAB = FVector::Dist2D(SpotA.Where, SpotB.Where);
							if (DistAB < MinDist || DistAB > 2150.0) continue;
							ChosenB = SpotB;
							break;
						}
						if (!ChosenB.bOk) continue;
						ATowerActor* HalfA = Round->BuildAt(SpotA, MInfo->From[0]);
						if (!HalfA) continue;
						const FBuildSpot SpotBNow = FBuildRules::Check(*Round, FVector2f(ChosenB.Where.X, ChosenB.Where.Y), MInfo->From[1]);
						ATowerActor* HalfB = SpotBNow.bOk ? Round->BuildAt(SpotBNow, MInfo->From[1]) : nullptr;
						if (!HalfB) break;
						MaxOutTower(HalfA, 0, 6, 2);
						MaxOutTower(HalfB, 0, 6, 2);
						ActiveTower = MergedTowers::Merge(*Round, *HalfA, *HalfB);
					}
				}
				if (ActiveTower)
				{
					ActiveAzimuth = PickClearAzimuth(ActiveTower->GetActorLocation(), ActiveTower->GetActorRotation().Yaw);
				}
			}
		}

		ActiveTowerType = Job.TowerType;
		ActiveTierA = Job.TierA;
		ActiveTierB = Job.TierB;
		bActiveMerged = Job.bMerged;
		bRebuilt = true;
	}

	if (!ActiveTower)
	{
		UE_LOG(LogTemp, Error, TEXT("ProofTest look: failed to build '%s'"), *Job.Id);
		StartLookJob();
		return;
	}

	if (Mode == TEXT("skins") && ActiveTower)
	{
		if (Job.ActionState == 0)
		{
			Round->Crowd()->Clear();
		}
		else
		{
			if (Job.ActionState == 1)
			{
				Round->SkipTo(1);
				Round->bEndlessHealth = true;
			}
			Round->Crowd()->Clear();
			// Spawn 8 tanky surfers on the nearest road point inside range so the tower visibly aims and shoots.
			const FVector2f Tow2(ActiveTower->GetActorLocation().X, ActiveTower->GetActorLocation().Y);
			const TArray<FRoad>& AllRoads = Round->Map().Roads;
			int32 BestRoad = 0;
			float BestAlong = 10.f;
			float BestDistSq = TNumericLimits<float>::Max();
			for (int32 RIdx = 0; RIdx < AllRoads.Num(); ++RIdx)
			{
				const FRoad& Rd = AllRoads[RIdx];
				for (float Al = 4.f; Al < Rd.Length() - 4.f; Al += 4.f)
				{
					const float DSq = FVector2f::DistSquared(Rd.At(Al), Tow2);
					if (DSq < BestDistSq) { BestDistSq = DSq; BestRoad = RIdx; BestAlong = Al; }
				}
			}
			if (AllRoads.IsValidIndex(BestRoad))
			{
				const float RoadLen = AllRoads[BestRoad].Length();
				for (int32 SIdx = 0; SIdx < 8; ++SIdx)
				{
					const float Al = FMath::Clamp(BestAlong + float(SIdx - 3) * 1.6f, 2.f, FMath::Max(RoadLen - 4.f, 3.f));
					const float Off = float((SIdx % 3) - 1) * 160.f;
					Round->Crowd()->Spawn("Surfer", BestRoad, Al, Off, 18.f, 0.01f);
				}
			}
			ActiveTower->Cooldown = (Job.ActionState == 1) ? 5.0f : 0.02f;
		}
		ActiveActionState = Job.ActionState;
		bActiveSkinWasOn = false;
	}

	// Park car behind the tower / out of shot.
	const FVector TowLoc = ActiveTower->GetActorLocation();
	const FVector BehindDir = -FRotator(0.f, ActiveAzimuth, 0.f).Vector();
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.bDrift = true;
	const FVector ParkSpot = TowLoc + BehindDir * 6000.0 + FVector(0.0, 0.0, 200.0);
	Car->PlaceAt(ParkSpot, BehindDir, 0.f);

	const float TallScale = (Job.bMerged && Job.TowerType == "WackyWalter") ? 1.25f
		: (!Job.bMerged && ((Job.TowerType == "Decoy" && Job.TierA >= 4) || Job.TierA >= 6 || Job.TierB >= 6)) ? 1.25f : 1.f;
	FVector Focus;
	ActiveCamTf = ComputeTowerCamera(TowLoc, ActiveAzimuth, Job.DistMeters, Job.bMerged, TallScale, Focus);
	if (ARoundController* Ctrl = Player()) ApplyWatchCam(Ctrl, Car, ActiveCamTf);

	const double TowTopZ = FMath::Max(ActiveTower->VisibleTopZ() - TowLoc.Z + 220.0, Job.bMerged ? 1900.0 : 1200.0);
	const FVector HalfExt = Job.bMerged ? FVector(1600.0, 1600.0, TowTopZ) : FVector(700.0, 700.0, TowTopZ);
	ActiveWorldBox = FBox(TowLoc + FVector(-HalfExt.X, -HalfExt.Y, -120.0), TowLoc + FVector(HalfExt.X, HalfExt.Y, HalfExt.Z));

	LookStage = (bRebuilt || Mode == TEXT("skins")) ? 0 : 1;
	LookFrames = 0;
	LookSettleClock = 0.f;
	if (LookStage == 1) ARoundGame::bFreezeVisuals = true;
}

void AProofTest::RequestShotCapture()
{
	bCapturePending = true;
	bCaptureReady = false;
	CapturedPixels.Reset();
	FScreenshotRequest::RequestScreenshot(OutDir / TEXT("_mem_capture.png"), false, false);
}

void AProofTest::OnShotCaptured(int32 InWidth, int32 InHeight, const TArray<FColor>& InPixels)
{
	if (!bCapturePending) return;
	CapturedW = InWidth;
	CapturedH = InHeight;
	CapturedPixels = InPixels;
	bCapturePending = false;
	bCaptureReady = true;
}

void AProofTest::TickLook(float Dt)
{
	const FLookJob& Job = LookJobs[LookJobIdx];
	if (ARoundController* Ctrl = Player()) ApplyWatchCam(Ctrl, Car, ActiveCamTf);

	if (LookStage == 0)
	{
		LookSettleClock += Dt;
		const float MinWait = (Mode == TEXT("skins"))
			? (Job.ActionState == 0 ? 0.85f : (Job.ActionState == 1 ? 0.55f : 0.40f))
			: 0.75f;
		const bool bWaitSkinPso = (Mode == TEXT("skins")) && ActiveTower && !ActiveTower->IsUsingSkin() && LookSettleClock < 40.0f;
		if (LookSettleClock >= MinWait && !bWaitSkinPso && (!ActiveTower || !ActiveTower->IsSquashing()))
		{
			bActiveSkinWasOn = ActiveTower && ActiveTower->IsUsingSkin();
			ARoundGame::bFreezeVisuals = true;
			ApplyProofOff(false);
			LookStage = 1;
			LookFrames = 0;
		}
		return;
	}

	if (LookStage == 1)
	{
		// Wait 8 frames so synced far LOD cadence (Frame % 6 == 0) fires and TSR settles on the frozen pose.
		if (++LookFrames >= 8)
		{
			RequestShotCapture();
			LookStage = 2;
		}
		return;
	}

	if (LookStage == 2)
	{
		if (!bCaptureReady) return;
		PairOnPixels = MoveTemp(CapturedPixels);
		PairOnW = CapturedW;
		PairOnH = CapturedH;
		bCaptureReady = false;

		// Flip selected perf switches OFF live on the exact same frozen frame.
		ApplyProofOff(true);
		LookStage = 3;
		LookFrames = 0;
		return;
	}

	if (LookStage == 3)
	{
		// Wait 6 frames so TSR/rendering settles cleanly after live switch flip on the frozen pose.
		if (++LookFrames >= 6)
		{
			RequestShotCapture();
			LookStage = 4;
		}
		return;
	}

	if (LookStage == 4)
	{
		if (!bCaptureReady) return;
		bCaptureReady = false;
		const FIntRect TowerRect = (Job.DistMeters <= 15 || Job.Category == TEXT("shadow"))
			? FIntRect(0, 0, PairOnW, PairOnH)
			: ProjectBoxToScreen(ActiveCamTf, 70.0, PairOnW, PairOnH, ActiveWorldBox);
		const FString Note = (Mode == TEXT("skins"))
			? FString::Printf(TEXT("%s%s"), bActiveSkinWasOn ? TEXT("skin=ACTIVE") : TEXT("skin=FALLBACK_NOT_READY"),
				Job.bCompareSkinShadows ? TEXT(" (SkinShadows ON vs OFF)") : TEXT(""))
			: FString();
		EvaluateAndSavePair(Job.Id, Job.Category, Job.DistMeters, TowerRect, PairOnPixels, CapturedPixels, PairOnW, PairOnH, Note);
		ApplyProofOff(false);
		StartLookJob();
	}
}

void AProofTest::EvaluateAndSavePair(const FString& InId, const FString& InCategory, int32 InDistMeters, const FIntRect& InTowerBox, const TArray<FColor>& InOn, const TArray<FColor>& InOff, int32 InW, int32 InH, const FString& InNote)
{
	if (InW <= 0 || InH <= 0 || InOn.Num() < InW * InH || InOff.Num() < InW * InH) return;

	double FullSum = 0.0, TowerSum = 0.0;
	int64 FullOver12 = 0, TowerOver12 = 0, TowerCount = 0;
	int32 FullMax = 0, TowerMax = 0;
	const int64 FullCount = int64(InW) * int64(InH);

	for (int32 Y = 0; Y < InH; ++Y)
	{
		const bool bInY = Y >= InTowerBox.Min.Y && Y < InTowerBox.Max.Y;
		for (int32 X = 0; X < InW; ++X)
		{
			const int32 Idx = Y * InW + X;
			const FColor& A = InOn[Idx];
			const FColor& B = InOff[Idx];
			const int32 Dr = FMath::Abs(int32(A.R) - int32(B.R));
			const int32 Dg = FMath::Abs(int32(A.G) - int32(B.G));
			const int32 Db = FMath::Abs(int32(A.B) - int32(B.B));
			const int32 DMax = FMath::Max3(Dr, Dg, Db);
			const double MeanRgb = double(Dr + Dg + Db) / 3.0;
			FullSum += MeanRgb;
			if (DMax > 12) ++FullOver12;
			if (DMax > FullMax) FullMax = DMax;
			if (bInY && X >= InTowerBox.Min.X && X < InTowerBox.Max.X)
			{
				TowerSum += MeanRgb;
				++TowerCount;
				if (DMax > 12) ++TowerOver12;
				if (DMax > TowerMax) TowerMax = DMax;
			}
		}
	}

	FLookMetric& M = LookMetrics.AddDefaulted_GetRef();
	M.Id = InId;
	M.Category = InCategory;
	M.DistMeters = InDistMeters;
	M.Width = InW;
	M.Height = InH;
	M.TowerBox = InTowerBox;
	M.FullMae = FullSum / double(FMath::Max<int64>(FullCount, 1));
	M.FullPctOver12 = 100.0 * double(FullOver12) / double(FMath::Max<int64>(FullCount, 1));
	M.FullMaxDiff = FullMax;
	M.TowerMae = TowerSum / double(FMath::Max<int64>(TowerCount, 1));
	M.TowerPctOver12 = 100.0 * double(TowerOver12) / double(FMath::Max<int64>(TowerCount, 1));
	M.TowerMaxDiff = TowerMax;
	M.Note = InNote;

	// Save the pair PNGs plus zoomed 3-panel compare sheet (OFF | ON | 6x Diff).
	SavePng(OutDir / TEXT("pairs") / (InId + TEXT("_on.png")), InW, InH, InOn);
	SavePng(OutDir / TEXT("pairs") / (InId + TEXT("_off.png")), InW, InH, InOff);

	TArray<FColor> Sheet;
	int32 SheetW = 0, SheetH = 0;
	BuildCompareSheet(InOff, InOn, InW, InH, InTowerBox, Sheet, SheetW, SheetH);
	M.bSavedCompare = SavePng(OutDir / TEXT("compare") / (InId + TEXT("_compare.png")), SheetW, SheetH, Sheet);

	UE_LOG(LogTemp, Display, TEXT("ProofTest look [%3d]: %-30s | tower >12: %6.2f%% mae=%5.2f max=%3d | full >12: %5.2f%% mae=%5.2f%s%s"),
		LookMetrics.Num(), *InId, M.TowerPctOver12, M.TowerMae, M.TowerMaxDiff, M.FullPctOver12, M.FullMae,
		InNote.IsEmpty() ? TEXT("") : TEXT(" | "), *InNote);
}

// ---- Sleeping towers 180-deg whip-pan check

void AProofTest::BeginPanPhase()
{
	bInPan = true;
	PanPass = 0;
	PanOnFrames.Reset();
	PanOffFrames.Reset();
	SetupPanScene(false);
}

void AProofTest::SetupPanScene(bool bPerfOff)
{
	ARoundGame::bFreezeVisuals = false;
	ApplyProofOff(bPerfOff);
	FMath::SRandInit(TestSeed);
	FMath::RandInit(TestSeed);

	ARoundGame::Mode = "Normal";
	Round->SetDifficulty("Hard");
	Round->Restart();
	Round->bEndlessHealth = true;
	ALootField::StaySeconds = 0.1f;
	Round->Xp = 50000000;
	FMerged::bAnyRound = true;
	FMerged::bFree = false;
	Round->SkipTo(FMath::Min(8, Round->WaveCount()));

	// Pick a cluster of 8 towers around the closest sites to the tank so all stand in front of PanFrontCam.
	const FVector2f TankPos = Round->Map().Tank;
	const float TankZ = Round->Crowd()->Ground(TankPos, 3000.f);
	const TArray<FTowerSite>& Sites = Round->Map().Sites;
	TArray<int32> Order;
	for (int32 Idx = 0; Idx < Round->Map().OwnSites; ++Idx) Order.Add(Idx);
	Order.Sort([&Sites, TankPos](int32 A, int32 B)
	{
		return FVector2f::DistSquared(FVector2f(Sites[A].Where.X, Sites[A].Where.Y), TankPos)
			 < FVector2f::DistSquared(FVector2f(Sites[B].Where.X, Sites[B].Where.Y), TankPos);
	});

	static const FName PanTypes[] = { "WaterCannon", "GiantFan", "LightningTower", "Freezer", "Lighthouse", "Whirlpool", "Decoy", "Signpost" };
	FVector SumLoc = FVector::ZeroVector;
	int32 BuiltCount = 0;
	FBox ClusterBox(ForceInit);
	for (int32 K = 0; K < Order.Num() && BuiltCount < 8; ++K)
	{
		const int32 SiteIdx = Order[K];
		FName Kind = PanTypes[BuiltCount % UE_ARRAY_COUNT(PanTypes)];
		if (!Round->CanBuild(SiteIdx, Kind)) Kind = PanTypes[BuiltCount % 4];
		if (!Round->CanBuild(SiteIdx, Kind)) continue;
		ATowerActor* Built = Round->Build(SiteIdx, Kind);
		if (!Built) continue;
		MaxOutTower(Built, BuiltCount % 2, 6, 2);
		SumLoc += Built->GetActorLocation();
		ClusterBox += Built->GetActorLocation() + FVector(-1400.0, -1400.0, 0.0);
		ClusterBox += Built->GetActorLocation() + FVector(1400.0, 1400.0, 2400.0);
		++BuiltCount;
	}
	Round->LinkTowers();
	const FVector ClusterMid = BuiltCount > 0 ? (SumLoc / double(BuiltCount)) : FVector(TankPos.X, TankPos.Y, TankZ);
	PanWorldBox = ClusterBox.IsValid ? ClusterBox : FBox(ClusterMid - FVector(3000.0), ClusterMid + FVector(3000.0));

	// Spawn 45 deterministic surfers near the cluster so every tower aims, spins and fires while asleep.
	FRandomStream LocalDice(TestSeed + 99);
	const TArray<FRoad>& Roads = Round->Map().Roads;
	if (Roads.Num() > 0)
	{
		for (int32 SIdx = 0; SIdx < 45; ++SIdx)
		{
			const int32 RIdx = SIdx % Roads.Num();
			const FRoad& Rd = Roads[RIdx];
			const float Along = FMath::Clamp(Rd.Length() * (0.45f + 0.45f * float(SIdx % 10) / 10.f), 5.f, FMath::Max(Rd.Length() - 10.f, 6.f));
			Round->Crowd()->Spawn("Surfer", RIdx, Along, float(LocalDice.FRandRange(-350.f, 350.f)), 6.f, 1.f);
		}
	}

	// Park car well behind the camera so it never obscures the whip-pan.
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.bDrift = true;
	const FVector EyePos = ClusterMid + FVector(0.0, -6800.0, 3200.0);
	Car->PlaceAt(EyePos + FVector(0.0, -3500.0, 0.0), FVector(0.0, -1.0, 0.0), 0.f);

	const FVector LookFront = ClusterMid + FVector(0.0, 0.0, 900.0);
	const FVector LookBack = EyePos + FVector(0.0, -4000.0, -400.0);
	PanFrontCam = FTransform((LookFront - EyePos).Rotation(), EyePos);
	PanBackCam = FTransform((LookBack - EyePos).Rotation(), EyePos);

	if (ARoundController* Ctrl = Player())
	{
		if (Ctrl->Screens()) Ctrl->Screens()->SetVisibility(EVisibility::Hidden);
		ApplyWatchCam(Ctrl, Car, PanBackCam);
	}

	PanFrame = 0;
	PanShotIdx = 0;
	UE_LOG(LogTemp, Display, TEXT("ProofTest pan: pass %s started (%d towers in cluster)"), bPerfOff ? TEXT("OFF") : TEXT("ON"), BuiltCount);
}

void AProofTest::TickPan(float Dt)
{
	if (bCapturePending)
	{
		ARoundGame::bFreezeVisuals = true;
		return;
	}
	ARoundGame::bFreezeVisuals = false;
	if (bCaptureReady)
	{
		bCaptureReady = false;
		PanImgW = CapturedW;
		PanImgH = CapturedH;
		if (PanPass == 0) PanOnFrames.Add(MoveTemp(CapturedPixels));
		else PanOffFrames.Add(MoveTemp(CapturedPixels));
		++PanShotIdx;
		if (PanShotIdx >= 6)
		{
			if (PanPass == 0)
			{
				PanPass = 1;
				SetupPanScene(true);
				return;
			}
			// Compare all 6 post-snap frames (ON vs OFF).
			const int32 NumPan = FMath::Min(PanOnFrames.Num(), PanOffFrames.Num());
			const FIntRect Box = ProjectBoxToScreen(PanFrontCam, 70.0, PanImgW, PanImgH, PanWorldBox);
			for (int32 FIdx = 0; FIdx < NumPan; ++FIdx)
			{
				const FString Note = FString::Printf(TEXT("post-snap frame %d (culled_before_snap=%d)"), FIdx, PanCulledBeforeSnap);
				EvaluateAndSavePair(FString::Printf(TEXT("Pan_180_f%d"), FIdx), TEXT("pan"), 68, Box, PanOnFrames[FIdx], PanOffFrames[FIdx], PanImgW, PanImgH, Note);
			}
			bInPan = false;
			if (bWantCut) BeginCutPhase();
			else FinishLook();
			return;
		}
	}

	constexpr int32 BackFrames = 90; // 1.5 s at 60 fps looking away so all towers enter 0 Hz sleep.
	if (PanFrame < BackFrames)
	{
		if (ARoundController* Ctrl = Player()) ApplyWatchCam(Ctrl, Car, PanBackCam);
		if (PanFrame == BackFrames - 1 && PanPass == 0)
		{
			int32 Culled = 0;
			for (const ATowerActor* Tow : Round->AllTowers()) if (Tow && Tow->IsVisualCulled()) ++Culled;
			PanCulledBeforeSnap = Culled;
			UE_LOG(LogTemp, Display, TEXT("ProofTest pan: frame %d before snap, culled towers = %d/%d"), PanFrame, Culled, Round->AllTowers().Num());
		}
		++PanFrame;
		return;
	}

	// Instant 180-deg snap directly onto the sleeping tower cluster: capture 6 consecutive live frames (f0..f5).
	if (ARoundController* Ctrl = Player()) ApplyWatchCam(Ctrl, Car, PanFrontCam);
	RequestShotCapture();
	++PanFrame;
}

// ---- Real car-camera 180-deg PlaceAt cut check (reproduces PR 255 #3: stale pre-physics FViewCull cache + car cut)

void AProofTest::BeginCutPhase()
{
	bInCut = true;
	CutPass = 0;
	CutOnFrames.Reset();
	CutOffFrames.Reset();
	SetupCutScene(false);
}

void AProofTest::SetupCutScene(bool bPerfOff)
{
	ARoundGame::bFreezeVisuals = false;
	ApplyProofOff(bPerfOff);
	FMath::SRandInit(TestSeed);
	FMath::RandInit(TestSeed);

	ARoundGame::Mode = "Normal";
	Round->SetDifficulty("Hard");
	Round->Restart();
	Round->bEndlessHealth = true;
	ALootField::StaySeconds = 0.1f;
	Round->Xp = 50000000;
	FMerged::bAnyRound = true;
	FMerged::bFree = false;
	Round->SkipTo(FMath::Min(8, Round->WaveCount()));

	const FVector2f TankPos = Round->Map().Tank;
	const float TankZ = Round->Crowd()->Ground(TankPos, 3000.f);
	const TArray<FTowerSite>& Sites = Round->Map().Sites;
	TArray<int32> Order;
	for (int32 Idx = 0; Idx < Round->Map().OwnSites; ++Idx) Order.Add(Idx);
	Order.Sort([&Sites, TankPos](int32 A, int32 B)
	{
		return FVector2f::DistSquared(FVector2f(Sites[A].Where.X, Sites[A].Where.Y), TankPos)
			 < FVector2f::DistSquared(FVector2f(Sites[B].Where.X, Sites[B].Where.Y), TankPos);
	});

	static const FName CutTypes[] = { "WaterCannon", "GiantFan", "LightningTower", "Freezer", "Lighthouse", "Whirlpool", "Decoy", "Signpost" };
	FVector SumLoc = FVector::ZeroVector;
	int32 BuiltCount = 0;
	FBox ClusterBox(ForceInit);
	for (int32 K = 0; K < Order.Num() && BuiltCount < 8; ++K)
	{
		const int32 SiteIdx = Order[K];
		FName Kind = CutTypes[BuiltCount % UE_ARRAY_COUNT(CutTypes)];
		if (!Round->CanBuild(SiteIdx, Kind)) Kind = CutTypes[BuiltCount % 4];
		if (!Round->CanBuild(SiteIdx, Kind)) continue;
		ATowerActor* Built = Round->Build(SiteIdx, Kind);
		if (!Built) continue;
		MaxOutTower(Built, BuiltCount % 2, 6, 2);
		SumLoc += Built->GetActorLocation();
		ClusterBox += Built->GetActorLocation() + FVector(-1400.0, -1400.0, 0.0);
		ClusterBox += Built->GetActorLocation() + FVector(1400.0, 1400.0, 2400.0);
		++BuiltCount;
	}
	Round->LinkTowers();
	const FVector ClusterMid = BuiltCount > 0 ? (SumLoc / double(BuiltCount)) : FVector(TankPos.X, TankPos.Y, TankZ);
	CutWorldBox = ClusterBox.IsValid ? ClusterBox : FBox(ClusterMid - FVector(3000.0), ClusterMid + FVector(3000.0));

	// Spawn 60 deterministic surfers along the roads near the tank/cluster so surfers fill the cut view alongside the sleeping towers.
	FRandomStream LocalDice(TestSeed + 199);
	const TArray<FRoad>& Roads = Round->Map().Roads;
	if (Roads.Num() > 0)
	{
		for (int32 SIdx = 0; SIdx < 60; ++SIdx)
		{
			const int32 RIdx = SIdx % Roads.Num();
			const FRoad& Rd = Roads[RIdx];
			const float Along = FMath::Clamp(Rd.Length() * (0.55f + 0.40f * float(SIdx % 12) / 12.f), 5.f, FMath::Max(Rd.Length() - 10.f, 6.f));
			Round->Crowd()->Spawn("Surfer", RIdx, Along, float(LocalDice.FRandRange(-350.f, 350.f)), 6.f, 1.f);
		}
	}

	// Real car chase camera: clear Watch override, park facing 180 deg away from the cluster/surfers.
	CutCarPos = ClusterMid + FVector(0.0, -5200.0, 250.0);
	CutBackDir = FVector(0.0, -1.0, 0.0);
	CutFrontDir = FVector(0.0, 1.0, 0.0);
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.bDrift = true;
	Car->PlaceAt(CutCarPos, CutBackDir, 0.f, true);

	if (ARoundController* Ctrl = Player())
	{
		if (Ctrl->Screens()) Ctrl->Screens()->SetVisibility(EVisibility::Hidden);
		Ctrl->Watch.Reset();
		Ctrl->SetViewTarget(Car);
	}

	CutFrame = 0;
	CutShotIdx = 0;
	UE_LOG(LogTemp, Display, TEXT("ProofTest cut: pass %s started (%d towers, %d surfers, car chase camera)"),
		bPerfOff ? TEXT("OFF") : TEXT("ON"), BuiltCount, Round->Crowd()->Alive());
}

void AProofTest::TickCut(float Dt)
{
	if (bCapturePending)
	{
		ARoundGame::bFreezeVisuals = true;
		return;
	}
	ARoundGame::bFreezeVisuals = false;
	if (bCaptureReady)
	{
		bCaptureReady = false;
		CutImgW = CapturedW;
		CutImgH = CapturedH;
		if (CutShotIdx == 0)
		{
			const FViewCull& SnapNow = FViewCull::Current(GetWorld());
			const FTransform CarCam = Car->CameraPlace();
			const double DistErr = SnapNow.bHasCamera ? FVector::Dist(SnapNow.Eye, CarCam.GetLocation()) : -1.0;
			const double AngErr = SnapNow.bHasCamera ? FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(SnapNow.Forward, CarCam.GetUnitAxis(EAxis::X)), -1.0, 1.0))) : -1.0;
			UE_LOG(LogTemp, Display, TEXT("ProofTest cut: pass %s f0 camera check | bCutSafe=%d bCameraCut=%d dist_err=%.1f cm ang_err=%.2f deg"),
				CutPass == 0 ? TEXT("ON") : TEXT("OFF"), FViewCull::bCutSafe ? 1 : 0, SnapNow.bCameraCut ? 1 : 0, DistErr, AngErr);
		}
		if (CutPass == 0) CutOnFrames.Add(MoveTemp(CapturedPixels));
		else CutOffFrames.Add(MoveTemp(CapturedPixels));
		++CutShotIdx;
		if (CutShotIdx >= 3)
		{
			if (CutPass == 0)
			{
				CutPass = 1;
				SetupCutScene(true);
				return;
			}
			const int32 NumCut = FMath::Min(CutOnFrames.Num(), CutOffFrames.Num());
			const FTransform CarCam = Car->CameraPlace();
			const FIntRect Box = ProjectBoxToScreen(CarCam, double(Car->CameraFov()), CutImgW, CutImgH, CutWorldBox);
			for (int32 FIdx = 0; FIdx < NumCut; ++FIdx)
			{
				const FString Note = FString::Printf(TEXT("car PlaceAt 180-deg cut frame %d (culled_before_snap=%d)"), FIdx, CutCulledBeforeSnap);
				EvaluateAndSavePair(FString::Printf(TEXT("CarCut_180_f%d"), FIdx), TEXT("cut"), 52, Box, CutOnFrames[FIdx], CutOffFrames[FIdx], CutImgW, CutImgH, Note);
			}
			bInCut = false;
			FinishLook();
			return;
		}
	}

	constexpr int32 BackFrames = 90;
	if (CutFrame < BackFrames)
	{
		if (ARoundController* Ctrl = Player())
		{
			Ctrl->Watch.Reset();
			if (Ctrl->GetViewTarget() != Car) Ctrl->SetViewTarget(Car);
		}
		if (CutFrame == BackFrames - 1 && CutPass == 0)
		{
			int32 Culled = 0;
			for (const ATowerActor* Tow : Round->AllTowers()) if (Tow && Tow->IsVisualCulled()) ++Culled;
			CutCulledBeforeSnap = Culled;
			UE_LOG(LogTemp, Display, TEXT("ProofTest cut: frame %d before PlaceAt cut, culled towers = %d/%d"), CutFrame, Culled, Round->AllTowers().Num());
		}
		++CutFrame;
		return;
	}

	if (CutFrame == BackFrames)
	{
		// Deliberately prime FViewCull in TG_PrePhysics before BuggyPawn::Tick moves the camera (reproduces AGeyser / PR 255 #3 stale cache).
		(void)FViewCull::Current(GetWorld());
		Car->PlaceAt(CutCarPos, CutFrontDir, 0.f, true);
	}
	RequestShotCapture();
	++CutFrame;
}

void AProofTest::FinishLook()
{
	ARoundGame::bFreezeVisuals = false;
	ApplyProofOff(false);

	// Sort worst-first by TowerPctOver12, then TowerMae, then FullMae.
	LookMetrics.Sort([](const FLookMetric& A, const FLookMetric& B)
	{
		if (!FMath::IsNearlyEqual(A.TowerPctOver12, B.TowerPctOver12, 1e-4)) return A.TowerPctOver12 > B.TowerPctOver12;
		if (!FMath::IsNearlyEqual(A.TowerMae, B.TowerMae, 1e-4)) return A.TowerMae > B.TowerMae;
		return A.FullMae > B.FullMae;
	});

	// Copy Top 50 worst compare sheets + all pan sheets into worst/ with rank prefix for fast Opus review.
	const int32 TopN = FMath::Min(LookMetrics.Num(), 50);
	for (int32 Idx = 0; Idx < LookMetrics.Num(); ++Idx)
	{
		const FLookMetric& M = LookMetrics[Idx];
		if (!M.bSavedCompare) continue;
		if (Idx < TopN || M.Category == TEXT("pan") || M.Category == TEXT("shadow") || M.Category == TEXT("cut"))
		{
			const FString Src = OutDir / TEXT("compare") / (M.Id + TEXT("_compare.png"));
			const FString Dst = OutDir / TEXT("worst") / FString::Printf(TEXT("%03d_%s_compare.png"), Idx + 1, *M.Id);
			IFileManager::Get().Copy(*Dst, *Src);
		}
	}

	// Write sorted summary.txt
	TArray<FString> TxtLines;
	TxtLines.Add(FString::Printf(TEXT("ProofTest look (tag=%s, pairs=%d, pan_culled_before_snap=%d)"), *Tag, LookMetrics.Num(), PanCulledBeforeSnap));
	TxtLines.Add(TEXT("rank | id                             | cat    | dist | tower%>12 | tower_mae | tower_max | full%>12 | full_mae | note"));
	TxtLines.Add(TEXT("-----+--------------------------------+--------+------+-----------+-----------+-----------+----------+----------+-----"));
	for (int32 Idx = 0; Idx < LookMetrics.Num(); ++Idx)
	{
		const FLookMetric& M = LookMetrics[Idx];
		TxtLines.Add(FString::Printf(TEXT("%4d | %-30s | %-6s | %3dm | %8.3f%% | %9.3f | %9d | %7.3f%% | %8.3f | %s"),
			Idx + 1, *M.Id, *M.Category, M.DistMeters, M.TowerPctOver12, M.TowerMae, M.TowerMaxDiff, M.FullPctOver12, M.FullMae, *M.Note));
	}
	FFileHelper::SaveStringArrayToFile(TxtLines, *(OutDir / TEXT("look-summary.txt")));

	// Write summary.json
	const TSharedPtr<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("tag"), Tag);
	Root->SetNumberField(TEXT("pair_count"), LookMetrics.Num());
	Root->SetNumberField(TEXT("pan_culled_before_snap"), PanCulledBeforeSnap);
	TArray<TSharedPtr<FJsonValue>> Arr;
	for (int32 Idx = 0; Idx < LookMetrics.Num(); ++Idx)
	{
		const FLookMetric& M = LookMetrics[Idx];
		const TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("rank"), Idx + 1);
		O->SetStringField(TEXT("id"), M.Id);
		O->SetStringField(TEXT("category"), M.Category);
		O->SetNumberField(TEXT("dist_m"), M.DistMeters);
		O->SetNumberField(TEXT("tower_pct_over_12"), Round3(M.TowerPctOver12));
		O->SetNumberField(TEXT("tower_mae"), Round3(M.TowerMae));
		O->SetNumberField(TEXT("tower_max_diff"), M.TowerMaxDiff);
		O->SetNumberField(TEXT("full_pct_over_12"), Round3(M.FullPctOver12));
		O->SetNumberField(TEXT("full_mae"), Round3(M.FullMae));
		O->SetNumberField(TEXT("full_max_diff"), M.FullMaxDiff);
		O->SetStringField(TEXT("note"), M.Note);
		O->SetStringField(TEXT("on_png"), FString::Printf(TEXT("pairs/%s_on.png"), *M.Id));
		O->SetStringField(TEXT("off_png"), FString::Printf(TEXT("pairs/%s_off.png"), *M.Id));
		O->SetStringField(TEXT("compare_png"), FString::Printf(TEXT("compare/%s_compare.png"), *M.Id));
		Arr.Add(MakeShared<FJsonValueObject>(O));
	}
	Root->SetArrayField(TEXT("pairs"), Arr);
	FString JsonStr;
	FJsonSerializer::Serialize(Root.ToSharedRef(), TJsonWriterFactory<>::Create(&JsonStr));
	FFileHelper::SaveStringToFile(JsonStr, *(OutDir / TEXT("look-summary.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	// Write visual contact sheet index.html sorted worst-first (Top 60 + all pan frames).
	FString Html = TEXT("<!doctype html><html><head><meta charset='utf-8'><title>ProofTest Look Sheet</title>"
		"<style>body{font-family:sans-serif;background:#111;color:#eee;margin:20px} .card{border:1px solid #333;padding:10px;margin:12px 0;background:#1b1b1b} "
		"img{max-width:100%;image-rendering:auto} .meta{font-family:monospace;margin-bottom:6px}</style></head><body>");
	Html += FString::Printf(TEXT("<h1>ProofTest Look Sheet (%s) — %d pairs sorted worst-first (Left: OFF, Middle: ON, Right: 6x Diff)</h1>"), *Tag, LookMetrics.Num());
	for (int32 Idx = 0; Idx < LookMetrics.Num(); ++Idx)
	{
		const FLookMetric& M = LookMetrics[Idx];
		if (Idx >= 60 && M.Category != TEXT("pan") && M.Category != TEXT("shadow")) continue;
		Html += FString::Printf(TEXT("<div class='card'><div class='meta'>#%d <b>%s</b> [%s, %dm] — tower &gt;12: <b>%.3f%%</b>, tower MAE: %.3f, max: %d | full &gt;12: %.3f%%, full MAE: %.3f %s</div>"
			"<img src='compare/%s_compare.png'></div>\n"),
			Idx + 1, *M.Id, *M.Category, M.DistMeters, M.TowerPctOver12, M.TowerMae, M.TowerMaxDiff, M.FullPctOver12, M.FullMae, *M.Note, *M.Id);
	}
	Html += TEXT("</body></html>\n");
	FFileHelper::SaveStringToFile(Html, *(OutDir / TEXT("index.html")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	UE_LOG(LogTemp, Display, TEXT("ProofTest look: DONE (%d pairs). Top 10 worst:"), LookMetrics.Num());
	for (int32 Idx = 0; Idx < FMath::Min(LookMetrics.Num(), 10); ++Idx)
	{
		const FLookMetric& M = LookMetrics[Idx];
		UE_LOG(LogTemp, Display, TEXT("  #%2d %-30s | tower>12=%.3f%% mae=%.3f max=%d | full_mae=%.3f %s"),
			Idx + 1, *M.Id, M.TowerPctOver12, M.TowerMae, M.TowerMaxDiff, M.FullMae, *M.Note);
	}
	FinishAndExit();
}

void AProofTest::TickHeights()
{
	if (++HeightWaitFrames < 3) return;
	FHeightSession& HS = HeightSession();
	if (!HS.Maps.IsValidIndex(HS.MapIndex))
	{
		FinishHeights();
		return;
	}
	const FName WantMap = HS.Maps[HS.MapIndex];
	const FName CurMap = ADriveMap::NameOf(GetWorld());
	if (CurMap != WantMap)
	{
		if (ADriveMap::Exists(WantMap) && ADriveMap::Travel(GetWorld(), WantMap, true))
		{
			SetActorTickEnabled(false);
			return;
		}
		UE_LOG(LogTemp, Warning, TEXT("ProofTest heights: map '%s' not found, skipping"), *WantMap.ToString());
		++HS.MapIndex;
		return;
	}

	if (HS.PlaneWait >= 0)
	{
		// Flight 9 only stops the car. If the round's map took its surface for ground, people drop 4 m from one square metre to the next.
		if (--HS.PlaneWait > 0) return;
		HS.PlaneWait = -1;
		const FMapZone* Stop = FMapTables::Zone(WantMap, "PlaneStop");
		if (Stop && Round && HS.Reports.Num())
		{
			FHeightCache::FTestReport& Last = HS.Reports.Last();
			Last.PlaneRaisedCells = Round->GroundHeights().CountRaised(GetWorld(), Stop->At, 5000.f, 50.f, Last.PlaneMostCm);
			UE_LOG(LogTemp, Display, TEXT("ProofTest heights [%s]: with Flight 9 on the runway, %d cells within 50 m are more than 50 cm above the real ground (at most %.0f cm). It must be 0."), *WantMap.ToString(), Last.PlaneRaisedCells, Last.PlaneMostCm);
		}
		NextHeightMap();
		return;
	}

	const FHeightCache::FTestReport Rep = FHeightCache::RunAccuracyTest(GetWorld(), Round, HS.RandomPerMap, TestSeed + HS.MapIndex);
	UE_LOG(LogTemp, Display, TEXT("ProofTest heights [%s]: from the grid %d, over5cm=%d (on roads %d, worst %.0fcm), within the tank's ring %d (must be 0)"),
		*Rep.MapName.ToString(), Rep.SeedsChecked, Rep.SeedsOver5Cm, Rep.SeedsOver5CmOnRoads, Rep.SeedWorstCm, Rep.SeedsNearTank);
	UE_LOG(LogTemp, Display, TEXT("ProofTest heights [%s]: spots=%d seeded=%d (%.1f%%) over5cm=%d max=%.2fcm p99=%.2fcm | vs_oldcrowd over5cm=%d max=%.2fcm | splash=%d over5cm=%d max=%.2fcm | mem=%.2fMB (multi=%d sparse=%d)"),
		*Rep.MapName.ToString(), Rep.TotalSpots, Rep.SeededHits,
		Rep.TotalSpots > 0 ? 100.0 * double(Rep.SeededHits) / double(Rep.TotalSpots) : 0.0,
		Rep.Over5Cm, Rep.MaxDiffCm, Rep.P99DiffCm,
		Rep.CrowdOver5Cm, Rep.CrowdMaxDiffCm,
		Rep.SplashSpots, Rep.SplashOver5Cm, Rep.SplashMaxDiffCm,
		double(Rep.CacheStats.Bytes) / (1024.0 * 1024.0), Rep.CacheStats.MultiCells, Rep.CacheStats.SparseCellCount);
	// The camera looks through big decoration without a wall. Whoever looks for the ground must not find it: the Dam's landing pads once stood 18 cm above the road that way.
	for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
	{
		if (It->GetWorld() != GetWorld() || !UInTheWay::IsLight(*It) || It->GetCollisionObjectType() != ECC_WorldStatic) continue;
		++HS.LooseGround;
		UE_LOG(LogTemp, Warning, TEXT("ProofTest heights [%s]: %s has no wall, but counts as ground"), *Rep.MapName.ToString(), *(Cast<UStaticMeshComponent>(*It) ? GetNameSafe(Cast<UStaticMeshComponent>(*It)->GetStaticMesh()) : It->GetName()));
	}
	for (const FHeightCache::FDiffRecord& D : Rep.WorstDiffs)
	{
		UE_LOG(LogTemp, Warning, TEXT("  DIFF>5cm [%s] %-18s at (%.0f, %.0f) fromZ=%.0f: old=%.1f new=%.1f diff=%.1fcm seeded=%d"),
			*Rep.MapName.ToString(), *D.Category, D.At.X, D.At.Y, D.FromZ, D.OldZ, D.NewZ, D.DiffCm, D.bSeeded ? 1 : 0);
	}
	HS.Reports.Add(Rep);

	// The airport's plane comes in wave 21 and stays. A second of pictures lets it arrive.
	if (Round && FMapTables::Zone(WantMap, "PlaneStop"))
	{
		Round->SkipTo(22);
		HS.PlaneWait = 60;
		return;
	}
	NextHeightMap();
}

void AProofTest::NextHeightMap()
{
	FHeightSession& HS = HeightSession();
	++HS.MapIndex;
	if (HS.MapIndex < HS.Maps.Num())
	{
		const FName NextMap = HS.Maps[HS.MapIndex];
		if (ADriveMap::Exists(NextMap) && ADriveMap::Travel(GetWorld(), NextMap, true))
		{
			SetActorTickEnabled(false);
			return;
		}
	}
	FinishHeights();
}

void AProofTest::FinishHeights()
{
	FHeightSession& HS = HeightSession();
	TArray<FString> TxtLines;
	TxtLines.Add(FString::Printf(TEXT("ProofTest heights (tag=%s, maps=%d, seed=%d)"), *Tag, HS.Reports.Num(), TestSeed));
	TxtLines.Add(TEXT("map        | spots | seeded% | over5cm | max_cm | p99_cm | oldcrowd>5 | splash>5 | mem_MB | multi | sparse"));
	TxtLines.Add(TEXT("-----------+-------+---------+---------+--------+--------+------------+----------+--------+-------+-------"));
	int32 TotalNearTank = 0, TotalPlane = 0, TotalSeedRoads = 0;

	const TSharedPtr<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("tag"), Tag);
	Root->SetNumberField(TEXT("seed"), TestSeed);
	TArray<TSharedPtr<FJsonValue>> MapArr;
	int32 TotalOver5 = 0;

	for (const FHeightCache::FTestReport& Rep : HS.Reports)
	{
		TotalOver5 += Rep.Over5Cm;
		const double SeedPct = Rep.TotalSpots > 0 ? 100.0 * double(Rep.SeededHits) / double(Rep.TotalSpots) : 0.0;
		const double MemMb = double(Rep.CacheStats.Bytes) / (1024.0 * 1024.0);
		TxtLines.Add(FString::Printf(TEXT("%-10s | %5d | %6.1f%% | %7d | %6.2f | %6.2f | %10d | %8d | %6.2f | %5d | %6d"),
			*Rep.MapName.ToString(), Rep.TotalSpots, SeedPct, Rep.Over5Cm, Rep.MaxDiffCm, Rep.P99DiffCm,
			Rep.CrowdOver5Cm, Rep.SplashOver5Cm, MemMb, Rep.CacheStats.MultiCells, Rep.CacheStats.SparseCellCount));
		TotalNearTank += Rep.SeedsNearTank; TotalPlane += FMath::Max(Rep.PlaneRaisedCells, 0); TotalSeedRoads += Rep.SeedsOver5CmOnRoads;
		TxtLines.Add(FString::Printf(TEXT("   from the grid: %d cells, %d over 5 cm (%d on roads, worst %.0f cm), %d within the tank's ring (must be 0)"), Rep.SeedsChecked, Rep.SeedsOver5Cm, Rep.SeedsOver5CmOnRoads, Rep.SeedWorstCm, Rep.SeedsNearTank));
		if (Rep.PlaneRaisedCells >= 0) TxtLines.Add(FString::Printf(TEXT("   Flight 9 on the runway: %d cells took the plane for ground, at most %.0f cm (must be 0)"), Rep.PlaneRaisedCells, Rep.PlaneMostCm));
		for (const FHeightCache::FDiffRecord& D : Rep.WorstDiffs)
		{
			TxtLines.Add(FString::Printf(TEXT("   >5cm %-18s (%.0f, %.0f) fromZ=%.0f old=%.1f new=%.1f diff=%.1fcm seeded=%d"),
				*D.Category, D.At.X, D.At.Y, D.FromZ, D.OldZ, D.NewZ, D.DiffCm, D.bSeeded ? 1 : 0));
		}

		const TSharedPtr<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetStringField(TEXT("map"), Rep.MapName.ToString());
		Obj->SetNumberField(TEXT("total_spots"), Rep.TotalSpots);
		Obj->SetNumberField(TEXT("seeded_hits"), Rep.SeededHits);
		Obj->SetNumberField(TEXT("over_5cm"), Rep.Over5Cm);
		Obj->SetNumberField(TEXT("max_diff_cm"), Round2(Rep.MaxDiffCm));
		Obj->SetNumberField(TEXT("p99_diff_cm"), Round2(Rep.P99DiffCm));
		Obj->SetNumberField(TEXT("crowd_spots"), Rep.CrowdSpots);
		Obj->SetNumberField(TEXT("crowd_over_5cm"), Rep.CrowdOver5Cm);
		Obj->SetNumberField(TEXT("crowd_max_diff_cm"), Round2(Rep.CrowdMaxDiffCm));
		Obj->SetNumberField(TEXT("splash_spots"), Rep.SplashSpots);
		Obj->SetNumberField(TEXT("splash_over_5cm"), Rep.SplashOver5Cm);
		Obj->SetNumberField(TEXT("splash_max_diff_cm"), Round2(Rep.SplashMaxDiffCm));
		Obj->SetNumberField(TEXT("seeds_checked"), Rep.SeedsChecked);
		Obj->SetNumberField(TEXT("seeds_over_5cm"), Rep.SeedsOver5Cm);
		Obj->SetNumberField(TEXT("seeds_over_5cm_on_roads"), Rep.SeedsOver5CmOnRoads);
		Obj->SetNumberField(TEXT("seeds_worst_cm"), Round2(Rep.SeedWorstCm));
		Obj->SetNumberField(TEXT("seeds_near_tank"), Rep.SeedsNearTank);
		Obj->SetNumberField(TEXT("plane_raised_cells"), Rep.PlaneRaisedCells);
		Obj->SetNumberField(TEXT("plane_most_cm"), Round2(Rep.PlaneMostCm));
		Obj->SetNumberField(TEXT("memory_mb"), Round3(MemMb));
		Obj->SetNumberField(TEXT("base_cells"), Rep.CacheStats.BaseCells);
		Obj->SetNumberField(TEXT("seeded_cells"), Rep.CacheStats.SeededCells);
		Obj->SetNumberField(TEXT("multi_cells"), Rep.CacheStats.MultiCells);
		Obj->SetNumberField(TEXT("sparse_cells"), Rep.CacheStats.SparseCellCount);
		TArray<TSharedPtr<FJsonValue>> DiffArr;
		for (const FHeightCache::FDiffRecord& D : Rep.WorstDiffs)
		{
			const TSharedPtr<FJsonObject> DO = MakeShared<FJsonObject>();
			DO->SetStringField(TEXT("category"), D.Category);
			DO->SetNumberField(TEXT("x"), Round2(D.At.X));
			DO->SetNumberField(TEXT("y"), Round2(D.At.Y));
			DO->SetNumberField(TEXT("from_z"), Round2(D.FromZ));
			DO->SetNumberField(TEXT("old_z"), Round2(D.OldZ));
			DO->SetNumberField(TEXT("new_z"), Round2(D.NewZ));
			DO->SetNumberField(TEXT("diff_cm"), Round2(D.DiffCm));
			DO->SetBoolField(TEXT("seeded"), D.bSeeded);
			DiffArr.Add(MakeShared<FJsonValueObject>(DO));
		}
		Obj->SetArrayField(TEXT("diffs_over_5cm"), DiffArr);
		MapArr.Add(MakeShared<FJsonValueObject>(Obj));
	}

	Root->SetNumberField(TEXT("total_over_5cm"), TotalOver5);
	Root->SetNumberField(TEXT("total_seeds_near_tank"), TotalNearTank);
	Root->SetNumberField(TEXT("total_seeds_over_5cm_on_roads"), TotalSeedRoads);
	Root->SetNumberField(TEXT("total_plane_raised_cells"), TotalPlane);
	Root->SetNumberField(TEXT("total_decoration_as_ground"), HS.LooseGround);
	TxtLines.Add(FString::Printf(TEXT("Must all be 0: cells from the grid within the tank's ring %d, cells from the grid over 5 cm on roads %d, cells that took Flight 9 for ground %d, decoration without a wall that counts as ground %d"), TotalNearTank, TotalSeedRoads, TotalPlane, HS.LooseGround));
	Root->SetArrayField(TEXT("maps"), MapArr);
	FFileHelper::SaveStringArrayToFile(TxtLines, *(OutDir / TEXT("heights-summary.txt")));
	FString JsonStr;
	FJsonSerializer::Serialize(Root.ToSharedRef(), TJsonWriterFactory<>::Create(&JsonStr));
	FFileHelper::SaveStringToFile(JsonStr, *(OutDir / TEXT("heights-summary.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	UE_LOG(LogTemp, Display, TEXT("ProofTest heights: DONE (%d maps, total_over_5cm=%d, near_tank=%d, grid_over_5cm_on_roads=%d, plane=%d, decoration_as_ground=%d). Report: %s"),
		HS.Reports.Num(), TotalOver5, TotalNearTank, TotalSeedRoads, TotalPlane, HS.LooseGround, *(OutDir / TEXT("heights-summary.txt")));
	HS.bInitialized = false;
	FinishAndExit();
}
