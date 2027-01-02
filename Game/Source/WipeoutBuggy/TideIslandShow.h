#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideEvents.h"
#include "TideIslandShow.generated.h"

class AFxField;
class ARoundGame;
class ATideLand;
class UInstancedStaticMeshComponent;
class UProceduralMeshComponent;
struct FTideBoard;

/** What the islands of Tower Defense do by themselves, to be seen and heard: the wave, the ring, the plane, the avalanche. The rules are in TideEvents. */
UCLASS()
class ATideIslandShow : public AActor
{
	GENERATED_BODY()

public:
	ATideIslandShow();
	virtual void Tick(float Dt) override;
	/** What a sign about the next wave should say, or nothing. */
	static FString Notice(const FTideBoard& B);
	/** Somebody jumps over the hole there: how high, in cm above the ground on both sides, or 0. */
	static double Leap(const ATideLand& Land, Tide::Point At);

	// For F1
	static inline float Big = 1.f;
	/** How high water stands on a road in cm, and how much of it is foam. */
	static inline float Depth = 34.f, Foams = 1.f;
	static inline bool bWarns = true;

private:
	/** One model for this frame. The same key keeps its component, and whatever isn't asked for again disappears. */
	void Piece(FName Key, const TCHAR* Mesh, const FVector& At, const FRotator& Turn, const FVector& Size);
	void Piece(FName Key, const TCHAR* Mesh, const FVector& At, const FRotator& Turn, float Size) { Piece(Key, Mesh, At, Turn, FVector(Size)); }
	FVector Place(Tide::Point P, float Up = 0.f) const;
	/** Marks where it will happen, before it does. */
	void Warn(const FTideBoard& B, float Dt);
	void Play(const FTideBoard& B, float Dt);
	void River(int32 Map, float To, float Dt);
	void Road(const Tide::Trail& Way, float From, float To, const FLinearColor& Color, float Alpha);
	/** The giant rubber ring, red and white, 14.6 m tall at size 1, with its axle along X. */
	void Hoop(const FVector& At, const FRotator& Turn);
	/** Real water along a line for this frame: how wide and how full it is at every point, 0 to 1. It lies on the ground, or level at a height in cm. Snow is white and piles up higher. It swells, flows and has foam at its edges. */
	void Stream(FName Key, const TArray<Tide::Point>& Line, TFunctionRef<float(int32)> Wide, TFunctionRef<float(int32)> Full, float Flow, TOptional<float> Level = {}, bool bSnow = false);
	/** The same along a part of a road. */
	void Stream(FName Key, const Tide::Trail& Way, float From, float To, TFunctionRef<float(float)> Full, float Flow);
	void Noise(FName Sound, float Volume = 1.f, float Pitch = 1.f);
	float Any(float A, float B) { return float(Dice.FRandRange(A, B)); }

	struct FPiece { TObjectPtr<UInstancedStaticMeshComponent> Mesh; uint64 Seen = 0; };
	TMap<FName, FPiece> Pieces;
	struct FStream { TObjectPtr<UProceduralMeshComponent> Mesh; uint64 Seen = 0; int32 Points = 0; };
	TMap<FName, FStream> Streams;
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Giant;
	uint64 GiantSeen = 0;
	UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Wet;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Kept;
	TWeakObjectPtr<ARoundGame> Round;
	AFxField* Fx = nullptr;
	ATideLand* Land() const;
	FRandomStream Dice{ 5 };
	uint64 Frame = 0;
	float Clock = 0.f, Beat = 0.f, Ferry = 0.f, Castle = 0.f, Dark = 0.f, Rising = 0.f;
	int32 Number = 0, Told = -1, Alarmed = -1;
	/** How many the spinning sign has sent round again. */
	int32 Laps = 0;
	bool bWas = false, bHeard = false;
	uint32 Game = 0;
};
