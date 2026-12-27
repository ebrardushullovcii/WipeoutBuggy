// More light inside the tank's garage on the moon, and its line in the F1 menu. See GarageLight.h.
#include "GarageLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "TankActor.h"
#include "TunePanel.h"

namespace GarageLightLocal
{
	static const FName Tag("GarageLamp");
	/** Where they hang, in the tank's own cm: on the middle line of the bay, between its ceiling lamps. The bay is 24 m long, 9 to 14 m wide and 6.2 m high. */
	static constexpr float Along = 550.f, High = 450.f;
	/** They end here, in cm. That stays inside the building to every side and below the tank's water, so only the bay gets brighter. */
	static constexpr float Reach = 750.f;
	/** Farther from the camera than this, in cm, they are off. */
	static constexpr float Seen = 15000.f;
	/** As bright as this at Share 1, next to a sun of 6.6 on the moon. Seen on the PC: with 4 and with 16 the walls stayed dark, because the light had faded before it got there. */
	static constexpr float Full = 12.f;
	/** The warm white of the model's ceiling lamps. */
	static const FLinearColor Warm(1.f, 0.87f, 0.68f);

	static ATankActor* TankOf(const UWorld* World)
	{
		TActorIterator<ATankActor> It(World);
		return It ? *It : nullptr;
	}
}

bool FGarageLight::IsFor(const UWorld* World) { return World && ADriveMap::NameOf(World) == "Moon"; }

TArray<UPointLightComponent*> FGarageLight::Lamps(const UWorld* World)
{
	TArray<UPointLightComponent*> Out;
	if (const ATankActor* Tank = World ? GarageLightLocal::TankOf(World) : nullptr)
		Tank->ForEachComponent<UPointLightComponent>(false, [&Out](UPointLightComponent* L) { if (L->ComponentHasTag(GarageLightLocal::Tag)) Out.Add(L); });
	return Out;
}

void FGarageLight::Fit(UWorld* World)
{
	using namespace GarageLightLocal;
	ATankActor* Tank = World ? TankOf(World) : nullptr;
	if (!Tank || !Tank->GetRootComponent()) return;
	TArray<UPointLightComponent*> Have = Lamps(World);
	if (!IsFor(World) || Share < 0.005f)
	{
		// Gone, not dark: a light that is switched off still isn't "exactly as before".
		for (UPointLightComponent* L : Have) L->DestroyComponent();
		return;
	}
	if (Have.IsEmpty())
	{
		for (const float Y : { -Along, Along })
		{
			UPointLightComponent* L = NewObject<UPointLightComponent>(Tank);
			L->ComponentTags.Add(Tag);
			L->SetMobility(EComponentMobility::Movable);
			// No shadows: those are what a light costs. The plain falloff ends exactly at Reach, and its brightness counts like the sun's.
			L->SetCastShadows(false);
			L->bUseInverseSquaredFalloff = false;
			L->LightFalloffExponent = 1.f; // 2 lit the car and left the walls in the dark
			L->AttenuationRadius = Reach;
			L->bAffectTranslucentLighting = false;
			L->VolumetricScatteringIntensity = 0.f;
			L->SpecularScale = 0.3f; // two bright dots on the enamel would give the trick away
			// From far away nobody sees into the bay, so there they aren't drawn at all.
			L->MaxDrawDistance = Seen; L->MaxDistanceFadeRange = Seen * 0.2f;
			L->SetLightColor(Warm);
			L->SetupAttachment(Tank->GetRootComponent());
			L->SetRelativeLocation(FVector(0., Y, High));
			L->RegisterComponent();
			Have.Add(L);
		}
	}
	for (UPointLightComponent* L : Have) L->SetIntensity(Full * Share);
}

static FTunePageMaker GarageLightLine(TEXT("Moon: what you see"), 7, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Number(TEXT("Light inside the tank's garage"), TEXT("%"), "MoonGarageLight", 10, 0, 400, 0, [] { return double(FGarageLight::Share) * 100.0; },
		[Me](double V) { FGarageLight::Share = float(FMath::Clamp(V, 0.0, 400.0) / 100.0); FGarageLight::Fit(Me->World()); }).Starts(100).EveryCar();
	// The tank comes with the round, after the map. So the lamps are hung as soon as there is a tank without them.
	Panel.EveryFrame([Me](float)
	{
		UWorld* W = Me->World();
		if (!FGarageLight::IsFor(W) || FGarageLight::Share < 0.005f) return;
		static TWeakObjectPtr<UWorld> Last;
		static TWeakObjectPtr<UPointLightComponent> One;
		if (Last == W && One.IsValid()) return;
		FGarageLight::Fit(W);
		const TArray<UPointLightComponent*> Now = FGarageLight::Lamps(W);
		Last = W; One = Now.Num() ? Now[0] : nullptr;
	});
}, [](UWorld* W) { return FGarageLight::IsFor(W); });
