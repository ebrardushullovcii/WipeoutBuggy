// A still of the chosen driver in the chosen car. Take the photograph when the pair changes,
// then move it between the water layers on the title just like the original animated buggy.
#include "TitleCar.h"

#if !defined(WB_HARNESS)
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Components/BoxComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "Misc/App.h"
#include "NewCarLooks.h"
#include "UObject/StrongObjectPtr.h"
#include "UnrealClient.h"

struct FMenuVehicle
{
	FName Car, Driver;
	struct FShot
	{
		TStrongObjectPtr<UTexture2D> Picture;
		FSlateBrush Brush;
		FVector2f Size = FVector2f::ZeroVector;
		bool bTried = false;
	};
	FShot Front, Side;

	// No controller, driving, collisions, weapons or changes to the car in the round.
	void Photograph(UWorld* World, bool bSide, FShot& Shot) const
	{
		const FTransform Stand(FVector(0, 0, 16000));
		ABuggyPawn* Model = World->SpawnActorDeferred<ABuggyPawn>(ABuggyPawn::StaticClass(), Stand, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		if (!Model) return;
		Model->bPortrait = true;
		Model->SetActorEnableCollision(false);
		Model->Hull->SetSimulatePhysics(false);
		Model->FinishSpawning(Stand);
		Model->SetActorTickEnabled(false);
		const FCarModel& Shape = FCarModel::Of(Car);
		Model->Shape = &Shape;
		Model->DriverNow = Driver;
		Model->Dress();
		FNewCarLooks::Wear(Model->NewLooks, *Model, true);
		for (int32 i = 0; i < 4; ++i)
		{
			Model->Sim.Mounts[i] = Shape.Wheels[i] - FVector(0, 0, Shape.HullHeight);
			Model->State.Wheels[i].Lift = Model->Tuning().TravelDown * 100.f;
		}
		Model->MoveParts(0.f);
		Model->Driver->TickAnimation(.1f, false);
		Model->Driver->RefreshBoneTransforms();

		constexpr int32 W = 1280, H = 960;
		USceneCaptureComponent2D* Lens = NewObject<USceneCaptureComponent2D>(Model);
		Lens->bCaptureEveryFrame = Lens->bCaptureOnMovement = false;
		Lens->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
		Lens->ShowOnlyActors.Add(Model);
		Lens->CaptureSource = SCS_SceneColorSceneDepth;
		Lens->ShowFlags.SetAtmosphere(false);
		Lens->ShowFlags.SetFog(false);
		Lens->ShowFlags.SetMotionBlur(false);
		Lens->FOVAngle = 34.f;
		const FRotator View(bSide ? -6 : -10, bSide ? 95 : 149, 0);
		const float Distance = FMath::Max(850.f, Shape.Box.X * 4.8f);
		Lens->SetWorldLocationAndRotation(Stand.GetLocation() + FVector(0, 0, 38) - View.Vector() * Distance, View);
		Lens->TextureTarget = NewObject<UTextureRenderTarget2D>(Lens);
		Lens->TextureTarget->InitCustomFormat(W, H, PF_FloatRGBA, true);
		Lens->TextureTarget->UpdateResourceImmediate(true);
		Lens->RegisterComponent();
		Lens->CaptureScene();
		TArray<FLinearColor> Pixels;
		const bool bRead = Lens->TextureTarget->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Pixels, FReadSurfaceDataFlags(RCM_MinMax));
		Model->Destroy();
		if (!bRead || Pixels.Num() != W * H) return;

		// Depth gives a clean cut-out even with the game's sky on. The light differs from map to map.
		int32 Left = W, Top = H, Right = 0, Bottom = 0, Count = 0;
		double Total = 0.;
		for (int32 i = 0; i < Pixels.Num(); ++i)
		{
			const FLinearColor& C = Pixels[i];
			if (C.A < Distance * .4f || C.A > Distance * 1.6f) continue;
			Left = FMath::Min(Left, i % W); Top = FMath::Min(Top, i / W);
			Right = FMath::Max(Right, i % W); Bottom = FMath::Max(Bottom, i / W);
			Total += FMath::Loge(1.e-4f + FMath::Max(0.f, C.GetLuminance()));
			++Count;
		}
		if (Count < 1000) return;
		const int32 Width = Right - Left + 1, Height = Bottom - Top + 1;
		const float Exposure = .24f / FMath::Max(.001f, float(FMath::Exp(Total / Count)));
		const auto Tone = [Exposure](float V) { const float X = FMath::Max(0.f, V * Exposure); return X / (1.f + X); };
		TArray<FColor> Image;
		Image.SetNumZeroed(Width * Height);
		for (int32 y = Top; y <= Bottom; ++y)
			for (int32 x = Left; x <= Right; ++x)
			{
				const FLinearColor& C = Pixels[y * W + x];
				if (C.A >= Distance * .4f && C.A <= Distance * 1.6f)
					Image[(y - Top) * Width + x - Left] = FLinearColor(Tone(C.R), Tone(C.G), Tone(C.B)).ToFColorSRGB();
			}
		Shot.Picture.Reset(UTexture2D::CreateTransient(Width, Height, PF_B8G8R8A8, NAME_None, MakeArrayView(reinterpret_cast<const uint8*>(Image.GetData()), Image.Num() * 4)));
		if (!Shot.Picture.IsValid()) return;
		Shot.Picture->UpdateResource();
		Shot.Size = FVector2f(Width, Height);
		Shot.Brush.SetResourceObject(Shot.Picture.Get());
		Shot.Brush.DrawAs = ESlateBrushDrawType::Image;
	}
};
#endif

void FTitleCar::Prepare(UWorld* World, FName Car, FName Driver, bool bSide)
{
#if !defined(WB_HARNESS)
	if (!World || !FApp::CanEverRender() || World->bIsTearingDown) return;
	if (!Pair || Pair->Car != Car || Pair->Driver != Driver)
	{
		Pair = MakeShared<FMenuVehicle>();
		Pair->Car = Car; Pair->Driver = Driver;
	}
	FMenuVehicle::FShot& Shot = bSide ? Pair->Side : Pair->Front;
	if (!Shot.bTried) { Shot.bTried = true; Pair->Photograph(World, bSide, Shot); }
#endif
}

bool FTitleCar::DrawPair(const Sign::FPainter& P, FVector2f Feet, FVector2f Room, bool bSide) const
{
#if !defined(WB_HARNESS)
	if (!Pair) return false;
	const FMenuVehicle::FShot& Shot = bSide ? Pair->Side : Pair->Front;
	if (!Shot.Picture.IsValid()) return false;
	const FVector2f Size = Shot.Size * FMath::Min(Room.X / Shot.Size.X, Room.Y / Shot.Size.Y);
	const FVector2f Origin = Feet - FVector2f(Size.X * .5f, Size.Y);
	FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(Origin)), &Shot.Brush, ESlateDrawEffect::None, FLinearColor(1, 1, 1, P.Fade));
	return true;
#else
	return false;
#endif
}
