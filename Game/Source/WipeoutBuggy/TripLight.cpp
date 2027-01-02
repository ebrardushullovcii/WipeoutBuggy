#include "TripLight.h"

#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	/** The clouds of the ship, the desert and the valley, from the maps themselves. */
	const TCHAR* const CloudShapes[] = {
		TEXT("Ship/Meshes/Cloud_0"), TEXT("Ship/Meshes/Cloud_1"), TEXT("Ship/Meshes/Cloud_2"),
		TEXT("Redwater/Meshes/Evening_cloud_0"), TEXT("Redwater/Meshes/Evening_cloud_1"), TEXT("Redwater/Meshes/Evening_cloud_2"),
		TEXT("Ski/Meshes/Winter_cloud_0"), TEXT("Ski/Meshes/Winter_cloud_1"), TEXT("Ski/Meshes/Winter_cloud_0") };
	constexpr int32 PerKind = 3, Around = 5;
}

FTripLight::FTripLight(AActor& InOwner, TSharedPtr<const FEndlessLand> InLand) : Owner(InOwner), Land(InLand), Horizon(InOwner, InLand)
{
	TMap<FName, FTripSky> Known;
	TripTables::Read(TEXT("trip_light.csv"), [&](const FDataRow& R)
	{
		FTripSky& S = Known.Add(R.Name("Name"));
		S.Sun = R.Num("Sun"); S.Sky = R.Num("Sky"); S.Haze = R.Num("Haze"); S.Exposure = R.Num("Exposure"); S.Warmth = R.Num("Warmth");
		S.Tint = R.Num("Tint"); S.Saturation = R.Num("Saturation"); S.Power = R.Num("Power"); S.MiddleAt = R.Num("MiddleAt");
		const auto Color = [&R](const TCHAR* Red, const TCHAR* Green, const TCHAR* Blue) { return FLinearColor(R.Num(Red), R.Num(Green), R.Num(Blue), 1.f); };
		S.Dir = FVector(R.Num("DirX"), R.Num("DirY"), R.Num("DirZ")).GetSafeNormal();
		S.SunColor = Color(TEXT("SunColorX"), TEXT("SunColorY"), TEXT("SunColorZ"));
		S.SkyColor = Color(TEXT("SkyColorX"), TEXT("SkyColorY"), TEXT("SkyColorZ"));
		S.Bounce = Color(TEXT("BounceX"), TEXT("BounceY"), TEXT("BounceZ"));
		S.Horizon = Color(TEXT("HorizonX"), TEXT("HorizonY"), TEXT("HorizonZ"));
		S.Middle = Color(TEXT("MiddleX"), TEXT("MiddleY"), TEXT("MiddleZ"));
		S.Top = Color(TEXT("TopX"), TEXT("TopY"), TEXT("TopZ"));
		S.HazeColor = Color(TEXT("HazeColorX"), TEXT("HazeColorY"), TEXT("HazeColorZ"));
		S.Clouds = int32(R.Num("Clouds")); S.Night = R.Num("Night");
	});
	for (const FLandZone& Z : Land->AllZones()) if (const FTripSky* S = Known.Find(Z.Name)) Skies.Add(*S);
	if (Skies.Num() != Land->AllZones().Num()) { UE_LOG(LogTemp, Warning, TEXT("Road Trip: trip_light.csv needs a line for every land, so all of them keep the beach's light")); Skies.Reset(); return; }

	UWorld* World = Owner.GetWorld();
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (It->IsA<ADirectionalLight>()) SunLight = *It;
		else if (It->IsA<ASkyLight>()) SkyLight = *It;
		else if (It->IsA<AExponentialHeightFog>()) Fog = *It;
		else if (It->IsA<APostProcessVolume>()) Volume = *It;
		else if (It->ActorHasTag("TripSky")) Dome = *It;
	}
	if (AStaticMeshActor* A = Cast<AStaticMeshActor>(Dome.Get()))
		Paint = A->GetStaticMeshComponent()->CreateDynamicMaterialInstance(0, A->GetStaticMeshComponent()->GetMaterial(0));
	// Bright sand all around would light every shadow up. The maps have dark hills and water there, so the light from below is their own colour for it.
	if (ASkyLight* A = Cast<ASkyLight>(SkyLight.Get())) A->GetLightComponent()->bLowerHemisphereIsBlack = true;
	const auto Load = [](const FString& Name) { return LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Art/Maps/") + Name + TEXT(".") + FPaths::GetCleanFilename(Name))); };
	const auto Set = [](UStaticMeshComponent* C)
	{
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->SetVisibility(false);
		C->RegisterComponent();
	};
	for (int32 i = 0; i < UE_ARRAY_COUNT(CloudShapes); ++i)
	{
		UInstancedStaticMeshComponent* C = nullptr;
		if (UStaticMesh* Mesh = Load(CloudShapes[i]))
		{
			C = NewObject<UInstancedStaticMeshComponent>(&Owner);
			C->SetStaticMesh(Mesh);
			Set(C);
			for (int32 n = 0; n < Around; ++n)
			{
				// A ring all round, no two at the same height.
				const int32 Slot = n * PerKind + i % PerKind;
				const double Turn = (Slot + .6 * Land->Chance(i, n, 77)) * 2. * UE_PI / (Around * PerKind), Far = 130000. + 25000. * Land->Chance(i, n, 78);
				const float Size = 1.2f + .8f * Land->Chance(i, n, 79);
				C->AddInstance(FTransform(FRotator(0., 360. * Land->Chance(i, n, 80), 0.), FVector(FMath::Cos(Turn) * Far, FMath::Sin(Turn) * Far, 17000. + 24000. * Land->Chance(i, n, 81)), FVector(Size)));
			}
		}
		Clouds.Add(C);
	}
	// The moon's own stars, and Earth in the north.
	for (const TCHAR* Name : { TEXT("Moon/Meshes/Stars"), TEXT("Moon/Meshes/Earth") }) if (UStaticMesh* Mesh = Load(Name))
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Owner);
		C->SetStaticMesh(Mesh);
		Set(C);
		Night.Add(C);
	}
}

