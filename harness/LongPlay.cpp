// Long Play harness runner:
//   1. long-endless   : continuous Endless mode in one go (samples every 5 min of game time)
//   2. long-rounds    : round-after-round across all 8 defense maps, 3 difficulties, rotating
//                       cars & drivers, with SaltRush and PipeDream races in between, inside
//                       ONE single start of the program (one UGameInstance).
//   3. long-precision : fast float-clock precision & freeze check at 60 / 120 / 240 Hz
//                       across 0 h, 10 h, 18.2 h (65536 s), 30.0 h (108000 s),
//                       36.4 h (131072 s), and 72.8 h (262144 s).
//
// Compiled with -fno-access-control so it can observe internal game state without modifying Game/.
#include "Stage.h"
#include "Arsenal.h"
#include "Birds.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "CarModels.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "Dom/JsonObject.h"
#include "DrainFlood.h"
#include "DriveGameMode.h"
#include "Endless.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "FxField.h"
#include "GameData.h"
#include "GameFramework/PlayerController.h"
#include "Items.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Misc/FileHelper.h"
#include "NewCars.h"
#include "PlayLog.h"
#include "Profile.h"
#include "PuffField.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceTest.h"
#include "RaceTrack.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundTest.h"
#include "SaveWriter.h"
#include "Sea.h"
#include "Serialization/JsonSerializer.h"
#include "SoundBoard.h"
#include "Surprises.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "WeaponAct.h"
#include "WeaponAlienAbduction.h"
#include "WeaponKraken.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponShow.h"
#include "WeaponStormGrid.h"
#include "WeaponTells.h"
#include "Wildlife.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#if defined(__APPLE__)
#include <mach/mach.h>
#else
#include <malloc.h>
#endif
#include <map>
#include <memory>
#include <string>
#include <unordered_set>
#include <vector>

void AllGameClasses();

namespace
{
	double WallClock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

	std::string SavedFolder(const char* Fallback)
	{
		const char* Env = std::getenv("HARNESS_SAVED");
		std::string Dir = (Env && *Env) ? Env : Fallback;
		if (!Dir.empty() && Dir.back() != '/') Dir += '/';
		return Dir;
	}

	struct FMemStats
	{
		int64 RssKb = 0;
		int64 HeapKb = 0;
		int64 MmapKb = 0;
	};

	FMemStats ReadMem()
	{
		FMemStats M;
#if defined(__APPLE__)
		mach_task_basic_info_data_t Info{};
		mach_msg_type_number_t Count = MACH_TASK_BASIC_INFO_COUNT;
		if (task_info(mach_task_self(), MACH_TASK_BASIC_INFO, reinterpret_cast<task_info_t>(&Info), &Count) == KERN_SUCCESS)
			M.RssKb = int64(Info.resident_size / 1024);
#else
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
		const struct mallinfo2 MI = mallinfo2();
		M.HeapKb = int64(MI.uordblks / 1024);
		M.MmapKb = int64(MI.hblkhd / 1024);
#endif
		return M;
	}

	std::string JsonEscape(const std::string& S)
	{
		std::string Out;
		Out.reserve(S.size() + 8);
		for (char c : S)
		{
			if (c == '"') Out += "\\\"";
			else if (c == '\\') Out += "\\\\";
			else if (c == '\n') Out += "\\n";
			else if (c == '\r') Out += "\\r";
			else if (c == '\t') Out += "\\t";
			else Out += c;
		}
		return Out;
	}

	// ---- Multi-map cache for single-process long-rounds (avoids re-reading .bin files or leaking ground UStaticMesh stubs)
	struct FCachedMap
	{
		FString Name;
		FGround Ground;
		TSharedPtr<FJsonObject> Info;
		std::vector<FBox> PieceBox;
		std::vector<UStaticMesh*> PieceMeshes;
		UStaticMesh* SpanMesh = nullptr;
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
		if (CM->Info->GetBoolField(TEXT("race")))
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

	/** Unreal-equivalent level teardown: keeps UGameInstance alive, tears down OldW cleanly. */
	void TearDownWorld(UGameInstance* Game, UWorld* OldW, const FString& NextMap)
	{
		if (!OldW) return;
		FCoreUObjectDelegates::PreLoadMap.Broadcast(NextMap);
		OldW->bIsTearingDown = true;
		FWorldDelegates::OnWorldBeginTearDown.Broadcast(OldW);

		// EndPlay on every actor & component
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
			// Simulate Unreal freeing heap buffers of GC'd actors (harness intentionally never calls delete on UObjects)
			if (ACrowd* Cr = Cast<ACrowd>(A)) { Cr->Grid = FWalkGrid(); Cr->Surfers.Empty(); }
			else if (ASea* Sea = Cast<ASea>(A))
			{
				if (Sea->FloorMap) Sea->FloorMap->bGarbage_ = true;
				if (Sea->RippleMap) Sea->RippleMap->bGarbage_ = true;
				Sea->FloorMap = nullptr; Sea->RippleMap = nullptr;
			}
			else if (ARoundGame* RG = Cast<ARoundGame>(A)) { RG->Waves.Empty(); RG->Queue.Empty(); RG->Drops.Empty(); RG->MainRoads.Empty(); }
			else if (AFxField* Fx = Cast<AFxField>(A)) { Fx->Shots.Empty(); Fx->Rings.Empty(); Fx->Warnings.Empty(); }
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

		// Mark all UObjects outered to OldW as garbage and sweep GAllObjects_ (simulating Unreal GC)
		FCoreUObjectDelegates::GetPreGarbageCollectDelegate().Broadcast();
		for (UObject* O : GAllObjects_)
		{
			if (O && !O->bGarbage_ && OwnedByWorld(O, OldW)) O->bGarbage_ = true;
		}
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
		const bool bRace = CM.Info->GetBoolField(TEXT("race"));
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

	int CountNanSurfers(const ACrowd* C)
	{
		if (!C) return 0;
		int N = 0;
		for (const FSurfer& S : C->Surfers)
		{
			if (S.bDead) continue;
			if (!std::isfinite(S.Pos.X) || !std::isfinite(S.Pos.Y) || !std::isfinite(S.Pos.Z) || !std::isfinite(S.Health) || !std::isfinite(S.MaxHealth)) ++N;
		}
		return N;
	}

	struct FGlobalCounts
	{
		size_t UObjects = 0;
		size_t CoreTickers = 0;
		size_t PreLoad = 0, PostLoad = 0, WorldCleanup = 0, WorldTickStart = 0, WorldInitActors = 0, PreGC = 0, PostGC = 0, BeginFrame = 0;
		int32 Stripped = 0, PluggedExits = 0, PluggedSent = 0, DrainCurrents = 0, DrainToys = 0, SoundStep = 0;
		int32 BigWaveTaken = 0, SoundExtra = 0, FindsBlessings = 0;
		bool bSecondPlace = false, bMoonOn = false, bDropNow = false, bBigWaveOn = false, bFindsHush = false, bSoundOwnEnd = false, bSoundBossEarly = false;
		double CarSafeUntil = -1.0, DamFloodZ = -1e9;
		float SoundHush = 1.f;
		std::string WeaponTells;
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
		G.bBigWaveOn = FBigWaveShow::bOn;
		G.BigWaveTaken = FBigWaveShow::Taken.Num();
		G.SoundExtra = USoundBoard::Extra.Num();
		G.SoundHush = USoundBoard::Hush;
		G.bSoundOwnEnd = USoundBoard::bOwnEnd;
		G.bSoundBossEarly = USoundBoard::bBossEarly;
		G.bFindsHush = AFinds::bHush;
		G.FindsBlessings = AFinds::Blessings.Num();
		G.DamFloodZ = ADamFinale::FloodZ;
		G.WeaponTells = ToUtf8(*FWeaponTells::Left());
		G.bSecondPlace = FSecondPlace::Now.IsSet();
		G.bMoonOn = FMoonTime::Until > 0.0;
		G.bDropNow = FTheDrop::bNow;
		G.CarSafeUntil = FCarSafe::Until;
		return G;
	}

	void PickOpenChest(ARoundGame* Game)
	{
		if (!Game || !Game->Chests || !Game->Chests->IsPicking()) return;
		if (Game->Chests->Asks().Num()) Game->Chests->Answer(Game->Chests->Asks()[0]);
		if (!Game->Chests->IsPicking()) return;
		if (Game->Chests->Offers().Num()) Game->Chests->Take(0);
		else if (Game->Chests->IsFullChest()) Game->Chests->TakeFull(EFullPrize::Repair);
		else Game->Chests->Close();
	}

	/** Gives the car 4 long-running weapons (fits WeaponSlots without eviction) including Wall of Sound, Juggling Act, SharkPack, and a rotating merge weapon. */
	void SeedRichLoadout(ARoundGame* Game, int32 Variant = 0)
	{
		if (!Game || !Game->Weapons) return;
		AArsenal* A = Game->Weapons;
		const FName Merges[] = { "StormGrid", "AlienAbduction", "FireTornado", "MeteorShower", "DanceFloor", "GhostArmy", "Kraken", "Tsunami", "CrabBombers", "FlamingoBlender", "SlipAndSlide" };
		const FName Weapons[] = { "LoudSpeakers", "GiantOctopus", "SharkPack", Merges[Variant % UE_ARRAY_COUNT(Merges)] };
		for (FName W : Weapons)
		{
			A->Load.Give(W, 6); // 6 = max level + mini-evolution where available
			A->Welcome(W);
		}
		const FName Effects[] = { "Magnet", "Turbo", "Armor" };
		for (FName E : Effects) A->Load.Give(E, 3);
		A->Refresh();
	}
}

// ============================================================================
// TEST 1: CONTINUOUS ENDLESS MODE IN ONE GO
// ============================================================================
int PlayLongEndless(const std::string& Repo, const std::string& Maps, const std::string& OutFile, double Hours, double Fps)
{
	const double TStart = WallClock();
	FHarnessFiles::Saved = SavedFolder("saved/long-endless");
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, TEXT("Coast"))) { std::fprintf(stderr, "long-endless: failed to load Coast\n"); return 1; }

