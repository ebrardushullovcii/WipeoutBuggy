#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "SoundBoard.generated.h"

class ARoundGame;
class UAudioComponent;
class USoundAttenuation;
class USoundWave;

/**
 * Plays the game's sounds by event name. Which files that means, how many may play at once and how often comes from
 * the art folder's sound table (Content/Data/sounds.csv), so new or better files need no code. Missing files stay silent.
 */
UCLASS()
class USoundBoard : public UObject
{
	GENERATED_BODY()

public:
	void Setup(ARoundGame* InRound);
	/** From the F1 menu. */
	static inline float MusicVolume = 1.f, EffectVolume = 1.f;
	// ---- for the dam's finale
	/** How loud the round's own music is. */
	static inline float Hush = 1.f;
	/** The boss layer plays before there is a boss. */
	static inline bool bBossEarly = false;
	/** Somebody else plays the end of the round, so it stays quiet here. */
	static inline bool bOwnEnd = false;
	/** More loops, by their names in sounds.csv, and how loud each one should be. */
	static inline TMap<FName, float> Extra;
	/** At a place in the world, or everywhere when there is none. A name from sounds.csv works as well, and "king_burp#2" is its second version. */
	void Play(FName Event, const FVector* At = nullptr, float Volume = 1.f, float Pitch = 1.f);
	/** Loops and music follow what is going on. */
	void Follow(float Dt);

private:
	struct FSound
	{
		TArray<TObjectPtr<USoundWave>> Files;
		bool bLoop = false, bAlways = false;
		int32 Most = 3, Last = -1, Next = -1;
		float Gap = 0.f, Pitch = 0.f;
		double Started = -100.0;
		TArray<TWeakObjectPtr<UAudioComponent>> Now;
	};
	FSound* Find(FName Name);
	void Start(FName Name, const FVector* At, float Volume, float Pitch = 1.f, float Delay = 0.f, float From = 0.f);
	void Loop(FName Name, float Want, float Dt, float Rate = 3.f);
	void Music(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TArray<TObjectPtr<USoundWave>> Keep;
	UPROPERTY() TObjectPtr<USoundAttenuation> Far;
	UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops;
	TMap<FName, float> LoopLevel;
	TMap<FName, FSound> All;
	bool bCrit = false;
	int32 XpStep = 0, BumperStep = 0;
	double XpAt = -100.0, LayerOpened[4] = {}, MusicFrom = -1.0;
	float DuckTime = 0.f;
};
