// Extended Road Trip sanitizer fuzzer ("everything at once"):
//   - All 40 dares (data/trip_dares.csv)
//   - Random subsets and all 12 luggage bags at once (data/trip_luggage.csv)
//   - Any ladder step for all 15 cars (0..10) and 15 drivers (0..7), alternate guns, both specials, borrowed rule, back seat
//   - All 8 land secrets (TripSecrets) and Secrets garage page
//   - All souvenirs at once (classic + TripCurios + TripCurios2)
//   - Leaving and continuing (FTripSave) at every kind of moment
//   - Opening the garage mid-trip and browsing every shelf (Dares, Daily, Vacation, Ranks, Secrets, Scrapbook, Shop, Album)
//   - Starting a dare out of a running trip
//   - Winning a dare in the exact same step in which the car breaks or a boss falls
//   - After EVERY trip, running an ordinary defense round (Coast) and a race (SaltRush) in the same process
//     and asserting exact-digit equality against a fresh-game baseline.
//
// Usage:
//   play tripfuzzextras <repo> [maps=<dir>] [trips] [first_seed] [--out=<file>]
//   play tripfuzzextras <repo> [maps=<dir>] --seed=<N>
//   play tripfuzzextras <repo> [maps=<dir>] --regress
//   play tripmore <repo> fuzzextras
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DriveGameMode.h"
#include "EndlessLand.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "FxField.h"
#include "GameData.h"
#include "GameSettings.h"
#include "InputKeyEventArgs.h"
#include "LootField.h"
#include "MapActors.h"
#include "NewCars.h"
#include "PuffField.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceTrack.h"
#if __has_include("RaceFeel.h")
#include "RaceFeel.h"
#endif
#include "RoadTrip.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundTest.h"
#include "Sea.h"
#include "Serialization/JsonSerializer.h"
#include "Stage.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripCards.h"
#include "TripCurios.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripFoes.h"
#include "TripGround.h"
#include "TripJobs.h"
#include "TripLadders.h"
#include "TripPerson.h"
#include "TripRoute.h"
#include "TripSave.h"
#include "TripSecrets.h"
#include "TripSets.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TripVacation.h"
#include "TunePanel.h"
#include "WeaponShow.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);
std::string HashRaceWorld(UWorld* W);

namespace
{
	bool Finite(double V) { return std::isfinite(V); }
	bool Finite(float V) { return std::isfinite(V); }
	bool Finite(const FVector& V) { return Finite(V.X) && Finite(V.Y) && Finite(V.Z); }
	bool Finite(const FVector2f& V) { return Finite(V.X) && Finite(V.Y); }
	bool Finite(const FRotator& R) { return Finite(R.Pitch) && Finite(R.Yaw) && Finite(R.Roll); }

	struct FCachedMap
	{
		FString Name;
		FGround Ground;
		TSharedPtr<FJsonObject> Info;
		std::vector<FBox> PieceBox;
		std::vector<UStaticMesh*> PieceMeshes;
		UStaticMesh* SpanMesh = nullptr;
		bool bBlank = false;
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

	FCachedMap* LoadBlankMap()
	{
		auto It = GMapCache.find("Blank");
		if (It != GMapCache.end()) return It->second.get();
		auto CM = std::make_unique<FCachedMap>();
		CM->Name = TEXT("Blank");
		CM->bBlank = true;
		static const char* Empty = R"({"pieces":[],"markers":{"PlayerStart":{"matrix":[[1,0,0,0],[0,1,0,0],[0,0,1,17.5],[0,0,0,1]]}},"geysers":[],"race":false,"desert":false,"water":-1000,"low":[-1e10,-1e10,-100],"high":[1e10,1e10,1e4]})";
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(Empty)), CM->Info)) return nullptr;
		FCachedMap* Ptr = CM.get();
		GMapCache.emplace("Blank", std::move(CM));
		return Ptr;
	}

	FCachedMap* LoadCachedMap(const std::string& Folder, const std::string& Map)
	{
		if (Map == "Blank") return LoadBlankMap();
		auto It = GMapCache.find(Map);
		if (It != GMapCache.end()) return It->second.get();
		if (Folder.empty()) return nullptr;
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
		for (int32 i = 0; i < Pieces.Num(); ++i) M.BothSides[i] = Pieces[i]->AsObject()->GetStringField(TEXT("role")) == TEXT("trunk");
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

	UGameInstance* MakeGameInstance(const std::string& RepoDir)
	{
		UGameInstance* Game = NewObject<UGameInstance>();
		Game->Player_ = NewObject<ULocalPlayer>(Game);
		GEngine->GameUserSettings = UGameUserSettings::GetGameUserSettings();
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(RepoDir.c_str())));
		for (UClass* C : AllClasses_())
			if (C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(Game))
				Game->Sub_(C);
		return Game;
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
			if (S && !S->bGarbage_) { S->Deinitialize(); S->bGarbage_ = true; }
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

	UWorld* OpenCachedWorld(UGameInstance* Game, const std::string& RepoDir, FCachedMap& CM, const FString& Switches, uint64 Seed)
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
		const bool bRace = CM.Info->GetBoolField(TEXT("race"));
		const bool bTrip = CM.bBlank;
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
#if __has_include("RaceFeel.h")
				FRaceFeel::LongerNow = 1.f;
				FRaceFeel::Road = &T;
				if (const TSharedPtr<FJsonObject>* Longer = nullptr; R.TryGetObjectField(TEXT("longer"), Longer))
				{
					const FJsonObject& O = **Longer; T.BuiltLength = float(O.GetNumberField(TEXT("length")));
					for (const auto& X : O.GetArrayField(TEXT("stations"))) T.BuiltStations.Add(float(X->AsNumber()));
					for (const auto& X : O.GetArrayField(TEXT("points"))) T.BuiltPoints.Add(MapCm(X->AsArray()));
					for (const auto& M : O.GetObjectField(TEXT("moved"))->Values) T.Moved.Add(FName(*FString(M.Key)), MapCm(M.Value->AsArray()));
					FRaceFeel::LongerNow = T.Length / T.BuiltLength;
				}
