#pragma once

#include "CoreMinimal.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

/** Where a car is at one moment, and how it moves. In cm, cm/s and radians a second. */
struct FCarMoment
{
	double T = 0.;
	FVector X = FVector::ZeroVector, V = FVector::ZeroVector, W = FVector::ZeroVector;
	FQuat R = FQuat::Identity;
};

/**
 * The last second of one car, step by step of its physics. In an online race every car has one.
 * The game that decides about a car reads the newest moment from it and sends that.
 * Everybody else drives the same car with the same physics and the same buttons. When the truth about a moment arrives, it's a little old, so it's compared with what this car
 * did back then. What was wrong then is still wrong now, and goes away over the next few steps, so nothing jumps.
 * Everything here runs under the lock that the car's physics holds.
 */
struct FRaceTape
{
	/** F1, page "Online race": how long a difference takes to get down to a third, in seconds, and from how many cm on it just jumps. */
	static inline float Soft = 0.10f, JumpFrom = 600.f;

	void Record(double T, const Chaos::FRigidBodyHandle_Internal& Body);
	void Clear() { Count = 0; LeftX = LeftV = LeftR = LeftW = FVector::ZeroVector; bJump = false; }
	bool Last(FCarMoment& Out) const { if (!Count) return false; Out = Past[(Count - 1) % Most].Is; return true; }
	/** The truth about this car at some moment. bFresh: it was put somewhere else, so don't glide there. */
	void Aim(const FCarMoment& Truth, bool bFresh);
	/** Right before each step of the physics. */
	void Correct(float Dt, Chaos::FRigidBodyHandle_Internal& Body);
	/** Don't believe anything from before this moment: this game has just pushed the car, and its owner doesn't know yet. */
	double Deaf = -1e9;

	// For measuring: the last differences, in cm
	double Off = 0., OffSum = 0., OffMost = 0.; int32 OffCount = 0, Jumps = 0;

private:
	static constexpr int32 Most = 180;
	/** What was added to the car by then, all in all. */
	struct FStep { FCarMoment Is; FVector AddX, AddV, AddR, AddW; };
	FStep Past[Most];
	int32 Count = 0;
	FVector AddX = FVector::ZeroVector, AddV = FVector::ZeroVector, AddR = FVector::ZeroVector, AddW = FVector::ZeroVector;
	FVector LeftX = FVector::ZeroVector, LeftV = FVector::ZeroVector, LeftR = FVector::ZeroVector, LeftW = FVector::ZeroVector;
	bool bJump = false;
	FCarMoment JumpTo;
};
