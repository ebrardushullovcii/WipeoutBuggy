// Fuzzer for the overhead tower defense mode (Tide::Match).
// Plays random legal and illegal actions across all 13 islands, 4 difficulties,
// 13 special rules, 9 heroes, 15 towers, 14 merges, 24 prizes, crates, undo snapshots,
// manual/auto driving, abilities, and backwash.
// Build with ASan + UBSan:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O2 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread \
//       -I$S harness/tide/fuzz.cpp $(bash harness/tide/rules.sh) -o /tmp/fuzz
// Usage:
//   /tmp/fuzz [games=2000] [base_seed=1] [--det-all]
//   /tmp/fuzz one <seed>
//   /tmp/fuzz drawn [games] [base_seed]      the same on islands that players draw: surprises, and codes with broken letters
//   /tmp/fuzz regress
#include "TideCareer.h"
#include "TideMaker.h"
#include "TideTalents.h"
#include "TideMilestones.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <vector>

namespace
{
	using namespace Tide;

	bool OkF(float V) { return std::isfinite(V); }
	bool OkP(Point P) { return std::isfinite(P.X) && std::isfinite(P.Y); }

	struct Hash64
	{
		uint64_t H = 14695981039346656037ull;
		void MixBytes(const void* P, size_t N)
		{
			const auto* B = static_cast<const unsigned char*>(P);
			for (size_t I = 0; I < N; ++I) { H ^= B[I]; H *= 1099511628211ull; }
		}
		void Int(int V) { MixBytes(&V, sizeof(V)); }
		void U32(unsigned V) { MixBytes(&V, sizeof(V)); }
		void Flt(float V)
		{
			// Normalize -0.0f to +0.0f so equivalent floats hash identically.
			if (V == 0.f) V = 0.f;
			MixBytes(&V, sizeof(V));
		}
		void Pt(Point P) { Flt(P.X); Flt(P.Y); }
	};

	uint64_t StateHash(const Match& G)
	{
		Hash64 H;
		H.Int(int(G.State));
		H.Int(G.Map); H.Int(G.Level); H.Int(G.Play);
		H.Int(G.Wave); H.Int(G.Life); H.Int(G.Full);
		H.Int(G.Coins); H.Int(G.Popped); H.Int(G.Saved);
		H.Int(G.Charge); H.Int(G.Sent);
		H.U32(G.Taken); H.Int(G.Three[0]); H.Int(G.Three[1]); H.Int(G.Three[2]);
		H.Int(G.Spent ? 1 : 0); H.Int(G.bEchoed ? 1 : 0);
		H.Flt(G.Time); H.Flt(G.Surge); H.Flt(G.WaveAge); H.Flt(G.Rushed); H.Flt(G.Curtain);
		H.Int(G.Gnome.Is); H.Pt(G.Gnome.Pos); H.U32(G.Gnome.Fish); H.Flt(G.Gnome.Time); H.Int(G.Gnome.Again);
		H.Int(int(G.Towers.size()));
		for (const Structure& T : G.Towers)
		{
			H.U32(T.Id); H.Int(T.Type); H.Int(T.A); H.Int(T.B);
			H.Int(T.Merge); H.Int(T.Mate.Type); H.Int(T.Mate.A); H.Int(T.Mate.B);
			H.Int(T.Paid); H.Int(T.Star); H.Int(T.Role); H.Int(T.Level); H.Int(T.Learned);
			H.Int(T.Goal[0]); H.Int(T.Goal[1]); H.Int(T.Kills); H.Int(T.Caught); H.Int(T.Riding);
			H.Int(T.bPacked ? 1 : 0); H.Int(T.bDrives ? 1 : 0); H.Int(T.bWheel ? 1 : 0);
			H.Pt(T.Pos); H.Pt(T.Goto); H.Flt(T.Heading); H.Flt(T.Pace); H.Flt(T.Fuel);
			H.Flt(T.Ready); H.Flt(T.Again); H.Flt(T.Asleep); H.Flt(T.Dealt);
			H.Int(T.Talent[0]); H.Int(T.Talent[1]); H.Int(T.Talent[2]); H.Flt(T.TalentClock);
		}
		H.Int(int(G.Pack.size()));
		for (const Unit& U : G.Pack)
		{
			H.U32(U.Id); H.Int(U.Type); H.Int(U.Way); H.Pt(U.Pos);
			H.Flt(U.Along); H.Flt(U.Health); H.Flt(U.Max); H.Flt(U.Stuck);
			H.Int(U.Stage); H.Int(U.Ring); H.Int(U.Plan); H.Flt(U.Wind);
		}
		H.Int(int(G.Things.size()));
		for (const Thing& X : G.Things) { H.Int(int(X.What)); H.Int(X.Way); H.Flt(X.Along); H.Flt(X.Life); H.Int(X.Uses); }
		H.Int(int(G.Parcels.size()));
		for (const Parcel& P : G.Parcels) { H.Pt(P.Pos); H.Int(int(P.What)); H.Flt(P.Age); H.Flt(P.Left); }
		return H.H;
	}

	struct FailInfo
	{
		bool Failed = false;
		std::string Why;
	};

