#include "Stage.h"
#include "BuggyPawn.h"
#include "DriveGameMode.h"
#include "GameFramework/PlayerController.h"
#include "MapActors.h"
#include "RaceGameMode.h"
#if __has_include("RaceFeel.h")
#include "RaceFeel.h"
#else
struct FRaceFeel {};
#endif
#include "RaceTrack.h"
#include "RoadTrip.h"
#include "Sea.h"
#include "TideWorld.h"
#include <cstdio>
#include <fstream>

void AllGameClasses();
UWorld* FStage::World = nullptr; FName FStage::Wanted; bool FStage::bQuit = false; int32 FStage::QuitCode = 0;
namespace
{
	std::string RepoDir; FString MapName; FGround Ground; TSharedPtr<FJsonObject> Info; std::vector<FBox> PieceBox;
	FVector Cm(const TArray<TSharedPtr<FJsonValue>>& V) { return FVector(V[0]->AsNumber() * 100, -V[1]->AsNumber() * 100, V[2]->AsNumber() * 100); }
	/** A named place. Travel is along its +Y in Blender, which becomes forward in Unreal. */
	FTransform Heading(const FJsonObject& M)
	{
		const auto& R = M.GetArrayField(TEXT("matrix")); const auto At = [&R](int32 r, int32 c) { return R[r]->AsArray()[c]->AsNumber(); };
		return FTransform(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(-At(1, 1), At(0, 1))), 0), FVector(At(0, 3) * 100, -At(1, 3) * 100, At(2, 3) * 100));
	}
	template <class T> T* Place(UWorld* W, const FTransform& At, TFunction<void(T&)> Fill) { T* A = W->SpawnActorDeferred<T>(T::StaticClass(), At); Fill(*A); A->FinishSpawning(At); return A; }

	/**
	 * A track that Game/Tools/stretch_race.py made longer says how it was built, like in make_race_map(), and RaceStretch.cpp, which the harness leaves out, tells the cars.
	 * It has to be there before the cars get their numbers: faster cars only drive on a longer track. Code without longer tracks can't play one.
	 */
	template <class TTrack, class TFeel> void MakeLonger(TTrack& T, const FJsonObject& R)
	{
		const TSharedPtr<FJsonObject>* Longer = nullptr; const bool bLonger = R.TryGetObjectField(TEXT("longer"), Longer);
		if constexpr (requires { T.BuiltLength; T.Moved; TFeel::LongerNow; TFeel::Road; })
		{
			TFeel::LongerNow = 1.f; TFeel::Road = &T; if (!bLonger) return;
			const FJsonObject& O = **Longer; T.BuiltLength = float(O.GetNumberField(TEXT("length")));
			for (const auto& X : O.GetArrayField(TEXT("stations"))) T.BuiltStations.Add(float(X->AsNumber()));
			for (const auto& X : O.GetArrayField(TEXT("points"))) T.BuiltPoints.Add(Cm(X->AsArray()));
			for (const auto& M : O.GetObjectField(TEXT("moved"))->Values) T.Moved.Add(FName(*FString(M.Key)), Cm(M.Value->AsArray()));
			TFeel::LongerNow = T.Length / T.BuiltLength;
		}
		else if (bLonger) HarnessFail("this game code doesn't know longer tracks yet", __FILE__, __LINE__);
	}

	/** The course as numbers, like make_race_map() in Game/Tools/build_race.py. A breakaway bridge stops nobody until it falls, and then the game only asks how wide it is. */
	void PlaceTrack(UWorld* W, const FJsonObject& R, const FJsonObject& Marks)
	{
		const auto Spots = [](const FJsonObject& O) { TArray<FVector> V; for (const auto& P : O.GetArrayField(TEXT("points"))) V.Add(Cm(P->AsArray())); return V; };
		const auto Row = [](const FJsonObject& O, const TCHAR* Field) { TArray<float> V; for (const auto& X : O.GetArrayField(Field)) V.Add(float(X->AsNumber())); return V; };
		Place<ARaceTrack>(W, FTransform(), [&](ARaceTrack& T)
		{
			T.TrackName = FName(*MapName); T.Step = float(R.GetNumberField(TEXT("step"))); T.First = float(R.GetNumberField(TEXT("first"))); T.Length = float(R.GetNumberField(TEXT("length")));
			double Lap = 0., LapFrom = 0.; if (R.TryGetNumberField(TEXT("lap"), Lap)) T.Lap = float(Lap); if (R.TryGetNumberField(TEXT("lap_from"), LapFrom)) T.LapFrom = float(LapFrom);
			T.Points = Spots(R); T.Half = Row(R, TEXT("half")); T.Bank = Row(R, TEXT("bank")); T.Shoulder = Row(R, TEXT("shoulder")); T.Bridges = Row(R, TEXT("bridges"));
			for (const auto& X : R.GetArrayField(TEXT("cuts"))) { const FJsonObject& O = *X->AsObject(); FRaceCut C; C.Start = float(O.GetNumberField(TEXT("start"))); C.End = float(O.GetNumberField(TEXT("end"))); C.Length = float(O.GetNumberField(TEXT("length"))); C.Points = Spots(O); C.Half = Row(O, TEXT("half")); T.Cuts.Add(C); }
			for (const auto& X : R.GetArrayField(TEXT("jumps"))) { T.Lips.Add(float(X->AsObject()->GetNumberField(TEXT("lip")))); T.Gaps.Add(float(X->AsObject()->GetNumberField(TEXT("gap")))); }
			UStaticMesh* Span = NewObject<UStaticMesh>(nullptr, TEXT("Breakaway_cargo_span")); Span->Box_ = FBox(FVector(-724, -270, 0), FVector(724, 270, 240)); // as in art/race-coast/source/crossings.py
			for (int32 i = 0; i < T.Bridges.Num(); ++i) T.Spans.Add(Place<AStaticMeshActor>(W, Heading(*Marks.GetObjectField(FString::Printf(TEXT("Pivot %d"), i + 1))), [Span](AStaticMeshActor& A) { A.GetStaticMeshComponent()->SetStaticMesh(Span); A.GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); A.GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); }));
			if (const TSharedPtr<FJsonObject>* Plane; Marks.TryGetObjectField(TEXT("Plane \u2022 parked"), Plane)) T.Spans.Add(Place<AStaticMeshActor>(W, Heading(**Plane), [](AStaticMeshActor& A) { A.GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); A.GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); }));
			TArray<FString> Names; for (const auto& M : Marks.Values) Names.Add(FString(M.Key)); Names.Sort();
			for (const FString& N : Names) { const FJsonObject& M = *Marks.GetObjectField(N); if (N.StartsWith(TEXT("Grid"))) T.Grid.Add(Heading(M)); if (N.StartsWith(TEXT("Item"))) T.Boxes.Add(Heading(M).GetLocation()); }
			MakeLonger<ARaceTrack, FRaceFeel>(T, R);
		});
	}
}
void HarnessFail(const char* What, const char* File, int Line) { std::fflush(stdout); std::fprintf(stderr, "\nHARNESS STOPPED: %s at %s:%d\n", What, File, Line); std::fflush(stderr); std::abort(); }
void FPlatformMisc::RequestExit(bool, const TCHAR*) { FStage::bQuit = true; }
void FPlatformMisc::RequestExitWithStatus(bool, uint8 Code, const TCHAR*) { FStage::bQuit = true; FStage::QuitCode = Code; }
void UGameplayStatics::OpenLevel(const UObject*, FName Level, bool, FString) { UE_LOG(LogTemp, Warning, TEXT("HARNESS: the game wants to open %s, which ends this round here"), *Level.ToString()); FStage::Wanted = Level; FStage::bQuit = true; }

