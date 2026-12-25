#include "Stage.h"
#include "BuggyPawn.h"
#include "DriveGameMode.h"
#include "GameFramework/PlayerController.h"
#include "MapActors.h"
#include "RaceGameMode.h"
#include "RaceTrack.h"
#include "Sea.h"
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <sys/stat.h>
#include <unistd.h>

void AllGameClasses();
UWorld* FStage::World = nullptr; bool FStage::bQuit = false; int32 FStage::QuitCode = 0;
namespace
{
	std::string RepoDir; FString MapName; FGround Ground; TSharedPtr<FJsonObject> Info; std::vector<FBox> PieceBox;

	struct FBvhHead { char Magic[8]; uint64 BinSize; int64 BinMtimeNs; uint64 SampleHash; uint32 NumPieces, NumTris, NumNodes, Reserved; };
	struct FSavedBox { double Min[3], Max[3]; uint8 IsValid; };
	static constexpr char BvhMagic[8] = { 'W','B','B','V','H','0','0','1' };
	static constexpr char BvhEnd[8]   = { 'W','B','B','V','H','E','N','D' };

	bool BinFingerprint(const std::string& BinPath, uint64& Size, int64& MtimeNs, uint64& Hash)
	{
		struct stat St{}; if (stat(BinPath.c_str(), &St) != 0) return false;
		Size = uint64(St.st_size); MtimeNs = int64(St.st_mtim.tv_sec) * 1000000000LL + int64(St.st_mtim.tv_nsec);
		std::ifstream F(BinPath, std::ios::binary); if (!F) return false;
		uint64 H = 14695981039346656037ULL;
		const uint64 Offs[3] = { 0, Size / 2, Size > 4096 ? Size - 4096 : 0 };
		char Buf[4096];
		for (uint64 Off : Offs)
		{
			F.clear(); F.seekg(std::streamoff(Off), std::ios::beg);
			F.read(Buf, sizeof(Buf)); const std::streamsize Got = F.gcount();
			for (std::streamsize i = 0; i < Got; ++i) { H ^= uint8(Buf[i]); H *= 1099511628211ULL; }
		}
		Hash = H; return true;
	}

	std::string BvhCachePath(const std::string& Folder, const std::string& Map)
	{
		const char* Env = std::getenv("HARNESS_BVH_CACHE");
		if (Env) { if (!Env[0] || std::strcmp(Env, "0") == 0 || std::strcmp(Env, "off") == 0) return {}; return std::string(Env) + "/" + Map + ".bvh"; }
		return Folder + "/.bvh/" + Map + ".bvh";
	}

	bool LoadBvhCache(const std::string& Path, uint64 BinSize, int64 BinMtimeNs, uint64 SampleHash, uint32 NumPieces, FTriMesh& M, std::vector<FBox>& Boxes)
	{
		if (Path.empty()) return false;
		std::ifstream F(Path, std::ios::binary); if (!F) return false;
		FBvhHead H{}; if (!F.read(reinterpret_cast<char*>(&H), sizeof(H))) return false;
		if (std::memcmp(H.Magic, BvhMagic, 8) != 0 || H.BinSize != BinSize || H.BinMtimeNs != BinMtimeNs || H.SampleHash != SampleHash || H.NumPieces != NumPieces) return false;
		std::vector<FSavedBox> RawBoxes(H.NumPieces);
		if (H.NumPieces && !F.read(reinterpret_cast<char*>(RawBoxes.data()), std::streamsize(RawBoxes.size() * sizeof(FSavedBox)))) return false;
		M.Tris.resize(H.NumTris); M.Piece.resize(H.NumTris); M.Surface.resize(H.NumTris); M.Nodes.resize(H.NumNodes);
		if (H.NumTris && !F.read(reinterpret_cast<char*>(M.Tris.data()), std::streamsize(M.Tris.size() * sizeof(FTri)))) return false;
		if (H.NumTris && !F.read(reinterpret_cast<char*>(M.Piece.data()), std::streamsize(M.Piece.size() * sizeof(int32)))) return false;
		if (H.NumTris && !F.read(reinterpret_cast<char*>(M.Surface.data()), std::streamsize(M.Surface.size()))) return false;
		if (H.NumNodes && !F.read(reinterpret_cast<char*>(M.Nodes.data()), std::streamsize(M.Nodes.size() * sizeof(FTriMesh::FNode)))) return false;
		char Tail[8]{}; if (!F.read(Tail, 8) || std::memcmp(Tail, BvhEnd, 8) != 0) return false;
		Boxes.assign(H.NumPieces, FBox(ForceInit));
		for (uint32 i = 0; i < H.NumPieces; ++i) { Boxes[i].Min = FVector(RawBoxes[i].Min[0], RawBoxes[i].Min[1], RawBoxes[i].Min[2]); Boxes[i].Max = FVector(RawBoxes[i].Max[0], RawBoxes[i].Max[1], RawBoxes[i].Max[2]); Boxes[i].IsValid = RawBoxes[i].IsValid; }
		return true;
	}

