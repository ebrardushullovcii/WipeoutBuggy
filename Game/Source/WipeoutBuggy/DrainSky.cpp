// The sky of the race Down the Drain, the rock faces of its harbour and the railing on its aqueduct, on a page of their own in the F1 menu: to see them with and without, and to measure what they cost.
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace DrainSky
{
	static bool bClouds = true, bRocks = true, bRailing = true;
	static double Gold = 100, Haze = 100;
	static float HazeWas = 0.f;
	static TWeakObjectPtr<UWorld> Done;

	static bool IsHere(UWorld* W) { return W && UWorld::RemovePIEPrefix(W->GetMapName()).StartsWith(TEXT("DownTheDrain")); }

	static void Apply(UWorld* W)
	{
		if (!W || !IsHere(W)) return;
		const bool bNew = Done != W;
		Done = W;
		for (TActorIterator<AActor> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				if (!C->GetStaticMesh()) continue;
				const FString Name = C->GetStaticMesh()->GetName();
				if (Name.StartsWith(TEXT("Cloud_"))) C->SetVisibility(bClouds);
				else if (Name.StartsWith(TEXT("Quay_rocks"))) C->SetVisibility(bRocks);
				else if (Name.StartsWith(TEXT("Aqueduct_railing"))) C->SetVisibility(bRailing);
				else if (Name == TEXT("SM_SkySphere"))
				{
					UMaterialInstanceDynamic* Mine = Cast<UMaterialInstanceDynamic>(C->GetMaterial(0));
					if (!Mine && Gold == 100) continue; // the race's own sky
					if (!Mine) Mine = C->CreateDynamicMaterialInstance(0, C->GetMaterial(0));
					FLinearColor Low, Mid;
					if (!Mine || !Mine->Parent || !Mine->Parent->GetVectorParameterValue(FMaterialParameterInfo("Horizon"), Low) || !Mine->Parent->GetVectorParameterValue(FMaterialParameterInfo("Middle"), Mid)) continue;
					// Without any gold the horizon is a paler blue than the middle.
					const FLinearColor Pale = FMath::Lerp(Mid, FLinearColor::White, .45f);
					Mine->SetVectorParameterValue("Horizon", (Pale + (Low - Pale) * float(Gold / 100)).GetClamped());
				}
			}
		}
		for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) { UExponentialHeightFogComponent* F = It->GetComponent(); if (bNew) HazeWas = F->FogDensity; F->SetFogDensity(HazeWas * Haze / 100.0); }
	}

	static FTunePageMaker Page(TEXT("Down the Drain: the look"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Clouds"), "DrainClouds", [] { return bClouds; }, [Me](bool b) { bClouds = b; Apply(Me->World()); }).Starts(1);
		P.Number(TEXT("Gold at the horizon"), TEXT("%"), "DrainGold", 10, 0, 150, 0, [] { return Gold; }, [Me](double V) { Gold = V; Apply(Me->World()); }).Starts(100).EveryCar();
		P.Number(TEXT("Haze"), TEXT("%"), "DrainHaze", 10, 0, 400, 0, [] { return Haze; }, [Me](double V) { Haze = V; Apply(Me->World()); }).Starts(100).EveryCar();
		P.Switch(TEXT("Rock faces at the quay"), "DrainRocks", [] { return bRocks; }, [Me](bool b) { bRocks = b; Apply(Me->World()); }).Starts(1);
		P.Switch(TEXT("Railing on the aqueduct (the invisible walls stay)"), "DrainRailing", [] { return bRailing; }, [Me](bool b) { bRailing = b; Apply(Me->World()); }).Starts(1);
		// A race that has just opened gets the saved choices, too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W && IsHere(W)) Apply(W); });
	}, IsHere);
}