#endif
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
		if (!bTrip)
		{
			PlaceActor<ASea>(W, FTransform(FVector(0, 0, Water)), [&](ASea& S)
			{
				S.AreaMin = Floor.Min - FVector(9000, 9000, 0);
				S.AreaMax = Floor.Max + FVector(9000, 9000, 0);
			});
		}

		ADriveGameMode* Mode = bRace ? W->SpawnActorDeferred<ARaceGameMode>(ARaceGameMode::StaticClass(), FTransform())
			: bTrip ? W->SpawnActorDeferred<ATripGameMode>(ATripGameMode::StaticClass(), FTransform())
			: W->SpawnActorDeferred<ADriveGameMode>(ADriveGameMode::StaticClass(), FTransform());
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

	// ---- Exact-digit ordinary round & race snapshot + comparison
	struct FExactSnapshot
	{
		std::string RoundSig;
		std::string RaceSig;
	};

	std::string RunOrdinaryRoundSig(UGameInstance* Game, const std::string& Repo, FCachedMap& Coast)
	{
		UWorld* W = OpenCachedWorld(Game, Repo, Coast, TEXT("-RoundTest=mixed -Waves=Normal -Seed=17 -Difficulty=Medium"), 17);
		const ARoundController* RC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = RC ? RC->GetRound() : nullptr;
		ABuggyPawn* Car = R ? R->Car() : nullptr;
		if (!R || !Car) { TearDownWorld(Game, W, TEXT("Next")); return "ERROR:no_round"; }
		if (R->CanStartWave()) R->StartWave();
		const float Dt = 1.f / 60.f;
		for (int32 Step = 0; Step < 450 && !FStage::bQuit; ++Step) W->Step(Dt);

		char Buf[1024];
		const FVector P = Car->GetActorLocation();
		const FRotator Rot = Car->GetActorRotation();
		const FPower& Pw = R->Arms()->Load.Power;
		double DoneSum = 0.;
		for (const auto& KV : R->News.DoneBy) DoneSum += double(KV.Value);
		double DealtSum = 0.;
		for (const auto& KV : R->Arms()->Dealt) DealtSum += double(KV.Value);
		double SurferSum = 0.;
		int32 Alive = 0;
		for (const FSurfer& S : R->Crowd()->Surfers)
			if (!S.bDead) { ++Alive; SurferSum += S.Pos.X * 1e-3 + S.Pos.Y * 1e-3 + double(S.Health); }
		std::snprintf(Buf, sizeof Buf,
			"w=%d ph=%d k=%d ram=%d xp=%d xpe=%.4f hp=%.4f maxhp=%.4f tank=%.4f alive=%d "
			"pos=%.3f,%.3f,%.3f rot=%.3f,%.3f,%.3f sz=%.4f boost=%.4f "
			"pw=%.4f,%.4f,%.4f,%.4f,%.4f,%.4f done=%.4f dealt=%.4f surf=%.4f",
			R->Wave(), int(R->Phase), R->News.Kills, R->News.Rammed, R->Xp, double(R->News.XpEarned),
			double(R->CarHealth()), double(R->CarMax()), double(R->TankShare()), Alive,
			P.X, P.Y, P.Z, Rot.Pitch, Rot.Yaw, Rot.Roll, double(Car->GetSize()), double(Car->GetState().Boost),
			double(Pw.CarSize), double(Pw.CritDamage), double(Pw.FireRate), double(Pw.Area), double(Pw.DamageTaken), double(Pw.Luck),
			DoneSum, DealtSum, SurferSum);
		TearDownWorld(Game, W, TEXT("Next"));
		return std::string(Buf);
	}

	std::string RunRaceSig(UGameInstance* Game, const std::string& Repo, FCachedMap& SaltRush)
	{
		UWorld* W = OpenCachedWorld(Game, Repo, SaltRush, TEXT("-RaceTest=1 -RacePlayer=average -RaceSeed=17 -RaceTag=fx -RaceGarage=Buggy:full"), 17);
		const float Dt = 1.f / 60.f;
		for (int32 Step = 0; Step < 450 && !FStage::bQuit; ++Step) W->Step(Dt);
		const std::string Sig = HashRaceWorld(W);
		TearDownWorld(Game, W, TEXT("Next"));
		return Sig.empty() ? "ERROR:no_race" : Sig;
	}

	bool ComputeFreshBaseline(const std::string& Repo, FCachedMap* Coast, FCachedMap* SaltRush, FExactSnapshot& Out)
	{
		if (!Coast || !SaltRush) return true;
		int PipeFd[2];
		if (pipe(PipeFd) != 0) return false;
		std::fflush(stdout); std::fflush(stderr);
		const pid_t Pid = fork();
		if (Pid < 0) { close(PipeFd[0]); close(PipeFd[1]); return false; }
		if (Pid == 0)
		{
			close(PipeFd[0]);
			UGameInstance* Game = MakeGameInstance(Repo);
			const std::string R1 = RunOrdinaryRoundSig(Game, Repo, *Coast);
			const std::string R2 = RunRaceSig(Game, Repo, *SaltRush);
			const std::string Payload = R1 + "\n" + R2 + "\n";
			const ssize_t Wrote = write(PipeFd[1], Payload.data(), Payload.size());
			(void)Wrote;
			close(PipeFd[1]);
			_exit(0);
		}
		close(PipeFd[1]);
		std::string Buf;
		char Chunk[512];
		for (ssize_t N; (N = read(PipeFd[0], Chunk, sizeof Chunk)) > 0;) Buf.append(Chunk, size_t(N));
		close(PipeFd[0]);
		int St = 0;
		waitpid(Pid, &St, 0);
		if (!WIFEXITED(St) || WEXITSTATUS(St) != 0) return false;
		const size_t Nl = Buf.find('\n');
		if (Nl == std::string::npos) return false;
		Out.RoundSig = Buf.substr(0, Nl);
		size_t End = Buf.find('\n', Nl + 1);
		Out.RaceSig = End == std::string::npos ? Buf.substr(Nl + 1) : Buf.substr(Nl + 1, End - (Nl + 1));
		return Out.RoundSig.rfind("ERROR:", 0) != 0 && Out.RaceSig.rfind("ERROR:", 0) != 0;
	}

	struct FDareInfo { FName Name, Car, Driver, Route, Level, Count; float Amount = 1.f, Limit = 0.f; bool bUnarmed = false, bBoss = false; };
	TArray<FDareInfo> ReadDares()
	{
		TArray<FDareInfo> Out;
		TripTables::Read(TEXT("trip_dares.csv"), [&Out](const FDataRow& R)
		{
			FDareInfo D;
			D.Name = FName(*R.Cells[0]); D.Car = R.Name("Car"); D.Driver = R.Name("Driver");
			D.Route = R.Name("Route"); D.Level = R.Name("Level"); D.Count = R.Name("Count");
			D.Amount = FMath::Max(R.Num("Amount"), .01f); D.Limit = R.Num("Limit") * 60.f;
			const FString Rules = R.Text("Rules");
			D.bUnarmed = Rules.Contains(TEXT("Unarmed"));
			D.bBoss = D.Count == "Bosses" || D.Count.ToString().StartsWith(TEXT("Beat@"));
			Out.Add(D);
		});
		return Out;
	}

	TArray<FName> ReadLuggageKeys()
	{
		TArray<FName> Out;
		TripTables::Read(TEXT("trip_luggage.csv"), [&Out](const FDataRow& R)
		{
			if (R.Cells.Num() && !R.Cells[0].IsEmpty()) Out.Add(FName(*(TEXT("Luggage.") + R.Cells[0])));
		});
		return Out;
	}

	TArray<FName> AllSouvenirs()
	{
		TArray<FName> Out;
		for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir) Out.Add(P.Name);
		return Out;
	}

	const TArray<FKey>& ExtraKeys()
	{
		static const TArray<FKey> Keys = {
			EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::LeftShift, EKeys::SpaceBar, EKeys::Enter, EKeys::Escape,
			EKeys::Tab, EKeys::Q, EKeys::E, EKeys::R, EKeys::X, EKeys::P, EKeys::G, EKeys::F,
			EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right,
			EKeys::LeftMouseButton, EKeys::RightMouseButton, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right
		};
		return Keys;
	}

	void ResetAllTripState()
	{
		TripSettings::Seed = 0; TripSettings::bPair = false; TripSettings::GoalSeconds = 1200.f;
		TripSettings::BossPeriod = 180.f; TripSettings::BossGoal = 6; TripSettings::CardsGoal = 0;
		TripSettings::XpRate = 1.f; TripSettings::ShowEvery = 55.f; TripSettings::PrizeTime = 48.f;
		TripSettings::Prizes = 1; TripSettings::bChallenges = false; TripSettings::bSpecials = true;
		TripSettings::bSpecialAuto = false; TripSettings::bSets = true; TripSettings::bGold = true;
		TripSettings::bShop = true; TripSettings::bJobs = true; TripSettings::bElites = true;
		TripSettings::bThemes = true; TripSettings::bBossShow = true; TripSettings::BossLength = 75.f;
		TripSettings::BossLasts = 75.f; TripSettings::BossTires = 0.f; TripSettings::BossHold = 1.8f;
		TripSettings::BossSlow = 1.2f; TripSettings::Density = 1.f;
		TripLadders::ForcedCar = INDEX_NONE; TripLadders::ForcedDriver = INDEX_NONE; TripLadders::TryRule = 0;
		TripLadders::RulePower = 1.f; TripLadders::MileRate = 1.f;
		TripCurios::Power = 1.f; TripCurios::bPretendBrake = false; TripCurios::Went.Reset();
		FTripPages::bFirst = false; FTripSave::bOn = true; FTripJourney::bExits = true; FTripJobs::bOn = true;
		TripDares::Want(NAME_None);
		FTripSave::Forget();
	}

	struct FExtraSession
	{
		UGameInstance* Game = nullptr;
		std::string Repo;
		FCachedMap* Blank = nullptr;
		UWorld* W = nullptr;
		ARoadTrip* T = nullptr;
		APlayerController* PC = nullptr;
		ATripHud* Hud = nullptr;
		TSharedPtr<SWidget> Screen;
		FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
		double PrevExact = 0.;
		float PrevRound = 0.f;
		float StuckClock = 0.f;
		float BetweenTime = 0.f;
		int32 EmptyPickFrames = 0;
		std::string FailReason;

		bool Open(const FString& Switches, uint64 Seed)
		{
			W = OpenCachedWorld(Game, Repo, *Blank, Switches, Seed);
			T = ARoadTrip::In(W);
			if (!T || !T->Car() || !T->Land) { FailReason = "failed to open RoadTrip world"; return false; }
			PC = W->GetFirstPlayerController();
			Hud = W->SpawnActor<ATripHud>();
			Hud->SetOwner(PC);
			Screen = TripScreen(Hud);
			PrevExact = T->News.ExactSeconds;
			PrevRound = T->News.RoundSeconds;
			StuckClock = 0.f; BetweenTime = 0.f; EmptyPickFrames = 0;
			return true;
		}

		void TearDown()
		{
			Screen.Reset();
			if (W) { TearDownWorld(Game, W, TEXT("Next")); W = nullptr; T = nullptr; PC = nullptr; Hud = nullptr; }
		}

		void Key(const FKey& K, bool bDown) { if (PC) PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); }
		void Tap(const FKey& K) { Key(K, true); Key(K, false); }
		void MoveMouse(float X, float Y) { if (T) T->Pages.MouseMoved(*T, FVector2f(X, Y)); }

		bool Fail(const std::string& Why)
		{
			if (FailReason.empty())
			{
				TripDares::FOver D; const bool bD = TripDares::Is(D);
				char Buf[600];
				std::snprintf(Buf, sizeof Buf, "%s (t=%.2fs exact=%.4f dare=%s met=%d late=%d paused=%d pauseTrip=%d pagesOpen=%d picking=%d cards=%d sel=%d between=%d over=%d atFinish=%d stopping=%d boss=%d hp=%.1f/%.1f carSize=%.3f crit=%.3f xp=%d money=%d book=%d)",
					Why.c_str(), T ? T->News.RoundSeconds : -1.f, T ? T->News.ExactSeconds : -1.,
					bD ? ToUtf8(*D.Name.ToString()).c_str() : "none", bD ? int(D.bMet) : 0, bD ? int(D.bLate) : 0,
					W ? int(W->IsPaused()) : -1, T ? int(T->bPauseTrip) : -1, T ? int(T->Pages.IsOpen()) : -1,
					T ? int(T->IsPicking()) : -1, T ? T->Meta.Cards(*T).Num() : -1, T ? T->SelectedCard : -1,
					T ? int(T->Journey.IsBetween()) : -1, T ? int(T->IsOver()) : -1, T ? int(T->bAtFinish) : -1,
					T ? int(T->bStopping) : -1, T ? T->BossId : -1,
					T ? T->Health : -1.f, T ? T->MaxHealth : -1.f,
					(T && T->Car()) ? T->Car()->GetSize() : -1.f,
					(T && T->Arms()) ? T->Arms()->Load.Power.CritDamage : -1.f,
					T ? T->Xp : -1, T ? T->Meta.MoneyNow() : -1, FTripBook::Get().Money());
				FailReason = Buf;
			}
			return false;
		}

		bool Step(float Dt, bool bPaint = true)
		{
			W->Step(Dt);
			Screen->Tick(Geo, FApp::Now_, Dt);
			if (bPaint || T->Pages.WantsMouse(*T) || T->Journey.IsBetween() || T->Pages.Settings.IsOpen())
			{
				FSlateWindowElementList List;
				Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true);
			}
			return Check(Dt);
		}

		bool Check(float Dt)
		{
			if (!T || !T->Car() || !T->Land || !T->Crowd() || !T->Loot() || !T->Arms()) return Fail("null RoadTrip subsystem");
			const ABuggyPawn& Car = *T->Car();
			const FVector Pos = Car.GetActorLocation();
			const FRotator Rot = Car.GetActorRotation();
			const FBuggyState& St = Car.GetState();
			const FPower& Pw = T->Arms()->Load.Power;

			if (!Finite(Pos) || !Finite(Rot) || !Finite(St.Velocity) || !Finite(St.Boost) || !Finite(Car.GetSize()))
				return Fail("NaN/Inf in car state");
			if (Car.GetSize() <= 0.1f || Pw.CarSize <= 0.1f)
				return Fail("non-positive or collapsed CarSize");
			if (!Finite(Pw.CritDamage) || Pw.CritDamage < 1.f)
				return Fail("CritDamage collapsed below 1.0");
			if (!Finite(T->Health) || !Finite(T->MaxHealth) || T->MaxHealth <= 0.f || !Finite(T->TravelXp) ||
				!Finite(T->News.RoundSeconds) || !Finite(T->News.ExactSeconds) || !Finite(T->News.XpEarned) ||
				!Finite(T->Meta.Special.Charge) || !Finite(T->Meta.Special.Left))
				return Fail("NaN/Inf in trip scalars");
			if (!T->Land->AllZones().IsValidIndex(T->ZoneIndex)) return Fail("ZoneIndex out of range");
			const float Floor = T->FloorAt(FVector2f(float(Pos.X), float(Pos.Y)));
			if (!Finite(Floor) || Pos.Z < Floor - 5000. || Pos.Z > Floor + 50000.) return Fail("car out of world");
			for (const FSurfer& S : T->Crowd()->Surfers)
				if (!Finite(S.Pos) || !Finite(S.Vel) || !Finite(S.Health) || !Finite(S.MaxHealth) || !Finite(S.Yaw) || !Finite(S.Size))
					return Fail("NaN/Inf in surfer");
			for (const FTripDanger& D : T->Enemies().Dangers)
				if (!Finite(D.At) || !Finite(D.Way) || !Finite(D.Radius) || !Finite(D.Damage))
					return Fail("NaN/Inf in danger");
			for (const FTripCoin& C : T->Meta.Money.Coins)
				if (!Finite(C.At) || !Finite(C.Worth) || C.Worth < 0.f) return Fail("bad coin");
			for (const FXpDrop& D : T->Drops)
				if (!Finite(D.At) || !Finite(D.Xp) || D.Xp < 0.f) return Fail("bad xp drop");

			if (T->Xp < 0) return Fail("negative Xp");
			if (T->TravelXp < 0.f) return Fail("negative TravelXp");
			if (T->Meta.MoneyNow() < 0) return Fail("negative trip money");
			if (FTripBook::Get().Money() < 0) return Fail("negative book money");
			if (FTripBook::Get().Earned() < 0) return Fail("negative book earned");

			if (T->News.ExactSeconds < PrevExact - 1e-9) return Fail("ExactSeconds moved backwards");
			if (T->News.RoundSeconds < PrevRound - 1e-4f) return Fail("RoundSeconds moved backwards");

			if (TripDares::FOver Dare; TripDares::Is(Dare) && Dare.bMet && T->IsOver())
				return Fail("dare won and car wrecked simultaneously");

			const bool bPicking = T->IsPicking();
			const int32 Cards = T->Meta.Cards(*T).Num();
			if (bPicking)
			{
				if (Cards <= 0) { if (++EmptyPickFrames > 1) return Fail("IsPicking true with 0 cards"); }
				else { EmptyPickFrames = 0; if (T->SelectedCard < 0 || T->SelectedCard >= Cards) return Fail("SelectedCard out of bounds"); }
			}
			else EmptyPickFrames = 0;

			if (!T->bStopping)
			{
				const bool bModal = T->bPauseTrip || T->Pages.IsOpen() || T->IsOver() || T->bAtFinish || T->Journey.IsBetween() || bPicking;
				if (bModal && !W->IsPaused()) return Fail("modal active while world unpaused");
				if (!bModal && !T->Pages.Settings.IsOpen() && W->IsPaused()) return Fail("world stuck paused with no modal");
				if (T->Journey.IsBetween()) { if ((BetweenTime += Dt) > 12.f) return Fail("Journey.IsBetween stuck"); }
				else BetweenTime = 0.f;
				if (!bModal && !T->Pages.Settings.IsOpen())
				{
					if (T->News.ExactSeconds <= PrevExact) StuckClock += Dt;
					else StuckClock = 0.f;
					if (StuckClock > 2.5f) return Fail("trip clock frozen while unpaused");
				}
				else StuckClock = 0.f;
			}
			PrevExact = T->News.ExactSeconds;
			PrevRound = T->News.RoundSeconds;
			return true;
		}

		bool CloseAllModals(float MaxRealSeconds = 8.f)
		{
			const float Dt = 1.f / 60.f;
			float Spent = 0.f, Wait = 0.f;
			while (Spent < MaxRealSeconds)
			{
				if (T->bStopping) return true;
				const bool bAny = T->Pages.Settings.IsOpen() || T->Pages.IsOpen() || T->bPauseTrip || T->bAtFinish || T->IsOver() || T->IsPicking();
				if (!bAny && !T->Journey.IsBetween()) return true;
				if (!Step(Dt, true)) return false;
				Spent += Dt; Wait += Dt;
				if (Wait < .15f) continue;
				Wait = 0.f;
				if (T->Journey.IsBetween()) continue;
				if (T->Pages.Settings.IsOpen()) Tap(EKeys::Escape);
				else if (T->Pages.IsOpen())
				{
					if (T->Pages.bWaiting) { Tap(EKeys::Right); Tap(EKeys::Enter); }
					else if (T->News.RoundSeconds > 0.f) Tap(EKeys::Escape);
					else Tap(EKeys::SpaceBar);
				}
				else if (T->Pages.HasReveal(*T)) { if (Spent > 1.2f) Tap(EKeys::Enter); }
				else if (T->IsOver()) { if (Spent > 1.2f) Tap(EKeys::Enter); }
				else if (T->bAtFinish) { if (Spent > 1.2f) { TripDares::FOver FinD; Tap(TripDares::Is(FinD) ? EKeys::Escape : EKeys::One); } }
				else if (T->bPauseTrip) Tap(EKeys::Escape);
				else if (T->IsPicking()) { if (T->Pages.Deck.IsReady()) Tap(EKeys::Enter); }
			}
			return Fail("could not close open modal within 8s");
		}
	};

	bool CheckCleanAfterTrip(std::string& OutWhy)
	{
		if (!AFinds::Blessings.IsEmpty()) { OutWhy = "AFinds::Blessings not empty after trip"; return false; }
		if (FWeaponShow::MostOfView != 0.f) { OutWhy = "FWeaponShow::MostOfView leaked after trip"; return false; }
		if (FWeaponShow::CalmWithin != 0.f) { OutWhy = "FWeaponShow::CalmWithin leaked after trip"; return false; }
		if (TheTripCarRules().On.Num() != 0) { OutWhy = "TripCarRules not empty after trip"; return false; }
		if (TripDares::FOver D; TripDares::Is(D)) { OutWhy = "TripDares::Is still true after Leave()"; return false; }
		return true;
	}

	bool CheckPostTripRoundAndRace(UGameInstance* Game, const std::string& Repo, FCachedMap* Coast, FCachedMap* SaltRush, const FExactSnapshot& Base, std::string& OutWhy)
	{
		if (!CheckCleanAfterTrip(OutWhy)) return false;
		if (Coast && !Base.RoundSig.empty())
		{
			const std::string Got = RunOrdinaryRoundSig(Game, Repo, *Coast);
			if (Got != Base.RoundSig)
			{
				OutWhy = "ordinary round differed after trip:\n  want: " + Base.RoundSig + "\n  got : " + Got;
				return false;
			}
		}
		if (SaltRush && !Base.RaceSig.empty())
		{
			const std::string Got = RunRaceSig(Game, Repo, *SaltRush);
			if (Got != Base.RaceSig)
			{
				OutWhy = "race differed after trip:\n  want: " + Base.RaceSig + "\n  got : " + Got;
				return false;
			}
		}
		return true;
	}

	void ApplyRandomLadders(FTripBook& Book, FRandomStream& Rng, FName Car, FName Driver, bool bFull)
	{
		using namespace TripLadders;
		const int32 CR = bFull ? CarSteps : Rng.RandRange(0, CarSteps);
		const int32 DR = bFull ? DriverSteps : Rng.RandRange(0, DriverSteps);
		SetRank(Car, CR);
		SetRank(Driver, DR);
		Pick(TEXT("Gun"), Car, Rng.RandRange(0, 3));
		Pick(TEXT("Special"), Driver, Rng.RandRange(0, 1));
		if (bFull || Rng.FRand() < .55f)
		{
			const int32 LenIdx = Rng.RandHelper(Cars().Num());
			SetRank(Cars()[LenIdx], CarSteps);
			Pick(TEXT("Lent"), "All", LenIdx + 1);
		}
		else Pick(TEXT("Lent"), "All", 0);
		if (bFull || Rng.FRand() < .55f)
		{
			const int32 PasIdx = Rng.RandHelper(Drivers().Num());
			SetRank(Drivers()[PasIdx], DriverSteps);
			Pick(TEXT("Rides"), "All", PasIdx + 1);
		}
		else Pick(TEXT("Rides"), "All", 0);
		if (Rng.FRand() < .2f) TryRule = Rng.RandRange(1, Cars().Num());
	}

	void PackLuggage(FTripBook& Book, const TArray<FName>& Bags, FRandomStream& Rng, bool bAll)
	{
		for (const FName Key : Bags) Book.SetNote(Key, (bAll || Rng.FRand() < .45f) ? 1.f : 0.f);
	}

	void GiveAllSouvenirs(ARoadTrip& T, const TArray<FName>& Souvenirs, int32 Copies = 1)
	{
		for (const FName S : Souvenirs) T.Meta.Give(T, S, Copies);
		T.Meta.Sets.Recount(T, T.Meta);
		T.Meta.Refresh(T);
	}

	void BrowseGarageMidTrip(FExtraSession& S, FRandomStream& Rng, bool bStartDare, const TArray<FDareInfo>& Dares, FName& OutLaunchedDare)
	{
		ARoadTrip* T = S.T;
		if (!T || T->bStopping) return;
		if (Rng.FRand() < .5f)
		{
			S.Tap(EKeys::Escape);
			if (!S.Step(1.f / 60.f, true)) return;
			S.Tap(EKeys::G);
		}
		else
		{
			T->Pages.Open(*T);
		}
		if (!S.Step(1.f / 60.f, true)) return;

		static const FTripPages::EPage Shelves[] = {
			FTripPages::Dares, FTripPages::Daily, FTripPages::Vacation, FTripPages::Ranks,
			FTripPages::Secrets, FTripPages::Scrapbook, FTripPages::Shop, FTripPages::Album,
			FTripPages::Goals, FTripPages::Home, FTripPages::Routes
		};
		for (int32 i = 0; i < 4 && T->Pages.IsOpen() && !T->bStopping; ++i)
		{
			const FTripPages::EPage Shelf = Shelves[Rng.RandHelper(UE_ARRAY_COUNT(Shelves))];
			if (FTripPages::Exists(Shelf))
			{
				T->Pages.TurnTo(Shelf);
				if (!S.Step(1.f / 60.f, true)) return;
				S.Tap(EKeys::F);
				if (!S.Step(1.f / 60.f, true)) return;
				S.Tap(EKeys::Right);
				if (!S.Step(1.f / 60.f, true)) return;
			}
		}

		if (bStartDare && Dares.Num() && T->Pages.IsOpen() && !T->bStopping)
		{
			T->Pages.TurnTo(FTripPages::Dares);
			if (!S.Step(1.f / 60.f, true)) return;
			if (FTripTilePage* Page = TheTripDares().Page(ETripShelf::Dares))
			{
				const TArray<FTripTile> Tiles = Page->Tiles(0);
				if (Tiles.Num())
				{
					const FTripTile& Pick = Tiles[Rng.RandHelper(Tiles.Num())];
					if (Page->Take(*T, Pick))
					{
						OutLaunchedDare = Pick.Name;
						(void)S.Step(1.f / 60.f, true);
						return;
					}
				}
			}
		}
		if (T->Pages.IsOpen() && !T->bStopping) S.Tap(EKeys::Escape);
		if (!S.Step(1.f / 60.f, true)) return;
		if (T->bPauseTrip && !T->bStopping) S.Tap(EKeys::Escape);
		(void)S.Step(1.f / 60.f, true);
	}

	bool DoSaveAndContinue(FExtraSession& S, const FString& Switches, uint64 Seed, bool bAlterLuggageBeforeResume, const TArray<FName>& Bags)
	{
		ARoadTrip* T = S.T;
		if (!T || T->IsOver() || T->bAtFinish || T->Journey.IsBetween() || T->News.RoundSeconds < 21.f) return true;
		const double SavedExact = T->News.ExactSeconds;
		TripDares::FOver DareBefore; const bool bHadDare = TripDares::Is(DareBefore);
		const int32 GunsBefore = T->Arms()->Load.Weapons.Num();
		const float PackBefore = TripDares::Packed();

		if (!FTripSave::Keep(*T)) return true;
		if (!FTripSave::Has()) return S.Fail("FTripSave::Keep succeeded but Has() is false");

		S.TearDown();
		if (bAlterLuggageBeforeResume)
		{
			FTripBook& Book = FTripBook::Get();
			for (const FName K : Bags) Book.SetNote(K, Book.Note(K) > 0.f ? 0.f : 1.f);
		}
		TripDares::Want(NAME_None);
		FTripSave::GoOnNext();
		if (!S.Open(Switches, Seed)) return false;

		if (S.T->News.ExactSeconds < SavedExact - 1e-4)
			return S.Fail("ExactSeconds regressed after save/continue");
		if (bHadDare)
		{
			TripDares::FOver DareAfter;
			if (!TripDares::Is(DareAfter) || DareAfter.Name != DareBefore.Name)
				return S.Fail("active dare lost after save/continue");
			if (GunsBefore == 0 && S.T->Arms()->Load.Weapons.Num() != 0)
				return S.Fail("Unarmed dare gained weapons after save/continue");
		}
		else if (bAlterLuggageBeforeResume && FMath::Abs(TripDares::Packed() - PackBefore) > 0.01f)
		{
			return S.Fail("packed luggage pay changed after save/continue when garage checkboxes changed");
		}
		return S.Step(1.f / 60.f, true);
	}

	int FuzzOneExtraTrip(const std::string& Repo, FCachedMap* Coast, FCachedMap* SaltRush, const FExactSnapshot& Base, int Seed, bool bVerbose)
	{
		FHarnessFiles::Saved = "/tmp/tripfuzzextras/" + std::to_string(getpid()) + "_" + std::to_string(Seed) + "/";
		FGameSettings::Get().DefaultKeys();
		ResetAllTripState();

		UGameInstance* Game = MakeGameInstance(Repo);
		FCachedMap* Blank = LoadBlankMap();
		if (!Blank) { std::printf("FAIL seed=%d: could not load Blank\n", Seed); return 1; }

		FTripBook& Book = FTripBook::Get();
		Book.Forget();
		Book.OpenAll();
		Book.Pay(50000);
		if (Seed % 2 == 0) Book.BuyAll();

		const TArray<FDareInfo> Dares = ReadDares();
		const TArray<FName> Bags = ReadLuggageKeys();
		const TArray<FName> Souvenirs = AllSouvenirs();
		const TArray<FTripRoute>& Routes = TripRoutes::All();
		const TArray<FTripLevel>& Levels = TripRoutes::Levels();
		const TArray<FName>& Cars = TripLadders::Cars();
		const TArray<FName>& Drivers = TripLadders::Drivers();

		FRandomStream Rng(Seed * 104729 + 31);
		const int32 Profile = (Seed - 1) % 8;

		if (Seed % 3 == 0 && Dares.Num())
		{
			TMap<FName, float> Trophy;
			Trophy.Add(FName("Dare@DucksOnly"), 1.f);
			Trophy.Add(FName(*(TEXT("Dare@") + Dares[Rng.RandHelper(Dares.Num())].Name.ToString())), 1.f);
			Book.Finish(Trophy, "Buggy", "NanaNitro", true);
		}

		const FName CarName = Cars[(Seed - 1) % Cars.Num()];
		const FName DriverName = Drivers[(Seed * 3) % Drivers.Num()];
		const FTripRoute& Route = Routes[(Seed - 1) % Routes.Num()];
		const FTripLevel& Level = Levels[(Seed / Routes.Num()) % Levels.Num()];
		Book.Pick("Car", CarName);
		Book.Pick("Driver", DriverName);
		Book.Pick("Route", Route.Name);
		Book.Pick("Level", Level.Name);
		if (Seed % 3 == 1 && FTripSets::All().Num()) Book.Pick("Badge", FTripSets::All()[Rng.RandHelper(FTripSets::All().Num())].Name);

		TripSettings::GoalSeconds = 110.f;
		TripSettings::BossPeriod = 22.f;
		TripSettings::BossGoal = 4;
		TripSettings::XpRate = 4.f;
		TripSettings::ShowEvery = 16.f;
		TripSettings::PrizeTime = 16.f;
		TripSettings::BossLength = 8.f;
		TripSettings::BossLasts = 3.f;
		TripSettings::BossTires = 10.f;

		const FDareInfo* ActiveDare = nullptr;
		const bool bAllSouvenirs = (Profile == 2 || Profile == 7);
		const bool bAllLuggage = (Profile == 1 || (Profile == 7 && Seed % 2 == 0));

		if (Profile == 0 || Profile == 5 || Profile == 6 || (Profile == 7 && Seed % 2 == 1))
		{
			if (Profile == 6 && Seed % 16 == 6)
			{
				TArray<int32> BossIdx;
				for (int32 i = 0; i < Dares.Num(); ++i) if (Dares[i].bBoss) BossIdx.Add(i);
				ActiveDare = BossIdx.Num() ? &Dares[BossIdx[Rng.RandHelper(BossIdx.Num())]] : &Dares[0];
			}
			else
			{
				ActiveDare = &Dares[((Seed - 1) / 8 + Profile * 7) % Dares.Num()];
			}
			TripDares::Want(ActiveDare->Name);
			ApplyRandomLadders(Book, Rng, ActiveDare->Car, ActiveDare->Driver, Profile == 7);
		}
		else
		{
			ApplyRandomLadders(Book, Rng, CarName, DriverName, Profile == 2 || Profile == 7);
			PackLuggage(Book, Bags, Rng, bAllLuggage);
		}

		FExtraSession S;
		S.Game = Game; S.Repo = Repo; S.Blank = Blank;
		const FString Switches = FString::Printf(TEXT("-TripSeed=%d"), Seed);
		if (!S.Open(Switches, uint64(Seed)))
		{
			std::printf("FAIL seed=%d profile=%d: %s\n", Seed, Profile, S.FailReason.c_str());
			S.TearDown();
			return 1;
		}
		if (bAllSouvenirs) GiveAllSouvenirs(*S.T, Souvenirs, (Seed % 4 == 0) ? 2 : 1);

		static const FName DriverKinds[] = { "evening", "regular", "fan", "good" };
		const FName BotWho = DriverKinds[Seed % 4];
		const bool bPerson = FTripPerson::IsPerson(BotWho);
		FTripPerson Person;
		FTripBot Bot;
		if (bPerson) Person.Reset(BotWho, Seed);
		else { Bot.Who = BotWho; Bot.Dice.Initialize(Seed * 13 + 7); }

		const float Dt = 1.f / 60.f;
		const int32 MaxSteps = 2200;
		bool bDidSave1 = false, bDidSave2 = false, bDidGarage = false, bDidSameStep = false, bDidSecret = false;
		bool bLaunchedDare = false;
		FName LaunchedDareName;
		float CardWait = 0.f;

		for (int32 StepNo = 0; StepNo < MaxSteps; ++StepNo)
		{
			ARoadTrip* T = S.T;
			if (T->bStopping)
			{
				if (bLaunchedDare)
				{
					bLaunchedDare = false;
					S.TearDown();
					if (!S.Open(Switches, uint64(Seed + 5000))) goto fail;
					T = S.T;
					TripDares::FOver NowD;
					if (!TripDares::Is(NowD) || NowD.Name != LaunchedDareName)
					{
						S.Fail("dare launched from running trip did not start as expected");
						goto fail;
					}
					if (bAllSouvenirs) GiveAllSouvenirs(*T, Souvenirs, 1);
					continue;
				}
				break;
			}

			const bool bAllowDie = (Profile == 5 && bDidSameStep);
			if (!bAllowDie && !T->IsOver() && T->Health < T->MaxHealth * .6f) T->Health = T->MaxHealth;

			if (T->Journey.IsBetween()) { if (!S.Step(Dt, true)) goto fail; continue; }
			if (T->bAtFinish || T->IsOver())
			{
				for (int32 i = 0; i < 65 && (T->bAtFinish || T->IsOver()) && !T->bStopping; ++i)
					if (!S.Step(Dt, true)) goto fail;
				if (!T->bStopping && !S.CloseAllModals()) goto fail;
				break;
			}
			if (T->IsPicking())
			{
				CardWait += Dt;
				if (!bDidSave2 && T->News.RoundSeconds > 23.f && (Profile == 1 || Profile == 7))
				{
					bDidSave2 = true;
					if (!DoSaveAndContinue(S, Switches, uint64(Seed + 700), Profile == 1, Bags)) goto fail;
					CardWait = 0.f;
					continue;
				}
				if (T->Pages.Deck.IsReady())
				{
					if (CardWait > .6f) S.Tap(EKeys::Enter);
					else S.Tap(Rng.FRand() < .4f ? EKeys::P : Rng.FRand() < .5f ? EKeys::R : EKeys::One);
				}
				if (!S.Step(Dt, true)) goto fail;
				if (!T->IsPicking()) CardWait = 0.f;
				continue;
			}

			if (bPerson) Person.Drive(*T, Dt);
			else Bot.Drive(*T, Dt);

			if (T->Meta.Special.Charge >= 1.f && StepNo % 45 == 0)
				S.Tap(FGameSettings::Get().KeyOf(EAct::Item1, false));
			TripCurios::bPretendBrake = (bAllSouvenirs && StepNo % 180 == 90);

			if ((Profile == 3 || Profile == 7) && !bDidSecret && StepNo == 400)
			{
				bDidSecret = true;
				const int32 ZCount = T->Land->AllZones().Num();
				T->Visit((Seed + StepNo) % FMath::Max(ZCount, 1));
				if (!S.Step(Dt, true)) goto fail;
				TripSecrets::TeleportTo(*T);
				for (int32 k = 0; k < 20 && !T->bStopping && !T->IsOver(); ++k) if (!S.Step(Dt, true)) goto fail;
				if (!T->bStopping && !T->IsOver() && T->News.RoundSeconds > 21.f)
					if (!DoSaveAndContinue(S, Switches, uint64(Seed + 300), false, Bags)) goto fail;
				if (S.T && !S.T->bStopping && !S.T->IsOver())
				{
					TripSecrets::CompleteNow(*S.T);
					if (!S.Step(Dt, true)) goto fail;
				}
				continue;
			}

			if (!bDidGarage && StepNo == 900)
			{
				bDidGarage = true;
				const bool bLaunch = (Profile == 4);
				BrowseGarageMidTrip(S, Rng, bLaunch, Dares, LaunchedDareName);
				if (!S.FailReason.empty()) goto fail;
				if (bLaunch && !LaunchedDareName.IsNone()) bLaunchedDare = true;
				continue;
			}

			if (!bDidSave1 && T->News.RoundSeconds > 24.f && StepNo >= 1450)
			{
				bDidSave1 = true;
				if (Seed % 2 == 1) { S.Tap(EKeys::Escape); if (!S.Step(Dt, true)) goto fail; }
				if (!DoSaveAndContinue(S, Switches, uint64(Seed + 200), Profile == 1 || Profile == 7, Bags)) goto fail;
				continue;
			}

			if (Profile == 5 && !bDidSameStep && ActiveDare && StepNo == 1800)
			{
				bDidSameStep = true;
				T->Feel.SafeUntil = -1.;
				T->Moment.HoldLeft = 0.f;
				T->Meta.Best(ActiveDare->Count, ActiveDare->Amount);
				T->Meta.Count(ActiveDare->Count, ActiveDare->Amount);
				if (Seed % 16 < 8)
				{
					T->HurtCar(1e7f, TEXT("Trip SameStepBreak"), nullptr);
				}
				else
				{
					T->Health = 1.f;
					T->Meta.Souvenirs.RemoveAll([](const FTripHas& H) { return H.Name == "SecondSpare"; });
					for (int32 k = 0; k < 12; ++k)
						T->Send("Surfer", FVector2f(float(T->Car()->GetActorLocation().X), float(T->Car()->GetActorLocation().Y)), 50.f);
				}
				if (!S.Step(Dt, true)) goto fail;
				continue;
			}

			if (Profile == 6 && !bDidSameStep && ActiveDare && StepNo == 1800)
			{
				bDidSameStep = true;
				if (!T->BossId) T->SkipToBoss();
				if (!S.Step(Dt, true)) goto fail;
				if (S.T && !S.T->IsOver() && !S.T->bAtFinish)
				{
					if (!ActiveDare->bBoss)
					{
						S.T->Meta.Best(ActiveDare->Count, ActiveDare->Amount);
						S.T->Meta.Count(ActiveDare->Count, ActiveDare->Amount);
					}
					else
					{
						S.T->Meta.Best(ActiveDare->Count, FMath::Max(ActiveDare->Amount - 1.f, 0.f));
						S.T->Meta.Count(ActiveDare->Count, FMath::Max(ActiveDare->Amount - 1.f, 0.f));
					}
					if (FSurfer* Boss = S.T->BossId ? S.T->Crowd()->Find(S.T->BossId) : nullptr)
						S.T->Crowd()->Hurt(*Boss, Boss->Health + 1000.f, { INDEX_NONE, "SquirtGun" });
					else
						S.T->BeatBoss();
					if (!S.Step(Dt, true)) goto fail;
				}
				continue;
			}

			if (StepNo % 120 == 55)
			{
				const FKey& K = ExtraKeys()[Rng.RandHelper(ExtraKeys().Num())];
				if (K != EKeys::Escape && K != EKeys::Gamepad_FaceButton_Right) S.Tap(K);
			}

			if (!S.Step(Dt, StepNo % 15 == 0)) goto fail;
		}

		TripCurios::bPretendBrake = false;
		S.TearDown();
		{
			std::string PostWhy;
			if (!CheckPostTripRoundAndRace(Game, Repo, Coast, SaltRush, Base, PostWhy))
			{
				std::printf("FAIL seed=%d profile=%d: %s\n", Seed, Profile, PostWhy.c_str());
				std::fflush(stdout);
				return 1;
			}
		}
		if (bVerbose)
		{
			std::printf("PASS seed=%d profile=%d car=%s driver=%s dare=%s allLug=%d allSouv=%d\n",
				Seed, Profile, ToUtf8(*CarName.ToString()).c_str(), ToUtf8(*DriverName.ToString()).c_str(),
				ActiveDare ? ToUtf8(*ActiveDare->Name.ToString()).c_str() : "none", int(bAllLuggage), int(bAllSouvenirs));
			std::fflush(stdout);
		}
		return 0;

	fail:
		TripCurios::bPretendBrake = false;
		std::printf("FAIL seed=%d profile=%d car=%s driver=%s dare=%s: %s\n",
			Seed, Profile, ToUtf8(*CarName.ToString()).c_str(), ToUtf8(*DriverName.ToString()).c_str(),
			ActiveDare ? ToUtf8(*ActiveDare->Name.ToString()).c_str() : "none", S.FailReason.c_str());
		std::fflush(stdout);
		S.TearDown();
		return 1;
	}

	int RunExtraRegressions(const std::string& Repo, const std::string& MapsDir, FTripCheck* CheckOut = nullptr)
	{
		int LocalFailed = 0;
		const auto Say = [&](bool bGood, const std::string& What)
		{
			if (CheckOut) (*CheckOut)(bGood, What);
			else { LocalFailed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); }
		};

		FHarnessFiles::Saved = "/tmp/tripfuzzextras/regress_" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo);
		FCachedMap* Blank = LoadBlankMap();
		FCachedMap* Coast = MapsDir.empty() ? nullptr : LoadCachedMap(MapsDir, "Coast");
		FCachedMap* SaltRush = MapsDir.empty() ? nullptr : LoadCachedMap(MapsDir, "SaltRush");
		FExactSnapshot Base;
		if (Coast && SaltRush)
		{
			const bool bBase = ComputeFreshBaseline(Repo, Coast, SaltRush, Base);
			Say(bBase, "fresh-game baseline computed for Coast round and SaltRush race");
			if (!bBase) return CheckOut ? CheckOut->Failed : LocalFailed;
		}

		UGameInstance* Game = MakeGameInstance(Repo);

		// Regress 1: DucksOnly trophy (CritDamage +0.04) must ADD to CritDamage (2.54x), never overwrite 2.5x down to 0.04x
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get();
			Book.Forget(); Book.OpenAll();
			TMap<FName, float> Done; Done.Add("Dare@DucksOnly", 1.f);
			Book.Finish(Done, "Buggy", "NanaNitro", true);
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=101"), 101) && S.Step(1.f / 60.f, true);
			const float CritNoEff = bOk ? S.T->Arms()->Load.Power.CritDamage : 0.f;
			if (bOk) { S.T->Arms()->Load.Give("CriticalHits", 3); bOk = S.Step(1.f / 60.f, true); }
			const float CritWithEff = bOk ? S.T->Arms()->Load.Power.CritDamage : 0.f;
			Say(bOk && CritNoEff >= 2.53f && CritWithEff >= 3.03f,
				"regress1: DucksOnly trophy adds +4% CritDamage instead of overwriting to 0.04x (" + std::to_string(CritNoEff) + " / " + std::to_string(CritWithEff) + ")");
			S.TearDown();
		}

		// Regress 2: PocketSize (CarSize -0.55), ExtraLarge (Grow 0.22), WideLoad+GiantMode keep CarSize positive and additive
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripDares::Want("PocketSize");
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=102"), 102) && S.Step(1.f / 60.f, true);
			const float PocketSz = bOk ? S.T->Arms()->Load.Power.CarSize : -9.f;
			S.TearDown();

			ResetAllTripState(); Book.Forget(); Book.OpenAll();
			TripDares::Want("ExtraLarge");
			bool bOk2 = S.Open(TEXT("-TripSeed=103"), 103) && S.Step(1.f / 60.f, true);
			const float ExtraSz0 = bOk2 ? S.T->Arms()->Load.Power.CarSize : -9.f;
			S.TearDown();

			ResetAllTripState(); Book.Forget(); Book.OpenAll();
			bool bOk3 = S.Open(TEXT("-TripSeed=104"), 104);
			if (bOk3) { S.T->Meta.Give(*S.T, "WideLoad", 1); S.T->Arms()->Load.Give("GiantMode", 1); bOk3 = S.Step(1.f / 60.f, true); }
			const float WideGiant = bOk3 ? S.T->Arms()->Load.Power.CarSize : -9.f;
			S.TearDown();

			Say(bOk && bOk2 && bOk3 && PocketSz > 0.4f && PocketSz < 0.6f && ExtraSz0 >= 0.99f && WideGiant >= 1.44f,
				"regress2: CarSize stays positive and additive on PocketSize (" + std::to_string(PocketSz) + "), ExtraLarge (" + std::to_string(ExtraSz0) + "), WideLoad+GiantMode (" + std::to_string(WideGiant) + ")");
		}

		// Regress 3: Save & continue on Unarmed dare keeps car unarmed, and changing luggage checkboxes before resume keeps packed luggage
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripDares::Want("BumperCars");
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=105"), 105);
			for (int i = 0; bOk && i < 1400; ++i) { S.T->Health = S.T->MaxHealth; if (S.T->IsPicking()) S.T->Choose(0); bOk = S.Step(1.f / 60.f, false); }
			if (bOk) bOk = (S.T->Arms()->Load.Weapons.Num() == 0) && DoSaveAndContinue(S, TEXT("-TripSeed=105"), 105, false, {});
			const bool bStillUnarmed = bOk && S.T->Arms()->Load.Weapons.Num() == 0;
			S.TearDown();

			const TArray<FName> Bags = ReadLuggageKeys();
			ResetAllTripState(); Book.Forget(); Book.OpenAll();
			for (const FName K : Bags) Book.SetNote(K, 1.f);
			bool bOk2 = S.Open(TEXT("-TripSeed=106"), 106);
			for (int i = 0; bOk2 && i < 1400; ++i) { S.T->Health = S.T->MaxHealth; if (S.T->IsPicking()) S.T->Choose(0); bOk2 = S.Step(1.f / 60.f, false); }
			if (bOk2) bOk2 = DoSaveAndContinue(S, TEXT("-TripSeed=106"), 106, true, Bags);
			S.TearDown();
			Say(bStillUnarmed && bOk2, "regress3: save/continue keeps Unarmed dare unarmed and preserves packed luggage");
		}

		// Regress 4: Leaving a Dare cleans FTripDares and FWeaponShow, and ordinary round + race match fresh baseline to the exact digit
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripDares::Want("OnFumes");
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=107"), 107);
			for (int i = 0; bOk && i < 180; ++i) { S.T->Health = S.T->MaxHealth; if (S.T->IsPicking()) S.T->Choose(0); bOk = S.Step(1.f / 60.f, true); }
			S.TearDown();
			std::string Why;
			const bool bClean = bOk && CheckPostTripRoundAndRace(Game, Repo, Coast, SaltRush, Base, Why);
			if (!bClean) std::printf("      %s\n", Why.c_str());
			Say(bClean, "regress4: leaving a dare leaves zero leaked statics and exact-digit Coast round & SaltRush race");
		}

		// Regress 5: Winning a dare in the exact same step surfers hit the car does not wreck the won dare
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripDares::Want("BumperCars");
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=108"), 108);
			for (int i = 0; bOk && i < 60; ++i) { S.T->Health = S.T->MaxHealth; bOk = S.Step(1.f / 60.f, true); }
			if (bOk)
			{
				S.T->Feel.SafeUntil = -1.;
				S.T->Health = 1.f;
				S.T->Meta.Souvenirs.RemoveAll([](const FTripHas& H) { return H.Name == "SecondSpare"; });
				S.T->Meta.Count("Rammed", 550.f);
				for (int32 k = 0; k < 12; ++k)
					S.T->Send("Surfer", FVector2f(float(S.T->Car()->GetActorLocation().X), float(S.T->Car()->GetActorLocation().Y)), 50.f);
				bOk = S.Step(1.f / 60.f, true);
				TripDares::FOver D;
				bOk = bOk && TripDares::Is(D) && D.bMet && S.T->bAtFinish && !S.T->IsOver();
			}
			S.TearDown();
			Say(bOk, "regress5: winning a dare on the same step surfers hit the car does not wreck the won dare");
		}

		// Regress 6: Starting a dare out of a running trip from the mid-trip Garage switches cleanly to the dare
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=109"), 109);
			for (int i = 0; bOk && i < 120; ++i) { S.T->Health = S.T->MaxHealth; if (S.T->IsPicking()) S.T->Choose(0); bOk = S.Step(1.f / 60.f, true); }
			if (bOk)
			{
				S.T->Pages.Open(*S.T, FTripPages::Dares);
				bOk = S.Step(1.f / 60.f, true);
				FTripTilePage* Page = TheTripDares().Page(ETripShelf::Dares);
				if (bOk && Page && Page->Tiles(0).Num() > 1)
				{
					const FTripTile Target = Page->Tiles(0)[1];
					bOk = Page->Take(*S.T, Target) && S.T->bStopping;
					S.TearDown();
					if (bOk) bOk = S.Open(TEXT("-TripSeed=110"), 110) && S.Step(1.f / 60.f, true);
					TripDares::FOver D;
					bOk = bOk && TripDares::Is(D) && D.Name == Target.Name;
				}
				else bOk = false;
			}
			S.TearDown();
			Say(bOk, "regress6: starting a dare out of a running trip from mid-trip Garage works cleanly");
		}

		// Regress 7: TripDares::Swap must not delete weapons when fewer replacements exist than carried weapons
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripDares::Want("DucksOnly");
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=111"), 111) && S.Step(1.f / 60.f, true);
			const int32 BeforeGuns = bOk ? S.T->Arms()->Load.Weapons.Num() : 0;
			if (bOk)
			{
				bool bRan = false;
				if (UTunePanel* Panel = Game->GetSubsystem<UTunePanel>())
					for (const FTunePage& P : Panel->Pages)
						if (P.Name == TEXT("Road Trip dares"))
							for (const FTuneLine& L : P.Lines)
								if (L.Name.Contains(TEXT("Turn all weapons")) && L.Press) { L.Press(); bRan = true; }
				bOk = bRan && S.Step(1.f / 60.f, true);
			}
			const int32 AfterGuns = bOk ? S.T->Arms()->Load.Weapons.Num() : 0;
			S.TearDown();
			Say(bOk && BeforeGuns > 0 && AfterGuns == BeforeGuns,
				"regress7: TripDares::Swap keeps weapons when no replacements are allowed (" + std::to_string(BeforeGuns) + " -> " + std::to_string(AfterGuns) + ")");
		}

		// Regress 8: Starting a dare from mid-trip Garage during a Vacation stop launches the dare instead of bouncing to Vacation map
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			TripVacation::Begin("LongWeekend", 42);
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=112"), 112);
			if (bOk)
			{
				bOk = TripVacation::Choose(*S.T, 0) && S.T->bStopping;
				S.TearDown();
			}
			if (bOk) bOk = S.Open(TEXT("-TripSeed=113"), 113) && S.Step(1.f / 60.f, true) && TripVacation::IsStop(TripDares::Running());
			if (bOk)
			{
				S.T->Pages.Open(*S.T, FTripPages::Dares);
				bOk = S.Step(1.f / 60.f, true);
				FTripTilePage* Page = TheTripDares().Page(ETripShelf::Dares);
				if (bOk && Page && Page->Tiles(0).Num() > 1)
				{
					const FTripTile Target = Page->Tiles(0)[1];
					bOk = Page->Take(*S.T, Target) && S.T->bStopping;
					S.TearDown();
					if (bOk) bOk = S.Open(TEXT("-TripSeed=114"), 114) && S.Step(1.f / 60.f, true);
					TripDares::FOver D;
					bOk = bOk && TripDares::Is(D) && D.Name == Target.Name;
				}
				else bOk = false;
			}
			S.TearDown();
			TripVacation::GoHome();
			Say(bOk, "regress8: launching a dare from mid-trip Garage during a Vacation stop starts that dare");
		}

		// Regress 9: SlowLearner luggage (-25% XP) actually reduces XP gained instead of being ignored when Gain < 0
		{
			ResetAllTripState();
			FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.OpenAll();
			FExtraSession S; S.Game = Game; S.Repo = Repo; S.Blank = Blank;
			bool bOk = S.Open(TEXT("-TripSeed=115"), 115) && S.Step(1.f / 60.f, true);
			if (bOk) { S.T->TakeStars(100.f, 0); bOk = S.Step(1.f / 60.f, true); }
			const int32 BaseXp = bOk ? S.T->Xp : 0;
			S.TearDown();

			ResetAllTripState(); Book.Forget(); Book.OpenAll();
			Book.SetNote("Luggage.SlowLearner", 1.f);
			bool bOk2 = S.Open(TEXT("-TripSeed=115"), 115) && S.Step(1.f / 60.f, true);
			if (bOk2) { S.T->TakeStars(100.f, 0); bOk2 = S.Step(1.f / 60.f, true); }
			const int32 SlowXp = bOk2 ? S.T->Xp : 0;
			S.TearDown();
			Say(bOk && bOk2 && BaseXp >= 90 && SlowXp < BaseXp - 15 && SlowXp >= 0,
				"regress9: SlowLearner luggage (-25% XP) reduces XP gained (" + std::to_string(BaseXp) + " -> " + std::to_string(SlowXp) + ")");
		}

		if (!CheckOut) std::printf("%d failed\n", LocalFailed);
		return CheckOut ? CheckOut->Failed : (LocalFailed ? 1 : 0);
	}
}

