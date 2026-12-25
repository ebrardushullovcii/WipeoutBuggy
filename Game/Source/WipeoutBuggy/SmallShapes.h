#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"

class AActor;

/** Unreal's own plain shapes, each a metre across around its middle. */
enum class ESmallShape : uint8 { Cube, Cylinder, Cone, Ball, Num };

/**
 * Plain shapes that stand in for the models of a small surprise until those are imported, like the ones the new maps' tricks are made of (FMapTrick::Put).
 * Four instanced meshes for everything, with the paint the tricks use, so there is nothing new to load or to prepare shaders for.
 * They are made before a round's first picture and sleep while nothing shows: then nobody calls Begin and End, and they cost nothing.
 */
class FSmallShapes
{
public:
	/** Makes the four meshes, hidden. */
	void Setup(AActor* Owner);
	/** Something was shown lately, so Begin and End still have to run to put it away. */
	bool IsAwake() const { return bAwake; }
	void Begin();
	void End();
	/** Shows a shape for one picture. Size is in cm, Middle is its middle. Glow above 1 shines. */
	void Put(ESmallShape Shape, const FVector& Middle, const FVector& Size, const FLinearColor& Color, const FQuat& Turn = FQuat::Identity, float Glow = 0.f);
	/** The same, where Foot is the middle of its underside when it stands upright. */
	void Stand(ESmallShape Shape, const FVector& Foot, const FVector& Size, const FLinearColor& Color, const FQuat& Turn = FQuat::Identity, float Glow = 0.f)
	{
		Put(Shape, Foot + Turn.RotateVector(FVector(0., 0., Size.Z * 0.5)), Size, Color, Turn, Glow);
	}

	/** From the F1 menu: also where the models are imported, to compare the two. */
	static inline bool bAlways = false;

private:
	FInstancePool Pools[(int32)ESmallShape::Num];
	bool bMade = false, bAwake = false, bUsed = false;
};

/** Puts the parts of a stand-in together: each part is given in the thing's own space, in cm, with X ahead, Y to its right and Z up, and lands in the world. */
struct FSmallFigure
{
	FSmallFigure(FSmallShapes& InShapes, const FVector& InAt, const FQuat& InTurn, float InSize = 1.f) : Shapes(InShapes), At(InAt), Turn(InTurn), Size(InSize) {}
	void Part(ESmallShape Shape, const FVector& Middle, const FVector& PartSize, const FLinearColor& Color, const FQuat& PartTurn = FQuat::Identity, float Glow = 0.f) const
	{
		Shapes.Put(Shape, At + Turn.RotateVector(Middle * Size), PartSize * Size, Color, Turn * PartTurn, Glow);
	}

	FSmallShapes& Shapes;
	FVector At;
	FQuat Turn;
	float Size;
};
