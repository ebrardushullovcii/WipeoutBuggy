// The boss of the week and the time trials: rule checks, and how far the robots of play.cpp get.
//   weekly                         the checks, a few seconds
//   weekly giants [games] [bot] [large]     every boss: how many get past each tier (200 games over as many weeks)
//   weekly teams [games] [tier]    which towers and how many of them the winners had, with five random towers each
//   weekly trials [games] [bot]    every trial of half a year: times, and who gets which medal
#define main PlayMain
#include "play.cpp"
#undef main

namespace
{
	/** Plays one event to its end. Hurry says how many may still be on the road when the next wave is called, or -1 for never. */
	struct Event_ { Match Game; int Broken = 0, Landed = 0; };
	Match Run(const Contest& C, int Skill, unsigned Seed, const Rules& Tune = {}, int Hurry = -1, int Same = -1, int Row = -1, unsigned Banned = 0, int Star = -1)
	{
		Match Game;
		Game.Tune = Tune;
		Game.Begin(C.Map,1,0,C.Seed);
		Game.Enter(C);
		Game.Banned |= Banned;
		Player P{ Game, Skill, std::mt19937(Seed), Seed };
		P.Same = Same; P.Row = Row;
		if (Star >= 0) P.Do.Star = Star;
		if (C.Driver >= 0) { Game.Hire(C.Driver,Game.Door()); P.Do.Star = C.Driver; }
		const auto Choose = [&]
		{
			P.PickWaitingTalents();
			if (Game.Choosing()) Game.Take(Skill == 4 ? P.PickPrize4() : int((Seed + unsigned(Game.Wave)) % 3));
		};
		while (!Game.Finished())
		{
			P.Shop(); Choose();
			if (!Game.Send()) { std::printf("could not send wave %d\n",Game.Wave+1); std::abort(); }
			for (int Frames = 0; Game.State == Phase::Running;)
			{
				if (++Frames % 15 == 0) P.Act();
				// Waves run into each other here, so there is shopping in the middle of them.
				if (Frames % 60 == 0) { Choose(); P.Shop(); }
				if (Hurry >= 0 && Game.CanHurry())
				{
					float Far = 0; int N = 0;
					for (const Unit& U : Game.Pack) if (!U.Is(Stays)) { Far = std::max(Far,U.Along / Game.Roads[size_t(U.Way)].Length); N += U.Boss() ? 8 : 1; }
					if (N <= Hurry && Far < .62f) Game.Hurry();
				}
				Game.Advance(1./30.);
				if (Frames > 30*1500) { std::printf("stuck: %s %d, wave %d, tier %d, laps %d\n",C.Giant() ? "giant" : "trial",C.Number,Game.Wave,Game.Fair.Tier(),Game.Fair.Laps); for (const Unit& U : Game.Pack) std::printf("  %s along %.0f health %.0f of %.0f\n",Visitors[U.Type].Name,U.Along,U.Health,U.Max); std::fflush(stdout); std::abort(); }
			}
		}
		return Game;
	}
	template <class F> void Share(int Jobs, F&& Do)
	{
		std::atomic<int> Job{0};
		std::vector<std::thread> Crew;
		WaveAt(1,0);
		for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&] { for (int J; (J = Job++) < Jobs;) Do(J); });
		for (auto& T : Crew) T.join();
	}
	#define CHECK(X) do { if (!(X)) { std::printf("WRONG, line %d: %s\n",__LINE__,#X); std::exit(1); } } while (0)
}

static void GiantTable(int Games, int Bot, bool bLarge, int OnlyBoss)
{
	std::vector<Match> All(static_cast<size_t>(Games));
	std::vector<int> Weeks; for (int W = 0; int(Weeks.size()) < Games; ++W) if (OnlyBoss < 0 || GiantOn(W).Boss == Van+OnlyBoss) Weeks.push_back(W);
	Share(Games,[&](int J) { All[size_t(J)] = Run(GiantOn(Weeks[size_t(J)],bLarge),Bot,8119u+unsigned(J)); });
	const auto Row = [&](const char* Name, auto&& Is)
	{
		int N = 0, Past[GiantTiers] = {}; double Clock = 0, Laps = 0, Life = 0;
		for (const Match& G : All) if (Is(G)) { ++N; for (int T = 0; T < GiantTiers; ++T) Past[T] += G.Fair.Beaten > T; Clock += G.Fair.Clock/60; Laps += G.Fair.Laps; Life += G.Life; }
		if (!N) return;
		std::printf("%-22s %4d games  past tier",Name,N);
		for (int T = 0; T < GiantTiers; ++T) std::printf("  %d: %3d%%",T+1,Past[T]*100/N);
		std::printf("   clock %4.1f min  last laps %.1f  lives %4.1f\n",Clock/N,Laps/N,Life/N);
	};
	for (int B = 0; B < Giants; ++B) Row(Colossi[B].Name,[B](const Match& G) { return G.Fair.Boss == Van+B; });
	for (int M = 0; M < Maps; ++M) Row(Islands[M].Name,[M](const Match& G) { return G.Map == M; });
	Row("all",[](const Match&) { return true; });
}

