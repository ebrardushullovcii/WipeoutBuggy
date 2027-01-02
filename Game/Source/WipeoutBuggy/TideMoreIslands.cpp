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
		constexpr Look Sandbar{ 0x1A7B8E, 0x6AD1CC, 0xF7D996, 0xDFAC62, 0xB87342, Plant::Cactus };
		constexpr Look FrostPier{ 0x2679B0, 0x7BC2E6, 0xEEF5F8, 0xBFDDF0, 0x7699BE, Plant::Fir };
		constexpr Point RingExitMark{ 1060, 290 };

		Trail BuildTrail(const std::vector<Point>& Turns)
		{
			Trail Out;
			const auto Add = [&Out](Point P)
			{
				if (!Out.Nodes.empty()) Out.Length += Distance(P, Out.Nodes.back());
				Out.Nodes.push_back(P);
				Out.Lengths.push_back(Out.Length);
			};
			Add(Turns.front());
			for (int I = 1; I + 1 < int(Turns.size()); ++I)
			{
				const Point Bend = Turns[size_t(I)];
				const auto Near = [Bend](Point P) { return Bend + (P - Bend) * std::min(.48f, 112.f / std::max(1.f, Distance(P, Bend))); };
				const Point A = Near(Turns[size_t(I - 1)]), B = Near(Turns[size_t(I + 1)]);
				for (int K = 0; K <= 10; ++K)
				{
					const float T = float(K) * .1f;
					Add(A * ((1.f - T) * (1.f - T)) + Bend * (2.f * T * (1.f - T)) + B * (T * T));
				}
			}
			Add(Turns.back());
			return Out;
		}

		const std::vector<Trail>& ShiftTrails()
		{
			static const std::vector<Trail> All = []
			{
				std::vector<Trail> List;
				List.reserve(ShiftCourses);
				for (int C = 0; C < ShiftCourses; ++C) List.push_back(BuildTrail(ShiftWaypoints(C)));
				return List;
			}();
			return All;
		}

		void ApplyShiftCourse(Match& G, int Course)
		{
			const int Pick = ((Course % ShiftCourses) + ShiftCourses) % ShiftCourses;
			const Trail& NextRoad = ShiftTrails()[size_t(Pick)];
			if (G.Roads.empty()) return;
			const float OldLen = std::max(1.f, G.Roads[0].Length);
			const float NewLen = std::max(1.f, NextRoad.Length);
			// Skip rebuild when this course is already active.
			if (G.Roads[0].Nodes.size() == NextRoad.Nodes.size() &&
				Distance(G.Roads[0].At(OldLen * .5f), NextRoad.At(NewLen * .5f)) < 1.f)
				return;

			G.Roads[0] = NextRoad;
			G.Road = NextRoad;
			const float Ratio = NewLen / OldLen;
			for (Unit& U : G.Pack)
			{
				if (U.Way != 0) continue;
				const float Floor = U.Ashore ? Shoreline : 0.f;
				U.Along = std::clamp(U.Along * Ratio, Floor, NewLen - 1.f);
				U.Far = std::clamp(U.Far * Ratio, Floor, NewLen - 1.f);
				U.Pos = NextRoad.At(U.Along) + NextRoad.Side(U.Along) * (U.Lane * std::clamp((NewLen - U.Along) / 90.f, 0.f, 1.f)) + U.Stray;
			}
			for (Thing& X : G.Things)
			{
				if (X.Way != 0) continue;
				X.Along = std::clamp(X.Along * Ratio, 0.f, NewLen - 1.f);
				X.Pos = NextRoad.At(X.Along);
			}
			if (G.Surge >= 0.f) G.Surge = std::clamp(G.Surge * Ratio, 0.f, NewLen);
		}
	}

	const std::vector<Point>& ShiftWaypoints(int Course)
	{
		static const std::vector<Point> Courses[ShiftCourses] = {
			// Course 0 — North Dune: loops north with a cove dip before returning east to the tank.
			{ { 42, 545 }, { 215, 545 }, { 285, 240 }, { 540, 205 }, { 650, 350 }, { 860, 350 }, { 970, 205 }, { 1185, 265 }, { 1210, 545 }, { 1345, 545 } },
			// Course 1 — South Dune: carves south across the lower sandbar.
			{ { 42, 545 }, { 215, 545 }, { 285, 850 }, { 540, 885 }, { 650, 740 }, { 860, 740 }, { 970, 885 }, { 1185, 825 }, { 1210, 545 }, { 1345, 545 } },
			// Course 2 — Cross-Cut S-Channel: swings north-west, cuts diagonally across the centre, exits south-east.
			{ { 42, 545 }, { 215, 545 }, { 285, 240 }, { 540, 205 }, { 650, 350 }, { 755, 545 }, { 860, 740 }, { 970, 885 }, { 1185, 825 }, { 1210, 545 }, { 1345, 545 } }
		};
		const int Pick = ((Course % ShiftCourses) + ShiftCourses) % ShiftCourses;
		return Courses[Pick];
	}

	int ShiftCourse(const Match& G, int WaveNumber)
	{
		if (G.Tune.Events <= 0) return 0;
		const int W = std::max(0, WaveNumber);
		if (G.Tune.Events >= 2) return W % ShiftCourses;
		return (W / 2) % ShiftCourses;
	}

	const std::vector<Trail>& ExtraAllRoads(int Map)
	{
		static const std::vector<Trail> Empty;
		if (Map >= 0 && Map < Maps && Events[Map].What == Happens::ShiftRoad)
			return TideMoreIslandsLocal::ShiftTrails();
		return Empty;
	}

	bool ExtraRoadBlocked(int Map, Point P)
	{
		if (Map < 0 || Map >= Maps || Events[Map].What != Happens::ShiftRoad) return false;
		for (const Trail& R : TideMoreIslandsLocal::ShiftTrails())
			if (R.From(P) < 76.f) return true;
		return false;
	}

	std::vector<Point> TankSpots(int Map)
	{
		std::vector<Point> Out;
		if (Map < 0 || Map >= Places) return Out;
		for (const auto& R : Islands[Map].Roads)
		{
			if (R.empty()) continue;
			const Point End = R.back();
			bool bSeen = false;
			for (const Point& Q : Out) if (Distance(Q, End) < 40.f) { bSeen = true; break; }
			if (!bSeen) Out.push_back(End);
		}
		return Out;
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
		if (Slot == 1)
		{
			// Island 15 — Shifting Sands: one road that reshapes between North Dune, South Dune, and Cross-Cut S-Channel.
			return {
				"Shifting Sands",
				"The tide carves a new road every few waves. Watch the sand.",
				Tier::Hard, 2, TideMoreIslandsLocal::Sandbar,
				{ ShiftWaypoints(0) },
				{ { { 185, 325 }, 30 }, { { 185, 765 }, 30 } },
				Split::Turns, {}, .435f, 1.f,
				{ { { 510, 545 }, { 970, 545 }, 428 }, { { 1140, 545 }, { 1265, 545 }, 260 } },
				// Merge pair on west-central mesa (115 px apart), east-central pair, north/south coves, and west fork.
				{ { { 440, 545 }, 0 }, { { 555, 545 }, 1 }, { { 965, 545 }, 2 }, { { 1080, 545 }, 4 },
				  { { 755, 225 }, 3 }, { { 755, 865 }, 5 }, { { 325, 545 }, 6 } },
				{ { { 485, 675 }, 22 }, { { 1030, 415 }, 22 } }
			};
		}
		if (Slot == 2)
		{
			// Island 16 — Twin Tanks: two roads that pinch at the centre and split to two separate tanks on eastern piers.
			return {
				"Twin Tanks",
				"Two roads, two tanks. Hold the middle or split your crew.",
				Tier::Expert, 5, TideMoreIslandsLocal::FrostPier,
				{
					{ { 42, 465 }, { 235, 445 }, { 385, 295 }, { 590, 240 }, { 755, 415 }, { 940, 245 }, { 1145, 295 }, { 1330, 295 } },
					{ { 42, 625 }, { 235, 645 }, { 385, 795 }, { 590, 850 }, { 755, 675 }, { 940, 845 }, { 1145, 795 }, { 1330, 795 } }
				},
				{ { { 1235, 545 }, 56 }, { { 385, 545 }, 36 } },
				Split::Turns, {}, .345f, 1.f,
				{ { { 505, 545 }, { 965, 545 }, 425 }, { { 1030, 315 }, { 1315, 315 }, 185 }, { { 1030, 775 }, { 1315, 775 }, 185 } },
				// Merge pair in the central waist (120 px apart), west plaza, and balanced north/south tank approaches.
				{ { { 695, 545 }, 0 }, { { 815, 545 }, 1 }, { { 575, 385 }, 2 }, { { 1090, 425 }, 4 },
				  { { 575, 705 }, 3 }, { { 1090, 665 }, 5 }, { { 235, 545 }, 6 } },
				{ { { 950, 545 }, 24 }, { { 1235, 545 }, 26 } }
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
		if (Slot == 1)
		{
			return {
				Happens::ShiftRoad,
				"Shifting sands",
				"The wind is moving the dunes. A new road opens!",
				"Hold the middle plateau so your towers reach every road.",
				2, 2, 0.f, 1.e6f,
				{}, 0, 0, 0, false, 0, 0, 0
			};
		}
		if (Slot == 2)
		{
			return {
				Happens::SplitRush,
				"Change of plans",
				"The harbour horn blows! Surfers at the waist switch to the other tank!",
				"Guard both tanks, not just the road they started on.",
				3, 3, 10.f, 16.f,
				{}, 0, 65, 0, false, 0, 0, 0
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
		if (Slot == 1)
		{
			// Smooth dune amphitheatre sloping gently southwards so all three shifting channels stay in clear view.
			return {
				{ { 0, 5, 13, 16, 12, 12, 16, 13, 7, 7 } },
				{
					{ { 350, 125 }, 19 }, { { 755, 115 }, 21 }, { { 1140, 130 }, 18 },
					{ { 175, 290 }, 11 }, { { 1290, 285 }, 12 },
					{ { 500, 545 }, 8 }, { { 755, 545 }, 8 }, { { 1020, 545 }, 8 },
					{ { 175, 760 }, 4 }, { { 520, 945 }, 2.5f }, { { 755, 955 }, 2.5f }, { { 1020, 945 }, 2.5f }, { { 1290, 790 }, 4 }
				},
				5.f
			};
		}
		if (Slot == 2)
		{
			// Twin snowy harbour headlands stepping gently down toward the southern front so both tanks sit in clear view.
			return {
				{
					{ 0, 6, 11, 14, 10, 14, 12, 11 },
					{ 0, 4, 4, 3, 5, 3, 4, 5 }
				},
				{
					{ { 380, 135 }, 17 }, { { 740, 120 }, 19 }, { { 1120, 150 }, 16 },
					{ { 1310, 220 }, 13 }, { { 755, 545 }, 7.5f }, { { 1030, 545 }, 7 },
					{ { 200, 545 }, 6.5f }, { { 450, 935 }, 2.5f }, { { 755, 945 }, 2.5f }, { { 1120, 920 }, 3 }, { { 1320, 880 }, 3.5f }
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
		if (Slot == 1)
		{
			// Shifting Sands: desert dunes and mirages.
			return {
				{ "Shifting dunes", { { Surfer, 16, .6f }, { Roller, 8, 1.1f, 2 } } },
				{ "Sand in your shoes", { { Kid, 26, .45f }, { Sneak, 10, 1.0f, 2 } } },
				{ "Desert mirage", { { Sneak, 18, .75f }, { Twins, 16, .65f, 2 } } },
				{ "Dune buggy jam", { { Carrier, 12, 1.1f }, { Heavy, 14, 1.0f, 2 } } },
				{ "Quicksand", { { Builder, 10, 1.6f }, { Pans, 12, 1.2f, 2 } } },
				{ "Dust devil", { { Kite, 26, .45f }, { Balloon, 6, 1.8f, 1 }, { Leader, 5, 2.2f, 2 } } }
			};
		}
		if (Slot == 2)
		{
			// Twin Tanks: split fronts and twin harbours.
			return {
				{ "Double booking", { { Twins, 18, .6f }, { Surfer, 14, .65f, 2 } } },
				{ "Port and starboard", { { Carrier, 10, 1.2f }, { Heavy, 12, 1.1f, 2 } } },
				{ "Two-way harbour", { { Roller, 12, .95f }, { Kite, 18, .75f, 2 } } },
				{ "Split shift", { { Sneak, 18, .75f }, { Noodles, 16, .8f, 2 } } },
				{ "Crossed lines", { { Chain, 28, .5f }, { Pans, 12, 1.2f, 2 } } },
				{ "Full harbour", { { Van, 3, 5.f }, { Balloon, 8, 1.7f, 1 }, { Kid, 36, .35f, 3 } } }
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
		if (Slot == 1)
		{
			Out[0] = Captain;
			Out[1] = Giant;
			Out[2] = Thermidor;
			return;
		}
		if (Slot == 2)
		{
			Out[0] = Brenda;
			Out[1] = Klaus;
			Out[2] = Gouda;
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
				{ "Centre lane", Task::Few, 5, 1 },
				{ "One more lap", Task::Merge, 2, 1 },
				{ "Roundabout jam", Task::Ram, 200, 1 }
			};
			return List[std::clamp(Which, 0, JobsEach - 1)];
		}
		if (Slot == 1)
		{
			static const Job List[JobsEach] = {
				{ "Steady ground", Task::Dry, 0, 1 },
				{ "Middle earth", Task::Few, 5, 1 },
				{ "Dune basher", Task::Ram, 220, 1 },
				{ "Shifted gears", Task::Merge, 2, 1 }
			};
			return List[std::clamp(Which, 0, JobsEach - 1)];
		}
		if (Slot == 2)
		{
			static const Job List[JobsEach] = {
				{ "Both tanks safe", Task::Dry, 0, 1 },
				{ "Two halves", Task::Merge, 2, 1 },
				{ "Harbour patrol", Task::Ram, 220, 1 },
				{ "Split crew", Task::Few, 6, 2 }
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

	int ExtraChosen(const Match& G, int Number)
	{
		if (Events[G.Map].What == Happens::ShiftRoad && G.Stirs(Number))
			return ShiftCourse(G, Number);
		return -1;
	}

	void ExtraStir(Match& G)
	{
		if (Events[G.Map].What != Happens::ShiftRoad) return;
		const int Pick = G.Chosen(G.Wave);
		G.Act.Road = Pick >= 0 ? Pick : (G.Act.Number % ShiftCourses);
		TideMoreIslandsLocal::ApplyShiftCourse(G, G.Act.Road);
		G.EffectAt(Cue::Land, { 755.f, 545.f }, { 755.f, 545.f }, 0, .65f);
	}

	void SyncExtraRoad(Match& G)
	{
		if (Events[G.Map].What != Happens::ShiftRoad || G.State != Phase::Ready) return;
		TideMoreIslandsLocal::ApplyShiftCourse(G, ShiftCourse(G, G.Wave));
	}

	bool HandleExtraEvent(Match& G, const Event& E, float /*Dt*/, std::vector<float>& StepStart)
	{
		if (E.What == Happens::ShiftRoad) return true;
		if (E.What == Happens::SplitRush)
		{
			if (G.Roads.size() < 2) return true;
			for (size_t I = 0; I < G.Pack.size(); ++I)
			{
				Unit& U = G.Pack[I];
				if (U.Boss() || U.Away() || U.Held > 0.f) continue;
				const Trail& OldRoad = G.Roads[size_t(U.Way)];
				const float Share = U.Along / std::max(1.f, OldRoad.Length);
				if (Share < .46f || Share > .56f) continue;
				if (std::find(G.Act.Done.begin(), G.Act.Done.end(), U.Id) != G.Act.Done.end()) continue;
				G.Act.Done.push_back(U.Id);
				const Point WasPos = U.Pos;
				U.Way = (U.Way + 1) % int(G.Roads.size());
				const Trail& NextRoad = G.Roads[size_t(U.Way)];
				U.Along = std::clamp(Share * NextRoad.Length, Shoreline, NextRoad.Length - 1.f);
				U.Far = std::max(Shoreline, U.Along);
				if (I < StepStart.size()) StepStart[I] = U.Along;
				U.Stuck = std::max(0.f, U.Stuck - 1.5f);
				U.Pos = NextRoad.At(U.Along) + NextRoad.Side(U.Along) * U.Lane;
				G.EffectAt(Cue::Horn, WasPos, U.Pos, U.Type, .45f);
			}
			return true;
		}
		if (E.What != Happens::Roundabout) return false;
		const LoopSpan Span = RingSpan(G.Road);
		const float Lap = Span.Exit - Span.Start;
		if (Lap <= 200.f) return true;
		for (size_t I = 0; I < G.Pack.size(); ++I)
		{
			Unit& U = G.Pack[I];
			if (U.Boss() || U.Away() || U.Held > 0.f) continue;
			if (U.Along < Span.Exit - 55.f || U.Along > Span.Exit + 25.f) continue;
			if (std::find(G.Act.Done.begin(), G.Act.Done.end(), U.Id) != G.Act.Done.end()) continue;
			G.Act.Done.push_back(U.Id);
			const Point WasPos = U.Pos;
			U.Along = std::max(Shoreline, U.Along - Lap);
			if (I < StepStart.size()) StepStart[I] = U.Along;
			U.Stuck = std::max(0.f, U.Stuck - 3.f);
			U.Pos = G.Roads[size_t(U.Way)].At(U.Along) + G.Roads[size_t(U.Way)].Side(U.Along) * U.Lane;
			G.EffectAt(Cue::Horn, WasPos, U.Pos, U.Type, .45f);
		}
		return true;
	}
}
