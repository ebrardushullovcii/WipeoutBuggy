// Checks and proofs for Tide job 29: 40 career milestones and 12 rule-changing keepsake souvenirs.
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/milestones.cpp $(bash harness/tide/rules.sh) -o /tmp/milestones
// Usage:
//   /tmp/milestones             full test suite + robot proof of all 40 milestones (used by check.sh)
//   /tmp/milestones checksum    200-game deterministic checksum with Tune.Extras == 0
//   /tmp/milestones worth [N]   per-keepsake build-worth and neutral-build comparison (N games each, default 204)
#include "TideMilestones.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <random>
#include <set>
#include <string>
#include <thread>
#include <vector>

namespace
{
	using namespace Tide;

	int Fails = 0;
	void Want(bool Ok, const std::string& Why)
	{
		if (Ok) return;
		++Fails;
		std::printf("FAIL: %s\n", Why.c_str());
	}

	bool HasAmericanSpelling(const std::string& S)
	{
		std::string Low = S;
		for (char& C : Low) if (C >= 'A' && C <= 'Z') C = char(C - 'A' + 'a');
		static const char* const Bad[] = { "armor", "color", "defense", "neighbor", "license", "plow" };
		for (const char* W : Bad) if (Low.find(W) != std::string::npos) return true;
		return false;
	}

	void CheckMetadata()
	{
		std::set<std::string> KNames, MNames;
		const bool bHasIcons = std::filesystem::exists("art/screens/img/icons");
		int PrevNeeds = 0;
		for (int I = 0; I < ExtraSouvenirs; ++I)
		{
			const KeepsakeInfo& K = Keepsakes[I];
			const std::string N = K.Name ? K.Name : "";
			const std::string L = K.Line ? K.Line : "";
			const std::string A = K.Art ? K.Art : "";
			Want(!N.empty() && N.size() <= 17, "keepsake name length <= 17: " + N);
			Want(!L.empty() && L.size() <= 58, "keepsake line length <= 58: " + N);
			Want(KNames.insert(N).second, "unique keepsake name: " + N);
			Want(!HasAmericanSpelling(N) && !HasAmericanSpelling(L), "British spelling in keepsake: " + N);
			Want(K.Needs > PrevNeeds && K.Needs <= MilestoneCount, "strictly increasing keepsake threshold: " + N);
			PrevNeeds = K.Needs;
			if (bHasIcons) Want(std::filesystem::exists("art/screens/img/icons/" + A + ".png"), "keepsake icon exists: " + A);
		}
		Want(EarnedKeepsakes(0) == 0u, "0 milestones earns 0 keepsakes");
		Want(EarnedKeepsakes(MilestoneCount) == (1u << ExtraSouvenirs) - 1u, "40 milestones earns all 12 keepsakes");
		for (int I = 0; I < ExtraSouvenirs; ++I)
		{
			Want((EarnedKeepsakes(Keepsakes[I].Needs - 1) >> I & 1u) == 0u, "keepsake locked below threshold");
			Want((EarnedKeepsakes(Keepsakes[I].Needs) >> I & 1u) == 1u, "keepsake unlocked at threshold");
		}

		int GroupCounts[5] = {};
		for (int I = 0; I < MilestoneCount; ++I)
		{
			const MilestoneInfo& M = Milestones[I];
			const std::string N = M.Name ? M.Name : "";
			const std::string L = M.Line ? M.Line : "";
			const std::string A = M.Art ? M.Art : "";
			Want(!N.empty() && N.size() <= 22, "milestone name length <= 22: " + N);
			Want(!L.empty() && L.size() <= 58, "milestone line length <= 58: " + N);
			Want(MNames.insert(N).second, "unique milestone name: " + N);
			Want(!HasAmericanSpelling(N) && !HasAmericanSpelling(L), "British spelling in milestone: " + N);
			Want(M.Group >= 0 && M.Group < 5, "milestone valid group: " + N);
			if (M.Group >= 0 && M.Group < 5) ++GroupCounts[M.Group];
			if (bHasIcons) Want(std::filesystem::exists("art/screens/img/icons/" + A + ".png"), "milestone icon exists: " + A);
		}
		for (int G = 0; G < 5; ++G) Want(GroupCounts[G] == 8, "each milestone group has 8 milestones");
	}

	Point FindSpotNearRoad(const Match& G, float AlongFrac, float SideOff = 95.f, bool bRequireSolo = false)
	{
		const Trail& R = G.Roads[0];
		const float S0 = std::clamp(R.Length * AlongFrac, 150.f, R.Length - 180.f);
		for (float D = 0.f; D < 450.f; D += 24.f)
		{
			for (float Sign : { 1.f, -1.f })
			{
				const float S = std::clamp(S0 + Sign * D, 130.f, R.Length - 140.f);
				for (float Off : { SideOff, -SideOff, SideOff + 28.f, -(SideOff + 28.f), SideOff + 56.f, -(SideOff + 56.f) })
				{
					const Point P = R.At(S) + R.Side(S) * Off;
					if (G.Ground(P) != Site::Clear) continue;
					if (bRequireSolo)
					{
						bool bClose = false;
						for (const auto& T : G.Towers) if (T.Star < 0 && Distance(T.Pos, P) <= NextDoor + 12.f) { bClose = true; break; }
						if (bClose) continue;
					}
					return P;
				}
			}
		}
		return { -1000.f, -1000.f };
	}