/** How much health each boss should have, so that the average robot gets past the third tier in half of the games. */
static void TuneGiants(int Games, int Bot, int Tier, int Aim)
{
	std::vector<std::vector<int>> Weeks(Giants);
	for (int W = 0, Left = Games*Giants; Left > 0; ++W) { const int B = GiantOn(W).Boss-Van; if (int(Weeks[size_t(B)].size()) < Games) { Weeks[size_t(B)].push_back(W); --Left; } }
	float Low[Giants], High[Giants];
	for (int B = 0; B < Giants; ++B) { Low[B] = .3f; High[B] = 3; }
	for (int Round = 0; Round < 6; ++Round)
	{
		for (int B = 0; B < Giants; ++B) GiantOwn[B] = std::sqrt(Low[B]*High[B]);
		std::vector<std::atomic<int>> Past(Giants);
		Share(Games*Giants,[&](int J) { const int B = J%Giants; if (Run(GiantOn(Weeks[size_t(B)][size_t(J/Giants)]),Bot,8119u+unsigned(J)).Fair.Beaten >= Tier) ++Past[size_t(B)]; });
		for (int B = 0; B < Giants; ++B) { std::printf("%5.2f:%3d%%",GiantOwn[B],Past[size_t(B)]*100/Games); (Past[size_t(B)]*100 > Aim*Games ? Low : High)[B] = GiantOwn[B]; }
		std::puts(""); std::fflush(stdout);
	}
	for (int B = 0; B < Giants; ++B) std::printf("%s%.2ff",B ? ", " : "{ ",std::sqrt(Low[B]*High[B]));
	std::puts(" }");
}

static void Trials(int Count, int Bot)
{
	struct Line { float Time[4][3]; bool Won[4][3]; };
	std::vector<Line> All(static_cast<size_t>(Count));
	constexpr int Ways[4] = { -1, 3, 10, 30 };
	Share(Count*12,[&](int J) { const int N = J/12, W = J%12/3, S = J%3; const Match G = Run(TrialOn(N),Bot,8119u+unsigned(S)*77u+unsigned(N),{},Ways[W]); All[size_t(N)].Time[W][S] = G.TrialTime(); All[size_t(N)].Won[W][S] = G.State == Phase::Won; });
	double Ratio[4] = {}; int Wins[4] = {}, Medals[4][4] = {};
	for (int N = 0; N < Count; ++N)
	{
		const Contest C = TrialOn(N);
		const float Q = Quickest(C);
		std::printf("%3d %-16s %-15s quickest %3.0f  ",N,Islands[C.Map].Name,Cast[C.Driver].Name,Q);
		for (int W = 0; W < 4; ++W)
		{
			float Best = 1e9f; int Won = 0;
			for (int S = 0; S < 3; ++S) { const bool bWon = All[size_t(N)].Won[W][S]; ++Medals[W][bWon ? int(MedalFor(C,All[size_t(N)].Time[W][S])) : 0]; if (bWon) { ++Won; Best = std::min(Best,All[size_t(N)].Time[W][S]); Ratio[W] += All[size_t(N)].Time[W][S]/Q; } }
			Wins[W] += Won;
			if (Won) std::printf("  %d/3 %.2f",Won,Best/Q); else std::printf("  0/3  -  ");
		}
		std::puts("");
	}
	for (int W = 0; W < 4; ++W) std::printf("calls the next wave with %2d left: wins %3d%%, %.2f times the quickest on average, none %d bronze %d silver %d gold %d\n",Ways[W],Wins[W]*100/(Count*3),Ratio[W]/std::max(1,Wins[W]),Medals[W][0],Medals[W][1],Medals[W][2],Medals[W][3]);
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "giants") { GiantTable(argc > 2 ? std::atoi(argv[2]) : 200,argc > 3 ? std::atoi(argv[3]) : 1,argc > 4 && std::atoi(argv[4]),argc > 5 ? std::atoi(argv[5]) : -1); return 0; }
	if (Mode == "tune") { TuneGiants(argc > 2 ? std::atoi(argv[2]) : 60,argc > 3 ? std::atoi(argv[3]) : 1,argc > 4 ? std::atoi(argv[4]) : 3,argc > 5 ? std::atoi(argv[5]) : 50); return 0; }
	if (Mode == "trials") { Trials(argc > 2 ? std::atoi(argv[2]) : 26,argc > 3 ? std::atoi(argv[3]) : 1); return 0; }
	return 0;
}
