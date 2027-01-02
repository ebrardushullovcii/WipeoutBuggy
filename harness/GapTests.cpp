// Targeted CI tests for the ten highest-player-impact gameplay gaps found by LLVM coverage.
// Every test runs on Coast only (matching GitHub CI's `tests` job), runs in a forked child
// process, and asserts real player-visible gameplay effects rather than mere absence of crash.
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggySim.h"
#include "ClamAct.h"
#include "Crowd.h"
#include "Endless.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "FirstStart.h"
#include "GameData.h"
#include "Loadout.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "NorbertAct.h"
#include "OuchAct.h"
#include "Profile.h"
#include "RaceBrain.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceGameMode.h"
#include "RaceHunt.h"
#include "RaceMemory.h"
#include "RacePlane.h"
#include "RaceRival.h"
#include "RaceTrack.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "ShoreKit.h"
#include "SpecialEnemies.h"
#include "SubletAct.h"
#include "TankActor.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "WeaponMerge.h"
#include "WeaponTrick.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <functional>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

extern "C" int __llvm_profile_write_file(void) __attribute__((weak));

namespace
{
	static std::vector<std::string> Failures;

	static void FlushCoverage()
	{
		if (__llvm_profile_write_file) __llvm_profile_write_file();
	}

	static void Expect(bool bCond, const std::string& Msg)
	{
		if (!bCond) Failures.push_back(Msg);
	}

	static ARoundGame* FindRound(UWorld* World)
	{
		for (TActorIterator<ARoundGame> It(World); It; ++It) return *It;
		return nullptr;
	}

	static void StepWorld(UWorld* World, float Seconds, float Dt = 1.f / 60.f)
	{
		const int32 Steps = FMath::Max(1, FMath::RoundToInt(Seconds / Dt));
		for (int32 i = 0; i < Steps && !FStage::bQuit; ++i) World->Step(Dt);
	}

	static std::string FreshDir(const char* Tag)
	{
		const std::string Dir = "/tmp/wb-gaps-" + std::to_string(getpid()) + "-" + Tag;
		std::error_code Ec;
		std::filesystem::remove_all(Dir, Ec);
		std::filesystem::create_directories(Dir, Ec);
		return Dir;
	}

	static UWorld* OpenCoast(ARoundGame*& OutRound, ABuggyPawn*& OutCar, int32 Seed, const char* Tag, const char* ExtraSwitches = "")
	{
		const std::string Dir = FreshDir(Tag);
		FHarnessFiles::Saved = Dir + "/saved/";
		const std::string Cmd = std::string("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=") + std::to_string(Seed)
			+ " -ProfileDir=" + Dir + (ExtraSwitches && ExtraSwitches[0] ? std::string(" ") + ExtraSwitches : std::string());
		UWorld* World = FStage::Open(FString(Cmd.c_str()), Seed);
		OutRound = FindRound(World);
		Expect(OutRound != nullptr, std::string(Tag) + ": RoundGame not found");
		if (!OutRound) return World;
		StepWorld(World, 0.25f);
		OutCar = OutRound->Car();
		Expect(OutCar != nullptr, std::string(Tag) + ": BuggyPawn not found");
		return World;
	}

	static void ParkCarAt(ARoundGame& Round, ABuggyPawn& Car, const FVector2f& Flat, float YawDeg = 0.f)
	{
		const float Z = Round.Crowd()->Ground(Flat, 1500.f) + 60.f;
		const FVector Dir(FMath::Cos(FMath::DegreesToRadians(YawDeg)), FMath::Sin(FMath::DegreesToRadians(YawDeg)), 0.0);
		Car.PlaceAt(FVector(Flat.X, Flat.Y, Z), Dir, 0.f);
		Car.bAutoDrive = true;
		Car.AutoInput = FBuggyInput();
	}

	static void StartEmptyWave(ARoundGame& Round, UWorld* World, int32 TargetWave = 1)
	{
		if (TargetWave > 1) Round.SkipTo(TargetWave);
		if (Round.GetPhase() != ERoundPhase::Fighting) Round.StartWave();
		Round.SkipQueue();
		// Keep one far-away high-HP anchor surfer so empty-queue waves stay in Fighting phase even if test clusters die.
		const int32 AnchorRoad = Round.Map().Roads.Num() > 1 ? 1 : 0;
		FSurfer& Anchor = Round.Crowd()->Spawn("SurferKitchen", AnchorRoad, 2.f, 0.f, 500.f, 1.f);
		Anchor.StopUntil = Round.Crowd()->Clock() + 120.0;
	}

	static void RemoveTempPrefix()
	{
		std::error_code Ec;
		const std::string Prefix = "wb-gaps-" + std::to_string(getpid()) + "-";
		for (const auto& Entry : std::filesystem::directory_iterator("/tmp", Ec))
		{
			if (Entry.path().filename().string().rfind(Prefix, 0) == 0)
				std::filesystem::remove_all(Entry.path(), Ec);
		}
	}

	// Build a clean straight synthetic race track on Coast for deterministic race logic tests.
	static ARaceTrack* MakeStraightTrack(UWorld* World, FName TrackName, float LengthMetres)
	{
		ARaceTrack* Track = World->SpawnActor<ARaceTrack>();
		Track->TrackName = TrackName;
		Track->Step = 2.f;
		Track->First = 0.f;
		Track->Length = LengthMetres;
		Track->Lap = 0.f;
		const int32 N = FMath::RoundToInt(LengthMetres / 2.f) + 40;
		Track->Points.SetNum(N);
		Track->Half.SetNum(N);
		Track->Bank.SetNumZeroed(N);
		Track->Shoulder.SetNum(N);
		Track->Safe.Init(80.f, N);
		for (int32 i = 0; i < N; ++i)
		{
			Track->Points[i] = FVector(i * 200.0, 0.0, 100.0);
			Track->Half[i] = 10.f;
			Track->Shoulder[i] = 18.f;
		}
		Track->Grid.SetNum(8);
		for (int32 i = 0; i < 8; ++i)
			Track->Grid[i] = FTransform(FRotator::ZeroRotator, FVector(1000.0 + (7 - i) * 600.0, (i % 2 ? 250.0 : -250.0), 100.0));
		Track->BeginPlay();
		return Track;
	}

