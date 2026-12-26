#include "MoveBoxes.h"
#include "Engine/StaticMesh.h"
#include "HAL/CriticalSection.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "PooledMesh.h"
#include "UObject/UObjectIterator.h"

namespace MoveBoxesLocal
{
	// Unreal may build several pools at once on different threads.
	static FCriticalSection Lock;
	static TSet<FName> Missing;

	static TMap<FName, FMoveBoxes::FRow> Read()
	{
		TMap<FName, FMoveBoxes::FRow> Out;
		TArray<FString> Lines;
		if (!FFileHelper::LoadFileToStringArray(Lines, *FMoveBoxes::File()))
		{
			UE_LOG(LogTemp, Warning, TEXT("Move boxes: no table. Everything that moves in its paint is always drawn"));
			return Out;
		}
		for (int32 i = 1; i < Lines.Num(); ++i)
		{
			TArray<FString> Cells;
			Lines[i].ParseIntoArray(Cells, TEXT(","), false);
			if (Cells.Num() < 13) continue;
			const auto Point = [&Cells](int32 First) { return FVector(FCString::Atod(*Cells[First]), FCString::Atod(*Cells[First + 1]), FCString::Atod(*Cells[First + 2])); };
			Out.Add(FName(*Cells[0]), { FBox(Point(1), Point(4)), FBox(Point(7), Point(10)) });
		}
		return Out;
	}
}

FString FMoveBoxes::File() { return FPaths::ProjectContentDir() / TEXT("Data/move_boxes.csv"); }

TMap<FName, FMoveBoxes::FRow>& FMoveBoxes::Rows()
{
	static TMap<FName, FRow> All = MoveBoxesLocal::Read();
	return All;
}

FName FMoveBoxes::ModelKey(const FString& Path, FName ShortName)
{
	return Path.StartsWith(TEXT("/Game/Art/Pieces/")) ? FName(*Path) : ShortName;
}

bool FMoveBoxes::Find(const UStaticMesh* Mesh, FBox& Out)
{
	const FRow* Row = Mesh ? Rows().Find(ModelKey(Mesh->GetPathName(), Mesh->GetFName())) : nullptr;
	if (!Row) return false;
	const FBox Now = Mesh->GetBoundingBox();
	if (!Now.Min.Equals(Row->Rest.Min, 1.) || !Now.Max.Equals(Row->Rest.Max, 1.)) return false;
	Out = Row->Moving;
	return true;
}

FBoxSphereBounds FMoveBoxes::For(const UStaticMesh* Mesh)
{
	FBox Box(ForceInit);
	if (Find(Mesh, Box)) return FBoxSphereBounds(Box);
	FScopeLock Safe(&MoveBoxesLocal::Lock);
	if (Mesh && !MoveBoxesLocal::Missing.Contains(Mesh->GetFName()))
	{
		MoveBoxesLocal::Missing.Add(Mesh->GetFName());
		UE_LOG(LogTemp, Display, TEXT("Move boxes: %s isn't measured, so it's always drawn. -MoveBoxes=Write measures it"), *Mesh->GetName());
	}
	return FBoxSphereBounds(FBox(FVector(-Never), FVector(Never)));
}

FString FMoveBoxes::Summary()
{
	FScopeLock Safe(&MoveBoxesLocal::Lock);
	return FString::Printf(TEXT("%d models measured, %d always drawn"), Rows().Num(), MoveBoxesLocal::Missing.Num());
}

void FMoveBoxes::Set(bool bNow)
{
	if (bNow == bOn) return;
	bOn = bNow;
	for (TObjectIterator<UPooledMeshComponent> It; It; ++It)
	{
		if (!It->GetWorld() || !It->GetWorld()->IsGameWorld()) continue;
		It->ForgetBox();
		if (It->IsRegistered()) It->MarkRenderStateDirty();
	}
}
