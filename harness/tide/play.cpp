// Standalone harness for the overhead mode. Build with the game's TideDefense, TideTowers, TideRiders and TideIslands.cpp, no Unreal headers needed.
#include "TideCareer.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <map>
#include <random>
#include <string>
#include <thread>
#include <atomic>

namespace
{
	using namespace Tide;
	/** The best of a few random places: near as much road as it gets, on whichever road has the least cover so far. */
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials, float Reach)
	{
		std::vector<float> Need;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1;
			for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos,R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best;
		float Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (size_t I = 0; I < Need.size(); ++I)
				for (float S = 0; S < Game.Roads[I].Length; S += 30) if (Distance(P,Game.Roads[I].At(S)) < Reach*.95f) Score += Need[I];
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}
	/** How far the riders of one wave came, as a share of their road: the one who came furthest, and all of them on average. */
	struct Went { int Wave = 0, Towers = 0, Life = 0; float Front = 0, Middle = 0; };
	/** What a player has to do or may not do, to see what one thing is worth. */
	struct Duty
	{
		int Must = -1, Side = -1, Never = -1, Star = -1; // One more of this tower, always along this path. None of that one. This hero.
		int Pair = -1; bool bFuse = true, bGnome = false; // Both towers of this recipe side by side, merged or left as they are.
	};
	/** Four players. 0 builds anywhere and upgrades anything. 1 looks for good places and sticks to a path. 2 also mixes its towers, finishes paths, merges and sets off abilities when it pays. 3 plays like 2, but only ever has four towers beside the first quarter of the road. */
	struct Player
	{
		Match& Game;
		int Skill;
		std::mt19937 Dice;
		unsigned Hero;
		std::vector<int> Path = {}; // The one each tower is to finish, by Id.
		int Cap = 0, Same = -1, Row = -1; // For counting: so many towers at most, only this one, and only this path of it.
		Duty Do = {};
		Point Place(float Reach)
		{
			if (const int At = int(Game.Towers.size()) - 1; Do.Pair >= 0 && At == 5)
			{
				// Close enough to its partner to merge.
				Point Best = Spot(Game,Dice,70,Reach); float Top = -1;
				for (int N = 0; N < 300; ++N)
				{
					const Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
					if (Distance(P,Game.Towers.back().Pos) > 265 || Game.Ground(P) != Site::Clear) continue;
					float Score = 0;
					for (const Trail& R : Game.Roads) for (float S = 0; S < R.Length; S += 30) Score += Distance(P,R.At(S)) < Reach*.95f;
					if (Score > Top) { Top = Score; Best = P; }
				}
				return Best;
			}
			if (Skill != 3) return Spot(Game,Dice,Skill == 0 ? 6 : Skill == 1 ? 24 : 70,Reach);
			const Trail& R = Game.Roads[Game.Towers.size() % Game.Roads.size()];
			Point Best; float Top = -1;
			for (int N = 0; N < 300; ++N)
			{
				const Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
				if (Game.Ground(P) != Site::Clear) continue;
				float Score = 0;
				for (float S = 0; S < R.Length*.25f; S += 30) Score += Distance(P,R.At(S)) < Reach*.95f;
				if (Score > Top) { Top = Score; Best = P; }
			}
			return Best;
		}
		int Main(const Structure& T)
		{
			while (Path.size() <= T.Id) Path.push_back(Row >= 0 ? Row : int(Dice()%2));
			if (Do.Side >= 0 && T.Type == Do.Must) return Do.Side;
			return Path[T.Id];
		}
		int Choose()
		{
			if (Same >= 0) return Same;
			const int Count = int(Game.Towers.size());
			// Water and lightning first: they hit everything. A lighthouse soon, for whoever hides.
			const int First[] = { Cannon, Zap, Ice, Light };
			// The driver is one of the towers, so the first four are the second to the fifth.
			if (const int Own = Count - 1; Do.Must >= 0 && Own == 4) return Do.Must;
			else if (Do.Pair >= 0 && (Own == 4 || Own == 5)) return Own == 4 ? Recipes[Do.Pair].A : Recipes[Do.Pair].B;
			if ((Skill >= 2 ? Count < 4 : Count < 2) && First[Count] != Do.Never) return First[Count];
			for (int I = 0; I < 9; ++I)
			{
				const int Type = int(Dice()%Kinds);
				if (Type == Do.Never) continue;
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(Type);
				if (Alike >= (Skill >= 2 && (Type == Bank || Type == Volume) ? 1 : 2) || (Type == Bank && (Skill < 2 || Game.Wave > Game.Last()/2)) || (Type == Volume && Count < 5)) continue;
				return Type;
			}
			return Do.Never == Cannon ? Zap : Cannon;
		}
		bool Fuses(int A, int B) const
		{
			const int M = Game.RecipeFor(A,B);
			if (M < 0) return false;
			if (Do.Must >= 0 && (Recipes[M].A == Do.Must || Recipes[M].B == Do.Must)) return false;
			if (Do.Pair < 0) return true;
			const auto Ours = [this](int Type) { return Type == Recipes[Do.Pair].A || Type == Recipes[Do.Pair].B; };
			return M == Do.Pair ? Do.bFuse : !Ours(Recipes[M].A) && !Ours(Recipes[M].B);
		}
		void Shop()
		{
			const int Most = Cap ? std::min(Cap,Skill == 3 ? Cap : 4 + Game.Wave / 4) + (Game.Hired() >= 0 ? 1 : 0) : Skill == 3 ? 4 : 4 + Game.Wave / (Skill == 2 ? 4 : 3);
			for (int I = 0; I < 90; ++I)
			{
				const int Count = int(Game.Towers.size());
				// Everybody comes with a driver. The first bot leaves the car where it is.
				if (Skill < 3 && !(Cap && Same >= 0) && Game.Hired() < 0)
				{
					const int Star = Do.Star >= 0 ? Do.Star : int(Hero % Heroes);
					if (Game.Hire(Star,Skill ? Place(Cast[Star].Reach) : Game.Door()) < 0) return;
					continue;
				}
				if (Count < Most)
				{
					const int Type = Choose();
					if (!Game.Afford(Kits[Type].Cost)) return;
					if (Game.Build(Type,Place(Kits[Type].Reach)) < 0) return;
					continue;
				}
				if (Skill == 2 && Game.Afford(MergeCost + 400))
				{
					bool bMade = false;
					for (int A = 0; A < Count && !bMade; ++A) for (int B = 0; B < Count && !bMade; ++B) bMade = Fuses(A,B) && Game.Fuse(A,B) >= 0;
					if (bMade) continue;
				}
				int Best = -1, Way = 0, Low = 1<<30;
				if (Skill == 0)
				{
					Best = int(Dice()%Count); Way = int(Dice()%2);
					const Offer O = Game.Towers[Best].Next(Way);
					if (O.Locked || !O.Price) continue;
				}
				else for (int J = 0; J < Count; ++J) for (int P = 0; P < 2; ++P)
				{
					const Structure& T = Game.Towers[J];
					const Offer O = T.Next(P);
					if (O.Locked || !O.Price) continue;
					if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
					// The careful one waits for the cheapest next step, whoever it belongs to. The other buys what it can.
					const int Rank = Skill >= 2 ? O.Price : O.Price + int(Dice()%300);
					if (Rank < Low) { Low = Rank; Best = J; Way = P; }
				}
				if (Best < 0) return;
				if (!Game.Afford(Game.Towers[Best].Next(Way).Price)) return;
				if (!Game.Upgrade(Best,Way)) return;
			}
		}
		void Act()
		{
			if (Skill == 0) return;
			if (Game.Pack.size() >= 8 && Game.Charge == 30) Game.Ring();
			// The best bot drives at whoever has come farthest, and turns round once it's through.
			if (const int H = Game.Hired(); Skill == 2 && H >= 0 && !Game.Towers[H].bDrives)
			{
				const Unit* First = nullptr;
				for (const Unit& U : Game.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
				if (First) { const Point To = First->Pos, From = Game.Towers[H].Pos; const float D = std::max(1.f,Distance(To,From)); if (!Game.Go(To + (To-From)*(80/D))) Game.Go(To); }
			}
			for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
			{
				const Structure& T = Game.Towers[I];
				if (!Game.Ability(I,Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
				int Close = 0;
				for (const Unit& U : Game.Pack) if (Distance(U.Pos,T.Pos) < std::max(200.f,std::min(400.f,T.Reach()))) Close += U.Boss() ? 6 : 1;
				if (Close >= (Skill >= 2 ? 5 : 1)) Game.Use(I,Slot);
			}
		}
	};
	Match Play(int Map, int Skill, int Difficulty, unsigned Seed, const Rules& Tune, std::vector<Went>* Ways = nullptr, int Until = 0, int Cap = 0, int Same = -1, int Row = -1, const Duty& Do = {})
	{
		Match Game;
		Game.Tune = Tune;
		Game.Begin(Map, Difficulty, 0, Seed);
		Player P{ Game, Skill, std::mt19937(Seed), Seed };
		P.Cap = Cap; P.Same = Same; P.Row = Row; P.Do = Do;
		if (Do.bGnome) for (const float Off : { 90.f, -90.f, 120.f, -120.f }) for (float S = Game.Road.Length*.6f; S > 200 && Game.Gnome.Is != Angler::Sitting; S -= 20) Game.Seat(Game.Road.At(S) + Game.Road.Side(S)*Off);
		while (!Game.Finished() && (!Until || Game.Wave < Until))
		{
			P.Shop();
			if (Game.Choosing())
			{
				// The two simple ones take what comes, the one who plans what helps towers most. TIDE_PRIZE makes everybody take one kind first, or none with -1.
				static const char* Only = std::getenv("TIDE_PRIZE");
				constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
				int At = Game.Wave/PrizeEvery % 3;
				if (Only) { Game.Three[0] = std::atoi(Only); At = 0; if (Game.Three[0] < 0 || Game.Won(Prize(Game.Three[0]))) At = -1; }
				else if (Skill == 2) for (const Prize B : Best) { const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1; if (I >= 0) { At = I; break; } }
				if (At >= 0) Game.Take(At); else for (int& I : Game.Three) I = -1;
			}
			const bool bSent = Game.Send();
			assert(bSent); (void)bSent;
			int Frames = 0;
			std::map<unsigned, float> Far; // By Id: the furthest share of the road anybody got to.
			while (Game.State == Phase::Running)
			{
				if (++Frames % 15 == 0) P.Act();
				Game.Advance(1./30.);
				if (Ways && Frames % 6 == 0) for (const Unit& U : Game.Pack) if (!U.Is(Stays)) { float& F = Far[U.Id]; F = std::max(F,U.Along / Game.Roads[U.Way].Length); }
				if (Frames > 30*400) { std::printf("stuck: island %d wave %d of %d, sent %d\n",Map,Game.Wave,Game.Total(),Game.Sent); for (const Unit& U : Game.Pack) std::printf("  %s along %.0f health %.0f of %.0f age %.0f down %.1f under %.1f side %.1f held %.1f stuck %.0f stage %d throws %d\n",Visitors[U.Type].Name,U.Along,U.Health,U.Max,U.Age,U.Down,U.Under,U.Side,U.Held,U.Stuck,U.Stage,U.Throws); std::fflush(stdout); std::abort(); }
			}
			if (Ways && !Far.empty())
			{
				Went W{ Game.Wave, int(Game.Towers.size()), Game.Life };
				for (const auto& F : Far) { W.Front = std::max(W.Front,F.second); W.Middle += F.second / float(Far.size()); }
				Ways->push_back(W);
			}
		}
		return Game;
	}
	void Check()
	{
		Match G;
		G.Begin(0,1);
		const int Wallet = G.Coins;
		assert(G.Build(Cannon,G.Road.At(230)) == -1 && G.Coins == Wallet);
		assert(G.Build(Cannon,{ 462,350 }) == 0 && G.Build(Zap,{ 618,350 }) == 1);
		assert(G.Build(Ice,{ 462,350 }) < 0 && G.Fuse(0,1) < 0);
		assert(G.Send() && !G.Send());
		G.Advance(1.0);
		assert(G.Pack.size() == 1 && G.Pack[0].Along > 80);
		Match Copy = G;
		G.Advance(5.);
		for (int I=0; I<300; ++I) Copy.Advance(1./60.);
		assert(Copy.Pack.size() == G.Pack.size() && Copy.Coins == G.Coins && Copy.Pack[0].Along == G.Pack[0].Along);
		G.Coins = 10000;
		for (int I = 0; I < MergeNeeds; ++I) assert(G.Upgrade(0,0) && G.Upgrade(1,1));
		assert(G.Fuse(1,0) == 0);
		assert(G.Towers[0].Merge == 2 && G.Towers[0].A == MergeNeeds && G.Towers[0].Mate.B == MergeNeeds);
		for (int I = MergeNeeds; I < Steps; ++I) assert(G.Upgrade(0,0) && G.Upgrade(0,1));
		assert(!G.Upgrade(0,0) && !G.Upgrade(0,1));
		assert(G.Sell(0) && !G.Sell(0));
		while (!G.Finished()) { if (G.State == Phase::Ready) G.Send(); G.Advance(1); }
		assert(G.State == Phase::Lost && G.Life == 0);
		for (int I = 0; I < Merges; ++I)
		{
			G.Begin(0,1); G.Coins = 5000;
			assert(G.Build(Recipes[I].A,{ 462,350 }) == 0 && G.Build(Recipes[I].B,{ 618,350 }) == 1);
			for (int J = 0; J < MergeNeeds; ++J) assert(G.Upgrade(0,0) && G.Upgrade(1,1));
			assert(G.Fuse(0,1) == 0 && G.Towers[0].Merge == I);
		}
	}
}
// play [games] [health] [damage] [income] [island, -1 for all] [bot, -1 for all] [level]   wins of every island, level and bot
// play waves                                            how strong each wave is, beside the XP earned until then
// play spots                                            how much room each island has
// play reach [games] [island, -1 for all] [bot]         how far each wave comes along the road
// play few [games]                                      how often so many towers win, by island and level: at the entrance, then anywhere
// play same [games] [level]                             how often only one kind of tower wins, by its paths
// play tune [games] [island, -1 for all] [wins]         how much health the riders of an island should have, so that the middle bot wins so often on Medium (60)
// play scene <island> <level> <wave> <seconds> <seed> [lanes]   where everybody stands then, for harness/tide/draw.py
int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "spots")
	{
		for (int M = 0; M < Maps; ++M)
		{
			Match G; G.Begin(M,1);
			float Long = 0, Short = 1.e9f;
			for (const Trail& R : G.Roads) { Long = std::max(Long,R.Length); Short = std::min(Short,R.Length); }
			int Open = 0; float Best = 0;
			for (float X = 130; X < 1354; X += 12) for (float Y = 180; Y < 914; Y += 12) if (G.Ground({X,Y}) == Site::Clear)
			{
				++Open; float C = 0;
				for (const Trail& R : G.Roads) for (float S = 0; S < R.Length; S += 10) C += Distance({X,Y},R.At(S)) < 213 ? 10 : 0;
				Best = std::max(Best,C);
			}
			// Fill it up greedily to count how many towers really fit.
			int Fit = 0;
			for (float Y = 180; Y < 914; Y += 6) for (float X = 130; X < 1354; X += 6) if (G.Ground({X,Y}) == Site::Clear) { G.Towers.emplace_back(); G.Towers.back().Pos = { X, Y }; ++Fit; }
			std::printf("%-16s roads %d  length %4.0f-%4.0f  seconds %4.1f  open %4.1f%%  fit %2d  best cannon sees %4.0f\n",Islands[M].Name,int(G.Roads.size()),Short,Long,Short/93/Islands[M].Pace,Open*144/9000.f,Fit,Best);
		}
		return 0;
	}
	if (Mode == "tune")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 48, Only = argc > 3 ? std::atoi(argv[3]) : -1, Want = argc > 4 ? std::atoi(argv[4]) : 60;
		for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
		{
			float Low = .7f, High = 1.8f;
			for (int Step = 0; Step < 5; ++Step)
			{
				Rules Tune; Tune.Health = std::sqrt(Low*High);
				int Won = 0; for (int I = 0; I < Runs; ++I) Won += Play(M,1,1,90210+I,Tune).State == Phase::Won;
				(Won*100 > Want*Runs ? Low : High) = Tune.Health;
			}
			std::printf("%-16s health %.2f\n",Islands[M].Name,Islands[M].Health*std::sqrt(Low*High)); std::fflush(stdout);
		}
		return 0;
	}
	if (Mode == "waves")
	{
		int Earned = Grades[1].Coins;
		for (int W = 1; W <= Written + 20; ++W)
		{
			const Set& S = WaveAt(W,0);
			float Raw = 0, All = 0, Bosses = 0, Ends = 0; int Pay = 62 + W*5;
			for (const Group& G : S.Groups)
			{
				const float H = Visitors[G.Type].Health * G.Count;
				Raw += H; All += H * Growth(W,G.Type >= Van);
				if (G.Type >= Van) Bosses += H * Growth(W,true);
				Pay += Visitors[G.Type].Bounty * G.Count;
				Ends = std::max(Ends,G.At + G.Gap*(G.Count-1));
			}
			std::printf("%2d %-26s riders %3d  over %4.1fs  health %7.0f  bosses %6.0f  per second %6.0f  had %5d XP  health per XP %5.2f\n",W,S.Name,S.Count,Ends,All,Bosses,All/(Ends+15),Earned,All/Earned);
			Earned += Pay;
		}
		return 0;
	}
	if (Mode == "album")
	{
		// album ISLAND LEVEL SEED WAVE...: one game of the best bot, and everything that stands on the island before each of these waves. The real game puts it there with -MenuTest=tideshow -TidePart=6 -TideGame=FILE.
		for (int I = 5; I < argc; ++I)
		{
			const int W = std::atoi(argv[I]);
			const Match G = Play(std::atoi(argv[2]),2,std::atoi(argv[3]),unsigned(std::atoi(argv[4])),Rules(),nullptr,W-1);
			std::printf("wave %d %d %d %d\n",G.Wave+1,G.Life,G.Coins,int(G.State));
			for (const Structure& T : G.Towers) std::printf("tower %.0f %.0f %d %d %d %d %d %d %d %d %d\n",T.Pos.X,T.Pos.Y,T.Type,T.A,T.B,T.Merge,T.Mate.Type,T.Mate.A,T.Mate.B,T.Star >= 0 ? T.Role : -1,T.Level);
		}
		return 0;
	}
	if (Mode == "scene")
	{
		const int M = std::atoi(argv[2]), L = std::atoi(argv[3]), W = std::atoi(argv[4]);
		Rules Safe; Safe.Invincible = true;
		const float Lanes = argc > 7 ? float(std::atof(argv[7])) : 1.f;
		Match G = Play(M,2,L,unsigned(std::atoi(argv[6])),Safe,nullptr,W-1);
		if (G.State == Phase::Won) G.State = Phase::Ready;
		G.Send(); G.Advance(std::atof(argv[5]));
		for (const Trail& R : G.Roads) { std::printf("road"); for (Point P : R.Nodes) std::printf(" %.1f %.1f",P.X,P.Y); std::puts(""); }
		for (const Pool& P : Islands[M].Pools) std::printf("pool %.1f %.1f %.1f\n",P.At.X,P.At.Y,P.Radius);
		for (const Strip& S : Islands[M].Land) std::printf("land %.1f %.1f %.1f %.1f %.1f\n",S.A.X,S.A.Y,S.B.X,S.B.Y,S.Radius);
		for (const auto& T : G.Towers) std::printf("tower %.1f %.1f %s %d %d %s\n",T.Pos.X,T.Pos.Y,Kits[T.Type].Art,T.A,T.B,T.Merge < 0 ? "-" : Recipes[T.Merge].Art);
		for (auto& U : G.Pack) U.Pos = U.Pos + G.Roads[U.Way].Side(U.Along) * (U.Lane * (Lanes-1));
		for (const auto& U : G.Pack) std::printf("rider %.1f %.1f %s %.3f %.0f\n",U.Pos.X,U.Pos.Y,Visitors[U.Type].Art,U.Health/U.Max,Width(U.Type));
		const Look& K = Islands[M].Paint;
		std::printf("look %u %u %u %u %u %d\nname %s\n",K.Sea,K.Shore,K.Sand,K.Lawn,K.Dirt,int(K.Grows),Islands[M].Name);
		return 0;
	}
	if (Mode == "few" || Mode == "same")
	{
		const bool bFew = Mode == "few"; const int Runs = argc > 2 ? std::atoi(argv[2]) : 12, Hard = argc > 3 ? std::atoi(argv[3]) : 1;
		struct Try { int Map, Level, Skill, Cap, Same, Row, Won = 0; float Waves = 0; };
		std::vector<Try> All;
		if (bFew) { for (int L = 0; L < Levels; ++L) for (int M = 0; M < Maps; ++M) { for (int C : { 4, 6 }) All.push_back({ M,L,3,C,-1,-1 }); for (int C : { 2, 3, 4, 5, 6, 8, 10 }) All.push_back({ M,L,2,C,-1,-1 }); } }
		else for (int T = 0; T < Kinds; ++T) for (int R = 0; R < 2; ++R) for (int M = 0; M < Maps; ++M) All.push_back({ M,Hard,2,99,T,R });
		WaveAt(1,0);
		std::vector<std::pair<bool,int>> Ends(All.size()*size_t(Runs));
		std::atomic<int> Job{0}; std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&] { for (int J; (J = Job++) < int(Ends.size());) { const Try& T = All[size_t(J/Runs)]; const Match G = Play(T.Map,T.Skill,T.Level,8119+J%Runs,Rules(),nullptr,0,T.Cap,T.Same,T.Row); Ends[size_t(J)] = { G.State == Phase::Won, G.Wave }; } });
		for (auto& T : Crew) T.join();
		for (size_t J = 0; J < Ends.size(); ++J) { All[J/size_t(Runs)].Won += Ends[J].first; All[J/size_t(Runs)].Waves += float(Ends[J].second)/float(Runs); }
		const int Row = bFew ? 9 : Maps*2;
		if (bFew) std::puts("Games won of 100. At the entrance with 4 and 6 towers, then anywhere with 2, 3, 4, 5, 6, 8 and 10, and a hero beside them");
		std::vector<float> Sum(size_t(Row), 0.f);
		for (size_t J = 0; J < All.size(); J += size_t(Row))
		{
			if (bFew) std::printf("%d %-16s",All[J].Level,Islands[All[J].Map].Name); else std::printf("%-16s",Kits[All[J].Same].Name);
			if (bFew) for (int I = 0; I < Row; ++I) { std::printf(" %4d%s",100*All[J+I].Won/Runs,I == 1 ? "  |" : ""); Sum[I] += 100.f*All[J+I].Won/float(Runs*Maps); }
			else for (int R = 0; R < 2; ++R) { float W = 0, F = 0; for (int M = 0; M < Maps; ++M) { W += 100.f*All[J+R*Maps+M].Won/float(Runs*Maps); F += All[J+R*Maps+M].Waves/float(Maps); } std::printf("   path %d: won %3.0f, to wave %4.1f",R,W,F); }
			std::puts("");
			if (bFew && All[J].Map == Maps-1) { std::printf("%d %-16s",All[J].Level,"All"); for (int I = 0; I < Row; ++I) { std::printf(" %4.0f%s",Sum[I],I == 1 ? "  |" : ""); Sum[I] = 0; } std::puts("\n"); }
		}
		return 0;
	}
	if (Mode == "worth")
	{
		// worth SEEDS LEVEL HEALTH [PART]: what each tower, path, merge and hero is worth. The same games again and again, each time with one thing that must or may not be built.
		// Health should bring the plain game close to half won: that's where a difference shows best.
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 68, Level = argc > 3 ? std::atoi(argv[3]) : 1;
		const float Health = argc > 4 ? float(std::atof(argv[4])) : 1.f;
		const std::string Part = argc > 5 ? argv[5] : "sides never pairs heroes gnome";
		constexpr int On[] = { 1, 4, 5 }; // A spiral, one that crosses itself, and two roads.
		struct Try { std::string Name; Duty Do; std::atomic<int> Won{0}, Waves{0}; Try(std::string N, Duty D) : Name(std::move(N)), Do(D) {} };
		std::deque<Try> All;
		const auto Has = [&Part](const char* What) { return Part.find(What) != std::string::npos; };
		All.emplace_back("plain", Duty());
		Duty D;
		if (Has("sides")) for (int K = 0; K < Kinds; ++K) for (int P = 0; P < 2; ++P) { D = {}; D.Must = K; D.Side = P; All.emplace_back(std::string("must ") + Kits[K].Name + " / " + (P ? Kits[K].Right : Kits[K].Left), D); }
		if (Has("never")) for (int K = 0; K < Kinds; ++K) { D = {}; D.Never = K; All.emplace_back(std::string("never ") + Kits[K].Name, D); }
		if (Has("pairs")) for (int K = 0; K < Merges; ++K) for (int P = 0; P < 2; ++P) { D = {}; D.Pair = K; D.bFuse = P == 0; All.emplace_back(std::string(P ? "apart " : "merged ") + Recipes[K].Name, D); }
		if (Has("heroes")) for (int K = 0; K < Heroes; ++K) { D = {}; D.Star = K; All.emplace_back(std::string("hero ") + Cast[K].Name, D); }
		if (Has("gnome")) { D = {}; D.bGnome = true; All.emplace_back("Gnorman", D); }
		// Any words after that take only what has one of them in its name, next to the plain game.
		std::vector<Try*> Use;
		for (Try& T : All) { bool bAsked = argc <= 6 || Use.empty(); for (int I = 6; I < argc; ++I) bAsked = bAsked || T.Name.find(argv[I]) != std::string::npos; if (bAsked) Use.push_back(&T); }
		Rules Tune; Tune.Health = Health;
		WaveAt(1,0);
		const int Each = Runs*3;
		std::atomic<int> Job{0};
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&]
		{
			for (int J; (J = Job++) < int(Use.size())*Each;)
			{
				Try& T = *Use[size_t(J/Each)]; const int I = J%Each;
				const Match G = Play(On[I%3],2,Level,unsigned(4001+I/3),Tune,nullptr,0,0,-1,-1,T.Do);
				T.Won += G.State == Phase::Won; T.Waves += (G.State == Phase::Won ? 1000 : (G.Wave-1)*1000/G.Last());
			}
		});
		for (auto& T : Crew) T.join();
		for (const Try* One : Use) { const Try& T = *One; std::printf("%-44s won %5.1f%%  way %5.1f%%   %+5.1f %+5.1f\n",T.Name.c_str(),T.Won*100./Each,T.Waves/10./Each,(T.Won-All[0].Won)*100./Each,(T.Waves-All[0].Waves)/10./Each); }
		return 0;
	}
	if (Mode == "reach")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 8, Only = argc > 3 ? std::atoi(argv[3]) : -1, Bot = argc > 4 ? std::atoi(argv[4]) : 2;
		WaveAt(1,0);
		std::vector<std::vector<Went>> All(size_t(Maps*Levels*Runs));
		std::atomic<int> Job{0};
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&]
		{
			for (int J; (J = Job++) < int(All.size());) if (const int M = J/Runs/Levels; Only < 0 || Only == M) Play(M,Bot,J/Runs%Levels,8119+J%Runs,Rules(),&All[size_t(J)]);
		});
		for (auto& T : Crew) T.join();
		std::puts("The furthest rider of a wave, as a share of the road. Then: waves stopped before a third, by three quarters, later, and with lives lost.");
		for (int L = 0; L < Levels; ++L) for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
		{
			std::vector<float> Sum(Written/5), Count(Written/5);
			float Early = 0, Good = 0, Late = 0, Hit = 0, Waves = 0, Middle = 0, Won = 0, Towers = 0;
			for (int R = 0; R < Runs; ++R)
			{
				int Life = Grades[L].Lives;
				const auto& Ways = All[size_t((M*Levels+L)*Runs+R)];
				for (const Went& W : Ways)
				{
					Sum[size_t(W.Wave-1)/5] += W.Front; ++Count[size_t(W.Wave-1)/5]; ++Waves; Middle += W.Middle;
					++(W.Life < Life ? Hit : W.Front < .333f ? Early : W.Front < .75f ? Good : Late); Life = W.Life;
				}
				Won += Ways.back().Wave == Grades[L].Waves && Ways.back().Life > 0; Towers += float(Ways.back().Towers);
			}
			std::printf("%d %-16s",L,Islands[M].Name);
			for (size_t I = 0; I < Sum.size(); ++I) if (int(I)*5 < Grades[L].Waves) std::printf(" %3.0f",Count[I] ? 100*Sum[I]/Count[I] : 0);
			std::printf("   early %2.0f good %2.0f late %2.0f hit %2.0f   on average %2.0f   won %3.0f   towers %4.1f\n",100*Early/Waves,100*Good/Waves,100*Late/Waves,100*Hit/Waves,100*Middle/Waves,100*Won/float(Runs),Towers/float(Runs));
		}
		return 0;
	}
	Check();
	const int Runs = argc > 1 ? std::max(1,std::atoi(argv[1])) : 12;
	Rules Tune;
	if (argc > 2) Tune.Health = float(std::atof(argv[2]));
	if (argc > 3) Tune.Damage = float(std::atof(argv[3]));
	if (argc > 4) Tune.Income = float(std::atof(argv[4]));
	if (std::getenv("TIDE_SHOP")) { Tune.Shop = Everything; Tune.Gifts = (1u << Souvenirs)-1; } // everything there is to earn
	const int Only = argc > 5 ? std::atoi(argv[5]) : -1;
	const int Bot = argc > 6 ? std::atoi(argv[6]) : -1, From = argc > 7 ? std::atoi(argv[7]) : 0, To = argc > 7 ? From : Levels-1;
	struct Cell { int Map, Level, Skill; std::vector<Match> Games; };
	std::vector<Cell> Cells;
	for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
		for (int L = From; L <= To; ++L) for (int S = Bot < 0 ? 0 : Bot; S <= (Bot < 0 ? 2 : Bot); ++S) Cells.push_back({ M, L, S, std::vector<Match>(Runs) });
	WaveAt(1,0);
	std::atomic<int> Job{0};
	std::vector<std::thread> Crew;
	for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&]
	{
		for (int J; (J = Job++) < int(Cells.size())*Runs;) { Cell& C = Cells[J/Runs]; C.Games[J%Runs] = Play(C.Map,C.Skill,C.Level,8119+J%Runs,Tune); }
	});
	for (auto& T : Crew) T.join();
	for (const Cell& C : Cells)
	{
		int Won = 0, Life = 0; std::vector<int> Lost(Written+42);
		double Minutes = 0, Clock = 0, Ram = 0, Box = 0, Most = 0, Rich = 0; int Done[JobsEach] = {};
		for (const Match& G : C.Games) { if (G.State == Phase::Won) ++Won; else ++Lost[G.Wave]; Life += G.Life; Minutes += G.Time/60; Clock += G.Book.Clock/60; Ram += G.Book.Rammed; Box += G.Book.Crates; Most += G.Book.Most; Rich += G.Book.Richest; for (int I = 0; I < JobsEach; ++I) Done[I] += Judge(Jobs[C.Map][I],G).Done; }
		std::printf("%-16s level %d  bot %d  wins %3d%%  lives %4.1f  minutes %4.1f  lost in",Islands[C.Map].Name,C.Level,C.Skill,Won*100/Runs,Life/double(Runs),Minutes/Runs);
		if (std::getenv("TIDE_JOBS"))
		{
			// What a game looks like that nobody plays for a job, to see which jobs take care and which come by themselves.
			std::printf("\n    clock %.1f  rammed %.0f  crates %.0f  towers %.1f  richest %.0f  jobs",Clock/Runs,Ram/Runs,Box/Runs,Most/Runs,Rich/Runs);
			for (int I = 0; I < JobsEach; ++I) std::printf("  %s %d%%",Jobs[C.Map][I].Name,Done[I]*100/Runs);
		}
		for (int W = 1; W < int(Lost.size()); ++W) if (Lost[W]) std::printf(" %d:%d",W,Lost[W]);
		std::puts("");
	}
}
