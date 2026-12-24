#pragma once

#include "FxField.h"
#include "WeaponCalm.h"

/**
 * Two things that keep a weapon worth looking at.
 *
 * 1. Small, but clear: what a weapon sends out at level 1 is never so tiny that nobody finds it. From there it grows a bit with every level, up to its full size at level 5.
 * 2. The lights of the mini evolutions: columns of light, rings and spouts around what they do. They are drawn with the pools of AFxField, a few instances each and without shadows.
 *
 * Only what you see changes. The numbers are in data/rules.csv, and in the F1 menu on the page "Driver's view".
 */
struct FWeaponStage
{
	/** How big the small ones are at level 1 at least, next to level 5. */
	static inline FCalmNumber Smallest = FCalmNumber(TEXT("ViewSmallest"));
	/** How strong the lights of the mini evolutions are. 0 is none, as it was before. */
	static inline FCalmNumber Lights = FCalmNumber(TEXT("ViewTrickLights"));

	/** The size below which a weapon doesn't go at this level. 0 for those that are big enough by nature. */
	static float Clear(FName Weapon, int32 Level)
	{
		// Bubbles are small even at level 5, so they shrink less.
		static const TMap<FName, float> Small = { { "CrabCrew", 1.f }, { "GhostCars", 1.f }, { "UFO", 1.f }, { "BoomerangSurfboard", 1.f }, { "CoconutMortar", 1.f }, { "BeachBall", 1.f }, { "PersonalWave", 1.f }, { "SeagullSwarm", 0.8f }, { "BubbleBlower", 1.3f } };
		const float* How = Small.Find(Weapon);
		if (!How || !FCalmView::bOn || !FCalmView::bGrows || Smallest.Now() <= 0.f) return 0.f;
		return FMath::Lerp(FMath::Min(Smallest.Now() * *How, 1.f), 1.f, (FMath::Clamp(Level, 1, 5) - 1) / 4.f);
	}

	static float Light() { return FCalmView::bOn ? Lights.Now() : 0.f; }
	/** Colours of a disco, one after the other. */
	static FLinearColor Disco(int32 i)
	{
		static const FLinearColor All[] = { { 1.f, 0.16f, 0.5f }, { 1.f, 0.62f, 0.05f }, { 0.05f, 0.85f, 0.8f }, { 0.55f, 0.2f, 1.f } };
		return All[(i % 4 + 4) % 4];
	}

	/** A spot on the ground with its light from above. */
	static void Spot(AFxField& Fx, const FVector& Ground, float Radius, float High, const FLinearColor& Color)
	{
		const float Strong = Light();
		if (Strong <= 0.f) return;
		Fx.LightBeam(Ground, Ground + FVector(0, 0, High), Radius * 1.1f, Color, 1.2f * Strong, FMath::Min(0.1f * Strong, 0.6f));
		Fx.Disc(Ground, Radius, Color, FMath::Min(0.28f * Strong, 1.f));
	}

	/** Water that twists up into the air and opens at the top. Beams of light and not AFxField::Tornado(), because its balls cast shadows. */
	static void Spout(AFxField& Fx, const FVector& Ground, float Radius, float High, float Spin)
	{
		const float Strong = Light();
		if (Strong <= 0.f || High < 1.f) return;
		constexpr int32 Jets = 6;
		for (int32 i = 0; i < Jets; ++i)
		{
			const float A = Spin + 2.f * PI * i / Jets;
			const FVector Foot = Ground + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Radius * 0.35f, Top = Ground + FVector(FMath::Cos(A + 1.3f) * Radius, FMath::Sin(A + 1.3f) * Radius, High);
			Fx.LightBeam(Foot, Top, Radius * 0.16f, i % 2 ? FLinearColor(0.75f, 0.95f, 1.f) : FLinearColor(0.1f, 0.65f, 0.95f), 1.3f * Strong, FMath::Min(0.45f * Strong, 0.9f));
		}
	}

	/** Bars of light in a circle, as high as the music is loud. Beat goes up by one with every beat. Loud is 0 to 1. */
	static void Equalizer(AFxField& Fx, const FVector& Middle, float Radius, float Beat, float Loud, TFunctionRef<float(const FVector2f&, float)> Floor)
	{
		const float Strong = Light();
		if (Strong <= 0.f || Loud <= 0.f) return;
		constexpr int32 Bars = 12;
		const int32 Now = FMath::FloorToInt(Beat);
		const float Falls = FMath::Square(1.f - (Beat - Now)); // up at once, and down until the next one
		for (int32 i = 0; i < Bars; ++i)
		{
			const float A = 2.f * PI * i / Bars;
			FVector P = Middle + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Radius;
			P.Z = Floor(FVector2f(float(P.X), float(P.Y)), float(Middle.Z));
			const float Own = 0.45f + 0.55f * FMath::Abs(FMath::Sin(i * 2.4f + Now * 1.7f));
			Fx.LightBeam(P, P + FVector(0, 0, (70.f + 380.f * Own * Falls) * Loud), 45.f, Disco(i + Now), 1.8f * Strong, FMath::Min(0.4f * Strong, 0.9f));
		}
	}
};
