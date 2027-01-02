// Standalone harness for the overhead mode. Build with the game's TideDefense, TideTowers, TideRiders and TideIslands.cpp, no Unreal headers needed.
#include "TideCareer.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include "TideMoreIslands.h"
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
	/** What share of the game a tower built at P sees that bit of road, with this reach on flat ground. Turntables and hills count. */
	struct Sight
	{
		int Map; std::vector<Point> At; float Reach;
		Sight(const Match& G, Point P, float R) : Map(G.Map), At(Stations(G.Map,P)), Reach(R * G.View(P)) {}
		float Sees(Point Road, float Share = 1) const
		{
			if (At.size() == 1) return Distance(At[0],Road) < Reach*Share && !Hedged(Map,At[0],Road) ? 1.f : 0.f;
			int N = 0; for (const Point& A : At) N += Distance(A,Road) < Reach*Share;
			return float(N) / float(At.size());
		}
	};
	/** On an island of rocks: the middle of every rock a tower still fits on. */
	std::vector<Point> Rocks(const Match& G)
	{
		std::vector<Point> Out;
		if (CustomOf(G.Map).What == Quirk::Rocks) for (const Strip& S : Islands[G.Map].Land) if (const Point P = G.Snap(S.A); G.Ground(P) == Site::Clear) Out.push_back(P);
		return Out;
	}
	/** The best of a few random places: near as much road as it gets, on whichever road has the least cover so far. */
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials, float Reach)
	{
		const std::vector<Trail>& AllExtra = ExtraAllRoads(Game.Map);
		const std::vector<Trail>& Roads = AllExtra.empty() ? Game.Roads : AllExtra;
		std::vector<float> Need;
		for (const Trail& R : Roads)
		{
			float Cover = 1;
			for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos,R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best;
		float Top = -1;
		const std::vector<Point> Bare = Rocks(Game);
		for (int N = 0; N < Trials; ++N)
		{
			Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
			if (!Bare.empty()) P = Bare[Dice() % Bare.size()];
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			const Sight See(Game,P,Reach);
			for (size_t I = 0; I < Need.size(); ++I)
				for (float S = 0; S < Roads[I].Length; S += 30) Score += Need[I] * See.Sees(Roads[I].At(S),.95f);
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}
	/** How far the riders of one wave came, as a share of their road: the one who came furthest, and all of them on average, plus lives leaked in that wave. */
	struct Went { int Wave = 0, Towers = 0, Life = 0; float Front = 0, Middle = 0; int Leaked = 0; };
	/** What a player has to do or may not do, to see what one thing is worth. */
	struct Duty
	{
		int Must = -1, Side = -1, Never = -1, Star = -1; // One more of this tower, always along this path. None of that one. This hero.
		int Pair = -1; bool bFuse = true, bGnome = false; // Both towers of this recipe side by side, merged or left as they are.
		int Tier = -1, Gift = 0; // This talent at this level, always. -2 takes none at all.
	};
	/** Five players. 0 builds anywhere and upgrades anything. 1 looks for good places and sticks to a path. 2 also mixes its towers, finishes paths, merges and sets off abilities when it pays. 3 plays like 2, but only ever has four towers beside the first quarter of the road. 4 plays like a good human: reads upcoming waves, places on strong squares past the swim-ring zone, saves for big steps and merges, covers flyers/hidden/sleepers, and drives the car purposefully. */
	struct Player
	{
		Match& Game;
		int Skill;
		std::mt19937 Dice;
		unsigned Hero;
		std::vector<int> Path = {}; // The one each tower is to finish, by Id.
		int Cap = 0, Same = -1, Row = -1; // For counting: so many towers at most, only this one, and only this path of it.
		Duty Do = {};
		int LastCarPri = 99, CarWait = 0;

		struct Forecast
		{
			bool FlyNow = false, FlySoon = false, BalloonSoon = false;
			bool HideNow = false, HideSoon = false;
			bool ArmourNow = false, ArmourSoon = false;
			bool SleepSoon = false, BossNow = false, BossSoon = false;
			bool FastSoon = false, BaggageNow = false;
			int Blind = -1;
		};
		Forecast ReadAhead() const
		{
			Forecast F;
			F.Blind = Game.Blind();
			const int First = Game.Wave + 1;
			const int LastW = Game.Endless ? First + 2 : std::min(Game.Last(), First + 2);
			for (int W = First; W <= LastW; ++W)
			{
				const Set& S = WaveAt(W, Game.Map);
				const bool bNext = (W == First);
				for (const Group& G : S.Groups)
				{
					const Visitor& V = Visitors[G.Type];
					if (V.Is(Flies)) { F.FlySoon = true; if (bNext) F.FlyNow = true; }
					if (G.Type == Balloon) F.BalloonSoon = true;
					if (V.Is(Hides)) { F.HideSoon = true; if (bNext) F.HideNow = true; }
					if (V.Is(Armoured) || V.Armour > 0 || G.Type == Pans) { F.ArmourSoon = true; if (bNext) F.ArmourNow = true; }
					if (G.Type == Lullaby || G.Type == King) F.SleepSoon = true;
					if (V.Is(Chief)) { F.BossSoon = true; if (bNext) F.BossNow = true; }
					if (G.Type == Baggage && bNext) F.BaggageNow = true;
					if (G.Type == Kid || G.Type == Roller || G.Type == Leader || G.Type == Chain || G.Type == Melon) F.FastSoon = true;
				}
			}
			if (Game.Rule().Boxes) { F.HideNow = true; F.HideSoon = true; }
			if (Game.Map == 7 && Game.Wave >= 10) F.SleepSoon = true; // Slippery Slope avalanche
			return F;
		}
		static bool CanPairTypes(int A, int B)
		{
			for (int I = 0; I < Merges; ++I)
				if ((Recipes[I].A == A && Recipes[I].B == B) || (Recipes[I].B == A && Recipes[I].A == B)) return true;
			return false;
		}
		void SetPath4(unsigned Id, int Side)
		{
			while (Path.size() <= Id) Path.push_back(Row >= 0 ? Row : 0);
			Path[Id] = Row >= 0 ? Row : Side;
		}
		int PathOf4(const Structure& T)
		{
			if (T.Merge >= 0) return 0;
			if (Row >= 0) return Row;
			if (Do.Side >= 0 && T.Type == Do.Must) return Do.Side;
			if (T.Id < Path.size()) return Path[T.Id];
			const int Default = (T.Type == Light || T.Type == Ice || T.Type == Urchin) ? 1 : 0;
			SetPath4(T.Id, Default);
			return Default;
		}
		bool HasSight4() const
		{
			for (const auto& T : Game.Towers)
			{
				if (T.Sight) return true;
				if (T.Has(Light))
				{
					if ((T.Type == Light && T.B >= 2) || (T.Merge >= 0 && T.Mate.Type == Light && T.Mate.B >= 2)) return true;
				}
			}
			return false;
		}
		int CountType4(int Type) const
		{
			int N = 0;
			for (const auto& T : Game.Towers) if (T.Star < 0 && T.Has(Type)) ++N;
			return N;
		}
		int CountAir4() const
		{
			int N = 0;
			for (const auto& T : Game.Towers)
			{
				if (T.Star >= 0 || T.Type == Bank || T.Type == Volume) continue;
				if (T.High || Kits[T.Type].Air || (T.Merge >= 0 && Kits[T.Mate.Type].Air)) ++N;
			}
			return N;
		}
		int UncoveredRoad4() const
		{
			const int DryR = Game.Dry();
			int Worst = -1;
			float Low = 1e9f;
			for (int R = 0; R < int(Game.Roads.size()); ++R)
			{
				float Cov = 0;
				const Trail& Tr = Game.Roads[size_t(R)];
				for (const auto& T : Game.Towers)
				{
					if (T.Star >= 0 || T.Type == Bank || T.Type == Volume) continue;
					const float Re = T.Reach();
					for (float S = Tr.Length * .25f; S < Tr.Length * .94f; S += 45.f)
						if (Distance(T.Pos, Tr.At(S)) < Re * .95f) Cov += 1.f + .35f * float(T.Top());
				}
				if (DryR >= 0 && R == DryR) Cov *= .7f;
				if (Cov < Low) { Low = Cov; Worst = R; }
			}
			return Low < 2.5f ? Worst : -1;
		}
		Point Place4(int Type, int Side, bool bHero = false)
		{
			const float BaseReach = bHero ? Cast[Type].Reach : Kits[Type].Reach + (Type == Cannon && Side == 1 ? 40.f : Type == Ice && Side == 1 ? 45.f : Type == Volume ? 40.f : 0.f);
			const bool bSupport = !bHero && (Type == Volume || Type == Bank);
			std::vector<Point> Cands;
			Cands.reserve(450);
			// Always evaluate every free special square first.
			for (int Q = 0; Q < int(Islands[Game.Map].Squares.size()); ++Q)
				if (Game.Free(Q) && Game.Ground(Islands[Game.Map].Squares[size_t(Q)].At) == Site::Clear)
					Cands.push_back(Islands[Game.Map].Squares[size_t(Q)].At);
			for (const Point& P : Rocks(Game)) Cands.push_back(P);
			// Deterministic coarse grid covering the whole island.
			for (float X = 148.f; X <= 1340.f; X += 52.f)
				for (float Y = 192.f; Y <= 896.f; Y += 52.f)
				{
					const Point P{ X, Y };
					if (Game.Ground(P) == Site::Clear) Cands.push_back(P);
				}
			// Ring around existing towers for merge / aura synergy.
			for (const auto& T : Game.Towers)
			{
				if (T.Star >= 0) continue;
				const bool bWantNear = bSupport || Type == Light || (T.Merge < 0 && CanPairTypes(T.Type, Type));
				if (!bWantNear) continue;
				for (const float Rad : { 108.f, 165.f, 220.f })
					for (int A = 0; A < 8; ++A)
					{
						const float Ang = float(A) * 0.785398f;
						const Point P{ T.Pos.X + std::cos(Ang) * Rad, T.Pos.Y + std::sin(Ang) * Rad };
						if (Game.Ground(P) == Site::Clear) Cands.push_back(P);
					}
			}
			if (Cands.empty()) return Spot(Game, Dice, 70, BaseReach);

			// Compute per-road need across the effective damage zone (past 28% swim ring).
			const std::vector<Trail>& AllExtra = ExtraAllRoads(Game.Map);
			const std::vector<Trail>& ScoreRoads = AllExtra.empty() ? Game.Roads : AllExtra;
			std::vector<float> Need(ScoreRoads.size(), 1.f);
			const int DryR = Game.Dry();
			const int PickR = Game.Chosen(Game.Wave + 1);
			for (size_t I = 0; I < ScoreRoads.size(); ++I)
			{
				float Cover = 1.f;
				const Trail& R = ScoreRoads[I];
				for (const auto& T : Game.Towers)
				{
					if (T.Star >= 0 || T.Type == Bank || T.Type == Volume) continue;
					const float Re = T.Reach();
					for (float S = R.Length * .25f; S < R.Length * .95f; S += 60.f)
						if (Distance(T.Pos, R.At(S)) < Re) Cover += 1.f + .25f * float(T.Top());
				}
				Need[I] = 1.f / (Cover * std::sqrt(Cover));
				if (DryR >= 0 && int(I) == DryR) Need[I] *= 1.35f;
				if (PickR >= 0 && int(I) == PickR) Need[I] *= 1.15f;
			}

			// Compute centroid of existing combat towers for support placement.
			Point Core{ 740.f, 545.f };
			int CoreN = 0;
			if (bSupport)
			{
				Point Sum{ 0.f, 0.f };
				for (const auto& T : Game.Towers) if (T.Star < 0 && T.Type != Bank && T.Type != Volume) { Sum = Sum + T.Pos; ++CoreN; }
				if (CoreN > 0) Core = Sum * (1.f / float(CoreN));
			}

			const auto Eval = [&](Point Raw) -> float
			{
				const Point P = Game.Snap(Raw);
				const int Sq = Game.Square(P);
				const int SqKind = Sq >= 0 ? Islands[Game.Map].Squares[size_t(Sq)].Kind : NoSign;

				if (bSupport)
				{
					const float AuraR = (Type == Volume) ? 235.f : 168.f;
					float Score = 0.f;
					int Covered = 0;
					for (const auto& T : Game.Towers)
					{
						if (T.Star >= 0 || T.Type == Bank || T.Type == Volume) continue;
						const float D = Distance(P, T.Pos);
						if (D <= AuraR) { Score += 12.f + float(T.Paid) * .025f; ++Covered; }
						else if (D <= AuraR + 60.f) Score += 2.f;
					}
					if (CoreN > 0) Score -= Distance(P, Core) * .012f;
					float RoadNear = 0.f;
					for (const Trail& R : ScoreRoads)
						for (float S = R.Length * .30f; S < R.Length * .85f; S += 70.f)
							if (Distance(P, R.At(S)) < AuraR) RoadNear += .35f;
					Score += std::min(8.f, RoadNear);
					if (SqKind == ForCrowds || SqKind == ForStrong || SqKind == ForFlyers || SqKind == ForXp) Score -= 18.f;
					if (SqKind == ForFar && Type == Volume) Score += 10.f;
					if (Type == Volume && Covered == 0) Score -= 5.f;
					return Score;
				}

				const float EffReach = BaseReach * (SqKind == ForFar ? 1.25f : 1.f);
				const Sight See(Game, P, EffReach);
				float RoadScore = 0.f;
				int RoadsSeen = 0;
				const Island& Isl = Islands[Game.Map];
				for (size_t I = 0; I < ScoreRoads.size(); ++I)
				{
					const Trail& R = ScoreRoads[I];
					float One = 0.f;
					const bool bRing = Events[Game.Map].What == Happens::Roundabout;
					const LoopSpan Span = bRing ? RingSpan(R) : LoopSpan{};
					for (float S = 0.f; S < R.Length; S += 40.f)
					{
						const float Seen = See.Sees(R.At(S), .94f);
						if (Seen <= 0) continue;
						const float Share = S / std::max(1.f, R.Length);
						float Zone = Share < .27f ? .28f : Share < .33f ? 1.15f : Share <= .84f ? 1.75f : Share <= .95f ? 1.25f : .75f;
						if (Isl.Fast.Pace > 1.05f && Share >= Isl.Fast.From - .15f && Share <= Isl.Fast.From + .12f) Zone *= 1.22f;
						if (bRing && std::abs(S - Span.Exit) < 180.f) Zone *= 1.15f;
						One += Zone * Seen;
					}
					if (One > 0.f) { ++RoadsSeen; RoadScore += One * Need[I]; }
				}
				// Strongly favor choke points / junctions that cover multiple roads at once (Twin Piers, Low Tide, Four Winds, King's Stage).
				if (RoadsSeen >= 2) RoadScore *= 1.f + .55f * float(RoadsSeen - 1);

				float Mult = 1.f;
				if (SqKind >= 0)
				{
					const bool bCrowd = !bHero && ((Type == Cannon && Side == 0) || (Type == Zap && Side == 0) || Type == Whirlpool || (Type == Ice && Side == 0) || (Type == Light && Side == 0) || Type == Ramp);
					const bool bStrong = bHero || (Type == Cannon && Side == 1) || (Type == Zap && Side == 1) || (Type == Ice && Side == 1) || Type == Crab || (Type == Urchin && Side == 1);
					const bool bAir = bHero || Kits[Type].Air;
					if (SqKind == ForXp && !bHero && (Type == Zap || Type == Cannon || Type == Whirlpool || Type == Light || Type == Urchin)) Mult *= 1.35f;
					else if (SqKind == ForCrowds && bCrowd) Mult *= 1.25f;
					else if (SqKind == ForStrong && bStrong) Mult *= 1.30f;
					else if (SqKind == ForFlyers && bAir) Mult *= 1.32f;
					else if (SqKind == ForFar) Mult *= 1.18f;
					else if (SqKind == ForSlow && !bHero && (Type == Cannon || Type == Zap || Type == Whirlpool || Type == Light)) Mult *= 1.18f;
				}

				int NearCount = 0;
				bool bNearPartner = false;
				for (const auto& T : Game.Towers)
				{
					const float D = Distance(P, T.Pos);
					if (T.Star < 0 && D <= NextDoor) ++NearCount;
					if (!bHero)
					{
						if (T.Has(Volume) && D <= T.Reach() * .96f) Mult *= 1.22f;
						if (T.Has(Light) && D <= T.Reach() - 92.f) Mult *= 1.10f;
						if (T.Has(Bank) && D <= T.Reach() * .96f) Mult *= 1.09f;
						if (T.Star < 0 && T.Merge < 0 && CanPairTypes(T.Type, Type) && D <= 255.f) bNearPartner = true;
					}
					else if (T.Star < 0 && D <= Cast[Type].Reach * .95f) Mult *= 1.08f;
				}
				if (bNearPartner) Mult *= 1.24f;
				if (!bHero && Type == Light)
				{
					// Lighthouse B2 gives Sight to every tower within Reach - 90 (~200px).
					int Helped = 0;
					for (const auto& T : Game.Towers) if (T.Star < 0 && T.Type != Bank && T.Type != Volume && Distance(P, T.Pos) <= 198.f) ++Helped;
					Mult *= 1.f + .09f * float(std::min(5, Helped));
				}
				if (!bHero && Game.Won(Prize::Neighbours) && NearCount > 0) Mult *= 1.f + .04f * float(std::min(4, NearCount));
				if (!bHero && Game.Won(Prize::Lonely) && NearCount == 0) Mult *= 1.22f;

				return RoadScore * Mult;
			};

			Point Best = Cands.front();
			float Top = -1e9f;
			for (const Point& C : Cands)
			{
				// Small +/-3% human placement variation so different seeds test slightly different strong layouts.
				const float Jitter = 0.97f + 0.06f * float(Dice() % 1000) / 1000.f;
				const float V = Eval(C) * Jitter;
				if (V > Top) { Top = V; Best = C; }
			}
			// Fine local search around the best candidate.
			const Point Center = Best;
			float ExactTop = Eval(Best);
			for (int DX = -18; DX <= 18; DX += 18)
				for (int DY = -18; DY <= 18; DY += 18)
				{
					const Point P{ Center.X + float(DX), Center.Y + float(DY) };
					if (Game.Ground(P) != Site::Clear) continue;
					const float V = Eval(P);
					if (V > ExactTop) { ExactTop = V; Best = P; }
				}
			return Best;
		}
		int PickPrize4() const
		{
			const bool bEarly = Game.Wave <= 15;
			const bool bLowLife = Game.Life * 2 < Game.Full;
			int UnmergedPairs = 0;
			for (int A = 0; A < int(Game.Towers.size()); ++A)
				for (int B = A + 1; B < int(Game.Towers.size()); ++B)
					if (Game.Towers[size_t(A)].Star < 0 && Game.Towers[size_t(B)].Star < 0 &&
						Game.Towers[size_t(A)].Merge < 0 && Game.Towers[size_t(B)].Merge < 0 &&
						CanPairTypes(Game.Towers[size_t(A)].Type, Game.Towers[size_t(B)].Type)) ++UnmergedPairs;
			const auto Score = [&](Prize P) -> int
			{
				switch (P)
				{
				case Prize::Overtime: return 100;
				case Prize::Heavy: return 98;
				case Prize::Neighbours: return 95;
				case Prize::Ice: return 92;
				case Prize::Sale: return bEarly ? 105 : 75;
				case Prize::Tips: return bEarly ? 108 : 70;
				case Prize::Piggy: return bEarly ? 96 : 62;
				case Prize::Bosses: return 90;
				case Prize::Straw: return 88;
				case Prize::Applause: return 86;
				case Prize::Domino: return 84;
				case Prize::Pit: return 80;
				case Prize::Arms: return 78;
				case Prize::Crates: return bEarly ? 82 : 66;
				case Prize::Sea: return 74;
				case Prize::Echo: return 72;
				case Prize::Glue: return UnmergedPairs > 0 ? 76 : 30;
				case Prize::Frost: return 68;
				case Prize::Bumper: return 64;
				case Prize::Wanted: return bEarly ? 72 : 52;
				case Prize::Starter: return bEarly ? 85 : 35;
				case Prize::Breath: return bLowLife ? 94 : 50;
				case Prize::Lives: return bLowLife ? 89 : 40;
				case Prize::Lonely: return 10; // Bot 4 clusters around Volume/Light/Bank.
				default: return 0;
				}
			};
			int BestAt = 0, BestVal = -1;
			for (int I = 0; I < 3; ++I)
			{
				if (Game.Three[I] < 0) continue;
				const int V = Score(Prize(Game.Three[I]));
				if (V > BestVal) { BestVal = V; BestAt = I; }
			}
			return BestAt;
		}
		void SetAim4(Structure& T) const
		{
			if (T.Star >= 0) return;
			const int Side = T.Merge >= 0 ? T.Lead() : (T.Id < Path.size() ? Path[T.Id] : 0);
			const bool bStrong = (T.Type == Cannon && Side == 1) || (T.Type == Zap && Side == 1) ||
				(T.Type == Ice && Side == 1) || T.Type == Crab || (T.Type == Urchin && Side == 1) ||
				(T.Type == Bank && Side == 1);
			T.Prefer = bStrong ? Aim::Strong : Aim::First;
		}
		float WaveIncome4() const
		{
			const int W = Game.Wave + 1;
			const Set& S = WaveAt(W, Game.Map);
			float Inc = float(62 + W * 5);
			for (const Group& G : S.Groups) Inc += float(Visitors[G.Type].Bounty * G.Count);
			for (const auto& T : Game.Towers)
				if (T.Type == Bank) Inc += float(Rent(T.A)) + (T.A >= 2 ? std::min(45.f, float(W) * 1.1f) : 0.f);
			return Inc * std::max(.2f, Game.Pay());
		}
		bool UseLegends() const
		{
			static const bool bDisabled = std::getenv("TIDE_NO_LEGENDS") != nullptr;
			return !bDisabled && (Game.Level >= 3 || Game.Endless);
		}
		int LegendTarget4() const
		{
			if (!UseLegends() || (Game.Wave < 28 && !Game.Endless)) return -1;
			static constexpr int Order[Kinds] = { Cannon, Zap, Ice, Volume, Light, Urchin, Whirlpool, Crab, Ramp, Guard, Signpost, Shirt, Fan, Decoy, Bank };
			// Prefer an existing unmerged step-6 tower, then step-5.
			for (int MinStep = Steps; MinStep >= Steps - 1; --MinStep)
			{
				for (int KindIdx : Order)
				{
					if ((Game.Legends >> KindIdx & 1u) != 0) continue;
					for (int I = 0; I < int(Game.Towers.size()); ++I)
					{
						const Structure& T = Game.Towers[size_t(I)];
						if (T.Star < 0 && T.Merge < 0 && !T.bLegend && T.Type == KindIdx && T.Top() >= MinStep) return I;
					}
				}
			}
			return -1;
		}
		void Shop4()
		{
			const int RoadExtra = Game.Roads.size() >= 4 ? 2 : 0;
			const int LegendExtra = (UseLegends() && (Game.Wave >= 28 || Game.Endless)) ? 2 : 0;
			const int MostLimit = Game.Rule().Most ? Game.Rule().Most : (Cap ? Cap : (Game.Level >= 3 ? 9 : Game.Level >= 2 ? 8 : 7) + RoadExtra + LegendExtra);
			for (int Iter = 0; Iter < 60; ++Iter)
			{
				// 1. Hire a hero at wave 0: plays whichever hero this seed draws (like bots 0-2), using each hero's strengths.
				if (!(Cap && Same >= 0) && Game.Hired() < 0)
				{
					const int Star = Do.Star >= 0 ? Do.Star : int(Hero % Heroes);
					if (Game.Hire(Star, Place4(Star, 0, true)) < 0) return;
					continue;
				}
				const Forecast F = ReadAhead();
				const int Built = Game.Built();
				const bool bPanic = Game.Life * 3 <= Game.Full || Game.Life <= 4;
				const int MaxSave = bPanic ? Game.Coins : Game.Coins + int(WaveIncome4() * 2.3f) + 120;

				enum class ActKind { None, Build, Fuse, Upgrade, Ascend };
				ActKind Pick = ActKind::None;
				int Arg1 = -1, Arg2 = 0, Cost = 0;
				float BestScore = -1e9f;

				const auto OfferAct = [&](ActKind K, int A1, int A2, int Prc, float Sc, bool bAllowBigSave = false)
				{
					if (!bAllowBigSave && Prc > MaxSave && !Game.Afford(Prc)) return;
					if (Sc > BestScore) { BestScore = Sc; Pick = K; Arg1 = A1; Arg2 = A2; Cost = Prc; }
				};

				const auto WantBuild = [&](int Type, int Side, float Sc)
				{
					if (Type == Do.Never || !Game.Allows(Type) || Game.Crowded() || Built >= MostLimit) return;
					if (Same >= 0 && Type != Same) return;
					OfferAct(ActKind::Build, Type, Side, Game.Cost(Type), Sc);
				};

				// 2. Mandatory wave-driven counters and core roster.
				const int nCannon = CountType4(Cannon), nZap = CountType4(Zap), nIce = CountType4(Ice);
				const int nLight = CountType4(Light), nVol = CountType4(Volume), nBank = CountType4(Bank);
				const int nUrchin = CountType4(Urchin), nWhirl = CountType4(Whirlpool), nRamp = CountType4(Ramp);
				const int nCrab = CountType4(Crab), nFan = CountType4(Fan);
				const int nAir = CountAir4();
				const bool bSight = HasSight4();
				const int Uncov = UncoveredRoad4();
				int MaxCoreTier = 0, CoreUpgrades = 0;
				for (const auto& T : Game.Towers)
					if (T.Star < 0 && T.Type != Bank && T.Type != Volume)
					{
						MaxCoreTier = std::max(MaxCoreTier, T.Top());
						CoreUpgrades += T.A + T.B + (T.Merge >= 0 ? T.Mate.A + T.Mate.B : 0);
					}

				// Opening core: Cannon A + Zap A (hits air, wets + double shock, ready to fuse into Eel of Fortune).
				if (nCannon == 0) WantBuild(Cannon, 0, 5000.f);
				else if (nZap == 0) WantBuild(Zap, 0, 4800.f);

				// Early economy: Clamantha on Medium/Hard/Storm when enough waves remain (skip on King's Stage Storm blitz; wait for initial upgrades on Storm).
				const bool bWantBank = (Game.Last() >= 40 || (Game.Last() >= 30 && Game.Level < 3)) &&
					Game.Wave <= 12 && Game.Pay() > 0.f && !bPanic && (Game.Level < 3 || CoreUpgrades >= 2);
				if (nBank == 0 && Built >= 2 && bWantBank)
					WantBuild(Bank, 0, Game.Level >= 3 ? 3300.f : 4200.f);

				// Uncovered multi-road check (Twin Piers, Low Tide, Rush Hour, Four Winds, King's Stage).
				if (Uncov >= 0 && Built >= 2)
					WantBuild(nCannon <= nZap ? Cannon : Zap, 0, 4550.f);

				// Flyers counter (Kites, Balloons, Kite Captain).
				if ((F.Blind >= 0 && Visitors[F.Blind].Is(Flies)) || (F.FlyNow && nAir < 2) || (F.FlySoon && nAir < 2))
					WantBuild(nZap < nCannon ? Zap : Cannon, 0, F.FlyNow ? 4900.f : 4100.f);
				// On heavy flyer/balloon waves (Wave 23 King's Stage, Wave 29/35/45), build Fan (Path B Updraft -> nearby towers hit air + knocks flyers down).
				if (nFan == 0 && F.BalloonSoon && Built >= 4 && Game.Wave >= 14)
					WantBuild(Fan, 1, F.FlyNow ? 3600.f : 2750.f);

				// Hidden counter: build Lighthouse before Sneak wave (wave 11, or wave 8 on King's Stage) and push to B2.
				if (((F.Blind >= 0 && Visitors[F.Blind].Is(Hides)) || F.HideNow || F.HideSoon) && !bSight)
				{
					if (nLight == 0) WantBuild(Light, 1, F.HideNow ? 4950.f : 4300.f);
				}

				// Freezer (Ice B: Double Damage + Absolute Zero) for slow & boss/heavy amplification.
				if (nIce == 0 && Built >= 2 && (Game.Wave >= 4 || F.FastSoon || F.BossSoon))
					WantBuild(Ice, 1, 3250.f);

				// Max Volume before sleepers (Lullaby wave 24, King's Stage wave 17, Slippery Slope avalanche) or once core has >= 4 towers.
				if (nVol == 0 && (F.SleepSoon || (Built >= 4 && Game.Wave >= 12)))
					WantBuild(Volume, 0, F.SleepSoon ? 4700.f : 2950.f);

				// Second Cannon (Path B Boss Melter!) for heavy/boss melting & Slushie Machine merge with Ice B.
				if (nCannon == 1 && nIce >= 1 && nLight >= 1 && Game.Wave >= 12 && Built < MostLimit)
					WantBuild(Cannon, 1, F.BossSoon || F.ArmourSoon ? 2600.f : 1950.f);

				// Armour-piercing / crowd-control expansion for Hard & Storm (slight human preference variation per seed).
				const bool bPreferUrchin = (Hero % 3) != 2;
				if (nUrchin == 0 && Built >= 4 && (F.ArmourSoon || Game.Wave >= 16))
					WantBuild(Urchin, 1, (F.ArmourNow ? 2650.f : 1900.f) + (bPreferUrchin ? 150.f : -100.f));
				if (nCrab == 0 && !bPreferUrchin && Built >= 4 && (F.BossSoon || Game.Wave >= 16))
					WantBuild(Crab, 0, 2100.f);
				if (nWhirl == 0 && Built >= 5 && Game.Wave >= 20)
					WantBuild(Whirlpool, 0, 1750.f);
				if (nRamp == 0 && nWhirl >= 1 && Game.Wave >= 24)
					WantBuild(Ramp, 0, 1800.f);

				// 2b. Legend staging & ascension on Storm / Endless.
				const int LegHost = LegendTarget4();
				const int LegKind = LegHost >= 0 ? Game.Towers[size_t(LegHost)].Type : -1;
				const int LegOtherSide = LegHost >= 0 ? (Game.Towers[size_t(LegHost)].A >= Game.Towers[size_t(LegHost)].B ? 1 : 0) : -1;
				if (LegHost >= 0 && !bPanic)
				{
					const Structure& Host = Game.Towers[size_t(LegHost)];
					if (Host.Top() >= Steps && Game.LegendSacrifices(LegHost).size() == size_t(LegendSacrificeCount))
					{
						const int LegFee = Game.LegendCost(LegKind);
						const bool bWorthSaving = Game.Afford(LegFee) || (Game.Coins + int(WaveIncome4() * 4.5f) >= LegFee);
						if (bWorthSaving) OfferAct(ActKind::Ascend, LegHost, 0, LegFee, 5150.f, true);
					}
					else
					{
						int PeerCount = 0;
						for (int J = 0; J < int(Game.Towers.size()); ++J)
						{
							if (J == LegHost) continue;
							const Structure& Peer = Game.Towers[size_t(J)];
							if (Peer.Star < 0 && Peer.Merge < 0 && !Peer.bLegend && Peer.Type == LegKind && PathOf4(Peer) == LegOtherSide) ++PeerCount;
						}
						if (PeerCount < LegendSacrificeCount)
						{
							WantBuild(LegKind, LegOtherSide, 3650.f);
						}
					}
				}

				// 3. High-value merges (save 250 XP for +15% Might + merge trick + freed slot + combined squares).
				for (int A = 0; A < int(Game.Towers.size()); ++A)
					for (int B = A + 1; B < int(Game.Towers.size()); ++B)
					{
						if (LegKind >= 0 && (Game.Towers[size_t(A)].Type == LegKind || Game.Towers[size_t(B)].Type == LegKind)) continue;
						const int M = Game.RecipeFor(A, B);
						if (M < 0 || !Fuses(A, B)) continue;
						float MScore = 3450.f;
						// Eel of Fortune (Cannon+Zap), Slushie Machine (Cannon+Ice), Flume of Doom (Whirlpool+Ramp) are top-tier.
						if (M == 2 || M == 0 || M == 10 || M == 12) MScore += 450.f;
						OfferAct(ActKind::Fuse, A, B, Game.Glue(), MScore);
					}

				// 4. Evaluate upgrades (save for big T3/T4/T5/T6 power spikes!).
				for (int J = 0; J < int(Game.Towers.size()); ++J)
				{
					const Structure& T = Game.Towers[size_t(J)];
					if (T.Star >= 0) continue;
					const int MainSide = PathOf4(T);
					for (int P = 0; P < 2; ++P)
					{
						const Offer O = T.Next(P);
						if (O.Locked || !O.Price) continue;
						const Arm& W = T.Merge >= 0 && P == 1 ? T.Mate : static_cast<const Arm&>(T);
						const int Way = T.Merge >= 0 ? W.Lead() : P;
						const bool bMain = (T.Merge >= 0) || (P == MainSide);
						const int NextTier = O.Tier + 1; // 1..6

						// Don't waste XP on Bank late in the game, or over-greed Bank A3/A4 on Storm before core is T3+.
						if (W.Type == Bank && !(LegKind == Bank && Way == LegOtherSide && NextTier <= LegendSacrificeStep))
						{
							if (Way != 0) continue;
							const int WavesLeft = Game.Endless ? 50 : (Game.Last() - Game.Wave);
							if (NextTier <= 2 && WavesLeft < 10) continue;
							if (NextTier == 3 && (WavesLeft < 14 || (Game.Level >= 3 && MaxCoreTier < 2))) continue;
							if (NextTier == 4 && (WavesLeft < 16 || (Game.Level >= 3 && MaxCoreTier < 3))) continue;
							if (NextTier >= 5 && WavesLeft < 24) continue;
						}

						// Side-path discipline: only buy genuinely valuable T1/T2 side steps once main path is underway.
						if (!bMain)
						{
							if (NextTier > SideSteps) continue;
							const int MainTier = MainSide ? W.B : W.A;
							if (MainTier < 2) continue;
							const bool bGoodSide =
								(W.Type == Cannon && Way == 1 && NextTier <= 2) || // +40 reach & pressure
								(W.Type == Zap && Way == 1 && NextTier <= 2) ||    // +20% speed & stun
								(W.Type == Ice && Way == 0 && NextTier <= 2) ||    // icy roads slow aura
								(W.Type == Light && Way == 0 && NextTier <= 2) ||  // 2nd burn beam
								(W.Type == Volume && Way == 1 && NextTier <= 2) || // +35% speed on carry
								(W.Type == Whirlpool && Way == 1 && NextTier <= 2); // longer wet
							if (!bGoodSide) continue;
						}

						// Base value per step: big jumps at T3 (Edge unlocks + 2.1x), T4 (2.8x), T5 (3.7x), T6 (5.0x + ability).
						float Score = 0.f;
						if (bMain)
						{
							static constexpr float TierBase[Steps + 1] = { 0.f, 1750.f, 1950.f, 2800.f, 3000.f, 3100.f, 3300.f };
							Score = TierBase[NextTier];
						}
						else
						{
							Score = NextTier == 1 ? 1600.f : 1450.f;
						}

						// Push Legend host to step 6 and opposite-side sacrifices to step 5.
						if (LegHost >= 0 && bMain)
						{
							if (J == LegHost && NextTier == Steps) Score += 1200.f;
							else if (J != LegHost && T.Merge < 0 && !T.bLegend && T.Type == LegKind && Way == LegOtherSide && NextTier <= LegendSacrificeStep)
								Score += 1350.f;
						}

						// Special high-impact milestones.
						if (W.Type == Light && Way == 1 && NextTier <= 2 && (F.HideNow || F.HideSoon || !bSight))
							Score = F.HideNow ? 4920.f : 4250.f;
						if (W.Type == Light && Way == 1 && NextTier == 3) Score += 350.f; // Caught in the light (+damage)
						if (W.Type == Light && Way == 1 && NextTier == 5) Score += 420.f; // Foghorn 2x speed ability
						if (W.Type == Fan && Way == 1 && NextTier <= 2 && (F.FlyNow || F.FlySoon || F.BalloonSoon))
							Score += 1100.f; // Updraft: nearby towers hit flyers!
						if (W.Type == Bank && Way == 0)
						{
							if (NextTier <= 2) Score = (Game.Level >= 3 ? 3100.f : 3800.f) - float(NextTier) * 150.f;
							else if (NextTier == 3) Score = Game.Level >= 3 ? 2550.f : 3050.f;
							else if (NextTier == 4) Score = Game.Level >= 3 ? 2650.f : 2950.f; // Coupons -15% cost!
							else Score = 1600.f;
						}
						if (W.Type == Ice && Way == 1 && NextTier == 4) Score += 550.f; // Double damage to frozen!
						if (W.Type == Ice && Way == 1 && NextTier == 6) Score += 500.f; // Absolute Zero boss shatter!
						if (W.Type == Volume && Way == 0) Score += 280.f; // Amplifies entire cluster!
						if (W.Type == Cannon && Way == 0 && NextTier == 3) Score += 350.f; // Twin barrels
						if (W.Type == Zap && Way == 0 && NextTier == 3) Score += 420.f;    // Wet and wild
						if (W.Type == Urchin && Way == 1 && NextTier >= 3) Score += 420.f; // 2.3x Edge + armour pierce
						if (W.Type == Cannon && Way == 1 && NextTier >= 5) Score += 480.f; // Sharpshooter / Boss Melter

						// Merged towers boost BOTH weapon and merge trick on every upgrade!
						if (T.Merge >= 0) Score += 480.f;

						// If this tower is 1 step away from merge eligibility (A+B == 2) and has a partner within 280px, push it!
						if (T.Merge < 0 && T.A + T.B == MergeNeeds - 1)
						{
							for (int K = 0; K < int(Game.Towers.size()); ++K)
								if (K != J && Game.Towers[size_t(K)].Star < 0 && Game.Towers[size_t(K)].Merge < 0 &&
									Distance(T.Pos, Game.Towers[size_t(K)].Pos) <= 280.f && CanPairTypes(T.Type, Game.Towers[size_t(K)].Type))
								{ Score += 420.f; break; }
						}

						// Wave-aware threat bonuses.
						if ((F.FlyNow || F.FlySoon || F.BalloonSoon) && (Kits[W.Type].Air || T.High)) Score += F.FlyNow ? 420.f : 240.f;
						if ((F.BossNow || F.BossSoon) && ((W.Type == Cannon && Way == 1) || (W.Type == Ice && Way == 1) || (W.Type == Zap && Way == 1) || (W.Type == Urchin && Way == 1) || W.Type == Crab || W.Type == Volume))
							Score += F.BossNow ? 450.f : 250.f;
						if ((F.ArmourNow || F.ArmourSoon) && (W.Type == Urchin || W.Type == Light || W.Type == Zap || (W.Type == Whirlpool && Way == 0)))
							Score += 280.f;
						if (F.FastSoon && (W.Type == Ice || (W.Type == Cannon && Way == 0) || W.Type == Whirlpool))
							Score += 180.f;

						// Mild preference for cheaper steps among equal-priority spikes, without preventing saving for big T4-T6 spikes.
						Score -= float(O.Price) * 0.42f;
						// Avoid spending all money on a T6 while core towers are still T1/T2.
						if (NextTier >= 5 && Game.Wave < 20) Score -= 500.f;
						if (NextTier == 6 && Game.Wave < 28) Score -= 450.f;

						OfferAct(ActKind::Upgrade, J, P, O.Price, Score);
					}
				}

				if (Pick == ActKind::None) return;
				// Saving discipline: if our #1 goal isn't affordable yet, SAVE for it instead of buying filler!
				if (!Game.Afford(Cost))
				{
					// Exception: in low-life emergency, buy the best affordable upgrade immediately if one exists.
					if (!bPanic) return;
					int EBest = -1, EWay = 0; float EScore = -1e9f;
					for (int J = 0; J < int(Game.Towers.size()); ++J)
					{
						const Structure& T = Game.Towers[size_t(J)];
						if (T.Star >= 0 || T.Type == Bank) continue;
						for (int P = 0; P < 2; ++P)
						{
							const Offer O = T.Next(P);
							if (O.Locked || !O.Price || !Game.Afford(O.Price)) continue;
							const float S = float(O.Tier + 1) * 200.f + (T.Merge >= 0 ? 150.f : 0.f) - float(O.Price) * .2f;
							if (S > EScore) { EScore = S; EBest = J; EWay = P; }
						}
					}
					if (EBest >= 0 && Game.Upgrade(EBest, EWay)) { SetAim4(Game.Towers[size_t(EBest)]); continue; }
					return;
				}

				if (Pick == ActKind::Build)
				{
					const int Idx = Game.Build(Arg1, Place4(Arg1, Arg2));
					if (Idx < 0) return;
					SetPath4(Game.Towers[size_t(Idx)].Id, Arg2);
					SetAim4(Game.Towers[size_t(Idx)]);
				}
				else if (Pick == ActKind::Fuse)
				{
					const int Idx = Game.Fuse(Arg1, Arg2);
					if (Idx < 0) return;
					SetAim4(Game.Towers[size_t(Idx)]);
				}
				else if (Pick == ActKind::Upgrade)
				{
					if (!Game.Upgrade(Arg1, Arg2)) return;
					SetAim4(Game.Towers[size_t(Arg1)]);
				}
				else if (Pick == ActKind::Ascend)
				{
					const int Idx = Game.Ascend(Arg1);
					if (Idx < 0) return;
					SetAim4(Game.Towers[size_t(Idx)]);
				}
			}
		}
		void Act4()
		{
			// 1. Survey active threats on the board.
			int AshoreN = 0, NoFloatN = 0, UnseenN = 0;
			float MaxShare = 0.f, BossShare = 0.f;
			bool bBossAshore = false, bBossWind = false;
			const Unit* BossWindU = nullptr;
			const Unit* UrgentLeak = nullptr;
			const Unit* UnseenU = nullptr;
			const Unit* FrontGround = nullptr;
			const Unit* FloatFront = nullptr;
			float LeakShare = 0.f, GroundShare = 0.f, FloatShare = 0.f;

			for (const Unit& U : Game.Pack)
			{
				if (U.Away()) continue;
				const float Share = U.Along / std::max(1.f, Game.Roads[size_t(U.Way)].Length);
				++AshoreN;
				if (!U.Floats || U.Boss()) ++NoFloatN;
				if (U.Unseen()) ++UnseenN;
				MaxShare = std::max(MaxShare, Share);
				if (U.Boss())
				{
					bBossAshore = true;
					BossShare = std::max(BossShare, Share);
					if (U.Wind > 0 && U.Grit > 0 && U.Plan != Doors && U.Plan != Dive)
					{
						bBossWind = true;
						if (!U.Aloft() && (!BossWindU || U.Wind < BossWindU->Wind)) BossWindU = &U;
					}
				}
				if (!U.Aloft())
				{
					if (Share > .75f && Share > LeakShare) { LeakShare = Share; UrgentLeak = &U; }
					if (U.Unseen() && (!UnseenU || Share > UnseenU->Along / std::max(1.f, Game.Roads[size_t(UnseenU->Way)].Length))) UnseenU = &U;
					if (U.Type != Hitcher && Share > GroundShare) { GroundShare = Share; FrontGround = &U; }
					if (U.Floats && !U.Boss() && Share > FloatShare) { FloatShare = Share; FloatFront = &U; }
				}
			}

			// 2. Smart Backwash (uses SeaAt() so Prize::Sea works, avoids wasting on swim rings).
			if (Game.Charge >= Game.SeaAt() && Game.Surge < 0)
			{
				const bool bFireSea = MaxShare >= .78f || (bBossAshore && (BossShare >= .35f || bBossWind)) ||
					(NoFloatN >= 12 && MaxShare >= .44f) || UnseenN >= 3;
				if (bFireSea) Game.Ring();
			}

			// 3. Drive the car with clear human priorities.
			if (const int H = Game.Hired(); H >= 0)
			{
				const Structure& Car = Game.Towers[size_t(H)];
				int Pri = 99;
				Point Target = Car.Pos;
				bool bOvershoot = false;

				// Priority 1: Free any packed tower (Excess Baggage suitcase).
				for (const auto& T : Game.Towers)
					if (T.bPacked) { Pri = 1; Target = T.Pos; bOvershoot = false; break; }

				// Priority 2: Interrupt a breakable boss stunt (car rams count 5x Grit!).
				if (Pri > 2 && BossWindU)
				{
					Pri = 2; Target = BossWindU->Pos; bOvershoot = true;
				}

				// Priority 3: Intercept emergency leak (> 75% of road).
				if (Pri > 3 && UrgentLeak)
				{
					Pri = 3;
					const Trail& R = Game.Roads[size_t(UrgentLeak->Way)];
					Target = R.At(std::min(R.Length - 20.f, UrgentLeak->Along + 45.f));
					bOvershoot = true;
				}

				// Priority 4: Collect landed crates (XP, 8s 2x Hurry, or +10 Backwash).
				if (Pri > 4)
				{
					float BestD = 1e9f;
					for (const Parcel& X : Game.Parcels)
						if (X.Landed())
						{
							const float D = Distance(Car.Pos, X.Pos);
							if (D < BestD) { BestD = D; Pri = 4; Target = X.Pos; bOvershoot = false; }
						}
				}

				const bool bWantPark =
					(Car.Star == 0 && Car.Talent[0] == 1) || (Car.Star == 1 && Car.Talent[0] == 1) ||
					(Car.Star == 3 && Car.Talent[0] == 1) || (Car.Star == 4 && Car.Talent[0] == 1) ||
					(Car.Star == 5 && Car.Talent[0] == 1) || (Car.Star == 6 && Car.Talent[0] == 1) ||
					(Car.Star == 7 && Car.Talent[0] == 1) || (Car.Star == 8 && Car.Talent[0] == 1);
				const bool bWantDrive =
					(Car.Star == 0 && Car.Talent[0] == 0) || (Car.Star == 1 && Car.Talent[1] == 1) ||
					(Car.Star == 2 && Car.Talent[0] == 1) || (Car.Star == 3 && Car.Talent[0] == 0) ||
					(Car.Star == 4 && Car.Talent[0] == 0) || (Car.Star == 5 && Car.Talent[0] == 0) ||
					(Car.Star == 6 && Car.Talent[0] == 0) || (Car.Star == 7 && Car.Talent[0] == 0) ||
					(Car.Star == 8 && (Car.Talent[0] == 0 || Car.Talent[1] == 1));
				// Priority 5: Reveal unrevealed Sneak or ram furthest ground threat / strip swim rings.
				if (Pri > 5 && UnseenU)
				{
					Pri = 5; Target = UnseenU->Pos; bOvershoot = true;
				}
				else if (Pri > 6 && FrontGround && (bWantDrive ? GroundShare >= .22f : !bWantPark && GroundShare >= .34f))
				{
					Pri = 6; Target = FrontGround->Pos; bOvershoot = true;
				}
				else if (Pri > 7 && FloatFront && AshoreN >= (bWantDrive ? 2 : 4) && !bWantPark)
				{
					Pri = 7; Target = FloatFront->Pos; bOvershoot = true;
				}
				else if (Pri > 8 && (bWantPark || Car.Role == 0 || Car.Role == 1 || Car.Role == 7 || Game.Won(Prize::Pit)))
				{
					// Park beside our core cluster so hero aura / Pit crew / parked talent buffs towers!
					Point Sum{ 0.f, 0.f }; int N = 0;
					for (const auto& T : Game.Towers) if (T.Star < 0 && T.Type != Bank && T.Type != Volume) { Sum = Sum + T.Pos; ++N; }
					if (N > 0)
					{
						const Point Mid = Sum * (1.f / float(N));
						if (Distance(Car.Pos, Mid) > (bWantPark ? 95.f : 155.f)) { Pri = 8; Target = Mid; bOvershoot = false; }
					}
				}

				++CarWait;
				if (Pri == 99) LastCarPri = 99;
				else
				{
					const bool bInterrupt = (Pri < LastCarPri) && (Pri <= 4);
					const bool bUrgentShift = (Pri <= 3) && Distance(Target, Car.Goto) > 150.f && CarWait >= 4;
					const bool bIdleReady = !Car.bDrives && (Pri <= 5 || CarWait >= 2);
					if (bIdleReady || bInterrupt || bUrgentShift)
					{
						Point Goal = Target;
						if (bOvershoot)
						{
							const float D = std::max(1.f, Distance(Target, Car.Pos));
							const Point Over = Target + (Target - Car.Pos) * (85.f / D);
							if (Inland(Game.Map, Over) >= 20.f && Game.Go(Over)) { LastCarPri = Pri; CarWait = 0; Goal = Over; }
							else if (Game.Go(Target)) { LastCarPri = Pri; CarWait = 0; }
						}
						else if (Game.Go(Goal)) { LastCarPri = Pri; CarWait = 0; }
					}
				}
			}

			// 4. Smart ability usage (avoid wasting long cooldowns on swim rings or empty maps).
			int CoolingAbilities = 0;
			for (int I = 0; I < int(Game.Towers.size()); ++I)
			{
				const Structure& T = Game.Towers[size_t(I)];
				if (T.Star >= 0) continue;
				if (Game.Ability(I, 0) && T.Ready > 8.f) ++CoolingAbilities;
			}
			for (int I = 0; I < int(Game.Towers.size()); ++I)
				for (int Slot = 0; Slot < 2; ++Slot)
				{
					const Structure& T = Game.Towers[size_t(I)];
					if (T.Asleep > 0 || !Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;

					bool bTrigger = false;
					if (T.Star >= 0)
					{
						if (T.Role == 1 && Slot == 1) // DJ Coconut Encore: reset other abilities!
							bTrigger = CoolingAbilities >= 2 || (bBossAshore && BossShare >= .40f && CoolingAbilities >= 1);
						else if (T.Role == 0 && Slot == 0) // Nana Nitro Full throttle (global 2x speed)
							bTrigger = bBossAshore || MaxShare >= .55f || NoFloatN >= 8;
						else if (T.Role == 2 && Slot == 0) // Captain Crumbs Snack time (+2 XP/kill)
							bTrigger = NoFloatN >= 8 || AshoreN >= 12;
						else
							bTrigger = bBossAshore || MaxShare >= .62f || NoFloatN >= 8;
					}
					else
					{
						// Determine if this tower's ability is buff/global/boss-nuke/local-AoE.
						int Close = 0;
						const float CheckR = std::max(220.f, std::min(440.f, T.Reach()));
						for (const Unit& U : Game.Pack)
							if (!U.Away() && (!U.Floats || U.Boss()) && Distance(U.Pos, T.Pos) <= CheckR) Close += U.Boss() ? 8 : 1;
						const bool bGlobalBuff = T.Has(Volume) || T.Has(Light) || T.Has(Fan);
						const bool bBossNuke = (T.Has(Ice) && (T.Type == Ice ? T.B >= 6 : T.Mate.B >= 6)) ||
							(T.Has(Zap) && (T.Type == Zap ? T.B >= 6 : T.Mate.B >= 6)) ||
							(T.Has(Urchin) && (T.Type == Urchin ? T.B >= 6 : T.Mate.B >= 6)) ||
							(T.Has(Bank) && (T.Type == Bank ? T.B >= 6 : T.Mate.B >= 6));
						if (bBossNuke)
						{
							const bool bZapStoredOk = !T.Has(Zap) || T.Stored >= 15.f || MaxShare >= .75f;
							bTrigger = bZapStoredOk && (bBossAshore || MaxShare >= .65f);
						}
						else if (bGlobalBuff)
						{
							bTrigger = bBossAshore || MaxShare >= .55f || NoFloatN >= 9;
						}
						else
						{
							bTrigger = bBossAshore || MaxShare >= .70f || Close >= 7 || NoFloatN >= 14;
						}
					}
					if (bTrigger) Game.Use(I, Slot);
				}
		}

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
			if (Game.Banned) for (int I = 0; I < 200; ++I) if (const int Type = int(Dice()%Kinds); Game.Allows(Type) && (Type != Bank || Game.Wave < 9)) return Type;
			const int Count = int(Game.Towers.size());
			// Water and lightning first: they hit everything. A lighthouse soon, for whoever hides.
			const int First[] = { Cannon, Zap, Ice, Light };
			// The driver is one of the towers, so the first four are the second to the fifth.
			if (const int Own = Count - 1; Do.Must >= 0 && Own == 4) return Do.Must;
			else if (Do.Pair >= 0 && (Own == 4 || Own == 5)) return Own == 4 ? Recipes[Do.Pair].A : Recipes[Do.Pair].B;
			if ((Skill >= 2 ? Count < 4 : Count < 2) && First[Count] != Do.Never && Game.Allows(First[Count])) return First[Count];
			for (int I = 0; I < 9; ++I)
			{
				const int Type = int(Dice()%Kinds);
				if (Type == Do.Never || !Game.Allows(Type)) continue;
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(Type);
				if (Alike >= (Skill >= 2 && (Type == Bank || Type == Volume) ? 1 : 2) || (Type == Bank && (Skill < 2 || Game.Wave > Game.Last()/2)) || (Type == Volume && Count < 5)) continue;
				return Type;
			}
			const int Plain = Do.Never == Cannon ? Zap : Cannon;
			if (Game.Allows(Plain)) return Plain;
			for (int K = 0; K < Kinds; ++K) if (K != Bank && K != Volume && Game.Allows(K)) return K;
			return Plain;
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
			if (Skill == 4) { Shop4(); return; }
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
				if (Count < Most && (CustomOf(Game.Map).What != Quirk::Rocks || !Rocks(Game).empty()))
				{
					const int Type = Choose();
					if (!Game.Afford(Kits[Type].Cost)) return;
					if (Game.Build(Type,Place(Kits[Type].Reach)) < 0) return;
					continue;
				}
				if (Skill == 2 && UseLegends() && (Game.Wave >= 32 || Game.Endless))
				{
					// Ascend any ready Legend immediately; otherwise stage two opposite-side step-5 peers for a step-6 host.
					bool bDidLegend = false;
					int WaitHost = -1;
					for (int A = 0; A < Count && !bDidLegend; ++A)
					{
						const Structure& T = Game.Towers[size_t(A)];
						if (T.Star >= 0 || T.Merge >= 0 || T.bLegend || (Game.Legends >> T.Type & 1u) != 0 || T.Top() < Steps) continue;
						if (Game.LegendSacrifices(A).size() == size_t(LegendSacrificeCount))
						{
							if (Game.CanLegend(A) && Game.Ascend(A) >= 0) { bDidLegend = true; break; }
							WaitHost = A;
						}
					}
					if (bDidLegend) continue;
					if (WaitHost >= 0) return; // save up XP for the Legend ceremony
					// Find a step-6 unmerged non-Legend host needing opposite-side peers.
					int StageHost = -1;
					for (int A = 0; A < Count; ++A)
					{
						const Structure& T = Game.Towers[size_t(A)];
						if (T.Star < 0 && T.Merge < 0 && !T.bLegend && (Game.Legends >> T.Type & 1u) == 0 && T.Top() >= Steps) { StageHost = A; break; }
					}
					if (StageHost >= 0)
					{
						const Structure& H = Game.Towers[size_t(StageHost)];
						const int Other = H.A >= Steps ? 1 : 0;
						int Peers = 0, NeedUp = -1;
						for (int J = 0; J < Count; ++J)
						{
							if (J == StageHost) continue;
							const Structure& P = Game.Towers[size_t(J)];
							if (P.Star < 0 && P.Merge < 0 && !P.bLegend && P.Type == H.Type && Main(P) == Other)
							{
								++Peers;
								if ((Other ? P.B : P.A) < LegendSacrificeStep && NeedUp < 0) NeedUp = J;
							}
						}
						if (NeedUp >= 0)
						{
							const Offer O = Game.Towers[size_t(NeedUp)].Next(Other);
							if (O.Price && !O.Locked)
							{
								if (!Game.Afford(O.Price)) return;
								if (Game.Upgrade(NeedUp, Other)) continue;
							}
						}
						else if (Peers < LegendSacrificeCount && !Game.Crowded())
						{
							if (!Game.Afford(Game.Cost(H.Type))) return;
							const int BuiltIdx = Game.Build(H.Type, Place(Kits[H.Type].Reach));
							if (BuiltIdx >= 0)
							{
								const unsigned NewId = Game.Towers[size_t(BuiltIdx)].Id;
								while (Path.size() <= NewId) Path.push_back(Row >= 0 ? Row : int(Dice() % 2));
								Path[NewId] = Other;
								continue;
							}
						}
					}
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
		int ChooseTalent(int Tier)
		{
			const int H = Game.Hired();
			if (H < 0) return 0;
			const Structure& Car = Game.Towers[size_t(H)];
			if (Skill == 0) return int(Dice() % TalentChoices);

			// Playstyle tilt per tier so robots explore both sides of each choice rather than locking onto one.
			float Bias0 = (float(int(Dice() % 101)) - 50.f) * .02f; // [-1, +1]
			int NearTowers = 0, AirTowers = 0, SlowTowers = 0, ZapTowers = 0;
			for (const auto& T : Game.Towers)
			{
				if (T.Star >= 0) continue;
				if (Distance(T.Pos, Car.Pos) <= PitReach + 40.f) ++NearTowers;
				if (T.High || Kits[T.Type].Air) ++AirTowers;
				if (T.Has(Ice) || T.Has(Whirlpool)) ++SlowTowers;
				if (T.Has(Zap)) ++ZapTowers;
			}
			const Forecast F = ReadAhead();
			const bool bMultiRoad = Game.Roads.size() > 1;
			const bool bActiveL3 = (Car.Star == 2) ? (Car.Talent[0] == 1) : (Car.Talent[0] == 0);

			if (Tier == 0)
			{
				// Choice 0 = driving / crates (Crumbs: crates); Choice 1 = parked aura (Crumbs: ramming).
				if (Car.Star == 2)
				{
					Bias0 += bMultiRoad ? .18f : -.12f;
				}
				else
				{
					Bias0 += bMultiRoad ? .15f : -.10f;
					Bias0 += (NearTowers >= 2) ? -.18f : .12f;
					if (Car.Star == 3 && ZapTowers > 0) Bias0 -= .15f; // Lab assistant wets for Zap
					if (Car.Star == 5 && SlowTowers > 0) Bias0 -= .15f; // Cool head amps Ice
					if (Car.Star == 7 && F.FlySoon && AirTowers < 2) Bias0 += .15f; // Orbit drive grounds flyers
				}
			}
			else if (Tier == 1)
			{
				switch (Car.Star)
				{
				case 0: Bias0 += F.ArmourSoon ? .25f : -.20f; break;
				case 1: Bias0 += bActiveL3 ? -.30f : .25f; break;
				case 2: Bias0 += F.FlySoon ? -.30f : .25f; break;
				case 3: Bias0 += F.ArmourSoon ? -.25f : .20f; break;
				case 4: Bias0 += (F.BossSoon || Game.Level >= 2) ? .20f : -.20f; break;
				case 5: Bias0 += F.ArmourSoon ? -.25f : .20f; break;
				case 6: Bias0 += F.FlySoon ? -.30f : .25f; break;
				case 7: Bias0 += (F.BossSoon || F.FlySoon) ? .20f : -.20f; break;
				case 8: Bias0 += bActiveL3 ? -.25f : .25f; break;
				default: break;
				}
			}
			else
			{
				switch (Car.Star)
				{
				case 0: Bias0 += bActiveL3 ? -.25f : .25f; break;
				case 1: Bias0 += (NearTowers >= 4) ? -.20f : .20f; break;
				case 2: Bias0 += F.FlySoon ? -.25f : .20f; break;
				case 3: Bias0 += bMultiRoad ? -.20f : .20f; break;
				case 4: Bias0 += F.BossSoon ? .25f : -.20f; break;
				case 5: Bias0 += bMultiRoad ? -.25f : .20f; break;
				case 6: Bias0 += F.BossSoon ? .25f : -.20f; break;
				case 7: Bias0 += F.BossSoon ? -.20f : .20f; break;
				case 8: Bias0 += bMultiRoad ? -.15f : .15f; break;
				default: break;
				}
			}
			return Bias0 >= 0.f ? 0 : 1;
		}
		void PickWaitingTalents()
		{
			static const bool bNoTalents = std::getenv("TIDE_NO_TALENTS") != nullptr;
			if (bNoTalents) return;
			if (Do.Tier <= -10) { Game.PickTalent(-10-Do.Tier, Do.Gift); return; }
			for (int Tier = Game.TalentWaiting(); Tier >= 0; Tier = Game.TalentWaiting())
				if (Do.Tier == -2 || !Game.PickTalent(Tier, Do.Tier == Tier ? Do.Gift : ChooseTalent(Tier))) break;
		}
		void Act()
		{
			PickWaitingTalents();
			if (Skill == 4) { Act4(); return; }
			if (Skill == 0) return;
			if (Game.Pack.size() >= 8 && Game.Charge == 30) Game.Ring();
			// Junk goes first, one heap after another, and then the car drives back to where it stood.
			if (const Custom& C = CustomOf(Game.Map); C.What == Quirk::Junk && Game.Hired() >= 0)
			{
				const Structure& Car = Game.Towers[size_t(Game.Hired())];
				if (Game.Wave <= 1 && Base.X < 0) Base = Car.Pos;
				int Next = -1; float Near = 1e9f; bool bAt = false;
				for (size_t I = 0; I < C.Where.size(); ++I) if (!(Game.Odd.Tidy >> I & 1)) { const float D = Distance(Car.Pos,C.Where[I].At); bAt |= D < TidyNear-5; if (D < Near) { Near = D; Next = int(I); } }
				if (bAt) return Abilities();
				if (Next >= 0 && !Car.bDrives) for (int K = 0; K < 12; ++K) { const float A = float(K)*.5236f; if (Game.Go(C.Where[size_t(Next)].At + Point{ std::cos(A)*84, std::sin(A)*84 })) break; }
				if (Next < 0 && !bHome && !Car.bDrives) { bHome = true; Game.Go(Base); }
				if (Next >= 0) return Abilities();
			}
			// Skill 2 drives aggressively unless it took a parked-aura talent.
			static const bool bRings = std::getenv("TIDE_RINGS") != nullptr; // drives to every ring
			if (bRings && Game.Hoop.Lit()) { if (const int H = Game.Hired(); H >= 0 && Distance(Game.Towers[size_t(H)].Goto,Game.Hoop.Pos) > 60) Game.Go(Game.Hoop.Pos); }
			else if (const int H = Game.Hired(); Skill == 2 && H >= 0 && !Game.Towers[H].bDrives)
			{
				const Structure& Car = Game.Towers[size_t(H)];
				const bool bParkTalent = (Car.Star != 2 && Car.Talent[0] == 1);
				if (!bParkTalent)
				{
					const Unit* First = nullptr;
					for (const Unit& U : Game.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
					if (First) { const Point To = First->Pos, From = Car.Pos; const float D = std::max(1.f,Distance(To,From)); if (!Game.Go(To + (To-From)*(80/D))) Game.Go(To); }
				}
				else
				{
					Point Sum{ 0.f, 0.f }; int N = 0;
					for (const auto& T : Game.Towers) if (T.Star < 0 && T.Type != Bank && T.Type != Volume) { Sum = Sum + T.Pos; ++N; }
					if (N > 0) { const Point Mid = Sum * (1.f / float(N)); if (Distance(Car.Pos, Mid) > 105.f) Game.Go(Mid); }
				}
			}
			Abilities();
		}
		Point Base{ -1, -1 };
		bool bHome = false;
		void Abilities()
		{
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
			P.PickWaitingTalents();
			if (Game.Choosing())
			{
				// The two simple ones take what comes, the one who plans what helps towers most. TIDE_PRIZE makes everybody take one kind first, or none with -1.
				static const char* Only = std::getenv("TIDE_PRIZE");
				constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
				int At = Game.Wave/PrizeEvery % 3;
				if (Only) { Game.Three[0] = std::atoi(Only); At = 0; if (Game.Three[0] < 0 || Game.Won(Prize(Game.Three[0]))) At = -1; }
				else if (Skill == 2) for (const Prize B : Best) { const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1; if (I >= 0) { At = I; break; } }
				else if (Skill == 4) At = P.PickPrize4();
				if (At >= 0) Game.Take(At); else for (int& I : Game.Three) I = -1;
			}
			// TIDE_RACES=3 wins every race between the waves with that medal: how much is being good at the wheel worth?
			static const int Medals = std::getenv("TIDE_RACES") ? std::atoi(std::getenv("TIDE_RACES")) : 0;
			if (Medals > 0 && Game.Race.Waits())
				for (int K = 0; K < CoursesEach && Game.Race.Best == Medal::None; ++K)
				{
					if (!Game.LineUp((Game.Wave/Derby::Every+K)%CoursesEach)) continue;
					while (Game.Race.Now == Derby::Stage::Ready) Game.Advance(.1f);
					const auto Gates = Game.Race.Track.Gates;
					for (size_t I = 1; I < Gates.size(); ++I)
					{
						Game.Tow(Gates[I].At-Gates[I].Ahead()*20,0,0); Game.Advance(.02f);
						if (I+1 == Gates.size()) Game.Race.Clock = Medals > 2 ? Game.Race.Par[0]*.9f : Game.Race.Par[3-Medals]*.99f;
						Game.Tow(Gates[I].At+Gates[I].Ahead()*20,0,0); Game.Advance(.02f);
					}
					assert(int(Game.Race.Best) == Medals);
					if (std::getenv("TIDE_DBG")) { const auto& T = Game.Towers[size_t(Game.Hired())]; std::printf("wave %d home %.0f %.0f at %.0f %.0f goes %.0f %.0f %d prize %d coins %d left %d\n",Game.Wave,Game.Race.Home.X,Game.Race.Home.Y,T.Pos.X,T.Pos.Y,T.Goto.X,T.Goto.Y,int(T.bDrives),int(Game.Race.Power),Game.Coins,Game.Race.Left); }
				}
			const bool bSent = Game.Send();
			assert(bSent); (void)bSent;
			int Frames = 0;
			const int LeakedBefore = Game.Book.Leaked;
			std::map<unsigned, float> Far; // By Id: the furthest share of the road anybody got to.
			while (Game.State == Phase::Running)
			{
				if (++Frames % 15 == 0) P.Act();
				Game.Advance(1./30.);
				if (Ways && Frames % 6 == 0) for (const Unit& U : Game.Pack) if (!U.Is(Stays)) { float& F = Far[U.Id]; F = std::max(F,U.Along / Game.Roads[U.Way].Length); }
				if (Frames > 30*400) { std::printf("stuck: island %d wave %d of %d, sent %d\n",Map,Game.Wave,Game.Total(),Game.Sent); for (const Unit& U : Game.Pack) std::printf("  %s along %.0f health %.0f of %.0f age %.0f down %.1f under %.1f side %.1f held %.1f stuck %.0f stage %d throws %d\n",Visitors[U.Type].Name,U.Along,U.Health,U.Max,U.Age,U.Down,U.Under,U.Side,U.Held,U.Stuck,U.Stage,U.Throws); std::fflush(stdout); std::abort(); }
			}
			if (Ways && (!Far.empty() || Game.Book.Leaked > LeakedBefore))
			{
				Went W{ Game.Wave, int(Game.Towers.size()), Game.Life, 0, 0, Game.Book.Leaked - LeakedBefore };
				for (const auto& F : Far) { W.Front = std::max(W.Front,F.second); W.Middle += F.second / float(Far.size()); }
				if (W.Leaked > 0) W.Front = std::max(W.Front, 1.f);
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
		// worth SEEDS LEVEL HEALTH [PART]: what each tower, path, merge, hero and talent is worth. The same games again and again, each time with one thing that must or may not be built.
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
		if (Has("talents")) for (int K = 0; K < Heroes; ++K)
		{
			D = {}; D.Star = K; D.Tier = -2; All.emplace_back(std::string(Cast[K].Name) + ", no talents", D);
			for (int I = 0; I < TalentTiers*TalentChoices; ++I) { D.Tier = I/TalentChoices; D.Gift = I%TalentChoices; All.emplace_back(std::string(Cast[K].Name) + " " + std::to_string(TalentLevels[D.Tier]) + " " + Talents[K][D.Tier][D.Gift].Name, D); }
			// Each talent alone, with none at the other levels: says which one makes a hero too strong.
			if (Has("alone")) for (int I = 0; I < TalentTiers*TalentChoices; ++I) { D.Tier = -10-I/TalentChoices; D.Gift = I%TalentChoices; All.emplace_back(std::string(Cast[K].Name) + " only " + Talents[K][I/TalentChoices][D.Gift].Name, D); }
		}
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
	const std::vector<int> Bots = Bot < 0 ? std::vector<int>{ 0, 1, 2, 4 } : std::vector<int>{ Bot };
	for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
		for (int L = From; L <= To; ++L) for (int S : Bots) Cells.push_back({ M, L, S, std::vector<Match>(Runs) });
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
	return 0;
}
