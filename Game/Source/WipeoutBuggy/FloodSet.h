#pragma once

#include "CoreMinimal.h"

class ACrowd;
class ARoundGame;
struct FDamageFrom;
struct FSurfer;

/**
 * Lets a crowd reach the car although its weapons clear everything in sight. Two switches, both in rules.csv and on the F1 page Crowd:
 *
 * Boards. The first hit of a car's weapon that would beat a plain surfer far from the car only smashes his board. He tumbles, gets up and comes for the car.
 * For a few seconds nothing from the car beats him out there. Close to the car every hit counts, and so does every throw and every ram.
 * Whatever hits him in those seconds is seen all the same: he hops along on hot feet, straight at the car.
 * Without his board he also hits the tank, towers and the car softer, or everybody who lives longer would end up as damage to the tank.
 * A tower beats him as always, except around the car: there the board takes its hit too, or the towers would clear the place the car is heading for.
 *
 * Sets. Waves of the sea come in sets, with calm water in between. While a set is in, boards count and everybody around turns to the car. In between it's as before.
 */
struct FFloodSet
{
	/** From F1. Below 0 the number in rules.csv counts. */
	static inline float BoardsTry = -1.f, NearTry = -1.f, SecondsTry = -1.f, EveryTry = -1.f, LastsTry = -1.f, ReachTry = -1.f, TowersTry = -1.f, HitsTry = -1.f;
	/** The board flies off in two halves, and whoever is hit without one hops. Only the picture and the sound. */
	static inline bool bShown = true;

	static float Boards();
	/** Whether boards count right now: always without sets, otherwise while one is in. */
	static bool IsIn(const ARoundGame& Round, double Now);
	/** How far from the car everybody turns to it, in metres. 0 while no set is in. */
	static float Reach(const ARoundGame& Round, double Now);
	/** True when this hit only costs him his board, or nothing at all because he lost it a moment ago. Damage is what the hit would take. */
	static bool Saves(ACrowd& Crowd, ARoundGame& Round, FSurfer& S, float Damage, const FDamageFrom& From, double Now);
};
