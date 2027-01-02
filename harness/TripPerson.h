#pragma once
// Human-like Road Trip drivers: sees only what is in the camera picture, reacts after 0.25 to 0.5 s,
// steers with a keyboard (-1 / 0 / +1), looks at one thing at a time, drives by mistake into things,
// picks cards by what sounds fun, and forgets the driver's special.
// Three profiles: evening (a first evening), regular (a regular), fan (a fan of the genre).
#include "CoreMinimal.h"
#include <memory>

class ARoadTrip;

enum class EPersonKind : uint8
{
	None,
	Evening,
	Regular,
	Fan
};

struct FPersonStats
{
	int32 Frames = 0;
	int32 OffscreenDangers = 0;
	int32 LateDangers = 0;
	int32 TunnelMisses = 0;
	int32 Mistakes = 0;
	int32 FocusSwitches = 0;
	int32 KeySteerChanges = 0;
	int32 SpecialsUsed = 0;
	float SpecialReadySeconds = 0.f;
	int32 CardsPicked = 0;
	int32 FunCardsPicked = 0;
	int32 RerollsUsed = 0;
};

struct FTripPerson
{
	FName Who = "regular";
	FRandomStream Dice = FRandomStream(1);
	FPersonStats Stats;

	FTripPerson();
	~FTripPerson();
	FTripPerson(FTripPerson&&) noexcept;
	FTripPerson& operator=(FTripPerson&&) noexcept;

	static EPersonKind Parse(FName Name);
	static bool IsPerson(FName Name) { return Parse(Name) != EPersonKind::None; }

	void Reset(FName Name, int32 Seed);
	void Drive(ARoadTrip& Trip, float Dt);
	int32 PickCard(ARoadTrip& Trip);

private:
	struct FImpl;
	std::unique_ptr<FImpl> Impl;
};
