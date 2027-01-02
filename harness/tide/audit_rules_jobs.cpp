// Job 8 audit tool: special rules, Game of the Day, and all 52 island jobs.
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/audit_rules_jobs.cpp \
//       $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/audit_rules_jobs
#include "TideCareer.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <tuple>
#include <vector>

namespace
{
	using namespace Tide;

	struct Stats
	{
		int Games = 0, Won = 0, Stuck = 0;
		double Waves = 0, Lives = 0, Clock = 0, Coins = 0;
		int Done = 0;
		double Has = 0, Needs = 0;
	};

	template<class Fn>
	void Spread(int Count, Fn&& Body)
	{
		std::atomic<int> Next{0};
		std::vector<std::thread> Crew;
		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (unsigned I = 0; I < Threads; ++I)
			Crew.emplace_back([&] { for (int J; (J = Next++) < Count;) Body(J); });
		for (auto& T : Crew) T.join();
	}

	void WarmWaves()
	{
		for (int M = 0; M < Maps; ++M)
			for (int W = 1; W <= 80; ++W)
				(void)WaveAt(W, M);
	}

	Point FindSpot(const Match& Game, std::mt19937& Rng, int Trials, float Reach, bool bNearStart = false, Point NearTo = {}, float MaxDist = 0.f)
	{
		struct Sample { Point P; float W; };
		std::vector<Sample> Samples;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1.f;
			for (const auto& T : Game.Towers)
				if (T.Star < 0)
					for (float S = 0; S < R.Length; S += 60)
						Cover += Distance(T.Pos, R.At(S)) < T.Reach();
			const float Need = 1.f / Cover;
			const float EndS = bNearStart ? R.Length * .35f : R.Length;
			for (float S = 0; S < EndS; S += 36)
				Samples.push_back({ R.At(S), Need * (bNearStart ? (1.6f - S / std::max(1.f, R.Length)) : 1.f) });
		}
		Point Best{};
		float Top = -1.f;
		const auto ScoreAt = [&](Point P, float Bonus)
		{
			if (Game.Ground(P) != Site::Clear) return;
			if (MaxDist > 0.f && Distance(P, NearTo) > MaxDist) return;
			float Score = Bonus;
			const float R2 = (Reach * .95f) * (Reach * .95f);
			for (const Sample& S : Samples)
			{
				const float DX = P.X - S.P.X, DY = P.Y - S.P.Y;
				if (DX * DX + DY * DY < R2) Score += S.W;
			}
			if (Score > Top) { Top = Score; Best = P; }
		};
		// Check free special squares directly (zero Snap cost, big real-player value).
		for (const Square& Q : Islands[Game.Map].Squares) ScoreAt(Q.At, 1.5f);
		for (int N = 0; N < Trials; ++N)
		{
			Point P;
			if (MaxDist > 0.f)
			{
				const float Ang = float(Rng() % 6283) * .001f;
				const float Rad = 98.f + float(Rng() % int(std::max(1.f, MaxDist - 98.f)));
				P = NearTo + Point{ std::cos(Ang) * Rad, std::sin(Ang) * Rad };
			}
			else
			{
				P = { 128.f + float(Rng() % 1225), 178.f + float(Rng() % 735) };
			}
			ScoreAt(P, 0.f);
		}
		if (Top < 0.f)
		{
			for (float Y = 190; Y < 900; Y += 24)
				for (float X = 140; X < 1340; X += 24)
				{
					const Point P = Game.Snap({ X, Y });
					if (Game.Ground(P) == Site::Clear && (MaxDist <= 0.f || Distance(P, NearTo) <= MaxDist))
						return P;
				}
		}
		return Best;
	}

	struct BotCfg
	{
		int Skill = 2;          // 1 = average, 2 = careful
		int Cap = 0;            // max built towers (excluding hero)
		int MaxTier = Steps;    // max step on any arm (4 for Task::Small)
		bool bUseSea = true;
		bool bDrive = true;
		bool bRamMode = false;
		bool bCrateMode = false;
		bool bToppleMode = false;
		bool bRichMode = false;
		int RichTarget = 0;
		bool bQuickMode = false;
		bool bMergeFocus = false;
		int MergeTarget = 0;
		bool bDryMode = false;
		bool bEndless = false;
		int StopWave = 0;
		std::vector<int> AllowedKinds; // if non-empty, only build from these kinds
		int HeroId = -1;               // -1 = random, -2 = no hero
	};

	struct Bot
	{
		Match& Game;
		BotCfg Cfg;
		std::mt19937 Rng;
		unsigned Seed;
		std::vector<int> MainPath;
		int LastHireWave = -1;

		int Main(const Structure& T)
		{
			while (MainPath.size() <= T.Id) MainPath.push_back(int(Rng() % 2));
			return MainPath[T.Id];
		}

		bool KindOk(int K) const
		{
			if (!Game.Allows(K)) return false;
			if (!Cfg.AllowedKinds.empty())
				return std::find(Cfg.AllowedKinds.begin(), Cfg.AllowedKinds.end(), K) != Cfg.AllowedKinds.end();
			return true;
		}

		int PickKind()
		{
			std::vector<int> Pool;
			for (int K = 0; K < Kinds; ++K) if (KindOk(K)) Pool.push_back(K);
			if (Pool.empty()) return -1;

			if (Cfg.bRichMode)
			{
				int Banks = 0;
				for (const auto& T : Game.Towers) Banks += T.Has(Bank);
				if (KindOk(Bank) && Game.Built() >= 1 && Banks < 5 && Game.Wave < 18) return Bank;
			}

			if (Cfg.bMergeFocus && Game.Book.Merged < Cfg.MergeTarget)
			{
				// Build mergeable pairs first (Cannon+Zap, Cannon+Ice, Cannon+Fan, Ice+Fan, Light+Guard)
				const int Pairs[][2] = { {Cannon, Zap}, {Cannon, Ice}, {Cannon, Fan}, {Ice, Fan}, {Light, Guard}, {Whirlpool, Ramp} };
				for (const auto& Pr : Pairs)
				{
					if (!KindOk(Pr[0]) || !KindOk(Pr[1])) continue;
					int HasA = 0, HasB = 0;
					for (const auto& T : Game.Towers) if (T.Merge < 0 && T.Star < 0) { HasA += T.Type == Pr[0]; HasB += T.Type == Pr[1]; }
					if (HasA > HasB) return Pr[1];
					if (HasB > HasA) return Pr[0];
				}
				for (const auto& Pr : Pairs)
					if (KindOk(Pr[0]) && KindOk(Pr[1]))
						return Pr[Game.Built() % 2];
			}

			const int Built = Game.Built();
			// Check what we still need: anti-air, stealth, crowd
			bool bHasAir = false, bHasSight = false;
			for (const auto& T : Game.Towers) if (T.Star < 0)
			{
				if (Kits[T.Type].Air || T.High) bHasAir = true;
				if (T.Type == Light || T.Type == Urchin || T.Sight) bHasSight = true;
			}
			const int Core[] = { Cannon, Zap, Ice, Light, Fan, Crab, Urchin, Whirlpool, Ramp };
			if (Cfg.Skill >= 2 && Built < 4)
			{
				if (!bHasAir)
					for (int K : { Cannon, Zap, Fan, Light, Ice })
						if (KindOk(K)) return K;
				if (Built >= 2 && !bHasSight)
					for (int K : { Light, Urchin })
						if (KindOk(K)) return K;
				for (int K : Core)
				{
					if (!KindOk(K)) continue;
					int Have = 0;
					for (const auto& T : Game.Towers) Have += T.Has(K);
					if (Have == 0) return K;
				}
			}
			else if (Built < 2)
			{
				for (int K : Core)
					if (KindOk(K))
					{
						int Have = 0;
						for (const auto& T : Game.Towers) Have += T.Has(K);
						if (Have == 0) return K;
					}
			}

			for (int Try = 0; Try < 16; ++Try)
			{
				const int K = Pool[Rng() % Pool.size()];
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(K);
				if (K == Bank && (Cfg.Skill < 2 || Game.Wave > Game.Last() / 2 || Game.Pay() <= 0 || Alike >= 1)) continue;
				if (K == Volume && (Built < 3 || Alike >= 1)) continue;
				if (Alike >= (Cfg.Skill >= 2 && Pool.size() >= 6 ? 2 : 4)) continue;
				return K;
			}
			return Pool[Rng() % Pool.size()];
		}

		void Shop()
		{
			if (Cfg.bRichMode && Game.Book.Richest >= Cfg.RichTarget) return;

			const int RuleCap = Game.Rule().Most ? Game.Rule().Most : 99;
			int WantCap = Cfg.Cap ? std::min(Cfg.Cap, RuleCap) : std::min(RuleCap, 4 + Game.Wave / (Cfg.Skill == 2 ? 4 : 3));
			if (Game.Rule().Purse[Game.Level] && !Cfg.Cap) WantCap = std::min(RuleCap, 10);
			if (Cfg.bRichMode && Game.Wave >= 8 && Game.Built() >= 4)
			{
				// Save money once we have a solid core + banks
				int TotalTier = 0;
				for (const auto& T : Game.Towers) if (T.Star < 0) TotalTier += T.A + T.B;
				if (TotalTier >= 12 && Game.Life >= 8) return;
			}
			if (Cfg.bToppleMode && Game.Wave >= 9 && Game.Next().Boss >= 0)
			{
				// Still upgrade normally so we survive, just don't over-spam
			}

			for (int Iter = 0; Iter < 90; ++Iter)
			{
				if (Game.Hired() < 0 && Cfg.HeroId != -2)
				{
					const int Star = Cfg.HeroId >= 0 ? Cfg.HeroId : int(Seed % Heroes);
					Point Pos = Cfg.bDrive ? FindSpot(Game, Rng, 40, Cast[Star].Reach, Cfg.bQuickMode) : Game.Door();
					if (!Cfg.bDrive)
					{
						// Park far from roads so hero doesn't ram (ramming only happens while driving anyway)
						Pos = Game.Nook();
					}
					if (Game.Hire(Star, Pos) < 0) return;
					continue;
				}

				// Try merging if we want merges or are crowded in Small crew or careful bot has spare cash
				const bool bWantMerge = (Cfg.Skill >= 2 && (Game.Afford(Game.Glue() + 350) || Game.Crowded() || (Cfg.bMergeFocus && Game.Book.Merged < Cfg.MergeTarget && Game.Afford(Game.Glue()))));
				if (bWantMerge)
				{
					bool bFused = false;
					for (int A = 0; A < int(Game.Towers.size()) && !bFused; ++A)
						for (int B = A + 1; B < int(Game.Towers.size()) && !bFused; ++B)
							if (Game.RecipeFor(A, B) >= 0 && Game.Fuse(A, B) >= 0) bFused = true;
					if (bFused) continue;
				}

				const int Built = Game.Built();
				// Decide build vs upgrade
				bool bShouldBuild = !Game.Crowded() && Built < WantCap;
				if (Cfg.Cap > 0 && Built >= WantCap) bShouldBuild = false;
				// If we already have >= 2 towers and upgrades are cheap, prefer upgrading a bit in Small crew or Piggy bank
				if (bShouldBuild && Built >= 4 && !Cfg.bMergeFocus)
				{
					int MinUpg = 1 << 30;
					for (const auto& T : Game.Towers) if (T.Star < 0)
						for (int P = 0; P < 2; ++P)
						{
							const Offer O = T.Next(P);
							if (!O.Locked && O.Price && O.Tier < Cfg.MaxTier) MinUpg = std::min(MinUpg, O.Price);
						}
					if (MinUpg < 160 && Built >= 4 + Game.Wave / 5) bShouldBuild = false;
				}

				if (bShouldBuild)
				{
					const int K = PickKind();
					if (K < 0) break;
					if (!Game.Afford(Game.Cost(K))) return;
					Point Near{};
					float MaxD = 0.f;
					if (Cfg.bMergeFocus || Game.Rule().Most)
					{
						// Place near a compatible merge partner if one exists
						for (const auto& T : Game.Towers)
							if (T.Star < 0 && T.Merge < 0)
								for (int M = 0; M < Merges; ++M)
									if ((Recipes[M].A == T.Type && Recipes[M].B == K) || (Recipes[M].B == T.Type && Recipes[M].A == K))
									{ Near = T.Pos; MaxD = 260.f; break; }
					}
					const Point P = FindSpot(Game, Rng, Cfg.Skill == 1 ? 24 : 70, Kits[K].Reach, Cfg.bQuickMode, Near, MaxD);
					const int Idx = Game.Build(K, P);
					if (Idx < 0) return;
					if (K == Bank && Cfg.bRichMode)
					{
						const unsigned Id = Game.Towers[size_t(Idx)].Id;
						while (MainPath.size() <= Id) MainPath.push_back(0);
						MainPath[Id] = 0; // Savings path
					}
					if (K == Light && Cfg.bDryMode)
					{
						const unsigned Id = Game.Towers[size_t(Idx)].Id;
						while (MainPath.size() <= Id) MainPath.push_back(1);
						MainPath[Id] = 1; // Lookout reveals for all neighbours
					}
					continue;
				}

				int Best = -1, Way = 0, Low = 1 << 30;
				for (int J = 0; J < int(Game.Towers.size()); ++J)
				{
					const Structure& T = Game.Towers[size_t(J)];
					if (T.Star >= 0) continue;
					for (int P = 0; P < 2; ++P)
					{
						const Offer O = T.Next(P);
						if (O.Locked || !O.Price || O.Tier >= Cfg.MaxTier) continue;
						if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
						int Rank = Cfg.Skill >= 2 ? O.Price : O.Price + int(Rng() % 300);
						if (Cfg.bMergeFocus && T.Merge < 0 && T.A + T.B < MergeNeeds) Rank -= 500;
						if (Cfg.bRichMode && T.Type == Bank && P == 0) Rank -= 400;
						if (Rank < Low) { Low = Rank; Best = J; Way = P; }
					}
				}
				if (Best < 0) return;
				if (!Game.Afford(Game.Towers[size_t(Best)].Next(Way).Price)) return;
				if (!Game.Upgrade(Best, Way)) return;
			}
		}

		bool bFewOrCapCheck() const { return Cfg.Cap > 0; }

		void PickPrize()
		{
			if (!Game.Choosing()) return;
			std::vector<Prize> Order;
			if (Cfg.bCrateMode) Order.push_back(Prize::Crates);
			if (Cfg.bRamMode || Cfg.bToppleMode) Order.push_back(Prize::Bumper);
			if (Cfg.bMergeFocus) Order.push_back(Prize::Glue);
			if (Cfg.bRichMode) { Order.push_back(Prize::Piggy); Order.push_back(Prize::Tips); Order.push_back(Prize::Wanted); }
			if (Cfg.bDryMode) { Order.push_back(Prize::Overtime); Order.push_back(Prize::Heavy); Order.push_back(Prize::Sea); Order.push_back(Prize::Echo); }
			constexpr Prize Base[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
			for (Prize B : Base) Order.push_back(B);
			int At = Game.Wave / PrizeEvery % 3;
			if (Cfg.Skill >= 2)
			{
				for (Prize B : Order)
				{
					const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1;
					if (I >= 0) { At = I; break; }
				}
			}
			Game.Take(At);
		}

		void Act(bool bCanRoute = true)
		{
			if (Cfg.bUseSea && !Game.Rule().Pure && Game.Charge >= Game.SeaAt())
			{
				const bool bDanger = std::any_of(Game.Pack.begin(), Game.Pack.end(), [&](const Unit& U) { return !U.Away() && U.Along > Game.Roads[size_t(U.Way)].Length * (Cfg.bDryMode ? .65f : .8f); });
				if (Game.Pack.size() >= 8 || bDanger) Game.Ring();
			}

			const int H = Game.Hired();
			if (bCanRoute && Cfg.bDrive && H >= 0)
			{
				Structure& Car = Game.Towers[size_t(H)];
				const auto SteerTo = [&](Point To, bool bWantBoost)
				{
					const float Ang = std::atan2(To.Y - Car.Pos.Y, To.X - Car.Pos.X);
					float Off = Ang - Car.Heading;
					while (Off > 3.14159f) Off -= 6.28318f;
					while (Off < -3.14159f) Off += 6.28318f;
					const float Turn = std::clamp(Off * 2.f, -1.f, 1.f);
					const float Gas = std::fabs(Off) > 1.8f ? .35f : 1.f;
					Game.Steer(Gas, Turn, bWantBoost && std::fabs(Off) < .5f && Car.Fuel > .2f);
				};
				// Crate priority when in crate mode (once-per-crate Route avoids water/towers cleanly)
				if (Cfg.bCrateMode && !Game.Parcels.empty())
				{
					const Parcel* BestP = nullptr;
					float BestD = 1e9f;
					for (const Parcel& X : Game.Parcels)
						if (const float D = Distance(Car.Pos, X.Pos); D < BestD) { BestD = D; BestP = &X; }
					if (BestP && Distance(Car.Pos, BestP->Pos) > 28 && (!Car.bDrives || Distance(Car.Goto, BestP->Pos) > 25))
						Game.Go(BestP->Pos);
				}
				else if (Cfg.bToppleMode)
				{
					const Unit* Boss = nullptr;
					for (const Unit& U : Game.Pack)
						if (U.Boss() && !U.Away() && !U.Aloft())
							if (!Boss || U.Health < Boss->Health) Boss = &U;
					if (Boss) SteerTo(Boss->Pos, true);
					else Game.Park();
				}
				else if (Cfg.bRamMode)
				{
					const Unit* Pick = nullptr;
					float BestScore = -1e9f;
					for (const Unit& U : Game.Pack)
					{
						if (U.Away() || U.Aloft() || U.Hit > .2f) continue;
						const float Sc = (U.Health < 120 ? 500.f : 0.f) - Distance(U.Pos, Car.Pos) * .4f + U.Along * .1f;
						if (Sc > BestScore) { BestScore = Sc; Pick = &U; }
					}
					if (Pick) SteerTo(Pick->Pos, true);
					else Game.Park();
				}
				else if (Cfg.Skill >= 2)
				{
					const Unit* First = nullptr;
					for (const Unit& U : Game.Pack)
						if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
					if (First) SteerTo(First->Pos, true);
					else Game.Park();
				}
			}

			for (int I = 0; I < int(Game.Towers.size()); ++I)
				for (int Slot = 0; Slot < 2; ++Slot)
				{
					const Structure& T = Game.Towers[size_t(I)];
					if (!Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
					if (Cfg.bToppleMode && Game.Next().Boss >= 0) continue; // don't accidentally steal boss kill with abilities
					int Close = 0;
					for (const Unit& U : Game.Pack)
						if (Distance(U.Pos, T.Pos) < std::max(200.f, std::min(400.f, T.Reach())))
							Close += U.Boss() ? 6 : 1;
					if (Close >= (Cfg.Skill >= 2 ? 5 : 1)) Game.Use(I, Slot);
				}
		}
	};

	struct RunRes
	{
		bool Won = false, Stuck = false, JobDone = false;
		int Wave = 0, Life = 0, Coins = 0, Has = 0, Needs = 1;
		float Clock = 0;
	};

	RunRes RunOne(int Map, int Level, int Rule, unsigned Seed, const Rules& Tune, const BotCfg& Cfg, const Job* TrackJob = nullptr)
	{
		Match G;
		G.Tune = Tune;
		G.Begin(Map, Level, Rule, Seed);
		Bot B{ G, Cfg, std::mt19937(Seed * 2654435761u + 17u), Seed, {} };
		RunRes Out;
		while (!G.Finished())
		{
			B.Shop();
			B.PickPrize();
			if (Cfg.bCrateMode && !G.Parcels.empty() && G.Hired() >= 0)
			{
				for (int Wait = 0; Wait < 180 && !G.Parcels.empty(); ++Wait)
				{
					if (Wait % 15 == 0) B.Act(true);
					G.Advance(1. / 30.);
				}
			}
			if (!G.Send()) break;
			int Frames = 0, WaveFrames = 0, CurWave = G.Wave;
			while (G.State == Phase::Running)
			{
				++Frames;
				if (G.Wave != CurWave) { CurWave = G.Wave; WaveFrames = 0; }
				++WaveFrames;
				if (Frames % 15 == 0) B.Act(true);
				if (G.Rule().Nonstop && Frames % 60 == 0) { B.Shop(); B.PickPrize(); }
				G.Advance(1. / 30.);
				if (WaveFrames > 30 * 400)
				{
					Out.Stuck = true;
					Out.Wave = G.Wave;
					return Out;
				}
			}
			if (Cfg.bEndless && G.State == Phase::Won)
			{
				G.Endless = true;
				G.State = Phase::Ready;
			}
			if (Cfg.StopWave > 0 && G.Wave >= Cfg.StopWave) break;
			if (Cfg.bRichMode && G.Book.Richest >= Cfg.RichTarget) break;
			if (TrackJob && Cfg.bToppleMode && G.Book.Toppled >= TrackJob->Much) break;
		}
		Out.Won = G.State == Phase::Won || G.Endless;
		Out.Wave = G.Wave;
		Out.Life = G.Life;
		Out.Coins = G.Coins;
		Out.Clock = G.Book.Clock;
		if (TrackJob)
		{
			const Progress P = Judge(*TrackJob, G);
			Out.JobDone = P.Done;
			Out.Has = P.Has;
			Out.Needs = P.Needs;
		}
		return Out;
	}

	// 1. Special rules sweep: all 13 rules x 4 levels (bot 1 & bot 2), plus per-island screen
	void AuditRules(int Games, int OnlyLevel, int OnlySkill = -1, int OnlyRule = -1)
	{
		WarmWaves();
		const int L0 = OnlyLevel >= 0 ? OnlyLevel : 0;
		const int L1 = OnlyLevel >= 0 ? OnlyLevel : Levels - 1;
		const int S0 = OnlySkill >= 0 ? OnlySkill : 1;
		const int S1 = OnlySkill >= 0 ? OnlySkill : 2;
		const int R0 = OnlyRule >= 0 ? OnlyRule : 0;
		const int R1 = OnlyRule >= 0 ? OnlyRule : Twisted - 1;
		for (int Skill = S0; Skill <= S1; ++Skill)
		{
			std::printf("\n=== SPECIAL RULES (bot %d, %d games per rule/level across all %d islands) ===\n", Skill, Games, Maps);
			for (int L = L0; L <= L1; ++L)
			{
				std::printf("\n-- Level %d (%d waves) --\n", L, Grades[L].Waves);
				std::printf("%-18s %7s %7s %6s %6s  %s\n", "Rule", "Won%", "Wave", "Life", "Stuck", "Per-island worst/best (win%)");
				for (int R = R0; R <= R1; ++R)
				{
					std::vector<RunRes> Res(static_cast<size_t>(Games));
					Spread(Games, [&](int J)
					{
						BotCfg Cfg; Cfg.Skill = Skill;
						Res[size_t(J)] = RunOne(J % Maps, L, R, unsigned(J) * 7919u + 1u, Rules(), Cfg);
					});
					int Won = 0, Stuck = 0;
					double Wv = 0, Lf = 0;
					int IslWon[Maps] = {}, IslCnt[Maps] = {};
					for (int J = 0; J < Games; ++J)
					{
						const auto& X = Res[size_t(J)];
						Won += X.Won; Stuck += X.Stuck; Wv += X.Wave; Lf += X.Life;
						IslWon[J % Maps] += X.Won; IslCnt[J % Maps]++;
					}
					int WorstI = 0, BestI = 0;
					double WorstP = 200, BestP = -1;
					for (int M = 0; M < Maps; ++M) if (IslCnt[M])
					{
						const double P = 100.0 * IslWon[M] / IslCnt[M];
						if (P < WorstP) { WorstP = P; WorstI = M; }
						if (P > BestP) { BestP = P; BestI = M; }
					}
					std::printf("%-18s %6.1f%% %7.1f %6.1f %6d  worst=%s(%.0f%%) best=%s(%.0f%%)\n",
						Twists[R].Name, 100.0 * Won / Games, Wv / Games, Lf / Games, Stuck,
						Islands[WorstI].Name, WorstP, Islands[BestI].Name, BestP);
					std::fflush(stdout);
				}
			}
		}
	}

	// 2. Per-island matrix for selected rules/levels (exact 200 games per (rule, island, level))
	void AuditRuleIsland(int Rule, int Level, int Games, int Skill, int FromMap = 0, int ToMap = Maps - 1)
	{
		WarmWaves();
		std::printf("\n=== RULE '%s' (%d) Level %d Bot %d (%d games per island) ===\n", Twists[Rule].Name, Rule, Level, Skill, Games);
		for (int M = std::max(0, FromMap); M <= std::min(Maps - 1, ToMap); ++M)
		{
			std::vector<RunRes> Res(static_cast<size_t>(Games));
			Spread(Games, [&](int J)
			{
				BotCfg Cfg; Cfg.Skill = Skill;
				Res[size_t(J)] = RunOne(M, Level, Rule, unsigned(J) * 7919u + 1u, Rules(), Cfg);
			});
			int Won = 0, Stuck = 0; double Wv = 0;
			for (const auto& X : Res) { Won += X.Won; Stuck += X.Stuck; Wv += X.Wave; }
			std::printf("  %-18s won %5.1f%% (%3d/%d)  avg_wave %4.1f/%d  stuck %d\n",
				Islands[M].Name, 100.0 * Won / Games, Won, Games, Wv / Games, WavesOn(M, Level), Stuck);
			std::fflush(stdout);
		}
	}

	// 3. Game of the Day analysis
	void AuditDaily(int Games)
	{
		WarmWaves();
		std::printf("\n=== GAME OF THE DAY STRUCTURE (days 0..9999) ===\n");
		int MapCnt[Maps] = {}, LvlCnt[Levels] = {}, RuleCnt[Twisted] = {};
		std::set<std::tuple<int,int,int>> Combos;
		int Period = -1;
		const Dare D0 = Daily(0);
		for (int D = 0; D < 10000; ++D)
		{
			const Dare X = Daily(D);
			MapCnt[X.Map]++; LvlCnt[X.Level]++; RuleCnt[X.Play]++;
			Combos.insert({ X.Map, X.Level, X.Play });
			if (D > 0 && Period < 0 && X.Map == D0.Map && X.Level == D0.Level && X.Play == D0.Play) Period = D;
		}
		std::printf("Cycle length for (Map,Level,Play): %d days, unique triples: %zu (of %d*%d*%d=%d)\n",
			Period, Combos.size(), Maps, Levels, Twisted - 1, Maps * Levels * (Twisted - 1));
		std::printf("Maps hit: ");
		for (int M = 0; M < Maps; ++M) std::printf("%s=%d ", Islands[M].Name, MapCnt[M]);
		std::printf("\nLevels hit: ");
		for (int L = 0; L < Levels; ++L) std::printf("L%d=%d ", L, LvlCnt[L]);
		std::printf("\nRules hit: ");
		for (int R = 0; R < Twisted; ++R) std::printf("%s=%d ", Twists[R].Name, RuleCnt[R]);
		std::printf("\n");

		// Measure all 12 rules on Hard Daily (bot 1 & bot 2, no workshop, no souvenirs) across reachable maps,
		// plus specific brutal Daily triples (Expert maps + Hard + No mercy / Pay cut / Hot sand / Big trouble / Piggy bank)
		std::printf("\n=== HARD DAILY SPOT CHECKS (%d games each, no workshop/souvenirs, bot 2) ===\n", Games);
		const std::vector<std::tuple<int,int,int>> Checks = {
			{ 10, 2, 12 }, // Short Cut, Hard, No mercy
			{ 11, 2, 12 }, // Four Winds, Hard, No mercy
			{ 7,  2, 12 }, // Slippery Slope, Hard, No mercy
			{ 9,  2, 12 }, // Rush Hour, Hard, No mercy
			{ 0,  2, 12 }, // Sunscreen Bay, Hard, No mercy
			{ 10, 2, 1  }, // Short Cut, Hard, Pay cut
			{ 11, 2, 1  }, // Four Winds, Hard, Pay cut
			{ 10, 2, 5  }, // Short Cut, Hard, Hot sand
			{ 11, 2, 5  }, // Four Winds, Hard, Hot sand
			{ 10, 2, 2  }, // Short Cut, Hard, Piggy bank
			{ 11, 2, 2  }, // Four Winds, Hard, Piggy bank
			{ 10, 2, 6  }, // Short Cut, Hard, Special delivery
			{ 10, 2, 9  }, // Short Cut, Hard, Wind and water
			{ 11, 2, 10 }, // Four Winds, Hard, Locals only
			{ 10, 2, 11 }, // Short Cut, Hard, Lucky dip
			{ 0,  0, 2  }, // Sunscreen Bay, Easy, Piggy bank
			{ 0,  0, 3  }, // Sunscreen Bay, Easy, No breaks
			{ 0,  0, 8  }, // Sunscreen Bay, Easy, Small crew
			{ 0,  0, 9  }, // Sunscreen Bay, Easy, Wind and water
		};
		for (auto [M, L, R] : Checks)
		{
			const bool bReach = Combos.count({ M, L, R }) > 0;
			std::vector<RunRes> Res(static_cast<size_t>(Games));
			Spread(Games, [&](int J)
			{
				BotCfg Cfg; Cfg.Skill = 2;
				Res[size_t(J)] = RunOne(M, L, R, unsigned(J) * 7919u + 1u, Rules(), Cfg);
			});
			int Won = 0, Stuck = 0; double Wv = 0;
			for (const auto& X : Res) { Won += X.Won; Stuck += X.Stuck; Wv += X.Wave; }
			std::printf("  %-16s L%d %-17s reach=%d  won %5.1f%% (%3d/%d)  avg_wave %4.1f  stuck %d\n",
				Islands[M].Name, L, Twists[R].Name, int(bReach), 100.0 * Won / Games, Won, Games, Wv / Games, Stuck);
			std::fflush(stdout);
		}
	}

	// 4. Piggy bank purse vs actual normal earned XP per (island, level)
	void AuditPiggyXP()
	{
		WarmWaves();
		std::printf("\n=== PIGGY BANK PURSE VS NORMAL TOTAL XP EARNED ===\n");
		std::printf("%-18s %8s %8s %8s %8s\n", "Island", "L0(3600)", "L1(7000)", "L2(13k)", "L3(20k)");
		for (int M = 0; M < Maps; ++M)
		{
			std::printf("%-18s", Islands[M].Name);
			for (int L = 0; L < Levels; ++L)
			{
				int Earned = Grades[L].Coins;
				const int LastW = WavesOn(M, L);
				for (int W = 1; W <= LastW; ++W)
				{
					const Set& S = WaveAt(W, M);
					for (const Group& G : S.Groups)
					{
						Earned += Visitors[G.Type].Bounty * G.Count;
						if (G.Type == Carrier) Earned += 4 * Visitors[Kid].Bounty * G.Count;
						if (G.Type == Twins) Earned += Visitors[Twins].Bounty * G.Count;
					}
					if (W < LastW) Earned += 62 + W * 5;
				}
				std::printf(" %8d", Earned);
			}
			std::printf("\n");
		}
	}

	// 5. All 52 Island Jobs: passive (bot 1 & bot 2) + targeted (empty shop & full shop)
	BotCfg MakeJobBot(const Job& J, int Map)
	{
		BotCfg Cfg;
		Cfg.Skill = 2;
		switch (J.What)
		{
		case Task::Dry: Cfg.bDryMode = true; break;
		case Task::Few: Cfg.Cap = J.Much; break;
		case Task::Kinds:
			if (J.Much == 1) Cfg.AllowedKinds = { Light };
			else if (J.Much == 2) Cfg.AllowedKinds = { Cannon, Light };
			else Cfg.AllowedKinds = { Cannon, Zap, Light };
			break;
		case Task::NoSea: Cfg.bUseSea = false; break;
		case Task::Small: Cfg.MaxTier = 4; break;
		case Task::Quick: Cfg.bQuickMode = true; break;
		case Task::Hands: Cfg.bDrive = false; break;
		case Task::Ram: Cfg.bRamMode = true; break;
		case Task::Crates: Cfg.bCrateMode = true; break;
		case Task::Merge: Cfg.bMergeFocus = true; Cfg.MergeTarget = J.Much; break;
		case Task::Topple: Cfg.bToppleMode = true; break;
		case Task::Rich: Cfg.bRichMode = true; Cfg.RichTarget = J.Much; break;
		case Task::Wave: Cfg.bEndless = true; Cfg.StopWave = J.Much; break;
		}
		(void)Map;
		return Cfg;
	}

	void AuditJobs(int Games, int MapFrom = 0, int MapTo = Maps - 1)
	{
		WarmWaves();
		std::printf("\n=== ISLAND JOBS [%d..%d] (%d games each) ===\n", MapFrom, MapTo, Games);
		std::printf("%-16s %-22s %-8s L  | PassB1  PassB2 | Tgt0(win)  TgtFull(win) | AvgHas/Need  AvgMin\n",
			"Island", "Job", "Task");
		const char* TNames[] = { "Dry", "Few", "Kinds", "NoSea", "Small", "Quick", "Hands", "Ram", "Crates", "Merge", "Topple", "Rich", "Wave" };
		Rules FullShop;
		FullShop.Shop = Everything;
		FullShop.Gifts = (1u << Souvenirs) - 1;

		// Precompute passive B1 and B2 once per unique (Map, Level) that has at least one job.
		std::map<std::pair<int,int>, std::array<int, JobsEach>> PassB1Cache, PassB2Cache;
		for (int M = MapFrom; M <= MapTo && M < Maps; ++M)
		{
			std::set<int> Lvls;
			for (int JIdx = 0; JIdx < JobsEach; ++JIdx) Lvls.insert(Jobs[M][JIdx].Level);
			for (int L : Lvls)
			{
				for (int Pass = 0; Pass < 2; ++Pass)
				{
					BotCfg Cfg; Cfg.Skill = Pass ? 2 : 1; Cfg.bDrive = Pass == 1;
					std::vector<std::array<int, JobsEach>> PerGame(static_cast<size_t>(Games));
					Spread(Games, [&](int I)
					{
						Match G;
						G.Begin(M, L, 0, unsigned(I) * 7919u + 1u);
						Bot B{ G, Cfg, std::mt19937((unsigned(I) * 7919u + 1u) * 2654435761u + 17u), unsigned(I) * 7919u + 1u, {} };
						while (!G.Finished())
						{
							B.Shop(); B.PickPrize();
							if (!G.Send()) break;
							int Frames = 0;
							while (G.State == Phase::Running)
							{
								if (++Frames % 15 == 0) B.Act(true);
								G.Advance(1. / 30.);
								if (Frames > 30 * 400) break;
							}
						}
						for (int JIdx = 0; JIdx < JobsEach; ++JIdx)
							PerGame[size_t(I)][size_t(JIdx)] = Judge(Jobs[M][JIdx], G).Done ? 1 : 0;
					});
					std::array<int, JobsEach> Sum{};
					for (const auto& A : PerGame) for (int JIdx = 0; JIdx < JobsEach; ++JIdx) Sum[size_t(JIdx)] += A[size_t(JIdx)];
					(Pass ? PassB2Cache : PassB1Cache)[{ M, L }] = Sum;
				}
			}

			for (int JIdx = 0; JIdx < JobsEach; ++JIdx)
			{
				const Job& J = Jobs[M][JIdx];
				const int L = J.Level;
				const int Pass1 = PassB1Cache[{ M, L }][size_t(JIdx)];
				const int Pass2 = PassB2Cache[{ M, L }][size_t(JIdx)];
				int Tgt0 = 0, Tgt0W = 0, TgtF = 0, TgtFW = 0;
				double AvgHas = 0, AvgClk = 0;
				int Needs = 1;

				auto Eval = [&](const BotCfg& Cfg, const Rules& Tune, int& DoneOut, int& WonOut, double* HasOut = nullptr, double* ClkOut = nullptr)
				{
					std::vector<RunRes> Res(static_cast<size_t>(Games));
					Spread(Games, [&](int I)
					{
						Res[size_t(I)] = RunOne(M, L, 0, unsigned(I) * 7919u + 1u, Tune, Cfg, &J);
					});
					int D = 0, W = 0; double H = 0, C = 0;
					for (const auto& X : Res) { D += X.JobDone; W += X.Won; H += X.Has; C += X.Clock; Needs = X.Needs; }
					DoneOut = D; WonOut = W;
					if (HasOut) *HasOut = H / Games;
					if (ClkOut) *ClkOut = C / Games / 60.0;
				};

				const BotCfg Tgt = MakeJobBot(J, M);
				Eval(Tgt, Rules(), Tgt0, Tgt0W, &AvgHas, &AvgClk);
				Eval(Tgt, FullShop, TgtF, TgtFW);

				std::printf("%-16s %-22s %-6s%2d %d | %5.1f%%  %5.1f%% | %5.1f%%(%3.0f) %5.1f%%(%3.0f) | %6.1f/%-5d %5.1fm\n",
					Islands[M].Name, J.Name, TNames[int(J.What)], J.Much, L,
					100.0 * Pass1 / Games, 100.0 * Pass2 / Games,
					100.0 * Tgt0 / Games, 100.0 * Tgt0W / Games,
					100.0 * TgtF / Games, 100.0 * TgtFW / Games,
					AvgHas, Needs, AvgClk);
				std::fflush(stdout);
			}
		}
	}

	void AuditKinds1(int Games)
	{
		WarmWaves();
		std::printf("\n=== ONE TRICK PONY (Flip-Flop Easy, single tower kind, %d games each) ===\n", Games);
		const Job& J = Jobs[4][0];
		for (int K = 0; K < Kinds; ++K)
		{
			BotCfg Cfg; Cfg.Skill = 2; Cfg.AllowedKinds = { K };
			std::vector<RunRes> Res(static_cast<size_t>(Games));
			Spread(Games, [&](int I) { Res[size_t(I)] = RunOne(4, 0, 0, unsigned(I) * 7919u + 1u, Rules(), Cfg, &J); });
			int D = 0; double Wv = 0;
			for (const auto& X : Res) { D += X.JobDone; Wv += X.Wave; }
			std::printf("  %-16s done %5.1f%% (%3d/%d)  avg_wave %4.1f\n", Kits[K].Name, 100.0 * D / Games, D, Games, Wv / Games);
			std::fflush(stdout);
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "all";
	const int Games = argc > 2 ? std::max(1, std::atoi(argv[2])) : 200;
	if (Mode == "rules") AuditRules(Games, argc > 3 ? std::atoi(argv[3]) : -1, argc > 4 ? std::atoi(argv[4]) : -1, argc > 5 ? std::atoi(argv[5]) : -1);
	else if (Mode == "rule-island") AuditRuleIsland(argc > 2 ? std::atoi(argv[2]) : 12, argc > 3 ? std::atoi(argv[3]) : 2, argc > 4 ? std::atoi(argv[4]) : 200, argc > 5 ? std::atoi(argv[5]) : 2, argc > 6 ? std::atoi(argv[6]) : 0, argc > 7 ? std::atoi(argv[7]) : Maps - 1);
	else if (Mode == "daily") AuditDaily(Games);
	else if (Mode == "piggy") AuditPiggyXP();
	else if (Mode == "jobs") AuditJobs(Games, argc > 3 ? std::atoi(argv[3]) : 0, argc > 4 ? std::atoi(argv[4]) : Maps - 1);
	else if (Mode == "kinds1") AuditKinds1(Games);
	else
	{
		AuditPiggyXP();
		AuditDaily(Games);
		AuditRules(Games, -1);
		AuditJobs(Games);
	}
	return 0;
}
