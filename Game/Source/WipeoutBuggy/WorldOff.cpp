#include "WorldOff.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "TuneMenu.h"

#if !defined(WB_HARNESS)
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/Canvas.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "SceneView.h"
#include "SignKit.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"
#endif

namespace WorldOffLocal
{
	static constexpr int32 WhoCount = int32(FWorldOff::EWho::Count);
	/** Opaque full-screen menus (Title, Maps, Garage, non-Picture Settings, Book): always disable world rendering. */
	static bool WantsOpaque[WhoCount] = {};
	/** Translucent overlays (Pause, Chest, Result, Race Pause, Race Finish): disable world behind a captured still when bStill is on. */
	static bool WantsCover[WhoCount] = {};
	static bool WantsSoft[WhoCount] = {};

	static bool bDrawnWithout = false;
	static bool bHas = false;
	static bool bSoftNow = false;
	static bool bLowResNow = false;
	static double MovesUntil = 0.0;
	static TWeakObjectPtr<UGameViewportClient> OfView;
	static TWeakObjectPtr<APlayerController> CoverOwner;
	static bool bCliParsed = false;
	static bool bCliNoStill = false;
	static bool bCliNoSoft = false;
	static bool bCliNoRest = false;

	static void ParseCliOnce()
	{
		if (bCliParsed) return;
		bCliParsed = true;
		const TCHAR* Cmd = FCommandLine::Get();
		bCliNoStill = FParse::Param(Cmd, TEXT("NoStillWorld"));
		bCliNoSoft = FParse::Param(Cmd, TEXT("NoSoftBackdrops"));
		bCliNoRest = FParse::Param(Cmd, TEXT("NoMenuRest"));
		if (bCliNoStill) FWorldOff::bStill = false;
		if (bCliNoSoft) FWorldOff::bSoftBackdrops = false;
		if (bCliNoRest) FWorldOff::RestPictures = 0;
	}

	static bool AnyOpaque()
	{
		for (const bool b : WantsOpaque) if (b) return true;
		return false;
	}

	static bool AnyCover()
	{
		for (const bool b : WantsCover) if (b) return true;
		return false;
	}

	static bool AnySoftCover()
	{
		for (int32 i = 0; i < WhoCount; ++i) if (WantsCover[i] && WantsSoft[i]) return true;
		return false;
	}

	static bool AnyEffective()
	{
		ParseCliOnce();
		return AnyOpaque() || (FWorldOff::bStill && AnyCover() && bHas);
	}

	static UGameViewportClient* ViewportOf(UWorld* World)
	{
		if (World) if (UGameViewportClient* V = World->GetGameViewport()) return V;
		if (GEngine && GEngine->GameViewport) return GEngine->GameViewport;
		return OfView.Get();
	}

#if !defined(WB_HARNESS)
	static TStrongObjectPtr<UTextureRenderTarget2D> StillPicture;
	static FSlateBrush StillBrush;
	static FDelegateHandle DrawBegins;
	static FIntPoint CapturedViewport = FIntPoint::ZeroValue;

	struct FSmallBackdrop
	{
		TStrongObjectPtr<UTextureRenderTarget2D> Picture;
		FSlateBrush Brush;
	};
	static TMap<FString, TSharedPtr<FSmallBackdrop>> SoftCache;

