#pragma once

#include "CoreMinimal.h"
#include "SmallShapes.h"
#include "SmallSurprises.h"

/**
 * What the small surprises of the five new maps share: the ship, the corn field, the airport, the moon and the ski valley. docs/small-surprises-new-maps.md is the guide.
 * None of them has a fixed place. Each one looks for free ground near the car when it starts, so a changed map can't break it.
 */
namespace SmallNew
{
	/** Turns something whose own front is +X so that it looks along this yaw. */
	inline FQuat Facing(float Yaw) { return FQuat(FVector::UpVector, FMath::DegreesToRadians((double)Yaw)); }
	inline float YawOf(const FVector2f& Way) { return FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); }

	/** Free and fairly level ground with so many cm of room around it: nothing in the way, no tower, not at the tank. */
	bool IsOpen(const ARoundGame& Game, const FVector2f& At, float Room);
	/** Such a place between Least and Most cm from the car, straight ahead of it if that works, otherwise as close to that as possible. False when there is none. */
	bool OpenGround(const ARoundGame& Game, float Least, float Most, float Room, FVector& At);
	/** The car is within so many cm of a place, and not far above or below it. A bigger car reaches a little farther. */
	bool CarWithin(const ARoundGame& Game, const FVector& At, float Reach, float High = 450.f);
	/** XP for the car, as stars that lie right around it. */
	void Pay(ARoundGame& Game, float Worth);
	/** The open road closest to the car, and a place on it so many metres ahead of the car, the way the car looks. Metres along the road count up towards the tank. It keeps Room metres and more away from both ends: the landing place, and the tank with everybody around it. False when no road is long enough or, unless it is forced, close enough. */
	bool RoadAhead(const ARoundGame& Game, float Lead, float Room, bool bForced, int32& Road, float& Along);
	/** Level with the ground there, from the crowd's own map of it: cheap enough for every picture. Z is the answer where there is no such map. */
	FVector OnGround(const ARoundGame& Game, const FVector2f& At, double Z);
	/** What a hit takes that is worth this share of a basic surfer's health in this wave. */
	float HitWorth(const ARoundGame& Game, float Share);
	/** Hits one surfer in the player's name, like something thrown from the car, and sits him down if he is still there. Nothing for anybody in the air. False if he wasn't touched. */
	bool Bump(ARoundGame& Game, FSurfer& S, float Damage, FName What, const FVector& Speed);
	/** Where to put the car to look at a place, for the F1 menu. */
	void LookAt(const ARoundGame& Game, const FVector& Place, float From, FVector2f& At, FVector2f& Look);
}

/** What all of them are: no fixed place, no animals from art/wildlife, and plain shapes until their models are imported. */
class FSmallNewSurprise : public FSmallSurprise
{
public:
	virtual bool UsesWild() const override { return false; }
	virtual bool CanStandIn() const override { return true; }
	virtual bool Lookout(FVector2f& At, FVector2f& Look) const override
	{
		if (!bRuns) return false;
		SmallNew::LookAt(*InGame, Place, 1400.f, At, Look);
		return true;
	}

protected:
	/** Call at the end of a Start() that worked, and in Stop(). */
	void Runs(ARoundGame& Game, const FVector& Where) { bRuns = true; InGame = &Game; Place = Where; }
	void Over() { bRuns = false; InGame = nullptr; }

	/** Where it is, for the F1 menu and for the arrow. */
	FVector Place = FVector::ZeroVector;
	bool bRuns = false;

private:
	const ARoundGame* InGame = nullptr;
};
