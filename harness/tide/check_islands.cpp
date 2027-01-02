// Verifies Surfer King island decoupling, bit-for-bit 200-game invariance on original islands, and new island rules.
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -pthread -Wshadow -I$S harness/tide/check_islands.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/check_islands
// Usage:
//   /tmp/check_islands checksum [runs=200]
//   /tmp/check_islands verify
#include "TideCareer.h"
#include "TideDefense.h"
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
		Want(Islands[Throne].Opens == Throne, "The King's Stage opens after winning all regular islands");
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
				Want(G.Free(Q), Name + " square " + std::to_string(Q) + " is clear");
			float Steep = 0.f;
			for (size_t R = 0; R < S.Climb.size(); ++R)
				for (size_t K = 1; K < S.Climb[R].size(); ++K)
					Steep = std::max(Steep, std::abs(S.Climb[R][K] - S.Climb[R][K - 1]));
			Want(Steep < 0.65f, Name + " slope is reasonable (" + std::to_string(Steep) + ")");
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
