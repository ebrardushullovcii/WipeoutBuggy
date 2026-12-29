#pragma once

#include "CoreMinimal.h"
#include "SeeCar.h"

namespace EdgeGuide
{
	inline bool bFollowCamera = true;

	inline FSeeCar::FBody Body(FVector Feet, float Half, float Height)
	{
		FSeeCar::FBody B;
		B.At = Feet; B.Long = B.Wide = Half; B.Tall = Height;
		return B;
	}

	inline int32 PlaceId(const FVector& At)
	{
		return int32(GetTypeHash(FIntPoint(FMath::RoundToInt32(At.X), FMath::RoundToInt32(At.Y))));
	}

	inline FSeeCar::FBody Chest(FVector Feet, bool bGold)
	{
		return Body(Feet, bGold ? 200.f : 155.f, bGold ? 330.f : 260.f);
	}

	// Remember only the last paint. Nobody who leaves the round keeps a slot.
	struct FHistory
	{
		TArray<FIntPoint> Seen, Last, Behind, WasBehind;
		void Begin() { Swap(Seen, Last); Seen.Reset(); Swap(Behind, WasBehind); Behind.Reset(); }
	};

	// Somebody right behind sways from side to side as they walk. The arrow points
	// straight down from this close to the middle, and until they are clearly on one side.
	constexpr float BehindFrom = 6.f, BehindUntil = 15.f;

	// Where an arrow has to change its place, it glides there. While it only follows
	// the view it stays exactly where it belongs, without lagging.
	struct FGlide
	{
		struct FOne { FIntPoint Key; FVector2f Goal, Off; float Size, Turn; double At; };
		TArray<FOne> All;
		static constexpr float Hop = 60.f;

		// There at once, for example because a sign lies on the way.
		void Arrive(FIntPoint Key) { if (FOne* One = All.FindByPredicate([Key](const FOne& O) { return O.Key == Key; })) One->Off = FVector2f(0.f, 0.f); }

		// Size and turn (in degrees) go in as they should be and come out as they look now.
		FVector2f Move(FIntPoint Key, FVector2f Goal, float& Size, float& Turn, double Now)
		{
			All.RemoveAll([Now](const FOne& O) { return Now - O.At > .25 || Now < O.At; });
			FOne* One = All.FindByPredicate([Key](const FOne& O) { return O.Key == Key; });
			if (!One) { All.Add({ Key, Goal, FVector2f(0.f, 0.f), Size, Turn, Now }); return Goal; }
			const float Left = FMath::Exp(-9.f * float(Now - One->At));
			if (FVector2f::Distance(Goal, One->Goal) > Hop) One->Off = One->Off + One->Goal - Goal;
			One->Goal = Goal; One->At = Now;
			One->Off = One->Off * Left;
			One->Size = Size + (One->Size - Size) * Left;
			// It only turns softly while it's on its way.
			const float Behind = FMath::FindDeltaAngleDegrees(Turn, One->Turn);
			One->Turn = One->Off.Size() > 1.f ? Turn + Behind * Left : Turn;
			Size = One->Size; Turn = One->Turn;
			return Goal + One->Off;
		}
	};

	struct FView
	{
		const FMatrix& Matrix;
		FVector Eye, Car;
		double Yaw;

		// Test the oriented box against the sides of the actual view, before dividing by
		// depth. Even when the lens cuts the box, a visible face can't be rejected.
		bool InPicture(const FSeeCar::FBody& B, double Margin = 0.) const
		{
			const FVector Along(B.Way.X * B.Long, B.Way.Y * B.Long, 0.);
			const FVector Across(-B.Way.Y * B.Wide, B.Way.X * B.Wide, 0.);
			int32 Outside = 31;
			for (double X : {-1., 1.}) for (double Y : {-1., 1.}) for (double Z : {0., double(B.Tall)})
			{
				const FVector4 P = Matrix.TransformPosition(B.At + Along * X + Across * Y + FVector(0, 0, Z));
				const double Limit = P.W * (1. + Margin);
				Outside &= (P.W <= 0. ? 1 : 0) | (P.X < -Limit ? 2 : 0) | (P.X > Limit ? 4 : 0)
					| (P.Y < -Limit ? 8 : 0) | (P.Y > Limit ? 16 : 0);
				if (!Outside) return true;
			}
			return false;
		}

		float Bearing(const FVector& From, const FVector& To) const
		{
			const FVector D = To - From;
			return float(FMath::UnwindDegrees(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - Yaw));
		}

		// An arrow disappears on the first sliver. To come back, the whole thing
		// must clear another 1% of the screen. This gap is independent of HUD size.
		bool Arrow(const FSeeCar::FBody& B, FHistory& History, FIntPoint Key, float& Degrees) const
		{
			if (InPicture(B, History.Last.Contains(Key) ? .02 : 0.))
			{
				History.Seen.Add(Key);
				return false;
			}
			Degrees = Bearing(Eye, B.At);
			// Under the camera, between the eye and the buggy: orbit back round
			// the buggy to see it. Looking back, the lens is ahead of the buggy.
			const float Around = Bearing(Car, B.At);
			if (FMath::Abs(Degrees) < 90.f && FMath::Abs(Around) > 90.f && FMath::Abs(Bearing(Eye, Car)) < 90.f)
			{
				// With a sideways camera offset, don't reverse the actual view's left and right.
				if (Degrees * Around >= 0.f) Degrees = Around;
			}
			if (FMath::Abs(Degrees) < 2.f)
			{
				const FVector4 Mid = Matrix.TransformPosition(B.At + FVector(0, 0, B.Tall * .5));
				Degrees = Mid.Y < 0. ? 180.f : 0.f;
			}
			// A straight down arrow has no left/right preference across the wrap.
			if (FMath::Abs(Degrees) >= 180.f - (History.WasBehind.Contains(Key) ? BehindUntil : BehindFrom)) { Degrees = 180.f; History.Behind.Add(Key); }
			return true;
		}

		// The F1 comparison uses the original points, distances and HUD margins.
		template<typename Projector>
		bool OldArrow(const FVector& To, bool bChest, float Width, float Height, Projector Project, float& Degrees, float From = 0.f) const
		{
			if (FVector::Dist2D(To, Car) < From * 100.f) return false;
			FVector2f S;
			const float Side = bChest ? 90.f : 120.f;
			if (Project(To + FVector(0, 0, bChest ? 330 : 150), S) && S.X > Side && S.X < Width - Side
				&& S.Y > (bChest ? 180 : 60) && S.Y < Height - 60 && FMath::Abs(Bearing(Eye, To)) < 90.f
				&& (bChest || FVector::Dist2D(To, Car) < 9000.)) return false;
			Degrees = Bearing(Car, To);
			return true;
		}
	};

	// A landed chest can bob on water. Keep its place on the map, never a
	// pointer into the loot array. A challenger must be at least 10% nearer.
	struct FChoice
	{
		FVector At = FVector::ZeroVector;
		bool bHeld = false;

		template<typename Box>
		const Box* Pick(const TArray<Box>& All, const FVector& Car, bool bNew)
		{
			const Box* Best = nullptr;
			double Near = 1e18;
			for (const Box& C : All)
			{
				if (C.bLeaving || (bNew && !C.bLanded)) continue;
				const bool bKeep = bNew && bHeld && FVector::Dist2D(C.At, At) < 1.;
				const double D = FVector::DistSquared(C.At, Car) * (bKeep ? .81 : 1.);
				if (D < Near) { Near = D; Best = &C; }
			}
			bHeld = bNew && Best;
			if (bHeld) At = Best->At;
			return Best;
		}
	};
}
