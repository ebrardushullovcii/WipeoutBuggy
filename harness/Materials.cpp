// Nobody counts shaders or pixels here: there is no graphics card. So the game's SpeedMaterials.cpp, which reads both from Unreal's renderer, stays out.
#include "SpeedMaterials.h"

bool FSpeedMaterials::Wanted() { return false; }
void FSpeedMaterials::Sample(UWorld*, const FString&, const FString&) {}
