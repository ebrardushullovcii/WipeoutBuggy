// Profiler and 500-game exact checksum harness for Tower Defense rules (Tide*.cpp).
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -Werror=shadow -I$S harness/tide/profile_rules.cpp \
//     $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Bag,Week}.cpp -o /tmp/profile_rules
// Usage:
//   /tmp/profile_rules check       500-game bit-exact checksum across all maps, levels, twists, heroes
//   /tmp/profile_rules bench [N]   worst late waves with 20 towers (median of N repeats, default 5)
#include "TideCareer.h"
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>

namespace
{
	using namespace Tide;

	struct Hasher
	{
		uint64_t H = 14695981039346656037ull;
		void Mix(uint64_t V)
		{
			H ^= V;
			H *= 1099511628211ull;
		}
		void MixI(int V) { Mix(uint64_t(uint32_t(V))); }
		void MixU(unsigned V) { Mix(uint64_t(V)); }
		void MixF(float V)
		{
			uint32_t Bits = 0;
			std::memcpy(&Bits, &V, sizeof(Bits));
			if (Bits == 0x80000000u) Bits = 0; // normalize -0.f
			Mix(uint64_t(Bits));
		}
		void MixD(double V)
		{
			uint64_t Bits = 0;
			std::memcpy(&Bits, &V, sizeof(Bits));
			if (Bits == 0x8000000000000000ull) Bits = 0;
			Mix(Bits);
		}
	};