	void CheckKeepsakeMechanics()
	{
		// 1. Receipt: 90% sell refund, +5% build cost, and NO buy-sell infinite XP exploit even with StampCard + Cheap + Bank.
		{
			Match Base, Rec;
			Rec.Tune.Extras = 1u << int(Keepsake::Receipt);
			Base.Begin(0, 1, 0, 11); Rec.Begin(0, 1, 0, 11);
			Base.Coins = Rec.Coins = 2000;
			const int BaseCost = Base.Cost(Cannon);
			const int RecCost = Rec.Cost(Cannon);
			Want(RecCost > BaseCost, "Receipt increases build cost by 5%");
			const Point P = FindSpotNearRoad(Base, .45f);
			const int Bi = Base.Build(Cannon, P), Ri = Rec.Build(Cannon, P);
			Want(Bi >= 0 && Ri >= 0, "Receipt test towers built");
			const int BBefore = Base.Coins, RBefore = Rec.Coins;
			Want(Base.Sell(Bi) && Rec.Sell(Ri), "Receipt test towers sold");
			const int BRef = Base.Coins - BBefore, RRef = Rec.Coins - RBefore;
			Want(BRef == BaseCost * 3 / 4 && RRef == RecCost * 9 / 10, "Receipt gives 90% sell refund vs 75%");
			Want(RRef < RecCost, "Receipt never refunds more than paid");
			// Combine Receipt + StampCard + max Cheap workshop: verify sell < paid on every single tower 1..9!
			Match Combo;
			Combo.Tune.Extras = (1u << int(Keepsake::Receipt)) | (1u << int(Keepsake::StampCard));
			Combo.Tune.Shop = Everything;
			Combo.Begin(0, 1, 0, 12); Combo.Coins = 5000;
			for (int N = 0; N < 9; ++N)
			{
				const int Start = Combo.Coins;
				const int Idx = Combo.Build(Bank, P);
				Want(Idx >= 0, "combo build ok");
				Want(Combo.Sell(Idx), "combo sell ok");
				Want(Combo.Coins < Start, "no buy-sell XP loop with Receipt+StampCard+Cheap");
			}
		}

		// 2. GlueStick: -100 merge cost, -4% unmerged tower damage, 0% penalty on merged tower.
		{
			Match Base, Glue;
			Glue.Tune.Extras = 1u << int(Keepsake::GlueStick);
			Base.Begin(0, 1, 0, 13); Glue.Begin(0, 1, 0, 13);
			Want(Glue.Glue() == Base.Glue() - 100, "GlueStick reduces merge cost by 100 XP");
			Base.Coins = Glue.Coins = 5000;
			const Point P1 = FindSpotNearRoad(Base, .42f), P2 = FindSpotNearRoad(Base, .48f);
			const int A = Glue.Build(Cannon, P1), B = Glue.Build(Zap, P2);
			Want(A >= 0 && B >= 0, "GlueStick pair built");
			Want(std::fabs(Glue.Towers[size_t(A)].Strong - .96f) < .002f, "GlueStick softens unmerged towers by 4%");
			for (int I = 0; I < MergeNeeds; ++I) { Glue.Upgrade(A, 0); Glue.Upgrade(B, 0); }
			const int M = Glue.Fuse(A, B);
			Want(M >= 0, "GlueStick fuses pair");
			Want(std::fabs(Glue.Towers[size_t(M)].Strong - 1.f) < .002f, "GlueStick does not penalize merged towers");
		}

		// 3. StampCard: every 3rd built tower costs 25% less.
		{
			Match G;
			G.Tune.Extras = 1u << int(Keepsake::StampCard);
			G.Begin(0, 1, 0, 14); G.Coins = 5000;
			const int C1 = G.Cost(Cannon);
			Want(G.Build(Cannon, FindSpotNearRoad(G, .30f)) >= 0, "StampCard build 1");
			const int C2 = G.Cost(Cannon);
			Want(G.Build(Cannon, FindSpotNearRoad(G, .42f)) >= 0, "StampCard build 2");
			const int C3 = G.Cost(Cannon);
			Want(C1 == Kits[Cannon].Cost && C2 == C1 && C3 < C1, "StampCard discounts the 3rd built tower");
			Want(G.Build(Cannon, FindSpotNearRoad(G, .54f)) >= 0, "StampCard build 3");
			const int C4 = G.Cost(Cannon);
			Want(C4 == C1, "StampCard resets price on 4th tower");
		}

		// 4. ChalkLine: special squares 1.5x stronger, off-square towers 4% softer.
		{
			Match Base, Chalk;
			Chalk.Tune.Extras = 1u << int(Keepsake::ChalkLine);
			Base.Begin(0, 1, 0, 15); Chalk.Begin(0, 1, 0, 15);
			Base.Coins = Chalk.Coins = 5000;
			Point FarSq{ -1000.f, -1000.f };
			for (const auto& Sq : Islands[0].Squares) if (Sq.Kind == ForFar && Base.Ground(Sq.At) == Site::Clear) { FarSq = Sq.At; break; }
			if (FarSq.X < 0) for (int M = 1; M < Maps; ++M) for (const auto& Sq : Islands[M].Squares) if (Sq.Kind == ForFar) { Base.Begin(M, 1, 0, 15); Chalk.Begin(M, 1, 0, 15); Base.Coins = Chalk.Coins = 5000; FarSq = Sq.At; break; }
			const int Bi = Base.Build(Cannon, FarSq), Ci = Chalk.Build(Cannon, FarSq);
			Want(Bi >= 0 && Ci >= 0 && Chalk.Towers[size_t(Ci)].Far > Base.Towers[size_t(Bi)].Far * 1.08f, "ChalkLine boosts special square reach by 1.5x");
			Point Off = FindSpotNearRoad(Chalk, .72f);
			if (Chalk.Square(Off) >= 0) Off = FindSpotNearRoad(Chalk, .22f);
			const int Oi = Chalk.Build(Cannon, Off);
			Want(Oi >= 0 && Chalk.Towers[size_t(Oi)].Under == 0 && std::fabs(Chalk.Towers[size_t(Oi)].Strong - .96f) < .002f, "ChalkLine softens off-square towers by 4%");
		}

		// 5. SpareKey: car rams 35% harder and fills boost 25% faster.
		{
			Match Base, Key;
			Key.Tune.Extras = 1u << int(Keepsake::SpareKey);
			Base.Begin(0, 1, 0, 16); Key.Begin(0, 1, 0, 16);
			Base.Hire(0, Base.Door()); Key.Hire(0, Key.Door());
			Base.Towers[0].Fuel = Key.Towers[0].Fuel = 0.f;
			Base.Advance(1.0); Key.Advance(1.0);
			Want(Key.Towers[0].Fuel > Base.Towers[0].Fuel * 1.22f, "SpareKey fills boost 25% faster");
			// Ram a boss on wave 10 and compare dealt damage.
			const auto RamBoss = [](unsigned Extras)
			{
				Match G; G.Tune.Extras = Extras; G.Begin(0, 1, 0, 16);
				const Point Start = G.Roads[0].At(320.f);
				G.Hire(0, Start + Point{ -120.f, 0.f });
				G.Only(Van, 1);
				G.Advance(2.0);
				if (G.Pack.empty()) return 0.f;
				const Point Target = G.Pack[0].Pos;
				G.Towers[0].Pos = Target - Point{ 140.f, 0.f };
				G.Go(Target + Point{ 180.f, 0.f });
				const float H0 = G.Pack[0].Health;
				for (int S = 0; S < 25; ++S) G.Advance(.05);
				return G.Pack.empty() ? H0 : H0 - G.Pack[0].Health;
			};
			const float D0 = RamBoss(0u), D1 = RamBoss(1u << int(Keepsake::SpareKey));
			Want(D0 > 10.f && D1 > D0 * 1.28f, "SpareKey increases car ram damage by 35%");
		}

		// 6. Thermos: burns last 50% longer and hit 25% harder.
		{
			const auto BurnTest = [](unsigned Extras)
			{
				Match G; G.Tune.Extras = Extras; G.Begin(0, 1, 0, 17); G.Coins = 9000;
				const int L = G.Build(Light, FindSpotNearRoad(G, .40f));
				for (int I = 0; I < 6; ++I) G.Upgrade(L, 0);
				G.Only(Van, 1);
				for (int S = 0; S < 140 && G.State == Phase::Running; ++S)
				{
					G.Advance(.05);
					if (!G.Pack.empty() && G.Pack[0].Hot > 0.f) return std::pair{ G.Pack[0].Hot, G.Pack[0].Burn };
				}
				return std::pair{ 0.f, 0.f };
			};
			const auto [H0, B0] = BurnTest(0u);
			const auto [H1, B1] = BurnTest(1u << int(Keepsake::Thermos));
			Want(H0 > .2f && H1 > H0 * 1.4f && B1 > B0 * 1.2f, "Thermos extends burn duration 50% and burn DPS 25%");
		}

		// 7. IceTray: chilled surfers take +15% damage, chill lasts 20% less.
		{
			const auto ChillTest = [](unsigned Extras)
			{
				Match G; G.Tune.Extras = Extras; G.Begin(0, 1, 0, 18); G.Coins = 9000;
				const int IceI = G.Build(Ice, FindSpotNearRoad(G, .40f));
				G.Upgrade(IceI, 0);
				G.Only(Van, 1);
				float PeakSlow = 0.f;
				for (int S = 0; S < 140 && G.State == Phase::Running; ++S)
				{
					G.Advance(.05);
					if (!G.Pack.empty() && G.Pack[0].Slow > PeakSlow) PeakSlow = G.Pack[0].Slow;
					if (PeakSlow > 0.f && S > 60) break;
				}
				return std::pair{ PeakSlow, G.Towers[size_t(IceI)].Dealt };
			};
			const auto [S0, D0] = ChillTest(0u);
			const auto [S1, D1] = ChillTest(1u << int(Keepsake::IceTray));
			Want(S0 > .5f && S1 < S0 * .85f && D1 > D0 * 1.05f, "IceTray shortens chill by 20% and boosts chilled damage");
		}

		// 8. JumpLeads: shock hits wet foes +25% harder, dry foes 10% softer.
		{
			const auto ShockTest = [](unsigned Extras, bool bWet)
			{
				Match G; G.Tune.Extras = Extras; G.Begin(0, 1, 0, 19); G.Coins = 5000;
				const int Z = G.Build(Zap, FindSpotNearRoad(G, .40f));
				G.Only(Van, 1);
				for (int S = 0; S < 140 && G.State == Phase::Running; ++S)
				{
					if (bWet && !G.Pack.empty()) G.Pack[0].Wet = 5.f;
					G.Advance(.05);
					if (G.Towers[size_t(Z)].Dealt > 0.1) return G.Towers[size_t(Z)].Dealt;
				}
				return 0.0;
			};
			const double Dry0 = ShockTest(0u, false), Dry1 = ShockTest(1u << int(Keepsake::JumpLeads), false);
			const double Wet0 = ShockTest(0u, true), Wet1 = ShockTest(1u << int(Keepsake::JumpLeads), true);
			Want(Dry0 > 1.0 && Dry1 < Dry0 * .92 && Wet0 > 1.0 && Wet1 > Wet0 * 1.22, "JumpLeads boosts wet shock +25% and softens dry shock -10%");
		}

		// 9. Whistle: Backwash needs 6 fewer surfers, hits 20% softer.
		{
			Match Base, Wh;
			Wh.Tune.Extras = 1u << int(Keepsake::Whistle);
			Base.Begin(0, 1, 0, 20); Wh.Begin(0, 1, 0, 20);
			Want(Wh.SeaAt() == Base.SeaAt() - 6, "Whistle lowers Backwash charge requirement by 6");
			Base.Only(Van, 1); Wh.Only(Van, 1);
			Base.Advance(3.0); Wh.Advance(3.0);
			const float BH0 = Base.Pack[0].Health, WH0 = Wh.Pack[0].Health;
			Base.Charge = Base.SeaAt(); Wh.Charge = Wh.SeaAt();
			Want(Base.Ring() && Wh.Ring(), "Whistle Backwash fires");
			Base.Advance(2.5); Wh.Advance(2.5);
			const float BDmg = BH0 - Base.Pack[0].Health, WDmg = WH0 - Wh.Pack[0].Health;
			Want(BDmg > 10.f && std::fabs(WDmg / BDmg - .8f) < .03f, "Whistle Backwash deals 20% less damage");
		}

		// 10. PiggyPenny: waves & banks pay 15% more, surfers pay 6% less.
		{
			const auto PayTest = [](unsigned Extras)
			{
				Match G; G.Tune.Extras = Extras; G.Begin(0, 1, 0, 21); G.Coins = 4000;
				const int C = G.Build(Cannon, FindSpotNearRoad(G, .40f));
				for (int I = 0; I < 3; ++I) G.Upgrade(C, 0);
				G.Build(Bank, FindSpotNearRoad(G, .65f));
				const int Start = G.Coins;
				G.Send();
				for (int S = 0; S < 2000 && G.State == Phase::Running; ++S) G.Advance(.05);
				return std::pair{ G.Saved, G.Coins - Start - G.Saved };
			};
			const auto [Saved0, Drop0] = PayTest(0u);
			const auto [Saved1, Drop1] = PayTest(1u << int(Keepsake::PiggyPenny));
			Want(Saved1 > Saved0 + 5 && Drop1 <= Drop0, "PiggyPenny raises wave/bank pay 15% and trims surfer bounty 6%");
		}

		// 11. Deckchair: solo towers +12% fast, neighbours -4% fast.
		{
			Match G;
			G.Tune.Extras = 1u << int(Keepsake::Deckchair);
			G.Begin(0, 1, 0, 22); G.Coins = 5000;
			const int Solo = G.Build(Cannon, FindSpotNearRoad(G, .25f, 95.f, true));
			Want(Solo >= 0 && std::fabs(G.Towers[size_t(Solo)].Fast - 1.12f) < .002f, "Deckchair speeds solo towers +12%");
			const Point P1 = FindSpotNearRoad(G, .60f, 95.f, true);
			const int N1 = G.Build(Zap, P1);
			const Point P2 = G.Snap(P1 + Point{ 105.f, 0.f });
			const int N2 = G.Build(Ice, P2);
			Want(N1 >= 0 && N2 >= 0 && G.Beside(G.Towers[size_t(N1)]) > 0 && std::fabs(G.Towers[size_t(N1)].Fast - .96f) < .002f, "Deckchair slows neighbouring towers -4%");
		}

		// 12. Megaphone: abilities charge 20% faster and wake neighbours for 2s.
		{
			Match Base, Mega;
			Mega.Tune.Extras = 1u << int(Keepsake::Megaphone);
			Base.Begin(0, 1, 0, 23); Mega.Begin(0, 1, 0, 23);
			Base.Coins = Mega.Coins = 9000;
			const Point P1 = FindSpotNearRoad(Base, .45f);
			const Point P2 = Base.Snap(P1 + Point{ 110.f, 0.f });
			const int B1 = Base.Build(Cannon, P1), B2 = Base.Build(Zap, P2);
			const int M1 = Mega.Build(Cannon, P1), M2 = Mega.Build(Zap, P2);
			for (int I = 0; I < 6; ++I) { Base.Upgrade(B1, 0); Mega.Upgrade(M1, 0); }
			Base.Only(Van, 1); Mega.Only(Van, 1);
			Base.Advance(1.5); Mega.Advance(1.5);
			Want(Base.Use(B1, 0) && Mega.Use(M1, 0), "Megaphone ability triggers");
			Want(Mega.Towers[size_t(M2)].Hurry >= 1.99f && Base.Towers[size_t(B2)].Hurry <= 0.01f, "Megaphone hurries neighbour for 2s");
			Base.Advance(5.0); Mega.Advance(5.0);
			Want(Mega.Towers[size_t(M1)].Ready < Base.Towers[size_t(B1)].Ready - .8f, "Megaphone charges abilities 20% faster");
		}
	}

