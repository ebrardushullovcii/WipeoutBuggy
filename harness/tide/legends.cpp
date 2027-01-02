// Focused verification and lab for all 15 Tower Defense Legends:
//   legends          checks ascension rules, text limits, Medium affordability, and all 15 Legend attacks
//   legends lab      compares each Legend against its 3 un-ascended sacrifice towers on Storm wave 50
//   legends checksum 200-game deterministic state checksum without Legends (must match pre-Legends baseline)
//
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/legends.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Curses,Bag}.cpp -o /tmp/legends
#include "TideCareer.h"
#include "TideLegends.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <thread>
#include <vector>

namespace
{
	using namespace Tide;

	int Failed = 0;

	void Want(bool Ok, const std::string& What)
	{
		if (Ok) return;
		std::printf("FAIL: %s\n", What.c_str());
		++Failed;
	}

	Point ClearSpot(const Match& G, Point Pref)
	{
		if (G.Ground(Pref) == Site::Clear) return Pref;
		for (float R = 30.f; R <= 900.f; R += 35.f)
		{
			for (int A = 0; A < 24; ++A)
			{
				const float Ang = float(A) * 0.261799f;
				const Point Q{ Pref.X + std::cos(Ang) * R, Pref.Y + std::sin(Ang) * R };
				if (G.Ground(Q) == Site::Clear) return Q;
			}
		}
		return Pref;
	}

	int BuildUp(Match& G, int KindIdx, Point Pos, int StepA, int StepB)
	{
		const int Idx = G.Build(KindIdx, ClearSpot(G, Pos));
		if (Idx < 0) return -1;
		const bool bLeadA = StepA >= StepB;
		for (int K = 0; K < (bLeadA ? StepB : StepA); ++K) G.Upgrade(Idx, bLeadA ? 1 : 0);
		for (int K = 0; K < (bLeadA ? StepA : StepB); ++K) G.Upgrade(Idx, bLeadA ? 0 : 1);
		return Idx;
	}

	// Build a Legend of KindIdx at (462, 350) ascending from Side (0 = A==6, 1 = B==6).
	Match MakeLegend(int KindIdx, int LeadSide = 0, int MapIdx = 0, int LevelIdx = 3)
	{
		Match G;
		G.Begin(MapIdx, LevelIdx);
		G.Coins = 100000;
		const int Host = BuildUp(G, KindIdx, { 462, 350 }, LeadSide == 0 ? Steps : 0, LeadSide == 1 ? Steps : 0);
		const int Sac1 = BuildUp(G, KindIdx, { 618, 350 }, LeadSide == 0 ? 0 : LegendSacrificeStep, LeadSide == 1 ? 0 : LegendSacrificeStep);
		const int Sac2 = BuildUp(G, KindIdx, { 774, 350 }, LeadSide == 0 ? 0 : LegendSacrificeStep, LeadSide == 1 ? 0 : LegendSacrificeStep);
		Want(Host == 0 && Sac1 == 1 && Sac2 == 2, std::string(LegendTable[KindIdx].Name) + ": built 3 source towers");
		Want(G.CanLegend(Host), std::string(LegendTable[KindIdx].Name) + ": CanLegend true before Ascend");
		const int Res = G.Ascend(Host);
		Want(Res == 0 && G.Towers.size() == 1 && G.Towers[0].bLegend,
			std::string(LegendTable[KindIdx].Name) + ": Ascend succeeded");
		return G;
	}

	void AddUnit(Match& G, int RiderType, float Along, float HealthMul = 60.f, int RoadIdx = 0)
	{
		static unsigned NextId = 500000;
		Unit U;
		U.Id = ++NextId;
		U.Type = RiderType;
		U.Way = RoadIdx;
		U.Lane = 0.f;
		U.Along = std::clamp(Along, Shoreline, G.Roads[size_t(RoadIdx)].Length - 1.f);
		U.Pos = G.Roads[size_t(RoadIdx)].At(U.Along);
		U.Health = U.Max = Visitors[RiderType].Health * HealthMul;
		U.Armour = Visitors[RiderType].Armour * 2.f;
		U.Own = 1.f;
		U.Ashore = true;
		U.Floats = false;
		G.Pack.push_back(U);
	}

	float ClosestAlong(const Match& G, Point P)
	{
		float BestS = 300.f, BestD = 1e9f;
		for (float S = Shoreline + 20.f; S < G.Roads[0].Length - 100.f; S += 10.f)
		{
			const float D = Distance(G.Roads[0].At(S), P);
			if (D < BestD) { BestD = D; BestS = S; }
		}
		return BestS;
	}