	FailInfo CheckInvariants(const Match& G, const char* When, bool CheckCrates)
	{
		auto Bad = [&](std::string Msg) -> FailInfo {
			return { true, std::string(When) + " (map=" + std::to_string(G.Map) + " lvl=" + std::to_string(G.Level) +
				" play=" + std::to_string(G.Play) + " wave=" + std::to_string(G.Wave) + "): " + Msg };
		};

		// 1. Scalar finiteness & bounds
		if (!OkF(G.Time) || !OkF(G.Surge) || !OkF(G.WaveAge) || !OkF(G.Rushed) || !OkF(G.Curtain) || !OkF(G.Book.Clock))
			return Bad("non-finite match timer");
		if (!OkF(G.Act.Age) || !OkF(G.Act.Gone) || !OkP(G.Act.Pos))
			return Bad("non-finite Act state");
		if (!OkP(G.Gnome.Pos) || !OkF(G.Gnome.Time))
			return Bad("non-finite Gnome state");
		if (G.Life < 0) return Bad("negative lives: " + std::to_string(G.Life));
		if (G.Full <= 0 || G.Life > G.Full) return Bad("lives out of bounds: " + std::to_string(G.Life) + "/" + std::to_string(G.Full));
		if (G.Coins < -G.Credit()) return Bad("XP below allowed credit: coins=" + std::to_string(G.Coins) + " credit=" + std::to_string(G.Credit()));
		if (G.Charge < 0 || G.Charge > G.SeaAt()) return Bad("Backwash charge out of range: " + std::to_string(G.Charge) + "/" + std::to_string(G.SeaAt()));
		if (G.Saved < 0 && !(G.More.bCursed && G.More.Rank(Curse::Rent) > 0)) return Bad("negative Saved wave reward: " + std::to_string(G.Saved));

		// 2. Tower invariants
		int HeroCount = 0;
		unsigned LiveLegends = 0;
		for (size_t I = 0; I < G.Towers.size(); ++I)
		{
			const Structure& T = G.Towers[I];
			if (!OkP(T.Pos) || !OkP(T.Goto) || !OkF(T.Heading) || !OkF(T.Pace) || !OkF(T.Gas) || !OkF(T.Turn) ||
			    !OkF(T.Fuel) || !OkF(T.Course) || !OkF(T.Bump) || !OkF(T.Wait) || !OkF(T.Ramp) || !OkF(T.Rush) ||
			    !OkF(T.Mate.Wait) || !OkF(T.Mate.Ramp) || !OkF(T.Mate.Rush) || !OkF(T.Kick) || !OkF(T.Special) ||
			    !OkF(T.Ready) || !OkF(T.Again) || !OkF(T.Asleep) || !OkF(T.Hurry) || !OkF(T.Loud) || !OkF(T.Stored) ||
			    !OkF(T.Dealt) || !OkF(T.Fast) || !OkF(T.Strong) || !OkF(T.Far) || !OkF(T.Cheap) || !OkF(T.Spare))
				return Bad("non-finite tower field at idx " + std::to_string(I));
			for (const Point& Tp : T.Turns) if (!OkP(Tp)) return Bad("non-finite Turn point on hero");
			if (T.Paid < 0) return Bad("negative Paid on tower " + std::to_string(I));
			if (!OkF(T.TalentClock)) return Bad("non-finite TalentClock on tower " + std::to_string(I));
			if (T.Star >= 0)
			{
				++HeroCount;
				if (I + 1 != G.Towers.size()) return Bad("hero is not last in Towers list");
				if (T.Star >= Heroes || T.Role < 0 || T.Role >= Heroes - 1) return Bad("invalid hero Star/Role");
				if (T.Level < 1 || T.Level > TopLevel) return Bad("invalid hero level: " + std::to_string(T.Level));
				if (T.bLegend) return Bad("hero marked as legend");
				for (int K = 0; K < TalentTiers; ++K)
				{
					if (T.Talent[K] < -1 || T.Talent[K] >= TalentChoices) return Bad("invalid hero talent choice");
					if (T.Talent[K] >= 0 && T.Level < TalentLevels[K]) return Bad("talent picked below required level");
				}
			}
			else
			{
				for (int K = 0; K < TalentTiers; ++K) if (T.Talent[K] != -1) return Bad("non-hero tower has talent");
				if (T.Type < 0 || T.Type >= Kinds) return Bad("invalid tower Type: " + std::to_string(T.Type));
				if (T.A < 0 || T.A > Steps || T.B < 0 || T.B > Steps) return Bad("tower tier out of bounds");
				if (T.Merge < 0 && T.A > SideSteps && T.B > SideSteps) return Bad("plain tower broke 6/2 path limit");
				if (T.bLegend)
				{
					if (T.Merge >= 0) return Bad("legend tower also merged");
					if (T.A < Steps && T.B < Steps) return Bad("legend tower below step 6");
					if (!(G.Legends >> T.Type & 1u)) return Bad("legend tower missing from Match::Legends bitmask");
					if (LiveLegends >> T.Type & 1u) return Bad("duplicate live legend of same kind");
					LiveLegends |= 1u << T.Type;
				}
				if (T.Merge >= 0)
				{
					if (T.Merge >= Merges || T.Mate.Type < 0 || T.Mate.Type >= Kinds) return Bad("invalid merged tower");
					if (T.Mate.A < 0 || T.Mate.A > Steps || T.Mate.B < 0 || T.Mate.B > Steps) return Bad("merged mate tier out of bounds");
				}
			}
		}
		if (HeroCount > 1) return Bad("multiple heroes hired: " + std::to_string(HeroCount));

		// 3. Unit invariants
		for (size_t I = 0; I < G.Pack.size(); ++I)
		{
			const Unit& U = G.Pack[I];
			if (U.Type < 0 || U.Type >= Riders) return Bad("invalid unit Type");
			if (U.Way < 0 || U.Way >= int(G.Roads.size())) return Bad("invalid unit Way");
			if (!OkP(U.Pos) || !OkF(U.Along) || !OkF(U.Lane) || !OkF(U.Far) || !OkF(U.Own) || !OkF(U.Stuck) ||
			    !OkF(U.Health) || !OkF(U.Max) || !OkF(U.Wet) || !OkF(U.Slow) || !OkF(U.Held) || !OkF(U.Hot) ||
			    !OkF(U.Flash) || !OkF(U.Age) || !OkF(U.Trick) || !OkF(U.Armour) || !OkF(U.SlowBy) || !OkF(U.Burn) ||
			    !OkF(U.Weak) || !OkF(U.WeakBy) || !OkF(U.Shown) || !OkF(U.Low) || !OkF(U.Tired) || !OkF(U.Spur) ||
			    !OkF(U.Tilt) || !OkF(U.Down) || !OkF(U.Under) || !OkF(U.Soft) || !OkF(U.Side) || !OkF(U.SideHit) ||
			    !OkF(U.Beat) || !OkF(U.Lost) || !OkF(U.Hit) || !OkF(U.Wind) || !OkF(U.WindFull) || !OkF(U.MarkWide) ||
			    !OkF(U.MarkAlong) || !OkP(U.Mark) || !OkF(U.Grit) || !OkF(U.GritFull) || !OkP(U.Stray) ||
			    !OkF(U.Rides) || !OkF(U.Shakes))
				return Bad("non-finite unit field on type " + std::to_string(U.Type));
			if (U.Along < 0.f) return Bad("negative unit Along: " + std::to_string(U.Along));
			if (U.Max <= 0.f) return Bad("non-positive unit Max HP");
			if (U.Age > 240.f && !U.Titan) return Bad("stuck unit (Age=" + std::to_string(U.Age) + " type=" + Visitors[U.Type].Name + " along=" + std::to_string(U.Along) + "/" + std::to_string(G.Roads[U.Way].Length) + ")");
		}

		// 4. Things & Effects
		for (const Thing& X : G.Things)
		{
			if (X.Way < 0 || X.Way >= int(G.Roads.size())) return Bad("invalid Thing Way");
			if (!OkP(X.Pos) || !OkF(X.Along) || !OkF(X.Life) || !OkF(X.Total) || !OkF(X.Size) || !OkF(X.Hit) || !OkF(X.Pace) || !OkF(X.Beat))
				return Bad("non-finite Thing field");
		}
		for (const Effect& E : G.Effects)
		{
			if (!OkP(E.From) || !OkP(E.To) || !OkF(E.Life) || !OkF(E.Total) || !OkF(E.Size))
				return Bad("non-finite Effect field");
		}

		// 5. Crates (Parcels) finiteness & reachability by car
		const int H = G.Hired();
		for (const Parcel& P : G.Parcels)
		{
			if (!OkP(P.Pos) || !OkF(P.Age) || !OkF(P.Left)) return Bad("non-finite Parcel field");
			if (CheckCrates && H >= 0)
			{
				const Structure& Hero = G.Towers[size_t(H)];
				const Point HeroPos = Hero.Pos;
				const float DistNow = Distance(HeroPos, P.Pos);
				if (DistNow > DriveWide + 24.f)
				{
					const auto Way = G.Route(HeroPos, P.Pos);
					if (Way.empty() || Distance(Way.back(), P.Pos) > DriveWide + 24.f)
					{
						const auto FromDoor = G.Route(G.Door(), P.Pos);
						const auto CarToDoor = G.Route(HeroPos, G.Door());
						return Bad("unreachable crate at (" + std::to_string(P.Pos.X) + "," + std::to_string(P.Pos.Y) +
							" rolls=" + std::to_string(G.Rolls(P.Pos) ? 1 : 0) +
							" inland=" + std::to_string(Inland(G.Map, P.Pos)) +
							") from car (" + std::to_string(HeroPos.X) + "," + std::to_string(HeroPos.Y) +
							" wheel=" + std::to_string(Hero.bWheel ? 1 : 0) +
							" drives=" + std::to_string(Hero.bDrives ? 1 : 0) +
							" rolls=" + std::to_string(G.Rolls(HeroPos) ? 1 : 0) +
							" inland=" + std::to_string(Inland(G.Map, HeroPos)) +
							"), route end dist=" + std::to_string(Way.empty() ? -1.f : Distance(Way.back(), P.Pos)) +
							", door->crate=" + std::to_string(FromDoor.empty() ? -1.f : Distance(FromDoor.back(), P.Pos)) +
							", car->door=" + std::to_string(CarToDoor.empty() ? -1.f : Distance(CarToDoor.back(), G.Door())));
					}
				}
			}
		}

		// 6. Wave timeout (nobody stuck)
		if (G.State == Phase::Running && G.WaveAge > (G.Fair.Giant() ? 480.f : 300.f))
			return Bad("wave stuck past 300s (pack=" + std::to_string(G.Pack.size()) + " sent=" + std::to_string(G.Sent) + "/" + std::to_string(G.Total()) + ")");

		return { false, {} };
	}

