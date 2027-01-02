#pragma once

// Career milestones (40 feats to try) and 12 rule-changing keepsake souvenirs.
// Plain C++20, no Unreal dependency. Saved state is one MilestoneCareer struct.
#include "TideCareer.h"
#include <cstdint>

namespace Tide
{
	/** 12 rule-changing souvenirs, each worth taking for a particular build and none a must. */
	enum class Keepsake
	{
		Receipt,    // Selling gives 90% back, not 75%. Towers cost 5% more.
		GlueStick,  // Merging costs 100 XP less. Unmerged towers hit 4% softer.
		StampCard,  // Every third tower you build costs 25% less.
		ChalkLine,  // Special squares give half as much again, others 4% softer.
		SpareKey,   // The car rams 35% harder and fills boost 25% faster.
		Thermos,    // Burns last half as long again and hit 25% harder.
		IceTray,    // Chilled surfers take 15% more damage, but thaw 20% sooner.
		JumpLeads,  // Shock hits wet foes 25% harder, dry ones 10% softer.
		Whistle,    // Backwash needs 6 fewer surfers, hits a fifth softer.
		PiggyPenny, // Waves pay 15% more at the end, surfers 6% less.
		Deckchair,  // Solo towers fire 12% faster, neighbours 4% slower.
		Megaphone,  // Abilities charge 20% faster and wake neighbours for 2s.
		Count
	};
	constexpr int ExtraSouvenirs = int(Keepsake::Count);
	struct KeepsakeInfo
	{
		const char *Name, *Art, *Line;
		/** Completed milestones needed to unlock this souvenir. */
		int Needs;
	};
	extern const KeepsakeInfo Keepsakes[ExtraSouvenirs];
	/** Bitmask of the 12 rule-changing souvenirs unlocked by that many completed milestones. */
	unsigned EarnedKeepsakes(int MilestonesDone);
	inline bool HasKeepsake(unsigned Extras, Keepsake K) { return (Extras >> int(K) & 1u) != 0; }
	inline bool HasKeepsake(const Match& G, Keepsake K) { return HasKeepsake(G.Tune.Extras, K); }

	/** 40 career milestones that nudge the player to try different builds and stunts. */
	constexpr int MilestoneCount = 40;
	enum class Feat
	{
		// Group 0: Car & hero (0..7)
		CarOnlyBoss, SundayCruise, HitTheRoad, ThreeTopples, CrateCollector, ThreeDrivers, AllDrivers, StarStudent,
		// Group 1: Towers & plans (8..15)
		NoRepeats, OneTrick, Minimalist, NoRefunds, ShortStacks, SquareDeal, SoloArtists, CrowdPleaser,
		// Group 2: Merges, legends & combos (16..23)
		TripleGlue, SixMerges, AllMerges, FirstLegend, ThreeLegends, ShockTherapy, DeepFreeze, PlayingWithFire,
		// Group 3: Economy, tricks & secrets (24..31)
		BigSaver, BankTeller, KeepItDry, TidalWave, ButtonMasher, Interrupter, GoneFishing, SecondChance,
		// Group 4: Mastery & endurance (32..39)
		Untouched, SkinOfTeeth, SpeedRunner, StormChaser, RuleBreaker, NoMercyRun, IslandHopper, LongHaul
	};
	struct MilestoneInfo
	{
		const char *Name, *Art, *Line;
		/** Category index 0..4 (see MilestoneGroups). */
		int Group;
	};
	extern const MilestoneInfo Milestones[MilestoneCount];
	extern const char* const MilestoneGroups[5];

	/** Career progress that survives from one game to the next (kept by FTideBoard). */
	struct MilestoneCareer
	{
		uint64_t Done = 0;        // One bit per milestone (0..39)
		unsigned HeroesWon = 0;   // One bit per hero (0..Heroes-1) won with
		unsigned MapsWon = 0;     // One bit per island (0..Maps-1) won on
		unsigned TwistsWon = 0;   // One bit per special rule (1..Twisted-1) won under
		unsigned MergesMade = 0;  // One bit per merge recipe (0..Merges-1) forged
		unsigned LegendsMade = 0; // One bit per tower kind (0..Kinds-1) ascended to Legend
		int Completed() const;
		bool Has(int Index) const { return Index >= 0 && Index < MilestoneCount && ((Done >> Index) & 1ull) != 0; }
	};

	/** Evaluates one milestone against the current match and career. */
	Progress JudgeMilestone(int Index, const Match& G, const MilestoneCareer& C);
	/** Updates career trackers from G, awards any newly completed milestones, and returns the bitmask of newly earned ones. */
	uint64_t RecordMilestones(MilestoneCareer& C, const Match& G);

	// Rule hooks called by Match only when Tune.Extras != 0 (zero cost and identical simulation when Tune.Extras == 0).
	int KeepsakeBuildCost(const Match& G, int BaseCost);
	int KeepsakeSellRefund(const Match& G, int Paid);
	int KeepsakeGlueCost(const Match& G, int BaseCost);
	int KeepsakeSeaAt(const Match& G, int BaseAt);
	float KeepsakeBackwashMult(const Match& G);
	float KeepsakeSquareMult(const Match& G);
	float KeepsakeBountyMult(const Match& G);
	float KeepsakeWavePayMult(const Match& G);
	float KeepsakeRamMult(const Match& G);
	float KeepsakeBoostFillMult(const Match& G);
	float KeepsakeAbilityRestMult(const Match& G);
	void KeepsakeSupport(Match& G);
	void KeepsakeHurt(const Match& G, const Structure* T, const Unit& U, int What, float& Power);
	void KeepsakeChill(const Match& G, float& Seconds);
	void KeepsakeIgnite(const Match& G, float& Seconds, float& Each);
	void KeepsakeOnAbility(Match& G, const Structure& T);
}
