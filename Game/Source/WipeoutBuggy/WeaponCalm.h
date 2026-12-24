#pragma once

#include "GameData.h"
#include "WeaponDriversView.h"

/** One number from data/rules.csv that the F1 menu can change. */
struct FCalmNumber
{
	explicit FCalmNumber(const TCHAR* InRule) : Rule(InRule) {}
	const TCHAR* Rule;
	/** From the F1 menu. Below 0 is what the table says. */
	float Mine = -1.f;
	float Usual() const { return FGameData::Get().Rule(Rule); }
	float Now() const { return Mine >= 0.f ? Mine : Usual(); }
};

/**
 * Keeps the road in sight, however many weapons are on the car.
 *
 * 1. What stays with the car starts small and circles above it or swims beside it, see Small() and where bOn is asked. Big shows are for the last levels, mini evolutions and merges.
 * 2. Together, all weapons may only cover so much of the road ahead: less early in a round, more towards the end. Whatever goes beyond that gets see-through, everything in front of the road alike.
 *
 * Only what you see changes. Damage and reach stay as they are.
 */
class FCalmView
{
public:
	/** F1: off is how it was on 23 December. */
	static inline bool bOn = true;
	static inline FCalmNumber Sizes[5] = { FCalmNumber(TEXT("ViewSizeLevel1")), FCalmNumber(TEXT("ViewSizeLevel2")), FCalmNumber(TEXT("ViewSizeLevel3")), FCalmNumber(TEXT("ViewSizeLevel4")), FCalmNumber(TEXT("ViewSizeLevel5")) };
	/** How much of the road ahead all weapons together may cover: in the first third of a round, in the second, and after that. */
	static inline FCalmNumber Most[3] = { FCalmNumber(TEXT("ViewMostEarly")), FCalmNumber(TEXT("ViewMostMiddle")), FCalmNumber(TEXT("ViewMostLate")) };
	/** Nothing gets more see-through than this. */
	static inline FCalmNumber Least = FCalmNumber(TEXT("ViewLeast"));
	/** For the F1 menu: how much of the road ahead they'd cover right now without fading, and how much they do. */
	static inline float Would = 0.f, Does = 0.f;

	/** How much smaller than in weapon_levels.csv a weapon looks. Ducks and sharks are always around the car. The others come and go, so they shrink less. Mini evolutions stay as they are. */
	static float Small(FName Weapon, int32 Level, bool bEvolved)
	{
		static const TSet<FName> Stay = { "SharkPack", "RubberDuckArmy" }, Come = { "InflatableFlamingo", "SeagullSwarm", "CrabCrew", "CoconutMortar", "BoomerangSurfboard", "MeteorLanding", "HarpoonChain" };
		if (!bOn || bEvolved || Level < 1) return 1.f;
		const float S = FMath::Max(Sizes[FMath::Min(Level, 5) - 1].Now(), 0.05f);
		return Stay.Contains(Weapon) ? S : Come.Contains(Weapon) ? FMath::Sqrt(S) : 1.f;
	}

	/** Once a frame before the weapons are drawn. Third: 0 early in the round, 1 in the middle, 2 late. Floor gives the height of the ground at a point. */
	void Begin(const ABuggyPawn& Car, int32 Third, float Dt, TFunctionRef<float(const FVector&)> Floor)
	{
		const FDriversView View(Car);
		Eye = View.Eye; Hull = View.At; Size = Car.GetSize();
		// What counts is 6 to 40 m ahead of the car, 6 m wide, along the way it's turning into. Close by the road fills more of the picture, so it counts more.
		float Sum = 0.f;
		for (int32 r = 0; r < Rows; ++r)
		{
			const float Far = 600.f + 3400.f * FMath::Square(float(r) / (Rows - 1)), Secs = Far / float(View.Pace);
			FVector Mid = View.Path(Secs);
			const FVector Way = (View.Path(Secs + 0.05f) - Mid).GetSafeNormal2D(), Side(-Way.Y, Way.X, 0);
			Mid.Z = Floor(Mid) + 40.f; // flat things on the ground hide nothing
			for (int32 c = 0; c < 3; ++c)
			{
				const int32 i = r * 3 + c;
				Spot[i] = Mid + Side * (200. * (c - 1));
				Counts[i] = 1.f / FMath::Max(Far + 840.f, 1.f);
				Sum += Counts[i];
			}
		}
		for (float& C : Counts) C /= Sum;
		for (auto& Row : Clear) for (float& C : Row) C = 1.f;
		// Last frame says how much has to go. It fades quickly and comes back slowly, so nothing flickers.
		const float Limit = Most[FMath::Clamp(Third, 0, 2)].Now();
		float Want = 1.f;
		if (bOn && FDriversView::bFade && Would > Limit)
		{
			Want = Steps[Tries - 1];
			for (int32 k = 1; k < Tries; ++k) if (Hid[k] <= Limit)
			{
				Want = FMath::GetMappedRangeValueClamped(FVector2f(Hid[k], Hid[k - 1]), FVector2f(Steps[k], Steps[k - 1]), Limit);
				break;
			}
			Want = FMath::Max(Want, Least.Now());
		}
		Keep = FMath::FInterpTo(Keep, Want, Dt, Want < Keep ? 14.f : 3.f);
	}