	void SaveBvhCache(const std::string& Path, uint64 BinSize, int64 BinMtimeNs, uint64 SampleHash, const FTriMesh& M, const std::vector<FBox>& Boxes)
	{
		if (Path.empty()) return;
		std::error_code E; std::filesystem::create_directories(std::filesystem::path(Path).parent_path(), E); if (E) return;
		const std::string Tmp = Path + "." + std::to_string(getpid()) + ".tmp";
		std::ofstream F(Tmp, std::ios::binary | std::ios::trunc); if (!F) return;
		FBvhHead H{}; std::memcpy(H.Magic, BvhMagic, 8); H.BinSize = BinSize; H.BinMtimeNs = BinMtimeNs; H.SampleHash = SampleHash;
		H.NumPieces = uint32(Boxes.size()); H.NumTris = uint32(M.Tris.size()); H.NumNodes = uint32(M.Nodes.size());
		std::vector<FSavedBox> RawBoxes(Boxes.size());
		for (size_t i = 0; i < Boxes.size(); ++i) { RawBoxes[i].Min[0] = Boxes[i].Min.X; RawBoxes[i].Min[1] = Boxes[i].Min.Y; RawBoxes[i].Min[2] = Boxes[i].Min.Z; RawBoxes[i].Max[0] = Boxes[i].Max.X; RawBoxes[i].Max[1] = Boxes[i].Max.Y; RawBoxes[i].Max[2] = Boxes[i].Max.Z; RawBoxes[i].IsValid = Boxes[i].IsValid; }
		F.write(reinterpret_cast<const char*>(&H), sizeof(H));
		if (!RawBoxes.empty()) F.write(reinterpret_cast<const char*>(RawBoxes.data()), std::streamsize(RawBoxes.size() * sizeof(FSavedBox)));
		if (!M.Tris.empty()) F.write(reinterpret_cast<const char*>(M.Tris.data()), std::streamsize(M.Tris.size() * sizeof(FTri)));
		if (!M.Piece.empty()) F.write(reinterpret_cast<const char*>(M.Piece.data()), std::streamsize(M.Piece.size() * sizeof(int32)));
		if (!M.Surface.empty()) F.write(reinterpret_cast<const char*>(M.Surface.data()), std::streamsize(M.Surface.size()));
		if (!M.Nodes.empty()) F.write(reinterpret_cast<const char*>(M.Nodes.data()), std::streamsize(M.Nodes.size() * sizeof(FTriMesh::FNode)));
		F.write(BvhEnd, 8); F.close();
		if (F) { std::filesystem::rename(Tmp, Path, E); if (E) std::filesystem::remove(Tmp, E); } else std::filesystem::remove(Tmp, E);
	}

