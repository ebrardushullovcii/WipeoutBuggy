// Audits and measures all 15 towers x 2 sides x 6 steps = 180 upgrades, plus all crosspaths.
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/every_upgrade.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/every_upgrade
// Usage:
//   /tmp/every_upgrade [seeds]          full 180-row table + crosspath dead-step check + direct mechanics audit
//   /tmp/every_upgrade cross            only the crosspath dead-step check (fast)
#include "TideCareer.h"
#include "TideDefense.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <thread>
#include <vector>

using namespace Tide;

namespace
{
	Point BestSpot(const Match& G, float Reach, unsigned& Dice)
	{
		Point Best;
		float Top = -1;
		for (int I = 0; I < 90; ++I)
		{
			Dice = Dice * 1103515245u + 12345u;
			const float RX = float((Dice >> 9) % 100000) / 100000.f;
			Dice = Dice * 1103515245u + 12345u;
			const float RY = float((Dice >> 9) % 100000) / 100000.f;
			const Point P{ 128 + RX * 1225, 178 + RY * 735 };
			if (G.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (const Trail& R : G.Roads)
				for (float D = 0; D < R.Length; D += 30) Score += Distance(P, R.At(D)) < Reach ? 1.f : 0.f;
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}

	int Put(Match& G, int Type, int A, int B, unsigned& Dice, bool bNear = false)
	{
		Point P = BestSpot(G, Kits[Type].Reach, Dice);
		if (bNear && !G.Towers.empty())
			for (int I = 0; I < 4000; ++I)
			{
				Dice = Dice * 1103515245u + 12345u;
				const float X = float((Dice >> 9) % 560) - 280;
				Dice = Dice * 1103515245u + 12345u;
				const float Y = float((Dice >> 9) % 560) - 280;
				const Point Q = G.Towers.back().Pos + Point{ X, Y };
				if (G.Ground(Q) == Site::Clear && Distance(Q, G.Towers.back().Pos) < 200) { P = Q; break; }
			}
		G.Coins = 1000000;
		const int I = G.Build(Type, P);
		if (I < 0) return I;
		const bool bA = A >= B;
		for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(I, bA ? 1 : 0);
		for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(I, bA ? 0 : 1);
		return I;
	}

	void Spread(int Jobs, const std::function<void(int)>& Do)
	{
		std::atomic<int> Next{ 0 };
		std::vector<std::thread> Hands;
		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (unsigned I = 0; I < Threads; ++I)
			Hands.emplace_back([&] { for (int J; (J = Next++) < Jobs;) Do(J); });
		for (auto& H : Hands) H.join();
	}

	struct Trouble { const char* Name; int Type, Count; float Gap; };
	const Trouble Troubles[] = {
		{ "crowd",  Surfer, 45, .45f },
		{ "strong", Van,     1, 1.0f },
		{ "armour", Pans,   12, 1.4f },
		{ "air",    Kite,   24, .60f }
	};
	constexpr int NScenes = 4;

	// Binary search for log2(health multiplier) a setup can survive with <= 5 lives lost.
	float Strength(Match G, const Trouble& X, bool bUseAbility = true)
	{
		float Low = -6, High = 13;
		for (int I = 0; I < 9; ++I)
		{
			const float Mid = (Low + High) / 2;
			Match M = G;
			M.Tune.Health = std::pow(2.f, Mid);
			M.Skip(15);
			M.Special = { X.Name, { { X.Type, X.Count, X.Gap } }, X.Type, X.Type >= Van ? X.Type : -1, X.Count, { { X.Type, X.Count } } };
			M.Send();
			for (auto& T : M.Towers) T.Ready = 0;
			for (int F = 0; M.State == Phase::Running && M.Life > M.Full - 6; ++F)
			{
				M.Advance(1.0 / 20.0);
				if (bUseAbility && F % 10 == 0)
					for (int J = 0; J < int(M.Towers.size()); ++J)
						if (M.Pack.size() > 5 || (!M.Pack.empty() && M.Pack[0].Boss())) M.Use(J);
				if (F > 20 * 300) break;
			}
			(M.Life > M.Full - 6 && M.State != Phase::Running ? Low : High) = Mid;
		}
		return (Low + High) / 2;
	}

	// Deterministic probe snapshot of all observable effects of a tower at (A, B).
	struct Probe
	{
		float Reach = 0;
		float NbFast = 1, NbStrong = 1, NbFar = 1, NbCheap = 1;
		bool NbSight = false, NbHigh = false, NbSteady = false;
		float FarFast = 1, FarStrong = 1, FarFar = 1;
		bool FarSight = false, FarSteady = false;
		int Credit = 0;
		int EveningCoinsW10 = 0, EveningCoinsW30 = 0, EveningCoinsHurt = 0;
		int FreeUpgrades = 0;
		int TankHeal = 0;
		int Rescued = 0;
		double DealtCrowd = 0, DealtStrong = 0, DealtArmour = 0, DealtAir = 0;
		double SlowSum = 0, HoldSum = 0, WetSum = 0, WeakSum = 0, BurnSum = 0;
		double PushProgress = 0; // sum of max(0, Far - Along) or lower final Along
		int BountyCoins = 0;
		int ArmourLeft = 0;
		int Kills = 0;
		double LowClearTime = 0;
	};

	Probe MeasureDirect(int Kind, int A, int B)
	{
		Probe Out;
		// 1. Static / support / economy probe
		{
			Match G;
			G.Begin(0, 1);
			G.Coins = 1000000;
			const int T = G.Build(Kind, { 500, 360 });
			Point NbPos{ 618, 350 };
			for (int Ang = 0; Ang < 36; ++Ang)
			{
				const float Rad = float(Ang) * 0.174533f;
				const Point Q{ 500.f + std::cos(Rad) * 125.f, 360.f + std::sin(Rad) * 125.f };
				if (G.Ground(Q) == Site::Clear) { NbPos = Q; break; }
			}
			const int Nb = G.Build(Ramp, NbPos);
			Point FarPos{ 1290, 490 };
			for (float X = 1280; X >= 950; X -= 20)
			{
				bool bFound = false;
				for (float Y = 220; Y <= 860; Y += 20)
				{
					const Point Q{ X, Y };
					if (G.Ground(Q) == Site::Clear && Distance(Q, G.Towers[size_t(T)].Pos) > 550) { FarPos = Q; bFound = true; break; }
				}
				if (bFound) break;
			}
			const int Far = G.Build(Crab, FarPos);
			const bool bA = A >= B;
			for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(T, bA ? 1 : 0);
			for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(T, bA ? 0 : 1);
			if (Nb >= 0) { G.Upgrade(Nb, 0); } // Paid > 0 so Max Volume picks it

			Out.Reach = G.Towers[size_t(T)].Reach();
			Out.Credit = G.Credit();
			if (Nb >= 0)
			{
				const auto& N = G.Towers[size_t(Nb)];
				Out.NbFast = N.Fast; Out.NbStrong = N.Strong; Out.NbFar = N.Far; Out.NbCheap = N.Cheap;
				Out.NbSight = N.Sight; Out.NbHigh = N.High; Out.NbSteady = N.Steady;
			}
			if (Far >= 0)
			{
				const auto& F = G.Towers[size_t(Far)];
				Out.FarFast = F.Fast; Out.FarStrong = F.Strong; Out.FarFar = F.Far;
				Out.FarSight = F.Sight; Out.FarSteady = F.Steady;
			}

			// Economy & healing & free upgrade check at Wave 10, Wave 30, and Wave 30 hurt
			auto RunEvening = [&](int WaveNum, int StartLife, int& CoinsGain, int& HealGain, int& FreeUp)
			{
				Match E = G;
				E.Skip(WaveNum);
				E.Life = StartLife;
				const int StartCoins = E.Coins = 500;
				const int StartTiers = (Nb >= 0 ? E.Towers[size_t(Nb)].A + E.Towers[size_t(Nb)].B : 0)
					+ (Far >= 0 ? E.Towers[size_t(Far)].A + E.Towers[size_t(Far)].B : 0)
					+ E.Towers[size_t(T)].A + E.Towers[size_t(T)].B;
				E.Only(Surfer, 1);
				E.Pack.clear();
				E.Advance(2.0);
				for (auto& U : E.Pack) U.Health = 0;
				E.Advance(1.0);
				CoinsGain = E.Coins - StartCoins;
				HealGain = E.Life - StartLife;
				const int EndTiers = (Nb >= 0 ? E.Towers[size_t(Nb)].A + E.Towers[size_t(Nb)].B : 0)
					+ (Far >= 0 ? E.Towers[size_t(Far)].A + E.Towers[size_t(Far)].B : 0)
					+ E.Towers[size_t(T)].A + E.Towers[size_t(T)].B;
				FreeUp = EndTiers - StartTiers;
			};
			int DummyHeal = 0, DummyFree = 0;
			RunEvening(10, G.Full - 5, Out.EveningCoinsW10, Out.TankHeal, Out.FreeUpgrades);
			RunEvening(30, G.Full, Out.EveningCoinsW30, DummyHeal, DummyFree);
			RunEvening(30, 2, Out.EveningCoinsHurt, DummyHeal, DummyFree);
		}

		// 2. Combat direct probe across 4 waves: crowd (Surfer), strong (Heavy), armour (Pans), air (Kite)
		auto RunWave = [&](int RiderType, int Count, float Gap, float HealthMult, bool bCountStatus, bool bWet)
		{
			Match G;
			G.Begin(0, 1);
			G.Tune.Invincible = true;
			G.Tune.Health = HealthMult;
			G.Coins = 1000000;
			const int T = G.Build(Kind, { 500, 360 });
			const bool bA = A >= B;
			for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(T, bA ? 1 : 0);
			for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(T, bA ? 0 : 1);
			G.Skip(10);
			G.Special = { "probe", { { RiderType, Count, Gap } }, RiderType, RiderType >= Van ? RiderType : -1, Count, { { RiderType, Count } } };
			const int StartCoins = G.Coins = 1000;
			G.Send();
			G.Towers[size_t(T)].Ready = 0;
			for (int S = 0; S < 600 && G.State == Phase::Running; ++S)
			{
				if (bWet) for (Unit& U : G.Pack) if (U.Ashore) U.Wet = std::max(U.Wet, 1.f);
				G.Advance(0.05);
				if (bCountStatus)
				{
					for (const Unit& U : G.Pack)
					{
						if (U.Slow > 0) Out.SlowSum += U.SlowBy * 0.05;
						if (U.Held > 0) Out.HoldSum += 0.05;
						if (U.Wet > 0) Out.WetSum += 0.05;
						if (U.Weak > 0) Out.WeakSum += U.WeakBy * 0.05;
						if (U.Hot > 0) Out.BurnSum += U.Burn * 0.05;
						if (U.Far > U.Along) Out.PushProgress += (U.Far - U.Along) * 0.05;
					}
				}
			}
			if (bCountStatus)
			{
				Out.BountyCoins = G.Coins - StartCoins;
				Out.Kills = G.Towers[size_t(T)].Kills;
				Out.Rescued = G.Towers[size_t(T)].Caught;
			}
			if (RiderType == Pans)
			{
				int Arm = 0;
				for (const Unit& U : G.Pack) Arm += int(std::lround(U.Armour));
				Out.ArmourLeft = Arm;
			}
			return double(G.Towers[size_t(T)].Dealt);
		};

		// High HP so damage never saturates even at Tier 6, plus a killable crowd check for kills/bounty/rescue.
		Out.DealtCrowd  = RunWave(Surfer, 20, .35f, 35.0f, true, Kind == Zap);
		Out.DealtStrong = RunWave(Heavy,   8, .70f, 35.0f, false, false);
		Out.DealtArmour = RunWave(Pans,    8, .70f, 35.0f, false, false);
		Out.DealtAir    = RunWave(Kite,   12, .50f, 20.0f, false, false);
		// Separate low-HP crowd check for on-kill effects (Ramp A2 Score cards, Decoy A5 Souvenir shop, Whirlpool B3/B5 Drain, Guard B6 Rescue)
		{
			Match G;
			G.Begin(0, 1);
			G.Tune.Invincible = true;
			G.Tune.Health = 1.5f;
			G.Coins = 1000000;
			const int T = G.Build(Kind, { 500, 360 });
			const bool bA = A >= B;
			for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(T, bA ? 1 : 0);
			for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(T, bA ? 0 : 1);
			G.Skip(10);
			G.Special = { "low", { { Surfer, 20, .35f } }, Surfer, -1, 20, { { Surfer, 20 } } };
			const int StartCoins = G.Coins = 1000;
			G.Send();
			for (int S = 0; S < 600 && G.State == Phase::Running; ++S) { G.Advance(0.05); Out.LowClearTime += 0.05; }
			Out.BountyCoins = G.Coins - StartCoins;
			Out.Kills = G.Towers[size_t(T)].Kills;
			Out.Rescued = G.Towers[size_t(T)].Caught;
		}
		return Out;
	}

	bool SameFloat(double X, double Y) { return std::fabs(X - Y) <= 1e-4 * std::max(1.0, std::fabs(X) + std::fabs(Y)); }

	bool ProbesIdentical(const Probe& P, const Probe& Q)
	{
		return SameFloat(P.Reach, Q.Reach)
			&& SameFloat(P.NbFast, Q.NbFast) && SameFloat(P.NbStrong, Q.NbStrong)
			&& SameFloat(P.NbFar, Q.NbFar) && SameFloat(P.NbCheap, Q.NbCheap)
			&& P.NbSight == Q.NbSight && P.NbHigh == Q.NbHigh && P.NbSteady == Q.NbSteady
			&& SameFloat(P.FarFast, Q.FarFast) && SameFloat(P.FarStrong, Q.FarStrong) && SameFloat(P.FarFar, Q.FarFar)
			&& P.FarSight == Q.FarSight && P.FarSteady == Q.FarSteady
			&& P.Credit == Q.Credit
			&& P.EveningCoinsW10 == Q.EveningCoinsW10 && P.EveningCoinsW30 == Q.EveningCoinsW30 && P.EveningCoinsHurt == Q.EveningCoinsHurt
			&& P.FreeUpgrades == Q.FreeUpgrades && P.TankHeal == Q.TankHeal && P.Rescued == Q.Rescued
			&& SameFloat(P.DealtCrowd, Q.DealtCrowd) && SameFloat(P.DealtStrong, Q.DealtStrong)
			&& SameFloat(P.DealtArmour, Q.DealtArmour) && SameFloat(P.DealtAir, Q.DealtAir)
			&& SameFloat(P.SlowSum, Q.SlowSum) && SameFloat(P.HoldSum, Q.HoldSum)
			&& SameFloat(P.WetSum, Q.WetSum) && SameFloat(P.WeakSum, Q.WeakSum) && SameFloat(P.BurnSum, Q.BurnSum)
			&& SameFloat(P.PushProgress, Q.PushProgress) && SameFloat(P.LowClearTime, Q.LowClearTime)
			&& P.BountyCoins == Q.BountyCoins && P.ArmourLeft == Q.ArmourLeft && P.Kills == Q.Kills;
	}

	std::string DiffSummary(const Probe& P, const Probe& Q)
	{
		std::string S;
		auto Add = [&](const std::string& X) { if (!S.empty()) S += ", "; S += X; };
		char Buf[128];
		if (!SameFloat(P.Reach, Q.Reach)) { std::snprintf(Buf, sizeof(Buf), "reach %.0f->%.0f", P.Reach, Q.Reach); Add(Buf); }
		if (!SameFloat(P.DealtCrowd, Q.DealtCrowd)) { std::snprintf(Buf, sizeof(Buf), "crowdDmg %.0f->%.0f", P.DealtCrowd, Q.DealtCrowd); Add(Buf); }
		if (!SameFloat(P.DealtStrong, Q.DealtStrong)) { std::snprintf(Buf, sizeof(Buf), "strongDmg %.0f->%.0f", P.DealtStrong, Q.DealtStrong); Add(Buf); }
		if (!SameFloat(P.DealtArmour, Q.DealtArmour)) { std::snprintf(Buf, sizeof(Buf), "armourDmg %.0f->%.0f", P.DealtArmour, Q.DealtArmour); Add(Buf); }
		if (!SameFloat(P.DealtAir, Q.DealtAir)) { std::snprintf(Buf, sizeof(Buf), "airDmg %.0f->%.0f", P.DealtAir, Q.DealtAir); Add(Buf); }
		if (!SameFloat(P.SlowSum, Q.SlowSum)) { std::snprintf(Buf, sizeof(Buf), "slow %.1f->%.1f", P.SlowSum, Q.SlowSum); Add(Buf); }
		if (!SameFloat(P.HoldSum, Q.HoldSum)) { std::snprintf(Buf, sizeof(Buf), "hold %.1f->%.1f", P.HoldSum, Q.HoldSum); Add(Buf); }
		if (!SameFloat(P.WetSum, Q.WetSum)) { std::snprintf(Buf, sizeof(Buf), "wet %.1f->%.1f", P.WetSum, Q.WetSum); Add(Buf); }
		if (!SameFloat(P.WeakSum, Q.WeakSum)) { std::snprintf(Buf, sizeof(Buf), "weak %.1f->%.1f", P.WeakSum, Q.WeakSum); Add(Buf); }
		if (!SameFloat(P.BurnSum, Q.BurnSum)) { std::snprintf(Buf, sizeof(Buf), "burn %.0f->%.0f", P.BurnSum, Q.BurnSum); Add(Buf); }
		if (!SameFloat(P.PushProgress, Q.PushProgress)) { std::snprintf(Buf, sizeof(Buf), "push %.0f->%.0f", P.PushProgress, Q.PushProgress); Add(Buf); }
		if (!SameFloat(P.NbFast, Q.NbFast)) { std::snprintf(Buf, sizeof(Buf), "nbFast %.2f->%.2f", P.NbFast, Q.NbFast); Add(Buf); }
		if (!SameFloat(P.NbStrong, Q.NbStrong)) { std::snprintf(Buf, sizeof(Buf), "nbStrong %.2f->%.2f", P.NbStrong, Q.NbStrong); Add(Buf); }
		if (!SameFloat(P.NbFar, Q.NbFar)) { std::snprintf(Buf, sizeof(Buf), "nbFar %.2f->%.2f", P.NbFar, Q.NbFar); Add(Buf); }
		if (!SameFloat(P.NbCheap, Q.NbCheap)) { std::snprintf(Buf, sizeof(Buf), "nbCheap %.2f->%.2f", P.NbCheap, Q.NbCheap); Add(Buf); }
		if (P.NbSight != Q.NbSight) Add("nbSight");
		if (P.NbHigh != Q.NbHigh) Add("nbHigh");
		if (P.NbSteady != Q.NbSteady) Add("nbSteady");
		if (!SameFloat(P.FarFast, Q.FarFast)) { std::snprintf(Buf, sizeof(Buf), "farFast %.2f->%.2f", P.FarFast, Q.FarFast); Add(Buf); }
		if (!SameFloat(P.FarStrong, Q.FarStrong)) { std::snprintf(Buf, sizeof(Buf), "farStrong %.2f->%.2f", P.FarStrong, Q.FarStrong); Add(Buf); }
		if (!SameFloat(P.FarFar, Q.FarFar)) { std::snprintf(Buf, sizeof(Buf), "farFar %.2f->%.2f", P.FarFar, Q.FarFar); Add(Buf); }
		if (P.FarSight != Q.FarSight) Add("farSight");
		if (P.FarSteady != Q.FarSteady) Add("farSteady");
		if (P.Credit != Q.Credit) { std::snprintf(Buf, sizeof(Buf), "credit %d->%d", P.Credit, Q.Credit); Add(Buf); }
		if (P.EveningCoinsW10 != Q.EveningCoinsW10 || P.EveningCoinsW30 != Q.EveningCoinsW30 || P.EveningCoinsHurt != Q.EveningCoinsHurt)
		{
			std::snprintf(Buf, sizeof(Buf), "payW10/W30/hurt %d/%d/%d->%d/%d/%d",
				P.EveningCoinsW10, P.EveningCoinsW30, P.EveningCoinsHurt,
				Q.EveningCoinsW10, Q.EveningCoinsW30, Q.EveningCoinsHurt);
			Add(Buf);
		}
		if (P.FreeUpgrades != Q.FreeUpgrades) { std::snprintf(Buf, sizeof(Buf), "freeUp %d->%d", P.FreeUpgrades, Q.FreeUpgrades); Add(Buf); }
		if (P.TankHeal != Q.TankHeal) { std::snprintf(Buf, sizeof(Buf), "heal %d->%d", P.TankHeal, Q.TankHeal); Add(Buf); }
		if (P.Rescued != Q.Rescued) { std::snprintf(Buf, sizeof(Buf), "rescue %d->%d", P.Rescued, Q.Rescued); Add(Buf); }
		if (P.BountyCoins != Q.BountyCoins) { std::snprintf(Buf, sizeof(Buf), "bounty %d->%d", P.BountyCoins, Q.BountyCoins); Add(Buf); }
		return S.empty() ? "NO CHANGE" : S;
	}

	int CheckCrosspaths()
	{
		std::puts("=== CROSSPATH CHECK (buying side step 1 or 2 on a main-path tier 3 / 6 tower) ===");
		int DeadCount = 0;
		for (int K = 0; K < Kinds; ++K)
		{
			for (int Main = 0; Main < 2; ++Main)
			{
				const int Cross = 1 - Main;
				for (int MainTier : { 3, 6 })
				{
					const Probe P0 = MeasureDirect(K, Main == 0 ? MainTier : 0, Main == 1 ? MainTier : 0);
					const Probe P1 = MeasureDirect(K, Main == 0 ? MainTier : 1, Main == 1 ? MainTier : 1);
					const Probe P2 = MeasureDirect(K, Main == 0 ? MainTier : 2, Main == 1 ? MainTier : 2);
					if (ProbesIdentical(P0, P1))
					{
						++DeadCount;
						std::printf("DEAD CROSSPATH: %-12s %c%d + %c1 (%-16s)  \"%s\"\n",
							Kits[K].Name, Main ? 'B' : 'A', MainTier, Cross ? 'B' : 'A',
							Rungs[K][Cross][0].Name, Rungs[K][Cross][0].Line);
					}
					if (ProbesIdentical(P1, P2))
					{
						++DeadCount;
						std::printf("DEAD CROSSPATH: %-12s %c%d + %c2 (%-16s)  \"%s\"\n",
							Kits[K].Name, Main ? 'B' : 'A', MainTier, Cross ? 'B' : 'A',
							Rungs[K][Cross][1].Name, Rungs[K][Cross][1].Line);
					}
				}
			}
		}
		std::printf("Total dead crosspath cases found: %d\n\n", DeadCount);
		return DeadCount;
	}

	int CheckFindings()
	{
		int Bad = CheckCrosspaths();
		// 1. Decoy A3 hold regression (should not hold LESS than A2)
		const Probe DecA2 = MeasureDirect(Decoy, 2, 0), DecA3 = MeasureDirect(Decoy, 3, 0);
		const bool bDecOk = DecA3.HoldSum >= DecA2.HoldSum - 0.01;
		std::printf("CHECK Decoy A3 hold >= A2: A2=%.2f A3=%.2f -> %s\n", DecA2.HoldSum, DecA3.HoldSum, bDecOk ? "PASS" : "FAIL");
		if (!bDecOk) ++Bad;

		// 2. Norbert B5 Double-decker damage vs Pots and pans (should exceed B4)
		const Probe NorB4 = MeasureDirect(Signpost, 0, 4), NorB5 = MeasureDirect(Signpost, 0, 5);
		const bool bNorOk = NorB5.DealtArmour > NorB4.DealtArmour;
		std::printf("CHECK Norbert B5 armourDmg > B4: B4=%.0f B5=%.0f -> %s\n", NorB4.DealtArmour, NorB5.DealtArmour, bNorOk ? "PASS" : "FAIL");
		if (!bNorOk) ++Bad;

		// 3. Ramp A3 Ring of fire primary target ignition (a lone surfer hit by a burning coconut should burn)
		double AloneBurn = 0;
		{
			Match G; G.Begin(0, 1); G.Tune.Invincible = true; G.Tune.Health = 20.f; G.Coins = 100000;
			const int T = G.Build(Ramp, { 500, 360 });
			for (int I = 0; I < 3; ++I) G.Upgrade(T, 0);
			G.Skip(10); G.Only(Surfer, 1);
			for (int S = 0; S < 400 && G.State == Phase::Running; ++S)
			{
				G.Advance(0.05);
				for (const Unit& U : G.Pack) if (U.Hot > 0) AloneBurn += U.Burn * 0.05;
			}
		}
		const bool bRampOk = AloneBurn > 0.1;
		std::printf("CHECK Ramp A3 ignites lone target: burn=%.1f -> %s\n", AloneBurn, bRampOk ? "PASS" : "FAIL");
		if (!bRampOk) ++Bad;

		std::printf("Findings check: %d failed\n", Bad);
		return Bad;
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "cross") return CheckCrosspaths() ? 1 : 0;
	if (Mode == "check") return CheckFindings() ? 1 : 0;

	const int Seeds = argc > 1 ? std::max(1, std::atoi(argv[1])) : 3;
	CheckCrosspaths();

	// Measure all 15 towers x 2 sides x (0..6) in the Strength lab across 2 maps x Seeds x 4 scenes.
	// Baseline team: Cannon 1-1, Crab 1-1, Zap 1-1 (same as towers.cpp Bars()).
	constexpr int Cols = Steps + 1;
	std::vector<float> Base(NScenes, 0.f);
	std::vector<float> Cell(Kinds * 2 * Cols * NScenes, 0.f);

	const auto Start = [](Match& G, int M, int I, unsigned& D)
	{
		G.Begin(M, 1);
		D = unsigned(100 + I);
		Put(G, Cannon, 1, 1, D);
		Put(G, Crab, 1, 1, D, true);
		Put(G, Zap, 1, 1, D, true);
	};
	const auto Eval = [&](const std::function<void(Match&, unsigned&)>& Add, int Scene)
	{
		float V = 0;
		for (int M : { 0, 4 })
			for (int I = 0; I < Seeds; ++I)
			{
				Match G;
				unsigned D;
				Start(G, M, I, D);
				Add(G, D);
				V += Strength(G, Troubles[Scene], true) / float(2 * Seeds);
			}
		return V;
	};

	Spread(NScenes, [&](int X) { Base[size_t(X)] = Eval([](Match&, unsigned&) {}, X); });
	Spread(int(Cell.size()), [&](int J)
	{
		const int X = J % NScenes;
		const int T = J / NScenes % Cols;
		const int P = J / NScenes / Cols % 2;
		const int K = J / NScenes / Cols / 2;
		if (T == 0 && P) return;
		const bool bNear = (K == Volume || K == Fan || K == Light || K == Bank);
		const float LogVal = Eval([&](Match& G, unsigned& D) { Put(G, K, P ? 0 : T, P ? T : 0, D, bNear); }, X);
		Cell[size_t(J)] = std::pow(2.f, LogVal - Base[size_t(X)]) - 1.f;
	});
	// Copy tier 0 from side 0 to side 1
	for (int K = 0; K < Kinds; ++K)
		for (int X = 0; X < NScenes; ++X)
			Cell[size_t(((K * 2 + 1) * Cols + 0) * NScenes + X)] = Cell[size_t(((K * 2 + 0) * Cols + 0) * NScenes + X)];

	// Also run direct probes for all 15 * 2 * 7 states
	std::vector<Probe> Probes(Kinds * 2 * Cols);
	Spread(int(Probes.size()), [&](int J)
	{
		const int T = J % Cols;
		const int P = J / Cols % 2;
		const int K = J / Cols / 2;
		if (T == 0 && P) return;
		Probes[size_t(J)] = MeasureDirect(K, P ? 0 : T, P ? T : 0);
	});
	for (int K = 0; K < Kinds; ++K)
		Probes[size_t((K * 2 + 1) * Cols + 0)] = Probes[size_t((K * 2 + 0) * Cols + 0)];

	std::printf("=== ALL 180 UPGRADE STEPS (Seeds per map = %d, 2 maps) ===\n", Seeds);
	std::puts("Tower|Side|Step|Name|Price|CumCost|BaseCrowd%|StepCrowd%|BaseStrong%|StepStrong%|BaseArmour%|StepArmour%|BaseAir%|StepAir%|dMean%/100XP|DirectDiff");
	for (int K = 0; K < Kinds; ++K)
	{
		for (int P = 0; P < 2; ++P)
		{
			Match Dummy;
			Dummy.Begin(0, 1);
			Dummy.Coins = 1000000;
			const int Idx = Dummy.Build(K, { 462, 350 });
			int Cum = Kits[K].Cost;
			for (int Step = 1; Step <= Steps; ++Step)
			{
				const Offer O = Dummy.Towers[size_t(Idx)].Next(P);
				Dummy.Upgrade(Idx, P);
				Cum += O.Price;

				auto Val = [&](int T, int X) { return 100.f * std::max(0.f, Cell[size_t(((K * 2 + P) * Cols + T) * NScenes + X)]); };
				const float C0 = Val(Step - 1, 0), C1 = Val(Step, 0);
				const float S0 = Val(Step - 1, 1), S1 = Val(Step, 1);
				const float A0 = Val(Step - 1, 2), A1 = Val(Step, 2);
				const float F0 = Val(Step - 1, 3), F1 = Val(Step, 3);
				const float dMean = ((C1 - C0) + (S1 - S0) + (A1 - A0) + (F1 - F0)) / 4.f;
				const float Per100 = O.Price > 0 ? dMean / (float(O.Price) / 100.f) : 0.f;
				const std::string Diff = DiffSummary(
					Probes[size_t((K * 2 + P) * Cols + (Step - 1))],
					Probes[size_t((K * 2 + P) * Cols + Step)]);

				std::printf("%s|%c|%d|%s|%d|%d|%.0f|%.0f|%.0f|%.0f|%.0f|%.0f|%.0f|%.0f|%.1f|%s\n",
					Kits[K].Name, P ? 'B' : 'A', Step, O.Name, O.Price, Cum,
					C0, C1, S0, S1, A0, A1, F0, F1, Per100, Diff.c_str());
			}
		}
	}
	return 0;
}
