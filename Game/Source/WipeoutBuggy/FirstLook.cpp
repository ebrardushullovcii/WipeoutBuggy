#include "FirstLook.h"
#include "PhoneQuickStart.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/MeshComponent.h"
#include "ContentStreaming.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Actor.h"
#include "HAL/PlatformTime.h"
#include "MaterialShared.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"

namespace
{
	/** The pictures on everything this actor shows, each one once. */
	TArray<UTexture2D*> PicturesOf(const AActor& Who)
	{
		TArray<UTexture2D*> All;
		TArray<UTexture*> Used;
		for (UActorComponent* C : Who.GetComponents())
		{
			UMeshComponent* Mesh = Cast<UMeshComponent>(C);
			if (!Mesh || (!Mesh->IsVisible() && Mesh->IsRegistered())) continue;
			// A pool keeps the places it doesn't use small and far below the map. One that shows nothing right now can wait like everything else.
			if (const UInstancedStaticMeshComponent* Pool = Cast<UInstancedStaticMeshComponent>(Mesh))
			{
				bool bShows = false;
				FTransform At;
				for (int32 i = 0; i < Pool->GetInstanceCount() && !bShows; ++i) bShows = Pool->GetInstanceTransform(i, At, true) && At.GetLocation().Z > -50000. && At.GetScale3D().GetAbsMax() > 0.001;
				if (!bShows) continue;
			}
			Used.Reset();
			Mesh->GetUsedTextures(Used, GetCurrentMaterialQualityLevelChecked());
			for (UTexture* T : Used) if (UTexture2D* Flat = Cast<UTexture2D>(T)) All.AddUnique(Flat);
		}
		return All;
	}
}

int32 FFirstLook::Small(const AActor& Who)
{
	int32 Count = 0;
	for (UTexture2D* T : PicturesOf(Who)) if (!T->IsFullyStreamedIn()) ++Count;
	return Count;
}

void FFirstLook::Wear(const AActor& Who, float Seconds)
{
	if (!bOn || !FApp::CanEverRender() || !IStreamingManager::Get().IsStreamingEnabled()) return;
	IRenderAssetStreamingManager& Streamer = IStreamingManager::Get().GetRenderAssetStreamingManager();
	const TArray<UTexture2D*> All = PicturesOf(Who);
	int32 LastSmall = 0;
	for (UTexture2D* T : All)
	{
		if (T->IsFullyStreamedIn()) continue;
		++LastSmall;
		// Full size for a while, whatever the camera sees of it, and the request goes out now. After that it's Unreal's again.
		T->SetForceMipLevelsToBeResident(Seconds);
		Streamer.UpdateIndividualRenderAsset(T);
	}
	if (LastSmall) UE_LOG(LogTemp, Display, TEXT("First look: %s wears %d pictures, and asked for %d of them at full size"), *Who.GetName(), All.Num(), LastSmall);
}

void FFirstLook::Wear(const UStaticMesh& Model, float Seconds)
{
	if (!bOn || !FApp::CanEverRender() || !IStreamingManager::Get().IsStreamingEnabled()) return;
	IRenderAssetStreamingManager& Streamer = IStreamingManager::Get().GetRenderAssetStreamingManager();
	TArray<UTexture*> Used;
	for (const FStaticMaterial& Slot : Model.GetStaticMaterials())
	{
		if (!Slot.MaterialInterface) continue;
		Used.Reset();
		Slot.MaterialInterface->GetUsedTextures(Used, GetCurrentMaterialQualityLevelChecked());
		for (UTexture* Any : Used)
		{
			UTexture2D* T = Cast<UTexture2D>(Any);
			if (!T || T->NeverStream) continue;
			T->SetForceMipLevelsToBeResident(Seconds);
			if (!T->IsFullyStreamedIn()) Streamer.UpdateIndividualRenderAsset(T);
		}
	}
}

double FFirstLook::Behind(const FString& Where)
{
	const float Cap = FPhoneQuickStart::FastFirstLook() ? FMath::Min(MostSeconds, FPhoneQuickStart::FirstLookMostSec) : MostSeconds;
	if (!bOn || Cap <= 0.f || !FApp::CanEverRender() || !IStreamingManager::Get().IsStreamingEnabled()) return 0.0;
	const double Began = FPlatformTime::Seconds();
	LastLeft = IStreamingManager::Get().StreamAllResources(Cap);
	const double Took = FPlatformTime::Seconds() - Began;
	LastMs = float(Took * 1000.0);
	UE_LOG(LogTemp, Display, TEXT("First look: behind the loading screen of %s the pictures took %.0f ms to get their size (cap %.2f s), %d were still on their way"), *Where, LastMs, Cap, LastLeft);
	return Took;
}
