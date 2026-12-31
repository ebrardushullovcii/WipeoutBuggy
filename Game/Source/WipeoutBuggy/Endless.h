#pragma once

#include "CoreMinimal.h"
#include "Crowd.h"
#include "GameFramework/Actor.h"
#include "Loadout.h"
#include "PropArt.h"
#include "Endless.generated.h"

class ARoundGame;
class ATowerActor;
class SEndlessScreen;
class SWidget;

/** What a hit leaves on a surfer for a few seconds. Two different ones set off a reaction. */
enum class ESurferState : uint8 { Wet, Cold, Hot, Zappy, Floaty, Bonked, Num };

enum class EReaction : uint8 { Popsicle, Geyser, CongaShock, BubbleTrouble, BellyFlop, IceCrack, BrainFreeze, HailYes, Curling, Popcorn, HotAirBalloon, HotPotato, Thundercloud, MagneticPersonality, HomeRun, Num };

/** One line of reactions.csv. */
struct FReactionInfo
{
	FName Name;
	FString DisplayName, What;
	ESurferState First = ESurferState::Wet, Second = ESurferState::Cold;
	/** Shares of the full health of whoever gets it: the surfer himself, each one beside him, and a boss. Radius in metres. */
	float DamageShare = 0.1f, NeighborShare = 0.04f, Radius = 4.f, BossShare = 0.015f;
	bool bReady = true;
};

/** The big name on the screen. */
struct FReactionShout
{
	EReaction Kind = EReaction::Num;
	/** How many in a row, and how many surfers stood around this one. */
	int32 Chain = 1, Crowd = 0;
	double At = -100;
};

/**
 * What endless mode has on top of a normal round: replacing weapons and effects, selling and moving towers, both paths to tier 6, and the 15 reactions.
 * Rules and what they look like are in docs/endless.md, how this hooks into the game in docs/endless-code.md. Numbers come from data/endless.csv and data/reactions.csv.
 */
UCLASS()
class AEndless : public AActor
{
	GENERATED_BODY()

public:
	AEndless();
	void Setup(ARoundGame* InRound);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** The one that belongs to this round. Quick, because every hit asks for it. */
	static AEndless* Of(const ARoundGame* Game);

	// ---- called by the round
	void Advance(float Dt);
	/** Runs while paused too. */
	void Draw(FPropArt& Art, float Dt);

	// ---- small questions from the rest of the game. All of them answer the way it always was, unless endless is on.
	/** Every kind of tower the player has unlocked, after the ones of this round. */
	static void AddKinds(const ARoundGame* Game, TArray<FName>& Kinds);
	/** How far the path that isn't the main one may go. */
	static int32 SideTiers(const ARoundGame* Game, int32 Usual);
	static bool BothPaths(const ARoundGame* Game) { return SideTiers(Game, 0) > 0; }
	/** Which finished shape a tower shows. There are no models for two long paths. */
	static FIntPoint LookOf(const ARoundGame* Game, const ATowerActor& T);
	/** The path that decides about that, INDEX_NONE while both are short. A saved round keeps it and gives it back. */
	static int32 LeadOf(const ARoundGame* Game, const ATowerActor& T);
	static void SetLead(const ARoundGame* Game, ATowerActor& T, int32 Path);
	/** Somebody has just been hurt. Remembers what the hit left on them, and plans a reaction. */
	static void Touched(const ARoundGame* Game, const FSurfer& S, const FDamageFrom& From);

	// ---- replacing. Only in endless, and without nonstop waves only between two of them.
	bool CanSwap() const;
	/** Everything that may go into a slot: finished, not carried and no super weapon. */
	TArray<FName> Choices(bool bEffect) const;
	bool Replace(FName Old, FName New);
	bool CanUndo() const;
	bool Undo();
	/** The swap history lasts only until the next wave. Reactions last for the round. */
	void Keep(struct FMapKeep& K, int32 Wave);
	/** Net XP paid, including a merge fee, excluding coupons, free steps and tower savings. */
	int32 PaidFor(const ATowerActor& T) const;
	/** Refund for one half in the Endless swap screen. */
	int32 Refund(const ATowerActor& T) const;
	bool Sell(ATowerActor& T);
	/** Normal rounds sell a whole merged pair together. Never act on a stale offer. */
	static inline float SalePercent = 30.f;
	bool SellInBuild(ATowerActor& T, int32 Quoted);
	bool Move(ATowerActor& T, int32 Site);
	/** The same tower on another square, or anew on its own. Doesn't ask whether it may stand there, and T is gone afterwards. Quiet leaves out the confetti. Also for the tow truck, at any time. */
	bool Place(ATowerActor& T, int32 Site, bool bQuiet = false);
	/** XP spent on a tower beyond building and upgrades, like the 1,500 for a merge. Below zero for what a coupon saved. It counts when it's sold. */
	void AddWorth(const ATowerActor& T, int32 Xp);
	/** That XP, for a saved round. */
	int32 AddedWorth(const ATowerActor& T) const;

	// ---- reactions
	/** What a weapon or a tower leaves behind. Num for nothing. */
	static ESurferState LeftBy(FName WeaponOrTower);
	static const TArray<FReactionInfo>& Reactions();
	/** Reads reactions.csv and leaves.csv again. */
	static void ReadTables();
	static const FReactionInfo& InfoOf(EReaction Kind) { return Reactions()[(int32)Kind]; }
	/** The reaction of two states, or Num. */
	static EReaction Between(ESurferState A, ESurferState B);
	/** The reactions that this piece makes possible with everything else on the car and on the map. Without is the piece it replaces. */
	TArray<EReaction> Opens(FName Piece, FName Without = NAME_None) const;
	/** Which ones were seen this round, one bit each. */
	int32 Seen = 0;
	FReactionShout Shout;
	/** For the F1 menu: sets it off on up to three surfers near the car, and drops some in if nobody is there. */
	void Try(EReaction Kind);