void FStage::Wake(const std::string& Repo)
{
	RepoDir = Repo; FHarnessFiles::Project = Repo + "/Game/"; AllGameClasses(); GEngine = NewObject<UEngine>(); GetDefault<UBuggyTuning>();
	// Written by towers.py and art_meta.py. The game has its own when the art was imported.
	for (const char* Name : { "tower_parts.json", "tower_moves.json", "props.json", "weapon_places.json", "crowd.json", "wildlife.json", "merged.json", "items.json", "storm.json", "drop.json" })
	{
		std::string Text;
		if (FHarnessFiles::Read(FHarnessFiles::Project + "Content/Data/" + Name, Text)) continue;
		if (!FHarnessFiles::Read(std::string(HARNESS_DIR) + "/art/" + Name, Text)) HarnessFail((std::string("missing harness/art/") + Name).c_str(), __FILE__, __LINE__);
		FHarnessFiles::Put(FHarnessFiles::Project + "Content/Data/" + Name, Text);
	}
}

const FTriMesh& FStage::MapMesh() { return Ground.Mesh; }
const FJsonObject& FStage::MapInfo() { return *Info; }

bool FStage::LoadMap(const std::string& Folder, const FString& Map)
{
	MapName = Map;
	// Road Trip's level has no land in it, the game makes that itself. So there is no file for it either. Like Game/Tools/build_blank.py.
	if (Map == TEXT("Blank"))
	{
		static const char* Empty = R"({"pieces":[],"markers":{"PlayerStart":{"matrix":[[1,0,0,0],[0,1,0,0],[0,0,1,17.5],[0,0,0,1]]}},"geysers":[],"race":false,"desert":false,"water":-1000,"low":[-1e10,-1e10,-100],"high":[1e10,1e10,1e4]})";
		Ground = FGround(); PieceBox.clear(); return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(Empty)), Info);
	}
	// Neither has Tower Defense's: ATideLand builds the island when somebody picks it. Like Game/Tools/build_tide.py.
	if (Map == TEXT("Tide"))
	{
		static const char* Empty = R"({"pieces":[],"markers":{"PlayerStart":{"matrix":[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]}},"geysers":[],"race":false,"desert":false,"water":-1.5,"low":[-200,-200,-30],"high":[200,200,600]})";
		Ground = FGround(); PieceBox.clear(); return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(Empty)), Info);
	}
	const std::string Base = Folder + "/" + ToUtf8(*Map); std::string Text; if (!FHarnessFiles::Read(Base + ".json", Text)) return false; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(FString(Text.c_str())); if (!FJsonSerializer::Deserialize(R, Info)) return false;
	std::ifstream F(Base + ".bin", std::ios::binary); int32 N = 0; if (!F.read(reinterpret_cast<char*>(&N), 4)) return false; FTriMesh& M = Ground.Mesh; M.Tris.resize(N); M.Piece.resize(N); std::vector<int32> S(N); F.read(reinterpret_cast<char*>(M.Tris.data()), int64(N) * 36); F.read(reinterpret_cast<char*>(M.Piece.data()), int64(N) * 4); F.read(reinterpret_cast<char*>(S.data()), int64(N) * 4); M.Surface.assign(S.begin(), S.end());
	PieceBox.assign(Info->GetArrayField(TEXT("pieces")).Num(), FBox(ForceInit));
	for (int32 i = 0; i < N; ++i) { FTri& T = M.Tris[i]; for (FVector3f* V : { &T.A, &T.B, &T.C }) { V->X *= 100; V->Y *= -100; V->Z *= 100; PieceBox[M.Piece[i]] += FVector(*V); } std::swap(T.B, T.C); }
	// The map's triangles stop from the side they look to, like in Unreal. A plant's hull and a palm's trunk are real shapes there, which stop from every side.
	M.bOneSide = true; const auto& Pieces = Info->GetArrayField(TEXT("pieces")); M.BothSides.assign(Pieces.Num(), 0);
	for (int32 i = 0; i < Pieces.Num(); ++i) M.BothSides[i] = Pieces[i]->AsObject()->GetStringField(TEXT("role")) == TEXT("trunk");
	M.Build(); return true;
}

