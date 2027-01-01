#pragma once
#include "CoreMinimal.h"
#include "InstancePool.h"
#include "TideDefense.h"

class AActor;
class ATowerActor;
class FTowerArt;
class FTunePage;
class UMaterialInstanceDynamic;
class UMeshComponent;

/**
 * What lets you tell towers apart from 400 m up, on top of their own models: each kind wears one main color, stands on a round stage of that color,
 * and gets gold, flags and a crown as it's upgraded. Merged towers have two colors, one from each of the two inside.
 */
class FTideMarks
{
public:
	/** One main color for each kind of tower, in the order of Tide::Kind, and for each merged one. */
	static const FLinearColor Towers[Tide::Kinds], Merged[Tide::Merges];
	static FLinearColor Of(const Tide::Structure& S) { return S.Merge >= 0 ? Merged[S.Merge] : Towers[FMath::Clamp(S.Type, 0, Tide::Kinds - 1)]; }

	void Setup(AActor* InOwner);
	void Clear();
	/** Everything that stands: call Begin, Stage for each tower, End. */
	void Begin();
	/** Foot is the ground under it, Top the height of its head, Size how many times its real size it is. Pop is above 0 right after an upgrade. */
	void Stage(const Tide::Structure& S, const FVector& Foot, double Top, float Size, float Clock, float Pop);
	/** Something is about to land: a red exclamation mark as high as a tower, and a ring that closes until it does. Left is 1 at first and 0 when it lands. */
	void Bang(const FVector& Over, float Size, float Left, float Clock);
	/** What a tower throws, in its color, with a short tail. */
	void Ball(const FVector& At, const FVector& Back, float Size, const FLinearColor& Color);
	/** The suitcase a packed tower sits in. */
	void Suitcase(const FVector& Foot, float Shake);
	/** A swim ring of red and white beads around somebody's middle. */
	void Ring(const FVector& Middle, float Radius, float Yaw);
	/** A steel plate in front of whoever wears armour. */
	void Plate(const FVector& Chest, float Yaw, float Size);
	void End();
	/** Paints the shared parts of all towers of a kind, whatever new ones have come since the last picture. */
	void Dye(const FTowerArt& Art);
	void Dye(ATowerActor& MergedTower, int32 Which);

	/** How high a tower stands on its stage, in cm. */
	static float Height() { return bStages ? 130.f : 0.f; }
	static void Tuning(FTunePage& P);
	static inline float Strong = .88f, Bright = .5f;
	static inline bool bStages = true, bCrowns = true;

private:
	struct FDyed { TWeakObjectPtr<UMaterialInstanceDynamic> Paint; FLinearColor Was, Color; FName Name; };
	void Dye(UMeshComponent& C, const FLinearColor& Color);
	UMaterialInterface* Plain(const FLinearColor& Color, float Glow = 0.f);
	FLinearColor Mix(const FDyed& D) const;
	struct FShape { FInstancePool Pool; };
	FInstancePool& Pool(const TCHAR* Shape, const FLinearColor& Color, float Glow = 0.f);
	TMap<FString, TUniquePtr<FShape>> Shapes;
	TSet<TWeakObjectPtr<UMeshComponent>> Seen;
	TMap<TPair<TWeakObjectPtr<UMaterialInterface>, FString>, TStrongObjectPtr<UMaterialInstanceDynamic>> Paints;
	TArray<FDyed> All;
	TWeakObjectPtr<AActor> Owner;
	float WasStrong = -1.f, WasBright = -1.f;
};
