// Verifies Surfer King island decoupling, bit-for-bit 200-game invariance on original islands, and new island rules.
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -pthread -Wshadow -I$S harness/tide/check_islands.cpp $(bash harness/tide/rules.sh) -o /tmp/check_islands
// Usage:
//   /tmp/check_islands checksum [runs=200]
//   /tmp/check_islands verify
#include "TideCareer.h"
#include "TideDefense.h"
#include "TideMoreIslands.h"
#include "TideShape.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <thread>
#include <vector>

using namespace Tide;

namespace
{
	int Failed = 0;
	void Want(bool Ok, const std::string& Msg)
	{
		if (!Ok) { ++Failed; std::printf("FAILED: %s\n", Msg.c_str()); }
	}

	uint64_t Mix64(uint64_t H, uint64_t V)
	{
		H ^= V;
		H *= 1099511628211ull;
		return H;
	}

	uint64_t MixFloat(uint64_t H, float F)
	{
		uint32_t Bits = 0;
		std::memcpy(&Bits, &F, sizeof(Bits));
		return Mix64(H, Bits);
	}

	uint64_t HashMatch(const Match& G)
	{
		uint64_t H = 14695981039346656037ull;
		H = Mix64(H, uint64_t(G.State));
		H = Mix64(H, uint64_t(G.Level));
		H = Mix64(H, uint64_t(G.Wave));
		H = Mix64(H, uint64_t(G.Life));
		H = Mix64(H, uint64_t(G.Full));
		H = Mix64(H, uint64_t(G.Coins));
		H = Mix64(H, uint64_t(G.Popped));
		H = Mix64(H, uint64_t(G.Saved));
		H = Mix64(H, uint64_t(G.Charge));
		H = Mix64(H, uint64_t(G.Taken));
		H = Mix64(H, uint64_t(G.Act.Number));
		H = Mix64(H, uint64_t(G.Book.Leaked));
		H = Mix64(H, uint64_t(G.Book.Most));
		H = Mix64(H, uint64_t(G.Book.Seas));
		H = Mix64(H, uint64_t(G.Book.Tallest));
		H = Mix64(H, uint64_t(G.Book.Rammed));
		H = Mix64(H, uint64_t(G.Book.Toppled));
		H = Mix64(H, uint64_t(G.Book.Crates));
		H = Mix64(H, uint64_t(G.Book.Merged));
		H = Mix64(H, uint64_t(G.Book.Richest));
		H = Mix64(H, uint64_t(G.Book.Bosses));
		H = Mix64(H, uint64_t(G.Book.Used));
		H = Mix64(H, uint64_t(G.Towers.size()));
		for (const Structure& T : G.Towers)
		{
			H = Mix64(H, uint64_t(T.Type + 2));
			H = Mix64(H, uint64_t(T.A));
			H = Mix64(H, uint64_t(T.B));
			H = Mix64(H, uint64_t(T.Merge + 2));
			H = Mix64(H, uint64_t(T.Star + 2));
			H = Mix64(H, uint64_t(T.Level));
			H = Mix64(H, uint64_t(T.Kills));
			H = MixFloat(H, T.Pos.X);
			H = MixFloat(H, T.Pos.Y);
			H = Mix64(H, uint64_t(std::llround(T.Dealt)));
		}
		return H;
	}