FTripSky FTripLight::At(const FVector2D& Place) const
{
	const FLandMix Mix = Land->MixAt(Place);
	if (!TripSettings::bOwnLight) { FTripSky S = Skies[0]; S.Clouds = Skies[0].Clouds; return S; }
	FTripSky S = Skies[Mix.Main];
	S.Sun = S.Sky = S.Haze = S.Exposure = S.Warmth = S.Tint = S.Saturation = S.Power = S.MiddleAt = S.Night = 0.f;
	S.Dir = FVector::ZeroVector;
	for (FLinearColor* C : { &S.SunColor, &S.SkyColor, &S.Bounce, &S.Horizon, &S.Middle, &S.Top, &S.HazeColor }) *C = FLinearColor(0.f, 0.f, 0.f, 0.f);
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FTripSky& Z = Skies[Mix.Zone[i]];
		const float K = Mix.Share[i];
		S.Sun += Z.Sun * K; S.Sky += Z.Sky * K; S.Haze += Z.Haze * K; S.Exposure += Z.Exposure * K; S.Warmth += Z.Warmth * K; S.Tint += Z.Tint * K;
		S.Saturation += Z.Saturation * K; S.Power += Z.Power * K; S.MiddleAt += Z.MiddleAt * K; S.Night += Z.Night * K;
		S.Dir += Z.Dir * K;
		S.SunColor = S.SunColor + Z.SunColor * K; S.SkyColor = S.SkyColor + Z.SkyColor * K; S.Bounce = S.Bounce + Z.Bounce * K;
		S.Horizon = S.Horizon + Z.Horizon * K; S.Middle = S.Middle + Z.Middle * K; S.Top = S.Top + Z.Top * K; S.HazeColor = S.HazeColor + Z.HazeColor * K;
	}
	S.Dir = S.Dir.GetSafeNormal();
	return S;
}

void FTripLight::Show(const FTripSky& S)
{
	Shown = S;
	if (ADirectionalLight* A = Cast<ADirectionalLight>(SunLight.Get()))
	{
		A->SetActorRotation(S.Dir.Rotation());
		A->GetLightComponent()->SetIntensity(S.Sun * TripSettings::SunPower);
		A->GetLightComponent()->SetLightColor(S.SunColor, true);
	}
	if (ASkyLight* A = Cast<ASkyLight>(SkyLight.Get()))
	{
		USkyLightComponent* C = A->GetLightComponent();
		C->SetIntensity(S.Sky);
		C->SetLightColor(S.SkyColor);
		C->SetLowerHemisphereColor(S.Bounce);
	}
	if (AExponentialHeightFog* A = Cast<AExponentialHeightFog>(Fog.Get()))
	{
		// The land ends a few hundred metres away, so it needs more haze than a map that has an end of its own.
		A->GetComponent()->SetFogDensity(FMath::Max(S.Haze, .0065f) * TripSettings::Haze);
		A->GetComponent()->SetFogInscatteringColor(S.HazeColor);
	}
	if (APostProcessVolume* A = Cast<APostProcessVolume>(Volume.Get()))
	{
		A->Settings.AutoExposureBias = S.Exposure;
		A->Settings.WhiteTemp = S.Warmth;
		A->Settings.WhiteTint = S.Tint;
		A->Settings.ColorSaturation = FVector4(1., 1., 1., S.Saturation);
	}
	if (UMaterialInstanceDynamic* M = Paint.Get())
	{
		M->SetVectorParameterValue("Horizon", S.Horizon);
		M->SetVectorParameterValue("Middle", S.Middle);
		M->SetVectorParameterValue("Top", S.Top);
		M->SetScalarParameterValue("Power", S.Power);
		M->SetScalarParameterValue("MiddleAt", S.MiddleAt);
	}
}