	FVector Cm(const TArray<TSharedPtr<FJsonValue>>& V) { return FVector(V[0]->AsNumber() * 100, -V[1]->AsNumber() * 100, V[2]->AsNumber() * 100); }
	/** A named place. Travel is along its +Y in Blender, which becomes forward in Unreal. */
	FTransform Heading(const FJsonObject& M)
	{
		const auto& R = M.GetArrayField(TEXT("matrix")); const auto At = [&R](int32 r, int32 c) { return R[r]->AsArray()[c]->AsNumber(); };
		return FTransform(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(-At(1, 1), At(0, 1))), 0), FVector(At(0, 3) * 100, -At(1, 3) * 100, At(2, 3) * 100));
	}
	template <class T> T* Place(UWorld* W, const FTransform& At, TFunction<void(T&)> Fill) { T* A = W->SpawnActorDeferred<T>(T::StaticClass(), At); Fill(*A); A->FinishSpawning(At); return A; }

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
			TArray<FString> Names; for (const auto& M : Marks.Values) Names.Add(M.Key); Names.Sort();
			for (const FString& N : Names) { const FJsonObject& M = *Marks.GetObjectField(N); if (N.StartsWith(TEXT("Grid"))) T.Grid.Add(Heading(M)); if (N.StartsWith(TEXT("Item"))) T.Boxes.Add(Heading(M).GetLocation()); }
		});
	}
}
void HarnessFail(const char* What, const char* File, int Line) { std::fflush(stdout); std::fprintf(stderr, "\nHARNESS STOPPED: %s at %s:%d\n", What, File, Line); std::fflush(stderr); std::abort(); }
void FPlatformMisc::RequestExit(bool, const TCHAR*) { FStage::bQuit = true; }
void FPlatformMisc::RequestExitWithStatus(bool, uint8 Code, const TCHAR*) { FStage::bQuit = true; FStage::QuitCode = Code; }
void UGameplayStatics::OpenLevel(const UObject*, FName Level, bool, FString) { UE_LOG(LogTemp, Warning, TEXT("HARNESS: the game wants to open %s, which ends this round here"), *Level.ToString()); FStage::bQuit = true; }

void FStage::Wake(const std::string& Repo)
{
	RepoDir = Repo; FHarnessFiles::Project = Repo + "/Game/"; AllGameClasses(); GEngine = NewObject<UEngine>(); GetDefault<UBuggyTuning>();
	// Written by towers.py. The game has its own when the art was imported.
	for (const char* Name : { "tower_parts.json", "tower_moves.json", "props.json", "weapon_places.json" }) if (std::string Text; !FHarnessFiles::Read(FHarnessFiles::Project + "Content/Data/" + Name, Text) && FHarnessFiles::Read(std::string(HARNESS_DIR) + "/art/" + Name, Text)) FHarnessFiles::Put(FHarnessFiles::Project + "Content/Data/" + Name, Text);
}

