#pragma once
#include "CoreMinimal.h"
#include "InstancePool.h"
#include "TideDefense.h"
#include "UObject/StrongObjectPtr.h"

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

	/** The same colour for light, shots and rings: as bright as it gets, because a dark one doesn't glow. */
	static FLinearColor Glow(const FLinearColor& C) { const float Most = FMath::Max3(C.R, C.G, C.B); FLinearColor Out = C / FMath::Max(Most, .01f); Out.A = 1.f; return Out; }

	/** What of a merged model is its one big thing: from and to across and everything above a height, in the model's own cm, and how big that is drawn. */
	struct FBig { float From, To, Over, Size, Down = 0.f; float Middle() const { return From < -5.e5f ? 0.f : (From + To) * .5f; } };
	static const FBig BigThings[Tide::Merges];
	static inline bool bOneThing = true;
	static const FBig& BigOf(int32 Which) { static const FBig Whole = { -1.e6f, 1.e6f, 1.e6f, .7f }; return bOneThing ? BigThings[FMath::Clamp(Which, 0, Tide::Merges - 1)] : Whole; }

	void Setup(AActor* InOwner);
	void Clear();
	/** Everything that stands: call Begin, Stage for each tower, End. */
	void Begin();
	/** Foot is the ground under it, Top the height of its head, Size how many times its real size it is. Pop is above 0 right after an upgrade. */
	/** The player is at the wheel: no flags then. */
	bool bFromTheCar = false;
	/** Somebody of their own stands on legendary towers, so they wear no crown. */
	bool bLegendHeads = false;
	/** Twenty towers side by side hide the road, so from eight on all of them get a little smaller, and the flags more than that. 1 is full size. */
	static inline float Thins = 1.f;
	void Count(int32 Towers_, float Dt);
	static float Room() { return Roomy; }
	void Stage(const Tide::Structure& S, const FVector& Foot, double Top, float Size, float Clock, float Pop);
	/** A turning gold crown, R cm across from its middle to its rim. */
	void Crown(const FVector& Head, float R, float Turn, float Size, const FLinearColor& Color);
	/** A driver from level 6 on: a ring of lamps around the car, one for each level, all of them gold at the top one. */
	void Rank(const FVector& Middle, int32 Level, const FLinearColor& Color, float Clock, float Size, float Pop);
	/** A red and white lifebuoy that stands on a stage. */
	void Buoy(const FVector& Foot, float Size, float Turn, float Lean = -35.f);
	/** A piece of red curb with a lamp on it, for the last stretch of a road. Lit is how bright, from 0 to 1. */
	void Curb(const FVector& Middle, float Yaw, float Long, float Lit, float Size);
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
	/** A little sun with pointed rays that turn. */
	void Sun(const FVector& Middle, float Across, float Clock);
	void End();
	/** Paints the shared parts of all towers of a kind, whatever new ones have come since the last picture. */
	void Dye(const FTowerArt& Art);
	/** Whether joined towers (FTowerSkin) can wear a colour of their own. Their paint needs what Tools/build_tower_skins.py gives it. */
	static bool DyesSkins();
	void Dye(ATowerActor& MergedTower, int32 Which);

	/** How high a tower stands on its stage, in cm. */
	static float Height() { return bStages ? 130.f : 0.f; }
	static void Tuning(FTunePage& P);
	static inline float Strong = .74f, Bright = .85f, Lifted = 1.f;
	static inline bool bStages = true, bCrowns = true;

private:
	struct FDyed { TWeakObjectPtr<UMaterialInstanceDynamic> Paint; FLinearColor Was, Color; FName Name; };
	void Dye(UMeshComponent& C, const FLinearColor& Color);
	void DyeSkin(UMeshComponent& C, int32 Kind);
	void DyeOne(UMaterialInstanceDynamic* Paint, FName Name, const FLinearColor& Was, const FLinearColor& Color);
	/** The copy of a merged tower's paint that can leave things out, see Tools/build_tide.py. The same one if there is none. */
	UMaterialInterface* Cut(UMaterialInterface* Paint, int32 Which);
	TMap<TPair<TWeakObjectPtr<UMaterialInterface>, int32>, TStrongObjectPtr<UMaterialInstanceDynamic>> Cuts;
	bool bWasOne = true;
	FLinearColor Mix(const FDyed& D) const;
	enum class EShape : uint8 { Cylinder, Sphere, Cube, Cone, Num };
	/** All of one shape are one draw: color and glow go along with each. */
	struct FPen
	{
		FInstancePool& To;
		float Paint[4];
		void Add(const FTransform& At) const { To.Add(At, MakeArrayView(Paint)); }
	};
	FPen Pool(EShape Kind, const FLinearColor& Color, float Glow = 0.f);
	FInstancePool Shapes[uint8(EShape::Num)];
	TSet<TWeakObjectPtr<UMeshComponent>> Seen;
	TMap<TPair<TWeakObjectPtr<UMaterialInterface>, FString>, TStrongObjectPtr<UMaterialInstanceDynamic>> Paints;
	TArray<FDyed> All;
	TWeakObjectPtr<AActor> Owner;
	float WasStrong = -1.f, WasBright = -1.f, WasLifted = -1.f;
	/** How big everything is with so many towers, and how big the flags. */
	static inline float Roomy = 1.f;
	float Flags = 1.f, Calm = 0.f;
	int32 Before = 0;
};
