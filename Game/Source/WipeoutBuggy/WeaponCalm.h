#pragma once

#include "GameData.h"
#include "WeaponDriversView.h"
#include "WeaponShow.h"

/** One number from data/rules.csv that the F1 menu can change. */
struct FCalmNumber
{
	explicit FCalmNumber(const TCHAR* InRule) : Rule(InRule) {}
	const TCHAR* Rule;
	/** From the F1 menu. Below 0 is what the table says. */
	float Mine = -1.f;
	float Usual() const
	{
		if (RuleName.IsNone()) RuleName = FName(Rule);
		return FGameData::Get().Rule(RuleName);
	}
	float Now() const { return Mine >= 0.f ? Mine : Usual(); }
private:
	mutable FName RuleName;
};

/** A boss, as a line from his feet to his head. Nothing of the weapons may hide him. */
struct FBossInView { FVector Feet = FVector::ZeroVector; double Tall = 400.; };

/**
 * Small and plain at first, huge at the end, and the road stays in sight however many weapons are on the car.
 *
 * 1. Every weapon starts small, see Small(), with next to no show around it, see Show() and WeaponShow.h. Both grow with its level, up to the mini evolutions and merges.
 *    What stays with the car circles above it or swims beside it, see where bOn is asked.
 * 2. Together, all weapons may only cover so much of the road ahead: little at the start of a round, a lot at the end. Whatever goes beyond that gets see-through, everything in front of the road alike.
 * 3. They share the whole picture the same way. There the biggest one gives way first, so small shots always stay clear.
 * 4. Nothing hides a boss or the car, and once a round is over the weapons leave the picture.
 *
 * Only what you see changes. Damage and reach stay as they are.
 */
class FCalmView
{
public:
	/** F1: off is how it was on 23 December. */
	static inline bool bOn = true;
	/** F1: off is the first calm version, where weapons only get smaller. */
	static inline bool bGrows = true;
	/** F1: weapons leave the picture once a round is won or lost. */
	static inline bool bEnds = true;
	/** F1 "What costs speed": fast ray-cone culling, lazy transform inverse and precomputed boss segments. */
	static inline bool bFast = true;
	/** F1 and tests: the budgets as if the round were this far, 0 to 1. Below 0 is how far it really is. */
	static inline float Pretend = -1.f;
	/** Pieces faded down to or below this share are skipped instead of drawn dotted. 0 draws everything. */
	static inline float SkipBelow = 0.f;
	/** How much show a weapon makes at each level, and as a mini evolution or merge. */
	static inline FCalmNumber Shows[6] = { FCalmNumber(TEXT("ViewShowLevel1")), FCalmNumber(TEXT("ViewShowLevel2")), FCalmNumber(TEXT("ViewShowLevel3")), FCalmNumber(TEXT("ViewShowLevel4")), FCalmNumber(TEXT("ViewShowLevel5")), FCalmNumber(TEXT("ViewShowLast")) };
	/** How much of the whole picture all weapons together may take: at the start of a round, in the middle, and at the end. */
	static inline FCalmNumber Picture[3] = { FCalmNumber(TEXT("ViewPictureEarly")), FCalmNumber(TEXT("ViewPictureMiddle")), FCalmNumber(TEXT("ViewPictureLate")) };
	/** For the F1 menu: how much of the picture they'd take without fading, and how much they do. */
	static inline float Wants = 0.f, Takes = 0.f;
	static inline FCalmNumber Sizes[5] = { FCalmNumber(TEXT("ViewSizeLevel1")), FCalmNumber(TEXT("ViewSizeLevel2")), FCalmNumber(TEXT("ViewSizeLevel3")), FCalmNumber(TEXT("ViewSizeLevel4")), FCalmNumber(TEXT("ViewSizeLevel5")) };
	/** How much of the road ahead all weapons together may cover: at the start of a round, in the middle, and at the end. */
	static inline FCalmNumber Most[3] = { FCalmNumber(TEXT("ViewMostEarly")), FCalmNumber(TEXT("ViewMostMiddle")), FCalmNumber(TEXT("ViewMostLate")) };
	/** Nothing gets more see-through than this. */
	static inline FCalmNumber Least = FCalmNumber(TEXT("ViewLeast"));
	/** How clear the line on the ground is that shows how far something small really hits. 0 is none. */
	static inline FCalmNumber Marks = FCalmNumber(TEXT("ViewReachMark"));
	/** For the F1 menu: how much of the road ahead they'd cover right now without fading, and how much they do. */
	static inline float Would = 0.f, Does = 0.f;

