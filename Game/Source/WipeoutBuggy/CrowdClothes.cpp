// Which clothes the basic enemies and the halfway boss wear on this map, and the switches that bring the coast's back.
#include "CrowdClothes.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"

namespace
{
	/** What stands behind the coast's name of a model, for every map with clothes of its own. */
	struct FMapClothes { const TCHAR* Map; const TCHAR* Ending; };
	const FMapClothes Maps[] = { { TEXT("Redwater"), TEXT("Desert") }, { TEXT("Dam"), TEXT("Dam") }, { TEXT("Ship"), TEXT("Ship") }, { TEXT("Corn"), TEXT("Corn") }, { TEXT("Airport"), TEXT("Airport") }, { TEXT("Ski"), TEXT("Ski") }, { TEXT("Moon"), TEXT("Moon") },
		// The lands that only a Road Trip has borrow: tourists in the park, work clothes in the city, and something warm for bed.
		{ TEXT("Park"), TEXT("Airport") }, { TEXT("City"), TEXT("Dam") }, { TEXT("Nap"), TEXT("Ski") } };
	FString EndingOf(FName Map) { for (const FMapClothes& M : Maps) if (Map == M.Map) return M.Ending; return FString(); }
	// Multiple levels, other maps' variants and the pool setup all ask about the same outfit.
	TMap<FString, bool> CompleteOutfits;
	FString PackageOf(const FString& Name, int32 Level) { return FString::Printf(TEXT("/Game/Art/Crowd/%s_%d"), *Name, Level); }
}

void FCrowdClothes::Begin(FName Map, const TArray<FString>& Looks, const TArray<FString>& Bosses)
{
	Worn.Reset();
	CompleteOutfits.Reset();
	Known = TSet<FString>(Looks);
	BossLooks = TSet<FString>(Bosses);
	Ending = EndingOf(Map);
	bTravels = Map == "Blank";
}

void FCrowdClothes::Travel(FName Map)
{
	if (!bTravels || Ending == EndingOf(Map)) return;
	Ending = EndingOf(Map);
	Change();
}

FString FCrowdClothes::For(const FString& Name)
{
	if (!(BossLooks.Contains(Name) ? bBosses : bOn) || Ending.IsEmpty() || Known.Contains(Name + Ending)) return Name;
	const FString Dressed = Name + Ending;
	if (const bool* Ready = CompleteOutfits.Find(Name)) return *Ready ? Dressed : Name;
	bool bReady = FPackageName::DoesPackageExist(PackageOf(Dressed, 0));
	// Half an outfit isn't worn: a finer model would stand in for the missing one, for everybody far away.
	for (int32 L = 1; bReady && L < 4; ++L) if (!FPackageName::DoesPackageExist(PackageOf(Dressed, L)) && FPackageName::DoesPackageExist(PackageOf(Name, L))) bReady = false;
	CompleteOutfits.Add(Name, bReady);
	return bReady ? Dressed : Name;
}

FString FCrowdClothes::OwnerOf(const FString& Name)
{
	if (Known.Contains(Name)) return FString();
	for (const FMapClothes& M : Maps)
	{
		if (!Name.EndsWith(M.Ending)) continue;
		const FString Plain = Name.LeftChop(FCString::Strlen(M.Ending));
		return Known.Contains(Plain) || Plain.StartsWith(TEXT("Gear")) ? Plain : FString();
	}
	return FString();
}

bool FCrowdClothes::IsLeftOut(const FString& Name)
{
	const FString Owner = OwnerOf(Name);
	return !Owner.IsEmpty() && For(Owner) != Name;
}

void FCrowdClothes::Keep(UInstancedStaticMeshComponent* Group, const FString& Name, int32 Level)
{
	// On a trip it can be any land later.
	if (Group && bTravels) { Worn.Add({ Group, Name, Level }); return; }
	// Only on a map with clothes of its own is there anything to change.
	if (Group && !Ending.IsEmpty() && !Known.Contains(Name + Ending) && FPackageName::DoesPackageExist(PackageOf(Name + Ending, 0)))
		Worn.Add({ Group, Name, Level });
}

void FCrowdClothes::Set(bool bDress)
{
	if (bOn == bDress) return;
	bOn = bDress;
	Change();
}

void FCrowdClothes::SetBosses(bool bDress)
{
	if (bBosses == bDress) return;
	bBosses = bDress;
	Change();
}

void FCrowdClothes::Change()
{
	CompleteOutfits.Reset();
	for (const FWorn& W : Worn)
	{
		UInstancedStaticMeshComponent* Group = W.Group.Get();
		if (!Group) continue;
		// Some have no model for the farthest distance. Then the next one closer up stands in, as in ACrowd::Setup.
		const FString Name = For(W.Name);
		for (int32 L = W.Level; L >= 0; --L)
		{
			const FString Package = PackageOf(Name, L);
			if (!FPackageName::DoesPackageExist(Package)) continue;
			UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(Package + TEXT(".") + FPackageName::GetShortName(Package)).TryLoad());
			if (!Mesh) continue;
			if (Group->GetStaticMesh() != Mesh) Group->SetStaticMesh(Mesh);
			break;
		}
	}
}
