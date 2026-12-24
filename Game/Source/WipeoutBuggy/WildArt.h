#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"

/** What an animal is doing with its body right now, and what it is blending over from. */
struct FWildPose
{
	FName Clip, LastClip;
	/** Seconds into each. */
	float Time = 0.f, LastTime = 0.f;
	/** From 0, still the last clip, to 1, all the new one. */
	float Blend = 1.f, BlendRate = 8.f;
	/** Where it was one picture ago, so fast ones sharpen correctly. */
	FTransform Was;
	float WasFrame = 0.f;
	uint64 Seen = 0;

	void Play(FName New, float BlendSeconds = 0.12f);
	void Advance(float Dt, float Rate) { Time += Dt * Rate; LastTime += Dt; Blend = FMath::Min(Blend + Dt * BlendRate, 1.f); }
};

/**
 * The animals' models. Like the surfers and the weapons they are instances that a small picture of bone movements bends on the graphics card.
 * Every animal has four meshes, from close up to far away. The list comes from Content/Data/wildlife.json, see Tools/bake_wildlife.py.
 */
class FWildArt
{
public:
	/** Reads the list. False when Tools/Import-Wildlife.ps1 hasn't run yet. */
	bool Setup(AActor* InOwner);
	bool Has(FName Piece) const { return Pieces.Contains(Piece); }
	/** Loads these in the background, so nothing has to stop the game when the first one shows up. */
	void Need(const TArray<FName>& Names);
	void Begin();
	void End();
	/** Shows a piece for one frame. Level 0 is the finest mesh. The transform is that of the art, which faces +Y. */
	void Put(FName Piece, const FTransform& At, int32 Level, const FWildPose& Pose, float Fade);
	/** Call once after the pieces of one animal are drawn. */
	void Remember(FName Piece, const FTransform& At, FWildPose& Pose) const;
	float Seconds(FName Piece, FName Clip) const;
	bool Loops(FName Piece, FName Clip) const;
	TArray<FName> Clips(FName Piece) const;

private:
	struct FClip { float Start = 0, Count = 1, Fps = 30; bool bLoop = false; };
	struct FPiece
	{
		TMap<FName, FClip> Clips;
		FInstancePool Pools[4];
		int32 Levels = 0;
		bool bMade = false, bActive = false;
	};
	float Frame(const FPiece& P, FName Clip, float Time) const;
	static FString Path(FName Piece, int32 Level);
	void Make(FName Name, FPiece& P);
	TMap<FName, FPiece> Pieces;
	TArray<FPiece*> ActivePieces;
	AActor* Owner = nullptr;
	TSharedPtr<struct FStreamableHandle> Loading;
	/** Those that are made as soon as Loading is done. */
	TArray<FName> Coming;
	bool bLastHideEmpty = true;
};
