#pragma once

#include "CoreMinimal.h"

class ACrowd;
class ARoundGame;
class FEnemyDress;
struct FOwnMove;
struct FSurfer;

/**
 * Chains of surfers. Close to the car they run around it, join hands and close the ring. Jump out, or drive through the one who needs the toilet.
 * With too few for a whole ring they close in front of the car, and the way back stays open. Only one ring at a time.
 */
class FChainRings
{
public:
	void Setup(ACrowd& InCrowd, ARoundGame& InRound, const FEnemyDress& InDress) { Crowd = &InCrowd; Round = &InRound; Dress = &InDress; }
	void Detach() { Crowd = nullptr; Round = nullptr; Dress = nullptr; }
	/** After spawning the saved crowd, put each surfer back in the job they had. */
	void SaveProgress(struct FMapKeep& K);
	/** Everybody is gone. Lets go of the car if a ring had it. */
	void Clear();
	bool Holding() const { return bHolds; }
	bool HasActive() const { return Active != 0; }
	bool HasMembers() const { return !Members.IsEmpty(); }

	/** Whoever starts at the same moment on the same road belongs together. */
	void Join(FSurfer& S);
	/** Once a step, before anyone moves. */
	void Advance(float Dt);
	/** True if this one was moved here. */
	bool Move(FSurfer& S, float Dt, float Pace, const FVector2f& Away);
	/** Holds hands around the car right now. */
	bool InRing(const FSurfer& S) const;
	/** Shows their own movements: frames A and B of the picture, and how far it is from one to the other. */
	void Pose(const FSurfer& S, float& A, float& B, float& Blend);

	/** For the F1 menu: the closest chain doesn't wait. False if there is none that can. */
	bool Hurry();
	FString Say() const;
	void DrawWeakLink() const;
	static inline bool bOn = true, bMarkWeak = true;
	/** How much of the usual time they need to close, and how many times their usual speed they run for it at most. */
	static inline float CloseTime = 1.f, Sprint = 4.f;

private:
	enum class EPhase : uint8 { Walk, Run, Link, Close, Hold, Gaze };
	struct FMember
	{
		int32 Chain = 0;
		/** Which place in the ring, none while they just walk. */
		int32 Slot = INDEX_NONE;
		bool bLinked = false;
		FVector2f Goal = FVector2f::ZeroVector;
		/** What they show instead of the crowd's own movements, since when, and what they showed before. */
		const FOwnMove* Shows = nullptr;
		double Since = 0, Changed = -100;
		float Rate = 1.f, From = 0.f, Until = 0.f;
	};
	struct FChain
	{
		int32 Id = 0, Road = 0, Count = 0;
		double Born = 0, RestUntil = 0;
	};

	bool Ready(const FSurfer& S) const;
	/** Those of this chain who are alive. */
	TArray<FSurfer*> Of(int32 Chain) const;
	bool Begin(FChain& C, const TArray<FSurfer*>& All, bool bAnyway);
	void Enter(EPhase Next);
	/** Where everybody should stand now. */
	void Place(const TArray<FSurfer*>& All);
	void Catch();
	void Break(const TArray<FSurfer*>& All);
	/** Back to the road, and leave the car alone for a while. */
	void End();
	void Show(FSurfer& S, FName Clip, double Since, float Rate = 1.f, float Seconds = 0.f);
	void Hide(FMember& M);
	float Gait() const;

	TMap<int32, FMember> Members;
	TArray<FChain> Chains;
	int32 NextChain = 1;

	/** The ring that is closing or closed. */
	int32 Active = 0;
	EPhase Phase = EPhase::Walk;
	double Since = 0, NextLook = 0, NextPrune = 0;
	FVector2f Middle = FVector2f::ZeroVector;
	/** Radians. Facing is where the car was going, Step the angle from one to the next. */
	float Facing = 0.f, Step = 0.f, Half = 0.f;
	int32 Slots = 0, Weak = INDEX_NONE;
	bool bHit = false, bHolds = false;

	ACrowd* Crowd = nullptr;
	ARoundGame* Round = nullptr;
	const FEnemyDress* Dress = nullptr;
};