	Point RandomBoardPoint(std::mt19937& Rng)
	{
		return { 110.f + float(Rng() % 1280), 178.f + float(Rng() % 735) };
	}

	Point RandomWildPoint(std::mt19937& Rng)
	{
		switch (Rng() % 6)
		{
		case 0: return { -400.f, -400.f };
		case 1: return { 2500.f, 1500.f };
		case 2: return { 0.f, 0.f };
		case 3: return { 1920.f, 1080.f };
		case 4: return { 5.f, 540.f }; // sea
		default: return RandomBoardPoint(Rng);
		}
	}

	Point FindClearSpot(const Match& G, std::mt19937& Rng, int Tries = 20)
	{
		// Sometimes pick near a special square or near an existing tower (to encourage merges!)
		if (!Islands[G.Map].Squares.empty() && (Rng() % 4 == 0))
		{
			const auto& Sq = Islands[G.Map].Squares[Rng() % Islands[G.Map].Squares.size()];
			if (G.Ground(Sq.At) == Site::Clear) return Sq.At;
		}
		if (G.Built() > 0 && (Rng() % 3 == 0))
		{
			const int Base = int(Rng() % size_t(G.Built()));
			const Point Around = G.Towers[size_t(Base)].Pos;
			for (int K = 0; K < 12; ++K)
			{
				const float Ang = float(Rng() % 360) * 0.0174533f;
				const float Rad = 105.f + float(Rng() % 160);
				const Point P{ Around.X + std::cos(Ang) * Rad, Around.Y + std::sin(Ang) * Rad };
				if (G.Ground(P) == Site::Clear) return P;
			}
		}
		for (int K = 0; K < Tries; ++K)
		{
			const Point P = RandomBoardPoint(Rng);
			if (G.Ground(P) == Site::Clear) return P;
		}
		return RandomBoardPoint(Rng);
	}

