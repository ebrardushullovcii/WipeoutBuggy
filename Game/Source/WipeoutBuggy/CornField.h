#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "CornLanes.h"

class AActor;

/**
 * Corn that stands or lies flat, in patches of 3 x 3 m: which patches there are, the plants you see, and what lies flat. The corn field and the race Short Cut both use it.
 * Places are in the game's own axes and in cm. Nobody has to walk here for it to work, only the ways of the surfers (Lanes.Start) need the crowd's walking grid.
 */
class FCornField
{
public:
	/** Reads a cells file from art/map-corn or art/race-corn. False, with a line in the log, when it isn't there or can't be read. */
	bool Load(const FString& File);
	bool IsThere() const { return Cols > 0; }

	/** Puts up the plants, as parts of this actor, which has to keep them (a UPROPERTY). Ground gives the height at a place, in cm. */
	TArray<UInstancedStaticMeshComponent*> Plant(AActor& Home, TFunction<float(const FVector2f&)> InGround);
	/** Once a frame: lays down and stands up what changed. How much detail each patch gets is up to the graphics card. */
	void Show();

	/** Flattens the way from one place to another, Half cm to each side, for Lanes.Waves waves. */
	void Drive(const FVector2f& From, const FVector2f& To, float Half);
	/** The same, but it stays flat until StandUp. A race wants this one. */
	void Mow(const FVector2f& From, const FVector2f& To, float Half);
	void LieDown() { Lanes.LieDown(); bLook = true; }
	void StandUp() { Lanes.StandUp(); bLook = true; }
	void NewWave(int32 Wave) { Lanes.NewWave(Wave); bLook = true; }

	/** Does corn grow here, flat or not? */
	bool Grows(const FVector2f& At) const { const int32 i = Of(At); return i >= 0 && Stands[i]; }
	/** Does it stand here right now? */
	bool IsStanding(const FVector2f& At) const { const int32 i = Of(At); return i >= 0 && Stands[i] && !Lanes.IsFlat(i); }
	/** Which patch this is, or below zero outside of the map. */
	int32 Of(const FVector2f& At) const { return Cols ? Lanes.Of(At.X / 100.f, -At.Y / 100.f) : INDEX_NONE; }
	FVector2f MiddleOf(int32 Cell) const { return FVector2f((X0 + (Cell % Cols + .5f) * FCornLanes::Cell) * 100.f, (Y0 + (Cell / Cols + .5f) * FCornLanes::Cell) * -100.f); }

	/** What the F1 menu changes: how high it is, and up to how many metres away the plants are whole and simple. */
	float Height = 1.5f, Whole = 35.f, Simple = 110.f;
	bool bShow = true;
	/** Flat patches show combed straw. Without it, or without that mesh, they show their own plants pressed flat. */
	bool bStraw = true;

	FCornLanes Lanes;
	/** 1 where corn grows. Columns, rows, and the corner in metres on the map. */
	TArray<uint8> Stands;
	int32 Cols = 0, Rows = 0;
	float X0 = 0.f, Y0 = 0.f;
	/** Look for changes in the next Show. */
	bool bLook = true;

private:
	/** One mesh of the whole field: the plants or the combed straw, at one of their levels of detail. Each patch is in all levels and Unreal draws the one for its distance, so the whole field takes five draws and driving through it only touches the patches that fall. */
	struct FLevel { UInstancedStaticMeshComponent* Mesh = nullptr; TArray<FPrimitiveInstanceId> Ids; int32 Detail = 0; bool bStraw = false; };
	FTransform Patch(int32 Cell, bool bFlat, bool bAsStraw) const;
	/** From where to where each level is drawn. */
	void Reach();

	TArray<FLevel> Levels;
	/** The patches where corn grows, whether each is drawn flat (2 while it isn't drawn yet), and the ones that changed. */
	TArray<int32> Cells, Changed;
	TArray<uint8> Flat;
	TFunction<float(const FVector2f&)> Ground;
	float Tall = 1.f, Foot = 0.f, ShownHeight = -1.f, ShownWhole = -1.f, ShownSimple = -1.f, ShownQuality = -1.f;
	bool bPlain = false, bHasStraw = false, bShownStraw = true;
};