	/** Lies under every menu, HUD sign, and touch control. Draws only on frames where world rendering is off. */
	class SStill : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SStill) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) { SetCanTick(false); SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			if (!bDrawnWithout || !bHas || !StillPicture || AnyOpaque()) return Layer;
			const FVector2f Size(Geo.GetLocalSize());
			if (!bSoftNow)
			{
				FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(Size, FSlateLayoutTransform()), &StillBrush, ESlateDrawEffect::IgnoreTextureAlpha, FLinearColor::White);
				return Layer + 1;
			}
			// Out of focus: layer the captured still a few times with subtle bilinear offsets so it reads as frosted glass.
			const float By = Size.X / FMath::Max(StillBrush.ImageSize.X, 1.f) * .8f;
			static const FVector2f Beside[5] = { { 0.f, 0.f }, { 1.f, .4f }, { -.4f, 1.f }, { -1.f, -.4f }, { .4f, -1.f } };
			for (int32 i = 0; i < 5; ++i)
				FSlateDrawElement::MakeBox(Out, Layer + i, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(Beside[i] * By)), &StillBrush, ESlateDrawEffect::IgnoreTextureAlpha, FLinearColor(1.f, 1.f, 1.f, 1.f / float(i + 1)));
			return Layer + 5;
		}
	};
	static TSharedPtr<SStill> StillSign;

	static void Follow(UGameViewportClient* V)
	{
		if (!V) return;
		if (OfView.Get() == V) return;
		if (UGameViewportClient* Old = OfView.Get())
		{
			if (DrawBegins.IsValid()) Old->OnBeginDraw().Remove(DrawBegins);
			if (StillSign) Old->RemoveViewportWidgetContent(StillSign.ToSharedRef());
		}
		DrawBegins.Reset();
		OfView = V;
		// Runs after WildPicture::Begin() so an external world-off request is never clobbered at a 120 Hz frame boundary.
		DrawBegins = V->OnBeginDraw().AddLambda([]
		{
			UGameViewportClient* Cur = OfView.Get();
			if (!Cur) return;
			if (AnyEffective()) Cur->bDisableWorldRendering = true;
			bDrawnWithout = Cur->bDisableWorldRendering;
		});
		if (!StillSign) StillSign = SNew(SStill);
		V->AddViewportWidgetContent(StillSign.ToSharedRef(), -100);
	}

	/**
	 * Captures what the player sees right now, without UI signs. Uses the player camera's exact view and
	 * projection FOV so the still aligns pixel-for-pixel with the live 3D frame.
	 * Sharp captures (Pause, Race Pause, Victory, Race Finish, Runaway Chest) keep full viewport sharpness;
	 * soft captures (Chest, Loss/Endless Result) use 1/4 resolution for cheap frosted blur.
	 */
	static bool Take(APlayerController* Who, bool bSoft)
	{
		UWorld* World = Who ? Who->GetWorld() : nullptr;
		ULocalPlayer* Local = Who ? Who->GetLocalPlayer() : nullptr;
		if (!World || !Local || !Local->ViewportClient || !Local->ViewportClient->Viewport || !Who->PlayerCameraManager) return false;
		FViewport* View = Local->ViewportClient->Viewport;
		FSceneViewProjectionData Lens;
		if (!Local->GetProjectionData(View, Lens)) return false;
		const FIntPoint Full = View->GetSizeXY();
		if (Full.X < 64 || Full.Y < 32) return false;
		FIntPoint Size;
		if (bSoft)
		{
			Size = FIntPoint(FMath::Max(Full.X / 4, 64), FMath::Max(Full.Y / 4, 32));
		}
		else
		{
			const int32 LongSide = FMath::Max(Full.X, Full.Y);
			const float Scale = LongSide > 2048 ? (2048.f / float(LongSide)) : 1.f;
			Size = FIntPoint(FMath::Max(FMath::RoundToInt(Full.X * Scale), 64), FMath::Max(FMath::RoundToInt(Full.Y * Scale), 32));
		}
		if (!StillPicture || StillPicture->SizeX != Size.X || StillPicture->SizeY != Size.Y)
		{
			StillPicture.Reset(NewObject<UTextureRenderTarget2D>());
			StillPicture->RenderTargetFormat = RTF_RGBA8_SRGB;
			StillPicture->Filter = TF_Bilinear;
			StillPicture->ClearColor = FLinearColor::Black;
			StillPicture->InitAutoFormat(Size.X, Size.Y);
			StillPicture->UpdateResourceImmediate(true);
			StillBrush.SetResourceObject(StillPicture.Get());
			StillBrush.ImageSize = FVector2f(float(Size.X), float(Size.Y));
			StillBrush.DrawAs = ESlateBrushDrawType::Image;
		}
		USceneCaptureComponent2D* Eye = NewObject<USceneCaptureComponent2D>(Who);
		Eye->bCaptureEveryFrame = false;
		Eye->bCaptureOnMovement = false;
		Eye->bAlwaysPersistRenderingState = false;
		Eye->CaptureSource = SCS_FinalColorLDR;
		Eye->TextureTarget = StillPicture.Get();
		Eye->SetCameraView(Who->PlayerCameraManager->GetCameraCacheView());
		Eye->FOVAngle = 2.f * FMath::RadiansToDegrees(FMath::Atan(1.0 / FMath::Max(Lens.ProjectionMatrix.M[0][0], 0.01)));
		Eye->ShowFlags.SetMotionBlur(false);
		Eye->RegisterComponentWithWorld(World);
		Eye->CaptureScene();
		Eye->DestroyComponent();
		CapturedViewport = Full;
		bSoftNow = bSoft;
		bLowResNow = bSoft;
		return true;
	}

	static struct FExitCleanup
	{
		FExitCleanup()
		{
			FCoreDelegates::OnPreExit.AddLambda([]
			{
				FWorldOff::Reset();
				StillPicture.Reset();
				SoftCache.Reset();
			});
		}
	} ExitCleanupInstance;
