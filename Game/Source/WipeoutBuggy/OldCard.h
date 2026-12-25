#pragma once

#include "CoreMinimal.h"

/**
 * A graphics card or driver that can't do all of DirectX 12. Unreal then starts with DirectX 11 without a word, where the picture lacks a lot (no Nanite, other
 * shadows) and nobody has tried it. So the player hears what's wrong and what helps, and decides. A card that can't do DirectX 11 either never gets this far:
 * Unreal says so itself and ends the game.
 *
 *   -OldCard    shows the message on any computer
 */
class FOldCard
{
public:
	/** Once, when Unreal has chosen its way to draw and before the first picture. Ends the game if the player doesn't want to go on. */
	static void Check();
	/** Shows the message. True means "try it anyway". */
	static bool Ask();
};