	// Execute one random legal or illegal action on G.
	void RandomAction(Match& G, std::mt19937& Rng, bool AllowUndo)
	{
		const int Roll = int(Rng() % 100);
		if (AllowUndo && Roll < 4)
		{
			// Undo by copying the match, mutating the copy wildly, then restoring.
			const Match Snap = G;
			const uint64_t BeforeHash = StateHash(G);
			for (int K = 0; K < 4; ++K) RandomAction(G, Rng, false);
			G = Snap;
			// Also verify the restored snapshot hashes identically.
			if (StateHash(G) != BeforeHash)
			{
				// Force an immediate detectable failure via impossible Coins sentinel only if copy corrupted.
				G.Life = -999;
			}
			return;
		}
		if (Roll < 18) // Build (legal or illegal)
		{
			const bool Illegal = (Rng() % 4 == 0);
			if (Illegal)
			{
				const int BadType = (Rng() % 3 == 0) ? -1 : (Rng() % 2 == 0) ? Kinds : int(Rng() % Kinds);
				G.Build(BadType, RandomWildPoint(Rng));
			}
			else
			{
				// Prefer a merge partner if one exists, otherwise random allowed tower.
				int Type = int(Rng() % Kinds);
				if (G.Built() > 0 && (Rng() % 3 == 0))
				{
					const Structure& T = G.Towers[Rng() % size_t(G.Built())];
					if (T.Merge < 0)
					{
						for (int M = 0; M < Merges; ++M)
							if (Recipes[M].A == T.Type || Recipes[M].B == T.Type)
							{ Type = Recipes[M].A == T.Type ? Recipes[M].B : Recipes[M].A; break; }
					}
				}
				G.Build(Type, FindClearSpot(G, Rng));
			}
			return;
		}
		if (Roll < 36) // Upgrade or Plan + Strive
		{
			if (G.Towers.empty() || (Rng() % 5 == 0))
			{
				const int BadIdx = (Rng() % 2 == 0) ? -1 : int(G.Towers.size()) + 3;
				const int BadPath = (Rng() % 3 == 0) ? -1 : (Rng() % 2 == 0) ? 2 : int(Rng() % 2);
				G.Upgrade(BadIdx, BadPath);
				G.Plan(BadIdx, BadPath, int(Rng() % 9) - 1);
				return;
			}
			const int Idx = int(Rng() % G.Towers.size());
			const int Path = int(Rng() % 2);
			if (Rng() % 3 == 0)
			{
				G.Plan(Idx, Path, int(Rng() % (Steps + 2)));
				G.Strive();
			}
			else G.Upgrade(Idx, Path);
			return;
		}
		if (Roll < 46) // Merge (legal or illegal)
		{
			if (G.Built() >= 2 && (Rng() % 3 != 0))
			{
				for (int A = 0; A < G.Built(); ++A)
					for (int B = 0; B < G.Built(); ++B)
						if (G.RecipeFor(A, B) >= 0 && G.Fuse(A, B) >= 0) return;
			}
			const int N = int(G.Towers.size());
			const int A = (Rng() % 4 == 0) ? -1 : (N ? int(Rng() % N) : 0);
			const int B = (Rng() % 4 == 0) ? N + 2 : (N ? int(Rng() % N) : 0);
			G.Fuse(A, B);
			return;
		}
		if (Roll < 52) // Sell (legal or illegal)
		{
			if (G.Towers.empty() || (Rng() % 3 == 0))
			{
				G.Sell((Rng() % 2 == 0) ? -1 : int(G.Towers.size()));
			}
			else
			{
				// Occasionally sell a tower (especially testing Bank-in-debt and active-Things towers).
				G.Sell(int(Rng() % G.Towers.size()));
			}
			return;
		}
		if (Roll < 62) // Drive: Go / Steer / Park
		{
			const int Sub = int(Rng() % 5);
			if (Sub == 0 && !G.Parcels.empty())
			{
				G.Go(G.Parcels[Rng() % G.Parcels.size()].Pos);
			}
			else if (Sub == 1)
			{
				const int H = G.Hired();
				// Avoid re-running Dijkstra every 0.75s if already driving toward a valid target.
				if (H < 0 || !G.Towers[size_t(H)].bDrives || (Rng() % 4 == 0))
					G.Go(FindClearSpot(G, Rng, 8));
			}
			else if (Sub == 2)
			{
				G.Go(RandomWildPoint(Rng));
			}
			else if (Sub == 3)
			{
				const float Gas = (Rng() % 5 == 0) ? (float(int(Rng() % 200) - 100)) : (float(int(Rng() % 201) - 100) / 100.f);
				const float Turn = (Rng() % 5 == 0) ? (float(int(Rng() % 200) - 100)) : (float(int(Rng() % 201) - 100) / 100.f);
				G.Steer(Gas, Turn, (Rng() % 2) != 0);
			}
			else
			{
				G.Park();
			}
			return;
		}
		if (Roll < 78) // Abilities (legal & illegal slots/indices)
		{
			if (!G.Towers.empty() && (Rng() % 4 != 0))
			{
				for (int I = 0; I < int(G.Towers.size()); ++I)
				{
					if (G.Use(I, 0)) return;
					if (G.Use(I, 1)) return;
				}
			}
			const int BadIdx = G.Towers.empty() ? -1 : (Rng() % 3 == 0 ? -1 : int(Rng() % G.Towers.size()));
			const int BadSlot = (Rng() % 3 == 0) ? -1 : (Rng() % 2 == 0) ? 2 : int(Rng() % 2);
			G.Use(BadIdx, BadSlot);
			return;
		}
		if (Roll < 86) // Prizes (legal & illegal)
		{
			if (G.Choosing())
			{
				if (Rng() % 5 == 0) G.Take((Rng() % 2 == 0) ? -1 : 3); // illegal choice
				G.Take(int(Rng() % 3));
			}
			else
			{
				G.Take(int(Rng() % 4) - 1); // illegal when not choosing
				if (Rng() % 8 == 0) G.Deal(false);
			}
			return;
		}
		if (Roll < 90) // Hero talents (legal & illegal)
		{
			const int Wait = G.TalentWaiting();
			if (Wait >= 0)
			{
				if (Rng() % 5 == 0) G.PickTalent(Wait, (Rng() % 2 == 0) ? -1 : TalentChoices);
				G.PickTalent(Wait, int(Rng() % TalentChoices));
			}
			else
			{
				G.PickTalent(int(Rng() % 5) - 1, int(Rng() % 4) - 1);
			}
			return;
		}
		if (Roll < 94) // Backwash & Crates
		{
			if (Rng() % 2 == 0) G.Ring();
			else if (G.Parcels.size() < 2 && (Rng() % 8 == 0)) G.Drop();
			return;
		}
		if (Roll < 97) // Hire / Seat Gnorman
		{
			if (Rng() % 2 == 0)
			{
				const int Star = (Rng() % 4 == 0) ? -1 : (Rng() % 4 == 0) ? Heroes : int(Rng() % Heroes);
				G.Hire(Star, (Rng() % 3 == 0) ? RandomWildPoint(Rng) : G.Door());
			}
			else
			{
				G.Seat((Rng() % 3 == 0) ? RandomWildPoint(Rng) : G.Nook());
			}
			return;
		}
		// Misc read/query probes (Blind, Find, Snap, Square, Judge, Ascend, Aim changes)
		for (int I = 0; I < G.Built(); ++I) if (G.CanLegend(I)) { G.Ascend(I); break; }
		G.Ascend((Rng() % 2 == 0) ? -1 : int(G.Towers.size()));
		(void)G.LegendSacrifices(G.Towers.empty() ? -1 : int(Rng() % G.Towers.size()));
		(void)G.Blind();
		(void)G.Find(RandomWildPoint(Rng));
		(void)G.Snap(RandomWildPoint(Rng));
		(void)G.Square(RandomWildPoint(Rng));
		if (!Islands[G.Map].Squares.empty()) (void)G.Free(int(Rng() % Islands[G.Map].Squares.size()));
		for (int J = 0; J < JobsEach; ++J) (void)Judge(Jobs[G.Map][J], G);
		if (!G.Towers.empty()) G.Towers[Rng() % G.Towers.size()].Prefer = Aim(Rng() % 4);
	}

	struct GameOutcome
	{
		bool Failed = false;
		std::string Why;
		uint64_t FinalHash = 0;
		int WavesReached = 0;
		Phase EndState = Phase::Ready;
	};

