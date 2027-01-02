#pragma once

#include "CoreMinimal.h"
#include "Math/RandomStream.h"
#include "Subsystems/WorldSubsystem.h"
#include "DriverVoice.generated.h"

class ARaceDirector;
class ARoundGame;
class USoundBoard;
struct FBuggyState;

/** When a driver says something. The files are called after them: nana_nitro_boost_01. */
enum class EDriverLine : uint8 { Start, Boost, Jump, Ouch, Win, Lose, Num };

/**
 * Lets the player's driver talk, in rounds and races alike: when it starts, at a boost, on the way up to a big jump, when it hurts, and at the end.
 * It only watches the car and the clock, so neither the round nor the race knows about it. When which line belongs is in art/sound/README.md under Drivers.
 * A driver whose lines aren't imported stays quiet.
 */
UCLASS()
class UDriverVoice : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDriverVoice, STATGROUP_Tickables); }

	/** "NanaNitro" and Boost make nana_nitro_boost. None for somebody without a voice. */
	static FName Line(FName Driver, EDriverLine What);
	/** On the menu's pages: the start line of whoever was picked. A new one cuts the last one off. False when they have none or shouldn't talk. */
	static bool Hello(UObject* World, FName Driver);
	/** From the F1 menu: right now, whatever the pauses say. False when it isn't imported. */
	bool Now(EDriverLine What);

	// ---- for the F1 menu
	/** On top of the loudness in the settings. */
	static inline float Loud = 1.f;
	/** How many boosts and hits get a line. */
	static inline float BoostShare = 0.5f, OuchShare = 0.33f;
	/** Jumps at least this long, in seconds. */
	static inline float JumpSeconds = 1.2f;
	/** At least this long between two cries of pain, so a crowd doesn't make it a concert. */
	static inline float OuchPause = 12.f;

private:
	/** What it needs to know about the car, the same for a round and a race. */
	struct FSeen { FName Driver; USoundBoard* Board = nullptr; const FBuggyState* Car = nullptr; float Health = 0.f, Gravity = 1.f; bool bDriving = false; };
	/** A new round or race: nothing from the one before is still to be said. */
	void ResetRun(float Health)
	{
		Next = EDriverLine::Num;
		SinceStart = 0.f; SinceBoost = SinceOuch = 100.f;
		HealthWas = Health; bJumpSeen = false;
	}
	/** Later, but only if it's possible within a moment. A start that comes too late says nothing. */
	void Soon(EDriverLine What, float Seconds, float Patience) { Next = What; Wait = Seconds; Left = Patience; }
	bool Say(const FSeen& S, EDriverLine What);
	bool Look(FSeen& S);
	void Drive(const FSeen& S, float Dt);

	FRandomStream Dice{ int32(FPlatformTime::Cycles()) };
	TWeakObjectPtr<USoundBoard> Asked;
	FName AskedFor;
	EDriverLine Next = EDriverLine::Num;
	float Wait = 0.f, Left = 0.f, SinceOuch = 100.f, SinceBoost = 100.f, SinceStart = 0.f, HealthWas = 0.f, SleepAccum = 0.f;
	double BeganWas = -1.0;
	int32 RunWas = -1;
	bool bOverWas = false, bJumpSeen = false;
};