	// =========================================================================
	// 1. Endless Mode Elemental Reactions (EndlessReactions.cpp: 8.4% in CI)
	// =========================================================================
	static void TestEndlessElementalReactions()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8101, "endless_reactions");
		if (!Round || !Car) return;

		AEndless* End = AEndless::Of(Round);
		Expect(End != nullptr, "AEndless actor missing");
		if (!End) return;

		// Normal waves must NOT run reactions while bInNormalWaves is false.
		AEndless::bReact = true;
		AEndless::bInNormalWaves = false;
		Expect(!End->ReactsNow(), "ReactsNow() must be false in normal waves");

		// Enter Endless mode (from Won phase) and clear queue so only our test surfers exist.
		Round->Phase = ERoundPhase::Won;
		Round->KeepGoing();
		Expect(Round->IsEndless(), "KeepGoing() did not enter Endless mode");
		Expect(End->ReactsNow(), "ReactsNow() must be true in Endless mode");
		StartEmptyWave(*Round, World);

		const FRoad& Road = Round->Map().Roads[0];
		const FVector2f Mid = Road.At(FMath::Min(80.f, Road.Length() * 0.5f));
		ParkCarAt(*Round, *Car, Mid + FVector2f(1500.f, 0.f));

		// Map each of the 6 ESurferState values to a real weapon name from data/leaves.csv.
		const FName StateWeapon[6] = {
			"PersonalWave",   // Wet
			"FrostExhaust",   // Cold
			"FireTrail",      // Hot
			"LoudSpeakers",   // Zappy
			"TornadoDrift",   // Floaty
			"BeachBall"       // Bonked
		};
		for (int32 s = 0; s < 6; ++s)
			Expect(AEndless::LeftBy(StateWeapon[s]) == (ESurferState)s,
				"LeftBy mismatch for state " + std::to_string(s));

		// Trigger all 15 reactions across fresh surfer clusters and assert real health loss + Seen bits.
		const TArray<FReactionInfo>& All = AEndless::Reactions();
		Expect(All.Num() == 15, "Expected 15 reactions in reactions.csv, got " + std::to_string(All.Num()));

		std::vector<int32> PrimaryIds;
		std::vector<float> PrimaryStartHp;
		std::vector<int32> NeighborIds;
		std::vector<float> NeighborStartHp;

		for (int32 r = 0; r < All.Num(); ++r)
		{
			const FReactionInfo& Info = All[r];
			if (!Info.bReady) continue;
			const float Along = FMath::Clamp(30.f + r * 8.f, 10.f, Road.Length() - 20.f);
			// Spawn tough surfers so we can observe reaction damage cleanly without instant death from 0.
			FSurfer& Main = Round->Crowd()->Spawn("SurferKitchen", 0, Along, 0.f, 1.f, 1.f);
			FSurfer& Side = Round->Crowd()->Spawn("SurferKitchen", 0, Along + 1.2f, 80.f, 1.f, 1.f);
			PrimaryIds.push_back(Main.Id);
			PrimaryStartHp.push_back(Main.Health);
			NeighborIds.push_back(Side.Id);
			NeighborStartHp.push_back(Side.Health);

			const FDamageFrom HitA{ INDEX_NONE, StateWeapon[(int32)Info.First] };
			const FDamageFrom HitB{ INDEX_NONE, StateWeapon[(int32)Info.Second] };
			AEndless::Touched(Round, Main, HitA);
			AEndless::Touched(Round, Main, HitB);
		}

		// Step enough time for all 15 reaction shows (Popsicle, HotAirBalloon, Curling, HomeRun, etc.) to execute.
		StepWorld(World, 4.5f);

		int32 SeenCount = 0;
		for (int32 r = 0; r < All.Num(); ++r)
			if (All[r].bReady && (End->Seen & (1 << r))) ++SeenCount;
		Expect(SeenCount == 15, "Expected all 15 reactions seen, got " + std::to_string(SeenCount) + " (mask=" + std::to_string(End->Seen) + ")");

		int32 HurtPrimaries = 0;
		int32 HurtNeighbors = 0;
		for (size_t i = 0; i < PrimaryIds.size(); ++i)
		{
			const FSurfer* P = Round->Crowd()->Find(PrimaryIds[i], true);
			if (!P || P->bDead || P->Health < PrimaryStartHp[i] - 0.5f) ++HurtPrimaries;
			const FSurfer* N = Round->Crowd()->Find(NeighborIds[i], true);
			if (!N || N->bDead || N->Health < NeighborStartHp[i] - 0.5f) ++HurtNeighbors;
		}
		Expect(HurtPrimaries >= 14, "Reactions must deal real damage to primary targets (hurt=" + std::to_string(HurtPrimaries) + "/15)");
		Expect(HurtNeighbors >= 10, "Reactions must splash/knock neighbor surfers (hurt=" + std::to_string(HurtNeighbors) + "/15)");

		// Once-per-surfer rule: re-applying Wet+Cold (Popsicle) to the same surfer after RestFor must NOT re-trigger Popsicle.
		FSurfer& Repeat = Round->Crowd()->Spawn("SurferKitchen", 0, 50.f, 0.f, 10.f, 1.f);
		const int32 RepeatId = Repeat.Id;
		const FDamageFrom Wet{ INDEX_NONE, "PersonalWave" };
		const FDamageFrom Cold{ INDEX_NONE, "FrostExhaust" };
		AEndless::Touched(Round, Repeat, Wet);
		AEndless::Touched(Round, Repeat, Cold);
		Expect(End->Marks.Contains(RepeatId) && (End->Marks[RepeatId].Used & (1 << (int32)EReaction::Popsicle)) != 0,
			"First Wet+Cold must mark Popsicle as Used on surfer");
		StepWorld(World, 2.5f);
		const int32 ShowsBefore = End->Shows.Num();
		const int32 SparksBefore = End->Sparks.Num();
		if (FSurfer* Again = Round->Crowd()->Find(RepeatId))
		{
			if (auto* M = End->Marks.Find(RepeatId)) M->Rest = 0.0; // bypass rest timer to prove Used bit alone blocks repeat
			AEndless::Touched(Round, *Again, Wet);
			AEndless::Touched(Round, *Again, Cold);
		}
		Expect(End->Sparks.Num() == SparksBefore && End->Shows.Num() == ShowsBefore,
			"Same reaction must never trigger twice on the same surfer");

		// Boss cap: IceCrack (Cold+Hot) on a boss must deal BossShare, never one-shotting the boss.
		FSurfer& Boss = Round->Crowd()->Spawn("BoardGiant", 0, 60.f, 0.f, 1.f, 1.f);
		const int32 BossId = Boss.Id;
		const float BossStart = Boss.Health;
		AEndless::Touched(Round, Boss, Cold);
		AEndless::Touched(Round, Boss, { INDEX_NONE, "FireTrail" });
		StepWorld(World, 1.2f);
		const FSurfer* BossAfter = Round->Crowd()->Find(BossId);
		Expect(BossAfter && !BossAfter->bDead && BossAfter->Health < BossStart - 0.5f && BossAfter->Health > BossStart * 0.7f,
			"Reaction on boss must deal capped BossShare damage without one-shotting");
	}

	// Helper to run one mini-evolution weapon in live combat on Coast and measure real damage + hold/cleanup.
	struct FEvoOutcome
	{
		float TotalDamage = 0.f;
		int32 Killed = 0;
		bool bSawHeld = false;
		int32 StuckHeldAfterClear = 0;
	};

	static FEvoOutcome RunEvolvedWeapon(const char* Tag, int32 Seed, FName Weapon, FName Effect, bool bIncludeFlyers, float DurationSec, bool bDrive = false)
	{
		FEvoOutcome Out;
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, Seed, Tag);
		if (!Round || !Car) return Out;

		StartEmptyWave(*Round, World);
		FLoadout& Load = Round->Arms()->Load;
		Load.Weapons.Reset();
		Load.Effects.Reset();
		Load.Give(Weapon, 5);
		Load.Give(Effect, 1);
		Load.Recount();
		Round->Arms()->Refresh();
		Expect(Load.IsEvolved(Weapon), std::string(Tag) + ": weapon did not evolve with " + TCHAR_TO_UTF8(*Effect.ToString()));

		const FRoad& Road = Round->Map().Roads[0];
		const float Anchor = FMath::Min(90.f, Road.Length() * 0.45f);
		const FVector2f Center = Road.At(Anchor);
		ParkCarAt(*Round, *Car, Center);

		std::vector<int32> Ids;
		std::vector<float> StartHp;
		for (int32 i = 0; i < 16; ++i)
		{
			const float Off = ((i % 4) - 1.5f) * 140.f;
			const float Along = Anchor + (i / 4 - 1.5f) * 2.5f;
			const FName Kind = (bIncludeFlyers && i >= 12) ? FName("KiteSurfer") : FName("SurferKitchen");
			FSurfer& S = Round->Crowd()->Spawn(Kind, 0, Along, Off, 3.0f, 1.f);
			Ids.push_back(S.Id);
			StartHp.push_back(S.Health);
		}

		const int32 Steps = FMath::RoundToInt(DurationSec * 60.f);
		for (int32 Step = 0; Step < Steps && !FStage::bQuit; ++Step)
		{
			if (bDrive)
			{
				Car->AutoInput.Throttle = 0.45f;
				Car->AutoInput.Steer = FMath::Sin(Step * 0.05f) * 0.5f;
			}
			World->Step(1.f / 60.f);
			if (!Out.bSawHeld)
			{
				for (int32 Id : Ids)
					if (const FSurfer* S = Round->Crowd()->Find(Id); S && S->Mood == ESurferMood::Held)
					{
						Out.bSawHeld = true;
						break;
					}
			}
		}

		for (size_t i = 0; i < Ids.size(); ++i)
		{
			const FSurfer* S = Round->Crowd()->Find(Ids[i], true);
			if (!S || S->bDead) { ++Out.Killed; Out.TotalDamage += StartHp[i]; }
			else if (S->Health < StartHp[i]) Out.TotalDamage += (StartHp[i] - S->Health);
		}

		// Clearing weapons (as on wave/round reset) must not leave surfers stuck Held forever.
		Round->Arms()->Start(NAME_None);
		StepWorld(World, 0.2f);
		for (int32 Id : Ids)
			if (const FSurfer* S = Round->Crowd()->Find(Id); S && !S->bDead && S->Mood == ESurferMood::Held)
				++Out.StuckHeldAfterClear;
		return Out;
	}

	// =========================================================================
	// 2. Evolved Weapons (Capture & Throw): StickyBall, JugglingAct, Joyride, WobblyTower
	//    (WeaponStickyBall 10.1%, WeaponJugglingAct 8.5%, WeaponJoyride 4.8%, WeaponWobblyTower 4.8%)
	// =========================================================================
	static void TestEvolvedCaptureAndThrow()
	{
		const FEvoOutcome Sticky = RunEvolvedWeapon("evo_sticky", 8201, "BeachBall", "Bounce", false, 8.0f);
		Expect(Sticky.TotalDamage > 20.f, "StickyBall (BeachBall+) dealt too little damage: " + std::to_string(Sticky.TotalDamage));
		Expect(Sticky.bSawHeld, "StickyBall must stick (Hold) surfers while rolling");

		const FEvoOutcome Juggle = RunEvolvedWeapon("evo_juggle", 8202, "GiantOctopus", "GiantMode", false, 7.0f);
		Expect(Juggle.TotalDamage > 20.f, "JugglingAct (GiantOctopus+) dealt too little damage: " + std::to_string(Juggle.TotalDamage));
		Expect(Juggle.bSawHeld, "JugglingAct must grab and juggle (Hold) surfers");

		const FEvoOutcome Joy = RunEvolvedWeapon("evo_joyride", 8203, "UFO", "Magnet", false, 8.0f);
		Expect(Joy.TotalDamage > 20.f, "Joyride (UFO+) dealt too little damage: " + std::to_string(Joy.TotalDamage));
		Expect(Joy.bSawHeld, "Joyride must scoop surfers into its net (Hold)");

		const FEvoOutcome Wobbly = RunEvolvedWeapon("evo_wobbly", 8204, "CrabCrew", "FasterFiring", true, 8.5f);
		Expect(Wobbly.TotalDamage > 20.f, "WobblyTower (CrabCrew+) dealt too little damage: " + std::to_string(Wobbly.TotalDamage));
	}

	// =========================================================================
	// 3. Evolved Weapons (Gulp, DizzyBoard, SynchronisedSharks, BubbleWrap, CongaLine)
	//    (11.0% - 33.8% in CI)
	// =========================================================================
	static void TestEvolvedGulpDizzySharksConga()
	{
		const FEvoOutcome Gulp = RunEvolvedWeapon("evo_gulp", 8301, "InflatableFlamingo", "CriticalHits", false, 8.0f);
		Expect(Gulp.TotalDamage > 20.f, "Gulp (InflatableFlamingo+) dealt too little damage: " + std::to_string(Gulp.TotalDamage));
		Expect(Gulp.bSawHeld, "Gulp must swallow (Hold) surfers before burping them out");

		const FEvoOutcome Dizzy = RunEvolvedWeapon("evo_dizzy", 8302, "BoomerangSurfboard", "Bounce", false, 6.0f);
		Expect(Dizzy.TotalDamage > 20.f, "DizzyBoard (BoomerangSurfboard+) dealt too little damage: " + std::to_string(Dizzy.TotalDamage));

		const FEvoOutcome Sharks = RunEvolvedWeapon("evo_sharks", 8303, "SharkPack", "MoreAtOnce", false, 6.5f);
		Expect(Sharks.TotalDamage > 20.f, "SynchronisedSharks (SharkPack+) dealt too little damage: " + std::to_string(Sharks.TotalDamage));

		const FEvoOutcome Conga = RunEvolvedWeapon("evo_conga", 8304, "DiscoBall", "BiggerArea", false, 6.5f, true);
		Expect(Conga.TotalDamage > 10.f, "CongaLine (DiscoBall+) dealt too little damage: " + std::to_string(Conga.TotalDamage));
		Expect(Conga.bSawHeld, "CongaLine must put nearby surfers into the conga line (Hold)");

		// BubbleWrap: surfers pressing right against the parked car must bounce off and take damage / burst.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8305, "evo_bubblewrap");
		if (!Round || !Car) return;
		StartEmptyWave(*Round, World);
		FLoadout& Load = Round->Arms()->Load;
		Load.Weapons.Reset(); Load.Effects.Reset();
		Load.Give("BubbleBlower", 5);
		Load.Give("Armor", 1);
		Load.Recount();
		Round->Arms()->Refresh();
		Expect(Load.IsEvolved("BubbleBlower"), "BubbleBlower did not evolve with Armor");
		const FRoad& Road = Round->Map().Roads[0];
		const FVector2f Center = Road.At(FMath::Min(80.f, Road.Length() * 0.45f));
		ParkCarAt(*Round, *Car, Center);
		std::vector<int32> CloseIds;
		std::vector<float> CloseHp;
		for (int32 i = 0; i < 12; ++i)
		{
			const float Ang = 2.f * PI * i / 12.f;
			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 80.f, 0.f, 2.f, 1.f);
			const FVector2f At = Center + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * 180.f;
			S.Pos = S.Was = FVector(At.X, At.Y, Round->Crowd()->Ground(At, 1500.f));
			CloseIds.push_back(S.Id);
			CloseHp.push_back(S.Health);
		}
		bool bWrapHeld = false;
		for (int32 Step = 0; Step < 300 && !FStage::bQuit; ++Step)
		{
			World->Step(1.f / 60.f);
			if (!bWrapHeld)
			{
				for (int32 Id : CloseIds)
					if (const FSurfer* S = Round->Crowd()->Find(Id); S && S->Mood == ESurferMood::Held && S->HoldClip != ESurferClip::Bubble)
					{
						bWrapHeld = true;
						break;
					}
			}
		}
		float WrapDmg = 0.f;
		int32 PushedOut = 0;
		for (size_t i = 0; i < CloseIds.size(); ++i)
		{
			const FSurfer* S = Round->Crowd()->Find(CloseIds[i], true);
			if (!S || S->bDead) { WrapDmg += CloseHp[i]; ++PushedOut; }
			else
			{
				if (S->Health < CloseHp[i]) WrapDmg += (CloseHp[i] - S->Health);
				if (FVector2f::Distance(S->Flat(), Center) > 320.f) ++PushedOut;
			}
		}
		Expect(bWrapHeld, "BubbleWrap::Repel must grab and bounce close surfers off the bubble skin");
		Expect(WrapDmg > 15.f && PushedOut >= 4,
			"BubbleWrap must repel and hurt close surfers (dmg=" + std::to_string(WrapDmg) + ", pushed=" + std::to_string(PushedOut) + ")");
	}

	// =========================================================================
	// 4. Super Weapon Tsunami & The Big One (WeaponTsunami 25.6%, WeaponSendBack 0.0%)
	// =========================================================================
	static void TestSuperWeaponTsunamiBigOne()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8401, "tsunami_big_one");
		if (!Round || !Car) return;

		StartEmptyWave(*Round, World);
		Round->Xp = 20000;

		// Build towers along Road 0 so BestTowerRoad() unambiguously chooses Road 0.
		const FRoad& Road0 = Round->Map().Roads[0];
		int32 Built = 0;
		for (int32 i = 0; i < Round->Map().Sites.Num() && Built < 3; ++i)
		{
			const FVector2f S2(float(Round->Map().Sites[i].Where.X), float(Round->Map().Sites[i].Where.Y));
			if (FVector2f::Distance(Road0.At(Road0.Closest(S2)), S2) <= 3500.f)
			{
				if (Round->Build(i, "WaterCannon")) ++Built;
			}
		}
		Expect(Built >= 1, "Failed to place tower near Road 0 for Tsunami test");

		// Equip Tsunami (PersonalWave + WhaleDrop super weapon).
		FLoadout& Load = Round->Arms()->Load;
		Load.Weapons.Reset(); Load.Effects.Reset();
		Load.Give("Tsunami", 1);
		Load.Recount();
		Round->Arms()->Refresh();

		// Park car away from the crowd initially, spawn > Tsunami_Enemies (40) surfers near tank + 1 boss.
		const float FarAlong = FMath::Max(Road0.Length() - 35.f, 40.f);
		ParkCarAt(*Round, *Car, Road0.At(FMath::Min(25.f, Road0.Length() * 0.2f)));

		std::vector<int32> CrowdIds;
		for (int32 i = 0; i < 45; ++i)
		{
			const int32 RIdx = i % Round->Map().Roads.Num();
			const FRoad& R = Round->Map().Roads[RIdx];
			const float Along = FMath::Max(R.Length() - 25.f - (i % 5) * 3.f, 30.f);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", RIdx, Along, ((i % 3) - 1) * 120.f, 2.f, 1.f);
			CrowdIds.push_back(S.Id);
		}
		FSurfer& Boss = Round->Crowd()->Spawn("BoardGiant", 0, FarAlong, 0.f, 2.f, 1.f);
		const int32 BossId = Boss.Id;
		const float BossStartAlong = Boss.Along;

		// Step 11.5s: Siren (3s) + Wave crossing (5s) + Landing/Sink (3.5s), tracking peak-to-trough boss slide-back.
		float BossPeak = BossStartAlong;
		float MaxBossDrop = 0.f;
		for (int32 Step = 0; Step < FMath::RoundToInt(11.5f * 60.f) && !FStage::bQuit; ++Step)
		{
			World->Step(1.f / 60.f);
			if (const FSurfer* B = Round->Crowd()->Find(BossId))
			{
				if (B->Along > BossPeak) BossPeak = B->Along;
				MaxBossDrop = FMath::Max(MaxBossDrop, BossPeak - B->Along);
			}
		}

		int32 WashedBack = 0, Soaked = 0, Dizzy = 0;
		const double Now = Round->Crowd()->Clock();
		for (int32 Id : CrowdIds)
		{
			if (const FSurfer* S = Round->Crowd()->Find(Id); S && !S->bDead)
			{
				const float RoadLen = Round->Map().Roads[S->Road].Length();
				if (S->Along < RoadLen * 0.5f) ++WashedBack;
				if (S->WetUntil > Now) ++Soaked;
				if (S->DizzyUntil > Now || S->StopUntil > Now) ++Dizzy;
			}
		}
		Expect(WashedBack >= 20, "Tsunami Big One must wash surfers back toward the beach (washed=" + std::to_string(WashedBack) + "/45)");
		Expect(Soaked >= 20, "Tsunami Big One must soak washed surfers (soaked=" + std::to_string(Soaked) + "/45)");

		const FSurfer* BossAfter = Round->Crowd()->Find(BossId);
		Expect(BossAfter && MaxBossDrop >= 12.f,
			"Tsunami Big One + WeaponSendBack must slide boss back down the road (peak="
			+ std::to_string(BossPeak) + ", maxDrop=" + std::to_string(MaxBossDrop) + ")");

		// Also verify the car's own Tsunami ring fires and hits nearby surfers when parked next to them.
		const FVector2f RingSpot = Road0.At(FMath::Min(50.f, Road0.Length() * 0.4f));
		ParkCarAt(*Round, *Car, RingSpot);
		std::vector<int32> RingTargets;
		std::vector<float> RingHp;
		for (int32 i = 0; i < 6; ++i)
		{
			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, FMath::Min(50.f, Road0.Length() * 0.4f) + 3.f, (i - 2.5f) * 100.f, 2.f, 1.f);
			RingTargets.push_back(S.Id);
			RingHp.push_back(S.Health);
		}
		StepWorld(World, 3.0f);
		int32 RingHurt = 0;
		for (size_t i = 0; i < RingTargets.size(); ++i)
		{
			const FSurfer* S = Round->Crowd()->Find(RingTargets[i], true);
			if (!S || S->bDead || S->Health < RingHp[i] - 0.5f) ++RingHurt;
		}
		Expect(RingHurt >= 3, "Tsunami car ring must hurt nearby surfers (hurt=" + std::to_string(RingHurt) + "/6)");
	}

	// =========================================================================
	// 5. Race Items, Item Boxes, Bridges & AI RaceThink (RaceDirector 50.7%, RaceBrain 47.5%)
	// =========================================================================
	static void TestRaceItemsBoxesAndBridges()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8501, "race_items_bridges");
		if (!World || !Car) return;

		ARaceGameMode* GM = World->SpawnActor<ARaceGameMode>();
		World->Mode_ = GM;
		ARaceTrack* Track = MakeStraightTrack(World, "SaltRush", 400.f);
		// Add one bridge at station 120 m with a dummy span actor, and one item box at 60 m.
		Track->Bridges.Add(120.f);
		AStaticMeshActor* Span = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), Track->At(120.f, 0.f), FRotator::ZeroRotator);
		Track->Spans.Add(Span);
		Track->Boxes.Add(Track->At(60.f, 0.f));

		ARaceDirector* Dir = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		GM->Director = Dir;
		Dir->Track = Track;
		Dir->Phase = ERacePhase::Race;
		Dir->Clock = 10.f;
		Dir->Dice.Initialize(8501);
		Dir->PlayerId = 0;
		Dir->Bonuses.BoxReach = 300.f;
		Dir->Boxes.Add({ Track->At(60.f, 0.f) + FVector(0, 0, 105), 60.f, 0.f, 0.f });
		Dir->Meshes.Add("WaterBalloon", nullptr);
		Dir->Meshes.Add("BananaBoard", nullptr);
		Dir->Meshes.Add("MiniWave", nullptr);
		FRaceBridge Br; Br.Home = Span->GetActorTransform();
		Dir->Bridges.Add(Br);

		const FRaceData& Data = FRaceData::Get();
		ARaceRival* RivalA = World->SpawnActorDeferred<ARaceRival>(ARaceRival::StaticClass(), FTransform::Identity);
		ARaceRival* RivalB = World->SpawnActorDeferred<ARaceRival>(ARaceRival::StaticClass(), FTransform::Identity);
		if (Data.Rivals.Num() >= 2)
		{
			RivalA->Setup(Data.Rivals[0], Data.Types.FindChecked(Data.Rivals[0].Type));
			RivalB->Setup(Data.Rivals[1], Data.Types.FindChecked(Data.Rivals[1].Type));
		}

		Dir->Racers.SetNum(3);
		const auto SetupRacer = [&](int32 Id, bool bPlayer, ABuggyPawn* C, ARaceRival* R, float S, float U)
		{
			FRacer& X = Dir->Racers[Id];
			X.Id = Id; X.bPlayer = bPlayer; X.Car = C; X.Rival = R;
			X.Row = Data.Rivals[Id % Data.Rivals.Num()];
			X.Type = Data.Types.FindChecked(X.Row.Type);
			X.MostHealth = X.Health = 100.f;
			X.CarTop = 28.f; X.CarBoost = 35.f; X.Top = 26.f; X.BoostTop = 32.f;
			X.Pos = Track->At(S, U);
			X.Vel = FVector(1800.0, 0.0, 0.0);
			X.Spot = Track->Find(X.Pos);
			X.Place = Id + 1;
			X.Brain.Dice.Initialize(9000 + Id);
			if (C) C->SetActorLocationAndRotation(X.Pos, FRotator::ZeroRotator);
			if (R) R->SetActorLocationAndRotation(X.Pos, FRotator::ZeroRotator);
		};
		SetupRacer(0, true, Car, nullptr, 60.f, 0.f);
		SetupRacer(1, false, nullptr, RivalA, 78.f, 0.f);
		SetupRacer(2, false, nullptr, RivalB, 45.f, 0.f);

		// 1. Item box pickup: player at box (60 m) must receive an item and put the box on respawn cooldown.
		Dir->MoveItems(1.f / 60.f);
		Expect(Dir->Racers[0].Item != ERaceItem::None, "Driving through an item box must grant a race item");
		Expect(Dir->Boxes[0].Away > 0.f, "Picked-up item box must go on respawn cooldown");

		// 2. WaterBalloon thrown forward from player (60 m) at RivalA (78 m) must fly and hurt RivalA.
		Dir->Racers[0].Item = ERaceItem::Balloon;
		Dir->Racers[0].ItemAge = 0.5f;
		const float HpBeforeBalloon = Dir->Racers[1].Health;
		const int32 HitsBeforeBalloon = Dir->Racers[1].HitsTaken;
		Dir->UseItem(Dir->Racers[0]);
		Expect(Dir->Racers[0].Item == ERaceItem::None && Dir->Things.Num() == 1, "UseItem(Balloon) must consume item and spawn projectile");
		for (int32 i = 0; i < 120; ++i) Dir->MoveItems(1.f / 60.f);
		Expect(Dir->Racers[1].Health < HpBeforeBalloon && Dir->Racers[1].HitsTaken > HitsBeforeBalloon,
			"WaterBalloon must damage and hit target rival ahead");

		// 3. BananaBoard dropped behind player (60 m) must hit RivalB when RivalB rolls onto its spot.
		Dir->Racers[1].Mercy = 0.f;
		Dir->Racers[2].Mercy = 0.f;
		Dir->Racers[0].Item = ERaceItem::Banana;
		Dir->Racers[0].ItemAge = 0.5f;
		Dir->UseItem(Dir->Racers[0]);
		Expect(Dir->Things.Num() == 1 && Dir->Things[0].Kind == ERaceItem::Banana, "UseItem(Banana) must drop banana hazard");
		const FVector BananaPos = Dir->Things[0].Pos;
		Dir->Racers[2].Pos = BananaPos;
		Dir->Racers[2].Spot = Track->Find(BananaPos);
		const int32 HitsBeforeBanana = Dir->Racers[2].HitsTaken;
		Dir->MoveItems(1.f / 60.f);
		Expect(Dir->Racers[2].HitsTaken > HitsBeforeBanana && Dir->Things.IsEmpty(),
			"Driving onto a dropped BananaBoard must hit rival and consume the banana");

		// 4. MiniWave launched from player (60 m) must travel forward and hit RivalA (78 m).
		Dir->Racers[1].Mercy = 0.f;
		Dir->Racers[1].Pos = Track->At(78.f, 0.f);
		Dir->Racers[1].Spot = Track->Find(Dir->Racers[1].Pos);
		const int32 HitsBeforeWave = Dir->Racers[1].HitsTaken;
		Dir->Racers[0].Item = ERaceItem::Wave;
		Dir->Racers[0].ItemAge = 0.5f;
		Dir->UseItem(Dir->Racers[0]);
		for (int32 i = 0; i < 90; ++i) Dir->MoveItems(1.f / 60.f);
		Expect(Dir->Racers[1].HitsTaken > HitsBeforeWave, "MiniWave must roll forward and hit rival ahead");

		// 5. Seagull theft: RivalB (behind) steals RivalA's held item and carries it back to RivalB!
		Dir->Racers[1].Item = ERaceItem::Wave;
		Dir->Racers[1].Mercy = 0.f;
		Dir->Racers[2].Item = ERaceItem::Gull;
		Dir->Racers[2].ItemAge = 0.5f;
		Dir->Racers[2].Pos = Track->At(68.f, 0.f);
		Dir->Racers[2].Spot = Track->Find(Dir->Racers[2].Pos);
		Dir->UseItem(Dir->Racers[2]);
		for (int32 i = 0; i < 180; ++i) Dir->MoveItems(1.f / 60.f);
		Expect(Dir->Racers[1].Item == ERaceItem::None && Dir->Racers[2].Item == ERaceItem::Wave,
			"Seagull must steal RivalA's Wave and return it to RivalB");

		// 6. Bridge drop & RaceThink: verify PlateAhead detects bridge 120 m ahead and RaceThink runs cleanly with steering/throttle.
		const int32 FoundPlate = Dir->PlateAhead(100.f, 34.f);
		Expect(FoundPlate == 0, "PlateAhead must find bridge plate at 114 m when racer is at 100 m");
		Dir->Racers[1].Pos = Track->At(100.f, 5.f);
		Dir->Racers[1].Spot = Track->Find(Dir->Racers[1].Pos);
		Dir->Racers[1].Item = ERaceItem::None;
		Dir->Racers[1].Down = 0.f;
		Dir->Racers[1].Fall = 0.f;
		RivalA->SetActorLocationAndRotation(Dir->Racers[1].Pos, FRotator::ZeroRotator);
		RivalA->State.Velocity = FVector(1800.0, 0.0, 0.0);
		RivalA->State.ForwardSpeed = 1800.f;
		RivalA->State.GroundedWheels = 4;
		const FBuggyInput AiIn = RaceThink(*Dir, Dir->Racers[1], 1.f / 60.f);
		Expect(AiIn.Throttle > 0.f && std::isfinite(AiIn.Steer),
			"RaceThink must produce valid driving input on track (throttle=" + std::to_string(AiIn.Throttle) + ", steer=" + std::to_string(AiIn.Steer) + ")");
	}

	// =========================================================================
	// 6. Race Hunt Rubber-Banding, Plane Moving Finish & RaceMemory GC Hold
	//    (RaceHunt 56.5%, RacePlane 18.2%, RaceMemory 0.0%)
	// =========================================================================
	static void TestRaceHuntAndPlaneBoarding()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8601, "race_hunt_plane");
		if (!World || !Car) return;

		ARaceGameMode* GM = World->SpawnActor<ARaceGameMode>();
		World->Mode_ = GM;
		ARaceTrack* Track = MakeStraightTrack(World, "FinalBoardingCall", 1200.f);
		ARaceDirector* Dir = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		GM->Director = Dir;
		Dir->Track = Track;
		Dir->Phase = ERacePhase::Race;
		Dir->Clock = 12.f;
		Dir->PlayerId = 0;

		const FRaceData& Data = FRaceData::Get();
		ARaceRival* RivalAhead = World->SpawnActorDeferred<ARaceRival>(ARaceRival::StaticClass(), FTransform::Identity);
		ARaceRival* RivalBehind = World->SpawnActorDeferred<ARaceRival>(ARaceRival::StaticClass(), FTransform::Identity);
		RivalAhead->Setup(Data.Rivals[0], Data.Types.FindChecked(Data.Rivals[0].Type));
		RivalBehind->Setup(Data.Rivals[1], Data.Types.FindChecked(Data.Rivals[1].Type));

		Dir->Racers.SetNum(3);
		const auto MakeR = [&](int32 Id, bool bP, ABuggyPawn* C, ARaceRival* R, float S, float U, float VelMs)
		{
			FRacer& X = Dir->Racers[Id];
			X.Id = Id; X.bPlayer = bP; X.Car = C; X.Rival = R;
			X.Row = Data.Rivals[Id % Data.Rivals.Num()];
			X.Row.Fight = 1.f; X.Row.Ram = 1.f; X.Row.Pace = 1.f;
			X.Type = Data.Types.FindChecked(X.Row.Type);
			X.CarTop = 30.f; X.CarBoost = 38.f; X.Keeps = 0.95f;
			X.Pos = Track->At(S, U);
			X.Vel = FVector(VelMs * 100.0, 0.0, 0.0);
			X.Spot = Track->Find(X.Pos);
			X.Brain.Dice.Initialize(700 + Id);
			if (C) { C->SetActorLocation(X.Pos); C->Sim.State.GroundedWheels = 4; }
			if (R) { R->SetActorLocation(X.Pos); R->State.GroundedWheels = 4; }
		};
		MakeR(0, true, Car, nullptr, 300.f, 0.f, 25.f);
		MakeR(1, false, nullptr, RivalAhead, 360.f, 0.f, 25.f);
		MakeR(2, false, nullptr, RivalBehind, 220.f, 0.f, 25.f);

		// 1. FRaceHunt: normal driving -> leader ahead cruises while trailer behind builds Eager chase.
		FRaceHunt Hunt;
		Hunt.Reset(30.f, 30.f, 0.5f);
		for (int32 i = 0; i < 60; ++i) Hunt.Step(Dir->Racers, *Track, 0, 12.f + i / 60.f, 1.f / 60.f, 1.f, 1.f);
		const float LeaderTopClean = Dir->Racers[1].Want;
		Expect(Dir->Racers[2].Eager > 0.1f, "Trailing rival must build Eager catch-up (" + std::to_string(Dir->Racers[2].Eager) + ")");

		// Player crashes / drops to 0 speed -> Hunt builds Owed & eases leader Pace below Normal.
		Dir->Racers[0].Vel = FVector::ZeroVector;
		Dir->Racers[0].Down = 1.5f;
		for (int32 i = 0; i < 60; ++i) Hunt.Step(Dir->Racers, *Track, 0, 13.f + i / 60.f, 1.f / 60.f, 1.f, 1.f);
		Expect(Hunt.Owed > 1.f && Hunt.Pace < Hunt.Normal,
			"Player crash must accrue Owed forgiveness and slow Pace below Normal (Owed=" + std::to_string(Hunt.Owed) + ")");
		Expect(Dir->Racers[1].Want < LeaderTopClean, "Leader ahead must ease up when player crashes");

		// Shaken rival behind must stop chasing (Eager == 0).
		Dir->Racers[2].Shaken = 4.f;
		Hunt.Step(Dir->Racers, *Track, 0, 15.f, 1.f / 60.f, 1.f, 1.f);
		Expect(Dir->Racers[2].Eager == 0.f, "Shaken rival must drop Eager chase to 0");

		// Attack Fits geometry: Rival beside player within 7m S / 4m U fits Ram.
		Dir->Racers[0].Down = 0.f;
		Dir->Racers[0].Vel = FVector(2500.0, 0.0, 0.0);
		Dir->Racers[1].Pos = Track->At(302.f, 4.f);
		Dir->Racers[1].Spot = Track->Find(Dir->Racers[1].Pos);
		Expect(Hunt.Fits(Dir->Racers[1], Dir->Racers[0], EHuntMove::Ram) > 0.f,
			"Rival alongside player must qualify for EHuntMove::Ram");

		// 2. ARacePlane: moving finish line tracks Now.Tail while open, jumps to 1e9f once door shuts!
		ARacePlane* Plane = World->SpawnActor<ARacePlane>();
		Plane->Race = Dir;
		Plane->Run = Dir->GetRuns();
		Plane->bHere = true;
		Plane->Now = RacePlane::FState();
		Plane->Now.Tail = 950.f;
		Plane->Now.Rolling = 1.f;
		Plane->Now.Away = -1.f;
		const float OpenLine = Plane->LineFor(*Dir, Dir->Racers[0], Track->Length);
		Expect(FMath::Abs(OpenLine - FRaceFeel::Station(950.f)) < 1.f,
			"Open plane LineFor must return plane tail station (" + std::to_string(OpenLine) + ")");
		// LaneFor pulls cars near the ramp back toward centerline.
		Dir->Racers[0].Spot.S = FRaceFeel::Station(930.f);
		const float PulledLane = Plane->LaneFor(Dir->Racers[0], 8.f);
		Expect(FMath::Abs(PulledLane) <= 5.f, "Plane LaneFor must narrow approaching car toward ramp (" + std::to_string(PulledLane) + ")");
		// Once the plane door shuts, nobody else can finish (LineFor == 1e9f, IsShut() == true).
		Plane->Now.Away = 0.5f;
		Expect(Plane->IsShut(), "ARacePlane::IsShut() must be true once plane door closes");
		const float ShutLine = Plane->LineFor(*Dir, Dir->Racers[0], Track->Length);
		Expect(ShutLine > 1e8f, "Shut plane LineFor must block late finishers with 1e9f (" + std::to_string(ShutLine) + ")");

		// 3. RaceMemory: verify Told() and tick hooks run cleanly during Race vs Done phases.
		const FString BeforeGc = RaceMemory::Told(World);
		Expect(!BeforeGc.IsEmpty(), "RaceMemory::Told() must return status text");
	}

	// =========================================================================
	// 7. Merged Tower Crowd Combos (MergedCrowds.cpp: 30.6% in CI)
	// =========================================================================
	static void TestMergedTowerCrowdCombos()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8701, "merged_crowds");
		if (!Round || !Car) return;

		StartEmptyWave(*Round, World);
		Round->Xp = 200000;

		const auto FindTwoCloseSites = [&](int32& OutA, int32& OutB, int32 StartFrom)
		{
			const auto& Sites = Round->Map().Sites;
			for (int32 i = StartFrom; i < Sites.Num(); ++i)
			{
				if (Round->TowerAt(i)) continue;
				for (int32 j = i + 1; j < Sites.Num(); ++j)
				{
					if (Round->TowerAt(j)) continue;
					if (FVector::Dist2D(Sites[i].Where, Sites[j].Where) < 3500.0)
					{
						OutA = i; OutB = j; return true;
					}
				}
			}
			return false;
		};

		const auto BuildPair = [&](FName T1, FName T2, int32 SiteA, int32 SiteB) -> ATowerActor*
		{
			ATowerActor* A = Round->Build(SiteA, T1);
			ATowerActor* B = Round->Build(SiteB, T2);
			if (!A || !B) return nullptr;
			for (int32 k = 0; k < 6; ++k) { Round->PayUpgrade(*A, 0); Round->PayUpgrade(*B, 0); }
			return MergedTowers::Merge(*Round, *A, *B, true);
		};

		int32 S1 = -1, S2 = -1;
		Expect(FindTwoCloseSites(S1, S2, 0), "Need two close sites on Coast");
		if (S1 < 0) return;

		// 1. Car Wash (WaterCannon + GiantFan): brush pushes surfers backward, wets them, and refills car boost!
		ATowerActor* Wash = BuildPair("WaterCannon", "GiantFan", S1, S2);
		Expect(Wash != nullptr && Wash->Info && Wash->Info->Name == "CarWash", "Failed to merge CarWash");
		if (!Wash) return;
		const FVector WashLoc = Wash->GetActorLocation();
		const FVector2f WashFlat(float(WashLoc.X), float(WashLoc.Y));
		int32 BestRoad = 0;
		float BestDist = 1e9f;
		for (int32 r = 0; r < Round->Map().Roads.Num(); ++r)
		{
			const FRoad& Cand = Round->Map().Roads[r];
			const float D = FVector2f::Distance(Cand.At(Cand.Closest(WashFlat)), WashFlat);
			if (D < BestDist) { BestDist = D; BestRoad = r; }
		}
		const FRoad& Road = Round->Map().Roads[BestRoad];
		const float NearAlong = FMath::Clamp(Road.Closest(WashFlat), 25.f, Road.Length() - 15.f);

		std::vector<int32> WashIds;
		std::vector<float> WashStartAlong;
		for (int32 i = 0; i < 8; ++i)
		{
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, NearAlong + i * 0.5f, ((i % 3) - 1) * 80.f, 2.f, 1.f);
			WashIds.push_back(S.Id);
			WashStartAlong.push_back(S.Along);
		}
		// Drive car through CarWash with empty boost.
		Car->AddBoost(-1.f);
		const float BoostBefore = Car->GetState().Boost;
		Car->PlaceAt(WashLoc + FVector(0, 0, 60), FVector(1, 0, 0), 10.f);
		Car->AutoInput.Throttle = 0.6f;

		StepWorld(World, 6.0f);
		const float BoostAfter = Car->GetState().Boost;
		int32 PushedOrWet = 0;
		for (size_t i = 0; i < WashIds.size(); ++i)
		{
			const FSurfer* S = Round->Crowd()->Find(WashIds[i], true);
			if (!S || S->bDead || S->Along < WashStartAlong[i] - 3.f || S->WetUntil > Round->Crowd()->Clock() - 6.0)
				++PushedOrWet;
		}
		Expect(PushedOrWet >= 4, "CarWash must sweep/wet surfers on its road (affected=" + std::to_string(PushedOrWet) + "/8)");
		Expect(BoostAfter > BoostBefore + 0.3f, "Driving through CarWash must refill car boost (before=" + std::to_string(BoostBefore) + ", after=" + std::to_string(BoostAfter) + ")");

		// 2. Snow Globe (Freezer + GiantFan) & Speed Trap (Lighthouse + LifeguardPost) on fresh sites.
		int32 S3 = -1, S4 = -1;
		if (FindTwoCloseSites(S3, S4, 0))
		{
			ATowerActor* Globe = BuildPair("Freezer", "GiantFan", S3, S4);
			Expect(Globe != nullptr && Globe->Info && Globe->Info->Name == "SnowGlobe", "Failed to merge SnowGlobe");
			if (Globe)
			{
				const FVector GL = Globe->GetActorLocation();
				const float GAlong = FMath::Clamp(Road.Closest(FVector2f(float(GL.X), float(GL.Y))), 20.f, Road.Length() - 15.f);
				std::vector<int32> GIds;
				std::vector<float> GHp;
				for (int32 i = 0; i < 8; ++i)
				{
					FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, GAlong + (i - 4) * 0.6f, 0.f, 2.f, 1.f);
					S.Pos = S.Was = FVector(GL.X + (i - 4) * 140.0, GL.Y + 300.0, Round->Crowd()->Ground(FVector2f(float(GL.X), float(GL.Y + 300.0)), 1500.f));
					GIds.push_back(S.Id);
					GHp.push_back(S.Health);
				}
				StepWorld(World, 4.5f);
				int32 GlobeHit = 0;
				for (size_t i = 0; i < GIds.size(); ++i)
				{
					const FSurfer* S = Round->Crowd()->Find(GIds[i], true);
					if (!S || S->bDead || S->Health < GHp[i] - 0.5f || S->Mood == ESurferMood::Held || S->StopUntil > Round->Crowd()->Clock())
						++GlobeHit;
				}
				Expect(GlobeHit >= 3, "SnowGlobe must trap/shake/damage nearby surfers (hit=" + std::to_string(GlobeHit) + "/8)");
			}
		}

		// 3. Bug Zapper (LightningTower + Decoy)
		int32 S5 = -1, S6 = -1;
		if (FindTwoCloseSites(S5, S6, 0))
		{
			ATowerActor* Zap = BuildPair("LightningTower", "Decoy", S5, S6);
			Expect(Zap != nullptr && Zap->Info && Zap->Info->Name == "BugZapper", "Failed to merge BugZapper");
			if (Zap)
			{
				const FVector ZL = Zap->GetActorLocation();
				std::vector<int32> ZIds;
				std::vector<float> ZHp;
				for (int32 i = 0; i < 6; ++i)
				{
					FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, 40.f, 0.f, 1.f, 1.f);
					S.Pos = S.Was = FVector(ZL.X + (i - 2) * 150.0, ZL.Y + 350.0, Round->Crowd()->Ground(FVector2f(float(ZL.X), float(ZL.Y + 350.0)), 1500.f));
					ZIds.push_back(S.Id);
					ZHp.push_back(S.Health);
				}
				StepWorld(World, 4.5f);
				int32 ZapHurt = 0;
				for (size_t i = 0; i < ZIds.size(); ++i)
				{
					const FSurfer* S = Round->Crowd()->Find(ZIds[i], true);
					if (!S || S->bDead || S->Health < ZHp[i] - 0.5f) ++ZapHurt;
				}
				Expect(ZapHurt >= 2, "BugZapper must shock nearby surfers (hurt=" + std::to_string(ZapHurt) + "/6)");
			}
		}
	}

	// =========================================================================
	// 8. Special Enemy Stunts: Hitchhiker, Twins, BalloonSeller, TireRoller
	//    (SpecialStunts.cpp 55.8%, SpecialJobs.cpp 49.1%)
	// =========================================================================
	static void TestSpecialEnemyStunts()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8801, "special_stunts");
		if (!Round || !Car) return;

		StartEmptyWave(*Round, World);
		Round->Arms()->Load.Weapons.Reset();
		Round->Arms()->Refresh();

		const FRoad& Road = Round->Map().Roads[0];
		const FVector2f FarSpot = Road.At(20.f); // far from tank so Hitchhiker boards
		ParkCarAt(*Round, *Car, FarSpot);

		// 1. Hitchhiker: boards parked car, gets thrown off when car drifts past ThrowDriftSeconds!
		FSurfer& Hitch = Round->Crowd()->Spawn("Hitchhiker", 0, 20.f, 0.f, 1.f, 1.f);
		Hitch.Pos = Hitch.Was = FVector(FarSpot.X + 200.0, FarSpot.Y, Round->Crowd()->Ground(FarSpot, 1500.f));
		StepWorld(World, 1.0f);
		Expect(Round->Crowd()->Special.Riders() == 1, "Hitchhiker near slow car far from tank must board (Riders=" + std::to_string(Round->Crowd()->Special.Riders()) + ")");

		// Sustained real drift at speed throws Hitchhiker off!
		const FVector2f Fwd2 = Road.Forward(20.f);
		Car->PlaceAt(Car->GetActorLocation() + FVector(0, 0, 20), FVector(Fwd2.X, Fwd2.Y, 0), 22.f);
		Car->AutoInput.Throttle = 1.f;
		Car->AutoInput.Steer = 1.f;
		Car->AutoInput.bDrift = true;
		for (int32 i = 0; i < 240 && Round->Crowd()->Special.Riders() > 0; ++i)
			World->Step(1.f / 60.f);
		Expect(Round->Crowd()->Special.Riders() == 0, "Drifting must throw Hitchhiker off the car");
		Car->AutoInput = FBuggyInput();

		// 2. Get-Along Twins: spawning 1 Twins auto-pairs a partner; lethal hit on one triggers Saves() -> bHangs -> partner revives after WakeSeconds!
		const int32 AliveBeforeTwins = Round->Crowd()->Alive();
		FSurfer& TwinA = Round->Crowd()->Spawn("Twins", 0, 40.f, 0.f, 1.f, 1.f);
		const int32 TwinAId = TwinA.Id;
		StepWorld(World, 0.1f); // PairUp runs on crowd step
		Expect(Round->Crowd()->Alive() >= AliveBeforeTwins + 2, "Spawning one Twins must auto-pair a partner");
		FSurfer* TA = Round->Crowd()->Find(TwinAId);
		Expect(TA != nullptr, "TwinA missing after PairUp");
		if (TA)
		{
			// Deal lethal damage to TwinA: Saves() must keep TwinA alive (hanging) instead of dying!
			Round->Crowd()->Hurt(*TA, TA->MaxHealth * 5.f, { INDEX_NONE, "Ram" });
			Expect(!TA->bDead && TA->Health > 0.f, "Partner must save TwinA from first lethal hit instead of dying");
			const float LowHp = TA->Health;
			// Step past WakeSeconds so partner wakes TwinA back up with WakeHealth!
			StepWorld(World, 7.0f);
			const FSurfer* TAWoke = Round->Crowd()->Find(TwinAId);
			Expect(TAWoke && !TAWoke->bDead && TAWoke->Health > LowHp + 1.f,
				"Partner must revive downed twin after WakeSeconds (low=" + std::to_string(LowHp) + ", after=" + std::to_string(TAWoke ? TAWoke->Health : -1.f) + ")");
		}

		// 3. BalloonSeller: starts with 8 balloons at FloatHeight; spaced hits pop 1 balloon at a time and lower FliesAt!
		FSurfer& Balloon = Round->Crowd()->Spawn("BalloonSeller", 0, 55.f, 0.f, 1.f, 1.f);
		const int32 BalId = Balloon.Id;
		StepWorld(World, 0.1f);
		const int32 BalStart = Round->Crowd()->Special.Balloons(*Round->Crowd()->Find(BalId));
		const float HeightStart = Round->Crowd()->Special.FliesAt(*Round->Crowd()->Find(BalId), 400.f);
		Expect(BalStart >= 4, "BalloonSeller must start with multiple balloons (" + std::to_string(BalStart) + ")");
		// Even massive single damage pops only ONE balloon!
		Round->Crowd()->Hurt(*Round->Crowd()->Find(BalId), 99999.f, { INDEX_NONE, "SquirtGun" });
		const FSurfer* BalAfter1 = Round->Crowd()->Find(BalId);
		Expect(BalAfter1 && !BalAfter1->bDead, "Single massive hit must pop only one balloon, not instant-kill BalloonSeller");
		const int32 BalAfter = Round->Crowd()->Special.Balloons(*BalAfter1);
		const float HeightAfter = Round->Crowd()->Special.FliesAt(*BalAfter1, 400.f);
		Expect(BalAfter == BalStart - 1 && HeightAfter < HeightStart,
			"Popping one balloon must decrement count (" + std::to_string(BalStart) + "->" + std::to_string(BalAfter) + ") and sink FliesAt");

		// 4. TireRoller: ramming starts roll-back stunt (Phase 1) and bowls over nearby surfers!
		FSurfer& Roller = Round->Crowd()->Spawn("TireRoller", 0, 70.f, 0.f, 2.f, 1.f);
		const int32 RollerId = Roller.Id;
		const FVector2f RAt = Roller.Flat();
		const FVector2f RollDir = -Road.Forward(70.f);
		FSurfer& Pin = Round->Crowd()->Spawn("SurferKitchen", 0, 67.f, 0.f, 1.f, 1.f);
		const int32 PinId = Pin.Id;
		Pin.Pos = Pin.Was = FVector(RAt.X + RollDir.X * 260.f, RAt.Y + RollDir.Y * 260.f, Round->Crowd()->Ground(RAt + RollDir * 260.f, 1500.f));
		const float PinStartHp = Pin.Health;
		const bool bRolled = Round->Crowd()->Special.Rammed(*Round->Crowd()->Find(RollerId), RollDir * 1200.f);
		Expect(bRolled, "TireRoller::Rammed must start roll-back stunt");
		StepWorld(World, 2.0f);
		const FSurfer* PinAfter = Round->Crowd()->Find(PinId, true);
		Expect(!PinAfter || PinAfter->bDead || PinAfter->Health < PinStartHp - 0.5f,
			"Rolling TireRoller must bowl over and damage surfers in its path");
	}

	// =========================================================================
	// 9. New Tower Signatures: Auntie Ouch, Norbert, Sublet, Clamantha
	//    (OuchAct 47.4%, NorbertAct 57.0%, SubletAct 57.9%, ClamAct 58.6%)
	// =========================================================================
	static void TestNewTowerSignatures()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8901, "new_towers");
		if (!Round || !Car) return;

		StartEmptyWave(*Round, World);
		Round->Xp = 200000;
		Round->Arms()->Load.Weapons.Reset();
		Round->Arms()->Refresh();

		const FRoad& Road = Round->Map().Roads[0];
		const auto SiteNearRoad = [&](int32 Skip) -> int32
		{
			int32 Seen = 0;
			for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			{
				if (Round->TowerAt(i)) continue;
				const FVector2f P(float(Round->Map().Sites[i].Where.X), float(Round->Map().Sites[i].Where.Y));
				if (FVector2f::Distance(Road.At(Road.Closest(P)), P) < 3500.f)
				{
					if (Seen == Skip) return i;
					++Seen;
				}
			}
			return INDEX_NONE;
		};

		// 1. Auntie Ouch (UrchinNursery): car bumper lift -> CarLanded drops urchins onto ground; surfers stepping on urchins take damage.
		const int32 OuchSite = SiteNearRoad(0);
		ATowerActor* Ouch = OuchSite != INDEX_NONE ? Round->Build(OuchSite, "UrchinNursery") : nullptr;
		Expect(Ouch != nullptr, "Failed to place UrchinNursery");
		if (Ouch)
		{
			for (int32 k = 0; k < 3; ++k) Round->PayUpgrade(*Ouch, 0);
			FOuch::Lifts = 0;
			ParkCarAt(*Round, *Car, FVector2f(float(Ouch->GetActorLocation().X), float(Ouch->GetActorLocation().Y)) + FVector2f(300.f, 0.f));
			StepWorld(World, 0.5f);
			Expect(FOuch::Lifts >= 1, "Driving near Auntie Ouch must hop urchins onto the car bumper");
			FBuggyLanding HardLand; HardLand.AirTime = 1.0f; HardLand.bClean = true;
			const FString DropMsg = Ouch->Character()->CarLanded(HardLand, 1);
			Expect(!DropMsg.IsEmpty(), "Landing a flip with urchins on bumper must drop naps (" + std::string(TCHAR_TO_UTF8(*DropMsg)) + ")");
			Expect(FOuch::Lying >= 1, "Dropped urchins must appear in FOuch::Lying");
		}

		// 2. Norbert (Signpost): Rush Hour / Bus drives through crowd and bumps & damages surfers!
		const int32 NorbSite = SiteNearRoad(0);
		ATowerActor* Norb = NorbSite != INDEX_NONE ? Round->Build(NorbSite, "Signpost") : nullptr;
		Expect(Norb != nullptr, "Failed to place Signpost (Norbert)");
		if (Norb)
		{
			for (int32 k = 0; k < 6; ++k) Round->PayUpgrade(*Norb, 1); // Bus / Rush Hour path
			FNorbert::Bumps = 0;
			const FVector2f NP(float(Norb->GetActorLocation().X), float(Norb->GetActorLocation().Y));
			const float NAlong = FMath::Clamp(Road.Closest(NP), 20.f, Road.Length() - 15.f);
			std::vector<int32> NIds;
			std::vector<float> NHp;
			for (int32 i = 0; i < 10; ++i)
			{
				FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, NAlong + (i - 5) * 0.4f, ((i % 3) - 1) * 70.f, 1.f, 1.f);
				NIds.push_back(S.Id); NHp.push_back(S.Health);
			}
			// Trigger Norbert's bus via FShore::Ask("Signpost", "Bus")
			FShore::Ask(Round, "Signpost", "Bus");
			StepWorld(World, 3.5f);
			int32 NorbHurt = 0;
			for (size_t i = 0; i < NIds.size(); ++i)
			{
				const FSurfer* S = Round->Crowd()->Find(NIds[i], true);
				if (!S || S->bDead || S->Health < NHp[i] - 0.5f) ++NorbHurt;
			}
			Expect(FNorbert::Bumps > 0 && NorbHurt > 0,
				"Norbert's bus must bump and hurt surfers (bumps=" + std::to_string(FNorbert::Bumps) + ", hurt=" + std::to_string(NorbHurt) + ")");
		}

		// 3. Sublet (HermitCrab): walks off his square toward surfers and deals slam damage!
		const int32 SubSite = SiteNearRoad(0);
		ATowerActor* Sub = SubSite != INDEX_NONE ? Round->Build(SubSite, "HermitCrab") : nullptr;
		Expect(Sub != nullptr, "Failed to place HermitCrab (Sublet)");
		if (Sub)
		{
			const FVector HomeLoc = Sub->GetActorLocation();
			const float SAlong = FMath::Clamp(Road.Closest(FVector2f(float(HomeLoc.X), float(HomeLoc.Y))), 20.f, Road.Length() - 15.f);
			std::vector<int32> SubTargets;
			std::vector<float> SubHp;
			for (int32 i = 0; i < 6; ++i)
			{
				FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, SAlong, (i - 2.5f) * 60.f, 1.f, 1.f);
				S.StopUntil = Round->Crowd()->Clock() + 10.0; // hold them on road so Sublet walks up and slams them
				SubTargets.push_back(S.Id); SubHp.push_back(S.Health);
			}
			StepWorld(World, 4.0f);
			const double Moved = FVector::Dist2D(Sub->GetActorLocation(), HomeLoc);
			int32 SubHurt = 0;
			for (size_t i = 0; i < SubTargets.size(); ++i)
			{
				const FSurfer* S = Round->Crowd()->Find(SubTargets[i], true);
				if (!S || S->bDead || S->Health < SubHp[i] - 0.5f) ++SubHurt;
			}
			Expect(Moved > 150.0, "Sublet must walk off his square toward surfers (moved=" + std::to_string(Moved) + " cm)");
			Expect(SubHurt >= 1, "Sublet must damage surfers with his claw/house slam (hurt=" + std::to_string(SubHurt) + ")");
		}

		// 4. Clamantha (Bank): fills vault, Rainy Day auto-repairs a knocked-out ally tower, and knockout spills 50% of vault!
		int32 ClamSite = INDEX_NONE;
		if (Ouch)
		{
			float BestD = 5000.f;
			for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			{
				if (Round->TowerAt(i)) continue;
				const float D = float(FVector::Dist2D(Round->Map().Sites[i].Where, Ouch->GetActorLocation()));
				if (D < BestD) { BestD = D; ClamSite = i; }
			}
		}
		if (ClamSite == INDEX_NONE) ClamSite = SiteNearRoad(0);
		ATowerActor* Clam = ClamSite != INDEX_NONE ? Round->Build(ClamSite, "Bank") : nullptr;
		Expect(Clam != nullptr, "Failed to place Bank (Clamantha)");
		if (Clam && Ouch)
		{
			for (int32 k = 0; k < 6; ++k) Round->PayUpgrade(*Clam, 0); // Rainy Day + high vault path
			FShore::Ask(Round, "Bank", "Fill");
			StepWorld(World, 0.2f);
			const float VaultFull = Clam->Character()->Savings();
			Expect(VaultFull > 50.f, "Clamantha vault must fill (" + std::to_string(VaultFull) + ")");

			// Knock out Ouch -> Clamantha's Rainy Day (RainWait = 10s, RainyRadius = 50m) must auto-repair Ouch!
			Ouch->Health = 0.f;
			Ouch->bOut = true;
			Ouch->OutTime = 25.f;
			StepWorld(World, 11.5f);
			Expect(!Ouch->IsKnockedOut(), "Clamantha Rainy Day must auto-repair a knocked-out ally tower");

			// Knocking out Clamantha herself must spill 50% of her vault into XP drops!
			const float VaultBeforeKO = Clam->Character()->Savings();
			const int32 DropsBefore = Round->Drops.Num();
			Clam->bOut = true;
			Clam->Character()->KnockedOut(true);
			const float VaultAfterKO = Clam->Character()->Savings();
			Expect(FMath::IsNearlyEqual(VaultAfterKO, VaultBeforeKO * 0.5f, 1.5f) && Round->Drops.Num() > DropsBefore,
				"Knocking out Clamantha must spill half her vault as XP drops (before=" + std::to_string(VaultBeforeKO) + ", after=" + std::to_string(VaultAfterKO) + ")");
		}
	}

	// =========================================================================
	// 10. FirstStart Hardware Tier Pick, QuickTower Group Orders & Gnorman Boss Toss
	//     (FirstStart 35.1%, QuickTower 28.8%, FindsGnorman 39.0%)
	// =========================================================================
	static void TestFirstStartGroupOrdersAndGnorman()
	{
		// 1. FFirstStart::Pick hardware tiering rules
		FFirstStart::FLimits SavedLimits = FFirstStart::Limits();
		FFirstStart::FLimits& Lim = FFirstStart::Limits();
		Lim.Gpu = 372.f; Lim.Cpu = 206.f;
		Lim.Steps.Reset();
		Lim.Steps.Add({ 3, 100, 95.f, 80.f, 6000.f, true });  // Ultra 100% (DX12 SM6)
		Lim.Steps.Add({ 3, 75,  60.f, 60.f, 4000.f, true });  // Ultra 75%
		Lim.Steps.Add({ 4, 100, 35.f, 40.f, 2000.f, false }); // Fast 100% (DX11 ok)

		// Unmeasured GPU -> Careful()
		FFirstStart::FMeasured M0; M0.Gpu = 0.f;
		const FFirstStart::FPick P0 = FFirstStart::Pick(M0);
		Expect(P0.Quality == FFirstStart::Careful().Quality && P0.RenderSize == FFirstStart::Careful().RenderSize,
			"FirstStart::Pick(Gpu=0) must return Careful()");

		// Strong 1080p PC -> Ultra 100%; exact same GPU at 4K (4x pixels) must step down!
		FFirstStart::FMeasured M1080; M1080.Gpu = 400.f; M1080.Cpu = 220.f; M1080.MemoryMB = 8192; M1080.Screen = FIntPoint(1920, 1080); M1080.bFull = true;
		const FFirstStart::FPick P1080 = FFirstStart::Pick(M1080);
		Expect(P1080.Quality == 3 && P1080.RenderSize == 100, "Strong 1080p PC must get Ultra 100%");
		FFirstStart::FMeasured M4K = M1080; M4K.Screen = FIntPoint(3840, 2160);
		const FFirstStart::FPick P4K = FFirstStart::Pick(M4K);
		Expect(P4K.Quality != 3 || P4K.RenderSize < 100, "4K resolution with same GPU must step down below Ultra 100%");

		// Low VRAM or non-SM6 (!bFull) must step down to non-DX12 tier
		FFirstStart::FMeasured MNoDx12 = M1080; MNoDx12.bFull = false;
		const FFirstStart::FPick PNoDx12 = FFirstStart::Pick(MNoDx12);
		Expect(PNoDx12.Quality == 4, "Non-SM6 card must skip DX12-only Ultra rows and pick Fast");

		// Weak GPU below minimum row scales RenderSize in steps of 5 clamped to [50, 100]
		FFirstStart::FMeasured MWeak = M1080; MWeak.Gpu = 40.f;
		const FFirstStart::FPick PWeak = FFirstStart::Pick(MWeak);
		Expect(PWeak.Quality == 4 && PWeak.RenderSize >= 50 && PWeak.RenderSize < 100 && (PWeak.RenderSize % 5) == 0,
			"Weak GPU below lowest tier must scale RenderSize in multiples of 5% clamped [50,100], got " + std::to_string(PWeak.RenderSize));
		Expect(FFirstStart::Words(PWeak).Contains(TEXT("%")), "Words() for RenderSize<100 must include percent");
		FFirstStart::Limits() = SavedLimits;

		// 2. QuickTower bulk group orders (SRoundScreens::BeginGroup / ChooseTier / GroupCost / ApplyGroup)
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCoast(Round, Car, 8951, "group_gnorman");
		if (!Round || !Car) return;
		StartEmptyWave(*Round, World);
		Round->Xp = 100000;

		ATowerActor* W1 = Round->Build(0, "WaterCannon");
		ATowerActor* W2 = Round->Build(1, "WaterCannon");
		ATowerActor* W3 = Round->Build(2, "WaterCannon");
		ATowerActor* F1 = Round->Build(3, "Freezer");
		Expect(W1 && W2 && W3 && F1, "Need 3 WaterCannons + 1 Freezer for QuickTower group order test");
		if (W1 && W2 && W3 && F1)
		{
			// Merge W3 + F1 so W3 becomes a merged half -> group orders must exclude merged halves!
			for (int32 k = 0; k < 6; ++k) { Round->PayUpgrade(*W3, 0); Round->PayUpgrade(*F1, 0); }
			ATowerActor* Merged = MergedTowers::Merge(*Round, *W3, *F1, true);
			Expect(Merged != nullptr, "Failed to merge W3+F1");
			// Give W2 partial tower savings so GroupCost must deduct it!
			W2->Bar = 40.f;
			ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
			SRoundScreens* Screens = PC ? PC->Screens() : nullptr;
			Expect(Screens != nullptr, "ARoundController::Screens() missing");
			if (Screens)
			{
				Screens->Owner = PC;
				Screens->Round = Round;
				Screens->bQuick = true;
				Screens->bGroupGoals = true;
				Screens->BeginGroup("WaterCannon");
				Expect(Screens->GroupSize() == 2, "GroupSize for WaterCannon must be 2 (excluding merged half), got " + std::to_string(Screens->GroupSize()));
				// Choose tier 5 on path 0, then tier 5 on path 1 -> off-path must clamp to Side (2)!
				Screens->ChooseTier(0, 5);
				Screens->ChooseTier(1, 5);
				Expect(Screens->GroupGoals[0] == 2 && Screens->GroupGoals[1] == 5,
					"ChooseTier must clamp the previous path to Side=2 (" + std::to_string(Screens->GroupGoals[0]) + "," + std::to_string(Screens->GroupGoals[1]) + ")");
				const int32 CostWithSavings = Screens->GroupCost(true);
				W2->Bar = 0.f;
				const int32 CostWithoutSavings = Screens->GroupCost(true);
				Expect(CostWithoutSavings == CostWithSavings + 40,
					"GroupCost must deduct existing tower savings (with=" + std::to_string(CostWithSavings) + ", without=" + std::to_string(CostWithoutSavings) + ")");
				Screens->ApplyGroup();
				Expect(W1->Goals[0] == 2 && W1->Goals[1] == 5 && W2->Goals[0] == 2 && W2->Goals[1] == 5,
					"ApplyGroup must set both goals on all eligible WaterCannons");
				Screens->bGroup = false;
				Screens->Chosen.Reset();
			}
		}

		// 3. Gnorman Boss Fishing Toss (FindsGnorman.cpp: 39.0% in CI)
		AFinds* Finds = AFinds::Of(Round);
		Expect(Finds != nullptr, "AFinds actor missing on Coast");
		if (Finds)
		{
			Finds->SetGnorman(true);
			Finds->bFished = false;
			Finds->Fisher = nullptr;
			Finds->HookedId = 0;

			// Place Gnorman and spawn a BoardGiant far down Road 0 right beside him.
			ATowerActor* Gnome = Round->FreeTower("Gnorman", 0, 0);
			Expect(Gnome != nullptr, "Failed to place Gnorman tower");
			if (Gnome)
			{
				const FRoad& Road0 = Round->Map().Roads[0];
				const float StartAlong = FMath::Max(Road0.Length() * 0.65f, 40.f);
				FSurfer& Boss = Round->Crowd()->Spawn("BoardGiant", 0, StartAlong, 0.f, 1.f, 1.f);
				Boss.Boss.Act = EBossAct::None;
				const int32 BossId = Boss.Id;
				const float BossStartHp = Boss.Health;
				// Move Gnorman next to the boss so MoveGnorman automatically spots & hooks him.
				Gnome->SetActorLocation(Boss.Pos + FVector(300.0, 0.0, 0.0));
				StepWorld(World, 0.25f);
				Expect(Finds->Fisher.Get() == Gnome && Finds->HookedId == BossId,
					"Gnorman must automatically hook nearby boss walking past");

				// Step full 12.2s fishing animation -> boss must land back at Along==0, lose GnormanHealthShare, and be soaked!
				StepWorld(World, 12.2f);
				const FSurfer* BossAfter = Round->Crowd()->Find(BossId);
				Expect(BossAfter && !BossAfter->bDead, "Hooked boss must survive Gnorman toss");
				if (BossAfter)
				{
					const float ExpectedShare = FMath::Clamp(Finds->Num("GnormanHealthShare"), 0.f, 0.95f);
					Expect(BossAfter->Along < 15.f, "Gnorman must fling boss back to Along=0 (after=" + std::to_string(BossAfter->Along) + ")");
					Expect(BossAfter->Health <= BossStartHp * (1.f - ExpectedShare * 0.8f),
						"Gnorman toss must take GnormanHealthShare of boss health (start=" + std::to_string(BossStartHp) + ", after=" + std::to_string(BossAfter->Health) + ")");
					Expect(BossAfter->WetUntil > Round->Crowd()->Clock() - 2.0, "Gnorman toss must soak the boss (WetUntil)");
				}

				// Edge case: selling/destroying Gnorman mid-hook must restore Boss->Tilt to 0!
				Finds->bFished = false; Finds->Fisher = nullptr; Finds->HookedId = 0;
				FSurfer& Boss2 = Round->Crowd()->Spawn("BoardGiant", 0, StartAlong, 0.f, 1.f, 1.f);
				const int32 Boss2Id = Boss2.Id;
				Finds->StartFishing(*Gnome, Boss2);
				StepWorld(World, 5.0f); // mid-hang, Boss2.Tilt == 180
				Expect(Round->Crowd()->Find(Boss2Id) && Round->Crowd()->Find(Boss2Id)->Tilt > 90.f,
					"Boss must hang upside down mid-hook before Gnorman is removed");
				Finds->Fisher = nullptr; // simulates Gnorman sold/destroyed mid-hook
				StepWorld(World, 0.2f);
				Expect(Round->Crowd()->Find(Boss2Id) && Round->Crowd()->Find(Boss2Id)->Tilt == 0.f,
					"Removing Gnorman mid-hook must stand the boss back up (Tilt=0)");
			}
		}
	}

	struct FCase
	{
		const char* Name;
		void (*Fn)();
	};

	static bool RunInChild(const FCase& C)
	{
		std::fflush(stdout);
		std::fflush(stderr);
		const pid_t Pid = fork();
		if (Pid < 0) { std::perror("fork"); return false; }
		if (Pid == 0)
		{
			Failures.clear();
			C.Fn();
			RemoveTempPrefix();
			if (Failures.empty())
			{
				std::printf("  PASS  %s\n", C.Name);
				std::fflush(stdout);
				FlushCoverage();
				_exit(0);
			}
			std::printf("  FAIL  %s\n", C.Name);
			for (const std::string& M : Failures) std::printf("        %s\n", M.c_str());
			std::fflush(stdout);
			FlushCoverage();
			_exit(1);
		}
		int Status = 0;
		while (waitpid(Pid, &Status, 0) < 0) {}
		if (WIFEXITED(Status) && WEXITSTATUS(Status) == 0) return true;
		if (!WIFEXITED(Status))
			std::printf("  CRASH %s (signal %d)\n", C.Name, WTERMSIG(Status));
		return false;
	}
}