	UWorld* W = FStage::Open(TEXT("-RoundTest=mixed -Waves=Normal -Seed=1 -PlayLog"), 1);
	const ARoundController* RC = Cast<ARoundController>(W->GetFirstPlayerController());
	ARoundGame* Game = RC ? RC->GetRound() : nullptr;
	ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0));
	for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();
	AWildlife* Wild = nullptr;
	ABirds* Birds = nullptr;
	for (TActorIterator<AWildlife> It(W); It; ++It) Wild = *It;
	for (TActorIterator<ABirds> It(W); It; ++It) Birds = *It;
	if (!Game || !Car) { std::fprintf(stderr, "long-endless: missing RoundGame or Car\n"); return 1; }

	// Configure rich tower roster & endless mode
	Game->RoundSeed = 1;
	Game->Restart();
	ARoundTest* Bot = W->SpawnActor<ARoundTest>();
	Bot->bGuest = true;
	Bot->Begin(TEXT("mixed"));
	Bot->Round = Game;
	Bot->Car = Car;
	Bot->Index = 0;
	Bot->StartRound();
	// Must be set AFTER Bot->StartRound() because StartRound() resets bEndlessHealth = false.
	Game->bEndlessHealth = true;
	if (!Wild) for (TActorIterator<AWildlife> It(W); It; ++It) Wild = *It;
	if (!Birds) for (TActorIterator<ABirds> It(W); It; ++It) Birds = *It;

	SeedRichLoadout(Game, 0);

	const FName TowerKinds[] = { "WaterCannon", "Bank", "LifeguardPost", "HermitCrab", "ShirtCannon", "Signpost", "Glare", "Gurgle", "Phony", "Topps", "RampTower" };
	for (FName K : TowerKinds)
		if (FGameData::Get().Tower(K) && !Game->Kinds.Contains(K)) Game->Kinds.Add(K);

	const double TargetSec = Hours * 3600.0;
	const float Dt = float(1.0 / Fps);
	const double SampleEvery = 300.0; // every 5 minutes of game time

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) { std::fprintf(stderr, "long-endless: cannot open %s\n", OutFile.c_str()); return 1; }

	double NextSample = 0.0;
	double NextAction = 10.0;
	double NextHourPrint = 3600.0;
	double NextSellRebuild = 1800.0;
	int64 TotalSteps = 0;
	int64 WinSteps = 0;
	double WinStepUsSum = 0.0;
	double WinStepUsMax = 0.0;
	double ExactGameSec = 0.0;
	int32 PrevWallShots = 0;
	int32 PrevWallHits = 0;
	int32 EndlessEnteredAtWave = 0;
	int32 Anomalies = 0;
	int32 LastWaveSeen = 0;
	bool bLoggedWave150 = false;

	auto WriteSample = [&](const char* Tag)
	{
		const FMemStats Mem = ReadMem();
		const FGlobalCounts G = ReadGlobals();
		const ACrowd* C = Game->Crowd();
		const AArsenal* A = Game->Weapons;
		const AFxField* Fx = Game->Effects;
		const ALootField* Loot = Game->Chests;
		const ABuggyPawn* Buggy = Game->Buggy;
		const UPlayLog* PL = UPlayLog::Get(Game);
		if (!Wild) for (TActorIterator<AWildlife> It(W); It; ++It) Wild = *It;
		if (!Birds) for (TActorIterator<ABirds> It(W); It; ++It) Birds = *It;

		const double AvgUs = WinSteps > 0 ? WinStepUsSum / double(WinSteps) : 0.0;
		const double CrowdClock = C ? C->Clock() : 0.0;
		const double RoundDrift = double(Game->News.RoundSeconds) - ExactGameSec;
		const int32 WallShots = A ? A->Shots.FindRef("LoudSpeakers") : 0;
		const int32 WallHits = A ? A->Hits.FindRef("LoudSpeakers") : 0;
		const int32 WallHitsDelta = WallHits - PrevWallHits;
		const int32 WallShotsDelta = WallShots - PrevWallShots;
		PrevWallShots = WallShots;
		PrevWallHits = WallHits;

		const float Tower0Clock = Game->Towers.Num() && Game->Towers[0] ? Game->Towers[0]->Clock : 0.f;
		const float FxClock = Fx ? Fx->Clock : 0.f;
		const float ArtClock = A ? A->ArtClock : 0.f;
		const float SharkTurn = A ? A->SharkTurn : 0.f;
		const float WildTime = Wild ? Wild->Time : -1.f;
		const float BirdsTime = Birds ? Birds->Time : -1.f;
		const float CamClock = Buggy ? Buggy->CamClock : 0.f;
		const int32 NanCount = CountNanSurfers(C);
		if (NanCount > 0 || Game->Xp < 0 || !std::isfinite(Game->News.RoundSeconds) || !std::isfinite(Game->News.XpEarned)) ++Anomalies;

		int32 PuffCount = 0;
		for (TActorIterator<AActor> It(W); It; ++It)
		{
			TArray<UPuffField*> PFs;
			It->GetComponents(PFs);
			for (UPuffField* PF : PFs) PuffCount += PF->Shown;
		}

		Out << "{"
			<< "\"tag\":\"" << Tag << "\""
			<< ",\"game_s\":" << ExactGameSec
			<< ",\"world_s\":" << W->TimeSeconds
			<< ",\"crowd_s\":" << CrowdClock
			<< ",\"news_round_s\":" << double(Game->News.RoundSeconds)
			<< ",\"round_drift_s\":" << RoundDrift
			<< ",\"news_wave_s\":" << double(Game->News.WaveSeconds)
			<< ",\"wall_s\":" << (WallClock() - TStart)
			<< ",\"steps\":" << TotalSteps
			<< ",\"us_avg\":" << AvgUs
			<< ",\"us_max\":" << WinStepUsMax
			<< ",\"rss_kb\":" << Mem.RssKb
			<< ",\"heap_kb\":" << Mem.HeapKb
			<< ",\"mmap_kb\":" << Mem.MmapKb
			<< ",\"uobjects\":" << G.UObjects
			<< ",\"actors\":" << W->Actors_.size()
			<< ",\"ticks\":" << W->Ticks_.size()
			<< ",\"timers\":" << W->Timers_.L.size()
			<< ",\"core_tickers\":" << G.CoreTickers
			<< ",\"wave\":" << Game->Wave()
			<< ",\"phase\":" << int32(Game->Phase)
			<< ",\"endless\":" << (Game->bEndless ? 1 : 0)
			<< ",\"surfers_alive\":" << (C ? C->Alive() : 0)
			<< ",\"surfers_arr\":" << (C ? C->Surfers.Num() : 0)
			<< ",\"next_id\":" << (C ? C->NextId : 0)
			<< ",\"towers\":" << Game->Towers.Num()
			<< ",\"drops\":" << Game->Drops.Num()
			<< ",\"queue\":" << Game->Queue.Num()
			<< ",\"waves_arr\":" << Game->Waves.Num()
			<< ",\"main_roads\":" << Game->MainRoads.Num()
			<< ",\"fx_shots\":" << (Fx ? Fx->Shots.Num() : 0)
			<< ",\"fx_rings\":" << (Fx ? Fx->Rings.Num() : 0)
			<< ",\"puffs\":" << PuffCount
			<< ",\"loot_picks\":" << (Loot ? Loot->Picks.Num() : 0)
			<< ",\"buggy_troubles\":" << (Buggy ? Buggy->Troubles.Num() : 0)
			<< ",\"buggy_safe\":" << (Buggy ? Buggy->Safe.Num() : 0)
			<< ",\"arsenal_wait\":" << (A ? A->Waiting.Num() : 0)
			<< ",\"stripped\":" << G.Stripped
			<< ",\"plugged_exits\":" << G.PluggedExits
			<< ",\"plugged_sent\":" << G.PluggedSent
			<< ",\"newer_robbed\":" << (C ? C->Newer.Robbed.Num() : 0)
			<< ",\"playlog_spots\":" << (PL ? PL->Spots.Num() : 0)
			<< ",\"xp\":" << Game->Xp
			<< ",\"news_xp\":" << double(Game->News.XpEarned)
			<< ",\"kills\":" << Game->News.Kills
			<< ",\"wall_shots_d\":" << WallShotsDelta
			<< ",\"wall_hits_d\":" << WallHitsDelta
			<< ",\"fx_clock\":" << double(FxClock)
			<< ",\"tower0_clock\":" << double(Tower0Clock)
			<< ",\"art_clock\":" << double(ArtClock)
			<< ",\"shark_turn\":" << double(SharkTurn)
			<< ",\"wild_time\":" << double(WildTime)
			<< ",\"birds_time\":" << double(BirdsTime)
			<< ",\"cam_clock\":" << double(CamClock)
			<< ",\"nans\":" << NanCount
			<< ",\"anomalies\":" << Anomalies
			<< "}\n";
		Out.flush();

		WinSteps = 0;
		WinStepUsSum = 0.0;
		WinStepUsMax = 0.0;
	};

	WriteSample("start");
	NextSample = SampleEvery;

	while (!FStage::bQuit && ExactGameSec < TargetSec)
	{
		// Keep ARoundTest's safety timeout from ending a multi-hour run
		if (Bot->Clock > 100.f) Bot->Clock = 0.f;

		const double S0 = WallClock();
		W->Step(Dt);
		const double StepUs = (WallClock() - S0) * 1e6;
		++TotalSteps;
		++WinSteps;
		WinStepUsSum += StepUs;
		if (StepUs > WinStepUsMax) WinStepUsMax = StepUs;
		ExactGameSec += double(Dt);

		if (Game->Phase == ERoundPhase::Won)
		{
			Game->KeepGoing();
			if (!EndlessEnteredAtWave)
			{
				EndlessEnteredAtWave = Game->Wave();
				std::printf("[endless] entered endless at game_s=%.1f wave=%d\n", ExactGameSec, EndlessEnteredAtWave);
				std::fflush(stdout);
			}
		}

		if (Game->Wave() != LastWaveSeen)
		{
			LastWaveSeen = Game->Wave();
			if (LastWaveSeen >= 150 && !bLoggedWave150)
			{
				bLoggedWave150 = true;
				std::printf("[endless] reached wave %d at game_s=%.1f queue=%d\n", LastWaveSeen, ExactGameSec, Game->Queue.Num());
				std::fflush(stdout);
			}
		}

		if (ExactGameSec >= NextAction)
		{
			NextAction = ExactGameSec + 5.0;
			if (Game->CanStartWave()) Game->StartWave();
			if (Game->Chests && Game->Chests->IsPicking())
			{
				if (Game->Chests->Offers().Num()) Game->Chests->Take(0);
				else if (Game->Chests->IsFullChest()) Game->Chests->TakeFull(EFullPrize::Repair);
			}
			if (Game->Towers.Num() < 12 && Game->Xp >= 300)
			{
				const FName Kind = TowerKinds[Game->Towers.Num() % UE_ARRAY_COUNT(TowerKinds)];
				const int32 Site = Bot->PickSite(Kind);
				if (Site != INDEX_NONE) Game->Build(Site, Kind);
			}
			for (ATowerActor* T : Game->Towers)
			{
				if (!T) continue;
				if (T->IsKnockedOut() && Game->Xp >= 200) Game->PayRepair(*T);
				if (T->CanUpgrade(0) && Game->Xp >= 200) T->Upgrade(0);
				else if (T->CanUpgrade(1) && Game->Xp >= 200) T->Upgrade(1);
			}
			if (ExactGameSec >= NextSellRebuild && Game->Towers.Num() > 4)
			{
				NextSellRebuild = ExactGameSec + 1800.0;
				ATowerActor* Victim = Game->Towers.Last();
				if (AEndless* Endless = AEndless::Of(Game); Endless && Victim && !MergedTowers::IsMerged(*Victim))
				{
					const FName Kind = Victim->Info ? Victim->Info->Name : FName("WaterCannon");
					Endless->Sell(*Victim);
					const int32 Site = Bot->PickSite(Kind);
					if (Site != INDEX_NONE) Game->Build(Site, Kind);
				}
			}
		}

		if (ExactGameSec >= NextSample)
		{
			WriteSample("sample");
			NextSample += SampleEvery;
		}
		if (ExactGameSec >= NextHourPrint)
		{
			const FMemStats Mem = ReadMem();
			std::printf("[endless] %.1fh / %.1fh | wall=%.1fs | wave=%d | alive=%d | rss=%.1fMB heap=%.1fMB | drift=%.2fs | objs=%zu\n",
				ExactGameSec / 3600.0, Hours, WallClock() - TStart, Game->Wave(),
				Game->Crowd() ? Game->Crowd()->Alive() : 0,
				Mem.RssKb / 1024.0, Mem.HeapKb / 1024.0,
				double(Game->News.RoundSeconds) - ExactGameSec, GAllObjects_.size());
			std::fflush(stdout);
			NextHourPrint += 3600.0;
		}
	}

	WriteSample(FStage::bQuit ? "quit" : "done");
	std::printf("[endless] FINISHED %.2fh in %.1fs wall | wave=%d | kills=%d | anomalies=%d | quit=%d\n",
		ExactGameSec / 3600.0, WallClock() - TStart, Game->Wave(), Game->News.Kills, Anomalies, FStage::bQuit ? 1 : 0);
	return 0;
}