#else
	static void Follow(UGameViewportClient* V)
	{
		if (V) OfView = V;
	}

	static bool Take(APlayerController*, bool bSoft)
	{
		bSoftNow = bSoft;
		bLowResNow = bSoft;
		return true;
	}
#endif

	static void Apply(UGameViewportClient* V)
	{
		if (!V) return;
		Follow(V);
		const bool bWantOff = AnyEffective();
		if (V->bDisableWorldRendering != bWantOff)
		{
			V->bDisableWorldRendering = bWantOff;
			if (!bWantOff) bDrawnWithout = false;
			FPhoneHeat::Wake();
		}
		else if (bWantOff)
		{
			// Ensure WildPicture rests immediately when switching directly between opaque and still modes.
			FPhoneHeat::SyncBetween();
		}
	}

	static FTunePageMaker Page(TEXT("Menus on a phone"), 13, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Still picture behind pause, chests and results"), "WorldOffStill",
			[] { return FWorldOff::bStill; },
			[](bool b) { FWorldOff::bStill = b; FWorldOff::Sync(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Pre-blur menu wallpapers once"), "WorldOffSoftBg",
			[] { return FWorldOff::bSoftBackdrops; },
			[](bool b) { FWorldOff::bSoftBackdrops = b; })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("Resting menu pace (0 = unchanged)"), TEXT("fps"), "WorldOffRestFps", 5, 0, 60, 0,
			[] { return double(FWorldOff::RestPictures); },
			[](double V) { FWorldOff::RestPictures = FMath::Clamp(FMath::RoundToInt(V), 0, 60); FPhoneHeat::Wake(); })
			.Starts(10.0).EveryCar();
		P.Action(TEXT("Status right now"), nullptr, [] { return FWorldOff::Summary(); });
	}, [](UWorld*) { return FWorldOff::Enabled(); });
}

bool FWorldOff::Enabled()
{
	WorldOffLocal::ParseCliOnce();
	return FPhoneHeat::On() || Fingers::Has();
}

void FWorldOff::Want(UWorld* World, EWho Who, bool bOff)
{
	using namespace WorldOffLocal;
	ParseCliOnce();
	const int32 Idx = int32(Who);
	WantsOpaque[Idx] = bOff;
	if (bOff)
	{
		WantsCover[Idx] = false;
		WantsSoft[Idx] = false;
	}
	if (!AnyCover()) { bHas = false; bSoftNow = false; bLowResNow = false; }
	Apply(ViewportOf(World));
}

