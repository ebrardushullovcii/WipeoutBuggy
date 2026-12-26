#if WITH_DEV_AUTOMATION_TESTS
#include "SolidPaint.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Misc/AutomationTest.h"
#include "PooledMesh.h"
#include "ViewCull.h"
#include "WeaponClear.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSolidPaintTest, "WipeoutBuggy.SolidPaint",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::EngineFilter)

bool FSolidPaintTest::RunTest(const FString&)
{
	FViewCull View;
	View.bValid = true;
	const auto CheckPool = [&](const TCHAR* Path, int32 Stride, int32 Fade, bool& Switch)
	{
		UStaticMesh* Model = LoadObject<UStaticMesh>(nullptr, Path);
		if (!TestNotNull(Path, Model)) return;
		auto* Mesh = NewObject<UPooledMeshComponent>();
		Mesh->NumCustomDataFloats = Stride;
		Mesh->SetStaticMesh(Model);
		if (Stride == 5) Mesh->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Puff")));
		UMaterialInterface* Original = Mesh->GetMaterial(0);
		if (!TestNotNull(TEXT("Original paint"), Original)) return;
		TestTrue(TEXT("Starts masked"), Original->GetBlendMode() == BLEND_Masked);

		TGuardValue<bool> Enabled(Switch, true);
		FSolidPaint Choice;
		const FTransform Far(FVector(20000., 0., 0.));
		FTransform Where[] = { Far, Far };
		TArray<float> Data;
		Data.Init(1.f, Stride * 2);
		const auto Draw = [&] { Choice.Update(*Mesh, Where, Data, View); return Mesh->GetMaterial(0); };
		UMaterialInterface* Solid = Draw();
		TestTrue(TEXT("Distant batch is opaque"), Solid->GetBlendMode() == BLEND_Opaque && !Solid->IsMasked());
		TestTrue(TEXT("Same sides"), Solid->IsTwoSided() == Original->IsTwoSided());
		for (FName Name : { FName("Base"), FName("Bones"), FName("ORM") })
		{
			UTexture* Before = nullptr;
			UTexture* After = nullptr;
			if (Original->GetTextureParameterValue(FMaterialParameterInfo(Name), Before))
				TestTrue(*Name.ToString(), Solid->GetTextureParameterValue(FMaterialParameterInfo(Name), After) && Before == After);
		}
		Where[1].SetLocation(FVector(100., 0., 0.));
		TestTrue(TEXT("A close instance keeps the lens cut"), Draw() == Original);
		Where[1] = Far;
		Data[Stride + Fade] = 0.4f;
		TestTrue(TEXT("One fading instance keeps the mask"), Draw() == Original);
		if (Stride == 9)
		{
			TestTrue(TEXT("Uses the outfit parent"), Solid->GetBaseMaterial()->GetFName() == "M_CrowdFar");
			FClearFight::Shrink(Data[Stride + Fade], Where[1]);
			TestTrue(TEXT("Beaten surfer keeps the shrunken size"), Draw() == Solid && FMath::IsNearlyEqual(Where[1].GetMaximumAxisScale(), 0.4f));
		}
		Data[Stride + Fade] = 1.f;
		TestTrue(TEXT("Uses the same solid look again"), Draw() == Solid);
		View.bCameraCut = true;
		TestTrue(TEXT("Camera cut restores the mask"), Draw() == Original);
		View.bCameraCut = false;
		Draw();
		if (Stride == 9)
		{
			UStaticMesh* Close = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Art/Crowd/June_0"));
			if (!TestNotNull(TEXT("Close outfit"), Close)) return;
			Mesh->SetStaticMesh(Close);
			TestTrue(TEXT("A new close outfit loses the old override"), Draw() == Close->GetMaterial(0));
			Mesh->SetStaticMesh(Model);
			TestTrue(TEXT("Resumes the distant outfit"), Draw()->GetBlendMode() == BLEND_Opaque);
		}
		Switch = false;
		TestTrue(TEXT("Off restores the exact original"), Draw() == Original);
	};
	CheckPool(TEXT("/Game/Art/Crowd/Kip_2"), 9, 8, FSolidPaint::bCrowd);
	CheckPool(TEXT("/Game/Art/Props/Whale"), 4, 2, FSolidPaint::bWeapons);
	CheckPool(TEXT("/Engine/BasicShapes/Sphere"), 5, 4, FSolidPaint::bPuffs);
	return true;
}
#endif