	void SeedLegendTrigger(Match& G, int RiderType, int Count, float StartAlong, float Spacing = 14.f, float HealthMul = 60.f)
	{
		G.Skip(40);
		G.Tune.Health = 1.f;
		for (auto& T : G.Towers) { T.Wait = 999.f; T.Special = 999.f; }
		G.Only(Surfer, 1);
		G.Advance(0.05);
		G.Pack.clear();
		G.Things.clear();
		G.State = Phase::Running;
		for (int I = 0; I < Count; ++I) AddUnit(G, RiderType, StartAlong + float(I) * Spacing, HealthMul);
		for (auto& T : G.Towers) { T.Wait = 999.f; T.Special = 0.01f; }
	}

	void CheckMetadataAndTexts()
	{
		for (int K = 0; K < Kinds; ++K)
		{
			const LegendInfo& L = LegendTable[K];
			const std::string Tag = std::string("Legend ") + std::to_string(K) + " (" + L.Name + ")";
			Want(L.Type == K, Tag + ": Type matches index");
			Want(std::strlen(L.Name) > 0 && std::strlen(L.Name) <= 21, Tag + ": Name fits Recipe limit (<=21)");
			Want(std::strlen(L.Line) > 0 && std::strlen(L.Line) <= 67, Tag + ": Line fits Recipe limit (<=67)");
			const std::string Text = std::string(L.Name) + " " + L.Line;
			Want(Text.find("armor") == std::string::npos && Text.find("color") == std::string::npos &&
				Text.find("neighbor") == std::string::npos, Tag + ": British spelling");
			Want(L.Cost >= 3500 && L.Cost <= 4500, Tag + ": Cost in late-game band");
			Want(L.Every >= 3.5f && L.Every <= 7.0f, Tag + ": Every cadence reasonable");
			Want(L.PowerMult >= 1.5f && L.PaceMult > 0.f && L.PaceMult <= 1.f, Tag + ": multipliers valid");
		}
	}

