// Seeded impatient/chaotic player for fuzzing the real game C++ in the harness.
// Covers all 8 defense maps, all 14 race tracks (normal + long), all 16 cars (including ShoppingCart),
// all 15 drivers, all 15 towers, Easy/Medium/Hard, normal/own_waves/endless, and multi-map/race sessions.
// Actions: wild driving, turning round, jumping, multi-minute stillness, build open/close at any moment,
// buy/upgrade/repair/sell-in-build/sell/move/merge/goal/FBuildUndo, chest cards (any or none), pause during
// everything, save/quit/continue, car/driver/tower/map/race switches, leaving races mid-race, resets,
// every car trick and throwable, live settings & F1 values.
// Invariants checked every step: no crash, no endless loop, no NaN/Inf/runaway, XP & points never negative
// or from nowhere, no surfer/tower/chest/car/racer in an impossible place, round/race always progresses or ends,
// saves always readable, nothing keeps growing unboundedly over hours.
// Every action is recorded and deterministically replayable for ddmin shrinking.
// Compiled with -fno-access-control so it can observe internal state without modifying Game/.
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "BuildUndo.h"
#include "ClamAct.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DrainFlood.h"
#include "DriveGameMode.h"
#include "Endless.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "FxField.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Items.h"
#include "Loadout.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Misc/FileHelper.h"
#include "Nonstop.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Profile.h"
#include "PuffField.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceGameMode.h"
#include "RaceRival.h"
#include "RaceTrack.h"
#include "RoundClock.h"
#include "SafeFile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundTest.h"
#include "Sea.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Surprises.h"
#include "TowerActor.h"
#include "TowerSale.h"
#include "TunePanel.h"
#include "WeaponAlienAbduction.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponStormGrid.h"
#include "WhistlerAct.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <map>
#include <memory>
#include <random>
#include <set>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>
#if !defined(__APPLE__)
#include <malloc.h>
#endif

void AllGameClasses();

typedef TSharedPtr<FJsonObject> FJson;
typedef TArray<TSharedPtr<FJsonValue>> FList;

namespace
{
	// Crash/hang signal context for child workers (async-signal-safe flush/exit)
	volatile sig_atomic_t GLastStep = 0;
	volatile sig_atomic_t GInStep = 0;

	void OnCrashSignal(int Sig)
	{
		// Re-raise with default handler so parent sees exact signal via WTERMSIG
		signal(Sig, SIG_DFL);
		raise(Sig);
	}

	void InstallWatchdogSignals()
	{
		for (int S : { SIGSEGV, SIGABRT, SIGFPE, SIGBUS, SIGILL, SIGALRM })
			signal(S, OnCrashSignal);
	}

