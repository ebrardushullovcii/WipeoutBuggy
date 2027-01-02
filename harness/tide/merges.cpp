// Focused audit of all 14 tower merges: verifies every merge's player-facing text against live rules,
// checks partner aura/workshop retention across Match::Fuse, and reports exact failures.
#include "TideCareer.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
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

	// Builds a merged tower of recipe M at (462, 350) with specified path upgrades (A1/B1 for Recipes[M].A, A2/B2 for Recipes[M].B).
	Match MakeMerged(int M, int A1, int B1, int A2, int B2)
	{
		Match G;
		G.Begin(0, 1);
		G.Coins = 100000;
		const int T0 = G.Build(Recipes[M].A, { 462, 350 });
		const int T1 = G.Build(Recipes[M].B, { 618, 350 });
		for (int I = 0; I < A1; ++I) G.Upgrade(T0, 0);
		for (int I = 0; I < B1; ++I) G.Upgrade(T0, 1);
		for (int I = 0; I < A2; ++I) G.Upgrade(T1, 0);
		for (int I = 0; I < B2; ++I) G.Upgrade(T1, 1);
		const int Fused = G.Fuse(T0, T1);
		Want(Fused == 0 && G.Towers.size() == 1 && G.Towers[0].Merge == M,
			std::string(Recipes[M].Name) + ": Fuse() succeeded");
		return G;
	}

	void AddUnit(Match& G, int RiderType, float Along, float HealthMul = 50.f)
	{
		static unsigned NextId = 100000;
		Unit U;
		U.Id = ++NextId;
		U.Type = RiderType;
		U.Way = 0;
		U.Lane = 0.f;
		U.Along = std::clamp(Along, 0.f, G.Roads[0].Length - 1.f);
		U.Pos = G.Roads[0].At(U.Along);
		U.Health = U.Max = Visitors[RiderType].Health * HealthMul;
		U.Armour = Visitors[RiderType].Armour * (1.f + float(G.Wave) * .05f);
		U.Own = 1.f;
		U.Ashore = true;
		U.Floats = false;
		G.Pack.push_back(U);
	}

	// Places a wave of riders directly in reach of tower 0 at a fixed Along on road 0 and triggers Perform().
	void SeedOnRoad(Match& G, int RiderType, int Count, float StartAlong, float Spacing = 8.f, float HealthMul = 50.f)
	{
		G.Skip(15);
		G.Tune.Health = 1.f;
		// Prevent normal weapon shots or early Perform() during the 0.05s setup drain.
		G.Towers[0].Wait = 999.f;
		G.Towers[0].Mate.Wait = 999.f;
		G.Towers[0].Special = 999.f;
		G.Only(Surfer, 1);
		G.Advance(0.05); // drains the single placeholder spawn so Release() spawns nothing else
		G.Pack.clear();
		G.Things.clear();
		G.State = Phase::Running;
		for (int I = 0; I < Count; ++I) AddUnit(G, RiderType, StartAlong + I * Spacing, HealthMul);
		G.Towers[0].Wait = 999.f;
		G.Towers[0].Mate.Wait = 999.f;
		G.Towers[0].Special = 0.01f;
	}

	// Finds an Along on road 0 closest to tower 0's position (462, 350).
	float ClosestAlong(const Match& G, Point P)
	{
		float BestS = 300.f, BestD = 1e9f;
		for (float S = 50.f; S < G.Roads[0].Length - 100.f; S += 10.f)
		{
			const float D = Distance(G.Roads[0].At(S), P);
			if (D < BestD) { BestD = D; BestS = S; }
		}
		return BestS;
	}

	void CheckAll14TextVsCode()
	{
		// 0: Slushie Machine (Cannon + Ice) — "Blue slush floods the path. Everyone is stuck in it."
		{
			Match G = MakeMerged(0, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 6, S - 40.f, 16.f);
			G.Advance(0.05);
			int Stuck = 0;
			for (const Unit& U : G.Pack) if (U.Held > 0 && U.Slow > 0 && U.Wet > 0 && U.Health < U.Max) ++Stuck;
			Want(Stuck == 6, "0 Slushie Machine: floods path and holds/chills/wets/hurts all in reach");
		}
		// 1: Car Wash (Cannon + Fan) — "Giant brushes sweep the path back and scrub off armour."
		{
			Match G = MakeMerged(1, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Pans, 4, S, 12.f);
			std::vector<float> Before;
			for (const Unit& U : G.Pack) { Want(U.Armour > 0, "1 Car Wash setup: Pans starts armoured"); Before.push_back(U.Along); }
			G.Advance(0.05);
			for (size_t I = 0; I < G.Pack.size(); ++I)
			{
				Want(G.Pack[I].Armour == 0, "1 Car Wash: scrubs armour off Pans");
				Want(G.Pack[I].Along < Before[I] - 20.f, "1 Car Wash: sweeps Pans back up the path");
			}
		}
		// 2: Eel of Fortune (Cannon + Zap) — "Spins its wheel and shocks every wet surfer on the island."
		{
			Match G = MakeMerged(2, 3, 0, 3, 0);
			SeedOnRoad(G, Surfer, 2, G.Roads[0].Length - 220.f, 20.f);
			G.Pack[0].Wet = 5.f;
			G.Pack[1].Wet = 0.f;
			Want(Distance(G.Pack[0].Pos, G.Towers[0].Pos) > G.Towers[0].Reach() + 100.f, "2 Eel setup: far outside tower reach");
			G.Advance(0.05);
			Want(G.Pack[0].Health < G.Pack[0].Max && G.Pack[0].Held > 0, "2 Eel of Fortune: shocks wet surfer anywhere on island");
			Want(G.Pack[1].Health == G.Pack[1].Max, "2 Eel of Fortune: leaves dry surfer untouched");
		}
		// 3: Dunk Tank (Cannon + Decoy) — "They line up to dunk it and get dunked themselves."
		{
			Match G = MakeMerged(3, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 5, S - 40.f, 20.f);
			const float SpreadBefore = G.Pack.back().Along - G.Pack.front().Along;
			G.Advance(0.05);
			float MinA = 1e9f, MaxA = -1e9f;
			for (const Unit& U : G.Pack) { MinA = std::min(MinA, U.Along); MaxA = std::max(MaxA, U.Along); }
			const float SpreadAfter = MaxA - MinA;
			Want(SpreadAfter < SpreadBefore * 0.7f,
				"3 Dunk Tank: gathers surfers together (before=" + std::to_string(SpreadBefore) + ", after=" + std::to_string(SpreadAfter) + ")");
			int Dunked = 0;
			for (const Unit& U : G.Pack) if (U.Wet >= 7.f && U.Held > 0 && U.Health < U.Max) ++Dunked;
			Want(Dunked == 5, "3 Dunk Tank: wets, holds, and hurts gathered group");
		}
		// 4: Snow Globe (Ice + Fan) — "Traps a group in a giant snow globe and shakes it."
		{
			Match G = MakeMerged(4, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Kite, 1, S, 10.f); // check flyers too
			AddUnit(G, Surfer, S - 10.f);
			G.Advance(0.05);
			for (const Unit& U : G.Pack)
				Want(U.Held > 0 && U.Health < U.Max, "4 Snow Globe: traps and hurts group (including flyers)");
		}
		// 5: Frankenfridge (Ice + Zap) — "Its snowmen come alive and march up the path hugging surfers."
		{
			Match G = MakeMerged(5, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S, 12.f);
			G.Advance(0.05);
			int Fridges = 0;
			for (const Thing& X : G.Things) if (X.What == Item::Fridge && X.Pace > 0) ++Fridges;
			Want(Fridges == 3, "5 Frankenfridge: spawns 3 marching snowmen");
			// Advance until snowmen march past the surfers and hug them.
			G.Advance(1.5);
			int Hugged = 0;
			for (const Unit& U : G.Pack) if (U.Health < U.Max && U.Slow > 0) ++Hugged;
			Want(Hugged == 4, "5 Frankenfridge: snowmen march up path and hug/chill/hurt surfers");
			// Check R.Hold consistency: Recipes[5].Hold vs actual Hold duration in Item::Fridge.
			Match G2 = MakeMerged(5, 3, 0, 3, 0);
			SeedOnRoad(G2, Surfer, 1, S, 0.f);
			G2.Advance(0.05);
			// Place one snowman right on the surfer to measure exact Hold duration applied.
			G2.Things[0].Along = G2.Pack[0].Along + 2.f;
			G2.Things[0].Pos = G2.Roads[0].At(G2.Things[0].Along);
			G2.Things.resize(1);
			G2.Advance(0.05);
			Want(std::fabs(G2.Pack[0].Held - (Recipes[5].Hold - 0.05f)) < 0.06f,
				"5 Frankenfridge: Item::Fridge Hold matches Recipes[5].Hold (" + std::to_string(Recipes[5].Hold) + " vs held=" + std::to_string(G2.Pack[0].Held) + ")");
			// Check flyer-only waste: Item::Fridge cannot hit flyers, so Frankenfridge should not fire into air-only waves.
			Match G3 = MakeMerged(5, 3, 0, 3, 0);
			SeedOnRoad(G3, Kite, 3, S, 10.f);
			G3.Advance(0.05);
			Want(G3.Towers[0].Special < 1.f && G3.Things.empty(),
				"5 Frankenfridge: does not waste 6.5s cooldown when only flyers are in reach (Special=" + std::to_string(G3.Towers[0].Special) + ")");
		}
		// 6: Free Samples (Ice + Decoy) — "Stuck to a giant ice cream by their tongues. They take more damage."
		{
			Match G = MakeMerged(6, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S, 10.f);
			G.Advance(0.05);
			for (const Unit& U : G.Pack)
				Want(U.Held > 1.f && U.Weak > 0 && U.WeakBy >= 0.39f, "6 Free Samples: holds and weakens (+40% damage taken)");
		}
		// 7: Bad Hair Day (Fan + Zap) — "Charges everyone up until they stick together. Flyers fall down."
		{
			Match G = MakeMerged(7, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Kite, 4, S - 30.f, 20.f);
			const float SpreadBefore = G.Pack.back().Along - G.Pack.front().Along;
			G.Advance(0.05);
			float MinA = 1e9f, MaxA = -1e9f;
			for (const Unit& U : G.Pack) { MinA = std::min(MinA, U.Along); MaxA = std::max(MaxA, U.Along); }
			const float SpreadAfter = MaxA - MinA;
			Want(SpreadAfter < SpreadBefore * 0.7f,
				"7 Bad Hair Day: pulls surfers together (before=" + std::to_string(SpreadBefore) + ", after=" + std::to_string(SpreadAfter) + ")");
			for (const Unit& U : G.Pack)
				Want(U.Low > 0 && !U.Aloft() && U.Health < U.Max, "7 Bad Hair Day: knocks flyers down and hurts them");
		}
		// 8: Wacky Walter (Fan + Decoy) — "Nobody can look away until he slaps them back up the path."
		{
			Match G = MakeMerged(8, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S, 10.f);
			const float Before = G.Pack[0].Along;
			G.Advance(0.05);
			Want(G.Pack[0].Held > 0 && G.Pack[0].Along < Before - 50.f && G.Pack[0].Health < G.Pack[0].Max,
				"8 Wacky Walter: holds, slaps back up path, and hurts");
		}
		// 9: Bug Zapper (Zap + Decoy) — "Can't resist the pretty light. Bzzt! One XP extra for each."
		{
			Match G = MakeMerged(9, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S, 10.f, 0.05f); // low HP so the zap kills all 4 immediately
			AddUnit(G, Surfer, G.Roads[0].Length - 220.f, 50.f); // keep wave running so end-of-wave bonus doesn't mix in
			const int CoinsBefore = G.Coins;
			G.Advance(0.05);
			const int Expected = 4 * (Visitors[Surfer].Bounty + 1);
			Want(G.Coins - CoinsBefore == Expected,
				"9 Bug Zapper: +1 extra XP for each killed surfer (got " + std::to_string(G.Coins - CoinsBefore) + ", expected " + std::to_string(Expected) + ")");
		}
		// 10: Flume of Doom (Whirlpool + Ramp) — "In at the bottom of the slide, out at the top. Even the big ones."
		{
			// (a) Check R.Hold is actually applied (Recipes[10].Hold == 0.5f).
			Match G = MakeMerged(10, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Heavy, 1, S, 0.f);
			const float HeavyBefore = G.Pack[0].Along;
			G.Advance(0.05);
			Want(G.Pack[0].Along < HeavyBefore - 100.f, "10 Flume of Doom: sends Large surfer far back");
			Want(G.Pack[0].Held > 0.f, "10 Flume of Doom: applies Recipes[10].Hold (0.5s) instead of ignoring it");

			// (b) Check Large surfer inside a crowd of 10 (placed after 9 small surfers so Which > 8!).
			Match G2 = MakeMerged(10, 3, 0, 3, 0);
			SeedOnRoad(G2, Surfer, 9, S - 20.f, 4.f);
			AddUnit(G2, Heavy, S + 20.f);
			const float BigBefore = G2.Pack.back().Along;
			G2.Advance(0.05);
			Want(G2.Pack.back().Along < BigBefore - 100.f,
				"10 Flume of Doom: pushes Large surfer even when >8 small surfers precede it in Pack (before=" + std::to_string(BigBefore) + ", after=" + std::to_string(G2.Pack.back().Along) + ")");

			// (c) Check Boss (Van) inside a crowd of 10 (placed after 9 small surfers so Which > 8!).
			Match G3 = MakeMerged(10, 3, 0, 3, 0);
			SeedOnRoad(G3, Surfer, 9, S - 20.f, 4.f);
			AddUnit(G3, Van, S + 20.f);
			const float BossBefore = G3.Pack.back().Along;
			G3.Advance(0.05);
			Want(G3.Pack.back().Along < BossBefore - 20.f,
				"10 Flume of Doom: pushes Boss even when >8 small surfers precede it in Pack (before=" + std::to_string(BossBefore) + ", after=" + std::to_string(G3.Pack.back().Along) + ")");
		}
		// 11: Speed Trap (Light + Guard) — "NO RUNNING! Everyone stops and pays a fine."
		{
			Match G = MakeMerged(11, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 5, S, 10.f);
			const int CoinsBefore = G.Coins;
			G.Advance(0.05);
			Want(G.Coins > CoinsBefore, "11 Speed Trap: collects fines");
			for (const Unit& U : G.Pack) Want(U.Held > 1.f && U.Weak > 0, "11 Speed Trap: stops and weakens ground surfers");

			// Check flyer-only waste: if only flyers are in reach, Speed Trap must not waste its 5.5s cooldown hitting nobody.
			Match G2 = MakeMerged(11, 3, 0, 3, 0);
			SeedOnRoad(G2, Kite, 3, S, 10.f);
			G2.Advance(0.05);
			Want(G2.Towers[0].Special < 1.f,
				"11 Speed Trap: does not waste 5.5s cooldown when only flyers are in reach (Special=" + std::to_string(G2.Towers[0].Special) + ")");
		}
		// 12: Go With the Flow (Volume + Whirlpool) — "They drift in a giant pool with their eyes closed."
		{
			Match G = MakeMerged(12, 3, 0, 3, 0);
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S - 20.f, 15.f);
			G.Advance(0.05);
			for (const Unit& U : G.Pack)
				Want(U.Held > 1.f && U.Slow > 0 && U.Wet > 0 && U.Health < U.Max, "12 Go With the Flow: gathers, wets, chills, holds, hurts");
		}
		// 13: Good Coach, Bad Coach (Volume + Ramp) — "Half of them run back. The towers around get motivated."
		{
			Match G = MakeMerged(13, 3, 0, 3, 0);
			const int Neighbour = G.Build(Cannon, { 618, 350 }); // 156px away (freed partner spot), inside reach
			Want(Neighbour == 1, "13 Good Coach setup: neighbour built");
			const float S = ClosestAlong(G, G.Towers[0].Pos);
			SeedOnRoad(G, Surfer, 4, S, 10.f);
			std::vector<float> Before;
			for (const Unit& U : G.Pack) Before.push_back(U.Along);
			G.Advance(0.05);
			int Pushed = 0, Held = 0;
			for (size_t I = 0; I < G.Pack.size(); ++I)
			{
				if (G.Pack[I].Along < Before[I] - 50.f) ++Pushed;
				if (G.Pack[I].Held > 0.f) ++Held;
			}
			Want(Pushed == 2 && Held == 2, "13 Good Coach, Bad Coach: half run back, half held");
			if (Neighbour >= 0) Want(G.Towers[Neighbour].Hurry >= 1.9f, "13 Good Coach, Bad Coach: motivates towers around");
		}
	}

	void CheckSupportRetentionAcrossMerge()
	{
		// 1) Volume B3 + Whirlpool (Go With the Flow): Whirlpool received Volume's tape (+35% Fast) apart; must keep it after Fuse!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int V = G.Build(Volume, { 462, 350 });
			const int W = G.Build(Whirlpool, { 618, 350 });
			for (int I = 0; I < 3; ++I) { G.Upgrade(V, 1); G.Upgrade(W, 0); }
			const float ApartFast = G.Towers[W].Fast;
			Want(ApartFast >= 1.34f, "Support setup: Whirlpool gets Volume B3 tape apart");
			const int F = G.Fuse(V, W);
			Want(F == 0 && G.Towers[0].Fast >= ApartFast - 0.001f,
				"Support: Go With the Flow keeps Volume B3 tape Fast after merge (apart=" + std::to_string(ApartFast) + ", merged=" + std::to_string(G.Towers[0].Fast) + ")");
		}
		// 2) Volume B4 + Ramp (Good Coach, Bad Coach): Ramp received Fast +45% and Strong +20% tape apart; must keep after Fuse!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int V = G.Build(Volume, { 462, 350 });
			const int R = G.Build(Ramp, { 618, 350 });
			for (int I = 0; I < 4; ++I) G.Upgrade(V, 1);
			for (int I = 0; I < 3; ++I) G.Upgrade(R, 0);
			const float ApartFast = G.Towers[R].Fast, ApartStrong = G.Towers[R].Strong;
			const int F = G.Fuse(V, R);
			Want(F == 0 && G.Towers[0].Fast >= ApartFast - 0.001f && G.Towers[0].Strong >= ApartStrong - 0.001f,
				"Support: Good Coach keeps Volume B4 tape Fast+Strong (apart=" + std::to_string(ApartFast) + "/" + std::to_string(ApartStrong)
				+ ", merged=" + std::to_string(G.Towers[0].Fast) + "/" + std::to_string(G.Towers[0].Strong) + ")");
		}
		// 3) Fan B5 + Decoy (Wacky Walter): Decoy received Fast +10%, High=true, Far +20% apart; must keep after Fuse!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int Fn = G.Build(Fan, { 462, 350 });
			const int Dc = G.Build(Decoy, { 618, 350 });
			for (int I = 0; I < 5; ++I) G.Upgrade(Fn, 1);
			for (int I = 0; I < 3; ++I) G.Upgrade(Dc, 0);
			Want(G.Towers[Dc].High && G.Towers[Dc].Fast >= 1.09f && G.Towers[Dc].Far >= 1.19f, "Support setup: Decoy gets Fan B5 aura apart");
			const int F = G.Fuse(Fn, Dc);
			Want(F == 0 && G.Towers[0].High && G.Towers[0].Fast >= 1.09f && G.Towers[0].Far >= 1.19f,
				"Support: Wacky Walter keeps Fan B5 High/Fast/Far after merge (High=" + std::to_string(G.Towers[0].High)
				+ ", Fast=" + std::to_string(G.Towers[0].Fast) + ", Far=" + std::to_string(G.Towers[0].Far) + ")");
		}
		// 4) Zap B4 + Cannon (Eel of Fortune): Cannon received Zap B4 Fast +20% apart; must keep after Fuse!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int Cn = G.Build(Cannon, { 462, 350 });
			const int Zp = G.Build(Zap, { 618, 350 });
			for (int I = 0; I < 3; ++I) G.Upgrade(Cn, 0);
			for (int I = 0; I < 4; ++I) G.Upgrade(Zp, 1);
			Want(G.Towers[Cn].Fast >= 1.19f, "Support setup: Cannon gets Zap B4 Fast apart");
			const int F = G.Fuse(Cn, Zp);
			Want(F == 0 && G.Towers[0].Fast >= 1.19f,
				"Support: Eel of Fortune keeps Zap B4 Fast after merge (merged=" + std::to_string(G.Towers[0].Fast) + ")");
		}
		// 5) Light B2 + Guard (Speed Trap): Guard received Light B2 Far +12% and Sight=true apart; must keep after Fuse!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int Lt = G.Build(Light, { 462, 350 });
			const int Gd = G.Build(Guard, { 618, 350 });
			for (int I = 0; I < 3; ++I) G.Upgrade(Lt, 1);
			for (int I = 0; I < 3; ++I) G.Upgrade(Gd, 0);
			Want(G.Towers[Gd].Sight && G.Towers[Gd].Far >= 1.11f, "Support setup: Guard gets Light B3 Sight+Far apart");
			const int F = G.Fuse(Lt, Gd);
			Want(F == 0 && G.Towers[0].Sight && G.Towers[0].Far >= 1.11f,
				"Support: Speed Trap keeps Light B3 Sight+Far after merge (Sight=" + std::to_string(G.Towers[0].Sight)
				+ ", Far=" + std::to_string(G.Towers[0].Far) + ")");
		}
		// 6) Second Volume tower's tape can still target Go With the Flow (T.Type == Volume, T.Merge >= 0)!
		{
			Match G; G.Begin(0, 1); G.Coins = 100000;
			const int V1 = G.Build(Volume, { 462, 350 });
			const int Wh = G.Build(Whirlpool, { 618, 350 });
			for (int I = 0; I < 3; ++I) { G.Upgrade(V1, 0); G.Upgrade(Wh, 0); }
			G.Fuse(V1, Wh);
			const int V2 = G.Build(Volume, { 618, 350 });
			Want(V2 == 1, "Support setup: second Volume built beside Go With the Flow");
			G.Upgrade(V2, 1); // B1 tape (+20% Fast)
			Want(G.Towers[0].Fast >= 1.19f,
				"Support: second Volume B1 tape can buff Go With the Flow (Fast=" + std::to_string(G.Towers[0].Fast) + ")");
		}
		// 7) Workshop gains on the Mate half (e.g. Ice Far/Fast/Ready in Cannon+Ice Slushie Machine) survive Fuse!
		{
			Match G;
			G.Tune.Shop = With(0, Ice, 3); // Ice bench: { Far, Fast, Ready }
			G.Begin(0, 1); G.Coins = 100000;
			const int Cn = G.Build(Cannon, { 462, 350 });
			const int Ic = G.Build(Ice, { 618, 350 });
			for (int I = 0; I < 3; ++I) G.Upgrade(Cn, 0);
			for (int I = 0; I < 6; ++I) G.Upgrade(Ic, 0); // Ice A6 has active ability (Cool=36)
			const int F = G.Fuse(Cn, Ic);
			Want(F == 0 && G.Towers[0].Far >= 1.07f && G.Towers[0].Fast >= 1.07f,
				"Workshop: Slushie Machine keeps Ice Mate Far/Fast gains (Far=" + std::to_string(G.Towers[0].Far)
				+ ", Fast=" + std::to_string(G.Towers[0].Fast) + ")");
			G.Send(); // it only starts when there is somebody to hit
			for (int I = 0; I < 600 && G.Pack.empty(); ++I) G.Advance(1 / 60.f);
			G.Use(0, 0);
			const float ExpectedReady = Rungs[Ice][0][5].Cool * .65f;
			Want(std::fabs(G.Towers[0].Ready - ExpectedReady) < 0.05f,
				"Workshop: Slushie Machine keeps Ice Mate Ready cooldown reduction (Ready=" + std::to_string(G.Towers[0].Ready)
				+ ", expected=" + std::to_string(ExpectedReady) + ")");
		}
	}
}

int main()
{
	CheckAll14TextVsCode();
	CheckSupportRetentionAcrossMerge();
	if (Failed) { std::printf("%d merge check(s) failed\n", Failed); return 1; }
	std::puts("all merge checks passed");
	return 0;
}
