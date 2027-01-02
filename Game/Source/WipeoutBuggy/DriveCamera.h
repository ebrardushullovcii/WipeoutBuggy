#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;
class ACrowd;
struct FSurfer;

/** Which camera a round uses while driving. The order is the one in the settings, so new ones go to the end. */
enum class EDriveCamera : uint8 { Behind, Look, Crowd, Count };

/**
 * Turns the usual camera around the car, so the player can watch a fight without driving into it.
 * It only says how far. ABuggyPawn::MoveCamera still places the camera and keeps it out of walls and hills, and starts from the car's own distance, height and width.
 * Nothing here ever reaches the steering. With the usual camera everything is 0, and the picture is the same as before.
 */
class FDriveCamera
{
public:
	// ---- F1. Metres, seconds and degrees
	/** The mouse at 100%, in degrees for each point it moves, and the stick held all the way. */
	static inline float MouseTurns = 0.12f, StickTurns = 170.f;
	/** Free look: the view stays on what you look at while the car turns below it, until it swings back. */
	static inline bool bHoldStill = true;
	static inline float BackSoft = 0.45f;
	/** Free look holds still against the car's turning from this many degrees on. Looking nearly straight ahead goes along with the car, or a mouse bumped in a bend would leave the road. */
	static inline float StillFrom = 20.f;
	/** Free look: a hand that only rests on the mouse moves nothing. The view starts to turn after this many degrees at once. */
	static inline float Bump = 3.f;
	/** Free look: where a wall or a rock takes the room, the camera looks for more of it higher up. */
	static inline bool bOverWalls = true;
	/** Look behind: how far above the car the camera sits and how far behind its tail, both in metres, and how much it looks down. The car and its weapons are behind the lens then. */
	static inline float BehindHigh = 2.9f, BehindBack = 0.2f, BehindDown = 9.f;
	/** Crowd: how far away a group may be, how many make one, how far and how fast the view turns, and how softly. */
	static inline float Range = 65.f, Fewest = 5.f, MostTurn = 180.f, TurnSpeed = 100.f, Soft = 0.5f, Glance = 1.8f;
	/** Where the group ends up in the picture: 0 in the middle, 1 at the edge. Farther out means less turning. */
	static inline float Edge = 0.5f;
	/** Turned all the way, the camera is this much farther away, higher and wider. */
	static inline float Farther = 0.3f, Higher = 0.6f, Wider = 6.f;
	/** Turned away, the picture moves ahead of the car by this many seconds of driving, so the road stays in it. */
	static inline float RoadSeconds = 0.45f;
	/** It stays with a group for at least this long, and another one has to be this much bigger. */
	static inline float Stays = 3.f, Bigger = 0.6f;

	/** In the middle of a thick crowd every camera lifts and pulls back, so no surfer stands in front of the lens. Surfers within so many metres count:
	 *  it starts at ThickFrom of them and is all the way at ThickFull. Then the camera is this much farther away and higher. */
	static inline float ThickWithin = 14.f, ThickFrom = 12.f, ThickFull = 60.f, ThickFarther = 0.19f, ThickHigher = 0.31f, ThickSoft = 1.2f;

	static const TCHAR* NameOf(EDriveCamera Which);
	/** The one the player picked, or the crowd one for as long as its key is down. */
	EDriveCamera Now() const;
	/** The next one in the list, and a line at the top of the screen that says which. */
	static void Next(const ABuggyPawn& Car);

	// ---- from the controller, every frame. All false and 0 while a menu has the mouse
	/** The key for the crowd camera is down. */
	bool bCrowdKey = false;
	/** The key for looking behind is down. It counts in rounds and races, whichever camera is on. */
	bool bBehindKey = false;
	/** For tests and the F1 menu: as if that key was held. */
	static inline bool bHoldBehind = false;
	/** For tests that compare views: so many times the distance and the height. */
	static inline float TestFar = 1.f, TestHigh = 1.f;
	/** Something is being thrown. The view doesn't swing back until it's gone, and once the player turns it, the car's own turning no longer moves it. */
	bool bAiming = false;
	/** Mouse points to the right and up, and the right stick from -1 to 1. */
	FVector2f Mouse = FVector2f::ZeroVector, Stick = FVector2f::ZeroVector;