// ============================================================================
// TEST 2: ROUND-AFTER-ROUND + RACES IN ONE SINGLE PROGRAM START
// ============================================================================
int PlayLongRounds(const std::string& Repo, const std::string& Maps, const std::string& OutFile, double Hours, double Fps)
{
	const double TStart = WallClock();
	FHarnessFiles::Saved = SavedFolder("saved/long-rounds");
	FStage::Wake(Repo);

	// ONE UGameInstance for the entire run
	UGameInstance* Game = NewObject<UGameInstance>();
	Game->Player_ = NewObject<ULocalPlayer>(Game);
	GEngine->GameUserSettings = UGameUserSettings::GetGameUserSettings();
	FCommandLine::Set(FString::Printf(TEXT("-PlayLog -DataDir=%s/data"), *FString(Repo.c_str())));
	for (UClass* C : AllClasses_())
		if (C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(Game))
			Game->Sub_(C);

	const std::vector<std::string> DefMaps = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
	const std::vector<std::string> RaceMaps = { "SaltRush", "PipeDream" };
	const std::vector<FName> Diffs = { "Easy", "Medium", "Hard" };

	for (const std::string& M : DefMaps)
		if (!LoadCachedMap(Maps, M)) { std::fprintf(stderr, "long-rounds: missing defense map %s\n", M.c_str()); return 1; }
	for (const std::string& M : RaceMaps)
		if (!LoadCachedMap(Maps, M)) { std::fprintf(stderr, "long-rounds: missing race map %s\n", M.c_str()); return 1; }

	TArray<FName> Cars, Drivers, AllTowers;
	for (const FDataRow& R : FGameData::Get().Table("cars").Rows)
		if (UProfile::InGame("Car", R.Name("Name"))) Cars.Add(R.Name("Name"));
	if (Cars.IsEmpty()) Cars = { "Buggy", "MonsterTruck", "ShoppingCart", "TowTruck", "IceCreamTruck" };
	for (const FDataRow& R : FGameData::Get().Table("drivers").Rows)
		if (UProfile::InGame("Driver", R.Name("Name"))) Drivers.Add(R.Name("Name"));
	if (Drivers.IsEmpty()) Drivers = { "NanaNitro" };
	for (const FDataRow& R : FGameData::Get().Table("towers").Rows)
		if (UProfile::InGame("Tower", R.Name("Name"))) AllTowers.Add(R.Name("Name"));

	std::printf("[rounds] preloaded %zu def maps, %zu race maps, %d cars, %d drivers, %d towers in %.1fs\n",
		DefMaps.size(), RaceMaps.size(), Cars.Num(), Drivers.Num(), AllTowers.Num(), WallClock() - TStart);
	std::fflush(stdout);

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) { std::fprintf(stderr, "long-rounds: cannot open %s\n", OutFile.c_str()); return 1; }

	const double TargetSec = Hours * 3600.0;
	const float Dt = float(1.0 / Fps);
	double CumGameSec = 0.0;
	double NextHourPrint = 3600.0;
	int32 SessionIdx = 0;
	int32 DefIdx = 0;
	int32 RaceIdx = 0;
	int32 TotalAnomalies = 0;
	UWorld* CurrentWorld = nullptr;

	while (CumGameSec < TargetSec)
	{
		const bool bDoRace = (SessionIdx % 3 == 2); // 2 defense rounds, then 1 race
		const std::string MapName = bDoRace ? RaceMaps[RaceIdx % RaceMaps.size()] : DefMaps[DefIdx % DefMaps.size()];
		const FName Diff = Diffs[(DefIdx / DefMaps.size() + DefIdx) % Diffs.size()];
		const FName CarName = Cars[SessionIdx % Cars.Num()];
		const FName DriverName = Drivers[SessionIdx % Drivers.Num()];
		const uint64 Seed = uint64(SessionIdx + 1);

		const double Load0 = WallClock();
		static std::unordered_set<const UObject*> BaselineObjs;
		if (CurrentWorld) TearDownWorld(Game, CurrentWorld, FString(MapName.c_str()));
		const FGlobalCounts PostGc = ReadGlobals();
		const FMemStats MemPostGc = ReadMem();
		if (SessionIdx == 0)
		{
			for (const UObject* O : GAllObjects_) BaselineObjs.insert(O);
		}
		else if (SessionIdx <= 6 || SessionIdx % 25 == 0)
		{
			std::map<std::string, int> LeakedByClass;
			for (const UObject* O : GAllObjects_)
				if (O && !O->bGarbage_ && !BaselineObjs.count(O))
					++LeakedByClass[O->Class_ ? O->Class_->CppName : "unknown"];
			if (!LeakedByClass.empty())
			{
				std::printf("[rounds] session %d post-GC surviving UObjects (+%zu):", SessionIdx, GAllObjects_.size() - BaselineObjs.size());
				for (const auto& [K, V] : LeakedByClass) std::printf(" %s=%d", K.c_str(), V);
				std::printf("\n");
				std::fflush(stdout);
			}
		}

		FString Switches;
		if (bDoRace)
		{
			Switches = FString::Printf(TEXT("-RaceTest=1 -RacePlayer=average -RaceSeed=%llu -RaceTag=lp -RaceGarage=%s:full -PlayLog"),
				(unsigned long long)Seed, *CarName.ToString());
		}
		else
		{
			Switches = FString::Printf(TEXT("-RoundTest=mixed -Waves=Normal -Seed=%llu -Difficulty=%s -PlayLog"),
				(unsigned long long)Seed, *Diff.ToString());
		}

		CurrentWorld = OpenMapInGameInstance(Game, Repo, *GMapCache[MapName], Switches, Seed);
		const double LoadMs = (WallClock() - Load0) * 1000.0;

		std::string StaleFlags;
		if (!bDoRace)
		{
			if (FDrainFlood::Currents.Num() > 0) StaleFlags += "DrainCurrents;";
			if (FDrainFlood::Toys.Num() > 0) StaleFlags += "DrainToys;";
			if (FSecondPlace::Now.IsSet()) StaleFlags += "SecondPlace;";
			if (FCarSafe::Until >= 0.0) StaleFlags += "CarSafe;";
			if (FMoonTime::Until > 0.0) StaleFlags += "MoonTime;";
			if (FTheDrop::bNow) StaleFlags += "TheDrop;";
			if (FPluggedIn::Exits.Num() > 0) StaleFlags += "PluggedExits;";
			if (FStripped::Until.Num() > 0) StaleFlags += "Stripped;";
		}
		else
		{
			if (FSecondPlace::Now.IsSet()) StaleFlags += "SecondPlaceInRace;";
			if (FCarSafe::Until >= 0.0) StaleFlags += "CarSafeInRace;";
			if (FMoonTime::Until > 0.0) StaleFlags += "MoonTimeInRace;";
			if (FTheDrop::bNow) StaleFlags += "TheDropInRace;";
			if (FPluggedIn::Exits.Num() > 0) StaleFlags += "PluggedInRace;";
			if (FStripped::Until.Num() > 0) StaleFlags += "StrippedInRace;";
		}
		if (!StaleFlags.empty()) ++TotalAnomalies;

		std::string Outcome = "unknown";
		double RoundSec = 0.0;
		int64 Steps = 0;
		double StepUsSum = 0.0;
		double StepUsMax = 0.0;
		int32 WaveReached = 0;
		int32 Kills = 0;
		int32 Nans = 0;
		int32 RacePlace = 0;

		if (bDoRace)
		{
			ARaceDirector* Race = nullptr;
			for (TActorIterator<ARaceDirector> It(CurrentWorld); It; ++It) Race = *It;
			const double CapSec = 420.0;
			while (!FStage::bQuit && RoundSec < CapSec)
			{
				const double S0 = WallClock();
				CurrentWorld->Step(Dt);
				const double Us = (WallClock() - S0) * 1e6;
				++Steps; StepUsSum += Us; if (Us > StepUsMax) StepUsMax = Us;
				RoundSec += double(Dt);
				CumGameSec += double(Dt);
				if (Race && Race->GetPhase() == ERacePhase::Done && RoundSec > 5.0) break;
			}
			if (Race)
			{
				if (const FRacer* Me = Race->GetPlayer()) RacePlace = Me->Place;
				Outcome = Race->GetPhase() == ERacePhase::Done ? "finished" : (FStage::bQuit ? "quit" : "timeout");
				if (Outcome == "timeout") ++TotalAnomalies;
			}
			else { Outcome = "no_director"; ++TotalAnomalies; }
			++RaceIdx;
		}
		else
		{
			const ARoundController* RC = Cast<ARoundController>(CurrentWorld->GetFirstPlayerController());
			ARoundGame* Round = RC ? RC->GetRound() : nullptr;
			ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(CurrentWorld, 0));
			for (TActorIterator<ARoundTest> It(CurrentWorld); It; ++It) It->Destroy();
			if (Round && Car)
			{
				FRoundSetup Setup;
				Setup.Map = FName(MapName.c_str());
				Setup.Difficulty = Diff;
				Setup.Car = CarName;
				Setup.Driver = DriverName;
				const int32 TowerSlots = FMath::Min(6, AllTowers.Num());
				for (int32 t = 0; t < TowerSlots; ++t)
					Setup.Towers.Add(AllTowers[(DefIdx + t) % AllTowers.Num()]);
				Round->RoundSeed = int32(Seed);
				Round->UseSetup(Setup);
				Round->Restart();

				ARoundTest* Bot = CurrentWorld->SpawnActor<ARoundTest>();
				Bot->bGuest = true;
				Bot->Begin(TEXT("mixed"));
				Bot->Round = Round;
				Bot->Car = Car;
				Bot->Index = 0;
				Bot->StartRound();
				SeedRichLoadout(Round, DefIdx);

				const double CapSec = 1800.0;
				double NextPick = 4.0;
				while (!FStage::bQuit && !Round->IsOver() && RoundSec < CapSec)
				{
					const double S0 = WallClock();
					CurrentWorld->Step(Dt);
					const double Us = (WallClock() - S0) * 1e6;
					++Steps; StepUsSum += Us; if (Us > StepUsMax) StepUsMax = Us;
					RoundSec += double(Dt);
					CumGameSec += double(Dt);
					if (RoundSec >= NextPick)
					{
						NextPick = RoundSec + 4.0;
						PickOpenChest(Round);
					}
					if (CumGameSec >= TargetSec) break;
				}
				WaveReached = Round->Wave();
				Kills = Round->News.Kills;
				Nans = CountNanSurfers(Round->Crowd());
				if (Nans > 0 || Round->Xp < 0) ++TotalAnomalies;
				if (Round->GetPhase() == ERoundPhase::Won) Outcome = "won";
				else if (Round->GetPhase() == ERoundPhase::Lost) Outcome = Round->LostByCar() ? "lost_car" : "lost_tank";
				else if (CumGameSec >= TargetSec) Outcome = "target_reached";
				else if (RoundSec >= CapSec) { Outcome = "timeout"; ++TotalAnomalies; }
				else Outcome = "quit";

				if (UProfile* Prof = Game->GetSubsystem<UProfile>())
				{
					FRoundResult Res;
					Res.Map = FName(MapName.c_str());
					Res.Difficulty = Diff;
					Res.Cleared = WaveReached;
					Res.Waves = Round->WaveCount();
					Res.bWon = (Round->GetPhase() == ERoundPhase::Won);
					Res.Kills = Kills;
					Res.Seconds = Round->News.RoundSeconds;
					Prof->FinishRound(Res);
				}
			}
			else { Outcome = "no_round"; ++TotalAnomalies; }
			++DefIdx;
		}

		const FMemStats MemEnd = ReadMem();
		const FGlobalCounts EndG = ReadGlobals();
		const UProfile* Prof = Game->GetSubsystem<UProfile>();
		const UPlayLog* PL = Game->GetSubsystem<UPlayLog>();
		const double AvgUs = Steps > 0 ? StepUsSum / double(Steps) : 0.0;

		Out << "{"
			<< "\"idx\":" << SessionIdx
			<< ",\"kind\":\"" << (bDoRace ? "race" : "defense") << "\""
			<< ",\"map\":\"" << MapName << "\""
			<< ",\"diff\":\"" << ToUtf8(*Diff.ToString()) << "\""
			<< ",\"car\":\"" << ToUtf8(*CarName.ToString()) << "\""
			<< ",\"driver\":\"" << ToUtf8(*DriverName.ToString()) << "\""
			<< ",\"outcome\":\"" << Outcome << "\""
			<< ",\"cum_game_s\":" << CumGameSec
			<< ",\"round_s\":" << RoundSec
			<< ",\"wall_s\":" << (WallClock() - TStart)
			<< ",\"load_ms\":" << LoadMs
			<< ",\"us_avg\":" << AvgUs
			<< ",\"us_max\":" << StepUsMax
			<< ",\"wave\":" << WaveReached
			<< ",\"kills\":" << Kills
			<< ",\"place\":" << RacePlace
			<< ",\"nans\":" << Nans
			<< ",\"rss_kb\":" << MemEnd.RssKb
			<< ",\"heap_kb\":" << MemEnd.HeapKb
			<< ",\"mmap_kb\":" << MemEnd.MmapKb
			<< ",\"rss_post_gc_kb\":" << MemPostGc.RssKb
			<< ",\"heap_post_gc_kb\":" << MemPostGc.HeapKb
			<< ",\"objs_post_gc\":" << PostGc.UObjects
			<< ",\"objs_end\":" << EndG.UObjects
			<< ",\"actors_end\":" << (CurrentWorld ? CurrentWorld->Actors_.size() : 0)
			<< ",\"core_tickers\":" << EndG.CoreTickers
			<< ",\"d_preload\":" << EndG.PreLoad
			<< ",\"d_postload\":" << EndG.PostLoad
			<< ",\"d_cleanup\":" << EndG.WorldCleanup
			<< ",\"d_tickstart\":" << EndG.WorldTickStart
			<< ",\"d_initactors\":" << EndG.WorldInitActors
			<< ",\"d_pregc\":" << EndG.PreGC
			<< ",\"d_postgc\":" << EndG.PostGC
			<< ",\"d_beginframe\":" << EndG.BeginFrame
			<< ",\"stripped\":" << EndG.Stripped
			<< ",\"plugged_exits\":" << EndG.PluggedExits
			<< ",\"drain_currents\":" << EndG.DrainCurrents
			<< ",\"drain_toys\":" << EndG.DrainToys
			<< ",\"profile_pts\":" << (Prof ? Prof->Points() : 0)
			<< ",\"playlog_spots\":" << (PL ? PL->Spots.Num() : 0)
			<< ",\"stale\":\"" << JsonEscape(StaleFlags) << "\""
			<< ",\"anomalies\":" << TotalAnomalies
			<< "}\n";
		Out.flush();

		if (CumGameSec >= NextHourPrint)
		{
			std::printf("[rounds] %.1fh / %.1fh | wall=%.1fs | sessions=%d (%d def, %d race) | rss=%.1fMB heap=%.1fMB | objs_gc=%zu tickers=%zu | stale=%s | anom=%d\n",
				CumGameSec / 3600.0, Hours, WallClock() - TStart, SessionIdx + 1, DefIdx, RaceIdx,
				MemEnd.RssKb / 1024.0, MemEnd.HeapKb / 1024.0, PostGc.UObjects, EndG.CoreTickers,
				StaleFlags.empty() ? "none" : StaleFlags.c_str(), TotalAnomalies);
			std::fflush(stdout);
			NextHourPrint += 3600.0;
		}
		++SessionIdx;
	}

	if (CurrentWorld) TearDownWorld(Game, CurrentWorld, TEXT("Shutdown"));
	const FGlobalCounts FinalG = ReadGlobals();
	const FMemStats FinalMem = ReadMem();
	std::printf("[rounds] FINISHED %.2fh in %.1fs wall | sessions=%d (%d def, %d race) | final rss=%.1fMB heap=%.1fMB | objs_gc=%zu tickers=%zu | anom=%d\n",
		CumGameSec / 3600.0, WallClock() - TStart, SessionIdx, DefIdx, RaceIdx,
		FinalMem.RssKb / 1024.0, FinalMem.HeapKb / 1024.0, FinalG.UObjects, FinalG.CoreTickers, TotalAnomalies);
	return 0;
}