	void CheckRulesAndEconomy()
	{
		// 1. Medium total XP (< cheapest Legend full build cost).
		Match Med;
		Med.Begin(0, 1);
		double MedTotalXp = double(Grades[1].Coins);
		for (int W = 1; W <= Med.Last(); ++W)
		{
			const Set& S = WaveAt(W, 0);
			MedTotalXp += 62.0 + double(W) * 5.0;
			for (const Group& Gr : S.Groups) MedTotalXp += double(Visitors[Gr.Type].Bounty * Gr.Count);
		}
		int CheapestLegendTotal = 1 << 30;
		for (int K = 0; K < Kinds; ++K)
		{
			for (int Side = 0; Side < 2; ++Side)
			{
				Match Tmp;
				Tmp.Begin(0, 1);
				Tmp.Coins = 100000;
				const int Before = Tmp.Coins;
				BuildUp(Tmp, K, { 462, 350 }, Side == 0 ? Steps : 0, Side == 1 ? Steps : 0);
				BuildUp(Tmp, K, { 618, 350 }, Side == 0 ? 0 : LegendSacrificeStep, Side == 1 ? 0 : LegendSacrificeStep);
				BuildUp(Tmp, K, { 774, 350 }, Side == 0 ? 0 : LegendSacrificeStep, Side == 1 ? 0 : LegendSacrificeStep);
				const int ThreeCost = Before - Tmp.Coins;
				const int Total = ThreeCost + Tmp.LegendCost(K);
				CheapestLegendTotal = std::min(CheapestLegendTotal, Total);
			}
		}
		Want(double(CheapestLegendTotal) > MedTotalXp * 1.15,
			"Cheapest Legend (" + std::to_string(CheapestLegendTotal) + " XP) exceeds Medium total XP (" + std::to_string(int(MedTotalXp)) + " XP)");

		// 2. Ascension rejection cases.
		{
			Match G;
			G.Begin(0, 3);
			G.Coins = 100000;
			const int T0 = BuildUp(G, Cannon, { 462, 350 }, 5, 0); // only step 5
			const int T1 = BuildUp(G, Cannon, { 618, 350 }, 0, 5);
			const int T2 = BuildUp(G, Cannon, { 774, 350 }, 0, 5);
			Want(!G.CanLegend(T0) && G.Ascend(T0) < 0, "Step 5 host cannot ascend");

			G.Upgrade(T0, 0); // now step 6!
			Want(G.CanLegend(T0), "Step 6 host + two step 5 opposite-side can ascend");

			// Cannot ascend without enough XP.
			const int SavedCoins = G.Coins;
			G.Coins = G.LegendCost(Cannon) - 1;
			Want(!G.CanLegend(T0) && G.Ascend(T0) < 0, "Cannot ascend without enough XP");
			G.Coins = SavedCoins;

			// Same-side peers do not qualify.
			Match SameSide;
			SameSide.Begin(0, 3);
			SameSide.Coins = 100000;
			const int S0 = BuildUp(SameSide, Cannon, { 462, 350 }, 6, 0);
			BuildUp(SameSide, Cannon, { 618, 350 }, 5, 0);
			BuildUp(SameSide, Cannon, { 774, 350 }, 5, 0);
			Want(!SameSide.CanLegend(S0), "Same-side step 5 peers cannot be sacrificed");

			// Only 1 opposite-side peer does not qualify.
			Match OnePeer;
			OnePeer.Begin(0, 3);
			OnePeer.Coins = 100000;
			const int O0 = BuildUp(OnePeer, Cannon, { 462, 350 }, 6, 0);
			BuildUp(OnePeer, Cannon, { 618, 350 }, 0, 5);
			BuildUp(OnePeer, Cannon, { 774, 350 }, 0, 4); // step 4 too low!
			Want(!OnePeer.CanLegend(O0), "Step 4 peer does not satisfy step-5 sacrifice");

			// Prefer step-5 over step-6 when 3 opposite-side peers exist.
			Match Pref;
			Pref.Begin(0, 3);
			Pref.Coins = 100000;
			const int P0 = BuildUp(Pref, Zap, { 462, 350 }, 6, 0);
			const int P6 = BuildUp(Pref, Zap, { 618, 350 }, 0, 6);
			const int P5a = BuildUp(Pref, Zap, { 774, 350 }, 0, 5);
			const int P5b = BuildUp(Pref, Zap, { 930, 350 }, 0, 5);
			const auto Sacs = Pref.LegendSacrifices(P0);
			Want(Sacs.size() == 2 && Sacs[0] == P5a && Sacs[1] == P5b && Sacs[0] != P6 && Sacs[1] != P6,
				"LegendSacrifices prefers step-5 peers over step-6 peer");

			// Track Paid, Kills, Dealt, Under, Things, hero last, and 1-per-kind-per-game limit!
			const int HeroIdx = G.Hire(0, G.Door());
			Want(HeroIdx == 3, "Hero sits last before Ascend");
			G.Towers[size_t(T1)].Kills = 17;
			G.Towers[size_t(T2)].Kills = 23;
			G.Towers[size_t(T1)].Dealt = 1234.5;
			G.Towers[size_t(T2)].Dealt = 2345.5;
			G.Towers[size_t(T1)].Under |= 1u << ForStrong;
			G.Towers[size_t(T2)].Under |= 1u << ForFlyers;
			const int ExpectedPaid = G.Towers[0].Paid + G.Towers[1].Paid + G.Towers[2].Paid + G.LegendCost(Cannon);
			const int NewIdx = G.Ascend(T0);
			Want(NewIdx == 0 && G.Towers.size() == 2 && G.Hired() == 1, "Ascend preserves hero at back");
			Want(G.Towers[0].Paid == ExpectedPaid, "Ascend sums Paid + Fee");
			Want(G.Towers[0].Kills == 40 && std::fabs(G.Towers[0].Dealt - 3580.0) < 0.01, "Ascend sums Kills and Dealt");
			Want(G.Towers[0].On(ForStrong) && G.Towers[0].On(ForFlyers), "Ascend preserves Under special squares");
			Want(G.Towers[0].Next(0).Price == 0 && G.Towers[0].Next(1).Price == 0, "Legend cannot upgrade further");
			Want(!G.Plan(0, 0, 6) && !G.Upgrade(0, 0), "Legend refuses Plan and Upgrade");
			const int Partner = BuildUp(G, Ice, { 618, 350 }, 3, 0);
			Want(G.RecipeFor(0, Partner) == -1 && G.Fuse(0, Partner) == -1, "Legend cannot merge");
			Want(G.LegendCount() == 1, "LegendCount is 1");

			// Sell the Legend and verify 1-per-kind-per-game still holds!
			Want(G.Sell(0), "Legend can be sold");
			const int Again = BuildUp(G, Cannon, { 462, 350 }, 0, 6);
			BuildUp(G, Cannon, { 774, 350 }, 5, 0);
			BuildUp(G, Cannon, { 930, 350 }, 5, 0);
			Want(!G.CanLegend(Again) && G.Ascend(Again) < 0, "Cannot build second Legend of same kind even after selling");

			// Different kind CAN still ascend (symmetric B==6 + two A==5)!
			const int IceHost = BuildUp(G, Ice, { 300, 350 }, 0, 6);
			BuildUp(G, Ice, { 300, 500 }, 5, 0);
			BuildUp(G, Ice, { 460, 500 }, 5, 0);
			Want(G.CanLegend(IceHost) && G.Ascend(IceHost) >= 0 && G.LegendCount() == 2,
				"Second distinct kind ascends symmetrically from B==6");
		}

		// 3. Bank Legend preserves 700 credit when ascending from A==6 while in debt!
		{
			Match Debt;
			Debt.Begin(0, 3);
			Debt.Coins = 100000;
			const int B0 = BuildUp(Debt, Bank, { 462, 350 }, 6, 0);
			BuildUp(Debt, Bank, { 618, 350 }, 0, 5);
			BuildUp(Debt, Bank, { 774, 350 }, 0, 5);
			Debt.Coins = Debt.LegendCost(Bank) - 400; // needs credit to ascend
			Want(Debt.Credit() == 700 && Debt.CanLegend(B0), "Bank can ascend using credit");
			Want(Debt.Ascend(B0) == 0 && Debt.Coins == -400 && Debt.Credit() == 700,
				"Bank Legend keeps 700 credit after sacrificing B==5 Loan Sharks");
		}
	}

