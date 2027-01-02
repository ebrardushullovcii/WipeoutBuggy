// The boss of the week and the time trials: rule checks, and how far the robots of play.cpp get.
//   weekly                         the checks, a few seconds
//   weekly giants [games] [bot] [large]     every boss: how many get past each tier (200 games over as many weeks)
//   weekly teams [games] [bot] [tier]    six random towers each: how much every tower helps, and how far each gets alone
//   weekly tune [games] [bot] [tier] [aim]  finds GiantOwn, so that the bosses are about as hard as each other
//   weekly trials [games] [bot]    every trial of half a year: times, and who gets which medal
#include <bit>
#define main PlayMain
#include "play.cpp"
#undef main

namespace
{
	/** Plays one event to its end. Hurry says how many may still be on the road when the next wave is called, or -1 for never. */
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

/** Six kinds of towers out of fifteen, picked by chance, and how far that got. So nobody needs one certain tower, and none of them is enough alone. */
static void Teams(int Games, int Bot, int Tier)
{
	std::vector<unsigned> Got(static_cast<size_t>(Games)); std::vector<char> Won(static_cast<size_t>(Games));
	Share(Games,[&](int J)
	{
		std::mt19937 Dice(77u+unsigned(J));
		unsigned Team = 0;
		while (std::popcount(Team) < 6) Team |= 1u << Dice()%Kinds;
		Got[size_t(J)] = Team;
		Won[size_t(J)] = Run(GiantOn(J),Bot,8119u+unsigned(J),{},-1,-1,-1,((1u << Kinds)-1) & ~Team).Fair.Beaten >= Tier;
	});
	int All = 0; for (char W : Won) All += W;
	std::printf("six random towers, past tier %d: %d%%\n",Tier,All*100/Games);
	for (int K = 0; K < Kinds; ++K)
	{
		int With = 0, WithWon = 0, Not = 0, NotWon = 0;
		for (int J = 0; J < Games; ++J) if (Got[size_t(J)] >> K & 1) { ++With; WithWon += Won[size_t(J)]; } else { ++Not; NotWon += Won[size_t(J)]; }
		std::printf("%-20s with %3d%%  without %3d%%\n",Kits[K].Name,WithWon*100/std::max(With,1),NotWon*100/std::max(Not,1));
	}
	constexpr int Each = 10;
	std::vector<std::atomic<int>> Past(Kinds*GiantTiers);
	Share(Kinds*Each,[&](int J) { const int K = J/Each; const Match G = Run(GiantOn(J%Each),Bot,9119u+unsigned(J),{},-1,-1,-1,((1u << Kinds)-1) & ~(1u << K)); for (int T = 0; T < G.Fair.Beaten; ++T) ++Past[size_t(K*GiantTiers+T)]; });
	for (int K = 0; K < Kinds; ++K) { std::printf("only %-20s past tier",Kits[K].Name); for (int T = 0; T < GiantTiers; ++T) std::printf("  %d: %3d%%",T+1,Past[size_t(K*GiantTiers+T)]*100/Each); std::puts(""); }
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

/** What has to be true of both events, whoever plays. */
static void Checks()
{
	// The calendar: Monday is day 0, also before it.
	CHECK(WeekOf(0) == 0 && WeekOf(6) == 0 && WeekOf(7) == 1 && WeekOf(-1) == -1 && WeekOf(-7) == -1 && WeekOf(-8) == -2);
	CHECK(TrialOf(0) == 0 && TrialOf(3) == 0 && TrialOf(4) == 1 && TrialOf(6) == 1 && TrialOf(7) == 2);
	for (int D = -20; D < 400; ++D)
	{
		CHECK(WeekOf(D+GiantDays(D)) == WeekOf(D)+1 && WeekOf(D+GiantDays(D)-1) == WeekOf(D));
		CHECK(TrialOf(D+TrialDays(D)) == TrialOf(D)+1 && TrialOf(D+TrialDays(D)-1) == TrialOf(D));
	}
	// Ten weeks bring ten bosses, and nothing comes back too soon.
	for (int W = -5; W < 300; ++W)
	{
		unsigned Seen = 0;
		for (int I = 0; I < Giants; ++I) Seen |= 1u << (GiantOn(W+I).Boss-Van);
		CHECK(Seen == (1u << Giants)-1);
		const Contest C = GiantOn(W);
		CHECK(C.Map != GiantOn(W+1).Map && Islands[C.Map].Roads.size() == 1 && C.Map != Throne);
		CHECK(int(C.Waves->size()) == GiantWaves);
		for (int I = 1; I <= GiantWaves; ++I)
		{
			int Bosses = 0; const Set& S = (*C.Waves)[size_t(I-1)];
			for (const Group& G : S.Groups) { CHECK(G.Count > 0); if (G.Type >= Van) Bosses += G.Count; }
			CHECK(Bosses == (I % GiantEvery == 0 ? 1 : 0) && S.Count > 0 && !S.Coming.empty());
		}
	}
	for (int N = -5; N < 400; ++N)
	{
		const Contest C = TrialOn(N);
		CHECK(Kinds-std::popcount(C.Banned) == TrialKinds && (C.Banned >> Bank & 1) && C.Driver >= 0 && C.Driver < Heroes && C.Map != Throne);
		CHECK(C.Map != TrialOn(N+1).Map && C.Driver != TrialOn(N+1).Driver);
		const auto Can = [&C](std::initializer_list<int> Any) { for (const int K : Any) if (!(C.Banned >> K & 1)) return true; return false; };
		CHECK(Can({ Fan, Light, Zap }) && Can({ Cannon, Zap, Whirlpool, Ramp }));
		CHECK(MedalTime(C,Medal::Gold) < MedalTime(C,Medal::Silver) && Quickest(C) > 60);
		CHECK(MedalFor(C,MedalTime(C,Medal::Gold)) == Medal::Gold && MedalFor(C,MedalTime(C,Medal::Gold)+1) == Medal::Silver && MedalFor(C,1.e5f) == Medal::Bronze && MedalFor(C,0) == Medal::None);
	}
	// The same date is the same game, and the same player gets just as far.
	{
		const Match A = Run(GiantOn(3),0,5), B = Run(GiantOn(3),0,5);
		CHECK(A.Fair.Beaten == B.Fair.Beaten && A.Fair.Clock == B.Fair.Clock && A.Popped == B.Popped && A.Coins == B.Coins && A.Life == B.Life);
	}
	for (int B = 0; B < Giants; ++B)
	{
		// Nobody defends: he drinks, comes round with what he has, drinks more each time, and the tank is empty in the end.
		int W = 0; while (GiantOn(W).Boss != Van+B) ++W;
		Match G; G.Begin(GiantOn(W).Map,1,0,1); G.Enter(GiantOn(W));
		CHECK(G.Life == GiantLives && G.Last() == GiantWaves && !G.CanHurry());
		G.Wave = GiantEvery-1;
		CHECK(G.Send());
		int Laps = 0, Life = G.Life, Least = 0;
		for (int F = 0; F < 30*900 && !G.Finished(); ++F)
		{
			const int Had = G.Fair.Laps;
			for (Unit& U : G.Pack) if (!U.Titan) U.Health = U.Lost = 0; // only he counts here
			G.Advance(1./30.);
			if (G.Fair.Laps > Had) { ++Laps; CHECK(G.Fair.Sip >= Least && G.Fair.Sip > 0); Least = G.Fair.Sip; CHECK(G.Life < Life); }
			Life = G.Life;
			CHECK(G.Wave < 2*GiantEvery);
		}
		CHECK(G.State == Phase::Lost && Laps >= 2 && G.Fair.Beaten == 0 && GiantMark(G.Fair) < .35f); // the island itself may help a little

		// Beaten bit by bit: each ring bursts once and in order, whatever he does. Then he's gone, the tier counts, and it pays.
		G.Begin(GiantOn(W).Map,1,0,1); G.Enter(GiantOn(W)); G.Wave = GiantEvery-1; G.Send();
		G.Tune.Invincible = true;
		int Rings = 0, Coins = 0; float Mark = 0;
		for (int F = 0; F < 30*300 && !G.Fair.Beaten; ++F)
		{
			for (Unit& U : G.Pack) if (U.Titan)
			{
				CHECK(U.Stage == Rings || U.Stage == Rings+1); Rings = U.Stage;
				CHECK(U.Max > 1000 && U.Titan == 1);
				if (F > 90 && F % 15 == 0) U.Health -= U.Max*.01f;
			}
			Coins = G.Coins; G.Advance(1./30.);
			CHECK(GiantMark(G.Fair) + .0001f >= Mark); Mark = GiantMark(G.Fair);
		}
		CHECK(Rings == GiantRings && G.Fair.Beaten == 1 && G.Fair.Id == 0 && G.Coins >= Coins && GiantMark(G.Fair) == 1);
	}
	// The clock only runs during a wave. The next one comes early only when all of the last are out, and a lost life costs seconds.
	{
		const Contest C = TrialOn(2);
		Match G; G.Begin(C.Map,1,0,C.Seed); G.Enter(C);
		CHECK(G.Life == TrialLives && G.Coins == TrialCoins && !G.Hurry());
		G.Advance(20); CHECK(G.Fair.Clock == 0);
		CHECK(G.Send() && !G.CanHurry() && !G.Hurry());
		int F = 0; for (; F < 30*300 && !G.CanHurry(); ++F) G.Advance(1./30.);
		CHECK(G.CanHurry() && G.Wave == 1 && G.Hurry() && !G.Hurry());
		G.Advance(.2); CHECK(G.Wave == 2 && G.Fair.Splits.size() == 2 && G.Fair.Splits[1] > 5);
		const float Clock = G.Fair.Clock; G.Book.Leaked += 2; CHECK(std::abs(G.TrialTime()-Clock-TrialFine*float(G.Book.Leaked)) < .01f);
	}
	// A usual game knows nothing of all this.
	{
		Match G; G.Begin(0,1); CHECK(!G.Fair.On() && !G.CanHurry() && G.Last() == WavesOn(0,1) && &G.Ordered(7) == &WaveAt(7,0));
	}
	std::puts("good: the boss of the week and the time trials");
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "giants") { GiantTable(argc > 2 ? std::atoi(argv[2]) : 200,argc > 3 ? std::atoi(argv[3]) : 1,argc > 4 && std::atoi(argv[4]),argc > 5 ? std::atoi(argv[5]) : -1); return 0; }
	if (Mode == "tune") { TuneGiants(argc > 2 ? std::atoi(argv[2]) : 60,argc > 3 ? std::atoi(argv[3]) : 1,argc > 4 ? std::atoi(argv[4]) : 3,argc > 5 ? std::atoi(argv[5]) : 50); return 0; }
	if (Mode == "trials") { Trials(argc > 2 ? std::atoi(argv[2]) : 26,argc > 3 ? std::atoi(argv[3]) : 1); return 0; }
	if (Mode == "teams") { Teams(argc > 2 ? std::atoi(argv[2]) : 200,argc > 3 ? std::atoi(argv[3]) : 1,argc > 4 ? std::atoi(argv[4]) : 3); return 0; }
	Checks();
	return 0;
}
