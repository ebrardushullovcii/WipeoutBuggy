#include "RoundController.h"
#include "PhoneApp.h"
#include "BuildFraming.h"
#include "DamFinale.h"
#include "Endless.h"
#include "MapActors.h"
#include "MapGate.h"
#include "BuggySim.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "DamFinale.h"
#include "PhoneHeat.h"
#include "Fingers.h"
#include "WorldOff.h"
#include "TouchControls.h"
#include "GameSettings.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "PadRumble.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Items.h"
#include "Misc/App.h"
#include "TunePanel.h"
#include "ViewCull.h"
#include "Widgets/SInvalidationPanel.h"
#include "Widgets/SViewport.h"
#include "Widgets/SWeakWidget.h"
#include "Engine/GameInstance.h"
#include "TunePanel.h"

ARoundController::ARoundController()
{
	bShouldPerformFullTickWhenPaused = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ARoundController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController()) return;
	// Comes for every way out: the menu, the window's X, Alt+F4 and another level.
	Closing = FWorldDelegates::OnWorldBeginTearDown.AddWeakLambda(this, [this](UWorld* World) { if (World == GetWorld()) SaveLast(); });
	// Test rounds play right away. Everyone else starts on the title.
	FString Test;
	const bool bMenus = !FParse::Value(FCommandLine::Get(), TEXT("RoundTest="), Test) && !FParse::Value(FCommandLine::Get(), TEXT("SpeedTest="), Test) && !FParse::Value(FCommandLine::Get(), TEXT("WeaponTest="), Test) && !FParse::Value(FCommandLine::Get(), TEXT("TowerTest="), Test) && !FParse::Value(FCommandLine::Get(), TEXT("ProofTest="), Test) && !FParse::Param(FCommandLine::Get(), TEXT("HiddenTest"));
	Round = GetWorld()->SpawnActorDeferred<ARoundGame>(ARoundGame::StaticClass(), FTransform::Identity);
	if (bMenus) Round->Mood = 2;
	Round->FinishSpawning(FTransform::Identity);
	Sky = GetWorld()->SpawnActor<ACameraActor>();
	Sky->SetTickableWhenPaused(true);
	Sky->GetCameraComponent()->bConstrainAspectRatio = false;
	SAssignNew(Panel, SRoundScreens, this);
	SAssignNew(HudCache, SInvalidationPanel)[ Panel.ToSharedRef() ];
	HudCache->SetCanCache(SRoundScreens::HudCacheHz > 0.f);
	SAssignNew(Holder, SWeakWidget).PossiblyNullContent(HudCache);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(Holder.ToSharedRef(), 10);
	SetInputMode(FInputModeGameOnly());
	if (Fingers::Has())
	{
		SAssignNew(Touch, STouchControls, this);
		SAssignNew(TouchHolder, SWeakWidget).PossiblyNullContent(Touch);
		if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(TouchHolder.ToSharedRef(), 12);
	}
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float)
	{
		if (L.Impact > 3.f) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Landing, FMath::Clamp(L.Impact / 16.f, .15f, 1.f));
	});
	if (!bMenus) return;
	FGameSettings::Get().Start(GetWorld());
	SAssignNew(Menus, SMenuScreens, this);
	SAssignNew(MenuHolder, SWeakWidget).PossiblyNullContent(Menus);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(MenuHolder.ToSharedRef(), 11);
	if (ADriveMap::CameToPlay()) Menus->Arrive(); else Menus->Open(SMenuScreens::FirstPage);
	SMenuScreens::FirstPage = EMenu::Title;
	if (FApp::IsUnattended()) return;
	// Nobody should lose a round to a doorbell: the game waits when its window or the gamepad is gone.
	bWatchesWindow = true;
	Held.Woke(); // establish the sleep clock before play
	if (Fingers::Has()) { FPhoneApp::Init(); FPhoneApp::SyncPadStyle(); SeenBuildOrient = FPhoneApp::OrientationEpoch(); if (FPhoneApp::HasPad()) { bPadNow = true; Fingers::Note(true); } }
	WindowFocus = FSlateApplication::Get().OnApplicationActivationStateChanged().AddWeakLambda(this, [this](const bool bActive) { if (!bActive) PauseForWindow(TEXT("lost the front")); });
	Pads = IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(this, [this](EInputDeviceConnectionState Now, FPlatformUserId, FInputDeviceId Device)
	{
		if (Fingers::Has()) FPhoneApp::SyncPadStyle();
		if (Now == EInputDeviceConnectionState::Connected)
		{
			if (Fingers::Has())
			{
				bPadNow = true;
				Fingers::Note(true);
				ReleaseControls();
			}
			return;
		}
		if (Now == EInputDeviceConnectionState::Disconnected)
		{
			const bool bLostAllPhonePads = Fingers::Has() && !FPhoneApp::HasPad();
			const bool bPhoneLostPad = bLostAllPhonePads && Menus && !Menus->IsOpen() && Round && !Round->IsOver();
			if (bPhoneLostPad || (bPadNow && Held.UsingPad(Device))) PauseForPad();
			else if (bLostAllPhonePads) { bPadNow = false; Fingers::Note(false); }
		}
	});
}

