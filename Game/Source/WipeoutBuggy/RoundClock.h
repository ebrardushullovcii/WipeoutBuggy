#pragma once

#include "Crowd.h"

/**
 * Sends everybody home in the middle of a round, and the round's clock goes on.
 * ACrowd::Clear() alone also turns that clock back to 0. That is right for a new round, where everything else starts over as well.
 * In a round that goes on, the car's weapons, shields and tricks still hold times from before, and would wait until the clock got there again:
 * after a win on the dam and "Endless tide", no weapon fired for as long as the round had taken.
 */
namespace RoundClock
{
	inline void SendHome(ACrowd& Crowd)
	{
		const double KeptClock = Crowd.Clock();
		Crowd.Clear();
		Crowd.PassTime(float(KeptClock));
	}
}
