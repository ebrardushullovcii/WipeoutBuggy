#include "CornField.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "StaticMeshResources.h"

namespace CornField
{
	const FLinearColor Green(.34f, .42f, .08f), Straw(.86f, .66f, .2f);
	/** Unreal measures to the middle of a patch, and nobody should see the next level before the distance in the F1 menu. */
	constexpr float Spare = 5.f;
	/** Half of what a thing as wide as it is far away fills of the screen's height, at 90 degrees and 16:9. */
	constexpr float Zoom = 8.f / 9.f;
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
	Look(From, To, Half);
}

void FCornField::Mow(const FVector2f& From, const FVector2f& To, float Half)
{
	if (!Cols) return;
	Lanes.Mow(From.X / 100.f, -From.Y / 100.f, To.X / 100.f, -To.Y / 100.f, Half / 100.f);
	Look(From, To, Half);
}

void FCornField::Look(const FVector2f& From, const FVector2f& To, float Half)
{
	const float Cell = FCornLanes::Cell * 100.f, More = Half + Cell;
	const auto Along = [&](float X) { return FMath::FloorToInt((X - X0 * 100.f) / Cell); };
	const auto Up = [&](float Y) { return FMath::FloorToInt((-Y - Y0 * 100.f) / Cell); };
	FIntRect R(Along(FMath::Min(From.X, To.X) - More), Up(FMath::Max(From.Y, To.Y) + More), Along(FMath::Max(From.X, To.X) + More) + 1, Up(FMath::Min(From.Y, To.Y) - More) + 1);
	R.Clip(FIntRect(0, 0, Cols, Rows));
	if (R.Width() <= 0 || R.Height() <= 0) return;
	if (Fresh.Area() > 0) Fresh.Union(R); else Fresh = R;
}

void FCornField::Plant(AActor& InHome, TFunction<float(const FVector2f&)> InGround, TFunction<void(UInstancedStaticMeshComponent*)> InKeep)
{
	Home = &InHome; Ground = MoveTemp(InGround); Keep = MoveTemp(InKeep);
	Paint = nullptr; Combed = nullptr;
	Mesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Corn/Plants/Corn_LOD0.Corn_LOD0")).TryLoad());
	if (!Mesh)
	{
		Mesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad());
		Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	}
	if (!Mesh) return;
	bPlain = Paint != nullptr;
	if (!bPlain) Combed = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Corn/Plants/CornFlat_LOD0.CornFlat_LOD0")).TryLoad());
	const FBox Box = Mesh->GetBoundingBox();
	Tall = FMath::Max((float)Box.GetSize().Z, 1.f); Foot = (float)Box.Min.Z;
	Build();
}

UInstancedStaticMeshComponent* FCornField::Make(UStaticMesh* Shape) const
{
	UInstancedStaticMeshComponent* M = NewObject<UInstancedStaticMeshComponent>(Home.Get());
	M->SetMobility(EComponentMobility::Movable);
	M->SetStaticMesh(Shape);
	if (Paint) M->SetMaterial(0, Paint);
	M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	M->SetGenerateOverlapEvents(false);
	M->SetCanEverAffectNavigation(false);
	M->SetCastShadow(false);
	M->SetHasPerInstancePrevTransforms(false);
	M->NumCustomDataFloats = bPlain ? 5 : 0;
	M->SetUsingAbsoluteLocation(true);
	M->SetUsingAbsoluteRotation(true);
	M->SetUsingAbsoluteScale(true);
	M->SetupAttachment(Home->GetRootComponent());
	return M;
}