bool ARoundController::WindowAway() const
{
	return bWatchesWindow && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive();
}

void ARoundController::ReleaseControls()
{
	PadRumble::Stop(this);
	Held.Interrupt();
	Fingers::Reset();
	Looked = FVector2f::ZeroVector;
	if (bFromTray && Panel) Panel->CancelDrag();
	bDrag = bFromTray = bMouseHeld = bPinch = false;
	Touched.Reset(); BuildFingers.Reset(); RebaseBuild.Reset(); PageFinger = INDEX_NONE;
	if (Touch) Touch->LetGo();
	DragType = NAME_None;
	if (Menus) Menus->MouseUp();
	if (Panel) Panel->ReleaseHeld();
	if (Round && Round->Items()) Round->Items()->Cancel();
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
}

void ARoundController::PauseForPad()
{
	ReleaseControls();
	if (Fingers::Has() && !FPhoneApp::HasPad()) { bPadNow = false; Fingers::Note(false); }
	if (Menus) Menus->PauseGame(true);
}

void ARoundController::PauseForWindow(const TCHAR* Why)
{
	ReleaseControls();
	if (!Menus || Menus->IsOpen()) return;
#if !PLATFORM_IOS // there the whole app stands still
	// After the last hit there is no pause menu, so the ending waits by itself.
	if (ADamFinale* Finale = ADamFinale::Get(GetWorld())) Finale->Hold();
#endif
	Menus->PauseGame();
	// The PC's tests of Alt+Tab look for this line.
	if (Menus->IsOpen()) UE_LOG(LogTemp, Display, TEXT("Round paused: the window %s"), Why);
}

void ARoundController::SaveLast()
{
	if (bSavedLast) return;
	bSavedLast = true;
	const TGuardValue<bool> Whole(FRoundSave::bStillWhole, true);
	if (Menus) Menus->SaveUnfinished();
}

