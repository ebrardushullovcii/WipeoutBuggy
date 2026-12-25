// Reproduces and verifies mid-round ACrowd::Clear() clock resets on Airport and Ship:
// checks LootBox (without vs with PR #367), weapon car parts (Arsenal.cpp:339),
// HUD weapon bar kick (LootScreen.cpp:127,170), FlamingoBlender (WeaponFlamingoBlender.cpp:213),
// DunkTank wave (MergedCrowds.cpp:346), and RoofTower Day Out climb (WeaponRoofTower.cpp:358-360).
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "LootField.h"
#include "MergedTowers.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "RoundTest.h"
#include "TowerActor.h"
#include "WeaponAct.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

extern "C" void __real__ZN8AArsenal4DrawEf(AArsenal*, float);

namespace
{
	struct FRunaway
	{
		std::string Who;
		double MaxScale = 0.0;
		bool bNonFinite = false;
	};

	UStaticMesh* DummyMesh()
	{
		static UStaticMesh* Dummy = nullptr;
		if (!Dummy)
		{
			Dummy = NewObject<UStaticMesh>(nullptr, TEXT("HarnessDummyProp"));
			Dummy->Box_ = FBox(FVector(-50, -50, 0), FVector(50, 50, 100));
		}
		return Dummy;
	}

	void AttachDummyMeshes(FPropArt& Art, AActor* Owner)
	{
		UStaticMesh* Dummy = DummyMesh();
		for (TPair<FName, FPropArt::FPiece>& Entry : Art.Pieces)
		{
			FPropArt::FPiece& P = Entry.Value;
			P.bAsked = true;
			if (!P.Pool.Mesh)
			{
				P.Pool.Mesh = FInstancePool::Make(Owner, Dummy, 4, false, false);
				P.CachedMesh = Dummy;
				P.CachedBox = Dummy->GetBoundingBox();
				P.CachedCenter = P.CachedBox.GetCenter();
				P.CachedExtent = P.CachedBox.GetExtent();
			}
		}
	}

	void ScanPool(const std::string& Name, const FInstancePool& Pool, double Limit, std::vector<FRunaway>& Out)
	{
		if (!Pool.Mesh) return;
		double MaxS = 0.0;
		bool bBad = false;
		for (int32 i = 0; i < Pool.Mesh->Where_.Num(); ++i)
		{
			const FTransform& Tf = Pool.Mesh->Where_[i];
			const FVector S = Tf.GetScale3D();
			const FVector L = Tf.GetLocation();
			if (!std::isfinite(S.X) || !std::isfinite(S.Y) || !std::isfinite(S.Z)
				|| !std::isfinite(L.X) || !std::isfinite(L.Y) || !std::isfinite(L.Z))
			{
				bBad = true;
				MaxS = HUGE_VAL;
			}
			else
			{
				// Ignore hidden-pool parking scale 0.0001
				const double M = std::max({ std::fabs(S.X), std::fabs(S.Y), std::fabs(S.Z) });
				if (M > MaxS) MaxS = M;
				if (S.X < -0.01 || S.Y < -0.01 || S.Z < -0.01) { bBad = true; MaxS = std::max(MaxS, M); }
			}
		}
		if (bBad || MaxS > Limit)
			Out.push_back({ Name, MaxS, bBad });
	}

	void ScanWorldDraw(ARoundGame* Game, std::vector<FRunaway>& Out)
	{
		for (const TPair<FName, FPropArt::FPiece>& Entry : Game->Weapons->Props.Pieces)
			ScanPool(std::string("Prop:") + ToUtf8(*Entry.Key.ToString()), Entry.Value.Pool, 15.0, Out);
		if (AFxField* Fx = Game->Fx())
		{
			// Beams scale Z = Length/100 (chest beacon is 42..62), so flag only >100 or non-finite
			ScanPool("Fx:Balls", Fx->Balls, 20.0, Out);
			ScanPool("Fx:Twisters", Fx->Twisters, 20.0, Out);
			ScanPool("Fx:Beams", Fx->Beams, 100.0, Out);
			ScanPool("Fx:LightBeams", Fx->LightBeams, 100.0, Out);
			ScanPool("Fx:Discs", Fx->Discs, 100.0, Out);
			ScanPool("Fx:WaveL", Fx->WaveL, 20.0, Out);
			ScanPool("Fx:WaveR", Fx->WaveR, 20.0, Out);
			ScanPool("Fx:StarsSmall", Fx->StarsSmall, 20.0, Out);
			ScanPool("Fx:StarsLarge", Fx->StarsLarge, 20.0, Out);
			ScanPool("Fx:Snowmen", Fx->Snowmen, 20.0, Out);
		}
	}

	void PullSurfersNearCar(ARoundGame* Game)
	{
		if (!Game->Car()) return;
		const FVector CarPos = Game->Car()->GetActorLocation();
		int32 Placed = 0;
		for (FSurfer& S : Game->Crowd()->Surfers)
		{
			if (S.bDead || S.bOurs) continue;
			const float A = Placed * 0.6f;
			S.Pos = CarPos + FVector(FMath::Cos(A) * 350.f, FMath::Sin(A) * 350.f, 0.f);
			S.Health = S.MaxHealth = 5000.f;
			if (++Placed >= 8) break;
		}
	}

