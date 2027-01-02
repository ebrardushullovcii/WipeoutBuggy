// Tests and measures all 54 hero talents (9 heroes x 3 tiers x 2 choices). No Unreal needed.
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/talents.cpp $(bash harness/tide/rules.sh) -o /tmp/talents
// Usage:
//   talents                             unit checks for all 54 talents + API + texts
//   talents rates [games=200] [bot=1] [level=2]   per-talent pick & win-share audit across all 9 heroes
//   talents checksum                    200-game untalented determinism checksum
#include "TideCareer.h"
#include "TideTalents.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <thread>
#include <vector>

using namespace Tide;

namespace
{
	int Failed = 0;
	void Want(bool Ok, const std::string& What)
	{
		if (!Ok) { ++Failed; std::printf("FAILED: %s\n", What.c_str()); }
	}

	uint64_t Mix(uint64_t H, uint64_t V)
	{
		H ^= V;
		H *= 1099511628211ull;
		return H;
	}

	// Minimal deterministic setup with a hired hero at a given level and optional road wave.
	Match MakeHeroMatch(int Hero, int Level, Point Pos = { 500.f, 360.f })
	{
		Match G;
		G.Begin(0, 1, 0, 100);
		G.Coins = 5000;
		G.Hire(Hero, Pos);
		Structure& H = G.Towers.back();
		H.Level = Level;
		if (Hero == 8) H.Role = 0;
		return G;
	}

	Unit MakeUnit(const Match& G, int Type, float Along, float Health = 400.f, float Armour = 0.f)
	{
		Unit U;
		U.Id = unsigned(G.Pack.size() + 1);
		U.Type = Type;
		U.Way = 0;
		U.Along = Along;
		U.Far = Along;
		U.Ashore = true;
		U.Floats = false;
		U.Pos = G.Roads[0].At(Along);
		U.Health = U.Max = Health;
		U.Armour = Armour;
		U.Shown = 1.e6f;
		return U;
	}

	void CheckTableAndTexts()
	{
		const char* BadSpellings[] = { "armor", "color", "neighbor", "meter", "plow", "harbor" };
		for (int H = 0; H < Heroes; ++H)
		{
			for (int Tier = 0; Tier < TalentTiers; ++Tier)
			{
				for (int C = 0; C < TalentChoices; ++C)
				{
					const TalentInfo& Info = TalentOf(H, Tier, C);
					const std::string Tag = std::string(Cast[H].Name) + " L" + std::to_string(TalentLevels[Tier]) + "-" + std::to_string(C);
					Want(Info.Name && Info.Name[0] != '\0', Tag + " non-empty Name");
					Want(Info.Art && Info.Art[0] != '\0', Tag + " non-empty Art");
					Want(Info.Line && Info.Line[0] != '\0', Tag + " non-empty Line");
					Want(std::strlen(Info.Name) <= 22, Tag + " Name length <= 22");
					Want(std::strlen(Info.Line) <= 68, Tag + " Line length <= 68");
					std::string Lower = std::string(Info.Name) + " " + Info.Line;
					for (char& Ch : Lower) if (Ch >= 'A' && Ch <= 'Z') Ch = char(Ch - 'A' + 'a');
					for (const char* Bad : BadSpellings)
						Want(Lower.find(Bad) == std::string::npos, Tag + " British spelling (found " + Bad + ")");
				}
			}
		}
		Want(TalentOf(-1, 0, 0).Name[0] == '\0', "out-of-bounds TalentOf returns empty");
		Want(TalentOf(0, 3, 0).Name[0] == '\0', "out-of-bounds tier TalentOf returns empty");
	}

	void CheckApiAndValidation()
	{
		Match G;
		G.Begin(0, 1, 0, 42);
		Want(G.TalentWaiting() == -1, "no hero -> TalentWaiting == -1");
		Want(!G.PickTalent(0, 0), "no hero -> PickTalent fails");
		G.Hire(0, G.Door());
		Want(G.TalentWaiting() == -1, "level 1 -> TalentWaiting == -1");
		Want(!G.PickTalent(0, 0), "level 1 -> PickTalent fails");
		G.Towers.back().Level = 3;
		Want(G.TalentWaiting() == 0, "level 3 -> TalentWaiting == 0");
		Want(!G.PickTalent(0, -1), "negative choice rejected");
		Want(!G.PickTalent(0, 2), "out-of-range choice rejected");
		Want(!G.PickTalent(1, 0), "tier 1 rejected at level 3");
		Want(G.PickTalent(0, 1), "tier 0 choice 1 accepted at level 3");
		Want(G.HasTalent(0, 1) && !G.HasTalent(0, 0) && G.TalentChoice(0) == 1, "HasTalent/TalentChoice reflects pick");
		Want(!G.PickTalent(0, 0), "re-picking tier 0 rejected");
		Want(G.TalentWaiting() == -1, "after tier 0 at level 3 -> TalentWaiting == -1");
		G.Towers.back().Level = 9;
		Want(G.TalentWaiting() == 1, "level 9 with tier 1 open -> TalentWaiting == 1");
		Want(G.PickTalent(1, 0), "tier 1 accepted at level 9");
		Want(G.TalentWaiting() == 2, "level 9 with tier 2 open -> TalentWaiting == 2");
		Want(G.PickTalent(2, 1), "tier 2 accepted at level 9");
		Want(G.TalentWaiting() == -1, "all 3 picked -> TalentWaiting == -1");
		G.State = Phase::Won;
		Want(G.TalentWaiting() == -1, "finished game -> TalentWaiting == -1");
	}

