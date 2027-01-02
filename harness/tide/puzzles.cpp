// The solver of the puzzles: it plays every crew the XP can buy, so each puzzle is known to have an answer, and not many.
//   puzzles design <number, or all> [tries]   finds places, purse and health for what puzzle_specs.h asks, one file for each in DIR (harness/build/puzzles)
//   puzzles mend <number, or all>            keeps the places and finds health and XP again. Do this when the balance of the game has moved and `check` complains
//   puzzles write <TidePuzzleList.cpp>        puts them into the game, from easy to hard
//   puzzles prove [number]                    plays every crew of the puzzles in the game: crews tried, answers, the cheapest one, and that the obvious tries fail
//   puzzles check                             the cheapest answers still hold and the obvious tries still fail. A few seconds
//   puzzles speed                             how long one try takes
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/puzzles.cpp $(bash harness/tide/rules.sh) -o /tmp/puzzles
#include "puzzle_specs.h"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <random>
#include <sstream>
#include <thread>

namespace
{
	using Dice = std::mt19937;
	template<class F> void Spread(int Count, F&& Do)
	{
		std::atomic<int> Job{ 0 }; std::vector<std::thread> Crew;
		for (unsigned T = 0; T < std::max(1u,std::thread::hardware_concurrency()); ++T) Crew.emplace_back([&]{ for (int I; (I = Job.fetch_add(16)) < Count;) for (int J = I; J < std::min(I+16,Count); ++J) Do(J); });
		for (auto& T : Crew) T.join();
	}
	/** Lays a puzzle out once and then plays any number of answers on copies of it. */
	struct Table
	{
		const Puzzle& P; Match Empty;
		Table(const Puzzle& In, unsigned Seed = 77) : P(In) { Lay(Empty,P,Seed); }
		bool Holds(const Answer& A, float Health = 0) const
		{
			Match G = Empty;
			if (Health > 0) G.More.Health = Health;
			Stand(G,P,A);
			for (int W = 0; W < int(P.Waves.size()); ++W)
			{
				if (!G.Send()) return false;
				for (int T = 0; G.State == Phase::Running && T < 2400; ++T) { G.Advance(.1); G.Effects.clear(); }
				if (G.State != Phase::Ready && G.State != Phase::Won) return false;
			}
			return G.State == Phase::Won;
		}
	};
	struct Option { Post What; int Cost; };
	/** Every tower that could stand on one place for this much. */
	std::vector<Option> Options(const Puzzle& P, int Purse)
	{
		std::vector<Option> All;
		std::vector<std::vector<Post>> Arms(static_cast<size_t>(Kinds));
		for (int T = 0; T < Kinds; ++T) if (P.Kinds >> T & 1)
			for (int A = 0; A <= P.Roof; ++A) for (int B = 0; B <= P.Roof; ++B)
			{
				if (std::min(A,B) > SideSteps || StepsCost(T,A,B) > Purse) continue;
				Post O; O.Type = T; O.A = A; O.B = B;
				All.push_back({ O, O.Cost() });
				if (std::max(A,B) >= MergeNeeds) Arms[size_t(T)].push_back(O);
			}
		for (int M = 0; M < Merges; ++M) for (const Post& A : Arms[size_t(Recipes[M].A)]) for (const Post& B : Arms[size_t(Recipes[M].B)])
		{
			Post O = A; O.Merge = M; O.MateType = B.Type; O.MateA = B.A; O.MateB = B.B;
			if (O.Cost() <= Purse) All.push_back({ O, O.Cost() });
		}
		std::sort(All.begin(),All.end(),[](const Option& X, const Option& Y){ return X.Cost < Y.Cost; });
		return All;
	}
	/** Every crew, in the order of the places. Do gets the crew and what it costs. */
	void Each(const Puzzle& P, const std::vector<Option>& All, const std::function<void(const Answer&, int)>& Do)
	{
		Answer Now;
		const std::function<void(int,int)> Go = [&](int Pad, int Spent)
		{
			if (Pad == int(P.Pads.size())) { if (!Now.empty()) Do(Now,Spent); return; }
			Go(Pad+1,Spent);
			for (const Option& O : All)
			{
				if (Spent + O.Cost > P.Purse) break;
				Now.push_back(O.What); Now.back().Pad = Pad;
				Go(Pad+1,Spent+O.Cost);
				Now.pop_back();
			}
		};
		Go(0,0);
	}
	/** What a player in a hurry does: a bit of everything, everything into one, or the same thing everywhere. */
	std::vector<Answer> Obvious(const Puzzle& P)
	{
		std::vector<int> Have; for (int T = 0; T < Kinds; ++T) if (P.Kinds >> T & 1) Have.push_back(T);
		std::vector<Answer> All;
		const auto Spend = [&](Answer A, int Way)
		{
			// Whoever has the fewest steps gets the next one.
			for (bool bMore = true; bMore;)
			{
				bMore = false; Post* Least = nullptr;
				for (Post& O : A) { Post Next = O; ++(Way ? Next.B : Next.A); if ((Way ? Next.B : Next.A) <= P.Roof && CostOf(A) - O.Cost() + Next.Cost() <= P.Purse && (!Least || (Way ? O.B < Least->B : O.A < Least->A))) Least = &O; }
				if (Least) { ++(Way ? Least->B : Least->A); bMore = true; }
			}
			for (Post& O : A) for (int N = 0; N < SideSteps; ++N) { Post Next = O; ++(Way ? Next.A : Next.B); if (CostOf(A) - O.Cost() + Next.Cost() <= P.Purse) O = Next; }
			if (!A.empty()) All.push_back(A);
		};
		const auto Fill = [&](const std::function<int(int)>& Kind) { Answer A; for (int I = 0; I < int(P.Pads.size()); ++I) { Post O; O.Pad = I; O.Type = Kind(I); if (CostOf(A) + O.Cost() <= P.Purse) A.push_back(O); } return A; };
		// Two steps on both sides are soon full, so then the other side gets what is left.
		for (int Way = 0; Way < 2; ++Way)
		{
			if (Have.size() > 1) Spend(Fill([&](int I){ return Have[size_t(I)%Have.size()]; }),Way);
			for (const int T : Have) { Spend(Fill([T](int){ return T; }),Way); for (int I = 0; I < int(P.Pads.size()); ++I) { Post O; O.Pad = I; O.Type = T; if (O.Cost() <= P.Purse) Spend({ O },Way); } }
		}
		return All;
	}
	std::string Say(const Answer& A)
	{
		std::string S;
		for (const Post& O : A)
		{
			char B[160]; std::snprintf(B,sizeof B,"%s%d: %s %d/%d",S.empty() ? "" : ", ",O.Pad+1,Kits[O.Type].Name,O.A,O.B); S += B;
			if (O.Merge >= 0) { std::snprintf(B,sizeof B," + %s %d/%d (%s)",Kits[O.MateType].Name,O.MateA,O.MateB,Recipes[O.Merge].Name); S += B; }
		}
		return S;
	}
	unsigned KindsOf(const Answer& A) { unsigned B = 0; for (const Post& O : A) { B |= 1u << O.Type; if (O.Merge >= 0) B |= 1u << O.MateType | 1u << 31; } return B; }
	struct Proof { int Tried = 0, Found = 0, Full = 0, FullFound = 0, Cheapest = 0, Firm = 0, Obvious = 0, ObviousHeld = 0, Themed = 0; Answer Best; std::vector<std::pair<int,Answer>> Answers; };
	/** It holds however the surfers stretch out, and when they are a little tougher, so that no computer comes to another end. */
	bool Firm(const Puzzle& P, const Answer& A)
	{
		for (const unsigned Seed : { 77u, 5u, 1234u, 90210u, 31337u }) { const Table T(P,Seed); if (!T.Holds(A) || (Seed == 77 && !T.Holds(A,P.Health*1.03f))) return false; }
		return true;
	}
	/** With bTrim the purse gets smaller, to a little more than the cheapest answer that is sure to hold. */
	Proof Prove(Puzzle& P, unsigned Must = 0, bool bTrim = false)
	{
		Proof R;
		const auto All = Options(P,P.Purse);
		const int Least = All.empty() ? 0 : All.front().Cost;
		std::vector<std::pair<int,Answer>> Crews;
		Each(P,All,[&](const Answer& A, int Cost) { Crews.push_back({ Cost, A }); });
		const Table T(P);
		std::vector<char> Good(Crews.size());
		// The cheap ones first.
		std::stable_sort(Crews.begin(),Crews.end(),[](const auto& A, const auto& B){ return A.first < B.first; });
		for (size_t From = 0; From < Crews.size();)
		{
			const size_t To = bTrim ? std::min(Crews.size(),From+2048) : Crews.size();
			Spread(int(To-From),[&](int I){ Good[From+size_t(I)] = T.Holds(Crews[From+size_t(I)].second); });
			for (size_t I = From; bTrim && !R.Firm && I < To; ++I) if (Good[I] && Firm(P,Crews[I].second))
			{
				R.Firm = Crews[I].first;
				P.Purse = std::min(P.Purse,int(std::ceil(float(R.Firm)*1.22f/10))*10);
				Crews.erase(std::find_if(Crews.begin(),Crews.end(),[&](const auto& C){ return C.first > P.Purse; }),Crews.end());
			}
			From = std::min(To,Crews.size());
			if (bTrim && From > 400000 && !R.Firm) return R;
		}
		Good.resize(Crews.size());
		R.Tried = int(Crews.size());
		for (size_t I = 0; I < Crews.size(); ++I)
		{
			const bool bFull = P.Purse - Crews[I].first < Least; R.Full += bFull;
			if (!Good[I]) continue;
			++R.Found; R.FullFound += bFull; R.Themed += (KindsOf(Crews[I].second) & Must) == Must; R.Answers.push_back(Crews[I]);
		}
		std::stable_sort(R.Answers.begin(),R.Answers.end(),[](const auto& A, const auto& B){ return A.first < B.first; });
		if (!R.Answers.empty()) R.Cheapest = R.Answers.front().first;
		for (const auto& [Cost, A] : R.Answers) if (Firm(P,A)) { R.Firm = Cost; R.Best = A; break; }
		for (const Answer& A : Obvious(P)) { ++R.Obvious; R.ObviousHeld += T.Holds(A); }
		return R;
	}

