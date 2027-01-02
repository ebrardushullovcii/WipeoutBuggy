#pragma once

// Rocks that the game cuts itself, so that every island has its own kind in its own two colours.
#include "CoreMinimal.h"

class UStaticMesh;

namespace TideGround
{
	/** Model: the rocks the theme names, as on the big maps. The others are cut here: round boulders, layered slabs, six-sided columns, crystals, and sharp blocks of ice. */
	enum class EStone : uint8 { Model, Boulder, Slab, Column, Crystal, Ice, Floe, Plinth, Giant };
	/** What a tower stands on where the ground falls away, in centimetres: its top is at 0, and it goes 14 m down. Every second one is made of columns. */
	constexpr int32 PlinthCuts = 6;
	/** Giant is no stone: things from a holiday that are as tall as a house and that only one island has. 0 is a bottle of sunscreen, 1 the binoculars of a viewpoint, 2 a bucket of suds, 3 a lemon squeezer. 10 to 12 are the lemons of the three citrus trees. About 3 m high, for a size of around 10. */
	/** How many different ones there are of each kind. */
	constexpr int32 StoneCuts = 8;
	/** One of them, about a metre from its middle to its side. Low and High are its colours, and Cap lies on everything flat if it isn't 0. */
	UStaticMesh* CutStone(UObject* Owner, EStone Kind, int32 Which, uint32 Low, uint32 High, uint32 Cap, bool bWall = false);
}
