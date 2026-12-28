// Seeded random player for fuzzing the real game code in the harness.
// Drives, brakes, pauses, opens build mode, builds, upgrades, repairs, merges, sells, moves, picks cards,
// throws items, triggers car tricks, swaps weapons/effects in endless, and checks invariants every step.
// Supports recording every action and deterministic replay for minimizing reproducers.
// Compiled without access control (like Rounds.cpp) to inspect internal invariants without touching game code.
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "ClamAct.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Endless.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Items.h"
#include "Loadout.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Misc/FileHelper.h"
#include "Nonstop.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Profile.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundTest.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TowerActor.h"
#include "WhistlerAct.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

typedef TSharedPtr<FJsonObject> FJson;
typedef TArray<TSharedPtr<FJsonValue>> FList;

namespace
{
	double Num(const FJson& O, const TCHAR* Field, double Without) { double V = Without; if (O) O->TryGetNumberField(Field, V); return V; }
	FString Text(const FJson& O, const TCHAR* Field) { FString V; if (O) O->TryGetStringField(Field, V); return V; }
	bool Yes(const FJson& O, const TCHAR* Field) { bool V = false; return O && O->TryGetBoolField(Field, V) && V; }
	FList Parts(const FJson& O, const TCHAR* Field) { const FList* V = nullptr; return O && O->TryGetArrayField(Field, V) && V ? *V : FList(); }
	double R2(double V) { return std::round(V * 100.0) / 100.0; }
	FString Written(const TSharedRef<FJsonObject>& O) { FString S; FJsonSerializer::Serialize(O, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S)); return S; }
	FJson Parsed(const FString& S) { FJson O; return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), O) ? O : nullptr; }
	double RealClock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

	bool Finite3(const FVector& V) { return std::isfinite(V.X) && std::isfinite(V.Y) && std::isfinite(V.Z); }
	bool InBounds(const FVector& V) { return Finite3(V) && std::abs(V.X) < 500000.0 && std::abs(V.Y) < 500000.0 && V.Z > -50000.0 && V.Z < 200000.0; }

	const char* PhaseName(ERoundPhase P)
	{
		switch (P)
		{
		case ERoundPhase::Ready: return "Ready";
		case ERoundPhase::Fighting: return "Fighting";
		case ERoundPhase::Won: return "Won";
		case ERoundPhase::Lost: return "Lost";
		}
		return "Unknown";
	}

	const char* MoodName(ESurferMood M)
	{
		switch (M)
		{
		case ESurferMood::Walk: return "Walk";
		case ESurferMood::Chase: return "Chase";
		case ESurferMood::GoHome: return "GoHome";
		case ESurferMood::HitTank: return "HitTank";
		case ESurferMood::HitTower: return "HitTower";
		case ESurferMood::Ride: return "Ride";
		case ESurferMood::Slide: return "Slide";
		case ESurferMood::GetUp: return "GetUp";
		case ESurferMood::Fly: return "Fly";
		case ESurferMood::Cheer: return "Cheer";
		case ESurferMood::Held: return "Held";
		case ESurferMood::Gather: return "Gather";
		case ESurferMood::Roam: return "Roam";
		}
		return "Other";
	}

	/** Distinct enemy entrances on the map, matching FWhistler::Room(). */
	int32 EntranceCount(const ARoundGame& Round)
	{
		const TArray<FRoad>& Roads = Round.Map().Roads;
		int32 Ways = 0;
		for (int32 i = 0; i < Roads.Num(); ++i)
		{
			bool bNew = Roads[i].Points.Num() > 0;
			for (int32 k = 0; k < i && bNew; ++k)
				bNew = !Roads[k].Points.Num() || FVector2f::Distance(Roads[k].Points[0], Roads[i].Points[0]) > 1500.f;
			Ways += bNew;
		}
		return FMath::Max(Ways, 1);
	}

	struct FFinding
	{
		std::string Kind;
		std::string Detail;
		int64 Step = 0;
		int32 Wave = 0;
		double RoundSeconds = 0;
		double RealSeconds = 0;
	};

	/** Seeded random player + invariant verifier + action recorder/replayer for one round. */
	struct FRandomSession
	{
		FJson Job;
		int32 Seed = 1;
		std::mt19937_64 Rng;
		ARoundGame* Game = nullptr;
		ABuggyPawn* Car = nullptr;
		UProfile* Profile = nullptr;
		AEndless* Endless = nullptr;

		// Configuration (populated from Job or deterministically chosen from Seed)
		FName MapName;
		FName Difficulty = "Medium";
		FName CarName = "Buggy";
		FName DriverName = "NanaNitro";
		int32 GarageStage = 1;
		FString Mode = TEXT("normal"); // normal, endless, own_waves
		TArray<FName> PickedTowers;
		int32 StartXp = -1;
		bool bUseSetup = true;
		bool bRecord = false;
		bool bStopOnFirst = true;
		bool bReplay = false;
		std::string TraceFile;
		std::ofstream TraceOut;

		// Replay schedule
		std::vector<FJson> ReplayActions;
		size_t ReplayPos = 0;

		// Runtime tracking
		int64 StepNum = 0;
		double SimLimit = 1800.0;
		double RealLimit = 120.0;
		int32 StepsPerFrame = 2;
		int32 EndlessWavesLimit = 8;

		// Action / drive timers (in real time so pauses/unpauses advance properly)
		double NextDriveAt = 0.0;
		double NextActionAt = 0.0;
		double UnpauseAt = -1.0;
		double CloseBuildAt = -1.0;
		double PickCardAt = -1.0;
		double ReleaseItemAt = -1.0;
		int32 HeldItemSlot = INDEX_NONE;
		bool bPauseMenuOpen = false;
		int32 DriveMode = 0; // 0=wander, 1=brake/reverse, 2=chase_chest_or_crowd, 3=drift_circle, 4=stop
		float DriveThrottle = 1.f, DriveSteer = 0.f;
		bool bDriveBoost = false, bDriveDrift = false;
		bool bEnteredEndless = false;
		bool bProfileSettled = false;

		// Invariant tracking
		bool bEverHadBank = false;
		int32 MaxCreditSeen = 0;
		int32 PrevXp = 0;
		int32 LastWaveSeen = -1;
		double WaveUnpausedSec = 0.0;
		double WaveEmptyUnpausedSec = 0.0;
		double WaveNoProgressSec = 0.0;
		double ReadyUnpausedSec = 0.0;
		double CountdownRealSec = 0.0;
		int32 StuckPausedFrames = 0;
		int32 LastKills = 0;
		double LastTotalDamage = 0.0;
		double LastTankLost = 0.0;
		double LastCarLost = 0.0;
		double LastTowerDamage = 0.0;
		double LastSurferClock = -1.0;
		double MaxWaveSec = 0.0;
		int32 MaxWaveReached = 0;

		// Action counters (for coverage reporting)
		std::map<std::string, int32> Counts;
		FList Recorded;
		std::vector<FFinding> Findings;
		std::set<std::string> SeenKinds;

		int32 RandInt(int32 Lo, int32 Hi)
		{
			if (Hi <= Lo) return Lo;
			std::uniform_int_distribution<int32> D(Lo, Hi);
			return D(Rng);
		}
		float RandFloat(float Lo = 0.f, float Hi = 1.f)
		{
			std::uniform_real_distribution<float> D(Lo, Hi);
			return D(Rng);
		}
		bool Chance(float P) { return RandFloat(0.f, 1.f) < P; }

		void RecordAction(const TSharedRef<FJsonObject>& Act)
		{
			const std::string Op = ToUtf8(*Text(Act, TEXT("op")));
			++Counts[Op];
			if (!bRecord) return;
			Act->SetNumberField(TEXT("step"), double(StepNum));
			Act->SetNumberField(TEXT("t"), R2(Game ? Game->News.RoundSeconds : 0.0));
			Recorded.Add(MakeShared<FJsonValueObject>(Act));
			if (TraceOut.is_open())
			{
				TraceOut << ToUtf8(*Written(Act)) << "\n";
				TraceOut.flush();
			}
		}

		void Fail(const std::string& Kind, const std::string& Detail)
		{
			if (SeenKinds.count(Kind)) return;
			SeenKinds.insert(Kind);
			FFinding F;
			F.Kind = Kind;
			F.Detail = Detail;
			F.Step = StepNum;
			F.Wave = Game ? Game->Wave() : 0;
			F.RoundSeconds = Game ? Game->News.RoundSeconds : 0.0;
			F.RealSeconds = FStage::World ? FStage::World->RealTimeSeconds : 0.0;
			Findings.push_back(F);
		}

		void PickSetup()
		{
			const FGameData& D = FGameData::Get();
			MapName = FName(*Text(Job, TEXT("map")));
			FString DiffStr = Text(Job, TEXT("difficulty"));
			Difficulty = DiffStr.IsEmpty() ? FName("Medium") : FName(*DiffStr);
			FString ModeStr = Text(Job, TEXT("mode"));
			Mode = ModeStr.IsEmpty() ? FString(TEXT("normal")) : ModeStr;
			SimLimit = Num(Job, TEXT("seconds"), 1800.0);
			RealLimit = Num(Job, TEXT("real_seconds"), 120.0);
			StepsPerFrame = FMath::Clamp(int32(Num(Job, TEXT("steps"), 2)), 1, 6);
			EndlessWavesLimit = int32(Num(Job, TEXT("endless_waves"), 8));
			bRecord = Yes(Job, TEXT("record"));
			bStopOnFirst = !Job->HasField(TEXT("stop_on_first")) || Yes(Job, TEXT("stop_on_first"));

			// Ready cars
			TArray<FName> Cars;
			for (const FDataRow& R : D.Table("car_extras").Rows)
				if (R.Flag("Ready")) Cars.Add(FName(*R.Cells[0]));
			if (Cars.IsEmpty()) Cars.Add("Buggy");

			// All drivers
			TArray<FName> Drivers;
			for (const FDataRow& R : D.Table("drivers").Rows)
				Drivers.Add(FName(*R.Cells[0]));
			if (Drivers.IsEmpty()) Drivers.Add("NanaNitro");

			// Ready towers
			TArray<FName> ReadyTowers;
			for (const FName K : D.TowerOrder)
				if (const FTowerInfo* I = D.Tower(K); I && I->bReady) ReadyTowers.Add(K);

			if (Job->HasField(TEXT("car")) && !Text(Job, TEXT("car")).IsEmpty())
				CarName = FName(*Text(Job, TEXT("car")));
			else
				CarName = Cars[RandInt(0, Cars.Num() - 1)];

			if (Job->HasField(TEXT("driver")) && !Text(Job, TEXT("driver")).IsEmpty())
				DriverName = FName(*Text(Job, TEXT("driver")));
			else
				DriverName = Drivers[RandInt(0, Drivers.Num() - 1)];

			if (Job->HasField(TEXT("garage")))
				GarageStage = FMath::Clamp(int32(Num(Job, TEXT("garage"), 1)), 0, 2);
			else
				GarageStage = RandInt(0, 2);

			if (Job->HasField(TEXT("use_setup")))
				bUseSetup = Yes(Job, TEXT("use_setup"));
			else
				bUseSetup = true;

			if (Job->HasField(TEXT("start_xp")))
				StartXp = int32(Num(Job, TEXT("start_xp"), -1));
			else if (Mode == TEXT("endless"))
				StartXp = RandInt(2500, 12000);

			if (const FList Given = Parts(Job, TEXT("towers")); Given.Num())
			{
				for (const auto& X : Given) PickedTowers.Add(FName(*X->AsString()));
			}
			else if (ReadyTowers.Num())
			{
				// Pick 4 to 8 unique ready towers, shuffling deterministically so every tower kind (including Bank, LifeguardPost, MaxVolume, etc.) gets heavy coverage.
				TArray<FName> Pool = ReadyTowers;
				for (int32 i = Pool.Num() - 1; i > 0; --i) std::swap(Pool[i], Pool[RandInt(0, i)]);
				const int32 Want = FMath::Min(Pool.Num(), RandInt(4, 8));
				for (int32 i = 0; i < Want; ++i) PickedTowers.Add(Pool[i]);
			}

			if (const FList Rep = Parts(Job, TEXT("replay")); Rep.Num() || Job->HasField(TEXT("replay")))
			{
				bReplay = true;
				for (const auto& X : Rep) ReplayActions.push_back(X->AsObject());
			}
		}

		bool Begin()
		{
			UWorld* W = FStage::World;
			const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController());
			Game = C ? C->GetRound() : nullptr;
			Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0));
			if (!Game || !Car) return false;

			// Remove ARoundTest so only our random player controls the car and choices.
			for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();

			// Deterministic seeds for both the game and our independent random player RNG.
			SeedRandom(uint64(Seed) * 2654435761u + 1);
			Rng.seed(uint64(Seed) * 0x9E3779B97F4A7C15ULL ^ 0x517cc1b727220a95ULL);

			PickSetup();

			Profile = UProfile::Get(Game);
			if (Profile)
			{
				// Unlock towers/cars on the isolated child profile so endless AddKinds and garage purchases work realistically.
				Profile->UnlockEverything();
			}

			const bool bOwnWaves = (Mode == TEXT("own_waves"));
			FNonstop::bOn = true;
			FNonstop::bRobots = !bOwnWaves;
			FNonstop::bByHand = bOwnWaves;

			// -RoundTest=idle makes ARoundGame::BeginPlay default Mode to Playtest (5 waves).
			// Switch back to Normal (each map's full 30-wave list with bosses and finales) unless overridden.
			const FString WaveMode = Text(Job, TEXT("wave_mode"));
			ARoundGame::Mode = WaveMode.IsEmpty() ? FName("Normal") : FName(*WaveMode);

			Game->RoundSeed = Seed;
			Game->SetDifficulty(Difficulty);
			Game->SetStage(GarageStage);

			if (bUseSetup)
			{
				FRoundSetup S;
				S.Map = MapName;
				S.Difficulty = Difficulty;
				S.Car = CarName;
				S.Driver = DriverName;
				S.Towers = PickedTowers;
				S.Levels = FCarModel::Levels(GarageStage);
				Game->UseSetup(S);
			}
			Game->Restart();

			// Never set Loot()->Decide: exercise the real chest pause/freeze/Answer/Take/Close flow!
			Game->Loot()->Decide = nullptr;
			Game->Loot()->DecideMerge = nullptr;

			Endless = AEndless::Of(Game);

			// For endless mode runs, reach endless via the exact same path as SMenuScreens::SkipToEndless().
			if (Mode == TEXT("endless"))
			{
				Game->SetBuilding(false);
				Game->SkipTo(Game->WaveCount());
				Game->StartWave();
				Game->SkipQueue();
				RoundClock::SendHome(*Game->Crowd());
				Game->CheckEnd();
				if (Game->GetPhase() == ERoundPhase::Won)
				{
					Game->KeepGoing();
					bEnteredEndless = true;
				}
				if (StartXp >= 0) Game->Xp = StartXp;
			}
			else if (const int32 FromWave = int32(Num(Job, TEXT("from_wave"), 0)); FromWave > 1)
			{
				Game->SkipTo(FMath::Clamp(FromWave, 1, Game->WaveCount()));
				if (StartXp >= 0) Game->Xp = StartXp;
			}

			Car->bAutoDrive = true;
			Car->AutoInput = FBuggyInput();
			PrevXp = Game->Xp;
			LastWaveSeen = Game->Wave();
			LastSurferClock = Game->Crowd() ? Game->Crowd()->Clock() : 0.0;
			return true;
		}

		// ---- execute one concrete action (used by both live random player and replay/shrinker)
		void ExecuteAction(const FJson& A)
		{
			const FString Op = Text(A, TEXT("op"));
			if (Op == TEXT("drive"))
			{
				Car->AutoInput.Throttle = float(Num(A, TEXT("throttle"), 0.0));
				Car->AutoInput.Steer = float(Num(A, TEXT("steer"), 0.0));
				Car->AutoInput.bBoost = Yes(A, TEXT("boost"));
				Car->AutoInput.bDrift = Yes(A, TEXT("drift"));
			}
			else if (Op == TEXT("recover"))
			{
				if (!Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
					Car->Recover(TEXT("random"));
			}
			else if (Op == TEXT("trick"))
			{
				if (!Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
					Game->Trick.Press(*Game);
			}
			else if (Op == TEXT("item_press"))
			{
				const int32 Slot = int32(Num(A, TEXT("slot"), 0));
				if (Game->Items() && Slot >= 0 && Slot < AItemThrower::Slots && !Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
				{
					Game->Items()->Press(Slot, Slot == 0 ? EKeys::Q : EKeys::E);
					HeldItemSlot = Slot;
				}
			}
			else if (Op == TEXT("item_aim"))
			{
				if (Game->Items() && Game->Items()->IsHeld())
					Game->Items()->Aim(FVector2f(float(Num(A, TEXT("x"), 0.0)), float(Num(A, TEXT("y"), 0.0))), float(Num(A, TEXT("dt"), 0.1)));
			}
			else if (Op == TEXT("item_release"))
			{
				const int32 Slot = int32(Num(A, TEXT("slot"), 0));
				if (Game->Items() && Slot >= 0 && Slot < AItemThrower::Slots)
				{
					Game->Items()->Release(Slot, Slot == 0 ? EKeys::Q : EKeys::E);
					if (HeldItemSlot == Slot) HeldItemSlot = INDEX_NONE;
				}
			}
			else if (Op == TEXT("pause"))
			{
				const bool bOn = Yes(A, TEXT("on"));
				Game->SetPaused(bOn);
				bPauseMenuOpen = bOn;
			}
			else if (Op == TEXT("build_mode"))
			{
				const bool bOn = Yes(A, TEXT("on"));
				if (!bOn || (!Game->IsOver() && !Game->IsPicking()))
					Game->SetBuilding(bOn);
			}
			else if (Op == TEXT("start_wave"))
			{
				if (Game->CanStartWave()) Game->StartWave();
			}
			else if (Op == TEXT("build_site"))
			{
				const int32 Site = int32(Num(A, TEXT("site"), 0));
				const FName Kind(*Text(A, TEXT("kind")));
				if (!Game->IsOver() && !Game->IsPicking()) Game->Build(Site, Kind);
			}
			else if (Op == TEXT("build_free"))
			{
				const FVector2f At(float(Num(A, TEXT("x"), 0.0)), float(Num(A, TEXT("y"), 0.0)));
				const FName Kind(*Text(A, TEXT("kind")));
				if (!Game->IsOver() && !Game->IsPicking())
				{
					const FBuildSpot Spot = FBuildRules::Check(*Game, At, Kind);
					if (Spot.bOk) Game->BuildAt(Spot, Kind);
				}
			}
			else if (Op == TEXT("upgrade"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Path = int32(Num(A, TEXT("path"), 0));
				if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
					Game->PayUpgrade(*T, Path);
			}
			else if (Op == TEXT("free_upgrade"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Path = int32(Num(A, TEXT("path"), 0));
				if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
					Game->FreeUpgrade(*T, Path);
			}
			else if (Op == TEXT("goal"))
			{
				if (ATowerActor* T = Game->Tower(int32(Num(A, TEXT("tower"), -1))); T && !Game->IsOver() && !Game->IsPicking())
					Game->ToggleGoal(*T, int32(Num(A, TEXT("path"), 0)), int32(Num(A, TEXT("tier"), 1)));
			}
			else if (Op == TEXT("repair"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
					Game->PayRepair(*T);
			}
			else if (Op == TEXT("merge"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
					MergedTowers::Buy(*Game, *T);
			}
			else if (Op == TEXT("sell"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (Endless) if (ATowerActor* T = Game->Tower(Idx)) Endless->Sell(*T);
			}
			else if (Op == TEXT("move"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Site = int32(Num(A, TEXT("site"), -1));
				if (Endless) if (ATowerActor* T = Game->Tower(Idx)) Endless->Move(*T, Site);
			}
			else if (Op == TEXT("card_merge"))
			{
				ALootField* Loot = Game->Loot();
				if (Loot && Loot->IsPicking() && Loot->Asks().Num())
				{
					const FString Name = Text(A, TEXT("name"));
					const FName Super = Name.IsEmpty() ? NAME_None : FName(*Name);
					if (!Loot->Answer(Super)) Loot->Close();
				}
			}
			else if (Op == TEXT("card_pick"))
			{
				ALootField* Loot = Game->Loot();
				if (Loot && Loot->IsPicking() && Loot->Offers().Num())
				{
					const int32 Idx = FMath::Clamp(int32(Num(A, TEXT("index"), 0)), 0, Loot->Offers().Num() - 1);
					Loot->Take(Idx);
					Loot->Close();
				}
			}
			else if (Op == TEXT("card_full"))
			{
				if (ALootField* Loot = Game->Loot(); Loot && Loot->IsFullChest())
				{
					Loot->TakeFull(EFullPrize(1 + FMath::Clamp(int32(Num(A, TEXT("index"), 0)), 0, 2)), Yes(A, TEXT("always")));
					Loot->Close();
				}
			}
			else if (Op == TEXT("card_roll"))
			{
				if (ALootField* Loot = Game->Loot(); Loot && Loot->IsPicking() && Loot->Asks().IsEmpty()) Loot->Roll();
			}
			else if (Op == TEXT("card_throw"))
			{
				if (ALootField* Loot = Game->Loot(); Loot && Loot->IsPicking() && Loot->Asks().IsEmpty()) Loot->ThrowOut(int32(Num(A, TEXT("index"), 0)));
			}
			else if (Op == TEXT("replace"))
			{
				if (Endless) Endless->Replace(FName(*Text(A, TEXT("old"))), FName(*Text(A, TEXT("new"))));
			}
			else if (Op == TEXT("undo_swap"))
			{
				if (Endless) Endless->Undo();
			}
			else if (Op == TEXT("keep_going"))
			{
				if (Game->GetPhase() == ERoundPhase::Won)
				{
					Game->KeepGoing();
					bEnteredEndless = true;
				}
			}
			else if (Op == TEXT("profile_finish"))
			{
				if (Profile)
				{
					const FPay Pay = Game->IsEndless()
						? Profile->FinishEndless(MapName, Difficulty, Game->ExtraCleared())
						: Profile->FinishRound(UProfile::Read(*Game, MapName));
					if (Pay.Points < 0)
						Fail("negative_payout", "FinishRound/FinishEndless returned negative points: " + std::to_string(Pay.Points));
				}
			}
			else if (Op == TEXT("profile_buy"))
			{
				if (Profile) Profile->Buy(FName(*Text(A, TEXT("car"))), FName(*Text(A, TEXT("part"))));
			}
			else if (Op == TEXT("profile_buy_car"))
			{
				if (Profile) Profile->BuyCar(FName(*Text(A, TEXT("car"))));
			}
		}

		void Emit(const TSharedRef<FJsonObject>& Act)
		{
			RecordAction(Act);
			ExecuteAction(Act);
		}

		TSharedRef<FJsonObject> MakeOp(const TCHAR* Op) const
		{
			TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetStringField(TEXT("op"), Op);
			return O;
		}

		// ---- driving helper: steers toward a 2D target (chest, crowd, or knocked tower) or drives/brakes at random
		void UpdateDrive(double RealNow)
		{
			if (RealNow < NextDriveAt) return;
			NextDriveAt = RealNow + RandFloat(0.2f, 1.4f);

			const float R = RandFloat();
			if (R < 0.18f)
			{
				// Brake / reverse / handbrake
				DriveThrottle = Chance(0.6f) ? -1.f : -RandFloat(0.3f, 1.f);
				DriveSteer = RandFloat(-1.f, 1.f);
				bDriveBoost = Chance(0.15f);
				bDriveDrift = Chance(0.55f);
			}
			else if (R < 0.24f)
			{
				// Full stop / handbrake hold
				DriveThrottle = 0.f;
				DriveSteer = RandFloat(-0.5f, 0.5f);
				bDriveBoost = false;
				bDriveDrift = Chance(0.7f);
			}
			else if (R < 0.80f)
			{
				// Goal-directed driving (so chests, XP stars, crowds, knocked towers and shrines get visited!)
				FVector Target = FVector::ZeroVector;
				bool bHave = false;
				const FVector Pos = Car->GetActorLocation();
				if (Game->Loot()->Chests().Num() && Chance(0.85f))
				{
					double Best = 1e18;
					for (const FChest& B : Game->Loot()->Chests())
						if (B.bLanded && !B.bLeaving)
							if (const double D = FVector::DistSquared2D(B.At, Pos); D < Best) { Best = D; Target = B.At; bHave = true; }
				}
				if (!bHave && Game->Surfers && Game->Surfers->Alive() > 0 && Chance(0.75f))
				{
					double Best = 1e18;
					for (const FSurfer& S : Game->Surfers->Surfers)
						if (!S.bDead && !S.bOurs)
							if (const double D = FVector::DistSquared2D(S.Pos, Pos); D < Best) { Best = D; Target = S.Pos; bHave = true; }
				}
				if (!bHave && Game->Stars().Num())
				{
					const FXpDrop& Drop = Game->Stars()[RandInt(0, Game->Stars().Num() - 1)];
					Target = Drop.At; bHave = true;
				}
				if (bHave)
				{
					const FVector To = Target - Pos;
					const float WantYaw = float(To.Rotation().Yaw);
					const float Delta = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), WantYaw);
					DriveSteer = FMath::Clamp(Delta / 30.f, -1.f, 1.f);
					DriveThrottle = std::abs(Delta) > 130.f ? -0.8f : 1.f;
					bDriveBoost = std::abs(Delta) < 28.f && Chance(0.6f);
					bDriveDrift = std::abs(Delta) > 55.f && Chance(0.4f);
				}
				else
				{
					DriveThrottle = 1.f;
					DriveSteer = RandFloat(-1.f, 1.f);
					bDriveBoost = Chance(0.35f);
					bDriveDrift = Chance(0.25f);
				}
			}
			else
			{
				// Chaotic random steering, boosting, drifting
				DriveThrottle = RandFloat(-1.f, 1.f);
				DriveSteer = RandFloat(-1.f, 1.f);
				bDriveBoost = Chance(0.5f);
				bDriveDrift = Chance(0.4f);
			}

			TSharedRef<FJsonObject> A = MakeOp(TEXT("drive"));
			A->SetNumberField(TEXT("throttle"), R2(DriveThrottle));
			A->SetNumberField(TEXT("steer"), R2(DriveSteer));
			A->SetBoolField(TEXT("boost"), bDriveBoost);
			A->SetBoolField(TEXT("drift"), bDriveDrift);
			Emit(A);
		}

		// ---- random gameplay decisions (pause, build, upgrade, merge, sell, move, pick cards, swap, items, tricks)
		void DecideRandom(double RealNow)
		{
			// 1. If won, enter endless (up to EndlessWavesLimit extra waves) or settle profile and finish
			if (Game->GetPhase() == ERoundPhase::Won)
			{
				if (!bEnteredEndless && EndlessWavesLimit > 0)
				{
					Emit(MakeOp(TEXT("profile_finish")));
					Emit(MakeOp(TEXT("keep_going")));
					return;
				}
			}
			if (Game->IsOver()) return;

			// 2. Handle active pause menu release
			if (Game->IsPaused() && UnpauseAt >= 0.0 && RealNow >= UnpauseAt)
			{
				UnpauseAt = -1.0;
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), false);
				Emit(A);
				return;
			}

			// 3. Handle open chest / card picking (real pause-on-chest path!)
			ALootField* Loot = Game->Loot();
			if (Loot && Loot->IsPicking())
			{
				// Occasionally pause/unpause right on top of a loot screen!
				if (!Game->IsPaused() && Chance(0.08f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
					A->SetBoolField(TEXT("on"), true);
					Emit(A);
					UnpauseAt = RealNow + RandFloat(0.05f, 0.35f);
					return;
				}
				if (Game->IsPaused()) return;
				if (PickCardAt < 0.0) { PickCardAt = RealNow + RandFloat(0.0f, 0.25f); return; }
				if (RealNow < PickCardAt) return;
				PickCardAt = -1.0;

				if (Loot->Asks().Num() > 0)
				{
					// Either accept a random merge or decline ("keep both" -> empty name)
					const int32 N = Loot->Asks().Num();
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_merge"));
					if (Chance(0.75f))
						A->SetStringField(TEXT("name"), Loot->Asks()[RandInt(0, N - 1)].ToString());
					else
						A->SetStringField(TEXT("name"), TEXT(""));
					Emit(A);
				}
				else if (Loot->IsFullChest())
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_full"));
					A->SetNumberField(TEXT("index"), RandInt(0, 2));
					A->SetBoolField(TEXT("always"), Chance(0.2f));
					Emit(A);
				}
				else if (Loot->CanRoll() && Chance(0.35f)) Emit(MakeOp(TEXT("card_roll")));
				else if (Loot->CanThrow(0) && Chance(0.25f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_throw"));
					A->SetNumberField(TEXT("index"), RandInt(0, Loot->Offers().Num() - 1));
					Emit(A);
				}
				else if (Loot->Offers().Num() > 0)
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_pick"));
					A->SetNumberField(TEXT("index"), RandInt(0, Loot->Offers().Num() - 1));
					Emit(A);
				}
				return;
			}
			PickCardAt = -1.0;

			// 4. Handle closing build mode after a build burst
			if (Game->IsBuilding() && CloseBuildAt >= 0.0 && RealNow >= CloseBuildAt)
			{
				CloseBuildAt = -1.0;
				TSharedRef<FJsonObject> A = MakeOp(TEXT("build_mode"));
				A->SetBoolField(TEXT("on"), false);
				Emit(A);
				return;
			}

			// 5. Handle releasing a held thrown item
			if (HeldItemSlot != INDEX_NONE && ReleaseItemAt >= 0.0)
			{
				if (RealNow >= ReleaseItemAt)
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("item_release"));
					A->SetNumberField(TEXT("slot"), HeldItemSlot);
					ReleaseItemAt = -1.0;
					Emit(A);
					return;
				}
				else if (Game->Items() && Game->Items()->IsHeld() && Chance(0.35f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("item_aim"));
					A->SetNumberField(TEXT("x"), R2(RandFloat(-600.f, 600.f)));
					A->SetNumberField(TEXT("y"), R2(RandFloat(-600.f, 600.f)));
					A->SetNumberField(TEXT("dt"), 0.05);
					Emit(A);
				}
			}

			// 6. Drive updates (when not paused/building)
			if (!Game->IsPaused() && !Game->IsBuilding()) UpdateDrive(RealNow);

			// 7. Periodic random player actions
			if (RealNow < NextActionAt) return;
			NextActionAt = RealNow + RandFloat(0.25f, 1.5f);

			// While paused in pause menu, wait for UnpauseAt (or occasionally toggle build mode from pause menu, like RoundScreens.cpp:2058)
			if (Game->IsPaused())
			{
				if (Chance(0.2f) && !Game->IsPicking())
				{
					TSharedRef<FJsonObject> B = MakeOp(TEXT("build_mode"));
					B->SetBoolField(TEXT("on"), !Game->IsBuilding());
					Emit(B);
					TSharedRef<FJsonObject> P = MakeOp(TEXT("pause"));
					P->SetBoolField(TEXT("on"), false);
					Emit(P);
					UnpauseAt = -1.0;
					if (Game->IsBuilding()) CloseBuildAt = RealNow + RandFloat(0.15f, 0.7f);
				}
				return;
			}

			// Manual wave start when ready (always eventually starts in own_waves mode, sometimes early in nonstop mode)
			if (Game->CanStartWave() && (Mode == TEXT("own_waves") ? Chance(0.45f) : Chance(0.18f)))
			{
				Emit(MakeOp(TEXT("start_wave")));
				return;
			}

			// Random pause/unpause (including during countdown, fighting, and building!)
			if (Chance(0.05f))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), true);
				Emit(A);
				UnpauseAt = RealNow + RandFloat(0.04f, 0.45f);
				return;
			}

			// Random toggle build mode
			if (!Game->IsBuilding() && Chance(0.08f))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("build_mode"));
				A->SetBoolField(TEXT("on"), true);
				Emit(A);
				CloseBuildAt = RealNow + RandFloat(0.15f, 0.7f);
				// Fall through to perform a build/upgrade/sell/merge/move action while in build mode!
			}

			// Now and then a tower gets something to work towards by itself, or loses it again
			if (Game->Towers.Num() && Chance(0.03f))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("goal"));
				A->SetNumberField(TEXT("tower"), RandInt(0, Game->Towers.Num() - 1));
				A->SetNumberField(TEXT("path"), RandInt(0, 1));
				A->SetNumberField(TEXT("tier"), RandInt(1, 6));
				Emit(A);
				return;
			}

			// Take free upgrades immediately when available
			for (int32 i = 0; i < Game->Towers.Num(); ++i)
			{
				ATowerActor* T = Game->Towers[i];
				if (!T || !T->bFree || T->IsKnockedOut()) continue;
				int32 Path = RandInt(0, 1);
				if (!T->CanUpgrade(Path)) Path = 1 - Path;
				if (T->CanUpgrade(Path))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("free_upgrade"));
					A->SetNumberField(TEXT("tower"), i);
					A->SetNumberField(TEXT("path"), Path);
					Emit(A);
					return;
				}
			}

			// Prioritize tower merges when offered so merged towers & splitting get heavily tested!
			if (Game->IsEndless() || FMerged::bAnyRound || MergedTowers::IsLucky(*Game))
			{
				TArray<int32> Mergeable;
				for (int32 i = 0; i < Game->Towers.Num(); ++i)
				{
					ATowerActor* T = Game->Towers[i];
					ATowerActor* Other = nullptr; FMergeInfo Info;
					if (T && MergedTowers::Offered(*Game, *T, Other, Info) && FClam::Purse(*Game) >= MergedTowers::Price(*Game))
						Mergeable.Add(i);
				}
				if (Mergeable.Num() && Chance(0.85f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("merge"));
					A->SetNumberField(TEXT("tower"), Mergeable[RandInt(0, Mergeable.Num() - 1)]);
					Emit(A);
					return;
				}
			}

			// Choose a random category of player action
			const int32 Roll = RandInt(0, 99);

			if (Roll < 26)
			{
				// Build a tower (either on a marked square or anywhere via BuildAt)
				const TArray<FName>& Kinds = Game->TowerKinds();
				if (Kinds.IsEmpty()) return;
				FName Kind = Kinds[RandInt(0, Kinds.Num() - 1)];

				// In endless, sometimes pick a kind that can merge with an existing tower
				if (Game->IsEndless() && Game->Towers.Num() && Chance(0.55f))
				{
					TArray<FName> Partners;
					for (const ATowerActor* X : Game->Towers)
						if (X && X->Info && !MergedTowers::IsMerged(*X) && !MergedTowers::Whole(*Game, *X))
							for (const FName K : Kinds)
								if (MergedTowers::Of(X->Info->Name, K).IsSet()) Partners.AddUnique(K);
					if (Partners.Num()) Kind = Partners[RandInt(0, Partners.Num() - 1)];
				}

				const FTowerInfo* Info = FGameData::Get().Tower(Kind);
				if (!Info || FClam::Purse(*Game) < Info->BuildXp) return;

				if (Chance(0.65f))
				{
					// Pick a valid marked square (preferring linked squares near mergeable existing towers!)
					TArray<int32> Free, Linked;
					for (int32 s = 0; s < Game->Roads.OwnSites; ++s)
					{
						if (!Game->CanBuild(s, Kind)) continue;
						Free.Add(s);
						const int32 G = Game->Roads.Sites[s].Group;
						if (G) for (const ATowerActor* X : Game->Towers)
							if (X && X->Site && X->Site->Group == G && !MergedTowers::IsMerged(*X) && MergedTowers::Of(X->Info->Name, Kind).IsSet())
							{ Linked.Add(s); break; }
					}
					const TArray<int32>& Pool = (Linked.Num() && Chance(0.75f)) ? Linked : Free;
					if (Pool.Num())
					{
						TSharedRef<FJsonObject> A = MakeOp(TEXT("build_site"));
						A->SetNumberField(TEXT("site"), Pool[RandInt(0, Pool.Num() - 1)]);
						A->SetStringField(TEXT("kind"), Kind.ToString());
						Emit(A);
					}
				}
				else if (FBuildRules::bAnywhere && FBuildRules::Knows(*Game))
				{
					// Try up to 6 random free spots near roads or existing towers
					for (int32 Try = 0; Try < 6; ++Try)
					{
						FVector2f At = FVector2f::ZeroVector;
						if (Game->Towers.Num() && Chance(0.55f))
						{
							const ATowerActor* Ref = Game->Towers[RandInt(0, Game->Towers.Num() - 1)];
							const float Ang = RandFloat(0.f, 2.f * PI);
							const float Rad = RandFloat(1450.f, 2100.f);
							At = FVector2f(Ref->GetActorLocation().X + std::cos(Ang) * Rad, Ref->GetActorLocation().Y + std::sin(Ang) * Rad);
						}
						else if (Game->Roads.Roads.Num())
						{
							const FRoad& Rd = Game->Roads.Roads[RandInt(0, Game->Roads.Roads.Num() - 1)];
							const float Along = RandFloat(5.f, FMath::Max(Rd.Length() - 5.f, 6.f));
							const FVector2f P = Rd.At(Along);
							const float Ang = RandFloat(0.f, 2.f * PI);
							const float Rad = RandFloat(1300.f, 2800.f);
							At = P + FVector2f(std::cos(Ang) * Rad, std::sin(Ang) * Rad);
						}
						const FBuildSpot Spot = FBuildRules::Check(*Game, At, Kind);
						if (Spot.bOk)
						{
							TSharedRef<FJsonObject> A = MakeOp(TEXT("build_free"));
							A->SetNumberField(TEXT("x"), R2(At.X));
							A->SetNumberField(TEXT("y"), R2(At.Y));
							A->SetStringField(TEXT("kind"), Kind.ToString());
							Emit(A);
							break;
						}
					}
				}
			}
			else if (Roll < 62)
			{
				// Upgrade a random tower (strongly biasing towers that have a mergeable neighbour toward tier 6!)
				TArray<TPair<int32, int32>> Up, Push6, MergePair;
				const int32 Purse = FClam::Purse(*Game);
				for (int32 i = 0; i < Game->Towers.Num(); ++i)
				{
					ATowerActor* T = Game->Towers[i];
					if (!T || T->bFree || T->IsKnockedOut() || MergedTowers::IsMerged(*T)) continue;
					bool bHasPartner = false;
					if (Game->IsEndless() && !MergedTowers::Whole(*Game, *T) && T->Site)
					{
						for (const ATowerActor* O : Game->Towers)
						{
							if (!O || O == T || !O->Site || MergedTowers::IsMerged(*O) || MergedTowers::Whole(*Game, *O)) continue;
							const bool bLink = (O->Site->bAdded || T->Site->bAdded || (O->Site->Group && O->Site->Group == T->Site->Group))
								&& FVector::Dist2D(O->Site->Where, T->Site->Where) <= 2236.0;
							if (bLink && MergedTowers::Of(T->Info->Name, O->Info->Name).IsSet()) { bHasPartner = true; break; }
						}
					}
					for (int32 p = 0; p < 2; ++p)
						if (T->CanUpgrade(p) && Purse >= T->Missing(p))
						{
							Up.Add({ i, p });
							if (T->Tier[p] >= T->Tier[1 - p] && T->Tier[p] < 6)
							{
								Push6.Add({ i, p });
								if (bHasPartner && T->Tier[0] < 6 && T->Tier[1] < 6) MergePair.Add({ i, p });
							}
						}
				}
				const auto& Pool = (MergePair.Num() && Chance(0.65f)) ? MergePair : (Push6.Num() && Chance(0.55f)) ? Push6 : Up;
				if (Pool.Num())
				{
					const auto& Pick = Pool[RandInt(0, Pool.Num() - 1)];
					TSharedRef<FJsonObject> A = MakeOp(TEXT("upgrade"));
					A->SetNumberField(TEXT("tower"), Pick.Key);
					A->SetNumberField(TEXT("path"), Pick.Value);
					Emit(A);
				}
			}
			else if (Roll < 68)
			{
				// Repair a knocked-out tower
				TArray<int32> Out;
				for (int32 i = 0; i < Game->Towers.Num(); ++i)
					if (ATowerActor* T = Game->Towers[i]; T && T->IsKnockedOut() && FClam::Purse(*Game) >= Game->RepairPrice(*T)) Out.Add(i);
				if (Out.Num())
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("repair"));
					A->SetNumberField(TEXT("tower"), Out[RandInt(0, Out.Num() - 1)]);
					Emit(A);
				}
			}
			else if (Roll < 74)
			{
				// Sell a random tower (endless only, via real Endless->Sell — including halves of merged towers!)
				if (Endless && Endless->CanSwap() && Game->Towers.Num() > 2)
				{
					TArray<int32> Sellable;
					for (int32 i = 0; i < Game->Towers.Num(); ++i)
						if (ATowerActor* T = Game->Towers[i]; T && !MergedTowers::IsMerged(*T)) Sellable.Add(i);
					if (Sellable.Num())
					{
						TSharedRef<FJsonObject> A = MakeOp(TEXT("sell"));
						A->SetNumberField(TEXT("tower"), Sellable[RandInt(0, Sellable.Num() - 1)]);
						Emit(A);
					}
				}
			}
			else if (Roll < 80)
			{
				// Move a random tower to another site (endless only, via real Endless->Move)
				if (Endless && Endless->CanSwap() && Game->Towers.Num() > 0)
				{
					TArray<int32> Movable;
					for (int32 i = 0; i < Game->Towers.Num(); ++i)
						if (ATowerActor* T = Game->Towers[i]; T && !MergedTowers::IsMerged(*T)) Movable.Add(i);
					if (Movable.Num())
					{
						const int32 Idx = Movable[RandInt(0, Movable.Num() - 1)];
						const ATowerActor* T = Game->Towers[Idx];
						TArray<int32> Sites;
						for (int32 s = 0; s < Game->Roads.OwnSites; ++s)
							if (!Game->TowerAt(s) && !Game->IsCrowded(s, T->Info->Name, T) && TowerFit::Fits(*Game, Game->Roads.Sites[s], T->Info->Name))
								Sites.Add(s);
						if (Sites.Num())
						{
							TSharedRef<FJsonObject> A = MakeOp(TEXT("move"));
							A->SetNumberField(TEXT("tower"), Idx);
							A->SetNumberField(TEXT("site"), Sites[RandInt(0, Sites.Num() - 1)]);
							Emit(A);
						}
					}
				}
			}
			else if (Roll < 87)
			{
				// Endless weapon/effect Replace or Undo
				if (Endless && Endless->CanSwap())
				{
					if (Endless->CanUndo() && Chance(0.35f))
					{
						Emit(MakeOp(TEXT("undo_swap")));
					}
					else
					{
						const bool bEff = Chance(0.5f);
						const FLoadout& Load = Game->Weapons->Load;
						const TArray<FCarried>& Carried = bEff ? Load.Effects : Load.Weapons;
						const TArray<FName> Choices = Endless->Choices(bEff);
						if (Carried.Num() && Choices.Num())
						{
							TSharedRef<FJsonObject> A = MakeOp(TEXT("replace"));
							A->SetStringField(TEXT("old"), Carried[RandInt(0, Carried.Num() - 1)].Name.ToString());
							A->SetStringField(TEXT("new"), Choices[RandInt(0, Choices.Num() - 1)].ToString());
							Emit(A);
						}
					}
				}
			}
			else if (Roll < 94)
			{
				// Throw an item (slot 0 or 1), either tap-drop or hold-and-aim
				if (!Game->IsBuilding() && Game->Items() && HeldItemSlot == INDEX_NONE)
				{
					const int32 Slot = RandInt(0, 1);
					if (Game->Items()->Left(Slot) > 0)
					{
						TSharedRef<FJsonObject> A = MakeOp(TEXT("item_press"));
						A->SetNumberField(TEXT("slot"), Slot);
						Emit(A);
						ReleaseItemAt = RealNow + (Chance(0.5f) ? 0.04f : RandFloat(0.25f, 1.0f));
					}
				}
			}
			else if (Roll < 98)
			{
				// Car trick button
				if (!Game->IsBuilding()) Emit(MakeOp(TEXT("trick")));
			}
			else
			{
				// Manual car recovery (R key)
				if (!Game->IsBuilding()) Emit(MakeOp(TEXT("recover")));
			}
		}

		// ---- comprehensive invariant checks run every single simulation step
		void CheckInvariants(UWorld* W, float RealDt)
		{
			if (!Game || !Car) return;

			// Track Bank (Clamantha) credit limit legitimately seen in this round
			for (const ATowerActor* T : Game->Towers)
			{
				if (T && T->Info && T->Info->Name == "Bank")
				{
					bEverHadBank = true;
					MaxCreditSeen = FMath::Max(MaxCreditSeen, FMath::RoundToInt(T->Stat("CreditMost")));
					if (const FTowerAct* Act = T->Character())
					{
						const float Sav = Act->Savings();
						if (!std::isfinite(Sav) || Sav < -0.01f)
							Fail("bad_bank_savings", "Bank vault savings=" + std::to_string(Sav));
					}
				}
			}

			// 1. XP & News invariants
			if (!std::isfinite(Game->News.CarDamage) || Game->News.CarDamage < -0.01f
				|| !std::isfinite(Game->News.TowerDamage) || Game->News.TowerDamage < -0.01f
				|| !std::isfinite(Game->News.ItemDamage) || Game->News.ItemDamage < -0.01f
				|| !std::isfinite(Game->News.TankLost) || Game->News.TankLost < -0.01f
				|| !std::isfinite(Game->News.CarLost) || Game->News.CarLost < -0.01f
				|| !std::isfinite(Game->News.XpEarned) || Game->News.XpEarned < -0.01f)
				Fail("bad_news_numbers", "Negative or NaN round stats in News");
			if (!bEverHadBank && Game->Xp < 0)
				Fail("negative_xp", "Xp became negative (" + std::to_string(Game->Xp) + ") with no Bank tower ever built");
			if (bEverHadBank && Game->Xp < -MaxCreditSeen - 1)
				Fail("xp_below_credit_limit", "Xp=" + std::to_string(Game->Xp) + " below max Bank credit (-" + std::to_string(MaxCreditSeen) + ")");
			if (PrevXp < 0 && Game->Xp < PrevXp)
				Fail("spent_while_in_debt", "Xp decreased while already negative: " + std::to_string(PrevXp) + " -> " + std::to_string(Game->Xp));
			PrevXp = Game->Xp;

			if (!std::isfinite(Game->XpBank) || Game->XpBank < -0.01f)
				Fail("bad_xp_bank", "XpBank=" + std::to_string(Game->XpBank));

			// 2. Money (Profile garage points) invariants
			if (Profile)
			{
				if (Profile->Points() < 0)
					Fail("negative_money", "Profile garage points negative: " + std::to_string(Profile->Points()));
				for (const FName Part : UProfile::Parts())
				{
					const int32 Lv = Profile->Level(CarName, Part);
					if (Lv < 0 || Lv > UProfile::MostLevels)
						Fail("bad_garage_level", "Garage level out of range for " + ToUtf8(*Part.ToString()) + ": " + std::to_string(Lv));
				}
			}

			// 3. Health & phase consistency
			if (!std::isfinite(Game->Health) || !std::isfinite(Game->MaxHealth) || !std::isfinite(Game->TankHealth) || !std::isfinite(Game->TankMax))
				Fail("nan_health", "Non-finite health: car=" + std::to_string(Game->Health) + "/" + std::to_string(Game->MaxHealth) + " tank=" + std::to_string(Game->TankHealth) + "/" + std::to_string(Game->TankMax));
			if (Game->TankHealth < -0.01f || Game->TankHealth > Game->TankMax + 1.f)
				Fail("impossible_tank_health", "TankHealth=" + std::to_string(Game->TankHealth) + " TankMax=" + std::to_string(Game->TankMax));
			if (Game->Health < -0.01f || Game->Health > Game->MaxHealth + 1.f)
				Fail("impossible_car_health", "CarHealth=" + std::to_string(Game->Health) + " MaxHealth=" + std::to_string(Game->MaxHealth));
			if (!Game->bEndlessHealth && !Game->IsOver() && (Game->TankHealth <= 0.f || Game->Health <= 0.f))
				Fail("alive_with_zero_health", "Round not over with TankHealth=" + std::to_string(Game->TankHealth) + " CarHealth=" + std::to_string(Game->Health) + " Phase=" + PhaseName(Game->GetPhase()));
			if (Game->GetPhase() == ERoundPhase::Won && Game->Wave() < Game->WaveCount())
				Fail("won_before_last_wave", "Phase=Won at wave " + std::to_string(Game->Wave()) + " < " + std::to_string(Game->WaveCount()));

			// 4. Pause / Picking / Countdown consistency
			const ALootField* Loot = Game->Loot();
			if (Loot)
			{
				if (Game->IsPicking() != Loot->IsPicking())
					Fail("picking_flag_mismatch", "Game->IsPicking()=" + std::to_string(Game->IsPicking()) + " != Loot->IsPicking()=" + std::to_string(Loot->IsPicking()));
				if (Loot->IsPicking() && Loot->Asks().IsEmpty() && Loot->Offers().IsEmpty() && !Loot->IsFullChest())
					Fail("empty_loot_screen", "Loot->IsPicking() is true with both Asks and Offers empty");
			}
			const bool bShouldBePaused = Game->IsPaused() || Game->IsBuilding() || Game->IsPicking() || Game->CountDown() > 0.f || Game->bSettling;
			if (!bShouldBePaused && !Game->IsOver() && W->IsPaused())
			{
				if (++StuckPausedFrames > 3)
					Fail("stuck_paused", "World remains paused while IsPaused=0 IsBuilding=0 IsPicking=0 CountDown=" + std::to_string(Game->CountDown()));
			}
			else StuckPausedFrames = 0;

			if (Game->CountDown() > 0.f && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
			{
				CountdownRealSec += RealDt;
				if (CountdownRealSec > 10.0)
					Fail("stuck_countdown", "CountDown stuck at " + std::to_string(Game->CountDown()) + " after 10s real time");
			}
			else CountdownRealSec = 0.0;

			// 5. Car state & bounds
			const FVector CarLoc = Car->GetActorLocation();
			const FBuggyState& BS = Car->GetState();
			if (!Finite3(CarLoc) || !Finite3(BS.Velocity) || !Finite3(BS.AngularVelocity))
				Fail("car_nan", "Car NaN state at loc=(" + std::to_string(CarLoc.X) + "," + std::to_string(CarLoc.Y) + "," + std::to_string(CarLoc.Z) + ")");
			else if (!InBounds(CarLoc))
				Fail("car_out_of_bounds", "Car out of bounds at (" + std::to_string(CarLoc.X) + "," + std::to_string(CarLoc.Y) + "," + std::to_string(CarLoc.Z) + ")");
			if (!std::isfinite(BS.Boost) || BS.Boost < -0.01f || BS.Boost > 1.05f)
				Fail("bad_boost", "Car boost out of range: " + std::to_string(BS.Boost));

			// 6. Tower invariants
			std::set<const FTowerSite*> SeenSites;
			int32 Lifeguards = 0;
			for (int32 i = 0; i < Game->Towers.Num(); ++i)
			{
				const ATowerActor* T = Game->Towers[i];
				if (!T) { Fail("null_tower", "Null tower at index " + std::to_string(i)); continue; }
				if (T->Index != i)
					Fail("tower_index_mismatch", "Towers[" + std::to_string(i) + "]->Index=" + std::to_string(T->Index));
				if (!T->Info || !T->Site)
					{ Fail("tower_missing_info_or_site", "Tower " + std::to_string(i) + " missing Info or Site"); continue; }
				if (T->Tier[0] < 0 || T->Tier[0] > 6 || T->Tier[1] < 0 || T->Tier[1] > 6)
					Fail("impossible_tower_tier", ToUtf8(*T->Info->Name.ToString()) + " tier=" + std::to_string(T->Tier[0]) + "/" + std::to_string(T->Tier[1]));
				const bool bMerged = MergedTowers::IsMerged(*T);
				if (!Game->IsEndless() && !bMerged && T->Tier[0] > 2 && T->Tier[1] > 2)
					Fail("both_paths_outside_endless", ToUtf8(*T->Info->Name.ToString()) + " tier=" + std::to_string(T->Tier[0]) + "/" + std::to_string(T->Tier[1]) + " outside endless");
				if (!std::isfinite(T->Health) || !std::isfinite(T->MaxHealth) || T->Health < -0.01f || T->Health > T->MaxHealth + 1.f)
					Fail("impossible_tower_health", ToUtf8(*T->Info->Name.ToString()) + " health=" + std::to_string(T->Health) + "/" + std::to_string(T->MaxHealth));
				if (!std::isfinite(T->Bar) || T->Bar < -0.01f || !std::isfinite(T->Earned) || T->Earned < -0.01f)
					Fail("impossible_tower_xp", ToUtf8(*T->Info->Name.ToString()) + " Bar=" + std::to_string(T->Bar) + " Earned=" + std::to_string(T->Earned));
				if (!Finite3(T->GetActorLocation()))
					Fail("tower_nan_pos", ToUtf8(*T->Info->Name.ToString()) + " has NaN location");
				if (!bMerged)
				{
					if (!SeenSites.insert(T->Site).second)
						Fail("duplicate_tower_site", "Two non-merged towers share site id " + std::to_string(T->Site->Id));
					if (T->Info->Name == "LifeguardPost") ++Lifeguards;
				}
				else
				{
					const FMergedAct* Act = static_cast<const FMergedAct*>(T->Character());
					ATowerActor* P0 = Act ? Act->Part(0) : nullptr;
					ATowerActor* P1 = Act ? Act->Part(1) : nullptr;
					if (!Act || !P0 || !P1 || P0 == P1 || !Game->Towers.Contains(P0) || !Game->Towers.Contains(P1))
						Fail("broken_merged_tower", "Merged tower " + ToUtf8(*T->Info->Name.ToString()) + " has missing/invalid halves");
				}
			}
			if (FBuildRules::Count(*Game) > FBuildRules::Most(*Game))
				Fail("tower_cap_exceeded", "Tower count " + std::to_string(FBuildRules::Count(*Game)) + " > Most " + std::to_string(FBuildRules::Most(*Game)));
			if (Lifeguards > EntranceCount(*Game))
				Fail("lifeguard_cap_exceeded", "Lifeguards=" + std::to_string(Lifeguards) + " > entrances=" + std::to_string(EntranceCount(*Game)));

			// 7. Loadout invariants
			if (Game->Weapons)
			{
				const FLoadout& L = Game->Weapons->Load;
				if (L.Weapons.Num() > 6 || L.Effects.Num() > 6)
					Fail("loadout_overflow", "Weapons=" + std::to_string(L.Weapons.Num()) + " Effects=" + std::to_string(L.Effects.Num()));
				std::set<std::string> WNames, ENames;
				for (const FCarried& C : L.Weapons)
				{
					const std::string N = ToUtf8(*C.Name.ToString());
					if (!WNames.insert(N).second) Fail("duplicate_loadout_entry", "Duplicate weapon " + N);
					const int32 MaxLv = FLoadout::MostWeaponLevel(C.Name);
					if (C.Level < 1 || (MaxLv > 0 && C.Level > MaxLv))
						Fail("impossible_loadout_level", "Weapon " + N + " level=" + std::to_string(C.Level) + " max=" + std::to_string(MaxLv));
				}
				for (const FCarried& C : L.Effects)
				{
					const std::string N = ToUtf8(*C.Name.ToString());
					if (!ENames.insert(N).second) Fail("duplicate_loadout_entry", "Duplicate effect " + N);
					if (C.Level < 1 || C.Level > 3)
						Fail("impossible_loadout_level", "Effect " + N + " level=" + std::to_string(C.Level));
				}
			}

			// 8. Surfer invariants
			if (Game->Surfers)
			{
				for (const FSurfer& S : Game->Surfers->Surfers)
				{
					if (S.bDead) continue;
					if (!S.Info) { Fail("surfer_null_info", "Alive surfer id " + std::to_string(S.Id) + " has null Info"); break; }
					if (!Finite3(S.Pos) || !Finite3(S.Vel) || !std::isfinite(S.Health) || !std::isfinite(S.MaxHealth))
					{
						Fail("surfer_nan", ToUtf8(*S.Info->Name.ToString()) + " id=" + std::to_string(S.Id) + " mood=" + MoodName(S.Mood) + " has NaN state");
						break;
					}
					if (S.Health <= 0.f || S.MaxHealth <= 0.f)
					{
						Fail("impossible_surfer_health", ToUtf8(*S.Info->Name.ToString()) + " alive with Health=" + std::to_string(S.Health) + "/" + std::to_string(S.MaxHealth));
						break;
					}
					if (!InBounds(S.Pos))
					{
						Fail("surfer_out_of_bounds", ToUtf8(*S.Info->Name.ToString()) + " id=" + std::to_string(S.Id) + " mood=" + MoodName(S.Mood)
							+ " pos=(" + std::to_string(int(S.Pos.X)) + "," + std::to_string(int(S.Pos.Y)) + "," + std::to_string(int(S.Pos.Z)) + ")");
						break;
					}
				}
			}

			// 9. XP drops & Items
			for (const FXpDrop& D : Game->Drops)
			{
				if (!Finite3(D.At) || !std::isfinite(D.Xp) || D.Xp < 0.f)
				{
					Fail("impossible_xp_drop", "Bad XP drop Xp=" + std::to_string(D.Xp));
					break;
				}
			}
			if (const AItemThrower* IT = Game->Items())
			{
				for (int32 s = 0; s < AItemThrower::Slots; ++s)
					if (IT->Left(s) < 0)
						Fail("negative_item_count", "Item slot " + std::to_string(s) + " count=" + std::to_string(IT->Left(s)));
			}

			// 10. Wave never ends / stall detection (only counts unpaused game time!)
			const double CurClock = Game->Surfers ? Game->Surfers->Clock() : 0.0;
			const double UnpausedDt = (!W->IsPaused() && CurClock > LastSurferClock) ? (CurClock - LastSurferClock) : 0.0;
			LastSurferClock = CurClock;

			if (Game->Wave() != LastWaveSeen)
			{
				LastWaveSeen = Game->Wave();
				WaveUnpausedSec = 0.0;
				WaveEmptyUnpausedSec = 0.0;
				WaveNoProgressSec = 0.0;
				ReadyUnpausedSec = 0.0;
			}
			MaxWaveReached = FMath::Max(MaxWaveReached, Game->Wave());

			if (Game->GetPhase() == ERoundPhase::Fighting && !W->IsPaused())
			{
				WaveUnpausedSec += UnpausedDt;
				MaxWaveSec = std::max(MaxWaveSec, WaveUnpausedSec);

				const double TotalDmg = double(Game->News.CarDamage) + double(Game->News.TowerDamage) + double(Game->News.ItemDamage);
				const bool bProgress = (Game->News.Kills != LastKills)
					|| (TotalDmg > LastTotalDamage + 0.1)
					|| (Game->News.TankLost > LastTankLost + 0.01)
					|| (Game->News.CarLost > LastCarLost + 0.01);
				LastKills = Game->News.Kills;
				LastTotalDamage = TotalDmg;
				LastTankLost = Game->News.TankLost;
				LastCarLost = Game->News.CarLost;

				const int32 Alive = Game->Surfers ? Game->Surfers->Alive() : 0;
				const int32 Queued = Game->QueueLeft();
				const bool bKeeps = Game->Surfers && Game->Surfers->Special.KeepsWave();

				if (Queued == 0 && Alive == 0)
				{
					WaveEmptyUnpausedSec += UnpausedDt;
					if (WaveEmptyUnpausedSec > 15.0)
						Fail("wave_stuck_empty", "Wave " + std::to_string(Game->Wave()) + " stayed Fighting for " + std::to_string(int(WaveEmptyUnpausedSec)) + "s with 0 alive and 0 queued (KeepsWave=" + std::to_string(bKeeps) + ")");
				}
				else WaveEmptyUnpausedSec = 0.0;

				if (Queued > 0 && Game->Queue.Num() > 0 && (Game->Queue[0].At - CurClock) > 600.0)
					Fail("queue_stuck", "Next queued spawn in wave " + std::to_string(Game->Wave()) + " is " + std::to_string(int(Game->Queue[0].At - CurClock)) + "s in the future");

				if (Queued == 0 && Alive > 0 && !bProgress)
				{
					WaveNoProgressSec += UnpausedDt;
					if (WaveNoProgressSec > 90.0)
					{
						std::string Sample;
						int32 Shown = 0;
						for (const FSurfer& S : Game->Surfers->Surfers)
						{
							if (S.bDead || S.bOurs) continue;
							if (Shown++ >= 4) break;
							Sample += (Shown > 1 ? "; " : "") + ToUtf8(*S.Info->Name.ToString())
								+ " mood=" + MoodName(S.Mood)
								+ " left=" + std::to_string(int(S.Left)) + "m"
								+ " hp=" + std::to_string(int(S.Health)) + "/" + std::to_string(int(S.MaxHealth))
								+ " under=" + std::to_string(S.bUnder)
								+ " pos=(" + std::to_string(int(S.Pos.X / 100)) + "," + std::to_string(int(S.Pos.Y / 100)) + "," + std::to_string(int(S.Pos.Z / 100)) + ")";
						}
						Fail("wave_stalled", "Wave " + std::to_string(Game->Wave()) + " had 0 kills/damage for " + std::to_string(int(WaveNoProgressSec)) + "s with " + std::to_string(Alive) + " alive: [" + Sample + "]");
					}
				}
				else WaveNoProgressSec = 0.0;

				if (WaveUnpausedSec > 900.0)
				{
					std::string Sample;
					int32 Shown = 0;
					for (const FSurfer& S : Game->Surfers->Surfers)
					{
						if (S.bDead || S.bOurs) continue;
						if (Shown++ >= 4) break;
						Sample += (Shown > 1 ? "; " : "") + ToUtf8(*S.Info->Name.ToString())
							+ " id=" + std::to_string(S.Id)
							+ " mood=" + MoodName(S.Mood)
							+ " left=" + std::to_string(int(S.Left)) + "m"
							+ " hp=" + std::to_string(int(S.Health)) + "/" + std::to_string(int(S.MaxHealth))
							+ " under=" + std::to_string(S.bUnder)
							+ " pos=(" + std::to_string(int(S.Pos.X / 100)) + "," + std::to_string(int(S.Pos.Y / 100)) + "," + std::to_string(int(S.Pos.Z / 100)) + ")";
					}
					Fail("wave_never_ended", "Wave " + std::to_string(Game->Wave()) + " ran >900s unpaused (alive=" + std::to_string(Alive) + " queued=" + std::to_string(Queued) + " keeps=" + std::to_string(bKeeps) + "): [" + Sample + "]");
				}
			}
			else if (Game->GetPhase() == ERoundPhase::Ready && !Game->IsOver() && !W->IsPaused() && FNonstop::Runs(*Game))
			{
				ReadyUnpausedSec += UnpausedDt;
				if (ReadyUnpausedSec > 90.0)
					Fail("stuck_between_waves", "Stuck in Ready phase for " + std::to_string(int(ReadyUnpausedSec)) + "s at wave " + std::to_string(Game->Wave()) + " with nonstop waves enabled");
			}
			else
			{
				ReadyUnpausedSec = 0.0;
			}
		}

		// Exercise profile garage points & purchases at the end of a round
		void SettleProfile()
		{
			if (bProfileSettled || !Profile || !Game) return;
			bProfileSettled = true;
			Emit(MakeOp(TEXT("profile_finish")));
			// Try a few random garage upgrades & car buys to verify money never goes negative
			const TArray<FName>& Parts = UProfile::Parts();
			for (int32 i = 0; i < 4; ++i)
			{
				TSharedRef<FJsonObject> B = MakeOp(TEXT("profile_buy"));
				B->SetStringField(TEXT("car"), CarName.ToString());
				B->SetStringField(TEXT("part"), Parts[RandInt(0, Parts.Num() - 1)].ToString());
				Emit(B);
			}
			for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows)
			{
				if (!R.Flag("Ready")) continue;
				if (Chance(0.25f))
				{
					TSharedRef<FJsonObject> B = MakeOp(TEXT("profile_buy_car"));
					B->SetStringField(TEXT("car"), R.Cells[0]);
					Emit(B);
				}
			}
		}

		int Play(const std::string& OutPath)
		{
			const double StartWall = RealClock();
			UWorld* W = FStage::World;
			if (!TraceFile.empty()) TraceOut.open(TraceFile, std::ios::out | std::ios::trunc);
			const bool bBegan = Begin();

			const float FrameDt = StepsPerFrame * 0.008333f;
			double TotalReal = 0.0;
			std::string StopReason = "finished";

			while (bBegan && !FStage::bQuit)
			{
				if (bReplay)
				{
					while (ReplayPos < ReplayActions.size() && int64(Num(ReplayActions[ReplayPos], TEXT("step"), 0)) <= StepNum)
						ExecuteAction(ReplayActions[ReplayPos++]);
				}
				else
				{
					DecideRandom(W->RealTimeSeconds);
				}

				W->Step(FrameDt);
				++StepNum;
				TotalReal += FrameDt;
				if (FStage::bQuit) { StopReason = "quit"; break; }

				CheckInvariants(W, FrameDt);
				if (bStopOnFirst && !Findings.empty()) { StopReason = "finding"; break; }

				if (Game->IsOver() && (Game->GetPhase() == ERoundPhase::Lost || bEnteredEndless || EndlessWavesLimit <= 0))
				{
					if (!bReplay) SettleProfile();
					CheckInvariants(W, FrameDt);
					StopReason = Game->GetPhase() == ERoundPhase::Won ? "won" : (Game->LostByCar() ? "lost_car" : "lost_tank");
					break;
				}
				if (Game->IsEndless() && Game->ExtraCleared() >= EndlessWavesLimit && Game->GetPhase() == ERoundPhase::Ready)
				{
					if (!bReplay) SettleProfile();
					CheckInvariants(W, FrameDt);
					StopReason = "endless_limit";
					break;
				}
				if (Game->News.RoundSeconds >= SimLimit)
				{
					if (!bReplay) SettleProfile();
					CheckInvariants(W, FrameDt);
					StopReason = "sim_limit";
					break;
				}
				if (bReplay && ReplayPos >= ReplayActions.size() && StepNum > int64(Num(Job, TEXT("replay_end_step"), double(StepNum))))
				{
					StopReason = "replay_done";
					break;
				}
				if (RealClock() - StartWall > RealLimit)
				{
					StopReason = "real_limit";
					break;
				}
			}

			if (TraceOut.is_open()) TraceOut.close();

			// Write result JSON
			const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
			Out->SetNumberField(TEXT("seed"), Seed);
			Out->SetStringField(TEXT("map"), MapName.ToString());
			Out->SetStringField(TEXT("difficulty"), Difficulty.ToString());
			Out->SetStringField(TEXT("mode"), Mode);
			Out->SetStringField(TEXT("car"), CarName.ToString());
			Out->SetStringField(TEXT("driver"), DriverName.ToString());
			Out->SetNumberField(TEXT("garage"), GarageStage);
			FList TowerList;
			for (const FName K : PickedTowers) TowerList.Add(MakeShared<FJsonValueString>(K.ToString()));
			Out->SetArrayField(TEXT("towers"), TowerList);
			if (StartXp >= 0) Out->SetNumberField(TEXT("start_xp"), StartXp);

			Out->SetStringField(TEXT("result"), Findings.empty() ? FString(StopReason.c_str()) : FString(TEXT("bug")));
			Out->SetStringField(TEXT("stop"), FString(StopReason.c_str()));
			Out->SetNumberField(TEXT("steps"), double(StepNum));
			Out->SetNumberField(TEXT("round_seconds"), R2(Game ? Game->News.RoundSeconds : 0.0));
			Out->SetNumberField(TEXT("real_seconds"), R2(TotalReal));
			Out->SetNumberField(TEXT("wall_seconds"), R2(RealClock() - StartWall));
			Out->SetNumberField(TEXT("wave"), Game ? Game->Wave() : 0);
			Out->SetNumberField(TEXT("max_wave"), MaxWaveReached);
			Out->SetNumberField(TEXT("max_wave_seconds"), R2(MaxWaveSec));
			Out->SetNumberField(TEXT("xp"), Game ? Game->Xp : 0);
			Out->SetNumberField(TEXT("points"), Profile ? Profile->Points() : 0);
			Out->SetNumberField(TEXT("kills"), Game ? Game->News.Kills : 0);
			Out->SetNumberField(TEXT("towers_end"), Game ? Game->Towers.Num() : 0);
			Out->SetNumberField(TEXT("chests_opened"), (Game && Game->Loot()) ? Game->Loot()->Opened : 0);

			const TSharedRef<FJsonObject> CntObj = MakeShared<FJsonObject>();
			for (const auto& KV : Counts) CntObj->SetNumberField(FString(KV.first.c_str()), KV.second);
			Out->SetObjectField(TEXT("counts"), CntObj);

			FList FListJson;
			for (const FFinding& F : Findings)
			{
				const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
				O->SetStringField(TEXT("kind"), FString(F.Kind.c_str()));
				O->SetStringField(TEXT("detail"), FString(F.Detail.c_str()));
				O->SetNumberField(TEXT("step"), double(F.Step));
				O->SetNumberField(TEXT("wave"), F.Wave);
				O->SetNumberField(TEXT("round_seconds"), R2(F.RoundSeconds));
				O->SetNumberField(TEXT("real_seconds"), R2(F.RealSeconds));
				FListJson.Add(MakeShared<FJsonValueObject>(O));
			}
			Out->SetArrayField(TEXT("findings"), FListJson);

			if (bRecord) Out->SetArrayField(TEXT("actions"), Recorded);

			return FFileHelper::SaveStringToFile(Written(Out), *FString(OutPath.c_str()), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? 0 : 1;
		}
	};
}