	// ---------------------------------------------------------------- making them

	std::vector<Point> PadsFor(const Spec& S, Dice& D)
	{
		Match G; G.Begin(S.Map,1);
		struct Spot { Point At; float Sees; };
		std::vector<Spot> All;
		for (float X = 100; X < 1390; X += 24) for (float Y = 180; Y < 912; Y += 24) if (const Point P{ X, Y }; G.Ground(P) == Site::Clear)
		{
			float Sees = 0; for (const Trail& R : G.Roads) for (float A = 0; A < R.Length; A += 20) if (Distance(R.At(A),P) < 175) Sees += 20;
			if (Sees > 150) All.push_back({ P, Sees });
		}
		std::sort(All.begin(),All.end(),[](const Spot& A, const Spot& B){ return A.Sees > B.Sees; });
		std::vector<Point> Out;
		const auto Free = [&](Point P) { return std::all_of(Out.begin(),Out.end(),[P](Point O){ return Distance(P,O) > 150; }); };
		const auto Squares = Islands[S.Map].Squares;
		for (int I = 0, Try = 0; I < S.Squares && Try < 40 && !Squares.empty(); ++Try) { const Point P = Squares[D()%Squares.size()].At; if (Free(P) && G.Ground(P) == Site::Clear) { Out.push_back(P); ++I; } }
		const Point Tank = G.Road.Nodes.back();
		if (S.bLast) for (int Try = 0; Try < 400; ++Try) { const Spot& P = All[D()%All.size()]; if (Distance(P.At,Tank) < 300 && Free(P.At)) { Out.push_back(P.At); break; } }
		// Good places and poor ones, mixed.
		for (int Try = 0; int(Out.size()) < S.Pads && Try < 4000; ++Try)
		{
			const size_t Most = Out.size()%2 ? All.size() : std::max<size_t>(1,All.size()/4);
			const Spot& P = All[D()%Most]; if (Free(P.At)) Out.push_back(P.At);
		}
		// From the sea to the tank.
		std::sort(Out.begin(),Out.end(),[&](Point A, Point B){ return Distance(A,Tank) > Distance(B,Tank); });
		return Out;
	}
	std::filesystem::path Dir() { const char* D = std::getenv("DIR"); const std::filesystem::path P = D ? D : "harness/build/puzzles"; std::filesystem::create_directories(P); return P; }
	double Seconds() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

