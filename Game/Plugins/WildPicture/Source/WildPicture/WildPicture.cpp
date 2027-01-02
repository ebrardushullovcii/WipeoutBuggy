// Wild ways to draw the same game with less power. Everything here is a console setting, so the game only needs its F1 page (WildPage.cpp) and no link to this plugin.
//
//   r.Wild.Double 1           the world is drawn for every second picture only. The ones in between are the last picture, moved to where the camera and the car are now.
//                             Signs, buttons and the game itself go on at full speed.
//   r.Wild.DoubleSharp        sharpening of the pictures in between (default 0.0 = 1 color tap; 0.12 = 5-tap unsharp mask)
//   r.Wild.DoubleHoles 1      paints what had to be made up in pink
//   r.Wild.Squeeze 1          draws the world narrower than it is high and stretches it (Gran Turismo 5). SqueezeWide and SqueezeHigh are the shares of the screen, in percent.
//   -WildFilm=<folder>        for tests, with -benchmark -UseFixedTimeStep -FPS=120: saves every real picture, and for every second one also the made up one.
//   r.Wild.FarGauge 150       for tests: turns everything that lies completely beyond so many metres off and on, 30 pictures each, and says what it costs.
//   r.Wild.Check N            for tests: draws everything, and every N pictures writes the real picture and the made up one side by side to Saved/WildCheck
#include "Async/Async.h"
#include "Components/BoxComponent.h"
#include "Components/MeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "CanvasRender.h"
#include "CanvasTypes.h"
#include "DataDrivenShaderPlatformInfo.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "GenericPlatform/GenericApplication.h"
#include "GlobalShader.h"
#include "HAL/IConsoleManager.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Interfaces/IPluginManager.h"
#include "LegacyScreenPercentageDriver.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "PixelShaderUtils.h"
#include "RenderUtils.h"
#include "PostProcess/MobilePostProcessInputs.h"
#include "PostProcess/PostProcessMaterialInputs.h"
#include "RenderGraphUtils.h"
#include "RenderTargetPool.h"
#include "RHIShaderPlatform.h"
#include "SceneRenderTargetParameters.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
#include "ScreenPass.h"
#include "ShaderCore.h"
#include "SystemTextures.h"
#include "UnrealClient.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectIterator.h"
#include "RHIStats.h"
#include "Features/IModularFeatures.h"
#include "Public/WildMovers.h"
#include "SharpUpscale.h"

#include <atomic>

namespace Wild
{
	static int32 Double = 0, Check = 0;
	static float Sharp = 0.0f, Holes = 0.f, CarRoom = 1.f, Reach = 9.f;
	static float Trouble = 0.25f;
	static FAutoConsoleVariableRef CTrouble(TEXT("r.Wild.DoubleTrouble"), Trouble, TEXT("When fast things cover more of the picture than this, it is really drawn"));
	static int32 Move = 1, Rest = 0, BetweenFrame = 0;
	static FAutoConsoleVariableRef CBetween(TEXT("r.Wild.BetweenFrame"), BetweenFrame, TEXT("Only to read: 1 from the start of a frame whose world won't be drawn, so the game can leave out what nobody would see"));
	static FAutoConsoleVariableRef CRest(TEXT("r.Wild.DoubleRest"), Rest, TEXT("The game sets this while 30 pictures a second are enough, so none are made up"));
	static FAutoConsoleVariableRef CMove(TEXT("r.Wild.DoubleMove"), Move, TEXT("Surfers and weapons move along in the pictures in between"));
	static FAutoConsoleVariableRef CReach(TEXT("r.Wild.DoubleReach"), Reach, TEXT("How many dots around it looks for something in front"), ECVF_RenderThreadSafe);
	static FAutoConsoleVariableRef CDouble(TEXT("r.Wild.Double"), Double, TEXT("Draw the world for every second picture only"), ECVF_RenderThreadSafe);
	static FAutoConsoleVariableRef CSharp(TEXT("r.Wild.DoubleSharp"), Sharp, TEXT("Sharpening of the pictures in between (0 = 1 color tap, 0.12 = 5-tap sharpen)"), ECVF_RenderThreadSafe);
	static FAutoConsoleVariableRef CHoles(TEXT("r.Wild.DoubleHoles"), Holes, TEXT("Paint what was made up in pink"), ECVF_RenderThreadSafe);
	static FAutoConsoleVariableRef CCarRoom(TEXT("r.Wild.DoubleCarRoom"), CarRoom, TEXT("The car's box, compared with its hull"));
	static FAutoConsoleVariableRef CCheck(TEXT("r.Wild.Check"), Check, TEXT("Every how many pictures a made up one is compared with the real one"), ECVF_RenderThreadSafe);
	static FString FilmTo; // set once at the start
	static float FarGauge = 0.f;
	static FAutoConsoleVariableRef CFarGauge(TEXT("r.Wild.FarGauge"), FarGauge, TEXT("For tests: what everything beyond so many metres costs"), ECVF_RenderThreadSafe);
	static int32 Squeeze = 0;
	static float SqueezeWide = 56.f, SqueezeHigh = 85.f, SqueezeSharp = 0.1f;
	static FAutoConsoleVariableRef CSqueeze(TEXT("r.Wild.Squeeze"), Squeeze, TEXT("Draw a narrow picture and stretch it"), ECVF_RenderThreadSafe);
	static FAutoConsoleVariableRef CSqueezeWide(TEXT("r.Wild.SqueezeWide"), SqueezeWide, TEXT("How wide it is drawn, in percent of the screen"));
	static FAutoConsoleVariableRef CSqueezeHigh(TEXT("r.Wild.SqueezeHigh"), SqueezeHigh, TEXT("How high it is drawn, in percent of the screen"));
	static FAutoConsoleVariableRef CSqueezeSharp(TEXT("r.Wild.SqueezeSharp"), SqueezeSharp, TEXT("Sharpening while it is stretched"), ECVF_RenderThreadSafe);
	static int32 Made = 0, Drawn = 0;
	static FAutoConsoleVariableRef CMade(TEXT("r.Wild.DoubleMade"), Made, TEXT("Only to read: pictures made up so far"), ECVF_Default);
	static FAutoConsoleVariableRef CDrawn(TEXT("r.Wild.DoubleDrawn"), Drawn, TEXT("Only to read: pictures drawn so far"), ECVF_Default);

	/** A camera that moves further than this in one picture has jumped. 90 m/s at 60 pictures a second still fits. */
	static constexpr double Jump = 150.0;
	/** Closest/largest movers tracked individually per made-up picture (within 45 m). */
	static constexpr int32 MaxTrackedMovers = 48;
	static constexpr double MaxMoverDistCm = 4500.0;

	struct FCar { FTransform At = FTransform::Identity; FVector Half = FVector::ZeroVector; bool bIs = false; };
	/** What moves by itself, sorted into a rough grid over the last picture. */
	struct FMoving
	{
		static constexpr int32 Wide = 64, High = 32, Most = 255;
		TArray<FVector4f> Each;		// five per mover: (Was, HalfX), (AxisX, HalfY), (AxisY, HalfZ), ClipDelta, (ShiftX, ShiftY, MinD, MaxD)
		TArray<uint32> Grid;		// two cells packed per uint32, low/high byte = nearest two mover IDs
		TArray<uint32> GridNow;		// the same, for where they are now
		float Trouble = 0.f;		// how much of the picture is covered by things that moved too far to find again
	};
	struct FEye
	{
		FMatrix ToClip = FMatrix::Identity, FromClip = FMatrix::Identity; // around the camera, so far away places stay exact
		FVector At = FVector::ZeroVector;
		FVector2f TanHalfFov = FVector2f(1.f, 0.5625f);
		float PaniniD = 0.f, PaniniS = 0.f, PaniniFit = 1.f;
		FCar Car;
	};
	/** The last drawn picture. Only the render thread touches it. */
	struct FLast
	{
		TRefCountPtr<IPooledRenderTarget> Color, Depth;
		FIntRect ColorRect, DepthRect;
		FEye Eye;
		bool Is() const { return Color.IsValid() && Depth.IsValid(); }
	};

