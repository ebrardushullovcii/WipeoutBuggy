#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FSurfer;
struct FTripDanger;

/** What has to be heard on a Road Trip, and how loud the crowd may be meanwhile. Which sounds a moment has is in TripCues.inl. */
struct TripSound
{
	/** F1: how loud whatever matters is, what is left of the crowd meanwhile, how many sounds of the crowd and the weapons there are in a second, and how loud the cards of a new level open. */
	static inline float Clear = 1.25f, Below = .45f, Most = 20.f, Level = 1.f;
	/** F1: how often one and the same of them may be heard in a second, the nearest first, and how loud your driver is. */
	static inline float Same = 3.f, Voice = 1.5f;
	/** F1: how much quieter a sound gets that was heard again and again in the last minute. 0 is not at all. */
	static inline float Tired = .55f;
	/** From now on this trip has the last word about its sounds. */
	static void Setup(ARoadTrip& Trip);
	/** From where it happens, but never farther than one hears well. */
	static void Near(ARoadTrip& Trip, FName Sound, const FVector& At, float Volume = 1.f, float Pitch = 1.f);
	// ---- bosses
	static void Comes(ARoadTrip& Trip, FName Boss);
	static void Angry(ARoadTrip& Trip, const FSurfer& Boss);
	/** The ground lights up for one of his moves. Which beat of it, from 0. */
	static void Warns(ARoadTrip& Trip, const FSurfer& Boss, FName Act, int32 Beat = 0);
	/** What was marked on the ground comes down. */
	static void Lands(ARoadTrip& Trip, const FTripDanger& Danger);
	/** Something to play from F1. */
	struct FMoment { const TCHAR* Label; FName Sound; };
	static const TArray<FMoment>& Moments();
	/** The same for the weapons and merges only Road Trip has. */
	static const TArray<FMoment>& Weapons();
};