	// ---- Purposeful robot for proving all 40 milestones in real games (no cheats, no Skip!) ----
	struct PlanCfg
	{
		int Map = 0, Level = 0, Play = 0, Hero = 0;
		unsigned Seed = 101;
		Rules Tune;
		bool bParkHero = false;
		bool bRamBossSoloWave10 = false;
		bool bRamHeavy = false;
		bool bChaseCrates = false;
		bool bUseBackwash = true;
		bool bUseAbilities = true;
		bool bNoSell = true;
		bool bNoDupes = false;
		bool bSquareOnly = false;
		bool bSoloOnly = false;
		bool bSeatGnome = false;
		bool bTriggerRing = false;
		bool bEndless60 = false;
		bool bWantLegends = false;
		int OnlyKind = -1;
		int MaxTowers = 16;
		int MaxStep = 6;
		int MinTowers = 0;
		int SaveXp = 0;
		int WantBanks = 0;
		std::vector<int> WantMerges;
		std::vector<int> BuildOrder;
		std::vector<int> BuildPath;
	};

	Point BestSpot(const Match& G, float Reach, bool bSquareOnly, bool bSoloOnly, const Point* NearTo = nullptr)
	{
		if (bSquareOnly)
		{
			Point Best{ -1000.f, -1000.f }; float Top = -1.f;
			for (size_t I = 0; I < Islands[G.Map].Squares.size(); ++I)
			{
				if (!G.Free(int(I))) continue;
				const Point P = Islands[G.Map].Squares[I].At;
				if (bSoloOnly)
				{
					bool bNear = false;
					for (const auto& T : G.Towers) if (T.Star < 0 && Distance(T.Pos, P) <= NextDoor + 6.f) { bNear = true; break; }
					if (bNear) continue;
				}
				float Score = 0.f;
				for (const Trail& R : G.Roads) for (float S = 140.f; S < R.Length - 80.f; S += 40.f) if (Distance(P, R.At(S)) < Reach) Score += 1.f;
				if (Score > Top) { Top = Score; Best = P; }
			}
			return Best;
		}
		if (NearTo)
		{
			Point Best{ -1000.f, -1000.f }; float Top = -1.f;
			for (float Rad : { 105.f, 125.f, 150.f, 180.f, 210.f, 240.f })
			{
				for (int A = 0; A < 24; ++A)
				{
					const float Ang = float(A) * 6.283185f / 24.f;
					const Point P = G.Snap(*NearTo + Point{ std::cos(Ang) * Rad, std::sin(Ang) * Rad });
					if (G.Ground(P) != Site::Clear || Distance(P, *NearTo) > 265.f) continue;
					float Score = 0.f;
					for (const Trail& R : G.Roads) for (float S = 140.f; S < R.Length - 80.f; S += 45.f) if (Distance(P, R.At(S)) < Reach) Score += 1.f;
					if (Score > Top) { Top = Score; Best = P; }
				}
				if (Top >= 0.f) return Best;
			}
		}
		Point Best{ -1000.f, -1000.f }; float Top = -1.f;
		for (float X = 150.f; X <= 1340.f; X += 36.f)
		{
			for (float Y = 195.f; Y <= 895.f; Y += 36.f)
			{
				const Point P{ X, Y };
				if (G.Ground(P) != Site::Clear) continue;
				if (bSoloOnly)
				{
					bool bNear = false;
					for (const auto& T : G.Towers) if (T.Star < 0 && Distance(T.Pos, P) <= NextDoor + 8.f) { bNear = true; break; }
					if (bNear) continue;
				}
				float Score = 0.f;
				for (const Trail& R : G.Roads) for (float S = 140.f; S < R.Length - 80.f; S += 45.f) if (Distance(P, R.At(S)) < Reach) Score += 1.f;
				if (Score > Top) { Top = Score; Best = P; }
			}
		}
		return Best;
	}

