#include "TowerFade.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "UObject/Package.h"

namespace
{
	const TCHAR* ThinKinds[] = { TEXT("M_TowerSkin"), TEXT("M_Atlas"), TEXT("M_AtlasGlass"), TEXT("M_AtlasWater"), TEXT("M_Painted") };
	FString ThinPath(const FString& Kind, bool bBoth) { return FString::Printf(TEXT("/Game/Art/TowerFade/%s_Thin%s"), *Kind, bBoth ? TEXT("Both") : TEXT("")); }
}

bool FTowerFade::IsHere()
{
	static const bool bHere = FPackageName::DoesPackageExist(ThinPath(ThinKinds[0], false));
	return bHere;
}

TArray<FString> FTowerFade::Paints()
{
	TArray<FString> Out;
	if (IsHere()) for (const TCHAR* Kind : ThinKinds) for (const bool bBoth : { false, true }) Out.Add(ThinPath(Kind, bBoth));
	return Out;
}

UMaterialInstanceDynamic* FTowerFade::Thin(UMaterialInterface* Paint)
{
	const UMaterial* Base = Paint ? Paint->GetBaseMaterial() : nullptr;
	if (!Base || !IsHere()) return nullptr;
	const FString Kind = Base->GetName();
	bool bKnown = false;
	for (const TCHAR* K : ThinKinds) bKnown |= Kind == K;
	if (!bKnown) return nullptr;
	// Whether a paint shows both sides can't be changed while playing, so there is one of each.
	const FString Path = ThinPath(Kind, Paint->IsTwoSided() && !Base->IsTwoSided());
	UMaterialInterface* From = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!From) return nullptr;
	UMaterialInstanceDynamic* Look = UMaterialInstanceDynamic::Create(From, GetTransientPackage());
	Look->CopyMaterialUniformParameters(Paint);
	return Look;
}