void ARoundController::EndPlay(const EEndPlayReason::Type Reason)
{
	PadRumble::Stop(this);
	FPhoneApp::SetPlaying(false);
	FWorldDelegates::OnWorldBeginTearDown.Remove(Closing);
	SaveLast(); // only when this controller goes alone, otherwise it is done
	if (WindowFocus.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(WindowFocus);
	if (Pads.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(Pads);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport())
	{
		FWorldOff::Reset();
		V->bDisableWorldRendering = false;
		if (Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
		if (MenuHolder) V->RemoveViewportWidgetContent(MenuHolder.ToSharedRef());
		if (TouchHolder) V->RemoveViewportWidgetContent(TouchHolder.ToSharedRef());
	}
	TouchHolder.Reset(); Touch.Reset(); Holder.Reset(); HudCache.Reset(); Panel.Reset(); MenuHolder.Reset(); Menus.Reset();
	Super::EndPlay(Reason);
}

void ARoundController::SyncHudCache()
{
	if (HudCache)
	{
		HudCache->SetCanCache(SRoundScreens::HudCacheHz > 0.f);
		if (Panel) Panel->Invalidate(EInvalidateWidgetReason::Paint);
	}
}

float ARoundController::ViewScale() const
{
	int32 X = 0, Y = 0;
	GetViewportSize(X, Y);
	return Y > 0 ? Y / 1080.f : 1.f;
}

bool ARoundController::InputTouch(const FTouchId TouchId, const ETouchType::Type Type, const FVector2D& At, const float Force, const uint64 Timestamp)
{
	FPhoneHeat::Busy();
	if (!Fingers::Has() || !Touch || !Round || !Panel) return Super::InputTouch(TouchId, Type, At, Force, Timestamp);
	const int32 Index = TouchId.GetIndex();
	const FVector2f Pixels(At);
	bPadNow = false;
	if (Fingers::Three(*this, Index, Type))
	{
		// What the first two had begun doesn't count.
		if (bFromTray && Panel) Panel->CancelDrag();
		Touch->LetGo(); Touched.Reset(); BuildFingers.Reset(); RebaseBuild.Reset(); PageFinger = INDEX_NONE; bPinch = bDrag = bFromTray = false;
		return true;
	}
	if (const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr; Tune && Tune->IsOpen())
	{
		if ((Menus && Menus->IsOpen()) || Round->IsBuilding() || Panel->IsModal() || Round->IsOver() || Touch->IsArranging()) return true;
	}
	if (Touch->IsArranging()) { Touch->ArrangeFinger(Index, Type, Pixels); return true; }
	if (Type == ETouchType::Began)
	{
		if (PageFinger != INDEX_NONE && !Fingers::IsTouchActive(PageFinger)) PageFinger = INDEX_NONE;
		const bool bMenu = Menus && Menus->IsOpen();
		const ETouched Kind = bMenu ? ETouched::Menu : Touch->Finger(Index, Type, Pixels) ? ETouched::Drive : Round->IsBuilding() ? ETouched::Build : ETouched::Page;
		if (Kind != ETouched::Drive)
		{
			int32 ViewW = 0, ViewH = 0; GetViewportSize(ViewW, ViewH);
			if (Fingers::InBezel(Pixels, ViewW)) return true;
		}
		Touched.Add(Index, Kind);
		if (Kind == ETouched::Drive) return true;
		if (PageFinger == INDEX_NONE && (Kind == ETouched::Menu || (Kind == ETouched::Page && (Panel->IsModal() || Round->IsOver())))) PageFinger = Index;
	}
	const ETouched* Whose = Touched.Find(Index);
	if (!Whose)
	{
		// A finger that got lost while something else was going on takes the stick again.
		if (Type != ETouchType::Ended && Touch->Finger(Index, Type, Pixels)) Touched.Add(Index, ETouched::Drive);
		return true;
	}
	const ETouched To = *Whose;
	if (Type == ETouchType::Ended) Touched.Remove(Index);
	// Only one finger at a time chooses on a page.
	const bool bFirst = Index == PageFinger;
	if (Type == ETouchType::Ended && bFirst) PageFinger = INDEX_NONE;
	if (To == ETouched::Drive) Touch->Finger(Index, Type, Pixels);
	else if (To == ETouched::Build) BuildFinger(Index, Type, Pixels);
	else if (To == ETouched::Menu) { if (Menus && Menus->IsOpen() && bFirst) Menus->Finger(Type, Pixels); }
	else if (Panel->IsModal() && bFirst) Panel->Finger(Type, Pixels);
	else if (ADamFinale* Finale = Round->IsOver() && bFirst ? ADamFinale::Get(GetWorld()) : nullptr)
	{
		int32 ViewW = 0, ViewH = 0; GetViewportSize(ViewW, ViewH);
		if (Finale->Finger(Type, Pixels, FVector2f(float(ViewW), float(ViewH)))) return true;
		// The lost ending only waits for somebody to go on.
		if (Type != ETouchType::Moved) for (const FKey& K : { EKeys::LeftMouseButton, EKeys::Escape }) InputKey(FInputKeyEventArgs::CreateSimulated(K, Type == ETouchType::Began ? IE_Pressed : IE_Released, Type == ETouchType::Began ? 1.f : 0.f));
	}
	else if (Round->IsOver() && bFirst && (Type == ETouchType::Began || Type == ETouchType::Ended))
		// The big ending listens to the mouse on its buttons, and to a key that skips.
		for (const FKey& K : { EKeys::LeftMouseButton, EKeys::Escape }) InputKey(FInputKeyEventArgs::CreateSimulated(K, Type == ETouchType::Began ? IE_Pressed : IE_Released, Type == ETouchType::Began ? 1.f : 0.f));
	return true;
}

void ARoundController::BuildFinger(int32 Index, ETouchType::Type Type, FVector2f Pixels)
{
	const float Slack = 16.f * ViewScale(); // a finger never lies quite still
	const auto Forget = [this](bool bCancel = true)
	{
		if (bCancel && bFromTray && Panel) Panel->CancelDrag();
		bDrag = bFromTray = false; DragType = NAME_None;
	};
	if (!Round->IsBuilding()) { BuildFingers.Reset(); RebaseBuild.Reset(); bPinch = bPlacing = false; Forget(); return; }
	if (const int32 Orient = FPhoneApp::OrientationEpoch(); Orient != SeenBuildOrient)
	{
		SeenBuildOrient = Orient;
		for (const TPair<int32, FVector2f>& P : BuildFingers) RebaseBuild.Add(P.Key);
	}
	if (Type == ETouchType::Began)
	{
		TArray<int32, TInlineAllocator<4>> Dead;
		for (const TPair<int32, FVector2f>& P : BuildFingers) if (P.Key != Index && !Fingers::IsTouchActive(P.Key)) Dead.Add(P.Key);
		for (const int32 D : Dead) BuildFingers.Remove(D);
		if (BuildFingers.IsEmpty()) bPinch = bPlacing = false;
		BuildFingers.Add(Index, Pixels);
		if (BuildFingers.Num() > 1) { if (bPlacing && FPlatformTime::Seconds() - PlacingSince < .25) Panel->KeepPlace(true); // both came down for a zoom, so the first one didn't mean to move it
			 bPlacing = false; bPinch = true; Forget(); return; }
		Pointer.Position = FVector2D(Pixels);
		if (Panel->Placing() && !Panel->OnSign(Pixels))
		{
			// A tap brings the tower in the hand here, a drag moves it from where it stands. Only the tick builds it.
			bPlacing = true; PlacingSince = FPlatformTime::Seconds();
			Dragged = 0.f;
			Panel->KeepPlace(false);
			return;
		}
		Panel->MouseMoved(Pixels);
		bDrag = true; bFromTray = false; Dragged = 0.f;
		DragType = Panel->IsMapOpen() && !Panel->Selling() ? Panel->CardUnderMouse() : NAME_None;
		return;
	}
	FVector2f* Was = BuildFingers.Find(Index);
	if (!Was) return;
	if (Type == ETouchType::Ended) RebaseBuild.Remove(Index);
	else if (RebaseBuild.Remove(Index) > 0)
	{
		*Was = Pixels;
		Pointer.Position = FVector2D(Pixels);
		return;
	}
	const FVector2f By = Pixels - *Was;
	if (Type == ETouchType::Ended)
	{
		BuildFingers.Remove(Index);
		if (bPinch) { bPinch = BuildFingers.Num() > 0; return; }
		if (bPlacing) { bPlacing = false; if (Dragged < Slack && Panel->Placing()) Panel->PlacePoint(Pixels); return; }
		if (!bDrag) return;
		const bool bTap = Dragged < Slack, bCard = bFromTray;
		Forget(false);
		if (bCard && Panel->Placing()) Panel->LetCardStand(Pixels);
		else if (bCard) Panel->DropCard(Pixels);
		else if (bTap) { Panel->MouseMoved(Pixels); Panel->Click(); }
		return;
	}
	// Single-frame coordinate teleport (e.g., mid-180-degree phone flip before OrientationChanged settles): rebase instead of flinging the build camera or tower placement.
	int32 ViewW = 0, ViewH = 0;
	GetViewportSize(ViewW, ViewH);
	if (By.Size() > FMath::Max(float(ViewW) * 0.25f, 300.f))
	{
		*Was = Pixels;
		Pointer.Position = FVector2D(Pixels);
		return;
	}
	if (BuildFingers.Num() > 1)
	{
		const auto Spread = [this](FVector2f& Middle)
		{
			TArray<FVector2f> P; BuildFingers.GenerateValueArray(P);
			Middle = (P[0] + P[1]) * .5f;
			return FMath::Max(FVector2f::Distance(P[0], P[1]), 20.f);
		};
		FVector2f A, B;
		const float Before = Spread(A);
		*Was = Pixels;
		const float After = Spread(B);
		if (!Panel->IsMapOpen() || Panel->Selling()) return;
		Panel->ZoomBy(Before / After);
		Panel->Drag(B - A);
		return;
	}
	*Was = Pixels;
	if (bPlacing) { Dragged += By.Size(); if (Dragged >= Slack && Panel->Placing()) Panel->NudgePlace(By); return; }
	if (bPinch || !bDrag) return;
	const bool bStill = Dragged < Slack;
	Dragged += By.Size();
	if (Dragged < Slack || !Panel->IsMapOpen() || Panel->Selling()) return;
	if (DragType.IsNone()) Panel->Drag(bStill ? Pixels - FVector2f(Pointer.Position) : By);
	else
	{
		if (!bFromTray) bFromTray = Panel->DragCard(DragType, Pixels);
		if (bFromTray && Panel->Placing()) Panel->PlaceFinger(Pixels); else if (bFromTray) Panel->MouseMoved(Pixels);
	}
}

bool ARoundController::InputKey(const FInputKeyEventArgs& Args)
{
	if (WindowAway()) return true;
	// The second of two quick clicks comes as a double click. It has to count as well, or arrows only listen to every other one.
	const bool bDown = Args.Event == IE_Pressed || Args.Event == IE_DoubleClick;
	Held.NoteInput(Args, bPadNow);
	if (Args.Key == EKeys::MouseX) Looked.X += Args.AmountDepressed; else if (Args.Key == EKeys::MouseY) Looked.Y += Args.AmountDepressed;
	const FGameSettings& Set = FGameSettings::Get();
	if (Panel && Round && Round->IsBuilding() && Args.Event == IE_Released) Panel->Released(Set.PageKey(Args.Key, EButtonGroup::Towers));
	if (Held.Eats(Args, (Menus && Menus->IsOpen()) || (Round && Panel && Panel->IsModal()), false)) return true;
	if (Menus && Round)
	{
		if (Args.Event == IE_Released && Args.Key == EKeys::LeftMouseButton) Menus->MouseUp();
		if (Menus->IsOpen())
		{
			bDrag = false;
			if (bDown || Args.Event == IE_Repeat) Menus->Press(Args.Key, Args.Event == IE_Repeat);
			// Sticks still have to reach the engine, or nobody could ask where they are.
			return Args.Key.IsAxis1D() || Args.Key.IsAxis2D() ? Super::InputKey(Args) : true;
		}
		if (Round->CountDown() > 0.f || Round->bSettling) return Super::InputKey(Args);
		const bool bEsc = Args.Key == EKeys::Escape, bMenuKey = Args.Key == EKeys::Gamepad_Special_Right;
		// Esc means "never mind" first, and opens the menu when it's pressed again. In the building view it leads one step back, and in the end to driving.
		if (bDown && bEsc && Round->IsPicking() && Panel && Panel->IsThrowingLoot()) return Panel->Press(Args.Key);
		if (bDown && (bEsc || bMenuKey) && !Round->IsOver() && !(bEsc && Round->IsBuilding() && Panel)) { Menus->PauseGame(); return true; }
	}
	if (Round && Panel && Round->Items() && !Panel->IsModal() && !Round->IsOver() && (bDown || Args.Event == IE_Released))
	{
		const FKey& K = Args.Key;
		const int32 Slot = Set.Uses(EAct::Item1,K) ? 0 : Set.Uses(EAct::Item2,K) ? 1 : INDEX_NONE;
		if (Slot != INDEX_NONE)
		{
			if (bDown) Round->Items()->Press(Slot, K); else Round->Items()->Release(Slot, K);
			return true;
		}
	}
	if (bDown && Round && Panel)
	{
		const FKey K = Panel->IsModal() ? Set.PageKey(Args.Key, Round->IsBuilding() ? EButtonGroup::Towers : Round->IsPicking() ? EButtonGroup::Chests : EButtonGroup::Results) : Args.Key;
		if (Panel->IsModal())
		{
			if (Panel->IsMapOpen() && !Panel->Selling())
			{
				if (K == EKeys::MouseScrollUp || K == EKeys::MouseScrollDown) { Panel->ZoomBy(K == EKeys::MouseScrollUp ? 0.86f : 1.16f); return true; }
				// Pressing may be the start of a drag, so on the map a click counts when the button comes up again.
				if (K == EKeys::LeftMouseButton || K == EKeys::MiddleMouseButton)
				{
					bDrag = true; Dragged = 0.f; bFromTray = false;
					DragType = K == EKeys::LeftMouseButton ? Panel->CardUnderMouse() : NAME_None;
					return true;
				}
				if (K == EKeys::W || K == EKeys::A || K == EKeys::S || K == EKeys::D) return Super::InputKey(Args); // these move the view, see PlayerTick
			}
			if (K == EKeys::LeftMouseButton) { Panel->Click(); return true; }
			const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
				: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
			if (!Way.IsZero()) { Panel->Step(Way); return true; }
			if (!K.IsValid() || Panel->Press(K) || FGameSettings::IsPageKey(K)) return true;
		}
		else if (!Round->IsOver())
		{
			if (Set.Uses(EAct::Build, K))
			{
				if (Round->Items()) Round->Items()->Cancel();
				Round->SetBuilding(true);
				return true;
			}
			if (Set.Uses(EAct::Trick, K)) { Round->Trick.Press(*Round); return true; }
			if (Set.Uses(EAct::Wave, K)) { if (Round->CanStartWave()) Round->StartWave(); return true; }
			if (Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == 0 && !Round->HasSetup())
			{
				// Before the first wave: how hard, and which buggy. Both start the round over, which costs nothing yet.
				if (K == EKeys::One || K == EKeys::Gamepad_DPad_Left) { Round->NextDifficulty(); Round->Restart(); Round->Noise2D("Click"); return true; }
				if (K == EKeys::Two || K == EKeys::Gamepad_DPad_Right) { Round->SetStage(Round->Stage() + 1); Round->Restart(); Round->Noise2D("Click"); return true; }
			}
			// Only while the sign at the open gate says so
			if (Menus && K.IsValid() && (Set.Uses(EAct::Gate,K) || K == SMenuScreens::RaceKey(K.IsGamepadKey())))
				if (const UMapGate* Gate = UMapGate::Get(GetWorld()); Gate && Gate->Offers() && Menus->OfferRace().bOpen) { Menus->TakeRace(); return true; }
			if (K == EKeys::Escape || K == EKeys::Gamepad_Special_Right) { Round->SetPaused(true); return true; }
			// H shows the controls, unless the player gave that key to something else: then it belongs to that.
			if (Set.Uses(EAct::Help,K)) { Panel->ToggleHelp(); return true; }
			if (Set.Uses(EAct::Camera, K)) { if (const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) FDriveCamera::Next(*Car); return true; }
		}
	}
	if (Args.Event == IE_Released && bDrag && (Args.Key == EKeys::LeftMouseButton || Args.Key == EKeys::MiddleMouseButton))
	{
		bDrag = false;
		if (Args.Key == EKeys::LeftMouseButton && Panel && Panel->IsModal())
		{
			// A quick flick can begin and end between ticks. Use the release point for a card drag.
			double X, Y;
			const FVector2f Drop = !DragType.IsNone() && GetMousePosition(X, Y) ? FVector2f(X, Y) : FVector2f(Pointer.Position);
			if (!DragType.IsNone() && !bFromTray && FVector2f::Distance(Drop, FVector2f(Pointer.Position)) >= 9.f)
			{
				Dragged = 9.f;
				bFromTray = Panel->DragCard(DragType, Drop);
			}
			if (bFromTray) Panel->DropCard(Drop);
			else if (Dragged < 9.f) Panel->Click();
		}
		bFromTray = false; DragType = NAME_None;
	}
	return Super::InputKey(Args);
}

void ARoundController::PlayerTick(float Dt)
{
	if (bWatchesWindow && Held.Woke()) PauseForWindow(TEXT("returned from sleep"));
	Super::PlayerTick(Dt);
	if (!Round || !Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	AimItem(Real, !Panel->IsModal() && !(Menus && Menus->IsOpen()));
	const bool bBuild = Round->IsBuilding(), bStop = bBuild || Round->IsPaused();
	if (bBuild != bWasBuilding)
	{
		if (bBuild)
		{
			// The item keys become path buttons. Never leave an aimed item waiting for their release.
			if (Round->Items()) Round->Items()->Cancel();
			Panel->Opened();
		}
		bDrag = bFromTray = bPinch = bPlacing = false; DragType = NAME_None; BuildFingers.Reset(); RebaseBuild.Reset();
		Panel->BuildSky(bBuild);
	}
	bWasBuilding = bBuild;
	if (bStop != bWasStopped)
	{
		bWasStopped = bStop;
		// Keys that were down when the game paused must not stay stuck afterwards.
		if (bStop) PadRumble::Stop(this);
		if (bStop && Panel) Panel->ReleaseHeld();
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
		FlushPressedKeys();
	}
	if (Round->IsPicking() != bWasPicking)
	{
		// Unlike a pause this happens while driving, so whatever the player still holds down afterwards counts right away.
		bWasPicking = Round->IsPicking();
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	}
	if (Menus)
	{
		Menus->Watch(Real);
		// The window only tells when it goes away. Somebody who looked at something else while this level loaded was gone before anybody here could hear of it,
		// and the waves come by themselves. So the round also waits when the window is away and nothing holds it yet.
		if (!Menus->IsOpen() && !Round->bSettling && WindowAway()) PauseForWindow(TEXT("was away while loading"));
	}
	const bool bMenu = Menus && Menus->IsOpen();
	FPhoneApp::SetPlaying(!bMenu && !Round->IsOver() && !Round->IsPaused());
	PadRumble::Tick(Real);
	const bool bOver = Round->IsOver(), bWrecked = Round->LostByCar();
	if (bWrecked && !bWasWrecked && !bStop && !bMenu) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Crash);
	else if (bOver && !bWasOver) PadRumble::Stop(this);
	bWasWrecked = bWrecked;
	bWasOver = bOver;
	if (!bStop && !bMenu && !bOver)
	{
		if (Round->News.CarHit > SeenHit) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Hit);
		BoostRumbleRest = FMath::Max(BoostRumbleRest - Real, 0.f);
		const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
		const bool bBoost = Car && Car->GetState().bBoosting;
		if (bBoost && !bBoostWas && BoostRumbleRest <= 0.f) { PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Boost); BoostRumbleRest = 0.4f; }
		bBoostWas = bBoost;
	}
	else bBoostWas = false;
	SeenHit = Round->News.CarHit;
	if (Menus)
	{
		if (SeenSpeed != FGameSettings::Live.Speed) { SeenSpeed = FGameSettings::Live.Speed; UGameplayStatics::SetGlobalTimeDilation(this, SeenSpeed * UTunePanel::TimeScale); }
	}
	const bool bModal = bMenu || Panel->IsModal();
	if (!bModal && !Round->IsOver()) PageFinger = INDEX_NONE;
	// The duck marks the choice, and the mouse keeps its normal pointer wherever it can do something. Only driving and gamepads go without.
	const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	const ADamFinale* Finale = ADamFinale::Get(GetWorld());
	const bool bFinale = Finale && Finale->Act() == EFinaleAct::Win && Finale->ResultSeconds() >= .5f;
	const bool bTune = Tune && Tune->IsOpen(), bSwap = AEndless::WantsMouse(Round), bMouse = bTune || bModal || bSwap || bFinale;
	bShowMouseCursor = bTune || ((bModal || bFinale) && !bPadNow) || bSwap || Fingers::Has();
	CurrentMouseCursor = EMouseCursor::Default;
	if (bMouse != bMouseInMenus)
	{
		// While driving, the engine holds on to the mouse and hides it. In menus it has to let go completely.
		bMouseInMenus = bMouse;
		if (bMouse) Pointer.Open(bPadNow);
		if (bMouse || Fingers::Has()) { FInputModeGameAndUI Free; Free.SetHideCursorDuringCapture(false); Free.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); SetInputMode(Free); }
		else SetInputMode(FInputModeGameOnly());
	}
	{
		FBuggyInput Still = Held.Step(*this, bModal, false);
		Fingers::Note(bPadNow);
		if (Touch)
		{
			using EMode = STouchControls::EMode;
			Touch->Show(bTune || bSwap || bModal || Round->IsOver() || Round->bSettling || !Fingers::Drive() ? EMode::Off : EMode::Drive);
			if (Touch->Mode() == EMode::Drive) Still = Touch->Drive();
		}
		// Not before the player may really drive.
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->KeepHolding(Round->CountDown() > 0.f || Round->bSettling ? FBuggyInput() : Still);
	}
	LookAround(!bMouse && !Round->IsPicking() && Round->CountDown() <= 0.f);
	double X, Y;
	if ((bModal || bFinale) && !Fingers::Used() && !(bTune && Tune->HasMouse()) && GetMousePosition(X, Y))
	{
		const FVector2D By = FVector2D(X, Y) - Pointer.Position;
		if (Pointer.Moved(FVector2D(X, Y)))
		{
			bPadNow = false;
			if (bModal)
			{
				if (bDrag)
				{
					Dragged += By.Size();
					if (Dragged >= 9.f && Panel->IsMapOpen())
					{
						if (DragType.IsNone()) Panel->Drag(FVector2f(By));
						else if (!bFromTray) bFromTray = Panel->DragCard(DragType, FVector2f(Pointer.Position));
						else Panel->MouseMoved(FVector2f(Pointer.Position));
					}
				}
				else if (bMenu) Menus->MouseMoved(FVector2f(X, Y)); else Panel->MouseMoved(FVector2f(X, Y));
			}
		}
	}
	if (bModal)
	{
		// The stick steps from choice to choice, faster while it is held.
		const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
		// What the stick still holds from driving must not walk the duck: it steps once it was let go.
		if (L.Size() < 0.45f) { StepWait = 0.f; bStickFree = true; }
		else if (bStickFree) { if (StepWait <= 0.f) { const FVector2f Way = FMath::Abs(L.X) > FMath::Abs(L.Y) ? FVector2f(FMath::Sign(L.X), 0) : FVector2f(0, FMath::Sign(L.Y)); if (bMenu) Menus->Step(Way); else Panel->StepTower(Way); StepWait = StepWait == 0.f ? 0.32f : 0.13f; } StepWait -= Real; if (StepWait == 0.f) StepWait = -0.001f; }
		FVector2f Pan(GetInputAnalogKeyState(EKeys::Gamepad_RightX), -GetInputAnalogKeyState(EKeys::Gamepad_RightY));
		if (Pan.Size() < 0.2f) Pan = FVector2f::ZeroVector;
		const bool bPadPan = !Pan.IsNearlyZero();
		if (!bMenu && Panel->IsMapOpen() && !Panel->Selling())
		{
			const auto Down = [this](const FKey& K) { return IsInputKeyDown(K) ? 1.f : 0.f; };
			Pan += FVector2f(Down(EKeys::D) - Down(EKeys::A), Down(EKeys::S) - Down(EKeys::W));
			const float Pull = GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis) - GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis);
			if (FMath::Abs(Pull) > 0.1f) Panel->ZoomBy(1.f + Pull * Real * 1.4f);
		}
		Panel->Pan(Pan, bPadPan);
	}
	else { StepWait = 0.f; bDrag = false; bStickFree = false; }
	MoveView(Real);
}

