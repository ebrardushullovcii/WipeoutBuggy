#pragma once
#include "SignKit.h"
/** The browser has only this one mode, so nothing comes along from the others. */
class SMenuScreens;
namespace Barefoot
{
	inline bool bOn = false;
	inline void Win(FName, FName) {}
	inline void Button(SMenuScreens&, const Sign::FPainter&, FVector2f, FVector2f, FName, FName, bool = false) {}
}
