#include "TowerCount.h"
#include "Components/StaticMeshComponent.h"
#include "RoundGame.h"
#include "TowerActor.h"

FTowerCount FTowerCount::Of(const ARoundGame& Round)
{
	FTowerCount Out;
	TSet<FName> Names;
	// Two parts are alike when they are the same model with the same first paint. That's what Unreal can draw in one go.
	TSet<TPair<const UObject*, const UObject*>> Models;
	for (const ATowerActor* T : Round.AllTowers())
	{
		if (!T || !T->Info) continue;
		++Out.Towers;
		Names.Add(T->Info->Name);
		TInlineComponentArray<UStaticMeshComponent*> Parts(T);
		for (const UStaticMeshComponent* C : Parts)
		{
			if (!C || !C->GetStaticMesh() || !C->IsVisible()) continue;
			++Out.Shown;
			Models.Add(TPair<const UObject*, const UObject*>(C->GetStaticMesh(), C->GetMaterial(0)));
		}
	}
	Out.Kinds = Names.Num();
	Out.Different = Models.Num();
	return Out;
}