void ARoundController::AimItem(float Dt, bool bMayAim)
{
	AItemThrower* T = Round->Items();
	if (!T) return;
	if (!bMayAim) T->Cancel();
	FVector2f Nudge = FVector2f::ZeroVector;
	// With free look the ring goes where the player looks. The other cameras don't follow the mouse, so there it still moves the ring.
	const bool bRing = !LooksWhileAiming();
	if (T->IsAiming() && bRing)
	{
		const FVector2f Pad(GetInputAnalogKeyState(FGameSettings::Get().LookX()), GetInputAnalogKeyState(FGameSettings::Get().LookY()));
		if (Pad.Size() > .2f) Nudge += Pad * AItemThrower::StickSpeed * 100.f * Dt;
	}
	// Tests run beside somebody who works on this computer, so those leave the mouse alone.
	FSlateApplication& App = FSlateApplication::Get();
	const TSharedPtr<SViewport> View = GetWorld()->GetGameViewport() ? GetWorld()->GetGameViewport()->GetGameViewportWidget() : nullptr;
	const bool bMouse = !Fingers::Has() && T->IsAiming() && bRing && !T->HeldByPad() && !FApp::IsUnattended() && View && App.IsActive();
	if (bMouse)
	{
		const FGeometry& G = View->GetCachedGeometry();
		const FVector2D Middle = FVector2D(G.LocalToAbsolute(G.GetLocalSize() * .5f)).RoundToVector();
		if (bMouseHeld) { const FVector2D By = App.GetCursorPos() - Middle; Nudge += FVector2f(By.X, -By.Y) * 1.5f * AItemThrower::MouseScale; }
		else MouseWas = App.GetCursorPos();
		App.SetCursorPos(Middle);
	}
	else if (bMouseHeld && App.IsActive()) App.SetCursorPos(MouseWas);
	bMouseHeld = bMouse;
	if (AItemThrower::bFlipped) Nudge.Y = -Nudge.Y;
	T->Aim(Nudge, Dt);
	if (const float Want = T->IsAiming() ? AItemThrower::AimTime : 1.f; Want != SeenAim)
	{
		SeenAim = Want;
		if (!ADamFinale::HoldsResults(GetWorld())) UGameplayStatics::SetGlobalTimeDilation(this, FGameSettings::Live.Speed * UTunePanel::TimeScale * Want);
	}
}