	/** How much smaller than in weapon_levels.csv a weapon looks. The bigger it is by nature, the more it shrinks. Mini evolutions and merges stay as they are. */
	static float Small(FName Weapon, int32 Level, bool bEvolved)
	{
		if (!bOn || bEvolved || Level < 1) return 1.f;
		const int32 Idx = FMath::Min(Level, 5) - 1;
		if (!bGrows)
		{
			static const float First[5] = { 0.42f, 0.46f, 0.52f, 0.56f, 0.6f };
			static const TSet<FName> Stay = { "SharkPack", "RubberDuckArmy" }, Come = { "InflatableFlamingo", "SeagullSwarm", "CrabCrew", "CoconutMortar", "BoomerangSurfboard", "MeteorLanding", "HarpoonChain" };
			return Stay.Contains(Weapon) ? First[Idx] : Come.Contains(Weapon) ? FMath::Sqrt(First[Idx]) : 1.f;
		}
		// 1 shrinks as much as rules.csv says, 0.5 by the square root of it. Those that aren't here only have their Size: they are small enough, or it is their hit that you see.
		static const TMap<FName, float> Share = { { "SharkPack", 1.f }, { "RubberDuckArmy", 1.f }, { "WhaleDrop", 1.f }, { "PersonalWave", 0.35f }, { "InflatableFlamingo", 0.7f }, { "SeagullSwarm", 0.5f }, { "CrabCrew", 0.5f }, { "CoconutMortar", 0.5f },
			{ "BoomerangSurfboard", 0.5f }, { "MeteorLanding", 0.5f }, { "HarpoonChain", 0.6f }, { "UFO", 0.6f }, { "TornadoDrift", 0.6f }, { "GhostCars", 0.3f }, { "BubbleBlower", 0.5f }, { "BlackHoleDrain", 0.3f }, { "DiscoBall", 0.5f }, { "GiantOctopus", 1.f }, { "FireTrail", 0.7f } };
		const float* How = Share.Find(Weapon);
		return How ? FMath::Pow(FMath::Max(Sizes[Idx].Now(), 0.05f), *How) : 1.f;
	}

	/** How much show a weapon makes, for FWeaponShow. bLast: a mini evolution or a merge. */
	static float Show(int32 Level, bool bLast)
	{
		if (!bOn || !bGrows || (Level < 1 && !bLast)) return 1.f;
		return Shows[bLast ? 5 : FMath::Min(Level, 5) - 1].Now();
	}

	/** From one of three numbers to the next. Late: 0 at the start of a round, 1 at the end. */
	static float Between(const FCalmNumber (&N)[3], float Late)
	{
		const float Alpha = FMath::Clamp(Late, 0.f, 1.f) * 2.f;
		return Alpha < 1.f ? FMath::Lerp(N[0].Now(), N[1].Now(), Alpha) : FMath::Lerp(N[1].Now(), N[2].Now(), Alpha - 1.f);
	}

