// The land behind the last tile: it joins the real one without a gap, never pokes through it, and is quick to make. play tripmore <repo> far
#include "TripMore.h"
#include "EndlessLand.h"
#include "TripFar.h"
#include <chrono>

static FTripMore Far("far", [](FTripCheck& Say)
{
	ARoadTrip* T = Say.Open(5); if (!T) { Say(false, "a trip opens"); return; }
	for (int32 Zone = 0; Zone < T->Land->AllZones().Num(); ++Zone)
	{
		T->Visit(Zone); const FEndlessLand& Land = *T->Land; constexpr double Tile = 9600.; const FVector2D Mid(FVector2D(Land.Start().GetLocation()));
		const FVector2D Middle((FMath::FloorToDouble(Mid.X / Tile) + .5) * Tile, (FMath::FloorToDouble(Mid.Y / Tile) + .5) * Tile);
		const auto Was = std::chrono::steady_clock::now(); const FTripFar::FSheet S = FTripFar::Make(Land, Middle, 4); const double Ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - Was).count();
		int32 Over = 0, Join = 0; double Gap = 0., Out = 0.;
		for (const FVector& P : S.Points)
		{
			const double Ring = FMath::Max(FMath::Abs(P.X), FMath::Abs(P.Y)); Out = FMath::Max(Out, Ring);
			if (Ring > 4.6 * Tile) continue;
			const double Real = Land.Height(Middle + FVector2D(P)); Over += P.Z > Real + 1.; if (Ring > 4.4 * Tile) { ++Join; Gap = FMath::Max(Gap, Real - P.Z); }
		}
		char B[300]; std::snprintf(B, sizeof B, "%s: %d points and %d triangles in %.0f ms out to %.0f m, %d at the join at most %.1f m lower, %d above the real land", TCHAR_TO_UTF8(*Land.AllZones()[Zone].DisplayName), S.Points.Num(), S.Triangles.Num() / 3, Ms, Out / 100., Join, Gap / 100., Over);
		Say(!S.Triangles.IsEmpty() && Out > 1.4e5 && Join == 72 && Gap < 2.3 * 100. && Over == 0 && Ms < 400., B);
	}
});