	/** With bKeep the places and the kinds stay as they were, and only the health and the XP are found again: for when the balance of the game has moved. */
	bool Design(int Index, int Tries, bool bKeep = false)
	{
		const Spec& S = Specs[size_t(Index)];
		const double Began = Seconds();
		Dice D(unsigned(Index)*977u+13u);
		double Top = -1e9; Puzzle Best; Proof Why;
		// Early ones may have more answers than late ones.
		unsigned Have = S.Kinds, Out = 0; int Blame[Kinds] = {}, Since = 0;
		const double Want = .03*std::pow(.15,double(Index)/double(Specs.size()-1));
		std::vector<Point> Old;
		if (bKeep)
		{
			std::ifstream In(Dir()/(std::to_string(Index)+".txt")); double Skip; size_t Pads = 0; for (int I = 0; I < 9; ++I) In >> Skip;
			In >> Pads; for (size_t I = 0; I < Pads; ++I) { Point A; In >> A.X >> A.Y; Old.push_back(A); } In >> Have;
			if (!In || Old.empty()) return false;
			Tries = 1;
		}
		// After half its time it takes what is good enough, and at the end the best it has seen.
		const double Budget = std::getenv("SECONDS_EACH") ? std::atof(std::getenv("SECONDS_EACH")) : 150;
		for (int Try = 0; Try < Tries; ++Try)
		{
			const double Spent = Seconds() - Began;
			if (Top > -1e8 && Spent > Budget) break;
			const bool bLate = Try >= Tries*3/4 || Spent > Budget*.5;
			Puzzle P{ S.Name, S.Ask, S.Hint, S.Map, S.Roof(), Have, S.Start(), 0, 0, 1, S.Shift, Old.empty() ? PadsFor(S,D) : Old, S.Waves, S.Hexes };
			if (S.Must && Since >= 3)
			{
				// Something else does the job alone, so it stays at home and another one comes.
				int Worst = -1; for (int T = 0; T < Kinds; ++T) if ((Have & ~S.Must) >> T & 1 && Blame[T] > 0 && (Worst < 0 || Blame[T] > Blame[Worst])) Worst = T;
				if (Worst >= 0)
				{
					constexpr int Others[] = { Cannon, Ice, Fan, Decoy, Whirlpool, Ramp, Guard, Urchin, Crab, Shirt, Signpost };
					Out |= 1u << Worst; Have &= ~(1u << Worst);
					for (int T = 0; T < 40; ++T) if (const int O = Others[D()%std::size(Others)]; !((Have | Out) >> O & 1)) { Have |= 1u << O; break; }
				}
				std::fill(std::begin(Blame),std::end(Blame),0); Since = 0; P.Kinds = Have;
			}
			if (int(P.Pads.size()) < S.Pads) continue;
			// A sample of crews that leave nothing over, each side of the purse.
			const auto All = Options(P,P.Purse);
			std::vector<Answer> Some;
			// Where there are few crews, all of them, and else a sample.
			const int Least = All.empty() ? 0 : All.front().Cost;
			long Count = 0; if (S.Pads <= 3 && P.Purse <= 480) Each(P,All,[&](const Answer& A, int Cost){ if (P.Purse - Cost < Least && ++Count <= 700) Some.push_back(A); });
			if (Count > 700) Some.clear();
			if (Some.empty()) for (int N = 0; N < 500; ++N)
			{
				Answer A; int Left = P.Purse; std::vector<int> Order; for (int I = 0; I < S.Pads; ++I) Order.push_back(I);
				std::shuffle(Order.begin(),Order.end(),D);
				for (const int Pad : Order)
				{
					int Can = 0; while (Can < int(All.size()) && All[size_t(Can)].Cost <= Left) ++Can;
					if (!Can) break;
					const Option& O = All[D()%size_t(Can)]; A.push_back(O.What); A.back().Pad = Pad; Left -= O.Cost;
				}
				std::sort(A.begin(),A.end(),[](const Post& X, const Post& Y){ return X.Pad < Y.Pad; });
				if (Left < 130) Some.push_back(std::move(A));
			}
			if (Some.size() < 20) continue;
			const Table T(P);
			const auto Share = [&](const std::vector<Answer>& From, float H) { std::vector<char> Good(From.size()); Spread(int(From.size()),[&](int I){ Good[size_t(I)] = T.Holds(From[size_t(I)],H); }); std::vector<Answer> Kept; for (size_t I = 0; I < From.size(); ++I) if (Good[I]) Kept.push_back(From[I]); return Kept; };
			// The health at which just so many of them hold.
			float Low = .02f, High = 24.f; std::vector<Answer> Kept;
			for (int I = 0; I < 8; ++I)
			{
				const float H = std::sqrt(Low*High);
				auto Here = Share(Some,H);
				if (double(Here.size()) >= std::max(2.,Want*double(Some.size()))) { Low = H; Kept = std::move(Here); } else High = H;
			}
			if (Kept.empty()) continue;
			// And no try of somebody in a hurry does.
			const auto Hurry = Obvious(P);
			float Over = Low;
			for (const Answer& A : Hurry) while (T.Holds(A,Over) && Over < 30) Over *= 1.03f;
			if (Over > Low) { Low = Over; Kept = Share(Kept,Low); if (Kept.empty()) continue; }
			P.Health = std::ceil(Low*100)/100;
			if (P.Health <= 0) continue;
			int Themed = 0; for (const Answer& A : Kept) { const bool b = (KindsOf(A) & S.About()) == S.About(); Themed += b; if (!b) for (const Post& O : A) Blame[O.Type] += O.Cost(); }
			const double Theme = double(Themed)/double(Kept.size());
			int Held = 0; for (const Answer& A : Hurry) Held += T.Holds(A,P.Health);
			const double Score = Theme*3 - Held*.6 + double(D()%100)*.0005;
			if (S.Must && Theme < .6) { ++Since; if (!bLate) continue; }
			if (Held > 0 && !bLate) continue;
			if (Score <= Top) continue;
			// One of the sample has to be sure to hold, or playing all of them finds nothing either.
			if (std::none_of(Kept.begin(),Kept.end(),[&](const Answer& A){ return Firm(P,A); }))
			{
				P.Health = std::floor(P.Health*96)/100;
				if (P.Health <= 0 || std::any_of(Hurry.begin(),Hurry.end(),[&](const Answer& A){ return T.Holds(A,P.Health); }) || std::none_of(Kept.begin(),Kept.end(),[&](const Answer& A){ return Firm(P,A); })) continue;
			}
			// Good enough to be played in full.
			long Crews = 0; Each(P,All,[&](const Answer&, int){ ++Crews; });
			if (Crews > 600000) { std::printf("  %s: %ld crews are too many\n",S.Name,Crews); return false; }
			Proof R = Prove(P,S.About(),true);
			if (!R.Firm) continue;
			P.Three = P.Purse - R.Firm; P.Two = P.Three/2;
			const double Real = double(R.Themed)/double(R.Found)*3 - R.ObviousHeld*1.0 - (R.Best.size() < 2 && !S.bMerge ? .6 : 0) - std::abs(std::log(std::max(1e-5,double(R.FullFound)/double(std::max(1,R.Full)))/Want))*.35 - (P.Three < 15 ? .5 : 0);
			if (Real > Top) { Top = Real; Best = P; Why = R; }
			if (Real > 2.6) break;
		}
		if (Top < -1e8) { std::printf("%2d %-22s NOTHING\n",Index+1,S.Name); return false; }
		std::ofstream O(Dir()/(std::to_string(Index)+".txt"));
		O << Best.Purse << ' ' << Best.Three << ' ' << Best.Two << ' ' << Best.Health << ' ' << Why.Tried << ' ' << Why.Found << ' ' << Why.Full << ' ' << Why.FullFound << ' ' << Why.ObviousHeld << ' ' << Best.Pads.size();
		for (const Point A : Best.Pads) O << ' ' << A.X << ' ' << A.Y;
		O << ' ' << Best.Kinds;
		O << '\n' << Say(Why.Best) << '\n';
		std::printf("%2d %-22s %4d XP health %5.2f  tried %6d found %4d (%.1f%% of full) themed %3d%%  obvious %d/%d  cheapest %d firm %d  %.0fs\n   %s\n",Index+1,S.Name,Best.Purse,double(Best.Health),Why.Tried,Why.Found,100.*Why.FullFound/std::max(1,Why.Full),Why.Found ? Why.Themed*100/Why.Found : 0,Why.ObviousHeld,Why.Obvious,Why.Cheapest,Why.Firm,Seconds()-Began,Say(Why.Best).c_str());
		std::fflush(stdout);
		return true;
	}