// ============================================================================
// TEST 3: FAST FLOAT-CLOCK PRECISION & FREEZE VERIFICATION AT 60 / 120 / 240 Hz
// ============================================================================
int PlayLongPrecision(const std::string& Repo, const std::string& Maps, const std::string& OutFile)
{
	FHarnessFiles::Saved = SavedFolder("saved/long-precision");
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, TEXT("Coast"))) return 1;

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) { std::fprintf(stderr, "long-precision: cannot open %s\n", OutFile.c_str()); return 1; }
	const double Rates[] = { 60.0, 120.0, 240.0 };
	const double Checkpoints[] = { 0.0, 36000.0, 65536.0, 108000.0, 131072.0, 262144.0 };

	for (double Fps : Rates)
	{
		const float Dt = float(1.0 / Fps);
		for (double BaseSec : Checkpoints)
		{
			// 1. float clock += Dt (as in AFxField::Clock, ATowerActor::Clock, AArsenal::ArtClock, ABuggyPawn::CamClock, and FRoundNews::RoundSeconds before exact time)
			float FloatSec = float(BaseSec);
			const int32 Steps = int32(std::round(10.0 * Fps));
			for (int32 i = 0; i < Steps; ++i) FloatSec += Dt;
			const double RoundAdvance = double(FloatSec) - double(float(BaseSec));

			// 2. WallOfSound::Song += Dt * 1.333f (WeaponWallOfSound.cpp:90) over 10.0 real seconds
			float Song = float(BaseSec * 1.333);
			int32 Beats = 0;
			for (int32 i = 0; i < Steps; ++i)
			{
				const float Was = Song;
				Song += Dt * 1.333f;
				if (FMath::FloorToInt(Song) != FMath::FloorToInt(Was)) ++Beats;
			}

			// 3. Wildlife::Time += Dt (Wildlife.cpp:762) and Birds::Time += Dt (Birds.cpp:244)
			float WTime = float(BaseSec);
			float PawnRefreshAt = WTime + 0.5f;
			int32 Refreshes = 0;
			for (int32 i = 0; i < Steps; ++i)
			{
				WTime += Dt;
				if (WTime >= PawnRefreshAt) { PawnRefreshAt = WTime + 0.5f; ++Refreshes; }
			}

			// 4. WeaponJugglingAct::JuggleT += Dt * 0.3f (idle sway, WeaponJugglingAct.cpp:71)
			float JuggleT = float(BaseSec * 0.3);
			for (int32 i = 0; i < Steps; ++i) JuggleT += Dt * 0.3f;
			const double JuggleAdv = double(JuggleT) - double(float(BaseSec * 0.3));

			Out << "{\"fps\":" << Fps
				<< ",\"base_s\":" << BaseSec
				<< ",\"round_adv_10s\":" << RoundAdvance
				<< ",\"wall_song_base\":" << (BaseSec * 1.333)
				<< ",\"wall_beats_10s\":" << Beats
				<< ",\"wild_refreshes_10s\":" << Refreshes
				<< ",\"juggle_adv_10s\":" << JuggleAdv
				<< "}\n";
		}
	}
	Out.flush();
	std::printf("[precision] wrote %s\n", OutFile.c_str());
	return 0;
}

namespace
{
	int64 FileBytes(const std::string& Path)
	{
		std::error_code EC;
		const auto Sz = std::filesystem::file_size(Path, EC);
		return EC ? 0 : int64(Sz);
	}

	std::string CollectStaleFlags(bool bDoRace)
	{
		std::string S;
		if (!bDoRace)
		{
			if (FDrainFlood::Currents.Num() > 0) S += "DrainCurrents;";
			if (FDrainFlood::Toys.Num() > 0) S += "DrainToys;";
		}
		if (FSecondPlace::Now.IsSet()) S += "SecondPlace;";
		if (FCarSafe::Until >= 0.0) S += "CarSafe;";
		if (FMoonTime::Until > 0.0) S += "MoonTime;";
		if (FTheDrop::bNow) S += "TheDrop;";
		if (FPluggedIn::Exits.Num() > 0) S += "PluggedExits;";
		if (FStripped::Until.Num() > 0) S += "Stripped;";
		if (FBigWaveShow::bOn) S += "BigWaveOn;";
		if (FBigWaveShow::Taken.Num() > 0) S += "BigWaveTaken;";
		if (FSoundStep::Now.Num() > 0) S += "SoundStep;";
		if (USoundBoard::Hush != 1.f) S += "SoundHush;";
		if (USoundBoard::bOwnEnd) S += "SoundOwnEnd;";
		if (USoundBoard::bBossEarly) S += "SoundBossEarly;";
		if (USoundBoard::Extra.Num() > 0) S += "SoundExtra;";
		if (AFinds::bHush) S += "FindsHush;";
		if (AFinds::Blessings.Num() > 0) S += "FindsBlessings;";
		if (ADamFinale::FloodZ > -1e8) S += "DamFloodZ;";
		return S;
	}

