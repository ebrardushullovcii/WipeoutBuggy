#pragma once

#include "CoreMinimal.h"
#include "Crowd.h"
#include "TowerMoves.h"

class ABuggyPawn;
class ARoundGame;
class ATowerActor;
struct FBuggyLanding;
struct FTowerSite;
struct FTowerView;

/**
 * A tower with a character of its own: how it fights, what it does with the car, and its moves. TowerActor keeps the rest, like upgrades, health and parts.
 * A new one: a class like FKickerAct in KickerAct.cpp with a Make function at the end, one line in FTowerAct::For(), and its name in TOWERS in Tools/build_round.py.
 *
 * Good to know:
 * - Everything is in cm and seconds. The numbers in data/ are in metres, so T.Stat("Range") * 100. T.Stat gives the number for the current tiers, T.Rate is how
 *   much faster helpers make it, and T.Every("name", Seconds / T.Rate) is true once per interval.
 * - The models face +Y in Unreal, so the front of the tower is T.GetActorRightVector(). Moves are already turned into Unreal's axes by the import.
 * - Begin and End run once, only for a tower that really stands there. The see-through preview gets neither, and no Think. Whatever Begin starts, End stops.
 * - Think and MeetCar run in the steps of the fight and stop when the game is paused. Neither runs while the tower is knocked out. Animate and Shape are only for looks.
 * - Shape runs last, after the moves are laid over the rest pose. Everything it changes in Pose and Shown lasts for one frame, so set it every time.
 * - Parts show by themselves when parts.json has them for these tiers. Show() is for the ones a move or a moment brings in.
 * - Never keep an FSurfer pointer for later. The list moves. Keep the Id and look it up again. Hurt() can beat somebody, so check bDead before going on with him.
 * - Damage always comes from Me(). Without it, it counts as the car's and surfers get angry at the player.
 * - T.Index can change when another tower is replaced. Read it fresh, don't store it.
 * - What towers do to surfers is in Crowd.h and CrowdTricks.cpp: Stop, Chill, Push, Hold, TurnBack, Slip, Wear, Weaken, MakeDizzy. To make them gather around
 *   something use Attract(), and whoever holds them in another way asks CanFool() first and then calls Fool().
 * - Surfers will leave the roads soon. Ask BackFrom() where back is and LeftToTank() who is first, instead of using Road and Along.
 * - Loose pieces that fly around: Copy() a part once and move it, don't make a new one for every shot.
 * - Things the player may want to change go into a small struct like FKicker and get their lines in TowersPage.cpp.
 */
class FTowerAct
{
public:
	explicit FTowerAct(ATowerActor& InTower);
	virtual ~FTowerAct() = default;
	/** None for the first four towers, which TowerActor does by itself. */
	static TSharedPtr<FTowerAct> For(ATowerActor& Tower);

	/** Once it stands on its square. Not for the see-through preview. */
	virtual void Begin() {}
	virtual void End() {}
	virtual void Think(float Dt, TArray<FSurfer*>& InRange) {}
	/** False for towers (merged towers, Max Volume) that don't use TowerActor's per-step range gather. */
	virtual bool NeedsRange() const { return true; }
	/** True while this tower's visual animation is sleeping outside the camera frustum. */
	bool IsVisualCulled() const { return bWasCulled; }
	virtual void TiersChanged() {}
	/** While it isn't knocked out, every step. */
	virtual void MeetCar(float Dt, ABuggyPawn& Car) {}
	/** After every landing. What it returns is added to the message about the trick. */
	virtual FString CarLanded(const FBuggyLanding& L, int32 Flips) { return FString(); }
	virtual void KnockedOut(bool bOut) {}
	/** What it draws besides the tower's own parts: 1 is solid, less is see-through. */
	virtual void SetSeen(float InSeen) {}
	/** Does something as thick as this, in cm, touch what it draws besides the tower's own parts on the way from here to there? For the camera, see InTheWay.h. */
	virtual bool InWay(const FVector& From, const FVector& To, float Thick) const { return false; }
	/** Right when a wave ends and the round is ready again, before a save can run. */
	virtual void WaveCleared() {}
	/** The one number of its own that a saved round has to remember, like the XP in the bank. */
	virtual float Savings() const { return 0.f; }
	virtual void PutBack(float Saved) {}
	/** Share of gravity for the car right now, while it flies because of this tower. */
	virtual float CarGravity() const { return 1.f; }
	/** Degrees a second it helps the car to turn. */
	float Guide = 0.f;
	/** How close attackers come to the middle, in cm. */
	float Girth = 520.f;

