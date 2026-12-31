#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/**
 * Drives Road Trip like somebody at the keyboard would, for films and tests: looks some metres ahead, picks a way through the crowd, keeps off what is marked on the ground and off walls,
 * takes stars along, drifts through tight turns, saves its boost and backs out when it is stuck.
 */
struct FTripDriver
{
	void Drive(ARoadTrip& Trip, float Dt);
	/** Seconds until it swings the car round once, also when nothing asks for it. 0 never does. */
	float DriftEvery = 0.f;
	/** The kind of land it would like to stay in, or none. */
	int32 Home = INDEX_NONE;
	/** How often it had to back out, and how long it slid. */
	int32 Backed = 0;
	float Slid = 0.f;

private:
	float Steer = 0.f, Hand = 0.f, Think = 0.f, Slow = 0.f, Back = 0.f, Slide = 0.f, Rest = 1.f, Next = 0.f, Side = 1.f, Look = 0.f;
	/** The hump it's heading for, to fly off it. */
	FVector2D Hump = FVector2D::ZeroVector;
	bool bHump = false, bRunUp = false;
};
