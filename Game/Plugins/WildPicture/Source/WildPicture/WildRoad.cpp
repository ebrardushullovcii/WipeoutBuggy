// The road streaks past in a race (r.Wild.Road), in place of Unreal's motion blur, which a phone does without.
// It runs right after the colors are final and before the picture is smoothed, so the pictures WildPicture.cpp makes up at 120 start from a road that streaks already.
#include "Components/BoxComponent.h"
#include "DataDrivenShaderPlatformInfo.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Features/IModularFeatures.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "GlobalShader.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "PixelShaderUtils.h"
#include "PostProcess/MobilePostProcessInputs.h"
#include "PostProcess/PostProcessMaterialInputs.h"
#include "Public/WildRoad.h"
#include "RenderGraphUtils.h"
#include "RenderUtils.h"
#include "RHIShaderPlatform.h"
#include "SceneRenderTargetParameters.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
#include "ScreenPass.h"
#include "ShaderParameterStruct.h"
#include "UnrealClient.h"

namespace WildRoad
{
	static constexpr int32 MostFlames = 8;
	static float Open = 0.f, Longest = 0.035f, Reach = 25.f, Calm = 17.f;
	static FAutoConsoleVariableRef COpen(TEXT("r.Wild.Road"), Open, TEXT("The road streaks past: how much of a 60th of a second the shutter stays open. 0 is off"));
	static FAutoConsoleVariableRef CLongest(TEXT("r.Wild.RoadLongest"), Longest, TEXT("The longest streak, as a share of the picture"));
	static FAutoConsoleVariableRef CReach(TEXT("r.Wild.RoadReach"), Reach, TEXT("How many metres from the camera the road still streaks"));
	static FAutoConsoleVariableRef CCalm(TEXT("r.Wild.RoadCalm"), Calm, TEXT("From this speed on, in m/s, the streaks get shorter again, so a boost takes no detail away"));

	struct FRoad
	{
		bool bIs = false;
		FVector4f Step = FVector4f(0, 0, 0, 0), Height = FVector4f(0, 0, 0, 0), Far = FVector4f(10, 2500, 2, 0);
		FVector4f Flames[MostFlames], Thick[MostFlames];
	};