	void Animate(float Dt, const FTowerView* View = nullptr);
	/** Shows everything that belongs to these tiers. */
	void SetTiers(int32 A, int32 B);

protected:
	/** Plays a move once, on top of the loop. Speed below 0 plays it backwards. Restarts it if it is already playing. */
	void Play(FName Move, float Speed = 1.f, float EaseIn = 0.12f);
	void Loop(FName Move);
	void StopMove(FName Move) { Plays.RemoveAll([Move](const FPlay& P) { return P.Name == Move; }); }
	const FTowerMoves* AllMoves() const { return Moves; }
	/** How fast the loop runs. For somebody who walks at his own speed, so his feet don't slide. */
	float LoopPace = 1.f;
	/** Seconds into a move, or -1. */
	float Playing(FName Move) const;
	virtual void OnEvent(FName Move, FName Event) {}
	/** Last changes to the pose by code: looking around, aiming, stretching. */
	virtual void Shape(float Dt) {}
	/** True while this tower drives visible loose effects out on the road so off-screen sleeping won't pause them. */
	virtual bool KeepShapeWhenOffscreen() const { return false; }
	/** True when KeepShapeWhenOffscreen() only drives purely visual FX (no gameplay state) and may obey distance/10 Hz throttling. */
	virtual bool ThrottleKeepOffscreen() const { return false; }
	/** Lightweight housekeeping (KO repair check, sleep check) run when Shape() is skipped off-screen. */
	virtual void OffscreenShape(float Dt) {}
	/** Bounding radius used for frustum sleeping, in cm. */
	virtual double CullRadiusCm() const { return 2200.0; }

	int32 Piece(FName Name) const { const int32* I = Names.Find(Name); return I ? *I : INDEX_NONE; }
	/** Turns a part on top of its pose. Quiet when there is no such part. */
	void Turn(FName Name, const FQuat& By) { if (const int32 I = Piece(Name); I != INDEX_NONE) Pose[I].SetRotation(Pose[I].GetRotation() * By); }
	void Show(FName Name, bool bOn) { if (const int32 I = Piece(Name); I != INDEX_NONE) Shown[I] = bOn; }
	/** Where a part is in the world, as it was drawn last. */
	FVector Spot(FName Name) const;
	/** Where a part is in its static rest pose (independent of visual animation throttling). */
	FVector RestSpot(FName Name, const FVector& LocalOffset = FVector::ZeroVector) const;
	/** From a point in the world to yaw and pitch in degrees, as this part's parent sees it. */
	void Look(FName Name, const FVector& At, float& Yaw, float& Pitch) const;
	static FQuat Gaze(float Yaw, float Pitch) { return FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Pitch)); }
	/** A loose copy of a part that flies around by itself. */
	UStaticMeshComponent* Copy(FName Part);
	FDamageFrom Me() const;
	/** Burns don't add up. The hotter one stays. */
	void Ignite(FSurfer& S, float PerSecond, float Seconds);
	/** The middle of the biggest group of so many tries, away from the places in Not. */
	bool Cluster(const FVector2f& From, float Within, float Radius, int32 Tries, FVector& Out, const TArray<FVector>& Not = {}) const;
	static bool Light(const FSurfer& S) { return S.Info->PushTaken >= 0.8f && !S.Info->bBoss; }

	ATowerActor& T;
	ARoundGame& R;
	ACrowd* C;
	TArray<FTransform> Pose;
	TArray<bool> Shown;
	int32 A = 0, B = 0;
	FVector ViewEye = FVector::ZeroVector;
	bool bHasViewEye = false;

private:
	struct FPlay { FName Name; const FTowerMove* Move; float Time, Speed, Ease; bool bNew = true; };
	struct FMoveBind
	{
		TArray<TPair<int32, const FMoveTrack*>> Tracks;
		TArray<TPair<int32, const TArray<TPair<float, int8>>*>> Shows;
	};
	const FMoveBind& BindOf(const FTowerMove& M);
	void Lay(const FTowerMove& M, float Time, float Weight);
	const FTowerMoves* Moves;
	TMap<FName, int32> Names;
	TMap<const FTowerMove*, FMoveBind> MoveBinds;
	TArray<FTransform> Base, Last;
	TArray<bool> Seen, TierSeen, Needed;
	TArray<FPlay> Plays;
	FName LoopName;
	/** The loop before this one fades out below it. */
	const FTowerMove* LoopMove = nullptr, *LoopWas = nullptr;
	float LoopTime = 0.f, LoopWasTime = 0.f, LoopFade = 1.f, Skipped = 0.f;
	bool bWasCulled = false;
};

/** Where on a square a tower can stand. Most fit everywhere. Kicker's ramp needs level ground, and room to drive up to it. */
namespace TowerFit
{
	/** For squares and for free places, also one that isn't in the map's list yet. Its Near has to be measured. */
	bool Fits(const ARoundGame& Round, const FTowerSite& Site, FName Type);
	FTransform Stand(const ARoundGame& Round, const FTowerSite& Site, FName Type);
	/** These look around before they decide how to stand, so the same place can turn them another way later. */
	inline bool LooksAround(FName Type) { return Type == "RampTower" || Type == "LifeguardPost"; }
	/** How many steps of 3 m are free to drive in front and behind, up to 9. */
	void Room(const ARoundGame& Round, int32 Site, FName Type, int32& Front, int32& Back);
}
