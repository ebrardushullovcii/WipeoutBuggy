#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "FxField.generated.h"

class ATowerActor;
class UPuffField;
struct FSurfer;

enum class EFxLook : uint8 { Water, Snow, Ice, Heat };

/** What a cannonball or snowball carried when fired. Stored inline in FFxShot so firing/landing allocates zero heap memory. */
struct FTowerFlight
{
	int32 Target = 0, Road = 0;
	float Along = 0.f, Damage = 0.f, Radius = 0.f, Push = 0.f;
	float Wet = 0.f, Slide = 0.f, Burn = 0.f, BurnFor = 0.f, Strong = 1.f, WaveLength = 0.f;
	float Slow = 0.f, SlowFor = 0.f, FreezeFor = 0.f, FrozenTaken = 1.f, ShatterShare = 0.f, ShatterRad = 0.f;
	bool bGiant = false;

	void Strike(ATowerActor& Tower, FSurfer& S, bool bMain, const FVector2f& Dir) const;
	void ApplyFreezeStats(FSurfer& S, bool bWasFrozen, double FreezeNow) const;
	void Follow(ATowerActor& Tower, bool bSnow, FVector& InOutTo) const;
	void Land(ATowerActor& Tower, bool bSnow, const FVector& At) const;
	/** Binds inline flight state on a new or restored shot without allocating TSharedPtr or TFunction lambdas. */
	static void Bind(ATowerActor& Tower, struct FFxShot& Shot);

private:
	void LandWater(ATowerActor& Tower, const FVector& At) const;
	void LandSnow(ATowerActor& Tower, const FVector& At) const;
};

/** Something thrown in an arc. It lands on a moving target when one is followed. */
struct FFxShot
{
	FVector From, To;
	float Time = 0.f, Flight = 0.4f, Arch = 250.f, Size = 60.f;
	EFxLook Look = EFxLook::Water;
	int32 Trail = 6;
	TFunction<FVector()> Follow; // optional
	TFunction<void(const FVector&)> Land;
	/** Whose it is and how much show it may make when it lands, see WeaponShow.h. Throw() fills them in. */
	FName Of;
	float Show = 1.f;
	/** Non-null for cannon/freezer shots; inline TowerFlight avoids heap allocs on every shot. */
	ATowerActor* FiredBy = nullptr;
	bool bHasTowerFlight = false;
	FTowerFlight TowerFlight;
};

struct FFxWave
{
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Size = 1.f, Rise = 1.f;
};

/** Splashes, jets, waves, beams and stars for the whole round, drawn as a few instanced meshes. */
UCLASS()
class AFxField : public AActor
{
	GENERATED_BODY()

public:
	AFxField();
	virtual void BeginPlay() override;
	void Advance(float Dt);
	void Draw();
	void Clear();

	void Throw(FFxShot Shot);
	void ForgetTower(const ATowerActor& T) { Shots.RemoveAll([&T](const FFxShot& S) { return S.FiredBy == &T; }); }
	void Splash(const FVector& At, float Power, EFxLook Look = EFxLook::Water, const FVector& Drift = FVector::ZeroVector, TOptional<float> KnownGroundZ = {});
	void Foam(const FVector& At, float Power);
	void Confetti(const FVector& At, int32 Count);
	/** Chunky bits of two colours flying apart, for anything that goes boom. */
	void Burst(const FVector& At, int32 Count, float Power, const FLinearColor& A, const FLinearColor& B, float Glow = 0.3f, float Gravity = 900.f);
	/** One soft puff, for trails behind fast things. */
	void Puff(const FVector& At, float Size, const FLinearColor& Color, float Life = 0.4f, float Solid = 0.6f, float Glow = 0.1f, const FVector& Vel = FVector::ZeroVector);
	void Ring(const FVector& At, float Radius, const FLinearColor& Color, float Seconds);
	/** F1: rings of towers and bosses wider than WideRing are only a line on the ground, so the road stays visible inside them. */
	static inline bool bThinRings = true;
	static constexpr float WideRing = 1200.f;
	/** F1 "What costs speed": real sun shadows on FX balls, personal waves and snowmen. Off by default. */
	static inline bool bCastShadows = false;
	/** F1 "What costs speed": tornadoes in one spinning piece instead of 26 balls. The owner chose this look from pictures. */
	static inline bool bLightTornado = true;
	void SyncShadows();

	// Drawn for one frame, so call them every frame while they last.
	void Wave(const FFxWave& W, bool bLeftAndRight = true);
	/** A crooked beam that looks different for every seed. */
	void Bolt(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, int32 Seed);
	/** A dark little storm cloud, for one moment. */
	void Cloud(const FVector& At, float Big = 1.f);
	void Tornado(const FVector& At, float Radius, float Height, float Spin);
	void Beam(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Glow);
	/** A see-through column of light that softens at its rim and where it meets the ground. */
	void LightBeam(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Glow, float Solid = 0.45f);
	void Star(const FVector& At, float Yaw, float Size, bool bLarge);
	void Snowman(const FVector& At, float Yaw, float Size);
	void Disc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha, const FQuat& Lies = FQuat::Identity);
	/** An evenly colored strip that lies on the ground. Side is how the ground runs across it, from one edge to the other. */
	void Band(const FVector& From, const FVector& To, const FVector& Side, float Width, const FLinearColor& Color, float Alpha);
	bool ShowsBands() const { return Bands.HasShownInstances(); }
	/** The boss has committed to a warning. Keep its size and timing even in a stack of hits. */
	void WarningDisc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha);

	static FLinearColor Tint(EFxLook Look);
	int32 ActiveShots() const { return Shots.Num(); }
	int32 ActiveRings() const { return Rings.Num(); }

private:
	friend class FRoundSave;
	struct FRing { FVector At; float Radius, Time, Seconds; FLinearColor Color; bool bWeapon = false; };
	struct FWarningDisc { FVector At; float Radius; FLinearColor Color; float Alpha; bool bCovered = false; };
	TArray<FWarningDisc, TInlineAllocator<4>> Warnings;
	void DrawDisc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha, bool bWeapon, const FQuat& Lies = FQuat::Identity, bool bWarns = false);
	/** For the height of the ground. Found once. */
	TWeakObjectPtr<class ACrowd> Ground;
	TArray<FFxShot> Shots, ScratchLanded;
	TArray<FRing> Rings;
	UPROPERTY() TObjectPtr<UPuffField> Puffs;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	FInstancePool Balls, Twisters, WaveL, WaveR, Beams, LightBeams, StarsSmall, StarsLarge, Discs, Bands, Snowmen;
	double Clock = 0.0;
	/** How many splashes there were in about the last second, for FClearFight. */
	float Recent = 0.f;
	/** Seconds of this frame. */
	float Step = 0.f;
};
