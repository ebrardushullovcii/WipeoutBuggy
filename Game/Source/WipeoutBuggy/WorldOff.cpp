#include "WorldOff.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceScreens.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TuneMenu.h"
#include "TunePanel.h"

#if !defined(WB_HARNESS)
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/Canvas.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Framework/Application/SlateApplication.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "SceneView.h"
#include "SignKit.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"
#endif

namespace WorldOffLocal
{
	struct FVerdict
	{
		FWorldOff::EMode Mode = FWorldOff::EMode::Live;
		APlayerController* Owner = nullptr;
	};

	/** Seconds after race finish before the result sign settles and stops needing the live finish coast. */
	static constexpr float RaceResultSettledAge = 2.3f;

	static FWorldOff::EMode ActiveMode = FWorldOff::EMode::Live;
	static bool bAppliedOff = false;
	static bool bDrawnWithout = false;
	static bool bHas = false;
	static bool bSoftNow = false;
	static bool bLowResNow = false;
	static bool bBackgrounded = false;
	static double MovesUntil = 0.0;
	static TWeakObjectPtr<UGameViewportClient> OfView;
	static TWeakObjectPtr<UWorld> LastWorld;
	static bool bCliParsed = false;

	static void ParseCliOnce()
	{
		if (bCliParsed) return;
		bCliParsed = true;
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoStillWorld"))) FWorldOff::bStill = false;
		if (FParse::Param(Cmd, TEXT("NoSoftBackdrops"))) FWorldOff::bSoftBackdrops = false;
		if (FParse::Param(Cmd, TEXT("NoMenuRest"))) FWorldOff::RestPictures = 0;
	}

	static UGameViewportClient* ViewportOf(UWorld* World)
	{
		if (World) if (UGameViewportClient* V = World->GetGameViewport()) return V;
		if (GEngine && GEngine->GameViewport) return GEngine->GameViewport;
		return OfView.Get();
	}

	static UWorld* ResolveWorld(UWorld* Given)
	{
		if (Given) return Given;
		if (UGameViewportClient* V = ViewportOf(nullptr)) if (UWorld* W = V->GetWorld()) return W;
		return LastWorld.Get();
	}

	static FVerdict Evaluate(UWorld* World)
	{
		ParseCliOnce();
		if (!World || World->bIsTearingDown) return {};
		if (const UGameInstance* GI = World->GetGameInstance())
		{
			if (const UTunePanel* Panel = GI->GetSubsystem<UTunePanel>(); Panel && Panel->IsOpen())
			{
				// Whoever has F1 open wants to see live changes.
				return {};
			}
		}

		APlayerController* PC = World->GetFirstPlayerController();

		// ---- Defense round menus, pause, chests, and results
		if (ARoundController* RC = Cast<ARoundController>(PC))
		{
			const SMenuScreens* Menu = RC->Menu();
			const ARoundGame* Round = RC->GetRound();
			if (Menu)
			{
				// Full-screen opaque pages cover everything on both PC and phone — even while unfocused/backgrounded
				// (there is no captured still to drop, so Alt-Tabbing out of Title/Map/Garage must not wake 3D rendering).
				if (Menu->CoversWorld()) return { FWorldOff::EMode::Opaque, RC };
				if (bBackgrounded || !FWorldOff::Enabled()) return {};
				// Arrival / settle transition keeps live world so the reveal runs cleanly.
				if (Menu->IsSettling()) return {};
				const EMenu Page = Menu->Current();
				// In-round Settings or Book: opaque on phone except Settings -> Picture, which shows the live round beside it.
				if (Page == EMenu::Settings || Page == EMenu::Book)
				{
					return Menu->ShowsPicture() ? FVerdict{} : FVerdict{ FWorldOff::EMode::Opaque, RC };
				}
				if (Page == EMenu::Pause)
				{
					return FWorldOff::bStill ? FVerdict{ FWorldOff::EMode::StillSharp, RC } : FVerdict{};
				}
				if (Page == EMenu::Result)
				{
					if (!FWorldOff::bStill) return {};
					const bool bSoft = !Round || !Menu->WonLast() || Round->IsEndless();
					return { bSoft ? FWorldOff::EMode::StillSoft : FWorldOff::EMode::StillSharp, RC };
				}
				if (!Menu->IsOpen() && Round && Round->IsPicking())
				{
					if (!FWorldOff::bStill) return {};
					// The runaway chest trips and wiggles on real time behind its cards (FRunawayChest::Draw); keep the world live for it.
					if (ASurprises::Header(*Round) != nullptr) return {};
					return { FWorldOff::EMode::StillSoft, RC };
				}
				return {};
			}
		}

		// ---- Race pause, settings, and settled finish screen
		if (ARaceController* RacePC = Cast<ARaceController>(PC))
		{
			if (bBackgrounded || !FWorldOff::Enabled() || !FWorldOff::bStill) return {};
			const SRaceScreens* Screens = RacePC->Screens();
			const ARaceDirector* Race = RacePC->GetRace();
			if (Screens && Screens->ShowsPicture()) return {};
			if (RacePC->IsStopped()) return { FWorldOff::EMode::StillSharp, RacePC };
			if (Race && Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > RaceResultSettledAge)
			{
				return { FWorldOff::EMode::StillSharp, RacePC };
			}
			return {};
		}

		return {};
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

	static bool CanRender()
	{
		if (bBackgrounded) return false;
		if (!FSlateApplication::IsInitialized()) return true;
		const TSharedPtr<GenericApplication> App = FSlateApplication::Get().GetPlatformApplication();
		return !App.IsValid() || App->IsAllowedToRender();
	}

	/** Lies under every menu, HUD sign, and touch control. Draws only on frames where world rendering is off for a still. */
	class SStill : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SStill) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) { SetCanTick(false); SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			if (!bDrawnWithout || !bHas || !StillPicture || ActiveMode == FWorldOff::EMode::Opaque || ActiveMode == FWorldOff::EMode::Live) return Layer;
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
		// Runs after WildPicture::Begin() on every frame: re-derives the real open pages fresh so no switch can ever stick.
		DrawBegins = V->OnBeginDraw().AddLambda([]
		{
			UGameViewportClient* Cur = OfView.Get();
			if (!Cur) return;
			FWorldOff::Update(Cur->GetWorld());
			bDrawnWithout = Cur->bDisableWorldRendering;
		});
		if (!StillSign) StillSign = SNew(SStill);
		V->AddViewportWidgetContent(StillSign.ToSharedRef(), -100);
	}

	/**
	 * Captures what the player sees right now, without UI signs. Uses the player camera's exact view and
	 * projection FOV so the still aligns pixel-for-pixel with the live 3D frame.
	 * Sharp captures keep full viewport sharpness; soft captures use 1/4 resolution for cheap frosted blur.
	 */
	static bool Take(APlayerController* Who, bool bSoft)
	{
		if (!CanRender()) return false;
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
#else
	static bool CanRender() { return !bBackgrounded; }
	static void Follow(UGameViewportClient* V) { if (V) OfView = V; }
	static bool Take(APlayerController*, bool bSoft)
	{
		if (!CanRender()) return false;
		bSoftNow = bSoft;
		bLowResNow = bSoft;
		return true;
	}
#endif

	static struct FLifecycleHooks
	{
		FLifecycleHooks()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FWorldOff::Reset(); });
			FWorldDelegates::OnWorldBeginTearDown.AddLambda([](UWorld*) { FWorldOff::Reset(); });
			FCoreDelegates::ApplicationWillDeactivateDelegate.AddLambda([] { FWorldOff::SetBackground(true); });
			FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([] { FWorldOff::SetBackground(true); });
