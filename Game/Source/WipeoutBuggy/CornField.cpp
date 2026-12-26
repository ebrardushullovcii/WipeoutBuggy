#include "CornField.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "Materials/MaterialInterface.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "PooledMesh.h"

namespace CornField
{
	const FLinearColor Green(.34f, .42f, .08f), Straw(.86f, .66f, .2f);
	/** So many patches to each side of a block. One block is one component, so what's out of sight costs nothing. */
	constexpr int32 Block = 8;
}

bool FCornField::Load(const FString& File)
{
	TArray<uint8> Packed;
	if (!FFileHelper::LoadFileToArray(Packed, *File) || Packed.Num() < 18) { UE_LOG(LogTemp, Error, TEXT("Corn: %s is missing"), *File); return false; }
	int32 Size = 0;
	FMemory::Memcpy(&Size, Packed.GetData() + Packed.Num() - 4, 4);
	if (Size < 28 || Size > 4 * 1024 * 1024) { UE_LOG(LogTemp, Error, TEXT("Corn: %s has a strange size"), *File); return false; }
	TArray<uint8> Raw;
	Raw.SetNumUninitialized(Size);
	if (!FCompression::UncompressMemory(NAME_Gzip, Raw.GetData(), Size, Packed.GetData(), Packed.Num())) { UE_LOG(LogTemp, Error, TEXT("Corn: %s can't be unpacked"), *File); return false; }
	int32 Head[6];
	FMemory::Memcpy(Head, Raw.GetData() + 4, sizeof(Head));
	if (FMemory::Memcmp(Raw.GetData(), "WBCN", 4) != 0 || Head[0] != 1 || Head[1] <= 0 || Head[2] <= 0 || Head[3] != FCornLanes::Cell * 100 || 28 + (int64)Head[1] * Head[2] != Size) { UE_LOG(LogTemp, Error, TEXT("Corn: %s isn't a file this version can read"), *File); return false; }
	Cols = Head[1]; Rows = Head[2]; X0 = Head[4] / 100.f; Y0 = Head[5] / 100.f;
	Stands.SetNumUninitialized(Cols * Rows);
	FMemory::Memcpy(Stands.GetData(), Raw.GetData() + 28, Cols * Rows);
	Lanes.Lay(Cols, Rows, X0, Y0);
	return true;
}

void FCornField::Drive(const FVector2f& From, const FVector2f& To, float Half)
{
	if (!Cols) return;
	Lanes.Half = Half / 100.f;
	// Only a patch that stood until now changes the picture. Most of the time a car drives where the corn is flat already, and then nobody has to look through all patches.
	const bool bWas = Lanes.bDirty;
	Lanes.bDirty = false;
	Lanes.Drive(From.X / 100.f, -From.Y / 100.f, To.X / 100.f, -To.Y / 100.f);
	bLook |= Lanes.bDirty;
	Lanes.bDirty |= bWas;
}

void FCornField::Mow(const FVector2f& From, const FVector2f& To, float Half)
{
	if (!Cols) return;
	const bool bWas = Lanes.bDirty;
	Lanes.bDirty = false;
	Lanes.Mow(From.X / 100.f, -From.Y / 100.f, To.X / 100.f, -To.Y / 100.f, Half / 100.f);
	bLook |= Lanes.bDirty;
	Lanes.bDirty |= bWas;
}

TArray<UInstancedStaticMeshComponent*> FCornField::Plant(AActor& Home, TFunction<float(const FVector2f&)> InGround)
{
	TArray<UInstancedStaticMeshComponent*> All;
	Ground = MoveTemp(InGround);
	UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Corn/Plants/Corn_LOD0.Corn_LOD0")).TryLoad());
	UMaterialInterface* Look = nullptr;
	if (!Mesh)
	{
		Mesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad());
		Look = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	}
	if (!Mesh) return All;
	bPlain = Look != nullptr;
	UStaticMesh* Combed = bPlain ? nullptr : Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Corn/Plants/CornFlat_LOD0.CornFlat_LOD0")).TryLoad());
	const FBox Box = Mesh->GetBoundingBox();
	Tall = FMath::Max((float)Box.GetSize().Z, 1.f); Foot = (float)Box.Min.Z;
	TMap<int32, int32> Which;
	for (int32 i = 0; i < Stands.Num(); ++i)
	{
		if (!Stands[i]) continue;
		const int32 Key = i / Cols / CornField::Block * 1000 + i % Cols / CornField::Block;
		const int32* Is = Which.Find(Key);
		const int32 To = Is ? *Is : Which.Add(Key, Blocks.AddDefaulted());
		Blocks[To].Cells.Add(i);
	}
	// A pool's mesh takes its size from the pool. The corn fills its blocks itself, so without this they'd count as a point far under the ground and never be drawn.
	const auto Own = [](UInstancedStaticMeshComponent* M) { if (UPooledMeshComponent* P = Cast<UPooledMeshComponent>(M)) P->MeasureItself(); M->SetHasPerInstancePrevTransforms(false); };
	for (FBlock& B : Blocks)
	{
		B.Mesh = FInstancePool::Make(&Home, Mesh, bPlain ? 5 : 0, false);
		Own(B.Mesh);
		if (Look) B.Mesh->SetMaterial(0, Look);
		All.Add(B.Mesh);
		if (Combed) // empty until a car comes by, and an empty one is never drawn
		{
			B.Straw = FInstancePool::Make(&Home, Combed, 0, false);
			Own(B.Straw);
			All.Add(B.Straw);
		}
		for (const int32 c : B.Cells) B.Middle += MiddleOf(c) / (float)B.Cells.Num();
		B.Flat.Init(2, B.Cells.Num()); // neither, so all get their place the first time
	}
	bLook = true;
	return All;
}