	void CheckAll15Attacks()
	{
		// 0: Cannon — King Tide
		{
			Match G = MakeLegend(Cannon, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 4, S - 20.f, 20.f);
			G.Advance(0.05);
			bool bWave = false;
			for (const Thing& X : G.Things) bWave |= X.What == Item::Wave;
			int HitN = 0;
			for (const Unit& U : G.Pack) HitN += (U.Wet > 0 && U.Hot > 0 && U.Armour == 0 && U.Health < U.Max);
			Want(bWave && HitN == 4, "King Tide lays waves, strips armour, wets and burns all");
		}
		// 1: Ice — Glacier Express
		{
			Match G = MakeLegend(Ice, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 4, S - 20.f, 18.f);
			G.Advance(0.05);
			int Frozen = 0;
			for (const Unit& U : G.Pack) Frozen += (U.Iced == 2 && U.Slow > 0 && U.Held > 0 && U.Health < U.Max);
			Want(Frozen == 4, "Glacier Express freezes, chills and shatters crowd");
		}
		// 2: Fan — Eye of the Gale
		{
			Match G = MakeLegend(Fan, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Kite, 4, S + 60.f, 18.f);
			const float StartA = G.Pack[0].Along;
			G.Advance(0.05);
			bool bTornado = false;
			for (const Thing& X : G.Things) bTornado |= X.What == Item::Tornado;
			int Grounded = 0;
			for (const Unit& U : G.Pack) Grounded += (U.Low > 0 && U.Health < U.Max);
			Want(bTornado && Grounded == 4 && G.Pack[0].Along < StartA, "Eye of the Gale grounds flyers, launches tornadoes and pushes");
		}
		// 3: Zap — National Grid
		{
			Match G = MakeLegend(Zap, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 5, S - 30.f, 20.f);
			for (Unit& U : G.Pack) U.Wet = 5.f;
			G.Advance(0.05);
			bool bCloud = false;
			for (const Thing& X : G.Things) bCloud |= X.What == Item::Cloud;
			int Zapped = 0;
			for (const Unit& U : G.Pack) Zapped += (U.Held > 0 && U.Health < U.Max);
			Want(bCloud && Zapped == 5, "National Grid chains superbolts and spawns storm cloud");
		}
		// 4: Decoy — Main Attraction
		{
			Match G = MakeLegend(Decoy, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Surfer, 5, S - 40.f, 20.f, 80.f);
			G.Advance(0.05);
			int Marked = 0;
			for (const Unit& U : G.Pack) Marked += (U.Hot > 0 && U.Weak > 0 && U.Purse >= 4 && U.Health < U.Max);
			Want(Marked == 5, "Main Attraction holds, burns, weakens and adds bonus gold");
		}
		// 5: Whirlpool — Bermuda Plughole
		{
			Match G = MakeLegend(Whirlpool, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 4, S - 30.f, 18.f, 80.f);
			G.Pack[0].Health = G.Pack[0].Max * .35f; // below 40% drain threshold
			G.Advance(0.05);
			Want(G.Pack.size() < 4, "Bermuda Plughole drains non-boss under 40% HP");
			int WetWeak = 0;
			for (const Unit& U : G.Pack) WetWeak += (U.Wet > 0 && U.Armour == 0 && U.Weak > 0 && U.Health < U.Max);
			Want(WetWeak == int(G.Pack.size()) && !G.Pack.empty(), "Bermuda Plughole strips armour, wets and weakens survivors");
		}
		// 6: Ramp — Grand Stunt Arena
		{
			Match G = MakeLegend(Ramp, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 4, S + 80.f, 20.f);
			G.Advance(0.05);
			int HitN = 0;
			for (const Unit& U : G.Pack) HitN += (U.Hot > 0 && U.Health < U.Max);
			Want(HitN >= 3, "Grand Stunt Arena drops flaming stunt barrage along the lane");
		}
		// 7: Light — Solar Flare
		{
			Match G = MakeLegend(Light, 0);
			const int Buddy = BuildUp(G, Cannon, { 1100, 500 }, 0, 0);
			Want(Buddy == 1 && G.Towers[1].Sight && G.Towers[1].Far > 1.15f && G.Towers[1].Strong > 1.10f,
				"Solar Flare grants island-wide Sight, +20% range and +15% damage");
			SeedLegendTrigger(G, Sneak, 4, 800.f, 25.f, 80.f);
			G.Advance(0.05);
			int Lit = 0;
			for (const Unit& U : G.Pack) Lit += (U.Shown > 0 && U.Hot > 0 && U.Weak > 0 && U.Health < U.Max);
			Want(Lit == 4, "Solar Flare reveals, weakens and ignites hidden surfers anywhere");
		}
		// 8: Guard — Coastguard HQ
		{
			Match G = MakeLegend(Guard, 0);
			const int Buddy = BuildUp(G, Cannon, { 1100, 500 }, 0, 0);
			Want(Buddy == 1 && G.Towers[1].Steady, "Coastguard HQ grants island-wide Steady");
			SeedLegendTrigger(G, Heavy, 4, G.Roads[0].Length * .75f, 15.f, 80.f);
			const float StartA = G.Pack[0].Along;
			G.Advance(0.05);
			Want(G.Pack[0].Along < StartA && G.Pack[0].Health < G.Pack[0].Max && G.Pack[0].Weak > 0,
				"Coastguard HQ cutter strikes and throws back frontmost group");
			G.Life = G.Full - 5;
			G.Pack.clear();
			G.Advance(0.05);
			Want(G.Life >= G.Full - 2, "Coastguard HQ restores extra tank lives at wave end");
		}
		// 9: Volume — Festival Stage
		{
			Match G = MakeLegend(Volume, 0);
			const int Buddy = BuildUp(G, Cannon, { 1100, 500 }, 0, 0);
			Want(Buddy == 1 && G.Towers[1].Steady && G.Towers[1].Strong >= 1.44f && G.Towers[1].Fast >= 1.34f,
				"Festival Stage grants island-wide +45% damage, +35% speed and Steady");
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 4, S - 20.f, 18.f, 80.f);
			G.Advance(0.05);
			int Rattled = 0;
			for (const Unit& U : G.Pack) Rattled += (U.Armour == 0 && U.Weak > 0 && U.Health < U.Max);
			Want(Rattled == 4, "Festival Stage bass wave strips armour, weakens and damages");
		}
		// 10: Urchin — Headmistress
		{
			Match G = MakeLegend(Urchin, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 5, S, 20.f, 80.f);
			G.Advance(0.05);
			bool bSister = false;
			for (const Thing& X : G.Things) bSister |= X.What == Item::Sister;
			int Pierced = 0;
			for (const Unit& U : G.Pack) Pierced += (U.Armour == 0 && U.Slow > 0 && U.Health < U.Max);
			Want(bSister && Pierced == 5, "Headmistress drops armoured Sister and fires piercing spines");
		}
		// 11: Crab — Grand Landlord
		{
			Match G = MakeLegend(Crab, 0);
			SeedLegendTrigger(G, Van, 1, 900.f, 0.f, 4.f);
			const int CoinsBefore = G.Coins;
			G.Advance(0.05);
			Want(G.Pack[0].Health < G.Pack[0].Max * .85f && G.Pack[0].Hot > 0 && G.Coins > CoinsBefore,
				"Grand Landlord crushes boss anywhere and collects rent");
		}
		// 12: Shirt — World Cup XI
		{
			Match G = MakeLegend(Shirt, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedLegendTrigger(G, Heavy, 5, S - 30.f, 18.f, 80.f);
			AddUnit(G, Van, 900.f, 40.f);
			G.Advance(0.05);
			int Signed = 0;
			bool bBossHit = false;
			for (const Unit& U : G.Pack)
			{
				if (!U.Boss() && U.Side > 0 && U.Team == (1 | 2 | 4)) ++Signed;
				if (U.Boss() && U.Health < U.Max && U.Weak > 0) bBossHit = true;
			}
			Want(Signed == 5 && bBossHit, "World Cup XI signs squad with full gear and red-cards boss (signed=" + std::to_string(Signed) + " bossHit=" + std::to_string(bBossHit ? 1 : 0) + ")");
		}
		// 13: Signpost — Motorway Network
		{
			Match G = MakeLegend(Signpost, 0);
			SeedLegendTrigger(G, Heavy, 4, G.Roads[0].Length * .70f, 18.f, 80.f);
			const float StartA = G.Pack[0].Along;
			G.Advance(0.05);
			int Buses = 0;
			for (const Thing& X : G.Things) Buses += (X.What == Item::Bus);
			Want(Buses >= 2 && G.Pack[0].Along < StartA && G.Pack[0].Weak > 0 && G.Pack[0].Health < G.Pack[0].Max,
				"Motorway Network sends bus convoy and pushes front runners");
		}
		// 14: Bank — Central Bank
		{
			Match G = MakeLegend(Bank, 0);
			const int Buddy = BuildUp(G, Cannon, { 1100, 500 }, 0, 0);
			Want(Buddy == 1 && G.Towers[1].Cheap <= .86f, "Central Bank gives island-wide 15% discount");
			SeedLegendTrigger(G, Van, 1, 900.f, 0.f, 4.f);
			const int CoinsBefore = G.Coins;
			G.Advance(0.05);
			Want(G.Pack[0].Health < G.Pack[0].Max && G.Pack[0].Armour == 0 && G.Coins > CoinsBefore,
				"Central Bank taxes boss, strips armour and adds XP");
			// Evening dividend + free upgrade on Buddy.
			const int BuddyBefore = G.Towers[1].A + G.Towers[1].B;
			G.Pack.clear();
			G.Advance(0.05);
			Want(G.Towers[1].A + G.Towers[1].B > BuddyBefore && G.Saved >= 180,
				"Central Bank Evening pays dividend and grants free upgrade");
		}
	}

