#pragma once

#include "Crowd.h"
#include "FxField.h"
#include "DrivingEffects.h"
#include "WeaponCalm.h"
#include "WeaponClear.h"
#include "WeaponDriversView.h"

/**
 * What keeps a weapon worth looking at.
 *
 * 1. Small, but clear: what a weapon sends out at level 1 is never so tiny that nobody finds it. From there it grows a bit with every level, up to its full size at level 5.
 * 2. The lights of the mini evolutions: columns of light, rings and spouts around what they do. They are drawn with the pools of AFxField, a few instances each and without shadows.
 * 3. A big end: what still looked small at level 5 grows more on its way there, see Big().
 * 4. A tornado beyond those that have a model is a few jets and no cloud, see Twister().
 * 5. Beams that show who gets hit by something small or far away: Ray(), Tail() and FSouls. The same pools, one or two instances each.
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
		// Bubbles, flip-flops and popcorn are small even at level 5, so they shrink less.
		static const TMap<FName, float> Small = { { "CrabCrew", 1.f }, { "GhostCars", 1.f }, { "UFO", 1.f }, { "BoomerangSurfboard", 1.f }, { "CoconutMortar", 1.f }, { "BeachBall", 1.f }, { "PersonalWave", 1.f }, { "SeagullSwarm", 0.8f }, { "BubbleBlower", 1.3f }, { "FlipFlopLauncher", 1.3f }, { "PopcornCannon", 1.3f } };
		const float* How = Small.Find(Weapon);
		if (!How || !FCalmView::bOn || !FCalmView::bGrows || Smallest.Now() <= 0.f) return 0.f;
		return FMath::Lerp(FMath::Min(Smallest.Now() * *How, 1.f), 1.f, (FMath::Clamp(Level, 1, 5) - 1) / 4.f);
	}

	/** How much of the big end there is. 0 is level 5 as it was before. */
	static inline FCalmNumber Ends = FCalmNumber(TEXT("ViewBigEnd"));
	/** How strong the beams are that show what small and far things hit. 0 is none. */
	static inline FCalmNumber Beams = FCalmNumber(TEXT("ViewHitBeams"));

	/** How much bigger those look that stayed small. 1 at level 1, and all of it from level 5 on. */
	static float Big(FName Weapon, int32 Level)
	{
		static const TMap<FName, float> Most = { { "GhostCars", 1.6f }, { "RoofTower", 1.5f }, { "MeteorLanding", 1.4f }, { "FlipFlopLauncher", 1.5f } };
		const float* How = Most.Find(Weapon);
		if (!How || !FCalmView::bOn || !FCalmView::bGrows) return 1.f;
		return FMath::Lerp(1.f, *How, (FMath::Clamp(Level, 1, 5) - 1) / 4.f * Ends.Now());
	}

	static float Beam() { return FCalmView::bOn ? Beams.Now() : 0.f; }

	/** How strong the jets are that show a tornado without its model. 0 is the cloud of balls it was before. */
	static inline FCalmNumber Twisters = FCalmNumber(TEXT("ViewTwisters"));
	static float Twist() { return FCalmView::bOn ? Twisters.Now() : 0.f; }

	/** A tornado as a few thin jets that wind up and open at the top, with a spot as wide as it hits. You see through between them, and none is right in front of the camera. */
	static void Twister(AFxField& Fx, const FVector& Ground, float Radius, float High, float Spin, const FLinearColor& Deep, const FLinearColor& Light, float Strong = Twist(), float Thick = 1.f)
	{
		constexpr int32 Jets = 5, Parts = 4;
		// Leave the footprint and the far side of the funnel visible when its near wall sweeps over the lens.
		const bool bNear = FDrivingEffects::bOn && FDrivingEffects::bNearJets;
		for (int32 i = 0; i < Jets; ++i)
		{
			const auto Along = [&](float H)
			{
				const float A = Spin + 2.f * PI * i / Jets - 3.2f * H, R = Radius * (0.1f + 0.6f * H * H);
				return Ground + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, H * High);
			};
			for (int32 k = 0; k < Parts; ++k)
			{
				const FVector From = Along(float(k) / Parts), To = Along(float(k + 1) / Parts);
				const float Seen = FMath::SmoothStep(bNear ? 950.f : 400.f, bNear ? 1650.f : 900.f, float(FMath::PointDistToSegment(FWeaponShow::Eye, From, To)));
				if (Seen > 0.f) Fx.LightBeam(From, To, FMath::Min(Radius * 0.035f, 32.f) * Thick * (1.f + 0.25f * k), i % 2 ? Light * 0.7f : Deep, 0.35f * Strong, FMath::Min((0.55f - 0.09f * k) * Strong * Seen, 0.95f));
			}
		}
		Fx.Disc(Ground, Radius, Deep, FMath::Min(0.1f * Strong, 1.f));
	}

	/** How strong the jets of a tower's tornado are. 0 is the single spinning piece, which the owner chose. Not part of the calmer view, because towers aren't either. */
	static inline FCalmNumber Funnels = FCalmNumber(TEXT("ViewTowerTwisters"));
	/** A tornado that a tower sends out, and Tornado Drift's as long as its model isn't there. All its jets turn as one piece. */
	static void Funnel(AFxField& Fx, const FVector& Ground, float Radius, float High, float Spin)
	{
		const float Strong = Funnels.Now();
		if (Strong > 0.f) Twister(Fx, Ground, Radius, High, Spin, FLinearColor(0.35f, 0.75f, 0.95f), FLinearColor(1.f, 1.f, 1.f), Strong * 1.3f, 2.f); // it's small next to a merged one
		else Fx.Tornado(Ground, Radius, High, Spin);
	}

	/** Light from something in the air down to the ground, as wide as Wide. It shows where a small thing works, from far away. */
	static void Ray(AFxField& Fx, const FVector& Ground, const FVector& Top, float Wide, const FLinearColor& Color, float Alpha = 0.2f)
	{
		if (const float Strong = Beam(); Strong > 0.f && FVector::DistSquared(Ground, Top) > 100.) Fx.LightBeam(Ground, Top, Wide, Color, 0.7f * Strong, FMath::Min(Alpha * Strong, 0.8f));
	}

	/** What burns behind something fast: a wide one, and a hot short one inside. Way is where it flies. */
	static void Tail(AFxField& Fx, const FVector& At, const FVector& Way, float Long, float Wide, const FLinearColor& Outside, const FLinearColor& Inside)
	{
		const float Strong = Beam();
		if (Strong <= 0.f || Way.IsNearlyZero()) return;
		Fx.LightBeam(At, At - Way * Long, Wide, Outside, 0.8f * Strong, FMath::Min(0.28f * Strong, 0.9f));
		Fx.LightBeam(At, At - Way * Long * 0.45f, Wide * 0.55f, Inside, 1.f * Strong, FMath::Min(0.45f * Strong, 0.95f));
	}

	/** Whether something this big stands beside the road and hides no boss. Then it's drawn clearly, however much of the picture is taken. */
	static bool Aside(const ABuggyPawn* Car, const ACrowd& Crowd, const FVector& Middle, float Round)
	{
		return FClearFight::Now() && Car && !Crowd.Boss() && FDriversView(*Car).Room(Middle, Round) > 0.;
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

/** Small lights that fly to the car from everybody who was hit behind the camera. So the driver sees that something back there works, and how well. */
struct FSouls
{
	static constexpr int32 Most = 12;
	static constexpr float Flight = 0.55f;
	struct FSoul { FVector From; float T; int32 Kind; };
	TArray<FSoul> List;

	void Add(const FVector& From) { if (List.Num() < Most && FWeaponStage::Beam() > 0.f) List.Add({ From, -0.04f * (List.Num() % 6), List.Num() }); }
	void Move(float Dt) { for (FSoul& S : List) S.T += Dt / Flight; List.RemoveAll([](const FSoul& S) { return S.T >= 1.3f; }); }
	void Draw(AFxField& Fx, const FVector& Car, float Size, const FLinearColor& A, const FLinearColor& B) const
	{
		for (const FSoul& S : List)
		{
			// They rise first, and then dive into the car from above.
			const auto Along = [&](float U) { U = FMath::Clamp(U, 0.f, 1.f); return FMath::Lerp(S.From, Car + FVector(0, 0, 120), double(U * U)) + FVector(0, 0, 420.f * FMath::Sin(U * PI) * (0.7f + 0.15f * (S.Kind % 5))); };
			const FVector Head = Along(S.T), Back = Along(S.T - 0.2f);
			if (S.T > 0.f && !(Head - Back).IsNearlyZero(20.)) Fx.LightBeam(Head, Back, 15.f * Size, S.Kind % 2 ? A : B, 0.9f * FWeaponStage::Beam(), FMath::Min(0.6f * FWeaponStage::Beam(), 0.9f));
		}
	}
};
