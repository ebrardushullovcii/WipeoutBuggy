#include "OnePaint.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "BuggyPawn.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceConstant.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "RaceRival.h"
#include "RaceTrack.h"
#include "TankActor.h"
#include "UObject/StrongObjectPtr.h"

namespace
{
	/** What a component wore before, so switching back is exact. */
	struct FWore
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		TArray<TWeakObjectPtr<UMaterialInterface>> Paints;
	};
	TMap<TWeakObjectPtr<UStaticMeshComponent>, FWore> Wore[FOnePaint::Count];

	/** The same name in another folder, or nothing. Remembers what isn't there, because looking again costs time. */
	template <class T> T* Twin(const UObject* Of, const TCHAR* From, const TCHAR* To)
	{
		if (!Of) return nullptr;
		const FString Path = Of->GetPathName();
		if (!Path.StartsWith(From)) return nullptr;
		static TSet<FString> Missing;
		const FString There = To + Path.RightChop(FCString::Strlen(From));
		if (Missing.Contains(There)) return nullptr;
		// Asked first, because even a load that finds nothing waits for everything else that's loading.
		T* Found = FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(There)) ? LoadObject<T>(nullptr, *There, nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
		if (!Found) Missing.Add(There);
		return Found;
	}

	/** Unreal refuses a new mesh on something that stands still, so it may move for a moment. */
	bool GiveMesh(UStaticMeshComponent* C, UStaticMesh* New)
	{
		const EComponentMobility::Type Was = C->Mobility;
		if (Was == EComponentMobility::Static) C->SetMobility(EComponentMobility::Movable);
		const bool bGiven = C->SetStaticMesh(New);
		if (Was != C->Mobility) C->SetMobility(Was);
		return bGiven;
	}

	void Wear(FOnePaint::EWhat What, UStaticMeshComponent* C, UStaticMesh* New)
	{
		if (!New) return;
		FWore W;
		W.Mesh = C->GetStaticMesh();
		for (UMaterialInterface* M : C->OverrideMaterials) W.Paints.Add(M);
		C->EmptyOverrideMaterials(); // first, or the new model wears the old paint for a moment, which may not be made for Nanite
		if (!GiveMesh(C, New))
		{
			UE_LOG(LogTemp, Warning, TEXT("One paint: %s keeps %s"), *C->GetName(), *GetNameSafe(C->GetStaticMesh()));
			for (int32 i = 0; i < W.Paints.Num(); ++i) if (W.Paints[i].IsValid()) C->SetMaterial(i, W.Paints[i].Get());
			return;
		}
		Wore[What].Add(C, MoveTemp(W));
	}

	void SwapMesh(FOnePaint::EWhat What, UStaticMeshComponent* C, const TCHAR* From, const TCHAR* To)
	{
		Wear(What, C, Twin<UStaticMesh>(C->GetStaticMesh(), From, To));
	}

	/** A race's spectators and the boards they hold. Theirs are called Fan_..., so that nothing that looks for the old ones by name changes them. */
	UStaticMesh* Fan(const UStaticMesh* Of)
	{
		if (!Of || !Of->GetPathName().StartsWith(TEXT("/Game/Art/Race/Tracks/SaltRush"))) return nullptr;
		const FString Name = Of->GetName();
		if (!Name.StartsWith(TEXT("Kip")) && !Name.StartsWith(TEXT("Riptide"))) return nullptr;
		return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Art/One/People/Fan_%s.Fan_%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	/** Every map and race has a folder of its own for its plants, and each of those has its twin. */
	UStaticMesh* PlantOf(const UInstancedStaticMeshComponent* C)
	{
		const UStaticMesh* Old = C->GetStaticMesh();
		return Old && Old->GetPathName().Contains(TEXT("/Plants/")) ? Twin<UStaticMesh>(Old, TEXT("/Game/Art/"), TEXT("/Game/Art/One/")) : nullptr;
	}

	/** How far away plants are seen. The map keeps them in clumps, and a clump stays as long as its nearest edge is close enough, so most flowers are seen
	 *  much farther than their distance says. As soon as every plant is looked at by itself, by Nanite or by FPlantDraw's plain groups, the same distance
	 *  would empty whole hills. Then they get the size of their old clumps on top. */
	struct FSight
	{
		float Clump = 0.f;            // how far a clump reaches
		FIntPoint Own = { 0, 0 };     // from where to where they fade out in the map, or what the F1 menu made of it
		int32 More = 0;               // what's on top right now
	};
	TMap<TWeakObjectPtr<UInstancedStaticMeshComponent>, FSight> Sights;

	/** Nine out of ten plants are in a clump of this size or a smaller one. The few stragglers in between can be spread over half an island. */
	float ClumpOf(const UHierarchicalInstancedStaticMeshComponent* C)
	{
		if (!C->ClusterTreePtr.IsValid()) return 0.f;
		TArray<TPair<float, int32>> Leaves;
		int32 All = 0;
		for (const FClusterNode& N : *C->ClusterTreePtr)
		{
			if (N.FirstChild >= 0) continue;
			const int32 Plants = N.LastInstance - N.FirstInstance + 1;
			Leaves.Emplace(FVector3f::Dist(N.BoundMin, N.BoundMax), Plants);
			All += Plants;
		}
		Leaves.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		float Size = 0.f;
		int32 Sum = 0;
		for (const auto& [Wide, Plants] : Leaves) { Size = Wide; Sum += Plants; if (Sum * 10 >= All * 9) break; }
		if (Leaves.Num()) UE_LOG(LogTemp, Verbose, TEXT("One paint: %s, %d plants in %d clumps, middle %.0f m, nine of ten %.0f m, widest %.0f m, seen until %d m"), *GetNameSafe(C->GetStaticMesh()), All, Leaves.Num(), Leaves[Leaves.Num() / 2].Key / 100.f, Size / 100.f, Leaves.Last().Key / 100.f, C->InstanceEndCullDistance / 100);
		return Size;
	}

	float ViewScale()
	{
		static const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ViewDistanceScale"));
		return Var ? FMath::Max(Var->GetFloat(), .1f) : 1.f;
	}

	void SeeFar(UInstancedStaticMeshComponent* C)
	{
		const auto* Clumps = Cast<UHierarchicalInstancedStaticMeshComponent>(C);
		FSight* S = Sights.Find(C);
		if (!S)
		{
			if (!Clumps) return; // never was in clumps
			S = &Sights.Add(C);
			S->Clump = ClumpOf(Clumps);
		}
		const FIntPoint Now(C->InstanceStartCullDistance, C->InstanceEndCullDistance);
		if (Now != S->Own + FIntPoint(S->More, S->More)) S->Own = Now; // the F1 menu has changed it since
		const bool bAlone = !Clumps || (C->GetStaticMesh() && C->GetStaticMesh()->HasValidNaniteData());
		S->More = bAlone && S->Own.Y > 0 ? FMath::RoundToInt32(S->Clump / ViewScale()) : 0; // Unreal scales the distance but not the clump
		const FIntPoint New = S->Own + FIntPoint(S->More, S->More);
		if (New == Now) return;
		C->SetCullDistances(New.X, New.Y);
		UE_LOG(LogTemp, Verbose, TEXT("One paint: %s seen until %d m, %d m of it for its clumps"), *GetNameSafe(C->GetStaticMesh()), New.Y / 100, S->More / 100);
	}

	void SeeFar(UWorld* World)
	{
		for (auto It = Sights.CreateIterator(); It; ++It) if (!It->Key.IsValid()) It.RemoveCurrent();
		for (TActorIterator<AArtInstances> It(World); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* C : All) SeeFar(C);
		}
	}

	void PutOn(FOnePaint::EWhat What, UWorld* World)
	{
		if (What == FOnePaint::Car)
		{
			for (TActorIterator<ABuggyPawn> It(World); It; ++It)
			{
				TInlineComponentArray<UStaticMeshComponent*> All(*It);
				for (UStaticMeshComponent* C : All) SwapMesh(What, C, TEXT("/Game/Art/Car/"), TEXT("/Game/Art/One/car/"));
			}
		}
		else if (What == FOnePaint::Plants)
		{
			for (TActorIterator<AArtInstances> It(World); It; ++It)
			{
				TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
				for (UInstancedStaticMeshComponent* C : All)
				{
					if (Wore[What].Contains(C)) continue;
					UStaticMesh* New = PlantOf(C);
					if (!New) continue;
					// Trees dissolve right in front of the camera. Further away they're solid, which is much cheaper to draw.
					C->NanitePixelProgrammableDistance = 700.f;
					SeeFar(C); // measures the clumps while they're still the old ones
					Wear(What, C, New);
					SeeFar(C);
				}
			}
		}
		else if (What == FOnePaint::People)
		{
			for (TActorIterator<AArtInstances> It(World); It; ++It)
			{
				TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
				for (UInstancedStaticMeshComponent* C : All)
				{
					UStaticMesh* New = Fan(C->GetStaticMesh());
					if (!New) continue;
					Wear(What, C, New);
					// RaceSpeed.cpp holds the old ones at their full models as long as RaceLightPeople is off, and looks again every second. The new ones are meant to get lighter.
					if (C->ForcedLodModel != 0) C->SetForcedLodModel(0);
				}
			}
		}
		else if (What == FOnePaint::Rivals)
		{
			for (TActorIterator<ARaceRival> It(World); It; ++It)
			{
				TInlineComponentArray<UStaticMeshComponent*> All(*It);
				for (UStaticMeshComponent* C : All) SwapMesh(What, C, TEXT("/Game/Art/Race/Rivals/"), TEXT("/Game/Art/One/Rivals/"));
			}
		}
		else if (What == FOnePaint::Tank)
		{
			for (TActorIterator<ATankActor> It(World); It; ++It)
			{
				TInlineComponentArray<UStaticMeshComponent*> All(*It);
				for (UStaticMeshComponent* C : All) SwapMesh(What, C, TEXT("/Game/Art/Tank/"), TEXT("/Game/Art/One/Tank/"));
			}
		}
		else
		{
			for (TActorIterator<AActor> It(World); It; ++It)
			{
				TInlineComponentArray<UStaticMeshComponent*> All(*It);
				for (UStaticMeshComponent* C : All)
				{
					for (int32 i = 0; i < C->GetNumMaterials(); ++i)
					{
						UMaterialInterface* New = Twin<UMaterialInterface>(C->GetMaterial(i), TEXT("/Game/Art/Materials/MI_"), TEXT("/Game/Art/One/Paint/MI_"));
						if (!New) continue;
						if (!Wore[What].Contains(C)) { FWore& W = Wore[What].Add(C); for (UMaterialInterface* M : C->OverrideMaterials) W.Paints.Add(M); }
						C->SetMaterial(i, New);
					}
				}
			}
		}
	}

	void TakeOff(FOnePaint::EWhat What)
	{
		for (auto& [Which, W] : Wore[What])
		{
			UStaticMeshComponent* C = Which.Get();
			if (!C) continue;
			// A car that was swapped for another one since then keeps what it has now.
			if (W.Mesh.IsValid() && !(C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/Art/One/")))) continue;
			if (W.Mesh.IsValid()) GiveMesh(C, W.Mesh.Get());
			if (auto* Many = Cast<UInstancedStaticMeshComponent>(C); Many && What == FOnePaint::Plants) SeeFar(Many);
			C->EmptyOverrideMaterials();
			for (int32 i = 0; i < W.Paints.Num(); ++i) if (W.Paints[i].IsValid()) C->SetMaterial(i, W.Paints[i].Get());
		}
		Wore[What].Reset();
	}
}

void FOnePaint::Set(EWhat What, bool bOn)
{
	if (PLATFORM_IOS && What != People) return; // iOS ships only the active one-paint sets (OneCar, OneTank, OnePeople) and omits the switched-off experiments.
	if (bIsOn[What] == bOn) return;
	bIsOn[What] = bOn;
	if (!bOn) { TakeOff(What); UE_LOG(LogTemp, Display, TEXT("One paint %d: off"), int32(What)); return; }
	for (const FWorldContext& Context : GEngine->GetWorldContexts())
		if (Context.World() && Context.World()->IsGameWorld()) PutOn(What, Context.World());
	UE_LOG(LogTemp, Display, TEXT("One paint %d: %d pieces changed"), int32(What), Wore[What].Num());
}

namespace
{
	/** The cars' own pieces and the drivers, not the weapons and boards on them. */
	void WearOnly(int32 Which, UWorld* World)
	{
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			if (!It->IsA<ABuggyPawn>() && !It->IsA<ARaceRival>()) continue;
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				const UStaticMesh* Model = C->GetStaticMesh();
				if (!Model || Model->GetNumLODs() < 2) continue;
				const FString Path = Model->GetPathName();
				if (!Path.StartsWith(TEXT("/Game/Art/Car/")) && !Path.StartsWith(TEXT("/Game/Art/One/car/")) && !Path.StartsWith(TEXT("/Game/Art/Cars/")) && !Path.StartsWith(TEXT("/Game/Art/Race/Rivals/"))) continue;
				if (const int32 Lod = FMath::Min(Which, Model->GetNumLODs()); C->ForcedLodModel != Lod) C->SetForcedLodModel(Lod);
			}
			// Whoever sits in it
			TInlineComponentArray<USkeletalMeshComponent*> People(*It);
			for (USkeletalMeshComponent* C : People)
				if (const int32 Num = C->GetNumLODs(); Num > 1 && C->GetForcedLOD() != FMath::Min(Which, Num)) C->SetForcedLOD(FMath::Min(Which, Num));
		}
	}
}

