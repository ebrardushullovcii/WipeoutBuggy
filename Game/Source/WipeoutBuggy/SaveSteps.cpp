#include "SaveSteps.h"
#include "Dom/JsonObject.h"

TArray<FSaveSteps::FStep>& FSaveSteps::List()
{
	static TArray<FStep> Steps =
	{
		// Nothing yet: every file is still at version 1. The next one looks like this:
		// { TEXT("Profile"), 2, [](FJsonObject& Root) { Root.SetNumberField(TEXT("coins"), Root.GetNumberField(TEXT("points"))); } },
	};
	return Steps;
}

int32 FSaveSteps::Now(const FString& File)
{
	int32 V = 1;
	for (const FStep& S : List()) if (File == S.File) V = FMath::Max(V, S.To);
	return V;
}

int32 FSaveSteps::Of(const FJsonObject& Root)
{
	double V = 1.;
	Root.TryGetNumberField(TEXT("version"), V);
	return FMath::IsFinite(V) ? FMath::RoundToInt32(FMath::Clamp(V, 1., 1000000.)) : 1;
}

bool FSaveSteps::Lift(const FString& File, FJsonObject& Root)
{
	bool bAny = false;
	for (const FStep& S : List())
	{
		if (File != S.File || S.To <= Of(Root)) continue;
		S.Do(Root);
		Root.SetNumberField(TEXT("version"), S.To);
		bAny = true;
	}
	return bAny;
}