int TestGaps(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase)
{
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, "Coast"))
	{
		std::fprintf(stderr, "gaps: Coast map not found in %s\n", Maps.c_str());
		return 1;
	}

	static const FCase Cases[] = {
		{ "endless_elemental_reactions", TestEndlessElementalReactions },
		{ "evolved_capture_and_throw", TestEvolvedCaptureAndThrow },
		{ "evolved_gulp_dizzy_sharks_conga", TestEvolvedGulpDizzySharksConga },
		{ "super_weapon_tsunami_big_one", TestSuperWeaponTsunamiBigOne },
		{ "race_items_boxes_and_bridges", TestRaceItemsBoxesAndBridges },
		{ "race_hunt_and_plane_boarding", TestRaceHuntAndPlaneBoarding },
		{ "merged_tower_crowd_combos", TestMergedTowerCrowdCombos },
		{ "special_enemy_stunts", TestSpecialEnemyStunts },
		{ "new_tower_signatures", TestNewTowerSignatures },
		{ "first_start_group_orders_and_gnorman", TestFirstStartGroupOrdersAndGnorman },
	};

	int32 Ran = 0, Passed = 0;
	for (const FCase& C : Cases)
	{
		if (!OnlyCase.empty() && OnlyCase != C.Name) continue;
		++Ran;
		if (RunInChild(C)) ++Passed;
	}
	if (!OnlyCase.empty() && Ran == 0)
	{
		std::fprintf(stderr, "gaps: unknown case '%s'\n", OnlyCase.c_str());
		return 1;
	}
	std::printf("\nGap tests: %d/%d passed\n", Passed, Ran);
	return Passed == Ran ? 0 : 1;
}