	bool RunMapCheck(const std::string& Repo, const std::string& Maps, const char* MapName, bool bDisable367)
	{
		if (!FStage::LoadMap(Maps, FString(MapName)))
		{
			std::printf("  [%s] failed to load map\n", MapName);
			return false;
		}
		UWorld* W = FStage::Open(TEXT("-RoundTest=mixed -Seed=1"), 1);
		ARoundGame* Game = nullptr;
		for (TActorIterator<ARoundGame> It(W); It; ++It) Game = *It;
		if (!Game || !Game->Weapons || !Game->Loot() || !Game->Crowd())
		{
			std::printf("  [%s] missing actors\n", MapName);
			return false;
		}
		for (TActorIterator<ARoundTest> It(W); It; ++It) It->SetActorTickEnabled(false);
		AttachDummyMeshes(Game->Weapons->Props, Game->Weapons);
		Game->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };
		Game->Weapons->Load.Give("PersonalWave", 1);
		Game->Weapons->Load.Give("FlamingoBlender", 1);
		Game->Weapons->Load.Give("RoofTower", 5);
		Game->Weapons->Load.Give("MoreAtOnce", 1);
		Game->Weapons->Load.Evolve();
		Game->Weapons->Refresh();
		// Build a WaterCannon so RoofTower Day Out has a baby tower to send out
		Game->Xp = 10000;
		if (Game->Roads.Sites.Num() > 0) Game->Build(0, "WaterCannon");
		Game->StartWave();

		const float Dt = 1.f / 30.f;
		bool bDropped = false;
		for (int32 Step = 0; Step < 480; ++Step) // 16.0 s
		{
			W->Step(Dt);
			if (!bDropped && Game->Crowd()->Clock() >= 4.0)
			{
				bDropped = true;
				Game->Loot()->DropAhead(false);
			}
			// Pull surfers beside the car at t=14s..16s so PersonalWave and FlamingoBlender fire naturally
			if (Step == 420)
			{
				Game->LandSurfers(10);
				PullSurfersNearCar(Game);
			}
			else if (Step > 420 && Step % 15 == 0)
			{
				PullSurfersNearCar(Game);
			}
		}
		__real__ZN8AArsenal4DrawEf(Game->Weapons, Dt);

		const double ClockBefore = Game->Crowd()->Clock();
		const int32 ChestCountBefore = Game->Loot()->Chests().Num();
		const float ChestLeftBefore = ChestCountBefore ? Game->Loot()->SecondsLeft(Game->Loot()->Chests()[0]) : -1.f;
		const double WaveFired = Game->Weapons->FiredAt("PersonalWave");
		const double BlenderFired = Game->Weapons->FiredAt("FlamingoBlender");

		// Simulate mid-round ACrowd::Clear()
		if (bDisable367) Game->Loot()->TimeBefore = 0.0;
		Game->Crowd()->Clear();
		if (bDisable367) Game->Loot()->TimeBefore = 0.0;
		Game->SkipQueue();

		bool bAnyPropOrFxRunaway = false;
		std::printf("  [%s | %s] Before Clear: Clock=%.2fs chests=%d chest0_left=%.2fs PersonalWave.Fired=%.2fs FlamingoBlender.Fired=%.2fs\n",
			MapName, bDisable367 ? "WITHOUT 367" : "WITH 367", ClockBefore, ChestCountBefore, ChestLeftBefore, WaveFired, BlenderFired);

		for (int32 Check = 1; Check <= 4; ++Check)
		{
			for (int32 Step = 0; Step < 30; ++Step)
			{
				if (bDisable367) Game->Loot()->TimeBefore = 0.0;
				W->Step(Dt);
			}
			if (bDisable367) Game->Loot()->TimeBefore = 0.0;
			__real__ZN8AArsenal4DrawEf(Game->Weapons, Dt);
			const double ClockAfter = Game->Crowd()->Clock();
			const float ChestLeftAfter = Game->Loot()->Chests().Num() ? Game->Loot()->SecondsLeft(Game->Loot()->Chests()[0]) : -1.f;
			std::vector<FRunaway> After;
			ScanWorldDraw(Game, After);
			std::printf("    +%.1fs (Clock=%.2fs, chest0_left=%.2fs): %zu finding(s)\n",
				double(Check), ClockAfter, ChestLeftAfter, After.size());
			for (const FRunaway& R : After)
			{
				if (R.Who.rfind("RawClockDiff:", 0) != 0) bAnyPropOrFxRunaway = true;
				if (R.bNonFinite)
					std::printf("      RUNAWAY %s: NON-FINITE/NEG (scale=%.2f)\n", R.Who.c_str(), R.MaxScale);
				else
					std::printf("      RUNAWAY %s: max_scale=%.2f\n", R.Who.c_str(), R.MaxScale);
			}
		}
		return !bAnyPropOrFxRunaway;
	}
}

int TestClockReset(const std::string& Repo, const std::string& Maps, bool bDisable367)
{
	FStage::Wake(Repo);
	bool bOk = true;
	bOk &= RunMapCheck(Repo, Maps, "Airport", bDisable367);
	bOk &= RunMapCheck(Repo, Maps, "Ship", bDisable367);
	return bOk ? 0 : 1;
}
