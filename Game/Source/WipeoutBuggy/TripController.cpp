// The player's hands in a trip: the same keys, mouse, gamepad, camera and rumble as in a round (RoundController.cpp), without the towers.
#include "RoadTrip.h"
#include "BuggyPawn.h"
#include "DriveCamera.h"
#include "Framework/Application/SlateApplication.h"
#include "GameSettings.h"
#include "LootField.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "PadRumble.h"
#include "TunePanel.h"

ATripController::ATripController()
{
	bShouldPerformFullTickWhenPaused = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ATripController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController()) return;
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float)
	{
		if (L.Impact > 3.f) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Landing, FMath::Clamp(L.Impact / 16.f, .15f, 1.f));
	});
	// A pad that runs out of battery stops the trip, like a round.
	Pads = IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(this, [this](EInputDeviceConnectionState Now, FPlatformUserId, FInputDeviceId Device)
	{
		if (Now == EInputDeviceConnectionState::Disconnected && bPadNow && Held.UsingPad(Device)) PauseAway();
	});
	if (FApp::IsUnattended() || !FSlateApplication::IsInitialized()) return;
	bWatchesWindow = true;
	Held.Woke(); // establish the sleep clock before play
	// Nobody should lose a trip to a doorbell: it waits when its window goes away.
	WindowFocus = FSlateApplication::Get().OnApplicationActivationStateChanged().AddWeakLambda(this, [this](const bool bActive)
	{
		if (!bActive) PauseAway();
	});
}

void ATripController::PauseAway()
{
	PadRumble::Stop(this);
	Held.Interrupt();
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
	ARoadTrip* Trip = ARoadTrip::In(GetWorld());
	if (Trip && !Trip->bSettling && !Trip->Test && Trip->Loot() && !Trip->Pages.WantsMouse(*Trip) && !Trip->Journey.IsBetween()) Trip->PauseTrip();
}