	Point PickSpot(const Match& Game, std::mt19937& Dice, float Reach)
	{
		Point Best{};
		float Top = -1.f;
		for (int N = 0; N < 36; ++N)
		{
			const Point P{ 128.f + float(Dice() % 1225), 178.f + float(Dice() % 735) };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0.f;
			for (const Trail& R : Game.Roads)
				for (float S = 0.f; S < R.Length; S += 45.f)
					if (Distance(P, R.At(S)) < Reach * .95f) Score += 1.f;
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}

	void HashState(Hasher& Out, const Match& G)
	{
		Out.MixI(int(G.State));
		Out.MixI(G.Wave);
		Out.MixI(G.Life);
		Out.MixI(G.Coins);
		Out.MixI(G.Popped);
		Out.MixI(G.Charge);
		Out.MixI(G.Book.Leaked);
		Out.MixI(G.Book.Most);
		Out.MixI(G.Book.Seas);
		Out.MixI(G.Book.Rammed);
		Out.MixI(G.Book.Crates);
		Out.MixI(G.Book.Merged);
		Out.MixI(G.Book.Richest);
		Out.MixI(G.Book.Bosses);
		Out.MixF(G.Time);
		Out.MixF(G.Book.Clock);
		Out.MixU(G.Taken);
		Out.MixI(int(G.Towers.size()));
		for (const Structure& T : G.Towers)
		{
			Out.MixI(T.Type); Out.MixI(T.A); Out.MixI(T.B); Out.MixI(T.Merge);
			Out.MixI(T.Mate.Type); Out.MixI(T.Mate.A); Out.MixI(T.Mate.B);
			Out.MixI(T.Kills); Out.MixI(T.Caught); Out.MixI(T.Level);
			Out.MixF(T.Pos.X); Out.MixF(T.Pos.Y);
			Out.MixF(T.Stored); Out.MixF(T.Fast); Out.MixF(T.Strong); Out.MixF(T.Far);
			Out.MixD(T.Dealt);
		}
		Out.MixI(int(G.Pack.size()));
		for (const Unit& U : G.Pack)
		{
			Out.MixU(U.Id); Out.MixI(U.Type); Out.MixI(U.Way);
			Out.MixF(U.Along); Out.MixF(U.Lane); Out.MixF(U.Health);
			Out.MixF(U.Pos.X); Out.MixF(U.Pos.Y);
		}
		Out.MixI(int(G.Things.size()));
		for (const Thing& X : G.Things)
		{
			Out.MixU(X.Id); Out.MixI(int(X.What)); Out.MixI(X.Way);
			Out.MixF(X.Along); Out.MixF(X.Life); Out.MixI(X.Uses);
		}
	}

	/** Plays one deterministic game with building, upgrading, merging, abilities, prizes, car driving, and Backwash. */
	uint64_t PlayOne(int Index, bool& bWon)
	{
		const int Map = Index % Maps;
		const int Level = (Index / Maps) % Levels;
		const int Play = (Index % 5 == 0) ? ((Index / 5) % Twisted) : 0;
		const unsigned Seed = unsigned(1001 + Index * 37);
		std::mt19937 Dice(Seed * 2654435761u + 17u);

		Match G;
		if (Index % 7 == 0) { G.Tune.Gifts = Earned(90); G.Tune.Shop = Everything; }
		G.Begin(Map, Level, Play, Seed);

		// Hire a hero on most games.
		if (Index % 4 != 3) G.Hire(Index % Heroes, G.Door());

		Hasher H;
		int StepCount = 0;
		while (!G.Finished() && StepCount < 180000)
		{
			if (G.Choosing()) G.Take(int(Dice() % 3));
			if (G.State == Phase::Ready)
			{
				// Spend coins between waves: build, upgrade, or merge.
				for (int Act = 0; Act < 8; ++Act)
				{
					const int Built = G.Built();
					if (Built < 16 && (Built < 4 || Dice() % 3 == 0))
					{
						const int Kind = int(Dice() % Kinds);
						if (G.Allows(Kind) && G.Afford(G.Cost(Kind)))
						{
							const Point P = PickSpot(G, Dice, Kits[Kind].Reach);
							if (P.X > 0.f && G.Build(Kind, P) >= 0) continue;
						}
					}
					if (Built > 0)
					{
						// Try merging two eligible neighbours occasionally.
						bool bDid = false;
						if (Dice() % 5 == 0)
						{
							for (int A = 0; A < Built && !bDid; ++A)
								for (int B = A + 1; B < Built && !bDid; ++B)
									if (G.RecipeFor(A, B) >= 0 && G.Fuse(A, B) >= 0) bDid = true;
						}
						if (bDid) continue;
						const int Idx = int(Dice() % Built);
						const int Side = int(Dice() % 2);
						if (!G.Upgrade(Idx, Side)) G.Upgrade(Idx, 1 - Side);
					}
				}
				HashState(H, G);
				G.Send();
			}

			// Fire abilities, Backwash, and steer hero periodically.
			if (StepCount % 30 == 0)
			{
				if (G.Charge >= G.SeaAt() && !G.Pack.empty()) G.Ring();
				for (int I = 0; I < int(G.Towers.size()); ++I)
				{
					if (G.Ability(I, 0)) G.Use(I, 0);
					if (G.Ability(I, 1)) G.Use(I, 1);
				}
				if (const int HeroIdx = G.Hired(); HeroIdx >= 0)
				{
					if (!G.Parcels.empty() && G.Parcels.front().Landed()) G.Go(G.Parcels.front().Pos);
					else if (!G.Pack.empty()) G.Go(G.Pack[Dice() % G.Pack.size()].Pos);
				}
			}

			G.Advance(1.0 / 60.0);
			++StepCount;
		}
		HashState(H, G);
		bWon = G.State == Phase::Won;
		return H.H;
	}

	/** Builds a 20-tower maxed defense (all 15 kinds + 4 merges + hero) and simulates late waves. */
	Match MakeHeavyMatch(int Map, int StartWave, unsigned Seed)
	{
		Match G;
		G.Tune.Invincible = true;
		G.Tune.Gifts = Earned(90);
		G.Tune.Shop = Everything;
		G.Begin(Map, 2, 0, Seed); // Hard
		G.Endless = true;
		G.Coins = 500000;
		G.Hire(Map % Heroes, G.Door());

		std::mt19937 Dice(Seed * 7919u + 13u);
		// Place 20 towers covering all 15 kinds (plus 5 extras of heavy-query towers: Cannon, Ice, Zap, Whirlpool, Urchin).
		const int Plan[20] = {
			Cannon, Ice, Fan, Zap, Decoy, Whirlpool, Ramp, Light, Guard, Volume,
			Urchin, Crab, Shirt, Signpost, Bank, Cannon, Ice, Zap, Whirlpool, Urchin
		};
		for (int I = 0; I < 20; ++I)
		{
			const int Kind = Plan[I];
			const Point P = PickSpot(G, Dice, Kits[Kind].Reach);
			if (P.X <= 0.f) continue;
			const int Idx = G.Build(Kind, P);
			if (Idx < 0) continue;
			const int Main = I % 2;
			for (int S = 0; S < Steps; ++S) G.Upgrade(Idx, Main);
			for (int S = 0; S < SideSteps; ++S) G.Upgrade(Idx, 1 - Main);
		}
		// Give a handful of active prizes that trigger extra per-hit / neighbour logic (Domino, Thin Ice, Pit Crew, Neighbours).
		G.Taken |= (1u << int(Prize::Domino)) | (1u << int(Prize::Ice)) | (1u << int(Prize::Pit)) | (1u << int(Prize::Neighbours)) | (1u << int(Prize::Frost));
		G.Support();
		G.Skip(StartWave);
		return G;
	}

	struct WaveStats
	{
		double Ms = 0.0;
		int Steps = 0;
		int PeakUnits = 0;
		int PeakThings = 0;
		int PeakEffects = 0;
		uint64_t Hash = 0;
	};

	WaveStats RunHeavyWave(int Map, int WaveNum, unsigned Seed)
	{
		Match G = MakeHeavyMatch(Map, WaveNum, Seed);
		G.Send();
		WaveStats St;
		const auto T0 = std::chrono::steady_clock::now();
		int Steps = 0;
		while (G.State == Phase::Running && Steps < 18000)
		{
			if (Steps % 45 == 0)
			{
				for (int I = 0; I < int(G.Towers.size()); ++I)
				{
					if (G.Ability(I, 0)) G.Use(I, 0);
					if (G.Ability(I, 1)) G.Use(I, 1);
				}
				if (G.Charge >= G.SeaAt()) G.Ring();
				if (G.Hired() >= 0 && !G.Pack.empty()) G.Go(G.Pack.front().Pos);
			}
			G.Advance(1.0 / 60.0);
			++Steps;
			St.PeakUnits = std::max(St.PeakUnits, int(G.Pack.size()));
			St.PeakThings = std::max(St.PeakThings, int(G.Things.size()));
			St.PeakEffects = std::max(St.PeakEffects, int(G.Effects.size()));
		}
		const auto T1 = std::chrono::steady_clock::now();
		St.Ms = std::chrono::duration<double, std::milli>(T1 - T0).count();
		St.Steps = Steps;
		Hasher H;
		HashState(H, G);
		St.Hash = H.H;
		return St;
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "check";
	WaveAt(1, 0);

	if (Mode == "check")
	{
		const int Games = argc > 2 ? std::atoi(argv[2]) : 500;
		const auto T0 = std::chrono::steady_clock::now();
		Hasher All;
		int Wins = 0;
		for (int I = 0; I < Games; ++I)
		{
			bool bWon = false;
			All.Mix(PlayOne(I, bWon));
			Wins += bWon;
		}
		const auto T1 = std::chrono::steady_clock::now();
		const double Ms = std::chrono::duration<double, std::milli>(T1 - T0).count();
		std::printf("checksum=0x%016llx games=%d wins=%d total_ms=%.2f ms_per_game=%.3f\n",
			(unsigned long long)All.H, Games, Wins, Ms, Ms / double(Games));
		return 0;
	}

	if (Mode == "bench")
	{
		const int Repeats = argc > 2 ? std::atoi(argv[2]) : 5;
		struct Case { int Map; const char* Label; int Wave; unsigned Seed; };
		const Case Cases[] = {
			{ 0, "Sunscreen Bay W25",    25, 101 },
			{ 2, "Lazy River W30",       30, 202 },
			{ 10, "Four Winds W30",      30, 303 },
			{ 11, "King's Stage W30",    30, 404 },
			{ 11, "King's Stage W40",    40, 505 },
			{ 10, "Four Winds W45",      45, 606 },
			{ 11, "King's Stage W65",    65, 707 },
			{ 10, "Four Winds W75",      75, 808 },
		};
		Hasher All;
		double TotalMedianMs = 0.0;
		std::printf("%-22s %8s %8s %7s %7s %7s %18s\n", "scenario", "med_ms", "us/step", "steps", "peakU", "peakT", "hash");
		for (const Case& C : Cases)
		{
			std::vector<double> Times;
			WaveStats Last;
			for (int R = 0; R < Repeats; ++R)
			{
				Last = RunHeavyWave(C.Map, C.Wave, C.Seed);
				Times.push_back(Last.Ms);
			}
			std::sort(Times.begin(), Times.end());
			const double Med = Times[Times.size() / 2];
			TotalMedianMs += Med;
			All.Mix(Last.Hash);
			std::printf("%-22s %8.2f %8.2f %7d %7d %7d 0x%016llx\n",
				C.Label, Med, Med * 1000.0 / std::max(1, Last.Steps), Last.Steps, Last.PeakUnits, Last.PeakThings, (unsigned long long)Last.Hash);
		}
		std::printf("TOTAL_MEDIAN_MS=%.2f BENCH_HASH=0x%016llx\n", TotalMedianMs, (unsigned long long)All.H);
		return 0;
	}

	std::fprintf(stderr, "Usage: %s [check [N] | bench [repeats]]\n", argv[0]);
	return 1;
}
