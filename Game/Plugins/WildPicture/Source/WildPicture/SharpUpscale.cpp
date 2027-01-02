// Single-pass mobile edge-aware upscaler + sharpener (SGSR 1 & FSR 1) hooked via UE 5.9 ISpatialUpscaler.
// Runs in place of Unreal's EPass::PrimaryUpscale (after FXAA / SMAA, before Slate UI / signs).
// Controlled by r.Sharp.Method (0 = Unreal default, 1 = SGSR 1, 2 = FSR 1) and r.Sharp.Strength (0..1).
#include "SharpUpscale.h"
#include "DataDrivenShaderPlatformInfo.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GlobalShader.h"
#include "HAL/IConsoleManager.h"
#include "PixelShaderUtils.h"
#include "PostProcess/PostProcessUpscale.h"
#include "RenderGraphUtils.h"
#include "RHIShaderPlatform.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
#include "ScreenPass.h"
#include "ShaderParameterStruct.h"
#include "UnrealClient.h"

namespace WildSharp
{
	static int32 Method = 0;
	static float Strength = 0.45f;

	static FAutoConsoleVariableRef CVarSharpMethod(
		TEXT("r.Sharp.Method"),
		Method,
		TEXT("Spatial upscaler replacing r.Upscale: 0 = Unreal default, 1 = SGSR 1 (Snapdragon), 2 = FSR 1 (EASU + RCAS)."),
		ECVF_RenderThreadSafe);

	static FAutoConsoleVariableRef CVarSharpStrength(
		TEXT("r.Sharp.Strength"),
		Strength,
		TEXT("Sharpening strength for r.Sharp.Method (0.0 to 1.0, default 0.45)."),
		ECVF_RenderThreadSafe);