#if !defined(WB_HARNESS)
			FCoreDelegates::ApplicationHasReactivatedDelegate.AddLambda([] { FWorldOff::SetBackground(false); });
			FCoreDelegates::OnPreExit.AddLambda([]
			{
				FWorldOff::Reset();
				StillPicture.Reset();
				SoftCache.Reset();
			});
#endif
		}
	} LifecycleHooksInstance;

	static FTunePageMaker Page(TEXT("Menus on a phone"), 13, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Still picture behind pause, chests and results"), "WorldOffStill",
			[] { return FWorldOff::bStill; },
			[](bool b) { FWorldOff::bStill = b; FWorldOff::Update(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Pre-blur menu wallpapers once"), "WorldOffSoftBg",
			[] { return FWorldOff::bSoftBackdrops; },
			[](bool b) { FWorldOff::bSoftBackdrops = b; })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("Resting menu pace (0 = unchanged)"), TEXT("fps"), "WorldOffRestFps", 5, 0, 60, 0,
			[] { return double(FWorldOff::RestPictures); },
			[](double V) { FWorldOff::RestPictures = FMath::Clamp(FMath::RoundToInt(V), 0, 60); FPhoneHeat::Wake(); })
			.Starts(10.0).EveryCar();
		P.Action(TEXT("Read the licenses under Credits"), [Me = &Panel] { if (UWorld* World = Me->World()) if (const ARoundController* C = Cast<ARoundController>(World->GetFirstPlayerController()); C && C->Menu() && C->Menu()->CoversWorld()) C->Menu()->OpenLicenses(); });
		P.Action(TEXT("Status right now"), nullptr, [] { return FWorldOff::Summary(); });
	}, [](UWorld*) { return FWorldOff::Enabled(); });
}

bool FWorldOff::Enabled()
{
	WorldOffLocal::ParseCliOnce();
	if (ForcePhone >= 0) return ForcePhone > 0;
	return FPhoneHeat::On() || Fingers::Has();
}

FWorldOff::EMode FWorldOff::Inspect(UWorld* World)
{
	return WorldOffLocal::Evaluate(World).Mode;
}

