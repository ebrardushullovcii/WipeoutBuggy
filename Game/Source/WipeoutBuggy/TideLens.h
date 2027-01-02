#pragma once

// The camera above an island as plain numbers: the same framing as ATideWorld::Look, without Unreal.
// The browser version draws its towers and surfers with it, and TideSprites.cpp takes the pictures for that from the same place.
#include "TideIslands.h"
#include <cmath>
#include <algorithm>

namespace Tide
{
	struct Lens
	{
		static constexpr double Cm = 12, Pi = 3.14159265358979;
		double Pitch = 56, Fov = 24;
		/** Where it stands: north, east and up, in cm from the middle of the island. */
		double N = 0, E = 0, U = 0, V = 0;

		/** Everything in the menus' units, with the middle of the picture at 0,0. */
		struct Spot { double X, Y, Deep; };
		Spot Project(Point P, double Up = 0) const
		{
			const double A = Pitch * Pi / 180, S = std::sin(A), C = std::cos(A);
			const double DN = (540. - P.Y) * Cm - N, DE = (P.X - 740.) * Cm - E, DU = Up - U;
			const double Deep = DN * C - DU * S, High = DN * S + DU * C;
			return { DE / Deep / V * 540, -High / Deep / V * 540, Deep };
		}
		/** What lies there, on a flat board this many cm up. */
		Point Under(double X, double Y, double Up = 0) const
		{
			const double A = Pitch * Pi / 180, S = std::sin(A), C = std::cos(A), R = X / 540 * V, H = -Y / 540 * V;
			const double WN = C + H * S, WU = -S + H * C, T = (Up - U) / WU;
			return { float((E + R * T) / Cm + 740.), float(540. - (N + WN * T) / Cm) };
		}
		/** The menus' units for one cm at this distance. */
		double Scale(double Deep) const { return 540 / Deep / V; }
		/** Bigger, for pictures with more detail: how many of the picture's own units. */
		static Lens Frame(bool bPicking, double Pitch = 56, double Fov = 24)
		{
			Lens L; L.Pitch = Pitch; L.Fov = Fov; L.V = std::tan(Fov * Pi / 360);
			const double A = Pitch * Pi / 180, S = std::sin(A), C = std::cos(A);
			const double X0 = 20 - 960, X1 = X0 + (bPicking ? 1880 : 1430), Y0 = 104 - 540, Y1 = (bPicking ? 640 : 968) - 540;
			L.N = -C * 45000; L.U = S * 45000;
			for (int I = 0; I < 40; ++I)
			{
				double LX = 1e9, HX = -1e9, LY = 1e9, HY = -1e9, Deep = 0;
				for (const float X : { 40.f, 1420.f }) for (const float Y : { 102.f, 987.f })
				{
					const Spot P = L.Project({ X, Y });
					LX = std::min(LX, P.X); HX = std::max(HX, P.X); LY = std::min(LY, P.Y); HY = std::max(HY, P.Y); Deep += P.Deep * .25;
				}
				const double K = Deep * L.V / 540, OX = ((LX + HX) - (X0 + X1)) * .5 * K, OY = -((LY + HY) - (Y0 + Y1)) * .5 * K;
				const double Full = std::max((HX - LX) / (X1 - X0), (HY - LY) / (Y1 - Y0)), Go = Deep * (1 - Full) * .8;
				L.E += OX; L.N += OY * S + Go * C; L.U += OY * C - Go * S;
			}
			return L;
		}
	};
}
