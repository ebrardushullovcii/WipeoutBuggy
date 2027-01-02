// Focused integration tests for high-risk gameplay mechanics that scenario .txt files
// cannot directly invoke: all 15 active car tricks + ShoppingCart (CarTrick, CarTricksMore,
// NewCarTricks, HomeCarTricks), both thrown road items (Items, ItemActs), and Endless mode
// swaps, undo, tier-6 both paths, sell, move, and full-chest rewards (Endless.cpp).
// Each test group runs in a forked child process after loading Coast once so singletons
// start clean and crashes are caught per test.
#include <cstdlib>
#include <unordered_map>
#include <map>
#include <array>
#include "Stage.h"
#include "BreakingWaves.h"
#include "Checksum.h"
#include "SpeedSwitches.h"
#include "LootField.h"
#include "RoundTest.h"
#include "TowerAct.h"
#include "ShoreKit.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildUndo.h"
#include "Components/BoxComponent.h"
#include "CarTrick.h"
#include "Crowd.h"
#include "CrowdArrow.h"
#include "CalmScreen.h"
#include "RaceScreens.h"
#include "DamFinale.h"
#include "Endless.h"
#include "EndlessScreen.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundScreens.h"
#include "Engine/World.h"
#include "EngineSound.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "HomeCars.h"
#include "InputCoreTypes.h"
#include "Items.h"
#include "Loadout.h"
#include "MaxAct.h"
#include "MergedTowers.h"
#include "Moments.h"
#include "NewCars.h"
#include "NewCarLooks.h"
#include "HeightOccluder.h"
#include "PhoneCpu.h"
#include "PhoneHeat.h"
#include "PhoneSettings.h"
#include "PhoneUnseen.h"
#include "WorldOff.h"
#include "PhonePoseCache.h"
#include "PhoneSleep.h"
#include "WeaponStormGrid.h"
#include "Profile.h"
#include "SeeCar.h"
#include "ViewCull.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RouteFinder.h"
#include "SoundBoard.h"
#include "TankGuards.h"
#include "ShutIn.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "WaterShow.h"
#include "MapGuards.h"
#include "TownGuards.h"
#include "CreekGuards.h"
#include "TowerActor.h"
#include "TowerSale.h"
#include "TowTower.h"
#include "RoundClock.h"
#include "Trucks.h"
#include "WhistlerAct.h"
#include "WeaponWalkabout.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponTells.h"
#include "WeaponTrick.h"
#include "RaceBonuses.h"
#include "MenuRaceCar.h"
#include "BuggyTuning.h"
#include "TunePanel.h"
#include "RaceData.h"
#include "RaceBrain.h"
#include "RaceHunt.h"
#include "RaceRival.h"
#include "RaceWatch.h"
#include "CarModels.h"
#include "MenuScreens.h"
#include "RaceController.h"
#include "RoundController.h"
#include "RoundScreens.h"
#include "RaceDirector.h"
#include "RaceFlight.h"
#include "RaceGameMode.h"
#include "RoundController.h"
#include "LensClear.h"
#include "RaceSettings.h"
#include "RaceSound.h"
#include "Surprises.h"
#include "LegacyPad.h"
#include "PadRumble.h"
#include "RacePlane.h"
#include "RaceTrack.h"
#include "InputKeyEventArgs.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <functional>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	static std::vector<std::string> Failures;

	static void Expect(bool bCond, const std::string& Msg)
	{
		if (!bCond) Failures.push_back(Msg);
	}

	static bool Finite3(const FVector& V)
	{
		return std::isfinite(V.X) && std::isfinite(V.Y) && std::isfinite(V.Z);
	}

	static ARoundGame* FindRound(UWorld* W)
	{
		for (TActorIterator<ARoundGame> It(W); It; ++It) return *It;
		return nullptr;
	}

	static void StepWorld(UWorld* W, float Seconds, float Dt = 1.f / 60.f)
	{
		const int32 Steps = FMath::Max(1, FMath::RoundToInt(Seconds / Dt));
		for (int32 i = 0; i < Steps && !FStage::bQuit; ++i) W->Step(Dt);
	}

	static bool CheckAllFinite(const ARoundGame& Round, const std::string& Tag)
	{
		if (const ABuggyPawn* Car = Round.Car())
		{
			if (!Finite3(Car->GetActorLocation()) || !Finite3(Car->GetState().Velocity))
			{
				Failures.push_back(Tag + ": non-finite car transform or velocity");
				return false;
			}
		}
		for (const FSurfer& S : Round.Crowd()->Surfers)
		{
			if (!Finite3(S.Pos) || !std::isfinite(S.Health))
			{
				Failures.push_back(Tag + ": non-finite surfer position or health");
				return false;
			}
		}
		return true;
	}

	/** Opens a clean Coast round with the robot player idle so tests control the car directly. */
	static UWorld* OpenCleanCoast(ARoundGame*& OutRound, ABuggyPawn*& OutCar, int32 Seed = 1)
	{
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-" + std::to_string(Seed);
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=%d -ProfileDir=%s"), Seed, UTF8_TO_TCHAR(Dir.c_str())), Seed);
		OutRound = FindRound(W);
		Expect(OutRound != nullptr, "RoundGame not found");
		if (!OutRound) return W;
		OutCar = OutRound->Car();
		Expect(OutCar != nullptr, "BuggyPawn not found");
		if (!OutCar) return W;
		if (OutRound->Arms())
		{
			// Drop starting weapon so trick/item damage is attributable cleanly.
			OutRound->Arms()->Load.Weapons.Reset();
			OutRound->Arms()->Load.Effects.Reset();
			OutRound->Arms()->Load.AddUp();
			OutRound->Arms()->Refresh();
		}
		OutRound->Xp = 50000;
		OutRound->Health = OutRound->MaxHealth = 5000.f;
		OutRound->TankHealth = OutRound->TankMax = 5000.f;
		StepWorld(W, 0.1f);
		return W;
	}

	/** Picks a flat road-1 spot and direction, places the car cleanly, and optionally spawns surfers ahead. */
	static void PlaceCarAndCrowd(UWorld* W, ARoundGame* Round, ABuggyPawn* Car, float Along, float CarSpeed, float LiftCm, int32 SurferCount, bool bAddBoss, bool bAddFlyer, FVector& OutCrowdCenter)
	{
		const FRoad& R = Round->Map().Roads[0];
		const FVector2f P0 = R.At(Along), P1 = R.At(Along + 12.f);
		const FVector2f Fwd2 = (P1 - P0).GetSafeNormal();
		const FVector Fwd(Fwd2.X, Fwd2.Y, 0.f);
		const float Z0 = Round->Crowd()->Ground(P0, 1500.f);
		if (LiftCm > 0.f)
		{
			Car->PlaceAt(FVector(P0.X, P0.Y, Z0), Fwd, CarSpeed);
			Car->SetActorLocation(Car->GetActorLocation() + FVector(0.0, 0.0, double(LiftCm)), false, nullptr, ETeleportType::TeleportPhysics);
		}
		else
		{
			Car->PlaceAt(FVector(P0.X, P0.Y, Z0), Fwd, CarSpeed);
		}

		const FVector2f Ahead = P0 + Fwd2 * 600.f; // 6 m in front of car
		const float ZAhead = Round->Crowd()->Ground(Ahead, 1500.f);
		OutCrowdCenter = FVector(Ahead.X, Ahead.Y, ZAhead);

		for (int32 i = 0; i < SurferCount; ++i)
		{
			const float Angle = (float(i) / FMath::Max(SurferCount, 1)) * 2.f * PI;
			const float Rad = 120.f + (i % 3) * 140.f;
			const FVector2f At = Ahead + FVector2f(FMath::Cos(Angle) * Rad, FMath::Sin(Angle) * Rad);
			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, Along + 6.f, 0.f, 1.f, 0.1f);
			S.Pos = S.Was = FVector(At.X, At.Y, Round->Crowd()->Ground(At, 1500.f) + S.Lift);
			++Round->WaveSize;
		}
		if (bAddBoss)
		{
			const FVector2f At = Ahead + Fwd2 * 250.f;
			FSurfer& B = Round->Crowd()->Spawn("SurfVan", 0, Along + 8.f, 0.f, 1.f, 0.1f);
			B.Pos = B.Was = FVector(At.X, At.Y, Round->Crowd()->Ground(At, 1500.f) + B.Lift);
			++Round->WaveSize;
		}
		if (bAddFlyer)
		{
			const FVector2f At = Ahead - Fwd2 * 100.f;
			FSurfer& F = Round->Crowd()->Spawn("KiteSurfer", 0, Along + 5.f, 0.f, 1.f, 0.1f);
			F.Pos = F.Was = FVector(At.X, At.Y, Round->Crowd()->Ground(At, 1500.f) + F.Lift);
			++Round->WaveSize;
		}
		(void)W;
	}

	// ================================================================ 1. Active car tricks (all 15 + ShoppingCart)

	static void TestCarTrick(FName CarName, bool bNeedsAir, float StartSpeed, bool bNeedsTargetTower)
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 7);
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(W, 0.1f);

		// Build a tower on a road-adjacent square so tower-interacting tricks/bonuses have a live tower.
		if (bNeedsTargetTower)
		{
			for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
				if (Round->Build(s, "WaterCannon")) break;
		}

		Car->DriveThis(CarName);
		Round->ResetTrick();
		const std::string Tag = std::string("CarTrick:") + ToUtf8(*CarName.ToString());
		Expect(Car->Model().Name == CarName, Tag + ": DriveThis did not switch car model");
		Expect(Round->Trick.Exists(), Tag + ": Trick.Exists() is false");

		FVector CrowdCenter;
		// Place car on flat stretch of Road 0 (180m) with no surfers yet so suspension settles cleanly.
		PlaceCarAndCrowd(W, Round, Car, 180.f, StartSpeed, bNeedsAir ? 600.f : 0.f, 0, false, false, CrowdCenter);

		if (bNeedsAir)
		{
			// Let the car be airborne long enough to pass AirTime >= 0.15s before slamming down.
			StepWorld(W, 0.25f);
		}
		else
		{
			// Step until wheels are grounded (and speed >= 6.5 m/s for Motorcycle Wheelie), up to 1.5s.
			FBuggyInput Gas;
			Gas.Throttle = StartSpeed > 0.f ? 1.f : 0.f;
			for (int32 i = 0; i < 90; ++i)
			{
				Car->bAutoDrive = true;
				Car->AutoInput = Gas;
				W->Step(1.f / 60.f);
				const FBuggyState& St = Car->GetState();
				if (St.GroundedWheels >= 2 && (CarName != "Motorcycle" || St.ForwardSpeed >= 650.f) && i >= 6) break;
			}
		}

		// Spawn surfers + boss right in front of the settled car so every trick has live targets!
		{
			const FVector CurPos = Car->GetActorLocation();
			const FVector CurFwd = Car->GetActorForwardVector().GetSafeNormal2D();
			const FVector2f Ahead(float(CurPos.X + CurFwd.X * 500.0), float(CurPos.Y + CurFwd.Y * 500.0));
			for (int32 i = 0; i < 14; ++i)
			{
				const float Angle = (float(i) / 14.f) * 2.f * PI;
				const float Rad = 100.f + (i % 3) * 140.f;
				const FVector2f P = Ahead + FVector2f(FMath::Cos(Angle) * Rad, FMath::Sin(Angle) * Rad);
				FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 186.f, 0.f, 1.f, 0.1f);
				S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + S.Lift);
				++Round->WaveSize;
			}
			const FVector2f BP = Ahead + FVector2f(float(CurFwd.X * 250.0), float(CurFwd.Y * 250.0));
			FSurfer& B = Round->Crowd()->Spawn("SurfVan", 0, 188.f, 0.f, 1.f, 0.1f);
			B.Pos = B.Was = FVector(BP.X, BP.Y, Round->Crowd()->Ground(BP, 1500.f) + B.Lift);
			++Round->WaveSize;
		}

		Round->Trick.MakeReady();
		const int32 UsedBefore = Round->Trick.Used;
		const bool bPressed = Round->Trick.Press(*Round);
		Expect(bPressed, Tag + ": Trick.Press() returned false (Grounded=" + std::to_string(Car->GetState().GroundedWheels) + ", FwdSpd=" + std::to_string(int(Car->GetState().ForwardSpeed)) + ", AirT=" + std::to_string(Car->GetState().AirTime) + ")");
		Expect(Round->Trick.Used == UsedBefore + 1, Tag + ": Trick.Used did not increment");

		bool bSawWheelieRate = false;
		// Drive gently into the crowd during the trick so Meets() / collision paths execute too.
		FBuggyInput Drive;
		Drive.Throttle = 0.6f;

		for (int32 step = 0; step < 360; ++step) // 6 seconds at 60 Hz
		{
			if (step == 60) Drive.Steer = 0.3f;
			if (step == 120) Drive.Steer = -0.3f;
			Car->bAutoDrive = true;
			Car->AutoInput = Drive;
			W->Step(1.f / 60.f);
			if (CarName == "Motorcycle" && Round->Trick.FireRate() > 0.f) bSawWheelieRate = true;
		}

		if (CarName == "Motorcycle") Expect(bSawWheelieRate, Tag + ": Wheelie never raised FireRate()");
		// Ensure trick completed cleanly or can be dropped cleanly.
		if (Round->Trick.IsOn()) Round->Trick.Drop(*Round);
		Expect(!Round->Trick.IsOn(), Tag + ": Trick still active after completion/drop");
		CheckAllFinite(*Round, Tag);
	}

	static void TestOriginalGrounds()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 817);
		if (!Round || !Car) return;
		struct FCase { FName Model, Ground; float Drift, Jump; };
		const FCase Cases[] = {
			{ "Buggy", "Grass", .4f, .4f }, { "Motorcycle", "Dirt", .4f, .4f },
			{ "MonsterTruck", "Sand", 0.f, .6f }, { "TowTruck", "Dirt", .6f, 0.f },
			{ "IceCreamTruck", "Sand", .4f, .4f }
		};
		for (const FCase& Entry : Cases)
		{
			Expect(FMath::IsNearlyEqual(FNewCars::GroundBonus(Entry.Model, Entry.Ground, true), Entry.Drift, .001f), "Favorite ground: wrong drift bonus");
			Expect(FMath::IsNearlyEqual(FNewCars::GroundBonus(Entry.Model, Entry.Ground, false), Entry.Jump, .001f), "Favorite ground: wrong landing bonus");
			Expect(FNewCars::GroundBonus(Entry.Model, "Mud", true) == 0.f, "Favorite ground: rewarded wrong terrain");
			Expect(!FNewCars::GroundText(Entry.Model).IsEmpty(), "Favorite ground: menu line missing");
		}
		Car->State.Ground = EBuggyGround::Grass;
		FBuggyLanding L;
		L.bClean = true;
		Expect(FMath::IsNearlyEqual(FNewCars::Landed(*Round, L, .5f), .2f, .001f), "Favorite ground: actual buggy landing");
		const TGuardValue<bool> Off(FNewCars::bOlderCars, false);
		for (const FCase& Entry : Cases)
			Expect(FNewCars::GroundText(Entry.Model).IsEmpty() && FNewCars::GroundBonus(Entry.Model, Entry.Ground, true) == 0.f, "Favorite ground: older cars switch ignored");
		Expect(FNewCars::Landed(*Round, L, .5f) == 0.f, "Favorite ground: buggy kept landing bonus");
		Expect(FNewCars::GroundBonus("Lawnmower", "Grass", true) > 0.f, "Favorite ground: new cars lost their bonus");
	}

	static void TestAllCarTricksGroup1()
	{
		TestCarTrick("Buggy", false, 12.f, true);
		TestCarTrick("Motorcycle", false, 14.f, true);
		TestCarTrick("MonsterTruck", true, 8.f, true);
		TestCarTrick("TowTruck", false, 8.f, true);
		TestCarTrick("IceCreamTruck", false, 8.f, true);
	}

	static void TestAllCarTricksGroup2()
	{
		TestCarTrick("Lawnmower", false, 10.f, true);
		TestCarTrick("BumperCar", false, 12.f, true);
		TestCarTrick("SwanBoat", false, 12.f, true);
		TestCarTrick("Dragster", false, 18.f, true);
		TestCarTrick("StretchLimo", false, 10.f, true);
	}

	static void TestAllCarTricksGroup3()
	{
		TestCarTrick("SnowCat", false, 10.f, true);
		TestCarTrick("PopcornHarvester", false, 10.f, true);
		TestCarTrick("RunawayPiano", false, 10.f, true);
		TestCarTrick("LostLuggage", false, 12.f, true);
		TestCarTrick("FlyingSaucer", false, 10.f, true);
	}

	static void TestShoppingCartDrivesCleanly()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 11);
		if (!Round || !Car) return;
		Round->StartWave();
		Car->DriveThis("ShoppingCart");
		Round->ResetTrick();
		Expect(Car->Model().Name == "ShoppingCart", "ShoppingCart: DriveThis did not switch model");
		FBuggyInput Gas;
		Gas.Throttle = 0.8f;
		for (int32 i = 0; i < 120; ++i)
		{
			Car->bAutoDrive = true;
			Car->AutoInput = Gas;
			W->Step(1.f / 60.f);
		}
		CheckAllFinite(*Round, "ShoppingCart");
	}

	// ================================================================ 2. Thrown road items (Items.cpp + ItemActs.cpp)

	static void TestGrandpaSleepAndWake()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 21);
		if (!Round || !Car) return;
		AItemThrower* Thrower = Round->Items();
		Expect(Thrower != nullptr, "Grandpa: Round->Items() is null");
		if (!Thrower) return;

		Round->StartWave();
		StepWorld(W, 0.1f);
		Round->Crowd()->Clear();

		FVector CrowdCenter;
		PlaceCarAndCrowd(W, Round, Car, 220.f, 0.f, 0.f, 2, false, false, CrowdCenter);
		StepWorld(W, 0.1f);

		// Throw Grandpa (slot 0) straight onto the 2 surfers (< SleepsBelow = 4): he must stay asleep.
		Expect(Thrower->Left(0) >= 1, "Grandpa: slot 0 not ready at start of wave");
		Thrower->Press(0, EKeys::Q);
		Thrower->Aim(FVector2f::ZeroVector, 0.25f);
		Expect(Thrower->IsHeld(), "Grandpa: IsHeld() false after Press+Aim");
		Thrower->Throw(0, CrowdCenter, false);
		Thrower->Cancel();
		Expect(Thrower->Left(0) == 0, "Grandpa: slot 0 count did not decrement");

		StepWorld(W, 3.0f);
		Expect(Thrower->Beaten[0] == 0, "Grandpa: shouted with only 2 surfers nearby (expected sleep below 4)");

		// Now bring 8 slowed/high-HP surfers + a boss + a flyer right on top of sleeping Grandpa so they remain
		// inside WakeReach for WakeSeconds and wake him up!
		const FVector2f GrandpaAt = Thrower->LastAt(0);
		const FVector2f WakeSpot = GrandpaAt.IsNearlyZero() ? FVector2f(CrowdCenter.X, CrowdCenter.Y) : GrandpaAt;
		for (int32 i = 0; i < 8; ++i)
		{
			const float A = float(i) * (2.f * PI / 8.f);
			const FVector2f P = WakeSpot + FVector2f(FMath::Cos(A) * 120.f, FMath::Sin(A) * 120.f);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, 226.f, 0.f, 1.f, 0.1f);
			S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + S.Lift);
			Round->Crowd()->Stop(S, 3.f, false); // keep them right beside Grandpa long enough to wake him
			++Round->WaveSize;
		}
		{
			const FVector2f P = WakeSpot + FVector2f(120.f, 0.f);
			FSurfer& B = Round->Crowd()->Spawn("SurfVan", 0, 226.f, 0.f, 1.f, 0.1f);
			B.Pos = B.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + B.Lift);
			++Round->WaveSize;
		}
		{
			const FVector2f P = WakeSpot - FVector2f(120.f, 0.f);
			FSurfer& F = Round->Crowd()->Spawn("KiteSurfer", 0, 226.f, 0.f, 1.f, 0.1f);
			F.Pos = F.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + F.Lift);
			++Round->WaveSize;
		}

		StepWorld(W, 6.0f);
		Expect(Thrower->Beaten[0] >= 5, "Grandpa: did not wake and hit crowd once >= 4 surfers arrived (Beaten[0]=" + std::to_string(Thrower->Beaten[0]) + ")");
		Thrower->Fill();
		Expect(Thrower->Left(0) >= 1, "Grandpa: Fill() did not restore slot 0");
		CheckAllFinite(*Round, "Grandpa");
	}

	static void TestGoatChaseAndButt()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 22);
		if (!Round || !Car) return;
		AItemThrower* Thrower = Round->Items();
		if (!Thrower) { Failures.push_back("Goat: Round->Items() is null"); return; }

		Round->StartWave();
		StepWorld(W, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		FVector CrowdCenter;
		PlaceCarAndCrowd(W, Round, Car, 60.f, 0.f, 0.f, 12, true, true, CrowdCenter);
		StepWorld(W, 0.1f);

		// Aim via Press/Aim/Release to exercise aiming ring + crowd snap too.
		Thrower->Press(1, EKeys::E);
		Thrower->Aim(FVector2f(50.f, 50.f), 0.35f);
		Expect(Thrower->IsAiming(), "Goat: IsAiming() false after 0.35s hold");
		Thrower->Release(1, EKeys::E);
		Expect(!Thrower->IsHeld(), "Goat: still held after Release");
		Expect(Thrower->Left(1) == 0, "Goat: slot 1 did not decrement");

		// Step long enough for the goat to fly, land, chase, and headbutt multiple surfers.
		StepWorld(W, 10.0f);
		Expect(Thrower->Beaten[1] >= 2, "Goat: did not headbutt surfers after landing (Beaten[1]=" + std::to_string(Thrower->Beaten[1]) + ")");
		Thrower->Fill();
		Expect(Thrower->Left(1) >= 1, "Goat: Fill() did not restore slot 1");
		CheckAllFinite(*Round, "Goat");
	}

	/** They grow with the waves, get ready again within one, and the car's turning leaves the ring where it is. */
	static void TestItemsGrowAndStay()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 23);
		if (!Round || !Car) return;
		AItemThrower* Thrower = Round->Items();
		if (!Thrower) { Failures.push_back("Items grow: Round->Items() is null"); return; }
		Expect(AItemThrower::StepAt(0, 1) == 0 && AItemThrower::StepAt(0, 7) == 0 && AItemThrower::StepAt(0, 8) == 1 && AItemThrower::StepAt(1, 17) == 1 && AItemThrower::StepAt(1, 18) == 2 && AItemThrower::StepAt(0, 60) == 2, "Items grow: wrong steps for the waves");
		Round->StartWave();
		StepWorld(W, 0.1f);

		// The same sixty people for one Grandpa and for five. A tougher crowd, so nobody is beaten before the count.
		int32 Hit[2] = { 0, 0 };
		for (int32 Big = 0; Big < 2; ++Big)
		{
			AItemThrower::ForcedStep = Big ? 3 : 1;
			Round->Crowd()->Clear(); Round->SkipQueue(); Thrower->Reset();
			FVector Center;
			PlaceCarAndCrowd(W, Round, Car, 60.f, 0.f, 0.f, 0, false, false, Center);
			for (int32 i = 0; i < 60; ++i)
			{
				const float A = i * 2.4f, Far = 200.f + i * 35.f;
				const FVector2f P(Center.X + FMath::Cos(A) * Far, Center.Y + FMath::Sin(A) * Far);
				FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 66.f, 0.f, 50.f, 0.1f);
				S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + S.Lift);
				++Round->WaveSize;
			}
			Thrower->Throw(0, Center, false);
			StepWorld(W, 4.5f);
			Hit[Big] = Thrower->Beaten[0];
			Expect(Thrower->Told(0) == Hit[Big], "Items grow: the count beside the picture isn't what he hit");
			// Six goats at most, and all of them gone again in the end
			Thrower->Throw(1, Center, false);
			int32 Goats = 0;
			for (const auto& B : Thrower->Flying) Goats += B.bUsed && B.Slot == 1;
			Expect(Goats == (Big ? 6 : 1), "Items grow: " + std::to_string(Goats) + " goats");
			StepWorld(W, 6.f);
			Expect(Thrower->Beaten[1] > 0, "Items grow: the goats hit nobody");
			CheckAllFinite(*Round, "Items grow");
		}
		Expect(Hit[0] >= 10 && Hit[1] > Hit[0], "Items grow: one Grandpa hit " + std::to_string(Hit[0]) + ", five hit " + std::to_string(Hit[1]));
		AItemThrower::ForcedStep = 0;

		// Ready again within the wave
		if (Round->Crowd()->Alive() > 0 && Round->GetPhase() == ERoundPhase::Fighting)
		{
			Thrower->Reset(); Thrower->Throw(0, Car->GetActorLocation(), false);
			Expect(Thrower->Left(0) == 0, "Items: still one left after the throw");
			Thrower->Wait[0] = AItemThrower::AgainOf(0) - .5f;
			StepWorld(W, 1.f);
			Expect(Round->GetPhase() != ERoundPhase::Fighting || Thrower->Left(0) == 1, "Items: not ready again after its time");
		}

		// Nobody around: the car turns a little under the ring, and the ring stays on its side of the world.
		Round->Crowd()->Clear(); Thrower->Reset();
		if (Thrower->MayThrow())
		{
			Thrower->Press(1, EKeys::E);
			Thrower->Aim(FVector2f::ZeroVector, .25f);
			Expect(Thrower->IsAiming(), "Items: not aiming after a quarter of a second");
			Thrower->bByHand = true;
			const FVector2f Before = Thrower->FromCar;
			Car->PlaceAt(Car->GetActorLocation(), Car->GetActorForwardVector().RotateAngleAxis(10., FVector::UpVector), 0.f);
			Thrower->Aim(FVector2f::ZeroVector, .01f);
			Expect(FVector2f::Distance(Before, Thrower->FromCar) < 50.f, "Items: the car's turning moved the ring");
			Thrower->Cancel();
		}
	}

	// ================================================================ 3. Endless rules (Endless.cpp)

	static void TestSubletShipping()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 812);
		if (!Round || !Car) return;
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		ATowerActor* Crab = Round->FreeTower("HermitCrab", 6, 6);
		Expect(Crab && Crab->Tier[1] == 6 && AEndless::LookOf(Round, *Crab).X == 6, "Shipping: need a hotel with both paths bought");
		if (!Crab || !Crab->Act) { Expect(false, "Shipping: no tower act"); return; }
		// Pick a valid landing spot, far enough that walking cannot pass the check.
		for (const FTowerSite& Site : Round->Map().Sites)
		{
			if (FVector::Dist2D(Site.Where, Crab->GetActorLocation()) < 5000.f) continue;
			Car->PlaceAt(Site.Where - FVector(2500, 0, 0), FVector::ForwardVector, 0.f);
			const FVector To = Car->GetActorLocation() + Car->GetActorForwardVector() * 2500.f;
			float Z = 0;
			if (!FShore::CanStand(*Round, FVector2f(To.X, To.Y), To.Z + 60.f, Z)) continue;
			Expect(FShore::Ask(Round, "HermitCrab", "ShipMe"), "Shipping: request failed");
			TArray<FSurfer*> Empty;
			for (int i = 0; i < 105; ++i) Crab->Act->Think(1.f / 60.f, Empty);
			Expect(FVector::Dist2D(Crab->GetActorLocation(), To) < 10.f, "Shipping: hotel never emerged at the delivery point");
			return;
		}
		Expect(false, "Shipping: no free destination");
	}

	static void TestEndlessSwapsUndoAndTowers()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 31);
		if (!Round || !Car) return;

		AEndless* Endless = AEndless::Of(Round);
		Expect(Endless != nullptr, "Endless: AEndless::Of(Round) is null");
		if (!Endless) return;

		// Before endless: CanSwap() must be false, BothPaths must be false.
		Expect(!Endless->CanSwap(), "Endless: CanSwap() true before entering endless");
		Expect(!AEndless::BothPaths(Round), "Endless: BothPaths() true before entering endless");

		// Enter endless mode cleanly between waves.
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		Round->WaveNow = 31;
		Round->UsualWaves = 30;
		StepWorld(W, 0.05f);

		Expect(Endless->CanSwap(), "Endless: CanSwap() false in Ready phase of endless");
		Expect(AEndless::BothPaths(Round), "Endless: BothPaths() false in endless");

		// Equip weapons and effects, including a merged weapon with an explicit BornIn wave.
		FLoadout& Load = Round->Arms()->Load;
		Load.Give("SquirtGun", 4);
		Load.Give("Tsunami", 1);
		Load.Give("BiggerArea", 2);
		Round->Arms()->Refresh();
		Round->Arms()->SetBornIn("Tsunami", 10);
		Expect(Round->Arms()->BornIn("Tsunami") == 10, "Endless: SetBornIn did not set Tsunami born wave");

		const TArray<FName> WChoices = Endless->Choices(false);
		const TArray<FName> EChoices = Endless->Choices(true);
		Expect(WChoices.Num() > 5, "Endless: Choices(false) returned too few weapons");
		Expect(EChoices.Num() > 5, "Endless: Choices(true) returned too few effects");
		Expect(!WChoices.Contains("SquirtGun"), "Endless: Choices(false) included already-carried weapon");
		Expect(!WChoices.Contains("Tsunami"), "Endless: Choices(false) included super weapon");
		Expect(!EChoices.Contains("BiggerArea"), "Endless: Choices(true) included already-carried effect");

		// Weapon swap + Undo restores exact prior level.
		const FName NewW = WChoices[0];
		Expect(Endless->Replace("SquirtGun", NewW), "Endless: Replace(SquirtGun) failed");
		Expect(Load.WeaponLevel("SquirtGun") == 0 && Load.WeaponLevel(NewW) >= 1, "Endless: Replace did not swap weapon");
		Expect(Endless->CanUndo(), "Endless: CanUndo() false right after weapon Replace");
		Expect(Endless->Undo(), "Endless: Undo() failed for weapon");
		Expect(Load.WeaponLevel("SquirtGun") == 4 && Load.WeaponLevel(NewW) == 0, "Endless: Undo did not restore SquirtGun L4");

		// Merged weapon swap + Undo with bUndoKeepsSize=true restores BornIn wave (owner's rule).
		AEndless::bUndoKeepsSize = true;
		Expect(Endless->Replace("Tsunami", NewW), "Endless: Replace(Tsunami) failed");
		Expect(Endless->Undo(), "Endless: Undo(Tsunami) failed");
		Expect(Round->Arms()->BornIn("Tsunami") == 10, "Endless: Undo did not preserve merged weapon BornIn=10");

		// Merged weapon swap + Undo with bUndoKeepsSize=false does NOT keep old BornIn=10.
		AEndless::bUndoKeepsSize = false;
		Expect(Endless->Replace("Tsunami", NewW), "Endless: Replace(Tsunami) with bUndoKeepsSize=false failed");
		Expect(Endless->Undo(), "Endless: Undo(Tsunami) with bUndoKeepsSize=false failed");
		Expect(Round->Arms()->BornIn("Tsunami") != 10, "Endless: bUndoKeepsSize=false still kept old BornIn=10");
		AEndless::bUndoKeepsSize = true;

		// Reject invalid swaps: self-swap, uncarried weapon, super weapon target.
		Expect(!Endless->Replace("SquirtGun", "SquirtGun"), "Endless: allowed self-swap");
		Expect(!Endless->Replace("SquirtGun", "Tsunami"), "Endless: allowed swapping into a super weapon");
		Expect(!Endless->Replace("NonexistentWeapon", NewW), "Endless: allowed swapping an uncarried weapon");

		// Effect swap + Undo restores exact prior effect level.
		const FName NewE = EChoices[0];
		Expect(Endless->Replace("BiggerArea", NewE), "Endless: Replace(BiggerArea) failed");
		Expect(Load.EffectLevel("BiggerArea") == 0 && Load.EffectLevel(NewE) >= 1, "Endless: Replace did not swap effect");
		Expect(Endless->Undo(), "Endless: Undo() failed for effect");
		Expect(Load.EffectLevel("BiggerArea") == 2 && Load.EffectLevel(NewE) == 0, "Endless: Undo did not restore BiggerArea L2");

		// Undo expires once a new wave starts.
		Expect(Endless->Replace("SquirtGun", NewW), "Endless: Replace before wave change failed");
		Expect(Endless->CanUndo(), "Endless: CanUndo() false before wave change");
		Round->WaveNow = 32;
		StepWorld(W, 0.05f);
		Expect(!Endless->CanUndo(), "Endless: CanUndo() remained true after wave advanced");

		// Build a tower, upgrade BOTH paths to tier 6 (6/6), move it to another site, then sell it and check refund.
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon"))
			{
				if (SiteA == INDEX_NONE) SiteA = s;
				else if (SiteB == INDEX_NONE) { SiteB = s; break; }
			}
		}
		Expect(SiteA != INDEX_NONE && SiteB != INDEX_NONE, "Endless: could not find two valid Coast sites");
		if (SiteA != INDEX_NONE && SiteB != INDEX_NONE)
		{
			ATowerActor* T = Round->Build(SiteA, "WaterCannon");
			Expect(T != nullptr, "Endless: Build(WaterCannon) failed");
			if (T)
			{
				while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
				while (T->Tier[1] < 6 && T->CanUpgrade(1)) T->Upgrade(1);
				Expect(T->Tier[0] == 6 && T->Tier[1] == 6, "Endless: could not upgrade both paths to 6/6");

				// Verify LookOf/LeadOf/SetLead keep valid look tiers.
				const FIntPoint Look = AEndless::LookOf(Round, *T);
				Expect((Look.X == 6 && Look.Y == 2) || (Look.X == 2 && Look.Y == 6), "Endless: LookOf(6/6) did not pick a valid main path");
				AEndless::SetLead(Round, *T, 1);
				Expect(AEndless::LeadOf(Round, *T) == 1, "Endless: SetLead(1) not reflected by LeadOf");

				// Move tower to SiteB and verify tiers + worth preserved.
				Endless->AddWorth(*T, 500);
				const int32 RefundBeforeMove = Endless->Refund(*T);
				Expect(Endless->Move(*T, SiteB), "Endless: Move(SiteA -> SiteB) failed");
				Expect(Round->TowerAt(SiteA) == nullptr, "Endless: old site still occupied after Move");
				ATowerActor* Moved = Round->TowerAt(SiteB);
				Expect(Moved != nullptr, "Endless: new site empty after Move");
				if (Moved)
				{
					Expect(Moved->Tier[0] == 6 && Moved->Tier[1] == 6, "Endless: moved tower lost 6/6 upgrades");
					Expect(Endless->AddedWorth(*Moved) == 500, "Endless: moved tower lost AddedWorth");
					Expect(Endless->Refund(*Moved) == RefundBeforeMove, "Endless: moved tower Refund changed");

					// Sell tower and verify exact XP refund + clean removal.
					const int32 XpBefore = Round->Xp;
					Expect(Endless->Sell(*Moved), "Endless: Sell() failed");
					Expect(Round->TowerAt(SiteB) == nullptr, "Endless: site still occupied after Sell");
					Expect(Round->Xp == XpBefore + RefundBeforeMove, "Endless: Sell() XP refund mismatch");
				}
			}
		}

		// Selling one half of a merged tower splits the merge and keeps the surviving half intact.
		int32 LinkA = INDEX_NONE, LinkB = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num() && LinkA == INDEX_NONE; ++i)
			for (int32 j = i + 1; j < Round->Map().Sites.Num(); ++j)
				if (FVector::Dist2D(Round->Map().Sites[i].Where, Round->Map().Sites[j].Where) < 1600.0 &&
				    TowerFit::Fits(*Round, Round->Map().Sites[i], "WaterCannon") &&
				    TowerFit::Fits(*Round, Round->Map().Sites[j], "Freezer"))
				{ LinkA = i; LinkB = j; break; }
		if (LinkA != INDEX_NONE && LinkB != INDEX_NONE)
		{
			ATowerActor* TA = Round->Build(LinkA, "WaterCannon");
			ATowerActor* TB = Round->Build(LinkB, "Freezer");
			if (TA && TB)
			{
				while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
				while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
				Round->LinkTowers();
				if (MergedTowers::Merge(*Round, *TA, *TB))
				{
					Expect(MergedTowers::Whole(*Round, *TA) != nullptr, "Endless: merged pair missing Whole()");
					Expect(Endless->Sell(*TA), "Endless: Sell() on merged half failed");
					Expect(Round->TowerAt(LinkA) == nullptr, "Endless: sold merged half still occupies LinkA");
					Expect(Round->TowerAt(LinkB) == TB, "Endless: surviving merged half missing on LinkB");
					Expect(MergedTowers::Whole(*Round, *TB) == nullptr, "Endless: surviving half still linked to split merge");
				}
			}
		}

		// The cards for a full car in endless: XP and repairs.
		Round->Health = Round->MaxHealth - 100.f;
		const int32 XpBeforeChest = Round->Xp;
		const float HpBeforeChest = Round->Health;
		Round->Loot()->GiveFull(EFullPrize::Xp);
		Expect(Round->Xp > XpBeforeChest, "Endless: a full chest did not grant XP");
		Round->Loot()->GiveFull(EFullPrize::Repair);
		Expect(Round->Health > HpBeforeChest, "Endless: a full chest did not heal car");

		CheckAllFinite(*Round, "Endless");
	}

	/** A normal round lets finished neighbours merge only when MergeChance says so, and only one pair. Endless lets every pair. */
	static void TestMergeInNormalRounds()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 31);
		if (!Round || !Car) return;
		// The same merge and card in either order, including pairs added after the original ten.
		for (const FDataRow& Row : FGameData::Get().Table("merged_towers").Rows)
		{
			if (!Row.Flag("Ready")) continue;
			const FName One = Row.Name("Tower1"), Two = Row.Name("Tower2"), Name(*Row.Cells[0]);
			const auto A = MergedTowers::Of(One, Two), B = MergedTowers::Of(Two, One);
			Expect(A && B && A->Name == Name && B->Name == Name && A->What == Row.Text("What") && B->What == A->What, "wrong merge card for " + ToUtf8(*Name.ToString()));
		}
		// Check all overlaps of the three marks. Each card quotes its own multiplier.
		const auto& Data = FGameData::Get();
		FSurfer Marked;
		Marked.Brittle = Data.TowerStats("Freezer", 0, 4).FindRef("FrozenDamageTaken");
		Marked.LitTaken = Data.TowerStats("Lighthouse", 0, 6).FindRef("LitDamageTaken");
		Marked.Worn = Data.TowerStats("Whirlpool", 1, 0).FindRef("WornDamageTaken");
		for (int Mask = 0; Mask < 8; ++Mask)
		{
			const double Now = Round->Crowd()->Clock();
			Marked.FrozenUntil = Now + ((Mask & 1) ? 1 : -1);
			Marked.LitUntil = Now + ((Mask & 2) ? 1 : -1);
			Marked.WornUntil = Now + ((Mask & 4) ? 1 : -1);
			const float Expected = Mask & 1 ? 2.f : Mask & 2 ? 1.5f : Mask & 4 ? 1.35f : 1.f;
			Expect(FMath::IsNearlyEqual(Round->Crowd()->Taken(Marked), Expected, .001f), "ice, light and whirlpools use the strongest mark");
		}
		const TGuardValue<float> Chance(FMerged::RoundChance, 0.f);

		TArray<ATowerActor*> Firsts, Seconds;
		const auto& Sites = Round->Map().Sites;
		for (int32 i = 0; i < Sites.Num() && Firsts.Num() < 2; ++i)
			for (int32 j = i + 1; j < Sites.Num(); ++j)
			{
				if (!Sites[i].Group || Sites[i].Group != Sites[j].Group || FVector::Dist2D(Sites[i].Where, Sites[j].Where) > 2236. || Round->TowerAt(i) || Round->TowerAt(j)) continue;
				if (!TowerFit::Fits(*Round, Sites[i], "WaterCannon") || !TowerFit::Fits(*Round, Sites[j], "Freezer")) continue;
				if (Firsts.ContainsByPredicate([&](const ATowerActor* T) { return T->Site->Group == Sites[i].Group; })) continue;
				Round->Xp = 100000;
				ATowerActor* A = Round->Build(i, "WaterCannon");
				ATowerActor* B = Round->Build(j, "Freezer");
				if (A && B) { Firsts.Add(A); Seconds.Add(B); break; }
			}
		Expect(Firsts.Num() == 2, "Merge in normal rounds: found no two pairs of linked squares on the Coast");
		if (Firsts.Num() < 2) return;
		ATowerActor* Other = nullptr;
		FMergeInfo Becomes;
		FMerged::RoundChance = 100.f;
		const FString Early = MergedTowers::Hint(*Round, *Firsts[0]);
		Expect(Early.Contains(TEXT("Slushie Machine")) && Early.Contains(TEXT("0/6 and 0/6")), "Merge preview names the recipe and shows both unfinished paths");
		Expect(!MergedTowers::Offered(*Round, *Firsts[0], Other, Becomes), "Merge in normal rounds: offered before the towers are finished");
		for (const TArray<ATowerActor*>* All : { &Firsts, &Seconds }) for (ATowerActor* T : *All) while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);

		FMerged::RoundChance = 0.f;
		Expect(MergedTowers::Hint(*Round, *Firsts[0]).Contains(TEXT("No merge available")), "Merge preview explains a round without a merge");
		Expect(!MergedTowers::Offered(*Round, *Firsts[0], Other, Becomes), "Merge in normal rounds: offered although MergeChance is 0");
		FMerged::RoundChance = 100.f;
		Expect(MergedTowers::Offered(*Round, *Firsts[0], Other, Becomes) && Becomes.Name == "SlushieMachine", "Merge in normal rounds: not offered although MergeChance is 100");

		// In about as many rounds as it says, and always the same answer for the same round.
		FMerged::RoundChance = 25.f;
		const int32 SeedWas = Round->RoundSeed;
		int32 Lucky = 0;
		for (int32 i = 0; i < 4000; ++i) { Round->RoundSeed = i * 7919 + 13; const bool bNow = MergedTowers::IsLucky(*Round); Lucky += bNow; Expect(bNow == MergedTowers::IsLucky(*Round), "Merge in normal rounds: the same round answers differently"); }
		Expect(Lucky > 880 && Lucky < 1120, "Merge in normal rounds: 25 of 100 came out as " + std::to_string(Lucky) + " of 4000");
		Round->RoundSeed = SeedWas;

		FMerged::RoundChance = 100.f;
		const int32 Price = MergedTowers::Price(*Round);
		Expect(Price == FMath::RoundToInt(Round->Rule("MergeRoundXp")), "Merge in normal rounds: not the price for normal rounds");
		Round->Xp = Price - 1;
		Expect(MergedTowers::Hint(*Round, *Firsts[0]).Contains(TEXT("1 more XP")), "Merge preview includes missing XP");
		Expect(!MergedTowers::Buy(*Round, *Firsts[0]), "Merge in normal rounds: merged without enough XP");
		Round->Xp = Price;
		Expect(MergedTowers::Buy(*Round, *Firsts[0]) && Round->Xp == 0, "Merge in normal rounds: Buy() failed or took the wrong price");
		Round->Xp = 100000;
		Expect(MergedTowers::Hint(*Round, *Firsts[1]).Contains(TEXT("No merge available")), "Merge preview respects the one-pair limit");
		Expect(!MergedTowers::Offered(*Round, *Firsts[1], Other, Becomes) && !MergedTowers::Buy(*Round, *Firsts[1]), "Merge in normal rounds: a second pair could merge");
		Round->bEndless = true;
		Expect(MergedTowers::Offered(*Round, *Firsts[1], Other, Becomes), "Merge in normal rounds: endless doesn't offer the second pair");
	}

	std::string MapsFolder;
	static void ExpectText(bool bCond, const FString& Msg) { Expect(bCond, std::string(TCHAR_TO_UTF8(*Msg))); }

	/** Every map and track whose file is there, piece by piece: does each stop from the side that Unreal stops from? A map's triangles stop only from the side they
	    look to, so ground that looks down or a closed shape that is inside out lets cars, rays and shots through, in the game as well. Hulls and trunks are real shapes
	    in Unreal and stop from every side. A wrongly exported piece shows up here by itself. */
	static void TestEveryMapStopsTheRightWay()
	{
		// Closed parts that may stay inside out: none since 25 December, when the last three were turned round. docs/findings/inside-out.md has how. A new one goes in here as { "Its_name", how many }.
		const std::map<std::string, int32> Known;
		// A map whose file isn't in the folder isn't checked, and the test says so: GitHub's check has the Coast only.
		int32 Maps = 0; std::string Checked, Skipped;
		for (const char* Name : { "Coast", "Redwater", "Dam", "Airport", "Corn", "Moon", "Ship", "Ski", "SaltRush", "PipeDream", "DownTheDrain", "BlackRun", "FinalBoardingCall", "AbandonShip", "ShortCut" })
		{
			if (!FStage::LoadMap(MapsFolder, Name)) { Skipped += (Skipped.empty() ? "" : ", ") + std::string(Name); continue; }
			++Maps; Checked += (Checked.empty() ? "" : ", ") + std::string(Name);
			FTriMesh& M = const_cast<FTriMesh&>(FStage::MapMesh()); const FJsonObject& Info = FStage::MapInfo();
			const auto& Pieces = Info.GetArrayField(TEXT("pieces")); const int32 N = Pieces.Num();
			std::vector<FString> Role(N), Called(N);
			for (int32 i = 0; i < N; ++i) { Role[i] = Pieces[i]->AsObject()->GetStringField(TEXT("role")); Called[i] = Pieces[i]->AsObject()->GetStringField(TEXT("name")); }
			const auto All = [](int32) { return true; };

			// 1. On every point of every surfer path, and 3 m beside it, a ray from above lands on the same spot as it did when triangles stopped from both sides.
			//    Not under the tank's roof: the garage's ceiling looks down, as a ceiling should, and a path ends right beside it.
			int32 Points = 0, Holes = 0; FString Where;
			for (const auto& Mark : Info.GetObjectField(TEXT("markers"))->Values)
			{
				const FString Key(Mark.Key); if (!Key.StartsWith(TEXT("SurferPath_"))) continue;
				for (const auto& P : Mark.Value->AsObject()->GetArrayField(TEXT("points")))
				{
					const auto& V = P->AsArray(); const FVector At(V[0]->AsNumber() * 100, V[1]->AsNumber() * -100, V[2]->AsNumber() * 100);
					for (const FVector& Off : { FVector(0, 0, 0), FVector(300, 0, 0), FVector(-300, 0, 0), FVector(0, 300, 0), FVector(0, -300, 0) })
					{
						const FVector A = At + Off + FVector(0, 0, 8000), B = At + Off - FVector(0, 0, 3000);
						FTouch One, Two; const bool bOne = M.Sweep(A, B, 0, One, All); M.bOneSide = false; const bool bTwo = M.Sweep(A, B, 0, Two, All); M.bOneSide = true;
						++Points;
						if (bTwo && Role[Two.Piece] != TEXT("tank") && (!bOne || std::abs(One.Time - Two.Time) > 1e-6) && !Holes++) Where = FString::Printf(TEXT("%s at %.0f, %.0f m, piece %s"), *Key, (At + Off).X / 100, (At + Off).Y / -100, *Called[Two.Piece]);
					}
				}
			}
			ExpectText(Holes == 0, FString::Printf(TEXT("Maps: %hs: at %d of %d points of the surfer paths a ray from above goes through a face that looks down. The first: %s"), Name, Holes, Points, *Where));

			// 2. Every closed part of a piece faces outward. A part is what hangs together by its corners. It is closed when each of its edges belongs to exactly two triangles.
			std::vector<std::vector<int32>> Of(N); for (int32 i = 0; i < int32(M.Tris.size()); ++i) Of[M.Piece[i]].push_back(i);
			std::map<std::string, int32> Inward; std::map<std::string, FVector> First; int32 Trunks = 0, Loose = 0;
			for (int32 p = 0; p < N; ++p)
			{
				if (Role[p] == TEXT("ground") || Role[p] == TEXT("track_solid") || Of[p].empty()) continue;
				std::unordered_map<uint64, int32> Corner; std::vector<int32> Up; std::vector<std::array<int32, 3>> Face;
				const auto Find = [&Up](int32 a) { while (Up[a] != a) { Up[a] = Up[Up[a]]; a = Up[a]; } return a; };
				const FBox Box = [&] { FBox B(ForceInit); for (int32 i : Of[p]) for (const FVector3f& V : { M.Tris[i].A, M.Tris[i].B, M.Tris[i].C }) B += FVector(V); return B; }();
				for (int32 i : Of[p])
				{
					std::array<int32, 3> F;
					int32 k = 0; for (const FVector3f& V : { M.Tris[i].A, M.Tris[i].B, M.Tris[i].C })
					{
						const FVector Q = (FVector(V) - Box.Min) * 10; const uint64 Key = (uint64(llround(Q.X)) << 42) | (uint64(llround(Q.Y)) << 21) | uint64(llround(Q.Z));   // to a millimetre
						const auto [It, bNew] = Corner.try_emplace(Key, int32(Up.size())); if (bNew) Up.push_back(It->second); F[k++] = It->second;
					}
					Up[Find(F[1])] = Find(F[0]); Up[Find(F[2])] = Find(F[0]); Face.push_back(F);
				}
				struct FPart { std::unordered_map<uint64, int32> Edges; double Volume = 0; FVector Mid = FVector::ZeroVector; int32 Count = 0; }; std::map<int32, FPart> Parts;
				for (size_t f = 0; f < Face.size(); ++f) { FPart& P = Parts[Find(Face[f][0])]; const FTri& T = M.Tris[Of[p][f]]; P.Mid += (FVector(T.A) + FVector(T.B) + FVector(T.C)) / 3; ++P.Count; }
				for (auto& [Id, P] : Parts) P.Mid /= P.Count;
				for (size_t f = 0; f < Face.size(); ++f)
				{
					FPart& P = Parts[Find(Face[f][0])]; const FTri& T = M.Tris[Of[p][f]]; const FVector A = FVector(T.A) - P.Mid, B = FVector(T.B) - P.Mid, C = FVector(T.C) - P.Mid;
					P.Volume += (A | (B ^ C)) / 6e6;   // m³, and more than nothing when the faces look outward
					for (int32 e = 0; e < 3; ++e) { const int32 a = Face[f][e], b = Face[f][(e + 1) % 3]; ++P.Edges[(uint64(std::min(a, b)) << 32) | uint64(std::max(a, b))]; }
				}
				bool bWhole = Parts.size() > 0;
				for (const auto& [Id, P] : Parts)
				{
					bool bClosed = true; for (const auto& [E, Uses] : P.Edges) if (Uses != 2) { bClosed = false; break; }
					if (!bClosed) { bWhole = false; continue; }
					if (P.Volume < -0.001) { const std::string Who = TCHAR_TO_UTF8(*Called[p]); if (!Inward[Who]++) First[Who] = P.Mid; }
				}
				// 3. A hull or a trunk is closed, faces outward, and stops a ray from inside as well as from outside.
				if (Role[p] != TEXT("trunk")) continue;
				++Trunks;
				const FVector Mid = Box.GetCenter(), Out = Mid + FVector(Box.GetExtent().X + 200, 0, 0); const auto Own = [p](int32 q) { return q == p; };
				FTouch In, From; if (!bWhole || !M.Sweep(Mid, Out, 0, In, Own) || !M.Sweep(Out, Mid, 0, From, Own)) ++Loose;
			}
			ExpectText(Loose == 0, FString::Printf(TEXT("Maps: %hs: %d of %d hulls and trunks are open, or don't stop a ray from inside and from outside"), Name, Loose, Trunks));
			for (const auto& [Who, Count] : Inward)
			{
				const auto K = Known.find(Who); const FVector At = First[Who];
				ExpectText(K != Known.end() && Count <= K->second, FString::Printf(TEXT("Maps: %hs: %d closed parts of %hs are inside out, so they stop nothing that comes from outside. The first is at %.0f, %.0f, %.0f m"), Name, Count, Who.c_str(), At.X / 100, At.Y / -100, At.Z / 100));
			}
		}
		std::fprintf(stderr, "Which side stops: checked on %d of 15 maps and races: %s.%s\n", Maps, Checked.empty() ? "none" : Checked.c_str(), Skipped.empty() ? "" : (" Not checked, because the folder has no file of them: " + Skipped + ".").c_str());
		Expect(Maps > 0, "Maps: no map file found");
	}

	/** The ground of a map stops what comes at the side a face looks to and lets through what comes from behind, as Unreal does. The harness stopped both, so cars hung under floors that the game drives up through. */
	static void TestGroundStopsFromItsFaceOnly()
	{
		// One triangle by itself, each way through it, as a ray and as a ball.
		FTriMesh One; One.Tris.push_back(FTri{ FVector3f(0, 0, 0), FVector3f(100, 0, 0), FVector3f(0, 100, 0) }); One.Piece.push_back(0); One.Build();
		const FVector Above(20, 20, 50), Below(20, 20, -50);
		const auto Stops = [&One](const FVector& A, const FVector& B, double R) { FTouch T; return One.Sweep(A, B, R, T, [](int32) { return true; }); };
		Expect(Stops(Above, Below, 0) && Stops(Below, Above, 0) && Stops(Above, Below, 10) && Stops(Below, Above, 10), "OneSide: the triangle of a thing doesn't stop from both sides any more");
		One.bOneSide = true;
		const bool bLooksUp = Stops(Above, Below, 0);
		Expect(Stops(Below, Above, 0) != bLooksUp, "OneSide: a ray is stopped from both sides of a map's triangle, or from neither");
		Expect(Stops(Above, Below, 10) == bLooksUp && Stops(Below, Above, 10) != bLooksUp, "OneSide: a ball isn't stopped from the same side as a ray");

		// The coast itself: its ground looks up. From above it stops a ray, from just below it nothing does.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car);
		if (!Round || !Car) return;
		const FVector At = Car->GetActorLocation(); const FCollisionObjectQueryParams Ground(ECC_WorldStatic); const FCollisionQueryParams Exact(NAME_None, true);
		FHitResult Down, Up;
		if (!W->LineTraceSingleByObjectType(Down, At + FVector(0, 0, 300), At - FVector(0, 0, 1200), Ground, Exact)) { Expect(false, "OneSide: no ground under the car"); return; }
		const FVector On = Down.ImpactPoint;
		Expect(!W->LineTraceSingleByObjectType(Up, On - FVector(0, 0, 30), On + FVector(0, 0, 30), Ground, Exact), "OneSide: the coast's ground stops a ray that comes from below");
		Expect(W->LineTraceSingleByObjectType(Up, On + FVector(0, 0, 30), On - FVector(0, 0, 30), Ground, Exact), "OneSide: the coast's ground doesn't stop a ray from above");
		// And the car still stands on it.
		StepWorld(W, 3.f);
		Expect(Car->GetActorLocation().Z > On.Z - 50., "OneSide: the car fell through the ground, it is " + std::to_string(On.Z - Car->GetActorLocation().Z) + " cm below it");
	}

	/** The round's time, which the results show and a win keeps, loses nothing in a round that is hours old. A float that adds up frames ran 0.4% slow there. */
	static void TestRoundTimeKeepsStep()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car);
		if (!Round) return;
		// A round saved by a version before this one has its seconds in the same place, and goes on from them.
		const UProfile* Me = UProfile::Get(Round);
		if (!Me) { Expect(false, "RoundTime: no profile"); return; }
		Round->News.RoundSeconds = 5000.f;
		const TSharedRef<FJsonObject> Saved = FRoundSave::Snap(*Round, *Me);
		StepWorld(W, 20.f);
		FString Why;
		Expect(FMoments::Start(*Round, Saved, Why), "RoundTime: the saved round didn't start: " + std::string(TCHAR_TO_UTF8(*Why)));
		Expect(FMath::Abs(Round->News.RoundSeconds - 5000.f) < 0.02f, "RoundTime: a round saved at 5000 s came back at " + std::to_string(Round->News.RoundSeconds));
		// The file brings the usual tank back, and nobody defends it here. The time stops with the round.
		Round->TankHealth = Round->TankMax = 5000000.f; Round->Health = Round->MaxHealth = 5000000.f;
		StepWorld(W, 60.f);
		Expect(!Round->IsOver(), "RoundTime: the continued round ended during the test");
		Expect(FMath::Abs(Round->News.RoundSeconds - 5060.f) < 0.02f, "RoundTime: 60 s after a round saved at 5000 s it says " + std::to_string(Round->News.RoundSeconds));

		for (const float From : { 0.f, 1500.f, 14400.f })
		{
			// As a round brings it that was saved after that many seconds.
			Round->News.RoundSeconds = From;
			StepWorld(W, 60.f);
			const float Passed = Round->News.RoundSeconds - From;
			Expect(FMath::Abs(Passed - 60.f) < 0.02f, "RoundTime: 60 s after " + std::to_string(int(From)) + " s counted as " + std::to_string(Passed));
		}
		Round->News.RoundSeconds = 14400.f;
		StepWorld(W, 60.f, 1.f / 144.f);
		Expect(FMath::Abs(Round->News.RoundSeconds - 14460.f) < 0.02f, "RoundTime: 60 s at 144 pictures a second after 14400 s counted as " + std::to_string(Round->News.RoundSeconds - 14400.f));
	}

	/** PR #417 finding 1: FRouteFinder's thread_local scratch must stay clean when a bigger grid follows a smaller one. */
	/** One path's upgrade never undoes a better one of the other path or a lower tier, and a switch like the one huge bolt stays a switch. */
	static void TestUpgradesBetterValueWins()
	{
		// A round reads the tables from the repository.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car);
		if (!Round) return;
		const FGameData& D = FGameData::Get();
		const auto Is = [&D](const char* Tower, int32 A, int32 B, const char* Stat, float Want)
		{
			const float Got = D.TowerStats(Tower, A, B).FindRef(Stat);
			Expect(FMath::IsNearlyEqual(Got, Want, 0.0001f), std::string(Tower) + " " + std::to_string(A) + "/" + std::to_string(B) + " " + Stat + ": wanted " + std::to_string(Want) + ", got " + std::to_string(Got));
		};
		// Try both purchase orders, including every second path available in Endless.
		for (FName Kind : D.TowerOrder) for (int A = 0; A <= 6; ++A) for (int B = 0; B <= 6; ++B)
		{
			const auto Now = D.TowerStats(Kind, A, B);
			for (int Path : { 0, 1 })
			{
				if ((Path ? B : A) == 0) continue;
				const auto Before = D.TowerStats(Kind, A - (Path == 0), B - (Path == 1));
				bool Changed = Now.Num() != Before.Num();
				for (const auto& Pair : Now) Changed |= !FMath::IsNearlyEqual(Pair.Value, Before.FindRef(Pair.Key), .00001f);
				Expect(Changed, ToUtf8(*Kind.ToString()) + " unchanged at " + std::to_string(A) + "/" + std::to_string(B) + " via path " + std::to_string(Path));
			}
		}
		// The one huge bolt is one bolt, whatever the storm path added.
		for (int32 A = 0; A <= 6; ++A) for (int32 B = 3; B <= 6; ++B) Is("LightningTower", A, B, "Jumps", 0.f);
		Is("LightningTower", 2, 0, "Jumps", 6.f);
		Is("LightningTower", 2, 2, "Jumps", 6.f);
		// The better value stays.
		Is("MaxVolume", 0, 5, "TapeDamage", 0.75f);
		Is("MaxVolume", 0, 6, "TapeDamage", 0.75f);
		Is("ShirtCannon", 2, 3, "TeamMost", 5.f);
		Is("ShirtCannon", 2, 6, "Interval", 2.2f);
		Is("ShirtCannon", 6, 2, "TeamSeconds", 14.f);
		Is("ShirtCannon", 6, 6, "TeamMost", 18.f);
		Is("Whirlpool", 6, 4, "PoolCount", 4.f);
		// No upgrade makes a number that only ever goes one way worse than the tier below had it.
		for (const char* Tower : { "ShirtCannon", "MaxVolume" }) for (int32 A = 0; A <= 6; ++A) for (int32 B = 1; B <= 6; ++B)
		{
			const TMap<FName, float> Now = D.TowerStats(Tower, A, B), Below = D.TowerStats(Tower, A, B - 1);
			for (const char* Stat : { "TeamMost", "TeamSeconds", "TapeDamage" })
				Expect(Now.FindRef(Stat) >= Below.FindRef(Stat) - 0.0001f, std::string(Tower) + " " + std::to_string(A) + "/" + std::to_string(B) + " has less " + Stat + " than one tier below");
		}
	}

	static void TestLateTowerPowers()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 813);
		if (!Round || !Car) return;
		ACrowd* C = Round->Crowd();
		Round->Phase = ERoundPhase::Fighting;
		C->Clear();
		ATowerActor* Post = Round->FreeTower("LifeguardPost", 0, 5);
		Expect(Post != nullptr, "Rescue: cannot build post");
		if (!Post) return;
		FSurfer& Far = C->Spawn("SurferNoodles", 0, 30.f, 0.f, 1.f, 1.f);
		Far.Pos = Post->GetActorLocation() + FVector(Post->Range() + 3000.f, 0, 0);
		C->FillCells();
		const int32 BeforeRings = FWhistler::Rings;
		Post->Think(1.f / 60.f);
		Expect(FWhistler::Rings > BeforeRings, "Rescue: no ring from a quiet side");

		C->Clear();
		ATowerActor* Decoy = Round->FreeTower("Decoy", 6, 0);
		Expect(Decoy != nullptr, "Premiere: cannot build decoy");
		if (!Decoy) return;
		const FVector Center = Decoy->GetActorLocation() + FVector(500, 0, 0);
		for (int32 i = 0; i < 5; ++i) C->Spawn("SurferNoodles", 0, 50.f, 0.f, 1.f, 1.f).Pos = Center;
		const FVector Beyond = Center + FVector(18000, 0, 0);
		C->Spawn("SurferNoodles", 0, 230.f, 0.f, 1.f, 1.f).Pos = Beyond;
		C->Spawn("SurferNoodles", 1, 230.f, 0.f, 1.f, 1.f).Pos = Beyond;
		C->FillCells();
		Decoy->Think(1.f / 60.f);
		Expect(C->Surfers[5].Health < C->Surfers[5].MaxHealth, "Premiere: missed distant surfer on the chosen road");
		Expect(C->Surfers[6].Health == C->Surfers[6].MaxHealth, "Premiere: hit another road");

		C->Clear();
		ATowerActor* Drain = Round->FreeTower("Whirlpool", 0, 3);
		Expect(Drain != nullptr, "Plughole: cannot build whirlpool");
		if (!Drain) return;
		FSurfer& Rubber = C->Spawn("RubberSurfer", 0, 100.f, 0.f, 1.f, 1.f);
		Rubber.Pos = Drain->GetActorLocation() + FVector(800, 0, 0);
		Rubber.Health = Rubber.MaxHealth * 0.25f;
		C->FillCells();
		Drain->Cooldown = 0.f;
		for (int i = 0; i < 45 && !Rubber.bDead; ++i) Drain->Think(1.f / 60.f);
		Expect(Rubber.bDead, "Plughole: a weakened rubber surfer survived the flush");

		C->Clear();
		ATowerActor* Bolt = Round->FreeTower("LightningTower", 2, 3);
		Expect(Bolt != nullptr, "Overcharge: cannot build tower");
		if (!Bolt) return;
		for (int32 i = 0; i < 2; ++i)
			C->Spawn("SurferNoodles", 0, 100.f + i, 0.f, 1.f, 1.f).Pos = Bolt->GetActorLocation() + FVector(800, i * 100, 0);
		C->FillCells();
		Bolt->Cooldown = 0.f;
		Bolt->Think(1.f / 60.f);
		int32 Hits = 0;
		for (const FSurfer& S : C->Surfers) if (S.Health < S.MaxHealth) ++Hits;
		Expect(Hits == 1, "Overcharge: a single huge bolt should hit exactly one dry target");
		Expect(Bolt->UpgradeText(0, 2).Contains(TEXT("wider flash")), "Jumping sparks explains the swap");
		Expect(Bolt->Bolts.Num() == 1 && Bolt->Bolts[0].Width == 82.5f, "Jumping sparks widens the 55 cm flash by half");
	}

	// Check every shot assembled by the live arsenal. Isolate the effect from the
	// evolution it can unlock, then repeat with the evolution already active.
	static void TestWeaponPairs()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 821);
		if (!Round || !Car) return;
		AArsenal* Arms = Round->Arms();
		FLoadout& Load = Arms->Load;
		Load.SetGift(NAME_None, 0.f);
		const auto Near = [](float A, float B) { return FMath::IsNearlyEqual(A, B, FMath::Max(.001f, FMath::Abs(B) * .00001f)); };
		for (const FName Name : Load.WeaponNames())
		{
			const FWeaponInfo* Info = Load.Weapon(Name);
			if (!Info || !Info->bReady) continue;
			const int32 Max = FLoadout::MostWeaponLevel(Name);
			for (int32 Step = 1; Step <= Max + int32(!Info->bSuper); ++Step)
			{
				const bool Evolved = Step > Max;
				const TGuardValue<bool> Evolutions(FLoadout::bEvolutions, Evolved);
				Load.Clear();
				Load.Give(Name, Step); // one beyond the last level forces the trick in F1
				const FShot Plain = Arms->MakeShot(Name);
				const std::string Tag = ToUtf8(*Name.ToString()) + (Evolved ? " evolved" : " level " + std::to_string(Step));
				Expect(Plain.bEvolved == Evolved && Plain.L->Level == std::min(Step, Max), Tag + " loaded the wrong level");
				if (Evolved)
				{
					Expect(Arms->Late(Name) || Arms->Act(Name), Tag + " has no action");
					Expect(Near(Plain.Damage, Plain.L->Damage * FLoadout::EvolvedDamage(Name)), Tag + " evolution damage");
				}
				for (const FName Effect : Load.EffectNames())
				{
					const FEffectInfo& E = *Load.Effect(Effect);
					for (int L = 1; L <= 3; ++L)
					{
						Load.Give(Effect, L);
						const FShot Shot = Arms->MakeShot(Name);
						const float Amount = E.Level[L - 1];
						const float Extra = Effect == "MoreAtOnce" ? Amount : 0.f;
						const float Bigger = Effect == "BiggerArea" ? 1.f + Amount : 1.f;
						const float Giant = Effect == "GiantMode" && (Name == "GiantOctopus" || Name == "HarpoonChain") ? E.Level2[L - 1] : 1.f;
						const auto Lasts = [&](FName Stat) { return Effect == "LongerLasting" && Info->LongerStat == Stat ? 1.f + Amount * Info->LongerShare : 1.f; };
						const int Hops = Effect == "Bounce" && (Info->Pattern == "Ball" || Info->Pattern == "Chain") ? FMath::RoundToInt(Amount) : 0;
						const bool Ok = Shot.bEvolved == Evolved && Shot.Count == Plain.Count + FMath::RoundToInt(Extra)
							&& Near(Shot.Reach, Plain.Reach * Bigger * Giant * Lasts("Reach"))
							&& Near(Shot.Radius, Plain.Radius * Bigger * Giant)
							&& Near(Shot.Damage, Plain.Damage * Lasts("Damage") * (1.f + Info->MoreDamage * Extra))
							&& Near(Shot.Seconds, Plain.Seconds * Lasts("Seconds"))
							&& Shot.Bounces == FMath::RoundToInt(Plain.Bounces * Lasts("Bounces")) + Hops;
						if (!Ok) Expect(false, Tag + " with " + ToUtf8(*Effect.ToString()) + " " + std::to_string(L));
					}
					Load.Give(Effect, 0);
				}
			}
		}

		// Driver bonuses add to the current effect level, never all levels bought so far.
		const auto& Data = FGameData::Get();
		const auto Value = [](const FPower& P, FName Stat) -> float
		{
			if (Stat == "ExtraCount") return P.ExtraCount;
			if (Stat == "Area") return P.Area;
			if (Stat == "FireRate") return P.FireRate;
			if (Stat == "Duration") return P.Duration;
			if (Stat == "ExtraHits") return P.ExtraHits;
			if (Stat == "ExtraHitShare") return P.ExtraHitShare;
			if (Stat == "CritChance") return P.CritChance;
			if (Stat == "CritDamage") return P.CritDamage;
			if (Stat == "DamageAtTopSpeed") return P.DamageAtTopSpeed;
			if (Stat == "AirDamage") return P.AirDamage;
			if (Stat == "CrushDamage") return P.CrushDamage;
			if (Stat == "CarSize") return P.CarSize;
			if (Stat == "Luck") return P.Luck;
			if (Stat == "PickupRadius") return P.PickupRadius;
			if (Stat == "BoostSeconds") return P.BoostSeconds;
			if (Stat == "BoostRefill") return P.BoostRefill;
			if (Stat == "DamageTaken") return P.DamageTaken;
			if (Stat == "ExplodeChance") return P.ExplodeChance;
			if (Stat == "ExplodeHealthShare") return P.ExplodeHealthShare;
			if (Stat == "LowHealthDamage") return P.LowHealthDamage;
			if (Stat == "HitSlow") return P.HitSlow;
			if (Stat == "GrudgePerHit") return P.GrudgePerHit;
			if (Stat == "GrudgeMost") return P.GrudgeMost;
			if (Stat == "TrickReload") return P.TrickReload;
			if (Stat == "TrickDamage") return P.TrickDamage;
			if (Stat == "SnackChance") return P.SnackChance;
			if (Stat == "SnackHeal") return P.SnackHeal;
			if (Stat == "Thorns") return P.Thorns;
			Expect(false, "untested power " + ToUtf8(*Stat.ToString()));
			return 0.f;
		};
		Load.Clear();
		for (const FDataRow& Driver : Data.Table("drivers").Rows)
		{
			if (Driver.Text("Op") != TEXT("Add")) continue;
			const FName Gift = Driver.Name("Stat");
			const float Bonus = Driver.Num("Value");
			Load.SetGift(Gift, Bonus);
			for (FName Effect : Load.EffectNames())
			{
				const FEffectInfo& E = *Load.Effect(Effect);
				for (int L = 1; L <= 3; ++L)
				{
					Load.Give(Effect, L);
					const std::string Tag = ToUtf8(*Driver.Cells[0]) + " with " + ToUtf8(*Effect.ToString()) + " " + std::to_string(L);
					Expect(Near(Value(Load.Power, E.Stat), E.Level[L-1] + (Gift == E.Stat ? Bonus : 0.f)), Tag + " primary bonus");
					if (E.Stat2 != "None" && !E.Stat2.IsNone()) Expect(Near(Value(Load.Power, E.Stat2), E.Level2[L-1] + (Gift == E.Stat2 ? Bonus : 0.f)), Tag + " secondary bonus");
					if (Gift != E.Stat && Gift != E.Stat2) Expect(Near(Value(Load.Power, Gift), Bonus), Tag + " lost driver bonus");
				}
				Load.Give(Effect, 0);
			}
		}
		Load.SetGift(NAME_None, 0.f);

		const auto CheckTrick = [&](FName Name, FName Stat, float Amount, const TCHAR* Phrase)
		{
			const FEvolution* Trick = FLoadout::Evolution(Name);
			Expect(Trick && Trick->What.Contains(Phrase) && FTricks::Table(Name, Stat, -1.f) == Amount, "card and trick disagree for " + ToUtf8(*Name.ToString()));
		};
		CheckTrick("SquirtGun", "HoseCrowd", 4.f, TEXT("Four nearby"));
		CheckTrick("FlipFlopLauncher", "ClapEvery", 3.f, TEXT("3 seconds"));
	}

	static void TestLateWeaponPowers()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 814);
		if (!Round || !Car) return;
		ACrowd* C = Round->Crowd();
		AArsenal* Arms = Round->Arms();
		Arms->Load.Give("DiscoBall", 5);
		Arms->Load.Give("BiggerArea", 1);
		Arms->Refresh();
		const FShot Dance = Arms->MakeShot("DiscoBall");
		Expect(Dance.bEvolved, "Conga Line did not evolve");
		for (const FName Kind : { FName("SurfVan"), FName("KiteSurfer") })
		{
			C->Clear();
			FSurfer& Solo = C->Spawn(Kind, 0, 90.f, 0.f, 1.f, 1.f);
			Solo.Pos = Car->GetActorLocation() + FVector(500, 0, Solo.Lift);
			C->FillCells();
			Expect(Arms->Fire("DiscoBall", Dance) && Solo.Health < Solo.MaxHealth, "Conga Line: no damage without dancers");
			Expect(Solo.Mood != ESurferMood::Held, "Conga Line: recruited a boss or flyer");
		}

		C->Clear();
		Arms->Load.Give("BlackHoleDrain", 5);
		Arms->Load.Give("Magnet", 1);
		Arms->Refresh();
		FWalkaboutAct Walker;
		Walker.Arms = Arms;
		Walker.Weapon = "BlackHoleDrain";
		auto& Hole = Walker.Walkers.AddDefaulted_GetRef();
		Hole.W = Arms->MakeShot("BlackHoleDrain");
		Hole.Do = FWalkaboutAct::EDo::Roams;
		Hole.At = Car->GetActorLocation();
		FSurfer& Kite = C->Spawn("KiteSurfer", 0, 90.f, 0.f, 1.f, 1.f);
		Kite.Pos = Hole.At + FVector(100, 0, 450);
		C->FillCells();
		Walker.Pool(0, 0.51f);
		Expect(Kite.Health < Kite.MaxHealth && C->InAir(Kite), "Walkabout: pool should hurt a flyer without swallowing it");

		for (float Side : { -40.f, 40.f })
			Expect(FMath::Cos(FMath::DegreesToRadians(FTricks::LeadAngle(0.f, Side))) < 0.f, "Walkies: lead points forward");
		Arms->Load.Give("LaserHeadlights", 5);
		Arms->Load.Give("Bounce", 1);
		for (int32 Extra = 0; Extra <= 3; ++Extra)
		{
			Arms->Load.Give("MoreAtOnce", Extra);
			const FShot Beam = Arms->MakeShot("LaserHeadlights");
			Expect(Beam.bEvolved && FTricks::MirrorShots(Beam.Count) == 1 + Extra, "Hall of Mirrors: missing extra beam");
		}
	}

	static void TestEvolvedCompanions()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 876);
		if (!Round || !Car) return;
		AArsenal* Arms = Round->Arms();
		ACrowd* C = Round->Crowd();
		Round->Phase = ERoundPhase::Fighting;
		FVector Centre;
		PlaceCarAndCrowd(World, Round, Car, 100.f, 0.f, 0.f, 0, false, false, Centre);
		for (int Extra = 0; Extra <= 3; ++Extra)
		{
			for (FName Name : { FName("HarpoonChain"), FName("TornadoDrift") })
			{
				C->Clear();
				Arms->Load.Clear();
				Arms->Load.Give(Name, 6); Arms->Load.Give("MoreAtOnce", Extra);
				Arms->Refresh();
				FLateAct* Act = Arms->Late(Name);
				Expect(Act != nullptr, "no evolved companion");
				if (!Act) return;
				Act->Clear();
				const bool Dogs = Name == "HarpoonChain";
				const float Edge = Extra < 2 ? 40.f : Extra == 2 ? 56.f : 72.f;
				for (int i = 0; i <= Extra; ++i)
				{
					// At 16 m the second target is 4.69 m below the car, beyond the dog's 4.5 m vertical reach.
					// At 10 m all four are in range and still farther apart than a parcel can reach.
					const float Angle = Dogs ? i * 90.f : 180.f + (Extra ? Edge * (1.f - 2.f * i / Extra) : Edge);
					FVector At = Car->GetActorLocation() + FRotator(0, Car->GetActorRotation().Yaw + Angle, 0).Vector() * (Dogs ? 1000.f : 1100.f);
					At.Z = Arms->Floor(FVector2f(At.X, At.Y), Car->GetActorLocation().Z);
					FSurfer& S = C->Spawn("Surfer", 0, 100.f, 0, 1, 1);
					S.Pos = S.Was = At; S.Health = S.MaxHealth = 10000;
				}
				C->FillCells();
				const FShot Shot = Arms->MakeShot(Name);
				if (Dogs) Expect(Act->Near(Car->GetActorLocation(), Shot.Reach, Shot).Num() == Extra + 1, "each dog has a reachable target");
				Expect(Arms->Fire(Name, Shot), "the pack should go out");
				Act->Move(Dogs ? .27f : .7f);
				int Reached = 0;
				for (const FSurfer& S : C->Surfers) Reached += S.Mood == ESurferMood::Held || S.Health < S.MaxHealth;
				Expect(Reached == Extra + 1, ToUtf8(*Name.ToString()) + " with Extra " + std::to_string(Extra) + " reached " + std::to_string(Reached));
				Act->Clear();
			}

			C->Clear();
			Arms->Load.Clear();
			Arms->Load.Give("BlackHoleDrain", 6); Arms->Load.Give("LongerLasting", Extra);
			FWalkaboutAct Walker;
			Walker.Arms = Arms; Walker.Weapon = "BlackHoleDrain";
			auto& Hole = Walker.Walkers.AddDefaulted_GetRef();
			Hole.W = Arms->MakeShot("BlackHoleDrain");
			Hole.At = Car->GetActorLocation(); Hole.Do = FWalkaboutAct::EDo::Roams;
			const float Times[] = { 9.f, 11.7f, 14.4f, 18.f };
			Hole.Life = Times[Extra] - .04f;
			Walker.Move(.02f);
			Expect(Hole.Do == FWalkaboutAct::EDo::Roams, "Walkabout went home too early");
			Walker.Move(.03f);
			Expect(Hole.Do == FWalkaboutAct::EDo::Leaves, "Walkabout outstayed the bonus");
		}
	}

	/** The tow truck's number at the back: everybody who came along behind it counts once, on the chain or tied into a parcel. The same scene as the menu test's TowTruck_chain and TowTruck_parcel. */
	static void TestTowedCount()
	{
		for (const float Fps : { 20.f, 60.f }) for (int32 Seed = 0; Seed < 3; ++Seed)
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* W = OpenCleanCoast(Round, Car, 900 + Seed);
			if (!Round || !Car) return;
			Round->bEndlessHealth = true;
			Round->StartWave(); Round->SkipQueue();
			Car->DriveThis("TowTruck");
			ACrowd* C = Round->Crowd();
			FTrucks::ChainMost = 3.f; FTrucks::ChainGrab = 1.5f;
			// Three harpoons, four, and four with the effect that makes the dog tie parcels.
			for (int32 Step = 0; Step < 3; ++Step)
			{
				const int32 Level = Step ? 5 : 4;
				const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f; const FVector2f P = R.At(From), F = -R.Forward(From);
				RoundClock::SendHome(*C); FTrucks::Reset(); // Clear() alone would restart the clock the weapon goes by, and the chain would still hold the old crowd's ids
				Car->PlaceAt(FVector(P.X, P.Y, C->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
				for (int32 i = 0; i < 40; ++i) C->Spawn("Surfer", 0, From - 4.f - i / 2 * 1.5f, i % 2 ? 230.f : -230.f, 1.f, 0.f);
				FLoadout& L = Round->Arms()->Load; L.Clear(); L.Give("HarpoonChain", Level); if (Step == 2) L.Give("Grudge", 1); Round->Arms()->Refresh();
				Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = .35f;
				TSet<int32> Chain, Parcel, Behind;
				const int32 Stop = int32(14 * Fps);
				for (int32 i = 0; i < Stop; ++i)
				{
					W->Step(1.f / Fps);
					for (const FSurfer& S : C->Surfers) if (!S.bDead && S.Mood == ESurferMood::Held)
					{
						if (S.HoldClip == ESurferClip::Dragged) { Chain.Add(S.Id); Behind.Add(S.Id); }
						else if (S.HoldClip == ESurferClip::Wrapped) { Parcel.Add(S.Id); Behind.Add(S.Id); }
					}
				}
				const int32 Towed = FTruckMoves::Get().Towed, Seen = Behind.Num();
				std::fprintf(stderr, "Tow truck: %.0f fps, seed %d, step %d: %d counted, chain %d, parcel %d.\n", Fps, Seed, Step, Towed, Chain.Num(), Parcel.Num());
				Expect(Towed >= Seen, "Tow truck: somebody behind the truck wasn't counted: " + std::to_string(Towed) + " of " + std::to_string(Seen));
				Expect(Towed >= 8, "Tow truck: only " + std::to_string(Towed) + " towed in step " + std::to_string(Step));
				Expect((Parcel.Num() > 0) == (Step == 2), "Tow truck: parcels are for the last level with its effect, and for nothing else");
			}
			FTrucks::ChainMost = FTrucks::ChainGrab = 1.f;
		}
	}

	static void TestRouteFinderGridGrowth()
	{
		const auto MakeFlat = [](int32 W, int32 H)
		{
			FRouteFinder RF;
			RF.Low = FVector2f::ZeroVector;
			RF.Wide = W;
			RF.Tall = H;
			RF.High.Init(0.f, W * H);
			RF.Risk.Init(0.f, W * H);
			return RF;
		};

		const auto SamePath = [](const TArray<FVector>& A, const TArray<FVector>& B)
		{
			if (A.Num() != B.Num()) return false;
			for (int32 i = 0; i < A.Num(); ++i)
				if (!A[i].Equals(B[i], 0.01)) return false;
			return true;
		};

		// Exact failing sequence from PR #417 finding 1:
		// 1) Small 10x10 grid with one blocked cell warms thread_local Seen/Block with Gen=1.
		FRouteFinder Small = MakeFlat(10, 10);
		TArray<FVector2f> SmallBlocked = { FVector2f(1500.f, 1500.f) };
		const TArray<FVector> SmallPath = Small.Find(FVector(150.0, 150.0, 0.0), FVector2f(2850.f, 2850.f), SmallBlocked);
		Expect(SmallPath.Num() > 1 && SmallPath.Num() <= 25, "RouteFinder: unexpected small path length");
		if (SmallPath.Num() > 0)
		{
			Expect(SmallPath[0].Equals(FVector(150.0, 150.0, 0.0), 1.0), "RouteFinder: small path wrong start");
			Expect(SmallPath.Last().Equals(FVector(2850.0, 2850.0, 0.0), 1.0), "RouteFinder: small path did not reach target");
		}

		// 2) Bigger 20x20 flat unblocked grid right after Small:
		// With the old Scratch.Gen = 0 bug, call #1 stopped 12 m off-target at (150, 1350).
		FRouteFinder Big = MakeFlat(20, 20);
		TArray<FVector2f> NoBlocked;
		const TArray<FVector> BigFirst = Big.Find(FVector(5850.0, 150.0, 0.0), FVector2f(150.f, 150.f), NoBlocked);
		const TArray<FVector> BigSecond = Big.Find(FVector(5850.0, 150.0, 0.0), FVector2f(150.f, 150.f), NoBlocked);
		Expect(BigFirst.Num() == 20, "RouteFinder: big grid first call expected length 20, got " + std::to_string(BigFirst.Num()));
		if (BigFirst.Num() > 0)
		{
			Expect(BigFirst[0].Equals(FVector(5850.0, 150.0, 0.0), 1.0), "RouteFinder: big grid wrong start");
			Expect(BigFirst.Last().Equals(FVector(150.0, 150.0, 0.0), 1.0), "RouteFinder: big grid first call stopped off-target");
		}
		Expect(SamePath(BigFirst, BigSecond), "RouteFinder: big grid first call differed from repeat call");

		// 3) Shrink back to Small, then grow again to 30x30 and verify first call matches repeat call identically.
		const TArray<FVector> SmallRepeat = Small.Find(FVector(150.0, 150.0, 0.0), FVector2f(2850.f, 2850.f), SmallBlocked);
		Expect(SamePath(SmallPath, SmallRepeat), "RouteFinder: small grid differed after larger grid");

		FRouteFinder Huge = MakeFlat(30, 30);
		const TArray<FVector> HugeFirst = Huge.Find(FVector(8850.0, 150.0, 0.0), FVector2f(150.f, 150.f), NoBlocked);
		const TArray<FVector> HugeSecond = Huge.Find(FVector(8850.0, 150.0, 0.0), FVector2f(150.f, 150.f), NoBlocked);
		Expect(HugeFirst.Num() == 30, "RouteFinder: huge grid first call expected length 30, got " + std::to_string(HugeFirst.Num()));
		if (HugeFirst.Num() > 0)
			Expect(HugeFirst.Last().Equals(FVector(150.0, 150.0, 0.0), 1.0), "RouteFinder: huge grid first call stopped off-target");
		Expect(SamePath(HugeFirst, HugeSecond), "RouteFinder: huge grid first call differed from repeat call");
	}

	// Fork from the same loaded fight so both runs inherit identical clocks, random streams and towers.
	struct FStepResult
	{
		uint64 Pictures = 0;
		int32 Kills = 0, Wave = 0;
		float Damage = 0.f;
	};

	static FStepResult PlayCrowdSteps(UWorld* W, ARoundGame& R, FSpeedSwitch& Switch, bool bOn)
	{
		ACrowd& C = *R.Crowd();
		FSpeedSwitches::Set(Switch, bOn ? 1 : 0);
		FCrowdFast::ResetStats();
		FStateHash Hash;
		for (int32 Frame = 0; Frame < 360; ++Frame)
		{
			if (Frame == 55 || Frame == 58) R.SetPaused(Frame == 55);
			if (Frame == 95 || Frame == 98) R.SetBuilding(Frame == 95);
			if (Frame == 135 || Frame == 138) R.Freeze(Frame == 135); // a chest
			if (Frame == 180 || Frame == 190) FSpeedSwitches::Set(Switch, bOn && Frame == 190 ? 1 : 0);
			if (Frame == 210) C.Spawn("KiteSurfer", 0, 35.f, 0.f, 1.f, 1.f);
			if (Frame == 220 && C.Surfers.Num() > 20) C.Surfers[20].Pos.X += 2300.;
			const bool bStopped = W->IsPaused();
			const bool bSlow = Frame >= 280;
			const bool bHitch = Frame == 250;
			const uint32 Before = R.Beat.StepCount();
			const uint64 Reused = FCrowdFast::StatPreparedSteps;
			W->Step(bHitch ? .05f : bSlow ? 1.f / 60.f : 1.f / 144.f);
			if (bStopped) Expect(R.Beat.StepCount() == Before, "fight advanced during pause, building or chest");
			if (!FCrowdFast::bPrepareSpacing || bStopped || bSlow || bHitch)
				Expect(!C.SpacingWork.IsValid() && FCrowdFast::StatPreparedSteps == Reused, "used work across a break");
			if (Frame == 251) Expect(FCrowdFast::StatPreparedSteps == Reused, "pre-hitch spacing survived");
			Hash.Add(R.Beat.StepCount()); Hash.Add(FInstancePool::Thinks.Count);
			Hash.Add(R.News.Kills); Hash.Add(R.News.TowerDamage); Hash.Add(R.Wave());
			for (const ATowerActor* T : R.AllTowers()) { Hash.Add(T->Cooldown); Hash.Add(T->LockId); }
			for (const FSurfer& S : C.Surfers)
			{
				Hash.Add(S.Id); Hash.Add(S.Pos); Hash.Add(S.Health); Hash.Add(S.bDead);
				Hash.Add(S.bSwinging); Hash.Add(S.SwingTime); Hash.Add(S.NextAttack);
				Hash.Add(int32(S.Boss.Act)); Hash.Add(S.Boss.Time); Hash.Add(S.Boss.Aim);
			}
		}
		Expect((FCrowdFast::StatReusedPushes > 0) == bOn, "wrong spacing path or no cached pushes used");
		FSpeedSwitches::Set(Switch, 0);
		Expect(!FCrowdFast::bPrepareSpacing, "F1 reset did not release crowd preparation");
		return { Hash.H, R.News.Kills, R.Wave(), R.News.TowerDamage };
	}

	static void TestCrowdCellOrder()
	{
		// At X=0, Y=0 and Y=2048 share the first shelf. -1 shares the last
		// with 2047. Filtering one key must not disturb the other's visit order.
		FCrowdCells<300> Cells;
		const int32 Rows[] = { 0, -1, 2048, 2047, 7 };
		for (const int32 Count : { 1000, 0, 17, 1024, 1 })
		{
			Cells.Fill(Count, [&](int32 i, FVector2f& At)
			{
				At = FVector2f(0.f, Rows[i % 5] * 300.f);
				return i % 7 != 0;
			});
			for (const int32 Row : Rows)
			{
				TArray<int32> Want, Got;
				for (int32 i = 0; i < Count; ++i) if (i % 7 && Rows[i % 5] == Row) Want.Add(i);
				Cells.In(0, Row, [&](int32 i) { Got.Add(i); });
				Expect(Got == Want, "surfers must stay in crowd order through a shelf collision or refill");
				int32 Seen = 0;
				const bool bFound = Cells.InUntil(0, Row, [&](int32 i)
				{
					Expect(Want.IsValidIndex(Seen) && Want[Seen] == i, "first targets must match the full visit");
					return ++Seen == 3;
				});
				Expect(bFound == (Want.Num() >= 3) && Seen == FMath::Min(Want.Num(), 3), "stop at the third target");
			}
		}
	}

	static void TestPreparedCrowd()
	{
		FSpeedSwitch* Switch = nullptr;
		for (FSpeedSwitch& Item : FSpeedSwitches::All()) if (Item.Key == "PrepareCrowd") Switch = &Item;
		Expect(Switch && !Switch->Now && !Switch->bPrice && Switch->bOffFirst && !FCrowdFast::bPrepareSpacing,
			"PrepareCrowd must be saved, resettable and initially off");
		if (!Switch) return;
		ARoundGame::bCountDown = false;
		for (int32 Seed : { 29, 71 })
		{
			ARoundGame* R = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* W = OpenCleanCoast(R, Car, Seed);
			if (!R || !Car) return;
			for (TActorIterator<ARoundTest> It(W); It; ++It) It->SetActorTickEnabled(false);
			R->bEndlessHealth = true;
			R->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };
			R->StartWave(); R->SkipQueue();
			for (int32 i = 0; i < R->Map().Sites.Num() && R->AllTowers().Num() < 6; ++i) R->Build(i, "WaterCannon");
			if (R->AllTowers().IsEmpty()) { Expect(false, "no towers in test"); return; }
			ACrowd& C = *R->Crowd();
			for (int32 i = 0; i < 700; ++i)
			{
				const int32 Road = i % R->Map().Roads.Num();
				const float Along = R->Map().Roads[Road].Length() * (.2f + .006f * (i % 100));
				FSurfer& S = C.Spawn(i % 13 ? "Surfer" : "KiteSurfer", Road, Along, float(i % 7 - 3) * 70.f, 3.f, .1f);
				if (i < 12)
				{
					S.Pos = S.Was = R->Tower(0)->GetActorLocation() + FVector(600., 30. * i, 0.);
					S.Health = 1.f; S.StopUntil = C.Clock() + 2.;
				}
			}
			C.Spawn("SharkRider", 0, 100.f, 0.f, 10.f, .1f);
			// A job queued before loading a crowd must not follow the restored actors.
			C.PrepareStep();
			Expect(C.SpacingWork.IsValid(), "no job to discard on restore");
			auto Restored = C.Surfers;
			C.RestoreSurfers(MoveTemp(Restored));
			Expect(!C.SpacingWork.IsValid(), "job survived restoring the crowd");
			int Channel[2];
			if (pipe(Channel) != 0) { Expect(false, "could not compare the two fights"); return; }
			std::fflush(nullptr);
			const pid_t Child = fork();
			if (Child == 0)
			{
				close(Channel[0]);
				Failures.clear();
				const FStepResult Usual = PlayCrowdSteps(W, *R, *Switch, false);
				for (const auto& Failure : Failures) std::fprintf(stderr, "%s\n", Failure.c_str());
				const bool bSent = write(Channel[1], &Usual, sizeof(Usual)) == sizeof(Usual);
				_exit(bSent && Failures.empty() ? 0 : 1);
			}
			close(Channel[1]);
			FStepResult Usual;
			const bool bRead = read(Channel[0], &Usual, sizeof(Usual)) == sizeof(Usual);
			close(Channel[0]);
			int Status = 0;
			if (Child < 0 || waitpid(Child, &Status, 0) != Child || !WIFEXITED(Status) || WEXITSTATUS(Status) || !bRead)
			{ Expect(false, "control fight failed"); return; }
			// One seed with only spacing, the other also with fewer helpers on the two foreground loops.
			const TGuardValue<int32> MoveHelpers(FCrowdWorkers::Step, Seed == 71 ? 3 : INDEX_NONE);
			const TGuardValue<int32> DrawHelpers(FCrowdWorkers::Draw, Seed == 71 ? 0 : INDEX_NONE);
			const FStepResult Early = PlayCrowdSteps(W, *R, *Switch, true);
			Expect(Usual.Damage > 0 && Usual.Kills > 0, "control fight had no tower hits or kills");
			Expect(Early.Wave == Usual.Wave && Early.Damage == Usual.Damage && Early.Kills == Usual.Kills,
				"wave, tower damage or kills changed for seed " + std::to_string(Seed));
			Expect(Early.Pictures == Usual.Pictures, "positions, attack timing or picture count changed for seed " + std::to_string(Seed));
		}
	}

	static void TestFullLandings()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 53) || !Round || !Car) return;
		const TGuardValue<float> Room(ARoundGame::LandingTry, 10.f);
		Round->SkipTo(26);
		Round->StartWave();
		Round->SkipQueue();
		ACrowd& C = *Round->Crowd();
		const int32 Open = Round->RoadsOpen();
		Expect(Open > 1, "several landings to choose from");
		for (int32 i = 0; i < Open; ++i) C.Spawn("Surfer", i, 3.f, 0.f, 1.f, 1.f);
		Round->Queue.Add({ C.Clock(), "Surfer", 10, 0 });
		Round->Fight(.05f);
		Expect(Round->Queue.Num() == 1 && Round->Queue[0].bLooked, "a blocked group remembers checking the landings");
		const int32 Seed = Round->Dice.GetCurrentSeed();
		Round->Fight(.05f);
		Expect(Round->Queue.Num() == 1 && Round->Dice.GetCurrentSeed() == Seed, "waiting another step does not reroll the landing");
		RoundClock::SendHome(C);
		Round->Fight(.05f);
		Expect(!Round->QueueLeft() && C.Alive() == 10, "the whole group lands when there is room");

		// Use the dam's real roads without needing the dam's art on the test machine.
		FRoadMap Dam;
		if (!Dam.Load("Dam") || Dam.Roads.Num() < 3) { Expect(false, "loaded the dam roads"); return; }
		const TGuardValue<const FRoadMap*> Map(C.Map, &Dam);
		const FVector2f Shared = Dam.Roads[2].At(57.f);
		for (FSurfer& S : C.Surfers) S.Pos = FVector(Shared.X, Shared.Y, 0.);
		TArray<int32> Full;
		C.FullestAtLandings(Full);
		Expect(Full[0] == 10 && Full[2] == 10 && Full[1] == 0,
			"a crowd within 75 metres of two landings counts once for each");
	}

	/** No surfer may ever appear in two visual body pools (e.g. held LOD 2/3 and promoted LOD 1, or LOD + StandInCards) in the same picture. */
	static void TestSurferInOnePoolOnly()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 909);
		if (!Round || !Car) return;
		Round->bEndlessHealth = true;
		Round->StartWave();
		Round->SkipQueue();
		ACrowd& C = *Round->Crowd();
		C.Clear();
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		W->Step(1.f / 60.f);

		const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(W, 0);
		Expect(Cam != nullptr, "surfer_in_one_pool_only: camera manager missing");
		if (!Cam) return;
		const FVector Eye = Cam->GetCameraLocation();
		FVector Fwd = Cam->GetCameraRotation().Vector();
		Fwd.Z = 0.0;
		if (!Fwd.Normalize()) Fwd = FVector::ForwardVector;
		const FVector Right(-Fwd.Y, Fwd.X, 0.0);

		const int32 SurferKind = C.KindOf("Surfer");
		Expect(SurferKind >= 0 && C.Kinds.IsValidIndex(SurferKind) && !C.Kinds[SurferKind].Looks.IsEmpty(),
			"surfer_in_one_pool_only: Surfer kind/looks missing");
		if (SurferKind < 0 || !C.Kinds.IsValidIndex(SurferKind) || C.Kinds[SurferKind].Looks.IsEmpty()) return;

		// In sparse-checkout harness builds, .uasset files are absent so LOD 1-3 and stand-in pools need synthetic meshes
		// matching ACrowd::Setup / EnsureStandInPools so every LOD bucket and far-pool hold path is truly exercised.
		UStaticMesh* DummyMesh = NewObject<UStaticMesh>(&C);
		{
			ACrowd::FKind& K = C.Kinds[SurferKind];
			const uint8 Phase = uint8((SurferKind % 250) + 1);
			for (ACrowd::FLook& Look : K.Looks)
			{
				for (int32 L = 0; L < 4; ++L)
				{
					if (!Look.Pools[L].Mesh)
					{
						Look.Pools[L].Mesh = FInstancePool::Make(&C, DummyMesh, 9, L < 3, L < 2, 8);
						C.Meshes.Add(Look.Pools[L].Mesh);
					}
				}
				Look.Pools[2].FarGroup = Phase;
				Look.Pools[3].FarGroup = Phase;
			}
			if (!C.StandInBlobs.Mesh)
			{
				C.StandInBlobs.Mesh = FInstancePool::Make(&C, DummyMesh, 4, false, false, 64);
				C.Meshes.Add(C.StandInBlobs.Mesh);
			}
			if (!C.StandInCards.Mesh)
			{
				C.StandInCards.Mesh = FInstancePool::Make(&C, DummyMesh, 3, false, false, 64);
				C.Meshes.Add(C.StandInCards.Mesh);
			}
			C.BindAllCrowdPools();
		}
		Expect(C.Kinds[SurferKind].Looks[0].Pools[2].Mesh != nullptr && C.Kinds[SurferKind].Looks[0].Pools[1].Mesh != nullptr,
			"surfer_in_one_pool_only: expected LOD 1 and LOD 2 pools to have meshes");

		// Place 30 well-separated surfers (>= 500 cm apart in XY) across LOD 0, 1, 2, 3, behind camera, and across the LOD 1<->2 boundary.
		const auto PlaceGrid = [&]()
		{
			C.Clear();
			const double Bands[] = { 800.0, 2200.0, 4200.0, 7200.0, -2500.0 };
			const int32 PerBand[] = { 6, 6, 6, 6, 4 };
			for (int32 b = 0; b < 5; ++b)
			{
				for (int32 j = 0; j < PerBand[b]; ++j)
				{
					const double Lat = (j - (PerBand[b] - 1) * 0.5) * 600.0;
					const FVector2f XY(float(Eye.X + Fwd.X * Bands[b] + Right.X * Lat), float(Eye.Y + Fwd.Y * Bands[b] + Right.Y * Lat));
					FSurfer& S = C.Spawn("Surfer", 0, 20.f, 0.f, 10.f, 0.1f);
					S.Pos = S.Was = FVector(XY.X, XY.Y, double(C.Ground(XY, float(Eye.Z))));
					S.Model = j % C.Kinds[S.Kind].Looks.Num();
					S.DrawLod = -1;
				}
			}
			// Two boundary walkers (indices 28 and 29) that cross between LOD 1 (< 30 m) and LOD 2 (> 30 m) during the test,
			// placed laterally clear of the 6-surfer bands ([-1500, +1500]) so distinct surfers stay >= 900 cm apart.
			for (int32 w = 0; w < 2; ++w)
			{
				const double Dist = w == 0 ? 2500.0 : 3500.0;
				const double Lat = (w == 0 ? -1.0 : 1.0) * 2400.0;
				const FVector2f XY(float(Eye.X + Fwd.X * Dist + Right.X * Lat), float(Eye.Y + Fwd.Y * Dist + Right.Y * Lat));
				FSurfer& S = C.Spawn("Surfer", 0, 20.f, 0.f, 10.f, 0.1f);
				S.Pos = S.Was = FVector(XY.X, XY.Y, double(C.Ground(XY, float(Eye.Z))));
				S.Model = 0;
				S.DrawLod = -1;
			}
		};

		const auto CheckFrame = [&](const char* Label, int32 Frame, int32& MaxFarShown, int32& MaxBlobShown)
		{
			struct FEntry { int32 PoolId; FVector Pos; };
			TArray<FEntry> Live;
			int32 TotalBodyShown = 0;
			int32 PoolId = 0;

			for (int32 k = 0; k < C.Kinds.Num(); ++k)
			{
				const ACrowd::FKind& K = C.Kinds[k];
				for (int32 m = 0; m < K.Looks.Num(); ++m)
				{
					int32 SurfersOfLook = 0;
					for (const FSurfer& S : C.Surfers)
						if (S.Kind == k && FMath::Min(S.Model, K.Looks.Num() - 1) == m) ++SurfersOfLook;

					int32 LookShown = 0;
					for (int32 L = 0; L < 4; ++L)
					{
						const FInstancePool& P = K.Looks[m].Pools[L];
						const int32 N = (P.Mesh && P.Mesh->IsVisible()) ? P.Shown : 0;
						LookShown += N;
						TotalBodyShown += N;
						if (L >= 2) MaxFarShown = FMath::Max(MaxFarShown, N);
						for (int32 i = 0; i < N && i < P.Now.Num(); ++i)
							Live.Add({ PoolId, P.Now[i].GetLocation() });
						++PoolId;
					}
					Expect(LookShown <= SurfersOfLook,
						std::string("surfer_in_one_pool_only [") + Label + "] frame " + std::to_string(Frame)
						+ ": look (" + std::to_string(k) + "," + std::to_string(m) + ") drew "
						+ std::to_string(LookShown) + " instances across LOD 0..3 for only " + std::to_string(SurfersOfLook) + " surfers");
				}
			}

			auto CollectPool = [&](const FInstancePool& P)
			{
				const int32 N = (P.Mesh && P.Mesh->IsVisible()) ? P.Shown : 0;
				TotalBodyShown += N;
				for (int32 i = 0; i < N && i < P.Now.Num(); ++i)
					Live.Add({ PoolId, P.Now[i].GetLocation() });
				++PoolId;
			};
			CollectPool(C.StandInCards);
			CollectPool(C.Suit);
			for (int32 p = 0; p < 3; ++p) for (int32 f = 0; f < 2; ++f) CollectPool(C.PopSuits[p][f]);

			if (C.StandInBlobs.Mesh && C.StandInBlobs.Mesh->IsVisible())
				MaxBlobShown = FMath::Max(MaxBlobShown, C.StandInBlobs.Shown);

			Expect(TotalBodyShown <= C.Surfers.Num(),
				std::string("surfer_in_one_pool_only [") + Label + "] frame " + std::to_string(Frame)
				+ ": total body instances (" + std::to_string(TotalBodyShown) + ") exceeded surfer count (" + std::to_string(C.Surfers.Num()) + ")");

			// Cross-pool duplicate position check: distinct surfers are placed >= 500 cm apart, so any two live instances
			// from different body pools within 150 cm in XY mean the same surfer was left in two pools on the same picture.
			for (int32 a = 0; a < Live.Num(); ++a)
			{
				for (int32 b = a + 1; b < Live.Num(); ++b)
				{
					if (Live[a].PoolId == Live[b].PoolId) continue;
					const double DistSq2D = FVector::DistSquared2D(Live[a].Pos, Live[b].Pos);
					if (DistSq2D < 150.0 * 150.0)
					{
						Expect(false,
							std::string("surfer_in_one_pool_only [") + Label + "] frame " + std::to_string(Frame)
							+ ": duplicate surfer in pools " + std::to_string(Live[a].PoolId) + " and " + std::to_string(Live[b].PoolId)
							+ " (dist2D=" + std::to_string(FMath::Sqrt(DistSq2D)) + " cm)");
						return;
					}
				}
			}
		};

		const TGuardValue<int32> CpuModeGuard(FPhoneCpu::Mode, 1);
		const TGuardValue<bool> CpuInstGuard(FPhoneCpu::bInstances, true);
		const TGuardValue<int32> UnseenModeGuard(FPhoneUnseen::Mode, 0);
		const TGuardValue<bool> BlobGuard(FSpeedLab::bStandInCrowdBlobs, false);
		const TGuardValue<bool> CardGuard(FSpeedLab::bStandInCrowdCards, false);
		const TGuardValue<bool> FastGuard(FCrowdFast::bEnabled, true);
		FPhoneCpu::Refresh();
		FPhoneUnseen::Refresh();

		struct FMode { const char* Name; bool bFast; bool bBlobs; bool bCards; int32 Unseen; };
		const FMode Modes[] = {
			{ "fast+blobs", true, true, false, 0 },
			{ "serial+blobs", false, true, false, 0 },
			{ "fast+plain", true, false, false, 0 },
			{ "serial+plain", false, false, false, 0 },
			{ "fast+cards", true, true, true, 0 },
			{ "serial+cards", false, true, true, 0 },
			{ "fast+blobs+unseen", true, true, false, 1 },
			{ "serial+blobs+unseen", false, true, false, 1 },
		};

		for (const FMode& M : Modes)
		{
			FCrowdFast::bEnabled = M.bFast;
			FSpeedLab::bStandInCrowdBlobs = M.bBlobs;
			FSpeedLab::bStandInCrowdCards = M.bCards;
			FPhoneUnseen::Mode = M.Unseen;
			FPhoneCpu::Refresh();
			FPhoneUnseen::Refresh();
			PlaceGrid();

			int32 MaxFarShown = 0, MaxBlobShown = 0;
			bool bSawHeld = false;
			for (int32 Frame = 0; Frame < 12; ++Frame)
			{
				++GFrameCounter;
				// Walk the two boundary surfers across the 30 m LOD 1<->2 transition.
				if (C.Surfers.Num() >= 30)
				{
					const double D0 = 2500.0 + Frame * 110.0;
					const double D1 = 3500.0 - Frame * 110.0;
					const FVector2f XY0(float(Eye.X + Fwd.X * D0 - Right.X * 2400.0), float(Eye.Y + Fwd.Y * D0 - Right.Y * 2400.0));
					const FVector2f XY1(float(Eye.X + Fwd.X * D1 + Right.X * 2400.0), float(Eye.Y + Fwd.Y * D1 + Right.Y * 2400.0));
					C.Surfers[28].Was = C.Surfers[28].Pos;
					C.Surfers[28].Pos = FVector(XY0.X, XY0.Y, double(C.Ground(XY0, float(Eye.Z))));
					C.Surfers[29].Was = C.Surfers[29].Pos;
					C.Surfers[29].Pos = FVector(XY1.X, XY1.Y, double(C.Ground(XY1, float(Eye.Z))));
				}
				FViewCull::Current(W);
				if (C.Kinds[SurferKind].Looks[0].Pools[2].IsFarHeld(true)) bSawHeld = true;
				C.Draw(1.f / 60.f);
				CheckFrame(M.Name, Frame, MaxFarShown, MaxBlobShown);
			}
			Expect(bSawHeld, std::string("surfer_in_one_pool_only [") + M.Name + "]: never hit a far-held frame");
			if (!M.bCards)
				Expect(MaxFarShown > 0, std::string("surfer_in_one_pool_only [") + M.Name + "]: far LOD 2/3 pools were never populated");
			if (M.bBlobs && !M.bCards)
				Expect(MaxBlobShown > 0, std::string("surfer_in_one_pool_only [") + M.Name + "]: StandInBlobs pool was never populated");
		}
		FPhoneCpu::Refresh();
		FPhoneUnseen::Refresh();
	}

	/** A parked, unarmed car on Coast, coming back from building in a live wave. */
	static void TestRiderReturn()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 53) || !Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		Round->SkipTo(14);
		Round->StartWave();
		Car->PlaceAt(FVector(8100., 7900., 1610.), FVector::ForwardVector);
		for (int32 i = 0; i < 1314; ++i) Round->Fight(1.f / 60.f);
		Round->SetBuilding(true);
		Round->SetBuilding(false);
		int32 Sent = 0;
		for (int32 i = 0; i <= 360; ++i)
		{
			if (i) Round->Fight(1.f / 60.f);
			int32 Boards = 0, Close = 0, CloseRiders = 0;
			for (const FSurfer& S : C.Surfers)
			{
				if (S.bDead) continue;
				if (S.bSurfsToCar && S.bRodeToCar)
				{
					++Boards;
					if (i && S.MoodTime < .02f) ++Sent;
				}
				if (FVector::DistSquared2D(S.Pos, Car->GetActorLocation()) < 4000. * 4000.)
				{
					++Close;
					if (S.bRodeToCar) ++CloseRiders;
				}
			}
			if (i % 60 == 0) std::fprintf(stderr, "Build +%ds wave %d, %d riding, %d sent since exit, within 40m %d (%d riders)\n",
				i / 60, Round->Wave(), Boards, Sent, Close, CloseRiders);
			Expect(Round->Wave() == 14, "return changed the running wave");
			// No eligible pack is also a valid return. The forced interception below checks a launch.
			Expect(Boards <= 8, "more than eight riders");
			if (i < 300) Expect(!Sent && CloseRiders <= 8, "new launch or riders stacked during build grace");
		}
	}

	static void TestRiderAttack()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 54);
		if (!Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		Round->SkipTo(14);
		FNonstop::bByHand = false;
		FNonstop::bRobots = true;
		FNonstop::bOn = true;
		Round->Nonstop.Wait(false);
		Expect(!Round->Nonstop.Advance(*Round, 2.95f), "setup before countdown expiry");
		Round->SetBuilding(true);
		Round->SetBuilding(false);
		Expect(Round->Nonstop.Left() >= 3.f && !Round->Nonstop.Advance(*Round, 2.99f), "short countdown survived building");
		Expect(Round->Nonstop.Advance(*Round, .02f), "automatic wave failed to resume");
		Round->StartWave();
		FVector Ahead;
		PlaceCarAndCrowd(W, Round, Car, 180.f, 0.f, 0.f, 0, false, false, Ahead);
		const auto Fill = [&](int32 Count)
		{
			for (int32 i = 0; i < Count; ++i)
			{
				FSurfer& S = C.Spawn("SurferNoodles", 0, 10.f, 0.f, 1.f, 1.f);
				S.Pos = S.Was = Car->GetActorLocation() + FVector(8000. + i * 10., 0., 0.);
				S.Left = 120.f;
			}
		};
		Fill(3);
		Expect(!FCrowdArrow::CanSearch(*Round), "search arrow before the last landing");
		Fill(397);
		FCrowdArrow Arrow;
		for (int32 i = 0; i < 20; ++i) Arrow.Step(*Round, Car->GetActorLocation(), .2f);
		Expect(!Arrow.Shown() && !FCrowdArrow::AtTank(C), "ordinary crowd got an arrow");
		for (int32 i = 0; i < 50; ++i) C.Surfers[300 + i].Mood = ESurferMood::HitTank;
		Expect(FCrowdArrow::AtTank(C) == 50 && !FCrowdArrow::CanSearch(*Round), "tank alert must group all fifty, without a search arrow");
		Expect(FCrowdArrow::RecentHit(10., 8.) && !FCrowdArrow::RecentHit(10., 7.) && !FCrowdArrow::RecentHit(10., 11.), "tower warning lifetime");
		for (int32 Limit : { 2, 3 })
		{
			FCalmScreen::FEdgeRoom Room(Limit);
			Expect(Room.Take(false) && Room.Take(false) && !Room.Take(false) && Room.Take(true) && !Room.Take(true), "two ordinary arrows plus the boss");
		}
		Round->SkipQueue();
		Expect(!FCrowdArrow::CanSearch(*Round), "hundreds left after last landing");
		C.CarDrawCm = 6000.f;
		C.SurfSeconds = FNonstop::Num("SurfSeconds");
		C.SurfSpeed = FNonstop::Num("SurfSpeed") * 100.f;
		for (int32 i = 0; i < 16; ++i) C.Surfers[i].Pos = Car->GetActorLocation() + FVector(4600., i * 10., 0.);
		const auto CountBoards = [&]()
		{
			int32 N = 0;
			for (const FSurfer& S : C.Surfers) if (!S.bDead && S.bSurfsToCar) ++N;
			return N;
		};
		for (int32 Modal = 0; Modal < 3; ++Modal)
		{
			if (Modal == 1) { Round->Freeze(true); Round->Freeze(false); }
			if (Modal == 2) { Round->SetPaused(true); Round->SetPaused(false); }
			C.PassTime(4.99f);
			C.SendRiders();
			Expect(!CountBoards(), "new group before five driving seconds");
			C.PassTime(.02f);
			Expect(Round->Nonstop.CanSendRiders(C.Clock()), "grace did not expire");
		}
		C.SendRiders();
		Expect(CountBoards() == 8 && Round->Nonstop.Warning(C.Clock()) == 8, "first group and warning");
		Expect(!Round->Nonstop.Warning(C.Clock() + 3.) && !Round->Nonstop.CanSendRiders(C.Clock() + 11.), "warning or cooldown duration");
		C.PassTime(13.f);
		C.SendRiders();
		Expect(CountBoards() == 8, "second group stacked on first");
		for (FSurfer& S : C.Surfers)
			if (S.bSurfsToCar) { S.Mood = ESurferMood::Chase; S.bSurfsToCar = false; break; }
		C.SendRiders();
		Expect(CountBoards() == 7, "chasing rider replaced early");

		// Let one real rider come all the way in on a stretch of open road.
		C.Clear();
		Round->Nonstop.Wait(true);
		Fill(8);
		const FVector Direction = (Ahead - Car->GetActorLocation()).GetSafeNormal2D();
		for (FSurfer& S : C.Surfers) S.Pos = S.Was = Car->GetActorLocation() + Direction * 4300.;
		C.SendRiders();
		if (CountBoards() != 8) { Expect(false, "could not start test attack"); return; }
		for (int32 i = 1; i < 8; ++i) C.Hurt(C.Surfers[i], 1000.f, { INDEX_NONE, "SquirtGun" });
		const int32 RiderId = C.Surfers[0].Id;
		constexpr float Dt = 1.f / 60.f;
		C.PassTime(Dt); C.Advance(Dt);
		FSurfer* Rider = C.Find(RiderId);
		if (!Rider || !Rider->bSurfsToCar) { Expect(false, "lost rider"); return; }
		Expect(FMath::IsNearlyEqual(C.Hurt(*Rider, 4.f, { INDEX_NONE, "SquirtGun" }), 4.f, .001f), "board reduced weapon damage");
		Expect(FMath::IsNearlyEqual(C.Force(*Rider), 1.f, .001f), "rider attack not at full strength");
		const float Before = Round->News.CarLost;
		bool bLanded = false;
		for (int32 i = 0; i < 900; ++i)
		{
			const FVector Was = Rider->Pos;
			C.PassTime(Dt); C.Advance(Dt);
			Rider = C.Find(RiderId);
			if (!Rider) break;
			if (Rider->bSurfsToCar)
			{
				const double Speed = FVector::Dist2D(Was, Rider->Pos) / Dt;
				Expect(Speed <= 901. && Speed <= Car->CouldDrive() * .75 + 1., "board outpaced the car speed limit");
				if (FVector::Dist2D(Was, Car->GetActorLocation()) > 1000.) Expect(Speed > 500., "rider stalled before the dismount");
			}
			else bLanded |= Rider->Mood == ESurferMood::Chase;
		}
		Expect(bLanded && Round->News.CarLost >= Before + 1.49f, "surviving rider did not land and hit the parked car");
		Expect(Round->News.CarLost <= Before + 3.01f && Rider && Rider->Mood != ESurferMood::Chase, "spent rider kept attacking the parked car");

		C.Clear();
		Fill(3);
		for (int32 i = 0; i < 20; ++i) Arrow.Step(*Round, Car->GetActorLocation(), .2f);
		Expect(Arrow.Shown() && Arrow.Count() == 3, "last distant surfers have no direction");
		Fill(397);
		Arrow.Step(*Round, Car->GetActorLocation(), .01f);
		Expect(!Arrow.Shown(), "search arrow lingered into a crowd");
	}

	/** Neighbouring landings share a destination, but retrying the same map starts a new group. */
	static void TestRideInRetry()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 63) || !Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		const auto Land = [&]()
		{
			for (int i = 0; i < 4; ++i) C.Spawn("Surfer", 0, 3.f, 0.f, 1.f, 1.f);
			C.RideIn(0, 4);
			Expect(C.Surfers.Last().bRidesIn, "the group has an inland destination");
		};
		Round->Restart(true);
		Land();
		const int32 Left = C.RideGoalLeft, Seed = C.Luck().GetCurrentSeed();
		const FVector2f First = C.Surfers.Last().RideTo;
		Land();
		Expect(C.RideGoalLeft == Left - 4, "another landing in this round shares the destination");
		Round->Restart(true);
		Land();
		Expect(C.RideGoalLeft == Left && C.Luck().GetCurrentSeed() == Seed && C.Surfers.Last().RideTo == First,
			"a retry picks its first route afresh, just like a clean start");
	}

	static void TestKiteDive()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 136);
		if (!W || !Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		const auto Tick = [&](int Frames)
		{
			for (int i = 0; i < Frames; ++i) { C.PassTime(1.f / 60); C.Advance(1.f / 60); }
		};
		for (int Pass = 0; Pass < 4; ++Pass)
		{
			const TGuardValue<bool> Dives(ACrowd::bKiteDives, Pass != 3);
			C.Clear();
			FVector Ahead;
			PlaceCarAndCrowd(W, Round, Car, 90.f, 0.f, 0.f, 0, false, false, Ahead);
			FSurfer& S = C.Spawn("KiteSurfer", 0, 90.f, 0.f, 1.f, 1.f);
			S.NextAttack = 0;
			const FVector Spot = S.Pos;
			const float Before = Round->News.CarLost;
			Tick(15);
			Expect(Round->News.CarLost == Before, "no kite damage before warning");
			if (Pass == 3) { Expect(!S.bSwinging, "dives disabled"); break; }
			Expect(S.bSwinging && S.bSwingAtCar && S.Pos.Z > Spot.Z, "kite rises before diving");
			if (Pass == 1) Car->PlaceAt(Spot + FVector(1800, 0, -330), FVector::ForwardVector, 0.f);
			if (Pass == 2) C.Ground(S, 3.f);
			Tick(30);
			if (Pass != 2) Expect(FVector::DistSquared2D(Spot, S.Pos) < 1., "kite tracked the driver");
			const float Lost = Round->News.CarLost - Before;
			Expect(Pass == 0 ? Lost > 0.f : Lost == 0.f, "only a parked car takes the dive");
			Tick(22);
			Expect(!S.bSwinging && Round->News.CarLost == Before + Lost, "one impact and recovery");
		}
	}

	/** A real Coast road. Repeat with the same warning and steer clear on the second pass. */
	static void TestBreakingWave()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 63) || !Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		Expect(ACrowd::bBreakingWaves && ACrowd::bSmallWeapons, "breaking waves and smaller weapons start on");
		for (int32 W = 6; W < 10; ++W)
		{
			Expect(W == 9 || (BreakingWaves::Gap(W) > BreakingWaves::Gap(W + 1) && BreakingWaves::Riders(W, 14) < BreakingWaves::Riders(W + 1, 14)), "each wave up to 9 brings bigger packs sooner than the one before");
			Expect(BreakingWaves::Riders(W, 3) == 3, "a pack is never bigger than its landing");
			const TGuardValue<int32> Flat(BreakingWaves::RisePercent, 0);
			Expect(BreakingWaves::Gap(W) == 25.f - W && BreakingWaves::Riders(W, 14) == FMath::Min(14, 2 * W - 7) && !BreakingWaves::InBurst(W, 1., 1.1), "without the rise the first packs stay small and far apart");
		}
		Expect(BreakingWaves::Gap(9) == 4.f && BreakingWaves::Riders(9, 14) == 14 && BreakingWaves::Gap(10) == 4.f && BreakingWaves::Gap(18) == 4.f && BreakingWaves::Riders(10, 14) == 14 && BreakingWaves::InBurst(10, 0., 1.6), "whole packs from wave 9 on");
		const TGuardValue<bool> Waves(ACrowd::bBreakingWaves, true);
		const TGuardValue<int32> FirstWave(BreakingWaves::FirstWave, 24);
		C.Clear();
		C.Spawn("Surfer", 0, 3.f, 0.f, 1.f, 1.f);
		Expect(!C.BreakingWave(0, 1), "no early crossing");
		Round->SkipTo(26);
		Round->StartWave();
		Round->SkipQueue();
		C.Clear();
		for (int i = 0; i < 12; ++i) C.Spawn("Surfer", 0, 3.f, 0.f, 1.f, 1.f);
		C.Surfers[0].bChestCarrier = true;
		const FVector Start = C.Surfers[1].Pos;
		BreakingWaves::FirstWave = 27;
		Expect(!C.BreakingWave(0, 12), "the chosen start is respected");
		BreakingWaves::FirstWave = 24;
		Expect(C.BreakingWave(0, 12) && C.Alive() == 12 && !C.Surfers[0].bInBreaker, "only landed riders, no extra bodies or chest carriers");
		FSurfer& S = C.Surfers[1];
		Expect(S.Pos == Start && S.bInBreaker && !ACrowd::IsFoe(S), "the board starts at the landing and is not a target");
		Expect(C.Hurt(S, 100.f, { INDEX_NONE, "StormGrid" }) == 0.f && !S.bDead, "no charged hit while surfing");
		FVector2f Place;
		if (!C.Grid.Nearest(Round->Map().Roads[0].At(45.f), 1200.f, Place))
		{
			Expect(false, "no walkable road for the crossing");
			return;
		}
		const FVector2f InFront = Round->Map().Roads[0].At(68.f);
		const FVector2f Facing = (InFront - Place).GetSafeNormal();
		Car->PlaceAt(FVector(Place.X, Place.Y, C.Grid.HeightAt(Place) + 100.), FVector(Facing.X, Facing.Y, 0.), 0.f);
		S.CrestCentre = InFront;
		S.Pos = FVector(InFront.X, InFront.Y, C.Grid.HeightAt(InFront) + 60.f);
		S.bFree = true;
		S.CrestSlot = FVector2f::ZeroVector;
		constexpr float Dt = 1.f / 30.f;
		C.RideBreaker(S, Dt);
		const FVector2f Way = S.CrestCentre;
		Expect(S.bCommitted, "crest committed");
		Car->PlaceAt(Car->GetActorLocation() + FVector(0., 2000., 0.), FVector::ForwardVector, 0.f);
		for (int i = 0; i < 100 && S.bInBreaker; ++i)
		{
			S.MoodTime += Dt;
			C.RideBreaker(S, Dt);
			if (S.bInBreaker) Expect(S.CrestCentre == Way, "no steering after a dodge");
		}
		Expect(ACrowd::IsFoe(S) && S.SoftUntil > C.Clock(), "the wave breaks at the crossing");
		Expect(S.StopUntil > C.Clock(), "a dodge costs the rider time even after a committed turn");
		FSurfer& Approach = C.Surfers[6];
		Approach.bFree = true;
		Approach.Pos = FVector(InFront.X, InFront.Y, C.Grid.HeightAt(InFront) + 60.f);
		Approach.CrestCentre = InFront + Facing * 30.f;
		Approach.RideSide = 1.f;
		Car->PlaceAt(Car->GetActorLocation(), FVector(-Facing.X, -Facing.Y, 0.), 0.f);
		C.RideBreaker(Approach, .25f);
		Expect(Approach.bInBreaker && !Approach.bCommitted && Approach.RideSide == 0.f, "finish a steering leg without losing the board");
		C.Hurt(S, .1f, { INDEX_NONE, "SquirtGun" });
		Expect(S.bDead && C.Alive() == 11, "one real hit sends a landed rider flying");
		FSurfer& Miss = C.Surfers[3];
		Miss.Along = Round->Map().Roads[0].Length() * .7f;
		Miss.Off = 0.f;
		const FVector2f Late = Round->Map().Roads[0].At(Miss.Along);
		Miss.Pos = FVector(Late.X, Late.Y, C.RoadGround(0, Miss.Along));
		const FVector Before = Miss.Pos;
		Miss.Pos.Z += 60.; // board above the road
		C.RideBreaker(Miss, Dt);
		Expect(Miss.Pos == Before && ACrowd::IsFoe(Miss) && Miss.Mood == ESurferMood::Walk && !Miss.bFree && Miss.SoftUntil == C.Clock() + 3.,
			"a missed crossing puts feet on the same road before the rider recovers");
		Expect(Miss.StopUntil > C.Clock() && Miss.StopUntil <= Miss.SoftUntil && Miss.StopClip == ESurferClip::WhichWay,
			"the rider recovers where the board stopped");
		const double Saved = FVector2f::Distance(Miss.CrestStart, Miss.Flat()) / (FNonstop::Num("SurfSpeed") * 100.f);
		Expect(FMath::Abs(Miss.StopUntil - C.Clock() + .5 * (Miss.GroggyUntil - Miss.StopUntil) - Saved) < .001,
			"the tumble and slower walk together give back all time gained over the normal board");
		Expect(Miss.WalkShare(Miss.StopUntil) == .5f && Miss.WalkShare(Miss.GroggyUntil) == 1.f, "ordinary pace resumes after catching breath");
		FSurfer& Behind = C.Surfers[5];
		Behind.Along = Miss.Along = Round->Map().Roads[0].Length() * .45f;
		const FVector2f Middle = Round->Map().Roads[0].At(Behind.Along);
		Miss.Pos = FVector(Middle.X, Middle.Y, C.RoadGround(0, Behind.Along));
		Behind.Pos = Miss.Pos + FVector(0., 0., 60.);
		Behind.Look = 0.f;
		Behind.RideSide = 10.f;
		C.FillCells();
		C.RideBreaker(Behind, Dt);
		Expect(Behind.bInBreaker && Behind.Along > Miss.Along, "look for room beyond a recovering rider");
		Miss.StopUntil = C.Clock();
		Miss.GroggyUntil = C.Clock();
		C.RideBreaker(Behind, Dt);
		Expect(!Behind.bInBreaker && Behind.StopUntil > C.Clock(), "dismount in the next gap");
		FSurfer& Blocked = C.Surfers[4];
		Blocked.Pos = FVector(Place.X, Place.Y, C.Grid.HeightAt(Place) + 850.f);
		Blocked.bFree = Blocked.bCommitted = true;
		Blocked.CrestCentre = InFront;
		const FVector High = Blocked.Pos;
		C.RideBreaker(Blocked, Dt);
		Expect(Blocked.Pos == High && ACrowd::IsFoe(Blocked), "a deck height mismatch ends the ride without dropping a floor");
		ACrowd::bBreakingWaves = false;
		C.Surfers[2].Pos = FVector(Place.X, Place.Y, C.Grid.HeightAt(Place));
		C.Surfers[2].CrestCentre = Place;
		C.Surfers[2].CrestSlot = FVector2f::ZeroVector;
		C.RideBreaker(C.Surfers[2], Dt);
		Expect(ACrowd::IsFoe(C.Surfers[2]) && C.Surfers[2].SoftUntil <= C.Clock() && C.Surfers[2].StopUntil <= C.Clock(),
			"switch off releases active riders without a stun");
		ACrowd::bBreakingWaves = true;
		C.Spawn("SurferKitchen", 0, 3.f, 0.f, 1.f, 1.f);
		Expect(C.BreakingWave(0, 1), "armoured groups join late crossings");
		FSurfer& Heavy = C.Surfers.Last();
		Heavy.Pos = Car->GetActorLocation();
		C.RideBreaker(Heavy, Dt);
		Expect(ACrowd::IsFoe(Heavy) && Heavy.SoftUntil > C.Clock(), "armoured rider dismounts in reach of the car");
		C.Hurt(Heavy, 1.f, { INDEX_NONE, "SquirtGun" });
		Expect(Heavy.bDead, "even an armoured rider is exposed when the board breaks");
		C.Spawn("SurferKitchen", 0, 3.f, 0.f, 1.f, 1.f);
		FSurfer& Ordinary = C.Surfers.Last();
		C.Hurt(Ordinary, 1.f, { INDEX_NONE, "SquirtGun" });
		Expect(!Ordinary.bDead, "the same rider walking normally keeps the armour");
		{
			const TGuardValue<int32> Extra(BreakingWaves::ExtraPercent, 50);
			const TGuardValue<int32> EasyExtra(BreakingWaves::EasyExtraPercent, 20);
			Expect(BreakingWaves::Places("Surfer", 24, 10, "Easy") == 2 && BreakingWaves::Places("Surfer", 24, 10, "Hard") == 5,
				"Easy has its own extra rider setting");
			Round->SetDifficulty("Medium");
			const TGuardValue<int32> Limit(ACrowd::MostHere, C.Alive() + 70);
			Expect(C.ExtraRiders(0, "Surfer", 10) == 0, "leave the last places for ordinary groups");
			ACrowd::MostHere += 5;
			Expect(C.ExtraRiders(0, "Surfer", 10) == 5 && C.ExtraRiders(0, "CarHunter", 10) == 0, "only eligible groups bring extra riders");
			Round->Queue.Add({ C.Clock() + 1., "Surfer", 10, 0, 0.f, INDEX_NONE, false, true });
			int32 Possible = 0;
			Expect(Round->SurfersLeft(&Possible) == Round->SurfersLeft() + 5 && Possible == 5, "HUD reserves the available extra places before landing");
			Round->Queue.Reset();
			Expect(Round->XpShare(Ordinary) > 0.f, "ordinary riders keep their reward");
			Ordinary.bExtraRider = true;
			Expect(Round->XpShare(Ordinary) == 0.f, "an extra rider adds no XP, stars or chest chance");
		}
	}

	static void TestRiderCrossing()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 55) || !Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		Round->SkipTo(20);
		Round->StartWave();
		Round->SkipQueue();
		constexpr float Dt = 1.f / 60.f;
		for (bool bDodge : { false, true })
		{
			C.Clear();
			Round->Nonstop.Wait(true);
			Car->PlaceAt(FVector(-10500., -3900., 1500.), FVector::ForwardVector, 13.f);
			const FVector Start = Car->GetActorLocation();
			C.PassTime(Dt); C.Advance(Dt);
			const FVector V = Car->GetState().Velocity.GetSafeNormal2D();
			const FVector Side(-V.Y, V.X, 0.);
			for (int32 i = 0; i < 24; ++i)
			{
				FSurfer& S = C.Spawn("Surfer", 0, 10.f, 0.f, 1.f, 1.f);
				S.Left = 130.f;
				// Eight behind the car, eight too far ahead and eight well off to one side.
				S.Pos = S.Was = Start + (i < 8 ? V * -5500. : i < 16 ? V * 26000. : Side * 11000.);
			}
			C.SendRiders();
			Expect(Round->Nonstop.Warning(C.Clock()) == 0, "unreachable riders triggered a warning");
			for (int32 i = 0; i < 8; ++i)
			{
				FSurfer& S = C.Spawn("Surfer", 0, 10.f, 0.f, 1.f, 1.f);
				S.Left = 130.f;
				S.Pos = S.Was = Start + V * 12000. + Side * ((i - 3.5) * 140.);
			}
			Car->State.SteerAngle = 15.f;
			C.SendRiders();
			Expect(!Round->Nonstop.Warning(C.Clock()), "group launched during a hard turn");
			Car->State.SteerAngle = 0.f;
			C.SendRiders();
			Expect(Round->Nonstop.Warning(C.Clock()) == 8, "reachable pack wasn't announced");
			for (int32 i = 0; i < 32; ++i) Expect(C.Surfers[i].bSurfsToCar == (i >= 24), "wrong direction selected");
			float Closest = 1.e9f, MetAt = -1.f;
			for (int32 j = 1; j <= 510; ++j)
			{
				const float Elapsed = Dt * j;
				Car->SetActorLocation(Start + V * (Elapsed * 1300.) + Side * (bDodge ? FMath::Max(0.f, Elapsed - 1.f) * 700. : 0.));
				for (int32 i = 24; i < 32; ++i)
				{
					FSurfer& S = C.Surfers[i];
					if (!S.bSurfsToCar) continue;
					const FVector Was = S.Pos;
					S.MoodTime += Dt;
					C.SurfToCar(S, Dt);
					Expect(FVector::Dist2D(Was, S.Pos) <= 901. * Dt, "rider borrowed the moving car's speed");
					const float Gap = FVector::Dist2D(S.Pos, Car->GetActorLocation());
					if (Gap < Closest) { Closest = Gap; MetAt = Elapsed; }
				}
			}
			if (bDodge) Expect(Closest > 1500., "riders homed in after a dodge");
			else Expect(Closest <= 500. && MetAt >= 4.f && MetAt <= 8.f, "no meeting in the warning window");
			for (int32 i = 24; i < 32; ++i) Expect(!C.Surfers[i].bSurfsToCar, "continued riding after the pass");
		}
	}

	/** Sending riders to the car and bringing back whoever is stuck each happen once a second, and never in the same picture. */
	static void TestCrowdSecondJobsApart()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 48);
		if (!Round || !Car) return;
		ACrowd& C = *Round->Crowd();
		int32 Riders = 0, Backs = 0, Both = 0;
		const auto Play = [&](float Dt, int32 Pictures)
		{
			for (int32 i = 0; i < Pictures; ++i)
			{
				const double RiderWas = C.RiderWait, BackWas = C.BringBackWait;
				W->Step(Dt);
				if (Round->GetPhase() != ERoundPhase::Fighting) continue;
				const bool bRider = C.RiderWait < RiderWas, bBack = C.BringBackWait < BackWas && C.BringBackWait < 0.4; // put back to a half only means that it was moved
				Riders += bRider; Backs += bBack; Both += bRider && bBack;
			}
		};
		Round->StartWave();
		C.BringBackWait = C.RiderWait; // the worst start: both clocks in step
		Play(1.f / 60.f, 600);
		Expect(Riders >= 9 && Riders <= 10, "riders once a second, got " + std::to_string(Riders));
		Expect(Backs >= 9 && Backs <= 10, "brought back once a second, got " + std::to_string(Backs));
		Expect(Both == 0, "never in the same picture, got " + std::to_string(Both));
		Expect(FMath::IsNearlyEqual(FMath::Abs(C.RiderWait - C.BringBackWait), 0.5, 1e-3), "half a second apart, got " + std::to_string(C.RiderWait - C.BringBackWait));
		// Pictures of different length and a few long ones don't bring them together.
		for (const float Dt : { 0.005f, 0.05f, 0.0333f, 0.2f, 0.011f }) Play(Dt, 60);
		Expect(Both == 0, "nor with uneven pictures, got " + std::to_string(Both));
	}

	/** Verifies FMax's Hear() cache invalidates on talker move, live stat edit, and destroyed tape source at the same clock tick. */
	static void TestMaxActHearCache()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 47) || !Round || !Car) return;

		// Find two Coast tower sites close enough that MaxVolume reaches the WaterCannon.
		const double PepReach = double(FGameData::Get().TowerStats("MaxVolume", 0, 0).FindRef("PepRadius") * FMax::Far);
		int32 SiteCannon = INDEX_NONE, SiteMax = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num() && SiteCannon == INDEX_NONE; ++i)
		{
			if (!TowerFit::Fits(*Round, Round->Map().Sites[i], "WaterCannon")) continue;
			for (int32 j = 0; j < Round->Map().Sites.Num(); ++j)
			{
				if (i == j || !TowerFit::Fits(*Round, Round->Map().Sites[j], "MaxVolume")) continue;
				if (FVector::Dist2D(Round->Map().Sites[i].Where, Round->Map().Sites[j].Where) < PepReach - 50.0)
				{
					SiteCannon = i;
					SiteMax = j;
					break;
				}
			}
		}
		Expect(SiteCannon != INDEX_NONE && SiteMax != INDEX_NONE, "MaxAct: could not find two nearby Coast tower sites");
		if (SiteCannon == INDEX_NONE || SiteMax == INDEX_NONE) return;

		ATowerActor* Cannon = Round->Build(SiteCannon, "WaterCannon");
		ATowerActor* Max = Round->Build(SiteMax, "MaxVolume");
		Expect(Cannon != nullptr && Max != nullptr, "MaxAct: failed to build WaterCannon and MaxVolume");
		if (!Cannon || !Max) return;
		Round->LinkTowers();

		const FDamageFrom FromCannon{ Cannon->Index, NAME_None };
		const FVector OrigMaxLoc = Max->GetActorLocation();

		// 1) Warm Hear() cache while MaxVolume is in range.
		const float BoostInRange = FMax::Boost(*Round, FromCannon);
		Expect(BoostInRange > 1.01f, "MaxAct: expected boost > 1 while MaxVolume is in range");

		// 2) Move MaxVolume far out of range at the exact same clock tick without calling LinkTowers().
		Max->SetActorLocation(OrigMaxLoc + FVector(50000.0, 0.0, 0.0));
		const float BoostMovedOut = FMax::Boost(*Round, FromCannon);
		Expect(FMath::IsNearlyEqual(BoostMovedOut, 1.f, 0.0001f),
			"MaxAct: Hear() returned stale boost after talker moved out of range at same clock");

		// 3) Move MaxVolume back in range and mutate PepDamage at the exact same clock tick.
		Max->SetActorLocation(OrigMaxLoc);
		const float BoostBack = FMax::Boost(*Round, FromCannon);
		Expect(FMath::IsNearlyEqual(BoostBack, BoostInRange, 0.0001f), "MaxAct: boost did not return after moving talker back");
		const float OldPep = Max->Stat("PepDamage");
		Max->Stats.Add("PepDamage", OldPep * 2.f);
		const float BoostEdited = FMax::Boost(*Round, FromCannon);
		Expect(BoostEdited > BoostBack + 0.01f, "MaxAct: Hear() returned stale boost after live PepDamage change");
		Max->Stats.Add("PepDamage", OldPep);

		// 4) Give Cannon a tape from Max, move Max away so boost comes only from the tape, warm Hear(),
		// then destroy Max before LinkTowers() runs; HeardFrom weak pointer must not dangle into Paid().
		FMax::Motivate(*Round, *Max, 20.f);
		Max->SetActorLocation(OrigMaxLoc + FVector(50000.0, 0.0, 0.0));
		const float BoostFromTape = FMax::Boost(*Round, FromCannon);
		Expect(BoostFromTape > 1.01f, "MaxAct: expected tape boost > 1");
		const float MaxEarnedBefore = Max->Earned;
		Max->Destroy();
		const float BoostAfterDestroy = FMax::Boost(*Round, FromCannon);
		Expect(FMath::IsNearlyEqual(BoostAfterDestroy, BoostFromTape, 0.0001f), "MaxAct: tape boost should survive after Max is destroyed");
		FMax::Paid(*Round, FromCannon, 100.f, 100.f);
		Expect(FMath::IsNearlyEqual(Max->Earned, MaxEarnedBefore, 0.0001f),
			"MaxAct: Paid() fed XP through a stale cached pointer to a destroyed MaxVolume");
	}

	// ================================================================ forked runner (same pattern as Saves.cpp)

	// ================================================================ The water tank's smooth walls (TankGuards.cpp)

	/** One map's part of the test below. The map is loaded. */
	static void TankWallsOn(const char* Name)
	{
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-tank";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, FString::Printf(TEXT("Tank: %hs: no round or no car"), Name));
		if (!Car) return;
		Round->bEndlessHealth = true; // nobody plays this round, and it must not end while the car is tried

		// 1. Where the tank really is, from its own triangles, and what the game is told about it.
		const FTriMesh& M = FStage::MapMesh(); const auto& Pieces = FStage::MapInfo().GetArrayField(TEXT("pieces")); FBox Tank(ForceInit);
		for (size_t i = 0; i < M.Tris.size(); ++i) if (Pieces[M.Piece[i]]->AsObject()->GetStringField(TEXT("role")) == TEXT("tank")) for (const FVector3f& V : { M.Tris[i].A, M.Tris[i].B, M.Tris[i].C }) Tank += FVector(V);
		if (!Tank.IsValid) return; // a map without one
		const FVector Foot(Tank.GetCenter().X, Tank.GetCenter().Y, Tank.Min.Z);
		for (TActorIterator<AStaticMeshActor> It(W); It; ++It)
		{
			const UStaticMeshComponent* C = It->GetStaticMeshComponent();
			if (!C || !C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("Water_tank")) continue;
			const FBox Told = C->Bounds.GetBox();
			ExpectText(Told.Min.Equals(Tank.Min, 1.) && Told.Max.Equals(Tank.Max, 1.), FString::Printf(TEXT("Tank: %hs: the tank's Bounds say %s to %s, and its triangles reach from %s to %s"), Name, *Told.Min.ToString(), *Told.Max.ToString(), *Tank.Min.ToString(), *Tank.Max.ToString()));
		}
		int32 Guards = 0;
		for (TActorIterator<ATankGuards> It(W); It; ++It) { ++Guards; ExpectText(It->GetActorLocation().Equals(Foot, 1.), FString::Printf(TEXT("Tank: %hs: the smooth walls stand at %s, and the tank's foot is at %s"), Name, *It->GetActorLocation().ToString(), *Foot.ToString())); }
		ExpectText(Guards == 1, FString::Printf(TEXT("Tank: %hs: %d sets of smooth walls instead of one"), Name, Guards));

		// 2. Into the gate's edges, the door posts, the side rooms and the walls outside, from every quarter. Metres from the tank's middle, for the quarter where x and y count up.
		struct FRun { const TCHAR* What; FVector2D From, To; float Speed; bool bBoost; };
		static const FRun Runs[] = {
			{ TEXT("straight at the column beside the entrance"), { 4.4, 24. }, { 4.4, 13. }, 12.f, false },
			{ TEXT("across the entrance into its edge, with boost"), { -4., 24. }, { 3.6, 12.5 }, 20.f, true },
			{ TEXT("from inside into the entrance's edge"), { 0., 1. }, { 3.7, 11. }, 12.f, false },
			{ TEXT("from inside into the side room's door post"), { -2.5, -1. }, { 4.3, 5.6 }, 12.f, false },
			{ TEXT("into the side room, with boost"), { -3., 2. }, { 6., 3.4 }, 20.f, true },
			{ TEXT("from inside along the wall of the entrance, with boost"), { -3.5, 1. }, { 3.9, 8.5 }, 20.f, true },
			{ TEXT("from inside at the column beside the entrance"), { 2., 4. }, { 4.4, 13. }, 12.f, false },
			{ TEXT("from outside between two columns"), { 15., 21. }, { 8., 11.5 }, 12.f, false },
			{ TEXT("straight at the wall outside, with boost"), { 26., 2. }, { 13.5, 2. }, 20.f, true },
			{ TEXT("along the wall outside"), { 17., 16. }, { 12., 7. }, 12.f, false },
		};
		// The keys a player tries, three seconds each: gas, back, gas with the wheel turned, back with it turned the other way.
		static const FBuggyInput Tries[] = { { 1.f, 0.f }, { -1.f, 0.f }, { 1.f, 1.f }, { -1.f, -1.f } };
		constexpr float Dt = 1.f / 120.f;
		const auto Drive = [&](const FBuggyInput& In, float Seconds, bool& bInRoom)
		{
			for (int32 i = 0; i < int32(Seconds / Dt) && !FStage::bQuit; ++i)
			{
				Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
				// The side rooms are closed for cars: 2.5 m deep behind the wall at 4.05 m, 6 m to each side.
				const FVector Rel = (Car->GetActorLocation() - Foot) / 100.;
				if (FMath::Abs(Rel.X) > 4.7 && FMath::Abs(Rel.X) < 6.5 && FMath::Abs(Rel.Y) < 5. && Rel.Z < 4.) bInRoom = true;
			}
		};
		int32 Caught = 0, InRoom = 0; FString First, FirstRoom;
		for (const double X : { 1., -1. }) for (const double Y : { 1., -1. }) for (const FRun& R : Runs)
		{
			const FVector From = Foot + FVector(R.From.X * X, R.From.Y * Y, 1.5) * 100., To = Foot + FVector(R.To.X * X, R.To.Y * Y, 1.5) * 100.;
			Round->Crowd()->Clear(); // surfers would push the car about
			Car->PlaceAt(From, (To - From).GetSafeNormal2D(), R.Speed); Car->AddBoost(1.f);
			bool bInRoom = false; FBuggyInput Gas; Gas.Throttle = 1.f; Gas.bBoost = R.bBoost;
			Drive(Gas, 3.f, bInRoom);
			const FVector Stood = Car->GetActorLocation(); bool bFree = false;
			for (const FBuggyInput& Try : Tries) { Drive(Try, 3.f, bInRoom); if (FVector::Dist2D(Car->GetActorLocation(), Stood) >= 200.) { bFree = true; break; } }
			const FString Where = FString::Printf(TEXT("%s, quarter %+.0f %+.0f: at %.1f, %.1f m from the tank's middle, %.1f m above its foot, touching %s"), R.What, X, Y, (Stood.X - Foot.X) / 100., (Stood.Y - Foot.Y) / 100., (Stood.Z - Foot.Z) / 100., *Car->Touched);
			if (!bFree && !Caught++) First = Where;
			if (bInRoom && !InRoom++) FirstRoom = Where;
		}
		ExpectText(Caught == 0, FString::Printf(TEXT("Tank: %hs: in %d of 40 runs the car wasn't 2 m away after gas, back and steering. The first: %s"), Name, Caught, *First));
		ExpectText(InRoom == 0, FString::Printf(TEXT("Tank: %hs: in %d of 40 runs the car got into a side room, through the smooth wall. The first: %s"), Name, InRoom, *FirstRoom));
	}

	/**
	 * At the water tank no car stays caught, on any of the eight maps that are there. The game's smooth walls (TankGuards.cpp) do that, so they have to stand at the tank and the car has to
	 * feel them: on 25 December the harness had them at height zero in the map's middle, and its car drove through shapes that are PhysicsOnly.
	 * Each map plays in a process of its own, because a process opens one world.
	 */
	static void TestTankWallsHoldCars()
	{
		int32 Maps = 0;
		for (const char* Name : { "Coast", "Redwater", "Dam", "Airport", "Corn", "Moon", "Ship", "Ski" })
		{
			if (!FStage::LoadMap(MapsFolder, Name)) continue;
			++Maps; std::fflush(stdout); std::fflush(stderr);
			const pid_t Pid = fork();
			if (Pid == 0)
			{
				Failures.clear(); TankWallsOn(Name);
				for (const std::string& F : Failures) std::fprintf(stderr, "  FAIL [tank_walls_hold_cars]: %s\n", F.c_str());
				std::error_code Ec; std::filesystem::remove_all("/tmp/wb-mech-" + std::to_string(getpid()) + "-tank", Ec);
				std::fflush(stderr); _exit(Failures.empty() ? 0 : 1);
			}
			int Status = 0; waitpid(Pid, &Status, 0);
			if (WIFSIGNALED(Status)) Failures.push_back(std::string("Tank: ") + Name + ": crashed with signal " + std::to_string(WTERMSIG(Status)));
			else if (!WIFEXITED(Status) || WEXITSTATUS(Status) != 0) Failures.push_back(std::string("Tank: ") + Name + ": see the lines above");
		}
		Expect(Maps > 0, "Tank: no map found");
	}

	// ================================================================ Stuck at the same place again (PutBack.h, ABuggyPawn::Recover)

	/**
	 * A car that is put back for being stuck lands on the good spot from a moment ago. That spot is a few metres from the trouble and often leads straight back into it:
	 * on 24 December a robot's car on the Dam stood still 48 times in one gap during a single wave. So the second time at the same place the car lands farther away,
	 * by 25 m for each time before and by 75 m at most, on an older good spot or on the closest marked one that is far enough. The test sets 15 m, which fits its short drive. Water and the R key don't count as stuck, and another place starts anew.
	 */
	static void TestStuckAgainLandsFartherAway()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Expect(false, "Stuck again: no Coast map"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-stuck";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		const TActorIterator<ADriveMap> MapIt(W); const ADriveMap* Map = MapIt ? *MapIt : nullptr;
		Expect(Car && Map, "Stuck again: no round, no car or no map");
		if (!Car || !Map) return;
		Round->bEndlessHealth = true; // nobody plays this round, and it must not end while the car is tried
		const float FurtherWas = PutBack::Further, SameWas = PutBack::SamePlace;
		PutBack::Further = 15.f; PutBack::SamePlace = 6.f;

		constexpr float Dt = 1.f / 120.f;
		const FVector Begin = Map->Start.GetLocation(), Ahead = Map->Start.GetRotation().GetForwardVector().GetSafeNormal2D();
		int32 OwnTroubles = 0;
		// Drives the same stretch from the start at 7 m/s, which leaves a good spot every 3 m, and is then put back from its end for this reason. Returns how far from there it landed, in metres.
		const auto Visit = [&](const TCHAR* Why, float Seconds, FVector& Here, FVector& Landed)
		{
			Round->Crowd()->Clear(); // surfers would push the car about
			for (int32 i = 0; i < int32(3.5f / Dt) && !FStage::bQuit; ++i) { Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); } // put back twice within 5 seconds is a rule of its own
			Car->PlaceAt(Begin, Ahead, 6.f);
			const int32 Before = Car->Recoveries;
			for (int32 i = 0; i < int32(Seconds / Dt) && !FStage::bQuit; ++i) { FBuggyInput Gas; Gas.Throttle = Car->GetState().Velocity.Size() < 700.f ? 0.6f : 0.f; Car->bAutoDrive = true; Car->AutoInput = Gas; W->Step(Dt); }
			OwnTroubles += Car->Recoveries - Before; // the stretch has to be free, or the game's own put-backs would count as visits
			Here = Car->GetActorLocation();
			Car->Recover(Why);
			Landed = Car->GetActorLocation();
			return float(FVector::Dist(Here, Landed) / 100.);
		};
		// The closest marked spot that is this far from a place, or the farthest when none is.
		const auto Marked = [&](const FVector& Here, double Away)
		{
			const FTransform* Best = nullptr; const FTransform* Farthest = nullptr; double Near = TNumericLimits<double>::Max(), Far = -1.;
			for (const FTransform& T : Map->Recovery)
			{
				const double D = FVector::Dist(T.GetLocation(), Here);
				if (D > Far) { Far = D; Farthest = &T; }
				if (D < Near && D >= Away) { Near = D; Best = &T; }
			}
			return Best ? Best->GetLocation() : Farthest ? Farthest->GetLocation() : Map->Start.GetLocation();
		};

		FVector Here, Landed, First;
		const float D1 = Visit(TEXT("stuck"), 4.f, First, Landed);
		ExpectText(D1 > 2.f && D1 < 15.f, FString::Printf(TEXT("Stuck again: the first time the car should land on the good spot from a moment ago, and it landed %.1f m away"), D1));
		const float D2 = Visit(TEXT("stuck"), 4.f, Here, Landed);
		ExpectText(FVector::Dist(Here, First) < 500., FString::Printf(TEXT("Stuck again: the same drive ended %.1f m from where it ended before"), FVector::Dist(Here, First) / 100.));
		ExpectText(D2 >= 14.f, FString::Printf(TEXT("Stuck again: the second time at the same place the car has to land 15 m away, and it landed %.1f m away (the first time %.1f m)"), D2, D1));
		const float D3 = Visit(TEXT("stuck"), 4.f, Here, Landed);
		ExpectText(D3 >= 29.f, FString::Printf(TEXT("Stuck again: the third time at the same place the car has to land 30 m away, and it landed %.1f m away"), D3));
		const float D4 = Visit(TEXT("on its roof"), 4.f, Here, Landed);
		ExpectText(D4 >= 44.f, FString::Printf(TEXT("Stuck again: the fourth time at the same place the car has to land 45 m away, and it landed %.1f m away"), D4));
		// The drive is 28 m long and leaves no good spot 45 m back, so this is the closest marked spot that is far enough, and not a closer one.
		const FVector Spot = Marked(Here, 4500.);
		ExpectText(FVector::Dist2D(Landed, Spot) < 300., FString::Printf(TEXT("Stuck again: the fourth time the car should land on the marked spot at %s, and it landed at %s"), *Spot.ToString(), *Landed.ToString()));
		const float D5 = Visit(TEXT("stuck"), 4.f, Here, Landed);
		ExpectText(D5 >= 44.f && D5 < D4 + 1.f, FString::Printf(TEXT("Stuck again: three times the distance is the most. The fifth time the car landed %.1f m away, and the fourth time %.1f m"), D5, D4));

		// Water and the R key are no trap: the car lands on the good spot from a moment ago, however often.
		for (const TCHAR* Why : { TEXT("deep water"), TEXT("asked"), TEXT("deep water") })
		{
			const float D = Visit(Why, 4.f, Here, Landed);
			ExpectText(D > 2.f && D < 15.f, FString::Printf(TEXT("Stuck again: put back for '%s' the car should land on the good spot from a moment ago, and it landed %.1f m away"), Why, D));
		}
		// Another place, here 2 seconds up the same stretch, starts anew.
		const float Other = Visit(TEXT("stuck"), 2.f, Here, Landed);
		ExpectText(FVector::Dist(Here, First) > PutBack::SamePlace * 100., FString::Printf(TEXT("Stuck again: the short drive ended only %.1f m from the long one's end, so it's no other place"), FVector::Dist(Here, First) / 100.));
		ExpectText(Other > 2.f && Other < 15.f, FString::Printf(TEXT("Stuck again: the first time at another place the car should land on the good spot from a moment ago, and it landed %.1f m away"), Other));
		// With the F1 line at zero it is as it was before 26 December.
		PutBack::Further = 0.f;
		const float Off = Visit(TEXT("stuck"), 4.f, Here, Landed);
		ExpectText(Off > 2.f && Off < 15.f, FString::Printf(TEXT("Stuck again: with 0 m on the F1 line the car should land on the good spot from a moment ago, and it landed %.1f m away"), Off));
		ExpectText(OwnTroubles == 0, FString::Printf(TEXT("Stuck again: the game itself put the car back %d times on the stretch from the start, so the visits don't count what they should"), OwnTroubles));
		PutBack::Further = FurtherWas; PutBack::SamePlace = SameWas;
	}

	// ================================================================ What comes out of the car stays on the drawn car (ABuggyPawn::Drawn)

	// No car art in the harness. Give the real fork and wheels empty meshes so MoveParts poses them,
	// and supply the mounts from the bike and swan places lists (the import normally does that).
	static void TestMovingWeaponParts()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 1230) || !Round || !Car || !Round->Arms()) return;
		AArsenal* A = Round->Arms();
		Car->DriveThis("Motorcycle");
		const FCarPart* Stem = Car->Model().Parts.FindByPredicate([](const FCarPart& P) { return P.Kind == ECarPart::Fork; });
		Expect(Stem != nullptr, "Motorcycle has no fork");
		if (!Stem) return;
		UStaticMeshComponent* Fork = NewObject<UStaticMeshComponent>(Car);
		Fork->SetupAttachment(Car->GetRootComponent()); Fork->RegisterComponent();
		Car->Parts.Add({ Fork, *Stem });
		for (int32 i : { 0, 2 }) Car->Wheels[i]->SetStaticMesh(NewObject<UStaticMesh>(Car));

		const auto Mount = [&](FName Weapon, FName Part, TArray<FVector> Places)
		{
			AArsenal::FPartLook Look;
			Look.Weapon = Weapon; Look.Part = Part;
			for (const FVector& P : Places) Look.Places.AddDefaulted_GetRef().At = P;
			A->LookIndex.Add(Weapon, A->Looks.Add(Look));
			A->Guns.FindOrAdd(Weapon);
		};
		Mount("LaserHeadlights", "Ant_L", { FVector(17, 122, 126) });
		for (float Big : { 1.f, 1.8f }) for (float Steer : { -40.f, 40.f })
		{
			Car->Size = Big; Car->SetSize(Big); Car->SetStunt(35.f, 27.f); Car->SetSurfing(true);
			Car->State.SteerAngle = Steer;
			for (int32 i = 0; i < 4; ++i)
			{
				Car->State.Wheels[i].Lift = (Steer > 0.f) == (i < 2) ? 28.f : 0.f;
				Car->State.Wheels[i].SpinSpeed = 17.f;
			}
			for (int32 i = 0; i < 30; ++i) Car->MoveParts(1.f / 60.f);
			for (int32 i = 0; i < 4; ++i)
			{
				const double Side = i % 2 ? -1. : 1.;
				const FTransform Rim = Car->Wheels[i < 2 ? 0 : 2]->GetComponentTransform();
				const FTransform Saw = Car->SawHub(i, i < 2 ? 33.5f : 42.f, 0.f, .7f);
				const FVector Tip = Rim.TransformPosition(FVector(Side * (i < 2 ? 33.5 : 42.), 0, 0));
				Expect(FVector::Dist(Tip, Saw.GetLocation()) < .01, "Saw missed its moving hub");
				Expect((Saw.GetUnitAxis(EAxis::X) | Rim.GetUnitAxis(EAxis::X)) * Side > .9999, "Saw no longer points out along the axle");
				const FQuat Unspin(FVector::ForwardVector, Car->WheelTurn[i < 2 ? 0 : 2]);
				const FVector Top = Rim.GetRotation().RotateVector(Unspin.RotateVector(FVector::UpVector));
				Expect((Saw.GetUnitAxis(EAxis::Z) | Top) > .9999, "Saw housing spun with the tire");
				if (i >= 2) continue;
				const FVector Glass = Fork->GetComponentTransform().TransformPosition(FVector(Side * 17., 122. - 66.029, 126. - 106.381));
				Expect(FVector::Dist(Glass, A->PartPlace("LaserHeadlights", i != 0).GetLocation()) < .01, "Laser slipped off a steering lamp");
			}
		}
		for (bool Bike : { true, false })
		{
			if (!Bike) Car->DriveThis("SwanBoat");
			const FVector Front = Bike ? FVector(42, 45, 45) : FVector(98, 135, 83);
			const FVector Rear = Bike ? FVector(30, -100, 122) : FVector(96, -155, 80);
			A->Looks.Reset(); A->LookIndex.Reset();
			A->Load.Clear(); A->Load.Give("PersonalWave", 1);
			Car->Size = 1.8f; Car->SetSize(1.8f); Car->MoveParts(1.f / 60.f);
			Mount("PersonalWave", "WaveTaps", { Front, Rear });
			AArsenal::TryTaps = 2; A->PlaceParts();
			const FTransform Body = Car->GetBody()->GetComponentTransform();
			for (bool Right : { false, true })
			{
				const FVector At = Body.InverseTransformPosition(A->PartPlace("PersonalWave", Right).GetLocation());
				Expect(FVector::Dist(At, Rear * FVector(Right ? -1 : 1, 1, 1)) < .01, "Wave taps ignored the chosen rear pair");
			}
			AArsenal::TryTaps = 0; A->PlaceParts();
			Expect(FVector::Dist(Body.TransformPosition(Front), A->PartPlace("PersonalWave").GetLocation()) < .01, "Reset did not restore the front pair");
			// With the F1 override off, occupying the first place has to move both taps.
			A->Load.Give("LaserHeadlights", 1);
			Mount("LaserHeadlights", "Ant_L", { FVector(17, 122, 126) });
			A->Looks.Last().Places[0].Blocked.Add(TEXT("WaveTaps 1"));
			A->PlaceParts();
			Expect(FVector::Dist(Body.TransformPosition(Rear), A->PartPlace("PersonalWave").GetLocation()) < .01, "Blocked taps stayed at the front");
		}
	}

	/**
	 * Every vehicle with boost: straight on, steering hard to both sides, in a wheelie, in a jump with a flip, as a giant and on a crowd.
	 * A marker hangs on the body, engine or tail where the pipe is at rest, and the jet of flame has to start there in every picture and go the same way.
	 * On 28 December the jets went by the actor's transform, and the motorcycle leaned away from its own flames.
	 */
	static void TestFireStaysOnTheDrawnCar()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1229);
		if (!Round || !Car) return;
		Round->bEndlessHealth = true;
		const FVector Start = Car->GetActorLocation(), Ahead = Car->GetActorForwardVector();
		constexpr float Dt = 1.f / 60.f;
		int32 Cars = 0; float MostLean = 0.f;
		const TArray<FName> Rides = FCarModel::Ready();
		// AddData includes the secret shopping cart. Report the name if a missing body ever hides a vehicle again.
		for (const FDataRow& Row : FGameData::Get().Table("cars").Rows)
			Expect(Rides.Contains(FName(*Row.Cells[0])), "Fire: missing vehicle " + std::string(TCHAR_TO_UTF8(*Row.Cells[0])));
		for (const FName Which : Rides)
		{
			++Cars;
			Car->DriveThis(Which); Car->SetSize(1.f); Car->SetStunt(0.f, 0.f); Car->SetSurfing(false);
			const auto Step = [&](float Steer, float Gas, bool bBoost) { Round->Crowd()->Clear(); FBuggyInput In; In.Throttle = Gas; In.Steer = Steer; In.bBoost = bBoost; Car->bAutoDrive = true; Car->AutoInput = In; if (bBoost) Car->AddBoost(1.f); W->Step(Dt); };
			Car->PlaceAt(Start, Ahead, 0.f);
			for (int32 i = 0; i < 90; ++i) Step(0.f, 0.f, false);
			const FCarModel& M = Car->Model();
			Expect(M.Name == Which, "Fire: a vehicle fell back to the buggy");
			const bool Drag = Which == "Dragster", Swan = Which == "SwanBoat";
			const int32 Count = Drag ? 8 : M.bOnePipe ? 1 : 2;
			Expect(M.JetCount() == Count, "Fire: wrong number of outlets");
			USceneComponent* Parent = Car->GetBody();
			FVector Pivot = FVector::ZeroVector;
			if (Drag || Swan)
			{
				const auto* Part = Car->NewLooks ? Car->NewLooks->Find(Drag ? "Engine" : "Tail") : nullptr;
				Expect(Part && Part->Is.IsValid(), "Fire: missing engine or tail");
				if (!Part || !Part->Is.IsValid()) return;
				Parent = Part->Is.Get();
				Pivot = Part->At * FVector(100, -100, 100);
			}
			USceneComponent* At[8]; USceneComponent* Way[8];
			for (int32 k = 0; k < Count; ++k)
			{
				const double Side = k % 2 ? -1. : 1.;
				// Check against the modelling coordinates, independently of PipeAt and Drawn.
				FVector Place(-M.Exhaust.Y * Side, M.Exhaust.X, M.Exhaust.Z + M.HullHeight);
				if (Drag) Place = FVector(-64 * Side, -38.5 - 27 * (k / 2), 180 + 12 * (k / 2));
				if (Swan) Place = FVector(0, -194.86, 166.605);
				if (Which == "BumperCar") Place = FVector(-44.3 * Side, -127.5, 92.8);
				if (Which == "RunawayPiano") Place = FVector(2, -144, 130); // dial at +.02 m in runaway_piano.py
				if (Which == "LostLuggage") Place = FVector(-46 * Side, -160, 124);
				if (Which == "FlyingSaucer") Place = FVector(-79 * Side, -114, 92);
				const FVector Dir(-M.FlameWay.Y * Side, M.FlameWay.X, M.FlameWay.Z);
				for (USceneComponent** Mark : { &At[k], &Way[k] })
				{
					*Mark = NewObject<USceneComponent>(Car); (*Mark)->SetupAttachment(Parent); (*Mark)->RegisterComponent();
					(*Mark)->SetRelativeLocation(Place - Pivot + (Mark == &At[k] ? FVector::ZeroVector : Dir.GetSafeNormal() * 100.));
				}
			}
			struct FScene { const char* Name; float Steer, Seconds, Big, Nose, Up; bool bCrowd; };
			for (const FScene& Scene : { FScene{ "straight on", 0.f, 1.f, 1.f, 0.f, 0.f, false }, FScene{ "hard left", -1.f, 1.5f, 1.f, 0.f, 0.f, false }, FScene{ "hard right", 1.f, 1.5f, 1.f, 0.f, 0.f, false },
				FScene{ "wheelie", 0.4f, 1.5f, 1.f, 45.f, 0.f, false }, FScene{ "jump", 0.5f, 1.6f, 1.f, 0.f, 11.f, false }, FScene{ "giant, hard left", -1.f, 1.5f, 1.8f, 0.f, 0.f, false }, FScene{ "on a crowd", 0.5f, 1.2f, 1.f, 0.f, 0.f, true } })
			{
				Car->PlaceAt(Start, Ahead, 12.f); Car->SetSize(Scene.Big); Car->SetStunt(Scene.Nose, 0.f); Car->SetSurfing(Scene.bCrowd);
				if (Scene.Up > 0.f) Car->Toss(Ahead * 1400. + FVector(0, 0, Scene.Up * 100.));
				double Off = 0., Askew = 0., Low = 0., Along = 0., Late = 0., Deep = 0., Slanted = 0.; int32 Seen = 0;
				for (int32 i = 0; i < int32(Scene.Seconds / Dt); ++i)
				{
					Step(Scene.Steer, 1.f, true);
					MostLean = FMath::Max(MostLean, float(FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Car->Drawn().GetUnitAxis(EAxis::Z) | Car->GetActorUpVector(), -1., 1.)))));
					// The Fire Trail burns at the wheels you see, and those stand on the ground while the car does.
					if (Car->GetState().GroundedWheels == 4 && !Scene.bCrowd) for (int32 Rear = 2; Rear < 4; ++Rear)
					{
						const FVector Foot = Car->WheelFoot(Rear);
						Low = FMath::Max(Low, FMath::Abs((Foot - Car->WheelGround(Rear)) | Car->GetActorUpVector()));
						// Forward and back it has to stay under the wheel's own place on the car, where the physics has its wheel too. The contact itself is no measure for that:
						// it is half a picture old, which is 22 cm at full speed and more on a giant, and on a slope a big wheel touches the ground in front of its axle.
						const FTransform Hull(Car->GetActorQuat(), Car->GetActorLocation());
						Along = FMath::Max(Along, FMath::Abs(Hull.InverseTransformPosition(Foot).X - M.Wheels[Rear].X * Car->GetSize()));
						// Dust starts under the wheel in this picture, not where it was half a picture ago.
						Late = FMath::Max(Late, FMath::Abs((Foot - Car->WheelGround(Rear)) | Car->GetActorForwardVector()));
					}
					for (int32 k = 0; k < Count; ++k)
					{
						const ABuggyPawn::FJetSeen& Jet = Car->LastJet(k);
						if (Jet.bBurns != Car->GetState().bBoosting) { Expect(false, "Fire: a jet did not follow boost"); return; }
						if (!Jet.bBurns) continue;
						++Seen;
						const FVector From = At[k]->GetComponentLocation();
						Off = FMath::Max(Off, FVector::Dist(From, Jet.At));
						// A jet ends at the ground. Only its thin tip may reach in, and a stub always comes out of the pipe.
						const FVector Tip = Jet.At + Jet.Way * Jet.Long;
						if (Car->GetState().GroundedWheels == 4 && !Scene.bCrowd && Jet.At.Z > Round->Crowd()->GroundHere(FVector2f(Jet.At.X, Jet.At.Y)) + 20.f && Jet.Long > 130.f) Deep = FMath::Max(Deep, Round->Crowd()->GroundHere(FVector2f(Tip.X, Tip.Y)) - Tip.Z);
						Askew = FMath::Max(Askew, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((Way[k]->GetComponentLocation() - From).GetSafeNormal() | Jet.Way, -1., 1.))));
					}
				}
				// Leaning to the right, the bike's springboard stays level and out of the ground.
				if (M.bBike && Scene.Steer > 0.9f && Round->Items()) Slanted = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(FMath::Abs(Round->Items()->BoardAt().GetUnitAxis(EAxis::X) | Car->GetActorUpVector()), 0., 1.)));
				const std::string Tag = "Fire: " + std::string(TCHAR_TO_UTF8(*Which.ToString())) + ", " + Scene.Name + ": ";
				Expect(Late < 10., Tag + "dust starts " + std::to_string(Late) + " cm away from the wheel");
				Expect(Deep < 70., Tag + "a jet reaches " + std::to_string(Deep) + " cm into the ground");
				Expect(Slanted < 5., Tag + "the springboard is " + std::to_string(Slanted) + " degrees off level");
				Expect(Seen > 20 * Count, Tag + "no jets to look at");
				Expect(Off < .1, Tag + "the jet starts " + std::to_string(Off) + " cm away from the pipe");
				Expect(Low < 40., Tag + "a rear wheel you see is " + std::to_string(Low) + " cm away from the ground");
				Expect(Along < 5., Tag + "a rear wheel you see touches the ground " + std::to_string(Along) + " cm in front of or behind where it should");
				Expect(Askew < 2., Tag + "the jet points " + std::to_string(Askew) + " degrees away from the pipe");
			}
			for (int32 k = 0; k < Count; ++k) { At[k]->DestroyComponent(); Way[k]->DestroyComponent(); }
		}
		Expect(Cars >= 16, "Fire: only " + std::to_string(Cars) + " vehicles were there to drive");
		Expect(MostLean > 20.f, "Fire: nothing ever leaned, so this proved nothing: " + std::to_string(MostLean) + " degrees at most");
	}

	static void TestRecoveryDoesNotBuyDistanceOrSpeed()
	{
		// Opening the stage points the game at the repository's race rules.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1231);
		if (!W || !Car) return;
		ARaceTrack* Road = W->SpawnActor<ARaceTrack>();
		Road->First = -80.f;
		Road->Lips.Add(100.f); Road->Gaps.Add(9.f);
		FRaceCut& Cut = Road->Cuts.AddDefaulted_GetRef();
		Cut.Start = 200.f; Cut.End = 350.f; Cut.Length = 100.f;
		for (bool bPlayer : { false, true })
		for (float Top : { 11.f, 17.f, 25.f, 32.f })
		{
			const auto Driver = [bPlayer](float S, float Speed)
			{
				FRacer X;
				X.bPlayer = bPlayer; X.Spot.S = S; X.Vel = FVector::ForwardVector * (Speed * 100.f);
				X.Health = 5.f;
				return X;
			};
			for (float Speed : { -5.f, 0.f, 5.f, Top, Top * 1.5f })
			{
				FRacer X = Driver(50.f, Speed);
				X.PlanRecovery(*Road, Top, ERaceRecovery::Asked);
				Expect(X.BackS == 46.f && X.Fall > .5f && X.Health == 5.f && X.Mercy == 0.f, "reset bought progress, health or protection");
				Expect(X.BackSpeed >= 0.f && X.BackSpeed <= 15.f && X.BackSpeed <= FMath::Max(Speed, 0.f) * .81f, "a reset gave the car speed");
			}
			FRacer Jump = Driver(101.f, 6.f);
			Jump.PlanRecovery(*Road, Top, ERaceRecovery::Jump);
			Expect(Jump.BackS > 109.f && Jump.Fall - (Jump.BackS - 101.f) / (.7f * Top) >= .54f, "missing a jump skipped unpaid metres");
			FRacer Drop = Driver(107.f, 0.f);
			Drop.Spot.Dir = FVector(.8, 0, -.6); Drop.Vel.Z = -2500;
			Drop.PlanRecovery(*Road, Top, ERaceRecovery::Jump);
			Expect(Drop.BackSpeed == 0.f, "a drop turned falling speed into a push along the road");
			FRacer Out = Driver(101.f, 6.f);
			Out.PlanRecovery(*Road, Top, ERaceRecovery::Wipeout);
			const float Wipeout = FRaceData::Get().Rule("WipeoutSeconds");
			Expect(Out.Down >= Wipeout && Out.Down <= 3.f && Out.BackSpeed < 6.f &&
				(Out.BackS == 80.f || (Out.BackS == Jump.BackS && Out.Down > Jump.Fall)), "a knockout skipped a jump or left the victim waiting");
			Road->Gaps[0] = 24.6f; // Down the Drain
			FRacer LongJump = Driver(101.f, Top), LongHit = LongJump;
			LongJump.PlanRecovery(*Road, Top, ERaceRecovery::Jump);
			LongHit.PlanRecovery(*Road, Top, ERaceRecovery::Wipeout);
			Expect(LongJump.BackS > 124.6f && LongJump.Fall <= 3.f && LongJump.BackSpeed < Top * .81f, "a long miss forced a second attempt or a long wait");
			if (Top <= 17.f) Expect(LongHit.BackS == 80.f && LongHit.Down == Wipeout, "a long knockout should cost road instead of time waiting");
			else Expect(LongHit.Down <= 3.f && LongHit.Down > LongJump.Fall, "a faster car got across the gap for free");
			Road->Gaps[0] = 9.f;
			FRacer Key = Driver(101.f, Top);
			Key.PlanRecovery(*Road, Top, ERaceRecovery::Asked);
			Expect(Key.BackS == 80.f, "the reset key skipped a jump");
			FRacer Off = Driver(69.f, Top);
			Off.Away = .7f; Off.BackS = 55.f;
			Off.PlanRecovery(*Road, Top, ERaceRecovery::Fall);
			Expect(Off.BackS < 55.f && Off.Health == 5.f, "coasting outside the track counted as progress");
			FRacer Fork = Driver(218.f, Top);
			Fork.Spot.Cut = 0; Fork.Spot.CutS = 12.f;
			Fork.PlanRecovery(*Road, Top, ERaceRecovery::Asked);
			Expect(Fork.BackCut == 0 && Fork.BackS < 12.f, "a reset jumped past the fork");
			FRacer Pier = Driver(210.f, Top); // nearest road is far behind the shortcut
			Pier.OffCut = 0; Pier.OffCutS = 48.f;
			Pier.PlanRecovery(*Road, Top, ERaceRecovery::Fall);
			Expect(Pier.BackCut == 0 && Pier.BackS == 44.f, "falling off a shortcut lost the car's real position");
		}
	}

	// ================================================================ What makes races feel fast never reaches a round (RaceFeel.h)

	/** Final Boarding Call's door closes by the clock or at the end of the runway. Whoever counts down has to know which one comes first, with today's cars and with faster ones. */
	static void TestLastCallComesBeforeTheDoorCloses()
	{
		const float Long = FRaceFeel::LongerNow;
		for (const bool bFast : { false, true })
		for (const float Gap : { 0.f, 15.f, 150.f, 1000.f })
		for (const float Dt : { 1.f / 20.f, 1.f / 60.f, 1.f / 144.f })
		{
			FRaceFeel::LongerNow = bFast ? 1.76f : 1.f;
			const RacePlane::FNumbers Base = ARacePlane::Used();
			const float Pace = Gap == 0.f ? 22.f : (bFast ? 13.f : 10.f);
			RacePlane::FState Plane;
			Plane.Tail = RacePlane::Call + Base.Head;
			// A slow car can reach the call much faster than it can drive the whole runway.
			Plane.Start(Gap, Gap == 15.f ? Pace * 1.25f : Pace, Pace, Base);
			if (Gap == 15.f) Expect(Plane.Window + Plane.Extra > 365.f / Pace + (bFast ? 7.f : 9.f), "a burst of speed cost a slow car its runway time");
			const RacePlane::FNumbers N = Plane.Chase(Base);
			RacePlane::FNumbers Off = Base;
			Off.Grace = 0.f;
			Expect(Plane.Chase(Off).Roll == Base.Roll && Plane.Chase(Off).Door == Base.Door, "F1 at zero must restore the old chase");
			if (Gap == 0.f) Expect(N.Roll == Base.Roll && N.Door == Base.Door, "a fast leader must get the full chase");
			if (Gap == 150.f)
			{
				Expect(Plane.SpeedFor(RacePlane::Call - Gap, 0.f, Base) > Pace, "the test car would already have caught the old plane");
				Expect(Plane.SpeedFor(RacePlane::Call - Gap, 0.f, N) < Pace, "the rivals still see the early deadline");
			}
			float Clock = 0.f, Warned = -1.f, Wrong = 0.f;
			bool bCaught = false;
			TArray<float> Said;
			while (!Plane.IsShut() && Clock < 90.f)
			{
				Said.Add(Clock + Plane.LeftFor(N)); // when it says the door will close
				if (Warned < 0.f && Plane.LeftFor(N) < 8.f) Warned = Clock;
				Plane.Step(Dt, N); Clock += Dt;
				if (!Plane.IsShut() && RacePlane::Call - Gap + Pace * Clock >= Plane.Tail) bCaught = true;
			}
			for (const float When : Said) Wrong = FMath::Max(Wrong, FMath::Abs(When - Clock));
			std::printf("Plane, %s cars, %.0f m behind, %.0f fps: LAST CALL after %.1f s, the door closes after %.1f s, the countdown is %.2f s off at most\n", bFast ? "faster" : "today's", Gap, 1.f / Dt, Warned, Clock, Wrong);
			Expect(bCaught == (Gap < 1000.f), "a normal approach should catch the plane, a huge gap should still miss");
			Expect(Clock <= Plane.Window + Base.Grace + .2f && Plane.Tail > RacePlane::LastTail - 1.f, "the plane must still roll to the end and leave on time");
			Expect(Plane.IsShut() && Warned > 0.f && Clock - Warned > 7.8f && Clock - Warned < 8.2f, "LAST CALL doesn't come eight seconds before the door closes");
			Expect(Wrong < 0.2f, "The countdown to the door is wrong");
		}
		FRaceFeel::LongerNow = Long;
	}

	static void TestLoadPassesCamera()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1232);
		if (!Round || !Car) return;
		const TGuardValue<bool> Clear(FLensClear::bOn, true);
		// Keep the lens still and drop a load through it onto a road ten metres lower.
		const FVector Eye = Car->CameraSpot();
		auto* D = W->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		ARaceTrack* Track = NewObject<ARaceTrack>();
		D->Track = Track;
		D->Racers.AddDefaulted_GetRef().Car = Car;
		D->PlayerId = 0;
		Track->First = 0.f; Track->Step = 2.f;
		Track->Points = { Eye - FVector(100., 0., 1015.), Eye + FVector(100., 0., -1015.) };
		Track->Half = { 8.f, 8.f }; Track->Bank = { 0.f, 0.f };
		auto* Load = W->SpawnActor<AStaticMeshActor>();
		Load->GetStaticMeshComponent()->SetStaticMesh(NewObject<UStaticMesh>());
		Load->SetActorLocation(Eye);
		Track->Spans.Add(Load); Track->Bridges.Add(1.f);
		FRaceBridge& B = D->Bridges.AddDefaulted_GetRef();
		B.Home = Load->GetActorTransform(); B.Stage = FRaceBridge::EStage::Fall;
		D->DrawBridges(0.f);
		Expect(Load->IsHidden(), "a falling load at the lens is hidden");
		FLensClear::bOn = false;
		D->DrawBridges(0.f);
		Expect(!Load->IsHidden(), "turning off lens clearing brings it back immediately");
		FLensClear::bOn = true;
		D->DrawBridges(0.f);
		B.Time = FRaceData::Get().Rule("BridgeFall") * .5f;
		D->DrawBridges(0.f);
		Expect(!Load->IsHidden() && FMath::Abs(Load->GetActorLocation().Z - Eye.Z + 250.) < 1.,
			"the load passes the lens and appears below it without moving the car");
		B.Stage = FRaceBridge::EStage::Gone; B.Time = .5f;
		D->DrawBridges(0.f);
		Expect(Load->IsHidden(), "spent debris stays gone");
	}

	/** The old best time on the short track stays what it is, the longer one gets its own, and other numbers from F1 set none. */
	static void TestALongerTrackKeepsItsOwnRecord()
	{
		const bool bWas = FRaceFeel::bFast; const float Speed = FRaceFeel::RealSpeed, Long = FRaceFeel::LongerNow; const TWeakObjectPtr<const ARaceTrack> Road = FRaceFeel::Road;
		ARaceTrack* Longer = NewObject<ARaceTrack>(); Longer->BuiltLength = 1.f; // the longer level is loaded
		FRaceFeel::bFast = true; FRaceFeel::LongerNow = FRaceFeel::Longer; FRaceFeel::Road = Longer;
		Expect(FRaceFeel::RecordOf("SaltRush") == FRaceFeel::RecordNow("SaltRush") && FRaceFeel::RecordOf("SaltRush") != FName("SaltRush"), "the menu and the race ask for the same time, and it isn't the old one");
		Expect(FRaceFeel::TrackOf("SaltRushLong") == FName("SaltRush") && FRaceFeel::TrackOf("SaltRush") == FName("SaltRush") && FRaceFeel::TrackOf("Coast") == FName("Coast"), "a longer level belongs to its track, and every other level stays what it is");
		Expect(FRaceFeel::RecordOf("AnotherTrack") == FName("AnotherTrack"), "a track that hasn't got longer keeps its time");
		Expect(FRaceFeel::Counts(), "a time counts with the numbers a race comes with");
		FRaceFeel::RealSpeed = Speed + 0.3f;
		Expect(!FRaceFeel::Counts(), "and not with faster cars from F1");
		FRaceFeel::bFast = false; FRaceFeel::LongerNow = 1.f; FRaceFeel::Road = nullptr;
		Expect(FRaceFeel::RecordOf("SaltRush") == FName("SaltRush") && FRaceFeel::RecordNow("SaltRush") == FName("SaltRush") && FRaceFeel::Counts(), "with the switch off the old time is back");
		FRaceFeel::RealSpeed = Speed;
		FRaceFeel::LongerNow = .8f;
		Expect(!FRaceFeel::Counts(), "shortening the course cannot overwrite the original time");
		FRaceFeel::LongerNow = 1.1f;
		Expect(!FRaceFeel::Counts(), "a custom length from a report cannot beat the standard stretched time on retry");
		FRaceFeel::LongerNow = FRaceFeel::UsualLonger;
		Expect(FRaceFeel::Counts(), "the usual stretched track still counts even with the next race set to short");
		FRaceFeel::bFast = bWas; FRaceFeel::RealSpeed = Speed; FRaceFeel::LongerNow = Long; FRaceFeel::Road = Road;
	}

	/** Every race line turned up as far as it goes, and a round's camera, lens, wind and speed stay what they were. The owner wants rounds as they are. */
	static void TestRoundsHaveNoRaceFeel()
	{
		const float Was[] = { FRaceFeel::Strength, FRaceFeel::Low, FRaceFeel::Near, FRaceFeel::Blur, FRaceFeel::RealSpeed };
		struct FSeen { FVector Eye; float Fov, Wind, Top; };
		TArray<FSeen> Drives[2];
		for (int32 k = 0; k < 2; ++k)
		{
			FRaceFeel::Strength = k ? 2.f : 0.f; FRaceFeel::Low = FRaceFeel::Near = 0.3f; FRaceFeel::Blur = 1.f; FRaceFeel::RealSpeed = k ? 1.5f : 1.f; FRaceFeel::bFast = k == 1;
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* W = OpenCleanCoast(Round, Car, 1231);
			if (!Round || !Car) return;
			Round->bEndlessHealth = true;
			for (int32 i = 0; i < 360; ++i)
			{
				Round->Crowd()->Clear();
				FBuggyInput In; In.Throttle = 1.f; In.Steer = i > 200 ? 0.4f : 0.f; In.bBoost = i > 100 && i < 260;
				Car->bAutoDrive = true; Car->AutoInput = In; if (In.bBoost) Car->AddBoost(1.f);
				W->Step(1.f / 60.f);
				Drives[k].Add({ Car->CameraPlace().GetLocation() - Car->GetActorLocation(), Car->CameraFov(), Car->GetSound() ? Car->GetSound()->Wind.load() : 0.f, Car->Tuning().TopSpeed });
				if (Car->RaceNow.bOn || FRaceFeel::LinesNow(*Car) != 0.f) { Expect(false, "Race feel: it is on in a round"); break; }
			}
		}
		double Eye = 0., Fov = 0., Wind = 0., Top = 0.;
		for (int32 i = 0; i < FMath::Min(Drives[0].Num(), Drives[1].Num()); ++i)
		{
			const FSeen& A = Drives[0][i]; const FSeen& B = Drives[1][i];
			Eye = FMath::Max(Eye, FVector::Dist(A.Eye, B.Eye)); Fov = FMath::Max(Fov, double(FMath::Abs(A.Fov - B.Fov))); Wind = FMath::Max(Wind, double(FMath::Abs(A.Wind - B.Wind))); Top = FMath::Max(Top, double(FMath::Abs(A.Top - B.Top)));
		}
		std::printf("Race feel in a round, off against twice as strong: camera %.3f cm, view %.4f degrees, wind %.4f, top speed %.3f apart\n", Eye, Fov, Wind, Top);
		Expect(Drives[0].Num() == 360 && Drives[1].Num() == 360, "Race feel: a drive ended early");
		// A race asks the engine for motion blur and a bent picture, and both outlive every level. The car has to give them back when it goes, or the next round keeps them.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 1231);
		if (!Car) return;
		Car->RaceNow.bOn = true; FRaceFeel::NeedBlur(true); FRaceFeel::NeedBend(0.5f);
		Expect(FRaceFeel::IsAsking(), "Race feel: the test couldn't ask for the race look");
		Car->Destroy();
		Expect(!FRaceFeel::IsAsking(), "Race feel: a round after a race still has its motion blur or its bent picture");
		Expect(Eye < 0.1 && Fov < 0.001 && Wind < 0.0001 && Top < 0.001, "Race feel: it changes a round");
		FRaceFeel::Strength = Was[0]; FRaceFeel::Low = Was[1]; FRaceFeel::Near = Was[2]; FRaceFeel::Blur = Was[3]; FRaceFeel::RealSpeed = Was[4]; FRaceFeel::bFast = true;
	}

	// ================================================================ The fire trail is one line (AArsenal::MoveFire)

	static void TestFireTrailRestart()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 1231) || !Round || !Car) return;
		Car->DriveThis("Motorcycle");
		AArsenal& A = *Round->Arms();
		const FVector Start = Car->GetActorLocation(), Ahead = Car->GetActorForwardVector();
		const auto Drive = [&](float Cm, bool Boost)
		{
			Car->PlaceAt(Start + Ahead * Cm, Ahead, 0.f);
			Car->State.bBoosting = Boost;
			Car->State.GroundedWheels = 4;
			A.Advance(1.f / 60.f);
		};
		A.Start("FireTrail");
		Drive(0, false);
		Expect(A.Fires.IsEmpty(), "no fire on the island before the first boost");
		Drive(0, true);
		Drive(150, true);
		Expect(A.FireHead.Length > .6f, "a short boost has an unfinished strip");
		Round->Restart(true);
		Expect(A.Load.WeaponLevel("FireTrail") > 0, "the bike starts again with its trail");
		Drive(0, false);
		Expect(A.Fires.IsEmpty() && A.Blaze == 0.f, "no fire or glow carried into the retry");
		Drive(0, true);
		Drive(150, true);
		Drive(150, false);
		Expect(A.Fires.Num() == 1, "releasing a real short boost still leaves one burning strip");
		A.Load.Give("FireTrail", 0);
		A.Refresh();
		Drive(300, true);
		A.Load.Give("FireTrail", 1);
		A.Refresh();
		Drive(600, true);
		Expect(A.Fires.Num() == 1 && A.FireHead.Length == 0.f, "a pickup during boost never burns the approach");
	}

	/** Tsunami's Big Wave and climbing merge sounds (Crab Bombers, Flamingo Blender) outlive a round unless FWeaponTells::Clear() and AArsenal::EndPlay() wipe them. */
	static void TestWeaponTellsCleared()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		if (!OpenCleanCoast(Round, Car, 1231) || !Round || !Car || !Round->Arms()) return;
		AArsenal& A = *Round->Arms();

		// Set an active Big Wave and climbing sound steps, as if leaving mid-round.
		FBigWaveShow::bOn = true;
		FBigWaveShow::From = FVector2f(0.f, 0.f);
		FBigWaveShow::Way = FVector2f(1.f, 0.f);
		FBigWaveShow::Front = 0.f;
		FBigWaveShow::Unit = 330.f;
		FBigWaveShow::Clock = 1.f;
		FBigWaveShow::Taken.Add(42, 0.9f);
		FSoundStep::Now.Add("smoothie_glass", 3);
		FSoundStep::Now.Add("pitstop_part", 2);

		const FString Before = FWeaponTells::Left();
		Expect(Before.Contains(TEXT("the big wave")), "FWeaponTells::Left reports an active big wave");
		Expect(Before.Contains(TEXT("a climbing sound")), "FWeaponTells::Left reports a climbing sound step");

		FSurfer S;
		S.Id = 42;
		S.Info = &FGameData::Get().Enemy("Surfer");
		S.Mood = ESurferMood::Walk;
		S.Pos = FVector(100.0, 0.0, 0.0);
		Expect(FCrowdHop::Lift(S, 0.0) > 0.f, "active big wave lifts a surfer standing ahead of its front");

		// Starting a new round without Tsunami clears both tells so surfers aren't lifted in the next round.
		A.Start("PersonalWave");
		Expect(FWeaponTells::Left().IsEmpty(), "AArsenal::Start clears big wave and sound steps");
		Expect(!FBigWaveShow::bOn && FBigWaveShow::Taken.IsEmpty(), "big wave show and riders are cleared on new round");
		Expect(FSoundStep::Now.IsEmpty(), "climbing sound steps are cleared on new round");
		Expect(FCrowdHop::Lift(S, 0.0) == 0.f, "surfer is no longer lifted after new round starts");

		// Leaving to a non-drive level (title screen) destroys AArsenal; EndPlay must also clear the tells.
		FBigWaveShow::bOn = true;
		FBigWaveShow::Taken.Add(7, 0.5f);
		FSoundStep::Now.Add("pitstop_part", 4);
		Expect(!FWeaponTells::Left().IsEmpty(), "tells are set before AArsenal::EndPlay");
		A.Destroy();
		Expect(FWeaponTells::Left().IsEmpty(), "AArsenal::EndPlay clears weapon tells when leaving a round");
		Expect(!FBigWaveShow::bOn && FBigWaveShow::Taken.IsEmpty() && FSoundStep::Now.IsEmpty(), "big wave and sound steps are gone after EndPlay");
	}

	/** At walking speed, at full boost, in a hard turn and as a giant. Only a real jump may leave a gap. On 29 December the bike's trail was a row of separate tiles. */
	static void TestGhostReplay()
	{
		FGhostFrame Frame;
		for (int i = 0; i < 1000; ++i) Frame.Add("BeachBall", "BeachBall", NAME_None, FTransform(FVector(i, 0, 0)), 0.f, 1.f);
		Frame.Add("GhostCars", "Ghost_Buggy", NAME_None, FTransform::Identity, 0.f, 1.f);
		Frame.Add("SquirtGun", "Water_Jet", "Jet", FTransform(FVector(110, 0, 0)), .4f, 1.f);
		Expect(Frame.Count == 2 && Frame.Images[1].At.GetLocation().X == 110 && Frame.Images[1].Clip == "Jet", "one real model per volley, no recursive ghosts");
		FGhostFrame Next = Frame;
		Next.When = .04;
		Next.Images[1].At.SetLocation(FVector(210, 0, 0));
		Expect(FMath::Abs(Frame.Pose(1, .02, &Next).At.GetLocation().X - 160.) < .01, "interpolate in world space");
		Next.Images[1].At.SetLocation(FVector(4000, 0, 0));
		Expect(Frame.Pose(1, .02, &Next).At.GetLocation().X == 110, "do not bridge a cut");
		TGhostHistory<FGhostImpact, 3> History;
		for (int i = 0; i < 20; ++i) History.Sample(i);
		Expect(!History.Read(16.) && History.Read(18.9) && History.Read(18.9)->When == 18., "history wraps in chronological order");
		Expect(!History.Sample(19.01) && History.Sample(.5) && !History.Read(.4), "rate limit and clock reset");

		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 175);
		if (!W || !Round || !Car) return;
		AArsenal& A = *Round->Arms();
		ACrowd& C = *Round->Crowd();
		C.Clear();
		FVector Ahead;
		PlaceCarAndCrowd(W, Round, Car, 90.f, 0.f, 0.f, 0, false, false, Ahead);
		A.Start("GhostCars");
		A.Load.Give("MeteorLanding", 1);
		A.Refresh();
		FSurfer& S = C.Spawn("Surfer", 0, 90.f, 0.f, 100.f, 1.f);
		C.PassTime(.01f); C.Advance(.01f);
		const auto Tick = [&](int Frames) { for (int i = 0; i < Frames; ++i) { C.PassTime(1.f / 60); A.Advance(1.f / 60); } };
		Tick(180);
		Expect(A.Hits.FindRef("GhostCars") == 0, "a silent drive must stay silent");
		A.CarLanded(.35f);
		const FGhostImpact* Hit = A.Replay.Impacts.Read(C.Clock());
		Expect(Hit && Hit->Of == "MeteorLanding" && FVector::Dist(Hit->At, S.Pos) < 1., "real landing not recorded");
		Tick(118);
		Expect(A.Hits.FindRef("GhostCars") == 0, "early replay");
		Tick(6);
		Expect(A.Hits.FindRef("GhostCars") == 1, "one delayed hit");
		Tick(180);
		Expect(A.Hits.FindRef("GhostCars") == 1, "ghost recursively fired");
		A.Load.Give("MeteorLanding", 0);
		A.Refresh();
		Tick(90);
		Expect(A.Replay.Impacts.Items.IsEmpty() && A.Hits.FindRef("GhostCars") > 1, "solo Dragster lost its attack");

		// Eight seconds with the real gun and a stationary target. At ten metres
		// there is nobody close enough to fund a boo, even at maximum level.
		const auto Squirt = [&](bool Replay, float Along)
		{
			const TGuardValue<bool> Switch(FGhostReplay::bEnabled, Replay);
			C.Clear();
			A.Start("GhostCars");
			A.Load.Give("SquirtGun", 1);
			A.Refresh();
			FSurfer& Victim = C.Spawn("Surfer", 0, Along, 0.f, 1000.f, 1.f);
			C.PassTime(.01f); C.Advance(.01f);
			const bool Far = Along > 95.f;
			Expect((FVector::Dist2D(Victim.Pos, Car->GetActorLocation()) > 800.) == Far, "target placement");
			Tick(152);
			Expect(A.Hits.FindRef("SquirtGun") > 0, "real gun never fired");
			if (Replay) Expect(!A.Hits.FindRef("GhostCars"), "echo arrived before the jet");
			Tick(328);
			return A.Dealt.FindRef("GhostCars");
		};
		const float OldNear = Squirt(false, 93.f), NewNear = Squirt(true, 93.f);
		const float OldFar = Squirt(false, 100.f), NewFar = Squirt(true, 100.f);
		std::fprintf(stderr, "Ghost damage over 8 s, close %.1f -> %.1f, distant %.1f -> %.1f\n", OldNear, NewNear, OldFar, NewFar);
		Expect(OldFar == 0.f && NewFar > 0.f && NewFar <= OldNear * .25f, "one distant shot at reduced damage");
		Expect(NewNear > 0.f && NewNear <= OldNear, "no extra close damage");
	}

	static void TestFireTrailIsOneLine()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1230);
		if (!Round || !Car) return;
		Round->bEndlessHealth = true;
		const FVector Start = Car->GetActorLocation(), Ahead = Car->GetActorForwardVector();
		constexpr float Dt = 1.f / 60.f;
		struct FDrive { const char* Name; const char* Which; float Steer, Speed, Big; bool bTaps = false; };
		for (const FDrive& D : { FDrive{ "the bike at full boost", "Motorcycle", 0.f, 20.f, 1.f }, FDrive{ "the bike in a hard turn", "Motorcycle", 1.f, 14.f, 1.f }, FDrive{ "the bike at walking speed", "Motorcycle", 0.f, 2.f, 1.f }, FDrive{ "the bike with taps of half a second", "Motorcycle", 0.f, 0.f, 1.f, true },
			FDrive{ "the buggy at full boost", "Buggy", 0.f, 20.f, 1.f }, FDrive{ "a giant buggy in a turn", "Buggy", -.6f, 16.f, 1.8f }, FDrive{ "the long limo in a turn", "StretchLimo", .6f, 14.f, 1.f } })
		{
			int32 Tiles = 0, Gaps = 0; double Widest = 0.;
			Car->DriveThis(FName(D.Which)); Car->SetSize(D.Big); Car->PlaceAt(Start, Ahead, D.Speed);
			Round->Arms()->Load.Clear(); Round->Arms()->Start("FireTrail"); Round->Arms()->Load.Give("FireTrail", 2); Round->Arms()->Refresh(); // and no tiles from the last drive
			for (int32 i = 0; i < 30; ++i) { Round->Crowd()->Clear(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); }
			Car->PlaceAt(Start, Ahead, D.Speed);
			int32 Jumps = 0; bool bUp = false;
			for (int32 i = 0; i < 180; ++i)
			{
				Round->Crowd()->Clear();
				FBuggyInput In; In.Throttle = D.bTaps ? 0.f : 1.f; In.Steer = D.Steer; In.bBoost = !D.bTaps || i % 60 < 30;
				Car->bAutoDrive = true; Car->AutoInput = In; Car->AddBoost(1.f);
				W->Step(Dt);
				const bool bAir = Car->GetState().GroundedWheels == 0 && Car->GetState().AirTime > .2f;
				Jumps += bAir && !bUp; bUp = bAir;
			}
			FVector At = FVector::ZeroVector; float Long = 0.f;
			Round->Arms()->TrailTiles([&](const FVector& P, float Length)
			{
				if (Tiles++)
				{
					const double Open = FVector::Dist2D(P, At) - (Length + Long) * .5;
					if (Open > 40.) ++Gaps;
					Widest = FMath::Max(Widest, Open);
				}
				At = P; Long = Length;
			});
			const std::string Tag = std::string("Fire trail, ") + D.Name + ": ";
			if (!D.bTaps) Expect(Gaps <= Jumps, Tag + std::to_string(Gaps) + " gaps with " + std::to_string(Jumps) + " jumps, the widest " + std::to_string(Widest) + " cm");
			Expect(Tiles >= 3, Tag + "only " + std::to_string(Tiles) + " tiles");
			if (D.bTaps) { Expect(Tiles <= 14, "Fire trail: short taps lay too many tiles"); continue; } // between two taps nothing burns, and that's right
			std::printf("Fire trail, %s: %d tiles and %d gaps up to %.0f cm\n", D.Name, Tiles, Gaps, Widest);
		}
		Car->SetSize(1.f); Car->DriveThis("Buggy");
	}

	// ================================================================ Calm landings (FBuggySim::CalmLanding, docs/bouncing.md)

	/** What one hop did: how high it went, how high the car came up again after landing, how often it left the ground again, and how far it had driven and how fast it was 4 seconds later. */
	struct FHopSeen { float Top = 0.f, Again = 0.f, Rest = 0.f, Way = 0.f, Fast = 0.f; int32 Bounces = 0, Landings = 0; bool bAway = false; };

	/**
	 * The lightest car, the first one and the heaviest hop on a flat floor, down a hill and up a ramp, at five speeds, with the calm landing and without it.
	 * Standing or slow, a car settles after one landing. At 20 m/s and more nothing at all may have changed, and the first hop is the same at every speed.
	 */
	static void TestDiveBoost()
	{
		FFlipBoost B;
		Expect(B.Update(true, false, false, 1, true), "ground boost");
		Expect(B.Update(true, true, false, 1, true), "roomy flip");
		Expect(!B.Update(true, true, true, 1, true), "held boost waits when time runs short");
		B.Update(false, true, true, 1, true);
		for (int i = 0; i < 20; ++i)
			Expect(B.Update(true, true, true, 1, true), "fresh press dives for the whole downward arc");
		Expect(B.Update(true, false, true, 1, true), "boost through level");
		Expect(!B.Update(true, true, true, 1, true), "second flip protected");
		B.Update(false, true, true, 1, true);
		Expect(!B.Update(true, true, true, 1, false), "old protection");
		Expect(!B.Update(true, true, false, 2, true), "always wait");
		Expect(B.Update(true, true, true, 0, false), "always push");

		// Feed identical nose-down rigid bodies to the real physics step. A slow
		// nominal flip forces Air() to hurry even if the landing ray sees no ground.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1264);
		if (!W || !Round || !Car) return;
		Car->SetTuning([](UBuggyTuning& T) { T.FlipRate = .25f; T.BoostAir = 1.f; T.Gravity = 9.81f; });
		const FVector Nose = FRotator(-50., 0., 0.).Vector();
		const auto Thrust = [&](bool PressAgain, int32 Mode)
		{
			const TGuardValue<int32> Choice(FBuggySim::BoostInFlips, Mode);
			FBuggySim Sim{};
			Sim.World = W; Sim.Self = Car; Sim.AddBoost(1.f);
			FRigid Rigid{};
			Rigid.X = Car->GetActorLocation() + FVector(0, 0, 9000);
			Rigid.R = FQuat(FRotator(-50., 0., 0.));
			Chaos::FRigidBodyHandle_Internal Body;
			Body.B = &Rigid;
			FBuggyInput In;
			In.Throttle = 1.f;
			for (int Step = 0; Step < 3; ++Step)
			{
				In.bBoost = Step != 1 || !PressAgain;
				Rigid.Force = FVector::ZeroVector;
				Sim.Step(1.f / 120, Body, In, Car->Tuning());
			}
			Expect(Sim.State.bBoosting && Sim.State.GroundedWheels == 0, "boosting in flight");
			return Rigid.Force;
		};
		const FVector Held = Thrust(false, 1), Dive = Thrust(true, 1), Full = Thrust(false, 0);
		Expect(Held.Size() < 1., "held boost drove a hurried flip downward");
		Expect(Dive.Z < -100. && (Dive.GetSafeNormal() | Nose) > .999 && FVector::Dist(Dive, Full) < .01, "re-press did not apply full thrust along the nose");
		std::fprintf(stderr, "Flip vertical thrust per kg, held %.1f, pressed again %.1f cm/s^2\n", Held.Z, Dive.Z);
	}

	static void TestCalmLandings()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 1228);
		if (!Round || !Car) return;
		Round->bEndlessHealth = true;
		constexpr float Dt = 1.f / 120.f;
		const FVector Mid = Car->GetActorLocation() + FVector(0, 0, 15000.);
		const float CalmWas = FBuggySim::CalmLanding; const bool bWaitsWas = ABuggyPawn::bUprightWaits;
		struct FFloor { const char* Name; double Tilt; }; // degrees, down is minus
		for (const FFloor& Floor : { FFloor{ "flat", 0. }, FFloor{ "hill", -12. }, FFloor{ "ramp", 12. } })
		{
			AActor* Plate = W->SpawnActor<AActor>();
			UBoxComponent* Box = NewObject<UBoxComponent>(Plate);
			Box->SetBoxExtent(FVector(40000., 3000., 100.));
			Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Box->SetCollisionObjectType(ECC_WorldStatic); Box->SetCollisionResponseToAllChannels(ECR_Block);
			Plate->SetRootComponent(Box); Box->RegisterComponent();
			Plate->SetActorLocationAndRotation(Mid, FRotator(Floor.Tilt, 0., 0.));
			const FVector Normal = Plate->GetActorUpVector(), Ahead = Plate->GetActorForwardVector();
			const auto Clear = [&] { return float(((Car->GetActorLocation() - Mid) | Normal) / 100.) - 1.f; };
			for (const char* Model : { "Motorcycle", "Buggy", "MonsterTruck" })
			{
				Car->DriveThis(FName(Model));
				const FCarInfo Info = FGameData::Get().Car(FName(Model), FCarModel::Levels(0)); // as new, without any upgrade
				Car->SetTuning([&](UBuggyTuning& T) { Info.Drive(T); });
				for (const float Speed : { 0.f, 5.f, 10.f, 20.f, 30.f })
				{
					FHopSeen Seen[2];
					for (int32 Calm = 0; Calm < 2; ++Calm)
					{
						FBuggySim::CalmLanding = 0.f; ABuggyPawn::bUprightWaits = false;
						FHopSeen& S = Seen[Calm];
						Car->PlaceAt(Mid + Ahead * (Floor.Tilt > 0. ? -9000. : 0.) + FVector(0, 0, 300.), Ahead, Speed);
						const auto Step = [&]
						{
							const float Now = float(Car->GetState().Velocity.Size()) / 100.f;
							FBuggyInput In; In.Throttle = Speed > 0.f && Now < Speed ? 0.5f : 0.f;
							Round->Crowd()->Clear(); Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
						};
						// Both runs have the very same approach, including the small
						// drop when the car is placed on the road.
						for (int32 i = 0; i < 60; ++i) Step();
						FBuggySim::CalmLanding = float(Calm); ABuggyPawn::bUprightWaits = Calm > 0;
						S.Rest = Clear();
						const FVector From = Car->GetActorLocation(); const int32 PutBacks = Car->Recoveries;
						Car->Hop(850.f); // as high as the double jump throws it
						bool bUp = false, bDown = false, bAir = false; float Peak = 0.f, AirFor = 0.f;
						for (int32 i = 0; i < 480; ++i)
						{
							Step();
							const bool bOff = Car->GetState().GroundedWheels == 0;
							const float High = Clear() - S.Rest;
							if (!bDown) { S.Top = FMath::Max(S.Top, High); bUp |= bOff; if (bUp && !bOff) { bDown = true; ++S.Landings; } continue; }
							if (bOff) { AirFor = bAir ? AirFor + Dt : 0.f; Peak = bAir ? FMath::Max(Peak, High) : High; bAir = true; }
							else if (bAir) { bAir = false; ++S.Landings; if (Peak > 0.05f && AirFor > 0.08f) { ++S.Bounces; S.Again = FMath::Max(S.Again, Peak); } Peak = AirFor = 0.f; }
						}
						S.Way = float(FVector::Dist(Car->GetActorLocation(), From) / 100.); S.Fast = float(Car->GetState().Velocity.Size() / 100.);
						S.bAway = Car->Recoveries != PutBacks || Clear() < S.Rest - 1.f;
					}
					const FHopSeen& Old = Seen[0]; const FHopSeen& New = Seen[1];
					std::printf("  CALM %-5s %-12s %4.0f m/s | first hop %.2f -> %.2f m | up again %.2f -> %.2f m | bounces %d -> %d | after 4 s %.1f -> %.1f m, %.1f -> %.1f m/s%s\n", Floor.Name, Model, Speed,
						Old.Top, New.Top, Old.Again, New.Again, Old.Bounces, New.Bounces, Old.Way, New.Way, Old.Fast, New.Fast, Old.bAway || New.bAway ? " (left the floor)" : "");
					const FString Where = FString::Printf(TEXT("Calm landing: %hs, %hs at %.0f m/s: "), Model, Floor.Name, Speed);
					ExpectText(!Old.bAway && !New.bAway, Where + TEXT("the car didn't stay on the floor, so this measured nothing"));
					ExpectText(Old.Top > 1.f && FMath::Abs(New.Top - Old.Top) < 0.06f, Where + FString::Printf(TEXT("the first hop went %.2f m high and now goes %.2f m"), Old.Top, New.Top));
					if (Speed <= 5.f && Floor.Tilt == 0.) ExpectText(New.Again < 0.12f && New.Bounces <= 1, Where + FString::Printf(TEXT("it came up %.2f m again, %d times, and was to settle"), New.Again, New.Bounces));
					ExpectText(New.Again <= Old.Again + 0.05f, Where + FString::Printf(TEXT("it comes up higher than before, %.2f m instead of %.2f m"), New.Again, Old.Again));
					if (Speed >= 20.f) ExpectText(FMath::Abs(New.Again - Old.Again) < 0.03f && FMath::Abs(New.Way - Old.Way) < 0.3f && New.Bounces == Old.Bounces, Where + TEXT("the landing isn't what it was"));
				}
			}
			Plate->Destroy();
		}
		// On its side a car still gets its hop, and one in the air the right way up doesn't.
		FBuggyState S; S.AirTime = 0.4f; S.Velocity = FVector(0, 0, 200);
		ABuggyPawn::bUprightWaits = true;
		Expect(ABuggyPawn::InBounce(S, 1.) && !ABuggyPawn::InBounce(S, 0.2) && !ABuggyPawn::InBounce(S, -1.), "Calm landing: only a car that is the right way up is in a bounce");
		S.Velocity = FVector::ZeroVector;
		Expect(!ABuggyPawn::InBounce(S, 1.), "Calm landing: a car that hangs still on an edge is in no bounce, it needs its hop");
		Expect(FBuggySim::CalmAt(5.f, 9.f) > .99f && FBuggySim::CalmAt(5.f, 2.f) == 0.f, "At the same speed a shallow landing should still bounce");
		Expect(FBuggySim::CalmAt(10.f, 9.f) > 0.f && FBuggySim::CalmAt(10.f, 9.f) < .5f, "A moving car keeps some spring");
		Expect(FBuggySim::CalmAt(20.f, 25.f) == 0.f, "A fast landing keeps all its spring");
		FBuggyLanding L;
		L.AirTime = 2.f;
		Expect(!L.BigAir(), "A long bounce on the spot is not big air");
		L.Distance = 30.f;
		Expect(L.BigAir(), "A long jump still counts");
		FBuggySim::CalmLanding = CalmWas; ABuggyPawn::bUprightWaits = bWaitsWas;
	}

	// ================================================================ Invisible walls for cars (TankGuards, TownGuards, CreekGuards, MapGuards)

	/** One map's part of the test below. The map is loaded. */
	static void InvisibleWallsOn(const char* Name)
	{
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-walls";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		for (int32 i = 0; i < 10; ++i) W->Step(1.f / 120.f);
		// Every shape of one kind, and how many of them push a car's body.
		const auto Count = [&](AActor* A, const TCHAR* Kind, TArray<UShapeComponent*>& All)
		{
			TInlineComponentArray<UShapeComponent*> Shapes(A); int32 Solid = 0;
			for (UShapeComponent* S : Shapes) { All.Add(S); Solid += S->Bumps_(); }
			ExpectText(Solid == Shapes.Num(), FString::Printf(TEXT("Walls: %hs: only %d of the %d shapes of %s push a car's body"), Name, Solid, Shapes.Num(), Kind));
		};
		TArray<UShapeComponent*> Tank, Town, Creek, Table;
		for (TActorIterator<ATankGuards> It(W); It; ++It) Count(*It, TEXT("TankGuards"), Tank);
		for (TActorIterator<ATownGuards> It(W); It; ++It) Count(*It, TEXT("TownGuards"), Town);
		for (TActorIterator<ACreekGuards> It(W); It; ++It) Count(*It, TEXT("CreekGuards"), Creek);
		for (TActorIterator<AMapGuards> It(W); It; ++It) Count(*It, TEXT("MapGuards"), Table);

		// What the map has of the things the walls belong to.
		const auto& Pieces = FStage::MapInfo().GetArrayField(TEXT("pieces")); TArray<FVector> Houses, Bridges; bool bTank = false, bCauseway = false;
		for (const auto& P : Pieces)
		{
			const FJsonObject& O = *P->AsObject(); const FString Piece = O.GetStringField(TEXT("name")); const auto& At = O.GetArrayField(TEXT("at"));
			const FVector Where(At[0]->AsNumber() * 100., -At[1]->AsNumber() * 100., At[2]->AsNumber() * 100.); // north is -Y in the game
			if (Piece.StartsWith(TEXT("Lake_house_"))) Houses.Add(Where);
			else if (Piece.StartsWith(TEXT("Roof_bridge"))) Bridges.Add(Where);
			bTank |= O.GetStringField(TEXT("role")) == TEXT("tank"); bCauseway |= Piece == TEXT("The_stitch_causeway");
		}
		ExpectText(!bTank || Tank.Num() > 0, FString::Printf(TEXT("Walls: %hs: the map has a tank and no smooth walls at it"), Name));
		ExpectText(!bCauseway || Creek.Num() > 0, FString::Printf(TEXT("Walls: %hs: the map has the creek's bridge and no walls in the creek"), Name));

		// The dam's town: a box for each house, where the house is, and three shapes that close the gap under each roof bridge.
		ExpectText(Town.Num() == (Houses.Num() ? Houses.Num() + 3 * Bridges.Num() : 0), FString::Printf(TEXT("Walls: %hs: %d shapes in the town, with %d houses and %d roof bridges"), Name, Town.Num(), Houses.Num(), Bridges.Num()));
		int32 Bare = 0;
		for (const FVector& H : Houses) Bare += !Town.ContainsByPredicate([&](const UShapeComponent* S) { return FVector::Dist2D(S->GetComponentLocation(), H) < 1. && S->GetComponentLocation().Z < H.Z; });
		ExpectText(Bare == 0, FString::Printf(TEXT("Walls: %hs: %d of %d lake houses have no box at their place"), Name, Bare, Houses.Num()));
		if (Houses.Num()) for (const FVector& B : Bridges) // the game closes the gap only in the town; a roof bridge elsewhere stands differently
		{
			const FVector Gap = B - FVector(0, 0, 300.); // 3 m under the boards, where the car hung on 24 December
			ExpectText(Town.ContainsByPredicate([&](const UShapeComponent* S) { return S->Bounds.GetBox().IsInside(Gap); }), FString::Printf(TEXT("Walls: %hs: nothing closes the gap under the roof bridge at %s"), Name, *B.ToString()));
		}

		// The walls from the table: one for each of this map's rows.
		FString Text; int32 Rows = 0;
		ExpectText(FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / TEXT("map_guards.csv"))), FString::Printf(TEXT("Walls: %hs: map_guards.csv can't be read"), Name));
		TArray<FString> Lines; Text.ParseIntoArrayLines(Lines);
		for (int32 i = 1; i < Lines.Num(); ++i) { TArray<FString> Cells; Lines[i].ParseIntoArray(Cells, TEXT(","), false); Rows += Cells.Num() > 1 && Cells[1].TrimStartAndEnd() == FString(Name); }
		ExpectText(Table.Num() == Rows, FString::Printf(TEXT("Walls: %hs: %d walls from map_guards.csv, which has %d rows for this map"), Name, Table.Num(), Rows));
	}

	/**
	 * The game keeps cars out of traps with invisible shapes that only a car's body feels: at the tank, between the houses of the dam's town, in the coast's creek and wherever
	 * data/map_guards.csv says. Until 25 December the harness's cars drove through all of them. Here each map has to have them where the game puts them, and each has to push a car's body.
	 * That a car really stops at such a shape is what tank_walls_hold_cars drives. Each map plays in a process of its own, because a process opens one world.
	 */
	static void TestEveryInvisibleWallStands()
	{
		int32 Maps = 0;
		for (const char* Name : { "Coast", "Redwater", "Dam", "Airport", "Corn", "Moon", "Ship", "Ski" })
		{
			if (!FStage::LoadMap(MapsFolder, Name)) continue;
			++Maps; std::fflush(stdout); std::fflush(stderr);
			const pid_t Pid = fork();
			if (Pid == 0)
			{
				Failures.clear(); InvisibleWallsOn(Name);
				for (const std::string& F : Failures) std::fprintf(stderr, "  FAIL [every_invisible_wall_stands]: %s\n", F.c_str());
				std::error_code Ec; std::filesystem::remove_all("/tmp/wb-mech-" + std::to_string(getpid()) + "-walls", Ec);
				std::fflush(stderr); _exit(Failures.empty() ? 0 : 1);
			}
			int Status = 0; waitpid(Pid, &Status, 0);
			if (WIFSIGNALED(Status)) Failures.push_back(std::string("Walls: ") + Name + ": crashed with signal " + std::to_string(WTERMSIG(Status)));
			else if (!WIFEXITED(Status) || WEXITSTATUS(Status) != 0) Failures.push_back(std::string("Walls: ") + Name + ": see the lines above");
		}
		Expect(Maps > 0, "Walls: no map found");
	}

	// ================================================================ Running along a tower while steering at it

	/** Drives past one tower on every side, close enough to touch, and steers at its middle from then on, the way a driver does whose goal lies behind it.
	 *  Returns for how many seconds of all runs together the car was slower than 2 m/s. */
	static float SlowAtTower(UWorld* W, ARoundGame* Round, ABuggyPawn* Car, const FVector& Mid, int32& Runs)
	{
		constexpr float Dt = 1.f / 120.f;
		float Slow = 0.f; Runs = 0;
		for (int32 d = 0; d < 16; ++d) for (const double Side : { 260., -260., 320., -320. })
		{
			const double A = d * UE_PI / 8.; const FVector Dir(FMath::Cos(A), FMath::Sin(A), 0), Across(-Dir.Y, Dir.X, 0);
			Round->Crowd()->Clear();
			Car->PlaceAt(Mid - Dir * 1700. + Across * Side + FVector(0, 0, 150.), Dir, 8.f);
			if (FMath::Abs(Car->GetActorLocation().Z - Mid.Z) > 900.) continue; // the start is on a cliff or in a hole
			++Runs; bool bMet = false;
			for (int32 i = 0; i < int32(7.f / Dt) && !FStage::bQuit; ++i)
			{
				const FVector To = Mid - Car->GetActorLocation();
				bMet |= To.Size2D() < 480.;
				FBuggyInput In; In.Throttle = 1.f;
				if (bMet) In.Steer = (To | Car->GetActorRightVector()) >= 0 ? 1.f : -1.f;
				Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
				if (bMet && Car->GetState().Velocity.Size() < 200.f) Slow += Dt;
			}
		}
		return Slow;
	}

	// Compare the numbers on each round card with two actual cars, either side of the purchase.
	static void TestRoundGarageCards()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Buggy = nullptr;
		OpenCleanCoast(Round, Buggy);
		if (!Round || !Buggy) return;
		const FGameData& Data = FGameData::Get();
		Expect(Data.Table("garage_upgrades").Rows.Num() == Data.Table("cars").Rows.Num() * 4 * UProfile::MostLevels, "every garage card is present");
		const auto& Extras = Data.Table("car_extras");
		for (const auto& Row : Extras.Rows)
		{
			const FName Model = Row.Name("Car"), For = Row.Name("FavoriteFor");
			for (bool Drift : { false, true })
			{
				const bool Applies = For == "Both" || For == (Drift ? FName("Drifts") : FName("Tricks"));
				const float Actual = FNewCars::GroundBonus(Model, Row.Name("FavoriteGround"), Drift);
				Expect(FMath::IsNearlyEqual(Actual, Applies ? Row.Num("FavoriteBoost") - 1.f : 0.f, .001f), ToUtf8(*Model.ToString()) + " favorite ground");
			}
		}
		const auto& Limo = Extras.Get("StretchLimo");
		Expect(Limo.Num("TowerBonusRadius") == 40 && Limo.Num("TowerBonusValue") == .5f && Limo.Text("TowerWhat").Contains(TEXT("50%")) && Limo.Text("TowerWhat").Contains(TEXT("40 m")), "limo XP and range");
		const auto& Bag = Extras.Get("LostLuggage");
		Expect(FMath::RoundToInt(Bag.Num("TowerBonusValue") * 100) == 6 && Bag.Text("TowerWhat").Contains(TEXT("6%")), "lost luggage XP");
		auto* A = DuplicateObject(&UBuggyTuning::Plain(), GetTransientPackage());
		auto* B = DuplicateObject(&UBuggyTuning::Plain(), GetTransientPackage());
		for (const FDataRow& Card : Data.Table("garage_upgrades").Rows)
		{
			const FName Car = Card.Name("Car"), Part = Card.Name("Part");
			const int32 L = Card.Int("Level");
			const std::string Label = ToUtf8(*Card.Cells[0]);
			const auto Tune = [&](int32 Level, UBuggyTuning& T)
			{
				FCarModel::Numbers("Buggy", 1, T);
				const FCarInfo Info = Data.Car(Car, { { Part, Level } });
				Info.Drive(T);
				return Info;
			};
			const auto Old = Tune(L - 1, *A), New = Tune(L, *B);
			std::vector<double> Values;
			const auto Pair = [&](float X, float Y, float Scale)
			{
				Values.push_back(X * Scale); Values.push_back(Y * Scale);
			};
			const auto Gain = [&](float X, float Y)
			{
				if (X == Y) return;
				Expect(Y > X && X > 0.f, Label + " should improve");
				Values.push_back(100. * (Y / X - 1.f));
			};
			double Tolerance = .5001; // whole km/h or percent
			if (A->TopSpeed != B->TopSpeed)
			{
				Pair(A->TopSpeed, B->TopSpeed, 3.6f);
				if (L == 10) Expect(B->BoostTopSpeed > A->BoostTopSpeed && B->EngineAccel > A->EngineAccel && B->BoostAccel > A->BoostAccel, Label + " improves both speeds and both accelerations");
				else Gain(A->EngineAccel, B->EngineAccel);
			}
			else if (A->BoostTopSpeed != B->BoostTopSpeed)
			{
				Pair(A->BoostTopSpeed, B->BoostTopSpeed, 3.6f);
				Gain(A->BoostAccel, B->BoostAccel);
			}
			else if (A->BoostSeconds != B->BoostSeconds) { Pair(A->BoostSeconds, B->BoostSeconds, 1); Tolerance = .0501; }
			else if (Old.Health != New.Health) Pair(Old.Health, New.Health, 1);
			else if (Old.RepairTime != New.RepairTime) { Pair(Old.RepairTime, New.RepairTime, Data.Rule("RepairSeconds")); Tolerance = .0501; }
			else if (Old.Stats.FindRef("DragMost") != New.Stats.FindRef("DragMost"))
			{
				Pair(New.Stats.FindRef("DragMost"), Old.Stats.FindRef("DragMost"), 1);
				Expect(New.Stats.FindRef("DragTime") > Old.Stats.FindRef("DragTime"), Label + " longer tow");
			}
			else if (Old.Stats.FindRef("LureRadius") != New.Stats.FindRef("LureRadius"))
			{
				Pair(New.Stats.FindRef("LureRadius"), Old.Stats.FindRef("LureRadius"), 1);
				Expect(New.Stats.FindRef("LureSeconds") > Old.Stats.FindRef("LureSeconds"), Label + " longer queue");
			}
			else if (Old.RamSlowdown != New.RamSlowdown)
			{
				if (New.RamSlowdown != 0) Values.push_back(100. * (1.f - New.RamSlowdown / Old.RamSlowdown));
				else Expect(Card.Text("What").Contains(TEXT("no longer")), Label + " ramming costs no speed");
			}
			else if (Old.RamDamageTaken != New.RamDamageTaken) Values.push_back(100. * (1.f - New.RamDamageTaken / Old.RamDamageTaken));
			else
			{
				Gain(A->EngineAccel, B->EngineAccel);
				Gain(A->FlipReward, B->FlipReward);
				Gain(A->AirSteer, B->AirSteer);
				Gain(B->Gravity, A->Gravity);
				Gain(A->SideGrip, B->SideGrip);
				Gain(A->SteerResponse, B->SteerResponse);
				Gain(A->BrakeAccel, B->BrakeAccel);
				Gain(A->Sand.TopSpeed, B->Sand.TopSpeed);
				Gain(A->Sand.Grip, B->Sand.Grip);
				Gain(A->DriftBoostPerSecond, B->DriftBoostPerSecond);
				Gain(Old.RamDamage, New.RamDamage);
				Expect(!Values.empty() || B->DampingIn > A->DampingIn, Label + " changes handling or damage");
				const FString What = Card.Text("What");
				if (What.Contains(TEXT("Mud and water too")) || What.Contains(TEXT("Mud too")))
					Expect(B->Mud.TopSpeed > A->Mud.TopSpeed && B->Mud.Grip > A->Mud.Grip, Label + " improves mud speed and grip");
				if (What.Contains(TEXT("Faster in mud"))) Expect(B->Mud.TopSpeed > A->Mud.TopSpeed, Label + " improves mud speed");
				if (What.Contains(TEXT("water too"))) Expect(B->Water.TopSpeed > A->Water.TopSpeed && B->Water.Grip > A->Water.Grip, Label + " improves water speed and grip");
				if (What.Contains(TEXT("More grip on water"))) Expect(B->Water.Grip > A->Water.Grip, Label + " improves water grip");
			}
			const std::string Text = ToUtf8(*Card.Text("What"));
			std::vector<double> Shown;
			for (const char* P = Text.c_str(); *P;)
			{
				char* End = nullptr;
				const double Num = std::strtod(P, &End);
				if (End == P) { ++P; continue; }
				Shown.push_back(Num); P = End;
			}
			Expect(Shown.size() == Values.size(), Label + " number count: " + Text);
			for (size_t I = 0; I < std::min(Values.size(), Shown.size()); ++I)
				Expect(std::abs(Shown[I] - Values[I]) < Tolerance, Label + " says " + std::to_string(Shown[I]) + ", got " + std::to_string(Values[I]));
		}
	}

	static void TestRaceGaragePreview()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 816);
		if (!Round || !Car) return;
		UTunePanel* Panel = World->GetGameInstance()->GetSubsystem<UTunePanel>();
		const auto Card = [&](FName Track, FName Model, FName Driver, const TMap<FName, int32>& Levels)
		{
			return FMenuRaceCar::Preview(Track, Model, Driver, Levels, Panel);
		};
		const float Before = Car->Tuning().TopSpeed;
		const auto Near = [](float A, float B) { return FMath::IsNearlyEqual(A, B, .001f); };
		FRaceFeel::bFast = true;
		const auto Buggy = Card("SaltRush", "Buggy", "NanaNitro", {});
		Expect(Near(Buggy.Top, 81.216f) && Near(Buggy.Boost, 106.704f) && Near(Buggy.Seconds, 3.45f), "long course and Nana's boost on the race card");
		Expect(Buggy.UpgradeOffer(Card("SaltRush", "Buggy", "NanaNitro", { { "Engine", 1 } })).Contains(TEXT("81.2 to 85.0")), "the first engine upgrade shows its smaller race gain");
		Expect(Buggy.UpgradeOffer(Card("SaltRush", "Buggy", "NanaNitro", { { "Tires", 1 } })).Contains(TEXT("Grip +10.2%")), "the first tires don't promise the round's 44% grip increase");
		Expect(Near(Card("SaltRush", "Buggy", "TinaTorque", {}).HitTaken(), Buggy.HitTaken() * .9f), "Tina takes less damage on the race card too");
		Expect(Near(Card("SaltRush", "Buggy", "Kevin", {}).Seconds, 3.f), "no random driver roll in the garage");
		Expect(Near(Card("NoLongLevel", "Buggy", NAME_None, {}).Top, 50.4f), "a course without a longer version");
		for (FName Model : FCarModel::Ready()) for (int Stage : { 0, 1, 2 }) for (bool Fast : { false, true })
		{
			FRaceFeel::bFast = Fast;
			FRaceFeel::LongerNow = Fast ? 1.f : 2.f; // the previous level must never decide the preview
			const auto& Levels = FCarModel::Levels(Stage);
			const auto Shown = Card("SaltRush", Model, NAME_None, Levels);
			Expect(FRaceFeel::IsFast() != Fast, "preview changed the loaded track");
			FRaceFeel::LongerNow = Fast ? 2.f : 1.f;
			FCarInfo Info = FGameData::Get().Car(Model, Levels);
			FRaceFeel::Lift(Info);
			auto* T = DuplicateObject(&UBuggyTuning::Plain(), Car);
			Info.Drive(*T); FRaceFeel::MakeFaster(*T); FRaceData::Get().Steady(*T, Model);
			Expect(Near(Shown.Grip, T->SideGrip) && Near(Shown.Steering, T->SteerResponse), "race card handling disagrees with " + ToUtf8(*Model.ToString()));
			Expect(Near(Shown.Top, T->TopSpeed * 3.6f) && Near(Shown.Boost, T->BoostTopSpeed * 3.6f) && Near(Shown.Seconds, T->BoostSeconds), "race card disagrees with " + ToUtf8(*Model.ToString()));
		}
		Expect(Near(Car->Tuning().TopSpeed, Before), "the preview changed a real car");
		Panel->ShowVehicle("Motorcycle");
		Panel->SetField("TopSpeed", Panel->Field("TopSpeed") * 1.1, false);
		const auto Bike = Card("SaltRush", "Motorcycle", NAME_None, {});
		Panel->ShowVehicle("Buggy");
		Expect(Near(Card("SaltRush", "Motorcycle", NAME_None, {}).Top, Bike.Top) && Panel->Vehicle() == "Buggy", "hovering another car preserves both setups");
	}

	static void TestRaceGarageAndDrivers()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 815);
		if (!Round || !Car) return;
		FRandomStream Draw(735);
		FName Pick;
		const auto Setup = [&](FName Who, int32 Stage = 0)
		{
			FCarInfo Info = FGameData::Get().Car("Buggy", FCarModel::Levels(Stage));
			return FRaceBonuses::Apply(Info, Who, Pick, Draw);
		};
		const FRaceBonuses Fresh = Setup(NAME_None), Full = Setup(NAME_None, 2);
		Expect(FMath::IsNearlyEqual(Fresh.RamHit(true, false, 10), 8.26073f, .001f) && FMath::IsNearlyEqual(Full.RamHit(true, false, 10), 13.43779f, .001f), "Race: outgoing ram scale");
		Expect(FMath::IsNearlyEqual(Fresh.RamHit(false, true, 8), 8.94427f, .001f) && Full.RamHit(false, true, 8) == 8.f, "Race: incoming ram scale");
		{
			const TGuardValue<float> Half(FRaceBonuses::RamDifference, .5f);
			Expect(FMath::IsNearlyEqual(Setup(NAME_None).Ram, 9.13036f, .001f) && FMath::IsNearlyEqual(Setup(NAME_None).RamTaken, 1.05902f, .001f), "Race: halfway ram scale");
		}
		const FGameData& Tables = FGameData::Get();
		const FRaceType* Boat = FRaceData::Get().Types.Find("Boat");
		Expect(Boat && Boat->Toughness == 95.f, "Race: expected a full 95-health shark boat");
		if (!Boat) return;
		for (const FDataRow& Row : Tables.Table("cars").Rows)
		{
			const FName Model(*Row.Cells[0]);
			const std::string Tag = TCHAR_TO_UTF8(*Model.ToString());
			const FRaceBonuses NewCar = FRaceBonuses::ForCar(Tables.Car(Model, FCarModel::Levels(0)));
			const FRaceBonuses Finished = FRaceBonuses::ForCar(Tables.Car(Model, FCarModel::Levels(2)));
			// Ordinary contact has a force multiplier of one. A high-speed impact may still wipe out a boat.
			Expect(NewCar.RamHit(true, false, 10) < Boat->Toughness && Finished.RamHit(true, false, 10) < Boat->Toughness, Tag + ": ordinary ram wipes out the boat");
			float Previous = NewCar.Ram, PreviousTaken = NewCar.RamTaken;
			bool SellsRam = false;
			for (const FDataRow& Upgrade : Tables.Table("garage_stats").Rows)
			{
				const FName Stat = Upgrade.Name("Stat");
				if (Upgrade.Name("Car") != Model || (Stat != "RamDamage" && Stat != "RamDamageTaken")) continue;
				TMap<FName, int32> Levels;
				Levels.Add(Upgrade.Name("Part"), Upgrade.Int("Level"));
				const FRaceBonuses Next = FRaceBonuses::ForCar(Tables.Car(Model, Levels));
				if (Stat == "RamDamage")
				{
					SellsRam = true;
					Expect(FMath::RoundToInt(10.f * Next.Ram) > FMath::RoundToInt(10.f * Previous), Tag + ": ram upgrade invisible on the race card");
					Previous = Next.Ram;
				}
				else
				{
					Expect(FMath::RoundToInt(100.f * Next.RamTaken) < FMath::RoundToInt(100.f * PreviousTaken), Tag + ": armor upgrade invisible on the race card");
					PreviousTaken = Next.RamTaken;
				}
			}
			Expect(!SellsRam || Finished.Ram > NewCar.Ram, Tag + ": no gain from garage ram upgrades");
			const TGuardValue<float> Equal(FRaceBonuses::RamDifference, 0.f);
			const FRaceBonuses Old = FRaceBonuses::ForCar(Tables.Car(Model, FCarModel::Levels(2)));
			Expect(Old.Ram == 10.f && Old.RamTaken == 1.f, Tag + ": zero ram differences should restore old values");
		}
		Expect(Fresh.RamHit(false, false, 8) == 8.f, "Race: player armor affected two rivals");
		{
			const TGuardValue<bool> Off(FRaceBonuses::bGarageRam, false);
			const FRaceBonuses Legacy = Setup(NAME_None, 2);
			Expect(Legacy.RamHit(true, false, 18) == 10.f && Setup(NAME_None).RamHit(false, true, 8) == 8.f, "Race: legacy ram switch failed");
		}
		const FRaceBonuses Tina = Setup("TinaTorque");
		float Damage = Tina.RamHit(false, true, 8);
		bool Spent = false;
		Expect(Tina.TakeHit(Damage, Spent) && FMath::IsNearlyEqual(Damage, 8.04984f, .001f), "Race: Tina should stack with armor");
		Damage = 20.f;
		Expect(Tina.TakeHit(Damage, Spent) && FMath::IsNearlyEqual(Damage, 18.f), "Race: non-ram hit used ram armor or ignored Tina");
		Spent = false;
		Expect(!Setup("SirFloats").TakeHit(Damage, Spent) && Setup("SirFloats").TakeHit(Damage, Spent), "Race: first hit should be ignored only once");
		Expect(FMath::IsNearlyEqual(Setup("CaptainCrumbs").BoxReach, 273.f, .01f), "Race: Crumbs item reach");
		Expect(FMath::IsNearlyEqual(Setup("BellaForte").Refill, .12f), "Race: Bella boost");
		FCarInfo Buggy = FGameData::Get().Car("Buggy", {});
		const float BaseSeconds = Buggy.Stats.FindRef("BoostSeconds");
		FRaceBonuses::Apply(Buggy, "NanaNitro", Pick, Draw);
		Expect(FMath::IsNearlyEqual(Buggy.Stats.FindRef("BoostSeconds"), 1.15f * BaseSeconds), "Race: Nana boost duration");
		Setup("Kevin");
		const FName Once = Pick;
		Setup("Kevin", 2);
		Expect(!Once.IsNone() && Pick == Once, "Race: Kevin must keep one bonus across tuning changes");
		Expect(FRaceBonuses::DriverText("DJCoconut") == TEXT("No race bonus"), "Race picker promises weapon bonuses");
		Expect(FRaceBonuses::DriverText("CaptainCrumbs").Contains(TEXT("item boxes")), "Race picker promises XP");
	}

	static void TestRaceControls()
	{
		{
			using namespace LegacyPad;
			Expect(Detect(0x054c,0x0ce6)==EPadStyle::PlayStation && Detect(0x054c,0x0df2)==EPadStyle::PlayStation &&
				Detect(0x057e,0x2009)==EPadStyle::Switch && Detect(0,0)==EPadStyle::Positions, "Pad families and unknown fallback");
			FReading R;
			R.Buttons = (1u<<1) | (1u<<9); R.Hat = 31500;
			R.X = -.84f; R.Z = .6f; R.Rz = -.7f; R.Rx = -1; R.Ry = .5f; R.bHasRx = R.bHasRy = R.bHasZ = R.bHasRz = true;
			const auto PS = Translate(R,EPadStyle::PlayStation);
			Expect(PS.DownNow[LegacyPad::FState::South] && !PS.DownNow[LegacyPad::FState::East] && PS.DownNow[LegacyPad::FState::Menu] &&
				PS.DownNow[LegacyPad::FState::Up] && PS.DownNow[LegacyPad::FState::Left] && PS.DownNow[LegacyPad::FState::StickLeft] &&
				FMath::IsNearlyEqual(PS.Axes[2], .6f) && FMath::IsNearlyEqual(PS.Axes[3], .7f) &&
				PS.Axes[5]==.75f && PS.Axes[4]==0.f && PS.DownNow[LegacyPad::FState::R2] && !PS.DownNow[LegacyPad::FState::L2],
				"DualSense cross, options, sticks, diagonal hat and analog trigger");
			// Circle goes back, Square is West, Triangle is North, and digital L2/R2 still work if analog Rx/Ry stay at rest.
			FReading Bt;
			Bt.Buttons = (1u<<2) | (1u<<0) | (1u<<3) | (1u<<6) | (1u<<7) | (1u<<8) | (1u<<10) | (1u<<11);
			Bt.Rx = -1.f; Bt.Ry = -1.f; Bt.bHasRx = Bt.bHasRy = true;
			const auto PSBt = Translate(Bt, EPadStyle::PlayStation);
			Expect(!PSBt.DownNow[LegacyPad::FState::South] && PSBt.DownNow[LegacyPad::FState::East] &&
				PSBt.DownNow[LegacyPad::FState::West] && PSBt.DownNow[LegacyPad::FState::North] &&
				PSBt.DownNow[LegacyPad::FState::View] && PSBt.DownNow[LegacyPad::FState::L3] && PSBt.DownNow[LegacyPad::FState::R3] &&
				PSBt.Axes[4]==1.f && PSBt.Axes[5]==1.f,
				"DualSense Bluetooth face buttons, sticks and digital trigger fallback");
			// PlayStation labels cover every face, shoulder, trigger and system button.
			const EPadStyle OldChoice = FGameSettings::PadChoice, OldActive = FGameSettings::ActiveStyle;
			FGameSettings::PadChoice = EPadStyle::Auto;
			FGameSettings::ActiveStyle = EPadStyle::PlayStation;
			Expect(FGameSettings::PadLabel(TEXT("A")) == TEXT("Cross") && FGameSettings::PadLabel(TEXT("B")) == TEXT("Circle") &&
				FGameSettings::PadLabel(TEXT("X")) == TEXT("Square") && FGameSettings::PadLabel(TEXT("Y")) == TEXT("Triangle") &&
				FGameSettings::PadLabel(TEXT("LB")) == TEXT("L1") && FGameSettings::PadLabel(TEXT("RB")) == TEXT("R1") &&
				FGameSettings::PadLabel(TEXT("LT")) == TEXT("L2") && FGameSettings::PadLabel(TEXT("RT")) == TEXT("R2") &&
				FGameSettings::PadLabel(TEXT("View")) == TEXT("Share") && FGameSettings::PadLabel(TEXT("Menu")) == TEXT("Options"),
				"PlayStation labels translate all face, shoulder, trigger and menu hints");
			FGameSettings::PadChoice = OldChoice;
			FGameSettings::ActiveStyle = OldActive;
			R.Buttons = 1u | (1u<<7); R.Hat = 65535;
			const auto Pro = Translate(R,EPadStyle::Switch);
			Expect(Pro.DownNow[LegacyPad::FState::South] && !Pro.DownNow[LegacyPad::FState::Up] && Pro.Axes[5]==1.f, "Switch B, hat released and digital trigger");
			const auto Idle = Translate(FReading(),EPadStyle::Positions);
			Expect(Idle.Axes[2]==0.f && Idle.Axes[5]==0.f && !Idle.DownNow[LegacyPad::FState::Up], "Absent axes do not steer or accelerate");
		}
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 816);
		if (!Round || !Car) return;
		FGameSettings& S = FGameSettings::Get();
		S.DefaultKeys();
		Expect(!FGameSettings::InRace(EAct::Item1) && !FGameSettings::InRace(EAct::Item2), "Race: defense item rows");
		Expect(FGameSettings::InRace(EAct::Camera), "Race: camera change is missing from Buttons");
		S.Bind(EAct::Camera, false, EKeys::E);
		S.Bind(EAct::Camera, true, EKeys::Gamepad_FaceButton_Top);
		Expect(S.KeyOf(EAct::Camera, false) == EKeys::C && S.KeyOf(EAct::Camera, true) == EKeys::Gamepad_DPad_Down, "Race: camera accepted reserved item controls");
		for (const FKey& K : { EKeys::LeftCommand, EKeys::RightCommand, EKeys::Escape, EKeys::MouseScrollUp, EKeys::F3 })
			S.Bind(EAct::Go, false, K);
		Expect(S.KeyOf(EAct::Go, false) == EKeys::W, "Race: gas accepted a system or reserved key");
		S.Bind(EAct::Boost, false, EKeys::E);
		Expect(S.KeyOf(EAct::Boost, false) == EKeys::LeftShift, "Race: boost took item key");
		S.Bind(EAct::Item2, false, EKeys::LeftShift);
		Expect(S.KeyOf(EAct::Boost, false) == EKeys::LeftShift, "Race: item key reached boost by swap");
		S.Bind(EAct::Item1, true, EKeys::Gamepad_FaceButton_Bottom);
		Expect(S.KeyOf(EAct::Boost, true) == EKeys::Gamepad_FaceButton_Bottom, "Race: LB reached boost by swap");
		FRaceSettings Menu;
		Menu.ListenFor = EAct::Item2;
		Menu.bListening = true;
		Menu.Heard(EKeys::LeftShift);
		Expect(Menu.bListening && !Menu.bAsking, "Race: menu offered a forbidden reverse swap");
		S.Bind(EAct::RaceItem,false,EKeys::K);
		S.Bind(EAct::RaceAgain,false,EKeys::J);
		S.Bind(EAct::Boost,false,EKeys::E);
		Expect(S.Uses(EAct::RaceItem,EKeys::K) && S.Uses(EAct::RaceAgain,EKeys::J) && S.Uses(EAct::Boost,EKeys::E) &&
			S.Uses(EAct::Item2,EKeys::LeftShift), "Race: moving the item frees E and swaps only the affected round action");
		S.Bind(EAct::Goal,false,EKeys::U);
		S.Bind(EAct::Accept,true,EKeys::Gamepad_FaceButton_Right);
		Expect(S.PageKey(EKeys::U,EButtonGroup::Towers) == EKeys::G && !S.PageKey(EKeys::G,EButtonGroup::Towers).IsValid() &&
			S.PageKey(EKeys::U) == EKeys::U, "Only the tower page handles the new goal shortcut");
		Expect(S.PageKey(EKeys::Gamepad_FaceButton_Right)==EKeys::Gamepad_FaceButton_Bottom && S.PageKey(EKeys::Escape)==EKeys::Escape,
			"Swapping confirm and back preserves escape");
		S.Bind(EAct::Item1,FGameSettings::Mouse,EKeys::RightMouseButton);
		Expect(S.Uses(EAct::Item2,EKeys::LeftMouseButton) && S.Uses(EAct::RaceItem,EKeys::LeftMouseButton), "Mouse swap leaked into race");
		S.Bind(EAct::Left,true,EKeys::Gamepad_RightX);
		Expect(S.RightSteer() && S.LookX()==EKeys::Gamepad_LeftX, "Steering and look use separate sticks");
		S.Reset(TEXT("Buttons"),W);
		ARaceController* PC = W->SpawnActor<ARaceController>();
		W->Player_ = PC;
		PC->PauseForPad();
		Expect(PC->IsStopped() && PC->LostPad(), "Race: no disconnect notice");
		SRaceScreens Panel;
		Panel.Construct(SRaceScreens::FArguments(), PC);
		Panel.Paused(true);
		FSlateWindowElementList Elements;
		FGeometry Geometry;
		Sign::FPainter Paint(Elements, Geometry, 0, true);
		Panel.Spots.Begin(); Panel.Pause(Paint); Panel.Spots.End();
		Panel.Step(FVector2f(0, 1));
		Expect(Panel.Spots.Is("Leave"), "Race: focused the restart confirmation");
		Panel.Press(EKeys::Gamepad_FaceButton_Right);
		Panel.Press(EKeys::Gamepad_FaceButton_Bottom);
		Expect(PC->IsStopped() && PC->LostPad(), "Race: cancelling then pressing A before repaint cannot restart the race");
		PC->bPadNow = true;
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, IE_DoubleClick, 1.f));
		Expect(!PC->UsingGamepad(), "Race: second mouse click ignored");
		PC->Stop(false);
		Expect(!PC->LostPad(), "Race: notice stuck after resuming");

		Menu.Open(PC);
		Menu.Turn(3);
		for (const float Width : { 1728.f, 1920.f, 2580.f, 3840.f })
		{
			FSlateWindowElementList Elements;
			FGeometry Geometry;
			Sign::FPainter Paint(Elements, Geometry, 0, false);
			Menu.Paint(Paint, Width, 1080.f, .016f);
			Expect(Menu.W - 774.f >= 1116.f && FMath::IsNearlyEqual(Menu.W * Menu.Fit, Width, .01f), "Race: preview overlaps controls or page exceeds screen");
			const FVector2f Counter = Menu.Spots.MiddleOf("Row_ctr");
			Menu.MouseMoved(Counter * Menu.Fit);
			Expect(Counter.X > 0.f && Menu.Spots.Is("Row_ctr"), "Race: mouse missed frame counter after scaling");
			const FVector2f Brightness = Menu.Spots.MiddleOf("Row_bright");
			Menu.MouseMoved(FVector2f(787.f, Brightness.Y) * Menu.Fit);
			Menu.Click();
			Expect(Menu.bDragging && S.Num("bright") == 100, "Race: slider click scaled twice");
			Menu.Input(EKeys::LeftMouseButton, IE_Released);
		}
		// A single frame can contain a key press and a click at the old cursor location.
		const int32 Mode = S.Num("mode");
		const FVector2f Reset = Menu.Spots.MiddleOf("Reset");
		Menu.MouseMoved(Menu.Spots.MiddleOf("Row_mode") * Menu.Fit);
		Menu.Input(EKeys::Enter, IE_Pressed);
		Expect(Reset.X > 0.f && Menu.bAsking && S.Num("mode") != Mode, "race display preview started");
		Menu.MouseMoved(Reset * Menu.Fit);
		Menu.Input(EKeys::LeftMouseButton, IE_Pressed);
		Menu.Tick(11.);
		Expect(!Menu.bAsking && S.Num("mode") == Mode, "a stale Reset cannot replace the timed display rollback");
		Menu.Close();

		Menu.Open(PC);
		Menu.Turn(3);
		Menu.Paint(Paint, 1920.f, 1080.f, .016f);
		const int32 CounterBefore = S.Num("ctr");
		Menu.MouseMoved(Menu.Spots.MiddleOf("Row_ctr"));
		Menu.Input(EKeys::E, IE_Pressed);
		Menu.Input(EKeys::LeftMouseButton, IE_Pressed);
		Expect(Menu.Page == 4 && S.Num("ctr") == CounterBefore, "race tab change retires the previous settings");
		Menu.Close();
		PC->Possess(Car);
		const int32 Original = S.Num("calm");
		const auto Drive = [&]
		{
			Car->State.Velocity = FVector(9000, 0, 0);
			Car->State.bBoosting = true;
			for (int32 i = 0; i < 60; ++i) FRaceFeel::Update(*Car, Car->RaceNow, 1.f / 60.f);
		};
		S.Set("calm", 0, W, false);
		Drive();
		Expect(Car->RaceNow.Blur > 0.f && FRaceFeel::LinesNow(*Car) > 0.f, "Race: full motion has no blur or speed lines");
		S.Set("calm", 1, W, false);
		Drive();
		Expect(Car->RaceNow.Blur == 0.f && !FRaceFeel::bAskedBlur && FRaceFeel::LinesNow(*Car) == 0.f, "Race: Calm still asks for motion blur or shows speed lines");
		S.Set("calm", Original, W, false);
		FRaceFeel::GiveBack();
	}

	/** Shared gamepad rumble across rounds & races, F1 tuning, DualSense USB HID report format, and guaranteed motor stop. */
	static void TestPadRumble()
	{
		// 1. DualSense USB vs Bluetooth detection and HID output report 0x02 format.
		Expect(LegacyPad::IsDualSense(0x054c, 0x0ce6) && LegacyPad::IsDualSense(0x054c, 0x0df2), "recognizes DualSense and DualSense Edge");
		Expect(!LegacyPad::IsDualSense(0x054c, 0x09cc) && !LegacyPad::IsDualSense(0x057e, 0x2009), "does not send DualSense reports to DS4 or Switch Pro");
		Expect(!LegacyPad::IsBluetoothHidPath(TEXT("\\\\?\\hid#vid_054c&pid_0ce6&mi_03#8&1234&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}")), "USB DualSense path is allowed for HID rumble");
		Expect(LegacyPad::IsBluetoothHidPath(TEXT("\\\\?\\hid#{00001124-0000-1000-8000-00805f9b34fb}_vid&0002054c_pid&0ce6#9&abc")), "Bluetooth HID service GUID path is rejected for HID rumble");
		Expect(LegacyPad::IsBluetoothHidPath(TEXT("\\\\?\\hid#bth_vid&0002054c_pid&0ce6")), "Bluetooth bth path is rejected for HID rumble");
		uint8 Report[64];
		FMemory::Memset(Report, 0xAA, sizeof(Report));
		Expect(LegacyPad::BuildDualSenseUsbRumble(Report, 48, 0.5f, 1.0f) == 48, "48-byte USB report builds cleanly");
		Expect(Report[0] == 0x02 && Report[1] == 0x03 && Report[2] == 0x00 && Report[3] == 255 && Report[4] == 128, "USB report bytes match hid-playstation layout");
		bool bZeroTail = true;
		for (int32 i = 5; i < 48; ++i) bZeroTail &= Report[i] == 0;
		Expect(bZeroTail, "remaining USB report bytes stay zero (LEDs/triggers untouched)");
		Expect(LegacyPad::BuildDualSenseUsbRumble(Report, 64, 0.f, 0.f) == 64 && Report[3] == 0 && Report[4] == 0, "64-byte zero-motor stop report zeroes both actuators");
		Expect(LegacyPad::BuildDualSenseUsbRumble(Report, 78, 1.f, 1.f) == 0 && LegacyPad::BuildDualSenseUsbRumble(Report, 32, 1.f, 1.f) == 0, "rejects Bluetooth (78) and invalid buffer lengths");
		LegacyPad::bBluetoothDualSense = true; LegacyPad::bUsbDualSenseRumble = false;
		Expect(LegacyPad::NeedsCableForRumble(), "Bluetooth DualSense reports cable-needed note");
		LegacyPad::bUsbDualSenseRumble = true;
		Expect(!LegacyPad::NeedsCableForRumble(), "USB DualSense does not show cable-needed note");
		LegacyPad::bBluetoothDualSense = LegacyPad::bUsbDualSenseRumble = false;

		// 2. Round events, F1 strength lines, Vibration setting, non-constant boost, and stop on pause/over.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 822);
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		Expect(PC != nullptr, "Round controller exists");
		if (!PC) return;
		if (!PC->Panel) PC->Panel = MakeShared<SRoundScreens>();
		if (!PC->Panel->Owner.IsValid()) PC->Panel->Construct(SRoundScreens::FArguments(), PC);
		PC->Panel->Round = Round;
		FApp::Delta_ = 1.f / 60.f;
		const float OldVib = FGameSettings::Live.Vibration;
		FGameSettings::Live.Vibration = 0.7f;
		PadRumble::ResetState();
		PC->bPadNow = false;
		PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Hit);
		Expect(PadRumble::State().Pulses == 0, "keyboard/mouse never rumbles");
		PC->bPadNow = true;
		FGameSettings::Live.Vibration = 0.f;
		PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Hit);
		Expect(PadRumble::State().Pulses == 0, "Vibration=0% silences rumble");
		FGameSettings::Live.Vibration = 0.8f;

		// F1 strength line scales live.
		const float OldHitStrength = PadRumble::Strength(PadRumble::EKind::Hit);
		PadRumble::SetStrength(PadRumble::EKind::Hit, 0.f);
		PadRumble::Pulse(PC, true, PadRumble::EKind::Hit);
		Expect(PadRumble::State().Pulses == 0, "F1 Hit strength 0% silences hit rumble");
		PadRumble::SetStrength(PadRumble::EKind::Hit, OldHitStrength);

		// Round landing, hit, wreck, and non-constant boost kick.
		FBuggyLanding Hard; Hard.Impact = 12.f;
		Car->OnLanded.Broadcast(Hard, 0.f);
		Expect(PadRumble::State().Pulses == 1 && PadRumble::State().LastKind == PadRumble::EKind::Landing && PadRumble::State().bActive, "hard landing rumbles in round");
		PadRumble::Tick(0.25f);
		Expect(!PadRumble::State().bActive, "rumble expires automatically after its short pulse");

		PC->SeenHit = Round->News.CarHit;
		Round->News.CarHit += 1.0;
		PC->PlayerTick(1.f / 60.f);
		Expect(PadRumble::State().LastKind == PadRumble::EKind::Hit && PadRumble::State().bActive, "car hit rumbles in round");

		// Pausing / building immediately stops motors.
		const int32 StopsBefore = PadRumble::State().Stops;
		Round->SetBuilding(true);
		PC->PlayerTick(1.f / 60.f);
		Expect(!PadRumble::State().bActive && PadRumble::State().Stops > StopsBefore, "entering build/pause stops rumble motors immediately");
		Round->SetBuilding(false);
		PC->PlayerTick(1.f / 60.f);

		// Boost fires once on leading edge and stays soft, never constant while held.
		const int32 BeforeBoost = PadRumble::State().Pulses;
		Car->State.bBoosting = true;
		PC->PlayerTick(1.f / 60.f);
		Expect(PadRumble::State().Pulses == BeforeBoost + 1 && PadRumble::State().LastKind == PadRumble::EKind::Boost && PadRumble::State().LastLevel < 0.25f, "boost kick pulses softly once on start");
		for (int32 i = 0; i < 30; ++i) PC->PlayerTick(1.f / 60.f);
		Expect(PadRumble::State().Pulses == BeforeBoost + 1 && !PadRumble::State().bActive, "holding boost never rumbles constantly");
		Car->State.bBoosting = false;

		// Hard wall crash triggers Crash rumble; ReleaseControls stops it.
		Car->State.Velocity = FVector(1000.f, 0.f, 0.f);
		Car->WallRumbleAt = -10.f;
		FHitResult WallHit; WallHit.ImpactNormal = FVector(-1.f, 0.f, 0.f); WallHit.ImpactPoint = Car->GetActorLocation() + FVector(100.f, 0.f, 0.f);
		Car->HitBody(nullptr, nullptr, nullptr, FVector::ZeroVector, WallHit);
		Expect(PadRumble::State().LastKind == PadRumble::EKind::Crash && PadRumble::State().bActive, "hard wall crash triggers Crash rumble");
		PC->ReleaseControls();
		Expect(!PadRumble::State().bActive, "ReleaseControls stops rumble motors");

		// 3. Race settings show Vibration, and race events (landing, hit, item hit, wipeout, boost, stop on pause/again/leave) all work.
		FRaceSettings RaceMenu;
		RaceMenu.Page = 1;
		bool bHasVibRow = false;
		for (const FSettingRow* R : RaceMenu.Shown()) if (R && R->Key == "vib") bHasVibRow = true;
		Expect(bHasVibRow, "Race settings Driving page shows Vibration");

		PC->bPadNow = false;
		ARaceController* RC = W->SpawnActor<ARaceController>();
		if (!RC->Panel) RC->Panel = MakeShared<SRaceScreens>();
		if (!RC->Panel->Owner.IsValid()) RC->Panel->Construct(SRaceScreens::FArguments(), RC);
		RC->Possess(Car);
		RC->bPadNow = true;
		RC->BindCarRumble();
		PadRumble::ResetState();
		Car->OnLanded.Broadcast(Hard, 0.f);
		Expect(PadRumble::State().Pulses == 1 && PadRumble::State().LastKind == PadRumble::EKind::Landing && PadRumble::State().bActive, "hard landing rumbles in race");
		RC->Stop(true);
		Expect(!PadRumble::State().bActive, "pausing a race stops rumble motors");
		RC->Stop(false);

		// Race hit, item hit, and wipeout through ARaceDirector.
		ARaceDirector* Dir = W->SpawnActor<ARaceDirector>();
		ARaceTrack* Track = W->SpawnActor<ARaceTrack>();
		Track->Length = 1000.f;
		Track->Grid.Add(FTransform(Car->GetActorLocation()));
		Dir->Track = Track;
		Dir->Phase = ERacePhase::Race;
		FRacer& P = Dir->Racers.AddDefaulted_GetRef();
		P.Id = 0; P.bPlayer = true; P.Car = Car; P.MostHealth = 100.f; P.Health = 100.f;
		P.Spot.Dir = FVector::ForwardVector; P.Spot.Right = FVector::RightVector;
		Dir->PlayerId = 0;
		Dir->bFirstHitTaken = true;
		int32 Victims = 0;
		PadRumble::ResetState();
		Expect(Dir->Hit(P, -1, 15.f, FVector(200.f, 0.f, 0.f), 0.f, "Ram", Victims), "race ram hit applies to player");
		Expect(PadRumble::State().LastKind == PadRumble::EKind::Hit && PadRumble::State().bActive, "race ram hit pulses Hit rumble");
		P.Mercy = 0.f;
		Expect(Dir->Hit(P, -1, 15.f, FVector(200.f, 0.f, 0.f), 0.f, "Balloon", Victims), "race item hit applies to player");
		Expect(PadRumble::State().LastKind == PadRumble::EKind::ItemHit && PadRumble::State().bActive, "race item hit pulses ItemHit rumble");
		P.Mercy = 0.f;
		Expect(Dir->Hit(P, -1, 200.f, FVector(200.f, 0.f, 0.f), 0.f, "Ram", Victims), "lethal hit triggers wipeout");
		Expect(PadRumble::State().LastKind == PadRumble::EKind::Crash && PadRumble::State().bActive, "race wipeout pulses Crash rumble");
		RC->Again();
		Expect(!PadRumble::State().bActive, "restarting a race stops rumble motors");

		// Race again while the camera still flies over the grid: the flight held the countdown until it was over.
		ARaceFlight* Flight = W->SpawnActor<ARaceFlight>();
		Flight->Race = Dir;
		Flight->Flight = ARaceFlight::EFlight::Grid;
		Dir->SetActorTickEnabled(false);
		RC->Again();
		Expect(!ARaceFlight::OverGrid(W) && Dir->IsActorTickEnabled(), "race again ends the flight over the grid");
		Flight->Destroy();

		// Race boost leading edge pulses softly once.
		PadRumble::ResetState();
		Car->State.bBoosting = true;
		RC->bStopped = false; RC->Resume = 0.f; RC->bBoostWas = false; RC->BoostRumbleRest = 0.f;
		RC->PlayerTick(1.f / 60.f);
		Expect(PadRumble::State().Pulses == 1 && PadRumble::State().LastKind == PadRumble::EKind::Boost && PadRumble::State().LastLevel < 0.25f, "race boost pulses softly on start");
		RC->PlayerTick(1.f / 60.f);
		Expect(PadRumble::State().Pulses == 1, "holding race boost does not re-trigger rumble");
		RC->PauseForPad();
		Expect(!PadRumble::State().bActive, "disconnecting gamepad in race stops rumble motors");

		Car->State.bBoosting = false;
		FGameSettings::Live.Vibration = OldVib;
		PadRumble::ResetState();
	}

	static void TestMenusGamepadAndBuild()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 821);
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		Expect(PC != nullptr, "Round controller available");
		if (!PC) return;
		if (!PC->Menus) PC->Menus = MakeShared<SMenuScreens>();
		if (!PC->Menus->Owner.IsValid()) PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		if (!PC->Panel) PC->Panel = MakeShared<SRoundScreens>();
		if (!PC->Panel->Owner.IsValid()) PC->Panel->Construct(SRoundScreens::FArguments(), PC);
		PC->Menus->Round = Round;
		PC->Panel->Round = Round;

		// 1. Build mode must not stay stuck in mouse mode when switching to a gamepad.
		Round->SetBuilding(true);
		PC->Panel->Opened();
		PC->Panel->MouseMoved(FVector2f(400.f, 400.f));
		Expect(PC->Panel->bMouse, "mouse move enters mouse mode in build view");
		Round->SetBuilding(false);
		PC->bPadNow = true;
		Round->SetBuilding(true);
		PC->Panel->Opened();
		Expect(!PC->Panel->bMouse, "reopening build view clears stale mouse mode");
		PC->Panel->MouseMoved(FVector2f(400.f, 400.f));
		PC->Panel->Pan(FVector2f(0.8f, 0.f), true);
		Expect(!PC->Panel->bMouse && PC->Panel->bCentre, "right stick pan clears mouse mode and enables center aim");
		PC->Panel->MouseMoved(FVector2f(400.f, 400.f));
		PC->Panel->Press(EKeys::Gamepad_RightShoulder);
		Expect(!PC->Panel->bMouse, "gamepad button press clears mouse mode in build view");

		// 2. Disconnect / focus loss must clear held build modifiers (Share / Shift / repeat key).
		PC->Panel->Press(EKeys::Gamepad_Special_Left);
		PC->Panel->RepeatKey = EKeys::One;
		Expect(PC->Panel->bViewHeld && PC->Panel->bExtendSelection, "holding Share enables build modifier shortcuts");
		PC->ReleaseControls();
		Expect(!PC->Panel->bViewHeld && !PC->Panel->bExtendSelection && !PC->Panel->RepeatKey.IsValid(), "ReleaseControls clears held build modifiers");
		Round->SetBuilding(false);

		// 3. Remapping Honk off Triangle/Y must not break the Build shortcut on the Pause menu.
		FGameSettings& S = FGameSettings::Get();
		S.DefaultKeys();
		S.Bind(EAct::Honk, true, EKeys::Gamepad_LeftThumbstick);
		Expect(S.Uses(EAct::Build, EKeys::Gamepad_FaceButton_Top), "Build remains on Triangle/Y");
		PC->Menus->Open(EMenu::Pause);
		PC->Menus->Press(EKeys::Gamepad_FaceButton_Top, false);
		Expect(!PC->Menus->IsOpen() && Round->IsBuilding(), "Pause Build shortcut still works after remapping Honk");
		Round->SetBuilding(false);
		S.DefaultKeys();

		// 4. Endless Swap ignores non-Left-Stick axes and waits for Left Stick to return to neutral before stepping.
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		Round->WaveNow = 31;
		TSharedRef<SEndlessScreen> Swap = MakeShared<SEndlessScreen>();
		Swap->Construct(SEndlessScreen::FArguments(), PC);
		Swap->Open(true);
		Expect(Swap->IsOpen(), "Endless Swap opened");
		Swap->Spots.Begin();
		Swap->Spots.Add({ "SlotA", { 100.f, 200.f }, { 180.f, 180.f }, {} });
		Swap->Spots.Add({ "SlotB", { 320.f, 200.f }, { 180.f, 180.f }, {} });
		Swap->Spots.End();
		Swap->Spots.Focus("SlotA");
		Expect(!Swap->Stick(EKeys::Gamepad_RightTriggerAxis, 0.f) && !Swap->Stick(EKeys::Gamepad_RightX, 0.8f), "Endless Swap does not swallow triggers or right stick");
		Expect(Swap->Stick(EKeys::Gamepad_LeftX, 0.9f), "Endless Swap reads left stick X");
		FGeometry Geo;
		Swap->Tick(Geo, 1.0, 1.f / 60.f);
		Expect(Swap->Spots.Is("SlotA"), "held driving stick does not step Endless Swap focus before neutral");
		Swap->Stick(EKeys::Gamepad_LeftX, 0.f);
		Swap->Tick(Geo, 1.05, 1.f / 60.f);
		Swap->Stick(EKeys::Gamepad_LeftX, 0.9f);
		Swap->Tick(Geo, 1.1, 1.f / 60.f);
		Expect(Swap->Spots.Is("SlotB"), "deliberate stick push after neutral moves Endless Swap focus");
		Swap->Open(false);
		Round->bEndless = false;

		// 5. Dam finale win postcard frees and shows the mouse cursor instead of fighting GameOnly mode.
		ADamFinale* Finale = W->SpawnActor<ADamFinale>();
		Finale->Now = EFinaleAct::Win;
		Finale->CardAt = 0.f;
		Finale->EndT = 100.f;
		PC->bPadNow = false;
		PC->bShowMouseCursor = false;
		PC->bMouseInMenus = false;
		PC->PlayerTick(1.f / 60.f);
		Expect(PC->bShowMouseCursor && PC->bMouseInMenus, "Dam win postcard frees and shows the mouse cursor");
		PC->bPadNow = true;
		PC->PlayerTick(1.f / 60.f);
		Expect(!PC->bShowMouseCursor && PC->bMouseInMenus, "Dam win postcard hides cursor on gamepad while keeping UI input mode");
		Finale->Now = EFinaleAct::None;
		Finale->Destroy();

		// 6. Race Pause / Result confirms with SpaceBar, and "How to race" lists RB/R1 (and X if Look behind moves off X) for drifting.
		S.DefaultKeys();
		const TArray<FString> DefaultDrifts = SRaceScreens::DriftPadLabels();
		Expect(DefaultDrifts.Contains(TEXT("RB")) && !DefaultDrifts.Contains(TEXT("X")), "How to race shows RB/R1 drift by default while X belongs to Look behind");
		S.Bind(EAct::Behind, true, EKeys::Gamepad_LeftThumbstick);
		Expect(SRaceScreens::DriftPadLabels().Contains(TEXT("X")), "How to race adds X/Square drift once Look behind is moved off it");
		S.Bind(EAct::RaceAlt, true, EKeys::Gamepad_RightShoulder);
		Expect(!SRaceScreens::DriftPadLabels().Contains(TEXT("RB")), "How to race hides RB/R1 drift once another race action takes RB/R1");
		S.DefaultKeys();
		TSharedRef<SRaceScreens> RaceUi = MakeShared<SRaceScreens>();
		bool bSpaceActed = false;
		RaceUi->Spots.Begin();
		RaceUi->Spots.Add({ "Resume", { 100.f, 100.f }, { 200.f, 80.f }, [&] { bSpaceActed = true; } });
		RaceUi->Spots.End();
		RaceUi->Spots.Focus("Resume");
		Expect(RaceUi->Press(EKeys::SpaceBar) && bSpaceActed, "SpaceBar confirms focused button on Race Pause / Result");

		// 7. LegacyPad hotplug scan retries at 0, 0.5, 1.5, and 4 s while no pad is found, then stays quiet.
		LegacyPad::FScanRetry Retry;
		Expect(!Retry.Pending() && !Retry.Consume(10.0), "retry starts idle");
		Retry.Arm(10.0);
		Expect(Retry.Consume(10.0), "immediate scan on device change");
		Expect(!Retry.Consume(10.4), "no scan before 0.5 s");
		Expect(Retry.Consume(10.5), "first retry at 0.5 s");
		Expect(!Retry.Consume(11.4), "no scan before 1.5 s");
		Expect(Retry.Consume(11.5), "second retry at 1.5 s");
		Expect(!Retry.Consume(13.9), "no scan before 4.0 s");
		Expect(Retry.Consume(14.0), "third retry at 4.0 s");
		Expect(!Retry.Pending() && !Retry.Consume(20.0), "quiet after final retry");
		Retry.Arm(20.0);
		Expect(Retry.Consume(20.0), "re-armed immediate scan");
		Retry.Clear();
		Expect(!Retry.Pending() && !Retry.Consume(21.0), "finding a pad cancels further retries");
	}

	/** A boss between the car and the camera: what counts as his body, and that he is solid, then gone when nothing helps, and back again, but never dots for long. */
	static void TestBossInTheWay()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 820);
		if (!Round || !Car) return;
		FSeeCar::FBody Van;
		Van.Long = 640.f; Van.Wide = 330.f; Van.Tall = 700.f; Van.Way = FVector2f(0.f, 1.f); // across
		const FVector Aim(1000, 0, 120), Low(-700, 0, 600), High(300, 0, 1300);
		const float Free = FSeeCar::FreeOf(Van, Aim, Low, 0.f);
		Expect(FMath::IsNearlyEqual(Free, 670.f / 1700.f, .01f), "Boss in the way: the free part of the way is wrong");
		Expect(FSeeCar::FreeOf(Van, Aim, High, 0.f) == 1.f && FSeeCar::FreeOf(Van, Aim, FVector(1000, 900, 600), 0.f) == 1.f, "Boss in the way: over or beside him counts as blocked");
		FSurfer& S = Round->Crowd()->Spawn("SurfVan", 0, 60.f, 0.f, 1.f, 1.f);
		S.Yaw = 90.f;
		const FSeeCar::FView View = FSeeCar::From(Low, Aim, 158.f, true), Clear = FSeeCar::From(FVector(1000, 900, 600), Aim, 158.f, true);
		const auto Step = [&](const FSeeCar::FView& V, float Seconds) { float Is = 1.f; for (int32 i = 0; i < FMath::RoundToInt(Seconds * 60.f); ++i) Is = FSeeCar::Keep(V, S, FVector::ZeroVector, 2.f, 1.f / 60.f); return Is; };
		Expect(Step(View, .5f) == 1.f, "Boss in the way: he fades before the camera had time to rise");
		Expect(Step(View, .6f) == 0.f, "Boss in the way: he stays between the car and the camera");
		Expect(Step(Clear, 1.6f) == 1.f, "Boss in the way: he doesn't come back");
		// His size comes from his model, and what sticks out on one side counts on that side only.
		FBox Box(ForceInit); Box += FVector(-200, -100, 0); Box += FVector(600, 100, 500);
		FSeeCar::Learn("SurfVan", Box);
		const FSeeCar::FBody Is = FSeeCar::BodyOf(S);
		Expect(FMath::IsNearlyEqual(Is.Long, 400.f * FSeeCar::BodyShare * S.Size, 1.f) && FMath::IsNearlyEqual(Is.Tall, 500.f * FSeeCar::BodyShare * S.Size, 1.f) && FMath::IsNearlyEqual(float(Is.At.Y - S.Pos.Y), 200.f * FSeeCar::BodyShare * S.Size, 1.f), "Boss in the way: his body isn't where his model is");
	}

	/** Whoever stands between the lens and the car gets small, nobody else does, and nobody at the edge flickers. */
	static void TestSeeCar()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 819);
		if (!Round || !Car) return;
		const FVector Eye(-1040, 0, 580), Middle(0, 0, 50);
		const FSeeCar::FView View = FSeeCar::From(Eye, Middle, 158.f, true), Back = FSeeCar::From(Eye, Middle, 158.f, false);
		const auto Hides = [](const FSeeCar::FView& V, double X, double Y, double Z = 0.) { return FSeeCar::Hides(V, FVector(X, Y, Z), 55.f, 300.f); };
		Expect(Hides(View, -400, 0) && Hides(View, -250, 90), "See the car: somebody between the lens and the car counts as clear");
		Expect(!Hides(View, 0, 300) && !Hides(View, 250, 0) && !Hides(View, 600, 60), "See the car: somebody beside or ahead of the car gets small");
		Expect(!Hides(View, -400, 400) && !Hides(View, -900, 0) && !Hides(View, -1400, 0), "See the car: somebody who hides nothing gets small");
		Expect(Hides(View, -1040, 0, 300) && Hides(Back, -1040, 0, 300), "See the car: somebody right in front of the lens stays");
		Expect(!Hides(Back, -400, 0), "See the car: somebody gets small although the car isn't in the picture");

		FSurfer& S = Round->Crowd()->Spawn("Surfer", 0, 60.f, 0.f, 1.f, 1.f);
		const FVector In(-400, 0, 0), Out(-400, 600, 0);
		const auto Step = [&](const FVector& At) { return FSeeCar::Keep(View, S, At, 1.f, 1.f / 60.f); };
		Expect(Step(Out) == 1.f, "See the car: a clear surfer isn't drawn in full");
		for (int32 i = 0; i < 30; ++i) Step(In);
		Expect(FMath::IsNearlyEqual(S.ViewSize, FSeeCar::Small, .02f), "See the car: half a second isn't enough to get out of the way");
		float Most = 0.f;
		for (int32 i = 0; i < 120; ++i) Most = FMath::Max(Most, Step(i % 12 ? Out : In));
		Expect(Most < FSeeCar::Small + .05f, "See the car: somebody at the edge of the way flickers");
		for (int32 i = 0; i < 150; ++i) Step(Out);
		Expect(S.ViewSize == 1.f, "See the car: a surfer never gets his whole size back");
		for (int32 i = 0; i < 30; ++i) Step(In);
		for (int32 i = 0; i < 150; ++i) FSeeCar::Keep(FSeeCar::FView(), S, In, 1.f, 1.f / 60.f);
		Expect(S.ViewSize == 1.f, "See the car: another camera leaves somebody small");
	}

	/** Looking behind: at once there and at once back, with the car behind the lens, over free look, and with the steering as always. */
	/** What rivals ahead give back after a mistake, and that the last part of a race takes as long on a long track as on a short one. */
	static void TestRivalsAndMistakes()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 819);
		if (!W || !Car) { Failures.push_back("Rivals: no car"); return; }
		ARaceTrack* Road = W->SpawnActor<ARaceTrack>();
		const float Mistake = FRaceData::Get().Rule("MistakeMost"), Frame = 1.f / 60.f;
		// How many metres the rivals ahead give back after the player stood still for so long, at 15 m/s before and after.
		const auto Back = [&](float Stands)
		{
			FRaceHunt Hunt; Hunt.Reset(18.f, 18.f);
			TArray<FRacer> All; FRacer& Me = All.AddDefaulted_GetRef();
			Me.bPlayer = true; Me.Car = Car; Me.Spot.Dir = FVector::ForwardVector; Me.Spot.S = 300.f;
			Road->Length = 3000.f;
			float Given = 0.f;
			for (float T = 0.f; T < 30.f + Stands + 40.f; T += Frame)
			{
				const bool bStands = T >= 30.f && T < 30.f + Stands;
				Me.Vel = FVector::ForwardVector * (bStands ? 0. : 1500.);
				Hunt.Step(All, *Road, 0, T, Frame, 0.f, 1.f);
				Given += (Hunt.GetNormal() - Hunt.GetPace()) * Frame;
			}
			return Given;
		};
		const float Crash = Back(3.f), Long = Back(25.f), Most = 15.f * Mistake;
		Expect(Back(0.f) < 0.5f, "Rivals: they wait for somebody who drives cleanly");
		Expect(Crash > 10.f && Crash < 45.f, "Rivals: a crash of 3 seconds has to give something back, but less than it cost");
		Expect(Long < Most * 1.1f, "Rivals: standing still for 25 seconds gives back more than one crash");
		// Every upgrade helps a little, and one that isn't there doesn't.
		float Before = 1.0001f;
		for (int32 Has = 0; Has <= 40; ++Has)
		{
			FRaceHunt Hunt; Hunt.Reset(18.f, 18.f, Has / 40.f);
			Expect(Hunt.Copied() < Before && Hunt.Copied() > 0.5f, "Rivals: an upgrade doesn't help against them");
			if (Has == 0) Expect(FMath::IsNearlyEqual(Hunt.Copied(), 1.f), "Rivals: a new car already gets something for upgrades");
			Before = Hunt.Copied();
		}
		// With attacks and items over so many seconds before the finish, however long the road.
		FRaceHunt Hunt; Hunt.Reset(18.f, 18.f);
		const float Peace = Hunt.PeaceMetres() / FMath::Max(Hunt.GetNormal(), 1.f);
		Expect(FMath::IsNearlyEqual(Peace, FRaceData::Get().Rule("LastPeace"), 0.1f), "Rivals: the peace before the finish isn't in seconds");
		// A sprint is earned on the road. It never gives a chaser the leader's speed.
		ARaceRival* Rival = W->SpawnActor<ARaceRival>();
		FRaceData& Data = FRaceData::Get();
		const float Usual = Data.Rule("SprintMetres");
		Road->Length = 4200.f;
		const auto Speed = [&](float Left, float Gap, float Sprint, bool bHit = false)
		{
			Data.TryRule("SprintMetres", Sprint);
			Hunt.Reset(22.f, 18.f, 1.f);
			Hunt.bWonCourse = true;
			TArray<FRacer> All;
			All.SetNum(2);
			FRacer& Me = All[0]; FRacer& Them = All[1];
			Me.Id = 0; Me.bPlayer = true; Me.Car = Car; Me.Spot.Dir = FVector::ForwardVector;
			Me.Spot.S = Road->Length - Left - Gap; Me.Vel = FVector(1800, 0, 0);
			Them.Id = 1; Them.Rival = Rival; Them.Spot.Dir = FVector::ForwardVector;
			Them.Spot.S = Road->Length - Left; Them.CarTop = 22.f; Them.CarBoost = 30.f;
			Them.Shaken = bHit ? 2.f : 0.f;
			Hunt.Step(All, *Road, 0, 20.f, Frame, 0.f, .6f);
			return TPair<float, float>(Them.Top, Them.BoostTop);
		};
		const auto Leading = Speed(225.f, 30.f, 225.f);
		Expect(Leading.Key == 22.f && Leading.Value == 30.f, "a leader can use the whole engine and boost from the sprint line");
		Expect(Speed(100.f, 30.f, 0.f).Key < Leading.Key, "zero restores the previous finish");
		Expect(Speed(100.f, -10.f, 225.f).Key <= Speed(100.f, -10.f, 0.f).Key, "the sprint must not help somebody behind");
		Expect(Speed(325.f, 30.f, 225.f).Key < Speed(325.f, 30.f, 0.f).Key, "drivers have a chance to make a pass before the sprint");
		Expect(Speed(1600.f, 30.f, 225.f).Key == Speed(1600.f, 30.f, 0.f).Key, "the early race stays unchanged");
		Expect(Speed(100.f, 30.f, 225.f, true).Key < Leading.Key, "a ram still slows a sprinting rival");
		Road->Lips.Add(4120.f); Road->Gaps.Add(12.f);
		const auto Jump = Speed(100.f, 30.f, 225.f);
		Expect(Jump.Key == 22.f && Jump.Value == Jump.Key, "sprint boost stays off on a jump's run-up");
		Data.TryRule("SprintMetres", Usual);
		Rival->Destroy();
		Road->Destroy();
	}

	/** The bumper car bounces off everything. A rival drives too, so off one ahead of it only the difference in speed comes back, or a touch would throw it backwards. */
	static void TestBumperCarAndRivals()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 820);
		if (!W || !Car) { Failures.push_back("Bumper car: no car"); return; }
		Car->DriveThis("BumperCar");
		for (int32 i = 0; i < 10; ++i) W->Step(1.f / 60.f);
		ARaceRival* Rival = W->SpawnActor<ARaceRival>();
		const auto After = [&](const AActor* Off, float Mine, float Theirs)
		{
			Car->BounceRest = 0.f; Car->bHeld = false;
			Car->State.Velocity = FVector(Mine * 100.f, 0, 0); Rival->State.Velocity = FVector(Theirs * 100.f, 0, 0);
			Car->Hull->SetPhysicsLinearVelocity(Car->State.Velocity);
			const bool bBounced = Car->Bounce(FVector(-1, 0, 0), Off);
			return TPair<bool, float>(bBounced, float(Car->Hull->GetPhysicsLinearVelocity().X) * 0.01f);
		};
		const auto Wall = After(nullptr, 20.f, 0.f);
		Expect(Wall.Key && FMath::IsNearlyEqual(Wall.Value, -18.f, .01f), "Bumper car: a wall has to throw it back");
		const auto Slower = After(Rival, 20.f, 14.f);
		Expect(Slower.Key && FMath::IsNearlyEqual(Slower.Value, 12.2f, .01f), "Bumper car: expected a 1.8 m/s rebound from a 6 m/s closing speed, got " + std::to_string(Slower.Value));
		Expect(!After(Rival, 20.f, 19.f).Key, "Bumper car: it bounces off a rival that is as fast as it is");
		Rival->Destroy();
		// More grip right after a landing, for a car that has it. It fades out, and nobody has any in a round.
		UBuggyTuning& T = *NewObject<UBuggyTuning>(); FBuggySim Sim;
		T.SideGrip = 20.f;
		Sim.SinceLanding = 0.f;
		Expect(FMath::IsNearlyEqual(Sim.GripNow(T), 20.f), "Landing grip: a car has it without asking for it");
		T.LandingGrip = 1.f; T.LandingGripSeconds = 2.f;
		Expect(FMath::IsNearlyEqual(Sim.GripNow(T), 40.f), "Landing grip: it isn't there at the landing");
		Sim.SinceLanding = 1.f; Expect(FMath::IsNearlyEqual(Sim.GripNow(T), 30.f), "Landing grip: it doesn't fade");
		Sim.SinceLanding = 3.f; Expect(FMath::IsNearlyEqual(Sim.GripNow(T), 20.f), "Landing grip: it never ends");
		Expect(Car->Tuning().LandingGrip == 0.f, "Landing grip: a round has it");
	}

	static void TestLookBehind()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 818);
		APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
		if (!Round || !Car || !PC) { Failures.push_back("Look behind: no round, car or player"); return; }
		FGameSettings& S = FGameSettings::Get();
		S.DefaultKeys();
		S.Set("cam", 1, W, false);
		for (int32 i = 0; i < 60; ++i) W->Step(1.f / 60.f);
		const auto Send = [&](const FKey& K, bool bDown) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
		const auto Ahead = [&] { return float(Car->CameraPlace().GetUnitAxis(EAxis::X).GetSafeNormal2D() | Car->GetActorForwardVector().GetSafeNormal2D()); };
		Expect(Ahead() > .9f, "Look behind: the camera doesn't start behind the car");
		for (const FKey& K : { EKeys::X, EKeys::MiddleMouseButton, EKeys::Gamepad_FaceButton_Left })
		{
			Send(K, true);
			for (int32 i = 0; i < 2; ++i) W->Step(1.f / 60.f);
			const FTransform Lens = Car->CameraPlace();
			Expect(Car->View.IsBehind() && Ahead() < -.9f, "Look behind: not at once");
			Expect(((Car->GetActorLocation() - Lens.GetLocation()) | Lens.GetUnitAxis(EAxis::X)) < 0., "Look behind: the car is in the picture");
			Send(K, false);
			for (int32 i = 0; i < 2; ++i) W->Step(1.f / 60.f);
			Expect(!Car->View.IsBehind() && Ahead() > .9f, "Look behind: not back at once");
		}
		Expect(FMath::IsNearlyZero(Car->GetInput().Steer), "Look behind: it steers");
	}

	static void TestCarsGetRoundTowers()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("Towers: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-towers";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, TEXT("Towers: no round or no car"));
		if (!Car) return;
		Round->bEndlessHealth = true; Round->Xp = 500000;
		ATowerActor* T = Round->Build(0, TEXT("WaterCannon"));
		ExpectText(T != nullptr, TEXT("Towers: can't build a tower on the first square"));
		if (!T) return;
		for (int32 i = 0; i < 30; ++i) W->Step(1.f / 120.f);
		const float Usual = FBuggySim::HeadOn; int32 Runs = 0;
		ExpectText(Usual == 15.f, TEXT("Towers: a round should start at 15 degrees"));
		FBuggySim Drive;
		Expect(Drive.SlideAngle() == 90.f, "Towers: a fresh racer is using the angle for rounds");
		Drive.ResetAll(true);
		Expect(Drive.SlideAngle() == 15.f, "Towers: a round is using the race angle");
		Drive.ResetAll();
		Expect(Drive.SlideAngle() == 90.f, "Towers: the round angle carried over into a race");
		const FVector Mid = T->GetActorLocation();
		FBuggySim::HeadOn = 90.f;
		const float Old = SlowAtTower(W, Round, Car, Mid, Runs);
		FBuggySim::HeadOn = 15.f;
		const float Way = SlowAtTower(W, Round, Car, Mid, Runs);
		FBuggySim::HeadOn = Usual;
		std::fprintf(stderr, "Towers: %d runs along a tower while steering at it. Slower than 2 m/s for %.1f s at 90 degrees and %.1f s at 15 degrees.\n", Runs, Old, Way);
		ExpectText(Runs >= 48, FString::Printf(TEXT("Towers: only %d of the 64 runs found a start on the ground"), Runs));
		ExpectText(Old >= 1.5f * Runs, FString::Printf(TEXT("Towers: at 90 degrees the car was slow for only %.1f s in %d runs, so this test no longer shows the trap"), Old, Runs));
		ExpectText(Way <= Old * 0.4f, FString::Printf(TEXT("Towers: at 15 degrees the car was slower than 2 m/s for %.1f s in %d runs. That is more than four tenths of the %.1f s at 90 degrees"), Way, Runs, Old));
	}

	// ================================================================ Behind the tank's invisible walls

	/** One map: a part of the test below. The map is loaded. */
	static void BehindTankWallsOn(const char* Name)
	{
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-behind";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, FString::Printf(TEXT("Behind the tank's walls: %hs: no round or no car"), Name));
		if (!Car) return;
		Round->bEndlessHealth = true;
		const ATankGuards* Guards = nullptr; for (TActorIterator<ATankGuards> It(W); It; ++It) Guards = *It;
		ExpectText(Guards != nullptr, FString::Printf(TEXT("Behind the tank's walls: %hs has no walls at its tank"), Name));
		if (!Guards) return;
		const FVector Mid = Guards->GetActorLocation();
		constexpr float Dt = 1.f / 120.f;
		// Both sides of the tank, under its belly. The car drives up and down in there, which is fast enough for the game to call the place good.
		// With its real weight the car gets wedged under the belly on one wheel on one of the sides, and has to be put back from there too, see PutBack::FWedged.
		for (const double Side : { 1., -1. })
		{
			Car->PlaceAt(Mid + FVector(Side * 920., -350., 250.), FVector(0, 1, 0), 0.f);
			ExpectText(ATankGuards::Behind(W, Car->GetActorLocation()), FString::Printf(TEXT("Behind the tank's walls: %hs: a car set down under the tank's belly doesn't count as behind the walls"), Name));
			const int32 Before = Car->Recoveries; int32 Seen = Before; float Fastest = 0.f, Inside = 0.f, Since = -1.f, Lies = 0.f, Longest = 0.f; FVector Spot = FVector::ZeroVector; FVector First = FVector::ZeroVector;
			for (int32 i = 0; i < int32(30.f / Dt) && !FStage::bQuit; ++i)
			{
				FBuggyInput In; In.Throttle = 1.f;
				Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
				const bool bBehind = ATankGuards::Behind(W, Car->GetActorLocation());
				if (FVector::Dist(Spot, Car->GetActorLocation()) > 60.) { Spot = Car->GetActorLocation(); Lies = 0.f; } Lies += Dt; Longest = FMath::Max(Longest, Lies);
				if (Seen == Before && bBehind) Fastest = FMath::Max(Fastest, float(Car->GetState().Velocity.Size()));
				if (Car->Recoveries > Seen) { if (Seen == Before) { First = Car->GetActorLocation(); Since = 0.f; } Seen = Car->Recoveries; }
				if (Since >= 0.f) { Since += Dt; if (bBehind) Inside += Dt; }
			}
			std::fprintf(stderr, "Behind the tank's walls: %s, side %+.0f: fastest in there %.1f m/s, put back %d times, the first time to %.1f, %.1f m from the tank's middle, and %.1f s behind the walls after that\n", Name, Side, Fastest / 100, Seen - Before, (First.X - Mid.X) / 100, (First.Y - Mid.Y) / 100, Inside);
			ExpectText(Longest < 4.f, FString::Printf(TEXT("Behind the tank's walls: %hs: the car lay in one place for %.1f s with the gas pressed"), Name, Longest));
			ExpectText(Fastest > 300.f, FString::Printf(TEXT("Behind the tank's walls: %hs: the car only reached %.1f m/s in there, so the game had no good spot to keep and this test shows nothing"), Name, Fastest / 100));
			ExpectText(Seen > Before, FString::Printf(TEXT("Behind the tank's walls: %hs: the car was never put back in 30 s"), Name));
			ExpectText(Seen == Before || !ATankGuards::Behind(W, First), FString::Printf(TEXT("Behind the tank's walls: %hs: the first put-back set the car down behind the walls again, %.1f, %.1f m from the tank's middle"), Name, (First.X - Mid.X) / 100, (First.Y - Mid.Y) / 100));
			ExpectText(Inside < 0.5f, FString::Printf(TEXT("Behind the tank's walls: %hs: after the first put-back the car was behind the walls for another %.1f s"), Name, Inside));
		}
	}

	static void TestPutBackNeverLandsBehindTheTanksWalls()
	{
		int32 Maps = 0;
		for (const char* Name : { "Coast", "Redwater", "Airport", "Corn", "Dam", "Moon", "Ship", "Ski" })
		{
			if (!FStage::LoadMap(MapsFolder, Name)) continue;
			++Maps;
			std::fflush(stdout); std::fflush(stderr);
			const pid_t Pid = fork();
			if (Pid == 0)
			{
				Failures.clear(); BehindTankWallsOn(Name);
				for (const std::string& M : Failures) std::fprintf(stderr, "  FAIL [put_back_never_lands_behind_the_tanks_walls]: %s\n", M.c_str());
				std::fflush(stderr); _exit(Failures.empty() ? 0 : 1);
			}
			int Status = 0; waitpid(Pid, &Status, 0);
			if (WIFSIGNALED(Status)) Failures.push_back(std::string("Behind the tank's walls: ") + Name + ": crashed with signal " + std::to_string(WTERMSIG(Status)));
			else if (!WIFEXITED(Status) || WEXITSTATUS(Status) != 0) Failures.push_back(std::string("Behind the tank's walls: ") + Name + ": see the lines above");
		}
		Expect(Maps > 0, "Behind the tank's walls: no map found");
	}

	// ================================================================ Inside a town house

	/** Sets the car down inside a house, drives it a few metres across the room, and puts it back as if it had been stuck there. In the harness a house's walls only stop from outside, so it brakes before the far wall. */
	static FVector PutBackFromInside(UWorld* W, ABuggyPawn* Car, const FBox& House, float& Fastest, bool& bStayed)
	{
		constexpr float Dt = 1.f / 120.f;
		const FVector Mid = House.GetCenter();
		// A second put-back within 5 seconds goes to a marked spot whatever happened, so wait for longer than that.
		for (int32 i = 0; i < int32(5.5f / Dt) && !FStage::bQuit; ++i) { Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); }
		// The house's own floor lies below the ground, so the room's floor is the first height from which the car comes to stand under the roof.
		const bool bLine = ShutIn::bOn; ShutIn::bOn = true;
		for (double Z = House.Min.Z + 100.; Z < House.Max.Z - 300.; Z += 50.)
		{
			Car->PlaceAt(FVector(Mid.X - 380., Mid.Y, Z), FVector(1, 0, 0), 0.f);
			if (ShutIn::At(W, Car->GetActorLocation())) break;
		}
		ShutIn::bOn = bLine;
		Fastest = 0.f; bStayed = true; bool bBrake = false;
		for (int32 i = 0; i < int32(4.f / Dt) && !FStage::bQuit; ++i)
		{
			const FVector Speed = Car->GetState().Velocity;
			bBrake |= Speed.Size() > 450.f;
			FBuggyInput In; In.Throttle = !bBrake ? 1.f : Speed.X > 30. ? -1.f : 0.f;
			Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
			const FVector At = Car->GetActorLocation();
			bStayed &= FMath::Abs(At.X - Mid.X) < 575. && FMath::Abs(At.Y - Mid.Y) < 575. && At.Z < House.Max.Z - 100.;
			Fastest = FMath::Max(Fastest, float(Car->GetState().Velocity.Size()));
		}
		Car->Recover(TEXT("stuck"));
		return Car->GetActorLocation();
	}

	static void TestPutBackNeverLandsInsideATownHouse()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("In a town house: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-house";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, TEXT("In a town house: no round or no car"));
		if (!Car) return;
		Round->bEndlessHealth = true;
		ExpectText(ShutIn::bOn, TEXT("In a town house: the F1 line for it no longer starts switched on"));
		// One house of each kind.
		TArray<FString> Kinds; TArray<FBox> Houses;
		for (TActorIterator<AStaticMeshActor> It(W); It; ++It)
		{
			const UStaticMeshComponent* C = It->GetStaticMeshComponent(); const FString Kind = C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
			if (Kind.StartsWith(TEXT("Town_house_")) && !Kinds.Contains(Kind)) { Kinds.Add(Kind); Houses.Add(C->Bounds.GetBox()); }
		}
		ExpectText(Houses.Num() > 0, TEXT("In a town house: the Coast has no town house"));
		for (int32 i = 0; i < Houses.Num(); ++i)
		{
			const FBox& House = Houses[i]; const FVector Mid = House.GetCenter(); float Fastest = 0.f; bool bStayed = true;
			// With the line off the car is put back into the house, as it used to be. That shows that this test would notice.
			ShutIn::bOn = false;
			FVector To = PutBackFromInside(W, Car, House, Fastest, bStayed);
			ShutIn::bOn = true;
			std::fprintf(stderr, "In a town house: %s at %.0f, %.0f: fastest in there %.1f m/s. With the F1 line off it is put back to %.1f, %.1f m from the house's middle,", TCHAR_TO_UTF8(*Kinds[i]), Mid.X / 100, -Mid.Y / 100, Fastest / 100, (To.X - Mid.X) / 100, (To.Y - Mid.Y) / 100);
			ExpectText(bStayed, FString::Printf(TEXT("In a town house: a car set down in %s got out by driving, so this test shows nothing"), *Kinds[i]));
			ExpectText(Fastest > 300.f, FString::Printf(TEXT("In a town house: the car only reached %.1f m/s in %s, so the game had no good spot to keep and this test shows nothing"), Fastest / 100, *Kinds[i]));
			ExpectText(ShutIn::At(W, To), FString::Printf(TEXT("In a town house: with the F1 line off the car wasn't put back into %s, so this test shows nothing"), *Kinds[i]));
			// Forget the spots from that drive, as a marked spot does.
			Car->Recover(TEXT("stuck"));
			To = PutBackFromInside(W, Car, House, Fastest, bStayed);
			std::fprintf(stderr, " with it on to %.1f, %.1f m\n", (To.X - Mid.X) / 100, (To.Y - Mid.Y) / 100);
			ExpectText(!ShutIn::At(W, To), FString::Printf(TEXT("In a town house: the car was put back into %s, %.1f, %.1f m from its middle"), *Kinds[i], (To.X - Mid.X) / 100, (To.Y - Mid.Y) / 100));
		}
	}

	// ================================================================ The first put-back looks for open ground
	/**
	 * A car that drives at a wall and is put back for being stuck used to land on its last good spot, 2 to 6 m before the wall and facing it, and drove straight
	 * back in. The trap test of 26 December found 16 places where only the second put-back helped, most at a rail or between rocks. Now the first one takes
	 * the nearest spot that has open ground ahead. The wall here is a town house on the coast, which stands in every copy of the map.
	 */
	// A car that rocks against a wall is faster than 0.9 m/s every moment or two, so the game never called it stuck. PutBack::FNowhere looks at where it got to.
	static void TestRockingCarCountsAsStuck()
	{
		constexpr float Dt = 1.f / 60.f, Seconds = 20.f;
		const float Was = PutBack::NowhereSeconds;
		ExpectText(Was > 0.f, TEXT("Rocking car: the F1 line for it no longer starts above zero"));
		// How often it says stuck in 20 seconds, and when first. Rocking: 25 cm to each side once a second, which is up to 1.6 m/s. Otherwise straight on.
		const auto Count = [&](bool bRocks, float Pace, bool bGas, float SaysFast, float& First)
		{
			PutBack::FNowhere N; int32 Times = 0; First = -1.f;
			for (float T = 0.f; T < Seconds; T += Dt)
			{
				const float Turn = 2.f * PI * T;
				const FVector At = bRocks ? FVector(25.f * FMath::Sin(Turn), 0.f, 0.f) : FVector(Pace * T, 0.f, 0.f);
				const float Speed = SaysFast > 0.f ? SaysFast : bRocks ? FMath::Abs(25.f * 2.f * PI * FMath::Cos(Turn)) : Pace;
				if (N.Tick(At, Dt, bGas, Speed)) { ++Times; if (First < 0.f) First = T; }
			}
			return Times;
		};
		float First = 0.f;
		const int32 Rocking = Count(true, 0.f, true, 0.f, First);
		UE_LOG(LogTemp, Display, TEXT("Rocking car: with the gas pressed it counts as stuck %d times in %.0f s, first after %.1f s"), Rocking, Seconds, First);
		ExpectText(Rocking >= 1 && First > Was - .1f && First < Was + .2f, TEXT("Rocking car: a car that rocks 25 cm to each side with the gas pressed doesn't count as stuck after the seconds of the F1 line"));
		ExpectText(Rocking >= FMath::FloorToInt32(Seconds / Was) - 1, TEXT("Rocking car: it counts once and then never again, so the hop comes but the put-back after it doesn't"));
		ExpectText(Count(true, 0.f, false, 0.f, First) == 0, TEXT("Rocking car: a car without the gas pressed counts as stuck"));
		ExpectText(Count(false, 70.f, true, 0.f, First) == 0, TEXT("Rocking car: a car that drives straight on at 0.7 m/s counts as stuck"));
		ExpectText(Count(false, 0.f, true, 0.f, First) >= 1, TEXT("Rocking car: a car that stands with the gas pressed doesn't count"));
		ExpectText(Count(true, 0.f, true, 500.f, First) == 0, TEXT("Rocking car: a car faster than 4 m/s counts as stuck, which would hop a car that spins on the spot"));
		PutBack::NowhereSeconds = 0.f;
		ExpectText(Count(true, 0.f, true, 0.f, First) == 0, TEXT("Rocking car: with the F1 line at 0 it still counts"));
		PutBack::NowhereSeconds = Was;
	}

	// The game only called a car stuck from half the gas on. A test's driver with a quarter of it leaned on a rock of the Coast for three minutes.
	/**
	 * A packaged game shows a name the way it was written first, and this harness keeps names the same way. So after a round has started, no name
	 * of any table may come out in another spelling. "flood" in TowerActor.cpp once turned the path "Flood" into "flood" on the screen.
	 *
	 * A name is the first cell of every line, and every cell of a column the game has read at least one name from. Other cells are words to read.
	 */
	static void TestNamesKeepTheirSpelling()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("Names: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-names";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ExpectText(FindRound(W) != nullptr, TEXT("Names: no round"));
		const auto IsName = [](const FString& Cell)
		{
			if (Cell.Len() < 2 || !FChar::IsAlpha(Cell[0])) return false;
			for (const TCHAR C : Cell) if (!FChar::IsAlnum(C) && C != TEXT('_')) return false;
			return true;
		};
		// The timers of the towers are names like any other, and they are written before any table is read.
		ExpectText(FSpelled::Of(FGameData::Get().Tower("WaterCannon")->Paths[0]) == TEXT("Flood") && FGameData::Get().Tower("WaterCannon")->Paths[0].ToString() == TEXT("Flood"), TEXT("Names: the water cannon's path isn't \"Flood\""));
		TSet<FString> Seen; int32 Cells = 0;
		for (const TPair<FName, FDataTableFile>& File : FGameData::Get().Tables())
		{
			TSet<int32> NameColumns{ 0 };
			for (const FDataRow& Row : File.Value.Rows) for (int32 c = 1; c < Row.Cells.Num(); ++c) if (IsName(Row.Cells[c]) && FSpelled::IsNoted(Row.Cells[c])) NameColumns.Add(c);
			for (const FDataRow& Row : File.Value.Rows) for (const int32 c : NameColumns)
			{
				if (!Row.Cells.IsValidIndex(c) || !IsName(Row.Cells[c])) continue;
				const FString& Cell = Row.Cells[c];
				++Cells;
				const FString Shown = FSpelled::ShownAs(Cell);
				// Two words the code only compares and never shows: what a card sign says, and "all enemies" in the list of moves.
				if (Cell == TEXT("Towers") || Cell == TEXT("All")) continue;
				if (Shown.IsEmpty() || Seen.Contains(Cell)) continue;
				Seen.Add(Cell);
				FString Column;
				for (const TPair<FName, int32>& Head : File.Value.Columns) if (Head.Value == c) Column = Head.Key.ToString();
				ExpectText(false, FString::Printf(TEXT("Names: %s.csv says \"%s\" under %s, but the game would show \"%s\", because that was written first"), *FSpelled::Of(File.Key), *Cell, *Column, *Shown));
			}
		}
		ExpectText(Cells > 1000, TEXT("Names: fewer than 1,000 names in all tables, so this looked at nothing"));
	}

	static void TestLightGasCountsAsStuck()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("Light gas: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-lightgas";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, TEXT("Light gas: no round or no car"));
		if (!Car) return;
		Round->bEndlessHealth = true;
		const float GasWas = PutBack::Gas;
		ExpectText(GasWas < .25f, TEXT("Light gas: the F1 line starts at a quarter of the gas or more, so a quarter no longer counts"));
		constexpr float Dt = 1.f / 120.f;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(LightGasTest), true, Car);
		const auto Open = [&](FVector At, const FVector& Heading, float Metres)
		{
			PutBack::FSearch Search(*W, Car->Model(), Q);
			return Search.Find(At, Heading, Metres, 0.f, [](const FVector&) { return true; }) == PutBack::ERoom::Open;
		};
		// The same kind of place as in the test below: a side of a town house with a free run of 20 m up to its wall.
		FVector Begin = FVector::ZeroVector, Way = FVector::ZeroVector;
		for (TActorIterator<AStaticMeshActor> It(W); It && Way.IsZero(); ++It)
		{
			const UStaticMeshComponent* C = It->GetStaticMeshComponent();
			if (!C || !C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("Town_house_"))) continue;
			const FBox House = C->Bounds.GetBox(); const FVector Mid = House.GetCenter();
			for (const FVector& Side : { FVector(1, 0, 0), FVector(-1, 0, 0), FVector(0, 1, 0), FVector(0, -1, 0) })
			{
				const double Half = FMath::Abs(Side.X) > 0.5 ? House.GetExtent().X : House.GetExtent().Y;
				FVector From = Mid - Side * (Half + 2000.), Ground, Up;
				if (!PutBack::Floor(*W, FVector(From.X, From.Y, House.Min.Z + 400.), 1500.f, 200.f, Q, Ground, Up) || Up.Z < .95) continue;
				From = Ground + FVector(0, 0, Car->Model().HullHeight);
				if (Open(From, Side, 12.f) && !Open(From, Side, 22.f)) { Begin = From; Way = Side; break; }
			}
		}
		ExpectText(!Way.IsZero(), TEXT("Light gas: no town house on the Coast has a free run of 20 m up to one of its walls, so this test shows nothing"));
		if (Way.IsZero()) return;
		// Drives up to the wall, then leans on it with a quarter of the gas for 8 seconds. Helped: the game hopped the car away or put it back.
		const auto Leans = [&](bool& bWall, float& Moved)
		{
			Round->Crowd()->Clear();
			for (int32 i = 0; i < int32(5.5f / Dt) && !FStage::bQuit; ++i) { Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); }
			Car->PlaceAt(Begin, Way, 3.4f);
			bool bMoved = false; bWall = false;
			for (int32 i = 0; i < int32(14.f / Dt) && !bWall && !FStage::bQuit; ++i)
			{
				const float Speed = Car->GetState().Velocity.Size();
				FBuggyInput Gas; Gas.Throttle = Speed < 350.f ? 0.25f : 0.f;
				Car->bAutoDrive = true; Car->AutoInput = Gas; W->Step(Dt);
				bMoved |= FVector::Dist2D(Car->GetActorLocation(), Begin) > 1200.;
				bWall = bMoved && Speed < 60.f;
			}
			const FVector There = Car->GetActorLocation(); const int32 Before = Car->Recoveries;
			Moved = 0.f;
			for (int32 i = 0; i < int32(8.f / Dt) && !FStage::bQuit; ++i)
			{
				FBuggyInput Gas; Gas.Throttle = 0.25f;
				Car->bAutoDrive = true; Car->AutoInput = Gas; W->Step(Dt);
				Moved = FMath::Max(Moved, float(FVector::Dist(Car->GetActorLocation(), There) / 100.));
			}
			return Car->Recoveries - Before;
		};
		bool bWall = false; float Moved = 0.f;
		// With the line at a half it is as it was: the car leans there and nothing happens. That shows that this test would notice.
		PutBack::Gas = .5f;
		const int32 Old = Leans(bWall, Moved);
		ExpectText(bWall, TEXT("Light gas: with a quarter of the gas the car never came to stand at the wall, so this test shows nothing"));
		ExpectText(Old == 0 && Moved < 1.f, FString::Printf(TEXT("Light gas: with 50 %% on the F1 line a car that leans on a wall with a quarter of the gas should stay there as it did, and it was put back %d times and moved %.1f m"), Old, Moved));
		const float Stayed = Moved;
		PutBack::Gas = GasWas;
		const int32 New = Leans(bWall, Moved);
		std::fprintf(stderr, "Light gas: leaning on a wall with a quarter of the gas for 8 s, the car moved %.1f m and was put back %d times as it was, and moved %.1f m and was put back %d times now\n", Stayed, Old, Moved, New);
		ExpectText(bWall, TEXT("Light gas: the car never came to stand at the wall the second time"));
		ExpectText(New > 0 || Moved > 1.f, FString::Printf(TEXT("Light gas: a car that leans on a wall with a quarter of the gas for 8 seconds was neither hopped away nor put back, it moved %.1f m"), Moved));
	}

	static void TestFirstPutBackHasOpenGround()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("Open ground: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-open";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr;
		ExpectText(Car != nullptr, TEXT("Open ground: no round or no car"));
		if (!Car) return;
		Round->bEndlessHealth = true;
		ExpectText(PutBack::Ahead > 0.f, TEXT("Open ground: the F1 line for it no longer starts above zero"));
		constexpr float Dt = 1.f / 120.f;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(OpenGroundTest), true, Car);
		const auto Open = [&](FVector At, const FVector& Heading, float Metres)
		{
			PutBack::FSearch Search(*W, Car->Model(), Q);
			return Search.Find(At, Heading, Metres, 0.f, [](const FVector&) { return true; }) == PutBack::ERoom::Open;
		};
		// A side of a town house with a free run of 20 m up to its wall: open for 12 m from the start, and not for 22.
		FVector Begin = FVector::ZeroVector, Way = FVector::ZeroVector; FString Kind;
		for (TActorIterator<AStaticMeshActor> It(W); It && Way.IsZero(); ++It)
		{
			const UStaticMeshComponent* C = It->GetStaticMeshComponent(); const FString Name = C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
			if (!Name.StartsWith(TEXT("Town_house_"))) continue;
			const FBox House = C->Bounds.GetBox(); const FVector Mid = House.GetCenter();
			for (const FVector& Dir : { FVector(1, 0, 0), FVector(-1, 0, 0), FVector(0, 1, 0), FVector(0, -1, 0) })
			{
				const double Half = FMath::Abs(Dir.X) > 0.5 ? House.GetExtent().X : House.GetExtent().Y;
				FVector From = Mid - Dir * (Half + 2000.), Ground, Up;
				if (!PutBack::Floor(*W, FVector(From.X, From.Y, House.Min.Z + 400.), 1500.f, 200.f, Q, Ground, Up) || Up.Z < .95) continue;
				From = Ground + FVector(0, 0, Car->Model().HullHeight);
				if (Open(From, Dir, 12.f) && !Open(From, Dir, 22.f)) { Begin = From; Way = Dir; Kind = Name; break; }
			}
		}
		ExpectText(!Way.IsZero(), TEXT("Open ground: no town house on the Coast has a free run of 20 m up to one of its walls, so this test shows nothing"));
		if (Way.IsZero()) return;
		// No skipping an unsafe metre to get to a clear spot beyond it. A missing floor is no landing either.
		PutBack::FSearch Search(*W, Car->Model(), Q);
		FVector Check = Begin;
		const auto Strip = [&](const FVector& P) { return FMath::Abs(FVector::Dist2D(P, Begin) - 100.) > 20.; };
		ExpectText(Search.Find(Check, Way, 7.f, 24.f, Strip) == PutBack::ERoom::Short && Check == Begin, TEXT("Open ground: crossed a blocked metre"));
		Check = Begin + FVector(0, 0, 100000);
		ExpectText(Search.Find(Check, Way, 7.f, 24.f, Strip) == PutBack::ERoom::Unsafe, TEXT("Open ground: no floor counted as safe"));
		Search.Left = 1;
		Check = Begin;
		ExpectText(Search.Find(Check, Way, 7.f, 24.f, Strip) == PutBack::ERoom::Unsafe && Search.Left == 0, TEXT("Open ground: used an incomplete floor search or exceeded the budget"));
		const float FurtherWas = PutBack::Further, AheadWas = PutBack::Ahead;
		PutBack::Further = 0.f; // each visit counts as the first at this place
		int32 OwnTroubles = 0;
		// Drives at the wall at a little over 3 m/s, which leaves a good spot every metre and a half, and is put back as soon as the wall has stopped it.
		const auto Visit = [&](FVector& Stuck, FVector& Landed, FVector& Faces)
		{
			Round->Crowd()->Clear();
			for (int32 i = 0; i < int32(5.5f / Dt) && !FStage::bQuit; ++i) { Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); } // put back twice within 5 seconds is a rule of its own
			Car->PlaceAt(Begin, Way, 3.4f);
			const int32 Before = Car->Recoveries;
			bool bMoved = false, bStopped = false;
			for (int32 i = 0; i < int32(14.f / Dt) && !bStopped && !FStage::bQuit; ++i)
			{
				const float Speed = Car->GetState().Velocity.Size();
				FBuggyInput Gas; Gas.Throttle = Speed < 350.f ? 0.6f : 0.f;
				Car->bAutoDrive = true; Car->AutoInput = Gas; W->Step(Dt);
				bMoved |= FVector::Dist2D(Car->GetActorLocation(), Begin) > 1200.;
				bStopped = bMoved && (Car->GetState().Velocity | Way) < 60.; // the wall has stopped it. With its real weight it then slides off along the wall and never stands still
			}
			OwnTroubles += Car->Recoveries - Before;
			Stuck = Car->GetActorLocation();
			Car->Recover(TEXT("stuck"));
			Landed = Car->GetActorLocation(); Faces = Car->GetActorForwardVector();
			return bStopped;
		};
		FVector Stuck, Landed, Faces;
		// With the line at zero it is as it was: the car lands a few metres before the wall and faces it. That shows that this test would notice.
		PutBack::Ahead = 0.f;
		const bool bWall = Visit(Stuck, Landed, Faces);
		const float Short = FVector::Dist2D(Stuck, Landed) / 100.;
		ExpectText(bWall, FString::Printf(TEXT("Open ground: the car never came to stand at the wall of %s, so this test shows nothing"), *Kind));
		ExpectText(Short > 1.5f && Short < 7.f && !Open(Landed, Faces, AheadWas),
			FString::Printf(TEXT("Open ground: with 0 m on the F1 line the car should land on the good spot from a moment ago with the wall of %s before it, and it landed %.1f m away, open ground ahead: %s"), *Kind, Short, Open(Landed, Faces, AheadWas) ? TEXT("yes") : TEXT("no")));
		PutBack::Ahead = AheadWas;
		const FVector Close = Landed, Forward = Faces;
		FVector Again;
		const bool bWallAgain = Visit(Again, Landed, Faces);
		const float Long = FVector::Dist2D(Again, Landed) / 100.;
		std::fprintf(stderr, "Open ground: at the wall of %s the car lands %.1f m back as it was, and %.1f m back with %.0f m of open ground ahead\n", TCHAR_TO_UTF8(*Kind), Short, Long, AheadWas);
		ExpectText(bWallAgain && FVector::Dist2D(Again, Stuck) < 300., FString::Printf(TEXT("Open ground: the same drive ended %.1f m from where it ended before"), FVector::Dist2D(Again, Stuck) / 100.));
		ExpectText(Open(Landed, Faces, AheadWas), FString::Printf(TEXT("Open ground: the car landed %.1f m from the wall of %s and still has no %.0f m of open ground before it"), Long, *Kind, AheadWas));
		ExpectText(Long > Short && Long < Short + AheadWas + 3.f, FString::Printf(TEXT("Open ground: the car should land only as much farther back as it needs, and it landed %.1f m back against %.1f m before"), Long, Short));
		ExpectText(FVector::DotProduct(Faces.GetSafeNormal2D(), Way) > .9, TEXT("Open ground: the car no longer faces the way it drove"));
		ExpectText(OwnTroubles == 0, FString::Printf(TEXT("Open ground: the game itself put the car back %d times on the way to the wall, so the visits don't show what they should"), OwnTroubles));
		// All of these must take the short spot, even with a wall directly ahead and the F1 line on.
		for (const TCHAR* Why : { TEXT("asked"), TEXT("deep water"), TEXT("on its roof"), TEXT("stuck") })
		{
			Car->PlaceAt(Begin, Way, 0.f);
			Car->Safe.Reset();
			Car->Safe.Add({ Close, Forward, -100.f });
			Car->LastRecovery = -100.f;
			Car->Caught = PutBack::FTroubles();
			PutBack::Further = 1.f;
			if (!FCString::Strcmp(Why, TEXT("stuck"))) Car->Caught.Away(Car->GetActorLocation(), W->GetTimeSeconds());
			Car->Recover(Why);
			ExpectText(FVector::Dist2D(Car->GetActorLocation(), Close) < 80., FString::Printf(TEXT("Open ground: the search changed a '%s' recovery"), Why));
		}
		PutBack::Further = FurtherWas;
	}

	static void TestAirportBelts()
	{
		if (!FStage::LoadMap(MapsFolder, "Airport")) { std::printf("        (Airport ground unavailable)\n"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-belts";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Hard -Seed=745005 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 745005);
		ARoundGame* Round = FindRound(W);
		for (int32 i = 0; i < 10 && !FMapTrick::Get(); ++i) W->Step(1.f / 60.f);
		FMapNumber* Rejoin = FMapTables::Number("Airport", "BeltRejoin");
		FMapNumber* Speed = FMapTables::Number("Airport", "BeltSpeed");
		if (!Round || !FMapTrick::Get() || !Speed || !Rejoin) { Expect(false, "Airport needs its belts"); return; }
		Expect(Rejoin->Value == 1. && Speed->Value == 5., "Airport belt defaults");
		ACrowd& C = *Round->Crowd();
		const auto Run = [&C](int32 Seconds)
		{
			for (int32 i = 0; i < 24 * Seconds; ++i) { C.PassTime(1.f / 24); C.Advance(1.f / 24); }
		};
		// A knockdown has ended but three seconds of stun remain. Hall C
		// at metre 52 with a 4.6 m offset reproduces the wave 23 leader.
		const auto Down = [&C](FName Name, int32 Road, float Along, float Off) -> FSurfer&
		{
			C.Clear();
			FSurfer& S = C.Spawn(Name, Road, Along, Off, 1.f, 1.f);
			S.bFree = false;
			S.Mood = ESurferMood::GoHome;
			S.StopUntil = C.Clock() + 3.;
			return S;
		};
		const auto Belts = FMapTables::Zones("Airport", "Belt");
		Expect(Belts.Num() == 6, "all six luggage belts");
		for (const FMapZone* B : Belts)
		{
			const float Start = B->Road == 3 ? 52.f : (B->From + B->Until) * .5f;
			FSurfer& S = Down("SurferLeader", B->Road - 1, Start, B->Road == 3 ? 460.f : 0.f);
			Run(2);
			Expect(S.Mood == ESurferMood::GoHome && S.Along > Start + 8.f && S.Along < Start + 12.f, "belt carries the return point during stun");
			Run(3);
			Expect(S.Mood == ESurferMood::Walk && S.Along > Start + 25.f, "leader rejoins and walks on");
		}
		// At ordinary speed a belt outruns a carrier. With manual waves this
		// one survivor can leave the player waiting for the wave to end.
		const TGuardValue<bool> Manual(FNonstop::bByHand, true);
		Round->StartWave();
		Round->SkipQueue();
		FSurfer& Carrier = Down("CrowdCarrier", 2, 52.f, 0.f);
		{
			const TGuardValue<double> Old(Rejoin->Value, 0.);
			Run(60);
			Round->CheckEnd();
			Expect(Round->GetPhase() == ERoundPhase::Fighting && C.Alive() == 1 && Carrier.Mood == ESurferMood::GoHome, "control leaves the last carrier on the belt");
		}
		Run(3);
		Expect(Carrier.Mood == ESurferMood::Walk && Carrier.Along > 100.f, "slower carrier walks on");
		// Equal speeds used to leave the last walker running in place indefinitely.
		const TGuardValue<double> SameSpeed(Speed->Value, 6.);
		FSurfer& Last = Down("Surfer", 2, 52.f, 0.f);
		{
			const TGuardValue<double> Old(Rejoin->Value, 0.);
			Run(30);
			Expect(Last.Mood == ESurferMood::GoHome && Last.Along == 52.f, "control still aims upstream");
		}
		Run(3);
		Expect(Last.Mood == ESurferMood::Walk && Last.Along > 85.f, "live switch releases the last walker");
	}

	static void TestAirportRunway()
	{
		if (!FStage::LoadMap(MapsFolder, "Airport")) return;
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-airport";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W);
		if (!Round) { Expect(false, "Airport needs a round"); return; }
		for (int32 i = 0; i < 10 && !FMapTrick::Get(); ++i) W->Step(1.f / 60.f);
		const FMapZone* Z = FMapTables::Zone("Airport", "Runway");
		if (!Z || !FMapTrick::Get()) { Expect(false, "Airport runway rule is missing"); return; }
		// Exercise the same two exchanges as landing and removing Flight 9, even without the optional second grid.
		FWalkGrid& Active = Round->Crowd()->Grid;
		FWalkGrid Spare;
		const int16* Heights = Active.HeightCells().GetData();
		const void* Routes = Active.Version();
		Active.SwapWith(Spare);
		Expect(!Active.IsLoaded() && Spare.IsLoaded() && Spare.HeightCells().GetData() == Heights && Spare.Version() == Routes, "Airport must transfer cells and paths together");
		Active.SwapWith(Spare);
		Expect(Active.IsLoaded() && !Spare.IsLoaded() && Active.HeightCells().GetData() == Heights && Active.Version() == Routes, "Airport must restore the original layout without copying cells");
		const FVector2f Mid = (Z->At + Z->To) * .5f, Across(-Z->Way().Y, Z->Way().X);
		const FVector2f Edge = Mid + Across * (Z->Width * .5f + 500.f);
		FTowerSite Old;
		Old.Where = FVector(Mid.X, Mid.Y, 0);
		Old.bAdded = true;
		Expect(!TowerFit::Fits(*Round, Old, "Freezer"), "Airport allowed a vacated runway site");
		Expect(!FMapTrick::NoBuildFor(Edge, "Freezer", 0.f) && FMapTrick::NoBuildFor(Edge, "Freezer", 45.f), "Airport ignored a turned corner on the runway");
		Expect(FMapTrick::NoBuildFor(Edge, "SnowGlobe", 0.f, true) != nullptr, "Airport ignored a wide merged base");
		Expect(Round->Map().OwnSites == 35, "Airport should have 35 marked sites");
		for (int32 i = 0; i < Round->Map().OwnSites; ++i)
			Expect(TowerFit::Fits(*Round, Round->Map().Sites[i], "Freezer"), "Airport lost a marked site to the runway");
	}

	struct FCase { const char* Name; std::function<void()> Fn; };

#if defined(__clang__)
	extern "C" int __llvm_profile_write_file(void) __attribute__((weak));
#endif

	/**
	 * Two cars that got into each other have to come apart again, as in Unreal. Until 30 December the harness's cars held each other instead: the wall one came through kept pushing it further in,
	 * and both crawled along for up to two minutes. Here two rivals of every kind start inside each other, side by side, nose to tail and across, and drive on with full gas.
	 */
	static void TestCarsComeApart()
	{
		if (!FStage::LoadMap(MapsFolder, "Coast")) { Failures.push_back("Apart: can't load the Coast"); return; }
		const std::string Dir = "/tmp/wb-mech-" + std::to_string(getpid()) + "-apart";
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=7 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 7);
		ARoundGame* Round = FindRound(W); ABuggyPawn* Car = Round ? Round->Car() : nullptr; const TActorIterator<ADriveMap> MapIt(W); const ADriveMap* Map = MapIt ? *MapIt : nullptr;
		ExpectText(Car && Map, TEXT("Apart: no round, no car or no map")); if (!Car || !Map) return;
		Round->bEndlessHealth = true;
		const FRaceData& Data = FRaceData::Get(); constexpr float Dt = 1.f / 120.f; const FVector Spot = Map->Start.GetLocation(), Ahead = Map->Start.GetRotation().GetForwardVector().GetSafeNormal2D(), Right(-Ahead.Y, Ahead.X, 0);
		Car->PlaceAt(Spot - Ahead * 2500., Ahead, 0.f);
		int32 Runs = 0, Held = 0, Sunk = 0, Turned = 0; double Worst = 0.;
		TArray<const FRaceRivalRow*> Kinds; for (const FRaceRivalRow& R : Data.Rivals) if (!Kinds.ContainsByPredicate([&](const FRaceRivalRow* K) { return K->Type == R.Type; })) Kinds.Add(&R);
		for (const FRaceRivalRow* Ra : Kinds) for (const FRaceRivalRow* Rb : Kinds)
		{
			ARaceRival* A = W->SpawnActor<ARaceRival>(ARaceRival::StaticClass(), Spot + FVector(0, 0, 150), Ahead.Rotation()); ARaceRival* B = W->SpawnActor<ARaceRival>(ARaceRival::StaticClass(), Spot + Right * 600. + FVector(0, 0, 150), Ahead.Rotation());
			if (!A || !B) { ExpectText(false, TEXT("Apart: no rivals")); return; }
			A->Setup(*Ra, Data.Types.FindChecked(Ra->Type)); B->Setup(*Rb, Data.Types.FindChecked(Rb->Type)); A->SetOthers({ B }); B->SetOthers({ A }); A->SetSpeed(20.f, 24.f); B->SetSpeed(20.f, 24.f);
			const auto* Ha = Cast<UPrimitiveComponent>(A->GetRootComponent()); const auto* Hb = Cast<UPrimitiveComponent>(B->GetRootComponent());
			for (int32 Way = 0; Way < 3; ++Way) for (const double Deep : { 40., 70. })
			{
				Round->Crowd()->Clear();
				// Side by side, nose to tail, and one across the other's nose. They start apart and are moved together until they are this deep in each other.
				const FVector Line = Way == 0 ? Right : Ahead, Look = Way == 2 ? Right : Ahead;
				A->PlaceAt(Spot + FVector(0, 0, 100), Ahead, 5.f); double Far = 480.;
				do { Far -= 2.; B->PlaceAt(Spot + Line * Far + FVector(0, 0, 100), Look, 5.f); } while (Far > 10. && FRaceWatch::Depth(Ha, Hb) < Deep);
				// The game asks this before a rival that was put back turns solid again.
				B->SetGhost(true); Turned += B->HasRoom(); const FVector Was = B->GetActorLocation(); B->SetActorLocation(Was + Line * 700.); Turned += !B->HasRoom(); B->SetActorLocation(Was); B->SetGhost(false);
				const double Floor = FMath::Min(A->GetActorLocation().Z, B->GetActorLocation().Z); double Late = 0., Low = 0.;
				for (int32 i = 0; i < int32(1.5f / Dt) && !FStage::bQuit; ++i)
				{
					for (ARaceRival* X : { A, B }) { X->Input = FBuggyInput(); X->Input.Throttle = 1.f; }
					W->Step(Dt); if (i > int32(1.f / Dt)) Late = FMath::Max(Late, FRaceWatch::Depth(Ha, Hb));
					if (i < int32(0.4f / Dt)) Low = FMath::Max(Low, Floor - FMath::Min(A->GetActorLocation().Z, B->GetActorLocation().Z));
				}
				++Runs; Held += Late > 12.; Sunk += Low > 60.; Worst = FMath::Max(Worst, Late);
			}
			A->Destroy(); B->Destroy(); W->Step(Dt);
		}
		std::fprintf(stderr, "Apart: %d starts inside each other. After a second %d were still held, at most %.0f cm deep, and %d were pressed into the ground\n", Runs, Held, Worst, Sunk);
		ExpectText(Runs >= 54, FString::Printf(TEXT("Apart: only %d starts"), Runs));
		ExpectText(Held == 0, FString::Printf(TEXT("Apart: in %d of %d starts the two cars were still inside each other after a second, at most %.0f cm"), Held, Runs, Worst));
		ExpectText(Turned == 0, FString::Printf(TEXT("Apart: %d times a rival said it has room with a car inside it, or none with nobody near"), Turned));
		ExpectText(Sunk == 0, FString::Printf(TEXT("Apart: in %d of %d starts one car was pressed into the ground"), Sunk, Runs));
	}

	/**
	 * A car that lies wedged under something comes free by itself within 3 seconds. It gets a hop every half a second for lying around, and before PutBack::FWedged each hop
	 * set the clocks for a stuck car back, so nobody ever put it back. Under the tank's belly that's put_back_never_lands_behind_the_tanks_walls, here it's a low ceiling.
	 * What only climbs, balances, rights itself or stands in a crowd must never set it off.
	 */
	static void WedgedCarComesFree(const char* Model)
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr; UWorld* W = OpenCleanCoast(Round, Car, 817); if (!Round || !Car) return;
		Round->bEndlessHealth = true;
		constexpr float Dt = 1.f / 60.f; const FVector Mid = Car->GetActorLocation() + FVector(0, 0, 15000.); const float Was = PutBack::WedgedSeconds;
		ExpectText(Was > 0.f && Was <= 2.4f, TEXT("Wedged: the F1 line starts at zero, or so high that a car lies there for more than 3 seconds"));
		TArray<AActor*> Boxes;
		const auto Box = [&](const FVector& At, const FVector& Half, double Pitch) { AActor* A = W->SpawnActor<AActor>(); UBoxComponent* B = NewObject<UBoxComponent>(A); B->SetBoxExtent(Half); B->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); B->SetCollisionObjectType(ECC_WorldStatic); B->SetCollisionResponseToAllChannels(ECR_Block); A->SetRootComponent(B); B->RegisterComponent(); A->SetActorLocationAndRotation(At, FRotator(Pitch, 0., 0.)); Boxes.Add(A); };
		/** Held: the longest it stayed within 1.5 m of one place, and no more than 50 cm higher, without standing on its wheels. */ struct FSeen { int32 Times = 0; float First = -1.f, Up = -1.f, Held = 0.f; FVector Landed = FVector::ZeroVector; double Far = 0.; };
		// The floor's top is Mid. Lets the car go as it's put there and looks for some seconds.
		const auto Look = [&](const FVector& At, const FRotator& Turn, float Gas, float Speed, float Seconds)
		{
			Car->ResetState(true); Car->PlaceAt(Mid + FVector(0, 0, 100.), FVector(1, 0, 0), 0.f); Car->SetActorLocationAndRotation(Mid + At, Turn, false, nullptr, ETeleportType::TeleportPhysics);
			if (Speed > 0.f) if (auto* Hull = Cast<UPrimitiveComponent>(Car->GetRootComponent())) Hull->SetPhysicsLinearVelocity(Turn.Vector() * Speed * 100.);
			FSeen S; FVector Spot = Mid + At; float Here = 0.f;
			for (int32 i = 0; i < int32(Seconds / Dt) && !FStage::bQuit; ++i)
			{
				FBuggyInput In; In.Throttle = Speed > 0.f && Car->GetState().Velocity.Size() > Speed * 100.f ? 0.f : Gas; Car->bAutoDrive = true; Car->AutoInput = In; W->Step(Dt);
				if (Car->Recoveries > S.Times) { if (!S.Times) { S.First = i * Dt; S.Landed = Car->GetActorLocation(); S.Up = float(Car->GetActorUpVector().Z); } S.Times = Car->Recoveries; if (S.Times == 1) break; }
				const bool bStands = Car->GetState().GroundedWheels >= 3 && Car->GetActorUpVector().Z > .8; if (bStands || FVector::Dist(Spot, Car->GetActorLocation()) > 150. || Car->GetActorLocation().Z > Spot.Z + 50.) { Spot = Car->GetActorLocation(); Here = 0.f; } Here += Dt; S.Held = FMath::Max(S.Held, Here);
				S.Far = FMath::Max(S.Far, FVector::Dist2D(Car->GetActorLocation(), Mid + At));
			}
			return S;
		};
		const auto Sweep = [&] { for (AActor* A : Boxes) A->Destroy(); Boxes.Reset(); W->Step(Dt); Box(Mid - FVector(0, 0, 100.), FVector(6000., 6000., 100.), 0.); };
		if (Model)
		{
			Car->DriveThis(FName(Model)); const FCarModel& C = Car->Model(); const double Half = FMath::Max(double(C.Hull.Y), double(C.RoofSize.Y));
			// Its belly on a beam, one front wheel on a post, the others in the air, and a slab of 8 by 8 m 10 cm above its roof. It's upright and has a wheel down, so nothing but its hops says that it's in trouble.
			// And on its side with the slab 15 cm above it, which the clock for a car on its roof has always looked after.
			for (const bool bSide : { false, true }) for (const float Gas : { 0.f, 1.f })
			{
				const double High = bSide ? Half + 5. : 150. + C.Hull.Z + 2.;
				Sweep(); Box(Mid + FVector(0, 0, bSide ? Half * 2. + 5. + 15. + 50. : High + C.Roof.Z + C.RoofSize.X + 10. + 50.), FVector(400., 400., 50.), 0.);
				if (!bSide) { const double Post = (High - C.HullHeight) * .5; Box(Mid + FVector(0, 0, 75.), FVector(25., 300., 75.), 0.); Box(Mid + FVector(C.Wheels[0].X, C.Wheels[0].Y, Post), FVector(35., 35., Post), 0.); }
				const FVector At(0, 0, High); const FRotator Turn(0., 0., bSide ? 90. : 0.);
				PutBack::WedgedSeconds = 0.f; const FSeen Old = Look(At, Turn, Gas, 0.f, 8.f);
				PutBack::WedgedSeconds = Was; const FSeen New = Look(At, Turn, Gas, 0.f, 8.f);
				std::fprintf(stderr, "Wedged: %s %s under a slab, gas %.0f: held for %.1f s, put back after %.1f s, got %.1f m away. With the line at 0 held for %.1f s, put back after %.1f s, got %.1f m away (-1 is never in 8 s)\n", Model, bSide ? "on its side" : "on a beam", Gas, New.Held, New.First, New.Far / 100, Old.Held, Old.First, Old.Far / 100);
				ExpectText(New.Held <= 3.f, FString::Printf(TEXT("Wedged: the %hs %hs under a slab with gas %.0f was held for %.1f s, and 3 is the most"), Model, bSide ? "on its side" : "on a beam", Gas, New.Held));
				ExpectText(New.Times == 0 || (New.Up > .8f && FMath::Abs(New.Landed.Z - Mid.Z) > 1000.), FString::Printf(TEXT("Wedged: the %hs was put back in a worse place: %.0f cm above the slab's floor, upright %.2f"), Model, New.Landed.Z - Mid.Z, New.Up));
				// The monster truck's big wheels find something to stand on there every moment or two, so it isn't wedged for long.
				if (!bSide && Gas == 0.f && FName(Model) != FName("MonsterTruck")) ExpectText(Old.Times == 0 && Old.Held > 5.f && New.Times > 0, FString::Printf(TEXT("Wedged: the %hs on a beam was held for only %.1f s without the F1 line, so this shows nothing"), Model, Old.Held));
			}
			// None of these may count.
			const auto Never = [&](const char* What, const FSeen& S, bool bHappened) { ExpectText(S.Times == 0, FString::Printf(TEXT("Wedged: the %hs was put back after %.1f s though it only %hs"), Model, S.First, What)); ExpectText(bHappened, FString::Printf(TEXT("Wedged: the %hs never did what this is about, so it shows nothing: %hs"), Model, What)); };
			Sweep(); FSeen S = Look(FVector(0, 0, Half + 5.), FRotator(0., 0., 90.), 0.f, 0.f, 6.f); const double UpAfter = Car->GetActorUpVector().Z; std::fprintf(stderr, "Wedged: %s on its side in the open: held %.1f s, up %.2f, wheels %d\n", Model, S.Held, UpAfter, Car->GetState().GroundedWheels); Never("lay on its side in the open", S, UpAfter > .8);
			Sweep(); Box(Mid + FVector(1500., 0, 490.), FVector(1500., 400., 20.), 20.); S = Look(FVector(-400., 0, C.HullHeight + 10.), FRotator::ZeroRotator, 1.f, 1.2f, 8.f); Never("climbed slowly", S, Car->GetActorLocation().Z > Mid.Z + C.HullHeight + 60.);
			std::fprintf(stderr, "Wedged: %s in the open: from its side to upright %.2f, up the ramp to %.2f m in %.1f m\n", Model, UpAfter, (Car->GetActorLocation().Z - Mid.Z) / 100, S.Far / 100);
			// Its belly on a narrow beam, so high that no wheel gets to the ground.
			Sweep(); Box(Mid + FVector(0, 0, 75.), FVector(25., 300., 75.), 0.);
			PutBack::WedgedSeconds = 0.f; const FSeen Beam = Look(FVector(0, 0, 150. + C.Hull.Z + 2.), FRotator::ZeroRotator, 0.f, 0.f, 8.f);
			PutBack::WedgedSeconds = Was; S = Look(FVector(0, 0, 150. + C.Hull.Z + 2.), FRotator::ZeroRotator, 0.f, 0.f, 8.f);
			ExpectText(S.Times == Beam.Times, FString::Printf(TEXT("Wedged: the %hs balancing on a beam was put back %d times, and %d times without the line"), Model, S.Times, Beam.Times));
		}
		if (Model) { Expect(!FStage::bQuit, "Wedged: the round was over before the test was"); PutBack::WedgedSeconds = Was; return; }
		// In the middle of a crowd, first on its wheels and then on its side.
		Sweep(); Car->DriveThis("Buggy"); Round->StartWave(); StepWorld(W, 0.1f);
		for (const bool bSide : { false, true })
		{
			FVector Crowd; Car->ResetState(true); PlaceCarAndCrowd(W, Round, Car, 180.f, 0.f, 0.f, 24, false, false, Crowd);
			Car->SetActorLocationAndRotation(Crowd + FVector(0, 0, 90.), FRotator(0., Car->GetActorRotation().Yaw, bSide ? 90. : 0.), false, nullptr, ETeleportType::TeleportPhysics);
			for (int32 i = 0; i < int32(6.f / Dt) && !FStage::bQuit; ++i) { Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); W->Step(Dt); }
			Expect(!FStage::bQuit, "Wedged: the round was over before the crowd was tried");
			ExpectText(Car->Recoveries == 0, FString::Printf(TEXT("Wedged: a car %hs in a crowd was put back %d times"), bSide ? "on its side" : "on its wheels", Car->Recoveries));
		}
		PutBack::WedgedSeconds = Was;
	}

	/** The cars weigh and turn as in Unreal. These numbers were printed there, by the line that ARaceTest writes at the start of a race ("weighs"), on the Mac on 30 December, for all 16 cars. Turning is sorted from the easiest way to the hardest. */
	static void TestCarsWeighAsInUnreal()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr; OpenCleanCoast(Round, Car, 816); if (!Round || !Car) return;
		struct FWeighed { const TCHAR* Car; double Kg; FVector Mid; double Turn[3]; };
		static const FWeighed Unreal[] = {
			{ TEXT("Motorcycle"), 475, FVector(-1.6, 0, -14.1), { 80, 860, 862 } },
			{ TEXT("MonsterTruck"), 1979, FVector(-1.4, 0, -16.3), { 1167, 5590, 6005 } },
			{ TEXT("TowTruck"), 1917, FVector(1.4, 0, -20.1), { 1131, 6616, 7198 } },
			{ TEXT("IceCreamTruck"), 1712, FVector(-6.9, 0, -17.2), { 1031, 5787, 6301 } },
			{ TEXT("Lawnmower"), 598, FVector(-3.9, 0, -7.9), { 214, 1150, 1196 } },
			{ TEXT("BumperCar"), 732, FVector(-1.8, 0, -9), { 565, 1018, 1367 } },
			{ TEXT("SwanBoat"), 848, FVector(-3.5, 0, -9), { 461, 1888, 2115 } },
			{ TEXT("StretchLimo"), 1636, FVector(0, 0, -26.4), { 595, 8118, 8583 } },
			{ TEXT("SnowCat"), 1414, FVector(-3.5, 0, -22.8), { 780, 3745, 4291 } },
			{ TEXT("PopcornHarvester"), 1469, FVector(0, 0, -22.7), { 797, 3029, 3573 } },
			{ TEXT("RunawayPiano"), 1227, FVector(-1.4, 0, -21.3), { 611, 2540, 2889 } },
			{ TEXT("LostLuggage"), 836, FVector(-1.9, 0, -11.2), { 449, 1741, 1978 } },
			{ TEXT("FlyingSaucer"), 772, FVector(-2, 0, -10.7), { 585, 1049, 1425 } },
			{ TEXT("ShoppingCart"), 886, FVector(-2.1, 0, -9.9), { 408, 1607, 1775 } },
			{ TEXT("Dragster"), 1032, FVector(-7.7, 0, -15.2), { 292, 4050, 4176 } },
			{ TEXT("Buggy"), 1064, FVector(-3.9, 0, -4), { 427, 1836, 2019 } },
		};
		const auto* Hull = Cast<UPrimitiveComponent>(Car->GetRootComponent()); UWorld* W = Car->GetWorld(); constexpr float Dt = 1.f / 60.f;
		for (const FWeighed& U : Unreal)
		{
			Car->DriveThis(FName(U.Car)); W->Step(Dt);
			const FVector I = Hull->GetInertiaTensor() * 0.0001, Mid = Hull->Rigid->Com; double T[3] = { I.X, I.Y, I.Z }; std::sort(T, T + 3);
			bool bSame = FMath::Abs(Hull->GetMass() - U.Kg) <= 1. && (Mid - U.Mid).Size() < 0.2; for (int32 i = 0; i < 3; ++i) bSame &= FMath::Abs(T[i] / U.Turn[i] - 1.) < 0.012; // the buggy's roof counts as upright in Unreal, which is just under 1%
			ExpectText(bSame, FString::Printf(TEXT("Weights: the %s has %.0f kg around %.1f, %.1f, %.1f and turns with %.0f, %.0f, %.0f, in Unreal %.0f kg around %.1f, %.1f, %.1f and %.0f, %.0f, %.0f"), U.Car, Hull->GetMass(), Mid.X, Mid.Y, Mid.Z, T[0], T[1], T[2], U.Kg, U.Mid.X, U.Mid.Y, U.Mid.Z, U.Turn[0], U.Turn[1], U.Turn[2]));
		}
		// What the game sees of a car is two physics steps old, and what it sets itself counts at once.
		const FVector Fast(1200, 0, 0), Up = Car->GetActorLocation() + FVector(0, 0, 3000); Car->SetActorLocation(Up, false, nullptr, ETeleportType::TeleportPhysics); const_cast<UPrimitiveComponent*>(Hull)->SetPhysicsLinearVelocity(Fast);
		Expect((Car->GetActorLocation() - Up).Size() < 0.1 && (Car->GetVelocity() - Fast).Size() < 0.1, "Weights: a car isn't where the game just put it");
		for (int32 i = 0; i < 6; ++i) W->Step(2.f * 0.008333f);
		const double Late = (Hull->Rigid->X - Car->GetActorLocation()).Size2D() / FMath::Max(Hull->Rigid->V.Size2D(), 1.);
		ExpectText(FMath::Abs(Late - 2. * 0.008333) < 0.002, FString::Printf(TEXT("Weights: the game sees a car %.4f s late, in Unreal it's 0.0167"), Late));
	}

	/** Every driving surface in the harness matches Config/DefaultBuggy.ini, and FCarModel::Numbers resets surface tweaks between cars. */
	static void TestBuggySurfacesFromIni()
	{
		FString IniText;
		const FString IniPath = FPaths::ProjectDir() / TEXT("Config/DefaultBuggy.ini");
		Expect(FFileHelper::LoadFileToString(IniText, *IniPath), "Surfaces: could not read Config/DefaultBuggy.ini");
		TArray<FString> Lines;
		IniText.ParseIntoArrayLines(Lines);
		TMap<FString, FBuggySurface> FromIni;
		bool bInSection = false;
		for (const FString& Raw : Lines)
		{
			const FString T = Raw.TrimStartAndEnd();
			if (T.IsEmpty() || T.StartsWith(TEXT(";"))) continue;
			if (T.StartsWith(TEXT("["))) { bInSection = T == TEXT("[/Script/WipeoutBuggy.BuggyTuning]"); continue; }
			if (!bInSection) continue;
			FString Key, Val;
			if (!T.Split(TEXT("="), &Key, &Val)) continue;
			Key = Key.TrimStartAndEnd(); Val = Val.TrimStartAndEnd();
			if (!Val.StartsWith(TEXT("(")) || !Val.EndsWith(TEXT(")"))) continue;
			FBuggySurface S;
			TArray<FString> Fields;
			Val.Mid(1, Val.Len() - 2).ParseIntoArray(Fields, TEXT(","), true);
			for (const FString& F : Fields)
			{
				FString FK, FV;
				if (!F.Split(TEXT("="), &FK, &FV)) continue;
				FK = FK.TrimStartAndEnd(); const float N = FCString::Atof(*FV.TrimStartAndEnd());
				if (FK == TEXT("Grip")) S.Grip = N;
				else if (FK == TEXT("Accel")) S.Accel = N;
				else if (FK == TEXT("TopSpeed")) S.TopSpeed = N;
				else if (FK == TEXT("Drag")) S.Drag = N;
				else if (FK == TEXT("Rumble")) S.Rumble = N;
			}
			FromIni.Add(Key, S);
		}
		ExpectText(FromIni.Num() == 6, FString::Printf(TEXT("Surfaces: expected 6 surfaces in DefaultBuggy.ini, parsed %d"), FromIni.Num()));

		struct FNamedSurface { const TCHAR* Name; FBuggySurface UBuggyTuning::* Field; };
		static const FNamedSurface All[] = {
			{ TEXT("Dirt"), &UBuggyTuning::Dirt },
			{ TEXT("Grass"), &UBuggyTuning::Grass },
			{ TEXT("Sand"), &UBuggyTuning::Sand },
			{ TEXT("Mud"), &UBuggyTuning::Mud },
			{ TEXT("Water"), &UBuggyTuning::Water },
			{ TEXT("Wood"), &UBuggyTuning::Wood },
		};
		const auto Same = [](const FBuggySurface& A, const FBuggySurface& B)
		{
			return FMath::Abs(A.Grip - B.Grip) < 1e-4f && FMath::Abs(A.Accel - B.Accel) < 1e-4f && FMath::Abs(A.TopSpeed - B.TopSpeed) < 1e-4f && FMath::Abs(A.Drag - B.Drag) < 1e-4f && FMath::Abs(A.Rumble - B.Rumble) < 1e-4f;
		};
		const auto CheckAll = [&](const TCHAR* Label, const UBuggyTuning& Tuning)
		{
			for (const FNamedSurface& N : All)
			{
				const FBuggySurface* Want = FromIni.Find(N.Name);
				Expect(Want != nullptr, std::string("Surfaces: missing ") + ToUtf8(N.Name) + " in DefaultBuggy.ini");
				if (!Want) continue;
				const FBuggySurface& Got = Tuning.*(N.Field);
				if (FCString::Strcmp(Label, TEXT("CDO")) == 0)
					std::fprintf(stderr, "Surfaces: %-5s harness=(Grip=%.2f Accel=%.2f Top=%.2f Drag=%.2f Rumble=%.2f) ini=(Grip=%.2f Accel=%.2f Top=%.2f Drag=%.2f Rumble=%.2f)\n",
						ToUtf8(N.Name).c_str(), Got.Grip, Got.Accel, Got.TopSpeed, Got.Drag, Got.Rumble, Want->Grip, Want->Accel, Want->TopSpeed, Want->Drag, Want->Rumble);
				ExpectText(Same(Got, *Want), FString::Printf(TEXT("Surfaces [%s]: %s got (%.2f, %.2f, %.2f, %.2f, %.2f), ini has (%.2f, %.2f, %.2f, %.2f, %.2f)"),
					Label, N.Name, Got.Grip, Got.Accel, Got.TopSpeed, Got.Drag, Got.Rumble, Want->Grip, Want->Accel, Want->TopSpeed, Want->Drag, Want->Rumble));
			}
		};

		CheckAll(TEXT("CDO"), UBuggyTuning::Get());
		CheckAll(TEXT("Plain"), UBuggyTuning::Plain());
		UBuggyTuning* Copy = NewObject<UBuggyTuning>();
		CheckAll(TEXT("NewObject"), *Copy);
		// Open the world before Numbers reads the car tables from the harness data directory.
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr; OpenCleanCoast(Round, Car, 817); if (!Round || !Car) return;
		// Each switch starts from the configured surfaces. Check a real change before testing the reset.
		FCarModel::Numbers("SnowCat", 1, *Copy);
		Expect(Copy->Grass.TopSpeed > FromIni[TEXT("Grass")].TopSpeed + 0.01f, "Surfaces: Snow cat should raise grass top speed");
		FCarModel::Numbers("SwanBoat", 1, *Copy);
		Expect(Same(Copy->Grass, FromIni[TEXT("Grass")]) && Copy->Water.TopSpeed == 1.15f, "Surfaces: Swan boat resets grass and improves water");
		FCarModel::Numbers("PopcornHarvester", 1, *Copy);
		Expect(Copy->Mud.TopSpeed >= .96f && Copy->Water.TopSpeed < 1.f, "Surfaces: Harvester improves mud without keeping the boat's water speed");
		FCarModel::Numbers("Buggy", 1, *Copy);
		CheckAll(TEXT("ResetAfterCars"), *Copy);

		CheckAll(TEXT("BuggyPawn"), Car->Tuning());
	}

	static bool BuildLinkedPair(ARoundGame& Round, FName KindA, FName KindB, ATowerActor*& OutA, ATowerActor*& OutB)
	{
		OutA = OutB = nullptr;
		const auto& Sites = Round.Map().Sites;
		for (int32 i = 0; i < Sites.Num(); ++i)
		{
			for (int32 j = i + 1; j < Sites.Num(); ++j)
			{
				if (!Sites[i].Group || Sites[i].Group != Sites[j].Group || FVector::Dist2D(Sites[i].Where, Sites[j].Where) > 2236. || Round.TowerAt(i) || Round.TowerAt(j)) continue;
				if (!TowerFit::Fits(Round, Sites[i], KindA) || !TowerFit::Fits(Round, Sites[j], KindB)) continue;
				Round.Xp = 100000;
				ATowerActor* A = Round.Build(i, KindA);
				ATowerActor* B = Round.Build(j, KindB);
				if (A && B) { OutA = A; OutB = B; return true; }
			}
		}
		return false;
	}

	static void TestMergedEnchantKeepsLureOnRefusal()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 931);
		if (!Round || !Car) return;
		const TGuardValue<float> Chance(FMerged::RoundChance, 100.f);
		ATowerActor* Water = nullptr; ATowerActor* Decoy = nullptr;
		Expect(BuildLinkedPair(*Round, "WaterCannon", "Decoy", Water, Decoy), "Enchant: could not build linked WaterCannon + Decoy pair");
		if (!Water || !Decoy) return;
		for (ATowerActor* T : { Water, Decoy }) while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
		ATowerActor* Whole = MergedTowers::Merge(*Round, *Water, *Decoy);
		Expect(Whole != nullptr && Whole->Character() != nullptr, "Enchant: failed to merge DunkTank");
		if (!Whole || !Whole->Character()) return;

		ACrowd* C = Round->Crowd();
		FSurfer& Hunter = C->Spawn("CarHunter", 0, 20.f, 0.f, 1.f, 0.f);
		Hunter.Pos = Hunter.Was = Whole->GetActorLocation() + FVector(300., 0., 0.);
		FAttraction PartLure;
		PartLure.Kind = "Fooled"; PartLure.At = Decoy->GetActorLocation(); PartLure.bHunters = true;
		PartLure.Holds = 8; PartLure.Stay = 5.f; PartLure.Walk = 5.f; PartLure.Seconds = 6.f; PartLure.Tower = Decoy->Index;
		const int32 OldLure = C->Attract(MoveTemp(PartLure));
		Expect(C->Lure(Hunter, OldLure) && Hunter.Lure == OldLure, "Enchant: setup failed to lure CarHunter onto Decoy half");
		Hunter.Mood = ESurferMood::Gather;

		TArray<FSurfer*> List = { &Hunter };
		static_cast<FMergedAct*>(Whole->Character())->Enchant(List, Whole->GetActorLocation(), 3.f, ESurferClip::Cheer);
		Expect(!(Hunter.Mood == ESurferMood::Gather && Hunter.Lure == 0), "Enchant: refused lure stranded CarHunter in Gather mood with Lure == 0");
		Expect(Hunter.Lure == OldLure, "Enchant: refused lure should restore original attraction");
		C->StopAttracting(OldLure);
	}

	static void TestBuildUndoSubletHomeSquare()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 932);
		if (!Round || !Car) return;
		int32 SiteIdx = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			if (!Round->TowerAt(i) && TowerFit::Fits(*Round, Round->Map().Sites[i], "HermitCrab")) { SiteIdx = i; break; }
		Expect(SiteIdx != INDEX_NONE, "BuildUndo Sublet: no valid site");
		if (SiteIdx == INDEX_NONE) return;

		ATowerActor* Crab = Round->Build(SiteIdx, "HermitCrab");
		Expect(Crab != nullptr, "BuildUndo Sublet: build failed");
		if (!Crab) return;
		const FTransform HomeStand = Round->Stand(SiteIdx, "HermitCrab");
		Crab->SetActorLocation(HomeStand.GetLocation() + FVector(800., 0., 0.));

		Round->bBuilding = true;
		Round->Phase = ERoundPhase::Ready;
		FBuildUndo Undo;
		auto Snap = Undo.Before(*Round, FBuildUndo::EAction::Sell, *Crab);
		const FTowerSale Sale = FTowerSale::Quote(*Round, *Crab);
		Expect(Sale.First == Crab && AEndless::Of(Round)->SellInBuild(*Crab, Sale.Refund), "BuildUndo Sublet: SellInBuild failed");
		Undo.Done(MoveTemp(Snap));

		ATowerActor* Restored = nullptr;
		Expect(Undo.Restore(*Round, Restored) && Restored != nullptr, "BuildUndo Sublet: Restore failed");
		if (Restored)
			Expect(FVector::Dist2D(Restored->GetActorLocation(), HomeStand.GetLocation()) < 5.f, "BuildUndo Sublet: restored Sublet stranded off its home square");
	}

	static void TestPhonyRateAppliesOnce()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 933);
		if (!Round || !Car) return;
		int32 SiteIdx = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			if (!Round->TowerAt(i) && TowerFit::Fits(*Round, Round->Map().Sites[i], "Decoy")) { SiteIdx = i; break; }
		ATowerActor* Phony = SiteIdx != INDEX_NONE ? Round->Build(SiteIdx, "Decoy") : nullptr;
		Expect(Phony != nullptr, "Phony rate: failed to build Decoy");
		if (!Phony) return;

		Round->Phase = ERoundPhase::Fighting;
		FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 20.f, 0.f, 1.f, 0.f);
		S.Pos = S.Was = Phony->GetActorLocation() + FVector(800., 0., 0.);
		Round->Crowd()->FillCells();
		Phony->Rate = 2.f;
		Phony->Cooldown = 0.f;
		Phony->Think(1.f / 60.f);
		const float Interval = Phony->Stat("Interval", 1.4f);
		Expect(Phony->Cooldown > Interval * 0.85f, "Phony rate: tomato Cooldown divided by Rate on top of Dt * Rate decrement (Rate^2)");
	}

	static void TestMergedRepairPriceAndLimoVip()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 934);
		if (!Round || !Car) return;
		const TGuardValue<float> Chance(FMerged::RoundChance, 100.f);
		ATowerActor* Water = nullptr; ATowerActor* Freezer = nullptr;
		Expect(BuildLinkedPair(*Round, "WaterCannon", "Freezer", Water, Freezer), "Merged repair/VIP: could not build linked WaterCannon + Freezer pair");
		if (!Water || !Freezer) return;
		for (ATowerActor* T : { Water, Freezer }) while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
		ATowerActor* Whole = MergedTowers::Merge(*Round, *Water, *Freezer);
		Expect(Whole != nullptr, "Merged repair/VIP: failed to merge SlushieMachine");
		if (!Whole) return;

		// Broken merged tower repair price must match Whole regardless of which half is queried.
		Whole->HurtTower(100000.f);
		Expect(Whole->IsBroken() && Water->IsBroken() && Freezer->IsBroken(), "Merged repair/VIP: merged tower did not break cleanly");
		const int32 WholePrice = Round->RepairPrice(*Whole);
		Expect(WholePrice == Round->RepairPrice(*Water) && WholePrice == Round->RepairPrice(*Freezer), "Merged repair/VIP: half repair prices disagree with Whole");
		Round->Xp = WholePrice - 1;
		Expect(!Round->PayRepair(*Water) && !Round->HasAffordable(), "Merged repair/VIP: allowed repair below Whole repair price");
		Round->Xp = WholePrice;
		Expect(Round->HasAffordable() && Round->PayRepair(*Water) && !Whole->IsBroken() && Round->Xp == 0, "Merged repair/VIP: repair at Whole price failed");

		// Stretch Limo VIP must pick the merged whole and boost kills from both halves and the whole.
		Car->DriveThis("StretchLimo");
		FNewCars::Reset(*Round);
		Car->PlaceAt(Water->GetActorLocation() + FVector(300., 0., 100.), FVector::ForwardVector, 0.f);
		FNewCars::Advance(*Round, 1.f / 60.f);
		Expect(FNewCars::Worth(*Round, FDamageFrom{ Whole->Index }) > 1.4f, "Merged repair/VIP: Limo VIP missed Whole merged tower");
		Expect(FNewCars::Worth(*Round, FDamageFrom{ Water->Index }) > 1.4f, "Merged repair/VIP: Limo VIP missed first half of merged tower");
		Expect(FNewCars::Worth(*Round, FDamageFrom{ Freezer->Index }) > 1.4f, "Merged repair/VIP: Limo VIP missed second half of merged tower");
	}

	static void TestEndlessBlocksTowedSellAndMove()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 935);
		if (!Round || !Car) return;
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		Car->DriveThis("TowTruck");
		FNewCars::Reset(*Round);

		Round->Xp = 10000;
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE, SiteC = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
		{
			if (Round->TowerAt(i) || !TowerFit::Fits(*Round, Round->Map().Sites[i], "WaterCannon")) continue;
			if (SiteA == INDEX_NONE) SiteA = i;
			else if (SiteB == INDEX_NONE && FVector::Dist2D(Round->Map().Sites[i].Where, Round->Map().Sites[SiteA].Where) > 2500.) SiteB = i;
			else if (SiteB != INDEX_NONE && FVector::Dist2D(Round->Map().Sites[i].Where, Round->Map().Sites[SiteA].Where) > 2500. && FVector::Dist2D(Round->Map().Sites[i].Where, Round->Map().Sites[SiteB].Where) > 2500.) { SiteC = i; break; }
		}
		ATowerActor* TowerA = SiteA != INDEX_NONE ? Round->Build(SiteA, "WaterCannon") : nullptr;
		ATowerActor* TowerB = SiteC != INDEX_NONE ? Round->Build(SiteC, "WaterCannon") : nullptr;
		AEndless* Endless = AEndless::Of(Round);
		Expect(TowerA != nullptr && TowerB != nullptr && SiteB != INDEX_NONE && Endless != nullptr, "Endless tow guard: setup failed");
		if (!TowerA || !TowerB || SiteB == INDEX_NONE || !Endless) return;

		Expect(FTow::Hook(*Round, *TowerA), "Endless tow guard: failed to hook first tower");
		ATowerActor* TowedA = FTow::Load();
		Expect(TowedA != nullptr && TowedA->bTowed, "Endless tow guard: first towed load missing");
		if (TowedA)
		{
			Expect(!Endless->Move(*TowedA, SiteB), "Endless tow guard: allowed moving a towed tower");
			Expect(FTow::Load() == TowedA && Round->AllTowers().Contains(TowedA), "Endless tow guard: moving towed tower orphaned TowTruck load");
		}
		FTow::PutBack(*Round);

		Expect(FTow::Hook(*Round, *TowerB), "Endless tow guard: failed to hook second tower");
		ATowerActor* TowedB = FTow::Load();
		Expect(TowedB != nullptr && TowedB->bTowed, "Endless tow guard: second towed load missing");
		if (TowedB)
		{
			Expect(!Endless->Sell(*TowedB), "Endless tow guard: allowed selling a towed tower");
			Expect(FTow::Load() == TowedB && Round->AllTowers().Contains(TowedB), "Endless tow guard: selling towed tower vanished TowTruck load");
		}
		FTow::PutBack(*Round);
	}

	static void TestBabysitterFiresGroundWeapons()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 936);
		if (!Round || !Car) return;
		Round->Phase = ERoundPhase::Fighting;
		FVector CrowdCenter = FVector::ZeroVector;
		PlaceCarAndCrowd(W, Round, Car, 40.f, 0.f, 0.f, 0, false, false, CrowdCenter);

		AArsenal* Arms = Round->Arms();
		Arms->Load.Give("SeagullSwarm", 1);
		Arms->Load.Give("PopcornCannon", 5);
		Arms->Load.Give("ChainReaction", 1);
		Arms->Refresh();
		Expect(Arms->MakeShot("PopcornCannon").bEvolved, "Babysitter: PopcornCannon did not evolve to Movie Night");
		StepWorld(W, 1.2f);
		// Populate tough ground surfers right under the Babysitter (9 m up).
		TArray<int32> Ids;
		for (int32 i = 0; i < 10; ++i)
		{
			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
			S.MaxHealth = S.Health = 5000.f;
			const float A = (2.f * PI * i) / 10.f;
			const FVector2f P(CrowdCenter.X + FMath::Cos(A) * 140.f, CrowdCenter.Y + FMath::Sin(A) * 140.f);
			S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, CrowdCenter.Z));
			Ids.Add(S.Id);
		}
		Round->Crowd()->FillCells();
		Arms->Elsewhere = FTransform(FRotator::ZeroRotator, CrowdCenter + FVector(0., 0., 900.));
		const bool bGulls = Arms->Fire("SeagullSwarm", Arms->MakeShot("SeagullSwarm"));
		const bool bCorn = Arms->Fire("PopcornCannon", Arms->MakeShot("PopcornCannon"));
		Arms->Elsewhere.Reset();
		Expect(bGulls, "Babysitter: SeagullSwarm failed to target ground surfers from +9 m sleeve height");
		Expect(bCorn, "Babysitter: PopcornCannon failed to fire from Babysitter");
		// Move the car far away so only the tub dropped from Babysitter height can seat these surfers.
		Car->PlaceAt(CrowdCenter + FVector(10000., 0., 0.), FVector::ForwardVector, 0.f);
		StepWorld(W, 0.7f);
		int32 Seated = 0;
		for (const int32 Id : Ids)
		{
			const FSurfer* S = Round->Crowd()->Find(Id);
			if (S && S->Mood == ESurferMood::Held && (S->HoldClip == ESurferClip::LunchSit || S->HoldClip == ESurferClip::LunchChew || S->HoldClip == ESurferClip::LunchChewFast)) ++Seated;
		}
		Expect(Seated > 0, "Babysitter: evolved PopcornCannon Movie Night dropped no tub onto ground surfers");
	}

	static void TestFryingPanFigureEightAndBurnRest()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 937);
		if (!Round || !Car) return;
		Round->Phase = ERoundPhase::Fighting;
		FVector Origin = FVector::ZeroVector;
		PlaceCarAndCrowd(W, Round, Car, 40.f, 0.f, 0.f, 0, false, false, Origin);

		AArsenal* Arms = Round->Arms();
		Arms->Load.Give("FireTrail", 5);
		Arms->Load.Give("LongerLasting", 1);
		Arms->Refresh();
		FLateAct* Pan = Arms->Late("FireTrail");
		Expect(Pan != nullptr, "FryingPan: missing evolved FireTrail act");
		if (!Pan) return;

		const float R1 = 500.f, R2 = 700.f;
		const FVector LobeB = Origin + FVector(0., -R2, 0.);
		FSurfer& Victim = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
		Victim.Pos = Victim.Was = FVector(LobeB.X, LobeB.Y, Round->Crowd()->Ground(FVector2f(LobeB.X, LobeB.Y), Origin.Z));
		Round->Crowd()->FillCells();
		const float StartHp = Victim.Health;

		const FShot Shot = Arms->MakeShot("FireTrail");
		// First lobe CCW around (0, +500) (area +73.5 m^2 < 95 m^2); second lobe CW around (0, -700) (area -147 m^2).
		// At closure, i=0 cancels to -73.5 m^2 (< 95 m^2), while i=9/10 closes the -147 m^2 inner loop.
		for (int32 i = 0; i < 10; ++i)
		{
			const float A = -HALF_PI + (2.f * PI * i) / 10.f;
			const FVector P(Origin.X + FMath::Cos(A) * R1, Origin.Y + R1 + FMath::Sin(A) * R1, Origin.Z);
			Pan->LandedAt(P, Shot);
		}
		for (int32 i = 0; i <= 12; ++i)
		{
			const float A = HALF_PI - (2.f * PI * i) / 12.f;
			const FVector P(Origin.X + FMath::Cos(A) * R2, Origin.Y - R2 + FMath::Sin(A) * R2, Origin.Z);
			Pan->LandedAt(P, Shot);
		}
		StepWorld(W, 1.2f);
		Expect(Victim.Health < StartHp, "FryingPan: figure-8 crossing aborted loop detection before inner valid loop");

		// BurnRest must prune expired entries even while active FireTrail tiles remain.
		const double Now = Arms->Now();
		AArsenal::FFire Tile;
		Tile.W = Shot; Tile.At = Origin; Tile.Radius = 300.f; Tile.Until = Now + 5.0; Tile.Next = Now + 5.0;
		Arms->Fires.Add(Tile);
		Arms->BurnRest.Reset();
		for (int32 i = 1; i <= 600; ++i) Arms->BurnRest.Add(i, Now - 1.0);
		Arms->MoveFire(1.f / 60.f);
		Expect(Arms->BurnRest.Num() == 0, "FireTrail: BurnRest was not pruned while Fires remained non-empty");
	}

	static void TestSunscreenEvolvedFallbackStops()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 938);
		if (!Round || !Car) return;
		Round->Phase = ERoundPhase::Fighting;
		FVector CrowdCenter = FVector::ZeroVector;
		PlaceCarAndCrowd(W, Round, Car, 40.f, 7.f, 0.f, 0, false, false, CrowdCenter);

		AArsenal* Arms = Round->Arms();
		Arms->Load.Give("SunscreenSlick", 5);
		Arms->Load.Give("SpeedIsPower", 1);
		Arms->Refresh();
		Expect(Arms->MakeShot("SunscreenSlick").bEvolved, "Sunscreen Strike!: SunscreenSlick did not evolve to Strike!");
		// Drive briefly to pour slick patches along the road, then place 16 tough surfers on the car's wake.
		const FVector StartAt = Car->GetActorLocation();
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = 0.6f;
		StepWorld(W, 1.2f);
		Car->bAutoDrive = false;
		const FVector PatchAt = FMath::Lerp(StartAt, Car->GetActorLocation(), 0.4);

		TArray<int32> Ids;
		for (int32 i = 0; i < 16; ++i)
		{
			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
			S.MaxHealth = S.Health = 5000.f;
			const float A = (2.f * PI * i) / 16.f;
			const FVector2f P(PatchAt.X + FMath::Cos(A) * 120.f, PatchAt.Y + FMath::Sin(A) * 120.f);
			S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, PatchAt.Z));
			Ids.Add(S.Id);
		}
		Round->Crowd()->FillCells();
		StepWorld(W, 0.4f);
		int32 StoppedFallback = 0, NonHeldHit = 0, Held = 0;
		const double Now = Round->Crowd()->Clock();
		for (const int32 Id : Ids)
		{
			const FSurfer* S = Round->Crowd()->Find(Id);
			if (!S) continue;
			if (S->Mood == ESurferMood::Held) { ++Held; continue; }
			if (S->Health >= S->MaxHealth) continue;
			++NonHeldHit;
			if (S->StopUntil > Now) ++StoppedFallback;
		}
		ExpectText(Held > 0 && NonHeldHit > 0 && StoppedFallback > 0, FString::Printf(TEXT("Sunscreen Strike!: overflow surfers skipped by bowling-ball cap lost slick stop effect (Held=%d NonHeldHit=%d Stopped=%d)"), Held, NonHeldHit, StoppedFallback));
	}

	static void TestKickerFlipsResetOnTakeoff()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 939);
		if (!Round || !Car) return;
		int32 SiteIdx = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			if (!Round->TowerAt(i) && TowerFit::Fits(*Round, Round->Map().Sites[i], "RampTower")) { SiteIdx = i; break; }
		ATowerActor* Ramp = SiteIdx != INDEX_NONE ? Round->Build(SiteIdx, "RampTower") : nullptr;
		Expect(Ramp != nullptr && Ramp->Character() != nullptr, "Kicker FlipsNow: failed to build RampTower");
		if (!Ramp || !Ramp->Character()) return;
		while (Ramp->Tier[0] < 6 && Ramp->CanUpgrade(0)) Ramp->Upgrade(0);

		const auto Launch = [&]
		{
			const FVector OnDeck = Ramp->GetActorTransform().TransformPosition(FVector(0., 0., 150.));
			Car->SetActorLocation(OnDeck);
			Car->State.GroundedWheels = 4;
			Car->State.Velocity = FVector(1000., 0., 0.);
			Ramp->Character()->MeetCar(1.f / 60.f, *Car);
			Car->State.GroundedWheels = 0;
			Car->State.Velocity = FVector(1000., 0., 200.);
			Ramp->Character()->MeetCar(1.f / 60.f, *Car);
		};
		const auto StuntDamage = [&]
		{
			FSurfer& Target = Round->Crowd()->Spawn("SurferNoodles", 0, 20.f, 0.f, 1.f, 0.f);
			Target.MaxHealth = Target.Health = 50000.f;
			Target.Pos = Target.Was = Ramp->GetActorLocation() + FVector(1200., 0., 0.);
			Round->Crowd()->FillCells();
			Ramp->Timers.Reset();
			Launch();
			TArray<FSurfer*> Empty;
			for (int32 i = 0; i < 180; ++i) Ramp->Character()->Think(1.f / 60.f, Empty);
			const float Lost = Target.MaxHealth - Target.Health;
			Target.bDead = true;
			return Lost;
		};

		// Baseline jump with 0 prior flips.
		const float Baseline = StuntDamage();
		// Land with 4 clean flips (sets FlipsNow = 4), then launch a fresh jump without landing yet.
		FBuggyLanding Land; Land.bClean = true; Land.AirTime = 1.5f;
		Ramp->Character()->CarLanded(Land, 4);
		const float AfterPriorFlips = StuntDamage();
		Expect(Baseline > 10.f, "Kicker FlipsNow: stunt cars dealt no damage on baseline takeoff");
		Expect(FMath::IsNearlyEqual(AfterPriorFlips, Baseline, 1.f), "Kicker FlipsNow: fresh takeoff inherited stale flip count from previous jump");
	}

	/** ShoppingCart clones Buggy's car_extras row ("Towers near you save XP faster") and must activate BarSpeed too. */
	static void TestShoppingCartTowerBonus()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 821);
		if (!Round || !Car) return;
		const auto CheckCar = [&](FName Model)
		{
			FRoundSetup S;
			S.Map = "Coast"; S.Difficulty = "Medium"; S.Car = Model; S.Driver = "NanaNitro";
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			Round->UseSetup(S);
			Round->Restart();
			Round->Xp = 50000;
			Car = Round->Car();
			Expect(Car != nullptr && Car->Model().Name == Model, "CartTowerBonus: expected car " + ToUtf8(*Model.ToString()));
			if (!Car) return;
			ATowerActor* T = Round->Build(0, "WaterCannon");
			Expect(T != nullptr, "CartTowerBonus: failed to build tower for " + ToUtf8(*Model.ToString()));
			if (!T) return;
			const FVector At = T->GetActorLocation();
			Car->PlaceAt(At + FVector(1200., 0., 20.), FVector::ForwardVector, 0.f);
			StepWorld(W, 0.1f);
			const float Near = FNewCars::BarSpeed(*Round, *T);
			Expect(FMath::IsNearlyEqual(Near, 1.25f, 0.001f), "CartTowerBonus: " + ToUtf8(*Model.ToString()) + " near tower BarSpeed=" + std::to_string(Near));
			Car->PlaceAt(At + FVector(6500., 0., 20.), FVector::ForwardVector, 0.f);
			StepWorld(W, 0.1f);
			const float Far = FNewCars::BarSpeed(*Round, *T);
			Expect(FMath::IsNearlyEqual(Far, 1.0f, 0.001f), "CartTowerBonus: " + ToUtf8(*Model.ToString()) + " far tower BarSpeed=" + std::to_string(Far));
		};
		CheckCar("Buggy");
		CheckCar("ShoppingCart");
	}

	/** Measure real runtime tuning and stats at L0, L6, L7 and L10 across Engine, Suspension, Tires and Armor. */
	static void TestGarageLevelSevenAndParts()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 822);
		if (!Round || !Car) return;
		const auto RunCar = [&](FName Model, const TMap<FName, int32>& Levels)
		{
			FRoundSetup S;
			S.Map = "Coast"; S.Difficulty = "Medium"; S.Car = Model; S.Driver = "BigTuna"; // no Multiply car stats
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			S.Levels = Levels;
			Round->UseSetup(S);
			Round->Restart();
		};
		const auto Near = [](float A, float B, float Tol = 0.01f) { return FMath::Abs(A - B) <= Tol; };

		// Engine L0 -> L6 -> L7 -> L10 on Buggy (L7 promises 68->76 km/h, +19% pull; L10 promises 76->79 km/h)
		RunCar("Buggy", { { "Engine", 6 } });
		const float Top6 = Round->Car()->Tuning().TopSpeed * 3.6f, Acc6 = Round->Car()->Tuning().EngineAccel;
		RunCar("Buggy", { { "Engine", 7 } });
		const float Top7 = Round->Car()->Tuning().TopSpeed * 3.6f, Acc7 = Round->Car()->Tuning().EngineAccel;
		Expect(Near(Top6, 68.04f, 0.1f) && Near(Top7, 75.6f, 0.1f), "GarageL7: Buggy Engine L6->L7 top speed");
		Expect(Near((Acc7 / Acc6 - 1.f) * 100.f, 19.27f, 0.5f), "GarageL7: Buggy Engine L7 accel +19%");
		RunCar("Buggy", { { "Engine", 10 } });
		Expect(Near(Round->Car()->Tuning().TopSpeed * 3.6f, 79.2f, 0.1f), "GarageL7: Buggy Engine L10 top speed 79.2 km/h");

		// Suspension L6 -> L7 (+18% tricks) and L10 (JumpPower 1.15 -> Gravity / 1.15 => +15% jump height & distance)
		RunCar("Buggy", { { "Suspension", 6 } });
		const float Flip6 = Round->Car()->Tuning().FlipReward, Grav6 = Round->Car()->Tuning().Gravity;
		RunCar("Buggy", { { "Suspension", 7 } });
		const float Flip7 = Round->Car()->Tuning().FlipReward;
		Expect(Near((Flip7 / Flip6 - 1.f) * 100.f, 17.65f, 0.5f), "GarageL7: Buggy Suspension L7 trick boost +18%");
		RunCar("Buggy", { { "Suspension", 10 } });
		Expect(Near(Grav6 / Round->Car()->Tuning().Gravity, 1.15f, 0.005f), "GarageL7: Buggy Suspension L10 +15% jump height/distance");

		// Tires L6 -> L7 (10% faster on sand, 12% more grip)
		RunCar("Buggy", { { "Tires", 6 } });
		const float SandS6 = Round->Car()->Tuning().Sand.TopSpeed, SandG6 = Round->Car()->Tuning().Sand.Grip;
		RunCar("Buggy", { { "Tires", 7 } });
		const float SandS7 = Round->Car()->Tuning().Sand.TopSpeed, SandG7 = Round->Car()->Tuning().Sand.Grip;
		Expect(Near((SandS7 / SandS6 - 1.f) * 100.f, 10.27f, 0.5f), "GarageL7: Buggy Tires L7 sand speed +10%");
		Expect(Near((SandG7 / SandG6 - 1.f) * 100.f, 12.24f, 0.5f), "GarageL7: Buggy Tires L7 sand grip +12%");

		// Armor L6 -> L7 (Repairs 5.2 -> 4.0 s) and L10 (Health 160)
		RunCar("Buggy", { { "Armor", 6 } });
		const float Rep6 = Round->RepairSeconds();
		RunCar("Buggy", { { "Armor", 7 } });
		const float Rep7 = Round->RepairSeconds();
		Expect(Near(Rep6, 5.2f, 0.05f) && Near(Rep7, 4.0f, 0.05f), "GarageL7: Buggy Armor L6->L7 repair time 5.2->4.0 s");
		RunCar("Buggy", { { "Armor", 10 } });
		Expect(Near(Round->CarStats().Health, 160.f, 0.1f), "GarageL7: Buggy Armor L10 health 160");

		// Car-specific upgrades: TowTruck chain (Suspension L2/L6/L9), IceCreamTruck lure (Armor L2/L5/L9), PopcornHarvester mud L7, ShoppingCart clone of Buggy
		RunCar("TowTruck", { { "Suspension", 9 } });
		Expect(Near(Round->CarStats().Stats.FindRef("DragMost"), 16.f, 0.1f), "GarageL7: TowTruck Suspension L9 chain holds 16");
		RunCar("IceCreamTruck", { { "Armor", 9 } });
		Expect(Near(Round->CarStats().Stats.FindRef("LureRadius"), 26.f, 0.1f), "GarageL7: IceCreamTruck Armor L9 lure reaches 26 m");
		RunCar("PopcornHarvester", { { "Tires", 6 } });
		const float Mud6 = Round->Car()->Tuning().Mud.TopSpeed;
		RunCar("PopcornHarvester", { { "Tires", 7 } });
		Expect(Round->Car()->Tuning().Mud.TopSpeed > Mud6 + 0.03f, "GarageL7: PopcornHarvester Tires L7 faster in mud");
		RunCar("ShoppingCart", { { "Engine", 7 }, { "Armor", 7 } });
		Expect(Near(Round->Car()->Tuning().TopSpeed * 3.6f, Top7, 0.1f) && Near(Round->RepairSeconds(), 4.0f, 0.05f), "GarageL7: ShoppingCart upgrades match Buggy");
	}

	/** Verify all 15 drivers work in fresh rounds, after Continue (save/load), in Endless, and across Races. */
	static void TestAllFifteenDriversEveryMode()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 823);
		if (!Round || !Car) return;
		UProfile* Me = UProfile::Get(Round);
		Expect(Me != nullptr, "Drivers15: no profile");
		if (!Me) return;

		const auto StartWith = [&](FName Driver)
		{
			FRoundSetup S;
			S.Map = "Coast"; S.Difficulty = "Medium"; S.Car = "Buggy"; S.Driver = Driver;
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			Round->UseSetup(S);
			Round->Restart();
		};
		const auto Near = [](float A, float B, float Tol = 0.002f) { return FMath::Abs(A - B) <= Tol; };

		// 1. Fresh round: every one of the 15 drivers applies its exact promised bonus.
		StartWith("BigTuna");
		const float BaseBoost = Round->Car()->Tuning().BoostSeconds;
		const float BasePickup = Round->CarStats().PickupRadius;
		Expect(Near(Round->Arms()->Load.Power.Area, 0.10f), "Drivers15: BigTuna Area +0.10");

		StartWith("NanaNitro");
		Expect(Near(Round->Car()->Tuning().BoostSeconds, BaseBoost * 1.15f, 0.01f), "Drivers15: NanaNitro BoostSeconds x1.15");

		StartWith("DJCoconut");
		Expect(Near(Round->Arms()->Load.Power.FireRate, 0.08f), "Drivers15: DJCoconut FireRate +0.08");

		StartWith("CaptainCrumbs");
		Expect(Near(Round->CarStats().PickupRadius, BasePickup * 1.30f, 0.01f), "Drivers15: CaptainCrumbs PickupRadius x1.30");

		StartWith("Pinchy");
		Expect(Near(Round->Arms()->Load.Power.CritChance, 0.06f) && Near(Round->Arms()->Load.Power.CritDamage, 2.5f), "Drivers15: Pinchy CritChance +0.06 & 2.5x");

		StartWith("ProfessorPuddle");
		Expect(Near(Round->Arms()->Load.Power.Duration, 0.12f), "Drivers15: ProfessorPuddle Duration +0.12");

		StartWith("TinaTorque");
		Expect(Near(Round->Arms()->Load.Power.DamageTaken, -0.10f), "Drivers15: TinaTorque DamageTaken -0.10");
		const float BeforeHit = Round->CarHealth();
		// Use "Other" so the per-second crowd damage cap (CarLasts) doesn't clamp the single test hit at t=0.
		Round->HurtCar(10.f, TEXT("Other"));
		Expect(Near(BeforeHit - Round->CarHealth(), 9.f, 0.05f), "Drivers15: TinaTorque actually reduces car damage by 10%");

		StartWith("LuckyLou");
		Expect(Near(Round->Arms()->Load.Power.Luck, 0.12f), "Drivers15: LuckyLou Luck +0.12");

		StartWith("SirFloats");
		Round->StartWave();
		const float HpShield = Round->CarHealth();
		Round->HurtCar(15.f, TEXT("Other"));
		Expect(Near(Round->CarHealth(), HpShield, 0.01f), "Drivers15: SirFloats ignores first hit of wave");
		Round->HurtCar(15.f, TEXT("Other"));
		Expect(Near(HpShield - Round->CarHealth(), 15.f, 0.05f), "Drivers15: SirFloats takes second hit");

		StartWith("Kevin");
		Expect(!Round->ActingDriver().IsNone() && Round->ActingDriver() != "Kevin", "Drivers15: Kevin draws another driver");

		StartWith("Brrnard");
		Expect(Near(Round->Arms()->Load.Power.HitSlow, 0.08f), "Drivers15: Brrnard HitSlow +0.08");

		StartWith("ScaredyCrow");
		Expect(Near(Round->Arms()->Load.Power.Thorns, 0.08f), "Drivers15: ScaredyCrow Thorns +0.08");

		StartWith("BellaForte");
		Expect(Near(Round->Arms()->Load.Power.BoostRefill, 0.12f), "Drivers15: BellaForte BoostRefill +0.12");
		Expect(Near(Round->Car()->GetBoostGain(), AArsenal::RoundBoostGain() * 1.12f, 0.01f), "Drivers15: BellaForte BoostGain +12%");

		StartWith("CaptainJetlag");
		Expect(Near(Round->Arms()->Load.Power.DamageAtTopSpeed, 0.12f), "Drivers15: CaptainJetlag DamageAtTopSpeed +0.12");

		StartWith("AuntieGravity");
		Expect(Near(Round->Arms()->Load.Power.AirDamage, 0.30f), "Drivers15: AuntieGravity AirDamage +0.30");

		// 2. Continue (save & load): driver bonuses, Kevin's drawn driver, and SirFloats's shield state survive.
		const auto SaveAndReload = [&](FName Driver, TFunctionRef<void()> AfterStart, TFunctionRef<void()> Verify)
		{
			StartWith(Driver);
			Round->StartWave();
			Round->SkipQueue();
			RoundClock::SendHome(*Round->Crowd());
			StepWorld(W, 0.2f);
			AfterStart();
			const TSharedRef<FJsonObject> Saved = FRoundSave::Snap(*Round, *Me);
			FString Why;
			Expect(FMoments::Start(*Round, Saved, Why), "Drivers15 Continue (" + ToUtf8(*Driver.ToString()) + "): " + ToUtf8(*Why));
			Verify();
		};
		SaveAndReload("NanaNitro", [] {}, [&] { Expect(Near(Round->Car()->Tuning().BoostSeconds, BaseBoost * 1.15f, 0.01f), "Drivers15 Continue: NanaNitro kept BoostSeconds"); });
		SaveAndReload("BellaForte", [] {}, [&] { Expect(Near(Round->Car()->GetBoostGain(), AArsenal::RoundBoostGain() * 1.12f, 0.01f), "Drivers15 Continue: BellaForte kept BoostGain"); });
		FName KevinBefore;
		SaveAndReload("Kevin", [&] { KevinBefore = Round->ActingDriver(); }, [&] { Expect(Round->ActingDriver() == KevinBefore && !KevinBefore.IsNone(), "Drivers15 Continue: Kevin kept acting driver"); });
		SaveAndReload("SirFloats", [&] { Round->HurtCar(10.f, TEXT("Other")); }, [&]
		{
			const float Hp = Round->CarHealth();
			Round->HurtCar(10.f, TEXT("Other"));
			Expect(Near(Hp - Round->CarHealth(), 10.f, 0.05f), "Drivers15 Continue: SirFloats spent shield stays spent until next wave");
		});

		// 3. Endless: SirFloats shield refreshes on every endless wave, NanaNitro & BellaForte stay active.
		StartWith("SirFloats");
		Round->SkipTo(Round->WaveCount());
		Round->StartWave(); Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); Round->CheckEnd();
		Round->KeepGoing();
		Round->StartWave();
		const float EndlessHp = Round->CarHealth();
		Round->HurtCar(15.f, TEXT("Other"));
		Expect(Near(Round->CarHealth(), EndlessHp, 0.01f), "Drivers15 Endless: SirFloats shield refreshes on endless wave");

		// 4. After a race: profile keeps selected driver across FinishRace.
		Me->UnlockEverything();
		FMenuPick Pick = Me->Loadout();
		Pick.Driver = "BellaForte";
		Me->Choose(Pick);
		Me->FinishRace("SaltRush", "Redwater", true, 3, "SaltRush", 45.f);
		Expect(Me->Loadout().Driver == "BellaForte", "Drivers15 AfterRace: FinishRace preserves selected driver");
	}

	static void TestRoofTowerCopiesNewerTowers()
	{
		const auto CheckNewerTower = [](int32 Seed, FName Kind, int32 Mode)
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* W = OpenCleanCoast(Round, Car, Seed);
			if (!Round || !Car) return;
			Round->Phase = ERoundPhase::Fighting;
			Round->Xp = 10000;
			FVector CrowdCenter = FVector::ZeroVector;
			PlaceCarAndCrowd(W, Round, Car, 40.f, 0.f, 0.f, 0, false, false, CrowdCenter);

			int32 FarSite = INDEX_NONE; double BestDist = -1.;
			for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
			{
				if (Round->TowerAt(i) || !TowerFit::Fits(*Round, Round->Map().Sites[i], Kind)) continue;
				const double D = FVector::Dist2D(Round->Map().Sites[i].Where, CrowdCenter);
				if (D > BestDist) { BestDist = D; FarSite = i; }
			}
			ATowerActor* Built = FarSite != INDEX_NONE ? Round->Build(FarSite, Kind) : nullptr;
			ExpectText(Built != nullptr, FString::Printf(TEXT("RoofTower: failed to build %s"), *Kind.ToString()));
			if (!Built) return;
			if (Built->CanUpgrade(0)) Built->Upgrade(0);
			Built->Cooldown = 999.f;

			AArsenal* Arms = Round->Arms();
			Arms->Load.Give("RoofTower", 1);
			Arms->Refresh();
			StepWorld(W, 0.1f); // triggers initial TakeAfter()

			FSurfer& S = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
			S.MaxHealth = S.Health = 5000.f;
			S.Pos = S.Was = CrowdCenter;
			const int32 Id = S.Id;
			Round->Crowd()->FillCells();
			Expect(Arms->Fire("RoofTower", Arms->MakeShot("RoofTower")), "RoofTower: failed to fire");
			StepWorld(W, 0.8f);

			const FSurfer* Found = Round->Crowd()->Find(Id);
			ExpectText(Found != nullptr, FString::Printf(TEXT("RoofTower: %s test target missing"), *Kind.ToString()));
			if (!Found) return;
			const double Now = Round->Crowd()->Clock();
			const bool bOk = Mode == 0 ? (Found->StopUntil > Now && Found->WetUntil <= Now)
				: Mode == 1 ? (Found->WornUntil > Now && Found->WetUntil <= Now)
				: (Found->SlowUntil > Now && Found->WetUntil <= Now);
			ExpectText(bOk, FString::Printf(TEXT("RoofTower: did not copy %s (Stop=%.2f Worn=%.2f Slow=%.2f Wet=%.2f Now=%.2f)"),
				*Kind.ToString(), Found->StopUntil, Found->WornUntil, Found->SlowUntil, Found->WetUntil, Now));
		};

		CheckNewerTower(941, "UrchinNursery", 0);
		CheckNewerTower(945, "ShirtCannon", 1);
		CheckNewerTower(946, "Signpost", 2);
	}

	static void TestHomeCarsAndMotoTreatMergedAsWhole()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 942);
		if (!Round || !Car) return;
		const TGuardValue<float> Chance(FMerged::RoundChance, 100.f);
		ATowerActor* Water = nullptr; ATowerActor* Freezer = nullptr;
		Expect(BuildLinkedPair(*Round, "WaterCannon", "Freezer", Water, Freezer), "Merged cars: failed to build linked pair");
		if (!Water || !Freezer) return;
		for (ATowerActor* T : { Water, Freezer }) while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
		ATowerActor* Whole = MergedTowers::Merge(*Round, *Water, *Freezer);
		Expect(Whole != nullptr, "Merged cars: failed to merge SlushieMachine");
		if (!Whole) return;
		const FVector ToWater = (Water->GetActorLocation() - Whole->GetActorLocation()).GetSafeNormal2D();
		Expect(FVector::Dist2D(Water->GetActorLocation(), Whole->GetActorLocation()) > 250., "Merged cars: halves too close for edge test");

		// ---- Motorcycle Delivery (Reach = 20 m)
		Car->DriveThis("Motorcycle");
		FNewCars::Reset(*Round);
		Car->PlaceAt(Whole->GetActorLocation() + ToWater * (20.f * 100.f + 150.f), FVector::ForwardVector, 12.f);
		Car->State.Velocity = FVector(1200., 0., 0.);
		FNewCars::Advance(*Round, 1.f / 60.f);
		Expect(Water->Rate < 1.05f, "Merged cars: Motorcycle Delivery boosted hidden merged half outside Whole reach");

		Car->PlaceAt(Whole->GetActorLocation() + FVector(300., 0., 100.), FVector::ForwardVector, 12.f);
		Car->State.Velocity = FVector(1200., 0., 0.);
		FNewCars::Advance(*Round, 1.f / 60.f);
		Expect(Whole->Rate > 1.2f && Water->Rate > 1.2f && Freezer->Rate > 1.2f, "Merged cars: Motorcycle Delivery did not boost Whole and both halves together");

		// ---- Runaway Piano Encore (Reach = 30 m)
		Car->DriveThis("RunawayPiano");
		FNewCars::Reset(*Round);
		FHomeCars::Reset();
		Whole->Cooldown = Water->Cooldown = Freezer->Cooldown = 5.f;
		Car->PlaceAt(Whole->GetActorLocation() + ToWater * (30.f * 100.f + 150.f), FVector::ForwardVector, 0.f);
		Round->Crowd()->PassTime(0.25f);
		FHomeCars::Advance(*Round, *Car, 0.25f);
		Expect(Water->Cooldown > 4.f, "Merged cars: Runaway Piano Encore triggered hidden merged half outside Whole reach");

		Car->PlaceAt(Whole->GetActorLocation() + FVector(300., 0., 100.), FVector::ForwardVector, 0.f);
		Round->Crowd()->PassTime(0.25f);
		FHomeCars::Advance(*Round, *Car, 0.25f);
		Expect(Whole->Cooldown <= 0.01f && Water->Cooldown <= 0.01f && Freezer->Cooldown <= 0.01f, "Merged cars: Runaway Piano Encore did not reload Whole and both halves");

		// ---- Lost Luggage LostAndFound (Reach = 12 m)
		Car->DriveThis("LostLuggage");
		FNewCars::Reset(*Round);
		FHomeCars::Reset();
		Water->Bar = Freezer->Bar = 0.f;
		Car->PlaceAt(Whole->GetActorLocation() + ToWater * (12.f * 100.f + 150.f), FVector::ForwardVector, 12.f);
		Car->State.Velocity = FVector(1200., 0., 0.);
		Round->Crowd()->PassTime(0.25f);
		FHomeCars::Advance(*Round, *Car, 0.25f);
		Expect(Water->Bar <= 0.01f && Freezer->Bar <= 0.01f, "Merged cars: Lost Luggage fed hidden merged half outside Whole reach");

		Car->PlaceAt(Whole->GetActorLocation() + FVector(300., 0., 100.), FVector::ForwardVector, 12.f);
		Car->State.Velocity = FVector(1200., 0., 0.);
		Round->Crowd()->PassTime(0.25f);
		FHomeCars::Advance(*Round, *Car, 0.25f);
		const int32 FedHalves = (Water->Bar > 0.f ? 1 : 0) + (Freezer->Bar > 0.f ? 1 : 0);
		ExpectText(FedHalves == 1, FString::Printf(TEXT("Merged cars: Lost Luggage should feed a merged tower once (fed %d halves)"), FedHalves));
	}

	static void TestGrandpaWakesOnceAndGoatRuns()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 943);
		if (!Round || !Car) return;
		AItemThrower* Thrower = Round->Items();
		USoundBoard* Board = Round->GetSounds();
		Expect(Thrower != nullptr && Board != nullptr, "Grandpa wake sound: missing Items or SoundBoard");
		if (!Thrower || !Board) return;

		TMap<FName, int32> Sounds;
		Board->Requested = [&](FName Name) { ++Sounds.FindOrAdd(Name); };

		Round->StartWave();
		StepWorld(W, 0.1f);
		Round->Crowd()->Clear();
		FVector CrowdCenter = FVector::ZeroVector;
		PlaceCarAndCrowd(W, Round, Car, 220.f, 0.f, 0.f, 2, false, false, CrowdCenter);
		StepWorld(W, 0.1f);

		Thrower->Press(0, EKeys::Q);
		Thrower->Aim(FVector2f::ZeroVector, 0.25f);
		Thrower->Throw(0, CrowdCenter, false);
		Thrower->Cancel();
		StepWorld(W, 2.5f);
		Expect(Sounds.FindRef("GrandpaWakes") == 0, "Grandpa wake sound: woke early while asleep");

		const FVector2f GrandpaAt = Thrower->LastAt(0);
		const FVector2f WakeSpot = GrandpaAt.IsNearlyZero() ? FVector2f(CrowdCenter.X, CrowdCenter.Y) : GrandpaAt;
		for (int32 i = 0; i < 8; ++i)
		{
			const float A = float(i) * (2.f * PI / 8.f);
			const FVector2f P = WakeSpot + FVector2f(FMath::Cos(A) * 120.f, FMath::Sin(A) * 120.f);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, 226.f, 0.f, 1.f, 0.1f);
			S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + S.Lift);
			Round->Crowd()->Stop(S, 3.f, false);
			++Round->WaveSize;
		}
		Round->Crowd()->FillCells();
		StepWorld(W, 3.5f);
		const int32 Wakes = Sounds.FindRef("GrandpaWakes");
		const int32 Shouts = Sounds.FindRef("GrandpaShouts");
		ExpectText(Wakes == 1 && Shouts == 1, FString::Printf(TEXT("Grandpa wake sound: expected 1 wake & 1 shout, got Wakes=%d Shouts=%d"), Wakes, Shouts));
	}

	static void TestEndlessReactionsMergedAndNewerTowers()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 944);
		if (!Round || !Car) return;
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Fighting;
		const TGuardValue<float> Chance(FMerged::RoundChance, 100.f);
		AEndless* Endless = AEndless::Of(Round);
		Expect(Endless != nullptr, "Endless reactions: AEndless missing");
		if (!Endless) return;

		ATowerActor* Water = nullptr; ATowerActor* Freezer = nullptr;
		Expect(BuildLinkedPair(*Round, "WaterCannon", "Freezer", Water, Freezer), "Endless reactions: failed to build linked pair");
		if (!Water || !Freezer) return;
		for (ATowerActor* T : { Water, Freezer }) while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
		ATowerActor* Whole = MergedTowers::Merge(*Round, *Water, *Freezer);
		Expect(Whole != nullptr, "Endless reactions: failed to merge SlushieMachine");
		if (!Whole) return;

		const TArray<EReaction> Opened = Endless->Opens("SlushieMachine");
		Expect(Opened.Contains(EReaction::BellyFlop) && Opened.Contains(EReaction::Curling), "Endless reactions: Opens(SlushieMachine) missed Wet/Cold reactions with Ram");

		// Merged tower hit leaves both halves' states (Wet + Cold) and reacts with incoming Hot.
		FSurfer& S1 = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
		S1.MaxHealth = S1.Health = 5000.f;
		S1.Pos = S1.Was = Whole->GetActorLocation() + FVector(300., 0., 0.);
		AEndless::Touched(Round, S1, FDamageFrom{ Whole->Index });
		AEndless::Touched(Round, S1, FDamageFrom{ INDEX_NONE, "FireTrail" });
		StepWorld(W, 0.1f);
		const int32 HotMask = (1 << (int32)EReaction::Geyser) | (1 << (int32)EReaction::IceCrack);
		Expect((Endless->Seen & HotMask) != 0, "Endless reactions: merged SlushieMachine hit did not react with Hot");

		// Second hit from SlushieMachine reacts Wet + Cold -> Popsicle.
		FSurfer& S2 = Round->Crowd()->Spawn("SurferNoodles", 0, 40.f, 0.f, 1.f, 0.f);
		S2.MaxHealth = S2.Health = 5000.f;
		S2.Pos = S2.Was = Whole->GetActorLocation() + FVector(400., 0., 0.);
		AEndless::Touched(Round, S2, FDamageFrom{ Whole->Index });
		AEndless::Touched(Round, S2, FDamageFrom{ Whole->Index });
		StepWorld(W, 0.1f);
		Expect((Endless->Seen & (1 << (int32)EReaction::Popsicle)) != 0, "Endless reactions: merged SlushieMachine did not leave both Wet and Cold");

		// All 5 newer towers must leave a valid state.
		for (const FName Kind : { FName("UrchinNursery"), FName("HermitCrab"), FName("ShirtCannon"), FName("Signpost"), FName("Bank") })
			ExpectText(AEndless::LeftBy(Kind) != ESurferState::Num, FString::Printf(TEXT("Endless reactions: %s has no state in data/leaves.csv"), *Kind.ToString()));
	}

	static void TestWorldOffPagesToRound()
	{
		FWorldOff::ForcePhone = 1;
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 825);
		if (!Round || !Car) { FWorldOff::ForcePhone = -1; return; }
		UWorld* W = Round->GetWorld();
		UGameViewportClient* VP = NewObject<UGameViewportClient>(W);
		W->GameViewport_ = VP;
		if (GEngine) GEngine->GameViewport = VP;

		ARoundController* RC = W->SpawnActor<ARoundController>();
		W->Player_ = RC;
		RC->Round = Round;
		TSharedPtr<SMenuScreens> Menu = MakeShared<SMenuScreens>();
		Menu->Construct(SMenuScreens::FArguments(), RC);
		Menu->Round = Round;
		Menu->bArriving = false;
		Menu->Pick.Map = Round->MapName();
		Menu->Pick.Difficulty = "Medium";
		Menu->Pick.Car = "Buggy";
		Menu->Pick.Driver = "NanaNitro";
		RC->Menus = Menu;

		FWorldOff::Reset();
		FWorldOff::bStill = true;
		FWorldOff::bSoftBackdrops = true;
		FWorldOff::RestPictures = 10;

		const auto CheckLive = [&](const std::string& Label)
		{
			FWorldOff::Update(W);
			Expect(!FWorldOff::Is() && !FWorldOff::HasStill() && !VP->bDisableWorldRendering, Label + ": world must be drawn");
		};
		const auto CheckOpaque = [&](const std::string& Label)
		{
			FWorldOff::Update(W);
			Expect(FWorldOff::Is() && !FWorldOff::HasStill() && VP->bDisableWorldRendering, Label + ": opaque page must disable world");
		};
		const auto CheckStill = [&](bool bExpectSoft, const std::string& Label)
		{
			FWorldOff::Update(W);
			Expect(FWorldOff::Is() && FWorldOff::HasStill() && FWorldOff::IsSoft() == bExpectSoft && VP->bDisableWorldRendering, Label + ": still cover mismatch");
		};

		// 1. Every opaque full-screen page closing straight into a round on the already-loaded map.
		const EMenu OpaquePages[] = { EMenu::Title, EMenu::Map, EMenu::Hard, EMenu::Ride, EMenu::Towers, EMenu::Garage, EMenu::Meet };
		for (const EMenu P : OpaquePages)
		{
			Menu->From = EMenu::Title;
			Menu->Open(P);
			CheckOpaque("opaque page " + std::to_string(int(P)));
			Menu->Open(EMenu::None);
			CheckLive("closing opaque page " + std::to_string(int(P)) + " straight into round");
		}
		// Settings & Book opened from Title -> straight into round.
		for (const EMenu P : { EMenu::Settings, EMenu::Book })
		{
			Menu->From = EMenu::Title;
			Menu->Open(P);
			Menu->Tabs = 0;
			CheckOpaque("title-side settings/book");
			Menu->Open(EMenu::None);
			CheckLive("closing title-side settings/book into round");
		}

		// 2. Real Continue of a saved round on the already-loaded map (FRoundSave::Keep -> Title opaque -> Menu->Continue() -> live world).
		Menu->StartRound();
		Round->bEndlessHealth = false;
		Round->StartWave();
		Round->SkipQueue();
		RoundClock::SendHome(*Round->Crowd());
		StepWorld(W, 0.25f);
		UProfile* Prof = UProfile::Get(W);
		Expect(Prof != nullptr && FRoundSave::CanKeep(*Round), "saved round can be kept after wave 1");
		if (Prof && FRoundSave::CanKeep(*Round))
		{
			FRoundSave::Get().Keep(*Round, *Prof);
			FRoundSave::Get().Finish();
			Expect(Menu->HasContinue(), "Title shows Continue for the saved round");
			Menu->Open(EMenu::Title);
			CheckOpaque("Title opaque before Continue");
			Menu->Continue();
			Menu->Watch(1.f / 60.f);
			StepWorld(W, 0.05f);
			Expect(!Menu->IsOpen(), "Continue closed Title into the round");
			CheckLive("Continue saved round onto loaded map draws live world");
			FRoundSave::Get().Forget(Prof);
		}

		// 3. Pause -> Settings (opaque) -> Settings Picture (LIVE!) -> Pause (sharp still) -> Resume (LIVE!).
		Menu->From = EMenu::None;
		Menu->PauseGame();
		CheckStill(false, "Pause sharp still");
		Menu->OpenSettings(0);
		CheckOpaque("in-round Settings Comfort opaque on phone");
		Menu->Tabs = 3; // Picture tab: live round shows beside it!
		Expect(Menu->ShowsPicture(), "Menu->ShowsPicture() active on phone Settings tab 3");
		CheckLive("in-round Settings Picture tab keeps world drawn");
		Menu->Open(EMenu::Pause);
		CheckStill(false, "returning from Picture tab to Pause restores sharp still");
		Menu->Resume();
		CheckLive("resuming from Pause draws live world");

		// 4. Same-frame page swaps: Pause -> Book -> None; Title -> Pause -> None.
		Menu->From = EMenu::Pause;
		Menu->Page = EMenu::Pause; FWorldOff::Update(W);
		Menu->Page = EMenu::Book; CheckOpaque("same-frame Pause -> Book");
		Menu->Page = EMenu::None; CheckLive("same-frame Book -> None");

		Menu->Page = EMenu::Title; FWorldOff::Update(W);
		Menu->Page = EMenu::Pause; CheckStill(false, "same-frame Title -> Pause");
		Menu->Page = EMenu::None; CheckLive("same-frame Pause -> None");

		// 5. Runaway chest opening a page in the middle of a round:
		//    Must keep the world LIVE so the chest trips and wiggles on real time behind its cards,
		//    still allow Pause over it (sharp still) -> back to live runaway chest -> close both picks -> live round!
		Round->StartWave();
		StepWorld(W, 0.1f);
		ASurprises* Surprises = ASurprises::Of(Round);
		if (!Surprises) { Surprises = W->SpawnActor<ASurprises>(); Surprises->Round = Round; }
		Surprises->NewRound();
		Surprises->Chest.CatchNow(*Round);
		Expect(Round->IsPicking() && ASurprises::Header(*Round) != nullptr, "Runaway chest opened mid-round loot page");
		CheckLive("Runaway chest keeps world live while tripping/spilled behind cards");
		Menu->PauseGame();
		CheckStill(false, "Pause over Runaway chest takes sharp still");
		Menu->Resume();
		Expect(Round->IsPicking() && ASurprises::Header(*Round) != nullptr, "Runaway chest still open after resuming Pause");
		CheckLive("Resuming Pause back to Runaway chest keeps world live");
		// Pick both runaway chest rewards (first pick opens second via ASurprises::PickDone, second closes loot).
		for (int32 PickIdx = 0; PickIdx < 4 && Round->IsPicking(); ++PickIdx)
		{
			Round->Loot()->Take(0);
			Round->Loot()->Close();
			FWorldOff::Update(W);
		}
		Expect(!Round->IsPicking(), "Runaway chest finished all picks cleanly");
		CheckLive("Closing Runaway chest returns to live round");
		// Let the runaway chest finish lying there and vanish before opening a regular chest.
		Surprises->Chest.TakeAway(*Round);
		Expect(ASurprises::Header(*Round) == nullptr, "Runaway chest cleared before regular chest");

		// Regular chest mid-round: soft still, Pause over it -> sharp still -> back to regular chest soft still -> close -> live.
		Round->Loot()->Open(false);
		Expect(Round->IsPicking() && ASurprises::Header(*Round) == nullptr, "Regular chest opened mid-round");
		CheckStill(true, "regular Chest soft still");
		Menu->PauseGame();
		CheckStill(false, "regular Chest -> Pause sharp still");
		Menu->Resume();
		CheckStill(true, "Pause -> back to regular Chest soft still");
		Round->Loot()->Take(0);
		Round->Loot()->Close();
		Expect(!Round->IsPicking(), "Regular chest closed cleanly");
		CheckLive("closing regular Chest draws live world");

		// 6. Real "Again" directly after a defeat: hurt tank to 0 -> Result opens -> Soft still -> Menu->StartRound() -> live round!
		Round->bEndlessHealth = false;
		Round->HurtTank(1000000.f, FVector::ZeroVector);
		Expect(Round->IsOver() && Round->GetPhase() == ERoundPhase::Lost, "Round ended in defeat");
		Menu->Watch(0.1f);
		Menu->Now += 2.0;
		Menu->Watch(0.1f);
		Expect(Menu->Current() == EMenu::Result && !Menu->WonLast(), "Defeat opened Result page");
		CheckStill(true, "Defeat Result soft still");
		Menu->StartRound();
		Menu->Watch(1.f / 60.f);
		StepWorld(W, 0.05f);
		Expect(!Menu->IsOpen() && !Round->IsOver(), "Again after defeat started a fresh live round");
		CheckLive("Again directly after defeat draws live world");

		// Again after a win (sharp still -> live) and Go on in Endless (soft still -> live).
		Menu->Page = EMenu::Result;
		Menu->Last.bWon = true;
		Round->bEndless = false;
		CheckStill(false, "Victory Result sharp still");
		Menu->StartRound();
		Menu->Watch(1.f / 60.f);
		CheckLive("Again after Win draws live world");

		Menu->Page = EMenu::Result;
		Menu->Last.bWon = true;
		Round->bEndless = true;
		CheckStill(true, "Endless Result soft still");
		Menu->Open(EMenu::None);
		CheckLive("Go on in Endless draws live world");

		// 7. F1 open overrides any cover/opaque page so live tweaks show immediately, and live bStill toggle restores world.
		Menu->Open(EMenu::Pause);
		CheckStill(false, "Pause before F1");
		UTunePanel* Panel = W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
		if (Panel)
		{
			Panel->bOpen = true;
			CheckLive("F1 open over Pause draws live world");
			Panel->bOpen = false;
			CheckStill(false, "closing F1 over Pause restores sharp still");
		}
		FWorldOff::bStill = false;
		CheckLive("live F1 bStill=false restores live world over Pause");
		Menu->Open(EMenu::Title);
		CheckOpaque("opaque Title stays off even when bStill=false");
		FWorldOff::bStill = true;
		Menu->Open(EMenu::None);
		CheckLive("final live check");

		// 8. App going into background and returning.
		Menu->Open(EMenu::Pause);
		CheckStill(false, "Pause before background");
		FWorldOff::SetBackground(true);
		Expect(!FWorldOff::Is() && !FWorldOff::HasStill() && !VP->bDisableWorldRendering, "background drops still and clears world-off");
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "staying in background never re-disables or captures");
		FWorldOff::SetBackground(false);
		Expect(FWorldOff::Is() && FWorldOff::HasStill() && !FWorldOff::IsSoft() && VP->bDisableWorldRendering, "returning to foreground on Pause re-captures fresh sharp still");
		// Background -> unpause while away -> foreground: world must be drawn!
		FWorldOff::SetBackground(true);
		Menu->Page = EMenu::None;
		FWorldOff::SetBackground(false);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "returning to foreground directly into round draws live world");

		FWorldOff::Reset();
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "Reset restores live world");
		FWorldOff::ForcePhone = -1;
	}

	static void TestWorldOffRacesAndBackground()
	{
		FWorldOff::ForcePhone = 1;
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 826);
		if (!Round || !Car) { FWorldOff::ForcePhone = -1; return; }
		UWorld* W = Round->GetWorld();
		UGameViewportClient* VP = NewObject<UGameViewportClient>(W);
		W->GameViewport_ = VP;
		if (GEngine) GEngine->GameViewport = VP;

		// Build a real race director, track, controller, and screens for a full race lifecycle -> finish -> Again.
		ARaceTrack* Track = W->SpawnActor<ARaceTrack>();
		Track->TrackName = "SaltRush";
		Track->First = 0.f; Track->Step = 10.f; Track->Length = 100.f;
		for (int32 i = 0; i <= 10; ++i)
		{
			Track->Points.Add(FVector(i * 1000., 0., 100.));
			Track->Half.Add(8.f);
			Track->Bank.Add(0.f);
		}
		Track->Grid.Add(FTransform(FVector(0, 0, 100)));

		ARaceGameMode* Mode = W->SpawnActor<ARaceGameMode>();
		ARaceDirector* Race = W->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		Race->Track = Track;
		Race->Sound = NewObject<URaceSound>(Race);
		Race->Sound->Race = Race;
		Race->Phase = ERacePhase::Race;
		Race->Clock = 35.f;
		Race->DoneAge = 0.f;
		FRacer& PlayerRacer = Race->Racers.AddDefaulted_GetRef();
		PlayerRacer.Id = 0;
		PlayerRacer.bPlayer = true;
		PlayerRacer.Car = Car;
		PlayerRacer.Place = 1;
		PlayerRacer.Spot.S = 105.f;
		PlayerRacer.Vel = FVector(1800, 0, 0);
		Race->PlayerId = 0;
		Mode->Director = Race;
		W->Mode_ = Mode;

		ARaceController* RacePC = W->SpawnActor<ARaceController>();
		RacePC->Possess(Car);
		W->Player_ = RacePC;
		TSharedPtr<SRaceScreens> Screens = MakeShared<SRaceScreens>();
		Screens->Construct(SRaceScreens::FArguments(), RacePC);
		Screens->Race = Race;
		RacePC->Panel = Screens;

		FWorldOff::Reset();
		FWorldOff::bStill = true;

		// 1. Live racing draws the world.
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "active race draws live world");

		// 2. Race Pause -> sharp still -> Race Settings Comfort (still) -> Race Settings Picture (LIVE!) -> Resume (LIVE!).
		RacePC->Stop(true);
		Expect(FWorldOff::Is() && FWorldOff::HasStill() && !FWorldOff::IsSoft() && VP->bDisableWorldRendering, "Race Pause takes sharp still");

		Screens->Settings.Open(RacePC);
		Screens->Settings.Turn(0);
		FWorldOff::Update(W);
		Expect(FWorldOff::Is() && FWorldOff::HasStill() && VP->bDisableWorldRendering, "Race Settings Comfort keeps sharp still");

		Screens->Settings.Turn(3); // Picture tab
		Expect(Screens->ShowsPicture(), "SRaceScreens::ShowsPicture active on tab 3");
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "Race Settings Picture tab draws live race");

		Screens->Settings.Close();
		RacePC->Stop(false);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "resuming race draws live world");

		// 3. Whole race to the finish with its finish page:
		//    Finish() -> EndRace() (ERacePhase::Done, DoneAge=0) -> coasting (<= 2.3s) stays LIVE -> settled (> 2.3s) takes sharp still -> Again() restores LIVE!
		Race->Finish(Race->Racers[Race->PlayerId]);
		Expect(Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() == 0.f, "Finish() transitioned race to Done finish page");
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "Race Finish at t=0 keeps live coasting world");

		Race->DoneAge = 1.5f;
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "Race Finish coasting at 1.5s keeps live world");

		Race->DoneAge = 2.6f;
		FWorldOff::Update(W);
		Expect(FWorldOff::Is() && FWorldOff::HasStill() && !FWorldOff::IsSoft() && VP->bDisableWorldRendering, "settled Race Finish (> 2.3s) uses sharp still");

		// Clicking "Race again" from the settled finish page calls ARaceController::Again() -> Race->Restart() -> live countdown!
		RacePC->Again();
		Expect(Race->GetPhase() == ERacePhase::Count && Race->GetDoneAge() == 0.f, "Again() restarted race into countdown");
		Expect(!FWorldOff::Is() && !FWorldOff::HasStill() && !VP->bDisableWorldRendering, "Race Again from finish page draws live world immediately");

		// 4. App background during Race Pause -> foreground resume -> live racing.
		Race->Phase = ERacePhase::Race;
		RacePC->Stop(true);
		Expect(FWorldOff::Is() && VP->bDisableWorldRendering, "Race Pause off before background");
		FWorldOff::SetBackground(true);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "background clears race world-off");
		FWorldOff::SetBackground(false);
		Expect(FWorldOff::Is() && FWorldOff::HasStill() && VP->bDisableWorldRendering, "foreground on Race Pause restores sharp still");
		RacePC->Stop(false);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "unpausing race after foreground draws live world");

		// 5. Leaving level via Reset clears everything cleanly.
		RacePC->Stop(true);
		FWorldOff::Reset();
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering, "Reset on leaving race restores live world");
		FWorldOff::ForcePhone = -1;
	}

	static void TestPhoneEyeAdaptationSwitch()
	{
		Expect(FPhoneSettings::bNoEyeAdaptation && FPhoneSettings::WantedEyeAdaptation() == 0, "EyeAdaptation starts off (0) on phone");
		FPhoneSettings::SetNoEyeAdaptation(false);
		Expect(!FPhoneSettings::bNoEyeAdaptation && FPhoneSettings::WantedEyeAdaptation() == 2, "turning switch off restores EyeAdaptationQuality=2");
		FPhoneSettings::SetNoEyeAdaptation(true);
		Expect(FPhoneSettings::bNoEyeAdaptation && FPhoneSettings::WantedEyeAdaptation() == 0, "turning switch back on restores EyeAdaptationQuality=0");
	}

	static void TestPhoneLutSizeSwitch()
	{
		Expect(FPhoneSettings::bSmallLut && FPhoneSettings::WantedLutSize() == 16, "LUT size starts at 16 on phone");
		FPhoneSettings::SetSmallLut(false);
		Expect(!FPhoneSettings::bSmallLut && FPhoneSettings::WantedLutSize() == 32, "turning switch off restores r.LUT.Size=32");
		FPhoneSettings::SetSmallLut(true);
		Expect(FPhoneSettings::bSmallLut && FPhoneSettings::WantedLutSize() == 16, "turning switch back on restores r.LUT.Size=16");
	}

	static void TestPhoneSleepStormGridFires()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 71);
		if (!W || !Round || !Car || !Round->Crowd()) { Expect(false, "phone_sleep_storm_grid_fires: Coast failed to open"); return; }

		const TGuardValue<int32> SleepModeGuard(FPhoneSleep::Mode, 1);
		const TGuardValue<bool> SleepIdleGuard(FPhoneSleep::bSleepIdle, true);
		const TGuardValue<bool> SleepRhythmGuard(FPhoneSleep::bSlowRhythms, true);
		const TGuardValue<float> TowerHzGuard(FPhoneSleep::TowerTargetHz, 10.f);
		FPhoneSleep::Refresh();

		// Find two build sites far enough apart that a surfer next to Tower B is outside Tower A's range.
		const TArray<FTowerSite>& Sites = Round->Map().Sites;
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		double BestDistSq = 0.0;
		for (int32 i = 0; i < Sites.Num(); ++i)
		{
			for (int32 j = i + 1; j < Sites.Num(); ++j)
			{
				const double D2 = FVector::DistSquared2D(Sites[i].Where, Sites[j].Where);
				if (D2 > BestDistSq) { BestDistSq = D2; SiteA = i; SiteB = j; }
			}
		}
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "phone_sleep_storm_grid_fires: need two sites"); FPhoneSleep::Refresh(); return; }

		Round->Xp = 99999;
		ATowerActor* T0 = Round->Build(SiteA, "LightningTower");
		ATowerActor* T1 = Round->Build(SiteB, "LightningTower");
		if (!T0 || !T1) { Expect(false, "phone_sleep_storm_grid_fires: build failed"); FPhoneSleep::Refresh(); return; }
		Expect(FVector::Dist2D(T0->GetActorLocation(), T1->GetActorLocation()) > T0->Range() + 400.f,
			"phone_sleep_storm_grid_fires: sites must be separated beyond Tower A range");

		// Step once while Alive()==0 so Tower A enters bRangeSleeping (just like at wave start).
		Round->Crowd()->Clear();
		T0->Think(1.f / 60.f);
		Expect(T0->bRangeSleeping, "phone_sleep_storm_grid_fires: expected Tower A to enter bRangeSleeping when crowd is empty");

		// Plug Tower A into Tower B via Storm Grid and spawn a surfer right beside Tower B.
		FPluggedIn::Unplug();
		FPluggedIn::Exits.Add(T0->Index, T1->Index);
		FPluggedIn::DamageShare = 0.7f;

		FSurfer& S = Round->Crowd()->Spawn("Surfer", 0, 20.f, 0.f, 10.f, 0.1f);
		const FVector NearB = T1->GetActorLocation() + FVector(300.0, 0.0, 0.0);
		S.Pos = S.Was = FVector(NearB.X, NearB.Y, double(Round->Crowd()->Ground(FVector2f(float(NearB.X), float(NearB.Y)), float(NearB.Z))));
		S.Health = S.MaxHealth = 5000.f;
		Round->Crowd()->FillCells();

		const float BeforeHp = S.Health;
		T0->Cooldown = 0.f;
		bool bFired = false;
		for (int32 Step = 0; Step < 180; ++Step)
		{
			Round->Beat.Steps = uint32(Step);
			const float BeforeCd = T0->Cooldown;
			T0->Think(1.f / 60.f);
			if (T0->Cooldown > BeforeCd) bFired = true;
		}
		Expect(bFired && S.Health < BeforeHp,
			"phone_sleep_storm_grid_fires: plugged-in tower failed to fire through Storm Grid under FPhoneSleep (hp="
			+ std::to_string(S.Health) + "/" + std::to_string(BeforeHp) + ")");

		FPluggedIn::Unplug();
		FPhoneSleep::Refresh();
	}

	static void TestPhonePhysicsBoundsCull()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 72);
		if (!W || !Round || !Car) { Expect(false, "phone_physics_bounds_cull: Coast failed to open"); return; }

		const TGuardValue<int32> CpuModeGuard(FPhoneCpu::Mode, 1);
		const TGuardValue<bool> CpuPhysGuard(FPhoneCpu::bPhysics, true);
		FPhoneCpu::Refresh();

		// 70 m long solid (like Flight 9 airliner): pivot is 50 m away from car, nose is only ~15 m away.
		UStaticMesh* BigMesh = NewObject<UStaticMesh>(Round);
		BigMesh->Box_ = FBox(FVector(-3500.0, -1000.0, -500.0), FVector(3500.0, 1000.0, 500.0));
		UStaticMeshComponent* Comp = NewObject<UStaticMeshComponent>(Round);
		Comp->SetStaticMesh(BigMesh);
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->RegisterComponent();

		const FVector CarPos = Car->GetActorLocation();
		const FTransform NearEdge(FQuat::Identity, CarPos + FVector(5000.0, 0.0, 0.0));
		const FTransform VeryFar(FQuat::Identity, CarPos + FVector(12000.0, 0.0, 0.0));

		FMapTrick::Place(Comp, NearEdge, true);
		Expect(Comp->GetCollisionEnabled() == ECollisionEnabled::QueryAndPhysics,
			"phone_physics_bounds_cull: FMapTrick::Place disabled collision on a 70 m mesh only 15 m from the car");
		FMapTrick::Place(Comp, VeryFar, true);
		Expect(Comp->GetCollisionEnabled() == ECollisionEnabled::NoCollision,
			"phone_physics_bounds_cull: FMapTrick::Place kept collision enabled 120 m away");

		AWaterShow* Show = AWaterShow::Get(W);
		if (!Show) Show = W->SpawnActor<AWaterShow>();
		if (Show)
		{
			Show->Place(Comp, NearEdge, true);
			Expect(Comp->GetCollisionEnabled() == ECollisionEnabled::QueryAndPhysics,
				"phone_physics_bounds_cull: AWaterShow::Place disabled collision on a 70 m mesh only 15 m from the car");
			Show->Place(Comp, VeryFar, true);
			Expect(Comp->GetCollisionEnabled() == ECollisionEnabled::NoCollision,
				"phone_physics_bounds_cull: AWaterShow::Place kept collision enabled 120 m away");
		}
		else
		{
			Expect(false, "phone_physics_bounds_cull: AWaterShow missing");
		}

		FPhoneCpu::Refresh();
	}

	static void TestPhoneStaticTowerSolidsSync()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 73);
		if (!W || !Round || !Car) { Expect(false, "phone_static_tower_solids_sync: Coast failed to open"); return; }

		const TGuardValue<int32> CpuModeGuard(FPhoneCpu::Mode, 1);
		const TGuardValue<bool> CpuPhysGuard(FPhoneCpu::bPhysics, true);
		FPhoneCpu::Refresh();

		Round->Xp = 99999;
		ATowerActor* T = Round->Build(0, "RampTower");
		if (!T) { Expect(false, "phone_static_tower_solids_sync: Build(RampTower) failed"); FPhoneCpu::Refresh(); return; }

		// Ensure at least one detached Static solid exists (as LoadPieces creates for RampTower/Norbert/Ouch/Whistler).
		FName SolidKey("KK_Col_Ramp");
		UStaticMeshComponent* Solid = nullptr;
		if (const TObjectPtr<UStaticMeshComponent>* Found = T->Solids.Find(SolidKey); Found && *Found) Solid = Found->Get();
		if (!Solid && !T->Solids.IsEmpty())
		{
			auto It = T->Solids.CreateConstIterator();
			SolidKey = It.Key();
			Solid = It.Value().Get();
		}
		if (!Solid)
		{
			Solid = NewObject<UStaticMeshComponent>(T);
			Solid->SetMobility(EComponentMobility::Static);
			Solid->SetUsingAbsoluteLocation(true);
			Solid->SetUsingAbsoluteRotation(true);
			Solid->SetUsingAbsoluteScale(true);
			Solid->SetWorldTransform(FTransform(T->GetActorQuat(), T->GetActorLocation()));
			Solid->RegisterComponent();
			T->Solids.Add(SolidKey, Solid);
		}
		Expect(Solid->GetAttachParent() != T->GetRootComponent() && Solid->Mobility == EComponentMobility::Static,
			"phone_static_tower_solids_sync: expected detached Static solid under FPhoneCpu::Physics()");

		const FVector MovedLoc = T->GetActorLocation() + FVector(420.0, -310.0, 0.0);
		const FQuat MovedRot = FRotator(0.0, 90.0, 0.0).Quaternion();
		T->MoveTo(FTransform(MovedRot, MovedLoc));
		Expect(Solid->GetComponentLocation().Equals(MovedLoc, 1.0) && Solid->GetComponentQuat().Equals(MovedRot, 1e-3),
			"phone_static_tower_solids_sync: MoveTo left detached Static solid stranded at old transform");

		const FQuat TurnedRot = FRotator(0.0, 180.0, 0.0).Quaternion();
		T->SetActorRotation(TurnedRot);
		T->SetSolid(SolidKey, true, 50.f);
		Expect(Solid->GetComponentLocation().Equals(MovedLoc + FVector(0.0, 0.0, 50.0), 1.0) && Solid->GetComponentQuat().Equals(TurnedRot, 1e-3),
			"phone_static_tower_solids_sync: SetSolid failed to sync location+rotation of detached Static solid");

		FPhoneCpu::Refresh();
	}

	static void TestPhoneHeightOccluderFlyAndClear()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 74);
		if (!W || !Round || !Car || !Round->Crowd()) { Expect(false, "phone_height_occluder_fly_and_clear: Coast failed to open"); return; }

		ACrowd& C = *Round->Crowd();
		if (!C.Grid.IsLoaded()) { Expect(false, "phone_height_occluder_fly_and_clear: WalkGrid not loaded"); return; }
		const int32 SurferKind = C.KindOf("Surfer");
		if (SurferKind < 0 || !C.Kinds.IsValidIndex(SurferKind) || C.Kinds[SurferKind].Looks.IsEmpty()) return;

		UStaticMesh* DummyMesh = NewObject<UStaticMesh>(&C);
		for (int32 L = 0; L < 4; ++L)
		{
			if (!C.Kinds[SurferKind].Looks[0].Pools[L].Mesh)
			{
				C.Kinds[SurferKind].Looks[0].Pools[L].Mesh = FInstancePool::Make(&C, DummyMesh, 9, L < 3, L < 2, 8);
				C.Meshes.Add(C.Kinds[SurferKind].Looks[0].Pools[L].Mesh);
			}
		}
		C.BindAllCrowdPools();

		const TGuardValue<int32> UnseenModeGuard(FPhoneUnseen::Mode, 1);
		const TGuardValue<bool> OccGuard(FPhoneUnseen::bHeightOcclude, true);
		const TGuardValue<bool> RateGuard(FPhoneUnseen::bDistantRate, false);
		const TGuardValue<int32> CpuModeGuard(FPhoneCpu::Mode, 0);
		const TGuardValue<bool> CutGuard(FViewCull::bCutSafe, false);
		FPhoneUnseen::Refresh();
		FPhoneCpu::Refresh();

		const FViewCull& View = FViewCull::Current(W);
		const FVector Eye = View.Eye;
		const FVector Fwd = View.Forward;
		const FVector Target = Eye + Fwd * 4000.0;
		const int32 GW = C.Grid.Width();
		const int32 GH = C.Grid.Height();
		const float Cell = C.Grid.CellSize();
		const float X0 = C.Grid.OriginX();
		const float Y0 = C.Grid.OriginY();

		// Build a 12 m ridge halfway between Eye and Target so the grounded surfer is genuinely terrain-occluded.
		for (int32 s = 0; s < 16; ++s)
		{
			const double T = 0.25 + 0.50 * (double(s) / 15.0);
			const FVector P = Eye + (Target - Eye) * T;
			const int32 GX = FMath::FloorToInt((float(P.X) - X0) / Cell);
			const int32 GY = FMath::FloorToInt((-float(P.Y) - Y0) / Cell);
			for (int32 dy = -3; dy <= 3; ++dy)
				for (int32 dx = -3; dx <= 3; ++dx)
					if (GX + dx >= 0 && GX + dx < GW && GY + dy >= 0 && GY + dy < GH)
						C.Grid.Fine.Z[(GY + dy) * GW + (GX + dx)] = int16(FMath::Clamp(Eye.Z + 1200.0, -30000.0, 30000.0));
		}

		C.Clear();
		C.Now = 100.0;
		FSurfer& S = C.Spawn("Surfer", 0, 20.f, 0.f, 10.f, 0.1f);
		S.Pos = S.Was = FVector(Target.X, Target.Y, Eye.Z - 100.0);
		S.Model = 0;
		const int32 SavedId = S.Id;

		++GFrameCounter;
		FHeightOccluder::BeginCrowdFrame(W, C, Eye, Fwd, false);
		Expect(FHeightOccluder::IsSurferHidden(W, SavedId, C.Now),
			"phone_height_occluder_fly_and_clear: expected grounded surfer behind ridge to be occluded");

		// A: Launch the surfer (Mood=Fly): must become visible immediately on both Fast and Serial draw paths. It stays where it is,
		// because that place is surely in the picture. High up in the air it can be above the edge, and then nobody would draw it anyway.
		S.Mood = ESurferMood::Fly;
		for (const bool bFast : { true, false })
		{
			const TGuardValue<bool> FastGuard(FCrowdFast::bEnabled, bFast);
			++GFrameCounter;
			C.Draw(1.f / 60.f);
			int32 Shown = 0;
			for (int32 L = 0; L < 4; ++L)
			{
				const FInstancePool& Pool = C.Kinds[SurferKind].Looks[0].Pools[L];
				if (Pool.Mesh && Pool.Mesh->IsVisible()) Shown += Pool.Shown;
			}
			Expect(Shown == 1,
				std::string("phone_height_occluder_fly_and_clear [") + (bFast ? "fast" : "serial") + "]: airborne surfer stayed hidden behind stale ridge cache (drawn: " + std::to_string(Shown) + ")");
		}
		Expect(!FHeightOccluder::IsSurferHidden(W, SavedId, C.Now),
			"phone_height_occluder_fly_and_clear: BeginCrowdFrame left stale hidden flag on Fly surfer");

		// B: Back on the ground it stays visible until its last answer runs out, and is then hidden again. After that Clear() (same-map
		// restart rewinding Now to 0.0 and reusing Id=1): must not stay hidden!
		S.Mood = ESurferMood::Walk;
		C.Now += 1.0;
		++GFrameCounter;
		FHeightOccluder::BeginCrowdFrame(W, C, Eye, Fwd, false);
		Expect(FHeightOccluder::IsSurferHidden(W, SavedId, C.Now),
			"phone_height_occluder_fly_and_clear: expected re-grounded surfer to be occluded before Clear");

		C.Clear();
		Expect(!FHeightOccluder::IsSurferHidden(W, SavedId, 0.5),
			"phone_height_occluder_fly_and_clear: Crowd::Clear() left stale ValidUntil=101.5 occlusion entry after restart");

		FPhoneUnseen::Refresh();
		FPhoneCpu::Refresh();
	}

	static void TestPhonePoseCacheLiftAndReset()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 75);
		if (!W || !Round || !Car || !Round->Crowd()) { Expect(false, "phone_pose_cache_lift_and_reset: Coast failed to open"); return; }

		ACrowd& C = *Round->Crowd();
		const int32 SurferKind = C.KindOf("Surfer");
		if (SurferKind < 0 || !C.Kinds.IsValidIndex(SurferKind) || C.Kinds[SurferKind].Looks.IsEmpty()) return;

		UStaticMesh* DummyMesh = NewObject<UStaticMesh>(&C);
		for (int32 L = 0; L < 4; ++L)
		{
			if (!C.Kinds[SurferKind].Looks[0].Pools[L].Mesh)
			{
				C.Kinds[SurferKind].Looks[0].Pools[L].Mesh = FInstancePool::Make(&C, DummyMesh, 9, L < 3, L < 2, 8);
				C.Meshes.Add(C.Kinds[SurferKind].Looks[0].Pools[L].Mesh);
			}
		}
		C.BindAllCrowdPools();

		const TGuardValue<int32> UnseenModeGuard(FPhoneUnseen::Mode, 1);
		const TGuardValue<bool> RateGuard(FPhoneUnseen::bDistantRate, true);
		const TGuardValue<bool> OccGuard(FPhoneUnseen::bHeightOcclude, false);
		const TGuardValue<int32> CpuModeGuard(FPhoneCpu::Mode, 0);
		const TGuardValue<bool> CutGuard(FViewCull::bCutSafe, false);
		FPhoneUnseen::Refresh();
		FPhoneCpu::Refresh();

		const FViewCull& View = FViewCull::Current(W);
		const FVector FarPos = View.Eye + View.Forward * 5000.0;
		const double DistSq = FVector::DistSquared(View.Eye, FarPos);
		const int32 Stride = FPhonePoseCache::SurferStride(DistSq, 1.f, View.TanV);
		Expect(Stride > 1, "phone_pose_cache_lift_and_reset: expected Stride > 1 at 50 m");

		auto DrawnZ = [&]() -> double
		{
			for (int32 L = 0; L < 4; ++L)
			{
				const FInstancePool& Pool = C.Kinds[SurferKind].Looks[0].Pools[L];
				if (Pool.Mesh && Pool.Mesh->IsVisible() && Pool.Shown > 0 && Pool.Now.Num() > 0)
					return Pool.Now[0].GetLocation().Z;
			}
			return -1e9;
		};

		for (const bool bFast : { true, false })
		{
			const TGuardValue<bool> FastGuard(FCrowdFast::bEnabled, bFast);
			C.Clear();
			FSurfer& S = C.Spawn("Surfer", 0, 20.f, 0.f, 10.f, 0.1f);
			S.Pos = S.Was = FarPos;
			S.Model = 0;
			S.Size = 1.f;
			S.Mood = ESurferMood::Fly;
			S.Clip = ESurferClip::Flying;
			C.Kinds[SurferKind].Clips[(int32)ESurferClip::Flying].bReal = true;

			// Advance GFrameCounter to a turn frame so the pose is evaluated fresh and stored, then draw on the next cached frame.
			while (!FPhoneUnseen::IsTurn(uint32(S.Id), GFrameCounter, Stride)) ++GFrameCounter;
			C.Draw(1.f / 60.f);
			const double ZTurn = DrawnZ();

			++GFrameCounter;
			Expect(!FPhoneUnseen::IsTurn(uint32(S.Id), GFrameCounter, Stride), "phone_pose_cache_lift_and_reset: expected cached non-turn frame");
			C.Draw(1.f / 60.f);
			const double ZCached = DrawnZ();

			Expect(ZTurn > FarPos.Z + 80.0 && FMath::Abs(ZCached - ZTurn) < 1.0,
				std::string("phone_pose_cache_lift_and_reset [") + (bFast ? "fast" : "serial")
				+ "]: cached frame dropped clip Z lift (turn=" + std::to_string(ZTurn - FarPos.Z)
				+ ", cached=" + std::to_string(ZCached - FarPos.Z) + ")");

			// Crowd::Clear() must invalidate cached poses so a same-map restart never reuses old poses for reused IDs.
			const int32 SavedId = S.Id;
			C.Clear();
			const uint32 Hash = FPhonePoseCache::HashWorld(W);
			Expect(FPhonePoseCache::TryReuse(SavedId, Hash, GFrameCounter + 1, Stride) == nullptr,
				"phone_pose_cache_lift_and_reset: Crowd::Clear() left stale pose cache entry");
		}

		FPhoneUnseen::Refresh();
		FPhoneCpu::Refresh();
	}

	static void TestPhoneUnseenAllowsF1WhilePaused()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 76);
		if (!W || !Round || !Car) { Expect(false, "phone_unseen_allows_f1_while_paused: Coast failed to open"); return; }

		const TGuardValue<int32> UnseenModeGuard(FPhoneUnseen::Mode, 1);
		const TGuardValue<bool> MenuStopGuard(FPhoneUnseen::bMenuStop, true);
		FPhoneUnseen::Refresh();

		UTunePanel* Panel = W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
		if (!Panel) { Expect(false, "phone_unseen_allows_f1_while_paused: UTunePanel missing"); FPhoneUnseen::Refresh(); return; }

		// The pause menu stops the world and tells the round, and the round's controller is what gets asked.
		ARoundController* RC = W->SpawnActor<ARoundController>();
		W->Player_ = RC;
		RC->Round = Round;
		Round->bMenu = true;
		UGameplayStatics::SetGamePaused(W, true);
		Panel->bOpen = false;
		++GFrameCounter;
		Expect(FPhoneUnseen::IsWorldCovered(W),
			"phone_unseen_allows_f1_while_paused: expected paused world to be covered when F1 is closed");

		Panel->bOpen = true;
		++GFrameCounter;
		Expect(!FPhoneUnseen::IsWorldCovered(W),
			"phone_unseen_allows_f1_while_paused: FPhoneUnseen::IsWorldCovered froze live redraws while F1 menu was open during pause");

		Panel->bOpen = false;
		++GFrameCounter;
		Expect(FPhoneUnseen::IsWorldCovered(W),
			"phone_unseen_allows_f1_while_paused: expected paused world to be covered again after closing F1");

		Round->bMenu = false;
		UGameplayStatics::SetGamePaused(W, false);
		FPhoneUnseen::Refresh();
	}

	static void TestWorldOffPcOpaqueAltTab()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(Round, Car, 77);
		if (!W || !Round || !Car) { Expect(false, "world_off_pc_opaque_alt_tab: Coast failed to open"); return; }

		const TGuardValue<int32> ForceGuard(FWorldOff::ForcePhone, 0);
		UGameViewportClient* VP = NewObject<UGameViewportClient>(W);
		W->GameViewport_ = VP;
		if (GEngine) GEngine->GameViewport = VP;

		ARoundController* RC = W->SpawnActor<ARoundController>();
		W->Player_ = RC;
		RC->Round = Round;
		TSharedPtr<SMenuScreens> Menu = MakeShared<SMenuScreens>();
		Menu->Construct(SMenuScreens::FArguments(), RC);
		Menu->Round = Round;
		Menu->bArriving = false;
		RC->Menus = Menu;

		FWorldOff::Reset();
		Menu->Open(EMenu::Title);
		FWorldOff::Update(W);
		Expect(FWorldOff::Is() && !FWorldOff::HasStill() && VP->bDisableWorldRendering,
			"world_off_pc_opaque_alt_tab: full-screen Title must disable world rendering on PC");

		// Alt-Tabbing out of an opaque full-screen menu on PC must not re-enable 3D world rendering behind the menu.
		FWorldOff::SetBackground(true);
		Expect(FWorldOff::Is() && VP->bDisableWorldRendering,
			"world_off_pc_opaque_alt_tab: SetBackground(true) turned 3D world rendering back on behind opaque menu on PC");
		FWorldOff::Update(W);
		Expect(FWorldOff::Is() && VP->bDisableWorldRendering,
			"world_off_pc_opaque_alt_tab: Update() while unfocused turned 3D world rendering back on behind opaque menu on PC");

		// Returning to the window and entering a round restores live world rendering cleanly.
		FWorldOff::SetBackground(false);
		Expect(FWorldOff::Is() && VP->bDisableWorldRendering,
			"world_off_pc_opaque_alt_tab: opaque menu stays off after refocus");
		Menu->Open(EMenu::None);
		FWorldOff::Update(W);
		Expect(!FWorldOff::Is() && !VP->bDisableWorldRendering,
			"world_off_pc_opaque_alt_tab: closing Title restores live world rendering on PC");

		FWorldOff::Reset();
	}

	static bool RunInChild(const FCase& C)
	{
		std::fflush(stdout);
		std::fflush(stderr);
		const pid_t Pid = fork();
		if (Pid == 0)
		{
			Failures.clear();
			C.Fn();
			std::error_code Ec;
			for (const auto& Entry : std::filesystem::directory_iterator("/tmp", Ec))
			{
				const std::string Name = Entry.path().filename().string();
				const std::string Prefix = "wb-mech-" + std::to_string(getpid()) + "-";
				if (Name.rfind(Prefix, 0) == 0) std::filesystem::remove_all(Entry.path(), Ec);
			}
#if defined(__clang__)
			if (__llvm_profile_write_file) __llvm_profile_write_file();
#endif
			if (Failures.empty()) _exit(0);
			for (const std::string& M : Failures) std::fprintf(stderr, "  FAIL [%s]: %s\n", C.Name, M.c_str());
			std::fflush(stderr);
			_exit(1);
		}
		int Status = 0;
		waitpid(Pid, &Status, 0);
		if (WIFEXITED(Status) && WEXITSTATUS(Status) == 0)
		{
			std::printf("PASS %s\n", C.Name);
			return true;
		}
		if (WIFSIGNALED(Status))
			std::fprintf(stderr, "CRASH %s (signal %d)\n", C.Name, WTERMSIG(Status));
		else
			std::fprintf(stderr, "FAIL %s (exit %d)\n", C.Name, WEXITSTATUS(Status));
		return false;
	}
}

int TestMechanics(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase)
{
	MapsFolder = Maps;
	GLogLevel = ELogVerbosity::Error;
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, "Coast"))
	{
		std::fprintf(stderr, "mechanics: Coast map missing in %s\n", Maps.c_str());
		return 1;
	}

	const std::vector<FCase> Cases = {
		{ "rider_crossing", TestRiderCrossing },
		{ "ride_in_retry", TestRideInRetry },
		{ "kite_dive", TestKiteDive },
		{ "breaking_wave", TestBreakingWave },
		{ "rider_attack", TestRiderAttack },
		{ "full_landings", TestFullLandings },
		{ "rider_return", TestRiderReturn },
		{ "OriginalGrounds", TestOriginalGrounds },
		{ "car_tricks_base_5", TestAllCarTricksGroup1 },
		{ "car_tricks_new_5", TestAllCarTricksGroup2 },
		{ "car_tricks_home_5", TestAllCarTricksGroup3 },
		{ "shopping_cart_drive", TestShoppingCartDrivesCleanly },
		{ "item_grandpa_sleep_and_wake", TestGrandpaSleepAndWake },
		{ "item_goat_chase_and_butt", TestGoatChaseAndButt },
		{ "items_grow_and_stay", TestItemsGrowAndStay },
		{ "SubletShipping", TestSubletShipping },
		{ "endless_swaps_undo_towers", TestEndlessSwapsUndoAndTowers },
		{ "merge_in_normal_rounds", TestMergeInNormalRounds },
		{ "LateTowerPowers", TestLateTowerPowers },
		{ "LateWeaponPowers", TestLateWeaponPowers },
		{ "WeaponPairs", TestWeaponPairs },
		{ "tow_truck_counts_everybody", TestTowedCount },
		{ "evolved_companions", TestEvolvedCompanions },
		{ "routefinder_grid_growth", TestRouteFinderGridGrowth },
		{ "upgrades_better_value_wins", TestUpgradesBetterValueWins },
		{ "maxact_hear_cache_invalidation", TestMaxActHearCache },
		{ "round_time_keeps_step", TestRoundTimeKeepsStep },
		{ "ground_stops_from_its_face_only", TestGroundStopsFromItsFaceOnly },
		{ "every_map_stops_the_right_way", TestEveryMapStopsTheRightWay },
		{ "tank_walls_hold_cars", TestTankWallsHoldCars },
		{ "stuck_again_lands_farther_away", TestStuckAgainLandsFartherAway },
		{ "first_put_back_has_open_ground", TestFirstPutBackHasOpenGround },
		{ "rocking_car_counts_as_stuck", TestRockingCarCountsAsStuck },
		{ "light_gas_counts_as_stuck", TestLightGasCountsAsStuck },
		{ "names_keep_their_spelling", TestNamesKeepTheirSpelling },
		{ "airport_runway", TestAirportRunway },
		{ "airport_belts", TestAirportBelts },
		{ "every_invisible_wall_stands", TestEveryInvisibleWallStands },
		{ "RaceGarageAndDrivers", TestRaceGarageAndDrivers },
		{ "cars_weigh_as_in_unreal", TestCarsWeighAsInUnreal },
		{ "buggy_surfaces_match_ini", TestBuggySurfacesFromIni },
		{ "shopping_cart_tower_bonus", TestShoppingCartTowerBonus },
		{ "garage_level_seven_and_parts", TestGarageLevelSevenAndParts },
		{ "all_fifteen_drivers_every_mode", TestAllFifteenDriversEveryMode },
		{ "wedged_buggy_comes_free", [] { WedgedCarComesFree("Buggy"); } },
		{ "wedged_monster_truck_comes_free", [] { WedgedCarComesFree("MonsterTruck"); } },
		{ "wedged_motorcycle_comes_free", [] { WedgedCarComesFree("Motorcycle"); } },
		{ "crowd_never_counts_as_wedged", [] { WedgedCarComesFree(nullptr); } },
		{ "RaceGaragePreview", TestRaceGaragePreview },
		{ "RoundGarageCards", TestRoundGarageCards },
		{ "dive_boost", TestDiveBoost },
		{ "calm_landings", TestCalmLandings },
		{ "moving_weapon_parts", TestMovingWeaponParts },
		{ "fire_stays_on_the_drawn_car", TestFireStaysOnTheDrawnCar },
		{ "fire_trail_restart", TestFireTrailRestart },
		{ "weapon_tells_cleared", TestWeaponTellsCleared },
		{ "ghost_replay", TestGhostReplay },
		{ "fire_trail_is_one_line", TestFireTrailIsOneLine },
		{ "rounds_have_no_race_feel", TestRoundsHaveNoRaceFeel },
		{ "load_passes_camera", TestLoadPassesCamera },
		{ "a_longer_track_keeps_its_own_record", TestALongerTrackKeepsItsOwnRecord },
		{ "recovery_does_not_buy_distance_or_speed", TestRecoveryDoesNotBuyDistanceOrSpeed },
		{ "last_call_comes_before_the_door_closes", TestLastCallComesBeforeTheDoorCloses },
		{ "RaceControls", TestRaceControls },
		{ "PadRumble", TestPadRumble },
		{ "MenusGamepadAndBuild", TestMenusGamepadAndBuild },
		{ "RivalsAndMistakes", TestRivalsAndMistakes },
		{ "BumperCarAndRivals", TestBumperCarAndRivals },
		{ "LookBehind", TestLookBehind },
		{ "SeeCar", TestSeeCar },
		{ "BossInTheWay", TestBossInTheWay },
		{ "cars_get_round_towers", TestCarsGetRoundTowers },
		{ "cars_come_apart", TestCarsComeApart },
		{ "put_back_never_lands_behind_the_tanks_walls", TestPutBackNeverLandsBehindTheTanksWalls },
			{ "put_back_never_lands_inside_a_town_house", TestPutBackNeverLandsInsideATownHouse },
		{ "crowd_second_jobs_apart", TestCrowdSecondJobsApart },
		{ "crowd_cell_order", TestCrowdCellOrder },
		{ "prepare_crowd", TestPreparedCrowd },
		{ "surfer_in_one_pool_only", TestSurferInOnePoolOnly },
		{ "merged_enchant_keeps_lure_on_refusal", TestMergedEnchantKeepsLureOnRefusal },
		{ "build_undo_sublet_home_square", TestBuildUndoSubletHomeSquare },
		{ "phony_rate_applies_once", TestPhonyRateAppliesOnce },
		{ "merged_repair_price_and_limo_vip", TestMergedRepairPriceAndLimoVip },
		{ "endless_blocks_towed_sell_and_move", TestEndlessBlocksTowedSellAndMove },
		{ "babysitter_fires_ground_weapons", TestBabysitterFiresGroundWeapons },
		{ "frying_pan_figure_eight_and_burn_rest", TestFryingPanFigureEightAndBurnRest },
		{ "sunscreen_evolved_fallback_stops", TestSunscreenEvolvedFallbackStops },
		{ "kicker_flips_reset_on_takeoff", TestKickerFlipsResetOnTakeoff },
		{ "roof_tower_copies_newer_towers", TestRoofTowerCopiesNewerTowers },
		{ "home_cars_and_moto_treat_merged_as_whole", TestHomeCarsAndMotoTreatMergedAsWhole },
		{ "grandpa_wakes_once_and_goat_runs", TestGrandpaWakesOnceAndGoatRuns },
		{ "endless_reactions_merged_and_newer_towers", TestEndlessReactionsMergedAndNewerTowers },
		{ "world_off_pages_to_round", TestWorldOffPagesToRound },
		{ "world_off_races_and_background", TestWorldOffRacesAndBackground },
		{ "phone_eye_adaptation_switch", TestPhoneEyeAdaptationSwitch },
		{ "phone_lut_size_switch", TestPhoneLutSizeSwitch },
		{ "phone_sleep_storm_grid_fires", TestPhoneSleepStormGridFires },
		{ "phone_physics_bounds_cull", TestPhonePhysicsBoundsCull },
		{ "phone_static_tower_solids_sync", TestPhoneStaticTowerSolidsSync },
		{ "phone_height_occluder_fly_and_clear", TestPhoneHeightOccluderFlyAndClear },
		{ "phone_pose_cache_lift_and_reset", TestPhonePoseCacheLiftAndReset },
		{ "phone_unseen_allows_f1_while_paused", TestPhoneUnseenAllowsF1WhilePaused },
		{ "world_off_pc_opaque_alt_tab", TestWorldOffPcOpaqueAltTab },
	};

	// With --case=<name> only that one runs, for the time while it is being repaired.
	int Passed = 0, Ran = 0;
	for (const FCase& C : Cases)
	{
		if (!OnlyCase.empty() && OnlyCase != C.Name) continue;
		++Ran;
		if (RunInChild(C)) ++Passed;
	}
	if (!Ran) { std::fprintf(stderr, "mechanics: no test is called %s\n", OnlyCase.c_str()); return 1; }

	std::printf("\nMechanics tests: %d/%d passed\n", Passed, Ran);
	return Passed == Ran ? 0 : 1;
}