void FOnePaint::SetOnlyCar(int32 Which)
{
	if (OnlyCar == Which) return;
	OnlyCar = Which;
	for (const FWorldContext& Context : GEngine->GetWorldContexts())
		if (Context.World() && Context.World()->IsGameWorld()) WearOnly(Which, Context.World());
}

void FOnePaint::Swapped(const UStaticMeshComponent* Old, UStaticMeshComponent* New)
{
	for (auto& Group : Wore)
	{
		FWore Was;
		if (Group.RemoveAndCopyValue(const_cast<UStaticMeshComponent*>(Old), Was)) Group.Add(New, MoveTemp(Was));
	}
	auto* From = Cast<UInstancedStaticMeshComponent>(const_cast<UStaticMeshComponent*>(Old));
	auto* To = Cast<UInstancedStaticMeshComponent>(New);
	if (!From || !To) return;
	SeeFar(From);
	FSight Sight;
	if (Sights.RemoveAndCopyValue(From, Sight)) Sights.Add(To, Sight);
	// While a map opens it still notes its own distances. Refresh looks at them right after that.
	if (To->GetWorld() && To->GetWorld()->AreActorsInitialized()) SeeFar(To);
}

void FOnePaint::Refresh(UWorld* World)
{
	if (!World || !World->IsGameWorld()) return;
	for (uint8 i = 0; i < Count; ++i) if (bIsOn[i]) PutOn(EWhat(i), World);
	if (OnlyCar) WearOnly(OnlyCar, World);
	SeeFar(World);
}