void ARoundController::LookAround(bool bMayLook)
{
	const FVector2f By = Fingers::Has() ? Touch ? Touch->TakeLook() : FVector2f::ZeroVector : Looked;
	Looked = FVector2f::ZeroVector;
	ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car) return;
	const FGameSettings& Set = FGameSettings::Get();
	Car->View.bAiming = Round->Items() && Round->Items()->IsAiming();
	Car->View.bCrowdKey = bMayLook && (IsInputKeyDown(Set.KeyOf(EAct::Watch, false)) || IsInputKeyDown(Set.KeyOf(EAct::Watch, true)) || (Set.KeyOf(EAct::Watch, FGameSettings::Mouse).IsValid() && IsInputKeyDown(Set.KeyOf(EAct::Watch, FGameSettings::Mouse))));
	// The optional mouse shortcut follows the same binding as the driving HUD.
	Car->View.bBehindKey = bMayLook && (IsInputKeyDown(Set.KeyOf(EAct::Behind, false)) || IsInputKeyDown(Set.KeyOf(EAct::Behind, true)) || (Set.KeyOf(EAct::Behind, FGameSettings::Mouse).IsValid() && IsInputKeyDown(Set.KeyOf(EAct::Behind, FGameSettings::Mouse))));
	if (Touch && bMayLook) Car->View.bBehindKey |= Touch->Behind();
	const bool bLook = bMayLook && (!Car->View.bAiming || LooksWhileAiming());
	// The car may take a frame longer to look, so points add up until it does.
	Car->View.Mouse = bLook ? Car->View.Mouse + By : FVector2f::ZeroVector;
	Car->View.Stick = bLook ? FVector2f(GetInputAnalogKeyState(FGameSettings::Get().LookX()), GetInputAnalogKeyState(FGameSettings::Get().LookY())) : FVector2f::ZeroVector;
	if (bLook && Car->View.bAiming && (!By.IsNearlyZero(.01f) || Car->View.Stick.Size() > .2f)) Round->Items()->LooksAround();
}

