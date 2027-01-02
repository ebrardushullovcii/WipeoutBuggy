// Extra islands (numbers 14 to 16) and their road/event mechanics. See TideMoreIslands.h.
#include "TideMoreIslands.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	namespace TideMoreIslandsLocal
	{
		constexpr Look Atoll{ 0x0A78A8, 0x5AD9DF, 0xF8DFA6, 0x7AC678, 0xCE9050, Plant::Palm };
		constexpr Point RingExitMark{ 1060, 290 };
	}

	Island ExtraIsland(int Slot)
	{
		if (Slot == 0)
		{
			// Island 14 — Roundabout: road enters from the west, closes a full 360-degree ring around a central lagoon,
			// repeats the north arc, and exits east to the tank.
			return {
				"Roundabout",
				"Once round the ring, and a second turn when the sign spins.",
				Tier::Medium, 2, TideMoreIslandsLocal::Atoll,
				{ {
					{ 42, 545 }, { 265, 545 }, { 390, 290 }, { 725, 215 }, { 1060, 290 }, { 1185, 545 },
					{ 1060, 800 }, { 725, 870 }, { 390, 800 }, { 265, 545 },
					{ 390, 290 }, { 725, 215 }, { 1060, 290 }, { 1185, 545 }, { 1345, 545 }
				} },
				{ { { 725, 545 }, 105 }, { { 195, 355 }, 36 }, { { 195, 735 }, 36 } },
				Split::Turns, {}, 1.24f, 1.f,
				{ { { 515, 545 }, { 955, 545 }, 432 }, { { 1140, 545 }, { 1265, 545 }, 240 } },
				// Merge pair on the inner north arc (120 px apart), plus balanced ring & outer squares.
				{ { { 665, 345 }, 0 }, { { 785, 345 }, 1 }, { { 435, 545 }, 2 }, { { 1015, 545 }, 4 },
				  { { 725, 745 }, 3 }, { { 265, 325 }, 6 }, { { 1175, 765 }, 5 } },
				{ { { 725, 545 }, 36 }, { { 1225, 295 }, 24 } }
			};
		}
		return ExtraIsland(0);
	}

	Event ExtraEvent(int Slot)
	{
		if (Slot == 0)
		{
			return {
				Happens::Roundabout,
				"Missed the exit",
				"The exit sign is spinning. Surfers at the exit go round again!",
				"Put your heavy hitters on the north side of the ring.",
				3, 4, 12.f, 16.f,
				{}, 0, 60, 0, false, 0, 0, 0
			};
		}
		return ExtraEvent(0);
	}

	Relief ExtraRelief(int Slot)
	{
		if (Slot == 0)
		{
			// Gentle terrace sloping down toward the southern front so nothing hides the ring.
			return {
				{ { 0, 4, 10, 14, 10, 6, 3.5f, 3, 3.5f, 4, 10, 14, 10, 6, 7 } },
				{
					{ { 360, 130 }, 17 }, { { 725, 115 }, 20 }, { { 1090, 130 }, 17 },
					{ { 180, 220 }, 12 }, { { 1260, 250 }, 13 },
					{ { 480, 420 }, 9 }, { { 970, 420 }, 9 },
					{ { 480, 680 }, 5 }, { { 970, 680 }, 5 },
					{ { 1310, 545 }, 7 }, { { 180, 740 }, 3.5f }, { { 725, 955 }, 2.5f }, { { 1250, 790 }, 4 }
				},
				5.f
			};
		}
		return ExtraRelief(0);
	}

	std::vector<Set> ExtraOwnWaves(int Slot)
	{
		if (Slot == 0)
		{
			// Roundabout: traffic and turning circles.
			return {
				{ "Turning circle", { { Roller, 10, 1.0f }, { Surfer, 16, .6f, 2 } } },
				{ "Wrong lane", { { Twins, 18, .6f }, { Leader, 4, 3.f, 1 } } },
				{ "Indicator off", { { Sneak, 14, .85f }, { Kite, 14, .8f, 2 } } },
				{ "Ring road rush", { { Carrier, 14, 1.0f }, { Roller, 12, 1.0f, 2 } } },
				{ "Lost in the loop", { { Chain, 28, .5f }, { Rubber, 24, .55f, 2 } } },
				{ "Rush hour ring", { { Van, 3, 5.f }, { Leader, 7, 2.f, 1 }, { Kid, 40, .35f, 3 } } }
			};
		}
		return {};
	}

	void ExtraBosses(int Slot, int (&Out)[3])
	{
		if (Slot == 0)
		{
			Out[0] = Van;
			Out[1] = Shark;
			Out[2] = Baggage;
			return;
		}
		Out[0] = Van; Out[1] = Captain; Out[2] = Thermidor;
	}

	Job ExtraJob(int Slot, int Which)
	{
		if (Slot == 0)
		{
			static const Job List[JobsEach] = {
				{ "Full circle", Task::Dry, 0, 1 },
				{ "Center lane", Task::Few, 5, 1 },
				{ "One more lap", Task::Merge, 2, 1 },
				{ "Roundabout jam", Task::Ram, 200, 1 }
			};
			return List[std::clamp(Which, 0, JobsEach - 1)];
		}
		return { "Full circle", Task::Dry, 0, 1 };
	}

	LoopSpan RingSpan(const Trail& Road)
	{
		// Find the two passes nearest the east junction (first pass around 30-50%, second pass around 85-98%).
		const float Half = Road.Length * .65f;
		float FirstD = 1e9f, SecondD = 1e9f;
		LoopSpan Out{};
		for (float X = 0.f; X <= Road.Length; X += 8.f)
		{
			const float D = Distance(Road.At(X), TideMoreIslandsLocal::RingExitMark);
			if (X < Half)
			{
				if (D < FirstD) { FirstD = D; Out.Start = X; }
			}
			else if (D < SecondD)
			{
				SecondD = D;
				Out.Exit = X;
			}
		}
		return Out;
	}

	bool HandleExtraEvent(Match& G, const Event& E, float /*Dt*/, std::vector<float>& StepStart)
	{
		if (E.What != Happens::Roundabout) return false;
		const LoopSpan Span = RingSpan(G.Road);
		const float Long = Span.Exit - Span.Start;
		if (Long <= 200.f) return true;
		for (size_t I = 0; I < G.Pack.size(); ++I)
		{
			Unit& U = G.Pack[I];
			if (U.Boss() || U.Is(Stays) || U.Away() || U.Held > 0.f) continue;
			if (U.Along < Span.Exit - 55.f || U.Along > Span.Exit + 25.f) continue;
			if (std::find(G.Act.Done.begin(), G.Act.Done.end(), U.Id) != G.Act.Done.end()) continue;
			G.Act.Done.push_back(U.Id);
			const Point WasPos = U.Pos;
			U.Along = std::max(Shoreline, U.Along - Long);
			if (I < StepStart.size()) StepStart[I] = U.Along;
			U.Stuck = std::max(0.f, U.Stuck - 3.f);
			U.Pos = G.Roads[size_t(U.Way)].At(U.Along) + G.Roads[size_t(U.Way)].Side(U.Along) * U.Lane;
			G.EffectAt(Cue::Horn, WasPos, U.Pos, U.Type, .45f);
		}
		return true;
	}
}