	int32 CountMergedJoined(const ARoundGame* Round)
	{
		if (!Round) return 0;
		int32 N = 0;
		for (const ATowerActor* T : Round->Towers)
			if (T && T->Info && MergedTowers::IsMerged(*T) && T->Character())
				N += static_cast<const FMergedAct*>(T->Character())->Joined.Num();
		return N;
	}
}

// ============================================================================
// TEST 4: FULL EVENING IN ONE PROCESS (ROUND -> GARAGE -> RACE -> CONTINUE)
// ============================================================================
int PlayLongEvening(const std::string& Repo, const std::string& Maps, const std::string& OutFile, double Hours, double Fps)
{
	const double TStart = WallClock();
	const std::string SaveDir = SavedFolder("saved/long-evening");
	std::error_code EC;
	std::filesystem::remove_all(SaveDir, EC);
	std::filesystem::create_directories(SaveDir, EC);
	FHarnessFiles::Saved = SaveDir;
	FHarnessThreads::bReal = true;
	FStage::Wake(Repo);

	UGameInstance* Game = NewObject<UGameInstance>();
	Game->Player_ = NewObject<ULocalPlayer>(Game);
	GEngine->GameUserSettings = UGameUserSettings::GetGameUserSettings();
	FCommandLine::Set(FString::Printf(TEXT("-PlayLog -ProfileDir=%s -DataDir=%s/data"), *FString(SaveDir.c_str()), *FString(Repo.c_str())));
	for (UClass* C : AllClasses_())
		if (C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(Game))
			Game->Sub_(C);

	const std::vector<std::string> AllDefMaps = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
	const std::vector<std::string> AllRaceMaps = { "SaltRush", "PipeDream", "DownTheDrain", "AbandonShip", "ShortCut", "FinalBoardingCall", "BlackRun" };
	const std::vector<FName> Diffs = { "Easy", "Medium", "Hard" };

	std::vector<std::string> DefMaps, RaceMaps;
	for (const std::string& M : AllDefMaps) if (LoadCachedMap(Maps, M)) DefMaps.push_back(M);
	for (const std::string& M : AllRaceMaps) if (LoadCachedMap(Maps, M)) RaceMaps.push_back(M);
	if (DefMaps.empty()) { std::fprintf(stderr, "long-evening: no defense maps found in %s\n", Maps.c_str()); return 1; }

	TArray<FName> Cars, Drivers, AllTowers;
	for (const FDataRow& R : FGameData::Get().Table("cars").Rows)
		if (UProfile::InGame("Car", R.Name("Name"))) Cars.Add(R.Name("Name"));
	if (Cars.IsEmpty()) Cars = { "Buggy", "MonsterTruck", "TowTruck", "IceCreamTruck" };
	for (const FDataRow& R : FGameData::Get().Table("drivers").Rows)
		if (UProfile::InGame("Driver", R.Name("Name"))) Drivers.Add(R.Name("Name"));
	if (Drivers.IsEmpty()) Drivers = { "NanaNitro" };
	for (const FDataRow& R : FGameData::Get().Table("towers").Rows)
		if (UProfile::InGame("Tower", R.Name("Name"))) AllTowers.Add(R.Name("Name"));

	std::printf("[evening] loaded %zu def maps, %zu race maps, %d cars, %d drivers, %d towers in %.1fs\n",
		DefMaps.size(), RaceMaps.size(), Cars.Num(), Drivers.Num(), AllTowers.Num(), WallClock() - TStart);
	std::fflush(stdout);

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) { std::fprintf(stderr, "long-evening: cannot open %s\n", OutFile.c_str()); return 1; }

	const double TargetSec = Hours * 3600.0;
	const float Dt = float(1.0 / Fps);
	double CumGameSec = 0.0;
	int32 SessionIdx = 0, DefIdx = 0, RaceIdx = 0, TotalAnomalies = 0;
	UWorld* CurrentWorld = nullptr;
	std::unordered_set<const UObject*> BaselineObjs;

	while (CumGameSec < TargetSec)
	{
		const bool bDoRace = !RaceMaps.empty() && (SessionIdx % 3 == 2);
		const std::string MapName = bDoRace ? RaceMaps[RaceIdx % RaceMaps.size()] : DefMaps[DefIdx % DefMaps.size()];
		const FName Diff = Diffs[(DefIdx / DefMaps.size() + DefIdx) % Diffs.size()];
		const FName CarName = Cars[SessionIdx % Cars.Num()];
		const FName DriverName = Drivers[SessionIdx % Drivers.Num()];
		const uint64 Seed = uint64(SessionIdx + 1);
		const bool bDoContinue = !bDoRace && (DefIdx % 4 == 2);

		const double Load0 = WallClock();
		if (CurrentWorld) TearDownWorld(Game, CurrentWorld, FString(MapName.c_str()));
		const FGlobalCounts PostGc = ReadGlobals();
		const FMemStats MemPostGc = ReadMem();
		if (SessionIdx == 0)
		{
			for (const UObject* O : GAllObjects_) BaselineObjs.insert(O);
		}
		int32 SurvivingExtra = 0;
		if (SessionIdx > 0)
		{
			std::map<std::string, int> LeakedByClass;
			for (const UObject* O : GAllObjects_)
				if (O && !O->bGarbage_ && !BaselineObjs.count(O))
				{
					++SurvivingExtra;
					++LeakedByClass[O->Class_ ? O->Class_->CppName : "unknown"];
				}
			if (SessionIdx <= 5 || SessionIdx % 5 == 0)
			{
				std::printf("[evening] session %d post-GC UObjects=%zu (+%d):", SessionIdx, GAllObjects_.size(), SurvivingExtra);
				for (const auto& [K, V] : LeakedByClass) std::printf(" %s=%d", K.c_str(), V);
				std::printf("\n");
				std::fflush(stdout);
			}
		}

		// Garage visit before every session (buy affordable upgrades / cars, update loadout choice)
		double GarageSaveMs = 0.0;
		int32 BoughtCount = 0;
		if (UProfile* Prof = Game->GetSubsystem<UProfile>())
		{
			const double G0 = WallClock();
			for (FName C : Cars) if (Prof->BuyCar(C)) ++BoughtCount;
			for (int32 i = 0; i < 8; ++i)
			{
				const FGarageOffer O = Prof->Cheapest(CarName);
				if (!O.Level || !Prof->Buy(CarName, O.Part)) break;
				++BoughtCount;
			}
			FMenuPick Pick = Prof->Loadout();
			Pick.Map = FName(MapName.c_str()); Pick.Difficulty = Diff; Pick.Car = CarName; Pick.Driver = DriverName;
			Prof->Choose(Pick);
			GarageSaveMs = (WallClock() - G0) * 1000.0;
		}

		FString Switches;
		if (bDoRace)
		{
			Switches = FString::Printf(TEXT("-RaceTest=1 -RacePlayer=average -RaceSeed=%llu -RaceTag=ev -RaceGarage=%s:full -ProfileDir=%s -PlayLog"),
				(unsigned long long)Seed, *CarName.ToString(), *FString(SaveDir.c_str()));
		}
		else
		{
			Switches = FString::Printf(TEXT("-RoundTest=mixed -Waves=Normal -Seed=%llu -Difficulty=%s -ProfileDir=%s -PlayLog"),
				(unsigned long long)Seed, *Diff.ToString(), *FString(SaveDir.c_str()));
		}

		CurrentWorld = OpenMapInGameInstance(Game, Repo, *GMapCache[MapName], Switches, Seed);
		const double LoadMs = (WallClock() - Load0) * 1000.0;

		const std::string StaleFlags = CollectStaleFlags(bDoRace);
		if (!StaleFlags.empty())
		{
			++TotalAnomalies;
			std::printf("[evening] STALE at session %d (%s): %s\n", SessionIdx, MapName.c_str(), StaleFlags.c_str());
			std::fflush(stdout);
		}

		std::string Outcome = "unknown";
		double RoundSec = 0.0, StepUsSum = 0.0, StepUsMax = 0.0;
		int64 Steps = 0, RoundSaveBytes = 0;
		double RoundSaveMs = 0.0;
		int32 WaveReached = 0, Kills = 0, Nans = 0, RacePlace = 0;
		int32 SndVoices = 0, SndLoops = 0, SndFading = 0, SndDetails = 0;
		int32 FxShots = 0, FxRings = 0, FxWarn = 0, Puffs = 0, MergedJoined = 0, Robbed = 0, MainRoads = 0;
		bool bContinueOk = true;

		if (bDoRace)
		{
			ARaceDirector* Race = nullptr;
			for (TActorIterator<ARaceDirector> It(CurrentWorld); It; ++It) Race = *It;
			const double CapSec = 500.0;
			while (!FStage::bQuit && RoundSec < CapSec)
			{
				const double S0 = WallClock();
				CurrentWorld->Step(Dt);
				const double Us = (WallClock() - S0) * 1e6;
				++Steps; StepUsSum += Us; if (Us > StepUsMax) StepUsMax = Us;
				RoundSec += double(Dt);
				CumGameSec += double(Dt);
				if (Race && Race->GetPhase() == ERacePhase::Done && RoundSec > 5.0) break;
			}
			if (Race)
			{
				const FRacer* Me = Race->GetPlayer();
				RacePlace = Me ? Me->Place : 0;
				const float RaceTimeSec = Me ? Me->Time : float(RoundSec);
				Outcome = Race->GetPhase() == ERacePhase::Done ? "finished" : (FStage::bQuit ? "quit" : "timeout");
				if (Outcome == "timeout") ++TotalAnomalies;
				if (UProfile* Prof = Game->GetSubsystem<UProfile>(); Prof && Outcome == "finished")
				{
					const FName TrackName(MapName.c_str());
					Prof->FinishRace(TrackName, NAME_None, RacePlace == 1, 2, TrackName, RaceTimeSec);
				}
			}
			else { Outcome = "no_director"; ++TotalAnomalies; }
			++RaceIdx;
		}
		else
		{
			const ARoundController* RC = Cast<ARoundController>(CurrentWorld->GetFirstPlayerController());
			ARoundGame* Round = RC ? RC->GetRound() : nullptr;
			ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(CurrentWorld, 0));
			for (TActorIterator<ARoundTest> It(CurrentWorld); It; ++It) It->Destroy();
			UProfile* Prof = Game->GetSubsystem<UProfile>();
			if (Round && Car)
			{
				FRoundSetup Setup;
				Setup.Map = FName(MapName.c_str());
				Setup.Difficulty = Diff;
				Setup.Car = CarName;
				Setup.Driver = DriverName;
				if (Prof) Setup.Levels = Prof->Levels(CarName);
				const int32 TowerSlots = FMath::Min(6, AllTowers.Num());
				for (int32 t = 0; t < TowerSlots; ++t) Setup.Towers.Add(AllTowers[(DefIdx + t) % AllTowers.Num()]);
				Round->RoundSeed = int32(Seed);
				Round->UseSetup(Setup);
				Round->Restart();

				ARoundTest* Bot = CurrentWorld->SpawnActor<ARoundTest>();
				Bot->bGuest = true;
				Bot->Begin(TEXT("mixed"));
				Bot->Round = Round; Bot->Car = Car; Bot->Index = 0;
				Bot->StartRound();
				SeedRichLoadout(Round, DefIdx);

				bool bDidContinue = false;
				const double CapSec = 1800.0;
				double NextPick = 4.0;
				while (!FStage::bQuit && !Round->IsOver() && RoundSec < CapSec)
				{
					const double S0 = WallClock();
					CurrentWorld->Step(Dt);
					const double Us = (WallClock() - S0) * 1e6;
					++Steps; StepUsSum += Us; if (Us > StepUsMax) StepUsMax = Us;
					RoundSec += double(Dt);
					CumGameSec += double(Dt);
					if (Prof) FRoundSave::Get().Watch(*Round, *Prof, Dt);
					if (RoundSec >= NextPick)
					{
						NextPick = RoundSec + 4.0;
						PickOpenChest(Round);
					}
					// Periodic real Continue save + world teardown + reload
					if (bDoContinue && !bDidContinue && Prof && Round->GetPhase() == ERoundPhase::Ready && Round->Wave() >= 4)
					{
						bDidContinue = true;
						const int32 SavedWave = Round->Wave();
						const int32 SavedXp = Round->Xp;
						const double Ks0 = WallClock();
						FRoundSave::Get().Keep(*Round, *Prof);
						FRoundSave::Get().Finish();
						RoundSaveMs = (WallClock() - Ks0) * 1000.0;
						RoundSaveBytes = FileBytes(SaveDir + "Round.json");
						TearDownWorld(Game, CurrentWorld, FString(MapName.c_str()));
						CurrentWorld = OpenMapInGameInstance(Game, Repo, *GMapCache[MapName], Switches, Seed);
						RC = Cast<ARoundController>(CurrentWorld->GetFirstPlayerController());
						Round = RC ? RC->GetRound() : nullptr;
						Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(CurrentWorld, 0));
						for (TActorIterator<ARoundTest> It(CurrentWorld); It; ++It) It->Destroy();
						if (!Round || !Car || !FRoundSave::Get().Load(*Round, *Prof))
						{
							bContinueOk = false; ++TotalAnomalies;
							break;
						}
						if (Round->Wave() != SavedWave || Round->Xp != SavedXp) { bContinueOk = false; ++TotalAnomalies; }
						Bot = CurrentWorld->SpawnActor<ARoundTest>();
						Bot->bGuest = true; Bot->Begin(TEXT("mixed"));
						Bot->Round = Round; Bot->Car = Car; Bot->Index = 0;
					}
					if (CumGameSec >= TargetSec) break;
				}
				if (Round)
				{
					WaveReached = Round->Wave();
					Kills = Round->News.Kills;
					Nans = CountNanSurfers(Round->Crowd());
					if (Nans > 0 || Round->Xp < 0) ++TotalAnomalies;
					if (Round->GetPhase() == ERoundPhase::Won) Outcome = "won";
					else if (Round->GetPhase() == ERoundPhase::Lost) Outcome = Round->LostByCar() ? "lost_car" : "lost_tank";
					else if (CumGameSec >= TargetSec) Outcome = "target_reached";
					else if (RoundSec >= CapSec) { Outcome = "timeout"; ++TotalAnomalies; }
					else Outcome = "quit";

					if (const USoundBoard* SB = Round->Sounds)
					{
						SndVoices = SB->Voices.Num(); SndLoops = SB->Loops.Num();
						SndFading = SB->FadingLayers.Num(); SndDetails = SB->NextDetail.Num();
					}
					if (const AFxField* Fx = Round->Effects)
					{
						FxShots = Fx->Shots.Num(); FxRings = Fx->Rings.Num(); FxWarn = Fx->Warnings.Num();
						if (Fx->Puffs) Puffs = Fx->Puffs->Puffs.Num();
					}
					MergedJoined = CountMergedJoined(Round);
					Robbed = Round->Crowd() ? Round->Crowd()->Newer.Robbed.Num() : 0;
					MainRoads = Round->MainRoads.Num();

					if (Prof)
					{
						const double Ks0 = WallClock();
						FRoundSave::Get().Finish();
						const FRoundResult Res = UProfile::Read(*Round, FName(MapName.c_str()));
						Prof->FinishRound(Res);
						FRoundSave::Get().Forget(Prof);
						if (RoundSaveMs == 0.0) RoundSaveMs = (WallClock() - Ks0) * 1000.0;
					}
				}
			}
			else { Outcome = "no_round"; ++TotalAnomalies; }
			++DefIdx;
		}

		const FMemStats MemEnd = ReadMem();
		const FGlobalCounts EndG = ReadGlobals();
		const UProfile* Prof = Game->GetSubsystem<UProfile>();
		const int64 ProfileBytes = FileBytes(SaveDir + "Profile.json");
		const double AvgUs = Steps > 0 ? StepUsSum / double(Steps) : 0.0;

		Out << "{"
			<< "\"idx\":" << SessionIdx
			<< ",\"kind\":\"" << (bDoRace ? "race" : "defense") << "\""
			<< ",\"map\":\"" << MapName << "\""
			<< ",\"diff\":\"" << ToUtf8(*Diff.ToString()) << "\""
			<< ",\"car\":\"" << ToUtf8(*CarName.ToString()) << "\""
			<< ",\"outcome\":\"" << Outcome << "\""
			<< ",\"cum_game_s\":" << CumGameSec
			<< ",\"round_s\":" << RoundSec
			<< ",\"wall_s\":" << (WallClock() - TStart)
			<< ",\"load_ms\":" << LoadMs
			<< ",\"us_avg\":" << AvgUs
			<< ",\"us_max\":" << StepUsMax
			<< ",\"wave\":" << WaveReached
			<< ",\"kills\":" << Kills
			<< ",\"place\":" << RacePlace
			<< ",\"nans\":" << Nans
			<< ",\"bought\":" << BoughtCount
			<< ",\"continue_ok\":" << (bContinueOk ? 1 : 0)
			<< ",\"rss_kb\":" << MemEnd.RssKb
			<< ",\"heap_kb\":" << MemEnd.HeapKb
			<< ",\"rss_post_gc_kb\":" << MemPostGc.RssKb
			<< ",\"objs_post_gc\":" << PostGc.UObjects
			<< ",\"objs_extra\":" << SurvivingExtra
			<< ",\"actors_end\":" << (CurrentWorld ? CurrentWorld->Actors_.size() : 0)
			<< ",\"timers\":" << (CurrentWorld ? CurrentWorld->Timers_.L.size() : 0)
			<< ",\"core_tickers\":" << EndG.CoreTickers
			<< ",\"snd_voices\":" << SndVoices
			<< ",\"snd_loops\":" << SndLoops
			<< ",\"snd_fading\":" << SndFading
			<< ",\"snd_details\":" << SndDetails
			<< ",\"fx_shots\":" << FxShots
			<< ",\"fx_rings\":" << FxRings
			<< ",\"fx_warn\":" << FxWarn
			<< ",\"puffs\":" << Puffs
			<< ",\"robbed\":" << Robbed
			<< ",\"merged_joined\":" << MergedJoined
			<< ",\"main_roads\":" << MainRoads
			<< ",\"profile_pts\":" << (Prof ? Prof->Points() : 0)
			<< ",\"profile_bytes\":" << ProfileBytes
			<< ",\"garage_ms\":" << GarageSaveMs
			<< ",\"round_save_bytes\":" << RoundSaveBytes
			<< ",\"round_save_ms\":" << RoundSaveMs
			<< ",\"big_wave_on\":" << (EndG.bBigWaveOn ? 1 : 0)
			<< ",\"sound_step\":" << EndG.SoundStep
			<< ",\"stale\":\"" << JsonEscape(StaleFlags) << "\""
			<< ",\"anomalies\":" << TotalAnomalies
			<< "}\n";
		Out.flush();

		std::printf("[evening] #%02d %-7s %-17s %-6s %-10s wave=%2d game=%.2fh wall=%.0fs us=%.0f rss=%.0fMB objs_extra=%d prof=%lldB stale=%s\n",
			SessionIdx, bDoRace ? "race" : "def", MapName.c_str(), ToUtf8(*Diff.ToString()).c_str(), Outcome.c_str(),
			WaveReached, CumGameSec / 3600.0, WallClock() - TStart, AvgUs, MemEnd.RssKb / 1024.0, SurvivingExtra,
			(long long)ProfileBytes, StaleFlags.empty() ? "none" : StaleFlags.c_str());
		std::fflush(stdout);
		++SessionIdx;
	}

	if (CurrentWorld) TearDownWorld(Game, CurrentWorld, TEXT("Shutdown"));
	std::printf("[evening] DONE %.2fh in %.1fs wall | sessions=%d (%d def, %d race) | anomalies=%d\n",
		CumGameSec / 3600.0, WallClock() - TStart, SessionIdx, DefIdx, RaceIdx, TotalAnomalies);
	return TotalAnomalies > 0 ? 2 : 0;
}