bool FStage::Above(const std::string& File, double Metre)
{
	// Four whole numbers and three floats, then height, slope towards the light and kind of ground for every pixel.
	const FVector A = Cm(Info->GetArrayField(TEXT("low"))), B = Cm(Info->GetArrayField(TEXT("high"))), Low(std::min(A.X, B.X), std::min(A.Y, B.Y), 0), High(std::max(A.X, B.X), std::max(A.Y, B.Y), 0), Light = FVector(-0.5, -0.6, 1).GetSafeNormal();
	const double Step = 100 / Metre; const int32 W = int32((High.X - Low.X) / Step), H = int32((High.Y - Low.Y) / Step), Head[2] = { W, H }; const float Place[4] = { float(Low.X / 100), float(Low.Y / 100), float(Metre), float(Info->GetNumberField(TEXT("water"))) }; std::vector<float> Out(size_t(W) * H * 3);
	for (int32 y = 0; y < H; ++y) for (int32 x = 0; x < W; ++x)
	{
		const FVector P(Low.X + (x + .5) * Step, Low.Y + (y + .5) * Step, 0); FTouch T; const bool b = Ground.Mesh.Sweep(P + FVector(0, 0, 30000), P - FVector(0, 0, 10000), 0, T, [](int) { return true; }); float* O = &Out[(size_t(y) * W + x) * 3];
		O[0] = b ? float(T.Point.Z / 100) : -100; O[1] = b ? float(T.Normal | Light) : 1; O[2] = b ? T.Surface : -1;
	}
	std::ofstream F(File, std::ios::binary); F.write(reinterpret_cast<const char*>(Head), 8); F.write(reinterpret_cast<const char*>(Place), 16); F.write(reinterpret_cast<const char*>(Out.data()), Out.size() * 4); return bool(F);
}

