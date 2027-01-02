#pragma once

#include "CoreMinimal.h"

class ARaceTrack;
struct FRacer;

/** What a rival can do to the player on purpose. */
enum class EHuntMove : uint8 { None, Ram, Tail, Squeeze, Block, Brake };

/** One rival's attack. It always starts with a moment in which it only gets into place, so it can be seen coming. */
struct FRaceAttack
{
	EHuntMove Move = EHuntMove::None;
	/** Seconds since it began, how many of them are the warning, and when it is over. */
	float Age = 0.f, Warn = 0.f, Most = 0.f, Late = 0.f;
	/** The side of the player it comes from: 1 right, -1 left. */
	float Side = 1.f;
	/** Where across the road it wants to be, and how fast it goes, in metres and m/s. */
	float Lane = 0.f, Speed = 0.f;
	bool bBoost = false, bBrake = false;
	/** Seconds until this rival may attack again, and for how long it is angry with the player. */
	float Rest = 0.f, Grudge = 0.f;

	bool IsOn() const { return Move != EHuntMove::None; }
	bool IsWarning() const { return IsOn() && Age < Warn; }
};

/**
 * Two things that make a race: how fast the rivals may go compared with the player, and who goes after the player when.
 * It only knows racers and their road, so a test without Unreal can use it as well. All numbers are in race_rules.csv and race_rivals.csv.
 */
class FRaceHunt
{
public:
	/** Before a start. The top speed of the player's car in this race, and the one it has in the garage, in m/s. Faster races raise only the first. And how much of all garage upgrades it has, 0 to 1. */
	void Reset(float InCarTop, float InGarageTop, float InUpgrades = 0.f);
	/** Once a frame, before the rivals think. Fight is how aggressive they are, Level how fast they are on their own, 1 for as fast as the player's car. */
	void Step(TArray<FRacer>& All, const ARaceTrack& Road, int32 PlayerId, float Clock, float Dt, float Fight, float Level);
	/** Sends one rival at the player right now, whoever is in the best place for it. For the F1 menu. */
	bool Send(TArray<FRacer>& All, const ARaceTrack& Road, int32 PlayerId, EHuntMove Move);

	/** How fast the player has been going lately, in m/s. Crashes, spins, stops and driving backwards don't count. */
	float GetNormal() const { return Normal; }
	/** What the rivals ahead go by: the same, or a little less while they give back a part of what a mistake cost. */
	float GetPace() const { return Pace; }
	/** How many metres the rivals ahead still give back for the player's last mistake. */
	float GetOwed() const { return Owed; }
	/** How much of UpgradeEdge counts on this course. */
	float Help = 1.f;
	/** How fast they go against this car next to the buggy, see FRaceData::CarOf. */
	float CarPace = 1.f;
	/** The race club: above 1 more of them attack at once and with shorter breaks, and all of them drive that much faster or slower. */
	float Mood = 1.f, Faster = 1.f;
	/** A loss keeps the original finish on the next try. A win counts for this course in any car. */
	bool bWonCourse = false;
	float SprintMetres() const;
	void SetCarTop(float Top, float InGarageTop, float InUpgrades = 0.f) { CarTop = Top; GarageTop = InGarageTop; Upgrades = InUpgrades; }
	/** What the rivals drive next to a car with these upgrades, as a share: they copy the player's speed but not all of what was bought. So every upgrade helps a little. */
	float Copied() const;
	/** How far before the finish the attacks on the player end. */
	float PeaceMetres() const;
	static const TCHAR* NameOf(EHuntMove Move);

	// For the reports, by move
	int32 Begun[6] = {}, Landed[6] = {};
	/** How often the player was wrecked or left the road within three seconds of a rival's hit or during an attack. */
	int32 TookOut = 0;

private:
	friend struct FRaceMoment;
	void FollowPlayer(const FRacer* Me, float Clock, float Dt);
	void SetSpeed(FRacer& X, const FRacer* Me, const ARaceTrack& Road, float Middle, float Level, float Dt) const;
	/** How well this move fits right now, 0 for not at all. */
	float Fits(const FRacer& X, const FRacer& Me, EHuntMove Move) const;
	void Begin(FRacer& X, const FRacer& Me, EHuntMove Move);
	void Go(FRacer& X, const FRacer& Me, float Dt);
	void End(FRacer& X, float Fight) const;

	/** How far behind the chase is at its full strength and how far ahead a lead is lost were found with the garage's own speeds. In faster races both grow along, so they take as many seconds as before. */
	float Farther() const { return FMath::Max(CarTop / FMath::Max(GarageTop, 1.f), 0.1f); }
	/** Fades from 1 to 0 before the sprint line, or before the finish if the sprint is off. */
	float HelpLeft(const FRacer* Me, const ARaceTrack& Road) const;

	float CarTop = 21.f, GarageTop = 21.f, Upgrades = 0.f, Normal = 19.f, Pace = 19.f;
	/** Of the player's last mistake: metres still to give back, metres given or owed altogether, and seconds of clean driving since. */
	float Owed = 0.f, Forgiven = 0.f, Clean = 100.f;
	float Break = 0.f, Next = 0.f;
	int32 Seen = -1, SeenHits = 0, SeenFalls = 0, SeenWipeouts = 0;
};
