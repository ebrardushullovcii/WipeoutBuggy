#pragma once
#include "CoreMinimal.h"
#include "InstancePool.h"
#include "MergedArt.h"
#include "PropArt.h"
#include "Templates/UniquePtr.h"

class AActor;
class AFxField;

/** One of the game's own models that does something once: it flies, falls or runs from here to there, does what it does, and goes. */
struct FTidePlay
{
	/** A piece of props.json or merged.json, or the path of a model that doesn't move by itself. */
	FName Piece;
	/** What it does on the way, and once it's there. */
	FName Clip, Then;
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
	/** In cm: how high it is, or how wide if that is 0. */
	float Tall = 800.f, Wide = 0.f;
	float Wait = 0.f, Flight = .4f, High = 0.f, Stay = 0.f;
	/** Degrees. Not set: it looks where it goes. */
	TOptional<float> Yaw;
	/** Degrees a second, head over heels. */
	float Tumble = 0.f;
	float Speed = 1.f;
	/** A strip every few metres behind it. */
	FName Trail, TrailPaint;
	float TrailSize = 1.f;
	TFunction<void(const FVector&)> Lands;

	float Time = 0.f, Dust = 0.f;
	bool bLanded = false;
	FPropMemo Memo;
};

/** Crooked lightning or a straight ray that stays for a moment. */
struct FTideRay
{
	FVector From, To;
	FLinearColor Color;
	float Wait = 0.f, Lasts = .25f, Width = 90.f;
	bool bBolt = false;
	float Time = 0.f;
};

/** Draws them all, for the tower defense. The sizes are in cm of the world, because that camera is hundreds of metres away. */
class FTidePlays
{
public:
	void Setup(AActor* InOwner);
	void Clear();
	void Begin();
	void Add(FTidePlay Play) { if (Plays.Num() < Most) Plays.Add(MoveTemp(Play)); }
	void Add(const FTideRay& Ray) { if (Rays.Num() < Most) Rays.Add(Ray); }
	/** Moves and draws everything. Share makes it smaller for whoever is down on the road. */
	void Draw(AFxField& Fx, float Dt, float Share, float Clock);
	void End();
	/** One thing for this one picture. */
	void Put(FName Piece, const FVector& Foot, float Yaw, float Tall, FName Clip, float Time, FPropMemo* Memo = nullptr, const FVector& Stretch = FVector::OneVector, float Wide = 0.f);
	/** The same with the middle of the model there, and its longest side this long, for models whose own middle is anywhere. */
	void PutIn(FName Piece, const FVector& Middle, float Yaw, float Longest, FName Clip, float Time);
	/** How many times as big a model has to be drawn to be this high, or this wide. */
	float Fit(FName Piece, float Tall, float Wide = 0.f);
	/** These come from the disk one after the other while the game goes on, so they're there when somebody needs them. */
	void Ahead(TConstArrayView<const TCHAR*> Pieces);
	FPropArt Props;
	FMergedArt Whole;

private:
	static constexpr int32 Most = 160;
	struct FStill { FInstancePool Pool; };
	FStill* Still(FName Path);
	FBox BoxOf(FName Piece);
	/** It isn't here yet, and comes in the background. */
	bool Coming(FName Piece);
	TMap<FName, FBox> Boxes;
	TSet<FName> Asked;
	TArray<FName> Later;
	FName Next;
	TMap<FName, FString> Paths;
	TMap<FName, TUniquePtr<FStill>> Stills;
	TArray<FTidePlay> Plays;
	TArray<FTideRay> Rays;
	TWeakObjectPtr<AActor> Owner;
};
