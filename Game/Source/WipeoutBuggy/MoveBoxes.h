#pragma once

#include "CoreMinimal.h"

class UStaticMesh;

/**
 * Bosses, enemies, weapons, animals and merged towers move on the graphics card: their paint bends every point with its bones. Unreal only knows the box
 * around the model at rest. The card checks that box to leave out what's behind something or outside the picture, so a whale 40 m above
 * its box disappeared as soon as the box was behind a hill.
 *
 * Content/Data/move_boxes.csv has a box for each such model that holds all of its moves. A model that moves in its paint and isn't in there, or has changed
 * since, gets a box so big that it's never left out. Forgetting to measure costs a little speed, and nothing ever disappears.
 *
 * -MoveBoxes=Write measures all of them and writes the table, -MoveBoxes only checks it. See MoveBoxTool.cpp.
 */
class FMoveBoxes
{
public:
	/** F1, "Engine picture settings". Off is Unreal's box around the model at rest, only to compare. */
	static inline bool bOn = true;
	static void Set(bool bNow);

	/** The box for everything this model can do. */
	static FBoxSphereBounds For(const UStaticMesh* Mesh);
	/** The same, but false when the model isn't in the table or has changed since. */
	static bool Find(const UStaticMesh* Mesh, FBox& Out);
	/** How many models the table has, and how many moving ones weren't in it so far. */
	static FString Summary();

	struct FRow
	{
		/** The model at rest, to notice when it has changed. */
		FBox Rest = FBox(ForceInit);
		FBox Moving = FBox(ForceInit);
	};
	/** Separate maps can give their models the same short name. Older sets keep their existing keys. */
	static FName ModelKey(const FString& Path, FName ShortName);
	static FString File();
	static TMap<FName, FRow>& Rows();
	/** Bigger than any map's view, so the camera is always inside and the card never leaves it out. */
	static constexpr double Never = 100000.;
};