	GameOutcome RunOneGame(unsigned Seed, bool CheckCratesEveryStep, bool Drawn = false)
	{
		std::mt19937 Rng(Seed);
		const int Map = Drawn ? Homemade : int((Seed - 1) % Maps);
		const int Level = Drawn ? Installed().Get(Dial::Hard) : int(((Seed - 1) / Maps) % Levels);
		// Cover Play=0 ("Just play") half the time and all 12 twists the other half.
		const int Play = Drawn ? Twisted : (Rng() % 2 == 0) ? 0 : int(1 + (Rng() % (Twisted - 1)));

		Match G;
		// Mix souvenirs, keepsakes & workshop upgrades deterministically per seed.
		if (Rng() % 3 == 0) G.Tune.Gifts = Earned(int(Rng() % 100));
		if (Rng() % 3 == 0) G.Tune.Extras = unsigned(Rng()) & ((1u << ExtraSouvenirs) - 1u);
		if (Rng() % 3 == 0)
		{
			Work W = 0;
			for (int B = 0; B < Benches; ++B) W = With(W, B, int(Rng() % 4));
			G.Tune.Shop = W;
		}
		// Every fifth game is a boss of the week or a time trial.
		const Contest Event = Seed % 10 == 3 ? GiantOn(int(Seed / 10 % 500), Seed % 20 == 3) : Seed % 10 == 8 ? TrialOn(int(Seed / 10 % 500)) : Contest();
		if (Event.On()) { G.Begin(Event.Map, 1, 0, Event.Seed); G.Enter(Event); }
		else G.Begin(Map, Level, Play, Seed);

		// Usually hire a hero (testing all 9 heroes) and sometimes test starting without one briefly.
		if (Rng() % 10 != 0) G.Hire(int(Rng() % Heroes), G.Door());
		if (Rng() % 4 == 0) G.Seat(G.Nook());

		if (auto F = CheckInvariants(G, "after Begin", true); F.Failed) return { true, F.Why, 0, G.Wave, G.State };

		// Play through the entire game (all waves until Won or Lost, or +3 endless waves on 10% of seeds).
		const bool GoEndless = (Rng() % 10 == 0);
		int MaxWaves = G.Last() + (GoEndless ? 3 : 0);
		if (GoEndless && Rng() % 2 && !Event.On())
		{
			// Far behind the last wave, where nobody may pass or get stuck, with a handful of curses and a choice on the way.
			G.Tune.Invincible = true; G.Coins = 60000;
			G.Skip(G.Last()+1); G.Wave = G.Last(); G.State = Phase::Won; G.GoOn();
			for (int K = int(Rng() % 7); K > 0; --K) G.Hex(Curse(Rng() % Curses), 1 + int(Rng() % CurseTop));
			G.Wave += 5 * int(Rng() % 12);
			MaxWaves = G.Wave + 6;
		}
		else if (GoEndless) G.Endless = true;

		int SafetyWaves = 0;
		while (!G.Finished() && G.Wave < MaxWaves && ++SafetyWaves <= MaxWaves + 5)
		{
			// Between waves: handle prizes, do 8..20 random legal & illegal actions.
			if (G.Choosing())
			{
				G.Take(-1); // illegal
				G.Take(3);  // illegal
				G.Take(int(Rng() % 3));
			}
			for (int Wait = G.TalentWaiting(); Wait >= 0; Wait = G.TalentWaiting())
			{
				G.PickTalent(Wait, -1); // illegal
				G.PickTalent(Wait, TalentChoices); // illegal
				if (!G.PickTalent(Wait, int(Rng() % TalentChoices))) break;
			}
			const int Between = 8 + int(Rng() % 13);
			for (int K = 0; K < Between && !G.Finished(); ++K)
			{
				RandomAction(G, Rng, true);
				if (auto F = CheckInvariants(G, "between-waves action", CheckCratesEveryStep && !G.Parcels.empty()); F.Failed)
					return { true, F.Why, 0, G.Wave, G.State };
			}
			// Always ensure we have at least one tower or hero attempt before sending.
			if (G.Built() == 0 && G.Afford(G.Cost(Cannon))) G.Build(Cannon, FindClearSpot(G, Rng));

			// Illegal Send during Ready? No, Send is legal here.
			if (G.State == Phase::Ready) G.Send();

			// Step through the wave in 0.25s chunks (15 x 1/60s ticks), injecting actions & checking invariants!
			int Chunks = 0;
			int LastWave = G.Wave;
			size_t LastParcels = 0, LastTowers = G.Towers.size();
			Point LastCheckedCar = { -1e9f, -1e9f };
			while (G.State == Phase::Running && ++Chunks <= (G.Fair.Giant() ? 2100 : 1300)) // a giant goes round until he is beaten or the tank is empty
			{
				if (G.Wave != LastWave)
				{
					LastWave = G.Wave;
					Chunks = 0;
					if (G.Wave >= MaxWaves && GoEndless) break;
				}
				if (G.Choosing()) G.Take(int(Rng() % 3));
				if (const int Wait = G.TalentWaiting(); Wait >= 0) G.PickTalent(Wait, int(Rng() % TalentChoices));
				if (Chunks % 6 == 0) RandomAction(G, Rng, (Chunks % 24 == 0));
				// Occasionally try illegal Send() while Running.
				if (Chunks % 23 == 0) G.Send();
				// Occasionally advance with 0 or tiny dt, usually 0.25s.
				const double Dt = (Chunks % 19 == 0) ? (1.0 / 60.0) : 0.25;
				G.Advance(Dt);
				// Check crate reachability immediately whenever a crate spawns or a tower changes, and every 6s while moving.
				bool CheckC = false;
				if (CheckCratesEveryStep && !G.Parcels.empty())
				{
					const int H = G.Hired();
					const Point CarP = H >= 0 ? G.Towers[size_t(H)].Pos : Point{ 0, 0 };
					if (G.Parcels.size() != LastParcels || G.Towers.size() != LastTowers || (Chunks % 24 == 0 && Distance(CarP, LastCheckedCar) > 20.f))
					{
						CheckC = true;
						LastParcels = G.Parcels.size();
						LastTowers = G.Towers.size();
						LastCheckedCar = CarP;
					}
				}
				if (auto F = CheckInvariants(G, "mid-wave step", CheckC); F.Failed)
					return { true, F.Why, 0, G.Wave, G.State };
			}
			// Without breaks the last endless wave is left while it still runs.
			if (G.State == Phase::Running && Chunks > (G.Fair.Giant() ? 2100 : 1300))
			{
				char Line[160]; std::snprintf(Line, sizeof(Line), "wave takes too long: last wave %d, %d still there, %d life left, the first one got to %.0f", G.Last(), int(G.Pack.size()), G.Life, G.Pack.empty() ? 0.f : G.Pack[0].Far);
				return { true, std::string(Line), 0, G.Wave, G.State };
			}
		}

		// After game ends, try illegal actions (must be rejected cleanly and keep invariants).
		for (int K = 0; K < 6; ++K)
		{
			RandomAction(G, Rng, false);
			if (auto F = CheckInvariants(G, "post-finish action", false); F.Failed)
				return { true, F.Why, 0, G.Wave, G.State };
		}
		return { false, {}, StateHash(G), G.Wave, G.State };
	}