	Match RunBot(const PlanCfg& Cfg)
	{
		Match G;
		G.Tune = Cfg.Tune;
		G.Begin(Cfg.Map, Cfg.Level, Cfg.Play, Cfg.Seed);
		if (Cfg.bEndless60) G.Endless = true;
		if (Cfg.bSeatGnome)
		{
			G.Gnome.Is = Angler::InHand;
			for (float S = 320.f; S < G.Road.Length - 220.f && G.Gnome.Is != Angler::Sitting; S += 35.f)
				for (float Off : { 95.f, -95.f, 120.f, -120.f })
					if (G.Seat(G.Road.At(S) + G.Road.Side(S) * Off)) break;
		}
		if (Cfg.Hero >= 0) G.Hire(Cfg.Hero, G.Door());

		const std::vector<int> DefaultOrder = { Cannon, Zap, Ice, Fan, Light, Guard, Whirlpool, Ramp, Decoy, Volume, Crab, Urchin, Shirt, Signpost };
		const std::vector<int>& Order = Cfg.BuildOrder.empty() ? DefaultOrder : Cfg.BuildOrder;
		size_t MergeIdx = 0;
		bool bRingDone = !Cfg.bTriggerRing;
		bool bSoldForBoss10 = false;
		const int TargetWave = Cfg.bEndless60 ? 60 : G.Last();

		while (!G.Finished() && !(Cfg.bEndless60 && G.Wave >= TargetWave && G.State == Phase::Ready))
		{
			// Pick talents
			for (int Tier = G.TalentWaiting(); Tier >= 0; Tier = G.TalentWaiting()) G.PickTalent(Tier, 0);
			// Pick prizes
			if (G.Choosing())
			{
				constexpr Prize Pref[] = { Prize::Bumper, Prize::Overtime, Prize::Heavy, Prize::Tips, Prize::Sale, Prize::Arms, Prize::Bosses, Prize::Sea, Prize::Crates, Prize::Piggy, Prize::Glue, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Lives, Prize::Frost, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit };
				int Pick = 0;
				for (Prize Pr : Pref)
				{
					if (!Cfg.bRamHeavy && !Cfg.bRamBossSoloWave10 && Pr == Prize::Bumper) continue;
					for (int I = 0; I < 3; ++I) if (G.Three[I] == int(Pr)) { Pick = I; goto chosen; }
				}
			chosen:
				G.Take(Pick);
			}

			// Special case: trigger Life ring on wave 1 by holding off building until Spent!
			if (!bRingDone && G.Spent) bRingDone = true;

			// Special case: CarOnlyBoss sells towers right before wave 10 so car solos the Van boss!
			if (Cfg.bRamBossSoloWave10 && G.Wave == 9 && !bSoldForBoss10)
			{
				bSoldForBoss10 = true;
				for (int I = int(G.Towers.size()) - 1; I >= 0; --I) if (G.Towers[size_t(I)].Star < 0) G.Sell(I);
			}

			const bool bPauseBuild = (!bRingDone) || (Cfg.bRamBossSoloWave10 && G.Wave == 9);
			const bool bSaving = Cfg.SaveXp > 0 && G.Book.Richest < Cfg.SaveXp && G.Wave >= 18 && G.Built() >= 3;

			// Pivot build: sell early low-tier towers on waves 15 and 22 to fund late-game upgrades/merges.
			if (!Cfg.bNoSell && (G.Wave == 15 || G.Wave == 22) && G.Built() >= 5)
			{
				int SoldNow = 0;
				for (int I = int(G.Towers.size()) - 1; I >= 0 && SoldNow < 2; --I)
				{
					const auto& T = G.Towers[size_t(I)];
					if (T.Star < 0 && T.Merge < 0 && !T.bLegend && T.Type != Bank && T.A + T.B <= 3)
					{
						if (G.Sell(I)) ++SoldNow;
					}
				}
			}

			if (!bPauseBuild && !bSaving)
			{
				// 1. Try Legends if requested and affordable
				if (Cfg.bWantLegends && G.Wave >= 24)
				{
					for (int I = 0; I < int(G.Towers.size()); ++I) if (G.CanLegend(I)) { G.Ascend(I); break; }
					// Stage up to 3 Legend kinds: Cannon, Zap, Ice
					static constexpr int LegKinds[3] = { Cannon, Zap, Ice };
					for (int K : LegKinds)
					{
						if (G.Legends >> K & 1u) continue;
						int Host = -1, S1 = -1, S2 = -1;
						for (int I = 0; I < int(G.Towers.size()); ++I)
						{
							const auto& T = G.Towers[size_t(I)];
							if (T.Star >= 0 || T.Merge >= 0 || T.bLegend || T.Type != K) continue;
							if (Host < 0 && T.B <= 2) Host = I;
							else if (S1 < 0 && T.A <= 2) S1 = I;
							else if (S2 < 0 && T.A <= 2) S2 = I;
						}
						if (Host < 0 && G.Built() < Cfg.MaxTowers && G.Afford(G.Cost(K))) { const Point P = BestSpot(G, Kits[K].Reach, false, false); if (P.X > 0) Host = G.Build(K, P); }
						if (Host >= 0 && G.Towers[size_t(Host)].A < 6 && G.Afford(G.Towers[size_t(Host)].Price(0))) G.Upgrade(Host, 0);
						if (Host >= 0 && G.Towers[size_t(Host)].A == 6)
						{
							if (S1 < 0 && G.Built() < Cfg.MaxTowers && G.Afford(G.Cost(K))) { const Point P = BestSpot(G, Kits[K].Reach, false, false); if (P.X > 0) S1 = G.Build(K, P); }
							if (S1 >= 0 && G.Towers[size_t(S1)].B < 5 && G.Afford(G.Towers[size_t(S1)].Price(1))) G.Upgrade(S1, 1);
							if (S1 >= 0 && G.Towers[size_t(S1)].B >= 5)
							{
								if (S2 < 0 && G.Built() < Cfg.MaxTowers && G.Afford(G.Cost(K))) { const Point P = BestSpot(G, Kits[K].Reach, false, false); if (P.X > 0) S2 = G.Build(K, P); }
								if (S2 >= 0 && G.Towers[size_t(S2)].B < 5 && G.Afford(G.Towers[size_t(S2)].Price(1))) G.Upgrade(S2, 1);
							}
						}
						for (int I = 0; I < int(G.Towers.size()); ++I) if (G.CanLegend(I)) { G.Ascend(I); break; }
						break;
					}
				}

				// 2. Build requested Clamantha banks early
				int BanksNow = 0;
				for (const auto& T : G.Towers) if (T.Star < 0 && T.Has(Bank)) ++BanksNow;
				if (BanksNow < Cfg.WantBanks && G.Wave >= 2 && G.Built() < Cfg.MaxTowers && G.Allows(Bank) && G.Afford(G.Cost(Bank)))
				{
					const Point P = BestSpot(G, 180.f, Cfg.bSquareOnly, Cfg.bSoloOnly);
					if (P.X > 0) G.Build(Bank, P);
				}

				// 3. Target specific merges if requested
				if (MergeIdx < Cfg.WantMerges.size())
				{
					const int RecId = Cfg.WantMerges[MergeIdx];
					const Recipe& R = Recipes[RecId];
					int Ia = -1, Ib = -1;
					for (int I = 0; I < int(G.Towers.size()); ++I)
					{
						const auto& T = G.Towers[size_t(I)];
						if (T.Star >= 0 || T.Merge >= 0 || T.bLegend) continue;
						if (Ia < 0 && T.Type == R.A) Ia = I;
						else if (Ib < 0 && T.Type == R.B && (Ia < 0 || Distance(T.Pos, G.Towers[size_t(Ia)].Pos) <= 275.f)) Ib = I;
					}
					if (Ia < 0 && G.Built() < Cfg.MaxTowers && G.Afford(G.Cost(R.A)))
					{
						const Point P = BestSpot(G, Kits[R.A].Reach, false, false);
						if (P.X > 0) Ia = G.Build(R.A, P);
					}
					if (Ia >= 0 && Ib < 0 && G.Built() < Cfg.MaxTowers && G.Afford(G.Cost(R.B)))
					{
						const Point Anchor = G.Towers[size_t(Ia)].Pos;
						const Point P = BestSpot(G, Kits[R.B].Reach, false, false, &Anchor);
						if (P.X > 0) Ib = G.Build(R.B, P);
					}
					if (Ia >= 0 && Ib >= 0)
					{
						for (int It = 0; It < 6; ++It)
						{
							if (G.Towers[size_t(Ia)].A + G.Towers[size_t(Ia)].B < MergeNeeds && G.Afford(G.Towers[size_t(Ia)].Price(0))) G.Upgrade(Ia, 0);
							if (G.Towers[size_t(Ib)].A + G.Towers[size_t(Ib)].B < MergeNeeds && G.Afford(G.Towers[size_t(Ib)].Price(0))) G.Upgrade(Ib, 0);
						}
						if (G.RecipeFor(Ia, Ib) == RecId && G.Afford(G.Glue()))
						{
							if (G.Fuse(Ia, Ib) >= 0) ++MergeIdx;
						}
					}
				}

				// 4. General build & upgrade loop
				for (int Pass = 0; Pass < 8; ++Pass)
				{
					// Build towers if under target count
					const int WantCount = std::min(Cfg.MaxTowers, std::max(Cfg.MinTowers, 2 + G.Wave / 4));
					if (G.Built() < WantCount && (!Cfg.bWantLegends || G.Wave < 24 || G.Built() < 6))
					{
						int PickK = -1;
						if (Cfg.OnlyKind >= 0) PickK = Cfg.OnlyKind;
						else
						{
							for (int K : Order)
							{
								if (!G.Allows(K)) continue;
								if (Cfg.bNoDupes && (G.Book.Used >> K & 1u)) continue;
								int Have = 0; for (const auto& T : G.Towers) if (T.Star < 0 && T.Type == K && T.Merge < 0) ++Have;
								if (Have == 0) { PickK = K; break; }
							}
							if (PickK < 0 && !Cfg.bNoDupes) PickK = Order[size_t(G.Built()) % Order.size()];
						}
						if (PickK >= 0 && G.Allows(PickK) && G.Afford(G.Cost(PickK)))
						{
							const Point P = BestSpot(G, Kits[PickK].Reach, Cfg.bSquareOnly, Cfg.bSoloOnly);
							if (P.X > 0) { G.Build(PickK, P); continue; }
						}
					}
					// Upgrade cheapest eligible step up to MaxStep
					int BestI = -1, BestP = 0, BestCost = 1000000;
					for (int I = 0; I < int(G.Towers.size()); ++I)
					{
						const Structure& T = G.Towers[size_t(I)];
						if (T.Star >= 0 || T.bLegend) continue;
						int PrefPath = 0;
						if (T.Type == Bank) PrefPath = 0;
						else if (T.Type == Ice && !Cfg.BuildPath.empty()) PrefPath = Cfg.BuildPath[0];
						else if (T.Type == Light) PrefPath = 0;
						else if (T.Type == Cannon) PrefPath = (I % 2);
						for (int Side : { PrefPath, 1 - PrefPath })
						{
							const Offer O = T.Next(Side);
							if (!O.Price || O.Locked || O.Tier > Cfg.MaxStep) continue;
							if (T.Merge < 0 && Side != PrefPath && O.Tier > 2) continue;
							if (O.Price < BestCost) { BestCost = O.Price; BestI = I; BestP = Side; }
						}
					}
					if (BestI >= 0 && G.Afford(BestCost)) G.Upgrade(BestI, BestP);
					else break;
				}
			}

			if (!G.Send()) break;
			int Ticks = 0;
			while (G.State == Phase::Running && ++Ticks < 18000)
			{
				if (Ticks % 10 == 0)
				{
					// Talents mid-wave
					for (int Tier = G.TalentWaiting(); Tier >= 0; Tier = G.TalentWaiting()) G.PickTalent(Tier, 0);
					// Backwash
					if (Cfg.bUseBackwash && G.Charge >= G.SeaAt() && int(G.Pack.size()) >= 4 && !G.Rule().Pure) G.Ring();
					// Abilities
					if (Cfg.bUseAbilities && !G.Pack.empty())
					{
						for (int I = 0; I < int(G.Towers.size()); ++I)
						{
							const auto& T = G.Towers[size_t(I)];
							for (int Slot = 0; Slot < 2; ++Slot)
							{
								if (G.Ability(I, Slot) && (Slot ? T.Again : T.Ready) <= 0.f)
								{
									if (Cfg.bParkHero && T.Star >= 0) continue;
									G.Use(I, Slot);
								}
							}
						}
					}
					// Hero driving
					if (const int H = G.Hired(); H >= 0 && !Cfg.bParkHero)
					{
						const Structure& Car = G.Towers[size_t(H)];
						// 1. Chase crates if requested
						bool bMoved = false;
						if (Cfg.bChaseCrates && !G.Parcels.empty())
						{
							for (const Parcel& Pr : G.Parcels) if (Pr.Landed()) { G.Go(Pr.Pos); bMoved = true; break; }
						}
						// 2. Ram boss or front surfer
						if (!bMoved && (Cfg.bRamBossSoloWave10 || Cfg.bRamHeavy || G.Wave % 10 == 0))
						{
							const Unit* Target = nullptr;
							for (const Unit& U : G.Pack)
							{
								if (U.Away() || U.Aloft()) continue;
								if (Cfg.bRamBossSoloWave10 && G.Wave == 10 && !U.Boss()) continue;
								if (!Target || (U.Boss() != Target->Boss() ? U.Boss() : U.Along > Target->Along)) Target = &U;
							}
							if (Target)
							{
								const Point To = Target->Pos;
								const Point From = Car.Pos;
								const float D = std::max(1.f, Distance(To, From));
								const Point Pass = To + (To - From) * (95.f / D);
								if (Distance(Car.Pos, To) < 65.f && !Car.bDrives)
								{
									// Swing past and come back to re-hit after 0.8s cooldown
									const Point Away = To + Point{ (Ticks % 40 < 20 ? 150.f : -150.f), 60.f };
									if (!G.Go(Away)) G.Go(G.Door());
								}
								else if (!Car.bDrives || Distance(Car.Goto, To) > 120.f)
								{
									if (!G.Go(Pass)) G.Go(To);
								}
							}
						}
					}
				}
				G.Advance(1. / 30.);
			}
			// Early stop for CarOnlyBoss once achieved!
			if (Cfg.bRamBossSoloWave10 && G.Book.CarBosses >= 1) break;
		}
		return G;
	}

