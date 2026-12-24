#pragma once

#include "CoreMinimal.h"
#include "SpeedTest.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;

/**
 * Which camera a speed test scene is seen through, so that a film and its frame rate come from the same view.
 * Compare-Looks.ps1 uses it. Races keep their own camera.
 *
 *   -SpeedCam=drive   the player's own driving camera, also without a film
 *   -SpeedCam=fly     flies a slow circle around the fight: near and far, low and high. In towers_35 it flies from far
 *                     over the towers down between them and out again
 *   -SpeedCam=auto    drive on the eight map scenes, fly everywhere else
 *   -SpeedCamCircle=14  seconds for one circle, or for one flight over the towers
 *
 * Without it nothing changes: the fixed test camera, or the driving camera with -SpeedVideo=.
 * The same choice is on the F1 page "Speed test".
 */
struct FSpeedCam
{
	enum EMode : int32 { AsUsual = 0, Drive, Fly, Auto };
	static inline int32 Mode = AsUsual;
	/** Seconds for one circle of the flying camera, or for one flight over the towers. */
	static inline float CircleSeconds = 14.f;

	/** Every frame of a scene with a round, after the car's own loop. */
	static void Frame(ARoundController* Player, ARoundGame* Round, const ABuggyPawn* Car, const ASpeedTest::FSceneInfo& Scene, float Clock, float Dt);
};