	/** How much of a piece may be seen. Box is the model's own box. */
	float Let(FName Piece, const FBox& Box, const FTransform& At, float Fade)
	{
		// Everything that can't be between the camera and the road is through here.
		const FVector Mid = At.TransformPosition(Box.GetCenter());
		const double Round = Box.GetExtent().Size() * At.GetScale3D().GetAbsMax();
		if (Round < 170. * Size && FVector::DistSquared(Mid, Hull) < FMath::Square(240. * Size)) return Fade; // sits on the car
		if (FVector::DistSquared(Mid, Eye) > FMath::Square(Round + 5200.)) return Fade;
		const FVector From = At.InverseTransformPosition(Eye);
		// The model doesn't fill its box.
		const FBox Core = Box.ExpandBy(-Box.GetExtent() * 0.22);
		const bool bInside = Core.IsInsideOrOn(From);
		// Right in front of the lens it would fill the picture, so it's nearly gone there.
		if (bOn && FDriversView::bFade)
		{
			const double Near = bInside ? 0. : FVector::Dist(Eye, At.TransformPosition(Box.GetClosestPointTo(From)));
			if (Near < 450.) Fade = FMath::Min(Fade, FMath::GetMappedRangeValueClamped(FVector2f(100.f, 450.f), FVector2f(Least.Now(), 1.f), float(Near)));
		}
		const float Thinness = Thin(Piece);
		float Hides = 0.f;
		uint32 Which = 0;
		for (int32 i = 0; i < Rows * 3; ++i)
		{
			if (!bInside && FMath::PointDistToSegmentSquared(Mid, Eye, Spot[i]) > FMath::Square(Round)) continue;
			const FVector To = At.InverseTransformPosition(Spot[i]);
			if (!FMath::LineBoxIntersection(Core, From, To, To - From)) continue;
			Which |= 1u << i; Hides += Counts[i];
		}
		if (Hides < 0.004f) return Fade;
		for (int32 k = 0; k < Tries; ++k) for (int32 i = 0; i < Rows * 3; ++i) if (Which >> i & 1u) Clear[k][i] *= 1.f - 0.98f * FMath::Min(Fade, Steps[k]) * Thinness;
		return FMath::Min(Fade, Keep);
	}

	void End()
	{
		for (int32 k = 0; k < Tries; ++k)
		{
			Hid[k] = 0.f;
			for (int32 i = 0; i < Rows * 3; ++i) Hid[k] += Counts[i] * (1.f - Clear[k][i]);
		}
		Would = Hid[0];
		Does = FMath::GetMappedRangeValueClamped(FVector2f(Steps[Tries - 1], 1.f), FVector2f(Hid[Tries - 1], Hid[0]), Keep);
	}

private:
	/** These are see-through already. */
	static float Thin(FName Piece)
	{
		static const TMap<FName, float> List = { { "Bubble", 0.4f }, { "Wrap_Film", 0.2f }, { "Wrap_Print", 0.2f }, { "Wrap_Bumps_1", 0.2f }, { "Wrap_Bumps_2", 0.2f }, { "Wrap_Bumps_3", 0.2f }, { "LaserBeam", 0.4f }, { "BeatRing", 0.5f }, { "Mothership_Beam", 0.3f },
			{ "Disco_Lights", 0.3f }, { "DiscoStar_Beams", 0.3f }, { "BathDuck_Bubble", 0.3f }, { "FrostCloud", 0.5f }, { "DizzyWind", 0.4f }, { "Water_Jet", 0.4f }, { "Fire_Jet", 0.4f }, { "Steam_Burst", 0.5f } };
		const float* T = List.Find(Piece);
		return T ? *T : 1.f;
	}

	static constexpr int32 Rows = 10, Tries = 6;
	static constexpr float Steps[Tries] = { 1.f, 0.7f, 0.48f, 0.32f, 0.2f, 0.1f };
	FVector Eye = FVector::ZeroVector, Hull = FVector::ZeroVector, Spot[Rows * 3];
	double Size = 1.;
	float Counts[Rows * 3] = {}, Clear[Tries][Rows * 3] = {}, Hid[Tries] = {}, Keep = 1.f;
};