	class FRoadPS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FRoadPS);
		SHADER_USE_PARAMETER_STRUCT(FRoadPS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, ColorTexture)
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, DepthTexture)
			SHADER_PARAMETER_SAMPLER(SamplerState, PointSampler)
			SHADER_PARAMETER_SAMPLER(SamplerState, LinearSampler)
			SHADER_PARAMETER(FVector4f, ColorRect)
			SHADER_PARAMETER(FVector4f, DepthRect)
			SHADER_PARAMETER(FVector4f, InvExtent)
			SHADER_PARAMETER(FVector4f, RoadStep)
			SHADER_PARAMETER(FVector4f, RoadHeight)
			SHADER_PARAMETER(FVector4f, RoadFar)
			SHADER_PARAMETER_ARRAY(FVector4f, Flames, [MostFlames])
			SHADER_PARAMETER_ARRAY(FVector4f, FlameThick, [MostFlames])
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& Parameters) { return IsMobilePlatform(Parameters.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FRoadPS, "/Plugin/WildPicture/Private/Road.usf", "RoadPS", SF_Pixel);

	class FExtension final : public FSceneViewExtensionBase
	{
	public:
		FExtension(const FAutoRegister& Auto) : FSceneViewExtensionBase(Auto) {}
		/** Before the one that keeps the picture for the made up ones, should both come after the same step. */
		virtual int32 GetPriority() const override { return 100; }
		virtual void SetupViewFamily(FSceneViewFamily&) override {}
		virtual void SetupView(FSceneViewFamily&, FSceneView&) override {}

		virtual void BeginRenderViewFamily(FSceneViewFamily& Family) override
		{
			FRoad Now;
			if (Open > 0.f && IsMobilePlatform(GMaxRHIShaderPlatform) && Family.bIsMainViewFamily && !Family.Views.IsEmpty() && Family.Views[0] && !Family.Views[0]->bIsSceneCapture) Look(*Family.Views[0], Now);
			else { EyeAt = -1.; if (!bWas) return; }
			bWas = Now.bIs;
			ENQUEUE_RENDER_COMMAND(WildRoad)([Self = StaticCastSharedRef<FExtension>(AsShared()), Now](FRHICommandListImmediate&) { Self->Road = Now; });
		}

		virtual void PrePostProcessPassMobile_RenderThread(FRDGBuilder&, const FSceneView& View, const FMobilePostProcessingInputs& Inputs) override
		{
			Depth = nullptr;
			if (!Mine(View)) return;
			// As in WildPicture.cpp: the iPhone writes its depth as a second color, and what only lives inside the chip can't be read later.
			FRDGTextureRef Found = MobileRequiresSceneDepthAux(View.GetShaderPlatform()) ? (*Inputs.SceneTextures)->SceneDepthAuxTexture : (*Inputs.SceneTextures)->SceneDepthTexture;
			if (Found && !EnumHasAnyFlags(Found->Desc.Flags, TexCreate_Memoryless)) Depth = Found;
		}

		virtual void SubscribeToPostProcessingPass(EPostProcessingPass Pass, const FSceneView& View, FPostProcessingPassDelegateArray& Calls, bool bOn) override
		{
			if (Pass == EPostProcessingPass::Tonemap && bOn && Mine(View)) Calls.Add(FPostProcessingPassDelegate::CreateSP(this, &FExtension::Streak));
		}

		virtual void PostRenderViewFamily_RenderThread(FRDGBuilder&, FSceneViewFamily&) override { Depth = nullptr; }

	private:
		// ---- Render thread
		FRoad Road;
		FRDGTextureRef Depth = nullptr; // only between the scene and the end of the same picture
		bool Mine(const FSceneView& View) const { return Road.bIs && View.Family && View.Family->bIsMainViewFamily && !View.bIsSceneCapture; }

		FScreenPassTexture Streak(FRDGBuilder& GraphBuilder, const FSceneView& View, const FPostProcessMaterialInputs& Inputs)
		{
			const FScreenPassTextureSlice Slice = Inputs.GetInput(EPostProcessMaterialInput::SceneColor);
			FRDGTextureRef Deep = Depth;
			Depth = nullptr;
			if (!Deep || !Slice.IsValid() || Inputs.OverrideOutput.IsValid()) return Inputs.ReturnUntouchedSceneColorForPostProcessing(GraphBuilder);
			FRDGTextureRef Color = Slice.TextureSRV->Desc.Texture;
			const FIntRect VelRect = Inputs.GetInput(EPostProcessMaterialInput::Velocity).ViewRect;
			const FIntRect From = Slice.ViewRect, DeepRect = !VelRect.IsEmpty() ? VelRect : Slice.ViewRect;
			if (From.IsEmpty() || DeepRect.Max.X > Deep->Desc.Extent.X || DeepRect.Max.Y > Deep->Desc.Extent.Y) return Inputs.ReturnUntouchedSceneColorForPostProcessing(GraphBuilder);

			// As big as what comes in and in the same place: WildPicture.cpp puts its depth over this picture afterwards.
			FRDGTextureRef Made = GraphBuilder.CreateTexture(FRDGTextureDesc::Create2D(Color->Desc.Extent, Color->Desc.Format, FClearValueBinding::None, TexCreate_RenderTargetable | TexCreate_ShaderResource), TEXT("WildRoad"));
			auto* P = GraphBuilder.AllocParameters<FRoadPS::FParameters>();
			P->ColorTexture = Color;
			P->DepthTexture = Deep;
			P->PointSampler = TStaticSamplerState<SF_Point, AM_Clamp, AM_Clamp, AM_Clamp>::GetRHI();
			P->LinearSampler = TStaticSamplerState<SF_Bilinear, AM_Clamp, AM_Clamp, AM_Clamp>::GetRHI();
			P->ColorRect = FVector4f(float(From.Min.X), float(From.Min.Y), float(From.Width()), float(From.Height()));
			P->DepthRect = FVector4f(float(DeepRect.Min.X), float(DeepRect.Min.Y), float(DeepRect.Width()), float(DeepRect.Height()));
			P->InvExtent = FVector4f(1.f / Color->Desc.Extent.X, 1.f / Color->Desc.Extent.Y, 1.f / Deep->Desc.Extent.X, 1.f / Deep->Desc.Extent.Y);
			P->RoadStep = Road.Step;
			P->RoadHeight = Road.Height;
			P->RoadFar = Road.Far;
			for (int32 i = 0; i < MostFlames; ++i) { P->Flames[i] = Road.Flames[i]; P->FlameThick[i] = Road.Thick[i]; }
			P->RenderTargets[0] = FRenderTargetBinding(Made, ERenderTargetLoadAction::ENoAction);
			const FGlobalShaderMap* Map = GetGlobalShaderMap(GMaxRHIFeatureLevel);
			FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildRoad %dx%d", From.Width(), From.Height()), TShaderMapRef<FRoadPS>(Map), P, From);
			return FScreenPassTexture(Made, From);
		}

		// ---- Game thread
		FVector EyeWas = FVector::ZeroVector;
		double EyeAt = -1.;
		bool bWas = false;

		/** Where the camera goes, where the ground under the car is, and where flames are, in the words of the shader. */
		void Look(const FSceneView& View, FRoad& Out)
		{
			const UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			const APlayerController* Who = World ? World->GetFirstPlayerController() : nullptr;
			const APawn* Car = Who ? Who->GetPawn() : nullptr;
			if (!Car || !View.ViewMatrices.IsPerspectiveProjection()) { EyeAt = -1.; return; }
			const FVector Eye = View.ViewMatrices.GetViewOrigin();
			const double Time = World->GetTimeSeconds(), Dt = Time - EyeAt;
			const FVector Went = Eye - EyeWas;
			const bool bKnown = EyeAt >= 0. && Dt > 1e-4 && Dt < 0.2;
			EyeWas = Eye; EyeAt = Time;
			const double Speed = bKnown ? Went.Size() / Dt * 0.01 : 0.;
			if (!bKnown || Speed > 150.) return; // the first picture, a pause, or a cut
			const double Less = Speed > Calm ? FMath::Pow(Calm / Speed, 1.3) : 1.;
			const FMatrix Turn = View.ViewMatrices.GetTranslatedViewMatrix();
			const FVector Step = Turn.TransformVector(Went * (Open * Less / 60. / Dt)); // right, up, forward
			const FVector2D Half = View.ViewMatrices.ComputeHalfFieldOfViewPerAxis();
			const double TanX = FMath::Tan(Half.X), TanY = FMath::Tan(Half.Y);
			if (!(TanX > 1e-3) || !(TanY > 1e-3)) return;

			const UBoxComponent* Hull = Cast<UBoxComponent>(Car->GetRootComponent());
			const FVector From = Hull ? Hull->GetComponentLocation() : Car->GetActorLocation();
			// In the air everything below the car streaks. Its wheels hang down there, and they stay sharp.
			FVector Floor = From - FVector(0, 0, Hull ? Hull->GetScaledBoxExtent().Z + 70. : 120.), Up = FVector::UpVector;
			FCollisionQueryParams Query(SCENE_QUERY_STAT(WildRoad), false, Car);
			if (FHitResult Hit; World->LineTraceSingleByChannel(Hit, From, From - FVector(0, 0, 250.), ECC_Vehicle, Query) && Hit.ImpactNormal.Z > 0.5) { Floor = Hit.ImpactPoint; Up = Hit.ImpactNormal; }
			const FVector N = Turn.TransformVector(Up);
			Out.Step = FVector4f(float(Step.X / (2. * TanX)), float(-Step.Y / (2. * TanY)), float(Step.Z), Longest);
			// A place at (across, down) and so many cm away lies at ((2 across - 1) TanX, (1 - 2 down) TanY, 1) times that, seen from the camera.
			Out.Height = FVector4f(float(N.Z - N.X * TanX + N.Y * TanY), float(2. * N.X * TanX), float(-2. * N.Y * TanY), float(FVector::DotProduct(Eye - Floor, Up)));

			int32 Count = 0;
			if (IModularFeatures::Get().IsModularFeatureAvailable(IWildRoad::FeatureName()))
			{
				TArray<FWildFlame> All;
				IModularFeatures::Get().GetModularFeature<IWildRoad>(IWildRoad::FeatureName()).Flames(*World, Eye, All);
				for (const FWildFlame& F : All)
				{
					if (Count >= MostFlames) break;
					const FVector A = Turn.TransformVector(F.From - Eye), B = Turn.TransformVector(F.To - Eye);
					if (A.Z < 50. || B.Z < 50.) continue;
					const auto On = [&](const FVector& V) { return FVector2f(float(0.5 + V.X / (V.Z * 2. * TanX)), float(0.5 - V.Y / (V.Z * 2. * TanY))); };
					const FVector2f OnA = On(A), OnB = On(B);
					Out.Flames[Count] = FVector4f(OnA.X, OnA.Y, OnB.X, OnB.Y);
					Out.Thick[Count++] = FVector4f(float(F.Thick / (A.Z * 2. * TanY)), float(F.Thick / (B.Z * 2. * TanY)), 0.f, 0.f);
				}
			}
			for (int32 i = Count; i < MostFlames; ++i) Out.Flames[i] = Out.Thick[i] = FVector4f(0, 0, 0, 0);
			Out.Far = FVector4f(View.NearClippingDistance > 0.f ? View.NearClippingDistance : GNearClippingPlane, FMath::Max(Reach, 1.f) * 100.f, float(TanX / TanY), float(Count));
			Out.bIs = true;
		}
	};

	static TSharedPtr<FExtension, ESPMode::ThreadSafe> Extension;
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (!GEngine || IsRunningCommandlet()) return;
		Extension = FSceneViewExtensions::NewExtension<FExtension>();
		FCoreDelegates::OnEnginePreExit.AddLambda([] { Extension.Reset(); });
	});
}