	/** Once a frame before the weapons are drawn. Late: 0 at the start of a round, 1 at the end. Floor gives the height of the ground at a point. */
	void Begin(const ABuggyPawn& Car, float Late, bool bOver, TConstArrayView<FBossInView> InBosses, float Dt, TFunctionRef<float(const FVector&)> Floor)
	{
		const FDriversView View(Car);
		Bosses.Reset();
		Bosses.Append(InBosses);
		FWeaponShow::Eye = View.Eye; FWeaponShow::Forward = Car.CameraPlace().GetRotation().GetForwardVector();
		FWeaponShow::Frame = FMath::Max(2.25f * FMath::Square(FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(Car.CameraFov(), 5.f, 170.f) * 0.5f))), 0.01f);
		Here = FMath::FInterpConstantTo(Here, bOver && bOn && bGrows && bEnds ? 0.f : 1.f, Dt, bOver ? 0.7f : 3.f);
		Largest = FMath::FInterpTo(Largest, NextLargest, Dt, NextLargest < Largest ? 14.f : 3.f);
		Room = Between(Picture, Late);
		CachedLeast = Least.Now();
		bFadeNow = bOn && FDriversView::bFade;
		bFadeGrows = bFadeNow && bGrows;
		Took.Reset(); Takes = 0.f;
		Eye = View.Eye; Hull = View.At; Size = Car.GetSize();
		BossTests.Reset();
		BossTests.Reserve(InBosses.Num());
		for (const FBossInView& Boss : InBosses) BossTests.Add(MakeTarget(Boss.Feet, Boss.Tall));
		HullTest = MakeTarget(Hull - FVector(0, 0, 60. * Size), 220. * Size);
		// What counts is 6 to 40 m ahead of the car, 6 m wide, along the way it's turning into. Close by the road fills more of the picture, so it counts more.
		float Sum = 0.f;
		RayBounds = FBox(ForceInit);
		RayBounds += Eye;
		FVector MeanDir = FVector::ZeroVector;
		for (int32 RowIdx = 0; RowIdx < Rows; ++RowIdx)
		{
			const float Far = 600.f + 3400.f * FMath::Square(float(RowIdx) / (Rows - 1)), Secs = Far / float(View.Pace);
			FVector RowMid = View.Path(Secs);
			const FVector RowWay = (View.Path(Secs + 0.05f) - RowMid).GetSafeNormal2D(), RowSide(-RowWay.Y, RowWay.X, 0);
			RowMid.Z = Floor(RowMid) + 40.f; // flat things on the ground hide nothing
			for (int32 ColIdx = 0; ColIdx < 3; ++ColIdx)
			{
				const int32 CellIdx = RowIdx * 3 + ColIdx;
				Spot[CellIdx] = RowMid + RowSide * (200. * (ColIdx - 1));
				RayBounds += Spot[CellIdx];
				RayDir[CellIdx] = Spot[CellIdx] - Eye;
				MeanDir += RayDir[CellIdx];
				const double LenSq = RayDir[CellIdx].SizeSquared();
				RayInvLenSq[CellIdx] = LenSq > 1e-6 ? 1.0 / LenSq : 0.0;
				Counts[CellIdx] = 1.f / FMath::Max(Far + 840.f, 1.f);
				Sum += Counts[CellIdx];
			}
		}
		ConeAxis = MeanDir.GetSafeNormal();
		ConeMinProj = 0.0;
		for (int32 CellIdx = 0; CellIdx < Rows * 3; ++CellIdx)
		{
			ConeMinProj = FMath::Min(ConeMinProj, FVector::DotProduct(RayDir[CellIdx], ConeAxis));
		}
		for (float& CountVal : Counts) CountVal /= Sum;
		for (auto& Row : Clear) for (float& ClearVal : Row) ClearVal = 1.f;
		// Last frame says how much has to go. It fades quickly and comes back slowly, so nothing flickers.
		const float Limit = bGrows ? Between(Most, Late) : Late < 0.34f ? 0.1f : Late < 0.67f ? 0.2f : 0.3f;
		float Want = 1.f;
		if (bFadeNow && Would > Limit)
		{
			Want = Steps[Tries - 1];
			for (int32 TryIdx = 1; TryIdx < Tries; ++TryIdx) if (Hid[TryIdx] <= Limit)
			{
				Want = FMath::GetMappedRangeValueClamped(FVector2f(Hid[TryIdx], Hid[TryIdx - 1]), FVector2f(Steps[TryIdx], Steps[TryIdx - 1]), Limit);
				break;
			}
			Want = FMath::Max(Want, CachedLeast);
		}
		Keep = FMath::FInterpTo(Keep, Want, Dt, Want < Keep ? 14.f : 3.f);
	}

	/** How much of a piece may be seen. Box is the model's own box. */
	float Let(FName Piece, const FBox& Box, const FTransform& At, float Fade)
	{
		if (!bFast) return LetSlow(Piece, Box, At, Fade);

		const FVector Extent = Box.GetExtent();
		const FVector AbsScale = At.GetScale3D().GetAbs();
		const FVector Half = Extent * AbsScale;
		const FVector PieceMid = At.TransformPosition(Box.GetCenter());
		const FVector MidFromEye = PieceMid - Eye;
		const double DistEyeSq = MidFromEye.SizeSquared();
		const double DistHullSq = FVector::DistSquared(PieceMid, Hull);
		const double Round = Extent.Size() * AbsScale.GetMax();
		const bool bHollow = IsHollow(Piece);
		float ThinVal = 1.f;
		bool bHasThin = false;
		FLazyInv Inv(At, Box, Extent);

		const float Free = RoadFast(Piece, Box, At, PieceMid, MidFromEye, DistEyeSq, DistHullSq, Round, bHollow, Fade * Here, ThinVal, bHasThin, Inv);
		float Out = Free;

		const double FarSq = FMath::Max(DistEyeSq, 10000.0);
		float Big = 0.f;
		if (FVector::DotProduct(MidFromEye, FWeaponShow::Forward) >= 0.45 * FMath::Sqrt(FarSq))
		{
			if (!bHasThin) { ThinVal = Thin(Piece); bHasThin = true; }
			// From any side a box shows a quarter of its surface on average, and models fill about half of that.
			// What lies flat on the ground is seen at a slant.
			const bool bFlat = Half.Z < 0.12 * FMath::Min(Half.X, Half.Y);
			const double Area = bFlat ? Half.X * Half.Y * ThinVal : (Half.X * Half.Y + Half.Y * Half.Z + Half.X * Half.Z) * ThinVal;
			Big = float(FMath::Min(Area / (FarSq * FWeaponShow::Frame), 1.0));
		}
		if (Big > 0.f)
		{
			Took.Add(Big);
			if (bFadeGrows)
			{
				if (Big > Largest) Out = FMath::Min(Out, FMath::Max(Largest / Big, CachedLeast) * Here);
				if (Out > 0.22f)
				{
					const double HalfSizeSq = Half.SizeSquared();
					if (!BossTests.IsEmpty() && HidesBossFast(MidFromEye, DistEyeSq, HalfSizeSq, Inv)) Out = 0.22f;
					// However wild it gets, the driver sees the car. What's mounted on it doesn't count.
					if (Out > 0.4f && !bHollow)
					{
						const bool bMounted = HalfSizeSq < FMath::Square(170. * Size) && DistHullSq < FMath::Square(240. * Size);
						if (!bMounted && HidesTargetFast(HullTest, MidFromEye, DistEyeSq, HalfSizeSq, Inv)) Out = 0.4f;
					}
				}
			}
			if (SkipBelow > 0.f && Out <= SkipBelow) return 0.f;
			Takes += Big * Out;
			if (FWeaponShow::bMeter && !FWeaponShow::Of.IsNone()) FWeaponShow::Metered.FindOrAdd(FWeaponShow::Of) += Big * Out * MeterDt;
		}
		if (FWeaponShow::bReach && Out > 0.1f) FWeaponShow::Seen(PieceMid, FVector2f(Half.X, Half.Y), At.Rotator().Yaw);
		return Out;
	}

	/** 1 while a round is on, 0 a moment after it's over. For what never fades otherwise. */
	float Stays() const { return Here; }

	/** Seconds of this frame, for the meter. */
	float MeterDt = 0.f;

	/** How much of the road and of the picture was covered in the last frame. */
	void End()
	{
		for (int32 TryIdx = 0; TryIdx < Tries; ++TryIdx)
		{
			Hid[TryIdx] = 0.f;
			for (int32 CellIdx = 0; CellIdx < Rows * 3; ++CellIdx) Hid[TryIdx] += Counts[CellIdx] * (1.f - Clear[TryIdx][CellIdx]);
		}
		Would = Hid[0];
		Does = FMath::GetMappedRangeValueClamped(FVector2f(Steps[Tries - 1], 1.f), FVector2f(Hid[Tries - 1], Hid[0]), Keep);
		// The biggest gives way first: nobody may take more than Largest, and that is so big that all together just fit.
		Took.Sort();
		Wants = 0.f;
		for (const float Val : Took) Wants += Val;
		NextLargest = 1.f;
		if (Wants <= Room) return;
		float Left = Room;
		for (int32 Idx = 0; Idx < Took.Num(); ++Idx)
		{
			const float Fair = Left / (Took.Num() - Idx);
			if (Took[Idx] > Fair) { NextLargest = Fair; break; }
			Left -= Took[Idx];
		}
	}