	// ---------------------------------------------------------------- into the game, and the proof

	std::string Text(const char* S) { std::string T = "\""; for (; *S; ++S) { if (*S == '"' || *S == '\\') T += '\\'; T += *S; } return T + "\""; }
	std::string Num(float V) { char B[32]; std::snprintf(B,sizeof B,"%.4g",double(V)); return std::string(B) + (std::string(B).find_first_of(".e") == std::string::npos ? "" : "f"); }
	/** The cheapest answer that is sure to hold, from the crews that cost just that. */
	Answer Cheapest(const Puzzle& P)
	{
		const Table T(P); Answer Best; const int Cost = P.Purse - P.Three;
		std::vector<Answer> Same; Each(P,Options(P,Cost),[&](const Answer& A, int C) { if (C == Cost) Same.push_back(A); });
		for (const Answer& A : Same) if (T.Holds(A) && Firm(P,A)) return A;
		return Best;
	}
	/** The first ones let many crews through, and it gets less with each. From the eleventh on they stay as they were designed. */
	constexpr double Gentle[] = { .5, .43, .36, .3, .25, .2, .15, .1, .06, .03 };
	void Ease(Puzzle& P, double Want)
	{
		std::vector<Answer> Some; Each(P,Options(P,P.Purse),[&](const Answer& A, int) { Some.push_back(A); });
		Dice D(7); std::shuffle(Some.begin(),Some.end(),D); if (Some.size() > 1500) Some.resize(1500);
		const Table T(P);
		float Low = .05f, High = P.Health;
		for (int N = 0; N < 9; ++N)
		{
			const float H = std::sqrt(Low*High); std::vector<char> Good(Some.size());
			Spread(int(Some.size()),[&](int I){ Good[size_t(I)] = T.Holds(Some[size_t(I)],H); });
			(double(std::count(Good.begin(),Good.end(),1)) >= Want*double(Some.size()) ? Low : High) = H;
		}
		P.Health = std::floor(Low*100)/100;
		const Proof R = Prove(P);
		P.Best = R.Best; P.Three = P.Purse-R.Firm; P.Two = P.Three/2;
		std::printf("%-22s health %.2f: %d of %d crews solve it, the cheapest with %d XP\n",P.Name,double(P.Health),R.Found,R.Tried,R.Firm);
	}
	int Write(const std::string& File)
	{
		struct One { Puzzle P; double Hard; };
		std::vector<One> All;
		for (int I = 0; I < int(Specs.size()); ++I)
		{
			std::ifstream In(Dir()/(std::to_string(I)+".txt")); const Spec& S = Specs[size_t(I)];
			Puzzle P{ S.Name, S.Ask, S.Hint, S.Map, S.Roof(), S.Kinds, 0, 0, 0, 1, S.Shift, {}, S.Waves, S.Hexes };
			int Tried, Found, Full, FullFound, Held; size_t Pads;
			if (!(In >> P.Purse >> P.Three >> P.Two >> P.Health >> Tried >> Found >> Full >> FullFound >> Held >> Pads)) { std::printf("%d %s has no design\n",I+1,S.Name); continue; }
			for (size_t K = 0; K < Pads; ++K) { Point A; In >> A.X >> A.Y; P.Pads.push_back(A); }
			In >> P.Kinds;
			P.Best = Cheapest(P);
			if (P.Best.empty()) { std::printf("%d %s: its answer is gone\n",I+1,S.Name); continue; }
			// Few answers make it hard, and so does everything there is to look at. What it was written for counts too: the first ones teach one thing each.
			const double Hard = -std::log(double(FullFound)/double(std::max(1,Full)))*.45 + .35*double(Pads) + .3*double(P.Waves.size()) + (S.Shift >= 9 ? .4 : 0) + (S.bMerge ? .5 : 0) + .4*double(S.Hexes.size()) + 4.*I/double(Specs.size()) + (S.Map == Throne ? 9 : 0); // the king comes last
			All.push_back({ P, Hard });
		}
		std::stable_sort(All.begin(),All.end(),[](const One& A, const One& B){ return A.Hard < B.Hard; });
		for (size_t I = 0; I < All.size() && I < std::size(Gentle); ++I) Ease(All[I].P,Gentle[I]);
		std::ofstream O(File);
		O << "// Made by harness/tide/puzzles.cpp from puzzle_specs.h: change those and run `puzzles design` and `puzzles write` again.\n#include \"TidePuzzles.h\"\n\nnamespace Tide\n{\n\tconst std::vector<Puzzle> Puzzles = {\n";
		for (const auto& [P, Hard] : All)
		{
			O << "\t\t{ " << Text(P.Name) << ", " << Text(P.Ask) << ", " << Text(P.Hint) << ",\n\t\t\t" << (P.Map == Throne ? "Throne" : std::to_string(P.Map)) << ", " << P.Roof << ", " << P.Kinds << "u, " << P.Purse << ", " << P.Three << ", " << P.Two << ", " << Num(P.Health) << ", " << P.Shift << ",\n\t\t\t{ ";
			for (size_t K = 0; K < P.Pads.size(); ++K) O << (K ? ", " : "") << "{ " << Num(P.Pads[K].X) << ", " << Num(P.Pads[K].Y) << " }";
			O << " },\n\t\t\t{ ";
			for (size_t W = 0; W < P.Waves.size(); ++W)
			{
				O << (W ? ", " : "") << "{ ";
				for (size_t G = 0; G < P.Waves[W].size(); ++G) { const Group& U = P.Waves[W][G]; O << (G ? ", " : "") << "{ " << U.Type << ", " << U.Count << ", " << Num(U.Gap) << ", " << Num(U.At) << ", " << U.Road << " }"; }
				O << " }";
			}
			O << " },\n\t\t\t{";
			for (size_t K = 0; K < P.Hexes.size(); ++K) O << (K ? ", " : " ") << "{ Curse(" << int(P.Hexes[K].first) << "), " << P.Hexes[K].second << " }";
			O << (P.Hexes.empty() ? "}" : " }") << ",\n\t\t\t{ ";
			for (size_t K = 0; K < P.Best.size(); ++K) { const Post& A = P.Best[K]; O << (K ? ", " : "") << "{ " << A.Pad << ", " << A.Type << ", " << A.A << ", " << A.B; if (A.Merge >= 0) O << ", " << A.Merge << ", " << A.MateType << ", " << A.MateA << ", " << A.MateB; O << " }"; }
			O << " } },\n";
		}
		O << "\t};\n}\n";
		std::printf("%zu puzzles\n",All.size());
		return All.size() == Specs.size() ? 0 : 1;
	}
	/** The table for the docs. */
	int ProveAll(int Only)
	{
		int Bad = 0;
		if (Only < 0) std::printf("| | Puzzle | XP | Crews tried | Answers | Share | Cheapest answer | Obvious tries | of them solve it |\n|---|---|---|---|---|---|---|---|---|\n");
		for (int I = 0; I < int(Puzzles.size()); ++I) if (Only < 0 || I == Only)
		{
			Puzzle P = Puzzles[size_t(I)];
			const Proof R = Prove(P);
			const bool bGood = R.Found && R.Firm == P.Purse - P.Three && (!R.ObviousHeld || I < int(std::size(Gentle)));
			Bad += !bGood;
			std::printf("| %d | %s | %d | %d | %d | %.2f%% | %d XP | %d | %d |%s\n",I+1,P.Name,P.Purse,R.Tried,R.Found,100.*R.Found/std::max(1,R.Tried),R.Firm,R.Obvious,R.ObviousHeld,bGood ? "" : " <<< look at this one");
			if (Only >= 0) for (const auto& [Cost, A] : R.Answers) std::printf("   %d  %s\n",Cost,Say(A).c_str());
			std::fflush(stdout);
		}
		return Bad ? 1 : 0;
	}
	int Long(const char* S) { return int(std::string(S).size()); }
	int Check()
	{
		int Bad = 0;
		const auto Want = [&](bool b, const Puzzle& P, const char* What) { if (!b) { ++Bad; std::printf("BAD %s: %s\n",P.Name,What); } };
		for (const Puzzle& P : Puzzles)
		{
			const Table T(P);
			Want(!P.Best.empty() && CostOf(P.Best) == P.Purse - P.Three,P,"the answer doesn't cost what it should");
			Want(Firm(P,P.Best),P,"the answer doesn't hold");
			if (&P - Puzzles.data() >= int(std::size(Gentle))) for (const Answer& A : Obvious(P)) if (T.Holds(A)) { Want(false,P,("an obvious try holds: "+Say(A)).c_str()); break; }
			// What a player builds by hand comes back the same.
			Match G; Lay(G,P);
			for (const Post& O : P.Best)
			{
				Want(G.Build(O.Type,P.Pads[size_t(O.Pad)]) >= 0,P,"a tower of the answer can't be built");
				for (const int Way : { 0, 1 }) for (int N = 0; N < (Way ? O.B : O.A) && O.Merge < 0; ++N) Want(G.Upgrade(int(G.Towers.size())-1,Way),P,"a step of the answer can't be bought");
			}
			const Answer Back = Built(G,P);
			if (std::none_of(P.Best.begin(),P.Best.end(),[](const Post& O){ return O.Merge >= 0; }))
			{
				Want(G.Coins == P.Three && CostOf(Back) == CostOf(P.Best),P,"built by hand it costs something else");
				Want(T.Holds(Back),P,"built by hand it doesn't hold");
			}
			Want(Long(P.Ask) <= 90 && Long(P.Hint) <= 90 && Long(P.Name) <= 24,P,"its words are too long");
			Want(StarsFor(P,P.Three) == 3 && StarsFor(P,P.Two) == 2 && StarsFor(P,0) == (P.Two > 0 ? 1 : 3) && P.Two < P.Three,P,"its stars are wrong");
		}
		std::printf("puzzles: %zu checked, %d bad\n",Puzzles.size(),Bad);
		return Bad || (!Puzzles.empty() && Puzzles.size() != Specs.size()) ? 1 : 0;
	}
}
int main(int N, char** V)
{
	const std::string What = N > 1 ? V[1] : "check";
	if (What == "design")
	{
		const int Tries = N > 3 ? std::atoi(V[3]) : 12;
		if (N > 2 && std::string(V[2]) != "all") return Design(std::atoi(V[2])-1,Tries) ? 0 : 1;
		for (int I = 0; I < int(Specs.size()); ++I) Design(I,Tries);
	}
	else if (What == "mend")
	{
		if (N > 2 && std::string(V[2]) != "all") return Design(std::atoi(V[2])-1,1,true) ? 0 : 1;
		for (int I = 0; I < int(Specs.size()); ++I) Design(I,1,true);
	}
	else if (What == "write") return Write(N > 2 ? V[2] : "Game/Source/WipeoutBuggy/TidePuzzleList.cpp");
	else if (What == "prove") return ProveAll(N > 2 ? std::atoi(V[2])-1 : -1);
	else if (What == "check") return Check();
	else if (What == "speed")
	{
		Dice D(1); const Spec& S = Specs[0];
		const Puzzle P{ S.Name, S.Ask, S.Hint, S.Map, S.Roof(), S.Kinds, S.Start(), 0, 0, 1, S.Shift, PadsFor(S,D), S.Waves };
		const Table T(P); const auto O = Obvious(P); const double At = Seconds(); int C = 0;
		for (int I = 0; I < 20; ++I) for (const Answer& A : O) { T.Holds(A); ++C; }
		std::printf("%.2f ms for one try\n",(Seconds()-At)*1000/C);
	}
}
