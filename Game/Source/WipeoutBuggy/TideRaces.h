#pragma once

// Between-wave buggy races and active wheel-driving incentives for Tower Defense.
// Plain C++20, no Unreal headers, so every harness test and the browser build use the exact same rules.
#include "TideIslands.h"
#include <vector>

namespace Tide
{
	class Match;
	struct Structure;

	/** Medals awarded for finishing a between-wave course in time. Missing a course costs nothing. */
	enum class Medal { None, Bronze, Silver, Gold };

	/** What a between-wave course pays when completed in time. */
	enum class RacePrize { Sea, Xp, Power };

	/** Temporary power woken for the start of the next wave when a Power course is won. */
	enum class Wake { None, Overdrive, HighTide, HeavyWater, Count };

	struct WakeInfo
	{
		const char *Name, *Art, *Line;
	};
	extern const WakeInfo Wakes[int(Wake::Count)];

	/** Short British-English labels and funny lines for medals and prizes. */
	const char* MedalName(Medal Which);
	const char* MedalLine(Medal Which);
	const char* PrizeLine(RacePrize Kind, Wake Power);

	/** One glowing gate on the island's road or sand. */
	struct Gate
	{
		Point Pos;
		/** Direction of travel through the gate, in board radians. */
		float Angle = 0;
		/** Capture radius in design pixels. */
		float Wide = 64;
		/** True when placed on a road or bridge, false on open sand or grass. */
		bool bRoad = false;
		bool bHit = false;
	};

	/** Mid-wave drift gate that lights up while driving at the wheel during a wave. */
	struct FlashGate
	{
		Point Pos;
		float Angle = 0;
		float Wide = 62;
		float Left = 0;
		float Cool = 0;
		int Cleared = 0;
		bool Active() const { return Left > 0; }
	};

	/** Per-tower cooldown for in-wave pit-stop tune-ups. */
	struct PitMark
	{
		unsigned Id = 0;
		float Cool = 0;
	};

	/** All race state for one match: between-wave courses, next-wave powers, and active wheel bonuses. */
	struct Course
	{
		std::vector<Gate> Gates;
		/** Verified drivable waypoints connecting Gates[0..N-1], for HUD arrows and steering robots. */
		std::vector<Point> Guide;
		RacePrize Prize = RacePrize::Sea;
		Wake PowerKind = Wake::None;
		float Length = 0;
		float ParGold = 0, ParSilver = 0, ParBronze = 0;
		int Next = 0;
		float Elapsed = 0;
		bool bReady = false;
		bool bStarted = false;
		bool bDone = false;
		int CourseWave = -1;

		/** Last finished (or missed) course outcome, for UI banners and tests. */
		Medal LastMedal = Medal::None;
		int LastBonus = 0;
		RacePrize LastPrize = RacePrize::Sea;
		Wake LastWake = Wake::None;

		/** Power woken by winning a Power course, waiting for the next wave or currently active. */
		Wake Armed = Wake::None;
		float ArmedTime = 0;
		Wake ActivePower = Wake::None;
		float PowerLeft = 0;

		/** In-wave driving incentives (active only while steering at the wheel). */
		FlashGate Flash;
		int WheelStreak = 0;
		float StreakLeft = 0;
		int StreakBonuses = 0;
		std::vector<PitMark> Pits;
		Point PrevCar;
		bool bHasPrev = false;

		/** Lifetime stats for this match. */
		int Won = 0, Bronzes = 0, Silvers = 0, Golds = 0;
		int BestStreak = 0, PitLaps = 0, WakesHelped = 0, FlashCleared = 0;
		Medal BestMedal = Medal::None;

		bool Open() const { return bReady && !bDone && !Gates.empty(); }
		bool Running() const { return bStarted && !bDone && !Gates.empty(); }
		int Remaining() const { return bReady && !bDone ? std::max(0, int(Gates.size()) - Next) : 0; }
		float TimeLeft() const { return bStarted && !bDone ? std::max(0.f, ParBronze - Elapsed) : ParBronze; }

		void Clear();
		/** Generates a drivable course of gates on road and sand for the current board state. */
		bool Prepare(const Match& G, unsigned Salt = 0);
		void Cancel();

		/** Called by Match hooks; does nothing in games that never race or take the wheel. */
		void OnWaveStart(Match& G);
		void OnWaveEnd(Match& G);
		void OnTowerBuilt(const Match& G);
		void Tick(Match& G, float Dt);
		void ApplySupport(Match& G) const;
		/** Returns extra ram damage multiplier (1.0 outside manual wheel streaks). */
		float OnWheelRam(Match& G, Structure& Car);
	};

	/** Steering autopilot using Match::Steer inputs (Gas, Turn, bBoost) to drive a Course or point list. */
	struct WheelInput
	{
		float Gas = 0;
		float Turn = 0;
		bool bBoost = false;
	};
	/** Computes real Match::Steer inputs to steer the car through its active Course. */
	WheelInput SteerCourse(const Match& G, bool bAllowBoost = true, float SpeedCap = 1.f);
}