void FTripLight::ShowClouds(const FVector& Car, int32 Wanted, float Dt)
{
	if (!TripSettings::bClouds) Wanted = -1;
	// The old ones shrink away before the new ones come.
	if (Kind != Wanted && Full <= 0.f)
	{
		Kind = Wanted;
		for (int32 i = 0; i < Clouds.Num(); ++i) if (UInstancedStaticMeshComponent* C = Clouds[i].Get()) C->SetVisibility(i / PerKind == Kind);
	}
	if (bFresh && Kind == Wanted) Full = 1.f;
	bFresh = false;
	Full = FMath::Clamp(Full + (Kind == Wanted ? Dt : -Dt) / 2.f, 0.f, 1.f);
	Drift += Dt * .12f;
	if (Kind < 0) return;
	const FTransform X(FRotator(0., Drift, 0.), FVector(Car.X, Car.Y, 0.), FVector(1., 1., FMath::Max(Full * Full * (3.f - 2.f * Full), .01f)));
	for (int32 i = Kind * PerKind; i < (Kind + 1) * PerKind && i < Clouds.Num(); ++i) if (UInstancedStaticMeshComponent* C = Clouds[i].Get()) C->SetWorldTransform(X);
}

void FTripLight::Follow(const FVector& Car, float Dt)
{
	if (Skies.IsEmpty()) return;
	const FTripSky S = At(FVector2D(Car));
	// Away from the borders nothing changes, and then nothing is sent to the graphics card.
	const int32 Now = int32(TripSettings::bOwnLight) + 2 * FMath::RoundToInt32(TripSettings::SunPower * 100.f) + 1000 * FMath::RoundToInt32(TripSettings::Haze * 100.f);
	if (Now != Settings || !S.Horizon.Equals(Seen, .0005f) || Rest > 0.f || FVector2D::DistSquared(Was, FVector2D(Car)) > 1e10)
	{
		Show(S);
		// The sky light takes a new picture of the sky now and then on the way over a border, and once more when that's done.
		// Never more often: a picture of the sky is dear, and a slow way along a border changes its colour a little in every frame.
		const bool bChanged = !S.Horizon.Equals(Seen, .0005f) || Now != Settings;
		if ((Rest -= Dt) <= 0.f)
		{
			if (ASkyLight* A = Cast<ASkyLight>(SkyLight.Get())) A->GetLightComponent()->RecaptureSky();
			Seen = S.Horizon;
			Rest = bChanged ? .7f : 0.f;
		}
		Settings = Now;
		Was = FVector2D(Car);
	}
	Horizon.Follow(Car, Dt, Shown.Dir, Shown.SunColor);
	ShowClouds(Car, S.Night > .4f ? -1 : S.Clouds, Dt);
	const float Dark = FMath::Clamp((S.Night - .3f) / .6f, 0.f, 1.f);
	for (int32 i = 0; i < Night.Num(); ++i) if (UStaticMeshComponent* C = Night[i].Get())
	{
		// Earth only hangs over the moon.
		const bool bShow = Dark > 0.f && (i == 0 || Land->AllZones()[Land->MixAt(FVector2D(Car)).Main].Name == "Moon");
		if (C->IsVisible() != bShow) C->SetVisibility(bShow);
		if (!bShow) continue;
		// Where they hang over the real moon, always as far from the car as from its middle.
		C->SetWorldLocation(FVector(Car.X, Car.Y, 0.) + (i == 0 ? FVector(0., 0., 2400.) : FVector(58300., -131000., 46300. - 90000. * (1.f - Dark) * (1.f - Dark))));
	}
}