	// Dedicated probe for extreme/hostile API inputs (NaN, Inf, out-of-bounds indices) across all 13 islands.
	FailInfo ProbeHostileInputs()
	{
		const float NaN = std::numeric_limits<float>::quiet_NaN();
		const float Inf = std::numeric_limits<float>::infinity();
		for (int M = 0; M < Maps; ++M)
		{
			Match G;
			G.Begin(M, 1, 0, unsigned(1000 + M));
			G.Hire(0, G.Door());
			G.Send();
			G.Advance(0.5);

			// Hostile Steer / Go / Build / Seat / Hire / Use / Take / Free / Upgrade / Sell / Fuse / Advance
			G.Steer(NaN, NaN, true);
			G.Advance(1.0 / 60.0);
			if (auto F = CheckInvariants(G, "hostile Steer(NaN)", false); F.Failed) return F;

			G.Steer(Inf, -Inf, false);
			G.Advance(1.0 / 60.0);
			if (auto F = CheckInvariants(G, "hostile Steer(Inf)", false); F.Failed) return F;

			G.Park();
			G.Go({ NaN, 500.f });
			G.Go({ Inf, -Inf });
			G.Build(Cannon, { NaN, 500.f });
			G.Build(-5, G.Door());
			G.Build(999, G.Door());
			G.Seat({ NaN, 500.f });
			G.Hire(0, { NaN, 500.f });
			G.Hire(-1, G.Door());
			G.Hire(99, G.Door());
			(void)G.Ground({ NaN, NaN });
			(void)G.Snap({ NaN, NaN });
			(void)G.Find({ NaN, NaN });
			(void)G.Square({ NaN, NaN });
			(void)G.Free(-1);
			(void)G.Free(999);
			G.Upgrade(-1, 0);
			G.Upgrade(0, -1);
			G.Upgrade(0, 99);
			G.Plan(0, -1, 3);
			G.Plan(0, 2, 3);
			G.Sell(-1);
			G.Sell(999);
			G.Fuse(-1, 0);
			G.Fuse(0, 0);
			G.Use(-1, 0);
			G.Use(0, -1);
			G.Use(0, 2);
			G.Use(0, 99);
			G.Take(-1);
			G.Take(99);
			G.Advance(-1.0);
			G.Advance(NaN);
			G.Advance(1.0 / 60.0);
			if (auto F = CheckInvariants(G, "hostile API sweep", false); F.Failed) return F;
		}
		return { false, {} };
	}