/** play random <repo> <maps folder> <job file> <out folder>: opens the map once, forks one child per seed. */
int PlayRandom(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out)
{
	std::string S;
	if (!FHarnessFiles::Read(JobFile, S)) { std::fprintf(stderr, "no such job: %s\n", JobFile.c_str()); return 2; }
	const FJson Job = Parsed(FString(FromUtf8(S.data(), S.size())));
	if (!Job) { std::fprintf(stderr, "the job isn't valid JSON\n"); return 2; }

	const std::string Work = Out + "/work-" + std::to_string(getpid()) + "/";
	FHarnessFiles::Saved = Work + "open/";
	std::filesystem::create_directories(FHarnessFiles::Saved);
	FStage::Wake(Repo);

	const FString Map = Text(Job, TEXT("map"));
	if (!FStage::LoadMap(Maps, Map))
	{
		std::fprintf(stderr, "the solid ground of %s isn't in %s\n", ToUtf8(*Map).c_str(), Maps.c_str());
		return 2;
	}

	const FString Switches = TEXT(" -RoundTest=idle -RoundTag=random ") + Text(Job, TEXT("switches"));
	FStage::Open(Switches, 1);
	std::fflush(stdout);
	std::fflush(stderr);

	std::vector<int32> Seeds;
	for (const auto& X : Parts(Job, TEXT("seeds"))) Seeds.push_back(int32(X->AsNumber()));
	const size_t Many = std::max(1, int32(Num(Job, TEXT("workers"), 1)));
	const bool bRecord = Yes(Job, TEXT("record"));

	std::map<pid_t, int32> Runs;
	size_t Next = 0;
	int Bad = 0;

	while (Next < Seeds.size() || !Runs.empty())
	{
		while (Next < Seeds.size() && Runs.size() < Many)
		{
			const int32 Seed = Seeds[Next++];
			const pid_t P = fork();
			if (P < 0) { std::perror("fork"); return 3; }
			if (!P)
			{
				FHarnessFiles::Saved = Work + std::to_string(Seed) + "/";
				std::filesystem::create_directories(FHarnessFiles::Saved);
				FRandomSession Session;
				Session.Job = Job;
				Session.Seed = Seed;
				if (bRecord) Session.TraceFile = Out + "/trace-" + std::to_string(Seed) + ".jsonl";
				const int Code = Session.Play(Out + "/" + std::to_string(Seed) + ".json");
				std::fflush(stdout);
				std::fflush(stderr);
				_exit(Code);
			}
			Runs[P] = Seed;
		}
		int Status = 0;
		const pid_t P = wait(&Status);
		if (P <= 0) break;
		const int32 Seed = Runs[P];
		Runs.erase(P);
		std::error_code E;
		std::filesystem::remove_all(Work + std::to_string(Seed), E);
		const bool bFine = WIFEXITED(Status) && WEXITSTATUS(Status) == 0;
		Bad += !bFine;
		if (!bFine)
		{
			const int Sig = WIFSIGNALED(Status) ? WTERMSIG(Status) : 0;
			const int Code = WIFEXITED(Status) ? WEXITSTATUS(Status) : -1;
			std::ofstream F(Out + "/" + std::to_string(Seed) + ".json");
			F << "{\"seed\":" << Seed
			  << ",\"map\":\"" << ToUtf8(*Map) << "\""
			  << ",\"difficulty\":\"" << ToUtf8(*Text(Job, TEXT("difficulty"))) << "\""
			  << ",\"mode\":\"" << ToUtf8(*Text(Job, TEXT("mode"))) << "\""
			  << ",\"result\":\"crashed\""
			  << ",\"signal\":" << Sig
			  << ",\"exit_code\":" << Code
			  << ",\"findings\":[{\"kind\":\"crash\",\"detail\":\"terminated by "
			  << (Sig ? ("signal " + std::to_string(Sig)) : ("exit code " + std::to_string(Code)))
			  << "\",\"step\":-1,\"wave\":-1,\"round_seconds\":0,\"real_seconds\":0}]}";
		}
		std::printf("%d %s\n", Seed, bFine ? "ok" : "crashed");
		std::fflush(stdout);
	}

	std::error_code E;
	std::filesystem::remove_all(Work, E);
	return Bad ? 1 : 0;
}