UWorld* FStage::Open(const FString& Switches, uint64 Seed)
{
	const char* More = std::getenv("HARNESS_SWITCHES"); // like the switches behind the game's own program
	SeedRandom(Seed); bQuit = false; QuitCode = 0; FCommandLine::Set(Switches + TEXT(" ") + FString(More ? More : "") + FString::Printf(TEXT(" -DataDir=%s/data"), *FString(RepoDir.c_str())));
	UGameInstance* Game = NewObject<UGameInstance>(); UWorld* W = World = NewObject<UWorld>(Game, FName(*MapName)); Game->World_ = W; W->Game_ = Game; W->Map_ = MapName; W->PersistentLevel = NewObject<ULevel>(W); GEngine->GameUserSettings = UGameUserSettings::GetGameUserSettings();
	ULocalPlayer* Player = Game->Player_ = NewObject<ULocalPlayer>(Game); W->Settings_ = W->SpawnActor<AWorldSettings>(); FCoreUObjectDelegates::PreLoadMap.Broadcast(MapName);
	for (size_t i = 0; i < AllClasses_().size(); ++i) if (UClass* C = AllClasses_()[i]; C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(Game)) Game->Sub_(C);
	for (size_t i = 0; i < AllClasses_().size(); ++i) if (UClass* C = AllClasses_()[i]; C->Make && C->CppName != "UWorldSubsystem" && C->IsChildOf(UWorldSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(W)) { auto* S = static_cast<UWorldSubsystem*>(NewObject_(C, W, NAME_None, RF_NoFlags)); W->Subs_.push_back(S); FSubsystemCollectionBase B; S->Initialize(B); S->PostInitialize(); }

	// ---- the level, like make_map() in Game/Tools/build_content.py
	const auto& Pieces = Info->GetArrayField(TEXT("pieces")); W->Ground_ = &Ground; W->GroundLoose_.assign(Pieces.Num(), 0); FBox Floor(ForceInit);
	for (int32 i = 0; i < Pieces.Num(); ++i)
	{
		const FJsonObject& P = *Pieces[i]->AsObject(); const FString Role = P.GetStringField(TEXT("role")), Name = P.GetStringField(TEXT("name")); const FVector At = Cm(P.GetArrayField(TEXT("at"))); if (Role == TEXT("ground")) Floor += PieceBox[i];
		Place<AStaticMeshActor>(W, FTransform(At), [&](AStaticMeshActor& A)
		{
			UStaticMeshComponent* C = A.GetStaticMeshComponent(); UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*Name)); M->Box_ = PieceBox[i].IsValid ? PieceBox[i].ShiftBy(-At) : FBox(FVector(), FVector()); C->SetStaticMesh(M); C->SetMobility(Role == TEXT("gate") ? EComponentMobility::Movable : EComponentMobility::Static); C->Ground_ = i;
			C->GroundShape_ = [i, At] { auto S = std::make_shared<FSolid>(); S->Mesh = std::make_shared<FTriMesh>(); const FTriMesh& G = Ground.Mesh; S->Mesh->bOneSide = G.OneSide(i); for (size_t k = 0; k < G.Tris.size(); ++k) if (G.Piece[k] == i) { FTri T = G.Tris[k]; for (FVector3f* V : { &T.A, &T.B, &T.C }) *V = FVector3f(FVector(*V) - At); S->Mesh->Tris.push_back(T); S->Mesh->Surface.push_back(G.Surface[k]); } return S; };
			if (Role == TEXT("trunk")) { C->SetCollisionObjectType(ECC_WorldDynamic); C->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore); C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); } W->GroundParts_.push_back(C);
		});
	}
	const FJsonObject& Marks = *Info->GetObjectField(TEXT("markers")); const double Water = Info->GetNumberField(TEXT("water")) * 100; const bool bRace = Info->GetBoolField(TEXT("race")), bTrip = MapName == TEXT("Blank"), bTide = MapName == TEXT("Tide");
	Place<ADriveMap>(W, FTransform(), [&](ADriveMap& D)
	{
		D.MapName = FName(*MapName); D.bDesert = Info->GetBoolField(TEXT("desert")) || MapName == TEXT("Redwater"); const FVector A = Cm(Info->GetArrayField(TEXT("low"))), B = Cm(Info->GetArrayField(TEXT("high"))); D.PlayMin = FVector(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y), A.Z); D.PlayMax = FVector(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y), B.Z); D.WaterLevel = float(Water);
		if (const TSharedPtr<FJsonObject>* S; Marks.TryGetObjectField(bRace ? TEXT("Grid 08") : TEXT("PlayerStart"), S)) D.Start = Heading(**S); TArray<FString> Names; for (const auto& M : Marks.Values) if (M.Key.ToView().StartsWith(bRace ? TEXT("Reset") : TEXT("Recovery"))) Names.Add(FString(M.Key)); Names.Sort(); for (const FString& N : Names) D.Recovery.Add(Heading(*Marks.GetObjectField(N)));
	});
	if (bRace) PlaceTrack(W, *Info->GetObjectField(TEXT("route")), Marks);
	else for (const auto& M : Marks.Values) if (const FJsonObject& O = *M.Value->AsObject(); !O.HasField(TEXT("points")) && !M.Key.ToView().StartsWith(TEXT("Recovery"))) Place<ATargetPoint>(W, Heading(O), [&](ATargetPoint& T) { const FString Key(M.Key); FString Kind; if (!Key.Split(TEXT("_"), &Kind, nullptr)) Kind = Key; T.Tags = { FName(*Kind), FName(*Key) }; });
	for (const auto& G : Info->GetArrayField(TEXT("geysers")))
	{
		const FJsonObject& O = *G->AsObject(); const FVector At = Cm(O.GetArrayField(TEXT("at")));
		Place<AGeyser>(W, FTransform(At), [&](AGeyser& Y) { Y.Launch = Cm(Info->GetArrayField(TEXT("launch"))); Y.Radius = float(O.GetNumberField(TEXT("radius")) * 100); if (const TSharedPtr<FJsonObject>* Gun; Info->TryGetObjectField(TEXT("cannon"), Gun)) { Y.Target = Cm((*Gun)->GetArrayField(TEXT("target"))); Y.Seconds = float((*Gun)->GetNumberField(TEXT("seconds"))); Y.Muzzle = At - FVector(0, 0, 130) + Cm((*Gun)->GetArrayField(TEXT("muzzle"))); } });
	}
	if (!bTrip && !bTide) Place<ASea>(W, FTransform(FVector(0, 0, Water)), [&](ASea& S) { S.AreaMin = Floor.Min - FVector(9000, 9000, 0); S.AreaMax = Floor.Max + FVector(9000, 9000, 0); });

	// ---- the player, like Unreal does when a level opens
	ADriveGameMode* Mode = bRace ? W->SpawnActorDeferred<ARaceGameMode>(ARaceGameMode::StaticClass(), FTransform()) : bTrip ? W->SpawnActorDeferred<ATripGameMode>(ATripGameMode::StaticClass(), FTransform()) : bTide ? W->SpawnActorDeferred<ATideGameMode>(ATideGameMode::StaticClass(), FTransform()) : W->SpawnActorDeferred<ADriveGameMode>(ADriveGameMode::StaticClass(), FTransform()); W->Mode_ = Mode; FString Error; Mode->InitGame(MapName, FString(), Error); Mode->FinishSpawning(FTransform());
	APlayerController* C = W->SpawnActorDeferred<APlayerController>(Mode->PlayerControllerClass ? Mode->PlayerControllerClass.Get() : APlayerController::StaticClass(), FTransform()); W->Player_ = C; C->Player_ = Player; Player->PlayerController = C; C->PlayerInput = NewObject<UPlayerInput>(C); C->PlayerCameraManager = W->SpawnActor<APlayerCameraManager>(); C->PlayerCameraManager->Of_ = C; C->InputComponent = NewObject<UEnhancedInputComponent>(C); C->FinishSpawning(FTransform()); C->SetupInputComponent();
	if (Mode->HUDClass) { FActorSpawnParameters P; P.Owner = C; C->Hud_ = W->SpawnActor<AHUD>(Mode->HUDClass, P); } Mode->RestartPlayer(C); W->Begin_(); FCoreUObjectDelegates::PostLoadMapWithWorld.Broadcast(W); return W;
}
