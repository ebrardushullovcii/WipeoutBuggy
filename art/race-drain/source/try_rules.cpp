// Tries the flood's rules without Unreal: g++ -std=c++17 -o /tmp/try source/try_rules.cpp && /tmp/try
#include "../game/DrainRules.h"
#include <cstdio>
using namespace DrainRules;
int Bad = 0;
void Check(const char* What, bool Good) { std::printf("%s %s\n", Good ? "ok " : "BAD", What); Bad += !Good; }

/** Drives a car with this top speed down a straight stretch of flood: the engine and the braking above the top speed are the game's own (BuggySim.cpp). */
double Settle(double Top, double Extra, double Limit)
{
	double V = Top;
	for (int i = 0; i < 60 * 30; ++i)
	{
		double A = 13 * std::clamp((1 - V / Top) * 2.4, 0.0, 1.0) + Push(Extra, V, Limit);
		if (V > Top) A -= std::min((V - Top) * 0.9, 7.0);
		V += A / 60;
	}
	return V;
}

int main()
{
	const double Limit = 104 / 3.6;
	Check("no flood on land", Flow(100, 0, 311, 1491) == 0 && Flow(1600, 0, 311, 1491) == 0);
	Check("5.5 m/s on a straight, 3 in a bend", std::abs(Flow(800, 0, 311, 1491) - 5.5) < 1e-9 && std::abs(Flow(1100, -1 / 60.0, 311, 1491) - 3) < 0.01);
	for (double Top : { 17.2, 21.0, 26.4 }) std::printf("    %.0f km/h becomes %.0f, and %.0f for whoever is last\n", Top * 3.6, Settle(Top, 5.5, Limit) * 3.6, Settle(Top, 5.5 * Share(8, 8, 0.3), Limit) * 3.6);
	Check("today's car gains 5.5 m/s", std::abs(Settle(21, 5.5, Limit) - 26.5) < 0.6);
	Check("nobody gets past the limit", Settle(26.4, 5.5 * 2 * 1.3, Limit) <= Limit);
	Check("last place gets 30% more than the leader", std::abs(Share(8, 8, 0.3) - 1.3) < 1e-9 && Share(1, 8, 0.3) == 1);

	// The finish: a car at 21 m/s from the start to the end of the race
	double Arch = 881, Least = 1e9, Before = Arch; bool bBack = false, bFast = false, bEarly = false;
	for (double Car = 0, T = 0; Car < 2162; Car += 21 / 60.0, T += 1 / 60.0)
	{
		Before = Arch;
		Arch = Float(Arch, Car, 70, 2162.6, 1 / 60.0);
		bEarly |= Car < 800 && Arch != 881;
		bBack |= Arch < Before; bFast |= Arch - Before > 0.8;
		if (Car < 2162.6 - 80) Least = std::min(Least, Arch - Car);
	}
	std::printf("    the finish never came closer than %.0f m before the ship, and ended at %.1f m\n", Least, Arch);
	Check("it waits at its mooring until a car comes near", !bEarly);
	Check("nobody catches the floating finish before the ship", Least > 50);
	Check("it ends at the real finish and never goes back or jumps", std::abs(Arch - 2162.6) < 0.1 && !bBack && !bFast);
	Check("it hops over a hanging load and comes down again", Hop(1859, 1859) == 13 && Hop(1851, 1859) > 11 && Hop(1867, 1859) > 11 && Hop(1800, 1859) == 0);
	return Bad;
}