	// ---- for ABuggyPawn::MoveCamera
	/** What the usual camera would do right now, in cm and degrees. */
	struct FUsual { FVector Way = FVector::ForwardVector; float Distance = 840.f, Height = 470.f, Fov = 90.f; };
	/** Room says how much of the way from the car to the camera is free when it is turned this far, from 0 to 1. */
	void Move(const ABuggyPawn& Car, const FUsual& Usual, bool bCut, float Dt, TFunctionRef<float(float)> Room);
	/** Degrees around the car, right is positive, and up. */
	float Turned() const { return bBehind ? 180.f : Yaw; }
	float Lifted() const { return Up + Over + BossUp; }
	/** Only what the player did, without the help over walls. */
	float Tilted() const { return Up; }
	/** The camera looks straight back right now. It began or ended in this picture when that's a cut. */
	bool IsBehind() const { return bBehind; }
	bool IsCut() const { return bFlipped; }
	/** Whoever throws something now means those behind the car. */
	bool LooksBack() const { return FMath::Abs(Turned()) > 110.f; }
	/** For the camera's distance and height. */
	float Away() const { return 1.f + Farther * Share + ThickFarther * Thick; }
	float High() const { return 1.f + Higher * Share + ThickHigher * Thick; }
	float Wide() const { return Wider * Share; }
	/** The whole picture moves this far ahead of the car, in cm. */
	const FVector& Ahead() const { return Lead; }

	// ---- for the F1 menu and tests
	/** How many surfers it watches, and where. 0 when there's no group close enough. */
	int32 Watched() const { return bHasGroup ? Many : 0; }
	FVector2f WatchedAt() const { return Group; }
	/** Surfers right around the car, counted four times a second, and how far the camera has lifted for them, from 0 to 1. */
	int32 AroundCar() const { return Close; }
	float LiftedForCrowd() const { return Thick; }
	/** After Move: makes way for a boss between the car and the camera. Eye says where the camera sits right now, with everything that turns and lifts it. */
	void MakeWay(const ABuggyPawn& Car, const FVector& Aim, bool bCut, TFunctionRef<FVector()> Eye);
	/** How much of the way to the camera is left for it, when rising alone doesn't do. */
	float BossRoom() const { return BossPull; }
	/** For a boss: how far it has risen and how far it stands aside, in degrees. */
	float BossRisen() const { return BossUp; }
	float BossAside() const { return bBehind ? 0.f : BossSide; }
	/** How often it went from one group to another. */
	int32 Changes = 0;
	/** -DriveCamera=look or crowd, for test rounds, which don't read the player's settings. -DriveCameraStick=0.5 also holds the stick there. */
	static bool Forced(EDriveCamera& Which, float& Held);

private:
	struct FFound { FVector2f At = FVector2f::ZeroVector; float Heads = 0.f, Worth = 0.f; int32 Count = 0; };
	/** Everybody around a spot, and how much they are worth looking at. */
	FFound Around(ACrowd& Crowd, const FVector2f& At, const FVector2f& CarAt) const;
	FFound Best(ACrowd& Crowd, const FVector2f& CarAt) const;
	void Choose(ACrowd* Crowd, const FVector2f& CarAt, float Dt);
	/** How far to turn so that the group is in the picture, and no farther. */
	float TurnFor(const FVector2f& CarAt, float Heading, const FUsual& Usual) const;
	void LookAround(float Real, float CarTurned, float MinUp, float MaxUp);

	float Yaw = 0.f, YawRate = 0.f, Up = 0.f, UpRate = 0.f, Share = 0.f, ShareRate = 0.f;
	FVector Lead = FVector::ZeroVector;
	/** Free look: where the player wants it, since when nobody touched it, and what a resting mouse has moved so far. */
	float WantYaw = 0.f, WantUp = 0.f, Idle = 100.f;
	FVector2f Bumped = FVector2f::ZeroVector;
	/** How much higher it goes to look over a wall. */
	float Over = 0.f, OverRate = 0.f, WantOver = 0.f, OverAgain = 0.f;
	bool bBehind = false, bFlipped = false;
	float WasHeading = 0.f;

	bool bHasGroup = false;
	FVector2f Group = FVector2f::ZeroVector, SmoothGroup = FVector2f::ZeroVector;
	int32 Many = 0;
	float LookAgain = 0.f, With = 0.f, Alone = 0.f, Rival = 0.f, Blocked = 180.f, Quick = 0.f;
	int32 Close = 0;
	float Thick = 0.f, ThickRate = 0.f, CountAgain = 0.f;
	/** The most surfers lately who stood between the camera and the car. It sinks slowly, or the camera would come down as soon as it sees over them, and go up again. */
	float InTheWay = 0.f;
	/** For a boss: how far it has risen, how far it wants to, and how close it comes. */
	float BossUp = 0.f, BossUpRate = 0.f, WantBossUp = 0.f, BossPull = 1.f, BossAgain = 0.f;
	float BossSide = 0.f, BossSideRate = 0.f, WantBossSide = 0.f, BossCalm = 0.f;
};