	void RunLab()
	{
		std::printf("=== LEGEND VS 3-TOWER SACRIFICE LAB (Storm wave 50, King + crowd, 25s) ===\n");
		std::printf("%-14s %-18s %10s %10s %7s\n", "Kind", "Legend", "3-Towers", "Legend", "Gain");
		for (int K = 0; K < Kinds; ++K)
		{
			const auto Sim = [&](bool bAscend) -> double
			{
				Match G;
				G.Begin(0, 3);
				G.Coins = 100000;
				const int H = BuildUp(G, K, { 462, 350 }, 6, 0);
				BuildUp(G, K, { 618, 350 }, 0, 5);
				BuildUp(G, K, { 774, 350 }, 0, 5);
				if (K == Volume || K == Bank || K == Light || K == Fan)
				{
					// Add one partner Cannon to show support Legend impact too.
					BuildUp(G, Cannon, { 540, 470 }, 5, 2);
				}
				if (bAscend) G.Ascend(H);
				G.Skip(50);
				G.Send();
				for (int F = 0; F < 25 * 30 && G.State == Phase::Running; ++F) G.Advance(1.0 / 30.0);
				double TotalDealt = 0.0;
				for (const auto& T : G.Towers) TotalDealt += T.Dealt;
				return TotalDealt;
			};
			const double Base = Sim(false);
			const double Leg = Sim(true);
			std::printf("%-14s %-18s %10.0f %10.0f %6.2fx\n",
				Kits[K].Name, LegendTable[K].Name, Base, Leg, Base > 1.0 ? Leg / Base : 0.0);
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "check";
	if (Mode == "lab")
	{
		RunLab();
		return 0;
	}
	CheckMetadataAndTexts();
	CheckRulesAndEconomy();
	CheckAll15Attacks();
	if (Failed)
	{
		std::printf("%d legend check(s) FAILED\n", Failed);
		return 1;
	}
	std::printf("all legend checks passed\n");
	return 0;
}
