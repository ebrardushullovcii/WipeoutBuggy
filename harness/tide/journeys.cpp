// The journey, played by robots from the first island to the king.
//   journeys robots [games] [step, -1 for 0 to 10] [robot, -1 for 0 to 2]   how often they win, where they lose and what they have by then
//   journeys events                                       what each answer is worth, to see which one nobody would ever pick
//   journeys places [games] [robot]                       which island takes how many lives, and how often it is the last one
//   journeys check                                        the map, saving, shops, events and the same journey twice
//   journeys show [seed] [step]                           one map in words
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/journeys.cpp $(bash harness/tide/rules.sh) -o /tmp/journeys
#define main tide_play_unused_main
#include "play.cpp"
#undef main
#include "TideCurses.h"
#include "TideJourney.h"
#include "robots.h"
#include <array>

namespace
{
	/** What an outcome is worth in dollars, roughly. */
	float Worth(const Outcome& E)
	{
		switch (E.What)
		{
		case Deed::Cash: return float(E.Much);
		case Deed::Lives: return float(E.Much)*5;
		case Deed::Room: return float(E.Much)*9;
		case Deed::Lesson: return float(E.Much)*16;
		case Deed::Prize: return 52;
		case Deed::Lose: return -52;
		case Deed::Hex: return float(E.Much)*-16;
		case Deed::Start: return float(E.Much)*.9f;
		case Deed::Calm: return 18;
		default: return 0;
		}
	}
	float Worth(const Reply& A, bool bWell) { float V = 0; for (const Outcome& E : bWell ? A.Good : A.Bad) V += Worth(E); return V; }
	float Worth(const Reply& A) { return float(A.Luck)*.1f*Worth(A,true) + float(10-A.Luck)*.1f*Worth(A,false); }
	/** How good an island looks from the map: what it gives, what lies before it, and how much its rule asks. */
	float Fancy(const Journey& J, const Stop& S)
	{
		const float Ill = float(J.Full-J.Lives)/float(J.Full);
		float V = S.Gets == Bounty::Prize ? ((J.Taken >> S.Much & 1) ? 40.f : 30+40*Likes(S.Much)) : S.Gets == Bounty::Cash ? float(S.Much)*.7f : S.Gets == Bounty::Lesson ? 16.f*float(S.Much) : Ill*50;
		V += S.Before == Way::Repair ? 20+Ill*80 : S.Before == Way::Shop ? (J.Cash >= 55 ? 45.f : 5.f) : 18.f;
		const StopRule& R = Signs[S.Sign];
		V -= R.Hex >= 0 ? 14.f*float(S.Rank) : R.Play ? 22.f : 0.f;
		V -= float(int(Islands[S.Map].Hardness))*8;
		return V;
	}
	struct Trip { Journey J; double Minutes = 0; int Column = 0; std::array<int,Stops> Left{}, Lev{}; bool bStuck = false; };
	Trip Ride(unsigned Seed, int Step, int Skill)
	{
		Trip T; std::mt19937 Dice(Seed*31u+7u);
		T.J = SetOut(Seed,Step,int(Seed % Heroes)); Journey& J = T.J;
		while (!J.Over())
		{
			if (J.Now == Journey::Stage::Map)
			{
				int Best = -1; float Top = -1e9f;
				for (int L = 0; L < Lanes; ++L) if (J.Open() >> L & 1) { const float V = Skill == 0 ? float(Dice()%100) : Fancy(J,J.At(int(J.Path.size()),L)) + float(Dice()%(Skill == 1 ? 40 : 4)); if (V > Top) { Top = V; Best = L; } }
				if (!J.Go(Best)) { T.bStuck = true; return T; }
			}
			else if (J.Now == Journey::Stage::Visit)
			{
				const Way W = J.Here().Before;
				if (W == Way::Shop) { for (int N = 0; N < Offers; ++N) { int Best = -1; float Top = 0; for (int I = 0; I < Offers; ++I) if (!(J.Gone >> I & 1)) { const Ware O = J.Offer(I); if (O.Price > J.Cash) continue; const float V = O.Kind == Ware::APrize ? 1+Likes(O.Much) : O.Kind == Ware::SomeLives ? float(J.Full-J.Lives)*.2f : .9f; if (V > Top) { Top = V; Best = I; } } if (Best >= 0) J.Buy(Best); } }
				else if (W == Way::Repair) J.Mend(Skill == 0 ? int(Dice()%2) : J.Full-J.Lives >= J.Mends()*2/3 || J.Level > 10 ? 0 : 1);
				else
				{
					const Encounter& E = Encounters[J.Event()];
					int Pick = Skill == 0 ? int(Dice()%2) : Worth(E.Answers[1]) > Worth(E.Answers[0]);
					// Who is nearly empty doesn't bet the tank.
					if (Skill > 0 && J.Lives < 5) for (int I = 0; I < 2; ++I) { bool b = false; for (const Outcome& O : E.Answers[I].Bad) b |= O.What == Deed::Lives && O.Much < 0; if (b) Pick = 1-I; }
					if (!J.Answer(Pick) && !J.Answer(1-Pick)) { T.bStuck = true; return T; }
				}
				if (!J.Leave()) { T.bStuck = true; return T; }
			}
			else
			{
				// Saved and read again on every beach, as if the player had left.
				Journey Copy; if (!Copy.Read(J.Write()) || Copy.Write() != J.Write()) { T.bStuck = true; return T; }
				Match G; J.Begin(G);
				Player P{ G, Skill, std::mt19937(Seed+unsigned(J.Done)*97u), Seed };
				while (!G.Finished())
				{
					P.Shop(); P.PickWaitingTalents();
					if (!G.Send()) { T.bStuck = true; return T; }
					for (int F = 0; G.State == Phase::Running; ++F) { if (F % 15 == 14) P.Act(); G.Advance(1./30.); if (F > 30*900) { T.bStuck = true; return T; } }
				}
				T.Minutes += G.Time/60; T.Column = int(J.Path.size())-1;
				J.Finish(G); T.Left[size_t(T.Column)] = J.Lives; T.Lev[size_t(T.Column)] = J.Level;
			}
		}
		return T;
	}
	template<class F> void Spread(int Count, F&& Do)
	{
		std::atomic<int> Job{ 0 }; std::vector<std::thread> Crew;
		for (unsigned T = 0; T < std::max(1u,std::thread::hardware_concurrency()); ++T) Crew.emplace_back([&]{ for (int I; (I = Job++) < Count;) Do(I); });
		for (auto& T : Crew) T.join();
	}
	void Robots(int Games, int Step, int Skill)
	{
		if (const char* E = std::getenv("TOUGH")) { float V[10]; if (std::sscanf(E,"%f,%f,%f,%f,%f,%f,%f,%f,%f",V,V+1,V+2,V+3,V+4,V+5,V+6,V+7,V+8) == 9) TryJourney(V); }
		std::printf("step robot   wins   lost on island 1  2  3  4  5  6  7    lives left after each (of those who got there)   driver's level after each               prizes  cash  minutes  stuck  lives lost by winners\n");
		for (int S = Step < 0 ? 0 : Step; S <= (Step < 0 ? HardSteps : Step); ++S) for (int B = Skill < 0 ? 0 : Skill; B <= (Skill < 0 ? 2 : Skill); ++B)
		{
			std::vector<Trip> All(static_cast<size_t>(Games)); Spread(Games,[&](int I){ All[size_t(I)] = Ride(5003u+unsigned(I)*13u,S,B); });
			int Won = 0, Stuck = 0, Spilt = 0, Out[Stops] = {}, Was[Stops] = {}; double Left[Stops] = {}, Lev[Stops] = {}, Prizes_ = 0, Cash = 0, Min = 0;
			for (const Trip& T : All)
			{
				const bool b = T.J.Now == Journey::Stage::Won; Won += b; Spilt += b ? T.J.Lost : 0; Stuck += T.bStuck; if (!b && !T.bStuck) ++Out[T.Column];
				for (int I = 0; I <= T.Column; ++I) { ++Was[I]; Left[I] += T.Left[size_t(I)]; Lev[I] += T.Lev[size_t(I)]; }
				Cash += T.J.Cash; Min += T.Minutes; for (int I = 0; I < Prizes; ++I) Prizes_ += T.J.Taken >> I & 1;
			}
			std::printf("%4d %5d   %3d%%                ",S,B,Won*100/Games); for (const int O : Out) std::printf("%3d",O);
			std::printf("    "); for (int I = 0; I < Stops; ++I) std::printf("%5.1f",Was[I] ? Left[I]/Was[I] : 0);
			std::printf("    "); for (int I = 0; I < Stops; ++I) std::printf("%5.1f",Was[I] ? Lev[I]/Was[I] : 0);
			std::printf("   %5.1f %5.0f  %6.0f %5d  %5.1f\n",Prizes_/Games,Cash/Games,Min/Games,Stuck,Won ? double(Spilt)/Won : 0); std::fflush(stdout);
		}
	}
	/** How much each island takes, from whoever comes there. */
	void Beaches(int Games, int Skill)
	{
		std::vector<Trip> All(static_cast<size_t>(Games)); Spread(Games,[&](int I){ All[size_t(I)] = Ride(5003u+unsigned(I)*13u,0,Skill); });
		int Came[Stops][Maps] = {}, Fell[Stops][Maps] = {}; double Took[Stops][Maps] = {};
		for (const Trip& T : All) for (int C = 0, Was = 20; C <= T.Column; ++C) { const int M = T.J.At(C,T.J.Path[size_t(C)]).Map; ++Came[C][M]; Fell[C][M] += C == T.Column && T.J.Now != Journey::Stage::Won; Took[C][M] += Was-T.Left[size_t(C)]; Was = T.Left[size_t(C)]; }
		for (int C = 0; C < Stops; ++C) for (int M = 0; M < Maps; ++M) if (Came[C][M]) std::printf("island %d  %-20s came %4d  lost %3d%%  lives %+5.1f\n",C+1,Islands[M].Name,Came[C][M],Fell[C][M]*100/Came[C][M],-Took[C][M]/Came[C][M]);
	}
	void Meet() { for (const Encounter& E : Encounters) { std::printf("%-20s",E.Name); for (const Reply& A : E.Answers) std::printf("  | %-22s %2d/10  well %+4.0f  badly %+4.0f  = %+5.1f",A.Label,A.Luck,double(Worth(A,true)),A.Luck < 10 ? double(Worth(A,false)) : 0.,double(Worth(A))); std::puts(""); } }
	std::string Words(const Stop& S)
	{
		static const char* const Ways[] = { "", "shop", "repair", "event" };
		std::string T = std::string(Islands[S.Map].Name) + ", " + std::to_string(S.Waves) + " waves, " + Visitors[S.Boss].Name + ", " + NameOf(S) + ", gives ";
		T += S.Gets == Bounty::Prize ? Rewards[S.Much].Name : std::to_string(S.Much) + (S.Gets == Bounty::Cash ? " dollars" : S.Gets == Bounty::Lives ? " lives" : " levels");
		if (S.Before != Way::Straight) T += std::string(", ") + Ways[int(S.Before)] + " first";
		T += " ->"; for (int L = 0; L < Lanes; ++L) if (S.Roads >> L & 1) T += " " + std::to_string(L+1);
		return T;
	}
	int Prove()
	{
		int Bad = 0, All = 0;
		const auto Is = [&](bool b, const std::string& What) { ++All; if (!b && ++Bad < 30) std::printf("BAD  %s\n",What.c_str()); };
		int Seen[StopRules] = {}, Loots[4] = {}, Roads_[4] = {};
		for (unsigned Seed = 1; Seed <= 400; ++Seed)
		{
			const Journey J = SetOut(Seed,int(Seed % (HardSteps+1)),0); const std::string At = "seed " + std::to_string(Seed) + ": ";
			for (int C = 0; C < Stops; ++C)
			{
				int From = 0; for (int L = 0; L < Lanes && C; ++L) From |= J.At(C-1,L).Roads;
				for (int L = 0; L < Lanes; ++L)
				{
					const Stop S = J.At(C,L);
					if (C == Stops-1) { Is(S.On() == (L == 1) && (L != 1 || (S.Map == Throne && S.Boss == King)),At+"the king waits at the end"); if (L != 1) continue; }
					Is(S.On() && S.Waves >= 8 && S.Waves <= 13 && S.Boss >= Van && S.Boss <= King,At+"every island has its waves and a boss");
					++Seen[S.Sign]; ++Loots[int(S.Gets)]; ++Roads_[int(S.Before)];
					if (C) Is(From >> L & 1,At+"every island can be reached");
					if (C+1 < Stops) { Is(S.Roads != 0,At+"every island leads on"); for (int N = 0; N < Lanes; ++N) if (S.Roads >> N & 1) Is(J.At(C+1,N).On(),At+"and to somewhere"); }
					for (int O = 0; O < L; ++O) Is(J.At(C,O).Map != S.Map,At+"three different islands side by side");
				}
			}
		}
		for (int I = 0; I < StopRules; ++I) Is(Seen[I] > 20,"every rule turns up");
		for (const int N : Loots) Is(N > 100,"and every reward"); for (int I = 1; I < 4; ++I) Is(Roads_[I] > 500,"and everything on the way");
		// The waves of an island.
		for (unsigned Seed = 1; Seed <= 40; ++Seed)
		{
			Journey J = SetOut(Seed,10,3); int N = 0;
			while (J.Now != Journey::Stage::Won && ++N < 60)
			{
				if (J.Now == Journey::Stage::Map) { int L = int(Seed+unsigned(N))%Lanes; while (!(J.Open() >> L & 1)) L = (L+1)%Lanes; Is(!J.Go(-1) && !J.Go(Lanes),"no roads into the sea"); Is(J.Go(L),"an open road can be taken"); }
				else if (J.Now == Journey::Stage::Visit)
				{
					const Way W = J.Here().Before; const std::string Line = J.Write();
					if (W == Way::Shop)
					{
						J.Cash = 200; const Ware A = J.Offer(0), B = J.Offer(1);
						Is(!(A.Kind == Ware::APrize && B.Kind == Ware::APrize && A.Much == B.Much),"two different prizes");
						Is(J.Buy(0) && !J.Buy(0) && J.Cash == 200-A.Price,"each thing once, for its price");
						const Ware C = J.Offer(1); Is(C.Kind == B.Kind && C.Much == B.Much && C.Price == B.Price,"buying one doesn't change the other");
						if (A.Kind == Ware::APrize) Is(J.Taken >> A.Much & 1,"what was bought is there");
						J.Cash = 0; Is(!J.Buy(1),"no credit");
					}
					else { Is(!J.Leave(),"something has to be chosen first"); if (W == Way::Repair) { Is(J.Mend(int(Seed%2)) && !J.Mend(0),"one repair"); } else { J.Cash = std::max(J.Cash,40); Is(J.Answer(int(Seed%2)) || J.Answer(1-int(Seed%2)),"an event has an answer"); Is(!J.Answer(0),"and only one"); } }
					Is(J.Lives >= 1 && J.Lives <= J.Full,"nobody loses the tank on the road");
					Is(J.Leave(),"and on to the island");
				}
				else
				{
					Match G; J.Begin(G); const Stop S = J.Here();
					Is(G.Map == S.Map && G.Last() == S.Waves && G.Life == J.Lives && G.Taken == J.Taken && G.Hired() >= 0 && G.Towers.back().Level == J.Level && G.Coins > 200,"the island is laid out");
					for (int W = 1; W <= S.Waves; ++W) { const Set& O = G.Ordered(W); Is(O.Count > 0 && (O.Boss >= 0) == (W == S.Waves),"only the last wave has its boss"); }
					G.Wave = S.Waves; G.Life = std::max(1,J.Lives-1); G.State = Phase::Won; G.Towers.back().Level = std::min(TopLevel,J.Level+1);
					const int Was = J.Cash; J.Finish(G); Is(J.Now == Journey::Stage::Won || J.Cash > Was,"holding an island pays");
				}
				Journey K; Is(K.Read(J.Write()) && K.Write() == J.Write(),"saved and read again it's the same: " + J.Write());
			}
			Is(J.Now == Journey::Stage::Won && J.Done == Stops,"seven islands");
		}
		for (const char* Junk : { "", "1,2,3", "x", "1,0,0,0,20,20,20,0,1,0,-1,-1,-1,0,0,0,0,-1,0,0,0,0,p9,h000000000000000", "1,0,2,0,20,20,20,0,1,0,-1,-1,-1,0,0,0,0,-1,0,0,0,0,p,h000000000000000", "1,0,0,0,30,20,20,0,1,0,-1,-1,-1,0,0,0,0,-1,0,0,0,0,p,h000000000000000" }) { Journey J; Is(!J.Read(Junk),std::string("nonsense isn't read: ")+Junk); }
		// Words that fit.
		for (const Encounter& E : Encounters)
		{
			Is(std::string(E.Name).size() <= 24 && std::string(E.Line).size() <= 86,E.Line);
			for (const Reply& A : E.Answers) { Is(std::string(A.Label).size() <= 24,A.Label); Is(std::string(A.Well).size() <= 86,A.Well); Is(std::string(A.Oops).size() <= 86,A.Oops); Is((A.Luck == 10) == (std::string(A.Oops).empty()),"odds and words belong together"); Is(Worth(A) > -4,std::string(E.Name)+": nobody would ever "+A.Label); }
			Is(std::abs(Worth(E.Answers[0])-Worth(E.Answers[1])) < 22,std::string(E.Name)+": one answer is far better");
		}
		for (const Harder& H : Hards) Is(std::string(H.Line).size() <= 60,H.Line);
		const Trip A = Ride(77,0,1), B = Ride(77,0,1); Is(A.J.Write() == B.J.Write(),"the same journey twice");
		std::printf("journeys: %d checks, %d bad\n",All,Bad);
		return Bad ? 1 : 0;
	}
}
int main(int N, char** V)
{
	const std::string What = N > 1 ? V[1] : "check"; const auto Arg = [&](int I, int Else) { return N > I ? std::atoi(V[I]) : Else; };
	WaveAt(1,0);
	if (What == "robots") Robots(Arg(2,200),Arg(3,0),Arg(4,-1));
	else if (What == "places") Beaches(Arg(2,300),Arg(3,1));
	else if (What == "events") Meet();
	else if (What == "show") { const Journey J = SetOut(unsigned(Arg(2,1)),Arg(3,0),0); for (int C = 0; C < Stops; ++C) for (int L = 0; L < Lanes; ++L) if (const Stop S = J.At(C,L); S.On()) std::printf("%d.%d  %s\n",C+1,L+1,Words(S).c_str()); }
	else return Prove();
}
