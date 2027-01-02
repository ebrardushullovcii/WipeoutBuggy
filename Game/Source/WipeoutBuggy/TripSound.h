#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** One row of data/trip_sound.csv: which existing sound plays for a Road Trip event, how loud, and how often. */
struct FTripSoundCue
{
	FName Event;
	FName Sound;
	float Volume = 1.f;
	float Pitch = 1.f;
	float MinGap = 0.f;
	int32 MaxPerMin = 0;
	FName Category;
	float Duck = 0.f;
};

/**
 * Sound routing, anti-fatigue rate caps, boss sign dispatch, and Road-Trip-only mix priority.
 * Does nothing outside Road Trip so normal rounds and races stay identical.
 */
namespace TripSound
{
	/** All rows from data/trip_sound.csv. */
	const TArray<FTripSoundCue>& All();
	const FTripSoundCue* Find(FName Event);
	void Reload();

	/** True only while an ARoadTrip is running. SoundBoard uses this to leave normal rounds untouched. */
	bool Active();
	void Begin(ARoadTrip& Trip);
	void End();
	void Step(float Dt);

	/** Plays a Road Trip event from data/trip_sound.csv (2D when At is null, 3D otherwise). Returns true when sent to USoundBoard. */
	bool Play(ARoadTrip& Trip, FName Event, const FVector* At = nullptr, float VolumeScale = 1.f, float PitchScale = 1.f);
	bool Play2D(ARoadTrip& Trip, FName Event, float VolumeScale = 1.f, float PitchScale = 1.f);
	bool PlayAt(ARoadTrip& Trip, FName Event, const FVector& At, float VolumeScale = 1.f, float PitchScale = 1.f);

	/** Per-boss arrivals, anger transitions, and move/pattern signs. */
	void BossArrive(ARoadTrip& Trip, FName BossName);
	void BossPhase(ARoadTrip& Trip, FName BossName, const FVector& At);
	void BossSign(ARoadTrip& Trip, FName BossName, FName Act, const FVector& At);
	void BossOpen(ARoadTrip& Trip, FName BossName, const FVector& At);
	void BossDefeat(ARoadTrip& Trip, FName BossName);

	/** Signature sound for each of the 15 drivers' specials. */
	void Special(ARoadTrip& Trip, FName Driver, const FVector& At);
	/** Per-land hazard cue for TripLands.cpp. */
	void LandHazard(ARoadTrip& Trip, FName Hazard);

	/** Road-Trip-only mix helpers called from USoundBoard (return 1.f / true when Active() is false). */
	float CrowdLoopScale(float CrowdEase);
	float CrowdShotScale(float CrowdEase);
	float CrowdGapScale(float CrowdEase);
	float DriverVoiceScale(float CrowdEase);
	float HitScale(float CrowdEase);
	bool AllowBoardSound(FName Name, double Now);
	void NoteDriverVoice();

	// ---- F1 live settings (resettable, persisted)
	inline float MixGain = 1.f;
	inline float BossSignBoostDb = 3.5f;
	inline float DriverVoiceBoostDb = 11.5f;
	inline float CrowdEaseFloor = 0.28f;
	inline float CrowdDuckDb = -6.f;
	inline float FatigueCapScale = 1.f;
}