void ATripController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (WindowFocus.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(WindowFocus);
	if (Pads.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(Pads);
	PadRumble::Stop(this);
	Super::EndPlay(Reason);
}

bool ATripController::InputKey(const FInputKeyEventArgs& Args)
{
	const FKey& K = Args.Key;
	const bool bDown = Args.Event == IE_Pressed || Args.Event == IE_DoubleClick;
	Held.NoteInput(Args, bPadNow);
	if (K == EKeys::MouseX) Looked.X += Args.AmountDepressed; else if (K == EKeys::MouseY) Looked.Y += Args.AmountDepressed;
	ARoadTrip* Trip = ARoadTrip::In(GetWorld());
	if (!Trip || !Trip->Loot() || Trip->bSettling) return Super::InputKey(Args);
	const bool bPage = Trip->Pages.WantsMouse(*Trip);
	if (Held.Eats(Args, bPage, false)) return true;
	if (Trip->Pages.Settings.Input(K, Args.Event)) return K.IsAxis1D() || K.IsAxis2D() ? Super::InputKey(Args) : true;
	if (bDown)
	{
		// On a page the player's own buttons mean what they mean in a round: on the cards, at the end and in the menus.
		const FGameSettings& Set = FGameSettings::Get();
		const FKey Page = bPage ? Set.PageKey(K, Trip->Loot()->IsPicking() ? EButtonGroup::Chests : (Trip->IsOver() || Trip->bAtFinish) && !Trip->Pages.IsOpen() ? EButtonGroup::Results : EButtonGroup::Menus) : K;
		if (!Page.IsValid() || Trip->Press(Page)) return true;
		if (!bPage && Set.Uses(EAct::Camera, K)) { if (const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) FDriveCamera::Next(*Car); return true; }
	}
	// The sticks still have to reach the engine, or nobody could ask where they are.
	return bPage && !K.IsAxis1D() && !K.IsAxis2D() && Args.Event != IE_Released ? true : Super::InputKey(Args);
}

void ATripController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);
	ARoadTrip* Trip = ARoadTrip::In(GetWorld());
	ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Trip || !Car) return;
	// Somebody who looked at something else while a land was coming was gone before anything here could wait for them.
	if (bWatchesWindow && (Held.Woke() || (!FSlateApplication::Get().IsActive() && !UGameplayStatics::IsGamePaused(this)))) PauseAway();
	const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	const bool bTune = Tune && Tune->IsOpen(), bPage = Trip->Pages.WantsMouse(*Trip), bMouse = bTune || bPage;
	PadRumble::Tick(FApp::GetDeltaTime());
	if (Trip->News.CarHit > SeenHit && !bPage) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Hit);
	SeenHit = Trip->News.CarHit;
	BoostRest = FMath::Max(BoostRest - float(FApp::GetDeltaTime()), 0.f);
	const bool bBoost = !bPage && Car->GetState().bBoosting;
	if (bBoost && !bBoostWas && BoostRest <= 0.f) { PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Boost); BoostRest = .4f; }
	bBoostWas = bBoost;
	if (const float Want = FGameSettings::Live.Speed * Trip->Pace(); SeenSpeed != Want) { SeenSpeed = Want; UGameplayStatics::SetGlobalTimeDilation(this, SeenSpeed * UTunePanel::TimeScale); }
	// Whatever is still held when a page goes away drives on right away. A level comes every few seconds, so this is felt all the time.
	if (bPage != bPageWas) { bPageWas = bPage; if (bPage) PadRumble::Stop(this); Car->ForgetKeys(); FlushPressedKeys(); }
	const FBuggyInput Still = Held.Step(*this, bPage, false);
	Car->KeepHolding(Still);

	// The mouse comes free whenever something can be clicked.
	bShowMouseCursor = bTune || (bPage && !bPadNow);
	CurrentMouseCursor = EMouseCursor::Default;
	if (bMouse != bMouseFree)
	{
		bMouseFree = bMouse;
		if (bMouse) { Pointer.Open(bPadNow); FInputModeGameAndUI Free; Free.SetHideCursorDuringCapture(false); Free.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); SetInputMode(Free); }
		else SetInputMode(FInputModeGameOnly());
	}
	const FGameSettings& Set = FGameSettings::Get();
	const auto IsHeld = [&](EAct A) { return IsInputKeyDown(Set.KeyOf(A, false)) || IsInputKeyDown(Set.KeyOf(A, true)) || IsInputKeyDown(Set.KeyOf(A, FGameSettings::Mouse)); };
	Car->View.bAiming = false;
	Car->View.bCrowdKey = !bMouse && IsHeld(EAct::Watch);
	Car->View.bBehindKey = !bMouse && IsHeld(EAct::Behind);
	// The car may take a frame longer to look, so points add up until it does.
	Car->View.Mouse = bMouse ? FVector2f::ZeroVector : Car->View.Mouse + Looked;
	Car->View.Stick = bMouse ? FVector2f::ZeroVector : FVector2f(GetInputAnalogKeyState(Set.LookX()), GetInputAnalogKeyState(Set.LookY()));
	Looked = FVector2f::ZeroVector;

	if (!bPage) { StepWait = 0.f; bStickFree = false; return; }
	double X, Y;
	if (!(bTune && Tune->HasMouse()) && GetMousePosition(X, Y) && Pointer.Moved(FVector2D(X, Y)))
	{
		bPadNow = false;
		int32 Wide = 0, High = 0; GetViewportSize(Wide, High);
		Trip->Pages.MouseMoved(*Trip, FVector2f(X, Y) / FMath::Max(High / 1080.f, .01f));
	}
	// The stick steps from choice to choice. What it still holds from driving must not: it has to be let go once.
	const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
	if (L.Size() < .45f) { StepWait = 0.f; bStickFree = true; }
	else if (bStickFree && (StepWait -= FMath::Min(FApp::GetDeltaTime(), .05)) <= 0.f)
	{
		StepWait = .2f;
		const FKey Way = FMath::Abs(L.X) > FMath::Abs(L.Y) ? (L.X > 0.f ? EKeys::Gamepad_DPad_Right : EKeys::Gamepad_DPad_Left) : L.Y > 0.f ? EKeys::Gamepad_DPad_Down : EKeys::Gamepad_DPad_Up;
		if (!Trip->Pages.Settings.Input(Way, IE_Pressed)) Trip->Press(Way);
	}
}
