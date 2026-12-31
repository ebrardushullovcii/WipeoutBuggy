#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

/** Soft dark spots on the ground for scenery that casts no real shadow, so that it stands there and doesn't seem to float. They're one draw call for all of them. */
struct FSceneShade
{
	/** How dark they are. 1 is one layer, and up to 2 a second one lies on top. In F1, with the race spectators and with the car deck. */
	static inline float Dark = 1.3f;
	/** Splashes come from the same list, so whoever wants one can put it here. */
	FPropArt Art;
	bool bDrew = false;

	void Setup(AActor* Owner) { Art.Setup(Owner, TEXT("props.json"), true); Art.SetShadows(false); if (Art.HasModel("Burp_Shadow")) Art.Prewarm("Burp_Shadow"); }
	/** At is where it touches the ground, with the ground's slope. Half is how far it reaches to each side and forward, in cm. */
	void Put(const FTransform& At, const FVector2D& Half, float Share = 1.f)
	{
		if (Dark <= 0.f || Share <= 0.f) return;
		// The model reaches 4 m to each side and is soft from the middle on, so it has to be much wider than what stands on it, or only its faint rim shows.
		constexpr double Wider = 1.75 / 400.;
		FTransform Spot(At.GetRotation(), At.GetLocation() + At.GetRotation().GetUpVector() * 5., FVector(Half.X * Wider, Half.Y * Wider, 1.));
		Art.Put("Burp_Shadow", Spot, NAME_None, 0.f, nullptr, FMath::Min(Dark, 1.f) * Share);
		if (Dark > 1.f) Art.Put("Burp_Shadow", Spot, NAME_None, 0.f, nullptr, FMath::Min(Dark - 1.f, 1.f) * Share);
	}
};
