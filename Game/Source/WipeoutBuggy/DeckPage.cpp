// The F1 page "Ship's deck": how the finished cruise ship looks, while you're on it. How it leans has a page of its own, in ShipTrick.cpp.
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace DeckPage
{
	// All in percent of what the import set, only the cake is on or off.
	static double Planks = 100, Slopes = 100, Tiles = 100, Ropes = 100, Cake = 1, Depth = 100, Writing = 100, Far = 100, Sun = 100, Haze = 100;
	static TWeakObjectPtr<UWorld> Done;
	static float SunWas = 0.f, HazeWas = 0.f;

	static bool IsHere(UWorld* W) { return W && ADriveMap::NameOf(W) == "Ship"; }

	static void Apply(UWorld* W)
	{
		const bool bNew = Done != W;
		Done = W;
		for (TActorIterator<AActor> It(W); It; ++It)
			It->ForEachComponent<UStaticMeshComponent>(false, [](UStaticMeshComponent* C)
			{
				const FString Name = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
				const bool bPaint = Name == TEXT("Deck_paint");
				if (bPaint) C->SetVisibility(Writing > 0);
				// Wrecks and clouds
				if (Name.StartsWith(TEXT("Wreck_")) || Name.StartsWith(TEXT("Cloud_"))) C->SetVisibility(Far > 0);
				const bool bDeck = bPaint || Name.EndsWith(TEXT("_ground"));
				if (!bDeck && !(C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().Contains(TEXT("/Maps/Ship/Meshes/")))) return;
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				{
					UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(C->GetMaterial(i));
					if (!M && (bDeck || Depth != 100)) M = C->CreateAndSetMaterialInstanceDynamic(i);
					if (!M) continue;
					M->SetScalarParameterValue("Planks", Planks / 100.0);
					M->SetScalarParameterValue("Slopes", Slopes / 100.0);
					M->SetScalarParameterValue("Tiles", Tiles / 100.0);
					M->SetScalarParameterValue("Ropes", Ropes / 100.0);
					// Never on the words and lines: some lie on the cake, and it would cover them
					if (bDeck && !bPaint) M->SetScalarParameterValue("Sharp", Cake);
					// The import's own number, which the dynamic copy no longer knows once it has been changed
					if (float Was; M->Parent && M->Parent->GetScalarParameterValue(FName("DyeGamma"), Was)) M->SetScalarParameterValue("DyeGamma", Was * Depth / 100.0);
				}
			});
		for (TActorIterator<ADirectionalLight> It(W); It; ++It) { ULightComponent* L = It->GetLightComponent(); if (bNew) SunWas = L->Intensity; L->SetIntensity(SunWas * Sun / 100.0); }
		for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) { UExponentialHeightFogComponent* F = It->GetComponent(); if (bNew) HazeWas = F->FogDensity; F->SetFogDensity(HazeWas * Haze / 100.0); }
	}

	static FTunePageMaker Page(TEXT("Ship's deck"), 7, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Line = [&P, Me](const TCHAR* Name, FName Key, double Step, double Most, double& Value)
		{
			double* V = &Value;
			P.Number(Name, TEXT("%"), Key, Step, 0, Most, 0, [V] { return *V; }, [V, Me](double New) { *V = New; if (IsHere(Me->World())) Apply(Me->World()); }).Starts(100).EveryCar();
		};
		Line(TEXT("Planks in the deck"), "DeckPlanks", 10, 300, Planks);
		Line(TEXT("Light and dark sides of the hills"), "DeckSlopes", 10, 200, Slopes);
		P.Switch(TEXT("Sharp icing and sprinkles on the cake"), "DeckCake", [] { return Cake > 0; }, [Me](bool b) { Cake = b; if (IsHere(Me->World())) Apply(Me->World()); }).Starts(1).EveryCar();
		Line(TEXT("Pattern in the pool tiles"), "DeckTiles", 10, 300, Tiles);
		Line(TEXT("Thickness of the net's ropes"), "DeckRopes", 10, 300, Ropes);
		Line(TEXT("How deep the colours are"), "DeckDepth", 5, 200, Depth);
		Line(TEXT("Words and lines on the deck, 0 is off"), "DeckWriting", 100, 100, Writing);
		Line(TEXT("Wrecks and clouds, 0 is off"), "DeckFar", 100, 100, Far);
		Line(TEXT("Sunlight"), "DeckSun", 10, 200, Sun);
		Line(TEXT("Haze"), "DeckHaze", 10, 400, Haze);
		// A ship that has just opened gets the values too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W && IsHere(W)) Apply(W); });
	}, [](UWorld* W) { return IsHere(W); });
}
