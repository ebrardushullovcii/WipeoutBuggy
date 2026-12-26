#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "UObject/ObjectKey.h"
#include "UObject/SoftObjectPath.h"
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
	/** Reads the table and loads either the race's sounds or everyone else's. */
	void Open(AActor* InPlace, bool bRace);
	/** From the F1 menu. */
	static inline float MusicVolume = 1.f, EffectVolume = 1.f;
	/** F1 "What costs speed": 10 Hz combined crowd audio scan, silent loop skip and cached volume updates. */
	static inline bool bFast = true;
	/** At least this many seconds between two lines of a driver. Only a cry of pain comes right away. */
	static inline float DriverPause = 4.f;
	/** For films made without speakers: every sound that would start, so it can be mixed in afterwards. */
	static inline TFunction<void(const FString& File, const FVector* At, float Volume, float Pitch)> Heard;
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
	// ---- for the drivers' lines, see DriverVoice.h. Open leaves their files where they are, because only one driver talks
	/** Its files come in the background and stay. */
	void Fetch(FName Name);
	/** A new round or race starts on the same board: whoever still talks and what belongs to the old one stops. */
	void EndRunAudio();
	/** In the table, and imported. */
	bool IsThere(FName Name) const { return All.Contains(Name); }
	/** It would play right now: the files are here and nobody of its group has just talked. */
	bool IsReady(FName Name);
	/** From the F1 menu: right now, whatever the pauses say. False when it isn't there. */
	bool PreviewDriver(FName Name, float Volume);
	/** Loops and music follow what is going on. */
	void Follow(float Dt);

protected:
	struct FSound
	{
		TArray<FSoftObjectPath> Files;
		bool bLoop = false, bAlways = false, bMusic = false;
		int32 Most = 3, Last = -1, Next = -1;
		float Gap = 0.f, Pitch = 0.f, LastVol = -1.f, Level = 0.f;
		/** Sounds that belong together. GroupGap: how long after any of them this one has to wait. */
		FName Group;
		float GroupGap = 0.f;
		double Started = -100.0;
		TArray<TWeakObjectPtr<UAudioComponent>> Now;
	};
	FSound* Find(FName Name);
	/** One of its files. If it isn't here yet, it's loaded on the spot, which holds up the picture. Only for before the first one. */
	USoundWave* LoadedFile(const FSound& S, int32 Index);
	/** The same, but one that isn't here yet comes in the background, and this gives nothing until then. */
	USoundWave* FileIfHere(const FSound& S, int32 Index);
	TSharedPtr<struct FStreamableHandle> Coming;
	/** Those that somebody wanted before they were here. */
	TMap<FSoftObjectPath, TSharedPtr<struct FStreamableHandle>> Wanted;
	/** The last step of Start: a voice for this file. */
	void Voice(FName Name, USoundWave* Wave, const FVector* At, float Volume, float Tone, float From);
	UAudioComponent* AcquireVoice();
	void Start(FName Name, const FVector* At, float Volume, float Pitch = 1.f, float Delay = 0.f, float From = 0.f);
	void Loop(FName Name, float Want, float Dt, float Rate = 3.f);
	void Music(float Dt);
	/** The map, or the race while one runs. */
	FName PlaceName() const;
	/** What the place itself sounds like. */
	void Surroundings(float Level, float Dt);
	/** Loads a loop that Open left out because it belongs to another map. False when it isn't imported. */
	bool Bring(FName Name);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	/** Whose world the sounds play in. */
	UPROPERTY() TObjectPtr<AActor> Place;
	/** Those that had to be loaded on the spot. */
	UPROPERTY() TArray<TObjectPtr<USoundWave>> Keep;
	UPROPERTY() TObjectPtr<USoundAttenuation> Far;
	UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> VoicePool;
	/** Which sound each voice of the pool played last. */
	TMap<TObjectKey<UAudioComponent>, FName> VoicePlays;
	TMap<FName, FSound> All;
	TSet<FName> Missing;
	/** The piece of battle music that is playing, the one the map asked for last, and the wave it was chosen for. */
	int32 Piece = -1, PieceAsked = -1;
	double PieceSince = -1.0;
	/** Everything that Start has started and that may still be playing, so nobody has to go through all sounds for it. */
	struct FVoice { TWeakObjectPtr<UAudioComponent> Sound; FName Group; };
	TArray<FVoice> Voices;
	/** Groups whose sounds wait for each other, and when the last one of each started. */
	TMap<FName, double> Groups;
	bool bCrit = false;
	int32 XpStep = 0, BumperStep = 0, FoamStep = 0;
	double FoamAt = -100.0;
	double XpAt = -100.0, LayerOpened[4] = {}, MusicFrom = -1.0;
	float DuckTime = 0.f;
	float CrowdScanTimer = 0.f;
	int32 CachedNearCar = 0, CachedWildNear = 0;
};