	int RunSingle(unsigned Seed)
	{
		const GameOutcome A = RunOneGame(Seed, true);
		if (A.Failed)
		{
			std::fprintf(stderr, "FAIL seed=%u: %s\n", Seed, A.Why.c_str());
			return 1;
		}
		const GameOutcome B = RunOneGame(Seed, true);
		if (B.Failed)
		{
			std::fprintf(stderr, "FAIL(replay) seed=%u: %s\n", Seed, B.Why.c_str());
			return 1;
		}
		if (A.FinalHash != B.FinalHash)
		{
			std::fprintf(stderr, "NONDETERMINISTIC seed=%u: hashA=%llu hashB=%llu\n",
				Seed, (unsigned long long)A.FinalHash, (unsigned long long)B.FinalHash);
			return 1;
		}
		std::printf("PASS seed=%u (waves=%d state=%d hash=%llu)\n",
			Seed, A.WavesReached, int(A.EndState), (unsigned long long)A.FinalHash);
		return 0;
	}
	int RunRegressions()
	{
		int Fails = 0;
		auto Check = [&](const char* Name, bool Ok, const std::string& Detail = "") {
			if (Ok) std::printf("PASS regress:%s\n", Name);
			else { ++Fails; std::fprintf(stderr, "FAIL regress:%s%s%s\n", Name, Detail.empty() ? "" : " - ", Detail.c_str()); }
		};

		// 1. Hostile API inputs (Steer(NaN/Inf), Free(-1/999), Go/Build/Hire/Seat(NaN), Advance(NaN/-1))
		{
			const FailInfo H = ProbeHostileInputs();
			Check("hostile_api_nan_oob", !H.Failed, H.Why);
		}

		// 2. Prize::Sea clamps Charge <= SeaAt() (seed 24)
		{
			const GameOutcome R = RunOneGame(24, false);
			Check("prize_sea_charge_clamp_seed24", !R.Failed, R.Why);
		}

		// 3. Invalid hero ability slot (Slot = -1 or 2) must be rejected and not fire another hero's ability or Clap()
		{
			Match G;
			G.Begin(0, 1, 0, 77);
			const int H = G.Hire(0, G.Door()); // Nana Nitro (Role=0)
			G.Towers[size_t(H)].Level = TopLevel;
			G.Taken |= 1u << int(Prize::Applause);
			G.Send();
			G.Advance(0.1);
			const bool BadNeg = G.Use(H, -1);
			const bool BadTwo = G.Use(H, 2);
			const bool BadThree = G.Use(H, 3);
			const bool ClapFired = G.Towers[size_t(H)].Hurry > 0.f;
			Check("hero_invalid_ability_slot", !BadNeg && !BadTwo && !BadThree && !ClapFired,
				"Use(-1)=" + std::to_string(BadNeg) + " Use(2)=" + std::to_string(BadTwo) +
				" Use(3)=" + std::to_string(BadThree) + " Hurry=" + std::to_string(G.Towers[size_t(H)].Hurry));
		}

		// 4. Prize::Piggy must not subtract wave pay when Coins < 0 under Clamantha credit
		{
			Match G;
			G.Begin(0, 1, 0, 77);
			G.Coins = 2000;
			int BIdx = -1;
			for (float X = 200; X < 1200 && BIdx < 0; X += 40)
				for (float Y = 220; Y < 860 && BIdx < 0; Y += 40)
					if (G.Ground({ X, Y }) == Site::Clear) BIdx = G.Build(Bank, { X, Y });
			if (BIdx >= 0) { G.Upgrade(BIdx, 1); G.Upgrade(BIdx, 1); G.Upgrade(BIdx, 1); G.Upgrade(BIdx, 1); } // B4 -> Credit=500
			G.Taken |= 1u << int(Prize::Piggy);
			G.Coins = -400; // legal debt within Credit=500
			Match Ref = G;
			Ref.Taken &= ~(1u << int(Prize::Piggy));
			G.Only(Surfer, 1); Ref.Only(Surfer, 1);
			G.Advance(0.1); Ref.Advance(0.1);
			G.Pack.clear(); Ref.Pack.clear();
			G.Advance(0.1); Ref.Advance(0.1);
			Check("piggy_no_negative_interest", G.Saved >= Ref.Saved && G.Saved >= 0,
				"Piggy Saved=" + std::to_string(G.Saved) + " Ref Saved=" + std::to_string(Ref.Saved));
		}

		// 5. Selling Clamantha Bank while in debt must not leave Coins < -Credit()
		{
			Match G;
			G.Begin(0, 1, 0, 77);
			G.Taken |= (1u << int(Prize::Starter)) | (1u << int(Prize::Sale));
			G.Tune.Shop = With(0, Bank, 3);
			G.Coins = 5000;
			// Build a Coupons bank (A4) next to our Loan Shark bank (B4) to maximize discount so Paid*3/4 < 500!
			Point P1 = { 0, 0 }, P2 = { 0, 0 };
			for (float X = 200; X < 1200 && P1.X == 0; X += 30)
				for (float Y = 220; Y < 860 && P1.X == 0; Y += 30)
					if (G.Ground({ X, Y }) == Site::Clear && G.Ground({ X + 110, Y }) == Site::Clear)
					{ P1 = { X, Y }; P2 = { X + 110, Y }; }
			const int AIdx = G.Build(Bank, P1);
			for (int K = 0; K < 4 && AIdx >= 0; ++K) G.Upgrade(AIdx, 0); // Coupons (15% off nearby)
			const int BIdx = G.Build(Bank, P2);
			for (int K = 0; K < 4 && BIdx >= 0; ++K) G.Upgrade(BIdx, 1); // B4 -> Credit=500
			G.Coins = -500;
			G.Sell(BIdx);
			Check("sell_bank_keeps_credit_invariant", G.Coins >= -G.Credit(),
				"Coins=" + std::to_string(G.Coins) + " Credit=" + std::to_string(G.Credit()));
		}

		// 6. Car driving near shore/towers via Steer/Rolls must still route to crates
		for (unsigned S : { 3u, 4u, 6u, 8u, 9u, 15u, 16u, 24u, 31u, 509u, 1075u, 1458u, 1462u, 1488u, 5053u })
		{
			const GameOutcome R = RunOneGame(S, true);
			const std::string Name = "car_route_crate_seed" + std::to_string(S);
			Check(Name.c_str(), !R.Failed, R.Why);
		}

		// 7. Building a tower on/around an active crate must not trap the crate (unit + seed 14)
		{
			Match G;
			G.Begin(0, 1, 0, 77);
			G.Hire(0, G.Door());
			G.Coins = 10000;
			Point Spot{ 0, 0 };
			for (float X = 250; X < 1100 && Spot.X == 0; X += 30)
				for (float Y = 220; Y < 820 && Spot.X == 0; Y += 30)
					if (G.Ground({ X, Y }) == Site::Clear && Distance({ X, Y }, G.Door()) > 200) Spot = { X, Y };
			G.Parcels.push_back({ Spot, Treat::Coins });
			const int BuiltIdx = G.Build(Cannon, Spot);
			const Point CrateP = G.Parcels.front().Pos;
			const auto Way = G.Route(G.Towers.back().Pos, CrateP);
			Check("build_on_crate_slides_crate_out", BuiltIdx >= 0 && G.Rolls(CrateP) && !Way.empty() && Distance(Way.back(), CrateP) <= DriveWide + 24.f,
				"rolls=" + std::to_string(G.Rolls(CrateP) ? 1 : 0) + " dist=" + std::to_string(Way.empty() ? -1.f : Distance(Way.back(), CrateP)));
			const GameOutcome R = RunOneGame(14, true);
			Check("build_does_not_trap_crate_seed14", !R.Failed, R.Why);
		}

		// 8. Match::Deal under Piggy bank (Pay()<=0, 21 eligible prizes) must stop cleanly instead of looping forever
		{
			Match G;
			G.Begin(0, 1, 2, 77); // Play=2: Piggy bank (Pay()==0, 3 prizes excluded -> 21 eligible)
			int DealtCount = 0;
			while (DealtCount < 30 && G.Deal(true))
			{
				if (!G.Take(0)) break;
				++DealtCount;
			}
			Check("deal_piggy_bank_no_infinite_loop", DealtCount == 19 && !G.Deal(true),
				"DealtCount=" + std::to_string(DealtCount));
		}

		// 9. All 15 Legends: ascend each kind on Storm, test hostile Ascend, and run live combat under CheckInvariants
		{
			bool AllOk = true;
			std::string FirstErr;
			for (int K = 0; K < Kinds && AllOk; ++K)
			{
				Match G;
				G.Begin(K % Maps, 3, 0, 700u + unsigned(K));
				G.Coins = 100000;
				G.Hire(K % Heroes, G.Door());
				std::mt19937 LocalRng(900u + unsigned(K));
				const int Side = K % 2;
				int Host = G.Build(K, FindClearSpot(G, LocalRng));
				int S1 = G.Build(K, FindClearSpot(G, LocalRng));
				int S2 = G.Build(K, FindClearSpot(G, LocalRng));
				for (int Step = 0; Step < Steps; ++Step) G.Upgrade(Host, Side);
				for (int Step = 0; Step < Steps - 1; ++Step) { G.Upgrade(S1, 1 - Side); G.Upgrade(S2, 1 - Side); }
				const int L = G.Ascend(Host);
				if (L < 0 || !G.Towers[size_t(L)].bLegend) { AllOk = false; FirstErr = "Ascend failed for kind " + std::to_string(K); break; }
				// Hostile Ascend calls after ascending.
				if (G.Ascend(L) >= 0 || G.Ascend(-1) >= 0 || G.Ascend(999) >= 0) { AllOk = false; FirstErr = "Illegal Ascend accepted"; break; }
				G.Skip(38);
				G.Send();
				for (int Step = 0; Step < 40 && G.State == Phase::Running; ++Step)
				{
					G.Advance(0.25);
					if (const FailInfo F = CheckInvariants(G, "legend combat", false); F.Failed) { AllOk = false; FirstErr = F.Why; break; }
				}
			}
			Check("all_15_legends_combat_invariants", AllOk, FirstErr);
		}

		std::printf("Regression summary: %d failures\n", Fails);
		return Fails == 0 ? 0 : 1;
	}
}

