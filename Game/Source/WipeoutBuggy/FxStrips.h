#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "FxStrips.generated.h"

/**
 * One picture strip that plays somewhere. The name comes from data/strips.csv, the color from data/strip_paints.csv.
 *
 *   AFxStrips::Play(this, { "Water_Splash", At });
 *   AFxStrips::Play(this, { "Water_Splash", At, 1.2f, "Slush" });
 *   AFxStrips::Play(this, FStrip("Mud_Kick", At, 0.3f).Picture(0).Toward(Right).Moving(Velocity));
 *
 * At is the point where it stands, or where the wheel or the pipe is. Size 1 is the size in the table.
 */
struct FStrip
{
	FName Name;
	FVector At = FVector::ZeroVector;
	float Size = 1.f;
	/** None takes the color that is in the table. */
	FName Paint;
	/** Which of its looks, from 0. Below zero picks any. */
	int32 Look = INDEX_NONE;
	/** Not set: any for those that stand in the middle, and never for the others. Upright ones with a direction find out by themselves. */
	TOptional<bool> Mirror;
	/** Instead of the paint's main color. */
	TOptional<FLinearColor> Color;
	/** Where it goes: the line of a bolt or a jet, or the side a wheel throws to. */
	FVector Way = FVector::ZeroVector;
	FVector Vel = FVector::ZeroVector;
	float Gravity = 0.f, Drag = 0.f;
	/** Its size at the end, compared with the start. */
	float Grow = 1.f;
	/** How long a looping one stays. The others end with their last picture. */
	float Seconds = 0.f;
	float Delay = 0.f;
	/** Below 1 it is see-through. */
	float Solid = 1.f;
	float Speed = 1.f;
	/** Below 1 it is narrower across its direction. For those that lie along a line with their middle on it, like a jet of flame. */
	float Thin = 1.f;
	/** May hide the road. Only for the test menu and for films. */
	bool bAnySize = false;

	FStrip() = default;
	FStrip(FName InName, const FVector& InAt, float InSize = 1.f, FName InPaint = NAME_None) : Name(InName), At(InAt), Size(InSize), Paint(InPaint) {}
	FStrip& Picture(int32 V) { Look = V; return *this; }
	FStrip& Mirrored(bool b = true) { Mirror = b; return *this; }
	FStrip& Tinted(const FLinearColor& V) { Color = V; return *this; }
	FStrip& Toward(const FVector& V) { Way = V; return *this; }
	FStrip& Moving(const FVector& V, float InGravity = 0.f, float InDrag = 0.f) { Vel = V; Gravity = InGravity; Drag = InDrag; return *this; }
	FStrip& Growing(float V) { Grow = V; return *this; }
	FStrip& Lasting(float V) { Seconds = V; return *this; }
	FStrip& Later(float V) { Delay = V; return *this; }
	FStrip& Faded(float V) { Solid = V; return *this; }
	FStrip& Slim(float V) { Thin = V; return *this; }
	FStrip& Faster(float V) { Speed = V; return *this; }
	FStrip& AnySize() { bAnySize = true; return *this; }
};

/** The colors a strip wears, from data/strip_paints.csv. Shade is what the main color is multiplied with in the shadow. */
struct FStripPaint
{
	FLinearColor Main = FLinearColor::White, Bright = FLinearColor::White, Shade = FLinearColor(0.5f, 0.55f, 0.65f);
	/** Light that is only added: 1 for lightning and sparks, 0 for water, fog and smoke. */
	float Glow = 0.f;
};

enum class EStripFacing : uint8 { Camera, Upright, Ground, Along };

/** One row of data/strips.csv and everything that plays from it right now. */
struct FStripSheet
{
	FName Name, Paint;
	int32 Frames = 1, Looks = 1;
	float Fps = 20.f;
	bool bLoop = false;
	/** Soft ones are drawn after those with hard edges. */
	bool bSoft = false;
	EStripFacing Facing = EStripFacing::Camera;
	/** Size of the whole picture in cm. */
	FVector2f Cell = FVector2f(100.f, 100.f);
	/** The point that stands at At, from the upper left corner. The first look may have another one than the rest. */
	float PivotU = 0.5f, OthersPivotU = 0.5f, PivotV = 0.5f;
	FInstancePool Pool;

	float Middle(int32 Look) const { return Look > 0 ? OthersPivotU : PivotU; }
	/** Stands with its foot at one end of a line, like a jet of water. The others lie along it from left to right. */
	bool IsTall() const { return Cell.Y > Cell.X; }
};