void FWorldOff::Cover(APlayerController* Who, EWho As, bool bOff, bool bSoft)
{
	using namespace WorldOffLocal;
	ParseCliOnce();
	const int32 Idx = int32(As);
	UWorld* World = Who ? Who->GetWorld() : nullptr;
	UGameViewportClient* V = ViewportOf(World);
	if (!bOff)
	{
		// A page that covered everything may close straight into the round. Without this, the world would stay off, and the round black.
		WantsOpaque[Idx] = false;
		WantsCover[Idx] = false;
		WantsSoft[Idx] = false;
		if (!AnyCover())
		{
			bHas = false;
			bSoftNow = false;
			bLowResNow = false;
			CoverOwner.Reset();
		}
		else
		{
			bSoftNow = AnySoftCover();
		}
		Apply(V);
		return;
	}

	WantsOpaque[Idx] = false;
	WantsCover[Idx] = true;
	WantsSoft[Idx] = bSoft;
	if (Who) CoverOwner = Who;

	if (!bStill)
	{
		bHas = false;
		Apply(V);
		return;
	}

	const bool bWantSoft = AnySoftCover();
#if !defined(WB_HARNESS)
	const bool bSizeChanged = V && V->Viewport && CapturedViewport != FIntPoint::ZeroValue && V->Viewport->GetSizeXY() != CapturedViewport;
#else
	const bool bSizeChanged = false;
#endif
	// Capture once when entering cover, or re-capture if transitioning from a low-res soft still to a sharp one (or viewport resized).
	if (!bHas || (bLowResNow && !bWantSoft) || bSizeChanged)
	{
		if (V && V->bDisableWorldRendering && !AnyOpaque())
		{
			// Ensure world rendering isn't blocked if a previous frame toggled it before capture.
		}
		bHas = Take(Who, bWantSoft);
	}
	else
	{
		bSoftNow = bWantSoft;
	}
	Apply(V);
}

void FWorldOff::Sync(UWorld* World)
{
	using namespace WorldOffLocal;
	ParseCliOnce();
	if (bStill && AnyCover() && !bHas && CoverOwner.IsValid())
	{
		bHas = Take(CoverOwner.Get(), AnySoftCover());
	}
	else if (!bStill)
	{
		bHas = false;
	}
	Apply(ViewportOf(World));
}

bool FWorldOff::Is() { return WorldOffLocal::AnyEffective(); }
bool FWorldOff::HasStill() { return WorldOffLocal::bHas && FWorldOff::bStill && WorldOffLocal::AnyCover() && !WorldOffLocal::AnyOpaque(); }
bool FWorldOff::IsSoft() { return HasStill() && WorldOffLocal::bSoftNow; }
bool FWorldOff::SoftBackdropsOn() { WorldOffLocal::ParseCliOnce(); return Enabled() && bSoftBackdrops; }

void FWorldOff::Reset()
{
	using namespace WorldOffLocal;
	for (int32 i = 0; i < WhoCount; ++i)
	{
		WantsOpaque[i] = false;
		WantsCover[i] = false;
		WantsSoft[i] = false;
	}
	CoverOwner.Reset();
	if (UGameViewportClient* V = OfView.Get())
	{
		V->bDisableWorldRendering = false;
#if !defined(WB_HARNESS)
		if (DrawBegins.IsValid()) V->OnBeginDraw().Remove(DrawBegins);
		if (StillSign) V->RemoveViewportWidgetContent(StillSign.ToSharedRef());
#endif
	}
#if !defined(WB_HARNESS)
	DrawBegins.Reset();
	StillSign.Reset();
	CapturedViewport = FIntPoint::ZeroValue;
#endif
	OfView.Reset();
	bHas = false;
	bDrawnWithout = false;
	bSoftNow = false;
	bLowResNow = false;
}

