#pragma once

#include "CoreMinimal.h"

/**
 * Dark see-through pictures are drawn without light.
 *
 * The soft shadow under every shot of the car's weapons is a black picture on a see-through sheet ("Burp_Shadow"). Its paint works out the sun, the
 * sky and the shine for every pixel, like glass, and then multiplies all of it with black. In merged_crowd that is the biggest pixel shader on the
 * screen, on 35 sheets. Black without light darkens the ground the same way with a tenth of the work.
 *
 * build_weapons.py makes a twin for such a picture, with "_Flat" behind its name. While this is on, every group of pieces that wears a see-through
 * paint with such a twin wears the twin. Off at first: F1 > Light & shadows, or -SpeedOn=FlatShadowPictures=1.
 */
struct FFlatPaint
{
	static bool IsOn();
	static void Set(bool bOn);
};
