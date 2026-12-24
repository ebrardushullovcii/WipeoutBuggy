#include "OnePaint.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "TankActor.h"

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
		T* Found = LoadObject<T>(nullptr, *There, nullptr, LOAD_NoWarn | LOAD_Quiet);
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

	void SwapMesh(FOnePaint::EWhat What, UStaticMeshComponent* C, const TCHAR* From, const TCHAR* To)
	{
		UStaticMesh* New = Twin<UStaticMesh>(C->GetStaticMesh(), From, To);
		if (!New) return;
		FWore W;
		W.Mesh = C->GetStaticMesh();
		for (UMaterialInterface* M : C->OverrideMaterials) W.Paints.Add(M);
		if (!GiveMesh(C, New)) { UE_LOG(LogTemp, Warning, TEXT("One paint: %s keeps %s"), *C->GetName(), *GetNameSafe(C->GetStaticMesh())); return; }
		C->EmptyOverrideMaterials();
		Wore[What].Add(C, MoveTemp(W));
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
					// Trees dissolve right in front of the camera. Further away they're solid, which is much cheaper to draw.
					C->NanitePixelProgrammableDistance = 700.f;
					SwapMesh(What, C, TEXT("/Game/Art/Plants/"), TEXT("/Game/Art/One/Plants/"));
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

void FOnePaint::Refresh(UWorld* World)
{
	if (!World || !World->IsGameWorld()) return;
	for (uint8 i = 0; i < Count; ++i) if (bIsOn[i]) PutOn(EWhat(i), World);
}
