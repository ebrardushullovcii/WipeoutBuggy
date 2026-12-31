#pragma once

#include "CoreMinimal.h"

/** One line of data/map_events.csv that isn't water: a map's big event. Seconds are on the round's clock. */
struct FMapEventPlan
{
	FName Name, Map;
	FString Title;
	int32 Wave = 0;
	/** So many waves before, everybody can see it coming. */
	int32 Warning = 1;
	/** Seconds after its wave began, and how long it lasts. */
	float Start = 0.f, Seconds = 60.f;
	/** In endless: every so many extra waves. Zero for never. */
	int32 EndlessEvery = 10;
	int32 Chests = 3;

	/** Whether it comes in this wave. A list with fewer waves never gets there. */
	bool IsIn(int32 N, int32 WaveCount, bool bEndless) const
	{
		if (Wave <= 0 || N < 1) return false;
		if (bEndless && N > WaveCount) return EndlessEvery > 0 && (N - WaveCount) % EndlessEvery == 0;
		return N == Wave && WaveCount >= Wave;
	}
	bool IsSoon(int32 N, int32 WaveCount, bool bEndless) const
	{
		for (int32 k = 1; k <= Warning; ++k) if (IsIn(N + k, WaveCount, bEndless)) return true;
		return false;
	}
	bool IsPast(int32 N, int32 WaveCount) const { return Wave > 0 && WaveCount >= Wave && N > Wave; }
};

enum class EMapEvent : uint8 { Quiet, Soon, Now };
/** What changed in this step. Past: a round was picked up, or skipped, to a wave after the event, so its traces have to be there without it. */
enum class EMapEventNews : uint8 { None, Soon, Began, Ended, Past };

/** When a big event is seen coming, runs and is over. It knows nothing about the game, so it can be checked on its own. */
struct FMapEventClock
{
	EMapEvent Stage = EMapEvent::Quiet;
	/** Since it began. */
	float Seconds = 0.f;
	/** It was here in this round, so what it left behind is there. */
	bool bHappened = false;

	void Reset() { *this = FMapEventClock(); }
	/** For the F1 menu, in any wave. While it runs it starts over. */
	void StartNow() { bAsked = true; }
	bool IsAsked() const { return bAsked; }
	/** Ends it in the next step. */
	void StopNow() { if (Stage == EMapEvent::Now) bEnough = true; }

	/** N is the wave that is on, or the next one between waves. Call it once per step with the seconds that passed on the round's clock. */
	EMapEventNews Move(const FMapEventPlan& P, int32 N, int32 WaveCount, bool bEndless, bool bFighting, float Dt)
	{
		if (bAsked)
		{
			bAsked = bEnough = false; Wait = -1.f;
			if (bFighting && P.IsIn(N, WaveCount, bEndless)) Served = N;
			Stage = EMapEvent::Now; Seconds = 0.f; bHappened = true;
			return EMapEventNews::Began;
		}
		// A short wave can end before the countdown does. Never launch its
		// hazard during a break or in the next wave, including after a load.
		if (Wait >= 0.f && (!bFighting || N != Served)) Wait = -1.f;
		if (bFighting && Served != N && P.IsIn(N, WaveCount, bEndless)) { Served = N; Wait = 0.f; }
		if (Stage == EMapEvent::Now)
		{
			Seconds += Dt;
			if (!bEnough && Seconds < P.Seconds) return EMapEventNews::None;
			bEnough = false;
			Stage = EMapEvent::Quiet;
			return EMapEventNews::Ended;
		}
		if (Wait >= 0.f)
		{
			Wait += Dt;
			if (Wait >= P.Start)
			{
				Wait = -1.f;
				Stage = EMapEvent::Now; Seconds = 0.f; bHappened = true;
				return EMapEventNews::Began;
			}
		}
		if (!bHappened && Wait < 0.f && P.IsPast(N, WaveCount)) { bHappened = true; Stage = EMapEvent::Quiet; return EMapEventNews::Past; }
		const bool bSoon = (Wait >= 0.f || P.IsSoon(N, WaveCount, bEndless) || (Served != N && P.IsIn(N, WaveCount, bEndless)));
		const bool bNew = bSoon && Stage == EMapEvent::Quiet;
		Stage = bSoon ? EMapEvent::Soon : EMapEvent::Quiet;
		return bNew ? EMapEventNews::Soon : EMapEventNews::None;
	}

private:
	friend class FRoundSave;
	friend class AMapTricks;
	/** Seconds until it begins, counted up, or below zero while nothing is planned. The last wave it was planned for. */
	float Wait = -1.f;
	int32 Served = -1;
	bool bAsked = false, bEnough = false;
};
