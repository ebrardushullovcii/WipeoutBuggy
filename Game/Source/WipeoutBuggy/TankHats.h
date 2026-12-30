#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoundGame;
class FJsonObject;

/** One line of data/tank_hats.csv. */
struct FHatInfo
{
	FName Name, Map, Goal;
	/** The boss who has to be beaten for it. */
	FName Foe;
	FString DisplayName, What, Icon;
	int32 Amount = 0;
	/** False while something it needs isn't in the game yet. Then nobody hears about it. */
	bool bReady = false;
	FName Piece;
};

/**
 * Hats for High Tide, the water tank: nine on the first three maps, and more on the newer ones. You win each one for one silly thing, and pick in the garage which one it wears. They do nothing else.
 * The hats you have are the player's, in Hats.json beside the profile. The rest here belongs to one round: how far you are, and where the hat sits right now.
 * The art and the three places for it are in art/tank-hats/README.md.
 */
class FTankHats
{
public:
	void Reset();
	/** Prepare the equipped hat and any this level can award. Called again for a manual choice. */
	void Prepare(ARoundGame& Game, bool bOpening = false);
	bool Available(ARoundGame& Game, const FHatInfo& H) const;
	void Advance(ARoundGame& Game);
	/** Only an actual launch counts. Driving past or jumping nearby does not. */
	void SpatOut() { ++Spat; }
	void Draw(ARoundGame& Game, FPropArt& Art);
	/** For a saved round: how far you are with the ones that count over a whole round. */
	void Save(FJsonObject& Into) const;
	void Load(const FJsonObject& From);
	/** Pressed flat, up in the air, and down again. */
	void Bounce() { bBounce = true; }

	// ---- the collection
	static const TArray<FHatInfo>& All();
	static const FHatInfo* Find(FName Hat) { return All().FindByPredicate([Hat](const FHatInfo& H) { return H.Name == Hat; }); }
	static bool Owns(FName Hat);
	static int32 Owned();
	/** None for a tank without a hat. */
	static FName Worn();
	static void Wear(FName Hat);
	/** Gives one or takes it away again. */
	static void SetOwned(FName Hat, bool bHas);
	/** A fresh start: none at all. The old file is kept aside. */
	static void ForgetAll();
	/** For the F1 menu, before it changes what belongs to the player. */
	static void KeepCopy();
	static bool Unsaved();
	static void RetrySave();
	/** For the goals of the five newer maps: whoever sees it happen counts it here, under the name in the Goal column. The hat is won once Amount is reached. The count belongs to one round and is saved with it. */
	static void Add(FName Goal, int32 HowMany = 1) { More.FindOrAdd(Goal) += HowMany; }
	/** The same for a goal that counts the best try: only a higher number replaces the last one. */
	static void Best(FName Goal, int32 HowMany) { int32& Most = More.FindOrAdd(Goal); Most = FMath::Max(Most, HowMany); }
	/** One line for each hat won in the round that just ended, for its results. */
	static TArray<FString> NewLines();
	/** Endless has its own result screen. Leave the previous announcements on the win. */
	static void StartEndless() { Fresh.Reset(); }
	/** "17 of 25", for the F1 menu. */
	FString Told(const ARoundGame& Game, const FHatInfo& Hat) const;

	// ---- what other files tell it, one line each
	/** From ATankActor::Animate: the way its face looks, in degrees, and its damage state. */
	static inline float Face = 0.f;
	static inline int32 Look = -1;
	/** From AWildlife::Tumble: tumbleweeds the car has bumped in this round. */
	static inline int32 Bumped = 0;
	/** From the Safety Inspection: surfers beaten while they stood in its queue. */
	static inline int32 Queued = 0;
	/** From the storm tide: the most points the Big Cheese has given in this round. */
	static inline int32 Cheese = 0;

	// ---- for the F1 menu
	static inline bool bShow = true;
	/** 0 wears what the garage says, 1 nothing, then one place for each hat. */
	static inline int32 TryOn = 0;
	/** Tests and rounds without the menu can win hats too, but only until the game closes. */
	static inline bool bAlways = false;

private:
	enum class EPlace : uint8 { Up, Down, Floor };
	static EPlace PlaceFor(int32 InLook) { return InLook >= 3 ? EPlace::Floor : InLook >= 1 ? EPlace::Down : EPlace::Up; }
	/** In the tank's own space, in cm. */
	FTransform Rest(ARoundGame& Game, EPlace At) const;
	static FName Shown();
	bool IsDone(const ARoundGame& Game, const FHatInfo& Hat) const;
	int32 Count(const ARoundGame& Game, const FHatInfo& Hat) const;
	void Win(ARoundGame& Game, const FHatInfo& Hat);

	// ---- this round
	int32 Spat = 0;
	bool bEarlyHit = false, bRescued = false;
	int32 RescuesWas = 0;
	static inline TArray<FName> Fresh;
	static inline TMap<FName, int32> More;

	/** The lists belong to this level. The selected pool stays put until the hat changes. */
	FPropArt* ArtFor(FPropArt& Weapons, const FHatInfo& H) const;
	void Wear(ARoundGame& Game, FPropArt& Art, FName Piece);
	TMap<FName, TSharedPtr<FPropArt>> OwnArt;
	FName LastHat, LastPiece;
	FPropArt* LastArt = nullptr;

	// ---- the hat itself, on the round's clock
	EPlace Place = EPlace::Up;
	FTransform From = FTransform::Identity, Now = FTransform::Identity;
	double MovedAt = -100, BouncedAt = -100, Seen = 0, SeenHit = -100;
	float Turned = 0.f;
	bool bNew = true, bBounce = false, bLanded = true;
	FPropMemo Memo;
};