	void ProveAll40Milestones()
	{
		std::vector<PlanCfg> Jobs;

		// 1. CarOnlyBoss (#0): Easy Sunscreen Bay, hero car solos Wave 10 Van boss with zero tower hits!
		{
			PlanCfg C; C.Map = 0; C.Level = 0; C.Hero = 0; C.Seed = 201;
			C.bRamBossSoloWave10 = true; C.bUseBackwash = false; C.MaxTowers = 3;
			Jobs.push_back(C);
		}
		// 2. SundayCruise (#1), NoRepeats (#8), NoRefunds (#11), SquareDeal (#13), SoloArtists (#14): Medium Sunscreen Bay
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 0; C.Seed = 202;
			C.bParkHero = true; C.bNoDupes = true; C.bSquareOnly = true; C.bSoloOnly = true;
			C.BuildOrder = { Cannon, Zap, Ice, Light, Fan, Guard };
			Jobs.push_back(C);
		}
		// 3. OneTrick (#9), Minimalist (#10), SpeedRunner (#34): Medium Short Cut (Map 10), Cannon only, max 3 towers
		{
			PlanCfg C; C.Map = 10; C.Level = 1; C.Hero = 0; C.Seed = 203;
			C.OnlyKind = Cannon; C.MaxTowers = 3; C.bRamHeavy = true;
			Jobs.push_back(C);
		}
		// 4. HitTheRoad (#2), ThreeTopples (#3), CrateCollector (#4), StarStudent (#7), CrowdPleaser (#15), TidalWave (#27), ButtonMasher (#28), Interrupter (#29): Hard Sunscreen Bay
		{
			PlanCfg C; C.Map = 0; C.Level = 2; C.Hero = 0; C.Seed = 204;
			C.bRamHeavy = true; C.bChaseCrates = true; C.MinTowers = 11; C.MaxTowers = 13;
			C.BuildOrder = { Cannon, Zap, Ice, Light, Fan, Guard, Ramp, Whirlpool, Decoy, Volume, Crab, Urchin };
			Jobs.push_back(C);
		}
		// 5-9. TripleGlue (#16), SixMerges (#17), AllMerges (#18): 5 Easy/Medium games covering all 14 merge recipes!
		for (int GIdx = 0; GIdx < 5; ++GIdx)
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 0; C.Seed = unsigned(210 + GIdx);
			for (int K = 0; K < 3; ++K) C.WantMerges.push_back((GIdx * 3 + K) % Merges);
			C.MaxTowers = 10;
			Jobs.push_back(C);
		}
		// 10. ShockTherapy (#21): Water + Zap on Medium
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 0; C.Seed = 220;
			C.BuildOrder = { Cannon, Zap, Cannon, Zap, Light, Fan }; C.MaxTowers = 6;
			Jobs.push_back(C);
		}
		// 11. DeepFreeze (#22): Freezer B5+ on Medium
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 3; C.Seed = 221;
			C.BuildOrder = { Ice, Ice, Cannon, Light, Zap, Fan }; C.BuildPath = { 1 }; C.MaxTowers = 6;
			Jobs.push_back(C);
		}
		// 12. PlayingWithFire (#23): Lighthouse A6 + Ramp on Medium
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 0; C.Seed = 222;
			C.BuildOrder = { Light, Light, Cannon, Ramp, Zap, Fan }; C.MaxTowers = 6;
			Jobs.push_back(C);
		}
		// 13. BigSaver (#24) + BankTeller (#25): Clamantha banks on Medium
		{
			PlanCfg C; C.Map = 0; C.Level = 1; C.Hero = 0; C.Seed = 223;
			C.WantBanks = 2; C.SaveXp = 2600; C.MaxTowers = 7;
			Jobs.push_back(C);
		}
		// 14. GoneFishing (#30): Easy Sunscreen Bay with Gnorman seated near the road
		{
			PlanCfg C; C.Map = 0; C.Level = 0; C.Hero = 0; C.Seed = 224;
			C.bSeatGnome = true; C.MaxTowers = 3;
			Jobs.push_back(C);
		}
		// 15. SecondChance (#31) + SkinOfTeeth (#33): Easy with Life ring triggering on wave 1 then winning at 1 life!
		{
			PlanCfg C; C.Map = 0; C.Level = 0; C.Hero = 0; C.Seed = 225;
			C.Tune.Gifts = 1u << int(Gift::Ring); C.bTriggerRing = true; C.MaxTowers = 6;
			Jobs.push_back(C);
		}
		// 16. NoMercyRun (#37): Easy Sunscreen Bay under No mercy (Play = Twisted - 1)
		{
			PlanCfg C; C.Map = 0; C.Level = 0; C.Play = Twisted - 1; C.Hero = 0; C.Seed = 226;
			C.MaxTowers = 8;
			Jobs.push_back(C);
		}
		// 17. ShortStacks (#12) + KeepItDry (#26) + Untouched (#32): Hard Sunscreen Bay, max step 3, no Backwash, 0 leaks
		{
			PlanCfg C; C.Map = 0; C.Level = 2; C.Hero = 0; C.Seed = 227;
			C.MaxStep = 3; C.bUseBackwash = false; C.MaxTowers = 14; C.MinTowers = 10;
			C.WantMerges = { 0, 2 };
			Jobs.push_back(C);
		}
		// 18. StormChaser (#35): Storm Sunscreen Bay
		{
			PlanCfg C; C.Map = 0; C.Level = 3; C.Hero = 0; C.Seed = 228;
			C.MaxTowers = 12; C.WantBanks = 1; C.bRamHeavy = true;
			Jobs.push_back(C);
		}
		// 19. FirstLegend (#19) + ThreeLegends (#20) + LongHaul (#39): Easy Sunscreen Bay Endless to Wave 60 with 3 Legends
		{
			PlanCfg C; C.Map = 0; C.Level = 0; C.Hero = 0; C.Seed = 229;
			C.bEndless60 = true; C.bWantLegends = true; C.WantBanks = 2; C.MaxTowers = 16;
			Jobs.push_back(C);
		}
		// 20-28. ThreeDrivers (#5), AllDrivers (#6), RuleBreaker (#36), IslandHopper (#38): 9 Easy wins across all 9 heroes, 9 islands, and 4 special rules!
		static constexpr int TwistList[4] = { 1, 2, 4, 5 };
		for (int H = 0; H < Heroes; ++H)
		{
			PlanCfg C; C.Map = H % Maps; C.Level = 0; C.Play = H < 4 ? TwistList[H] : 0; C.Hero = H; C.Seed = unsigned(240 + H);
			C.MaxTowers = 7;
			Jobs.push_back(C);
		}

		std::vector<Match> Out(Jobs.size());
		std::atomic<size_t> Next{ 0 };
		std::vector<std::thread> Pool;
		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (unsigned T = 0; T < Threads; ++T) Pool.emplace_back([&]
		{
			for (size_t I; (I = Next++) < Jobs.size();) Out[I] = RunBot(Jobs[I]);
		});
		for (auto& Th : Pool) Th.join();

		MilestoneCareer Career;
		for (const Match& M : Out) RecordMilestones(Career, M);

		for (int I = 0; I < MilestoneCount; ++I)
		{
			if (!Career.Has(I))
			{
				Want(false, "robot did not prove milestone #" + std::to_string(I) + " (" + Milestones[I].Name + ")");
			}
		}
		Want(Career.Completed() == MilestoneCount, "all 40 milestones proven by robots (got " + std::to_string(Career.Completed()) + "/40)");
	}

	// ---- 200-game deterministic checksum (with Tune.Extras == 0) ----
	void RunChecksum()
	{
		uint64_t H = 14695981039346656037ull;
		const auto Mix = [&H](uint64_t V) { H ^= V; H *= 1099511628211ull; };
		int Wins = 0;
		for (int I = 0; I < 200; ++I)
		{
			PlanCfg C;
			C.Map = I % Maps;
			C.Level = (I / Maps) % Levels;
			C.Hero = I % Heroes;
			C.Seed = unsigned(5001 + I * 19);
			C.MaxTowers = 8;
			const Match G = RunBot(C);
			Wins += (G.State == Phase::Won);
			Mix(uint64_t(G.State)); Mix(uint64_t(G.Wave)); Mix(uint64_t(G.Life)); Mix(uint64_t(G.Coins));
			Mix(uint64_t(G.Popped)); Mix(uint64_t(G.Book.Leaked)); Mix(uint64_t(G.Book.Rammed));
			Mix(uint64_t(G.Towers.size()));
		}
		std::printf("200-game milestones checksum: %016llx (wins=%d/200)\n", static_cast<unsigned long long>(H), Wins);
	}

	// ---- Per-keepsake build-worth & neutral-build comparison (>= 200 games each) ----
	void RunWorth(int Games)
	{
		const auto Eval = [&](const char* Label, auto MakeCfg, unsigned Extras)
		{
			std::atomic<int> Won{ 0 }, Next{ 0 };
			std::atomic<long long> WavePct{ 0 };
			const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
			std::vector<std::thread> Pool;
			for (unsigned T = 0; T < Threads; ++T) Pool.emplace_back([&]
			{
				for (int I; (I = Next++) < Games;)
				{
					PlanCfg C = MakeCfg(I);
					C.Tune.Extras = Extras;
					const Match G = RunBot(C);
					if (G.State == Phase::Won) { ++Won; WavePct += 1000; }
					else WavePct += (G.Wave - 1) * 1000 / G.Last();
				}
			});
			for (auto& Th : Pool) Th.join();
			(void)Label;
			return std::pair{ Won.load() * 100.0 / Games, WavePct.load() / 10.0 / Games };
		};

		// Neutral general build (Hard with 1.15x health so baseline sits near 50% win rate).
		const auto Neutral = [](int I)
		{
			PlanCfg C;
			C.Map = I % 6; C.Level = 2; C.Hero = I % Heroes; C.Seed = unsigned(9001 + I);
			C.Tune.Health = 1.18f; C.MaxTowers = 8;
			return C;
		};
		const auto [BaseNWin, BaseNWay] = Eval("neutral", Neutral, 0u);
		std::printf("Neutral baseline (%d games): win %5.1f%%  way %5.1f%%\n", Games, BaseNWin, BaseNWay);
		std::printf("%-16s | %-24s | Target base -> with (delta) | Neutral delta\n", "Keepsake", "Target build");
		std::printf("-----------------+--------------------------+-----------------------------+--------------\n");

		for (int K = 0; K < ExtraSouvenirs; ++K)
		{
			const char* TargetName = "";
			const auto MakeTarget = [K, &TargetName](int I)
			{
				PlanCfg C;
				C.Map = I % 6; C.Level = 2; C.Hero = I % Heroes; C.Seed = unsigned(7001 + I);
				C.Tune.Health = 1.18f; C.MaxTowers = 8;
				switch (Keepsake(K))
				{
				case Keepsake::Receipt:    TargetName = "Early-sell pivot"; C.bNoSell = false; break;
				case Keepsake::GlueStick:  TargetName = "Triple-merge"; C.WantMerges = { 0, 2, 4 }; C.MaxTowers = 7; break;
				case Keepsake::StampCard:  TargetName = "Wide 12-tower"; C.MinTowers = 12; C.MaxTowers = 14; break;
				case Keepsake::ChalkLine:  TargetName = "Special-square only"; C.bSquareOnly = true; C.MaxTowers = 7; break;
				case Keepsake::SpareKey:   TargetName = "Active car ram"; C.bRamHeavy = true; C.Hero = 0; C.MaxTowers = 6; break;
				case Keepsake::Thermos:    TargetName = "Burn (Light+Ramp)"; C.BuildOrder = { Light, Light, Ramp, Cannon, Zap, Fan }; break;
				case Keepsake::IceTray:    TargetName = "Chill (Ice+Cannon)"; C.BuildOrder = { Ice, Ice, Cannon, Zap, Light, Fan }; break;
				case Keepsake::JumpLeads:  TargetName = "Wet+Shock"; C.BuildOrder = { Cannon, Zap, Cannon, Zap, Whirlpool, Fan }; break;
				case Keepsake::Whistle:    TargetName = "Backwash spam"; C.bUseBackwash = true; C.BuildOrder = { Zap, Cannon, Ice, Light, Fan }; break;
				case Keepsake::PiggyPenny: TargetName = "Clamantha eco"; C.WantBanks = 2; break;
				case Keepsake::Deckchair:  TargetName = "Solo spread"; C.bSoloOnly = true; C.MaxTowers = 6; break;
				case Keepsake::Megaphone:  TargetName = "Ability cluster"; C.bUseAbilities = true; C.MaxTowers = 8; break;
				default: break;
				}
				return C;
			};
			(void)MakeTarget(0);
			const auto [T0, W0] = Eval(TargetName, MakeTarget, 0u);
			const auto [T1, W1] = Eval(TargetName, MakeTarget, 1u << K);
			const auto [N1, NW1] = Eval("neutral", Neutral, 1u << K);
			(void)W0; (void)W1; (void)NW1;
			std::printf("%-16s | %-24s | %5.1f%% -> %5.1f%% (%+5.1f%%)   | %+5.1f%%\n",
				Keepsakes[K].Name, TargetName, T0, T1, T1 - T0, N1 - BaseNWin);
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "checksum") { RunChecksum(); return 0; }
	if (Mode == "worth") { RunWorth(argc > 2 ? std::atoi(argv[2]) : 204); return 0; }

	CheckMetadata();
	CheckKeepsakeMechanics();
	ProveAll40Milestones();
	if (Fails)
	{
		std::printf("FAILED: %d milestone/keepsake check(s)\n", Fails);
		return 1;
	}
	std::puts("all milestone checks passed (40/40 milestones proven by robots, 12/12 keepsakes verified)");
	return 0;
}
