#include "CornField.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "UnrealEngine.h"

namespace CornField
{
	const FLinearColor Green(.34f, .42f, .08f), Straw(.86f, .66f, .2f);
	/** Unreal measures to the middle of a patch, and nobody should see the next level before the distance in the F1 menu. */
	constexpr float Spare = 5.f;
	/** Further than any map is wide, in cm. Without an end Unreal ignores the beginning too. */
	constexpr float Endless = 5000000.f;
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
	Lanes.Drive(From.X / 100.f, -From.Y / 100.f, To.X / 100.f, -To.Y / 100.f);
	bLook = true;
}

void FCornField::Mow(const FVector2f& From, const FVector2f& To, float Half)
{
	if (!Cols) return;
	Lanes.Mow(From.X / 100.f, -From.Y / 100.f, To.X / 100.f, -To.Y / 100.f, Half / 100.f);
	bLook = true;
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
	for (int32 i = 0; i < Stands.Num(); ++i) if (Stands[i]) Cells.Add(i);
	Flat.Init(2, Cells.Num()); // neither, so all get their place the first time
	const auto Add = [&](UStaticMesh* Shape, int32 Detail, bool bLying)
	{
		UInstancedStaticMeshComponent* M = NewObject<UInstancedStaticMeshComponent>(&Home);
		M->SetMobility(EComponentMobility::Movable);
		M->SetStaticMesh(Shape);
		if (Look) M->SetMaterial(0, Look);
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		M->SetGenerateOverlapEvents(false);
		M->SetCanEverAffectNavigation(false);
		M->SetCastShadow(false);
		M->SetHasPerInstancePrevTransforms(false);
		M->SetUseConservativeBounds(true); // or it goes over the whole field again for every patch that falls
		M->NumCustomDataFloats = bPlain ? 5 : 0;
		if (!bPlain) M->SetForcedLodModel(Detail + 1);
		if (Detail == 2) M->SetEvaluateWorldPositionOffset(false); // that far away the wind moves less than a dot on the screen, like for the other plants
		M->SetUsingAbsoluteLocation(true);
		M->SetUsingAbsoluteRotation(true);
		M->SetUsingAbsoluteScale(true);
		M->SetupAttachment(Home.GetRootComponent());
		M->RegisterComponent();
		FLevel& L = Levels.AddDefaulted_GetRef();
		L.Mesh = M; L.Detail = Detail; L.bStraw = bLying;
		L.Ids.SetNum(Cells.Num());
		All.Add(M);
	};
	for (int32 i = 0; i < (bPlain ? 1 : 3); ++i) Add(Mesh, i, false);
	bHasStraw = Combed != nullptr;
	for (int32 i = 0; Combed && i < 2; ++i) Add(Combed, i, true); // empty until a car comes by, and an empty one is never drawn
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

void FCornField::Reach()
{
	// Unreal multiplies these distances by the quality setting for the view, and the corn should look the same on every setting.
	const float Quality = FMath::Max(GetCachedScalabilityCVars().ViewDistanceScale, .01f);
	if (ShownWhole == Whole && ShownSimple == Simple && ShownQuality == Quality) return;
	ShownWhole = Whole; ShownSimple = Simple; ShownQuality = Quality;
	const float First = (Whole + CornField::Spare) * 100.f / Quality, Second = FMath::Max((Simple + CornField::Spare) * 100.f / Quality, First), Last = CornField::Endless / Quality;
	for (FLevel& L : Levels)
	{
		if (bPlain) continue;
		L.Mesh->InstanceMinDrawDistance = L.Detail == 0 ? 0 : L.Detail == 1 ? First : Second;
		L.Mesh->SetCullDistances(0, L.Detail == 0 ? First : L.Detail == 1 && !L.bStraw ? Second : Last);
		L.Mesh->MarkRenderStateDirty();
	}
}

void FCornField::Show()
{
	Reach();
	for (FLevel& L : Levels) if (L.Mesh->IsVisible() != bShow) L.Mesh->SetVisibility(bShow);
	const bool bAll = ShownHeight != Height || bShownStraw != bStraw;
	if (!bLook && !bAll) return;
	bLook = false; ShownHeight = Height; bShownStraw = bStraw;
	Changed.Reset();
	for (int32 i = 0; i < Cells.Num(); ++i) if (const uint8 Is = Lanes.IsFlat(Cells[i]); Is != Flat[i] || bAll) { Flat[i] = Is; Changed.Add(i); }
	if (Changed.IsEmpty()) return;
	const bool bAsStraw = bHasStraw && bStraw;
	TArray<FTransform> Plants, Lying;
	for (const int32 i : Changed)
	{
		const bool bLies = Flat[i] == 1;
		if (bAsStraw && bLies) Lying.Add(Patch(Cells[i], true, true));
		else Plants.Add(Patch(Cells[i], bLies, false));
	}
	for (FLevel& L : Levels)
	{
		// Straw takes over the patches it lies on, so a patch is in one of the two and never in both.
		const TArray<FTransform>& At = L.bStraw ? Lying : Plants;
		TArray<FTransform> New;
		TArray<int32> Who;
		int32 k = 0;
		for (const int32 i : Changed)
		{
			FPrimitiveInstanceId& Id = L.Ids[i];
			if ((bAsStraw && Flat[i] == 1) != L.bStraw) { if (Id.IsValid()) { L.Mesh->RemoveInstancesById(MakeArrayView(&Id, 1)); Id = FPrimitiveInstanceId(); } continue; }
			if (Id.IsValid()) L.Mesh->UpdateInstanceTransformById(Id, At[k++], true, true);
			else { New.Add(At[k++]); Who.Add(i); }
		}
		const TArray<FPrimitiveInstanceId> Ids = New.Num() ? L.Mesh->AddInstancesById(New, true, false) : TArray<FPrimitiveInstanceId>();
		for (int32 n = 0; n < Ids.Num(); ++n) L.Ids[Who[n]] = Ids[n];
		if (bPlain) for (const int32 i : Changed)
		{
			const FLinearColor C = (Flat[i] == 1 ? CornField::Straw : CornField::Green) * (.85f + .3f * FMath::Frac(Cells[i] * .618f));
			const float Colors[] = { C.R, C.G, C.B, 0.f, 1.f };
			L.Mesh->SetCustomDataById(MakeArrayView(&L.Ids[i], 1), Colors);
		}
	}
}