	// ---- numbers of data/endless.csv
	static float Num(FName Name);
	static void SetNum(FName Name, float To);

	// ---- from the F1 menu
	/** F1: the real gold crown or the crown of light, a crown on every tower to look at them, its size, kicking legs, and the landing once more. */
	static inline bool bRealCrown = true, bCrownAll = false, bCrownKicks = true, bCrownLandNow = false;
	static inline float CrownSize = 1.f;
	/** F1: the ice pop of Popsicle stands this long before it bursts. */
	static inline float PopStands = 1.f;
	static inline bool bReact = true, bInNormalWaves = false, bBothPaths = true;
	/** F1: Undo gives a merged weapon back as big as it had grown. Off, it starts small again. */
	static inline bool bUndoKeepsSize = true;
	/** How hard reactions hit, by who set them off. */
	static inline float CarPower = 1.f, TowerPower = 1.f;
	/** Size of the big name. */
	static inline float NameSize = 1.f;

	ARoundGame* Game() const { return Round; }
	/** The swap screen, its button and the big name. */
	SEndlessScreen* Screen() const { return Panel.Get(); }
	/** The swap screen needs the mouse. For the controller, which hides it again in every frame. */
	static bool WantsMouse(const ARoundGame* Game);

private:
	friend struct FBuildUndo;
	void RemoveSold(ATowerActor& T);
	struct FMarks { double Until[(int32)ESurferState::Num] = {}; double Rest = 0; int32 Used = 0; };
	struct FSpark { EReaction Kind = EReaction::Num; int32 Who = 0; FDamageFrom From; FVector At = FVector::ZeroVector; };
	struct FStuck { int32 Id = 0; FVector From = FVector::ZeroVector; };
	/** One reaction while it plays. */
	struct FShow
	{
		EReaction Kind = EReaction::Num;
		int32 Who = 0, Step = 0, Seed = 0;
		FDamageFrom From;
		FVector At = FVector::ZeroVector, Start = FVector::ZeroVector, Goal = FVector::ZeroVector;
		float T = 0.f, Next = 0.f, Life = 0.f;
		/** This show holds the surfer, and not some weapon's bubble. */
		bool bHolds = false;
		TSet<int32> Done;
		TArray<FStuck> Guests;
		FPropMemo Memo;
	};
	struct FSwap { FName Old, New; int32 Level = 1; bool bEffect = false; int32 Born = -1; };
	struct FPathLook { int32 Main = INDEX_NONE; bool bFinished = false; };

	void NewRound();
	void MakeScreen();
	void CloseScreen();
	bool ReactsNow() const;
	double Now() const;

	// EndlessReactions.cpp
	void Note(const FSurfer& S, const FDamageFrom& From);
	void Play(float Dt);
	void Begin(const FSpark& K);
	bool Step(FShow& A, float Dt);
	/** Takes part of their health. Returns false when that beat them. */
	bool Harm(FSurfer& S, float Share, const FDamageFrom& From, const FVector& Kick = FVector::ZeroVector);
	/** Hurts everybody around a place once per show, and throws them over. */
	void Knock(FShow& A, const FVector& At, float Metres, float Out, float Up);
	void Toss(FSurfer& S, const FVector& Speed);
	/** Can be frozen, held and thrown. Bosses, the beaten and whoever a weapon already holds can't. */
	bool Loose(const FSurfer& S) const;
	FSurfer* Who(int32 Id);
	TArray<FSurfer*> Beside(const FVector& At, float Metres, int32 But, int32 Most = 12);
	FVector Thickest(const FVector& At, float Metres, int32 But);
	void Tell(EReaction Kind, const FVector& At, int32 Crowd);
	void DrawShow(FShow& A, FPropArt& Art);
	void DrawCrown(const ATowerActor& T, FPropArt& Art, float Dt);
	/** The gold crown from art/endless/gold-crown. False without its model, and then the crown of light stays. */
	bool DrawRealCrown(const ATowerActor& T, FPropArt& Art, float Dt);
	struct FCrown
	{
		static constexpr float Landing = 51.f / 30.f;
		float T = -1.f;
		bool bHit = false;
		int32 Path = INDEX_NONE, Anchor = INDEX_NONE, Part = INDEX_NONE;
		FPropMemo Memo;
	};
	TMap<TWeakObjectPtr<const ATowerActor>, FCrown> Crowns;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	int32 Serial = -1;
	TMap<int32, FMarks> Marks;
	TArray<FSpark> Sparks;
	TArray<FShow> Shows;
	double LastReaction = -100, Tidied = 0;
	EReaction Trying = EReaction::Num;
	float TryIn = 0.f;
	/** Damage of a reaction leaves nothing behind, or one would set off the next forever. */
	bool bPlaying = false;
	/** Looked up once per step instead of once per hit. */
	float StateFor = 4.f, RestFor = 0.75f;
	FRandomStream Dice;

	TArray<FSwap> Swaps;
	int32 SwapWave = INDEX_NONE;
	TMap<TWeakObjectPtr<const ATowerActor>, int32> Worth;
	TMap<TWeakObjectPtr<const ATowerActor>, FPathLook> Looks;

	TSharedPtr<SEndlessScreen> Panel;
	TSharedPtr<SWidget> Holder;

	static inline TMap<FName, float> Changed;
};
