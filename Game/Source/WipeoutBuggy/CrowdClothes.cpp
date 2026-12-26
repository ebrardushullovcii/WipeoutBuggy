// Which clothes the basic enemies wear on this map, and the switch that brings the coast's back.
#include "CrowdClothes.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"

namespace
{
	const TCHAR* const Endings[] = { TEXT("Desert"), TEXT("Dam") };
	FString PackageOf(const FString& Name, int32 Level) { return FString::Printf(TEXT("/Game/Art/Crowd/%s_%d"), *Name, Level); }
}

void FCrowdClothes::Begin(FName Map, const TArray<FString>& Looks)
{
	Worn.Reset();
	Known = TSet<FString>(Looks);
	Ending = Map == "Redwater" ? Endings[0] : Map == "Dam" ? Endings[1] : TEXT("");
}

FString FCrowdClothes::For(const FString& Name)
{
	if (!bOn || Ending.IsEmpty() || Known.Contains(Name + Ending)) return Name;
	const FString Candidate = Name + Ending;
	// Every baked set contains at least LODs 0 to 2. Never promote a partial set to the far pool.
	for (int32 L = 0; L < 3; ++L) if (!FPackageName::DoesPackageExist(PackageOf(Candidate, L))) return Name;
	return Candidate;
}

bool FCrowdClothes::IsClothes(const FString& Name)
{
	if (Known.Contains(Name)) return false;
	for (const TCHAR* End : Endings)
	{
		if (!Name.EndsWith(End)) continue;
		const FString Plain = Name.LeftChop(FCString::Strlen(End));
		return Known.Contains(Plain) || Plain.StartsWith(TEXT("Gear"));
	}
	return false;
}

void FCrowdClothes::Keep(UInstancedStaticMeshComponent* Group, const FString& Name, int32 Level)
{
	// Only on a map with clothes of its own is there anything to change.
	if (Group && !Ending.IsEmpty() && !Known.Contains(Name + Ending) && FPackageName::DoesPackageExist(PackageOf(Name + Ending, 0)))
		Worn.Add({ Group, Name, Level });
}

void FCrowdClothes::Set(bool bDress)
{
	if (bOn == bDress) return;
	bOn = bDress;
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
