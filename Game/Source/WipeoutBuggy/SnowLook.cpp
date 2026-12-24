// Snowy ground: what the wheels throw up there, and its page in the F1 menu. Works on every level whose ground uses Tools/ski_ground.py, so a race in the snow gets it too.
#include "SnowLook.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace SnowLook
{
	static double Grooves = 100, Drifts = 100, Marks = 100, Sparkle = 100, Blue = 100, Spray = 100, Sun = 100, Haze = 100;
	static TWeakObjectPtr<UWorld> Done;
	static float SunWas = 0.f, HazeWas = 0.f;

	static UStaticMeshComponent* Ground(const UWorld* W)
	{
		for (TActorIterator<AStaticMeshActor> It(W); It; ++It)
		{
			UStaticMeshComponent* C = It->GetStaticMeshComponent();
			float Is = 0.f;
			if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().EndsWith(TEXT("_ground")) && C->GetMaterial(0) && C->GetMaterial(0)->GetScalarParameterValue(FName("Grooves"), Is)) return C;
		}
		return nullptr;
	}

	bool IsOn(const UWorld* World)
	{
		static TWeakObjectPtr<const UWorld> Asked;
		static bool bIs = false;
		if (!World || !World->HasBegunPlay()) return false;
		if (Asked != World) { Asked = World; bIs = Ground(World) != nullptr; }
		return bIs;
	}

	FLinearColor Dust(const UWorld* World, const FLinearColor& Usual)
	{
		return IsOn(World) ? FMath::Lerp(Usual, FLinearColor(.86f, .92f, 1.f), FMath::Clamp(float(Spray) / 100.f, 0.f, 1.f)) : Usual;
	}

	static void Apply(UWorld* W)
	{
		if (!IsOn(W)) return;
		const bool bNew = Done != W;
		Done = W;
		if (UStaticMeshComponent* C = Ground(W))
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				if (UMaterialInstanceDynamic* M = C->CreateAndSetMaterialInstanceDynamic(i))
				{
					M->SetScalarParameterValue("Grooves", Grooves / 100.0);
					M->SetScalarParameterValue("Drifts", Drifts / 100.0);
					M->SetScalarParameterValue("Marks", Marks / 100.0);
					M->SetScalarParameterValue("Sparkle", Sparkle / 100.0);
					M->SetScalarParameterValue("Blue", Blue / 100.0);
				}
		for (TActorIterator<ADirectionalLight> It(W); It; ++It) { ULightComponent* L = It->GetLightComponent(); if (bNew) SunWas = L->Intensity; L->SetIntensity(SunWas * Sun / 100.0); }
		for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) { UExponentialHeightFogComponent* F = It->GetComponent(); if (bNew) HazeWas = F->FogDensity; F->SetFogDensity(HazeWas * Haze / 100.0); }
	}

	static FTunePageMaker Page(TEXT("Snow"), 36, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Line = [&P, Me](const TCHAR* Name, FName Key, double Most, double& Value)
		{
			double* V = &Value;
			P.Number(Name, TEXT("%"), Key, 10, 0, Most, 0, [V] { return *V; }, [V, Me](double New) { *V = New; Apply(Me->World()); }).Starts(100).EveryCar();
		};
		Line(TEXT("Ridges on the pistes"), "SnowRidges", 300, Grooves);
		Line(TEXT("Drifts in deep snow"), "SnowDrifts", 300, Drifts);
		Line(TEXT("Painted lines and rings"), "SnowMarks", 100, Marks);
		Line(TEXT("Sparkle"), "SnowSparkle", 300, Sparkle);
		Line(TEXT("Blue in the snow"), "SnowBlue", 200, Blue);
		Line(TEXT("White spray from the wheels"), "SnowSpray", 100, Spray);
		Line(TEXT("Sunlight"), "SnowSun", 200, Sun);
		Line(TEXT("Haze"), "SnowHaze", 400, Haze);
		// A valley that has just opened gets the values too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W && IsOn(W)) Apply(W); });
	}, [](UWorld* W) { return IsOn(W); });
}
