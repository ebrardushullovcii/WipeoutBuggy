// A still of the chosen driver in the chosen car. Take the photograph when the pair changes,
// then move it between the water layers on the title just like the original animated buggy.
#include "TitleCar.h"
#include "ShownCar.h"

#if !defined(WB_HARNESS)
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Components/BoxComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "FirstLook.h"
#include "PhoneQuickStart.h"
#include "Materials/MaterialInterface.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineSound.h"
#include "Misc/App.h"
#include "NewCarLooks.h"
#include "PropArt.h"
#include "UObject/StrongObjectPtr.h"
#include "UnrealClient.h"

struct FMenuVehicle
{
	FName Car, Driver;
	FTitleCar::FDress Dress;
	/** What the dress puts on the car. Its models belong to the car. */
	TUniquePtr<FPropArt> Props;
	struct FShot
	{
		TStrongObjectPtr<UTexture2D> Picture;
		FSlateBrush Brush;
		FVector2f Size = FVector2f::ZeroVector;
		int32 Tries = 0;
		bool bTried = false;
	};
	FShot Front, Side;
	TWeakObjectPtr<ABuggyPawn> Sitting;
	int32 Frames = 0;
	double AskedAt = 0.;

	void Clear()
	{
		Props.Reset();
		if (ABuggyPawn* Pawn = Sitting.Get()) Pawn->Destroy();
		Sitting.Reset();
		Frames = 0;
		AskedAt = 0.;
	}
	~FMenuVehicle() { Clear(); }