	// Verify every single one of the 54 talents visibly changes simulation behavior vs untalented.
	void CheckAll54Effects()
	{
		auto MidRoad = [](const Match& G, float Along) { return G.Roads[0].At(Along); };

		// --- 0: Nana Nitro ---
		{
			// 0-0 Heavy shopping: ramming stuns nearby surfer
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(0, 3, MidRoad(MakeHeroMatch(0, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 0), "Nana 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 500.f));
				Unit U1 = MakeUnit(G, Surfer, 350.f, 500.f); U1.Lane = 60.f; U1.Pos = G.Roads[0].At(350.f) + G.Roads[0].Side(350.f) * 60.f;
				G.Pack.push_back(U1);
				G.Go(MidRoad(G, 480.f));
				for (int I = 0; I < 25; ++I) G.Advance(1.0 / 30.0);
				return G.Pack.size() >= 2 ? G.Pack[1].Held : 0.f;
			};
			Want(Run(true) > Run(false) + .1f, "Nana L3-0 Heavy shopping stuns nearby surfer on ram");
		}
		{
			// 0-1 Front porch: parked guards nearby tower (Steady) & boosts vs Large/Boss
			Match G = MakeHeroMatch(0, 3, { 462.f, 350.f });
			Want(G.Build(Cannon, { 540.f, 350.f }) >= 0, "Nana 0-1 cannon");
			Want(G.PickTalent(0, 1), "Nana 0-1 pick");
			Want(G.Towers[0].Steady, "Nana L3-1 Front porch grants Steady to nearby tower");
		}
		{
			// 0-2 Brick inside: 4th swing cracks armour & shoves harder
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(0, 6, MidRoad(MakeHeroMatch(0, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Nana 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 3;
				G.Pack.push_back(MakeUnit(G, Pans, 360.f, 2000.f, 20.f));
				G.Advance(0.05);
				return G.Pack[0].Armour;
			};
			Want(Run(true) < Run(false) - 5.f, "Nana L6-0 Brick inside cracks armour on 4th shot");
		}
		{
			// 0-3 Spare handbag: flings second bag at surfer closest to tank within 1.45x reach
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(0, 6, MidRoad(MakeHeroMatch(0, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Nana 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Pack.push_back(MakeUnit(G, Surfer, 630.f, 1000.f)); // near 1.3x reach, further along road
				G.Advance(0.05);
				return G.Pack[1].Health;
			};
			Want(Run(true) < Run(false) - 1.f, "Nana L6-1 Spare handbag hits surfer closest to tank");
		}
		{
			// 0-4 Tea break: Full throttle wakes & unpacks towers and trims Ready
			Match G0 = MakeHeroMatch(0, 9, { 462.f, 350.f });
			Match G1 = MakeHeroMatch(0, 9, { 462.f, 350.f });
			G0.Build(Cannon, { 620.f, 350.f }); G1.Build(Cannon, { 620.f, 350.f });
			G0.Towers[0].Asleep = 5.f; G0.Towers[0].bPacked = true;
			G1.Towers[0].Asleep = 5.f; G1.Towers[0].bPacked = true;
			Want(G1.PickTalent(2, 0), "Nana 2-0 pick");
			G0.State = G1.State = Phase::Running;
			G0.Use(G0.Hired(), 0); G1.Use(G1.Hired(), 0);
			Want(G1.Towers[0].Asleep == 0.f && !G1.Towers[0].bPacked && G1.Towers.back().Ready < G0.Towers.back().Ready,
				"Nana L9-0 Tea break wakes/unpacks towers and trims Ready");
		}
		{
			// 0-5 Clear the aisle: What's in that bag? fills Fuel and sets speed surge
			Match G = MakeHeroMatch(0, 9, { 462.f, 350.f });
			G.Towers.back().Fuel = 0.f;
			Want(G.PickTalent(2, 1), "Nana 2-1 pick");
			G.State = Phase::Running;
			G.Use(G.Hired(), 1);
			Want(G.Towers.back().Fuel >= .99f && G.Towers.back().TalentClock > 5.f, "Nana L9-1 Clear the aisle fills boost and starts surge");
		}

		// --- 1: DJ Coconut ---
		{
			// 1-0 Sound system: opening crate stuns/weakens nearby surfers
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(1, 3, MidRoad(MakeHeroMatch(1, 3), 360.f));
				if (bPick) Want(G.PickTalent(0, 0), "DJ 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 420.f, 500.f));
				G.Parcels.push_back({ G.Towers.back().Pos, Treat::Coins, 2.f, 30.f });
				G.Advance(0.05);
				return G.Pack[0].Held;
			};
			Want(Run(true) > Run(false) + 1.f, "DJ L3-0 Sound system stuns nearby surfers on crate open");
		}
		{
			// 1-1 Request line: parked grants Sight & Far to nearby tower
			Match G = MakeHeroMatch(1, 3, { 462.f, 350.f });
			Want(G.Build(Cannon, { 560.f, 350.f }) >= 0, "DJ 0-1 cannon");
			const float BaseFar = G.Towers[0].Far;
			Want(G.PickTalent(0, 1), "DJ 0-1 pick");
			Want(G.Towers[0].Sight && G.Towers[0].Far > BaseFar, "DJ L3-1 Request line grants sight and reach");
		}
		{
			// 1-2 Double bass: coconut bounces to second surfer & chills
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(1, 6, MidRoad(MakeHeroMatch(1, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "DJ 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Pack.push_back(MakeUnit(G, Surfer, 435.f, 1000.f)); // Aim::First targets Pack[1], bounces to Pack[0]
				G.Advance(0.05);
				return G.Pack[0].Slow;
			};
			Want(Run(true) > Run(false) + .5f, "DJ L6-0 Double bass bounces and chills second surfer");
		}
		{
			// 1-3 Syncopation: ramming hurries nearby towers
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(1, 6, MidRoad(MakeHeroMatch(1, 6), 280.f));
				G.Build(Cannon, MidRoad(G, 360.f) + Point{ 0.f, 105.f });
				if (bPick) Want(G.PickTalent(1, 1), "DJ 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Go(MidRoad(G, 450.f));
				for (int I = 0; I < 25; ++I) G.Advance(1.0 / 30.0);
				return G.Towers[0].Hurry;
			};
			Want(Run(true) > Run(false) + .5f, "DJ L6-1 Syncopation hurries nearby towers on ram");
		}
		{
			// 1-4 Crowd surf: Drop the beat pops rings and shoves back
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(1, 9, MidRoad(MakeHeroMatch(1, 9), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(2, 0), "DJ 2-0 pick");
				G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
				Unit U = MakeUnit(G, Surfer, 360.f, 500.f); U.Floats = true;
				G.Pack.push_back(U);
				G.Use(G.Hired(), 0);
				return std::pair<bool, float>{ G.Pack[0].Floats, G.Pack[0].Along };
			};
			const auto A = Run(false), B = Run(true);
			Want(!B.first && A.first && B.second < A.second - 40.f, "DJ L9-0 Crowd surf pops swim rings and pushes back");
		}
		{
			// 1-5 Afterparty: Encore adds Backwash charge and trims cooldown
			Match G0 = MakeHeroMatch(1, 9), G1 = MakeHeroMatch(1, 9);
			Want(G1.PickTalent(2, 1), "DJ 2-1 pick");
			G0.State = G1.State = Phase::Running;
			G0.Use(G0.Hired(), 1); G1.Use(G1.Hired(), 1);
			Want(G1.Charge > G0.Charge && G1.Towers.back().Again < G0.Towers.back().Again, "DJ L9-1 Afterparty adds Backwash charge and trims wait");
		}

		// --- 2: Captain Crumbs ---
		{
			// 2-0 Gull courier: opens crates a little beyond his reach
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(2, 3, { 500.f, 400.f });
				if (bPick) Want(G.PickTalent(0, 0), "Crumbs 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Parcels.push_back({ { 680.f, 400.f }, Treat::Coins, 2.f, 30.f }); // 180px away (> 74px, < Reach*1.3)
				G.Advance(0.05);
				return G.Book.Crates;
			};
			Want(Run(true) == 1 && Run(false) == 0, "Crumbs L3-0 Gull courier opens distant crate");
		}
		{
			// 2-1 Breadcrumb trail: rammed surfer weakens, and every second one gets +1 XP purse
			auto Run = [&](bool bPick, unsigned Id = 2) {
				Match G = MakeHeroMatch(2, 3, MidRoad(MakeHeroMatch(2, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 1), "Crumbs 0-1 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 1000.f)); G.Pack.back().Id = Id;
				G.Go(MidRoad(G, 450.f));
				for (int I = 0; I < 25; ++I) G.Advance(1.0 / 30.0);
				return std::pair<float, int>{ G.Pack[0].Weak, G.Pack[0].Purse };
			};
			const auto A = Run(false), B = Run(true), C = Run(true, 3);
			Want(B.first > A.first + 1.f && B.second > A.second, "Crumbs L3-1 Breadcrumb trail weakens and marks +1 XP");
			Want(C.first > A.first + 1.f && C.second == A.second, "Crumbs L3-1 only every second one pays");
		}
		{
			// 2-2 Swoop and steal: pecks pop swim rings and chip armour
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(2, 6, MidRoad(MakeHeroMatch(2, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Crumbs 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				Unit U = MakeUnit(G, Pans, 360.f, 1000.f, 15.f); U.Floats = true;
				G.Pack.push_back(U);
				G.Advance(0.05);
				return std::pair<bool, float>{ G.Pack[0].Floats, G.Pack[0].Armour };
			};
			const auto A = Run(false), B = Run(true);
			Want(!B.first && A.first && B.second < A.second - 1.f, "Crumbs L6-0 Swoop and steal pops rings and chips armour");
		}
		{
			// 2-3 Flock call: pecks up to 5 targets
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(2, 6, MidRoad(MakeHeroMatch(2, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Crumbs 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				for (int I = 0; I < 5; ++I) G.Pack.push_back(MakeUnit(G, Surfer, 320.f + float(I) * 20.f, 1000.f));
				G.Advance(0.05);
				return G.Pack[0].Health; // Aim::First hits Pack[4],3,2 first; Pack[1],0 are 4th/5th
			};
			Want(Run(true) < Run(false) - 1.f, "Crumbs L6-1 Flock call hits 5th target");
		}
		{
			// 2-4 All you can eat: Snack time drops a crate and speeds up gull pecks
			Match G0 = MakeHeroMatch(2, 9), G1 = MakeHeroMatch(2, 9);
			Want(G1.PickTalent(2, 0), "Crumbs 2-0 pick");
			G0.State = G1.State = Phase::Running;
			G0.Use(G0.Hired(), 0); G1.Use(G1.Hired(), 0);
			Want(G1.Parcels.size() > G0.Parcels.size() && G1.Towers.back().Fast > G0.Towers.back().Fast, "Crumbs L9-0 All you can eat drops crate and boosts speed");
		}
		{
			// 2-5 Harbour raid: Seagull swarm soaks & drives flyers back
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(2, 9);
				if (bPick) Want(G.PickTalent(2, 1), "Crumbs 2-1 pick");
				G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Kite, 500.f, 1000.f));
				G.Use(G.Hired(), 1);
				return std::pair<float, float>{ G.Pack[0].Wet, G.Pack[0].Along };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first > A.first + 3.f && B.second < A.second - 50.f, "Crumbs L9-1 Harbour raid soaks and pushes flyers back");
		}

		// --- 3: Professor Puddle ---
		{
			// 3-0 Splash zone: driving soaks and chills nearby road
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 3, MidRoad(MakeHeroMatch(3, 3), 480.f));
				if (bPick) Want(G.PickTalent(0, 0), "Puddle 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Go(MidRoad(G, 240.f));
				for (int I = 0; I < 12; ++I) G.Advance(1.0 / 30.0);
				return G.Pack[0].Wet;
			};
			Want(Run(true) > Run(false) + 2.f, "Puddle L3-0 Splash zone soaks surfers while driving");
		}
		{
			// 3-1 Lab assistant: parked, nearby towers soak surfers they hit
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 3, { 540.f, 350.f });
				Want(G.Build(Zap, { 462.f, 350.f }) >= 0, "Puddle 0-1 zap");
				if (bPick) Want(G.PickTalent(0, 1), "Puddle 0-1 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f; // only Zap fires (does not normally soak)
				float BestS = 300.f, BestD = 1e9f;
				for (float S = 140.f; S < G.Roads[0].Length - 40.f; S += 10.f)
					if (const float D = Distance(G.Towers[0].Pos, G.Roads[0].At(S)); D < BestD) { BestD = D; BestS = S; }
				G.Pack.push_back(MakeUnit(G, Surfer, BestS, 1000.f));
				G.Advance(0.2);
				return G.Pack[0].Wet;
			};
			Want(Run(true) > Run(false) + 1.f, "Puddle L3-1 Lab assistant makes nearby towers soak");
		}
		{
			// 3-2 Double suds: every second bubble bursts twice & holds crowd
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 6, MidRoad(MakeHeroMatch(3, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Puddle 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 1;
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f)); // inside 115px second burst, outside 80px first
				G.Pack.push_back(MakeUnit(G, Surfer, 455.f, 1000.f)); // Aim::First targets Pack[1]
				G.Advance(0.05);
				return G.Pack[0].Held;
			};
			Want(Run(true) > Run(false) + .2f, "Puddle L6-0 Double suds bursts twice and holds crowd");
		}
		{
			// 3-3 Acid rain: bubbles strip armour and weaken
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 6, MidRoad(MakeHeroMatch(3, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Puddle 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Pans, 360.f, 1000.f, 15.f));
				G.Advance(0.05);
				return std::pair<float, float>{ G.Pack[0].Armour, G.Pack[0].Weak };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first < A.first - 1.f && B.second > A.second + 1.f, "Puddle L6-1 Acid rain strips armour and weakens");
		}
		{
			// 3-4 Pop and splash: Bubble trouble bursts around trapped surfers
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 9);
				if (bPick) Want(G.PickTalent(2, 0), "Puddle 2-0 pick");
				G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Pack.push_back(MakeUnit(G, Surfer, 400.f, 1000.f));
				G.Use(G.Hired(), 0);
				return G.Pack[0].Health + G.Pack[1].Health;
			};
			Want(Run(true) < Run(false) - 10.f, "Puddle L9-0 Pop and splash deals splash damage");
		}
		{
			// 3-5 Extra credit: Pop quiz charges Backwash and shoves back
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(3, 9);
				if (bPick) Want(G.PickTalent(2, 1), "Puddle 2-1 pick");
				G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 500.f, 1000.f));
				G.Use(G.Hired(), 1);
				return std::pair<int, float>{ G.Charge, G.Pack[0].Along };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first > A.first && B.second < A.second - 40.f, "Puddle L9-1 Extra credit charges Backwash and shoves road");
		}

		// --- 4: Pinchy ---
		{
			// 4-0 Sideways scuttle: drives faster, rams pierce armour and increment Shots
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(4, 3, MidRoad(MakeHeroMatch(4, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 0), "Pinchy 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 1000.f, 40.f));
				G.Go(MidRoad(G, 480.f));
				for (int I = 0; I < 25; ++I) G.Advance(1.0 / 30.0);
				return std::pair<int, float>{ G.Towers.back().Shots, G.Pack[0].Health };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first > A.first && B.second < A.second - 10.f,
				"Pinchy L3-0 Sideways scuttle charges pinches and pierces armour");
		}
		{
			// 4-1 Ambush claw: parked, 4th pinch is big
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(4, 3, MidRoad(MakeHeroMatch(4, 3), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(0, 1), "Pinchy 0-1 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Shots = 3;
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 2000.f));
				G.Advance(0.05);
				return G.Pack[0].Health;
			};
			Want(Run(true) < Run(false) - 20.f, "Pinchy L3-1 Ambush claw triggers big pinch on 4th shot");
		}
		{
			// 4-2 Clean clip: finishes non-boss under 25% HP on big pinch
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(4, 6, MidRoad(MakeHeroMatch(4, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Pinchy 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 5;
				Unit U = MakeUnit(G, Surfer, 360.f, 5000.f); U.Health = 800.f; // 16% HP
				G.Pack.push_back(U);
				G.Advance(0.05);
				return G.Pack.empty() || G.Pack[0].Health <= 0.f;
			};
			Want(Run(true) && !Run(false), "Pinchy L6-0 Clean clip executes low-HP surfer on big pinch");
		}
		{
			// 4-3 Two claws: pinches second surfer and chips armour
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(4, 6, MidRoad(MakeHeroMatch(4, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Pinchy 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 370.f, 1000.f));
				G.Pack.push_back(MakeUnit(G, Pans, 340.f, 1000.f, 10.f));
				G.Advance(0.05);
				return G.Pack[1].Health;
			};
			Want(Run(true) < Run(false) - 5.f, "Pinchy L6-1 Two claws pinches second surfer");
		}
		{
			// 4-4 Boss cracker: Big pinch breaks boss wind-up and leaves dazed
			Match G = MakeHeroMatch(4, 9);
			Want(G.PickTalent(2, 0), "Pinchy 2-0 pick");
			G.State = Phase::Running; G.Wave = 20; G.Sent = G.Total();
			Unit B = MakeUnit(G, Van, 400.f, 5000.f); B.Plan = Doors; B.Wind = 2.f; B.Grit = 500.f;
			G.Pack.push_back(B);
			G.Use(G.Hired(), 0);
			Want(G.Pack[0].Plan == 0 && G.Pack[0].Soft > 2.f, "Pinchy L9-0 Boss cracker breaks boss wind-up");
		}
		{
			// 4-5 Pinch parade: Snip snap splashes onto neighbours
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(4, 9);
				if (bPick) Want(G.PickTalent(2, 1), "Pinchy 2-1 pick");
				G.State = Phase::Running; G.Wave = 20; G.Sent = G.Total();
				for (int I = 0; I < 6; ++I) G.Pack.push_back(MakeUnit(G, Surfer, 350.f + float(I) * 15.f, 2000.f));
				G.Use(G.Hired(), 1);
				float Sum = 0; for (const Unit& U : G.Pack) Sum += U.Health;
				return Sum;
			};
			Want(Run(true) < Run(false) - 50.f, "Pinchy L9-1 Pinch parade splashes onto neighbours");
		}

		// --- 5: Brrnard ---
		{
			// 5-0 Snowplough: ramming freezes solid and marks brittle
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(5, 3, MidRoad(MakeHeroMatch(5, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 0), "Brrnard 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 1000.f));
				G.Go(MidRoad(G, 460.f));
				for (int I = 0; I < 25; ++I) G.Advance(1.0 / 30.0);
				return G.Pack[0].Iced;
			};
			Want(Run(true) >= 1 && Run(false) == 0, "Brrnard L3-0 Snowplough freezes & marks brittle on ram");
		}
		{
			// 5-1 Cool head: parked, nearby towers hit slowed/frozen surfers harder
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(5, 3, { 462.f, 350.f });
				G.Build(Cannon, { 540.f, 350.f });
				if (bPick) Want(G.PickTalent(0, 1), "Brrnard 0-1 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				Unit U = MakeUnit(G, Surfer, 420.f, 1000.f); U.Slow = 5.f; U.SlowBy = .3f;
				G.Pack.push_back(U);
				G.Advance(0.1);
				return G.Pack[0].Health;
			};
			Want(Run(true) < Run(false) - 1.f, "Brrnard L3-1 Cool head amps nearby towers vs slowed surfers");
		}
		{
			// 5-2 Deep freeze: every 3rd breath freezes front surfer solid
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(5, 6, MidRoad(MakeHeroMatch(5, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Brrnard 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 2;
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Advance(0.05);
				return G.Pack[0].Iced;
			};
			Want(Run(true) >= 1 && Run(false) == 0, "Brrnard L6-0 Deep freeze freezes front surfer on 3rd breath");
		}
		{
			// 5-3 Frostbite: strips armour and weakens chilled crowd
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(5, 6, MidRoad(MakeHeroMatch(5, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Brrnard 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Pans, 360.f, 1000.f, 12.f));
				G.Advance(0.05);
				return std::pair<float, float>{ G.Pack[0].Armour, G.Pack[0].Weak };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first < A.first - .5f && B.second > A.second + 1.f, "Brrnard L6-1 Frostbite strips armour and weakens");
		}
		{
			// 5-4 Shatter snap: Cold snap sets Iced = 2
			Match G = MakeHeroMatch(5, 9, MidRoad(MakeHeroMatch(5, 9), 360.f) + Point{ 0.f, 90.f });
			Want(G.PickTalent(2, 0), "Brrnard 2-0 pick");
			G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
			G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
			G.Use(G.Hired(), 0);
			Want(G.Pack[0].Iced == 2, "Brrnard L9-0 Shatter snap sets Iced=2");
		}
		{
			// 5-5 Snowball fight: tougher and more snowmen
			Match G0 = MakeHeroMatch(5, 9), G1 = MakeHeroMatch(5, 9);
			Want(G1.PickTalent(2, 1), "Brrnard 2-1 pick");
			G0.State = G1.State = Phase::Running;
			G0.Use(G0.Hired(), 1); G1.Use(G1.Hired(), 1);
			Want(G1.Things.size() > G0.Things.size() && G1.Things[0].Uses > G0.Things[0].Uses, "Brrnard L9-1 Snowball fight lays tougher and extra snowmen");
		}

		// --- 6: Scaredy Crow ---
		{
			// 6-0 Scarecrow sprint: ramming pops rings and shoves nearby surfers
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(6, 3, MidRoad(MakeHeroMatch(6, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 0), "Scaredy 0-0 pick");
				G.Tune.Slips = .9f;
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 1000.f));
				Unit U2 = MakeUnit(G, Surfer, 395.f, 1000.f); U2.Floats = true;
				G.Pack.push_back(U2);
				G.Go(MidRoad(G, 480.f));
				for (int I = 0; I < 25 && G.Pack[0].Hit <= 0.f; ++I) G.Advance(1.0 / 30.0);
				return G.Pack[1].Floats;
			};
			Want(!Run(true) && Run(false), "Scaredy L3-0 Scarecrow sprint pops nearby swim rings on ram");
		}
		{
			// 6-1 Lookout post: parked grants Sight to nearby towers and hero Far
			Match G = MakeHeroMatch(6, 3, { 462.f, 350.f });
			Want(G.Build(Cannon, { 560.f, 350.f }) >= 0, "Scaredy 0-1 cannon");
			Want(G.PickTalent(0, 1), "Scaredy 0-1 pick");
			Want(G.Towers[0].Sight && G.Towers.back().Sight && G.Towers.back().Far > 1.05f, "Scaredy L3-1 Lookout post grants sight and reach");
		}
		{
			// 6-2 Jump scare: strips armour, weakens, 3rd shot holds
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(6, 6, MidRoad(MakeHeroMatch(6, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Scaredy 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 2;
				G.Pack.push_back(MakeUnit(G, Pans, 360.f, 1000.f, 12.f));
				G.Advance(0.05);
				return std::pair<float, float>{ G.Pack[0].Armour, G.Pack[0].Held };
			};
			const auto A = Run(false), B = Run(true);
			Want(B.first < A.first - 1.f && B.second > A.second + .4f, "Scaredy L6-0 Jump scare strips armour and holds on 3rd shot");
		}
		{
			// 6-3 Crow flock: grounds flyers & reaches further
			Match G = MakeHeroMatch(6, 6, MidRoad(MakeHeroMatch(6, 6), 360.f) + Point{ 0.f, 90.f });
			Want(G.PickTalent(1, 1), "Scaredy 1-1 pick");
			Want(G.Towers.back().Far > 1.1f, "Scaredy L6-1 Crow flock increases reach");
			G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
			G.Pack.push_back(MakeUnit(G, Kite, 360.f, 1000.f));
			G.Advance(0.05);
			Want(G.Pack[0].Low > 2.f, "Scaredy L6-1 Crow flock grounds flyers");
		}
		{
			// 6-4 Double take: Boo! breaks boss wind-up and trims Ready
			Match G0 = MakeHeroMatch(6, 9, MidRoad(MakeHeroMatch(6, 9), 360.f) + Point{ 0.f, 90.f });
			Match G1 = MakeHeroMatch(6, 9, MidRoad(MakeHeroMatch(6, 9), 360.f) + Point{ 0.f, 90.f });
			Want(G1.PickTalent(2, 0), "Scaredy 2-0 pick");
			G0.State = G1.State = Phase::Running;
			Unit B = MakeUnit(G0, Van, 360.f, 5000.f); B.Plan = Doors; B.Wind = 2.f; B.Grit = 500.f;
			G0.Pack.push_back(B); G1.Pack.push_back(B);
			G0.Use(G0.Hired(), 0); G1.Use(G1.Hired(), 0);
			Want(G1.Pack[0].Plan == 0 && G0.Pack[0].Plan != 0 && G1.Towers.back().Ready < G0.Towers.back().Ready,
				"Scaredy L9-0 Double take breaks boss move and trims Ready");
		}
		{
			// 6-5 Ghost story: Haunted beach chills and weakens everyone
			Match G = MakeHeroMatch(6, 9);
			Want(G.PickTalent(2, 1), "Scaredy 2-1 pick");
			G.State = Phase::Running; G.Wave = 15; G.Sent = G.Total();
			G.Pack.push_back(MakeUnit(G, Surfer, 400.f, 1000.f));
			G.Use(G.Hired(), 1);
			Want(G.Pack[0].Slow > 5.f && G.Pack[0].Weak > 5.f, "Scaredy L9-1 Ghost story chills and weakens");
		}

		// --- 7: Auntie Gravity ---
		{
			// 7-0 Orbit drive: driving grounds flyers nearby
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(7, 3, MidRoad(MakeHeroMatch(7, 3), 260.f));
				if (bPick) Want(G.PickTalent(0, 0), "Auntie 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Kite, 360.f, 1000.f));
				G.Go(MidRoad(G, 480.f));
				for (int I = 0; I < 12; ++I) G.Advance(1.0 / 30.0);
				return G.Pack[0].Low;
			};
			Want(Run(true) > Run(false) + 1.f, "Auntie L3-0 Orbit drive grounds flyers while driving");
		}
		{
			// 7-1 Heavy aura: parked, nearby towers hit flyers harder & chill large
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(7, 3, { 462.f, 350.f });
				G.Build(Zap, { 540.f, 350.f });
				if (bPick) Want(G.PickTalent(0, 1), "Auntie 0-1 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Towers.back().Wait = 99.f;
				G.Pack.push_back(MakeUnit(G, Kite, 420.f, 1000.f));
				G.Advance(0.1);
				return G.Pack[0].Health;
			};
			Want(Run(true) < Run(false) - 1.f, "Auntie L3-1 Heavy aura boosts nearby tower damage vs flyers");
		}
		{
			// 7-2 Falling apples: extra slam on flyers/large/bosses
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(7, 6, MidRoad(MakeHeroMatch(7, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Auntie 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Van, 360.f, 3000.f));
				G.Advance(0.05);
				return G.Pack[0].Health;
			};
			Want(Run(true) < Run(false) - 5.f, "Auntie L6-0 Falling apples slams bosses/large surfers");
		}
		{
			// 7-3 Static cling: shock arcs onto 3 nearby surfers beyond 75px
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(7, 6, MidRoad(MakeHeroMatch(7, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 1), "Auntie 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f)); // ~110px from Pack[1]: outside 75px, inside 145px arc
				G.Pack.push_back(MakeUnit(G, Surfer, 470.f, 1000.f)); // Aim::First targets Pack[1]
				G.Advance(0.05);
				return G.Pack[0].Health;
			};
			Want(Run(true) < Run(false) - 5.f, "Auntie L6-1 Static cling arcs shock to nearby surfers");
		}
		{
			// 7-4 Lead boots: Heavy feet holds surfers and trims Ready
			Match G0 = MakeHeroMatch(7, 9), G1 = MakeHeroMatch(7, 9);
			Want(G1.PickTalent(2, 0), "Auntie 2-0 pick");
			G0.State = G1.State = Phase::Running;
			G0.Pack.push_back(MakeUnit(G0, Surfer, 400.f, 1000.f));
			G1.Pack.push_back(MakeUnit(G1, Surfer, 400.f, 1000.f));
			G0.Use(G0.Hired(), 0); G1.Use(G1.Hired(), 0);
			Want(G1.Pack[0].Held > G0.Pack[0].Held + 1.f && G1.Towers.back().Ready < G0.Towers.back().Ready,
				"Auntie L9-0 Lead boots holds surfers and trims Ready");
		}
		{
			// 7-5 Hard landing: Zero gravity halves armour & breaks boss stunts
			Match G0 = MakeHeroMatch(7, 9), G1 = MakeHeroMatch(7, 9);
			Want(G1.PickTalent(2, 1), "Auntie 2-1 pick");
			G0.State = G1.State = Phase::Running;
			Unit B = MakeUnit(G0, Van, 400.f, 5000.f, 20.f); B.Plan = Doors; B.Wind = 2.f; B.Grit = 500.f;
			G0.Pack.push_back(B); G1.Pack.push_back(B);
			G0.Use(G0.Hired(), 1); G1.Use(G1.Hired(), 1);
			Want(G1.Pack[0].Armour < G0.Pack[0].Armour - 5.f && G1.Pack[0].Plan == 0 && G1.Pack[0].Health < G0.Pack[0].Health - 10.f,
				"Auntie L9-1 Hard landing halves armour, breaks stunt and hits bosses harder");
		}

		// --- 8: Kevin the intern ---
		{
			// 8-0 Coffee run: every crate pays bonus XP
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(8, 3, { 500.f, 400.f });
				if (bPick) Want(G.PickTalent(0, 0), "Kevin 0-0 pick");
				G.State = Phase::Running; G.Wave = 8; G.Sent = G.Total();
				G.Parcels.push_back({ G.Towers.back().Pos, Treat::Hurry, 2.f, 30.f });
				const int Before = G.Coins;
				G.Advance(0.05);
				return G.Coins - Before;
			};
			Want(Run(true) > Run(false) + 15, "Kevin L3-0 Coffee run pays bonus XP on crate");
		}
		{
			// 8-1 Shadowing: parked beside Light tower, copies sight & boosts it
			Match G = MakeHeroMatch(8, 3, { 462.f, 350.f });
			Want(G.Build(Light, { 540.f, 350.f }) >= 0, "Kevin 0-1 light");
			const float BaseStrong = G.Towers[0].Strong;
			Want(G.PickTalent(0, 1), "Kevin 0-1 pick");
			Want(G.Towers.back().Sight && G.Towers.back().Fast > 1.1f && G.Towers[0].Strong > BaseStrong,
				"Kevin L3-1 Shadowing copies sight and buffs closest tower");
		}
		{
			// 8-2 Borrowed notes: every 5th shot adds a borrowed hero trick
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(8, 6, MidRoad(MakeHeroMatch(8, 6), 360.f) + Point{ 0.f, 90.f });
				if (bPick) Want(G.PickTalent(1, 0), "Kevin 1-0 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Towers.back().Shots = 4;
				G.Pack.push_back(MakeUnit(G, Surfer, 360.f, 1000.f));
				G.Advance(0.05);
				return G.Pack[0].Weak; // Borrow = (0 + 1) % 8 = 1 (DJ Coconut weakens!)
			};
			Want(Run(true) > Run(false) + 1.f, "Kevin L6-0 Borrowed notes triggers borrowed hero trick on 5th shot");
		}
		{
			// 8-3 Read the manual: ramming teaches Kevin faster and driving cleanly shakes off hitchhikers
			auto Run = [&](bool bPick) {
				Match G = MakeHeroMatch(8, 6, MidRoad(MakeHeroMatch(8, 6), 260.f));
				if (bPick) Want(G.PickTalent(1, 1), "Kevin 1-1 pick");
				G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
				G.Pack.push_back(MakeUnit(G, Surfer, 350.f, 1000.f));
				G.Go(MidRoad(G, 460.f));
				for (int I = 0; I < 20; ++I) G.Advance(1.0 / 30.0);
				return G.Towers.back().Learned;
			};
			Want(Run(true) > Run(false), "Kevin L6-1 Read the manual grants extra XP on ram");
			Match G = MakeHeroMatch(8, 6, MidRoad(MakeHeroMatch(8, 6), 260.f));
			Want(G.PickTalent(1, 1), "Kevin 1-1 hitcher pick");
			G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
			G.Towers.back().Wait = 99.f;
			Unit H = MakeUnit(G, Hitcher, 260.f, 1000.f); H.Rides = .1f; G.Towers.back().Riding = 1;
			G.Pack.push_back(H);
			G.Go(MidRoad(G, 620.f));
			for (int I = 0; I < 24; ++I) G.Advance(1.0 / 30.0);
			Want(G.Towers.back().Riding == 0 && G.Pack[0].Rides < 0.f, "Kevin L6-1 Read the manual throws hitchhiker off with cooldown");
		}
		{
			// 8-4 Temp cover: using Slot 0 shaves 25% off Slot 1 wait
			Match G = MakeHeroMatch(8, 9);
			Want(G.PickTalent(2, 0), "Kevin 2-0 pick");
			G.State = Phase::Running;
			G.Towers.back().Again = 20.f;
			G.Use(G.Hired(), 0);
			Want(G.Towers.back().Again <= 15.1f, "Kevin L9-0 Temp cover shaves 25% off other wait");
		}
		{
			// 8-5 Promoted!: switches role and halves waits after a wave ends
			Match G = MakeHeroMatch(8, 9);
			Want(G.PickTalent(2, 1), "Kevin 2-1 pick");
			G.State = Phase::Running; G.Wave = 10; G.Sent = G.Total();
			const int OldRole = G.Towers.back().Role;
			G.Towers.back().Ready = 20.f; G.Towers.back().Again = 30.f;
			G.Advance(0.2); // empty Pack -> finishes wave -> Evening()
			Want(G.Towers.back().Role != OldRole, "Kevin L9-1 Promoted! switches role after wave");
		}
	}

	// Compact bot runner (matching harness/tide/play.cpp) for checksum & talent win-share audit.
	struct MiniBot
	{
		Match& Game;
		int Skill;
		std::mt19937 Dice;
		int FixedHero;
		bool bUseTalents;
		std::vector<int> Path;

		Point Spot(int Trials, float Reach)
		{
			std::vector<float> Need;
			for (const Trail& R : Game.Roads)
			{
				float Cover = 1;
				for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos, R.At(S)) < T.Reach();
				Need.push_back(1 / Cover);
			}
			Point Best; float Top = -1;
			for (int N = 0; N < Trials; ++N)
			{
				const Point P{ 128.f + Dice() % 1225, 178.f + Dice() % 735 };
				if (Game.Ground(P) != Site::Clear) continue;
				float Score = 0;
				for (size_t I = 0; I < Need.size(); ++I)
					for (float S = 0; S < Game.Roads[I].Length; S += 30) if (Distance(P, Game.Roads[I].At(S)) < Reach * .95f) Score += Need[I];
				if (Score > Top) { Top = Score; Best = P; }
			}
			return Best;
		}
		int Main(const Structure& T)
		{
			while (Path.size() <= T.Id) Path.push_back(int(Dice() % 2));
			return Path[T.Id];
		}
		int Choose()
		{
			const int Count = int(Game.Towers.size());
			const int First[] = { Cannon, Zap, Ice, Light };
			if (Skill >= 2 ? Count < 4 : Count < 2) return First[Count];
			for (int I = 0; I < 9; ++I)
			{
				const int Type = int(Dice() % Kinds);
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(Type);
				if (Alike >= (Skill >= 2 && (Type == Bank || Type == Volume) ? 1 : 2) || (Type == Bank && (Skill < 2 || Game.Wave > Game.Last() / 2)) || (Type == Volume && Count < 5)) continue;
				return Type;
			}
			return Cannon;
		}
		int ChooseTalent(int Tier)
		{
			const int H = Game.Hired();
			if (H < 0) return 0;
			const Structure& Car = Game.Towers[size_t(H)];
			float Bias0 = (float(int(Dice() % 101)) - 50.f) * .02f;
			int NearTowers = 0, AirTowers = 0, SlowTowers = 0, ZapTowers = 0;
			for (const auto& T : Game.Towers)
			{
				if (T.Star >= 0) continue;
				if (Distance(T.Pos, Car.Pos) <= PitReach + 40.f) ++NearTowers;
				if (T.High || Kits[T.Type].Air) ++AirTowers;
				if (T.Has(Ice) || T.Has(Whirlpool)) ++SlowTowers;
				if (T.Has(Zap)) ++ZapTowers;
			}
			bool FlySoon = false, ArmourSoon = false, BossSoon = false;
			for (int W = Game.Wave + 1; W <= std::min(Game.Last(), Game.Wave + 3); ++W)
				for (const Group& Gr : WaveAt(W, Game.Map).Groups)
				{
					const Visitor& V = Visitors[Gr.Type];
					if (V.Is(Flies)) FlySoon = true;
					if (V.Is(Armoured) || V.Armour > 0 || Gr.Type == Pans) ArmourSoon = true;
					if (V.Is(Chief)) BossSoon = true;
				}
			const bool bMultiRoad = Game.Roads.size() > 1;
			const bool bActiveL3 = (Car.Star == 2) ? (Car.Talent[0] == 1) : (Car.Talent[0] == 0);
			if (Tier == 0)
			{
				if (Car.Star == 2) { Bias0 += bMultiRoad ? .18f : -.12f; }
				else
				{
					Bias0 += bMultiRoad ? .15f : -.10f;
					Bias0 += (NearTowers >= 2) ? -.18f : .12f;
					if (Car.Star == 3 && ZapTowers > 0) Bias0 -= .15f;
					if (Car.Star == 5 && SlowTowers > 0) Bias0 -= .15f;
					if (Car.Star == 7 && FlySoon && AirTowers < 2) Bias0 += .15f;
				}
			}
			else if (Tier == 1)
			{
				switch (Car.Star)
				{
				case 0: Bias0 += ArmourSoon ? .25f : -.20f; break;
				case 1: Bias0 += bActiveL3 ? -.30f : .25f; break;
				case 2: Bias0 += FlySoon ? -.30f : .25f; break;
				case 3: Bias0 += ArmourSoon ? -.25f : .20f; break;
				case 4: Bias0 += (BossSoon || Game.Level >= 2) ? .20f : -.20f; break;
				case 5: Bias0 += ArmourSoon ? -.25f : .20f; break;
				case 6: Bias0 += FlySoon ? -.30f : .25f; break;
				case 7: Bias0 += (BossSoon || FlySoon) ? .20f : -.20f; break;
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
				case 2: Bias0 += FlySoon ? -.25f : .20f; break;
				case 3: Bias0 += bMultiRoad ? -.20f : .20f; break;
				case 4: Bias0 += BossSoon ? .25f : -.20f; break;
				case 5: Bias0 += bMultiRoad ? -.25f : .20f; break;
				case 6: Bias0 += BossSoon ? .25f : -.20f; break;
				case 7: Bias0 += BossSoon ? -.20f : .20f; break;
				case 8: Bias0 += bMultiRoad ? -.15f : .15f; break;
				default: break;
				}
			}
			return Bias0 >= 0.f ? 0 : 1;
		}
		void PickTalents()
		{
			if (!bUseTalents) return;
			for (int Tier = Game.TalentWaiting(); Tier >= 0; Tier = Game.TalentWaiting())
				if (!Game.PickTalent(Tier, ChooseTalent(Tier))) break;
		}
		void Shop()
		{
			const int Most = 4 + Game.Wave / (Skill == 2 ? 4 : 3);
			for (int I = 0; I < 90; ++I)
			{
				const int Count = int(Game.Towers.size());
				if (Game.Hired() < 0)
				{
					if (Game.Hire(FixedHero, Spot(Skill ? 24 : 6, Cast[FixedHero].Reach)) < 0) return;
					continue;
				}
				if (Count < Most)
				{
					const int Type = Choose();
					if (!Game.Afford(Kits[Type].Cost)) return;
					if (Game.Build(Type, Spot(Skill == 2 ? 70 : 24, Kits[Type].Reach)) < 0) return;
					continue;
				}
				if (Skill == 2 && Game.Afford(MergeCost + 400))
				{
					bool bMade = false;
					for (int A = 0; A < Count && !bMade; ++A)
						for (int B = 0; B < Count && !bMade; ++B)
							bMade = Game.RecipeFor(A, B) >= 0 && Game.Fuse(A, B) >= 0;
					if (bMade) continue;
				}
				int Best = -1, Way = 0, Low = 1 << 30;
				for (int J = 0; J < Count; ++J) for (int P = 0; P < 2; ++P)
				{
					const Structure& T = Game.Towers[size_t(J)];
					const Offer O = T.Next(P);
					if (O.Locked || !O.Price) continue;
					if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
					const int Rank = Skill >= 2 ? O.Price : O.Price + int(Dice() % 300);
					if (Rank < Low) { Low = Rank; Best = J; Way = P; }
				}
				if (Best < 0 || !Game.Afford(Game.Towers[size_t(Best)].Next(Way).Price) || !Game.Upgrade(Best, Way)) return;
			}
		}
		void Act()
		{
			PickTalents();
			if (Game.Pack.size() >= 8 && Game.Charge == 30) Game.Ring();
			if (const int H = Game.Hired(); Skill == 2 && H >= 0 && !Game.Towers[size_t(H)].bDrives)
			{
				const Structure& Car = Game.Towers[size_t(H)];
				const bool bParkTalent = bUseTalents && (Car.Star != 2 && Car.Talent[0] == 1);
				if (!bParkTalent)
				{
					const Unit* First = nullptr;
					for (const Unit& U : Game.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
					if (First) { const Point To = First->Pos, From = Car.Pos; const float D = std::max(1.f, Distance(To, From)); if (!Game.Go(To + (To - From) * (80 / D))) Game.Go(To); }
				}
				else
				{
					Point Sum{ 0.f, 0.f }; int N = 0;
					for (const auto& T : Game.Towers) if (T.Star < 0 && T.Type != Bank && T.Type != Volume) { Sum = Sum + T.Pos; ++N; }
					if (N > 0) { const Point Mid = Sum * (1.f / float(N)); if (Distance(Car.Pos, Mid) > 105.f) Game.Go(Mid); }
				}
			}
			for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
			{
				const Structure& T = Game.Towers[size_t(I)];
				if (!Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
				int Close = 0;
				for (const Unit& U : Game.Pack) if (Distance(U.Pos, T.Pos) < std::max(200.f, std::min(400.f, T.Reach()))) Close += U.Boss() ? 6 : 1;
				if (Close >= (Skill >= 2 ? 5 : 1)) Game.Use(I, Slot);
			}
		}
		Match Run(int Map, int Level, unsigned Seed)
		{
			Game.Begin(Map, Level, 0, Seed);
			while (!Game.Finished())
			{
				Shop();
				PickTalents();
				if (Game.Choosing()) Game.Take(Game.Wave / PrizeEvery % 3);
				if (!Game.Send()) break;
				int Frames = 0;
				while (Game.State == Phase::Running && ++Frames < 30 * 400)
				{
					if (Frames % 15 == 0) Act();
					Game.Advance(1.0 / 30.0);
				}
			}
			return Game;
		}
	};

	void RunChecksum()
	{
		uint64_t Sum = 14695981039346656037ull;
		int Won = 0;
		for (int I = 0; I < 200; ++I)
		{
			Match G;
			MiniBot Bot{ G, 1 + (I % 2), std::mt19937(unsigned(1000 + I)), I % Heroes, false, {} };
			Bot.Run(I % Maps, 1 + (I % 2), unsigned(1000 + I));
			if (G.State == Phase::Won) ++Won;
			Sum = Mix(Sum, uint64_t(G.State));
			Sum = Mix(Sum, uint64_t(G.Wave));
			Sum = Mix(Sum, uint64_t(G.Life));
			Sum = Mix(Sum, uint64_t(G.Coins));
			Sum = Mix(Sum, uint64_t(G.Popped));
			Sum = Mix(Sum, uint64_t(G.Book.Rammed));
			Sum = Mix(Sum, uint64_t(G.Book.Crates));
			Sum = Mix(Sum, uint64_t(std::llround(G.Time * 100.0)));
			for (const Structure& T : G.Towers)
			{
				Sum = Mix(Sum, uint64_t(T.Id));
				Sum = Mix(Sum, uint64_t(std::llround(T.Dealt * 10.0)));
				Sum = Mix(Sum, uint64_t(T.Kills));
			}
		}
		std::printf("CHECKSUM_200=%016llx won=%d/200\n", (unsigned long long)Sum, Won);
	}

	void RunRates(int GamesPerHero, int BotSkill, int Level)
	{
		struct HeroStats
		{
			int Wins = 0;
			int Picked[TalentTiers][TalentChoices] = {};
			int WonWith[TalentTiers][TalentChoices] = {};
		};
		std::vector<HeroStats> Stats(Heroes);
		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (int H = 0; H < Heroes; ++H)
		{
			std::atomic<int> NextG{ 0 };
			std::vector<HeroStats> Local(Threads);
			std::vector<std::thread> Pool;
			for (unsigned Th = 0; Th < Threads; ++Th)
			{
				Pool.emplace_back([&, Th]() {
					for (;;)
					{
						const int I = NextG.fetch_add(1);
						if (I >= GamesPerHero) break;
						const int Skill = BotSkill >= 0 ? BotSkill : (1 + (I % 2));
						Match G;
						MiniBot Bot{ G, Skill, std::mt19937(unsigned(5000 + H * 1000 + I)), H, true, {} };
						Bot.Run(I % Maps, Level, unsigned(5000 + H * 1000 + I));
						const bool bWon = (G.State == Phase::Won);
						if (bWon) ++Local[Th].Wins;
						if (const int Idx = G.Hired(); Idx >= 0)
						{
							const Structure& Car = G.Towers[size_t(Idx)];
							for (int Tier = 0; Tier < TalentTiers; ++Tier)
							{
								const int C = Car.Talent[Tier];
								if (C >= 0 && C < TalentChoices)
								{
									++Local[Th].Picked[Tier][C];
									if (bWon) ++Local[Th].WonWith[Tier][C];
								}
							}
						}
					}
				});
			}
			for (auto& Th : Pool) Th.join();
			for (unsigned Th = 0; Th < Threads; ++Th)
			{
				Stats[H].Wins += Local[Th].Wins;
				for (int Tier = 0; Tier < TalentTiers; ++Tier)
					for (int C = 0; C < TalentChoices; ++C)
					{
						Stats[H].Picked[Tier][C] += Local[Th].Picked[Tier][C];
						Stats[H].WonWith[Tier][C] += Local[Th].WonWith[Tier][C];
					}
			}
		}

		int Over65 = 0;
		std::printf("Talent pick & win-share audit (%d games/hero, bot=%d, level=%d):\n", GamesPerHero, BotSkill, Level);
		for (int H = 0; H < Heroes; ++H)
		{
			std::printf("\n%-16s wins %3d/%d (%2d%%)\n", Cast[H].Name, Stats[H].Wins, GamesPerHero, 100 * Stats[H].Wins / std::max(1, GamesPerHero));
			for (int Tier = 0; Tier < TalentTiers; ++Tier)
			{
				const int W0 = Stats[H].WonWith[Tier][0], W1 = Stats[H].WonWith[Tier][1];
				const int WSum = std::max(1, W0 + W1);
				const int P0 = Stats[H].Picked[Tier][0], P1 = Stats[H].Picked[Tier][1];
				const float Share0 = 100.f * float(W0) / float(WSum);
				const float Share1 = 100.f * float(W1) / float(WSum);
				const float Wr0 = P0 ? 100.f * float(W0) / float(P0) : 0.f;
				const float Wr1 = P1 ? 100.f * float(W1) / float(P1) : 0.f;
				const bool bBad = Share0 > 65.f || Share1 > 65.f;
				if (bBad) ++Over65;
				std::printf("  L%d: %-18s pick %3d wr %4.1f%% win-share %4.1f%%  |  %-18s pick %3d wr %4.1f%% win-share %4.1f%%%s\n",
					TalentLevels[Tier],
					Talents[H][Tier][0].Name, P0, Wr0, Share0,
					Talents[H][Tier][1].Name, P1, Wr1, Share1,
					bBad ? "  [OVER 65%]" : "");
			}
		}
		std::printf("\nSummary: %d/%d tiers over 65%% win-share.\n", Over65, Heroes * TalentTiers);
		if (Over65 > 0) ++Failed;
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "checksum")
	{
		RunChecksum();
		return 0;
	}
	if (Mode == "rates")
	{
		const int Games = argc > 2 ? std::atoi(argv[2]) : 200;
		const int Bot = argc > 3 ? std::atoi(argv[3]) : -1;
		const int Level = argc > 4 ? std::atoi(argv[4]) : 2;
		RunRates(Games, Bot, Level);
		return Failed ? 1 : 0;
	}
	CheckTableAndTexts();
	CheckApiAndValidation();
	CheckAll54Effects();
	if (Failed) { std::printf("%d checks failed\n", Failed); return 1; }
	std::printf("all 54 talent checks passed\n");
	return 0;
}
