#include "OnePaint.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceConstant.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "TankActor.h"
#include "UObject/StrongObjectPtr.h"

namespace
{
	/** What a component wore before, so switching back is exact. */
	struct FWore
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		FIntPoint Seen = { 0, 0 }, Longer = { 0, 0 }; // from where to where it fades out, before and now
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

	/** Every map and race has a folder of its own for its plants, and each of those has its twin. */
	UStaticMesh* PlantOf(const UInstancedStaticMeshComponent* C)
	{
		const UStaticMesh* Old = C->GetStaticMesh();
		return Old && Old->GetPathName().Contains(TEXT("/Plants/")) ? Twin<UStaticMesh>(Old, TEXT("/Game/Art/"), TEXT("/Game/Art/One/")) : nullptr;
	}

	/** Small plants fade out at a distance. Before, whole patches of 30 to 50 m did so together, as soon as their nearest corner was too far. Nanite looks at
	 *  every plant by itself, so the same number would leave only a tenth of the flowers at 70 to 100 m. This makes up for it. */
	void SeeLonger(UInstancedStaticMeshComponent* C, FWore& W)
	{
		constexpr int32 Patch = 4500;
		const FIntPoint Now(C->InstanceStartCullDistance, C->InstanceEndCullDistance);
		if (Now == W.Longer && Now.Y > 0) return;
		W.Seen = Now; // also when the F1 menu has changed it since
		W.Longer = Now.Y > 0 ? Now + FIntPoint(Patch, Patch) : Now;
		if (W.Longer != Now) C->SetCullDistances(W.Longer.X, W.Longer.Y);
		UE_LOG(LogTemp, Verbose, TEXT("One paint: %s seen until %d m, before %d m"), *GetNameSafe(C->GetStaticMesh()), W.Longer.Y / 100, W.Seen.Y / 100);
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
					if (FWore* Has = Wore[What].Find(C)) { SeeLonger(C, *Has); continue; }
					UStaticMesh* New = PlantOf(C);
					if (!New) continue;
					// Trees dissolve right in front of the camera. Further away they're solid, which is much cheaper to draw.
					C->NanitePixelProgrammableDistance = 700.f;
					Wear(What, C, New);
					if (FWore* Has = Wore[What].Find(C)) SeeLonger(C, *Has);
				}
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
			if (auto* Many = Cast<UInstancedStaticMeshComponent>(C); Many && W.Longer.Y > 0 && W.Longer == FIntPoint(Many->InstanceStartCullDistance, Many->InstanceEndCullDistance)) Many->SetCullDistances(W.Seen.X, W.Seen.Y);
			C->EmptyOverrideMaterials();
			for (int32 i = 0; i < W.Paints.Num(); ++i) if (W.Paints[i].IsValid()) C->SetMaterial(i, W.Paints[i].Get());
		}
		Wore[What].Reset();
	}
}

void FOnePaint::Set(EWhat What, bool bOn)
{
	if (bIsOn[What] == bOn) return;
	bIsOn[What] = bOn;
	if (!bOn) { TakeOff(What); UE_LOG(LogTemp, Display, TEXT("One paint %d: off"), int32(What)); return; }
	for (const FWorldContext& Context : GEngine->GetWorldContexts())
		if (Context.World() && Context.World()->IsGameWorld()) PutOn(What, Context.World());
	UE_LOG(LogTemp, Display, TEXT("One paint %d: %d pieces changed"), int32(What), Wore[What].Num());
}

void FOnePaint::Swapped(const UStaticMeshComponent* Old, UStaticMeshComponent* New)
{
	for (auto& Group : Wore)
	{
		FWore Was;
		if (Group.RemoveAndCopyValue(const_cast<UStaticMeshComponent*>(Old), Was)) Group.Add(New, MoveTemp(Was));
	}
}

void FOnePaint::Refresh(UWorld* World)
{
	if (!World || !World->IsGameWorld()) return;
	for (uint8 i = 0; i < Count; ++i) if (bIsOn[i]) PutOn(EWhat(i), World);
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
		if (Looked < UE_ARRAY_COUNT(When) && World->GetTimeSeconds() > When[Looked]) { ++Looked; FOnePaint::Refresh(World); }
	});
});