private:
	struct FBossTest
	{
		FVector Points[3];
		FVector SegDir[3];
		double SegInvLenSq[3] = {};
		double DistEyeSq = 0.0;
	};

	struct FLazyInv
	{
		FLazyInv(const FTransform& InAt, const FBox& InBox, const FVector& InExtent) : PieceAt(InAt), PieceBox(InBox), PieceExtent(InExtent) {}
		const FTransform& PieceAt;
		const FBox& PieceBox;
		const FVector& PieceExtent;
		bool bReady = false;
		FTransform InvAt;
		FVector From = FVector::ZeroVector;
		FBox Core = FBox(ForceInit);

		FORCEINLINE void Prepare(const FVector& EyePos)
		{
			if (bReady) return;
			bReady = true;
			InvAt = PieceAt.Inverse();
			From = InvAt.TransformPosition(EyePos);
			Core = PieceBox.ExpandBy(-PieceExtent * 0.22);
		}
	};

	FBossTest MakeTarget(const FVector& Feet, double Tall) const
	{
		static constexpr double Heights[3] = { 0.25, 0.55, 0.85 };
		FBossTest Target;
		Target.DistEyeSq = FVector::DistSquared(Feet, Eye);
		for (int32 PtIdx = 0; PtIdx < 3; ++PtIdx)
		{
			Target.Points[PtIdx] = Feet + FVector(0, 0, Tall * Heights[PtIdx]);
			Target.SegDir[PtIdx] = Target.Points[PtIdx] - Eye;
			const double LenSq = Target.SegDir[PtIdx].SizeSquared();
			Target.SegInvLenSq[PtIdx] = LenSq > 1e-6 ? 1.0 / LenSq : 0.0;
		}
		return Target;
	}

	bool HidesBossFast(const FVector& MidFromEye, double DistEyeSq, double RoundSq, FLazyInv& Inv) const
	{
		for (const FBossTest& Target : BossTests) if (HidesTargetFast(Target, MidFromEye, DistEyeSq, RoundSq, Inv)) return true;
		return false;
	}

	bool HidesTargetFast(const FBossTest& Target, const FVector& MidFromEye, double DistEyeSq, double RoundSq, FLazyInv& Inv) const
	{
		if (DistEyeSq > Target.DistEyeSq) return false; // behind him
		for (int32 PtIdx = 0; PtIdx < 3; ++PtIdx)
		{
			const double SegT = FMath::Clamp(FVector::DotProduct(MidFromEye, Target.SegDir[PtIdx]) * Target.SegInvLenSq[PtIdx], 0.0, 1.0);
			if ((MidFromEye - Target.SegDir[PtIdx] * SegT).SizeSquared() > RoundSq) continue;
			Inv.Prepare(Eye);
			const FVector Into = Inv.InvAt.TransformPosition(Target.Points[PtIdx]);
			if (FMath::LineBoxIntersection(Inv.Core, Inv.From, Into, Into - Inv.From)) return true;
		}
		return false;
	}

	/** The car is always inside of these. */
	static FORCEINLINE bool IsHollow(FName Piece)
	{
		static const FName BeatRing(TEXT("BeatRing")), DiscoLights(TEXT("Disco_Lights"));
		return Piece == BeatRing || Piece == DiscoLights;
	}

	static const TSet<FName>& HollowSet() { static const TSet<FName> List = { "BeatRing", "Disco_Lights" }; return List; }

	float RoadFast(FName Piece, const FBox& PieceBox, const FTransform& PieceAt, const FVector& PieceMid, const FVector& MidFromEye, double DistEyeSq, double DistHullSq, double Round, bool bHollow, float Fade, float& ThinVal, bool& bHasThin, FLazyInv& Inv)
	{
		// Everything that can't be between the camera and the road is through here.
		if (Round < 170. * Size && DistHullSq < FMath::Square(240. * Size)) return Fade; // sits on the car
		if (DistEyeSq > FMath::Square(Round + 5200.)) return Fade;
		// Reject pieces outside the ray AABB or behind the view cone before inverting At, unless within lens-fade distance.
		const bool bCloseToLens = DistEyeSq < FMath::Square(Round + 450.);
		if (!bCloseToLens)
		{
			if (PieceMid.X + Round < RayBounds.Min.X || PieceMid.X - Round > RayBounds.Max.X
				|| PieceMid.Y + Round < RayBounds.Min.Y || PieceMid.Y - Round > RayBounds.Max.Y
				|| PieceMid.Z + Round < RayBounds.Min.Z || PieceMid.Z - Round > RayBounds.Max.Z) return Fade;
			if (FVector::DotProduct(MidFromEye, ConeAxis) < ConeMinProj - Round) return Fade;
		}
		const double RoundSq = Round * Round;
		Inv.Prepare(Eye);
		const bool bInside = Inv.Core.IsInsideOrOn(Inv.From);
		// Right in front of the lens it would fill the picture, so it's nearly gone there.
		if (bFadeNow && bCloseToLens && !(bGrows && bHollow))
		{
			const double NearDist = bInside ? 0. : FVector::Dist(Eye, PieceAt.TransformPosition(PieceBox.GetClosestPointTo(Inv.From)));
			if (NearDist < 450.) Fade = FMath::Min(Fade, FMath::GetMappedRangeValueClamped(FVector2f(100.f, 450.f), FVector2f(CachedLeast, 1.f), float(NearDist)));
		}
		float HidWeight = 0.f;
		uint32 Which = 0;
		for (int32 RayIdx = 0; RayIdx < Rows * 3; ++RayIdx)
		{
			if (!bInside)
			{
				const double RayT = FMath::Clamp(FVector::DotProduct(MidFromEye, RayDir[RayIdx]) * RayInvLenSq[RayIdx], 0.0, 1.0);
				if ((MidFromEye - RayDir[RayIdx] * RayT).SizeSquared() > RoundSq) continue;
			}
			const FVector RayTo = Inv.InvAt.TransformPosition(Spot[RayIdx]);
			if (!FMath::LineBoxIntersection(Inv.Core, Inv.From, RayTo, RayTo - Inv.From)) continue;
			Which |= 1u << RayIdx; HidWeight += Counts[RayIdx];
		}
		if (HidWeight < 0.004f) return Fade;
		if (!bHasThin) { ThinVal = Thin(Piece); bHasThin = true; }
		for (int32 TryIdx = 0; TryIdx < Tries; ++TryIdx)
		{
			const float Mult = 1.f - 0.98f * FMath::Min(Fade, Steps[TryIdx]) * ThinVal;
			for (int32 RayIdx = 0; RayIdx < Rows * 3; ++RayIdx) if (Which >> RayIdx & 1u) Clear[TryIdx][RayIdx] *= Mult;
		}
		return FMath::Min(Fade, Keep);
	}

	// ---- Original unoptimized path, kept for F1 / -SpeedCompare=CalmFast A/B comparison
	bool HidesBossSlow(const FBox& Box, const FTransform& At, const FVector& Mid, double Round) const
	{
		for (const FBossInView& Boss : Bosses) if (HidesSlow(Boss, Box, At, Mid, Round)) return true;
		return false;
	}
	bool HidesSlow(const FBossInView& Boss, const FBox& Box, const FTransform& At, const FVector& Mid, double Round) const
	{
		if (FVector::DistSquared(Mid, Eye) > FVector::DistSquared(Boss.Feet, Eye)) return false;
		for (const double Up : { 0.25, 0.55, 0.85 })
		{
			const FVector To = Boss.Feet + FVector(0, 0, Boss.Tall * Up);
			if (FMath::PointDistToSegmentSquared(Mid, Eye, To) > FMath::Square(Round)) continue;
			const FVector From = At.InverseTransformPosition(Eye), Into = At.InverseTransformPosition(To);
			if (FMath::LineBoxIntersection(Box.ExpandBy(-Box.GetExtent() * 0.22), From, Into, Into - From)) return true;
		}
		return false;
	}
	float RoadSlow(FName Piece, const FBox& Box, const FTransform& At, float Fade)
	{
		const FVector Mid = At.TransformPosition(Box.GetCenter());
		const double Round = Box.GetExtent().Size() * At.GetScale3D().GetAbsMax();
		if (Round < 170. * Size && FVector::DistSquared(Mid, Hull) < FMath::Square(240. * Size)) return Fade;
		if (FVector::DistSquared(Mid, Eye) > FMath::Square(Round + 5200.)) return Fade;
		const FVector From = At.InverseTransformPosition(Eye);
		const FBox Core = Box.ExpandBy(-Box.GetExtent() * 0.22);
		const bool bInside = Core.IsInsideOrOn(From);
		if (bOn && FDriversView::bFade && !(bGrows && HollowSet().Contains(Piece)))
		{
			const double NearDist = bInside ? 0. : FVector::Dist(Eye, At.TransformPosition(Box.GetClosestPointTo(From)));
			if (NearDist < 450.) Fade = FMath::Min(Fade, FMath::GetMappedRangeValueClamped(FVector2f(100.f, 450.f), FVector2f(Least.Now(), 1.f), float(NearDist)));
		}
		const float Thinness = Thin(Piece);
		float HidSum = 0.f;
		uint32 Which = 0;
		for (int32 CellIdx = 0; CellIdx < Rows * 3; ++CellIdx)
		{
			if (!bInside && FMath::PointDistToSegmentSquared(Mid, Eye, Spot[CellIdx]) > FMath::Square(Round)) continue;
			const FVector To = At.InverseTransformPosition(Spot[CellIdx]);
			if (!FMath::LineBoxIntersection(Core, From, To, To - From)) continue;
			Which |= 1u << CellIdx; HidSum += Counts[CellIdx];
		}
		if (HidSum < 0.004f) return Fade;
		for (int32 TryIdx = 0; TryIdx < Tries; ++TryIdx) for (int32 CellIdx = 0; CellIdx < Rows * 3; ++CellIdx) if (Which >> CellIdx & 1u) Clear[TryIdx][CellIdx] *= 1.f - 0.98f * FMath::Min(Fade, Steps[TryIdx]) * Thinness;
		return FMath::Min(Fade, Keep);
	}
	float LetSlow(FName Piece, const FBox& Box, const FTransform& At, float Fade)
	{
		const float Free = RoadSlow(Piece, Box, At, Fade * Here);
		const FVector Half = Box.GetExtent() * At.GetScale3D().GetAbs(), Mid = At.TransformPosition(Box.GetCenter());
		const float Thinness = Thin(Piece);
		const bool bFlat = Half.Z < 0.12 * FMath::Min(Half.X, Half.Y);
		const float Big = FWeaponShow::Covers(Mid, bFlat ? Half.X * Half.Y * Thinness : (Half.X * Half.Y + Half.Y * Half.Z + Half.X * Half.Z) * Thinness);
		float Out = Free;
		if (Big > 0.f)
		{
			Took.Add(Big);
			if (bOn && bGrows && FDriversView::bFade)
			{
				if (Big > Largest) Out = FMath::Min(Out, FMath::Max(Largest / Big, Least.Now()) * Here);
				if (HidesBossSlow(Box, At, Mid, Half.Size())) Out = FMath::Min(Out, 0.22f);
				const bool bMounted = Half.Size() < 170. * Size && FVector::DistSquared(Mid, Hull) < FMath::Square(240. * Size);
				if (!bMounted && !HollowSet().Contains(Piece) && HidesSlow({ Hull - FVector(0, 0, 60. * Size), 220. * Size }, Box, At, Mid, Half.Size())) Out = FMath::Min(Out, 0.4f);
			}
			if (SkipBelow > 0.f && Out <= SkipBelow) return 0.f;
			Takes += Big * Out;
			if (FWeaponShow::bMeter && !FWeaponShow::Of.IsNone()) FWeaponShow::Metered.FindOrAdd(FWeaponShow::Of) += Big * Out * MeterDt;
		}
		if (FWeaponShow::bReach && Out > 0.1f) FWeaponShow::Seen(Mid, FVector2f(Half.X, Half.Y), At.Rotator().Yaw);
		return Out;
	}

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
	FVector Eye = FVector::ZeroVector, Hull = FVector::ZeroVector, ConeAxis = FVector::ForwardVector, Spot[Rows * 3], RayDir[Rows * 3];
	FBox RayBounds = FBox(ForceInit);
	double RayInvLenSq[Rows * 3] = {}, ConeMinProj = 0.0;
	double Size = 1.;
	float Counts[Rows * 3] = {}, Clear[Tries][Rows * 3] = {}, Hid[Tries] = {}, Keep = 1.f;
	TArray<FBossInView> Bosses;
	TArray<FBossTest> BossTests;
	FBossTest HullTest;
	/** How much of the picture every piece took in this frame, and how much one may take. */
	TArray<float> Took;
	float Largest = 1.f, NextLargest = 1.f, Room = 1.f;
	/** 1 while a round is on, 0 a moment after it's over. */
	float Here = 1.f;
	float CachedLeast = 0.15f;
	bool bFadeNow = true, bFadeGrows = true;
};
