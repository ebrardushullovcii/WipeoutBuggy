#pragma once

#include "RoadMap.h"
#include "WalkGrid.h"

/** North up. In camera space +X is right, +Y down. Screen coordinates use the 1080-high Slate sheet. */
namespace BuildFraming
{
	constexpr float Pitch = 68.f, Fov = 50.f;
	inline float Focal(float Width) { return .5f * Width / FMath::Tan(FMath::DegreesToRadians(Fov * .5f)); }

	inline FBox2f PanelSpace(float W, float H, bool bLeft)
	{
		// Leave the wallet and the range key above, the merge hint below.
		return FBox2f(FVector2f(bLeft ? 1188.f : 36.f, 174.f), FVector2f(bLeft ? W - 36.f : W - 1188.f, H - 156.f));
	}

	inline FBox2f MapSpace(float W, float Bottom)
	{
		return FBox2f(FVector2f(52.f, 232.f), FVector2f(W - 52.f, Bottom - 32.f));
	}

	/** The playable coast, including land uncovered later at the dam, plus the full roads, tank and every marked or added square. */
	inline void Bounds(const FRoadMap& Map, const FWalkGrid& Grid, FVector& Low, FVector& High)
	{
		Low = High = FVector(Map.Tank.X, Map.Tank.Y, 0.);
		const auto Include = [&](const FVector& P)
		{
			Low.X = FMath::Min(Low.X, P.X); Low.Y = FMath::Min(Low.Y, P.Y); Low.Z = FMath::Min(Low.Z, P.Z);
			High.X = FMath::Max(High.X, P.X); High.Y = FMath::Max(High.Y, P.Y); High.Z = FMath::Max(High.Z, P.Z);
		};
		for (const FTowerSite& Site : Map.Sites) Include(Site.Where);
		for (const FRoad& Road : Map.Roads) for (const FVector2f& P : Road.Points) Include(FVector(P.X, P.Y, Grid.HeightAt(P)));
		for (int32 I = 0; I < Grid.HeightCells().Num(); ++I)
			if (Grid.ReachableCell(I))
				Include(FVector(Grid.OriginX() + (I % Grid.Width() + .5f) * Grid.CellSize(),
					-Grid.OriginY() - (I / Grid.Width() + .5f) * Grid.CellSize(), Grid.HeightCells()[I]));
		Low -= FVector(500, 500, 100);
		High += FVector(500, 500, 1800);
	}

	/** Each screen edge defines a plane. A point at depth D fits horizontally when
	 * X - right*D <= camera shift <= X - left*D. Intersect these intervals, then back
	 * up only by the distance needed to make them nonempty. No iterations or camera feedback. */
	struct FFit
	{
		float L, R, T, B;
		float XMin = -MAX_flt, XMax = MAX_flt, YMin = -MAX_flt, YMax = MAX_flt;
		const float S = FMath::Sin(FMath::DegreesToRadians(Pitch)), C = FMath::Cos(FMath::DegreesToRadians(Pitch));

		FFit(float W, float H, const FBox2f& Room)
		{
			const float F = Focal(W);
			L = (Room.Min.X - W * .5f) / F; R = (Room.Max.X - W * .5f) / F;
			T = (Room.Min.Y - H * .5f) / F; B = (Room.Max.Y - H * .5f) / F;
		}

		/** Position relative to the original focus. For a flat circle take its exact extent along each plane normal. */
		void Include(const FVector& P, float Radius = 0.f)
		{
			const float X = P.X, Y = S * P.Y - C * P.Z, Depth = -C * P.Y - S * P.Z;
			const auto Across = [&](float Edge) { return Radius * FMath::Sqrt(1.f + FMath::Square(C * Edge)); };
			XMin = FMath::Max(XMin, X - R * Depth + Across(R));
			XMax = FMath::Min(XMax, X - L * Depth - Across(L));
			YMin = FMath::Max(YMin, Y - B * Depth + Radius * FMath::Abs(S + B * C));
			YMax = FMath::Min(YMax, Y - T * Depth - Radius * FMath::Abs(S + T * C));
		}

		void Apply(FVector& Focus, float& Distance, bool bCentre = false) const
		{
			const float Needed = FMath::Max((XMin - XMax) / FMath::Max(.01f, R - L), (YMin - YMax) / FMath::Max(.01f, B - T));
			Distance = FMath::Max(Distance, Needed + 1.f);
			const auto Shift = [bCentre](float Min, float Max) { return bCentre ? .5f * (Min + Max) : FMath::Clamp(0.f, Min, Max); };
			const float DX = Shift(XMin - R * Distance, XMax - L * Distance);
			const float DY = Shift(YMin - B * Distance, YMax - T * Distance);
			// Move in the image plane. For the map keep the stick's centre point on the ground.
			if (bCentre) { Focus += FVector(DX, DY / S, 0.); Distance -= DY * C / S; }
			else Focus += FVector(DX, S * DY, -C * DY);
		}
	};

	inline void Overview(const FVector& Low, const FVector& High, float W, float H, float Bottom, FVector& Focus, float& Distance)
	{
		Focus = (Low + High) * .5;
		Distance = 7000.f;
		FFit Fit(W, H, MapSpace(W, Bottom));
		for (double X : { Low.X, High.X }) for (double Y : { Low.Y, High.Y }) for (double Z : { Low.Z, High.Z })
			Fit.Include(FVector(X, Y, Z) - Focus);
		Fit.Apply(Focus, Distance, true);
	}
}