bool ARoundController::LooksWhileAiming() const
{
	const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	return AItemThrower::bFreeLook && Car && Car->View.Now() == EDriveCamera::Look;
}

void ARoundController::UpdateHiddenComponents(const FVector& ViewLocation, TSet<FPrimitiveComponentId>& Hidden)
{
	Super::UpdateHiddenComponents(ViewLocation, Hidden);
	if (!Panel || !Round || !Panel->IslandFigures() || (Menus && Menus->IsOpen())) return;
	// Only this view uses the tier renders. Keep bases, collision, animation and merge visibility untouched.
	const auto Hide = [&Hidden](UPrimitiveComponent* C) { if (C->IsRegistered()) Hidden.Add(C->GetPrimitiveSceneId()); };
	if (const FTowerArt* Art = Round->TowerVisualsOrNull()) Art->VisitMeshes(Hide);
	for (ATowerActor* T : Round->AllTowers()) T->ForEachComponent<UPrimitiveComponent>(false, Hide);
	if (ATowerActor* T = Panel->BuildGhost()) T->ForEachComponent<UPrimitiveComponent>(false, Hide);
}

void ARoundController::MoveView(float Dt)
{
	const bool bBuild = Round->IsBuilding();
	Lift = FMath::FInterpConstantTo(Lift, bBuild ? 1.f : 0.f, Dt, bBuild ? 2.6f : 3.4f);
	const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car || !Sky) return;
	Sky->GetCameraComponent()->bOverrideAspectRatioAxisConstraint = bBuild || !Watch.IsSet();
	Sky->GetCameraComponent()->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
	if (Watch.IsSet() && !bBuild)
	{
		const FTransform OldSkyTf = Sky->GetActorTransform();
		const bool bTargetSwitched = GetViewTarget() != Sky;
		Sky->SetActorTransform(Watch.GetValue());
		Sky->GetCameraComponent()->SetFieldOfView(70.f);
		if (bTargetSwitched) SetViewTarget(Sky);
		if (bTargetSwitched
			|| FVector::DistSquared(OldSkyTf.GetLocation(), Watch->GetLocation()) > FMath::Square(400.0)
			|| FVector::DotProduct(OldSkyTf.GetUnitAxis(EAxis::X), Watch->GetUnitAxis(EAxis::X)) < 0.965)
		{
			FViewCull::NotifyCameraCut(GetWorld(), 2, true);
		}
		return;
	}
	if (Lift <= 0.f)
	{
		if (GetViewTarget() != GetPawn())
		{
			const FTransform OldSkyTf = Sky->GetActorTransform();
			const FTransform CarCamTf = Car->CameraPlace();
			SetViewTarget(GetPawn());
			if (FVector::DistSquared(OldSkyTf.GetLocation(), CarCamTf.GetLocation()) > FMath::Square(400.0)
				|| FVector::DotProduct(OldSkyTf.GetUnitAxis(EAxis::X), CarCamTf.GetUnitAxis(EAxis::X)) < 0.965)
			{
				FViewCull::NotifyCameraCut(GetWorld(), 2, true);
			}
		}
		return;
	}
	FVector Focus; float Distance;
	Panel->BuildView(Focus, Distance);
	const float TargetPitch = Panel->FullBoard() ? BuildFraming::Pitch : Panel->MapPitch(Distance);
	if (Lift < .06f) { SkyAt = Focus; SkyDistance = Distance; SkyPitch = TargetPitch; }
	SkyAt = FMath::VInterpTo(SkyAt, Focus, Dt, 8.f);
	SkyDistance = FMath::FInterpTo(SkyDistance, Distance, Dt, 8.f);
	SkyPitch = FMath::FInterpTo(SkyPitch, TargetPitch, Dt, 8.f);
	const FRotator Down(-SkyPitch, -90.f, 0.f);
	const float Fov = BuildFraming::Fov;
	const FVector At = SkyAt - Down.Vector() * SkyDistance;
	const float A = FMath::InterpEaseInOut(0.f, 1.f, Lift, 2.4f);
	const FTransform From = Car->CameraPlace();
	Sky->SetActorLocationAndRotation(FMath::Lerp(From.GetLocation(), At, A) + FVector(0, 0, FMath::Sin(A * PI) * 500.f), FQuat::Slerp(From.GetRotation(), Down.Quaternion(), A));
	Sky->GetCameraComponent()->SetFieldOfView(FMath::Lerp(Car->CameraFov(), Fov, A));
	if (GetViewTarget() != Sky) SetViewTarget(Sky);
}
