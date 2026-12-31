#pragma once

#include "CoreMinimal.h"

/** How the shadows of towers are drawn. All of it works live, in F1 > What costs speed. */
struct FTowerShadows
{
	/** Merged towers up close throw the shadow of their lighter version (wb.MergedLightShadows). */
	static inline bool bLightMerged = false;
	/** Joined towers throw the shadow of this version when they show a finer one, 0 to 4 (wb.TowerShadowVersion). 0 is always their own. */
	static inline int32 Version = 0;
};
