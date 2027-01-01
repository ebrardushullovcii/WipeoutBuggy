#pragma once

// What lasts from one tower defense game to the next: jobs on every island, shells, and the workshop they are spent in.
// Plain C++, so the harness can count with it. Nothing here knows what is saved where: FTideBoard keeps it.

#include "TideDefense.h"
#include <string>

namespace Tide
{
	/** What a job asks for. Everything is about one game. All but the last three also ask for a win. */
	enum class Task { Dry, Few, Kinds, NoSea, Small, Quick, Hands, Ram, Crates, Merge, Topple, Rich, Wave };
	struct Job
	{
		const char* Name;
		Task What;
		int Much = 0;
		/** At least this hard: 0 Easy, 1 Medium, 2 Hard, 3 Storm. */
		int Level = 0;
	};
	constexpr int JobsEach = 4;
	extern const Job Jobs[Maps][JobsEach];
	/** The job in one sentence. */
	std::string Asks(const Job& J);
	/** How far this game is, and how far it has to go. Fails is true once it can't be done in this game any more. */
	struct Progress { int Has = 0, Needs = 1; bool Done = false, Fails = false; };
	Progress Judge(const Job& J, const Match& G);

	/** The workshop: three steps for every tower, for the driver's car and for the tank. */
	enum class Gain { Cheap, Far, Strong, Fast, Ready, Head, Ram, Boost, Lives, Purse, Sea, Crates };
	constexpr int Benches = Kinds+2, BenchSteps = 3, CarBench = Kinds, TankBench = Kinds+1;
	constexpr int BenchCost[BenchSteps] = { 2, 4, 8 };
	extern const Gain Bench[Benches][BenchSteps];
	/** What a step gives, in one line. */
	const char* Gives(Gain G);
	/** Two bits for each bench: how many of its steps are bought. */
	using Work = unsigned long long;
	inline int Bought(Work W, int Which) { return int(W >> (Which*2) & 3); }
	inline Work With(Work W, int Which, int Much) { return (W & ~(Work(3) << (Which*2))) | Work(Much) << (Which*2); }
	inline bool Has(Work W, int Which, Gain G) { for (int I = 0; I < Bought(W,Which); ++I) if (Bench[Which][I] == G) return true; return false; }
	inline int Times(Work W, int Which, Gain G) { int N = 0; for (int I = 0; I < Bought(W,Which); ++I) N += Bench[Which][I] == G; return N; }
	/** Shells the bought steps have cost. */
	int Spent(Work W);
	constexpr Work Everything = (Work(1) << (Benches*2)) - 1;
	/** Shells for a star, a job, a medal and a won game of the day. */
	constexpr int ShellsStar = 1, ShellsJob = 2, ShellsMedal = 1, ShellsDay = 1;
}