	class FTilePS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FTilePS);
		SHADER_USE_PARAMETER_STRUCT(FTilePS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, LastDepth)
			SHADER_PARAMETER_SAMPLER(SamplerState, DepthSampler)
			SHADER_PARAMETER(FVector4f, DepthPlace)
			SHADER_PARAMETER(FVector4f, DepthEdge)
			SHADER_PARAMETER(FVector4f, DepthDot)
			SHADER_PARAMETER(FVector4f, Target)
			SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<uint>, MoverGrid)
			SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<uint>, MoverGridNow)
			SHADER_PARAMETER(FVector4f, CarWas)
			SHADER_PARAMETER(FVector4f, CarNow)
			SHADER_PARAMETER(FVector4f, GridSize)
			SHADER_PARAMETER(FVector2f, Reach)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsMobilePlatform(P.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FTilePS, "/Plugin/WildPicture/Private/Between.usf", "TilePS", SF_Pixel);

	class FFlowPS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FFlowPS);
		SHADER_USE_PARAMETER_STRUCT(FFlowPS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, LastDepth)
			SHADER_PARAMETER_SAMPLER(SamplerState, DepthSampler)
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, TileTex)
			SHADER_PARAMETER(FMatrix44f, LastToNow)
			SHADER_PARAMETER(FMatrix44f, LastToNowCar)
			SHADER_PARAMETER(FMatrix44f, NowToLastCar)
			SHADER_PARAMETER(FMatrix44f, LastToCar)
			SHADER_PARAMETER(FMatrix44f, LastToWorld)
			SHADER_PARAMETER(FVector4f, CarSize)
			SHADER_PARAMETER(FVector4f, DepthPlace)
			SHADER_PARAMETER(FVector4f, DepthEdge)
			SHADER_PARAMETER(FVector4f, TilePlace)
			SHADER_PARAMETER(FVector4f, TileEdge)
			SHADER_PARAMETER(FVector4f, ColorDot)
			SHADER_PARAMETER(FVector4f, Target)
			SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<float4>, Movers)
			SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<uint>, MoverGrid)
			SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<uint>, MoverGridNow)
			SHADER_PARAMETER(FVector4f, CarNow)
			SHADER_PARAMETER(FVector4f, CarShift)
			SHADER_PARAMETER(FVector4f, GridSize)
			SHADER_PARAMETER(FVector2f, Reach)
			SHADER_PARAMETER(float, ShowHoles)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsMobilePlatform(P.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FFlowPS, "/Plugin/WildPicture/Private/Between.usf", "FlowPS", SF_Pixel);

	class FResolvePS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FResolvePS);
		SHADER_USE_PARAMETER_STRUCT(FResolvePS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, LastColor)
			SHADER_PARAMETER_SAMPLER(SamplerState, ColorSampler)
			SHADER_PARAMETER_SAMPLER(SamplerState, DepthSampler)
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, FlowTex)
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, TileTex)
			SHADER_PARAMETER(FVector4f, ColorPlace)
			SHADER_PARAMETER(FVector4f, ColorEdge)
			SHADER_PARAMETER(FVector4f, ColorDot)
			SHADER_PARAMETER(FVector4f, FlowPlace)
			SHADER_PARAMETER(FVector4f, FlowEdge)
			SHADER_PARAMETER(FVector4f, TilePlace)
			SHADER_PARAMETER(FVector4f, TileEdge)
			SHADER_PARAMETER(FVector4f, Target)
			SHADER_PARAMETER(FVector4f, Panini)
			SHADER_PARAMETER(float, PaniniS)
			SHADER_PARAMETER(float, Sharp)
			SHADER_PARAMETER(float, ShowHoles)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsMobilePlatform(P.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FResolvePS, "/Plugin/WildPicture/Private/Between.usf", "ResolvePS", SF_Pixel);

	class FFarGaugePS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FFarGaugePS);
		SHADER_USE_PARAMETER_STRUCT(FFarGaugePS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, LastDepth)
			SHADER_PARAMETER_SAMPLER(SamplerState, DepthSampler)
			SHADER_PARAMETER(FMatrix44f, LastToWorld)
			SHADER_PARAMETER(FVector4f, DepthPlace)
			SHADER_PARAMETER(FVector4f, DepthEdge)
			SHADER_PARAMETER(FVector4f, Target)
			SHADER_PARAMETER(float, ShowHoles)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsMobilePlatform(P.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FFarGaugePS, "/Plugin/WildPicture/Private/Between.usf", "FarGaugePS", SF_Pixel);

	class FStretchPS : public FGlobalShader
	{
	public:
		DECLARE_GLOBAL_SHADER(FStretchPS);
		SHADER_USE_PARAMETER_STRUCT(FStretchPS, FGlobalShader);
		BEGIN_SHADER_PARAMETER_STRUCT(FParameters, )
			SHADER_PARAMETER_RDG_TEXTURE(Texture2D, LastColor)
			SHADER_PARAMETER_SAMPLER(SamplerState, ColorSampler)
			SHADER_PARAMETER(FVector4f, ColorPlace)
			SHADER_PARAMETER(FVector4f, ColorEdge)
			SHADER_PARAMETER(FVector4f, ColorDot)
			SHADER_PARAMETER(FVector4f, Target)
			SHADER_PARAMETER(float, Sharp)
			RENDER_TARGET_BINDING_SLOTS()
		END_SHADER_PARAMETER_STRUCT()
		static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsMobilePlatform(P.Platform); }
	};
	IMPLEMENT_GLOBAL_SHADER(FStretchPS, "/Plugin/WildPicture/Private/Between.usf", "StretchPS", SF_Pixel);

	/** Where the narrow picture is drawn. */
	class FSmallTarget : public FRenderTarget
	{
	public:
		FIntPoint Size = FIntPoint::ZeroValue; // game thread
		FIntPoint SizeRT = FIntPoint::ZeroValue; // render thread
		virtual FIntPoint GetSizeXY() const override { return IsInRenderingThread() ? SizeRT : Size; }
		void Make(FIntPoint To, TSharedRef<ISceneViewExtension, ESPMode::ThreadSafe> KeepAlive)
		{
			if (To == Size) return;
			Size = To;
			ENQUEUE_RENDER_COMMAND(WildSmall)([this, To, KeepAlive = MoveTemp(KeepAlive)](FRHICommandListImmediate& RHICmdList)
			{
				(void)KeepAlive;
				SizeRT = To;
				RenderTargetTextureRHI = RHICmdList.CreateTexture(FRHITextureCreateDesc::Create2D(TEXT("WildSmall"), To.X, To.Y, PF_B8G8R8A8)
					.SetFlags(ETextureCreateFlags::RenderTargetable | ETextureCreateFlags::ShaderResource).SetClearValue(FClearValueBinding::Black).SetInitialState(ERHIAccess::SRVMask));
				Pooled = CreateRenderTarget(RenderTargetTextureRHI, TEXT("WildSmall"));
			});
		}
		void Clear_RenderThread()
		{
			SizeRT = FIntPoint::ZeroValue;
			RenderTargetTextureRHI.SafeRelease();
			Pooled.SafeRelease();
		}
		TRefCountPtr<IPooledRenderTarget> Pooled; // render thread
	};

	static void Place(const FIntRect& Rect, FIntPoint Size, FVector4f& Where, FVector4f& Edge)
	{
		const FVector2f One(1.f / Size.X, 1.f / Size.Y);
		Where = FVector4f(Rect.Min.X * One.X, Rect.Min.Y * One.Y, Rect.Width() * One.X, Rect.Height() * One.Y);
		Edge = FVector4f((Rect.Min.X + 0.5f) * One.X, (Rect.Min.Y + 0.5f) * One.Y, (Rect.Max.X - 0.5f) * One.X, (Rect.Max.Y - 0.5f) * One.Y);
	}

	/** The part of the screen a turned box covers, 0 to 1, clipped cleanly against the near plane, plus reversed-Z depth bounds. */
	static bool OnScreen(const FEye& Eye, const FVector& Middle, const FVector& Half, const FQuat& Turn, FBox2D& Out, float* OutMinD = nullptr, float* OutMaxD = nullptr)
	{
		constexpr double NearW = 20.0;
		FVector4 Corners[8];
		int32 Front = 0;
		for (int32 i = 0; i < 8; ++i)
		{
			Corners[i] = Eye.ToClip.TransformFVector4(FVector4(Middle - Eye.At + Turn.RotateVector(Half * FVector(i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1)), 1.0));
			if (Corners[i].W >= NearW) ++Front;
		}
		if (Front == 0) return false;
		Out.Init();
		float MinD = 1.f, MaxD = 0.f;
		const auto AddClip = [&Out, &MinD, &MaxD](const FVector4& C)
		{
			Out += FVector2D(C.X / C.W * 0.5 + 0.5, 0.5 - C.Y / C.W * 0.5);
			const float D = float(C.Z / C.W);
			MinD = FMath::Min(MinD, D);
			MaxD = FMath::Max(MaxD, D);
		};
		for (int32 i = 0; i < 8; ++i) if (Corners[i].W >= NearW) AddClip(Corners[i]);
		if (Front < 8)
		{
			for (int32 i = 0; i < 8; ++i)
				for (int32 Bit : { 1, 2, 4 })
				{
					if (i & Bit) continue;
					const FVector4& A = Corners[i];
					const FVector4& B = Corners[i | Bit];
					if ((A.W >= NearW) != (B.W >= NearW))
					{
						const double T = (A.W - NearW) / (A.W - B.W);
						AddClip(A + (B - A) * T);
					}
				}
			MaxD = 1.f;
		}
		if (OutMinD) *OutMinD = FMath::Max(MinD * 0.90f - 1.5e-4f, 0.f);
		if (OutMaxD) *OutMaxD = FMath::Min(MaxD * 1.10f + 1.5e-4f, 1.f);
		return Out.bIsValid != 0;
	}

	static void AddStretch(FRDGBuilder& GraphBuilder, const TRefCountPtr<IPooledRenderTarget>& Small, FRDGTextureRef Target, const FIntRect& Rect)
	{
		if (Rect.IsEmpty() || !Small.IsValid()) return;
		FRDGTextureRef Color = GraphBuilder.RegisterExternalTexture(Small);
		const FIntRect SmallRect(FIntPoint::ZeroValue, Color->Desc.Extent);
		auto* P = GraphBuilder.AllocParameters<FStretchPS::FParameters>();
		P->LastColor = Color;
		P->ColorSampler = TStaticSamplerState<SF_Bilinear>::GetRHI();
		Place(SmallRect, Color->Desc.Extent, P->ColorPlace, P->ColorEdge);
		P->ColorDot = FVector4f(1.f / Color->Desc.Extent.X, 1.f / Color->Desc.Extent.Y, float(SmallRect.Width()), float(SmallRect.Height()));
		P->Target = FVector4f(float(Rect.Min.X), float(Rect.Min.Y), 1.f / Rect.Width(), 1.f / Rect.Height());
		P->Sharp = SqueezeSharp;
		const bool bFullTarget = (Rect == FIntRect(FIntPoint::ZeroValue, Target->Desc.Extent));
		P->RenderTargets[0] = FRenderTargetBinding(Target, bFullTarget ? ERenderTargetLoadAction::ENoAction : ERenderTargetLoadAction::ELoad);
		const FGlobalShaderMap* Map = GetGlobalShaderMap(GMaxRHIFeatureLevel);
		FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildStretch"), TShaderMapRef<FStretchPS>(Map), P, Rect);
	}

	/** Match UE's PrimaryUpscale Panini lens distortion (LensDistortion.cpp) using frame-locked GameThread parameters. */
	static void BuildPanini(const FEye& Now, bool bApplyPanini, FVector4f& OutPanini, float& OutPaniniS)
	{
		OutPanini = FVector4f(1.f, 1.f, 0.f, 1.f);
		OutPaniniS = 0.f;
		const FVector2f& TanHalfFov = Now.TanHalfFov;
		if (!bApplyPanini || Now.PaniniD <= 0.01f || !FMath::IsFinite(TanHalfFov.X) || !FMath::IsFinite(TanHalfFov.Y) || TanHalfFov.X <= 1e-4f || TanHalfFov.Y <= 1e-4f) return;
		const float D = Now.PaniniD;
		const float InvLen = 1.f / FMath::Sqrt(1.f + TanHalfFov.X * TanHalfFov.X);
		const float SinPhi = TanHalfFov.X * InvLen;
		const float CosPhi = FMath::Sqrt(FMath::Max(1.f - SinPhi * SinPhi, 0.f));
		const float PanX = ((D + 1.f) / (D + CosPhi)) * SinPhi;
		const float WidthFit = PanX > 1e-5f ? (TanHalfFov.X / PanX) : 1.f;
		const float ScreenPosScale = FMath::Lerp(1.f, WidthFit, Now.PaniniFit);
		if (!FMath::IsFinite(ScreenPosScale) || ScreenPosScale <= 1.0f || ScreenPosScale >= 2.0f) return;
		OutPanini = FVector4f(TanHalfFov.X, TanHalfFov.Y, D, ScreenPosScale);
		OutPaniniS = Now.PaniniS;
	}

	static void AddBetween(FRDGBuilder& GraphBuilder, const FLast& Last, const FEye& Now, const FMoving& Moving, FRDGTextureRef Target, const FIntRect& Rect, bool bApplyPanini = true)
	{
		if (Rect.IsEmpty() || Last.ColorRect.IsEmpty() || Last.DepthRect.IsEmpty()) return;
		const FGlobalShaderMap* Map = GetGlobalShaderMap(GMaxRHIFeatureLevel);
		FRDGTextureRef Depth = GraphBuilder.RegisterExternalTexture(Last.Depth);
		const FEye& Was = Last.Eye;
		const bool bFullTarget = (Rect == FIntRect(FIntPoint::ZeroValue, Target->Desc.Extent));
		const ERenderTargetLoadAction TargetLoad = bFullTarget ? ERenderTargetLoadAction::ENoAction : ERenderTargetLoadAction::ELoad;

		FVector4f DepthPlace, DepthEdge;
		Place(Last.DepthRect, Depth->Desc.Extent, DepthPlace, DepthEdge);

		if (FarGauge > 0.f)
		{
			auto* GP = GraphBuilder.AllocParameters<FFarGaugePS::FParameters>();
			GP->LastDepth = Depth;
			GP->DepthSampler = TStaticSamplerState<SF_Point>::GetRHI();
			GP->LastToWorld = FMatrix44f(Was.FromClip);
			GP->DepthPlace = DepthPlace;
			GP->DepthEdge = DepthEdge;
			GP->Target = FVector4f(float(Rect.Min.X), float(Rect.Min.Y), 1.f / Rect.Width(), 1.f / Rect.Height());
			GP->ShowHoles = -FarGauge * 100.f;
			GP->RenderTargets[0] = FRenderTargetBinding(Target, TargetLoad);
			FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildFarGauge"), TShaderMapRef<FFarGaugePS>(Map), GP, Rect);
			return;
		}

		FRDGTextureRef Color = GraphBuilder.RegisterExternalTexture(Last.Color);
		const FMatrix44f LastToNow(Was.FromClip * FTranslationMatrix(Was.At - Now.At) * Now.ToClip);
		FMatrix44f LastToCar = FMatrix44f::Identity, LastToNowCar = FMatrix44f::Identity, NowToLastCar = FMatrix44f::Identity;
		const bool bCar = Was.Car.bIs && Now.Car.bIs;
		if (bCar)
		{
			const FMatrix ToCar = Was.FromClip * FTranslationMatrix(Was.At - Was.Car.At.GetLocation()) * FRotationMatrix::Make(Was.Car.At.GetRotation().Inverse());
			const FMatrix CarStep = ToCar * FRotationMatrix::Make(Now.Car.At.GetRotation()) * FTranslationMatrix(Now.Car.At.GetLocation() - Now.At) * Now.ToClip;
			LastToCar = FMatrix44f(ToCar);
			LastToNowCar = FMatrix44f(CarStep);
			NowToLastCar = FMatrix44f(CarStep.Inverse());
		}
		const FVector4f CarSize(FVector3f(Was.Car.Half), bCar ? 1.f : 0.f);
		FVector4f CarWas(2.f, 2.f, 2.f, 2.f), CarNow(2.f, 2.f, 2.f, 2.f);
		FVector4f CarShift(0.f, 0.f, 0.1f, 0.f);
		if (bCar)
		{
			FBox2D Before, On;
			if (OnScreen(Was, Was.Car.At.GetLocation(), Was.Car.Half, Was.Car.At.GetRotation(), Before) && OnScreen(Now, Now.Car.At.GetLocation(), Was.Car.Half, Now.Car.At.GetRotation(), On))
			{
				CarWas = FVector4f(float(Before.Min.X), float(Before.Min.Y), float(Before.Max.X), float(Before.Max.Y));
				CarNow = FVector4f(float(On.Min.X), float(On.Min.Y), float(On.Max.X), float(On.Max.Y));
				const FVector2D Shift = On.GetCenter() - Before.GetCenter();
				const FVector4 CarClip = Now.ToClip.TransformFVector4(FVector4(Now.Car.At.GetLocation() - Now.At, 1.0));
				const float CarDepth = CarClip.W > 20.0 ? float(CarClip.Z / CarClip.W) : 0.1f;
				CarShift = FVector4f(float(Shift.X), float(Shift.Y), CarDepth, 0.f);
			}
		}

		FVector4f ColorPlace, ColorEdge;
		Place(Last.ColorRect, Color->Desc.Extent, ColorPlace, ColorEdge);
		const FVector4f ColorDot(1.f / Color->Desc.Extent.X, 1.f / Color->Desc.Extent.Y, float(Last.ColorRect.Width()), float(Last.ColorRect.Height()));
		const FVector4f DepthDot(1.f / Depth->Desc.Extent.X, 1.f / Depth->Desc.Extent.Y, float(Last.DepthRect.Width()), float(Last.DepthRect.Height()));
		const FVector2f ReachUV(Reach / Last.ColorRect.Width(), Reach / Last.ColorRect.Height());

		static const TArray<FVector4f> NoneEach = { FVector4f(0, 0, 0, 0) };
		static const TArray<uint32> NoneGrid = { 0u };
		const bool bMoves = Moving.Each.Num() > 0;
		FRDGBufferSRVRef MoversSRV = GraphBuilder.CreateSRV(CreateStructuredBuffer(GraphBuilder, TEXT("WildMovers"), bMoves ? Moving.Each : NoneEach));
		FRDGBufferSRVRef GridSRV = GraphBuilder.CreateSRV(CreateStructuredBuffer(GraphBuilder, TEXT("WildMoverGrid"), bMoves ? Moving.Grid : NoneGrid));
		FRDGBufferSRVRef GridNowSRV = GraphBuilder.CreateSRV(CreateStructuredBuffer(GraphBuilder, TEXT("WildMoverGridNow"), bMoves ? Moving.GridNow : NoneGrid));
		const FVector4f GridSize(float(FMoving::Wide), float(FMoving::High), bMoves ? 1.f : 0.f, 0.f);

		// Pass 1: 8x8 tile classification at 1/8 depth resolution.
		const FIntPoint TileDim(FMath::Max(FMath::DivideAndRoundUp(Last.DepthRect.Width(), 8), 8), FMath::Max(FMath::DivideAndRoundUp(Last.DepthRect.Height(), 8), 8));
		const FIntRect TileRect(FIntPoint::ZeroValue, TileDim);
		FRDGTextureRef TileTex = GraphBuilder.CreateTexture(FRDGTextureDesc::Create2D(TileDim, PF_FloatRGBA, FClearValueBinding::None, TexCreate_RenderTargetable | TexCreate_ShaderResource), TEXT("WildTiles"));
		auto* TP = GraphBuilder.AllocParameters<FTilePS::FParameters>();
		TP->LastDepth = Depth;
		TP->DepthSampler = TStaticSamplerState<SF_Point>::GetRHI();
		TP->DepthPlace = DepthPlace;
		TP->DepthEdge = DepthEdge;
		TP->DepthDot = DepthDot;
		TP->Target = FVector4f(0.f, 0.f, 1.f / TileDim.X, 1.f / TileDim.Y);
		TP->MoverGrid = GridSRV;
		TP->MoverGridNow = GridNowSRV;
		TP->CarWas = CarWas;
		TP->CarNow = CarNow;
		TP->GridSize = GridSize;
		TP->Reach = ReachUV;
		TP->RenderTargets[0] = FRenderTargetBinding(TileTex, ERenderTargetLoadAction::ENoAction);
		FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildTiles"), TShaderMapRef<FTilePS>(Map), TP, TileRect);
		FVector4f TilePlace, TileEdge;
		Place(TileRect, TileDim, TilePlace, TileEdge);

		// Pass 2: half-drawn-res displacement search.
		const FIntPoint FlowDim(FMath::Max(FMath::DivideAndRoundUp(Last.ColorRect.Width(), 2), 16), FMath::Max(FMath::DivideAndRoundUp(Last.ColorRect.Height(), 2), 16));
		const FIntRect FlowRect(FIntPoint::ZeroValue, FlowDim);
		FRDGTextureRef FlowTex = GraphBuilder.CreateTexture(FRDGTextureDesc::Create2D(FlowDim, PF_G16R16F, FClearValueBinding::None, TexCreate_RenderTargetable | TexCreate_ShaderResource), TEXT("WildFlow"));
		auto* FP = GraphBuilder.AllocParameters<FFlowPS::FParameters>();
		FP->LastDepth = Depth;
		FP->DepthSampler = TStaticSamplerState<SF_Point>::GetRHI();
		FP->TileTex = TileTex;
		FP->LastToNow = LastToNow;
		FP->LastToNowCar = LastToNowCar;
		FP->NowToLastCar = NowToLastCar;
		FP->LastToCar = LastToCar;
		FP->LastToWorld = FMatrix44f(Was.FromClip);
		FP->CarSize = CarSize;
		FP->DepthPlace = DepthPlace;
		FP->DepthEdge = DepthEdge;
		FP->TilePlace = TilePlace;
		FP->TileEdge = TileEdge;
		FP->ColorDot = ColorDot;
		FP->Target = FVector4f(0.f, 0.f, 1.f / FlowDim.X, 1.f / FlowDim.Y);
		FP->Movers = MoversSRV;
		FP->MoverGrid = GridSRV;
		FP->MoverGridNow = GridNowSRV;
		FP->CarNow = CarNow;
		FP->CarShift = CarShift;
		FP->GridSize = GridSize;
		FP->Reach = ReachUV;
		FP->ShowHoles = Holes;
		FP->RenderTargets[0] = FRenderTargetBinding(FlowTex, ERenderTargetLoadAction::ENoAction);
		FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildFlow"), TShaderMapRef<FFlowPS>(Map), FP, FlowRect);

		// Pass 3: cheap color resolve + upscale directly into Target, matching PrimaryUpscale Panini distortion.
		FVector4f FlowPlace, FlowEdge, PaniniParams;
		float PaniniS = 0.f;
		Place(FlowRect, FlowDim, FlowPlace, FlowEdge);
		BuildPanini(Now, bApplyPanini, PaniniParams, PaniniS);
		auto* RP = GraphBuilder.AllocParameters<FResolvePS::FParameters>();
		RP->LastColor = Color;
		RP->ColorSampler = TStaticSamplerState<SF_Bilinear>::GetRHI();
		RP->DepthSampler = TStaticSamplerState<SF_Point>::GetRHI();
		RP->FlowTex = FlowTex;
		RP->TileTex = TileTex;
		RP->ColorPlace = ColorPlace;
		RP->ColorEdge = ColorEdge;
		RP->ColorDot = ColorDot;
		RP->FlowPlace = FlowPlace;
		RP->FlowEdge = FlowEdge;
		RP->TilePlace = TilePlace;
		RP->TileEdge = TileEdge;
		RP->Target = FVector4f(float(Rect.Min.X), float(Rect.Min.Y), 1.f / Rect.Width(), 1.f / Rect.Height());
		RP->Panini = PaniniParams;
		RP->PaniniS = PaniniS;
		RP->Sharp = Sharp;
		RP->ShowHoles = Holes;
		RP->RenderTargets[0] = FRenderTargetBinding(Target, TargetLoad);
		FPixelShaderUtils::AddFullscreenPass(GraphBuilder, Map, RDG_EVENT_NAME("WildResolve"), TShaderMapRef<FResolvePS>(Map), RP, Rect);
	}

	static FEye EyeOf(const FSceneView& View)
	{
		FEye E;
		E.ToClip = View.ViewMatrices.GetTranslatedWorldToClip();
		E.FromClip = View.ViewMatrices.GetClipToTranslatedWorld();
		E.At = -View.ViewMatrices.GetPreViewTranslation();
		const FVector2D HalfFov = View.ViewMatrices.ComputeHalfFieldOfViewPerAxis();
		E.TanHalfFov = FVector2f(FMath::Tan(float(HalfFov.X)), FMath::Tan(float(HalfFov.Y)));
		if (IsInGameThread())
		{
			static const auto* CVarD = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.D"));
			static const auto* CVarS = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.S"));
			E.PaniniD = CVarD ? FMath::Max(CVarD->GetFloat(), 0.f) : 0.f;
			E.PaniniS = CVarS ? CVarS->GetFloat() : 0.f;
#if !UE_BUILD_SHIPPING && !UE_BUILD_TEST
			static const auto* CVarFit = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LensDistortion.Panini.ScreenFit"));
			E.PaniniFit = CVarFit ? CVarFit->GetFloat() : 1.f;
#else
			E.PaniniFit = 1.f;
#endif
		}
		return E;
	}

	/** The body you see, which leans and bounces on its wheels, and not the box that drives. */
	static FCar CarOf(const APawn& Pawn)
	{
		const UBoxComponent* Hull = Cast<UBoxComponent>(Pawn.GetRootComponent());
		if (!Hull) return FCar();
		static TWeakObjectPtr<const APawn> Whose;
		static TWeakObjectPtr<const UStaticMeshComponent> Body;
		static TWeakObjectPtr<const UStaticMesh> BodyMesh;
		static FBox Box(ForceInit);
		static uint64 Measured = 0;
		if (Whose != &Pawn || !Body.IsValid() || Body->GetStaticMesh() != BodyMesh.Get() || GFrameCounter > Measured + 30)
		{
			Whose = &Pawn; Body = nullptr; BodyMesh = nullptr; Measured = GFrameCounter; Box.Init();
			TInlineComponentArray<UMeshComponent*> Parts(&Pawn);
			for (const UMeshComponent* Part : Parts)
				if (const UStaticMeshComponent* SM = Cast<UStaticMeshComponent>(Part); SM && SM->GetFName() == TEXT("Body")) { Body = SM; BodyMesh = SM->GetStaticMesh(); break; }
			// Include every visible car mesh (body, wheels, driver, roof/rear extras like ice cream cones) while excluding huge detached effects.
			if (Body.IsValid())
			{
				const FTransform BodyAt(Body->GetComponentQuat(), Body->GetComponentLocation());
				for (const UMeshComponent* Part : Parts)
				{
					if (!Part->IsVisible()) continue;
					const bool bCore = (Part == Body.Get() || Part->GetFName() == TEXT("Board") || Part->GetFName() == TEXT("Driver") || Part->GetName().StartsWith(TEXT("Wheel")));
					if (!bCore && (Part->Bounds.SphereRadius >= 160.f || FVector::Dist(Part->Bounds.Origin, Body->Bounds.Origin) >= 380.0)) continue;
					if (const UStaticMeshComponent* SM = Cast<UStaticMeshComponent>(Part); SM && SM->GetStaticMesh())
						Box += SM->GetStaticMesh()->GetBoundingBox().TransformBy(SM->GetComponentTransform().GetRelativeTransform(BodyAt));
					else
					{
						const FBoxSphereBounds Local = Part->CalcBounds(Part->GetComponentTransform().GetRelativeTransform(BodyAt));
						Box += Local.GetBox();
					}
				}
			}
		}
		if (!Body.IsValid() || !Box.IsValid) return { Hull->GetComponentTransform(), Hull->GetUnscaledBoxExtent(), true };
		FBox Room = Box;
		Room.Max += FVector(25, 25, 35); Room.Min += FVector(-25, -25, 9); // the lowest part of the wheels stays with the ground, or a piece of road would come along
		const FTransform At(Body->GetComponentQuat(), Body->GetComponentLocation());
		return { FTransform(At.GetRotation(), At.TransformPosition(Room.GetCenter())), Room.GetExtent() * CarRoom, true };
	}

	/** Filter to close/big movers first (cheap CPU culling), then project at most MaxTrackedMovers into the 64x32 grid with precomputed ClipDelta & depth bounds. */
	static void SortIn(TArray<FWildMover>& All, const FEye& Was, const FEye& Now, FMoving& Out)
	{
		if (All.IsEmpty()) return;

		const double MaxDistSq = MaxMoverDistCm * MaxMoverDistCm;

		// Cheap pre-filter before any matrix projection: drop far, tiny, or sub-pixel movers.
		struct FCand { int32 Index; double DistSq; double Priority; };
		TArray<FCand> Cands;
		Cands.Reserve(FMath::Min(All.Num(), 256));
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FWildMover& M = All[i];
			const double DistSq = FMath::Max(FVector::DistSquared(M.Was, Was.At), 100.0);
			if (DistSq > MaxDistSq) continue;
			const double Big = M.Half.GetMax();
			// Angular size > ~1.4% of view OR very close; and screen motion > ~1.5 px (unless huge/looming).
			const double SizeSq = (Big * Big) / DistSq;
			if (SizeSq < 0.0002) continue;
			const double MoveSq = M.Moved.SizeSquared() / DistSq;
			if (MoveSq < 3.2e-6 && SizeSq < 0.008) continue;
			Cands.Add({ i, DistSq, SizeSq });
		}
		if (Cands.IsEmpty()) return;

		// Keep only the top ~2x MaxTrackedMovers by projected size before calling OnScreen(), so OnScreen() never runs on hundreds of distant surfers.
		const int32 PreCap = FMath::Min(Cands.Num(), MaxTrackedMovers * 2);
		if (Cands.Num() > PreCap)
		{
			Cands.Sort([](const FCand& A, const FCand& B) { return A.Priority > B.Priority; });
			Cands.SetNum(PreCap, EAllowShrinking::No);
		}
		// Sort far-to-near so nearest two movers own each grid cell.
		Cands.Sort([](const FCand& A, const FCand& B) { return A.DistSq > B.DistSq; });

		const FBox2D Screen(FVector2D(0, 0), FVector2D(1, 1));
		struct FSeen { const FWildMover* M; FBox2D Before, On; float MinD, MaxD; };
		TArray<FSeen> Seen;
		Seen.Reserve(FMath::Min(Cands.Num(), MaxTrackedMovers));
		for (const FCand& C : Cands)
		{
			const FWildMover& M = All[C.Index];
			FSeen S; S.M = &M;
			if (!OnScreen(Was, M.Was, M.Half, M.Turn, S.Before, &S.MinD, &S.MaxD) || !OnScreen(Now, M.Was + M.Moved, M.Half, M.Turn, S.On)) continue;
			if (!S.On.Intersect(Screen) && !S.Before.Intersect(Screen)) continue;
			Seen.Add(S);
		}
		if (Seen.Num() > MaxTrackedMovers) Seen.RemoveAt(0, Seen.Num() - MaxTrackedMovers);
		if (Seen.IsEmpty()) return;

		TArray<uint16> Squares[2];
		for (TArray<uint16>& S : Squares) S.SetNumZeroed(FMoving::Wide * FMoving::High);
		TArray<uint8> Fast;
		Fast.SetNumZeroed(FMoving::Wide * FMoving::High);

		const auto ScreenPt = [](const FEye& Eye, const FVector& P, FVector2D& OutPt)
		{
			const FVector4 C = Eye.ToClip.TransformFVector4(FVector4(P - Eye.At, 1.0));
			if (C.W < 20.0) return false;
			OutPt = FVector2D(C.X / C.W * 0.5 + 0.5, 0.5 - C.Y / C.W * 0.5);
			return true;
		};
		const auto ClampBox = [](const FBox2D& B)
		{
			return FBox2D(FVector2D(FMath::Clamp(B.Min.X, 0.0, 1.0), FMath::Clamp(B.Min.Y, 0.0, 1.0)),
				FVector2D(FMath::Clamp(B.Max.X, 0.0, 1.0), FMath::Clamp(B.Max.Y, 0.0, 1.0)));
		};

		Out.Each.Reserve(Seen.Num() * 5);
		for (const FSeen& S : Seen)
		{
			const FWildMover& M = *S.M;
			FVector2D P0, P1;
			const FVector2D RawShift = (ScreenPt(Was, M.Was, P0) && ScreenPt(Now, M.Was + M.Moved, P1))
				? (P1 - P0) : (ClampBox(S.On).GetCenter() - ClampBox(S.Before).GetCenter());
			const FVector2D Shift(FMath::Clamp(RawShift.X, -0.25, 0.25), FMath::Clamp(RawShift.Y, -0.25, 0.25));
			// Precompute ClipDelta = mul((Moved, 0), WorldToNow) once on CPU so the GPU never multiplies by WorldToNow.
			const FVector4 ClipDelta = Now.ToClip.TransformFVector4(FVector4(M.Moved.X, M.Moved.Y, M.Moved.Z, 0.0));
			Out.Each.Add(FVector4f(FVector3f(M.Was - Was.At), float(M.Half.X)));
			Out.Each.Add(FVector4f(FVector3f(M.Turn.GetAxisX()), float(M.Half.Y)));
			Out.Each.Add(FVector4f(FVector3f(M.Turn.GetAxisY()), float(M.Half.Z)));
			Out.Each.Add(FVector4f(float(ClipDelta.X), float(ClipDelta.Y), float(ClipDelta.Z), float(ClipDelta.W)));
			Out.Each.Add(FVector4f(float(Shift.X), float(Shift.Y), S.MinD, S.MaxD));
			const uint8 Id = uint8(Out.Each.Num() / 5);
			const auto Fill = [](TArray<uint16>& To, const FBox2D& Box, uint8 With)
			{
				if (Box.Max.X < 0 || Box.Max.Y < 0 || Box.Min.X > 1 || Box.Min.Y > 1) return;
				const int32 X0 = FMath::Clamp(int32(Box.Min.X * FMoving::Wide), 0, FMoving::Wide - 1), X1 = FMath::Clamp(int32(Box.Max.X * FMoving::Wide), 0, FMoving::Wide - 1);
				const int32 Y0 = FMath::Clamp(int32(Box.Min.Y * FMoving::High), 0, FMoving::High - 1), Y1 = FMath::Clamp(int32(Box.Max.Y * FMoving::High), 0, FMoving::High - 1);
				for (int32 Y = Y0; Y <= Y1; ++Y)
					for (int32 X = X0; X <= X1; ++X)
					{
						uint16& Cell = To[Y * FMoving::Wide + X];
						const uint8 Top = uint8(Cell & 255);
						if (Top != With) Cell = uint16(With) | (uint16(Top) << 8);
					}
			};
			Fill(Squares[0], S.Before, Id);
			Fill(Squares[1], S.On, Id);
			const double DistWas = FMath::Max(FVector::Dist(M.Was, Was.At), 50.0);
			const double DistNow = FMath::Max(FVector::Dist(M.Was + M.Moved, Now.At), 50.0);
			const double Ratio = DistNow / DistWas;
			const bool bZoom = Ratio > 1.30 || Ratio < 0.75;
			if (Shift.Size() > 0.045 || bZoom)
			{
				const auto MarkDiff = [&](const FBox2D& A, const FBox2D& B)
				{
					if (A.Max.X < 0 || A.Max.Y < 0 || A.Min.X > 1 || A.Min.Y > 1) return;
					const int32 X0 = FMath::Clamp(int32(A.Min.X * FMoving::Wide), 0, FMoving::Wide - 1), X1 = FMath::Clamp(int32(A.Max.X * FMoving::Wide), 0, FMoving::Wide - 1);
					const int32 Y0 = FMath::Clamp(int32(A.Min.Y * FMoving::High), 0, FMoving::High - 1), Y1 = FMath::Clamp(int32(A.Max.Y * FMoving::High), 0, FMoving::High - 1);
					for (int32 Y = Y0; Y <= Y1; ++Y)
						for (int32 X = X0; X <= X1; ++X)
						{
							const FVector2D Pt((X + 0.5) / FMoving::Wide, (Y + 0.5) / FMoving::High);
							if (!B.IsInside(Pt)) Fast[Y * FMoving::Wide + X] = 1;
						}
				};
				MarkDiff(S.Before, S.On);
				if (bZoom || Shift.Size() > 0.14) MarkDiff(S.On, S.Before);
			}
		}
		int32 Covered = 0; for (uint8 F : Fast) Covered += F;
		Out.Trouble += float(Covered) / Fast.Num();
		const auto Pack = [](const TArray<uint16>& From, TArray<uint32>& To) { To.SetNumUninitialized(From.Num() / 2); FMemory::Memcpy(To.GetData(), From.GetData(), From.Num() * sizeof(uint16)); };
		Pack(Squares[0], Out.Grid); Pack(Squares[1], Out.GridNow);
	}

	static bool IsPaceBetween()
	{
		return IModularFeatures::Get().IsModularFeatureAvailable(IWildMovers::FeatureName())
			&& IModularFeatures::Get().GetModularFeature<IWildMovers>(IWildMovers::FeatureName()).IsBetween();
	}

	static void Gather(const UWorld& World, const FEye& Was, const FEye& Now, FMoving& Out)
	{
		Out = FMoving();
		if (!Move || !IModularFeatures::Get().IsModularFeatureAvailable(IWildMovers::FeatureName())) return;
		TArray<FWildMover> All;
		IModularFeatures::Get().GetModularFeature<IWildMovers>(IWildMovers::FeatureName()).Gather(World, Was.At, All);
		SortIn(All, Was, Now, Out);
	}

	class FPicture : public FSceneViewExtensionBase
	{
	public:
		FPicture(const FAutoRegister& Auto) : FSceneViewExtensionBase(Auto) {}

		// ---- Game thread
		static bool HasShaders() { return IsMobilePlatform(GMaxRHIShaderPlatform); }
		static bool CanRender()
		{
			if (!FSlateApplication::IsInitialized()) return true;
			const TSharedPtr<GenericApplication> App = FSlateApplication::Get().GetPlatformApplication();
			return !App.IsValid() || App->IsAllowedToRender();
		}

		void RestoreWorldRendering()
		{
			if (bMade && GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = false;
			bMade = false;
		}

		void OnBackground(bool bInBackground)
		{
			if (bInBackground)
			{
				const bool bWas = bBackgrounded;
				bBackgrounded = true;
				BetweenFrame = 0;
				bRenderActive.store(false, std::memory_order_release);
				if (!bWas) UE_LOG(LogTemp, Display, TEXT("WildPicture: stops, %d made up"), Made);
				if ((bMade || bNarrow) && CanRender()) bForgetAfterDraw = true;
				else Forget();
			}
			else if (bBackgrounded)
			{
				bBackgrounded = false;
				bForgetAfterDraw = false;
				UE_LOG(LogTemp, Display, TEXT("WildPicture: goes on, %d made up"), Made);
			}
		}

		/** Before anything ticks. Never two in a row, so what the game leaves out is always made up for in the next frame. */
		void Plan()
		{
			RestoreWorldRendering();
			const bool bAllowed = HasShaders() && !bBackgrounded && CanRender();
			const bool bWantCapture = bAllowed && (Double || Check || Squeeze);
			const bool bWantAny = bWantCapture || (bAllowed && FarGauge > 0.f);
			bRenderActive.store(bWantCapture, std::memory_order_release);
			if (!bWantAny)
			{
				BetweenFrame = 0;
				bLastDrawn = false;
				if (bHeld) Forget();
				return;
			}
			const UGameViewportClient* Client = GEngine ? GEngine->GameViewport : nullptr;
			const UWorld* World = Client ? Client->GetWorld() : nullptr;
			const bool bCalmPause = FPlatformTime::Seconds() < OscillatePauseUntilSec;
			BetweenFrame = Double && FilmTo.IsEmpty() && !Rest && !bTroubled && !bCalmPause && !BetweenFrame && bLastDrawn && bCaught.load(std::memory_order_acquire) && World && World == ThenWorld && !World->IsPaused() && !Client->bDisableWorldRendering ? 1 : 0;
		}

		void Begin() { RestoreWorldRendering(); bDrawing = true; bPlaced = bNarrow = false; }

		virtual void SetupViewFamily(FSceneViewFamily&) override {}

		virtual void SetupView(FSceneViewFamily& Family, FSceneView& View) override
		{
			UGameViewportClient* Client = GEngine ? GEngine->GameViewport : nullptr;
			if (!bDrawing || !Client || Family.RenderTarget != Client->Viewport || View.bIsSceneCapture) return;
			bDrawing = false; // once per picture
			const bool bAllowed = HasShaders() && !bBackgrounded && CanRender();
			const bool bWantCapture = bAllowed && (Double || Check || Squeeze);
			const bool bWantAny = bWantCapture || (bAllowed && FarGauge > 0.f);
			bRenderActive.store(bWantCapture, std::memory_order_release);
			if (!bWantAny) { bLastDrawn = false; if (bHeld) Forget(); return; }
			UWorld* World = Client->GetWorld();
			if (!World || Client->bDisableWorldRendering) { bLastDrawn = false; return; }
			bHeld = true;
			FEye Now = EyeOf(View);
			if (const APlayerController* PC = World->GetFirstPlayerController())
				if (const APawn* Pawn = PC->GetPawn())
					Now.Car = CarOf(*Pawn);

			// Safety net: if camera distance, FOV, or position oscillates back and forth across consecutive frames, pause made-up frames for 4s.
			const float NowCamDist = Now.Car.bIs ? float(FVector::Dist(Now.At, Now.Car.At.GetLocation())) : 0.f;
			const float NowPaniniD = Now.PaniniD;
			if (bHasPrevFrame && World == ThenWorld && !View.bCameraCut && !World->IsPaused())
			{
				const FVector CamStep = Now.At - PrevCamAt;
				const float DistDelta = (Now.Car.bIs && bPrevHadCar) ? (NowCamDist - PrevCamDist) : 0.f;
				const float FovDelta = View.FOV - PrevFov;
				const bool bDistPingPong = (PrevDistDelta * DistDelta < 0.f) && FMath::Abs(DistDelta) > 25.f && FMath::Abs(PrevDistDelta) > 25.f;
				const bool bFovPingPong = (PrevFovDelta * FovDelta < 0.f) && FMath::Abs(FovDelta) > 0.8f && FMath::Abs(PrevFovDelta) > 0.8f;
				const bool bPosPingPong = PrevCamStep.SizeSquared() > 900.0 && CamStep.SizeSquared() > 900.0 && (PrevCamStep.GetSafeNormal() | CamStep.GetSafeNormal()) < -0.5;
				if (bDistPingPong || bFovPingPong || bPosPingPong)
				{
					OscillateScore += 2;
					if (OscillateScore >= 6)
					{
						OscillatePauseUntilSec = FPlatformTime::Seconds() + 4.0;
						OscillateScore = 0;
						UE_LOG(LogTemp, Warning, TEXT("WildPicture: camera/car oscillation detected (dDist=%.1f dFov=%.2f), pausing made-up pictures for 4s"), DistDelta, FovDelta);
					}
				}
				else
				{
					OscillateScore = FMath::Max(0, OscillateScore - 1);
				}
				PrevCamStep = CamStep;
				PrevDistDelta = DistDelta;
				PrevFovDelta = FovDelta;
			}
			else
			{
				OscillateScore = 0;
				PrevCamStep = FVector::ZeroVector;
				PrevDistDelta = PrevFovDelta = 0.f;
			}
			PrevCamAt = Now.At;
			PrevCamDist = NowCamDist;
			PrevFov = View.FOV;
			bPrevHadCar = Now.Car.bIs;
			bHasPrevFrame = true;

			// A cut, a jump, an abrupt Panini change, a fast car spin (> ~12 deg/frame), or an oscillation pause is always drawn.
			const bool bCarCalm = !(Then.Car.bIs && Now.Car.bIs) || FMath::Abs(Then.Car.At.GetRotation() | Now.Car.At.GetRotation()) > 0.9945;
			const bool bSmall = FVector::Dist(Now.At, Then.At) < Jump
				&& FVector::DotProduct(View.GetViewDirection(), ThenAhead) > 0.985 && FMath::Abs(View.FOV - ThenFov) < 2.f
				&& FMath::Abs(NowPaniniD - ThenPaniniD) < 0.08f && bCarCalm
				&& FPlatformTime::Seconds() >= OscillatePauseUntilSec;
			bool bMake = BetweenFrame && bLastDrawn && bCaught.load(std::memory_order_acquire) && bSmall && !World->IsPaused() && !View.bCameraCut && World == ThenWorld && View.UnscaledViewRect == ThenRect;
			// Too much fast stuff can't be made up, so that is really drawn. The next frames look again, and go back to making them up when it has calmed down.
			if (bMake || (Double && bTroubled && World == ThenWorld))
			{
				Gather(*World, Then, Now, Moving);
				bTroubled = Moving.Trouble > Trouble * (bTroubled ? 0.7f : 1.f);
				if (bTroubled && ++Troubled % 300 == 0) UE_LOG(LogTemp, Display, TEXT("WildPicture: %d times too much was moving"), Troubled);
				bMake &= !bTroubled;
			}
			if (bMake)
			{
				Client->bDisableWorldRendering = true;
				bMade = true;
				Eye = Now;
				Rect = View.UnscaledViewRect;
				bLastDrawn = false;
				if (++Made % 600 == 0) UE_LOG(LogTemp, Display, TEXT("WildPicture: %d pictures drawn, %d made up"), Drawn, Made);
				return;
			}
			++Drawn;
			if (FarGauge > 0.f) Gauge(*World, View);
			if (Squeeze && !Family.GetScreenPercentageInterface())
			{
				// The narrow picture is the whole picture for the renderer, so nothing in there enlarges it a first time.
				const FIntPoint Full = View.UnscaledViewRect.Size();
				Small.Make(FIntPoint(FMath::Max(FMath::RoundToInt(Full.X * SqueezeWide / 800.f) * 8, 64), FMath::Max(FMath::RoundToInt(Full.Y * SqueezeHigh / 800.f) * 8, 64)), AsShared());
				Family.SetScreenPercentageInterface(new FLegacyScreenPercentageDriver(Family, 1.f));
				bNarrow = true;
				Rect = View.UnscaledViewRect;
			}
			FMoving Since;
			const TCHAR* SkipWhy = nullptr;
			bool bPaceNow = false;
			if (Check)
			{
				bPaceNow = IsPaceBetween();
				if (bPaceNow) bSawPace = true;
				if (World != ThenWorld) SkipWhy = TEXT("world");
				else if (View.bCameraCut) SkipWhy = TEXT("cut");
				else if (FVector::Dist(Now.At, Then.At) >= Jump) SkipWhy = TEXT("jump");
				else if (FVector::DotProduct(View.GetViewDirection(), ThenAhead) <= 0.985) SkipWhy = TEXT("turn");
				else if (FMath::Abs(View.FOV - ThenFov) >= 2.f) SkipWhy = TEXT("fov");
				else if (View.UnscaledViewRect != ThenRect) SkipWhy = TEXT("rect");
				else if (World->IsPaused()) SkipWhy = TEXT("paused");
				if (!SkipWhy) Gather(*World, Then, Now, Since);
			}
			bLastDrawn = true;
			Then = Now; ThenAhead = View.GetViewDirection(); ThenFov = View.FOV; ThenPaniniD = NowPaniniD; ThenWorld = World; ThenRect = View.UnscaledViewRect;
			const uint64 Gen = ForgetGen.load(std::memory_order_acquire);
			ENQUEUE_RENDER_COMMAND(WildCar)([Self = StaticCastSharedRef<FPicture>(AsShared()), Car = Now.Car, Since = MoveTemp(Since), bSaw = bSawPace, bPace = bPaceNow, SkipWhy, Gen](FRHICommandListImmediate&)
			{
				Self->NextCar = Car; Self->NextMoving = Since; Self->bNextSawPace = bSaw; Self->bNextBetween = bPace; Self->NextSkipWhy = SkipWhy; Self->NextCaptureGen = Gen;
			});
		}

		void Gauge(const UWorld& World, FSceneView& View)
		{
			// The counters are some pictures late, so the first ten after a switch don't count.
			const int32 Turn = Drawn / 30 % 2, In = Drawn % 30;
			if (In >= 10) { ++GaugeTimes[Turn]; GaugeCalls[Turn] += GNumDrawCallsRHI[0]; GaugeTris[Turn] += GNumPrimitivesDrawnRHI[0]; }
			if (In == 0 && Turn)
			{
				Far.Reset(); FarCount = 0;
				for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
					if (It->GetWorld() == &World && It->IsRegistered() && It->IsVisible() && It->Bounds.SphereRadius < 50000.f && It->Bounds.ComputeSquaredDistanceFromBoxToPoint(View.ViewMatrices.GetViewOrigin()) > FMath::Square(FarGauge * 100.0))
					{
						Far.Add(It->GetPrimitiveSceneId()); ++FarCount;
					}
			}
			if (Turn) View.HiddenPrimitives.Append(Far);
			if (Drawn % 300 == 0 && GaugeTimes[0] && GaugeTimes[1])
				UE_LOG(LogTemp, Display, TEXT("WildFar: with everything %.0f draw calls and %.0f triangles, without what is beyond %.0f m %.0f and %.0f. %d things are that far"),
					double(GaugeCalls[0]) / GaugeTimes[0], double(GaugeTris[0]) / GaugeTimes[0], FarGauge, double(GaugeCalls[1]) / GaugeTimes[1], double(GaugeTris[1]) / GaugeTimes[1], FarCount);
		}

		/** Everybody else, like the signs over the surfers, needs the view at its real size. So it is narrow only while the renderer copies it. */
		virtual void BeginRenderViewFamily(FSceneViewFamily& Family) override
		{
			if (!bNarrow || Swapped || !GEngine->GameViewport || Family.RenderTarget != GEngine->GameViewport->Viewport || Family.Views.IsEmpty()) return;
			Swapped = Family.RenderTarget;
			Family.RenderTarget = &Small;
			const_cast<FIntRect&>(Family.Views[0]->UnscaledViewRect) = FIntRect(FIntPoint::ZeroValue, Small.Size);
		}
		virtual void PostCreateSceneRenderer(const FSceneViewFamily& Family, ISceneRenderer*) override
		{
			if (!Swapped || Family.RenderTarget != &Small || Family.Views.IsEmpty()) return;
			const_cast<FSceneViewFamily&>(Family).RenderTarget = Swapped;
			const_cast<FIntRect&>(Family.Views[0]->UnscaledViewRect) = Rect;
			Swapped = nullptr;
		}

		/** A HUD draws on the same canvas, so the picture goes below it. Rounds have none: their signs are a layer above, and End() calls this. */
		void Below()
		{
			if (!(bMade || bNarrow) || bPlaced || !CanRender() || (bBackgrounded && !bForgetAfterDraw)) return;
			UCanvas* Canvas = FindObject<UCanvas>(GetTransientPackage(), TEXT("CanvasObject"));
			if (!Canvas || !Canvas->Canvas) return;
			Canvas->Canvas->GetSortElement(MAX_int32 / 2).RenderBatchArray.Add(new FItem(StaticCastSharedRef<FPicture>(AsShared()), Eye, Moving, Rect, bNarrow));
			bPlaced = true;
		}

		void End()
		{
			if ((bMade || bNarrow) && !bPlaced && CanRender() && (!bBackgrounded || bForgetAfterDraw))
			{
				Below();
				if (UCanvas* Canvas = FindObject<UCanvas>(GetTransientPackage(), TEXT("CanvasObject")); Canvas && Canvas->Canvas) Canvas->Canvas->Flush_GameThread();
			}
			RestoreWorldRendering();
			bDrawing = bNarrow = false;
			if (bForgetAfterDraw) { bForgetAfterDraw = false; Forget(); }
		}

		void Forget()
		{
			const bool bWasActive = bHeld || bLastDrawn || bCaught.load(std::memory_order_acquire) || Small.Size != FIntPoint::ZeroValue || !Moving.Each.IsEmpty() || !Far.IsEmpty();
			RestoreWorldRendering();
			if (!bWasActive) return;
			bHeld = false;
			ForgetGen.fetch_add(1, std::memory_order_acq_rel);
			bCaught.store(false, std::memory_order_release);
			bLastDrawn = false;
			bTroubled = false;
			bHasPrevFrame = false;
			OscillateScore = 0;
			ThenWorld = nullptr;
			Moving = FMoving();
			Far.Reset();
			Small.Size = FIntPoint::ZeroValue;
			if (IModularFeatures::Get().IsModularFeatureAvailable(IWildMovers::FeatureName()))
				IModularFeatures::Get().GetModularFeature<IWildMovers>(IWildMovers::FeatureName()).Clear();
			ENQUEUE_RENDER_COMMAND(WildForget)([Self = StaticCastSharedRef<FPicture>(AsShared())](FRHICommandListImmediate&)
			{
				Self->Last = FLast();
				Self->NextMoving = FMoving();
				Self->RealDots.Empty();
				Self->Small.Clear_RenderThread();
				Self->bCaught.store(false, std::memory_order_release);
			});
		}

		// ---- Render thread
		bool Mine(const FSceneView& View) const { return bRenderActive.load(std::memory_order_acquire) && View.Family && View.Family->bIsMainViewFamily && !View.bIsSceneCapture; }

		virtual void PrePostProcessPassMobile_RenderThread(FRDGBuilder& GraphBuilder, const FSceneView& View, const FMobilePostProcessingInputs& Inputs) override
		{
			NewDepth = nullptr;
			if (!Mine(View)) return;
			// The iPhone writes its depth as a second color anyway. Other computers have the real one.
			// Never extract a memoryless (tile-only) texture: reading it in a later pass faults on Apple Silicon Metal.
			FRDGTextureRef Candidate = MobileRequiresSceneDepthAux(View.GetShaderPlatform()) ? (*Inputs.SceneTextures)->SceneDepthAuxTexture : (*Inputs.SceneTextures)->SceneDepthTexture;
			if (Candidate && !EnumHasAnyFlags(Candidate->Desc.Flags, TexCreate_Memoryless)) NewDepth = Candidate;
		}

		virtual void SubscribeToPostProcessingPass(EPostProcessingPass Pass, const FSceneView& View, FPostProcessingPassDelegateArray& Calls, bool bOn) override
		{
			if (!Mine(View) || View.Family->RenderTarget == &Small) return; // the narrow one is caught below, without a copy
			const EPostProcessingPass After = View.AntiAliasingMethod == AAM_FXAA ? EPostProcessingPass::FXAA : EPostProcessingPass::Tonemap;
			if (Pass == After && bOn) Calls.Add(FPostProcessingPassDelegate::CreateSP(this, &FPicture::Catch));
		}

		virtual void PostRenderViewFamily_RenderThread(FRDGBuilder& GraphBuilder, FSceneViewFamily& Family) override
		{
			if (Family.RenderTarget != &Small || Family.Views.IsEmpty() || !NewDepth || !Small.Pooled || !bRenderActive.load(std::memory_order_acquire)) { NewDepth = nullptr; return; }
			if (NextCaptureGen != ForgetGen.load(std::memory_order_acquire)) { NewDepth = nullptr; return; }
			Last.Eye = EyeOf(*Family.Views[0]);
			Last.Eye.Car = NextCar;
			Last.ColorRect = Last.DepthRect = FIntRect(FIntPoint::ZeroValue, Small.Pooled->GetDesc().Extent);
			Last.Color = Small.Pooled;
			GraphBuilder.QueueTextureExtraction(NewDepth, &Last.Depth);
			NewDepth = nullptr;
			bCaught.store(true, std::memory_order_release);
		}

		FScreenPassTexture Catch(FRDGBuilder& GraphBuilder, const FSceneView& View, const FPostProcessMaterialInputs& Inputs)
		{
			const FScreenPassTextureSlice Slice = Inputs.GetInput(EPostProcessMaterialInput::SceneColor);
			FRDGTextureRef Color = Slice.TextureSRV->Desc.Texture;
			if (!NewDepth || !bRenderActive.load(std::memory_order_acquire) || NextCaptureGen != ForgetGen.load(std::memory_order_acquire))
			{
				NewDepth = nullptr;
				return Inputs.ReturnUntouchedSceneColorForPostProcessing(GraphBuilder);
			}
			FEye Now = EyeOf(View);
			Now.Car = NextCar;
			if (!FilmTo.IsEmpty())
			{
				++Count;
				const bool bWant = bNextSawPace ? bNextBetween : (Count % 2 == 0);
				if (bWant && Last.Is() && !NextSkipWhy) Compare(GraphBuilder, Color, Slice.ViewRect, Now);
				else
				{
					if (bWant && Last.Is() && NextSkipWhy) UE_LOG(LogTemp, Display, TEXT("WildSkip %05d %s"), Count, NextSkipWhy);
					AddReadbackTexturePass(GraphBuilder, RDG_EVENT_NAME("WildFilm"), Color, [Self = StaticCastSharedRef<FPicture>(AsShared()), Color, Where = Slice.ViewRect, Number = Count](FRHICommandListImmediate& RHICmdList)
					{
						RHICmdList.ReadSurfaceData(Color->GetRHI(), Where, Self->RealDots, FReadSurfaceDataFlags(RCM_UNorm));
						SaveFilm(Self->RealDots, Where.Size(), Number, TEXT("real"));
					});
				}
			}
			else if (Check > 0 && Last.Is() && ++Count % Check == 0) Compare(GraphBuilder, Color, Slice.ViewRect, Now);
			Last.Eye = Now;
			// Depth always sits in the primary render rect (View.ViewRect, carried on Velocity), whereas Color can be full-res after TAA.
			const FIntRect VelRect = Inputs.GetInput(EPostProcessMaterialInput::Velocity).ViewRect;
			Last.ColorRect = Slice.ViewRect;
			Last.DepthRect = !VelRect.IsEmpty() ? VelRect : Slice.ViewRect;
			GraphBuilder.QueueTextureExtraction(Color, &Last.Color);
			GraphBuilder.QueueTextureExtraction(NewDepth, &Last.Depth);
			bCaught.store(true, std::memory_order_release);
			NewDepth = nullptr;
			return Inputs.ReturnUntouchedSceneColorForPostProcessing(GraphBuilder);
		}

		static void SaveFilm(TArray<FColor>& Dots, FIntPoint Size, int32 Number, const TCHAR* Kind)
		{
			for (FColor& C : Dots) C.A = 255;
			FImageUtils::SaveImageByExtension(*(FilmTo / FString::Printf(TEXT("%05d-%s.jpg"), Number, Kind)), FImageView(Dots.GetData(), Size.X, Size.Y), 92);
		}

		void Compare(FRDGBuilder& GraphBuilder, FRDGTextureRef Real, const FIntRect& Where, const FEye& Now)
		{
			const FIntRect Whole(FIntPoint::ZeroValue, Where.Size());
			FRDGTextureRef Made2 = GraphBuilder.CreateTexture(FRDGTextureDesc::Create2D(Where.Size(), PF_B8G8R8A8, FClearValueBinding::Black, TexCreate_RenderTargetable | TexCreate_ShaderResource), TEXT("WildMade"));
			AddBetween(GraphBuilder, Last, Now, NextMoving, Made2, Whole, /*bApplyPanini=*/false);
			const int32 Number = Count;
			const float Trouble2 = NextMoving.Trouble;
			const TSharedRef<FPicture, ESPMode::ThreadSafe> Self = StaticCastSharedRef<FPicture>(AsShared());
			AddReadbackTexturePass(GraphBuilder, RDG_EVENT_NAME("WildReal"), Real, [Self, Real, Where](FRHICommandListImmediate& RHICmdList)
			{
				RHICmdList.ReadSurfaceData(Real->GetRHI(), Where, Self->RealDots, FReadSurfaceDataFlags(RCM_UNorm));
			});
			AddReadbackTexturePass(GraphBuilder, RDG_EVENT_NAME("WildMade"), Made2, [Self, Made2, Whole, Number, Trouble2](FRHICommandListImmediate& RHICmdList)
			{
				TArray<FColor> Dots;
				RHICmdList.ReadSurfaceData(Made2->GetRHI(), Whole, Dots, FReadSurfaceDataFlags(RCM_UNorm));
				if (Dots.Num() != Self->RealDots.Num() || Dots.IsEmpty()) return;
				if (FarGauge > 0.f)
				{
					int32 Away = 0; for (const FColor& C : Dots) Away += C.R > 128;
					UE_LOG(LogTemp, Display, TEXT("WildFar: %.1f %% of the picture is beyond %.0f m"), 100.0 * Away / Dots.Num(), FarGauge);
					return;
				}
				if (!FilmTo.IsEmpty())
				{
					SaveFilm(Dots, Whole.Size(), Number, TEXT("made"));
					UE_LOG(LogTemp, Display, TEXT("WildTrouble %05d %.3f"), Number, Trouble2);
					SaveFilm(Self->RealDots, Whole.Size(), Number, TEXT("real"));
					return;
				}
				double Sum = 0; int32 Bad = 0;
				for (int32 i = 0; i < Dots.Num(); ++i)
				{
					const int32 R = Dots[i].R - Self->RealDots[i].R, G = Dots[i].G - Self->RealDots[i].G, B = Dots[i].B - Self->RealDots[i].B;
					Sum += R * R + G * G + B * B;
					Bad += FMath::Max3(FMath::Abs(R), FMath::Abs(G), FMath::Abs(B)) > 32;
					Dots[i].A = Self->RealDots[i].A = 255;
				}
				const double Psnr = 10.0 * FMath::LogX(10.0, 255.0 * 255.0 / FMath::Max(Sum / (Dots.Num() * 3.0), 1e-9));
				UE_LOG(LogTemp, Display, TEXT("WildCheck %05d: %.2f dB, %.2f %% of the dots are clearly wrong"), Number, Psnr, 100.0 * Bad / Dots.Num());
				const FString To = FPaths::ProjectSavedDir() / TEXT("WildCheck") / FString::Printf(TEXT("%05d"), Number);
				FImageUtils::SaveImageByExtension(*(To + TEXT("-made.png")), FImageView(Dots.GetData(), Whole.Width(), Whole.Height()));
				FImageUtils::SaveImageByExtension(*(To + TEXT("-real.png")), FImageView(Self->RealDots.GetData(), Whole.Width(), Whole.Height()));
			});
		}

		void Paint(FCanvasRenderContext& Context, const FEye& Now, const FMoving& Moves, const FIntRect& Where, bool bStretch)
		{
			if (bStretch) { if (Small.Pooled) AddStretch(Context.GraphBuilder, Small.Pooled, Context.GetRenderTarget(), Where); }
			else if (Last.Is()) AddBetween(Context.GraphBuilder, Last, Now, Moves, Context.GetRenderTarget(), Where);
		}

	private:
		struct FItem : FCanvasBaseRenderItem
		{
			FItem(TSharedRef<FPicture> InOwner, const FEye& InEye, const FMoving& InMoving, const FIntRect& InRect, bool bInStretch) : Owner(InOwner), Eye(InEye), Moving(InMoving), Rect(InRect), bStretch(bInStretch) {}
			virtual bool Render_RenderThread(FCanvasRenderContext& Context, FMeshPassProcessorRenderState&, const FCanvas*) override { Owner->Paint(Context, Eye, Moving, Rect, bStretch); return true; }
			virtual bool Render_GameThread(const FCanvas*, FCanvasRenderThreadScope& Scope) override
			{
				Scope.EnqueueRenderCommand([O = Owner, E = Eye, M = Moving, R = Rect, S = bStretch](FCanvasRenderContext& Context) { O->Paint(Context, E, M, R, S); });
				return true;
			}
			TSharedRef<FPicture> Owner;
			FEye Eye;
			FMoving Moving;
			FIntRect Rect;
			bool bStretch;
		};

		int32 Troubled = 0, OscillateScore = 0;
		bool bTroubled = false, bDrawing = false, bMade = false, bPlaced = false, bNarrow = false, bLastDrawn = false, bHeld = false, bSawPace = false, bBackgrounded = false, bForgetAfterDraw = false, bHasPrevFrame = false, bPrevHadCar = false;
		FEye Eye, Then;
		FMoving Moving;
		FVector ThenAhead = FVector::ZeroVector, PrevCamAt = FVector::ZeroVector, PrevCamStep = FVector::ZeroVector;
		float ThenFov = 0.f, ThenPaniniD = 0.f, PrevCamDist = 0.f, PrevFov = 0.f, PrevDistDelta = 0.f, PrevFovDelta = 0.f;
		double OscillatePauseUntilSec = 0.0;
		TWeakObjectPtr<UWorld> ThenWorld;
		FIntRect Rect, ThenRect;
		std::atomic<bool> bCaught { false };
		std::atomic<bool> bRenderActive { false };
		std::atomic<uint64> ForgetGen { 1 };

		TSet<FPrimitiveComponentId> Far;
		int32 FarCount = 0, GaugeTimes[2] = { 0, 0 };
		int64 GaugeCalls[2] = { 0, 0 }, GaugeTris[2] = { 0, 0 };

		const FRenderTarget* Swapped = nullptr;
		FSmallTarget Small;

		FLast Last;
		FCar NextCar;
		FMoving NextMoving;
		uint64 NextCaptureGen = 0;
		bool bNextSawPace = false, bNextBetween = false;
		const TCHAR* NextSkipWhy = nullptr;
		FRDGTextureRef NewDepth = nullptr;
		int32 Count = 0;
		TArray<FColor> RealDots;
	};

	static TSharedPtr<FPicture, ESPMode::ThreadSafe> Picture;
}