namespace
{
	/** What was loaded for the level that's open. Nothing else holds on to pieces that nobody wears right now. */
	TArray<TStrongObjectPtr<UObject>> Ready;

	/** Loads the pieces while the level is still loading. Reading them at the first switch, 49 plants for example, would stop the picture for a moment. */
	void LoadAhead(UWorld* World)
	{
		Ready.Reset();
		FString Compared;
		FParse::Value(FCommandLine::Get(), TEXT("SpeedCompare="), Compared, false);
		const auto Folder = [](const TCHAR* Path)
		{
			TArray<FAssetData> Found;
			IAssetRegistry& Assets = IAssetRegistry::GetChecked();
#if WITH_EDITOR
			Assets.ScanPathsSynchronous({ Path }); // a finished build knows all its files from the start
#endif
			Assets.GetAssetsByPath(Path, Found);
			for (const FAssetData& One : Found) if (One.AssetClassPath == UStaticMesh::StaticClass()->GetClassPathName() || One.AssetClassPath == UMaterialInstanceConstant::StaticClass()->GetClassPathName()) Ready.Emplace(One.GetAsset());
		};
		const auto Needed = [&Compared](FOnePaint::EWhat What, const TCHAR* Key) { return FOnePaint::IsOn(What) || Compared.Contains(Key); };
		if (Needed(FOnePaint::Car, TEXT("OneCar"))) Folder(TEXT("/Game/Art/One/car"));
		if (Needed(FOnePaint::Ground, TEXT("OneGround"))) Folder(TEXT("/Game/Art/One/Paint"));
		if (Needed(FOnePaint::Tank, TEXT("OneTank"))) Folder(TEXT("/Game/Art/One/Tank"));
		if (Needed(FOnePaint::Rivals, TEXT("OneRivals")) && TActorIterator<ARaceTrack>(World)) Folder(TEXT("/Game/Art/One/Rivals"));
		if (Needed(FOnePaint::People, TEXT("OnePeople")) && World->GetMapName().Contains(TEXT("SaltRush"))) Folder(TEXT("/Game/Art/One/People"));
		if (Needed(FOnePaint::Plants, TEXT("OnePlants")))
			for (TActorIterator<AArtInstances> It(World); It; ++It)
			{
				TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
				for (const UInstancedStaticMeshComponent* C : All)
					if (UStaticMesh* New = PlantOf(C)) Ready.Emplace(New);
			}
		if (Ready.Num()) UE_LOG(LogTemp, Display, TEXT("One paint: %d pieces loaded ahead"), Ready.Num());
	}
}

/** A level that has just opened gets its pieces too. Some of its actors only come a moment later. */
static FDelayedAutoRegisterHelper WatchLevels(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	FWorldDelegates::OnWorldInitializedActors.AddLambda([](const FActorsInitializedParams& Params)
	{
		if (!Params.World || !Params.World->IsGameWorld()) return;
		LoadAhead(Params.World);
		FOnePaint::Refresh(Params.World);
	});
	FWorldDelegates::OnWorldTickStart.AddLambda([](UWorld* World, ELevelTick, float)
	{
		static TWeakObjectPtr<UWorld> Last;
		static int32 Looked = 0;
		if (!World || !World->IsGameWorld()) return;
		if (Last != World) { Last = World; Looked = 0; }
		static const float When[] = { .1f, 1.f, 4.f };
		static float Scale = 0.f;
		if (const float Now = ViewScale(); Now != Scale) { Scale = Now; SeeFar(World); }
		if (Looked < UE_ARRAY_COUNT(When) && World->GetTimeSeconds() > When[Looked]) { ++Looked; FOnePaint::Refresh(World); }
	});
});