void FCornField::Build()
{
	for (const FBlock& B : Blocks) for (UInstancedStaticMeshComponent* M : { B.Plants, B.Straw }) if (IsValid(M)) M->DestroyComponent();
	Blocks.Reset();
	ShownBlock = Block; ShownHeight = Height; bShownStraw = bStraw;
	Within.Init(INDEX_NONE, Stands.Num()); Place.Init(INDEX_NONE, Stands.Num()); Flat.Init(0, Stands.Num());
	const int32 Side = FMath::Max(Block, 1);
	TMap<FIntPoint, int32> Which;
	for (int32 i = 0; i < Stands.Num(); ++i)
	{
		if (!Stands[i]) continue;
		const FIntPoint Key(i % Cols / Side, i / Cols / Side);
		const int32* Is = Which.Find(Key);
		const int32 To = Is ? *Is : Which.Add(Key, Blocks.AddDefaulted());
		Within[i] = To; Place[i] = Blocks[To].Cells.Add(i);
	}
	TArray<FTransform> At;
	for (FBlock& B : Blocks)
	{
		B.Plants = Make(Mesh);
		At.Reset();
		for (const int32 c : B.Cells) At.Add(Patch(c, false, false));
		B.Plants->AddInstances(At, false, true, false);
		B.Plants->SetVisibility(bShow);
		B.Plants->RegisterComponent();
		Keep(B.Plants);
		if (bPlain) for (const int32 c : B.Cells) Set(c);
		if (!Combed) continue;
		B.Straw = Make(Combed); // empty until a car comes by, and an empty one is never drawn
		B.Straw->SetVisibility(bShow);
		B.Straw->RegisterComponent();
		Keep(B.Straw);
	}
	ShownWhole = -1.f;
	bLook = true;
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

FTransform FCornField::Gone(int32 Cell) const
{
	const FVector2f P = MiddleOf(Cell);
	return FTransform(FQuat::Identity, FVector(P.X, P.Y, Ground(P)), FVector(.0001));
}

void FCornField::Set(int32 Cell)
{
	FBlock& B = Blocks[Within[Cell]];
	const int32 At = Place[Cell];
	const bool bLies = Flat[Cell] != 0, bAsStraw = AsStraw(Cell);
	B.Plants->UpdateInstanceTransform(At, bAsStraw ? Gone(Cell) : Patch(Cell, bLies, false), true, false, true);
	if (bPlain)
	{
		const FLinearColor C = (bLies ? CornField::Straw : CornField::Green) * (.85f + .3f * FMath::Frac(Cell * .618f));
		const float Colors[] = { C.R, C.G, C.B, 0.f, 1.f };
		B.Plants->SetCustomData(At, Colors, false);
	}
	if (!B.Straw) return;
	if (bAsStraw && !B.Straw->GetInstanceCount())
	{
		// The whole block gets its places at once, so the rest of the lane only moves what's there.
		TArray<FTransform> All;
		for (const int32 c : B.Cells) All.Add(Gone(c));
		B.Straw->AddInstances(All, false, true, false);
	}
	if (B.Straw->GetInstanceCount()) B.Straw->UpdateInstanceTransform(At, bAsStraw ? Patch(Cell, true, true) : Gone(Cell), true, false, true);
}

void FCornField::Reach()
{
	if (bPlain || (ShownWhole == Whole && ShownSimple == Simple)) return;
	ShownWhole = Whole; ShownSimple = Simple;
	// Unreal switches by size on the screen, so the metres of the F1 menu turn into the size a patch has that far away.
	const auto Tell = [&](UStaticMesh* M)
	{
		FStaticMeshRenderData* D = M ? M->GetRenderData() : nullptr;
		if (!D) return;
		const float Wide = 2.f * CornField::Zoom * (float)M->GetBoundingBox().GetExtent().Size();
		const auto Size = [&](float Metres) { return FMath::Min(Wide / ((Metres + CornField::Spare) * 100.f), 4.f); };
		if (D->LODResources.Num() > 1) D->ScreenSize[1].Default = Size(Whole);
		if (D->LODResources.Num() > 2) D->ScreenSize[2].Default = Size(FMath::Max(Simple, Whole));
	};
	Tell(Mesh); Tell(Combed);
	for (const FBlock& B : Blocks) for (UInstancedStaticMeshComponent* M : { B.Plants, B.Straw })
	{
		if (!M) continue;
		M->SetWorldPositionOffsetDisableDistance(FMath::Max(1, FMath::RoundToInt((Simple + CornField::Spare) * 100.f))); // that far away the wind moves less than a dot on the screen
		M->MarkRenderStateDirty();
	}
}

void FCornField::Show()
{
	if (!Mesh || !Home.IsValid()) return;
	if (ShownBlock != Block) Build();
	Reach();
	for (const FBlock& B : Blocks) for (UInstancedStaticMeshComponent* M : { B.Plants, B.Straw }) if (M && M->IsVisible() != bShow) M->SetVisibility(bShow);
	const bool bAll = ShownHeight != Height || bShownStraw != bStraw;
	if (!bLook && !bAll && Fresh.Area() <= 0) return;
	const FIntRect Where = bLook || bAll ? FIntRect(0, 0, Cols, Rows) : Fresh;
	ShownHeight = Height; bShownStraw = bStraw; bLook = false; Fresh = FIntRect();
	for (int32 v = Where.Min.Y; v < Where.Max.Y; ++v) for (int32 u = Where.Min.X; u < Where.Max.X; ++u)
	{
		const int32 i = v * Cols + u;
		if (Within[i] == INDEX_NONE) continue;
		const uint8 Is = Lanes.IsFlat(i);
		if (Is == Flat[i] && !bAll) continue;
		FBlock& B = Blocks[Within[i]];
		B.Lying += (int32)Is - (int32)Flat[i];
		Flat[i] = Is;
		Set(i);
		if (B.Straw && !B.Lying && B.Straw->GetInstanceCount()) B.Straw->ClearInstances();
	}
}