	Point PickSpot(const Match& G, std::mt19937& Rng, float Reach)
	{
		Point Best{};
		float Top = -1.f;
		for (int N = 0; N < 60; ++N)
		{
			const Point P{ 128.f + float(Rng() % 1225), 178.f + float(Rng() % 735) };
			if (G.Ground(P) != Site::Clear) continue;
			float Score = 0.f;
			for (const Trail& R : G.Roads)
				for (float S = 0.f; S < R.Length; S += 40.f)
					if (Distance(P, R.At(S)) < Reach * .95f) Score += 1.f;
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}

	Match PlayDeterministic(int Map, int Level, unsigned Seed)
	{
		Match G;
		G.Begin(Map, Level, 0, Seed);
		std::mt19937 Rng(Seed * 2654435761u + 17u);
		G.Hire(int(Seed % unsigned(Heroes)), G.Door());
		const int Order[] = { Cannon, Zap, Ice, Light, Fan, Crab, Urchin, Volume };
		while (!G.Finished())
		{
			if (G.Choosing()) G.Take(int(Rng() % 3));
			for (int Step = 0; Step < 20; ++Step)
			{
				const int Built = G.Built();
				if (Built < 6 && Built < 2 + G.Wave / 4)
				{
					const int K = Order[Built % 8];
					if (G.Afford(G.Cost(K)))
					{
						const Point P = PickSpot(G, Rng, Kits[K].Reach);
						if (G.Build(K, P) >= 0) continue;
					}
				}
				bool Did = false;
				for (int I = 0; I < int(G.Towers.size()); ++I)
				{
					if (G.Towers[size_t(I)].Star >= 0) continue;
					const int Side = (G.Towers[size_t(I)].Type == Ice || G.Towers[size_t(I)].Type == Light) ? 1 : 0;
					const int Price = G.Towers[size_t(I)].Price(Side);
					if (Price > 0 && G.Afford(Price) && G.Upgrade(I, Side)) { Did = true; break; }
				}
				if (!Did) break;
			}
			G.Send();
			for (int F = 0; G.State == Phase::Running && F < 30 * 300; ++F)
			{
				G.Advance(1.0 / 30.0);
				if (F % 15 == 0)
				{
					for (int I = 0; I < int(G.Towers.size()); ++I)
						if (G.Pack.size() > 6 || (!G.Pack.empty() && G.Pack[0].Boss()))
						{
							G.Use(I);
							if (G.Towers[size_t(I)].Star >= 0) G.Use(I, 1);
						}
					if (G.Pack.size() > 10) G.Ring();
					if (!G.Parcels.empty() && G.Parcels[0].Landed()) G.Go(G.Parcels[0].Pos);
				}
			}
		}
		return G;
	}

	void RunChecksum(int Runs)
	{
		// Original 12 regular islands (0..11) + Throne (wherever Throne lives).
		const int Orig[13] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, Throne };
		std::vector<uint64_t> Hashes(size_t(Runs), 0);
		std::vector<int> Wins(size_t(Runs), 0);
		WaveAt(1, 0);
		std::atomic<int> Job{ 0 };
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
		{
			Crew.emplace_back([&]
			{
				for (int J; (J = Job++) < Runs;)
				{
					const int Map = Orig[J % 13];
					const int Level = (J / 13) % Levels;
					const Match G = PlayDeterministic(Map, Level, 8119u + unsigned(J));
					Hashes[size_t(J)] = HashMatch(G);
					Wins[size_t(J)] = G.State == Phase::Won ? 1 : 0;
				}
			});
		}
		for (auto& T : Crew) T.join();
		uint64_t Combined = 14695981039346656037ull;
		int TotalWins = 0;
		for (int J = 0; J < Runs; ++J)
		{
			Combined = Mix64(Combined, Hashes[size_t(J)]);
			TotalWins += Wins[size_t(J)];
		}
		std::printf("original-%d-games checksum=%016llx wins=%d/%d (Maps=%d Throne=%d)\n",
			Runs, (unsigned long long)Combined, TotalWins, Runs, Maps, Throne);
	}