	// No controller, driving, collisions, weapons or changes to the car in the round.
	static ABuggyPawn* Make(UWorld* World, FName Car, FName Driver, const FTransform& Stand)
	{
		ABuggyPawn* Model = World->SpawnActorDeferred<ABuggyPawn>(ABuggyPawn::StaticClass(), Stand, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		if (!Model) return nullptr;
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
		return Model;
	}

	static void Roll(ABuggyPawn& C, float Speed, float Steer, float Lean, float Dip, float Loud, float Dt)
	{
		const float Droop = C.Tuning().TravelDown * 100.f;
		C.State.SteerAngle = Steer;
		for (int32 i = 0; i < 4; ++i)
		{
			// The body leans, so the wheels stay on the ground by going the other way.
			C.State.Wheels[i].Lift = FMath::Max(Droop + (i % 2 ? -Lean : Lean) + (i < 2 ? Dip : -Dip), 0.f);
			C.State.Wheels[i].SpinSpeed = Speed * 100.f / FMath::Max(C.Shape->Radius[i], 10.f);
		}
		C.MoveParts(Dt);
		C.Driver->TickAnimation(Dt, false);
		C.Driver->RefreshBoneTransforms();
		UEngineSound& E = *C.Sound;
		if (Loud > 0.f && !E.IsPlaying()) { E.bAllowSpatialization = false; E.UseVoice(FCarVoice::Of(C.Shape->Name)); E.Start(); }
		const float Fast = FMath::Clamp(Speed / 40.f, 0.f, 1.f);
		E.Volume = Loud * (.16f + .84f * Fast);
		E.Pitch = C.Shape->EnginePitch;
		E.Rpm = FMath::FInterpTo(E.Rpm.load(), .18f + .5f * FMath::Fmod(Fast * .999f * 3.f, 1.f) + .32f * Fast, Dt, 7.f);
		E.Load = Fast > .04f ? 1.f : 0.f;
		E.Skid = FMath::Clamp((FMath::Abs(Steer) - 12.f) / 18.f, 0.f, 1.f) * Fast;
	}

	void Sit(UWorld* World)
	{
		ABuggyPawn* Model = Make(World, Car, Driver, FTransform(FVector(0, 0, 16000)));
		if (!Model) return;
		Sitting = Model;
		if (Dress.Wear)
		{
			Props = MakeUnique<FPropArt>();
			Props->Setup(Model, TEXT("props.json"), true);
			Dress.Wear(*Model, *Props);
		}
		for (UActorComponent* C : Model->GetComponents())
			if (UPrimitiveComponent* Part = Cast<UPrimitiveComponent>(C)) Part->SetVisibleInSceneCaptureOnly(true);
		FFirstLook::Wear(*Model, 2.f);
	}

	// With uncooked content the first frame may still have checkerboards or no body at all.
	// Keep the pose off camera until the render proxies, shaders and paint are ready.
	bool Ready(const ABuggyPawn& Model)
	{
		const bool bFast = FPhoneQuickStart::FastGarage();
		if (++Frames < (bFast ? 2 : 3)) return false;
		for (UActorComponent* C : Model.GetComponents())
		{
			UMeshComponent* Part = Cast<UMeshComponent>(C);
			if (!Part) continue;
			if (const UStaticMeshComponent* Piece = Cast<UStaticMeshComponent>(Part); Piece && Piece->GetStaticMesh() && Piece->GetStaticMesh()->IsCompiling()) return false;
			if (Part->IsPSOPrecaching()) return false;
			for (int32 i = 0; i < Part->GetNumMaterials(); ++i)
				if (UMaterialInterface* Material = Part->GetMaterial(i); Material && Material->IsCompiling()) return false;
		}
		// Some materials only report their textures once the mesh is built. Request them again then.
		const double Now = FPlatformTime::Seconds();
		if (!AskedAt) { AskedAt = Now; FFirstLook::Wear(Model, 2.f); }
		// The picture is kept for the whole session, so it waits for sharp paint. With less time the lettering on the tyres was gone and the car looked pale.
		return Now - AskedAt > .75 || !FFirstLook::Small(Model);
	}

	void Photograph(UWorld* World, bool bSide, FShot& Shot)
	{
		if (!Sitting.IsValid()) { Sit(World); return; }
		ABuggyPawn* Model = Sitting.Get();
		if (!Ready(*Model)) return;
		const double CapStart = FPlatformTime::Seconds();
		const FCarModel& Shape = Model->Model();
		const FTransform Stand = Model->GetActorTransform();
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
		const FRotator View = bSide ? FRotator(-6, 95, 0) : Dress.View;
		const float Distance = FMath::Max(850.f, Shape.Box.X * 4.8f) * Dress.Farther;
		Lens->SetWorldLocationAndRotation(Stand.GetLocation() + Dress.Middle - View.Vector() * Distance, View);
		Lens->TextureTarget = NewObject<UTextureRenderTarget2D>(Lens);
		Lens->TextureTarget->InitCustomFormat(W, H, PF_FloatRGBA, true);
		Lens->TextureTarget->UpdateResourceImmediate(true);
		Lens->RegisterComponent();
		Lens->CaptureScene();
		TArray<FLinearColor> Pixels;
		const bool bRead = Lens->TextureTarget->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Pixels, FReadSurfaceDataFlags(RCM_MinMax));
		Clear();
		if (!bRead || Pixels.Num() != W * H) { if (++Shot.Tries >= 3) Shot.bTried = true; return; }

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
		if (Count < 1000) { if (++Shot.Tries >= 3) Shot.bTried = true; return; }
		const int32 Width = Right - Left + 1, Height = Bottom - Top + 1;
		const float Exposure = .21f / FMath::Max(.001f, float(FMath::Exp(Total / Count)));
		const auto Tone = [Exposure](float V) { const float X = FMath::Max(0.f, V * Exposure - .035f); return FMath::Min(1.f, 1.25f * X / (1.f + X)); };
		TArray<FColor> Image;
		Image.SetNumZeroed(Width * Height);
		for (int32 y = Top; y <= Bottom; ++y)
			for (int32 x = Left; x <= Right; ++x)
			{
				const FLinearColor& C = Pixels[y * W + x];
				if (C.A >= Distance * .4f && C.A <= Distance * 1.6f)
					Image[(y - Top) * Width + x - Left] = FLinearColor(Tone(C.R * 1.19f), Tone(C.G), Tone(C.B * .80f)).ToFColorSRGB();
			}
		Shot.Picture.Reset(UTexture2D::CreateTransient(Width, Height, PF_B8G8R8A8, NAME_None, MakeArrayView(reinterpret_cast<const uint8*>(Image.GetData()), Image.Num() * 4)));
		if (!Shot.Picture.IsValid()) { if (++Shot.Tries >= 3) Shot.bTried = true; return; }
		Shot.bTried = true;
		Shot.Picture->UpdateResource();
		Shot.Size = FVector2f(Width, Height);
		Shot.Brush.SetResourceObject(Shot.Picture.Get());
		Shot.Brush.DrawAs = ESlateBrushDrawType::Image;
		FPhoneQuickStart::NoteGaragePortraitDone((FPlatformTime::Seconds() - CapStart) * 1000.0);
	}
};

namespace MenuVehicleCache
{
	static TArray<TSharedPtr<FMenuVehicle>> Kept;
	static bool bReleaser = false;
	static constexpr int32 MaxKept = 6;

