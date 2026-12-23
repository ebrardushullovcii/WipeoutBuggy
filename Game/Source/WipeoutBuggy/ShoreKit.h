#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"
#include "TowerAct.h"
#include "TowerActor.h"

class FShoreAct;
class UStaticMeshComponent;
class UTextRenderComponent;

/** One shape of a plain stand-in: Cube, Cylinder, Cone or Sphere of the engine. Places and sizes in cm. */
struct FToyBit
{
	const TCHAR* Shape;
	FLinearColor Color;
	FVector At, Size;
	FRotator Turned = FRotator::ZeroRotator;
	float Glow = 0.f;
};

/** Loose pieces: the real one from the art as soon as props.json has it, and a few plain shapes until then. */
struct FToy
{
	/** What a piece looks like without its model. Put a static one of these into the tower's file. */
	FToy(FName Piece, TArray<FToyBit> Bits);
	/** Shows a piece for one frame. Only from FShoreAct::Draw. Rock leans the stand-in to the side, for walking. */
	static void Put(FPropArt& Art, FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0.f, FPropMemo* Memo = nullptr, float Rock = 0.f);
};

/** Something thrown by hand: a shirt, a flowerpot, a sack of XP. */
struct FThrown
{
	FName Piece, Clip;
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
	/** For targets that move. Asked every step. False when the target is gone, then it lands where that was last. */
	TFunction<bool(FVector&)> Follow;
	TFunction<void(const FVector&)> Land;
	float Flight = 0.6f, Arch = 400.f, Spin = 400.f, Size = 1.f, Time = 0.f;
};

/**
 * What Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha share: the lines all five have in the F1 menu, a look at where people can walk,
 * and the places where the rest of the round lets them do their work.
 */
struct FShore
{
	/** In percent of what their tiers give: how hard they hit, how often they do things, how far they reach. */
	static inline float Hits = 100.f, Often = 100.f, Far = 100.f;

	/** After all towers, once per step of the fight. Also moves what belongs to a tower that is knocked out. For ARoundGame::Fight. */
	static void Advance(ARoundGame& Round, float Dt);
	/** Everything loose, for this frame. Has to be called between Begin and End of the props, so in AArsenal::Draw. */
	static void Draw(ARoundGame& Round, FPropArt& Art);

	/** All five kinds that stand in this round. */
	static TArray<FShoreAct*> All(const ARoundGame& Round);
	static FShoreAct* Of(const ATowerActor* Tower);
	static bool Is(FName Type);
	/** For the F1 menu: the closest tower of this kind does this as soon as the fight goes on. False when there is none. None as the type asks the closest of all five. */
	static bool Ask(const ARoundGame* Round, FName Type, FName What);

	/** Where to draw a tower's circle, and how far along and beside a road it stands. Only different for somebody who walks around. */
	static FVector Middle(const ATowerActor& Tower);
	static FVector2f Beside(const ATowerActor& Tower, int32 Road);

	/**
	 * Places near a point where surfers walk: the open roads, and wherever they have walked off the roads in this round.
	 * When free walking comes, this is the one place that has to learn its paths. Everything about these towers that prepares the ground asks here.
	 */
	static void Ways(ARoundGame& Round, const FVector& At, float Radius, TArray<FVector>& Out);
	/** Can somebody stand here? Not in deep water, in a wall or beyond the map. Z is the ground. */
	static bool CanStand(ARoundGame& Round, const FVector2f& At, float FromZ, float& Z);
	/** Nothing in the way and no step higher than this, in cm. Reached says how far it is free. */
	static bool Straight(ARoundGame& Round, const FVector& From, const FVector& To, float Step = 140.f, FVector* Reached = nullptr);
	/** A way around houses and water, as points about 3 m apart. False when there is none nearby. */
	static bool FindWay(ARoundGame& Round, const FVector& From, const FVector& To, float Step, TArray<FVector>& Way);
};