void FWorldOff::Update(UWorld* GivenWorld)
{
	using namespace WorldOffLocal;
	UWorld* World = ResolveWorld(GivenWorld);
	if (World) LastWorld = World;
	UGameViewportClient* V = ViewportOf(World);
	if (V) Follow(V);

	const FVerdict Verdict = Evaluate(World);
	bool bWantOff = false;

	if (Verdict.Mode == EMode::Live)
	{
		ActiveMode = EMode::Live;
		bHas = false;
		bSoftNow = false;
		bLowResNow = false;
		bWantOff = false;
	}
	else if (Verdict.Mode == EMode::Opaque)
	{
		ActiveMode = EMode::Opaque;
		bHas = false;
		bSoftNow = false;
		bLowResNow = false;
		bWantOff = true;
	}
	else
	{
		const bool bWantSoft = (Verdict.Mode == EMode::StillSoft);
#if !defined(WB_HARNESS)
		const bool bSizeChanged = V && V->Viewport && CapturedViewport != FIntPoint::ZeroValue && V->Viewport->GetSizeXY() != CapturedViewport;
#else
		const bool bSizeChanged = false;
#endif
		if (!bHas || (bLowResNow && !bWantSoft) || bSizeChanged)
		{
			bHas = Take(Verdict.Owner, bWantSoft);
		}
		else
		{
			bSoftNow = bWantSoft;
		}
		if (bHas)
		{
			ActiveMode = Verdict.Mode;
			bWantOff = true;
		}
		else
		{
			// Never disable world rendering if capture could not run (e.g. viewport not ready or app backgrounded).
			ActiveMode = EMode::Live;
			bWantOff = false;
		}
	}

	if (V)
	{
		if (bWantOff)
		{
			const bool bChanged = !V->bDisableWorldRendering || !bAppliedOff;
			V->bDisableWorldRendering = true;
			bAppliedOff = true;
			if (bChanged) FPhoneHeat::Wake();
			else FPhoneHeat::SyncBetween();
		}
		else if (bAppliedOff)
		{
			V->bDisableWorldRendering = false;
			bAppliedOff = false;
			bDrawnWithout = false;
			FPhoneHeat::Wake();
		}
	}
	else
	{
		bAppliedOff = bWantOff;
		if (!bWantOff) bDrawnWithout = false;
	}
}

void FWorldOff::SetBackground(bool bInBackground)
{
	using namespace WorldOffLocal;
	if (bBackgrounded == bInBackground) return;
	bBackgrounded = bInBackground;
	if (bBackgrounded)
	{
		// Drop any still and restore live state so Metal never captures in background or shows a stale black frame on return.
		// Full-screen opaque menus have no still, so keep bDisableWorldRendering intact (especially on PC Alt-Tab).
		bHas = false;
		bSoftNow = false;
		bLowResNow = false;
		if (ActiveMode != EMode::Opaque)
		{
			ActiveMode = EMode::Live;
			if (UGameViewportClient* V = OfView.Get(); V && bAppliedOff)
			{
				V->bDisableWorldRendering = false;
			}
			bAppliedOff = false;
			bDrawnWithout = false;
		}
	}
	else
	{
		Update();
	}
}

bool FWorldOff::IsBackgrounded() { return WorldOffLocal::bBackgrounded; }
bool FWorldOff::Is() { return WorldOffLocal::bAppliedOff; }
bool FWorldOff::HasStill() { return WorldOffLocal::bAppliedOff && WorldOffLocal::bHas && (WorldOffLocal::ActiveMode == EMode::StillSharp || WorldOffLocal::ActiveMode == EMode::StillSoft); }
bool FWorldOff::IsSoft() { return HasStill() && WorldOffLocal::bSoftNow; }
bool FWorldOff::SoftBackdropsOn() { WorldOffLocal::ParseCliOnce(); return Enabled() && bSoftBackdrops; }

void FWorldOff::Reset()
{
	using namespace WorldOffLocal;
	ActiveMode = EMode::Live;
	if (UGameViewportClient* V = OfView.Get())
	{
		if (bAppliedOff) V->bDisableWorldRendering = false;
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
	LastWorld.Reset();
	bAppliedOff = false;
	bHas = false;
	bDrawnWithout = false;
	bSoftNow = false;
	bLowResNow = false;
	bBackgrounded = false;
}

const FSlateBrush* FWorldOff::Soft(UWorld* World, const FString& Name)
{
#if defined(WB_HARNESS)
	(void)World;
	(void)Name;
	return nullptr;
#else
	using namespace WorldOffLocal;
	if (!SoftBackdropsOn() || !CanRender()) return nullptr;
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
	return RestPictures > 0 && bAppliedOff && FWorldOff::Enabled() && FPlatformTime::Seconds() > MovesUntil ? FMath::Max(RestPictures, 1) : 0;
}

FString FWorldOff::Summary()
{
	using namespace WorldOffLocal;
	if (!bAppliedOff) return bBackgrounded ? TEXT("world=live (background)") : TEXT("world=live");
	const TCHAR* Kind = ActiveMode == EMode::Opaque ? TEXT("opaque") : (bSoftNow ? TEXT("still-soft") : TEXT("still-sharp"));
	return FString::Printf(TEXT("world=off (%s, rest=%d)"), Kind, Pictures());
}
