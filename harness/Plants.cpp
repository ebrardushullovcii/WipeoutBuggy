// Nobody looks at the trees here, so the game's PlantDraw.cpp, which only talks to the graphics card, stays out.
#include "PlantDraw.h"

bool FPlantDraw::IsPlant(const UInstancedStaticMeshComponent*) { return false; }
void FPlantDraw::Start(AArtInstances&) {}
void FPlantDraw::Apply(UWorld*) {}
FIntPoint FPlantDraw::Count(const UWorld*) { return FIntPoint(0, 0); }