static FTripMore FuzzExtrasMore("fuzzextras", [](FTripCheck& Say)
{
	RunExtraRegressions("..", "", &Say);
});

int TestTripFuzzExtras(const std::string& Repo, const std::vector<std::string>& Args)
{
	bool bRegress = false;
	int OnlySeed = 0;
	int Trips = 24;
	int FirstSeed = 1;
	int Positional = 0;
	std::string MapsDir = Repo + "/harness/maps";
	std::string OutFile;
	for (const std::string& A : Args)
	{
		if (A == "--regress") bRegress = true;
		else if (A.rfind("--seed=", 0) == 0) OnlySeed = std::atoi(A.c_str() + 7);
		else if (A.rfind("maps=", 0) == 0) MapsDir = A.substr(5);
		else if (A.rfind("--out=", 0) == 0) OutFile = A.substr(6);
		else if (Positional == 0) { Trips = std::max(1, std::atoi(A.c_str())); ++Positional; }
		else if (Positional == 1) { FirstSeed = std::max(1, std::atoi(A.c_str())); ++Positional; }
	}
	if (bRegress) return RunExtraRegressions(Repo, MapsDir, nullptr);

	FStage::Wake(Repo);
	LoadBlankMap();
	FCachedMap* Coast = LoadCachedMap(MapsDir, "Coast");
	FCachedMap* SaltRush = LoadCachedMap(MapsDir, "SaltRush");
	if (!Coast || !SaltRush)
	{
		std::printf("FAIL: missing Coast or SaltRush maps in %s\n", MapsDir.c_str());
		return 1;
	}
	FExactSnapshot Base;
	if (!ComputeFreshBaseline(Repo, Coast, SaltRush, Base))
	{
		std::printf("FAIL: could not compute fresh-game baseline for Coast and SaltRush\n");
		return 1;
	}
	if (OnlySeed > 0) return FuzzOneExtraTrip(Repo, Coast, SaltRush, Base, OnlySeed, true);

	const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	std::map<pid_t, int> Running;
	int Next = FirstSeed;
	const int Last = FirstSeed + Trips - 1;
	int Done = 0, Failed = 0;
	std::fflush(stdout); std::fflush(stderr);

	while (Next <= Last || !Running.empty())
	{
		while (Next <= Last && int(Running.size()) < AtOnce)
		{
			const int Seed = Next++;
			const pid_t P = fork();
			if (P < 0) { std::perror("fork"); return 1; }
			if (P == 0) _exit(FuzzOneExtraTrip(Repo, Coast, SaltRush, Base, Seed, false));
			Running[P] = Seed;
		}
		if (Running.empty()) break;
		int St = 0;
		const pid_t P = wait(&St);
		if (P < 0) break;
		const int Seed = Running[P];
		Running.erase(P);
		++Done;
		if (!WIFEXITED(St) || WEXITSTATUS(St) != 0)
		{
			++Failed;
			if (WIFSIGNALED(St)) std::printf("FAIL seed=%d: crashed with signal %d\n", Seed, WTERMSIG(St));
			std::fflush(stdout);
		}
		if (Done % 25 == 0 || Done == Trips)
		{
			std::printf("tripfuzzextras progress: %d / %d done (seeds %d..%d), %d failed\n", Done, Trips, FirstSeed, Last, Failed);
			std::fflush(stdout);
		}
	}
	if (!OutFile.empty())
	{
		std::ofstream Out(OutFile, std::ios::app);
		Out << "seeds=" << FirstSeed << ".." << Last << " done=" << Done << " failed=" << Failed
			<< " round_base=" << Base.RoundSig << " race_base=" << Base.RaceSig << "\n";
	}
	std::printf("%d trips, %d failed\n", Done, Failed);
	return Failed ? 1 : 0;
}