	void RunVerify()
	{
		Want(Throne == Maps - 1, "Throne is the last island (Maps - 1)");
		Want(std::strcmp(Islands[Throne].Name, "The King's Stage") == 0, "The King's Stage is at index Throne");
		Want(Islands[Throne].Opens == ThroneAfter && ThroneAfter <= Throne, "The King's Stage asks for a fixed number of wins");
		for (int L = 0; L < Levels; ++L)
			Want(WavesOn(Throne, L) == 30, "Throne always has 30 waves");
		Want(WaveAt(30, Throne).Boss == King, "Surfer king comes on wave 30 of Throne");
		Want(Events[Throne].What == Happens::Encore, "Throne keeps Encore event");
		Want(std::strcmp(Jobs[Throne][0].Name, "Crown jewels") == 0, "Throne keeps its jobs");

		// Daily must cover every regular island 0..Throne-1 without repeating on consecutive days or hitting Throne.
		std::vector<int> Seen(size_t(Maps), 0);
		for (int D = 0; D < Throne * 4; ++D)
		{
			const Dare A = Daily(D), B = Daily(D + 1);
			Want(A.Map >= 0 && A.Map < Throne, "Daily stays on regular islands");
			Want(A.Map != B.Map, "Daily never repeats an island two days in a row");
			Want(A.Play != B.Play && A.Play > 0 && A.Play < Twisted, "Daily never repeats a rule two days in a row");
			++Seen[size_t(A.Map)];
		}
		for (int M = 0; M < Throne; ++M)
			Want(Seen[size_t(M)] == 4, std::string("Daily visits ") + Islands[M].Name + " evenly");
		Want(Seen[size_t(Throne)] == 0, "Daily never selects Throne");

		// Verify every island has valid waves, jobs, squares, shape, and non-overlapping stands.
		for (int M = 0; M < Maps; ++M)
		{
			Shape S; S.Lay(M);
			Match G; G.Begin(M, 1);
			const std::string Name = Islands[M].Name;
			Want(!S.Roads.empty(), Name + " has at least one road");
			Want(G.Ground(G.Door()) == Site::Clear, Name + " has clear car Door");
			Want(G.Ground(G.Nook()) == Site::Clear && G.From(G.Nook()) > 100.f, Name + " has clear Gnorman Nook");
			for (int Q = 0; Q < int(Islands[M].Squares.size()); ++Q)
				Want(G.Free(Q) || G.Ground(Islands[M].Squares[size_t(Q)].At) == Site::Junk, Name + " square " + std::to_string(Q) + " is clear");
			float Steep = 0.f;
			for (size_t R = 0; R < S.Climb.size(); ++R)
				for (size_t K = 1; K < S.Climb[R].size(); ++K)
					Steep = std::max(Steep, std::abs(S.Climb[R][K] - S.Climb[R][K - 1]));
			Want(Steep < 0.65f, Name + " slope is reasonable (" + std::to_string(Steep) + ")");
		}

		// Island 14 (Roundabout): closed ring & Missed the exit event checks.
		{
			constexpr int RingMap = 12;
			Match G; G.Begin(RingMap, 1, 0, 77);
			Want(std::strcmp(Islands[RingMap].Name, "Roundabout") == 0, "Island 14 is Roundabout at index 12");
			Want(Events[RingMap].What == Happens::Roundabout, "Roundabout uses Happens::Roundabout event");
			const LoopSpan Span = RingSpan(G.Road);
			const float Lap = Span.Exit - Span.Start;
			Want(Span.Start > 900.f && Lap > 1800.f && Distance(G.Road.At(Span.Start), G.Road.At(Span.Exit)) < 40.f,
				"Roundabout road closes a real ring loop");

			// Trigger Missed the exit and verify a non-boss surfer loops back once without spiking Stuck, while a boss does not loop.
			G.Tune.Invincible = true;
			G.Skip(3); G.Send(); G.Sent = G.Total();
			G.Pack.clear();
			G.Stir();
			Unit S; S.Type = Surfer; S.Id = 101; S.Way = 0; S.Along = Span.Exit - 10.f; S.Far = S.Along;
			S.Health = S.Max = 500.f; S.Own = 1.f; S.Ashore = true; S.Pos = G.Road.At(S.Along);
			Unit B; B.Type = Van; B.Id = 102; B.Way = 0; B.Along = Span.Exit - 10.f; B.Far = B.Along;
			B.Health = B.Max = 5000.f; B.Own = 1.f; B.Ashore = true; B.Pos = G.Road.At(B.Along);
			G.Pack = { S, B };
			G.Advance(1.0 / 30.0);
			Want(G.Pack.size() == 2 && G.Pack[0].Along < Span.Start + 60.f && G.Pack[0].Stuck < 1.f,
				"Missed the exit sends non-boss surfer back one full lap without spiking Stuck");
			Want(G.Pack[1].Along >= Span.Exit - 10.f,
				"Missed the exit does not loop bosses");
			// Move the same surfer back to Exit during the same event: must NOT loop a second time.
			G.Pack[0].Along = Span.Exit - 10.f; G.Pack[0].Pos = G.Road.At(G.Pack[0].Along);
			G.Advance(1.0 / 30.0);
			Want(G.Pack[0].Along >= Span.Exit - 10.f,
				"Missed the exit loops each surfer at most once per event");
			// Verify 6 own waves exist on Roundabout.
			Want(std::strcmp(WaveAt(16, RingMap).Name, "Turning circle") == 0 &&
				std::strcmp(WaveAt(38, RingMap).Name, "Rush hour ring") == 0,
				"Roundabout has its 6 own waves");
		}

		// Island 15 (Shifting Sands): changing road across 3 courses, tower clearance, save/resume sync, 6 own waves.
		{
			constexpr int ShiftMap = 13;
			Match G; G.Begin(ShiftMap, 1, 0, 88);
			Want(std::strcmp(Islands[ShiftMap].Name, "Shifting Sands") == 0, "Island 15 is Shifting Sands at index 13");
			Want(Events[ShiftMap].What == Happens::ShiftRoad, "Shifting Sands uses Happens::ShiftRoad event");
			Want(G.Roads.size() == 1, "Shifting Sands has 1 active road that reshapes during the game");
			const auto& Courses = ExtraAllRoads(ShiftMap);
			Want(Courses.size() == size_t(ShiftCourses), "Shifting Sands exposes all 3 shifting courses");
			const Point Mid0 = G.Road.At(G.Road.Length * .5f);
			// No tower can be built on any future shifting course corridor.
			for (int C = 0; C < ShiftCourses; ++C)
			{
				const Point Probe = Courses[size_t(C)].At(Courses[size_t(C)].Length * .5f);
				Want(G.Ground(Probe) == Site::Road, "Shifting Sands blocks building on shifting course " + std::to_string(C));
			}
			// Wave 1 stays on course 0; wave 2 shifts to course 1 (south); wave 4 shifts to course 2 (S-channel); wave 6 returns to course 0.
			Want(G.Chosen(2) == 1 && G.Chosen(4) == 2 && G.Chosen(6) == 0, "Shifting Sands announces upcoming courses 1, 2, 0");
			G.Tune.Invincible = true;
			G.Skip(2); G.Send(); G.Advance(0.2);
			const Point Mid1 = G.Road.At(G.Road.Length * .5f);
			Want(Distance(Mid0, Mid1) > 200.f, "Wave 2 shifts Shifting Sands road to a distinct south shape");
			G.Skip(4); G.Send(); G.Advance(0.2);
			const Point Mid2 = G.Road.At(G.Road.Length * .5f);
			Want(Distance(Mid0, Mid2) > 120.f && Distance(Mid1, Mid2) > 120.f, "Wave 4 shifts Shifting Sands road to a third distinct S-channel");
			// Verify mid-wave shift rescales active riders safely without NaN or out-of-bounds.
			G.Pack.clear();
			Unit S; S.Type = Surfer; S.Id = 201; S.Way = 0; S.Along = G.Road.Length * .6f; S.Far = S.Along;
			S.Health = S.Max = 500.f; S.Own = 1.f; S.Ashore = true; S.Pos = G.Road.At(S.Along);
			G.Pack.push_back(S);
			G.Stir();
			Want(std::isfinite(G.Pack[0].Along) && G.Pack[0].Along >= Shoreline && G.Pack[0].Along < G.Road.Length,
				"Shifting Sands rescales live riders safely when road shifts");
			// Verify resume sync: Begin + Wave=4 + Support restores course 2.
			Match Resumed; Resumed.Begin(ShiftMap, 1, 0, 88); Resumed.Wave = 4; Resumed.Support();
			Want(Distance(Resumed.Road.At(Resumed.Road.Length * .5f), Mid2) < 1.f,
				"Shifting Sands Support() restores the active road for resumed wave");
			Want(std::strcmp(WaveAt(16, ShiftMap).Name, "Shifting dunes") == 0 &&
				std::strcmp(WaveAt(38, ShiftMap).Name, "Dust devil") == 0,
				"Shifting Sands has its 6 own waves");
		}

		// Island 16 (Twin Tanks): two separate tanks, clearance around both, leaks on both roads, Change of plans waist switch.
		{
			constexpr int TwinMap = 14;
			Match G; G.Begin(TwinMap, 1, 0, 99);
			Want(std::strcmp(Islands[TwinMap].Name, "Twin Tanks") == 0, "Island 16 is Twin Tanks at index 14");
			Want(Events[TwinMap].What == Happens::SplitRush, "Twin Tanks uses Happens::SplitRush event");
			const std::vector<Point> Spots = TankSpots(TwinMap);
			Want(Spots.size() == 2 && Distance(Spots[0], Spots[1]) > 400.f, "Twin Tanks has two distinct tank endpoints");
			Want(TankSpots(0).size() == 1, "Single-tank islands report exactly 1 tank spot");
			// Both tanks must block tower placement and car driving.
			for (size_t K = 0; K < Spots.size(); ++K)
			{
				const Point Near{ Spots[K].X - 40.f, Spots[K].Y };
				Want(G.Ground(Near) == Site::Road && !G.Rolls(Near),
					"Twin Tanks protects tank " + std::to_string(K) + " from towers and car");
			}
			// Leaking a surfer on road 0 and road 1 must both deduct lives.
			G.Send(); G.Sent = G.Total(); G.Pack.clear();
			const int BeforeLife = G.Life;
			Unit U0; U0.Type = Surfer; U0.Id = 301; U0.Way = 0; U0.Along = G.Roads[0].Length - 1.f; U0.Far = U0.Along;
			U0.Health = U0.Max = 100.f; U0.Own = 1.f; U0.Ashore = true; U0.Pos = G.Roads[0].At(U0.Along);
			Unit U1 = U0; U1.Id = 302; U1.Way = 1; U1.Along = G.Roads[1].Length - 1.f; U1.Far = U1.Along; U1.Pos = G.Roads[1].At(U1.Along);
			G.Pack = { U0, U1 };
			G.Advance(0.5);
			Want(G.Life == BeforeLife - 2 * Visitors[Surfer].Leak, "Leaks at both tanks deduct tank lives");
			// Trigger Change of plans: non-boss surfer at the waist switches to the other tank's road once; boss stays on its road.
			G.Tune.Invincible = true;
			G.Skip(3); G.Send(); G.Sent = G.Total(); G.Pack.clear();
			G.Stir();
			Unit W0; W0.Type = Surfer; W0.Id = 303; W0.Way = 0; W0.Along = G.Roads[0].Length * .50f; W0.Far = W0.Along;
			W0.Health = W0.Max = 500.f; W0.Own = 1.f; W0.Ashore = true; W0.Pos = G.Roads[0].At(W0.Along);
			Unit B0; B0.Type = Van; B0.Id = 304; B0.Way = 0; B0.Along = G.Roads[0].Length * .50f; B0.Far = B0.Along;
			B0.Health = B0.Max = 5000.f; B0.Own = 1.f; B0.Ashore = true; B0.Pos = G.Roads[0].At(B0.Along);
			G.Pack = { W0, B0 };
			G.Advance(1.0 / 30.0);
			Want(G.Pack.size() == 2 && G.Pack[0].Way == 1 && G.Pack[0].Stuck < 1.f,
				"Change of plans switches non-boss surfer at waist to the other tank's road");
			Want(G.Pack[1].Way == 0, "Change of plans does not switch bosses");
			// Second tick in the waist must not flip the same surfer back.
			G.Advance(1.0 / 30.0);
			Want(G.Pack[0].Way == 1, "Change of plans switches each surfer at most once per event");
			Want(std::strcmp(WaveAt(16, TwinMap).Name, "Double booking") == 0 &&
				std::strcmp(WaveAt(38, TwinMap).Name, "Full harbour") == 0,
				"Twin Tanks has its 6 own waves");
		}

		std::puts(Failed ? "some island checks failed" : "all island checks passed");
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "verify";
	if (Mode == "checksum") RunChecksum(argc > 2 ? std::max(1, std::atoi(argv[2])) : 200);
	else RunVerify();
	return Failed ? 1 : 0;
}
