// Nothing is drawn here, so the game's PooledMeshProxy.cpp, which only tells the graphics card when to use a lighter version, stays out.
#include "PooledMesh.h"

FPrimitiveSceneProxy* UPooledMeshComponent::CreateStaticMeshSceneProxy(Nanite::FMaterialAudit&, bool) { return nullptr; }