	class FSharpUpscalePS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FSharpUpscalePS);
		SHADER_USE_PARAMETER_STRUCT(FSharpUpscalePS, FGlobalShader);

		class FMethodDim : SHADER_PERMUTATION_RANGE_INT("DIM_METHOD", 1, 2);
		using FPermutationDomain = TShaderPermutationDomain<FMethodDim>;

		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, InputTexture)
			SHADER_PARAMETER_SAMPLER(SamplerState, PointSampler)
			SHADER_PARAMETER(FVector4f, InputRect)
			SHADER_PARAMETER(FVector4f, OutputRect)
			SHADER_PARAMETER(FVector4f, InvInputExtent)
			SHADER_PARAMETER(FVector4f, ClampGatherUV)
			SHADER_PARAMETER(FVector4f, ClampPointUV)
			SHADER_PARAMETER(FVector4f, PaniniParams)
			SHADER_PARAMETER(float, PaniniS)
			SHADER_PARAMETER(float, SharpStrength)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()

		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& Parameters)
		{
			return IsMobilePlatform(Parameters.Platform) || IsFeatureLevelSupported(Parameters.Platform, ERHIFeatureLevel::SM5);
		}
	};
	IMPLEMENT_GLOBAL_SHADER(FSharpUpscalePS, "/Plugin/WildPicture/Private/SharpUpscale.usf", "MainPS", SF_Pixel);

	/** Matches UE's LensDistortion.cpp Panini setup using the same-frame view FOV and CVars. */
	static void BuildPaniniParams(const FSceneView& View, FVector4f& OutPanini, float& OutPaniniS)
	{
		OutPanini = FVector4f(1.f, 1.f, 0.f, 1.f);
		OutPaniniS = 0.f;
		if (!View.ViewMatrices.IsPerspectiveProjection()) return;

		static const IConsoleVariable* CVarD = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.D"));
		static const IConsoleVariable* CVarS = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.S"));
		const float D = CVarD ? FMath::Max(CVarD->GetFloat(), 0.f) : 0.f;
		if (D <= 0.01f) return;
		const float S = CVarS ? CVarS->GetFloat() : 0.f;

		const FVector2D HalfFov = View.ViewMatrices.ComputeHalfFieldOfViewPerAxis();
		const FVector2f TanHalfFov(FMath::Tan(float(HalfFov.X)), FMath::Tan(float(HalfFov.Y)));
		if (!FMath::IsFinite(TanHalfFov.X) || !FMath::IsFinite(TanHalfFov.Y) || TanHalfFov.X <= 1e-4f || TanHalfFov.Y <= 1e-4f) return;

		const float InvLen = 1.f / FMath::Sqrt(1.f + TanHalfFov.X * TanHalfFov.X);
		const float SinPhi = TanHalfFov.X * InvLen;
		const float CosPhi = FMath::Sqrt(FMath::Max(1.f - SinPhi * SinPhi, 0.f));
		const float PanX = ((D + 1.f) / (D + CosPhi)) * SinPhi;
		const float WidthFit = PanX > 1e-5f ? (TanHalfFov.X / PanX) : 1.f;
#if !UE_BUILD_SHIPPING && !UE_BUILD_TEST
		static const IConsoleVariable* CVarFit = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.ScreenFit"));
		const float ScreenFit = CVarFit ? CVarFit->GetFloat() : 1.f;
		const float ScreenPosScale = FMath::Lerp(1.f, WidthFit, ScreenFit);
#else
		const float ScreenPosScale = WidthFit;
#endif
		if (!FMath::IsFinite(ScreenPosScale) || ScreenPosScale <= 1e-4f) return;

		// Match UE LensDistortion.cpp's ResolutionFraction bailout when FOV is too wide for Panini.
		const FIntPoint ViewSize = View.UnscaledViewRect.Size();
		if (ViewSize.X <= 0 || ViewSize.Y <= 0) return;
		const FVector2f UndistortedScreenPos(10.f / float(ViewSize.X), 10.f / float(ViewSize.Y));
		const FVector2f ON = UndistortedScreenPos * TanHalfFov * (1.f / ScreenPosScale);
		const float A = 1.f + D;
		const float B = -ON.X;
		const float C = ON.X * D;
		const float InvA2 = 1.f / (A * A);
		const float Qa = 1.f + (B * B) * InvA2;
		const float Qb = 2.f * (B * C) * InvA2;
		const float Qc = (C * C) * InvA2 - 1.f;
		const float Disc = Qb * Qb - 4.f * Qa * Qc;
		if (Disc < 0.f) return;
		const float Z = (-Qb - FMath::Sqrt(Disc)) / (2.f * Qa);
		const float InvCosPhi = -Z;
		if (InvCosPhi <= 1e-5f) return;
		const float InvSinPhi = ON.X * (D + InvCosPhi) / A;
		const float OMx = InvSinPhi / InvCosPhi;
		const float InvS = A / (D + InvCosPhi);
		const float OMy = (ON.Y / (InvS * FMath::Lerp(1.f, 1.f / InvCosPhi, S))) * FMath::Sqrt(1.f + OMx * OMx);
		const FVector2f DistortedScreenPos(OMx / TanHalfFov.X, OMy / TanHalfFov.Y);
		const float ResFracX = FMath::Abs(DistortedScreenPos.X) > 1e-6f ? (UndistortedScreenPos.X / DistortedScreenPos.X) : 0.f;
		const float ResFracY = FMath::Abs(DistortedScreenPos.Y) > 1e-6f ? (UndistortedScreenPos.Y / DistortedScreenPos.Y) : 0.f;
		const float ResFrac = FMath::Max(ResFracX, ResFracY);
		if (!FMath::IsFinite(ResFrac) || ResFrac <= 1.0f || ResFrac >= 2.0f) return;

		OutPanini = FVector4f(TanHalfFov.X, TanHalfFov.Y, D, ScreenPosScale);
		OutPaniniS = S;
	}

	class FSharpUpscaler final : public ISpatialUpscaler
	{
	public:
		FSharpUpscaler(int32 InMethod, float InStrength, const FIntRect& InOutputRect, const FVector4f& InPaniniParams, float InPaniniS)
			: ActiveMethod(FMath::Clamp(InMethod, 1, 2))
			, ActiveStrength(FMath::Clamp(InStrength, 0.f, 1.f))
			, FallbackOutputRect(InOutputRect)
			, ActivePaniniParams(InPaniniParams)
			, ActivePaniniS(InPaniniS)
		{
		}

		virtual const TCHAR* GetDebugName() const override
		{
			return ActiveMethod == 1 ? TEXT("WildSharp_SGSR1") : TEXT("WildSharp_FSR1");
		}

		virtual ISpatialUpscaler* Fork_GameThread(const FSceneViewFamily&) const override
		{
			return new FSharpUpscaler(ActiveMethod, ActiveStrength, FallbackOutputRect, ActivePaniniParams, ActivePaniniS);
		}

		virtual FScreenPassTexture AddPasses(
			FRDGBuilder& GraphBuilder,
			const FViewInfo& View,
			const FInputs& PassInputs) const override
		{
			check(PassInputs.SceneColor.IsValid());

			// Only replace PrimaryToOutput (or valid OverrideOutput). Delegate intermediate secondary stages cleanly.
			if (!PassInputs.OverrideOutput.IsValid() && PassInputs.Stage != EUpscaleStage::PrimaryToOutput)
			{
				return ISpatialUpscaler::AddDefaultUpscalePass(GraphBuilder, View, PassInputs, EUpscaleMethod::Bilinear);
			}

			FScreenPassRenderTarget Output = PassInputs.OverrideOutput;
			if (!Output.IsValid())
			{
				if (FallbackOutputRect.IsEmpty())
				{
					return ISpatialUpscaler::AddDefaultUpscalePass(GraphBuilder, View, PassInputs, EUpscaleMethod::Bilinear);
				}
				FRDGTextureDesc OutputDesc = FRDGTextureDesc::Create2D(
					FallbackOutputRect.Max,
					PassInputs.SceneColor.Texture->Desc.Format,
					FClearValueBinding::Black,
					TexCreate_ShaderResource | TexCreate_RenderTargetable);
				Output.Texture = GraphBuilder.CreateTexture(OutputDesc, TEXT("SharpUpscaleOutput"));
				Output.ViewRect = FallbackOutputRect;
				Output.LoadAction = ERenderTargetLoadAction::ENoAction;
				Output.UpdateVisualizeTextureExtent();
			}

			const FIntRect InRect = PassInputs.SceneColor.ViewRect;
			const FIntRect OutRect = Output.ViewRect;
			const FIntPoint InExtent = PassInputs.SceneColor.Texture->Desc.Extent;

			if (InRect.IsEmpty() || OutRect.IsEmpty() || InExtent.X <= 0 || InExtent.Y <= 0)
			{
				return ISpatialUpscaler::AddDefaultUpscalePass(GraphBuilder, View, PassInputs, EUpscaleMethod::Bilinear);
			}

			const FVector2f InvExt(1.f / float(InExtent.X), 1.f / float(InExtent.Y));
			const float GatherMinX = float(InRect.Min.X) + 1.f;
			const float GatherMinY = float(InRect.Min.Y) + 1.f;
			const float GatherMaxX = FMath::Max(GatherMinX, float(InRect.Max.X) - 1.f);
			const float GatherMaxY = FMath::Max(GatherMinY, float(InRect.Max.Y) - 1.f);

			const float PointMinX = float(InRect.Min.X) + 0.5f;
			const float PointMinY = float(InRect.Min.Y) + 0.5f;
			const float PointMaxX = FMath::Max(PointMinX, float(InRect.Max.X) - 0.5f);
			const float PointMaxY = FMath::Max(PointMinY, float(InRect.Max.Y) - 0.5f);

			auto* Params = GraphBuilder.AllocParameters<FSharpUpscalePS::FParameters>();
			Params->InputTexture = PassInputs.SceneColor.Texture;
			Params->PointSampler = TStaticSamplerState<SF_Point, AM_Clamp, AM_Clamp, AM_Clamp>::GetRHI();
			Params->InputRect = FVector4f(float(InRect.Min.X), float(InRect.Min.Y), float(InRect.Width()), float(InRect.Height()));
			Params->OutputRect = FVector4f(float(OutRect.Min.X), float(OutRect.Min.Y), 1.f / float(OutRect.Width()), 1.f / float(OutRect.Height()));
			Params->InvInputExtent = FVector4f(InvExt.X, InvExt.Y, 0.f, 0.f);
			Params->ClampGatherUV = FVector4f(GatherMinX * InvExt.X, GatherMinY * InvExt.Y, GatherMaxX * InvExt.X, GatherMaxY * InvExt.Y);
			Params->ClampPointUV = FVector4f(PointMinX * InvExt.X, PointMinY * InvExt.Y, PointMaxX * InvExt.X, PointMaxY * InvExt.Y);
			Params->PaniniParams = ActivePaniniParams;
			Params->PaniniS = ActivePaniniS;
			Params->SharpStrength = ActiveStrength;
			Params->RenderTargets[0] = Output.GetRenderTargetBinding();

			FSharpUpscalePS::FPermutationDomain Perm;
			Perm.Set<FSharpUpscalePS::FMethodDim>(ActiveMethod);
			const FGlobalShaderMap* ShaderMap = GetGlobalShaderMap(GMaxRHIFeatureLevel);
			TShaderMapRef<FSharpUpscalePS> PixelShader(ShaderMap, Perm);

			FPixelShaderUtils::AddFullscreenPass(
				GraphBuilder,
				ShaderMap,
				RDG_EVENT_NAME("SharpUpscale(%s) %dx%d -> %dx%d",
					ActiveMethod == 1 ? TEXT("SGSR1") : TEXT("FSR1"),
					InRect.Width(), InRect.Height(),
					OutRect.Width(), OutRect.Height()),
				PixelShader,
				Params,
				OutRect);

			return FScreenPassTexture(Output);
		}

	private:
		int32 ActiveMethod = 1;
		float ActiveStrength = 0.45f;
		FIntRect FallbackOutputRect;
		FVector4f ActivePaniniParams = FVector4f(1.f, 1.f, 0.f, 1.f);
		float ActivePaniniS = 0.f;
	};

	class FSharpViewExtension final : public FSceneViewExtensionBase
	{
	public:
		FSharpViewExtension(const FAutoRegister& Auto) : FSceneViewExtensionBase(Auto) {}

		virtual void SetupViewFamily(FSceneViewFamily&) override {}
		virtual void SetupView(FSceneViewFamily&, FSceneView&) override {}

		virtual void BeginRenderViewFamily(FSceneViewFamily& Family) override
		{
			const int32 Want = FMath::Clamp(Method, 0, 2);
			if (Want == 0) return;
			if (!Family.bIsMainViewFamily || Family.GetPrimarySpatialUpscalerInterface() != nullptr) return;
			if (Family.Views.IsEmpty() || !Family.Views[0] || Family.Views[0]->bIsSceneCapture) return;
			// Skip if WildPicture's experimental Squeeze swapped the viewport target to a non-viewport small RT.
			if (GEngine && GEngine->GameViewport && Family.RenderTarget != GEngine->GameViewport->Viewport) return;

			FVector4f PaniniParams;
			float PaniniS = 0.f;
			BuildPaniniParams(*Family.Views[0], PaniniParams, PaniniS);
			Family.SetPrimarySpatialUpscalerInterface(new FSharpUpscaler(Want, Strength, Family.Views[0]->UnscaledViewRect, PaniniParams, PaniniS));
		}
	};

	static TSharedPtr<FSharpViewExtension, ESPMode::ThreadSafe> Extension;

	void Start()
	{
		if (!GEngine || IsRunningCommandlet()) return;
		Extension = FSceneViewExtensions::NewExtension<FSharpViewExtension>();
	}

	void Stop()
	{
		Extension.Reset();
	}
}