/** Where the player looks from. */
struct FStripEye
{
	FVector At = FVector::ZeroVector, Forward = FVector::ForwardVector, Right = FVector::RightVector, Up = FVector::UpVector;
	/** Half the picture's width and height, one unit away. */
	float Wide = 0.81f, Tall = 0.455f;
};

/**
 * Plays the picture strips of art/effects: splashes, spray, fire, smoke, lightning. Every sheet is one instanced quad with one material, so one draw call,
 * however many of it play. It is made the first time somebody asks for it, and works on every map, with or without a round.
 */
UCLASS()
class AFxStrips : public AActor
{
	GENERATED_BODY()

public:
	AFxStrips();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** The one of this world. Call it once at the start, so the pictures load before they are needed. */
	static AFxStrips* Get(const UObject* Where);
	/** Plays it once, or for a while if it loops. */
	static void Play(const UObject* Where, const FStrip& Strip);
	/** Shows it for this one frame. For things that last as long as something else does, like the spray of a wheel. Clock says which picture. */
	static void Hold(const UObject* Where, const FStrip& Strip, float Clock);
	/** A bolt or a jet between two points, for this one frame, in as many pieces as it needs. */
	static void Line(const UObject* Where, const FStrip& Strip, const FVector& To, float Clock);
	int32 ActiveCount() const { return Live.Num(); }

	/** True when strips should show in the game, and their pictures have been imported. */
	static bool On(const UObject* Where);
	/** True when they also take the place of the little balls. */
	static bool Instead(const UObject* Where) { return Shown == 1 && On(Where); }
	/** False when Play would leave out everything within Spare cm of this place, because it's too far away or the screen is full. Ask before working out details. */
	static bool Shows(const UObject* Where, const FVector& At, float Spare = 0.f);

	// ---- For the F1 test menu
	/** 0 little balls as before, 1 strips, 2 both on top of each other. */
	static int32 Shown;
	/** In cm, how far away one still shows, and how many times as big everything is. Only Tower Defense changes these, because its camera is hundreds of metres away. */
	static inline float Reach = 14000.f, Bigger = 1.f;
	/** 1 is how they were made. */
	static float SizeOfAll, SpeedOfAll, GlowOfAll;
	/** How many at once. After that, the ones closest to their end make room. */
	static int32 Most;
	/** How tall one may get on the road ahead, as a share of the screen. */
	static float Room;
	/** How much of the screen all of them may cover together, counting every quad in full. After that, no new ones. */
	static float MostCover;

	int32 Playing() const { return Live.Num(); }
	int32 LastDrawn() const { return Drawn; }
	float Cover() const { return Covered; }
	/** Milliseconds of the last frame on the game thread. */
	float Cost() const { return Millis; }
	const TArray<FStripSheet>& Sheets() const { return All; }
	const TArray<FName>& Paints() const { return PaintNames; }
	bool HasArt() const { return bArt; }
	void Clear() { Live.Reset(); Now.Reset(); }

	/** Where the quad goes. Its local X runs to the right through the picture and Y down. Public for tests. */
	static FTransform Place(const FStripSheet& Sheet, const FVector& At, float Scale, int32 Look, const FVector& Way, float Turn, bool bMirror, const FStripEye& Eye);
	/** The biggest scale that leaves the road free there. */
	static float Fits(const FStripSheet& Sheet, const FVector& At, float Scale, const FStripEye& Eye);

private:
	struct FLive
	{
		int32 Sheet = 0, Look = 0;
		FVector At, Vel, Way;
		FLinearColor Main, Bright, Shade;
		float Glow = 0.f, Solid = 1.f, Size = 1.f, Grow = 1.f, Gravity = 0.f, Drag = 0.f, Age = 0.f, Life = 1.f, Start = 0.f, Speed = 1.f, Turn = 0.f, Thin = 1.f;
		bool bMirror = false, bAnySize = false;
	};
	struct FQuad { int32 Sheet; float Far; FTransform Where; float Data[12]; };

	bool ReadTables();
	bool Make(const FStrip& Strip, FLive& Into) const;
	void Show(const FLive& L, float Solid, const FStripEye& Eye);
	bool Look(FStripEye& Into) const;

	TArray<FStripSheet> All;
	TMap<FName, int32> ByName;
	TMap<FName, FStripPaint> Colors;
	TArray<FName> PaintNames;
	TArray<FLive> Live, Now;
	TArray<FQuad> Quads;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	FStripEye Seen;
	int32 Drawn = 0;
	float Covered = 0.f, Millis = 0.f;
	bool bArt = false;
};