	static TSharedPtr<FMenuVehicle> FindOrMake(FName Car, FName Driver)
	{
		if (!bReleaser)
		{
			bReleaser = true;
			FPhoneQuickStart::RegisterMemoryReleaser([]
			{
				for (const TSharedPtr<FMenuVehicle>& V : Kept) if (V) V->Clear();
				Kept.Reset();
			});
		}
		for (int32 i = 0; i < Kept.Num(); ++i)
		{
			if (Kept[i] && Kept[i]->Car == Car && Kept[i]->Driver == Driver)
			{
				TSharedPtr<FMenuVehicle> Hit = Kept[i];
				if (i > 0) { Kept.RemoveAt(i); Kept.Insert(Hit, 0); }
				return Hit;
			}
		}
		TSharedPtr<FMenuVehicle> Fresh = MakeShared<FMenuVehicle>();
		Fresh->Car = Car;
		Fresh->Driver = Driver;
		Kept.Insert(Fresh, 0);
		while (Kept.Num() > MaxKept)
		{
			if (Kept.Last()) Kept.Last()->Clear();
			Kept.Pop();
		}
		return Fresh;
	}
}
void FShownCar::Roll(ABuggyPawn& Car, float Speed, float Steer, float Lean, float Dip, float Loud, float Dt) { FMenuVehicle::Roll(Car, Speed, Steer, Lean, Dip, Loud, Dt); }
ABuggyPawn* FShownCar::Make(UWorld* World, FName Car, FName Driver, const FTransform& Stand)
{
	ABuggyPawn* Model = FMenuVehicle::Make(World, Car, Driver, Stand);
	if (!Model) return nullptr;
	FFirstLook::Wear(*Model, 2.f);
	// It carries no weapons, so nobody needs the shelves for them.
	TInlineComponentArray<UStaticMeshComponent*> Parts(Model);
	for (UStaticMeshComponent* Part : Parts) if (Part->GetStaticMesh() && Part->GetStaticMesh()->GetName().StartsWith(TEXT("Rack_"))) Part->SetVisibility(false);
	return Model;
}
#else
void FShownCar::Roll(ABuggyPawn&, float, float, float, float, float, float) {}
ABuggyPawn* FShownCar::Make(UWorld*, FName, FName, const FTransform&) { return nullptr; }
#endif

void FTitleCar::Prepare(UWorld* World, FName Car, FName Driver, bool bSide)
{
#if !defined(WB_HARNESS)
	if (!World || !FApp::CanEverRender() || World->bIsTearingDown)
	{
		if (Pair) Pair->Clear();
		return;
	}
	if (!Pair || Pair->Car != Car || Pair->Driver != Driver)
	{
		if (Pair) Pair->Clear();
		if (FPhoneQuickStart::FastGarage())
		{
			Pair = MenuVehicleCache::FindOrMake(Car, Driver);
		}
		else
		{
			Pair = MakeShared<FMenuVehicle>();
			Pair->Car = Car; Pair->Driver = Driver;
		}
	}
	FMenuVehicle::FShot& Shot = bSide ? Pair->Side : Pair->Front;
	if (!Shot.bTried) Pair->Photograph(World, bSide, Shot);
	else { Pair->Clear(); FPhoneQuickStart::NoteGaragePortraitDone(0.0); }
#endif
}

void FTitleCar::Prepare(UWorld* World, FName Car, FName Driver, const FDress& Dress)
{
#if !defined(WB_HARNESS)
	if (World && !World->bIsTearingDown && FApp::CanEverRender() && (!Pair || Pair->Dress.Key != Dress.Key || Pair->Car != Car || Pair->Driver != Driver))
	{
		// One of its own, because those the cache keeps are of cars that wear nothing.
		if (Pair) Pair->Clear();
		Pair = MakeShared<FMenuVehicle>();
		Pair->Car = Car; Pair->Driver = Driver; Pair->Dress = Dress;
	}
	Prepare(World, Car, Driver, false);
#endif
}

FVector2f FTitleCar::PairSize(FVector2f Room, bool bSide) const
{
#if !defined(WB_HARNESS)
	if (Pair)
	{
		const FMenuVehicle::FShot& Shot = bSide ? Pair->Side : Pair->Front;
		if (Shot.Picture.IsValid()) return Shot.Size * FMath::Min(Room.X / Shot.Size.X, Room.Y / Shot.Size.Y);
	}
#endif
	return FVector2f::ZeroVector;
}

bool FTitleCar::DrawPair(const Sign::FPainter& P, FVector2f Feet, FVector2f Room, bool bSide, bool bShadow) const
{
#if !defined(WB_HARNESS)
	if (!Pair) return false;
	const FMenuVehicle::FShot& Shot = bSide ? Pair->Side : Pair->Front;
	if (!Shot.Picture.IsValid()) return false;
	const FVector2f Size = PairSize(Room, bSide);
	const FVector2f Origin = Feet - FVector2f(Size.X * .5f, Size.Y);
	if (bShadow)
	{
		Sign::FPainter Shade = P;
		Shade.Geo = P.Geo.MakeChild(Size, FSlateLayoutTransform(Feet - FVector2f(Size.X * .5f, 0)), FSlateRenderTransform(FScale2f(1, .115f)), FVector2f::ZeroVector);
		for (int32 i = 0; i < 16; ++i) Shade.Circle({ Size.X * .5f, -74 }, Size.X * (.55f - i * .015f), FLinearColor(.01f, .015f, .03f, .048f));
		P.Layer = Shade.Layer;
	}
	FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(Origin)), &Shot.Brush, ESlateDrawEffect::None, FLinearColor(1, 1, 1, P.Fade));
	return true;
#else
	return false;
#endif
}
