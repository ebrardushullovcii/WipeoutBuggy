// PlainMesh.cpp fills the graphics card's own lists, which this harness doesn't have. Like BuildFromMeshDescriptions in Engine.h, no model comes out of it.
#include "PlainMesh.h"

bool FPlainMesh::Make(UStaticMesh&, TConstArrayView<const FPlainMesh*>) { return false; }
