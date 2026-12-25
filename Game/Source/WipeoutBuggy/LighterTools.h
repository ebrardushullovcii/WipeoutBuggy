#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "LighterTools.generated.h"

class UStaticMesh;

/** For Tools/lighten_models.py: gives a model lighter versions for further away. Does nothing outside the editor. */
UCLASS()
class ULighterTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Off says for each lighter version how many cm its surface, its paint and its moves may be away from the full model. The game shows it only from where that is at most this many dots on a 1440p screen.
	 * Every point that stays keeps its paint and its bones exactly, which Unreal's own way of thinning can't do: it mixes the numbers of the bones, and then the model tears.
	 * bStiff: no part of it ever moves against another, so what nobody can see from outside is left out as well.
	 * Versions that would save little are left out. Answers with the triangles of every version, the full one first, or nothing if it failed.
	 */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static TArray<int32> Lighten(UStaticMesh* Mesh, const TArray<float>& Off, float Dots = 2.f, bool bStiff = false);
};
