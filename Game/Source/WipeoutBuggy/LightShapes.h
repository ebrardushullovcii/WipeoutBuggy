#pragma once

#include "CoreMinimal.h"

class UStaticMesh;

/**
 * Unreal's own ball and tube have hundreds of triangles, however small they are on the screen, and splashes, sparks and beams show hundreds of them at once.
 * These look the same with as many as their size on the screen needs: fine up close, a few from far away. They're made when the game starts, so there's no file to import.
 */
class FLightShapes
{
public:
	/** F1, "What costs speed". */
	static inline bool bOn = true;
	/** The light version of Unreal's ball or tube. Anything else, or both while they're off, comes back as it is. */
	static UStaticMesh* For(UStaticMesh* Mesh);
	/** A round, lumpy cushion of cloud, 100 cm across and high. Seven on top of each other make a tornado (AFxField::Tornado). */
	static UStaticMesh* Cloud();
	/** Changes everything that's already there. */
	static void Set(bool bLight);
};