// ============================================================================
// TEST 5: ENDLESS MODE ON ANY MAP (NATURAL OR GOD-MODE DEEP PUSH)
// ============================================================================
int PlayEndlessMap(const std::string& Repo, const std::string& Maps, const std::string& MapName, const std::string& OutFile, const std::string& Mode, int32 MaxWaves, double Fps)
{
	const double TStart = WallClock();
	const bool bGod = (Mode == "god");
	const bool bEasy = (Mode == "natural-easy");
	const FName Diff = bEasy ? FName("Easy") : FName("Medium");
	const std::string SaveDir = SavedFolder(("saved/endless-" + MapName + "-" + Mode).c_str());
	std::error_code EC;
	std::filesystem::remove_all(SaveDir, EC);
	std::filesystem::create_directories(SaveDir, EC);
	FHarnessFiles::Saved = SaveDir;
	FHarnessThreads::bReal = true;
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, FString(MapName.c_str()))) { std::fprintf(stderr, "endless-map: failed to load %s\n", MapName.c_str()); return 1; }

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) { std::fprintf(stderr, "endless-map: cannot open %s\n", OutFile.c_str()); return 1; }

	const float Dt = float(1.0 / Fps);
	UWorld* W = nullptr;
	ARoundGame* Game = nullptr;
	ABuggyPawn* Car = nullptr;
	ARoundTest* Bot = nullptr;
	UProfile* Prof = nullptr;
	int32 UsedSeed = 1;

	// For natural mode, try up to 4 seeds if needed so we reach Endless with a real won build
	const int32 MaxTries = bGod ? 1 : 4;
	bool bEnteredEndless = false;
	for (int32 Try = 0; Try < MaxTries; ++Try)
	{
		UsedSeed = 1 + Try;
		const FString Sw = FString::Printf(TEXT("-RoundTest=mixed -Waves=Normal -Seed=%d -Difficulty=%s -ProfileDir=%s"),
			UsedSeed, *Diff.ToString(), *FString(SaveDir.c_str()));
		W = FStage::Open(Sw, uint64(UsedSeed));
		const ARoundController* RC = Cast<ARoundController>(W->GetFirstPlayerController());
		Game = RC ? RC->GetRound() : nullptr;
		Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0));
		Prof = UProfile::Get(Game);
		for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();
		if (!Game || !Car) { std::fprintf(stderr, "endless-map: missing RoundGame/Car\n"); return 1; }

		FRoundSetup Setup;
		Setup.Map = FName(MapName.c_str());
		Setup.Difficulty = Diff;
		Setup.Car = "Buggy";
		Setup.Driver = "NanaNitro";
		for (FName P : UProfile::Parts()) Setup.Levels.Add(P, 10); // full garage for endless push
		Setup.Towers = { "WaterCannon", "Freezer", "LightningTower", "GiantFan", "Whirlpool", "LifeguardPost" };
		Game->RoundSeed = UsedSeed;
		Game->UseSetup(Setup);
		Game->Restart();

		Bot = W->SpawnActor<ARoundTest>();
		Bot->bGuest = true;
		Bot->Begin(TEXT("mixed"));
		Bot->Round = Game; Bot->Car = Car; Bot->Index = 0;
		Bot->StartRound();
		if (bGod)
		{
			Game->bEndlessHealth = true;
			SeedRichLoadout(Game, 0);
		}

		const FName TowerKinds[] = { "WaterCannon", "Freezer", "LightningTower", "GiantFan", "Whirlpool", "LifeguardPost", "Bank", "HermitCrab", "ShirtCannon", "Signpost", "Glare", "Phony", "Topps", "RampTower" };
		for (FName K : TowerKinds)
			if (FGameData::Get().Tower(K) && !Game->Kinds.Contains(K)) Game->Kinds.Add(K);

		double BaseSec = 0.0;
		double NextAct = 5.0;
		while (!FStage::bQuit && !Game->IsOver() && BaseSec < 2400.0)
		{
			if (Bot->Clock > 100.f) Bot->Clock = 0.f;
			W->Step(Dt);
			BaseSec += double(Dt);
			if (BaseSec >= NextAct)
			{
				NextAct = BaseSec + 3.0;
				PickOpenChest(Game);
				if (Game->CanStartWave()) Game->StartWave();
				if (Game->Towers.Num() < 24 && Game->Xp >= 300)
				{
					const FName Kind = TowerKinds[Game->Towers.Num() % UE_ARRAY_COUNT(TowerKinds)];
					const int32 Site = Bot->PickSite(Kind);
					if (Site != INDEX_NONE) Game->Build(Site, Kind);
				}
				for (ATowerActor* T : Game->Towers)
				{
					if (!T) continue;
					if (T->IsKnockedOut() && Game->Xp >= 200) Game->PayRepair(*T);
					if (T->CanUpgrade(0) && Game->Xp >= 200) T->Upgrade(0);
					else if (T->CanUpgrade(1) && Game->Xp >= 200) T->Upgrade(1);
				}
			}
		}
		if (Game->GetPhase() == ERoundPhase::Won)
		{
			Game->KeepGoing();
			Bot->bPlaying = true;
			Bot->Rest = 0.f;
			Bot->Index = 0;
			Bot->SetActorTickEnabled(true);
			bEnteredEndless = true;
			std::printf("[endless:%s:%s] entered Endless at wave %d (seed=%d, tank=%.0f/%.0f, towers=%d, xp=%d, base=%.0fs, wall=%.1fs)\n",
				MapName.c_str(), Mode.c_str(), Game->Wave(), UsedSeed, Game->TankHealth, Game->TankMax, Game->Towers.Num(), Game->Xp, BaseSec, WallClock() - TStart);
			std::fflush(stdout);
			break;
		}
		std::printf("[endless:%s:%s] seed %d lost at wave %d (%s), retrying\n",
			MapName.c_str(), Mode.c_str(), UsedSeed, Game->Wave(), Game->LostByCar() ? "car" : "tank");
		std::fflush(stdout);
	}

	if (!bEnteredEndless)
	{
		Out << "{\"map\":\"" << MapName << "\",\"mode\":\"" << Mode << "\",\"outcome\":\"never_entered_endless\"}\n";
		return 0;
	}

	const FName EndlessTowers[] = { "WaterCannon", "Freezer", "LightningTower", "GiantFan", "Whirlpool", "LifeguardPost", "Bank", "HermitCrab", "ShirtCannon", "Signpost", "Glare", "Phony", "Topps", "RampTower" };
	double EndlessSec = 0.0;
	int32 CurrentWave = Game->Wave();
	double WaveStartWall = WallClock();
	double WaveStartGame = 0.0;
	double WaveStepUsSum = 0.0, WaveStepUsMax = 0.0;
	int64 WaveSteps = 0;
	int32 WaveAlivePeak = 0, WaveQueuePeak = 0;
	double LastStartWaveMs = 0.0, LastPreviewMs = 0.0;
	TMap<FString, float> TankByAtWaveStart = Game->News.TankBy;
	double NextAct = 2.0;

	auto EmitWaveRow = [&](const char* Tag, int32 WNum)
	{
		const FMemStats Mem = ReadMem();
		const ACrowd* C = Game->Crowd();
		const AArsenal* A = Game->Weapons;
		const AFxField* Fx = Game->Effects;
		const ALootField* Loot = Game->Chests;
		const ABuggyPawn* Buggy = Game->Buggy;
		const USoundBoard* SB = Game->Sounds;
		const AEndless* E = AEndless::Of(Game);

		// Measure real checkpoint save size & latency every 10 waves (or on end)
		double SaveKeepMs = 0.0, SaveFinishMs = 0.0;
		int64 SaveBytes = 0;
		if (Prof && (WNum % 10 == 0 || std::strcmp(Tag, "end") == 0))
		{
			const ERoundPhase SavedPhase = Game->Phase;
			Game->Phase = ERoundPhase::Ready; // measure real between-wave checkpoint
			const double K0 = WallClock();
			FRoundSave::Get().Keep(*Game, *Prof);
			SaveKeepMs = (WallClock() - K0) * 1000.0;
			FRoundSave::Get().Finish();
			SaveFinishMs = (WallClock() - K0) * 1000.0;
			SaveBytes = FileBytes(SaveDir + "Round.json");
			Game->Phase = SavedPhase;
		}

		// Find worst tank attacker in this wave
		std::string WorstEnemy = "none";
		float WorstDmg = 0.f, TankLostWave = 0.f;
		for (const auto& KV : Game->News.TankBy)
		{
			const float D = KV.Value - TankByAtWaveStart.FindRef(KV.Key);
			if (D > 0.f) TankLostWave += D;
			if (D > WorstDmg) { WorstDmg = D; WorstEnemy = ToUtf8(*KV.Key); }
		}

		const double AvgUs = WaveSteps > 0 ? WaveStepUsSum / double(WaveSteps) : 0.0;
		const int32 Nans = CountNanSurfers(C);
		const float WaveHealthMult = Game->Waves.IsValidIndex(WNum - 1) ? Game->Waves[WNum - 1].HealthMultiplier : 0.f;
		const float WaveDmgMult = Game->Waves.IsValidIndex(WNum - 1) ? Game->Waves[WNum - 1].DamageMultiplier : 0.f;

		Out << "{"
			<< "\"tag\":\"" << Tag << "\""
			<< ",\"map\":\"" << MapName << "\""
			<< ",\"mode\":\"" << Mode << "\""
			<< ",\"seed\":" << UsedSeed
			<< ",\"wave\":" << WNum
			<< ",\"extra\":" << FMath::Max(0, WNum - Game->UsualWaves)
			<< ",\"game_s\":" << double(Game->News.ExactSeconds)
			<< ",\"round_s\":" << double(Game->News.RoundSeconds)
			<< ",\"wave_s\":" << (EndlessSec - WaveStartGame)
			<< ",\"wall_s\":" << (WallClock() - TStart)
			<< ",\"start_wave_ms\":" << LastStartWaveMs
			<< ",\"preview_ms\":" << LastPreviewMs
			<< ",\"us_avg\":" << AvgUs
			<< ",\"us_max\":" << WaveStepUsMax
			<< ",\"rss_kb\":" << Mem.RssKb
			<< ",\"heap_kb\":" << Mem.HeapKb
			<< ",\"tank_hp\":" << double(Game->TankHealth)
			<< ",\"tank_max\":" << double(Game->TankMax)
			<< ",\"tank_lost_w\":" << double(TankLostWave)
			<< ",\"worst_enemy\":\"" << JsonEscape(WorstEnemy) << "\""
			<< ",\"car_hp\":" << double(Game->Health)
			<< ",\"xp\":" << Game->Xp
			<< ",\"news_xp\":" << double(Game->News.XpEarned)
			<< ",\"tower_dmg\":" << double(Game->News.TowerDamage)
			<< ",\"car_dmg\":" << double(Game->News.CarDamage)
			<< ",\"kills\":" << Game->News.Kills
			<< ",\"hp_mult\":" << (std::isfinite(WaveHealthMult) ? double(WaveHealthMult) : -1.0)
			<< ",\"dmg_mult\":" << (std::isfinite(WaveDmgMult) ? double(WaveDmgMult) : -1.0)
			<< ",\"wave_size\":" << Game->WaveSize
			<< ",\"alive_peak\":" << WaveAlivePeak
			<< ",\"queue_peak\":" << WaveQueuePeak
			<< ",\"towers\":" << Game->Towers.Num()
			<< ",\"waves_arr\":" << Game->Waves.Num()
			<< ",\"main_roads\":" << Game->MainRoads.Num()
			<< ",\"drops\":" << Game->Drops.Num()
			<< ",\"picks\":" << (Loot ? Loot->Picks.Num() : 0)
			<< ",\"troubles\":" << (Buggy ? Buggy->Troubles.Num() : 0)
			<< ",\"robbed\":" << (C ? C->Newer.Robbed.Num() : 0)
			<< ",\"chains\":" << (C ? C->Newer.Chains.Members.Num() : 0)
			<< ",\"burn_rest\":" << (A ? A->BurnRest.Num() : 0)
			<< ",\"joined\":" << CountMergedJoined(Game)
			<< ",\"endless_marks\":" << (E ? E->Marks.Num() : 0)
			<< ",\"snd_voices\":" << (SB ? SB->Voices.Num() : 0)
			<< ",\"snd_loops\":" << (SB ? SB->Loops.Num() : 0)
			<< ",\"fx_shots\":" << (Fx ? Fx->Shots.Num() : 0)
			<< ",\"fx_rings\":" << (Fx ? Fx->Rings.Num() : 0)
			<< ",\"puffs\":" << (Fx && Fx->Puffs ? Fx->Puffs->Puffs.Num() : 0)
			<< ",\"timers\":" << W->Timers_.L.size()
			<< ",\"save_keep_ms\":" << SaveKeepMs
			<< ",\"save_total_ms\":" << SaveFinishMs
			<< ",\"save_bytes\":" << SaveBytes
			<< ",\"nans\":" << Nans
			<< ",\"outcome\":\"" << (Game->GetPhase() == ERoundPhase::Lost ? (Game->LostByCar() ? "lost_car" : "lost_tank") : "running") << "\""
			<< "}\n";
		Out.flush();

		if (WNum % 2 == 0 || std::strcmp(Tag, "end") == 0 || LastStartWaveMs >= 10.0 || TankLostWave >= 50.f)
		{
			std::printf("[endless:%s:%s] w%d (+%d) | start=%.1fms prev=%.1fms us=%.0f | tank=%.0f/%.0f (-%.0f by %s) | q=%d ws=%d | rss=%.0fMB | save=%lldB (%.2fms) | %s\n",
				MapName.c_str(), Mode.c_str(), WNum, FMath::Max(0, WNum - Game->UsualWaves),
				LastStartWaveMs, LastPreviewMs, AvgUs,
				Game->TankHealth, Game->TankMax, TankLostWave, WorstEnemy.c_str(),
				WaveQueuePeak, Game->WaveSize, Mem.RssKb / 1024.0, (long long)SaveBytes, SaveKeepMs,
				Game->GetPhase() == ERoundPhase::Lost ? (Game->LostByCar() ? "LOST_CAR" : "LOST_TANK") : "ok");
			std::fflush(stdout);
		}
	};

	const double MaxWallSec = bGod ? 480.0 : 420.0;
	double LastHeartbeat = WallClock();
	while (!FStage::bQuit && !Game->IsOver() && Game->Wave() < MaxWaves && (WallClock() - TStart) < MaxWallSec)
	{
		if (Bot->Clock > 100.f) Bot->Clock = 0.f;
		if (!Bot->bPlaying) { Bot->bPlaying = true; Bot->SetActorTickEnabled(true); }
		if (Game->Chests && Game->Chests->IsPicking()) PickOpenChest(Game);
		if (WallClock() - LastHeartbeat >= 20.0)
		{
			LastHeartbeat = WallClock();
			std::printf("[endless:%s:%s] heartbeat w%d phase=%d paused=%d alive=%d q=%d tank=%.0f car=%.0f wave_s=%.1f wall=%.0fs\n",
				MapName.c_str(), Mode.c_str(), Game->Wave(), int32(Game->Phase), W->IsPaused() ? 1 : 0,
				Game->Crowd() ? Game->Crowd()->Alive() : 0, Game->Queue.Num(), Game->TankHealth, Game->Health,
				EndlessSec - WaveStartGame, WallClock() - TStart);
			std::fflush(stdout);
		}
		// Explicitly time StartWave when ready!
		if (Game->CanStartWave())
		{
			if (WaveSteps > 0)
			{
				EmitWaveRow("wave", CurrentWave);
				WaveSteps = 0;
			}
			// Measure PreviewArrivals on the upcoming wave
			if (Game->Waves.IsValidIndex(Game->WaveNow))
			{
				const double P0 = WallClock();
				Game->PreviewArrivals(Game->Waves[Game->WaveNow], [](FName, int32, int32) {});
				LastPreviewMs = (WallClock() - P0) * 1000.0;
			}
			const double SW0 = WallClock();
			Game->StartWave();
			LastStartWaveMs = (WallClock() - SW0) * 1000.0;
			CurrentWave = Game->Wave();
			WaveStartWall = WallClock();
			WaveStartGame = EndlessSec;
			WaveStepUsSum = WaveStepUsMax = 0.0;
			WaveSteps = 0; WaveAlivePeak = 0;
			WaveQueuePeak = Game->Queue.Num();
			TankByAtWaveStart = Game->News.TankBy;
			// Safety valve in god mode if a single StartWave already freezes > 2s
			if (bGod && LastStartWaveMs > 2000.0)
			{
				EmitWaveRow("freeze", CurrentWave);
				break;
			}
		}

		const double S0 = WallClock();
		W->Step(Dt);
		const double Us = (WallClock() - S0) * 1e6;
		++WaveSteps;
		WaveStepUsSum += Us;
		if (Us > WaveStepUsMax) WaveStepUsMax = Us;
		EndlessSec += double(Dt);

		if (const ACrowd* C = Game->Crowd()) WaveAlivePeak = FMath::Max(WaveAlivePeak, C->Alive());
		WaveQueuePeak = FMath::Max(WaveQueuePeak, Game->Queue.Num());

		if (Game->Wave() != CurrentWave)
		{
			EmitWaveRow("wave", CurrentWave);
			CurrentWave = Game->Wave();
			WaveStartWall = WallClock();
			WaveStartGame = EndlessSec;
			WaveStepUsSum = WaveStepUsMax = 0.0;
			WaveSteps = 0; WaveAlivePeak = 0;
			WaveQueuePeak = Game->Queue.Num();
			TankByAtWaveStart = Game->News.TankBy;
		}

		// In god mode, if a wave runs > 28s, advance to next wave (as in endless-long.md) so we can reach wave 150-250+ fast!
		if (bGod && (EndlessSec - WaveStartGame) >= 28.0 && Game->GetPhase() == ERoundPhase::Fighting)
		{
			Game->SkipQueue();
			RoundClock::SendHome(*Game->Crowd());
			Game->CheckEnd();
		}

		if (EndlessSec >= NextAct)
		{
			NextAct = EndlessSec + 3.0;
			PickOpenChest(Game);
			if (Game->Towers.Num() < 30 && Game->Xp >= 300)
			{
				const FName Kind = EndlessTowers[Game->Towers.Num() % UE_ARRAY_COUNT(EndlessTowers)];
				const int32 Site = Bot->PickSite(Kind);
				if (Site != INDEX_NONE) Game->Build(Site, Kind);
			}
			for (ATowerActor* T : Game->Towers)
			{
				if (!T) continue;
				if (T->IsKnockedOut() && Game->Xp >= 200) Game->PayRepair(*T);
				if (T->CanUpgrade(0) && Game->Xp >= 200) T->Upgrade(0);
				else if (T->CanUpgrade(1) && Game->Xp >= 200) T->Upgrade(1);
			}
		}
	}

	EmitWaveRow("end", Game->Wave());
	std::printf("[endless:%s:%s] FINISHED wave=%d (+%d) outcome=%s wall=%.1fs\n",
		MapName.c_str(), Mode.c_str(), Game->Wave(), FMath::Max(0, Game->Wave() - Game->UsualWaves),
		Game->GetPhase() == ERoundPhase::Lost ? (Game->LostByCar() ? "lost_car" : "lost_tank") : "cap_reached",
		WallClock() - TStart);
	return 0;
}

