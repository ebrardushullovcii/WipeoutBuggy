#pragma once

#include <algorithm>
#include <cmath>

/**
 * The flood of "Down the Drain" as plain numbers, in metres and seconds. No Unreal in here, so it can be tried anywhere: source/try_rules.cpp.
 * A car above its top speed is slowed by its engine with 0.9 times the excess. So a push of 0.9 * Extra lets it settle Extra m/s faster.
 */
namespace DrainRules
{
	inline double Ease(double From, double To, double X)
	{
		const double K = std::clamp((X - From) / (To - From), 0.0, 1.0);
		return K * K * (3 - 2 * K);
	}

	/** How many m/s the flood adds at this station: 5.5 on straights, 3 in bends, nothing on land. The same numbers as flow() in source/route.py. */
	inline double Flow(double S, double Bend, double Begin, double End)
	{
		return (5.5 - 2.5 * Ease(0.004, 0.016, std::abs(Bend))) * Ease(Begin, Begin + 16, S) * Ease(End - 8, End - 24, S);
	}

	/** Whoever is last gets the most. Place 1 is the leader. More is the extra for the last one, as a share. */
	inline double Share(int Place, int Racers, double More) { return Racers < 2 ? 1.0 : 1.0 + More * std::clamp((Place - 1.0) / (Racers - 1.0), 0.0, 1.0); }

	/** The push in m/s2 on a car that moves this fast along the road. It fades out over the last 3 m/s before the limit. */
	inline double Push(double Extra, double Speed, double Limit) { return 0.9 * Extra * std::clamp((Limit - Speed) / 3.0, 0.0, 1.0); }

	/** Where the floating finish goes next. It waits until the car comes within Lead metres, then keeps that far ahead, and stops at the real finish. */
	inline double Float(double Now, double Car, double Lead, double Length, double Dt)
	{
		const double Want = std::min(Car + Lead, Length);
		return Want <= Now ? Now : std::min(Now + std::min((Want - Now) * 2.0, 45.0) * Dt, Length);
	}

	/** How high it hops over something at this station, such as a load that hangs over the road. */
	inline double Hop(double S, double Over) { const double K = std::clamp(1.0 - std::abs(S - Over) / 45.0, 0.0, 1.0); return 13.0 * Ease(0, 0.6, K); }
}
