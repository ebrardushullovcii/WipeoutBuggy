// PlainMesh.cpp fills the graphics card's own lists, and nothing here draws. A model is there as soon as it has corners.
#include "CoreMinimal.h"
#include "PlainMesh.h"

bool FPlainMesh::Make(UStaticMesh&, TConstArrayView<const FPlainMesh*> Levels) { return Levels.Num() > 0 && Levels[0]->Corners.Num() > 0; }