/** The base of the five. */
class FShoreAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	/** Whoever overrides these two calls them as well. */
	virtual void Begin() override;
	virtual void End() override;
	virtual void KnockedOut(bool bOut) override { Asked.Reset(); }

	/** Every step of the fight, also while knocked out. Think has already been called. */
	virtual void Always(float Dt) {}
	/** Loose pieces, every frame, also while paused. */
	virtual void Draw(FPropArt& Art) {}
	/** The circle on the building screen, and where it is beside a road. */
	virtual FVector Middle() const { return T.GetActorLocation(); }
	virtual FVector2f Beside(int32 Road) const;

	const ARoundGame* Where() const { return &R; }
	ATowerActor& Tower() const { return T; }
	void Ask(FName What) { Asked.AddUnique(What); }
	void MoveThrown(float Dt);
	void DrawThrown(FPropArt& Art);

protected:
	/** Did the F1 menu ask for this? Only once. */
	bool Wants(FName What) { return Asked.Remove(What) > 0; }
	/** Damage of a tier, with the F1 menu's share. */
	float Hits(FName Stat, float Or = 0.f) const { return T.Stat(Stat, Or) * FShore::Hits / 100.f; }
	/** A distance of a tier in cm. Own circles, not the reach of the tower. */
	float Cm(FName Stat, float Or = 0.f) const { return T.Stat(Stat, Or) * 100.f; }
	float Reach() const { return T.Range() * FShore::Far / 100.f; }
	/** True once per so many seconds, sooner with help from other towers. */
	bool Due(FName Key, float Seconds) { return T.Every(Key, Wait(Seconds)); }
	float Wait(float Seconds) const { return Seconds / FMath::Max(T.Rate * FShore::Often / 100.f, 0.05f); }
	/** The usual shot: ready again after this. */
	void Rest() { T.Cooldown = T.Stat("Interval", 2.f) / FMath::Max(FShore::Often / 100.f, 0.05f); }
	FVector2f Here() const { const FVector P = T.GetActorLocation(); return FVector2f(P.X, P.Y); }
	/** Seconds on the clock of the fight. */
	double Now() const { return C->Clock(); }
	FSurfer* Find(int32 Id) const { return C->Surfers.FindByPredicate([Id](const FSurfer& S) { return S.Id == Id && !S.bDead; }); }
	/** Everybody a tower on the ground can work on. */
	bool OnFoot(const FSurfer& S) const { return !S.bDead && !C->InAir(S); }
	/** Whoever others hurt soon gives this tower a share of the XP. */
	void Claim(FSurfer& S) const { S.HeldBy = T.Index; S.HeldUntil = C->Clock() + 3.0; }
	void Throw(FThrown What) { Thrown.Add(MoveTemp(What)); }
	/** On the ground, turned so that the art looks along this yaw. */
	static FTransform Stand(const FVector& At, float Yaw, float Size = 1.f) { return FTransform(FPropArt::Facing(Yaw), At, FVector(Size)); }
	static float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	/** Degrees the tower has to turn from its front to face a place. */
	float Side(const FVector& At) const;

	// ---- a figure out of plain shapes, until the model is there
	bool IsPlain() const { return T.Pieces.IsEmpty(); }
	USceneComponent* Joint(USceneComponent* On, const FVector& At);
	UStaticMeshComponent* Put(USceneComponent* On, const TCHAR* Shape, const FLinearColor& Color, const FVector& At, const FVector& Size, const FRotator& Turned = FRotator::ZeroRotator);
	/** Letters that look to the front of the tower. */
	UTextRenderComponent* Write(USceneComponent* On, const TCHAR* Text, const FVector& At, float Size, const FColor& Color, float Yaw = 90.f);
	static void Tint(UStaticMeshComponent* S, const FLinearColor& Color);
	/** Two eyes that look to the front. */
	void Eyes(USceneComponent* On, const FVector& At, float Apart, float Size);

	/** For the plain figure: a clock, how far it has sunk down (0 stands, 1 lies there), and a one-time move that goes from 1 to 0. */
	void Beat(float Dt);
	float Clock = 0.f, Sunk = 0.f, Bump = 0.f, BumpSeconds = 0.8f;
	void Nudge(float Seconds = 0.8f) { Bump = 1.f; BumpSeconds = Seconds; }

private:
	TArray<FName> Asked;
	TArray<FThrown> Thrown;
};