bool FStage::LoadMap(const std::string& Folder, const FString& Map)
{
	MapName = Map; const std::string MapUtf8 = ToUtf8(*Map), Base = Folder + "/" + MapUtf8; std::string Text; if (!FHarnessFiles::Read(Base + ".json", Text)) return false; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(FString(Text.c_str())); if (!FJsonSerializer::Deserialize(R, Info)) return false;
	const uint32 NumPieces = uint32(Info->GetArrayField(TEXT("pieces")).Num());
	const std::string BinPath = Base + ".bin", CachePath = BvhCachePath(Folder, MapUtf8);
	uint64 BinSize = 0, SampleHash = 0; int64 BinMtimeNs = 0; const bool bHaveFp = BinFingerprint(BinPath, BinSize, BinMtimeNs, SampleHash);
	FTriMesh& M = Ground.Mesh;
	if (bHaveFp && LoadBvhCache(CachePath, BinSize, BinMtimeNs, SampleHash, NumPieces, M, PieceBox)) return true;
	std::ifstream F(BinPath, std::ios::binary); int32 N = 0; if (!F.read(reinterpret_cast<char*>(&N), 4)) return false; M.Tris.resize(N); M.Piece.resize(N); std::vector<int32> S(N); F.read(reinterpret_cast<char*>(M.Tris.data()), int64(N) * 36); F.read(reinterpret_cast<char*>(M.Piece.data()), int64(N) * 4); F.read(reinterpret_cast<char*>(S.data()), int64(N) * 4); M.Surface.assign(S.begin(), S.end());
	PieceBox.assign(NumPieces, FBox(ForceInit));
	for (int32 i = 0; i < N; ++i) { FTri& T = M.Tris[i]; for (FVector3f* V : { &T.A, &T.B, &T.C }) { V->X *= 100; V->Y *= -100; V->Z *= 100; PieceBox[M.Piece[i]] += FVector(*V); } std::swap(T.B, T.C); } M.Build();
	if (bHaveFp) SaveBvhCache(CachePath, BinSize, BinMtimeNs, SampleHash, M, PieceBox);
	return true;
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
	for (UClass* C : AllClasses_()) if (C->Make && C->CppName != "UGameInstanceSubsystem" && C->IsChildOf(UGameInstanceSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(Game)) Game->Sub_(C);
	for (UClass* C : AllClasses_()) if (C->Make && C->CppName != "UWorldSubsystem" && C->IsChildOf(UWorldSubsystem::StaticClass()) && static_cast<USubsystem*>(C->GetDefaultObject())->ShouldCreateSubsystem(W)) { auto* S = static_cast<UWorldSubsystem*>(NewObject_(C, W, NAME_None, RF_NoFlags)); W->Subs_.push_back(S); FSubsystemCollectionBase B; S->Initialize(B); S->PostInitialize(); }

	// ---- the level, like make_map() in Game/Tools/build_content.py
	const auto& Pieces = Info->GetArrayField(TEXT("pieces")); W->Ground_ = &Ground; W->GroundLoose_.assign(Pieces.Num(), 0); FBox Floor(ForceInit);
	for (int32 i = 0; i < Pieces.Num(); ++i)
	{
		const FJsonObject& P = *Pieces[i]->AsObject(); const FString Role = P.GetStringField(TEXT("role")), Name = P.GetStringField(TEXT("name")); const FVector At = Cm(P.GetArrayField(TEXT("at"))); if (Role == TEXT("ground")) Floor += PieceBox[i];
		Place<AStaticMeshActor>(W, FTransform(At), [&](AStaticMeshActor& A)
		{
			UStaticMeshComponent* C = A.GetStaticMeshComponent(); UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*Name)); M->Box_ = PieceBox[i].IsValid ? PieceBox[i].ShiftBy(-At) : FBox(FVector(), FVector()); C->SetStaticMesh(M); C->SetMobility(Role == TEXT("gate") ? EComponentMobility::Movable : EComponentMobility::Static); C->Ground_ = i;
			C->GroundShape_ = [i, At] { auto S = std::make_shared<FSolid>(); S->Mesh = std::make_shared<FTriMesh>(); const FTriMesh& G = Ground.Mesh; for (size_t k = 0; k < G.Tris.size(); ++k) if (G.Piece[k] == i) { FTri T = G.Tris[k]; for (FVector3f* V : { &T.A, &T.B, &T.C }) *V = FVector3f(FVector(*V) - At); S->Mesh->Tris.push_back(T); S->Mesh->Surface.push_back(G.Surface[k]); } return S; };
			if (Role == TEXT("trunk")) { C->SetCollisionObjectType(ECC_WorldDynamic); C->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore); C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); } W->GroundParts_.push_back(C);
		});
	}
	const FJsonObject& Marks = *Info->GetObjectField(TEXT("markers")); const double Water = Info->GetNumberField(TEXT("water")) * 100; const bool bRace = Info->GetBoolField(TEXT("race"));
	Place<ADriveMap>(W, FTransform(), [&](ADriveMap& D)
	{
		D.MapName = FName(*MapName); D.bDesert = Info->GetBoolField(TEXT("desert")) || MapName == TEXT("Redwater"); const FVector A = Cm(Info->GetArrayField(TEXT("low"))), B = Cm(Info->GetArrayField(TEXT("high"))); D.PlayMin = FVector(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y), A.Z); D.PlayMax = FVector(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y), B.Z); D.WaterLevel = float(Water);
		if (const TSharedPtr<FJsonObject>* S; Marks.TryGetObjectField(bRace ? TEXT("Grid 08") : TEXT("PlayerStart"), S)) D.Start = Heading(**S); TArray<FString> Names; for (const auto& M : Marks.Values) if (M.Key.StartsWith(bRace ? TEXT("Reset") : TEXT("Recovery"))) Names.Add(M.Key); Names.Sort(); for (const FString& N : Names) D.Recovery.Add(Heading(*Marks.GetObjectField(N)));
	});
	if (bRace) PlaceTrack(W, *Info->GetObjectField(TEXT("route")), Marks);
	else for (const auto& M : Marks.Values) if (const FJsonObject& O = *M.Value->AsObject(); !O.HasField(TEXT("points")) && !M.Key.StartsWith(TEXT("Recovery"))) Place<ATargetPoint>(W, Heading(O), [&](ATargetPoint& T) { FString Kind; if (!M.Key.Split(TEXT("_"), &Kind, nullptr)) Kind = M.Key; T.Tags = { FName(*Kind), FName(*M.Key) }; });
	for (const auto& G : Info->GetArrayField(TEXT("geysers")))
	{
		const FJsonObject& O = *G->AsObject(); const FVector At = Cm(O.GetArrayField(TEXT("at")));
		Place<AGeyser>(W, FTransform(At), [&](AGeyser& Y) { Y.Launch = Cm(Info->GetArrayField(TEXT("launch"))); Y.Radius = float(O.GetNumberField(TEXT("radius")) * 100); if (const TSharedPtr<FJsonObject>* Gun; Info->TryGetObjectField(TEXT("cannon"), Gun)) { Y.Target = Cm((*Gun)->GetArrayField(TEXT("target"))); Y.Seconds = float((*Gun)->GetNumberField(TEXT("seconds"))); Y.Muzzle = At - FVector(0, 0, 130) + Cm((*Gun)->GetArrayField(TEXT("muzzle"))); } });
	}
	Place<ASea>(W, FTransform(FVector(0, 0, Water)), [&](ASea& S) { S.AreaMin = Floor.Min - FVector(9000, 9000, 0); S.AreaMax = Floor.Max + FVector(9000, 9000, 0); });

	// ---- the player, like Unreal does when a level opens
	ADriveGameMode* Mode = bRace ? W->SpawnActorDeferred<ARaceGameMode>(ARaceGameMode::StaticClass(), FTransform()) : W->SpawnActorDeferred<ADriveGameMode>(ADriveGameMode::StaticClass(), FTransform()); W->Mode_ = Mode; FString Error; Mode->InitGame(MapName, FString(), Error); Mode->FinishSpawning(FTransform());
	APlayerController* C = W->SpawnActorDeferred<APlayerController>(Mode->PlayerControllerClass ? Mode->PlayerControllerClass.Get() : APlayerController::StaticClass(), FTransform()); W->Player_ = C; C->Player_ = Player; Player->PlayerController = C; C->PlayerInput = NewObject<UPlayerInput>(C); C->PlayerCameraManager = W->SpawnActor<APlayerCameraManager>(); C->PlayerCameraManager->Of_ = C; C->InputComponent = NewObject<UEnhancedInputComponent>(C); C->FinishSpawning(FTransform()); C->SetupInputComponent();
	if (Mode->HUDClass) { FActorSpawnParameters P; P.Owner = C; C->Hud_ = W->SpawnActor<AHUD>(Mode->HUDClass, P); } Mode->RestartPlayer(C); W->Begin_(); FCoreUObjectDelegates::PostLoadMapWithWorld.Broadcast(W); return W;
}
