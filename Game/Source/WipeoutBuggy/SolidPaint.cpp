#include "SolidPaint.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/Package.h"
#include "UObject/StrongObjectPtr.h"
#include "ViewCull.h"

struct FSolidPaint::FState
{
	struct FSlot
	{
		int32 Index;
		TStrongObjectPtr<UMaterialInterface> Original, Solid;
	};
	TWeakObjectPtr<UStaticMesh> Model;
	TArray<FSlot> Slots;
	bool bWearing = false;

	void FindSlots(UInstancedStaticMeshComponent& Mesh, int32 Stride)
	{
		Model = Mesh.GetStaticMesh();
		if (Stride == 9)
		{
			const FString Name = Model->GetName();
			if (!Name.EndsWith(TEXT("_2")) && !Name.EndsWith(TEXT("_3"))) return;
		}
		for (int32 Index = 0; Index < Mesh.GetNumMaterials(); ++Index)
		{
			UMaterialInterface* Paint = Mesh.GetMaterial(Index);
			if (!Paint || Paint->GetBlendMode() != BLEND_Masked || Paint->IsA<UMaterialInstanceDynamic>()) continue;
			UMaterial* Base = Paint->GetBaseMaterial();
			const FString Source = Base->GetPackage()->GetName();
			// Don't change glass, the king's wave, rings with their own paint, or unrelated pools with the same stride.
			if (Stride == 9 && Source != TEXT("/Game/Art/Materials/M_Crowd")) continue;
			if (Stride == 4 && Source != TEXT("/Game/Art/Materials/M_Prop") && Source != TEXT("/Game/Art/Materials/M_PropWater")) continue;
			if (Stride == 5 && Source != TEXT("/Game/Art/Materials/M_Puff")) continue;
			const FString Path = Stride == 9 ? FString(TEXT("/Game/Art/Materials/M_CrowdFar"))
				: TEXT("/Game/Art/Materials/Solid/") + Base->GetName() + TEXT("_Solid");
			UMaterialInterface* Solid = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!Solid || Solid->GetBlendMode() != BLEND_Opaque || (Stride != 9 && Solid->GetBaseMaterial() != Base))
			{
				UE_LOG(LogTemp, Warning, TEXT("Solid paint unavailable for %s. Run build_solid_paints.py before cooking."), *Source);
				continue;
			}
			if (Paint != Base)
			{
				// Every look keeps its own pictures, bones, tint, glow and surface parameters.
				UMaterialInstanceDynamic* Look = UMaterialInstanceDynamic::Create(Solid, GetTransientPackage());
				Look->CopyMaterialUniformParameters(Paint);
				Solid = Look;
			}
			Slots.Add({ Index, TStrongObjectPtr<UMaterialInterface>(Paint), TStrongObjectPtr<UMaterialInterface>(Solid) });
		}
	}

	void Wear(UInstancedStaticMeshComponent& Mesh, bool bSolid)
	{
		if (bWearing == bSolid) return;
		for (const FSlot& Slot : Slots)
		{
			// Never overwrite a later override, e.g. a translucent warning ring or a speed-test substitution.
			if (Mesh.GetMaterial(Slot.Index) == (bSolid ? Slot.Original.Get() : Slot.Solid.Get()))
				Mesh.SetMaterial(Slot.Index, bSolid ? Slot.Solid.Get() : Slot.Original.Get());
		}
		bWearing = bSolid;
	}
};

void FSolidPaint::Update(UInstancedStaticMeshComponent& Mesh, TConstArrayView<FTransform> Where, TConstArrayView<float> Data, const FViewCull& View)
{
	const int32 Stride = Mesh.NumCustomDataFloats;
	const bool bEnabled = (Stride == 9 && bCrowd) || (Stride == 4 && bWeapons) || (Stride == 5 && bPuffs);
	UStaticMesh* Model = Mesh.GetStaticMesh();
	if (State && (!bEnabled || State->Model.Get() != Model))
	{
		State->Wear(Mesh, false);
		State.Reset();
	}
	if (!bEnabled || !Model || Where.IsEmpty()) return;
	if (!State)
	{
		State = MakeShared<FState>();
		State->FindSlots(Mesh, Stride);
	}
	if (State->Slots.IsEmpty()) return;

	bool bSafe = View.bValid && !View.bCameraCut && Data.Num() == Where.Num() * Stride;
	const int32 Fade = Stride == 4 ? 2 : Stride - 1;
	// near_fade uses PixelDepth, not distance to the pivot. Include the pool's animation padding.
	const FBoxSphereBounds& Bounds = Model->GetBounds();
	const double Reach = (Bounds.Origin.Size() + Bounds.SphereRadius) * FMath::Max(1.f, Mesh.BoundsScale);
	const double End = Stride == 9 ? 250. : Stride == 4 ? 400. : 600.;
	// A metre of camera travel in reserve. Wait another two before switching back to avoid churn.
	const double Limit = End + (State->bWearing ? 100. : 300.);
	for (int32 i = 0; bSafe && i < Where.Num(); ++i)
	{
		const double Depth = (Where[i].GetLocation() - View.Eye) | View.Forward;
		bSafe = Data[i * Stride + Fade] >= 1.f && Depth > Limit + Reach * Where[i].GetMaximumAxisScale();
	}
	State->Wear(Mesh, bSafe);
}
