// The maps' page of the F1 menu: go to any map right away, and the desert ground's look while you're on it.
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace MapsPage
{
	static FTunePageMaker Maps(TEXT("Maps"), 5, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (const FDataRow& R : FGameData::Get().Table("maps").Rows)
		{
			const FName Map = R.Name("Name");
			const bool bThere = ADriveMap::Exists(Map);
			P.Action(*R.Text("DisplayName"),
				[Me, Map] { ADriveMap::Travel(Me->World(), Map); },
				[Me, Map, bThere] { return FString(!bThere ? TEXT("not built yet") : ADriveMap::NameOf(Me->World()) == Map ? TEXT("you are here") : TEXT("Enter to go there")); });
		}
	});

	// ---- The desert's ground and light. All in percent of what the import set.
	static double Ripples = 100, Cracks = 100, Layers = 100, Sun = 100, Haze = 100;
	static TWeakObjectPtr<UWorld> Done;
	static float SunWas = 0.f, HazeWas = 0.f;

	static void Apply(UWorld* W)
	{
		if (!W) return;
		const bool bNew = Done != W;
		Done = W;
		for (TActorIterator<AStaticMeshActor> It(W); It; ++It)
		{
			UStaticMeshComponent* C = It->GetStaticMeshComponent();
			if (!C || !C->GetStaticMesh() || !C->GetStaticMesh()->GetName().EndsWith(TEXT("_ground"))) continue;
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				if (UMaterialInstanceDynamic* M = C->CreateAndSetMaterialInstanceDynamic(i))
				{
					M->SetScalarParameterValue("Ripples", Ripples / 100.0);
					M->SetScalarParameterValue("Cracks", Cracks / 100.0);
					M->SetScalarParameterValue("Layers", Layers / 100.0);
				}
		}
		for (TActorIterator<ADirectionalLight> It(W); It; ++It) { ULightComponent* L = It->GetLightComponent(); if (bNew) SunWas = L->Intensity; L->SetIntensity(SunWas * Sun / 100.0); }
		for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) { UExponentialHeightFogComponent* F = It->GetComponent(); if (bNew) HazeWas = F->FogDensity; F->SetFogDensity(HazeWas * Haze / 100.0); }
	}

	static FTunePageMaker Desert(TEXT("Desert"), 36, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Line = [&P, Me](const TCHAR* Name, FName Key, double Most, double& Value)
		{
			double* V = &Value;
			P.Number(Name, TEXT("%"), Key, 10, 0, Most, 0, [V] { return *V; }, [V, Me](double New) { *V = New; if (Me->World() && ADriveMap::IsDesert(Me->World())) Apply(Me->World()); }).Starts(100).EveryCar();
		};
		Line(TEXT("Ripples in the sand"), "DesertRipples", 300, Ripples);
		Line(TEXT("Cracks in the hard ground"), "DesertCracks", 300, Cracks);
		Line(TEXT("Layers in the rock"), "DesertLayers", 100, Layers);
		Line(TEXT("Sunlight"), "DesertSun", 200, Sun);
		Line(TEXT("Haze"), "DesertHaze", 400, Haze);
		// A desert that has just opened gets the values too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W && ADriveMap::IsDesert(W)) Apply(W); });
	}, [](UWorld* W) { return ADriveMap::IsDesert(W); });
}