	double Num(const FJson& O, const TCHAR* Field, double Without) { double V = Without; if (O) O->TryGetNumberField(Field, V); return V; }
	FString Text(const FJson& O, const TCHAR* Field) { FString V; if (O) O->TryGetStringField(Field, V); return V; }
	bool Yes(const FJson& O, const TCHAR* Field) { bool V = false; return O && O->TryGetBoolField(Field, V) && V; }
	FList Parts(const FJson& O, const TCHAR* Field) { const FList* V = nullptr; return O && O->TryGetArrayField(Field, V) && V ? *V : FList(); }
	double R2(double V) { return std::round(V * 100.0) / 100.0; }
	FString Written(const TSharedRef<FJsonObject>& O) { FString S; FJsonSerializer::Serialize(O, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S)); return S; }
	FJson Parsed(const FString& S) { FJson O; return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), O) ? O : nullptr; }
	double RealClock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

	bool Finite3(const FVector& V) { return std::isfinite(V.X) && std::isfinite(V.Y) && std::isfinite(V.Z); }
	bool SaneVel(const FVector& V) { return Finite3(V) && V.SizeSquared() < 1e12; } // < 10,000 m/s
	bool InBounds(const FVector& V) { return Finite3(V) && std::abs(V.X) < 500000.0 && std::abs(V.Y) < 500000.0 && V.Z > -50000.0 && V.Z < 200000.0; }

	bool InMapBounds(const FVector& V, const ADriveMap* Map, double MarginXY = 25000.0, double MarginLowZ = 6000.0, double MarginHighZ = 35000.0)
	{
		if (!InBounds(V)) return false;
		if (!Map) return true;
		return V.X >= Map->PlayMin.X - MarginXY && V.X <= Map->PlayMax.X + MarginXY
			&& V.Y >= Map->PlayMin.Y - MarginXY && V.Y <= Map->PlayMax.Y + MarginXY
			&& V.Z >= Map->PlayMin.Z - MarginLowZ && V.Z <= Map->PlayMax.Z + MarginHighZ;
	}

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

	const char* RacePhaseName(ERacePhase P)
	{
		switch (P)
		{
		case ERacePhase::Count: return "Count";
		case ERacePhase::Race: return "Race";
		case ERacePhase::Done: return "Done";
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

	/** All 16 ready cars: 15 from car_extras.csv + ShoppingCart from secret_cars.csv. */
	TArray<FName> AllReadyCars()
	{
		const FGameData& D = FGameData::Get();
		TArray<FName> Cars;
		for (const FDataRow& R : D.Table("car_extras").Rows)
			if (R.Flag("Ready")) Cars.AddUnique(FName(*R.Cells[0]));
		for (const FDataRow& R : D.Table("secret_cars").Rows)
			if (R.Flag("Ready")) Cars.AddUnique(FName(*R.Cells[0]));
		if (Cars.IsEmpty()) Cars.Add("Buggy");
		return Cars;
	}

	TArray<FName> AllDrivers()
	{
		const FGameData& D = FGameData::Get();
		TArray<FName> Drivers;
		for (const FDataRow& R : D.Table("drivers").Rows)
			Drivers.AddUnique(FName(*R.Cells[0]));
		if (Drivers.IsEmpty()) Drivers.Add("NanaNitro");
		return Drivers;
	}

	TArray<FName> AllReadyTowers()
	{
		const FGameData& D = FGameData::Get();
		TArray<FName> Ready;
		for (const FName K : D.TowerOrder)
			if (const FTowerInfo* I = D.Tower(K); I && I->bReady) Ready.Add(K);
		return Ready;
	}

	/** Safe gameplay/comfort/driving/sound settings keys to flip live without requiring a GPU window. */
	bool IsSafeLiveSetting(const FSettingRow& Row)
	{
		const FName K = Row.Key;
		// Skip OS window/resolution/fullscreen/vsync/fps settings in headless harness
		return K != "mode" && K != "res" && K != "sync" && K != "fps" && K != "rend";
	}

	/** Verify a JSON file on disk exists, is non-empty, and parses cleanly. */
	bool CheckJsonFileReadable(const std::string& Path, std::string& OutErr)
	{
		std::string Bytes;
		if (!FHarnessFiles::Read(Path, Bytes))
		{
			OutErr = "missing or unreadable file: " + Path;
			return false;
		}
		if (Bytes.empty())
		{
			OutErr = "empty file: " + Path;
			return false;
		}
		const FJson Obj = Parsed(FString(FromUtf8(Bytes.data(), Bytes.size())));
		if (!Obj)
		{
			OutErr = "invalid JSON in file: " + Path + " (len=" + std::to_string(Bytes.size()) + ")";
			return false;
		}
		return true;
	}

	/** Safely change one live F1 line in UTunePanel (no careful/destructive/quit/action lines). */
	bool TryMutateF1(UWorld* W, std::mt19937_64& Rng, FString& OutPage, FString& OutKey, int32& OutWay, bool bReset)
	{
		UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
		UTunePanel* Panel = GI ? GI->GetSubsystem<UTunePanel>() : nullptr;
		if (!Panel) return false;
		const TArray<int32> ShownP = Panel->ShownPages();
		if (ShownP.IsEmpty()) return false;

		struct FCand { int32 P; int32 L; };
		TArray<FCand> Cands;
		for (int32 P : ShownP)
		{
			if (!Panel->Pages.IsValidIndex(P)) continue;
			const FTunePage& Page = Panel->Pages[P];
			// Skip pages meant to launch tests, mess with save/profile, or disable game ticks for profiling
			if (Page.Name.Contains(TEXT("Test")) || Page.Name.Contains(TEXT("Save")) || Page.Name.Contains(TEXT("Profile"))
				|| Page.Name.Contains(TEXT("What costs speed")) || Page.Name.Contains(TEXT("Speed"))) continue;
			const TArray<int32> ShownL = Panel->ShownLines(P);
			for (int32 L : ShownL)
			{
				if (!Page.Lines.IsValidIndex(L)) continue;
				const FTuneLine& Line = Page.Lines[L];
				if (Line.bCareful || Line.bKeep || !Line.Change || Line.Press) continue;
				if (Line.Key == "TimeScale") continue; // don't stall time to 0
				if (Line.Name.Contains(TEXT("Endless health")) || Line.Name.Contains(TEXT("God"))) continue;
				Cands.Add({ P, L });
			}
		}
		if (Cands.IsEmpty()) return false;
		std::uniform_int_distribution<int32> PickD(0, Cands.Num() - 1);
		const FCand C = Cands[PickD(Rng)];
		Panel->Page = C.P;
		const FTuneLine& Line = Panel->Pages[C.P].Lines[C.L];
		OutPage = Panel->Pages[C.P].Name;
		OutKey = Line.Key.IsNone() ? Line.Name : Line.Key.ToString();
		if (bReset)
		{
			OutWay = 0;
			Panel->ResetLine(C.L);
		}
		else
		{
			OutWay = (Rng() & 1) ? 1 : -1;
			Panel->ChangeLine(C.L, OutWay);
		}
		return true;
	}

	void ApplyF1ByKey(UWorld* W, const FString& PageName, const FString& KeyOrName, int32 Way)
	{
		UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
		UTunePanel* Panel = GI ? GI->GetSubsystem<UTunePanel>() : nullptr;
		if (!Panel) return;
		for (int32 P = 0; P < Panel->Pages.Num(); ++P)
		{
			if (Panel->Pages[P].Name != PageName) continue;
			for (int32 L = 0; L < Panel->Pages[P].Lines.Num(); ++L)
			{
				const FTuneLine& Line = Panel->Pages[P].Lines[L];
				const FString K = Line.Key.IsNone() ? Line.Name : Line.Key.ToString();
				if (K != KeyOrName) continue;
				Panel->Page = P;
				if (Way == 0) Panel->ResetLine(L);
				else Panel->ChangeLine(L, Way);
				return;
			}
		}
	}

	struct FFinding
	{
		std::string Kind;
		std::string Detail;
		int64 Step = 0;
		int32 Wave = 0;
		double RoundSeconds = 0;
		double RealSeconds = 0;
		bool bAfterF1 = false;
	};

	struct FMemStats
	{
		int64 RssKb = 0;
		int64 HeapKb = 0;
	};

	FMemStats ReadMem()
	{
		FMemStats M;
		if (std::ifstream F("/proc/self/status"); F)
		{
			std::string Line;
			while (std::getline(F, Line))
			{
				if (Line.rfind("VmRSS:", 0) == 0)
				{
					M.RssKb = std::strtoll(Line.c_str() + 6, nullptr, 10);
					break;
				}
			}
		}
#if !defined(__APPLE__)
		const struct mallinfo2 MI = mallinfo2();
		M.HeapKb = int64(MI.uordblks / 1024);
#endif
		return M;
	}

	struct FGlobalCounts
	{
		size_t UObjects = 0;
		size_t CoreTickers = 0;
		size_t PreLoad = 0, PostLoad = 0, WorldCleanup = 0, WorldTickStart = 0, WorldInitActors = 0, PreGC = 0, PostGC = 0, BeginFrame = 0;
		int32 Stripped = 0, PluggedExits = 0, PluggedSent = 0, DrainCurrents = 0, DrainToys = 0, SoundStep = 0;
	};

	FGlobalCounts ReadGlobals()
	{
		FGlobalCounts G;
		G.UObjects = GAllObjects_.size();
		G.CoreTickers = FTSTicker::GetCoreTicker().L.size();
		G.PreLoad = FCoreUObjectDelegates::PreLoadMap.L.size();
		G.PostLoad = FCoreUObjectDelegates::PostLoadMapWithWorld.L.size();
		G.WorldCleanup = FWorldDelegates::OnWorldCleanup.L.size();
		G.WorldTickStart = FWorldDelegates::OnWorldTickStart.L.size();
		G.WorldInitActors = FWorldDelegates::OnWorldInitializedActors.L.size();
		G.PreGC = FCoreUObjectDelegates::GetPreGarbageCollectDelegate().L.size();
		G.PostGC = FCoreUObjectDelegates::GetPostGarbageCollect().L.size();
		G.BeginFrame = FCoreDelegates::OnBeginFrame.L.size();
		G.Stripped = FStripped::Until.Num();
		G.PluggedExits = FPluggedIn::Exits.Num();
		G.PluggedSent = FPluggedIn::Sent.Num();
		G.DrainCurrents = FDrainFlood::Currents.Num();
		G.DrainToys = FDrainFlood::Toys.Num();
		G.SoundStep = FSoundStep::Now.Num();
		return G;
	}

	// ---- Multi-map cache & world transition helpers (matching Stage.cpp, including MakeLonger + bOneSide)
	struct FCachedMap
	{
		FString Name;
		FGround Ground;
		TSharedPtr<FJsonObject> Info;
		std::vector<FBox> PieceBox;
		std::vector<UStaticMesh*> PieceMeshes;
		UStaticMesh* SpanMesh = nullptr;
		bool bRace = false;
	};

	std::map<std::string, std::unique_ptr<FCachedMap>> GMapCache;

	FVector MapCm(const TArray<TSharedPtr<FJsonValue>>& V) { return FVector(V[0]->AsNumber() * 100, -V[1]->AsNumber() * 100, V[2]->AsNumber() * 100); }

	FTransform MapHeading(const FJsonObject& M)
	{
		const auto& R = M.GetArrayField(TEXT("matrix"));
		const auto At = [&R](int32 r, int32 c) { return R[r]->AsArray()[c]->AsNumber(); };
		return FTransform(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(-At(1, 1), At(0, 1))), 0), FVector(At(0, 3) * 100, -At(1, 3) * 100, At(2, 3) * 100));
	}

	template <class T> T* PlaceActor(UWorld* W, const FTransform& At, TFunction<void(T&)> Fill)
	{
		T* A = W->SpawnActorDeferred<T>(T::StaticClass(), At);
		Fill(*A);
		A->FinishSpawning(At);
		return A;
	}

	FCachedMap* LoadCachedMap(const std::string& Folder, const std::string& Map)
	{
		auto It = GMapCache.find(Map);
		if (It != GMapCache.end()) return It->second.get();

		auto CM = std::make_unique<FCachedMap>();
		CM->Name = FString(Map.c_str());
		const std::string Base = Folder + "/" + Map;
		std::string Text;
		if (!FHarnessFiles::Read(Base + ".json", Text)) return nullptr;
		const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(FString(Text.c_str()));
		if (!FJsonSerializer::Deserialize(R, CM->Info)) return nullptr;

		std::ifstream F(Base + ".bin", std::ios::binary);
		int32 N = 0;
		if (!F.read(reinterpret_cast<char*>(&N), 4)) return nullptr;
		FTriMesh& M = CM->Ground.Mesh;
		M.Tris.resize(N);
		M.Piece.resize(N);
		std::vector<int32> S(N);
		F.read(reinterpret_cast<char*>(M.Tris.data()), int64(N) * 36);
		F.read(reinterpret_cast<char*>(M.Piece.data()), int64(N) * 4);
		F.read(reinterpret_cast<char*>(S.data()), int64(N) * 4);
		M.Surface.assign(S.begin(), S.end());

		const auto& Pieces = CM->Info->GetArrayField(TEXT("pieces"));
		CM->PieceBox.assign(Pieces.Num(), FBox(ForceInit));
		for (int32 i = 0; i < N; ++i)
		{
			FTri& T = M.Tris[i];
			for (FVector3f* V : { &T.A, &T.B, &T.C })
			{
				V->X *= 100; V->Y *= -100; V->Z *= 100;
				CM->PieceBox[M.Piece[i]] += FVector(*V);
			}
			std::swap(T.B, T.C);
		}
		M.bOneSide = true;
		M.BothSides.assign(Pieces.Num(), 0);
		for (int32 i = 0; i < Pieces.Num(); ++i)
			M.BothSides[i] = Pieces[i]->AsObject()->GetStringField(TEXT("role")) == TEXT("trunk");
		M.Build();

		CM->PieceMeshes.resize(Pieces.Num(), nullptr);
		for (int32 i = 0; i < Pieces.Num(); ++i)
		{
			const FJsonObject& P = *Pieces[i]->AsObject();
			const FString Name = P.GetStringField(TEXT("name"));
			const FVector At = MapCm(P.GetArrayField(TEXT("at")));
			UStaticMesh* Mesh = NewObject<UStaticMesh>(nullptr, FName(*Name));
			Mesh->Box_ = CM->PieceBox[i].IsValid ? CM->PieceBox[i].ShiftBy(-At) : FBox(FVector(), FVector());
			CM->PieceMeshes[i] = Mesh;
		}
		CM->bRace = CM->Info->GetBoolField(TEXT("race"));
		if (CM->bRace)
		{
			CM->SpanMesh = NewObject<UStaticMesh>(nullptr, TEXT("Breakaway_cargo_span"));
			CM->SpanMesh->Box_ = FBox(FVector(-724, -270, 0), FVector(724, 270, 240));
		}

		FCachedMap* Ptr = CM.get();
		GMapCache.emplace(Map, std::move(CM));
		return Ptr;
	}

	bool OwnedByWorld(const UObject* O, const UWorld* W)
	{
		for (const UObject* Cur = O; Cur; Cur = Cur->Outer_)
			if (Cur == W) return true;
		return false;
	}

	void TearDownWorld(UGameInstance* Game, UWorld* OldW, const FString& NextMap)
	{
		if (!OldW) return;
		FCoreUObjectDelegates::PreLoadMap.Broadcast(NextMap);
		OldW->bIsTearingDown = true;
		FWorldDelegates::OnWorldBeginTearDown.Broadcast(OldW);

		const std::vector<AActor*> ActorsCopy = OldW->Actors_;
		for (AActor* A : ActorsCopy)
		{
			if (!A || A->bGoing_) continue;
			A->bGoing_ = true;
			if (A->bBegun_) A->EndPlay(EEndPlayReason::LevelTransition);
			const TArray<UActorComponent*> Comps = A->Comps_.Array();
			for (UActorComponent* C : Comps)
			{
				if (!C || C->bGarbage_) continue;
				if (C->bBegun_) C->EndPlay(EEndPlayReason::LevelTransition);
				C->UnregisterComponent();
				if (UPuffField* PF = Cast<UPuffField>(C)) { PF->Puffs.Empty(); PF->Where.Empty(); PF->Looks.Empty(); }
				C->bGarbage_ = true;
			}
			if (ACrowd* Cr = Cast<ACrowd>(A)) { Cr->Grid = FWalkGrid(); Cr->Surfers.Empty(); }
			else if (ASea* Sea = Cast<ASea>(A)) { Sea->FloorMap = nullptr; Sea->RippleMap = nullptr; }
			else if (ARoundGame* RG = Cast<ARoundGame>(A)) { RG->Waves.Empty(); RG->Queue.Empty(); RG->Drops.Empty(); RG->MainRoads.Empty(); }
			else if (AFxField* Fx = Cast<AFxField>(A)) { Fx->Shots.Empty(); Fx->Rings.Empty(); }
			else if (ARoundTest* RT = Cast<ARoundTest>(A)) { RT->WaveRows.Empty(); RT->Frames.Empty(); RT->Report.Empty(); RT->TankTrail.Empty(); }
			A->bGarbage_ = true;
		}
		OldW->Timers_.L.clear();
		OldW->Ticks_.clear();
		OldW->Actors_.clear();
		OldW->ByClass_.clear();
		OldW->Solids_.clear();
		OldW->GroundParts_.clear();

		for (UWorldSubsystem* S : OldW->Subs_)
		{
			if (S && !S->bGarbage_)
			{
				S->Deinitialize();
				S->bGarbage_ = true;
			}
		}
		OldW->Subs_.clear();

		FWorldDelegates::OnWorldCleanup.Broadcast(OldW, true, true);

		FCoreUObjectDelegates::GetPreGarbageCollectDelegate().Broadcast();
		for (UObject* O : GAllObjects_)
			if (O && !O->bGarbage_ && OwnedByWorld(O, OldW)) O->bGarbage_ = true;
		OldW->bGarbage_ = true;
		std::erase_if(GAllObjects_, [](UObject* O) { return !O || O->bGarbage_; });
		FCoreUObjectDelegates::GetPostGarbageCollect().Broadcast();

		if (Game && Game->World_ == OldW) Game->World_ = nullptr;
		if (FStage::World == OldW) FStage::World = nullptr;
	}

	UWorld* OpenMapInGameInstance(UGameInstance* Game, const std::string& RepoDir, FCachedMap& CM, const FString& Switches, uint64 Seed)
	{
		SeedRandom(Seed);
		FStage::bQuit = false;
		FStage::QuitCode = 0;
		FCommandLine::Set(Switches + FString::Printf(TEXT(" -DataDir=%s/data"), *FString(RepoDir.c_str())));

		UWorld* W = FStage::World = NewObject<UWorld>(Game, FName(*CM.Name));
		Game->World_ = W;
		W->Game_ = Game;
		W->Map_ = CM.Name;
		W->PersistentLevel = NewObject<ULevel>(W);
		GEngine->GameUserSettings = UGameUserSettings::GetGameUserSettings();
		ULocalPlayer* Player = Game->Player_;
		W->Settings_ = W->SpawnActor<AWorldSettings>();

		FWorldDelegates::OnPostWorldCreation.Broadcast(W);

		for (UClass* C : AllClasses_())
			if (C->Make && C->CppName != "UWorldSubsystem" && C->IsChildOf(UWorldSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(W))
			{
				auto* S = static_cast<UWorldSubsystem*>(NewObject_(C, W, NAME_None, RF_NoFlags));
				W->Subs_.push_back(S);
				FSubsystemCollectionBase B;
				S->Initialize(B);
				S->PostInitialize();
			}

		const auto& Pieces = CM.Info->GetArrayField(TEXT("pieces"));
		W->Ground_ = &CM.Ground;
		W->GroundLoose_.assign(Pieces.Num(), 0);
		FBox Floor(ForceInit);
		for (int32 i = 0; i < Pieces.Num(); ++i)
		{
			const FJsonObject& P = *Pieces[i]->AsObject();
			const FString Role = P.GetStringField(TEXT("role"));
			const FVector At = MapCm(P.GetArrayField(TEXT("at")));
			if (Role == TEXT("ground")) Floor += CM.PieceBox[i];
			UStaticMesh* Mesh = CM.PieceMeshes[i];
			FGround* GroundPtr = &CM.Ground;
			PlaceActor<AStaticMeshActor>(W, FTransform(At), [&](AStaticMeshActor& A)
			{
				UStaticMeshComponent* C = A.GetStaticMeshComponent();
				C->SetStaticMesh(Mesh);
				C->SetMobility(Role == TEXT("gate") ? EComponentMobility::Movable : EComponentMobility::Static);
				C->Ground_ = i;
				C->GroundShape_ = [GroundPtr, i, At]
				{
					auto S = std::make_shared<FSolid>();
					S->Mesh = std::make_shared<FTriMesh>();
					const FTriMesh& G = GroundPtr->Mesh;
					S->Mesh->bOneSide = G.OneSide(i);
					for (size_t k = 0; k < G.Tris.size(); ++k)
						if (G.Piece[k] == i)
						{
							FTri T = G.Tris[k];
							for (FVector3f* V : { &T.A, &T.B, &T.C }) *V = FVector3f(FVector(*V) - At);
							S->Mesh->Tris.push_back(T);
							S->Mesh->Surface.push_back(G.Surface[k]);
						}
					return S;
				};
				if (Role == TEXT("trunk"))
				{
					C->SetCollisionObjectType(ECC_WorldDynamic);
					C->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
					C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
				}
				W->GroundParts_.push_back(C);
			});
		}

		const FJsonObject& Marks = *CM.Info->GetObjectField(TEXT("markers"));
		const double Water = CM.Info->GetNumberField(TEXT("water")) * 100;
		const bool bRace = CM.bRace;
		PlaceActor<ADriveMap>(W, FTransform(), [&](ADriveMap& D)
		{
			D.MapName = FName(*CM.Name);
			D.bDesert = CM.Info->GetBoolField(TEXT("desert")) || CM.Name == TEXT("Redwater");
			const FVector A = MapCm(CM.Info->GetArrayField(TEXT("low"))), B = MapCm(CM.Info->GetArrayField(TEXT("high")));
			D.PlayMin = FVector(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y), A.Z);
			D.PlayMax = FVector(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y), B.Z);
			D.WaterLevel = float(Water);
			if (const TSharedPtr<FJsonObject>* S; Marks.TryGetObjectField(bRace ? TEXT("Grid 08") : TEXT("PlayerStart"), S)) D.Start = MapHeading(**S);
			TArray<FString> Names;
			for (const auto& M : Marks.Values) if (const FString K(M.Key); K.StartsWith(bRace ? TEXT("Reset") : TEXT("Recovery"))) Names.Add(K);
			Names.Sort();
			for (const FString& N : Names) D.Recovery.Add(MapHeading(*Marks.GetObjectField(N)));
		});

		if (bRace)
		{
			const FJsonObject& R = *CM.Info->GetObjectField(TEXT("route"));
			const auto Spots = [](const FJsonObject& O) { TArray<FVector> V; for (const auto& P : O.GetArrayField(TEXT("points"))) V.Add(MapCm(P->AsArray())); return V; };
			const auto Row = [](const FJsonObject& O, const TCHAR* Field) { TArray<float> V; for (const auto& X : O.GetArrayField(Field)) V.Add(float(X->AsNumber())); return V; };
			PlaceActor<ARaceTrack>(W, FTransform(), [&](ARaceTrack& T)
			{
				T.TrackName = FName(*CM.Name); T.Step = float(R.GetNumberField(TEXT("step"))); T.First = float(R.GetNumberField(TEXT("first"))); T.Length = float(R.GetNumberField(TEXT("length")));
				double Lap = 0., LapFrom = 0.;
				if (R.TryGetNumberField(TEXT("lap"), Lap)) T.Lap = float(Lap);
				if (R.TryGetNumberField(TEXT("lap_from"), LapFrom)) T.LapFrom = float(LapFrom);
				T.Points = Spots(R); T.Half = Row(R, TEXT("half")); T.Bank = Row(R, TEXT("bank")); T.Shoulder = Row(R, TEXT("shoulder")); T.Bridges = Row(R, TEXT("bridges"));
				for (const auto& X : R.GetArrayField(TEXT("cuts"))) { const FJsonObject& O = *X->AsObject(); FRaceCut C; C.Start = float(O.GetNumberField(TEXT("start"))); C.End = float(O.GetNumberField(TEXT("end"))); C.Length = float(O.GetNumberField(TEXT("length"))); C.Points = Spots(O); C.Half = Row(O, TEXT("half")); T.Cuts.Add(C); }
				for (const auto& X : R.GetArrayField(TEXT("jumps"))) { T.Lips.Add(float(X->AsObject()->GetNumberField(TEXT("lip")))); T.Gaps.Add(float(X->AsObject()->GetNumberField(TEXT("gap")))); }
				for (int32 i = 0; i < T.Bridges.Num(); ++i) T.Spans.Add(PlaceActor<AStaticMeshActor>(W, MapHeading(*Marks.GetObjectField(FString::Printf(TEXT("Pivot %d"), i + 1))), [&](AStaticMeshActor& A) { A.GetStaticMeshComponent()->SetStaticMesh(CM.SpanMesh); A.GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); A.GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); }));
				if (const TSharedPtr<FJsonObject>* Plane; Marks.TryGetObjectField(TEXT("Plane \u2022 parked"), Plane)) T.Spans.Add(PlaceActor<AStaticMeshActor>(W, MapHeading(**Plane), [](AStaticMeshActor& A) { A.GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); A.GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); }));
				TArray<FString> Names; for (const auto& M : Marks.Values) Names.Add(FString(M.Key)); Names.Sort();
				for (const FString& N : Names) { const FJsonObject& M = *Marks.GetObjectField(N); if (N.StartsWith(TEXT("Grid"))) T.Grid.Add(MapHeading(M)); if (N.StartsWith(TEXT("Item"))) T.Boxes.Add(MapHeading(M).GetLocation()); }
				// Handle stretched ("Long") race tracks identically to Stage.cpp
				FRaceFeel::LongerNow = 1.f;
				FRaceFeel::Road = &T;
				if (const TSharedPtr<FJsonObject>* Longer = nullptr; R.TryGetObjectField(TEXT("longer"), Longer))
				{
					const FJsonObject& O = **Longer;
					T.BuiltLength = float(O.GetNumberField(TEXT("length")));
					for (const auto& X : O.GetArrayField(TEXT("stations"))) T.BuiltStations.Add(float(X->AsNumber()));
					for (const auto& X : O.GetArrayField(TEXT("points"))) T.BuiltPoints.Add(MapCm(X->AsArray()));
					for (const auto& M2 : O.GetObjectField(TEXT("moved"))->Values) T.Moved.Add(FName(*FString(M2.Key)), MapCm(M2.Value->AsArray()));
					FRaceFeel::LongerNow = T.Length / T.BuiltLength;
				}
			});
		}
		else
		{
			for (const auto& M : Marks.Values)
				if (const FString K(M.Key); const FJsonObject* O = M.Value ? M.Value->AsObject().Get() : nullptr)
					if (!O->HasField(TEXT("points")) && !K.StartsWith(TEXT("Recovery")))
						PlaceActor<ATargetPoint>(W, MapHeading(*O), [&](ATargetPoint& T) { FString Kind; if (!K.Split(TEXT("_"), &Kind, nullptr)) Kind = K; T.Tags = { FName(*Kind), FName(*K) }; });
		}

		for (const auto& G : CM.Info->GetArrayField(TEXT("geysers")))
		{
			const FJsonObject& O = *G->AsObject();
			const FVector At = MapCm(O.GetArrayField(TEXT("at")));
			PlaceActor<AGeyser>(W, FTransform(At), [&](AGeyser& Y)
			{
				Y.Launch = MapCm(CM.Info->GetArrayField(TEXT("launch")));
				Y.Radius = float(O.GetNumberField(TEXT("radius")) * 100);
				if (const TSharedPtr<FJsonObject>* Gun; CM.Info->TryGetObjectField(TEXT("cannon"), Gun))
				{
					Y.Target = MapCm((*Gun)->GetArrayField(TEXT("target")));
					Y.Seconds = float((*Gun)->GetNumberField(TEXT("seconds")));
					Y.Muzzle = At - FVector(0, 0, 130) + MapCm((*Gun)->GetArrayField(TEXT("muzzle")));
				}
			});
		}

		PlaceActor<ASea>(W, FTransform(FVector(0, 0, Water)), [&](ASea& S)
		{
			S.AreaMin = Floor.Min - FVector(9000, 9000, 0);
			S.AreaMax = Floor.Max + FVector(9000, 9000, 0);
		});

		ADriveGameMode* Mode = bRace ? W->SpawnActorDeferred<ARaceGameMode>(ARaceGameMode::StaticClass(), FTransform()) : W->SpawnActorDeferred<ADriveGameMode>(ADriveGameMode::StaticClass(), FTransform());
		W->Mode_ = Mode;
		FString Error;
		Mode->InitGame(CM.Name, FString(), Error);
		Mode->FinishSpawning(FTransform());
		APlayerController* C = W->SpawnActorDeferred<APlayerController>(Mode->PlayerControllerClass ? Mode->PlayerControllerClass.Get() : APlayerController::StaticClass(), FTransform());
		W->Player_ = C;
		C->Player_ = Player;
		Player->PlayerController = C;
		C->PlayerInput = NewObject<UPlayerInput>(C);
		C->PlayerCameraManager = W->SpawnActor<APlayerCameraManager>();
		C->PlayerCameraManager->Of_ = C;
		C->InputComponent = NewObject<UEnhancedInputComponent>(C);
		C->FinishSpawning(FTransform());
		C->SetupInputComponent();
		if (Mode->HUDClass) { FActorSpawnParameters P; P.Owner = C; C->Hud_ = W->SpawnActor<AHUD>(Mode->HUDClass, P); }
		Mode->RestartPlayer(C);
		FActorsInitializedParams InitP; InitP.World = W;
		FWorldDelegates::OnWorldInitializedActors.Broadcast(InitP);
		W->Begin_();
		FCoreUObjectDelegates::PostLoadMapWithWorld.Broadcast(W);
		return W;
	}

	/** Seeded random player + invariant verifier + action recorder/replayer for defense rounds AND races. */
	struct FRandomSession
	{
		FJson Job;
		int32 Seed = 1;
		std::string ProfileDir;
		std::mt19937_64 Rng;
		ARoundGame* Game = nullptr;
		ARaceDirector* Race = nullptr;
		ARaceController* RaceCtrl = nullptr;
		ADriveMap* DriveMap = nullptr;
		ABuggyPawn* Car = nullptr;
		UProfile* Profile = nullptr;
		AEndless* Endless = nullptr;
		FBuildUndo Undo;

		// Configuration
		FName MapName;
		FName Difficulty = "Medium";
		FName CarName = "Buggy";
		FName DriverName = "NanaNitro";
		FName InitialCarName = "Buggy";
		FName InitialDriverName = "NanaNitro";
		int32 GarageStage = 1;
		FString Mode = TEXT("normal"); // normal, endless, own_waves, race
		FString Habit = TEXT("wild");  // wild, impatient, idler, builder, saver, tinkerer, switcher
		TArray<FName> PickedTowers;
		int32 StartXp = -1;
		bool bUseSetup = true;
		bool bRecord = false;
		bool bStopOnFirst = true;
		bool bReplay = false;
		bool bAllowF1 = false;
		bool bAllowSettings = true;
		bool bAllowSaves = true;
		bool bAllowRestarts = true;
		bool bTouchedF1 = false;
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

		// Timers (real time so pauses/unpauses advance)
		double NextDriveAt = 0.0;
		double NextActionAt = 0.0;
		double IdleUntil = -1.0;
		double UnpauseAt = -1.0;
		double CloseBuildAt = -1.0;
		double PickCardAt = -1.0;
		double ReleaseItemAt = -1.0;
		int32 HeldItemSlot = INDEX_NONE;
		bool bPauseMenuOpen = false;
		float DriveThrottle = 1.f, DriveSteer = 0.f;
		bool bDriveBoost = false, bDriveDrift = false;
		bool bEnteredEndless = false;
		bool bProfileSettled = false;
		int32 SavesDone = 0;
		int32 RestartsDone = 0;
		int32 CarSwitchesDone = 0;
		bool bRaceLeftEarly = false;

		// Invariant tracking
		bool bEverHadBank = false;
		int32 MaxCreditSeen = 0;
		int32 PrevXp = 0;
		double PrevXpEarned = 0.0;
		double PrevBankSavingsSum = 0.0;
		int32 PrevPoints = 0;
		int32 PrevLootPoints = 0;
		int32 PrevStickers = 0;
		bool bSkipXpJumpCheck = true;
		bool bSkipPointsJumpCheck = true;
		bool bSkipDebtDecreaseCheck = true;
		int32 LastWaveSeen = -1;
		double WaveUnpausedSec = 0.0;
		double WaveEmptyUnpausedSec = 0.0;
		double WaveNoProgressSec = 0.0;
		double ReadyUnpausedSec = 0.0;
		double CountdownRealSec = 0.0;
		double RaceCountdownRealSec = 0.0;
		int32 StuckPausedFrames = 0;
		int32 LastKills = 0;
		double LastTotalDamage = 0.0;
		double LastTankLost = 0.0;
		double LastCarLost = 0.0;
		double LastTowerHit = -1.0;
		double LastMinDistToTank = 1e18;
		double LastSurferClock = -1.0;
		double MaxWaveSec = 0.0;
		int32 MaxWaveReached = 0;
		double TotalSimSeconds = 0.0;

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
			Act->SetNumberField(TEXT("t"), R2(Game ? Game->News.RoundSeconds : (Race ? double(Race->GetClock()) : 0.0)));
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
			F.RoundSeconds = Game ? Game->News.RoundSeconds : (Race ? double(Race->GetClock()) : 0.0);
			F.RealSeconds = FStage::World ? FStage::World->RealTimeSeconds : 0.0;
			F.bAfterF1 = bTouchedF1;
			Findings.push_back(F);
		}

		void SyncAccounting()
		{
			if (Game)
			{
				PrevXp = Game->Xp;
				PrevXpEarned = double(Game->News.XpEarned);
				PrevBankSavingsSum = SumBankSavings();
				PrevLootPoints = Game->Loot() ? Game->Loot()->Points : 0;
			}
			if (Profile)
			{
				PrevPoints = Profile->Points();
				PrevStickers = Profile->Stickers();
			}
			bSkipXpJumpCheck = true;
			bSkipPointsJumpCheck = true;
			bSkipDebtDecreaseCheck = true;
		}

		double SumBankSavings() const
		{
			if (!Game) return 0.0;
			double Sum = 0.0;
			for (const ATowerActor* T : Game->Towers)
				if (T && T->Info && T->Info->Name == "Bank" && T->Character())
					Sum += std::max(0.0, double(T->Character()->Savings()));
			return Sum;
		}

		void PickSetup()
		{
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
			bAllowF1 = Yes(Job, TEXT("allow_f1"));
			bAllowSettings = !Job->HasField(TEXT("allow_settings")) || Yes(Job, TEXT("allow_settings"));
			bAllowSaves = !Job->HasField(TEXT("allow_saves")) || Yes(Job, TEXT("allow_saves"));
			bAllowRestarts = !Job->HasField(TEXT("allow_restarts")) || Yes(Job, TEXT("allow_restarts"));

			const FString HabitStr = Text(Job, TEXT("habit"));
			if (!HabitStr.IsEmpty() && HabitStr != TEXT("auto"))
			{
				Habit = HabitStr;
			}
			else
			{
				static const TCHAR* Habits[] = { TEXT("wild"), TEXT("impatient"), TEXT("idler"), TEXT("builder"), TEXT("saver"), TEXT("tinkerer"), TEXT("switcher") };
				Habit = Habits[RandInt(0, UE_ARRAY_COUNT(Habits) - 1)];
			}

			const TArray<FName> Cars = AllReadyCars();
			const TArray<FName> Drivers = AllDrivers();
			const TArray<FName> ReadyTowers = AllReadyTowers();

			if (Job->HasField(TEXT("car")) && !Text(Job, TEXT("car")).IsEmpty())
				CarName = FName(*Text(Job, TEXT("car")));
			else
				CarName = Cars[RandInt(0, Cars.Num() - 1)];

			if (Job->HasField(TEXT("driver")) && !Text(Job, TEXT("driver")).IsEmpty())
				DriverName = FName(*Text(Job, TEXT("driver")));
			else
				DriverName = Drivers[RandInt(0, Drivers.Num() - 1)];

			InitialCarName = CarName;
			InitialDriverName = DriverName;

			if (Job->HasField(TEXT("garage")))
				GarageStage = FMath::Clamp(int32(Num(Job, TEXT("garage"), 1)), 0, 2);
			else
				GarageStage = RandInt(0, 2);

			bUseSetup = !Job->HasField(TEXT("use_setup")) || Yes(Job, TEXT("use_setup"));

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

		bool BindWorld(UWorld* W, bool bIsFirstInit)
		{
			if (!W) return false;
			Game = nullptr; Race = nullptr; RaceCtrl = nullptr; DriveMap = nullptr; Car = nullptr; Endless = nullptr;
			Undo.Clear();
			HeldItemSlot = INDEX_NONE;
			ReleaseItemAt = -1.0;
			UnpauseAt = -1.0;
			CloseBuildAt = -1.0;
			PickCardAt = -1.0;
			IdleUntil = -1.0;

			for (TActorIterator<ADriveMap> It(W); It; ++It) { DriveMap = *It; break; }
			Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0));
			Profile = UProfile::Get(W);
			if (Profile && bIsFirstInit) Profile->UnlockEverything();

			if (ARaceGameMode* RM = W->GetAuthGameMode<ARaceGameMode>())
			{
				Race = RM->GetDirector();
				RaceCtrl = Cast<ARaceController>(W->GetFirstPlayerController());
				if (!Race || !Car) return false;
				Mode = TEXT("race");
				if (Profile)
				{
					FMenuPick Pick = Profile->Loadout();
					Pick.Car = CarName;
					Pick.Driver = DriverName;
					Profile->Choose(Pick, false);
				}
				Race->Seed = Seed;
				Race->TestCar = CarName;
				Race->TestStage = GarageStage;
				Race->TestDriver = DriverName;
				Race->SetDriver(DriverName);
				Race->Restart();
				Car->bAutoDrive = true;
				Car->AutoInput = FBuggyInput();
				SyncAccounting();
				return true;
			}

			const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController());
			Game = C ? C->GetRound() : nullptr;
			if (!Game || !Car) return false;

			for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();

			const bool bOwnWaves = (Mode == TEXT("own_waves"));
			FNonstop::bOn = true;
			FNonstop::bRobots = !bOwnWaves;
			FNonstop::bByHand = bOwnWaves;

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

			Game->Loot()->Decide = nullptr;
			Game->Loot()->DecideMerge = nullptr;
			Endless = AEndless::Of(Game);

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
			LastWaveSeen = Game->Wave();
			LastSurferClock = Game->Crowd() ? Game->Crowd()->Clock() : 0.0;
			SyncAccounting();
			return true;
		}

		bool Begin()
		{
			SeedRandom(uint64(Seed) * 2654435761u + 1);
			Rng.seed(uint64(Seed) * 0x9E3779B97F4A7C15ULL ^ 0x517cc1b727220a95ULL);
			PickSetup();
			return BindWorld(FStage::World, true);
		}

		void VerifyProfileFileReadable(const char* Context)
		{
			if (!Profile) return;
			if (!Profile->Notice.IsEmpty() && !FSafeFile::bPretendFull.load())
				Fail("profile_notice", std::string(Context) + ": Profile reported notice: " + ToUtf8(*Profile->Notice));
			if (Profile->bUnsaved && !FSafeFile::bPretendFull.load())
				Fail("profile_unsaved", std::string(Context) + ": Profile->bUnsaved is true");
			if (!ProfileDir.empty())
			{
				const std::string PPath = ProfileDir + "/Profile.json";
				if (std::filesystem::exists(PPath))
				{
					std::string Err;
					if (!CheckJsonFileReadable(PPath, Err))
						Fail("unreadable_profile_save", std::string(Context) + ": " + Err);
				}
			}
		}

		// ---- execute one concrete action (used by both live random player and replay/shrinker)
		void ExecuteAction(const FJson& A)
		{
			const FString Op = Text(A, TEXT("op"));
			if (Op == TEXT("drive"))
			{
				if (Car)
				{
					Car->bAutoDrive = true;
					Car->AutoInput.Throttle = float(Num(A, TEXT("throttle"), 0.0));
					Car->AutoInput.Steer = float(Num(A, TEXT("steer"), 0.0));
					Car->AutoInput.bBoost = Yes(A, TEXT("boost"));
					Car->AutoInput.bDrift = Yes(A, TEXT("drift"));
				}
			}
			else if (Op == TEXT("hop"))
			{
				// Trigger jump/double-jump impulse only if car is on a ramp/airborne with DoubleJump or natural bounce
				if (Car && !Car->GetState().GroundedWheels)
				{
					Car->AutoInput.bDrift = true; // DoubleJump shrine reads bDrift in air
				}
			}
			else if (Op == TEXT("recover"))
			{
				if (Race)
				{
					if (Race->GetPhase() == ERacePhase::Race && (!RaceCtrl || !RaceCtrl->IsStopped()))
						Car->Recover(TEXT("random"));
				}
				else if (Game && !Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
					Car->Recover(TEXT("random"));
			}
			else if (Op == TEXT("trick"))
			{
				if (Game && !Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
					Game->Trick.Press(*Game);
			}
			else if (Op == TEXT("item_press"))
			{
				const int32 Slot = int32(Num(A, TEXT("slot"), 0));
				if (Game && Game->Items() && Slot >= 0 && Slot < AItemThrower::Slots && !Game->IsOver() && !Game->IsPaused() && !Game->IsBuilding() && !Game->IsPicking())
				{
					Game->Items()->Press(Slot, Slot == 0 ? EKeys::Q : EKeys::E);
					HeldItemSlot = Slot;
				}
			}
			else if (Op == TEXT("item_aim"))
			{
				if (Game && Game->Items() && Game->Items()->IsHeld())
					Game->Items()->Aim(FVector2f(float(Num(A, TEXT("x"), 0.0)), float(Num(A, TEXT("y"), 0.0))), float(Num(A, TEXT("dt"), 0.1)));
			}
			else if (Op == TEXT("item_release"))
			{
				const int32 Slot = int32(Num(A, TEXT("slot"), 0));
				if (Game && Game->Items() && Slot >= 0 && Slot < AItemThrower::Slots)
				{
					Game->Items()->Release(Slot, Slot == 0 ? EKeys::Q : EKeys::E);
					if (HeldItemSlot == Slot) HeldItemSlot = INDEX_NONE;
				}
			}
			else if (Op == TEXT("item_cancel"))
			{
				if (Game && Game->Items())
				{
					Game->Items()->Cancel();
					HeldItemSlot = INDEX_NONE;
				}
			}
			else if (Op == TEXT("pause"))
			{
				const bool bOn = Yes(A, TEXT("on"));
				if (Race && RaceCtrl)
				{
					RaceCtrl->Stop(bOn);
					bPauseMenuOpen = bOn;
				}
				else if (Game)
				{
					Game->SetPaused(bOn);
					bPauseMenuOpen = bOn;
				}
			}
			else if (Op == TEXT("build_mode"))
			{
				const bool bOn = Yes(A, TEXT("on"));
				if (Game)
				{
					if (!bOn)
					{
						Game->SetBuilding(false);
						Undo.Clear();
					}
					else if (!Game->IsOver() && !Game->IsPicking())
					{
						Game->SetBuilding(true);
						Undo.Clear();
					}
				}
			}
			else if (Op == TEXT("start_wave"))
			{
				if (Game && Game->CanStartWave()) Game->StartWave();
			}
			else if (Op == TEXT("build_site"))
			{
				const int32 Site = int32(Num(A, TEXT("site"), 0));
				const FName Kind(*Text(A, TEXT("kind")));
				if (Game && !Game->IsOver() && !Game->IsPicking())
				{
					if (ATowerActor* New = Game->Build(Site, Kind))
						if (Game->IsBuilding()) Undo.Placed(*Game, *New);
				}
			}
			else if (Op == TEXT("build_free"))
			{
				const FVector2f At(float(Num(A, TEXT("x"), 0.0)), float(Num(A, TEXT("y"), 0.0)));
				const FName Kind(*Text(A, TEXT("kind")));
				if (Game && !Game->IsOver() && !Game->IsPicking())
				{
					const FBuildSpot Spot = FBuildRules::Check(*Game, At, Kind);
					if (Spot.bOk)
						if (ATowerActor* New = Game->BuildAt(Spot, Kind))
							if (Game->IsBuilding()) Undo.Placed(*Game, *New);
				}
			}
			else if (Op == TEXT("upgrade"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Path = int32(Num(A, TEXT("path"), 0));
				if (Game) if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
				{
					auto Prior = Game->IsBuilding() ? Undo.Before(*Game, FBuildUndo::EAction::Upgrade, *T) : FBuildUndo::FBefore();
					if (Game->PayUpgrade(*T, Path)) Undo.Done(MoveTemp(Prior));
				}
			}
			else if (Op == TEXT("free_upgrade"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Path = int32(Num(A, TEXT("path"), 0));
				if (Game) if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
				{
					auto Prior = Game->IsBuilding() ? Undo.Before(*Game, FBuildUndo::EAction::Upgrade, *T) : FBuildUndo::FBefore();
					if (Game->FreeUpgrade(*T, Path)) Undo.Done(MoveTemp(Prior));
				}
			}
			else if (Op == TEXT("goal"))
			{
				if (Game) if (ATowerActor* T = Game->Tower(int32(Num(A, TEXT("tower"), -1))); T && !Game->IsOver() && !Game->IsPicking())
					Game->ToggleGoal(*T, int32(Num(A, TEXT("path"), 0)), int32(Num(A, TEXT("tier"), 1)));
			}
			else if (Op == TEXT("repair"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (Game) if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
				{
					auto Prior = Game->IsBuilding() ? Undo.Before(*Game, FBuildUndo::EAction::Fix, *T) : FBuildUndo::FBefore();
					if (Game->PayRepair(*T)) Undo.Done(MoveTemp(Prior));
				}
			}
			else if (Op == TEXT("merge"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (Game) if (ATowerActor* T = Game->Tower(Idx); T && !Game->IsOver() && !Game->IsPicking())
				{
					auto Prior = Game->IsBuilding() ? Undo.Before(*Game, FBuildUndo::EAction::Merge, *T, MergedTowers::Partner(*Game, *T)) : FBuildUndo::FBefore();
					if (MergedTowers::Buy(*Game, *T)) Undo.Done(MoveTemp(Prior));
				}
			}
			else if (Op == TEXT("sell_build"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (Game && Endless && Game->IsBuilding() && !Game->IsOver() && !Game->IsPicking())
				{
					if (ATowerActor* T = Game->Tower(Idx))
					{
						const FTowerSale Sale = FTowerSale::Quote(*Game, *T);
						if (Sale.First)
						{
							const int32 XpBefore = Game->Xp;
							auto Prior = Undo.Before(*Game, FBuildUndo::EAction::Sell, *Sale.First);
							if (Endless->SellInBuild(*Sale.First, Sale.Refund))
							{
								Undo.Done(MoveTemp(Prior));
								// Refund cannot exceed quoted + bank savings
								if (Game->Xp < XpBefore)
									Fail("sell_reduced_xp", "SellInBuild reduced XP from " + std::to_string(XpBefore) + " to " + std::to_string(Game->Xp));
								bSkipXpJumpCheck = true;
							}
						}
					}
				}
			}
			else if (Op == TEXT("sell"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				if (Game && Endless) if (ATowerActor* T = Game->Tower(Idx))
				{
					if (Endless->Sell(*T)) bSkipXpJumpCheck = true;
				}
			}
			else if (Op == TEXT("build_undo"))
			{
				if (Game && Undo.Available() && Game->IsBuilding() && !Game->IsPaused() && !Game->IsPicking() && !Game->IsOver())
				{
					ATowerActor* Select = nullptr;
					if (Undo.Restore(*Game, Select))
					{
						bSkipXpJumpCheck = true;
						bSkipDebtDecreaseCheck = true;
					}
				}
			}
			else if (Op == TEXT("move"))
			{
				const int32 Idx = int32(Num(A, TEXT("tower"), -1));
				const int32 Site = int32(Num(A, TEXT("site"), -1));
				if (Game && Endless) if (ATowerActor* T = Game->Tower(Idx)) Endless->Move(*T, Site);
			}
			else if (Op == TEXT("card_merge"))
			{
				ALootField* Loot = Game ? Game->Loot() : nullptr;
				if (Loot && Loot->IsPicking() && Loot->Asks().Num())
				{
					const FString Name = Text(A, TEXT("name"));
					const FName Super = Name.IsEmpty() ? NAME_None : FName(*Name);
					if (!Loot->Answer(Super)) Loot->Close();
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("card_pick"))
			{
				ALootField* Loot = Game ? Game->Loot() : nullptr;
				if (Loot && Loot->IsPicking() && Loot->Offers().Num())
				{
					const int32 Idx = FMath::Clamp(int32(Num(A, TEXT("index"), 0)), 0, Loot->Offers().Num() - 1);
					Loot->Take(Idx);
					Loot->Close();
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("card_full"))
			{
				if (ALootField* Loot = Game ? Game->Loot() : nullptr; Loot && Loot->IsFullChest())
				{
					Loot->TakeFull(EFullPrize(1 + FMath::Clamp(int32(Num(A, TEXT("index"), 0)), 0, 2)), Yes(A, TEXT("always")));
					Loot->Close();
					bSkipXpJumpCheck = true;
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("card_none"))
			{
				// Close chest without taking any card!
				if (ALootField* Loot = Game ? Game->Loot() : nullptr; Loot && Loot->IsPicking())
					Loot->Close();
			}
			else if (Op == TEXT("card_roll"))
			{
				if (ALootField* Loot = Game ? Game->Loot() : nullptr; Loot && Loot->IsPicking() && Loot->Asks().IsEmpty()) Loot->Roll();
			}
			else if (Op == TEXT("card_throw"))
			{
				if (ALootField* Loot = Game ? Game->Loot() : nullptr; Loot && Loot->IsPicking() && Loot->Asks().IsEmpty()) Loot->ThrowOut(int32(Num(A, TEXT("index"), 0)));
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
				if (Game && Game->GetPhase() == ERoundPhase::Won)
				{
					Game->KeepGoing();
					bEnteredEndless = true;
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("save_continue"))
			{
				// Exercise REAL player Quit & Continue (between waves via Keep+Leave+Load, or mid-fight rewind via FlushCheckpoint+Leave+Load)
				// PLUS verify mid-fight FRoundSave::Snap always round-trips to valid JSON without turning the live round into a guest moment!
				if (Game && Profile && !Game->IsOver() && !Game->FromMoment())
				{
					FRoundSave& RS = FRoundSave::Get();
					Profile->Keep();
					VerifyProfileFileReadable("save_continue_profile");

					// Always verify Snap produces valid JSON at any moment (even mid-fight / chest / build!)
					{
						const TSharedRef<FJsonObject> SnapObj = FRoundSave::Snap(*Game, *Profile);
						if (!Parsed(Written(SnapObj)))
							Fail("unreadable_moment_snap", "FRoundSave::Snap did not round-trip through JSON");
					}

					const bool bCanKeepNow = FRoundSave::CanKeep(*Game);
					if (bCanKeepNow)
					{
						RS.Keep(*Game, *Profile);
						RS.Finish();
						if (RS.bUnsaved && !FSafeFile::bPretendFull.load())
							Fail("round_save_failed", "FRoundSave::Keep failed (bUnsaved=true)");
						if (!ProfileDir.empty())
						{
							std::string Err;
							if (!CheckJsonFileReadable(ProfileDir + "/Round.json", Err))
								Fail("unreadable_round_save", Err);
						}
						RS.Leave();
						RS.bRead = false;
						RS.Held.Reset();
						if (!RS.Has(*Profile))
							Fail("round_save_missing_after_reread", "FRoundSave::Has returned false right after saving and re-reading Round.json");
						else if (!RS.Load(*Game, *Profile))
							Fail("round_save_load_failed", "FRoundSave::Load returned false on freshly written Round.json");
					}
					else if (RS.IsOf(*Game) && RS.Has(*Profile))
					{
						// Real mid-fight quit & continue: flush last wave checkpoint, leave, re-read from disk, and continue!
						RS.FlushCheckpoint(*Profile);
						if (!ProfileDir.empty())
						{
							std::string Err;
							if (!CheckJsonFileReadable(ProfileDir + "/Round.json", Err))
								Fail("unreadable_round_save", Err);
						}
						RS.Leave();
						RS.bRead = false;
						RS.Held.Reset();
						if (!RS.Has(*Profile))
							Fail("round_save_missing_after_reread", "FRoundSave::Has returned false right after FlushCheckpoint");
						else if (!RS.Load(*Game, *Profile))
							Fail("round_save_load_failed", "FRoundSave::Load returned false after FlushCheckpoint");
					}
					else
					{
						// Wave 0 / before first checkpoint exists: nothing to reload yet, still verified Snap + Profile.
						return;
					}
					Undo.Clear();
					HeldItemSlot = INDEX_NONE;
					ReleaseItemAt = -1.0;
					UnpauseAt = -1.0;
					CloseBuildAt = -1.0;
					PickCardAt = -1.0;
					Car->bAutoDrive = true;
					LastWaveSeen = Game->Wave();
					LastSurferClock = Game->Crowd() ? Game->Crowd()->Clock() : 0.0;
					SyncAccounting();
					++SavesDone;
				}
			}
			else if (Op == TEXT("restart"))
			{
				if (Race)
				{
					if (RaceCtrl && RaceCtrl->IsStopped()) RaceCtrl->Stop(false);
					Race->Restart();
					Car->bAutoDrive = true;
					Car->AutoInput = FBuggyInput();
					RaceCountdownRealSec = 0.0;
					SyncAccounting();
					++RestartsDone;
				}
				else if (Game)
				{
					const int32 SavedSeed = Game->RoundSeed;
					Game->SetPaused(false);
					Game->SetBuilding(false);
					if (Game->IsPicking()) Game->Loot()->Close();
					Undo.Clear();
					HeldItemSlot = INDEX_NONE;
					ReleaseItemAt = -1.0;
					UnpauseAt = -1.0;
					CloseBuildAt = -1.0;
					PickCardAt = -1.0;
					Game->RoundSeed = SavedSeed + RestartsDone + 1;
					Game->Restart();
					Game->Loot()->Decide = nullptr;
					Game->Loot()->DecideMerge = nullptr;
					// Verify Restart() left no stale state behind
					if (Game->IsEndless() || Game->Wave() != 0 || !Game->Towers.IsEmpty())
						Fail("restart_leaked_state", "Restart() left endless=" + std::to_string(Game->IsEndless()) + " wave=" + std::to_string(Game->Wave()) + " towers=" + std::to_string(Game->Towers.Num()));
					if (Game->Loot()->Always != EFullPrize::None || Game->Loot()->Points != 0 || !Game->Tornadoes.IsEmpty() || !Game->Waters.IsEmpty())
						Fail("restart_leaked_state", "Restart() left chest Always/Points or Tornadoes/Waters behind");
					bEnteredEndless = false;
					bEverHadBank = false;
					MaxCreditSeen = 0;
					Car->bAutoDrive = true;
					Car->AutoInput = FBuggyInput();
					LastWaveSeen = Game->Wave();
					LastSurferClock = Game->Crowd() ? Game->Crowd()->Clock() : 0.0;
					SyncAccounting();
					++RestartsDone;
				}
			}
			else if (Op == TEXT("switch_car"))
			{
				const FName NewCar(*Text(A, TEXT("car")));
				if (Car && !NewCar.IsNone())
				{
					CarName = NewCar;
					if (Race)
					{
						Race->ApplyRaceCar(NewCar);
					}
					else if (Game)
					{
						Car->DriveThis(NewCar);
					}
					++CarSwitchesDone;
				}
			}
			else if (Op == TEXT("switch_driver"))
			{
				const FName NewDriver(*Text(A, TEXT("driver")));
				if (Car && !NewDriver.IsNone())
				{
					DriverName = NewDriver;
					if (Race) Race->SetDriver(NewDriver);
					else Car->SetDriver(NewDriver);
				}
			}
			else if (Op == TEXT("setting"))
			{
				const FName Key(*Text(A, TEXT("key")));
				const int32 Val = int32(Num(A, TEXT("val"), 0));
				if (!Key.IsNone() && FStage::World)
				{
					FGameSettings::Get().Set(Key, Val, FStage::World, true);
					if (FGameSettings::Get().bUnsaved && !FSafeFile::bPretendFull.load())
						Fail("settings_save_failed", "FGameSettings::Set left bUnsaved=true for key " + ToUtf8(*Key.ToString()));
					if (!ProfileDir.empty())
					{
						const std::string SPath = ProfileDir + "/Settings.json";
						if (std::filesystem::exists(SPath))
						{
							std::string Err;
							if (!CheckJsonFileReadable(SPath, Err))
								Fail("unreadable_settings_save", Err);
						}
					}
				}
			}
			else if (Op == TEXT("f1"))
			{
				if (FStage::World)
				{
					bTouchedF1 = true;
					ApplyF1ByKey(FStage::World, Text(A, TEXT("page")), Text(A, TEXT("key")), int32(Num(A, TEXT("way"), 1)));
					bSkipXpJumpCheck = true;
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("race_item"))
			{
				if (Race && Race->GetPhase() == ERacePhase::Race && Race->PlayerId >= 0 && Race->PlayerId < Race->Racers.Num())
				{
					FRacer& Me = Race->Racers[Race->PlayerId];
					if (!Me.bFinished && Me.Item != ERaceItem::None) Race->UseItem(Me);
				}
			}
			else if (Op == TEXT("race_leave"))
			{
				if (Race) bRaceLeftEarly = true;
			}
			else if (Op == TEXT("profile_finish"))
			{
				if (Profile && Game)
				{
					const FPay Pay = Game->IsEndless()
						? Profile->FinishEndless(MapName, Difficulty, Game->ExtraCleared())
						: Profile->FinishRound(UProfile::Read(*Game, MapName));
					if (Pay.Points < 0)
						Fail("negative_payout", "FinishRound/FinishEndless returned negative points: " + std::to_string(Pay.Points));
					VerifyProfileFileReadable("profile_finish");
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("profile_buy"))
			{
				if (Profile)
				{
					Profile->Buy(FName(*Text(A, TEXT("car"))), FName(*Text(A, TEXT("part"))));
					VerifyProfileFileReadable("profile_buy");
					bSkipPointsJumpCheck = true;
				}
			}
			else if (Op == TEXT("profile_buy_car"))
			{
				if (Profile)
				{
					Profile->BuyCar(FName(*Text(A, TEXT("car"))));
					VerifyProfileFileReadable("profile_buy_car");
					bSkipPointsJumpCheck = true;
				}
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

		void EmitDrive(float Throttle, float Steer, bool bBoost, bool bDrift)
		{
			DriveThrottle = Throttle; DriveSteer = Steer; bDriveBoost = bBoost; bDriveDrift = bDrift;
			TSharedRef<FJsonObject> A = MakeOp(TEXT("drive"));
			A->SetNumberField(TEXT("throttle"), R2(DriveThrottle));
			A->SetNumberField(TEXT("steer"), R2(DriveSteer));
			A->SetBoolField(TEXT("boost"), bDriveBoost);
			A->SetBoolField(TEXT("drift"), bDriveDrift);
			Emit(A);
		}

		void MaybeEmitSetting(UWorld* W)
		{
			if (!bAllowSettings || !W) return;
			const TArray<FSettingPage>& Pages = FGameSettings::Get().Pages();
			TArray<const FSettingRow*> Pool;
			for (const FSettingPage& P : Pages)
				for (const FSettingRow& R : P.Rows)
					if (IsSafeLiveSetting(R)) Pool.Add(&R);
			if (Pool.IsEmpty()) return;
			const FSettingRow* R = Pool[RandInt(0, Pool.Num() - 1)];
			int32 Val = R->Default;
			if (R->Options.Num())
				Val = R->Options[RandInt(0, R->Options.Num() - 1)].Key;
			else if (R->Step > 0 && R->Most >= R->Least)
			{
				const int32 Steps = (R->Most - R->Least) / R->Step;
				Val = R->Least + RandInt(0, Steps) * R->Step;
			}
			TSharedRef<FJsonObject> A = MakeOp(TEXT("setting"));
			A->SetStringField(TEXT("key"), R->Key.ToString());
			A->SetNumberField(TEXT("val"), Val);
			Emit(A);
		}

		void MaybeEmitF1(UWorld* W)
		{
			if (!bAllowF1 || !W) return;
			FString Page, Key;
			int32 Way = 0;
			const bool bReset = Chance(0.25f);
			if (TryMutateF1(W, Rng, Page, Key, Way, bReset))
			{
				// Record the mutation we just applied!
				TSharedRef<FJsonObject> A = MakeOp(TEXT("f1"));
				A->SetStringField(TEXT("page"), Page);
				A->SetStringField(TEXT("key"), Key);
				A->SetNumberField(TEXT("way"), Way);
				RecordAction(A);
				bTouchedF1 = true;
				bSkipXpJumpCheck = true;
				bSkipPointsJumpCheck = true;
			}
		}

		// ---- driving helper for defense rounds (including multi-minute stillness, jumps, turning round)
		void UpdateDrive(double RealNow)
		{
			// Multi-minute standstill stretches!
			if (IdleUntil > 0.0)
			{
				if (RealNow < IdleUntil)
				{
					if (DriveThrottle != 0.f || DriveSteer != 0.f || bDriveBoost || bDriveDrift)
						EmitDrive(0.f, 0.f, false, false);
					return;
				}
				IdleUntil = -1.0;
			}

			if (RealNow < NextDriveAt) return;
			NextDriveAt = RealNow + RandFloat(0.2f, 1.4f);

			// Enter a long multi-minute standstill (60..240 seconds) occasionally, much more often for 'idler' habit!
			const float IdleChance = (Habit == TEXT("idler")) ? (RealNow < 5.0 ? 0.65f : 0.18f) : 0.01f;
			if (Chance(IdleChance))
			{
				IdleUntil = RealNow + RandFloat(60.f, 240.f);
				EmitDrive(0.f, 0.f, false, false);
				return;
			}

			// If airborne, sometimes trigger mid-air DoubleJump (drift tap) + air boost/flip!
			if (!Car->GetState().GroundedWheels)
			{
				EmitDrive(Chance(0.7f) ? 1.f : -1.f, RandFloat(-1.f, 1.f), Chance(0.55f), Chance(0.5f));
				return;
			}

			const float R = RandFloat();
			if (R < 0.18f)
			{
				// Brake / reverse / turn around backwards
				EmitDrive(Chance(0.6f) ? -1.f : -RandFloat(0.3f, 1.f), RandFloat(-1.f, 1.f), Chance(0.15f), Chance(0.55f));
			}
			else if (R < 0.24f)
			{
				// Short standstill
				EmitDrive(0.f, 0.f, false, Chance(0.5f));
			}
			else if (R < 0.34f)
			{
				// Seek a ramp tower or geyser to jump!
				FVector Target = FVector::ZeroVector;
				bool bHave = false;
				const FVector Pos = Car->GetActorLocation();
				if (Game)
				{
					for (const ATowerActor* T : Game->Towers)
						if (T && T->Info && T->Info->Name == "RampTower") { Target = T->GetActorLocation(); bHave = true; break; }
				}
				if (!bHave && FStage::World)
				{
					for (TActorIterator<AGeyser> It(FStage::World); It; ++It) { Target = It->GetActorLocation(); bHave = true; break; }
				}
				if (bHave)
				{
					const float WantYaw = float((Target - Pos).Rotation().Yaw);
					const float Delta = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), WantYaw);
					EmitDrive(1.f, FMath::Clamp(Delta / 25.f, -1.f, 1.f), std::abs(Delta) < 35.f, false);
					return;
				}
				EmitDrive(1.f, RandFloat(-0.6f, 0.6f), true, false);
			}
			else if (R < 0.80f && Game)
			{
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
					Target = Game->Stars()[RandInt(0, Game->Stars().Num() - 1)].At;
					bHave = true;
				}
				if (bHave)
				{
					const float WantYaw = float((Target - Pos).Rotation().Yaw);
					const float Delta = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), WantYaw);
					EmitDrive(std::abs(Delta) > 130.f ? -0.8f : 1.f, FMath::Clamp(Delta / 30.f, -1.f, 1.f),
						std::abs(Delta) < 28.f && Chance(0.6f), std::abs(Delta) > 55.f && Chance(0.4f));
				}
				else
				{
					EmitDrive(1.f, RandFloat(-1.f, 1.f), Chance(0.35f), Chance(0.25f));
				}
			}
			else
			{
				// Chaotic wild steering, boosting, drifting
				EmitDrive(RandFloat(-1.f, 1.f), RandFloat(-1.f, 1.f), Chance(0.5f), Chance(0.4f));
			}
		}

		// ---- wild/bad/impatient race driver
		void DecideRace(double RealNow)
		{
			if (!Race || !Car) return;
			if (Race->GetPhase() == ERacePhase::Done) return;

			// Handle pause release in race
			if (RaceCtrl && RaceCtrl->IsStopped() && UnpauseAt >= 0.0 && RealNow >= UnpauseAt)
			{
				UnpauseAt = -1.0;
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), false);
				Emit(A);
				return;
			}

			// Driving updates
			if (!RaceCtrl || !RaceCtrl->IsStopped())
			{
				if (IdleUntil > 0.0)
				{
					if (RealNow < IdleUntil)
					{
						if (DriveThrottle != 0.f || DriveSteer != 0.f || bDriveBoost || bDriveDrift)
							EmitDrive(0.f, 0.f, false, false);
					}
					else IdleUntil = -1.0;
				}
				else if (RealNow >= NextDriveAt)
				{
					NextDriveAt = RealNow + RandFloat(0.2f, 1.2f);
					const float IdleP = (Habit == TEXT("idler")) ? 0.16f : 0.015f;
					if (Chance(IdleP))
					{
						IdleUntil = RealNow + RandFloat(30.f, 150.f);
						EmitDrive(0.f, 0.f, false, false);
					}
					else
					{
						const FRacer* Me = Race->GetPlayer();
						const float R = RandFloat();
						if (R < 0.15f)
						{
							// Turn around / drive wrong way / reverse!
							EmitDrive(-1.f, RandFloat(-1.f, 1.f), Chance(0.2f), Chance(0.5f));
						}
						else if (R < 0.70f && Me)
						{
							// Follow track badly (wildly weaving, jumping, boosting, drifting)
							const float TrackYaw = float(Me->Spot.Dir.Rotation().Yaw);
							const float Noise = RandFloat(-35.f, 35.f);
							const float Delta = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), TrackYaw + Noise);
							EmitDrive(1.f, FMath::Clamp(Delta / 25.f, -1.f, 1.f), Chance(0.55f), Chance(0.3f));
						}
						else
						{
							// Pure wild chaos steering off road / into walls / into rivals
							EmitDrive(RandFloat(-0.6f, 1.f), RandFloat(-1.f, 1.f), Chance(0.5f), Chance(0.45f));
						}
					}
				}
			}

			if (RealNow < NextActionAt) return;
			NextActionAt = RealNow + RandFloat(0.3f, 1.8f);

			if (RaceCtrl && RaceCtrl->IsStopped()) return;

			// Use held race item
			if (const FRacer* Me = Race->GetPlayer(); Me && !Me->bFinished && Me->Item != ERaceItem::None && Chance(0.6f))
			{
				Emit(MakeOp(TEXT("race_item")));
				return;
			}

			const int32 Roll = RandInt(0, 99);
			if (Roll < 12 && RaceCtrl)
			{
				// Pause during countdown or mid-race!
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), true);
				Emit(A);
				UnpauseAt = RealNow + RandFloat(0.05f, 0.45f);
			}
			else if (Roll < 18)
			{
				Emit(MakeOp(TEXT("recover")));
			}
			else if (Roll < 23 && bAllowRestarts && RestartsDone < 2 && Race->GetClock() > 3.f)
			{
				Emit(MakeOp(TEXT("restart")));
			}
			else if (Roll < 30 && bAllowSettings)
			{
				MaybeEmitSetting(FStage::World);
			}
			else if (Roll < 36 && bAllowF1)
			{
				MaybeEmitF1(FStage::World);
			}
			else if (Roll < 40 && CarSwitchesDone < 2)
			{
				const TArray<FName> Cars = AllReadyCars();
				TSharedRef<FJsonObject> A = MakeOp(TEXT("switch_car"));
				A->SetStringField(TEXT("car"), Cars[RandInt(0, Cars.Num() - 1)].ToString());
				Emit(A);
			}
			else if (Roll < 43)
			{
				const TArray<FName> Drivers = AllDrivers();
				TSharedRef<FJsonObject> A = MakeOp(TEXT("switch_driver"));
				A->SetStringField(TEXT("driver"), Drivers[RandInt(0, Drivers.Num() - 1)].ToString());
				Emit(A);
			}
		}

		// ---- random defense gameplay decisions
		void DecideRandom(double RealNow)
		{
			if (Race) { DecideRace(RealNow); return; }
			if (!Game) return;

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

			// Handle active pause menu release
			if (Game->IsPaused() && UnpauseAt >= 0.0 && RealNow >= UnpauseAt)
			{
				UnpauseAt = -1.0;
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), false);
				Emit(A);
				return;
			}

			// Handle open chest / card picking (any card OR NONE!)
			ALootField* Loot = Game->Loot();
			if (Loot && Loot->IsPicking())
			{
				if (!Game->IsPaused() && Chance(Habit == TEXT("impatient") ? 0.18f : 0.08f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
					A->SetBoolField(TEXT("on"), true);
					Emit(A);
					UnpauseAt = RealNow + RandFloat(0.04f, 0.30f);
					return;
				}
				// Occasionally save & continue right while a chest screen is open!
				if (bAllowSaves && SavesDone < 8 && Game->Wave() >= 1 && Chance(Habit == TEXT("saver") ? 0.15f : 0.03f))
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("save_continue"));
					A->SetBoolField(TEXT("snap"), !FRoundSave::CanKeep(*Game) || Chance(0.5f));
					Emit(A);
					return;
				}
				if (Game->IsPaused()) return;
				if (PickCardAt < 0.0) { PickCardAt = RealNow + RandFloat(0.0f, 0.2f); return; }
				if (RealNow < PickCardAt) return;
				PickCardAt = -1.0;

				// Sometimes take NO card at all (close chest immediately)!
				if (Chance(Habit == TEXT("impatient") ? 0.22f : 0.10f))
				{
					Emit(MakeOp(TEXT("card_none")));
					return;
				}

				if (Loot->Asks().Num() > 0)
				{
					const int32 N = Loot->Asks().Num();
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_merge"));
					if (Chance(0.70f))
						A->SetStringField(TEXT("name"), Loot->Asks()[RandInt(0, N - 1)].ToString());
					else
						A->SetStringField(TEXT("name"), TEXT(""));
					Emit(A);
				}
				else if (Loot->IsFullChest())
				{
					TSharedRef<FJsonObject> A = MakeOp(TEXT("card_full"));
					A->SetNumberField(TEXT("index"), RandInt(0, 2));
					A->SetBoolField(TEXT("always"), Chance(0.25f));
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

			// Handle closing build mode after a build burst
			if (Game->IsBuilding() && CloseBuildAt >= 0.0 && RealNow >= CloseBuildAt)
			{
				CloseBuildAt = -1.0;
				TSharedRef<FJsonObject> A = MakeOp(TEXT("build_mode"));
				A->SetBoolField(TEXT("on"), false);
				Emit(A);
				return;
			}

			// Handle releasing or canceling a held thrown item
			if (HeldItemSlot != INDEX_NONE && ReleaseItemAt >= 0.0)
			{
				if (RealNow >= ReleaseItemAt)
				{
					ReleaseItemAt = -1.0;
					if (Chance(0.15f))
					{
						Emit(MakeOp(TEXT("item_cancel")));
					}
					else
					{
						TSharedRef<FJsonObject> A = MakeOp(TEXT("item_release"));
						A->SetNumberField(TEXT("slot"), HeldItemSlot);
						Emit(A);
					}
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

			// Drive updates when not paused/building
			if (!Game->IsPaused() && !Game->IsBuilding()) UpdateDrive(RealNow);

			// During multi-minute idle stretches, idler does nothing except start manual waves when nonstop is off
			if (IdleUntil > 0.0 && RealNow < IdleUntil && Habit == TEXT("idler"))
			{
				if (Game->CanStartWave() && !FNonstop::Runs(*Game) && RealNow >= NextActionAt)
				{
					NextActionAt = RealNow + 1.5;
					Emit(MakeOp(TEXT("start_wave")));
				}
				return;
			}

			if (RealNow < NextActionAt) return;
			if (Game->IsBuilding())
				NextActionAt = RealNow + RandFloat(0.05f, 0.22f);
			else
				NextActionAt = RealNow + (Habit == TEXT("impatient") ? RandFloat(0.08f, 0.55f) : RandFloat(0.22f, 1.35f));

			// While paused in pause menu, occasionally toggle build mode or change settings/F1
			if (Game->IsPaused())
			{
				if (Chance(0.25f) && !Game->IsPicking())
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
				else if (Chance(0.2f)) MaybeEmitSetting(FStage::World);
				return;
			}

			// Manual wave start when ready (always eventually starts when nonstop is off!)
			if (Game->CanStartWave() && (!FNonstop::Runs(*Game) ? Chance(0.55f) : Chance(0.20f)))
			{
				Emit(MakeOp(TEXT("start_wave")));
				return;
			}

			// Random pause/unpause during anything (countdown, fighting, building, item hold, tricks!)
			if (Chance(Habit == TEXT("impatient") ? 0.12f : 0.05f))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("pause"));
				A->SetBoolField(TEXT("on"), true);
				Emit(A);
				UnpauseAt = RealNow + RandFloat(0.04f, 0.45f);
				return;
			}

			// Save & Continue mid-round!
			const float SaveP = (Habit == TEXT("saver")) ? 0.14f : 0.015f;
			if (bAllowSaves && SavesDone < (Habit == TEXT("saver") ? 12 : 4) && Game->Wave() >= 1 && Chance(SaveP))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("save_continue"));
				A->SetBoolField(TEXT("snap"), !FRoundSave::CanKeep(*Game) || Chance(0.45f));
				Emit(A);
				return;
			}

			// Settings & F1 live changes!
			if (bAllowSettings && Chance(Habit == TEXT("tinkerer") ? 0.16f : 0.025f))
			{
				MaybeEmitSetting(FStage::World);
				return;
			}
			if (bAllowF1 && Chance(Habit == TEXT("tinkerer") ? 0.18f : 0.03f))
			{
				MaybeEmitF1(FStage::World);
				return;
			}

			// Switch car / driver / mid-round reset!
			if (Chance(Habit == TEXT("switcher") ? 0.06f : 0.008f) && CarSwitchesDone < 4)
			{
				const TArray<FName> Cars = AllReadyCars();
				TSharedRef<FJsonObject> A = MakeOp(TEXT("switch_car"));
				A->SetStringField(TEXT("car"), Cars[RandInt(0, Cars.Num() - 1)].ToString());
				Emit(A);
				return;
			}
			if (Chance(Habit == TEXT("switcher") ? 0.05f : 0.008f))
			{
				const TArray<FName> Drivers = AllDrivers();
				TSharedRef<FJsonObject> A = MakeOp(TEXT("switch_driver"));
				A->SetStringField(TEXT("driver"), Drivers[RandInt(0, Drivers.Num() - 1)].ToString());
				Emit(A);
				return;
			}
			if (bAllowRestarts && RestartsDone < 2 && Game->News.RoundSeconds > 20.0 && Chance(Habit == TEXT("impatient") || Habit == TEXT("switcher") ? 0.015f : 0.003f))
			{
				Emit(MakeOp(TEXT("restart")));
				return;
			}

			// Random toggle build mode (at any moment!)
			if (!Game->IsBuilding() && Chance(Habit == TEXT("builder") || Habit == TEXT("impatient") ? 0.22f : 0.10f))
			{
				TSharedRef<FJsonObject> A = MakeOp(TEXT("build_mode"));
				A->SetBoolField(TEXT("on"), true);
				Emit(A);
				CloseBuildAt = RealNow + (Habit == TEXT("builder") ? RandFloat(0.8f, 2.0f) : (Habit == TEXT("impatient") ? RandFloat(0.06f, 0.35f) : RandFloat(0.35f, 1.2f)));
			}

			// Build Undo! (only works inside an open build visit)
			if (Game->IsBuilding() && Undo.Available() && Chance(Habit == TEXT("builder") ? 0.38f : 0.22f))
			{
				Emit(MakeOp(TEXT("build_undo")));
				return;
			}

			// Toggle tower goals
			if (Game->Towers.Num() && Chance(0.04f))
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

			// Prioritize tower merges when offered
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

			const int32 Roll = RandInt(0, 99);

			if (Roll < 24)
			{
				// Build a tower (marked square or free placement)
				const TArray<FName>& Kinds = Game->TowerKinds();
				if (Kinds.IsEmpty()) return;
				FName Kind = Kinds[RandInt(0, Kinds.Num() - 1)];

				if ((Game->IsEndless() || FMerged::bAnyRound) && Game->Towers.Num() && Chance(0.55f))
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

				if (Chance(0.60f))
				{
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
			else if (Roll < 56)
			{
				// Upgrade a random tower
				TArray<TPair<int32, int32>> Up, Push6, MergePair;
				const int32 Purse = FClam::Purse(*Game);
				for (int32 i = 0; i < Game->Towers.Num(); ++i)
				{
					ATowerActor* T = Game->Towers[i];
					if (!T || T->bFree || T->IsKnockedOut() || MergedTowers::IsMerged(*T)) continue;
					bool bHasPartner = false;
					if ((Game->IsEndless() || FMerged::bAnyRound) && !MergedTowers::Whole(*Game, *T) && T->Site)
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
			else if (Roll < 62)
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
			else if (Roll < 70)
			{
				// Sell in build mode (works in NORMAL rounds AND endless!) OR endless sell
				if (Endless && Game->Towers.Num() > 1)
				{
					if (Game->IsBuilding() && !Game->IsEndless())
					{
						TArray<int32> Sellable;
						for (int32 i = 0; i < Game->Towers.Num(); ++i)
							if (ATowerActor* T = Game->Towers[i]; T && FTowerSale::Quote(*Game, *T).First) Sellable.Add(i);
						if (Sellable.Num())
						{
							TSharedRef<FJsonObject> A = MakeOp(TEXT("sell_build"));
							A->SetNumberField(TEXT("tower"), Sellable[RandInt(0, Sellable.Num() - 1)]);
							Emit(A);
						}
					}
					else if (Endless->CanSwap() && Game->Towers.Num() > 2)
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
			}
			else if (Roll < 77)
			{
				// Move a random tower (endless)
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
			else if (Roll < 84)
			{
				// Endless weapon/effect Replace or Undo
				if (Endless && Endless->CanSwap())
				{
					if (Endless->CanUndo() && Chance(0.35f))
						Emit(MakeOp(TEXT("undo_swap")));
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
			else if (Roll < 92)
			{
				// Throwables (Grandpa's Nap slot 0, Angry Goat slot 1)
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
			else if (Roll < 97)
			{
				// Car trick button (all 16 cars!)
				if (!Game->IsBuilding()) Emit(MakeOp(TEXT("trick")));
			}
			else
			{
				// Manual car recovery (R key)
				if (!Game->IsBuilding()) Emit(MakeOp(TEXT("recover")));
			}
		}

		// ---- Race invariants
		void CheckRaceInvariants(UWorld* W, float RealDt)
		{
			if (!Race || !Car) return;
			const float Clk = Race->GetClock();
			if (!std::isfinite(Clk) || Clk < -60.f || Clk > 100000.f)
				Fail("race_bad_clock", "Race clock out of range: " + std::to_string(Clk));
			if (Race->GetScore() < 0 || Race->GetScore() > 10000000)
				Fail("race_bad_score", "Race score out of range: " + std::to_string(Race->GetScore()));
			if (Race->GetGaragePoints() < 0 || Race->GetGaragePoints() > 10000000)
				Fail("race_bad_points", "Race garage points out of range: " + std::to_string(Race->GetGaragePoints()));

			// Profile points never negative
			if (Profile)
			{
				if (Profile->Points() < 0 || Profile->Points() > 100000000)
					Fail("negative_money", "Profile garage points invalid in race: " + std::to_string(Profile->Points()));
				if (!bSkipPointsJumpCheck && Race->GetPhase() != ERacePhase::Done && Profile->Points() > PrevPoints)
					Fail("points_from_nowhere", "Profile points jumped during active race: " + std::to_string(PrevPoints) + " -> " + std::to_string(Profile->Points()));
				PrevPoints = Profile->Points();
				bSkipPointsJumpCheck = false;
			}

			// Player car sanity
			const FVector CarLoc = Car->GetActorLocation();
			const FBuggyState& BS = Car->GetState();
			if (!Finite3(CarLoc) || !SaneVel(BS.Velocity) || !Finite3(BS.AngularVelocity))
				Fail("race_car_nan", "Race player car NaN/runaway state");
			else if (!InBounds(CarLoc))
				Fail("race_car_out_of_bounds", "Race player car out of bounds at (" + std::to_string(int(CarLoc.X)) + "," + std::to_string(int(CarLoc.Y)) + "," + std::to_string(int(CarLoc.Z)) + ")");
			if (!std::isfinite(BS.Boost) || BS.Boost < -0.01f || BS.Boost > 1.05f)
				Fail("race_bad_boost", "Race car boost out of range: " + std::to_string(BS.Boost));

			// All racers sanity
			for (const FRacer& X : Race->GetRacers())
			{
				const AActor* Act = X.bPlayer ? static_cast<const AActor*>(X.Car) : static_cast<const AActor*>(X.Rival);
				if (!Act) continue;
				const FVector P = Act->GetActorLocation();
				if (!Finite3(P) || !SaneVel(X.Vel) || !std::isfinite(X.Health) || !std::isfinite(X.MostHealth) || !std::isfinite(X.Spot.S) || !std::isfinite(X.Spot.U))
				{
					Fail("racer_nan", "Racer " + std::to_string(X.Id) + " has NaN/runaway state");
					break;
				}
				if (!InBounds(P))
				{
					Fail("racer_out_of_bounds", "Racer " + std::to_string(X.Id) + " out of bounds at (" + std::to_string(int(P.X)) + "," + std::to_string(int(P.Y)) + "," + std::to_string(int(P.Z)) + ")");
					break;
				}
				// RaceDirector intentionally subtracts Damage past 0 on wipeout (setting Down > 0) before PutBack refills health.
				if (X.Health > X.MostHealth + 5.f || X.Health < -X.MostHealth * 10.f
					|| (X.Health <= 0.f && X.Down <= 0.f && X.Fall <= 0.f && !X.bFinished))
				{
					Fail("racer_bad_health", "Racer " + std::to_string(X.Id) + " health=" + std::to_string(X.Health) + "/" + std::to_string(X.MostHealth) + " down=" + std::to_string(X.Down));
					break;
				}
			}

			// Countdown / stuck race detection
			const bool bPaused = RaceCtrl && RaceCtrl->IsStopped();
			if (Race->GetPhase() == ERacePhase::Count && !bPaused && !W->IsPaused())
			{
				RaceCountdownRealSec += RealDt;
				if (RaceCountdownRealSec > 20.0)
					Fail("race_stuck_countdown", "Race stuck in Count phase for >20s (clock=" + std::to_string(Clk) + ")");
			}
			else RaceCountdownRealSec = 0.0;

			if (Race->GetPhase() == ERacePhase::Race && !bPaused && Clk > ARaceDirector::MostSeconds + 30.f)
				Fail("race_never_ended", "Race stayed in Race phase past MostSeconds+30 (clock=" + std::to_string(Clk) + ")");

			// Growth bounds in race
			if (Race->Things.Num() > 500)
				Fail("race_things_leak", "Race->Things grew to " + std::to_string(Race->Things.Num()));
			if (Race->Feed.Num() > 200)
				Fail("race_feed_leak", "Race->Feed grew to " + std::to_string(Race->Feed.Num()));
		}

		// ---- comprehensive defense invariants run every single step
		void CheckInvariants(UWorld* W, float RealDt)
		{
			if (Race) { CheckRaceInvariants(W, RealDt); return; }
			if (!Game || !Car) return;

			// Track Bank (Clamantha) credit limit & savings
			double BankSavNow = 0.0;
			int32 BankCount = 0;
			for (const ATowerActor* T : Game->Towers)
			{
				if (T && T->Info && T->Info->Name == "Bank")
				{
					++BankCount;
					bEverHadBank = true;
					MaxCreditSeen = FMath::Max(MaxCreditSeen, FMath::RoundToInt(T->Stat("CreditMost")));
					if (const FTowerAct* Act = T->Character())
					{
						const float Sav = Act->Savings();
						if (!std::isfinite(Sav) || Sav < -0.01f || Sav > 1e8f)
							Fail("bad_bank_savings", "Bank vault savings=" + std::to_string(Sav));
						else BankSavNow += double(Sav);
					}
				}
			}

			// 1. XP, News & "never from nowhere" invariants
			if (!std::isfinite(Game->News.CarDamage) || Game->News.CarDamage < -0.01f || Game->News.CarDamage > 1e12f
				|| !std::isfinite(Game->News.TowerDamage) || Game->News.TowerDamage < -0.01f || Game->News.TowerDamage > 1e12f
				|| !std::isfinite(Game->News.ItemDamage) || Game->News.ItemDamage < -0.01f || Game->News.ItemDamage > 1e12f
				|| !std::isfinite(Game->News.TankLost) || Game->News.TankLost < -0.01f || Game->News.TankLost > 1e9f
				|| !std::isfinite(Game->News.CarLost) || Game->News.CarLost < -0.01f || Game->News.CarLost > 1e9f
				|| !std::isfinite(Game->News.XpEarned) || Game->News.XpEarned < -0.01f || Game->News.XpEarned > 1e10f)
				Fail("bad_news_numbers", "Negative, NaN or runaway round stats in News");

			if (Game->Xp > 100000000)
				Fail("runaway_xp", "Xp ran away to " + std::to_string(Game->Xp));
			if (!bEverHadBank && Game->Xp < 0)
				Fail("negative_xp", "Xp became negative (" + std::to_string(Game->Xp) + ") with no Bank tower ever built");
			if (bEverHadBank && Game->Xp < -MaxCreditSeen - 1)
				Fail("xp_below_credit_limit", "Xp=" + std::to_string(Game->Xp) + " below max Bank credit (-" + std::to_string(MaxCreditSeen) + ")");
			if (!bSkipDebtDecreaseCheck && PrevXp < 0 && Game->Xp < PrevXp)
				Fail("spent_while_in_debt", "Xp decreased while already negative: " + std::to_string(PrevXp) + " -> " + std::to_string(Game->Xp));
			bSkipDebtDecreaseCheck = false;

			// Check XP never appears from nowhere on a pure simulation step
			const double CurXpEarned = double(Game->News.XpEarned);
			if (!bSkipXpJumpCheck && Game->Xp > PrevXp)
			{
				const int32 DeltaXp = Game->Xp - PrevXp;
				const double EarnedDelta = std::max(0.0, CurXpEarned - PrevXpEarned);
				// Bank can pay out vault * interest (up to ~3x vault) on wave end or tower sell/knockout; also FullChest auto-Always can give XpNow()
				const double BankPayoutCap = (bEverHadBank ? (std::max(0.0, PrevBankSavingsSum - BankSavNow) * 3.5 + 500.0) : 0.0);
				const double FullAutoCap = (Game->Loot() && Game->Loot()->Always == EFullPrize::Xp) ? double(Game->Loot()->XpNow() + 500) : 0.0;
				const double MaxExplainable = EarnedDelta + BankPayoutCap + FullAutoCap + 5.0;
				if (double(DeltaXp) > MaxExplainable)
					Fail("xp_from_nowhere", "XP jumped by +" + std::to_string(DeltaXp) + " (from " + std::to_string(PrevXp) + " to " + std::to_string(Game->Xp)
						+ ") while News.XpEarned grew by " + std::to_string(int(EarnedDelta)) + " (bankCap=" + std::to_string(int(BankPayoutCap)) + ")");
			}
			PrevXp = Game->Xp;
			PrevXpEarned = CurXpEarned;
			PrevBankSavingsSum = BankSavNow;
			bSkipXpJumpCheck = false;

			if (!std::isfinite(Game->XpBank) || Game->XpBank < -0.01f || Game->XpBank > 1e8f)
				Fail("bad_xp_bank", "XpBank=" + std::to_string(Game->XpBank));

			// 2. Money (Profile garage points) invariants
			if (Profile)
			{
				const int32 CurPts = Profile->Points();
				const int32 CurLootPts = Game->Loot() ? Game->Loot()->Points : 0;
				const int32 CurStickers = Profile->Stickers();
				if (CurPts < 0 || CurPts > 100000000)
					Fail("negative_money", "Profile garage points invalid: " + std::to_string(CurPts));
				if (!bSkipPointsJumpCheck && CurPts > PrevPoints)
				{
					const int32 DeltaPts = CurPts - PrevPoints;
					const int32 LootDelta = std::max(0, CurLootPts - PrevLootPoints);
					const int32 StickerDelta = std::max(0, CurStickers - PrevStickers);
					// Dam finale rings/passengers can also pay small points in finale; allow up to 500 if Dam wave >= 30
					const int32 FinaleMargin = (MapName == "Dam" && Game->Wave() >= Game->WaveCount()) ? 500 : 0;
					const int32 MaxPts = LootDelta + StickerDelta * 1000 + FinaleMargin;
					if (DeltaPts > MaxPts)
						Fail("points_from_nowhere", "Profile points jumped by +" + std::to_string(DeltaPts) + " (" + std::to_string(PrevPoints) + " -> " + std::to_string(CurPts) + ") without payout");
				}
				PrevPoints = CurPts;
				PrevLootPoints = CurLootPts;
				PrevStickers = CurStickers;
				bSkipPointsJumpCheck = false;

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
			if (Game->TankHealth < -0.01f || Game->TankHealth > Game->TankMax + 1.f || Game->TankMax > 1e8f)
				Fail("impossible_tank_health", "TankHealth=" + std::to_string(Game->TankHealth) + " TankMax=" + std::to_string(Game->TankMax));
			if (Game->Health < -0.01f || Game->Health > Game->MaxHealth + 1.f || Game->MaxHealth > 1e8f)
				Fail("impossible_car_health", "CarHealth=" + std::to_string(Game->Health) + " MaxHealth=" + std::to_string(Game->MaxHealth));
			if (!Game->bEndlessHealth && !Game->IsOver() && (Game->TankHealth <= 0.f || Game->Health <= 0.f))
				Fail("alive_with_zero_health", "Round not over with TankHealth=" + std::to_string(Game->TankHealth) + " CarHealth=" + std::to_string(Game->Health) + " Phase=" + PhaseName(Game->GetPhase()));
			if (Game->GetPhase() == ERoundPhase::Won && Game->Wave() < Game->WaveCount())
				Fail("won_before_last_wave", "Phase=Won at wave " + std::to_string(Game->Wave()) + " < " + std::to_string(Game->WaveCount()));

			// 4. Pause / Picking / Countdown consistency + Chest positions!
			const ALootField* Loot = Game->Loot();
			if (Loot)
			{
				if (Game->IsPicking() != Loot->IsPicking())
					Fail("picking_flag_mismatch", "Game->IsPicking()=" + std::to_string(Game->IsPicking()) + " != Loot->IsPicking()=" + std::to_string(Loot->IsPicking()));
				if (Loot->IsPicking() && Loot->Asks().IsEmpty() && Loot->Offers().IsEmpty() && !Loot->IsFullChest())
					Fail("empty_loot_screen", "Loot->IsPicking() is true with both Asks and Offers empty");

				// Chest impossible-place check!
				for (const FChest& B : Loot->Chests())
				{
					if (!Finite3(B.At) || !std::isfinite(B.Floor) || !std::isfinite(B.Stay))
					{
						Fail("chest_nan", "Chest has NaN coordinates or timer");
						break;
					}
					if (!InMapBounds(B.At, DriveMap, 15000.0, 4000.0, 25000.0))
					{
						Fail("chest_impossible_place", "Chest out of map bounds at (" + std::to_string(int(B.At.X / 100)) + "m," + std::to_string(int(B.At.Y / 100)) + "m," + std::to_string(int(B.At.Z / 100)) + "m)");
						break;
					}
				}
				if (Loot->Chests().Num() > 150)
					Fail("chest_leak", "Active chests grew to " + std::to_string(Loot->Chests().Num()));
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
			if (!Finite3(CarLoc) || !SaneVel(BS.Velocity) || !Finite3(BS.AngularVelocity))
				Fail("car_nan", "Car NaN/runaway state at loc=(" + std::to_string(CarLoc.X) + "," + std::to_string(CarLoc.Y) + "," + std::to_string(CarLoc.Z) + ")");
			else if (!InMapBounds(CarLoc, DriveMap, 35000.0, 10000.0, 45000.0))
				Fail("car_out_of_bounds", "Car out of bounds at (" + std::to_string(int(CarLoc.X / 100)) + "m," + std::to_string(int(CarLoc.Y / 100)) + "m," + std::to_string(int(CarLoc.Z / 100)) + "m)");
			if (!std::isfinite(BS.Boost) || BS.Boost < -0.01f || BS.Boost > 1.05f)
				Fail("bad_boost", "Car boost out of range: " + std::to_string(BS.Boost));

			// 6. Tower invariants (including impossible place!)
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
				const FVector TLoc = T->GetActorLocation();
				if (!Finite3(TLoc))
					Fail("tower_nan_pos", ToUtf8(*T->Info->Name.ToString()) + " has NaN location");
				else if (!InMapBounds(TLoc, DriveMap, 10000.0, 4000.0, 15000.0))
					Fail("tower_impossible_place", ToUtf8(*T->Info->Name.ToString()) + " out of map bounds at (" + std::to_string(int(TLoc.X / 100)) + "m," + std::to_string(int(TLoc.Y / 100)) + "m," + std::to_string(int(TLoc.Z / 100)) + "m)");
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

			// 8. Surfer invariants (including map bounds!)
			double MinDistToTank = 1e18;
			if (Game->Surfers)
			{
				const FVector2f Tank = Game->Map().Tank;
				for (const FSurfer& S : Game->Surfers->Surfers)
				{
					if (S.bDead) continue;
					if (!S.Info) { Fail("surfer_null_info", "Alive surfer id " + std::to_string(S.Id) + " has null Info"); break; }
					if (!Finite3(S.Pos) || !SaneVel(S.Vel) || !std::isfinite(S.Health) || !std::isfinite(S.MaxHealth))
					{
						Fail("surfer_nan", ToUtf8(*S.Info->Name.ToString()) + " id=" + std::to_string(S.Id) + " mood=" + MoodName(S.Mood) + " has NaN/runaway state");
						break;
					}
					if (S.Health <= 0.f || S.MaxHealth <= 0.f || S.MaxHealth > 1e9f)
					{
						Fail("impossible_surfer_health", ToUtf8(*S.Info->Name.ToString()) + " alive with Health=" + std::to_string(S.Health) + "/" + std::to_string(S.MaxHealth));
						break;
					}
					if (!InMapBounds(S.Pos, DriveMap, 30000.0, 8000.0, 40000.0))
					{
						Fail("surfer_out_of_bounds", ToUtf8(*S.Info->Name.ToString()) + " id=" + std::to_string(S.Id) + " mood=" + MoodName(S.Mood)
							+ " pos=(" + std::to_string(int(S.Pos.X / 100)) + "m," + std::to_string(int(S.Pos.Y / 100)) + "m," + std::to_string(int(S.Pos.Z / 100)) + "m)");
						break;
					}
					if (!S.bOurs)
					{
						const double D = FVector2f::Distance(FVector2f(S.Pos.X, S.Pos.Y), Tank);
						if (D < MinDistToTank) MinDistToTank = D;
					}
				}
			}

			// 9. XP drops, Items & unbounded container growth checks
			if (Game->Drops.Num() > 4000)
				Fail("drops_leak", "XP Drops grew to " + std::to_string(Game->Drops.Num()));
			for (const FXpDrop& D : Game->Drops)
			{
				if (!Finite3(D.At) || !std::isfinite(D.Xp) || D.Xp < 0.f || D.Xp > 1e7f)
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
				if (IT->Flying.Num() > 150)
					Fail("items_flying_leak", "Items->Flying grew to " + std::to_string(IT->Flying.Num()));
			}
			if (Game->Effects && (Game->Effects->Shots.Num() > 5000 || Game->Effects->Rings.Num() > 3000))
				Fail("fx_leak", "Effects grew to Shots=" + std::to_string(Game->Effects->Shots.Num()) + " Rings=" + std::to_string(Game->Effects->Rings.Num()));
			if (Game->Tornadoes.Num() > 200 || Game->Waters.Num() > 200)
				Fail("hazard_leak", "Hazards grew to Tornadoes=" + std::to_string(Game->Tornadoes.Num()) + " Waters=" + std::to_string(Game->Waters.Num()));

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
				LastMinDistToTank = 1e18;
			}
			MaxWaveReached = FMath::Max(MaxWaveReached, Game->Wave());

			if (Game->GetPhase() == ERoundPhase::Fighting && !W->IsPaused())
			{
				WaveUnpausedSec += UnpausedDt;
				MaxWaveSec = std::max(MaxWaveSec, WaveUnpausedSec);

				const double TotalDmg = double(Game->News.CarDamage) + double(Game->News.TowerDamage) + double(Game->News.ItemDamage);
				const bool bCloserToTank = (MinDistToTank < LastMinDistToTank - 50.0);
				if (bCloserToTank) LastMinDistToTank = MinDistToTank;
				const bool bProgress = (Game->News.Kills != LastKills)
					|| (TotalDmg > LastTotalDamage + 0.1)
					|| (Game->News.TankLost > LastTankLost + 0.01)
					|| (Game->News.CarLost > LastCarLost + 0.01)
					|| (Game->News.TowerHit > 0.0 && Game->News.TowerHit != LastTowerHit)
					|| bCloserToTank;
				LastKills = Game->News.Kills;
				LastTotalDamage = TotalDmg;
				LastTankLost = Game->News.TankLost;
				LastCarLost = Game->News.CarLost;
				LastTowerHit = Game->News.TowerHit;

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
					if (WaveNoProgressSec > 120.0)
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
						Fail("wave_stalled", "Wave " + std::to_string(Game->Wave()) + " had 0 kills/damage/tank-approach for " + std::to_string(int(WaveNoProgressSec)) + "s with " + std::to_string(Alive) + " alive: [" + Sample + "]");
					}
				}
				else WaveNoProgressSec = 0.0;

				if (WaveUnpausedSec > 900.0 && WaveNoProgressSec > 30.0)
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

		void SettleProfile()
		{
			if (bProfileSettled || !Profile || !Game) return;
			bProfileSettled = true;
			Emit(MakeOp(TEXT("profile_finish")));
			const TArray<FName>& Parts = UProfile::Parts();
			for (int32 i = 0; i < 4; ++i)
			{
				TSharedRef<FJsonObject> B = MakeOp(TEXT("profile_buy"));
				B->SetStringField(TEXT("car"), CarName.ToString());
				B->SetStringField(TEXT("part"), Parts[RandInt(0, Parts.Num() - 1)].ToString());
				Emit(B);
			}
			for (const FName C : AllReadyCars())
			{
				if (Chance(0.25f))
				{
					TSharedRef<FJsonObject> B = MakeOp(TEXT("profile_buy_car"));
					B->SetStringField(TEXT("car"), C.ToString());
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

				GLastStep = sig_atomic_t(StepNum);
				GInStep = 1;
				alarm(20); // 20s single-step hang / endless-loop guard
				W->Step(FrameDt);
				alarm(0);
				GInStep = 0;
				++StepNum;
				TotalReal += FrameDt;
				if (FStage::bQuit) { StopReason = "quit"; break; }

				CheckInvariants(W, FrameDt);
				if (bStopOnFirst && !Findings.empty()) { StopReason = "finding"; break; }

				if (Race)
				{
					if (bRaceLeftEarly) { StopReason = "race_left"; break; }
					if (Race->GetPhase() == ERacePhase::Done)
					{
						VerifyProfileFileReadable("race_done");
						StopReason = Race->IsMissed() ? "race_missed" : "race_done";
						break;
					}
					if (Race->GetClock() >= SimLimit) { StopReason = "sim_limit"; break; }
				}
				else if (Game)
				{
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
			TotalSimSeconds = Game ? Game->News.RoundSeconds : (Race ? std::max(0.0, double(Race->GetClock())) : 0.0);

			return WriteResult(OutPath, StopReason, TotalReal, RealClock() - StartWall);
		}

		int WriteResult(const std::string& OutPath, const std::string& StopReason, double TotalReal, double WallSec)
		{
			const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
			Out->SetNumberField(TEXT("seed"), Seed);
			Out->SetStringField(TEXT("map"), MapName.ToString());
			Out->SetStringField(TEXT("difficulty"), Difficulty.ToString());
			Out->SetStringField(TEXT("mode"), Mode);
			Out->SetStringField(TEXT("habit"), Habit);
			Out->SetStringField(TEXT("car"), InitialCarName.ToString());
			Out->SetStringField(TEXT("driver"), InitialDriverName.ToString());
			if (CarName != InitialCarName) Out->SetStringField(TEXT("final_car"), CarName.ToString());
			if (DriverName != InitialDriverName) Out->SetStringField(TEXT("final_driver"), DriverName.ToString());
			Out->SetNumberField(TEXT("garage"), GarageStage);
			Out->SetBoolField(TEXT("allow_f1"), bAllowF1);
			Out->SetBoolField(TEXT("touched_f1"), bTouchedF1);
			FList TowerList;
			for (const FName K : PickedTowers) TowerList.Add(MakeShared<FJsonValueString>(K.ToString()));
			Out->SetArrayField(TEXT("towers"), TowerList);
			if (StartXp >= 0) Out->SetNumberField(TEXT("start_xp"), StartXp);

			Out->SetStringField(TEXT("result"), Findings.empty() ? FString(StopReason.c_str()) : FString(TEXT("bug")));
			Out->SetStringField(TEXT("stop"), FString(StopReason.c_str()));
			Out->SetNumberField(TEXT("steps"), double(StepNum));
			Out->SetNumberField(TEXT("round_seconds"), R2(TotalSimSeconds));
			Out->SetNumberField(TEXT("real_seconds"), R2(TotalReal));
			Out->SetNumberField(TEXT("wall_seconds"), R2(WallSec));
			Out->SetNumberField(TEXT("wave"), Game ? Game->Wave() : 0);
			Out->SetNumberField(TEXT("max_wave"), MaxWaveReached);
			Out->SetNumberField(TEXT("max_wave_seconds"), R2(MaxWaveSec));
			Out->SetNumberField(TEXT("xp"), Game ? Game->Xp : 0);
			Out->SetNumberField(TEXT("points"), Profile ? Profile->Points() : 0);
			Out->SetNumberField(TEXT("kills"), Game ? Game->News.Kills : 0);
			Out->SetNumberField(TEXT("towers_end"), Game ? Game->Towers.Num() : 0);
			Out->SetNumberField(TEXT("chests_opened"), (Game && Game->Loot()) ? Game->Loot()->Opened : 0);
			Out->SetNumberField(TEXT("saves_done"), SavesDone);
			Out->SetNumberField(TEXT("restarts_done"), RestartsDone);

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
				O->SetBoolField(TEXT("after_f1"), F.bAfterF1);
				FListJson.Add(MakeShared<FJsonValueObject>(O));
			}
			Out->SetArrayField(TEXT("findings"), FListJson);

			if (bRecord) Out->SetArrayField(TEXT("actions"), Recorded);

			return FFileHelper::SaveStringToFile(Written(Out), *FString(OutPath.c_str()), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? 0 : 1;
		}
	};

	/**
	 * Multi-map & multi-race chaotic journey inside ONE UGameInstance:
	 * Switches across all available defense maps and race tracks, quits mid-round and continues later,
	 * leaves races mid-race, changes cars/drivers/towers/settings/F1, and monitors UObject/delegate/RSS leaks!
	 */
	int PlayChaosJourney(const std::string& Repo, const std::string& MapsDir, const FJson& Job, int32 Seed, const std::string& ProfileDir, const std::string& OutPath, const std::string& TraceFile)
	{
		const double StartWall = RealClock();
		FRandomSession S;
		S.Job = Job;
		S.Seed = Seed;
		S.ProfileDir = ProfileDir;
		S.TraceFile = TraceFile;
		if (!TraceFile.empty()) S.TraceOut.open(TraceFile, std::ios::out | std::ios::trunc);

		SeedRandom(uint64(Seed) * 2654435761u + 1);
		S.Rng.seed(uint64(Seed) * 0x9E3779B97F4A7C15ULL ^ 0x517cc1b727220a95ULL);
		S.PickSetup();

		// Collect available defense maps and race tracks from Job["maps"]
		std::vector<std::string> DefMaps, RaceTracks;
		for (const auto& X : Parts(Job, TEXT("maps")))
		{
			const std::string Name = ToUtf8(*X->AsString());
			if (FCachedMap* CM = LoadCachedMap(MapsDir, Name))
			{
				if (CM->bRace) RaceTracks.push_back(Name);
				else DefMaps.push_back(Name);
			}
		}
		if (DefMaps.empty() && RaceTracks.empty())
		{
			S.Fail("no_maps", "Session job had no loadable maps");
			return S.WriteResult(OutPath, "no_maps", 0.0, RealClock() - StartWall);
		}

		// Create ONE persistent UGameInstance for the entire multi-map/race journey
		const FString BaseSwitches = FString::Printf(TEXT(" -RoundTest=idle -RoundTag=random -ProfileDir=\"%s\" -DataDir=\"%s/data\""),
			*FString(ProfileDir.c_str()), *FString(Repo.c_str()));
		FCommandLine::Set(BaseSwitches);
		UGameInstance* GI = NewObject<UGameInstance>();
		GI->Player_ = NewObject<ULocalPlayer>(GI);
		for (UClass* C : AllClasses_())
			if (C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(GI))
				GI->Sub_(C);

		const int32 Segments = FMath::Clamp(int32(Num(Job, TEXT("segments"), 8)), 1, 60);
		const double SegSimSec = Num(Job, TEXT("segment_seconds"), 180.0);
		const float FrameDt = S.StepsPerFrame * 0.008333f;
		double TotalReal = 0.0;
		double TotalSim = 0.0;
		std::string SavedRoundMap;
		UWorld* CurW = nullptr;

		// Baseline leak counters (captured after segment 2 warm-up!)
		bool bHaveBase = false;
		FGlobalCounts BaseG;
		FMemStats BaseMem;
		int32 SegmentsDone = 0;

		for (int32 Seg = 0; Seg < Segments && S.Findings.empty() && (RealClock() - StartWall) < S.RealLimit; ++Seg)
		{
			// Pick next world: when a defense round is waiting, either visit a race (leaving/finishing it) or return to continue!
			// Starting a brand-new defense map intentionally abandons/cashes in the waiting round, just like the game menu.
			bool bContinueSaved = false;
			std::string NextMap;
			if (!SavedRoundMap.empty())
			{
				if (Seg == Segments - 1 || RaceTracks.empty() || S.Chance(0.55f))
				{
					NextMap = SavedRoundMap;
					bContinueSaved = true;
					SavedRoundMap.clear();
				}
				else if (S.Chance(0.80f))
				{
					NextMap = RaceTracks[S.RandInt(0, int32(RaceTracks.size()) - 1)];
				}
				else
				{
					if (S.Profile && FRoundSave::Get().Has(*S.Profile)) FRoundSave::Get().CashIn(*S.Profile);
					SavedRoundMap.clear();
					NextMap = DefMaps[S.RandInt(0, int32(DefMaps.size()) - 1)];
				}
			}
			else if (!RaceTracks.empty() && (DefMaps.empty() || S.Chance(0.42f)))
			{
				NextMap = RaceTracks[S.RandInt(0, int32(RaceTracks.size()) - 1)];
			}
			else
			{
				NextMap = DefMaps[S.RandInt(0, int32(DefMaps.size()) - 1)];
			}

			FCachedMap* CM = LoadCachedMap(MapsDir, NextMap);
			if (!CM) continue;

			if (CurW)
			{
				TearDownWorld(GI, CurW, CM->Name);
				CurW = nullptr;

				// Check leak invariants right after GC!
				const FGlobalCounts NowG = ReadGlobals();
				const FMemStats NowMem = ReadMem();
				if (!bHaveBase && Seg >= 2)
				{
					bHaveBase = true;
					BaseG = NowG;
					BaseMem = NowMem;
				}
				else if (bHaveBase)
				{
					const int64 DelGrowth = int64(NowG.CoreTickers + NowG.PreLoad + NowG.PostLoad + NowG.WorldCleanup + NowG.WorldTickStart + NowG.WorldInitActors + NowG.PreGC + NowG.PostGC + NowG.BeginFrame)
						- int64(BaseG.CoreTickers + BaseG.PreLoad + BaseG.PostLoad + BaseG.WorldCleanup + BaseG.WorldTickStart + BaseG.WorldInitActors + BaseG.PreGC + BaseG.PostGC + BaseG.BeginFrame);
					if (DelGrowth > 16)
						S.Fail("delegate_leak", "Global delegates/tickers grew by +" + std::to_string(DelGrowth) + " across " + std::to_string(Seg) + " map/race transitions");
					const int64 ObjGrowth = int64(NowG.UObjects) - int64(BaseG.UObjects);
					if (ObjGrowth > 4000)
						S.Fail("uobject_leak", "GAllObjects_ grew by +" + std::to_string(ObjGrowth) + " post-GC across " + std::to_string(Seg) + " map/race transitions");
					if (NowG.Stripped > 200 || NowG.PluggedExits > 200 || NowG.DrainCurrents > 200 || NowG.DrainToys > 200)
						S.Fail("static_container_leak", "Static container leaked across transitions (Stripped=" + std::to_string(NowG.Stripped) + " Plugged=" + std::to_string(NowG.PluggedExits) + " Drain=" + std::to_string(NowG.DrainCurrents) + ")");
					if (BaseMem.RssKb > 0 && NowMem.RssKb - BaseMem.RssKb > 512 * 1024) // > 512 MB RSS growth after warm-up
						S.Fail("rss_leak", "VmRSS grew by +" + std::to_string((NowMem.RssKb - BaseMem.RssKb) / 1024) + " MB across " + std::to_string(Seg) + " transitions");
				}
				if (!S.Findings.empty()) break;
			}

			// Pick fresh car/driver/difficulty/mode for this segment (unless continuing saved round!)
			const TArray<FName> Cars = AllReadyCars();
			const TArray<FName> Drivers = AllDrivers();
			const TArray<FName> ReadyTowers = AllReadyTowers();
			static const FName Diffs[] = { "Easy", "Medium", "Hard" };
			S.MapName = FName(*CM->Name);
			if (!bContinueSaved)
			{
				if (!CM->bRace && S.Profile && FRoundSave::Get().Has(*S.Profile))
					FRoundSave::Get().CashIn(*S.Profile);
				S.CarName = Cars[S.RandInt(0, Cars.Num() - 1)];
				S.DriverName = Drivers[S.RandInt(0, Drivers.Num() - 1)];
				S.Difficulty = Diffs[S.RandInt(0, 2)];
				S.GarageStage = S.RandInt(0, 2);
				S.Mode = CM->bRace ? TEXT("race") : (S.Chance(0.28f) ? TEXT("endless") : (S.Chance(0.25f) ? TEXT("own_waves") : TEXT("normal")));
				S.PickedTowers.Reset();
				TArray<FName> Pool = ReadyTowers;
				for (int32 i = Pool.Num() - 1; i > 0; --i) std::swap(Pool[i], Pool[S.RandInt(0, i)]);
				const int32 Want = FMath::Min(Pool.Num(), S.RandInt(4, 8));
				for (int32 i = 0; i < Want; ++i) S.PickedTowers.Add(Pool[i]);
			}

			TSharedRef<FJsonObject> SwAct = S.MakeOp(TEXT("switch_world"));
			SwAct->SetStringField(TEXT("map"), CM->Name);
			SwAct->SetBoolField(TEXT("race"), CM->bRace);
			SwAct->SetBoolField(TEXT("continue"), bContinueSaved);
			SwAct->SetStringField(TEXT("car"), S.CarName.ToString());
			SwAct->SetStringField(TEXT("driver"), S.DriverName.ToString());
			S.RecordAction(SwAct);

			const FString Switches = CM->bRace
				? FString::Printf(TEXT(" -ProfileDir=\"%s\""), *FString(ProfileDir.c_str()))
				: FString::Printf(TEXT(" -RoundTest=idle -RoundTag=random -ProfileDir=\"%s\""), *FString(ProfileDir.c_str()));
			CurW = OpenMapInGameInstance(GI, Repo, *CM, Switches, uint64(Seed) * 131u + uint64(Seg) + 1u);
			if (!S.BindWorld(CurW, Seg == 0))
			{
				S.Fail("open_world_failed", "Failed to bind world for " + NextMap);
				break;
			}

			if (bContinueSaved && S.Game && S.Profile)
			{
				FRoundSave& RS = FRoundSave::Get();
				RS.bRead = false;
				RS.Held.Reset();
				if (!RS.Has(*S.Profile))
					S.Fail("session_continue_missing", "Saved round on " + NextMap + " disappeared after visiting another map/race");
				else if (!RS.Load(*S.Game, *S.Profile))
					S.Fail("session_continue_failed", "FRoundSave::Load failed when returning to " + NextMap);
				S.Car->bAutoDrive = true;
				S.LastWaveSeen = S.Game->Wave();
				S.LastSurferClock = S.Game->Crowd() ? S.Game->Crowd()->Clock() : 0.0;
				S.SyncAccounting();
			}

			// Play this segment
			const double SegWallStart = RealClock();
			const double SegStartSim = S.Game ? S.Game->News.RoundSeconds : 0.0;
			const bool bLeaveRaceMidway = CM->bRace && S.Chance(0.50f);
			const double LeaveRaceAt = bLeaveRaceMidway ? S.RandFloat(4.f, 45.f) : 1e9;
			S.bRaceLeftEarly = false;
			S.NextDriveAt = 0.0;
			S.NextActionAt = 0.0;
			S.bEnteredEndless = S.Game && S.Game->IsEndless();
			S.bProfileSettled = false;

			while (!FStage::bQuit && S.Findings.empty())
			{
				S.DecideRandom(CurW->RealTimeSeconds);
				GLastStep = sig_atomic_t(S.StepNum);
				GInStep = 1;
				alarm(20);
				CurW->Step(FrameDt);
				alarm(0);
				GInStep = 0;
				++S.StepNum;
				TotalReal += FrameDt;

				S.CheckInvariants(CurW, FrameDt);
				if (!S.Findings.empty()) break;

				if (S.Race)
				{
					if (S.Race->GetPhase() == ERacePhase::Done)
					{
						S.VerifyProfileFileReadable("session_race_done");
						break;
					}
					if (S.Race->GetClock() >= LeaveRaceAt || S.Race->GetClock() >= SegSimSec)
					{
						S.Emit(S.MakeOp(TEXT("race_leave")));
						break;
					}
				}
				else if (S.Game)
				{
					const double SegElapsed = S.Game->News.RoundSeconds - SegStartSim;
					if (S.Game->IsOver() || SegElapsed >= SegSimSec)
					{
						if (!S.Game->IsOver() && S.Profile && S.Game->Wave() >= 1 && SavedRoundMap.empty() && S.Chance(0.65f))
						{
							// Save & quit mid-round so we can visit a race/map and come back to continue!
							if (FRoundSave::CanKeep(*S.Game))
							{
								FRoundSave::Get().Keep(*S.Game, *S.Profile);
								FRoundSave::Get().Finish();
								FRoundSave::Get().Leave();
								if (!FRoundSave::Get().bUnsaved && FRoundSave::Get().Has(*S.Profile) && FRoundSave::Get().Word(TEXT("map")) == S.Game->MapName())
									SavedRoundMap = NextMap;
							}
							else if (FRoundSave::Get().Has(*S.Profile) && (FRoundSave::Get().IsOf(*S.Game) || FRoundSave::Get().Word(TEXT("map")) == S.Game->MapName()))
							{
								FRoundSave::Get().FlushCheckpoint(*S.Profile);
								FRoundSave::Get().Leave();
								SavedRoundMap = NextMap;
							}
						}
						else if (S.Game->IsOver())
						{
							S.SettleProfile();
						}
						break;
					}
				}
				if (RealClock() - SegWallStart > std::max(15.0, S.RealLimit / std::max(1, Segments))) break;
				if (RealClock() - StartWall > S.RealLimit) break;
			}

			TotalSim += S.Game ? std::max(0.0, S.Game->News.RoundSeconds - SegStartSim)
				: (S.Race ? std::max(0.0, double(S.Race->GetClock())) : 0.0);
			++SegmentsDone;
		}

		if (CurW) TearDownWorld(GI, CurW, TEXT("End"));
		if (S.TraceOut.is_open()) S.TraceOut.close();

		S.MapName = FName("Session");
		S.Mode = TEXT("session");
		S.TotalSimSeconds = TotalSim;
		S.Counts["segments"] = SegmentsDone;
		return S.WriteResult(OutPath, S.Findings.empty() ? "session_done" : "finding", TotalReal, RealClock() - StartWall);
	}
}

/** play random <repo> <maps folder> <job file> <out folder>: forks isolated children per seed. */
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

	const FString Mode = Text(Job, TEXT("mode"));
	const bool bSession = (Mode == TEXT("session"));
	const FString Map = Text(Job, TEXT("map"));

	if (!bSession)
	{
		if (!FStage::LoadMap(Maps, Map))
		{
			std::fprintf(stderr, "the solid ground of %s isn't in %s\n", ToUtf8(*Map).c_str(), Maps.c_str());
			return 2;
		}
	}
	else
	{
		// Preload all listed maps in parent so children share geometry + BVH via copy-on-write!
		for (const auto& X : Parts(Job, TEXT("maps")))
			LoadCachedMap(Maps, ToUtf8(*X->AsString()));
	}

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
				InstallWatchdogSignals();
				const std::string ChildDir = Work + std::to_string(Seed);
				FHarnessFiles::Saved = ChildDir + "/saved/";
				std::filesystem::create_directories(FHarnessFiles::Saved);
				const std::string ProfDir = ChildDir + "/profile";
				std::filesystem::create_directories(ProfDir);
				const std::string OutFile = Out + "/" + std::to_string(Seed) + ".json";
				const std::string Trace = bRecord ? (Out + "/trace-" + std::to_string(Seed) + ".jsonl") : std::string();

				int Code = 0;
				if (bSession)
				{
					Code = PlayChaosJourney(Repo, Maps, Job, Seed, ProfDir, OutFile, Trace);
				}
				else
				{
					const bool bRaceMap = FStage::MapInfo().GetBoolField(TEXT("race"));
					const FString Switches = bRaceMap
						? FString::Printf(TEXT(" -ProfileDir=\"%s\" "), *FString(ProfDir.c_str())) + Text(Job, TEXT("switches"))
						: FString::Printf(TEXT(" -RoundTest=idle -RoundTag=random -ProfileDir=\"%s\" "), *FString(ProfDir.c_str())) + Text(Job, TEXT("switches"));
					FStage::Open(Switches, uint64(Seed));
					FRandomSession Session;
					Session.Job = Job;
					Session.Seed = Seed;
					Session.ProfileDir = ProfDir;
					Session.TraceFile = Trace;
					Code = Session.Play(OutFile);
				}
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
			const std::string Kind = (Sig == SIGALRM) ? "endless_loop" : "crash";
			const std::string Why = (Sig == SIGALRM)
				? "single simulation step hung >20s (SIGALRM watchdog)"
				: (Sig ? ("terminated by signal " + std::to_string(Sig)) : ("terminated by exit code " + std::to_string(Code)));
			std::ofstream F(Out + "/" + std::to_string(Seed) + ".json");
			F << "{\"seed\":" << Seed
			  << ",\"map\":\"" << ToUtf8(*(bSession ? FString(TEXT("Session")) : Map)) << "\""
			  << ",\"difficulty\":\"" << ToUtf8(*Text(Job, TEXT("difficulty"))) << "\""
			  << ",\"mode\":\"" << ToUtf8(*Mode) << "\""
			  << ",\"result\":\"" << (Sig == SIGALRM ? "hung" : "crashed") << "\""
			  << ",\"signal\":" << Sig
			  << ",\"exit_code\":" << Code
			  << ",\"findings\":[{\"kind\":\"" << Kind << "\",\"detail\":\"" << Why
			  << "\",\"step\":-1,\"wave\":-1,\"round_seconds\":0,\"real_seconds\":0}]}";
		}
		std::printf("%d %s\n", Seed, bFine ? "ok" : "crashed");
		std::fflush(stdout);
	}

	std::error_code E;
	std::filesystem::remove_all(Work, E);
	return Bad ? 1 : 0;
}