class FWildPictureModule : public IModuleInterface
{
	virtual void StartupModule() override
	{
		AddShaderSourceDirectoryMapping(TEXT("/Plugin/WildPicture"), FPaths::Combine(IPluginManager::Get().FindPlugin(TEXT("WildPicture"))->GetBaseDir(), TEXT("Shaders")));
		FCoreDelegates::GetOnPostEngineInit().AddLambda([]
		{
			WildSharp::Start();
			if (!GEngine || !GEngine->GameViewport) return; // the game only, not the editor or the cooker
			using namespace Wild;
			if (FParse::Value(FCommandLine::Get(), TEXT("WildFilm="), FilmTo)) Check = 1;
			Picture = FSceneViewExtensions::NewExtension<FPicture>();
			const auto OnGT = [](TFunction<void()> Fn)
			{
				if (IsInGameThread()) Fn();
				else AsyncTask(ENamedThreads::GameThread, MoveTemp(Fn));
			};
			FCoreDelegates::OnBeginFrame.AddLambda([] { if (Picture) Picture->Plan(); });
			GEngine->GameViewport->OnBeginDraw().AddLambda([] { if (Picture) Picture->Begin(); });
			GEngine->GameViewport->OnEndDraw().AddLambda([] { if (Picture) Picture->End(); });
			AHUD::OnHUDPostRender.AddLambda([](AHUD*, UCanvas*) { if (Picture) Picture->Below(); });
			FCoreUObjectDelegates::PreLoadMap.AddLambda([OnGT](const FString&) { OnGT([] { if (Picture) Picture->Forget(); }); });
			FCoreDelegates::ApplicationWillDeactivateDelegate.AddLambda([OnGT] { OnGT([] { if (Picture) Picture->OnBackground(true); }); });
			FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([OnGT] { OnGT([] { if (Picture) Picture->OnBackground(true); }); });
			FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([OnGT] { OnGT([] { if (Picture) Picture->OnBackground(false); }); });
			FCoreDelegates::ApplicationShouldUnloadResourcesDelegate.AddLambda([OnGT] { OnGT([] { if (Picture) Picture->Forget(); }); });
			FCoreDelegates::GetMemoryTrimDelegate().AddLambda([OnGT] { OnGT([] { if (Picture) Picture->Forget(); }); });
		});
		FCoreDelegates::OnEnginePreExit.AddLambda([]
		{
			WildSharp::Stop();
			if (Wild::Picture) Wild::Picture->RestoreWorldRendering();
			Wild::Picture.Reset();
		});
	}
};
IMPLEMENT_MODULE(FWildPictureModule, WildPicture)
