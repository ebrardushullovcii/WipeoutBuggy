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
			SHADER_PARAMETER(float, SharpStrength)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()

		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& Parameters)
		{
			return IsMobilePlatform(Parameters.Platform) || IsFeatureLevelSupported(Parameters.Platform, ERHIFeatureLevel::SM5);
		}
	};
	IMPLEMENT_GLOBAL_SHADER(FSharpUpscalePS, "/Plugin/WildPicture/Private/SharpUpscale.usf", "MainPS", SF_Pixel);

	class FSharpUpscaler final : public ISpatialUpscaler
	{
	public:
		FSharpUpscaler(int32 InMethod, float InStrength, const FIntRect& InOutputRect)
			: ActiveMethod(FMath::Clamp(InMethod, 1, 2))
			, ActiveStrength(FMath::Clamp(InStrength, 0.f, 1.f))
			, FallbackOutputRect(InOutputRect)
		{
		}

		virtual const TCHAR* GetDebugName() const override
		{
			return ActiveMethod == 1 ? TEXT("WildSharp_SGSR1") : TEXT("WildSharp_FSR1");
		}

		virtual ISpatialUpscaler* Fork_GameThread(const FSceneViewFamily&) const override
		{
			return new FSharpUpscaler(ActiveMethod, ActiveStrength, FallbackOutputRect);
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

			Family.SetPrimarySpatialUpscalerInterface(new FSharpUpscaler(Want, Strength, Family.Views[0]->UnscaledViewRect));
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
