#pragma once

#include "RoadMap.h"
#include "WalkGrid.h"

/** North up. In camera space +X is right, +Y down. Screen coordinates use the 1080-high Slate sheet. */
namespace BuildFraming
{
	constexpr float Pitch = 68.f, Fov = 50.f;
	inline float OverviewPitch = 43.f;
	inline float MenuPercent = 21.f; // reserved only by the fixed side panel
	inline float Margin = 15.f; // metres of building ground beyond the routes and squares
	inline bool bFitCompare = true;
	constexpr float CardWidth = 572.f, CardMargin = 22.f, CardGap = 58.f; // includes the 43 px pointer
	/** How much wider the picture is than the sheet, when that one leaves room at both ends. */
	inline float Wider = 1.f;
	inline float Focal(float Width) { return .5f * Width * Wider / FMath::Tan(FMath::DegreesToRadians(Fov * .5f)); }

	// Values from 500 m up stand for map-wide effects. There is no local edge to show.
	inline float LocalRadius(float Cm) { return Cm > 0.f && Cm < 50000.f ? Cm : 0.f; }

	inline float MapPitch(float Distance, float MaxZoom)
	{
		const float T = FMath::Clamp((Distance / FMath::Max(1.f, MaxZoom) - .6f) * 2.5f, 0.f, 1.f);
		return FMath::Lerp(Pitch, OverviewPitch, T * T * (3.f - 2.f * T));
	}

	inline FBox2f CompareSpace(float W, float Bottom, bool Left)
	{
		constexpr float Side = CardMargin + CardWidth + CardGap;
		return FBox2f(FVector2f(Left ? Side : 18.f, 145.f), FVector2f(W - (Left ? 18.f : Side), Bottom - 12.f));
	}

	inline FBox2f PanelSpace(float W, float H, bool bLeft)
	{
		// Leave the wallet and the range key above, the merge hint below.
		return FBox2f(FVector2f(bLeft ? 1188.f : 36.f, 174.f), FVector2f(bLeft ? W - 36.f : W - 1188.f, H - 156.f));
	}

	inline FBox2f MapSpace(float W, float Bottom, bool bSidePanel = true)
	{
		return FBox2f(FVector2f(32.f, 122.f), FVector2f(W * (1.f - (bSidePanel ? MenuPercent : 0.f) * .01f) - 32.f, Bottom + 14.f));
	}

	/** The battle area and enough dry ground to place another row of towers around it.
	 * Distant unused ground stays reachable by panning. Include actual free builds separately. */
	inline void Bounds(const FRoadMap& Map, const FWalkGrid& Grid, FVector& Low, FVector& High)
	{
		Low = High = FVector(Map.Tank.X, Map.Tank.Y, 0.);
		const auto Include = [&](const FVector& P)
		{
			Low.X = FMath::Min(Low.X, P.X); Low.Y = FMath::Min(Low.Y, P.Y); Low.Z = FMath::Min(Low.Z, P.Z);
			High.X = FMath::Max(High.X, P.X); High.Y = FMath::Max(High.Y, P.Y); High.Z = FMath::Max(High.Z, P.Z);
		};
		for (const FTowerSite& Site : Map.Sites) if (!Site.bAdded) Include(Site.Where);
		for (const FRoad& Road : Map.Roads) for (const FVector2f& P : Road.Points) Include(FVector(P.X, P.Y, Grid.HeightAt(P)));
		const FVector Pad(Margin * 100., Margin * 100., 0.);
		const FVector A = Low - Pad, B = High + Pad;
		// A tower needs a dry footprint about eight metres across. Sample every four metres.
		// The final five metres of margin include the gaps between samples.
		for (int32 Y = 4; Y < Grid.Height() - 4; Y += 4)
			for (int32 X = 4; X < Grid.Width() - 4; X += 4)
			{
				const FVector2f At(Grid.OriginX() + (X + .5f) * Grid.CellSize(), -Grid.OriginY() - (Y + .5f) * Grid.CellSize());
				if (At.X < A.X || At.X > B.X || At.Y < A.Y || At.Y > B.Y || !Grid.CanWalk(At)) continue;
				float Z = Grid.HeightAt(At), LowZ = Z;
				bool bRoom = true;
				for (const float DX : { -350.f, 350.f }) for (const float DY : { -350.f, 350.f })
				{
					const FVector2f Corner = At + FVector2f(DX, DY);
					bRoom &= Grid.CanWalk(Corner);
					Z = FMath::Max(Z, Grid.HeightAt(Corner));
					LowZ = FMath::Min(LowZ, Grid.HeightAt(Corner));
				}
				if (bRoom && LowZ >= Grid.Water() && Z - LowZ <= 500.f) Include(FVector(At.X, At.Y, Z));
			}
		for (const FTowerSite& Site : Map.Sites) if (Site.bAdded) Include(Site.Where);
		Low -= FVector(500, 500, 100);
		High += FVector(500, 500, 1000);
	}

	/** Each screen edge defines a plane. A point at depth D fits horizontally when
	 * X - right*D <= camera shift <= X - left*D. Intersect these intervals, then back
	 * up only by the distance needed to make them nonempty. No iterations or camera feedback. */
	struct FFit
	{
		float L, R, T, B;
		float XMin = -MAX_flt, XMax = MAX_flt, YMin = -MAX_flt, YMax = MAX_flt;
		const float S, C;

		FFit(float W, float H, const FBox2f& Room, float Tilt = Pitch)
			: S(FMath::Sin(FMath::DegreesToRadians(Tilt))), C(FMath::Cos(FMath::DegreesToRadians(Tilt)))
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

	/** Reserve the side with more space. The card may still use the other side if both fit.
	 * Start from the player's unmodified view each time, never from the animated camera. */
	inline void CompareView(float W, float H, float Bottom, float MaxZoom, const FVector& Centre, float Radius, float Fill, FVector& Focus, float& Distance)
	{
		if (!bFitCompare || !LocalRadius(Radius)) return;
		const FBox2f Room = CompareSpace(W, Bottom, Centre.X > Focus.X);
		for (int32 I = 0; I < 8; ++I)
		{
			const float Before = Distance;
			FFit Fit(W, H, Room, MapPitch(Distance, MaxZoom));
			Fit.Include(Centre - Focus, Radius * 100.f / Fill);
			Fit.Apply(Focus, Distance);
			if (Distance == Before) break; // Only a change of pitch can require another fit.
		}
	}

	inline void Overview(const FVector& Low, const FVector& High, float W, float H, float Bottom, FVector& Focus, float& Distance, bool bSidePanel = true)
	{
		Focus = (Low + High) * .5;
		Distance = 7000.f;
		FFit Fit(W, H, MapSpace(W, Bottom, bSidePanel), OverviewPitch);
		for (double X : { Low.X, High.X }) for (double Y : { Low.Y, High.Y }) for (double Z : { Low.Z, High.Z })
			Fit.Include(FVector(X, Y, Z) - Focus);
		Fit.Apply(Focus, Distance, true);
	}
}
