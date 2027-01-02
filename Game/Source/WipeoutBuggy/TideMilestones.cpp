// Career milestones (40 feats to try) and 12 rule-changing keepsake souvenirs. See TideMilestones.h.
#include "TideMilestones.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	namespace
	{
		int PopCount(unsigned Bits)
		{
			int N = 0;
			while (Bits) { N += int(Bits & 1u); Bits >>= 1; }
			return N;
		}
		int PopCount64(uint64_t Bits)
		{
			int N = 0;
			while (Bits) { N += int(Bits & 1ull); Bits >>= 1; }
			return N;
		}
	}

	const KeepsakeInfo Keepsakes[ExtraSouvenirs] = {
		{ "Paper receipt", "shop-piggy-bank",  "Selling gives 90% back, not 75%. Towers cost 5% more.",       2 },
		{ "Spare glue",    "duct-tape",        "Merging costs 100 XP less. Unmerged towers hit 4% softer.",   4 },
		{ "Stamp card",    "free-parking",     "Every third tower you build costs 25% less.",                 7 },
		{ "Chalk line",    "scenic-route",     "Special squares give half as much again, others 4% softer.", 10 },
		{ "Spare key",     "spare-key",        "The car rams 35% harder and fills boost 25% faster.",        13 },
		{ "Hot thermos",   "cool-box",         "Burns last half as long again and hit 25% harder.",          16 },
		{ "Ice tray",      "brain-freeze",     "Chilled surfers take 15% more damage, but thaw 20% sooner.", 20 },
		{ "Jump leads",    "shop-spark-plugs", "Shock hits wet foes 25% harder, dry ones 10% softer.",       24 },
		{ "Brass whistle", "sideways-splash",  "Backwash needs 6 fewer surfers, hits a fifth softer.",       28 },
		{ "Lucky penny",   "lucky-penny",      "Waves pay 15% more at the end, surfers 6% less.",            32 },
		{ "Deckchair",     "fuzzy-dice",       "Solo towers fire 12% faster, neighbours 4% slower.",         36 },
		{ "Megaphone",     "loud-speakers",    "Abilities charge 20% faster and wake neighbours for 2s.",    40 }
	};

	unsigned EarnedKeepsakes(int MilestonesDone)
	{
		unsigned Bits = 0;
		for (int I = 0; I < ExtraSouvenirs; ++I) if (MilestonesDone >= Keepsakes[I].Needs) Bits |= 1u << I;
		return Bits;
	}

	const char* const MilestoneGroups[5] = {
		"Car & hero",
		"Towers & plans",
		"Merges & combos",
		"Tricks & economy",
		"Mastery"
	};

	const MilestoneInfo Milestones[MilestoneCount] = {
		// Group 0: Car & hero
		{ "Bumper vs boss",     "battering-ram",          "Beat a boss with nothing but the car.",                   0 },
		{ "Sunday cruise",      "free-parking",           "Win without running over a single surfer.",               0 },
		{ "Hit the road",       "racing-stripes",         "Ram 150 surfers in one won game.",                        0 },
		{ "No boss left",       "enemy-boss",             "Finish off 3 bosses with the car in one game.",           0 },
		{ "Crate collector",    "chest",                  "Open 15 crates in one won game.",                         0 },
		{ "Fresh licence",      "driver-nana-nitro",      "Win a game with 3 different drivers.",                    0 },
		{ "Full carpool",       "passengers",             "Win a game with all 9 drivers.",                          0 },
		{ "Star student",       "show-off",               "Win with a hero at level 10 and all 3 talents.",          0 },
		// Group 1: Towers & plans
		{ "No repeats",         "wheel-of-misfortune",    "Win without building the same tower twice.",              1 },
		{ "One trick",          "squirt-gun",             "Win with only one kind of tower on Medium or up.",        1 },
		{ "Minimalist",         "last-stand",             "Win on Medium or up with at most 3 towers at once.",      1 },
		{ "No refunds",         "shop-piggy-bank",        "Win on Medium or up without selling a tower.",            1 },
		{ "Short stacks",       "shop-toolbox",           "Win on Hard without upgrading past step 3.",              1 },
		{ "Square deal",        "scenic-route",           "Win with every built tower on a special square.",         1 },
		{ "Solo artists",       "fuzzy-dice",             "Win with 4 or more towers and none next door.",           1 },
		{ "Crowd pleaser",      "more-at-once",           "Win with 10 or more towers standing at once.",            1 },
		// Group 2: Merges, legends & combos
		{ "Triple glue",        "duct-tape",              "Merge three pairs of towers in one won game.",            2 },
		{ "Glue addict",        "magnetic-personality",   "Forge 6 different merges across your career.",            2 },
		{ "Full scrapbook",     "tower-flume-of-doom",    "Forge all 14 merges across your career.",                 2 },
		{ "First legend",       "trophy",                 "Ascend any tower to a Legend.",                           2 },
		{ "Hall of fame",       "king-of-the-sandcastle", "Ascend 3 different Legends across your career.",          2 },
		{ "Shock therapy",      "lightning-link",         "Beat 100 wet surfers with lightning in one game.",        2 },
		{ "Deep freeze",        "ice-crack",              "Shatter 30 frozen surfers in one game.",                  2 },
		{ "Playing with fire",  "fire-trail",             "Beat 100 burning surfers in one game.",                   2 },
		// Group 3: Tricks & economy
		{ "Big saver",          "golden-duck",            "Hold 2,500 XP at once in a game.",                        3 },
		{ "Bank teller",        "toll-road",              "Earn 500 XP from Clamantha in one won game.",             3 },
		{ "Keep it dry",        "sunscreen-slick",        "Win on Hard without using the Backwash.",                 3 },
		{ "Tidal wave",         "tsunami",                "Use the Backwash 6 times in one won game.",               3 },
		{ "Button masher",      "faster-firing",          "Trigger 15 abilities in one won game.",                   3 },
		{ "Interrupter",        "whoopee-cushion",        "Interrupt 3 boss moves in one game.",                     3 },
		{ "Gone fishing",       "garden-gnome",           "Let Gnorman hook a boss and toss them back.",             3 },
		{ "Second chance",      "second-spare",           "Survive with the Life ring and still win.",               3 },
		// Group 4: Mastery
		{ "Untouched",          "armor",                  "Win on Hard without losing a single life.",               4 },
		{ "Skin of your teeth", "close-shave",            "Win a game with only 1 life left.",                       4 },
		{ "Speed runner",       "speed-ticket",           "Win on Medium in under 10 minutes on the clock.",         4 },
		{ "Storm chaser",       "thundercloud",           "Win any island on Storm.",                                4 },
		{ "Rule breaker",       "no-speed-limit",         "Win 4 different special rules across your career.",       4 },
		{ "No mercy run",       "dead-end",               "Win a game under the No mercy rule.",                     4 },
		{ "Island hopper",      "shop-guidebook",         "Win on 8 different islands across your career.",          4 },
		{ "Long haul",          "longer-lasting",         "Keep going in Endless and clear wave 60.",                4 }
	};

	int MilestoneCareer::Completed() const
	{
		return PopCount64(Done & ((1ull << MilestoneCount) - 1ull));
	}

	Progress JudgeMilestone(int Index, const Match& G, const MilestoneCareer& C)
	{
		Progress P;
		if (Index < 0 || Index >= MilestoneCount) return P;
		if (C.Has(Index)) { P.Has = P.Needs = 1; P.Done = true; return P; }

		const Ledger& L = G.Book;
		const bool bWon = G.State == Phase::Won || G.Endless;
		const bool bOver = G.State == Phase::Lost;
		const int H = G.Hired();
		const unsigned NowHeroes = C.HeroesWon | (bWon && H >= 0 && G.Towers[size_t(H)].Star >= 0 ? (1u << G.Towers[size_t(H)].Star) : 0u);
		const unsigned NowMaps = C.MapsWon | (bWon && G.Map >= 0 && G.Map < Maps ? (1u << G.Map) : 0u);
		const unsigned NowTwists = C.TwistsWon | (bWon && G.Play > 0 && G.Play < Twisted ? (1u << G.Play) : 0u);
		const unsigned NowMerges = C.MergesMade | L.MergesMask;
		const unsigned NowLegends = C.LegendsMade | G.Legends;
		const auto Over = [&](int Has, int Least, bool bNeedWin)
		{
			P.Has = std::min(Has, Least); P.Needs = Least;
			P.Done = Has >= Least && (bWon || !bNeedWin);
			P.Fails = bOver && !P.Done;
		};
		const auto Under = [&](int Has, int Most, bool bExtraOk = true)
		{
			P.Has = Has; P.Needs = Most;
			P.Fails = Has > Most || bOver;
			P.Done = bWon && Has <= Most && bExtraOk;
		};

		switch (Feat(Index))
		{
		case Feat::CarOnlyBoss:    Over(L.CarBosses, 1, false); break;
		case Feat::SundayCruise:   Under(L.Rammed, 0); break;
		case Feat::HitTheRoad:     Over(L.Rammed, 150, true); break;
		case Feat::ThreeTopples:   Over(L.Toppled, 3, false); break;
		case Feat::CrateCollector: Over(L.Crates, 15, true); break;
		case Feat::ThreeDrivers:   Over(PopCount(NowHeroes), 3, false); break;
		case Feat::AllDrivers:     Over(PopCount(NowHeroes), Heroes, false); break;
		case Feat::StarStudent:
		{
			int Score = 0;
			if (H >= 0)
			{
				const Structure& Car = G.Towers[size_t(H)];
				Score = std::min(Car.Level, 10) + (Car.Talent[0] >= 0 ? 1 : 0) + (Car.Talent[1] >= 0 ? 1 : 0) + (Car.Talent[2] >= 0 ? 1 : 0);
			}
			Over(Score, 13, true);
			break;
		}
		case Feat::NoRepeats:
			P.Has = L.Built; P.Needs = 4;
			P.Fails = L.Duplicates > 0 || bOver;
			P.Done = bWon && L.Duplicates == 0 && L.Built >= 4;
			break;
		case Feat::OneTrick:
		{
			const int UsedKinds = PopCount(L.Used);
			P.Has = UsedKinds; P.Needs = 1;
			P.Fails = G.Level < 1 || UsedKinds > 1 || bOver;
			P.Done = bWon && G.Level >= 1 && UsedKinds == 1;
			break;
		}
		case Feat::Minimalist:
			P.Has = L.Most; P.Needs = 3;
			P.Fails = G.Level < 1 || L.Most > 3 || bOver;
			P.Done = bWon && G.Level >= 1 && L.Most <= 3 && L.Built >= 1;
			break;
		case Feat::NoRefunds:
			P.Has = L.Sold; P.Needs = 0;
			P.Fails = G.Level < 1 || L.Sold > 0 || bOver;
			P.Done = bWon && G.Level >= 1 && L.Sold == 0;
			break;
		case Feat::ShortStacks:
			P.Has = L.Tallest; P.Needs = 3;
			P.Fails = G.Level < 2 || L.Tallest > 3 || bOver;
			P.Done = bWon && G.Level >= 2 && L.Tallest <= 3;
			break;
		case Feat::SquareDeal:
			P.Has = L.Built; P.Needs = 3;
			P.Fails = L.OffSquare > 0 || bOver;
			P.Done = bWon && L.Built >= 3 && L.OffSquare == 0;
			break;
		case Feat::SoloArtists:
			P.Has = L.Most; P.Needs = 4;
			P.Fails = L.bEverNextDoor || bOver;
			P.Done = bWon && L.Most >= 4 && !L.bEverNextDoor;
			break;
		case Feat::CrowdPleaser:   Over(L.Most, 10, true); break;
		case Feat::TripleGlue:     Over(L.Merged, 3, true); break;
		case Feat::SixMerges:      Over(PopCount(NowMerges), 6, false); break;
		case Feat::AllMerges:      Over(PopCount(NowMerges), Merges, false); break;
		case Feat::FirstLegend:    Over(PopCount(NowLegends), 1, false); break;
		case Feat::ThreeLegends:   Over(PopCount(NowLegends), 3, false); break;
		case Feat::ShockTherapy:   Over(L.WetShocks, 100, false); break;
		case Feat::DeepFreeze:     Over(L.Shatters, 30, false); break;
		case Feat::PlayingWithFire: Over(L.BurnKills, 100, false); break;
		case Feat::BigSaver:       Over(L.Richest, 2500, false); break;
		case Feat::BankTeller:     Over(L.BankEarned, 500, true); break;
		case Feat::KeepItDry:
			P.Has = L.Seas; P.Needs = 0;
			P.Fails = G.Level < 2 || L.Seas > 0 || bOver;
			P.Done = bWon && G.Level >= 2 && L.Seas == 0;
			break;
		case Feat::TidalWave:      Over(L.Seas, 6, true); break;
		case Feat::ButtonMasher:   Over(L.Abilities, 15, true); break;
		case Feat::Interrupter:    Over(L.Broken, 3, false); break;
		case Feat::GoneFishing:    Over(L.GnomeHooks, 1, false); break;
		case Feat::SecondChance:
			P.Has = G.Spent ? 1 : 0; P.Needs = 1;
			P.Done = bWon && G.Spent;
			P.Fails = bOver && !P.Done;
			break;
		case Feat::Untouched:
			P.Has = L.Leaked; P.Needs = 0;
			P.Fails = G.Level < 2 || L.Leaked > 0 || bOver;
			P.Done = bWon && G.Level >= 2 && L.Leaked == 0;
			break;
		case Feat::SkinOfTeeth:
			P.Has = bWon && G.Life == 1 ? 1 : 0; P.Needs = 1;
			P.Done = bWon && G.Life == 1;
			P.Fails = bOver || (bWon && G.Life != 1);
			break;
		case Feat::SpeedRunner:
			P.Has = int(L.Clock); P.Needs = 600;
			P.Fails = G.Level < 1 || L.Clock > 600.f || bOver;
			P.Done = bWon && G.Level >= 1 && L.Clock <= 600.f;
			break;
		case Feat::StormChaser:
			P.Has = bWon && G.Level >= 3 ? 1 : 0; P.Needs = 1;
			P.Fails = G.Level < 3 || bOver;
			P.Done = bWon && G.Level >= 3;
			break;
		case Feat::RuleBreaker:    Over(PopCount(NowTwists), 4, false); break;
		case Feat::NoMercyRun:
			P.Has = bWon && G.Play == Twisted - 1 ? 1 : 0; P.Needs = 1;
			P.Fails = G.Play != Twisted - 1 || bOver;
			P.Done = bWon && G.Play == Twisted - 1;
			break;
		case Feat::IslandHopper:   Over(PopCount(NowMaps), 8, false); break;
		case Feat::LongHaul:
		{
			const int Cleared = G.Endless ? (G.State == Phase::Ready ? G.Wave : G.Wave - 1) : 0;
			Over(Cleared, 60, false);
			break;
		}
		}
		return P;
	}

	uint64_t RecordMilestones(MilestoneCareer& C, const Match& G)
	{
		const bool bWon = G.State == Phase::Won || G.Endless;
		if (bWon)
		{
			if (const int H = G.Hired(); H >= 0 && G.Towers[size_t(H)].Star >= 0) C.HeroesWon |= 1u << G.Towers[size_t(H)].Star;
			if (G.Map >= 0 && G.Map < Maps) C.MapsWon |= 1u << G.Map;
			if (G.Play > 0 && G.Play < Twisted) C.TwistsWon |= 1u << G.Play;
		}
		C.MergesMade |= G.Book.MergesMask;
		C.LegendsMade |= G.Legends;
		uint64_t Fresh = 0;
		for (int I = 0; I < MilestoneCount; ++I)
		{
			if (C.Has(I)) continue;
			if (JudgeMilestone(I, G, C).Done)
			{
				const uint64_t Bit = 1ull << I;
				C.Done |= Bit;
				Fresh |= Bit;
			}
		}
		return Fresh;
	}

	// ---- Rule hooks for the 12 keepsake souvenirs ----

	int KeepsakeBuildCost(const Match& G, int BaseCost)
	{
		int C = BaseCost;
		if (HasKeepsake(G, Keepsake::Receipt)) C = (C * 21 + 10) / 20;
		if (HasKeepsake(G, Keepsake::StampCard) && (G.Book.Built + 1) % 3 == 0) C = C * 3 / 4;
		return std::max(5, (C + 2) / 5 * 5);
	}

	int KeepsakeSellRefund(const Match& G, int Paid)
	{
		return HasKeepsake(G, Keepsake::Receipt) ? Paid * 9 / 10 : Paid * 3 / 4;
	}

	int KeepsakeGlueCost(const Match& G, int BaseCost)
	{
		return HasKeepsake(G, Keepsake::GlueStick) ? std::max(50, BaseCost - 100) : BaseCost;
	}

	int KeepsakeSeaAt(const Match& G, int BaseAt)
	{
		return HasKeepsake(G, Keepsake::Whistle) ? std::max(8, BaseAt - 6) : BaseAt;
	}

	float KeepsakeBackwashMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::Whistle) ? .8f : 1.f;
	}

	float KeepsakeSquareMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::ChalkLine) ? 1.5f : 1.f;
	}

	float KeepsakeBountyMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::PiggyPenny) ? .94f : 1.f;
	}

	float KeepsakeWavePayMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::PiggyPenny) ? 1.15f : 1.f;
	}

	float KeepsakeRamMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::SpareKey) ? 1.35f : 1.f;
	}

	float KeepsakeBoostFillMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::SpareKey) ? 1.25f : 1.f;
	}

	float KeepsakeAbilityRestMult(const Match& G)
	{
		return HasKeepsake(G, Keepsake::Megaphone) ? 1.2f : 1.f;
	}

	void KeepsakeSupport(Match& G)
	{
		const bool bGlue = HasKeepsake(G, Keepsake::GlueStick);
		const bool bChalk = HasKeepsake(G, Keepsake::ChalkLine);
		const bool bChair = HasKeepsake(G, Keepsake::Deckchair);
		if (!bGlue && !bChalk && !bChair) return;
		for (auto& T : G.Towers)
		{
			if (T.Star >= 0) continue;
			if (bGlue && T.Merge < 0 && !T.bLegend) T.Strong *= .96f;
			if (bChalk && !T.Under) T.Strong *= .96f;
			if (bChair) T.Fast *= G.Beside(T) == 0 ? 1.12f : .96f;
		}
	}

	void KeepsakeHurt(const Match& G, const Structure* T, const Unit& U, int What, float& Power)
	{
		(void)T;
		if (HasKeepsake(G, Keepsake::IceTray) && U.Slow > 0) Power *= 1.15f;
		if (HasKeepsake(G, Keepsake::JumpLeads) && (What & Shock)) Power *= U.Wet > 0 ? 1.25f : .9f;
	}

	void KeepsakeChill(const Match& G, float& Seconds)
	{
		if (HasKeepsake(G, Keepsake::IceTray)) Seconds *= .8f;
	}

	void KeepsakeIgnite(const Match& G, float& Seconds, float& Each)
	{
		if (HasKeepsake(G, Keepsake::Thermos)) { Seconds *= 1.5f; Each *= 1.25f; }
	}

	void KeepsakeOnAbility(Match& G, const Structure& T)
	{
		if (!HasKeepsake(G, Keepsake::Megaphone)) return;
		for (auto& F : G.Towers) if (&F != &T && F.Star < 0 && Distance(F.Pos, T.Pos) <= NextDoor) F.Hurry = std::max(F.Hurry, 2.f);
	}
}