// Any island a code can describe. Half are surprises, half are a code with a few letters changed, if it still loads.
static Draft AnyDrawn(unsigned Seed)
{
	std::mt19937 Rng(Seed * 2654435761u);
	Draft D = Surprise(Seed);
	// Every number somewhere in its range, which no sane person would do.
	if (Rng() % 2) for (int K = 0; K < Dials; ++K) if (Rng() % 3 == 0) D.Knob[K] = int(Rng() % DialOf(Dial(K)).Values.size());
	if (Rng() % 3 == 0) D.Towers = unsigned(Rng());
	D.bNonstop = Rng() % 4 == 0; D.bPure = Rng() % 5 == 0; D.bBoxes = Rng() % 3 != 0; D.bApart = Rng() % 6 == 0;
	Mend(D);
	Draft Back;
	return ReadCode(WriteCode(D), Back) == Reading::Good ? Back : Surprise(Seed);
}
// The island is one for the whole program, so these games come one after the other.
static int RunDrawn(int Games, unsigned First)
{
	int Fails = 0, Won = 0;
	for (int K = 0; K < Games; ++K)
	{
		const unsigned Seed = First + unsigned(K);
		Install(AnyDrawn(Seed));
		const GameOutcome A = RunOneGame(Seed, false, true);
		Won += A.EndState == Phase::Won;
		if (A.Failed) { if (++Fails < 25) std::fprintf(stderr, "FAIL drawn seed=%u wave %d: %s\n", Seed, A.WavesReached, A.Why.c_str()); continue; }
		if (K % 4 == 0 && RunOneGame(Seed, false, true).FinalHash != A.FinalHash) { ++Fails; std::fprintf(stderr, "NONDETERMINISTIC drawn seed=%u\n", Seed); }
	}
	std::printf("Drawn islands: %d/%d games passed, %d of them won\n", Games - Fails, Games, Won);
	return Fails ? 1 : 0;
}

int main(int Argc, char** Argv)
{
	if (Argc >= 2 && std::string(Argv[1]) == "drawn") return RunDrawn(Argc >= 3 ? std::atoi(Argv[2]) : 60, Argc >= 4 ? unsigned(std::strtoul(Argv[3], nullptr, 10)) : 1u);
	if (Argc >= 2 && std::string(Argv[1]) == "one")
	{
		const unsigned Seed = Argc >= 3 ? unsigned(std::strtoul(Argv[2], nullptr, 10)) : 1u;
		return RunSingle(Seed);
	}
	if (Argc >= 2 && std::string(Argv[1]) == "hostile")
	{
		const FailInfo F = ProbeHostileInputs();
		if (F.Failed) { std::fprintf(stderr, "FAIL hostile: %s\n", F.Why.c_str()); return 1; }
		std::printf("PASS hostile API sweep (all %d islands)\n", Maps);
		return 0;
	}
	if (Argc >= 2 && std::string(Argv[1]) == "regress")
	{
		return RunRegressions();
	}

	int Games = Argc >= 2 ? std::atoi(Argv[1]) : 2000;
	unsigned BaseSeed = Argc >= 3 ? unsigned(std::strtoul(Argv[2], nullptr, 10)) : 1u;
	bool DetAll = false;
	bool RunHostile = true;
	bool CheckCrates = true;
	for (int I = 1; I < Argc; ++I)
	{
		if (std::string(Argv[I]) == "--det-all") DetAll = true;
		if (std::string(Argv[I]) == "--no-hostile") RunHostile = false;
		if (std::string(Argv[I]) == "--no-crates") CheckCrates = false;
	}

	// 1. Hostile API sweep first.
	if (RunHostile)
	{
		if (const FailInfo H = ProbeHostileInputs(); H.Failed)
		{
			std::fprintf(stderr, "FAIL hostile: %s\n", H.Why.c_str());
			return 1;
		}
	}

	// 2. Multi-threaded fuzzing across all islands and levels.
	const int Threads = std::max(1, int(std::thread::hardware_concurrency()));
	std::atomic<int> Next{ 0 };
	std::atomic<int> Done{ 0 };
	std::atomic<int> FailedCount{ 0 };
	std::atomic<int> DetChecked{ 0 };
	std::mutex LogMu;

	std::vector<std::thread> Pool;
	Pool.reserve(size_t(Threads));
	for (int T = 0; T < Threads; ++T)
	{
		Pool.emplace_back([&] {
			while (true)
			{
				const int Idx = Next.fetch_add(1);
				if (Idx >= Games) break;
				const unsigned Seed = BaseSeed + unsigned(Idx);
				const GameOutcome A = RunOneGame(Seed, CheckCrates);
				if (A.Failed)
				{
					const int N = FailedCount.fetch_add(1);
					if (N < 25)
					{
						std::lock_guard<std::mutex> Lk(LogMu);
						std::fprintf(stderr, "FAIL seed=%u: %s\n", Seed, A.Why.c_str());
						std::fflush(stderr);
					}
				}
				else if (DetAll || (Idx % 4 == 0))
				{
					// Verify determinism (same seed -> exact same game) on every game if --det-all, else 1 in 4 (500+ games).
					DetChecked.fetch_add(1);
					const GameOutcome B = RunOneGame(Seed, false);
					if (B.Failed || A.FinalHash != B.FinalHash)
					{
						const int N = FailedCount.fetch_add(1);
						if (N < 25)
						{
							std::lock_guard<std::mutex> Lk(LogMu);
							std::fprintf(stderr, "NONDETERMINISTIC seed=%u: hashA=%llu hashB=%llu (%s)\n",
								Seed, (unsigned long long)A.FinalHash, (unsigned long long)B.FinalHash, B.Why.c_str());
							std::fflush(stderr);
						}
					}
				}
				const int Finished = Done.fetch_add(1) + 1;
				if (Finished % 200 == 0 || Finished == Games)
				{
					std::lock_guard<std::mutex> Lk(LogMu);
					std::printf("Progress: %d/%d games (%d failures, %d determinism checks)\n",
						Finished, Games, FailedCount.load(), DetChecked.load());
					std::fflush(stdout);
				}
			}
		});
	}
	for (auto& Th : Pool) Th.join();

	const int Fails = FailedCount.load();
	std::printf("Fuzz summary: %d/%d games passed (%d determinism replays checked, %d failures)\n",
		Games - Fails, Games, DetChecked.load(), Fails);
	return Fails == 0 ? 0 : 1;
}