// ============================================================================
// TEST 6: FAST ENDLESS MATH & OVERFLOW SCAN ACROSS ALL 8 MAPS (WAVES 30..650)
// ============================================================================
int PlayEndlessMath(const std::string& Repo, const std::string& Maps, const std::string& OutFile)
{
	FHarnessFiles::Saved = SavedFolder("saved/endless-math");
	FStage::Wake(Repo);
	FCommandLine::Set(FString::Printf(TEXT("-DataDir=%s/data"), *FString(Repo.c_str())));
	const FGameData& D = FGameData::Get();
	const char* AllMaps[] = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
	const FName Diffs[] = { "Easy", "Medium", "Hard" };

	std::ofstream Out(OutFile, std::ios::out | std::ios::trunc);
	if (!Out) return 1;

	for (const char* M : AllMaps)
	{
		const FName MapName(M);
		for (FName Diff : Diffs)
		{
			TArray<FWaveInfo> Usual = D.Waves(ARoundGame::WaveList(MapName, "Normal"), MapName);
			const FDifficultyInfo& DI = D.Difficulties.FindChecked(Diff);
			const FDataRow* MapRow = D.Table("maps").Find(MapName);
			const float Tough = MapRow && MapRow->Columns->Contains("Tougher") && MapRow->Num("Tougher") > 0.f ? MapRow->Num("Tougher") : 1.f;
			for (FWaveInfo& W : Usual)
			{
				W.HealthMultiplier *= Tough;
				W.DamageMultiplier *= FMath::Sqrt(Tough);
				if (DI.GrowFromWave > 0)
				{
					const float Sh = FDifficultyInfo::GrowShare(W.Number, DI.GrowFromWave, DI.GrowFullWave);
					if (Sh > 0.f) { W.HealthMultiplier *= 1.f + (DI.GrowHealth - 1.f) * Sh; W.DamageMultiplier *= 1.f + (DI.GrowDamage - 1.f) * Sh; }
				}
				if (DI.LateFromWave > 0 && DI.LateHealth > 1.f)
				{
					const int32 Step = FMath::Min(W.Number - DI.LateFromWave + 4, 4);
					if (Step > 0) W.HealthMultiplier *= FMath::Pow(DI.LateHealth, float(Step) / 4.f);
				}
			}

			int32 WCountNeg = 0, WWaveSizeNeg = 0, WBossInf = 0, WRegInf = 0, WHpMultInf = 0, WDmgMultInf = 0;
			int32 WQueue100k = 0;
			for (int32 Extra = 1; Extra <= 1200; ++Extra)
			{
				const FWaveInfo W = D.EndlessWave(Usual, Extra, MapName);
				const int32 WaveNo = Usual.Num() + Extra;
				if (!WHpMultInf && !std::isfinite(W.HealthMultiplier)) WHpMultInf = WaveNo;
				if (!WDmgMultInf && !std::isfinite(W.DamageMultiplier)) WDmgMultInf = WaveNo;

				int32 WaveSize = 0;
				int64 QueueEst = 0;
				for (const FWaveGroup& G : W.Groups)
				{
					const FEnemyInfo& E = D.Enemy(G.Enemy);
					const float Hp = E.Health * W.HealthMultiplier * DI.EnemyHealth;
					if (E.bBoss && !WBossInf && !std::isfinite(Hp)) WBossInf = WaveNo;
					if (!E.bBoss && !WRegInf && !std::isfinite(Hp)) WRegInf = WaveNo;
					if (!WCountNeg && G.Count < 0) WCountNeg = WaveNo;
					const int32 C = FMath::Max(FMath::RoundToInt(G.Count * DI.EnemyCount), 1);
					WaveSize += C;
					QueueEst += FMath::DivideAndRoundUp(C, FMath::Max(G.GroupSize, 1));
				}
				if (!WWaveSizeNeg && WaveSize < 0) WWaveSizeNeg = WaveNo;
				if (!WQueue100k && QueueEst >= 100000) WQueue100k = WaveNo;
			}
			Out << "{\"map\":\"" << M << "\",\"diff\":\"" << ToUtf8(*Diff.ToString())
				<< "\",\"queue_100k\":" << WQueue100k
				<< ",\"wave_size_neg\":" << WWaveSizeNeg
				<< ",\"count_neg\":" << WCountNeg
				<< ",\"boss_hp_inf\":" << WBossInf
				<< ",\"reg_hp_inf\":" << WRegInf
				<< ",\"hp_mult_inf\":" << WHpMultInf
				<< ",\"dmg_mult_inf\":" << WDmgMultInf
				<< "}\n";
			if (Diff == "Medium")
				std::printf("[math] %-8s Medium: queue>=100k w%d | WaveSize<0 w%d | Count<0 w%d | Boss+inf w%d | Reg+inf w%d | Dmg+inf w%d\n",
					M, WQueue100k, WWaveSizeNeg, WCountNeg, WBossInf, WRegInf, WDmgMultInf);
		}
	}
	Out.flush();
	return 0;
}