const FSlateBrush* FWorldOff::Soft(UWorld* World, const FString& Name)
{
#if defined(WB_HARNESS)
	(void)World;
	(void)Name;
	return nullptr;
#else
	using namespace WorldOffLocal;
	if (!SoftBackdropsOn()) return nullptr;
	if (const TSharedPtr<FSmallBackdrop>* Has = SoftCache.Find(Name)) return &(*Has)->Brush;
	const FSlateBrush* From = Sign::Picture(Name);
	UTexture2D* Sharp = From ? Cast<UTexture2D>(From->GetResourceObject()) : nullptr;
	if (!World || !Sharp || !Sharp->GetResource() || Sharp->HasPendingInitOrStreaming()) return nullptr;
	const FVector2f Full = Sign::PictureSize(Name), Start = Sign::PictureStart(Name);
	const FVector2D Part(1.0 - double(Start.X), 1.0 - double(Start.Y));
	const TSharedPtr<FSmallBackdrop> New = MakeShared<FSmallBackdrop>();
	const int32 W = 320;
	const int32 H = FMath::Clamp(FMath::RoundToInt(float(W) * Full.Y / FMath::Max(Full.X, 1.f)), 32, 640);
	New->Picture.Reset(NewObject<UTextureRenderTarget2D>());
	New->Picture->RenderTargetFormat = RTF_RGBA8_SRGB;
	New->Picture->Filter = TF_Bilinear;
	New->Picture->ClearColor = FLinearColor::Black;
	New->Picture->InitAutoFormat(W, H);
	New->Picture->UpdateResourceImmediate(true);
	UCanvas* Canvas = nullptr;
	FVector2D Size;
	FDrawToRenderTargetContext Context;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(World, New->Picture.Get(), Canvas, Size, Context);
	if (Canvas)
	{
		for (int32 i = 0; i < 25; ++i)
		{
			const FVector2D Beside(double((i * 7) % 25 % 5 - 2) * 1.5, double((i * 7) % 25 / 5 - 2) * 1.5);
			Canvas->K2_DrawTexture(Sharp, Beside - FVector2D(4.0, 4.0), Size + FVector2D(8.0, 8.0), FVector2D(double(Start.X), double(Start.Y)), Part, FLinearColor(1.f, 1.f, 1.f, 1.f / float(i + 1)), BLEND_Translucent);
		}
	}
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(World, Context);
	New->Brush.SetResourceObject(New->Picture.Get());
	New->Brush.ImageSize = Full;
	New->Brush.DrawAs = ESlateBrushDrawType::Image;
	SoftCache.Add(Name, New);
	return &New->Brush;
#endif
}

void FWorldOff::Busy(double Seconds)
{
	using namespace WorldOffLocal;
	const double Now = FPlatformTime::Seconds();
	const bool bSlept = Now > MovesUntil;
	MovesUntil = FMath::Max(MovesUntil, Now + Seconds);
	if (bSlept) FPhoneHeat::Wake();
}

int32 FWorldOff::Pictures()
{
	using namespace WorldOffLocal;
	ParseCliOnce();
	return RestPictures > 0 && AnyEffective() && FWorldOff::Enabled() && FPlatformTime::Seconds() > MovesUntil ? FMath::Max(RestPictures, 1) : 0;
}

FString FWorldOff::Summary()
{
	using namespace WorldOffLocal;
	if (!AnyEffective()) return TEXT("world=live");
	const TCHAR* Kind = AnyOpaque() ? TEXT("opaque") : (bSoftNow ? TEXT("still-soft") : TEXT("still-sharp"));
	const int32 Pace = Pictures();
	return FString::Printf(TEXT("world=off (%s%s%s, rest=%d)"),
		Kind,
		(WantsOpaque[0] || WantsCover[0]) ? TEXT(" Menus") : TEXT(""),
		(WantsOpaque[1] || WantsCover[1]) ? TEXT(" Race") : TEXT(""),
		Pace);
}
