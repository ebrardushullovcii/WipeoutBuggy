#pragma once

#include "CoreMinimal.h"
#include "TowerShadows.h"

class AActor;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

/** One thing on the screen from frame to frame: where it was, and which movement it is fading out of. Everything that moves keeps one. */
struct FMergedMemo
{
	FTransform At;
	float Frame = 0.f;
	uint64 Seen = 0;
	int32 LastLod = -1;
};

/** What a model is doing right now. When a new clip starts, the old one fades out below it. */
struct FMergedPlay
{
	FName Clip, Was;
	float Time = 0.f, WasTime = 0.f, Rate = 1.f, Blend = 1.f;

	void Start(FName Name, float InRate = 1.f, float From = 0.f) { Was = Clip; WasTime = Time; Clip = Name; Time = From; Rate = InRate; Blend = Was.IsNone() ? 1.f : 0.f; }
	void Advance(float Dt) { Time += Dt * Rate; Blend = FMath::Min(Blend + Dt / 0.15f, 1.f); }
};

/**
 * The models of the merged towers and everything they send out: snowmen, slush, small globes. They work like the weapons in PropArt.h: instances that a small picture of bone
 * movements bends on the graphics card. On top of that they have lighter versions for far away, a part that aims, and they fade from one clip into the next.
 * Names, clips and places come from Content/Data/merged.json, written by Tools/bake_merged.py.
 *
 * All models face +Y, like the towers. Everything here is in cm and seconds.
 */
class FMergedArt
{
public:
	/** Read clip and attachment data once. No meshes or materials are loaded. */
	static void ReadModels() { All(); }
	/** Has the import run, and does this model exist? Without it a merged tower still works and shows its two towers. */
	static bool Has(FName Model) { return Find(Model) != nullptr; }
	/** Length of a clip, or 0 when there is none. */
	static float Seconds(FName Model, FName Clip);
	/** The names of all its clips. */
	static TArray<FName> Clips(FName Model);
	/** A named place on the model at that moment, in the model's own space. False when there is none. */
	static bool Spot(FName Model, FName Name, FName Clip, float Time, FTransform& Out, float Aim = 0.f);

	/** The models of these merged towers, and of everything that merged towers send out. */
	static void ArtOf(const TArray<FName>& Towers, TArray<FString>& Out);

	/** One paint per tower instead of up to eight, and two more light versions for far away. Made by Tools/build_merged_one.py. 0 draws the towers as they were imported. */
	static inline int32 OnePaint = 1;

	void Setup(AActor* InOwner) { Owner = InOwner; }
	/** Registers a model's pool descriptors before it shows for the first time. */
	void Need(FName Model);
	void Begin(const FVector* InEye = nullptr);
	void End();
	/** Shows a model for one frame. Aim turns the part that aims, in degrees. */
	void Put(FName Model, const FTransform& At, const FMergedPlay& Play, FMergedMemo* Memo = nullptr, float Aim = 0.f, float Flash = 0.f, float Fade = 1.f);
	/** The same for things without a movement. */
	void Put(FName Model, const FTransform& At, float Fade = 1.f) { Put(Model, At, FMergedPlay(), nullptr, 0.f, 0.f, Fade); }
	/** How bright every material with this in its name glows, for lamps that go on and off. */
	void Glow(FName Model, const TCHAR* Material, float Value);
	/** How big the model is as it was made, in its own space. False when it isn't there. Its movements can reach a little further. */
	static bool Box(FName Model, FBox& Out);
	/** The shape that stops the car, switched off. None when the model has no shape. */
	UStaticMeshComponent* MakeSolid(FName Model, const FTransform& At) const;

private:
	struct FClip { float Start = 0, Count = 1; bool bLoop = false; };
	struct FModel
	{
		struct FPart { FString Mesh; int32 Lod = 0; bool bAim = false; };
		TArray<FPart> Parts;
		int32 Lods = 1;
		/** Where the ones with one paint start in Parts, and from how many cm on each of their versions shows. Empty when there are none. */
		int32 FirstOne = 0;
		TArray<double> From;
		/** Each paint's line in the material's table: which line, how rough, how metal, which picture. */
		TMap<FString, FVector4f> Paints;
		bool IsOne() const { return OnePaint > 0 && From.Num() > 0; }
		/** The parts that are drawn now, as the first and the one after the last. */
		FIntPoint Drawn() const { return IsOne() ? FIntPoint(FirstOne, Parts.Num()) : FIntPoint(0, FirstOne); }
		TMap<FName, FClip> Clips;
		FName First, Aim;
		TSet<FName> Aimed;
		TMap<FName, TMap<FName, TArray<FTransform>>> Spots;
		bool bShadow = true, bSolid = false;
	};
	struct FPool
	{
		FString MeshPath;
		TWeakObjectPtr<UInstancedStaticMeshComponent> Mesh;
		bool bShadow = true, bTried = false, bHasPrev = false, bHadMotion = false;
		/** Only throws a shadow, in place of a finer version that shows. */
		bool bShadeOnly = false;
		/** The finest of several versions, whose shadow a lighter one can throw. */
		bool bFinest = false;
		bool bTimed = false, bStale = false;
		FTowerShadows::FClock Clock;
		TArray<FTransform> Now, Before, LastNow;
		TArray<float> Data, LastData;
		int32 Shown = 0;

		void Begin() { Now.Reset(); Before.Reset(); Data.Reset(); }
		void End(int32 Index);
	};
	struct FShown
	{
		TArray<FPool> Pools, Shades;
		TMap<FString, float> GlowValues;
	};

	static const TMap<FName, FModel>& All();
	static const FModel* Find(FName Model) { return All().Find(Model); }
	static float Frame(const FModel& M, FName Clip, float Time);
	UInstancedStaticMeshComponent* EnsurePool(FName Model, FShown& InShown, FPool& InPool);
	/** Lets the lamps with Key in their name glow on this mesh, whichever way it is painted. */
	static void Light(FName Model, UInstancedStaticMeshComponent* Comp, const FString& Key, float Value);

	TMap<FName, FShown> Shown;
	AActor* Owner = nullptr;
	FVector Eye = FVector::ZeroVector;
};