FTransform FCornField::Patch(int32 Cell, bool bFlat, bool bAsStraw) const
{
	const FVector2f P = MiddleOf(Cell);
	const FVector Up = FVector(Ground(P - FVector2f(150, 0)) - Ground(P + FVector2f(150, 0)), Ground(P - FVector2f(0, 150)) - Ground(P + FVector2f(0, 150)), 300.f).GetSafeNormal();
	// Every patch looks a little different, always in the same way.
	const float Luck = FMath::Frac(FMath::Sin(Cell * 12.9898f) * 43758.547f), High = Height * 100.f * (bFlat ? .09f : .85f + .3f * Luck);
	const FQuat Lies = FQuat::FindBetweenNormals(FVector::UpVector, Up);
	// Straw is only turned by half turns, so a lane looks combed in one direction and not like a chess board.
	if (bAsStraw) return FTransform(Lies * FQuat(FVector::UpVector, FMath::FloorToInt(Luck * 2.f) * PI), FVector(P.X, P.Y, Ground(P)));
	const FVector Size(bPlain ? 2.7f : 1.f, bPlain ? 2.7f : 1.f, High / Tall);
	return FTransform(Lies * FQuat(FVector::UpVector, FMath::FloorToInt(Luck * 4.f) * PI * .5f), FVector(P.X, P.Y, Ground(P)) - Lies.RotateVector(FVector(0, 0, Foot * Size.Z)), Size);
}

void FCornField::Show(const FVector& Eye)
{
	const bool bTall = ShownHeight != Height || bShownStraw != bStraw;
	ShownHeight = Height; bShownStraw = bStraw;
	if (bLook || bTall)
	{
		bLook = false;
		TArray<FTransform> All, Flat;
		TArray<float> Colors;
		for (FBlock& B : Blocks)
		{
			bool bAny = bTall;
			const int32 NumCells = B.Cells.Num();
			const int32* CellsPtr = B.Cells.GetData();
			uint8* FlatPtr = B.Flat.GetData();
			for (int32 i = 0; i < NumCells; ++i) if (const uint8 Is = Lanes.IsFlat(CellsPtr[i]); Is != FlatPtr[i]) { FlatPtr[i] = Is; bAny = true; }
			if (!bAny) continue;
			All.Reset(); Flat.Reset(); Colors.Reset();
			const bool bAsStraw = B.Straw && bStraw;
			for (int32 i = 0; i < NumCells; ++i)
			{
				if (bAsStraw && FlatPtr[i] == 1) { Flat.Add(Patch(CellsPtr[i], true, true)); continue; }
				All.Add(Patch(CellsPtr[i], FlatPtr[i] == 1, false));
				if (bPlain)
				{
					const FLinearColor C = (FlatPtr[i] == 1 ? CornField::Straw : CornField::Green) * (.85f + .3f * FMath::Frac(CellsPtr[i] * .618f));
					Colors.Append({ C.R, C.G, C.B, 0.f, 1.f });
				}
			}
			// Straw takes over the patches it lies on, so there are not always equally many plants.
			const auto Fill = [](UInstancedStaticMeshComponent& M, const TArray<FTransform>& At)
			{
				if (M.GetInstanceCount() == At.Num()) { if (At.Num()) M.BatchUpdateInstancesTransforms(0, At, true, FInstancePool::bRebuild, true); return; }
				M.ClearInstances();
				if (At.Num()) M.AddInstances(At, false, true, false);
			};
			Fill(*B.Mesh, All);
			if (B.Straw) Fill(*B.Straw, Flat);
			if (bPlain) B.Mesh->SetCustomData(0, NumCells - 1, Colors, FInstancePool::bRebuild);
		}
	}
	const FVector2f Eye2D(Eye.X, Eye.Y);
	const float WholeSq = Whole > 0.f ? FMath::Square((Whole + 14.f) * 100.f) : -1.f;
	const float SimpleSq = Simple > 0.f ? FMath::Square((Simple + 14.f) * 100.f) : -1.f;
	for (FBlock& B : Blocks)
	{
		// From the nearest edge of the block. The mesh has three levels: whole plants, a few fat spikes, one lump.
		const float DistSq = FVector2f::DistSquared(B.Middle, Eye2D);
		const int32 Detail = DistSq < WholeSq ? 1 : DistSq < SimpleSq ? 2 : 3;
		if (Detail != B.Detail) { B.Detail = Detail; if (!bPlain) B.Mesh->SetForcedLodModel(Detail); if (B.Straw) B.Straw->SetForcedLodModel(FMath::Min(Detail, 2)); }
		if (B.Mesh->IsVisible() != bShow) B.Mesh->SetVisibility(bShow);
		if (B.Straw && B.Straw->IsVisible() != bShow) B.Straw->SetVisibility(bShow);
	}
}
