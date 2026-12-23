#include "RoundController.h"
#include "BuggySim.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameSettings.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "Widgets/SWeakWidget.h"

ARoundController::ARoundController()
{
	bShouldPerformFullTickWhenPaused = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ARoundController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController()) return;
	// Test rounds play right away. Everyone else starts on the title.
	FString Test;
	const bool bMenus = !FParse::Value(FCommandLine::Get(), TEXT("RoundTest="), Test);
	Round = GetWorld()->SpawnActorDeferred<ARoundGame>(ARoundGame::StaticClass(), FTransform::Identity);
	if (bMenus) Round->Mood = 2;
	Round->FinishSpawning(FTransform::Identity);
	Sky = GetWorld()->SpawnActor<ACameraActor>();
	Sky->SetTickableWhenPaused(true);
	Sky->GetCameraComponent()->bConstrainAspectRatio = false;
	SAssignNew(Panel, SRoundScreens, this);
	SAssignNew(Holder, SWeakWidget).PossiblyNullContent(Panel);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(Holder.ToSharedRef(), 10);
	SetInputMode(FInputModeGameOnly());
	if (!bMenus) return;
	FGameSettings::Get().Start(GetWorld());
	SAssignNew(Menus, SMenuScreens, this);
	SAssignNew(MenuHolder, SWeakWidget).PossiblyNullContent(Menus);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(MenuHolder.ToSharedRef(), 11);
	Menus->Open(EMenu::Title);
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float)
	{
		if (bPadNow && L.Impact > 3.f) PlayDynamicForceFeedback(FMath::Clamp(L.Impact / 16.f, .1f, 1.f) * FGameSettings::Live.Vibration, .16f, true, true, true, true);
	});
	if (FApp::IsUnattended()) return;
	// Nobody should lose a round to a doorbell: the game waits when its window or the gamepad is gone.
	Focus = FSlateApplication::Get().OnApplicationActivationStateChanged().AddWeakLambda(this, [this](const bool bActive) { if (!bActive && Menus) Menus->PauseGame(); });
	Pads = IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(this, [this](EInputDeviceConnectionState Now, FPlatformUserId, FInputDeviceId) { if (Now == EInputDeviceConnectionState::Disconnected && bPadNow && Menus) Menus->PauseGame(true); });
}

void ARoundController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Menus) Menus->SaveUnfinished();
	if (Focus.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(Focus);
	if (Pads.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(Pads);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport())
	{
		V->bDisableWorldRendering = false;
		if (Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
		if (MenuHolder) V->RemoveViewportWidgetContent(MenuHolder.ToSharedRef());
	}
	Holder.Reset(); Panel.Reset(); MenuHolder.Reset(); Menus.Reset();
	Super::EndPlay(Reason);
}

float ARoundController::ViewScale() const
{
	int32 X = 0, Y = 0;
	GetViewportSize(X, Y);
	return Y > 0 ? Y / 1080.f : 1.f;
}

bool ARoundController::InputKey(const FInputKeyEventArgs& Args)
{
	const bool bDown = Args.Event == IE_Pressed;
	if (bDown) bPadNow = Args.Key.IsGamepadKey();
	else if (Args.Key.IsGamepadKey() && FMath::Abs(Args.AmountDepressed) > 0.4f) bPadNow = true;
	const FGameSettings& Set = FGameSettings::Get();
	if (Menus && Round)
	{
		if (Args.Event == IE_Released && Args.Key == EKeys::LeftMouseButton) Menus->MouseUp();
		if (Menus->IsOpen())
		{
			if (bDown || Args.Event == IE_Repeat) Menus->Press(Args.Key, Args.Event == IE_Repeat);
			// Sticks still have to reach the engine, or nobody could ask where they are.
			return Args.Key.IsAxis1D() || Args.Key.IsAxis2D() ? Super::InputKey(Args) : true;
		}
		if (Menus->IsCounting()) return Super::InputKey(Args);
		const bool bEsc = Args.Key == EKeys::Escape, bMenuKey = Args.Key == EKeys::Gamepad_Special_Right;
		if (bDown && (bEsc || bMenuKey) && !Round->IsOver() && !(bEsc && Round->IsBuilding() && Panel && Panel->HasSomethingOpen())) { Menus->PauseGame(); return true; }
	}
	if (bDown && Round && Panel)
	{
		const FKey& K = Args.Key;
		if (Panel->IsModal())
		{
			if (K == EKeys::LeftMouseButton) { Panel->Click(); return true; }
			const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
				: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
			if (!Way.IsZero()) { Panel->Step(Way); return true; }
			if (Panel->Press(K)) return true;
		}
		else if (!Round->IsOver())
		{
			if (K == Set.KeyOf(EAct::Build, false) || K == Set.KeyOf(EAct::Build, true)) { Round->SetBuilding(true); return true; }
			if (K == Set.KeyOf(EAct::Wave, false) || K == Set.KeyOf(EAct::Wave, true)) { if (Round->CanStartWave()) Round->StartWave(); return true; }
			if (Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == 0 && !Round->HasSetup())
			{
				// Before the first wave: how hard, and which buggy. Both start the round over, which costs nothing yet.
				if (K == EKeys::One || K == EKeys::Gamepad_DPad_Left) { Round->NextDifficulty(); Round->Restart(); Round->Noise2D("Click"); return true; }
				if (K == EKeys::Two || K == EKeys::Gamepad_DPad_Right) { Round->SetStage(Round->Stage() + 1); Round->Restart(); Round->Noise2D("Click"); return true; }
			}
			if (K == EKeys::H || !Menus && K == EKeys::Gamepad_Special_Right) { Panel->ToggleHelp(); return true; }
		}
	}
	return Super::InputKey(Args);
}

void ARoundController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);
	if (!Round || !Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	const bool bBuild = Round->IsBuilding();
	if (bBuild != bWasBuilding)
	{
		bWasBuilding = bBuild;
		if (bBuild) Panel->Opened();
		// Keys that were down when the game paused must not stay stuck afterwards.
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
		FlushPressedKeys();
		if (!bBuild && Menus && !Menus->IsOpen()) Menus->CountDown();
	}
	const bool bMenu = Menus && Menus->IsOpen();
	if (Menus)
	{
		Menus->Watch(Real);
		// Being hit shakes the gamepad, and the player's own game speed counts for the whole round.
		if (Round->News.CarHit > SeenHit && bPadNow) PlayDynamicForceFeedback(.55f * FGameSettings::Live.Vibration, .12f, true, false, true, false);
		SeenHit = Round->News.CarHit;
		if (SeenSpeed != FGameSettings::Live.Speed) { SeenSpeed = FGameSettings::Live.Speed; UGameplayStatics::SetGlobalTimeDilation(this, SeenSpeed); }
	}
	const bool bModal = bMenu || Panel->IsModal();
	// The duck is the cursor.
	bShowMouseCursor = bModal && !bPadNow;
	CurrentMouseCursor = EMouseCursor::None;
	double X, Y;
	if (bModal && GetMousePosition(X, Y))
	{
		if (FVector2D::Distance(Mouse, FVector2D(X, Y)) > 1.5) { Mouse = FVector2D(X, Y); bPadNow = false; if (bMenu) Menus->MouseMoved(FVector2f(X, Y)); else Panel->MouseMoved(FVector2f(X, Y)); }
	}
	if (bModal)
	{
		// The stick steps from choice to choice, faster while it is held.
		const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
		if (L.Size() < 0.45f) StepWait = 0.f;
		else { if (StepWait <= 0.f) { const FVector2f Way = FMath::Abs(L.X) > FMath::Abs(L.Y) ? FVector2f(FMath::Sign(L.X), 0) : FVector2f(0, FMath::Sign(L.Y)); if (bMenu) Menus->Step(Way); else Panel->Step(Way); StepWait = StepWait == 0.f ? 0.32f : 0.13f; } StepWait -= Real; if (StepWait == 0.f) StepWait = -0.001f; }
		FVector2f Pan(GetInputAnalogKeyState(EKeys::Gamepad_RightX), -GetInputAnalogKeyState(EKeys::Gamepad_RightY));
		if (Pan.Size() < 0.2f) Pan = FVector2f::ZeroVector;
		if (bBuild && !bMenu && !bPadNow && !Panel->IsBoardOpen())
		{
			// Mouse at the edge of the screen moves the map.
			int32 W = 0, H = 0; GetViewportSize(W, H);
			if (W > 0 && Mouse.X > 0) { Pan.X += Mouse.X < 14 ? -1.f : Mouse.X > W - 14 ? 1.f : 0.f; Pan.Y += Mouse.Y < 14 ? -1.f : Mouse.Y > H - 14 ? 1.f : 0.f; }
		}
		Panel->Pan(Pan);
	}
	else StepWait = 0.f;
	MoveView(Real);
}

void ARoundController::MoveView(float Dt)
{
	const bool bBuild = Round->IsBuilding();
	Lift = FMath::FInterpConstantTo(Lift, bBuild ? 1.f : 0.f, Dt, bBuild ? 2.6f : 3.4f);
	const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car || !Sky) return;
	if (Lift <= 0.f) { if (GetViewTarget() != GetPawn()) SetViewTarget(GetPawn()); return; }
	FVector Focus; float Distance, Yaw; FVector2f Shift;
	Panel->BuildView(Focus, Distance, Yaw, Shift);
	if (Lift < 0.06f) { SkyAt = Focus; SkyDistance = Distance; SkyShift = Shift; }
	SkyAt = FMath::VInterpTo(SkyAt, Focus, Dt, 7.f);
	SkyDistance = FMath::FInterpTo(SkyDistance, Distance, Dt, 6.f);
	SkyShift.X = FMath::FInterpTo(SkyShift.X, Shift.X, Dt, 6.f);
	const float Close = FMath::Clamp((11500.f - SkyDistance) / 7300.f, 0.f, 1.f);
	const FRotator Down(FMath::Lerp(-58.f, -24.f, Close), Yaw, 0.f);
	const float Fov = 50.f;
	// Moving the camera sideways puts the tower beside the board instead of behind it.
	const FVector Side = FRotationMatrix(Down).GetUnitAxis(EAxis::Y) * (-SkyShift.X * 2.f * SkyDistance * FMath::Tan(FMath::DegreesToRadians(Fov * 0.5f)));
	const FVector At = SkyAt - Down.Vector() * SkyDistance + Side;
	const float A = FMath::InterpEaseInOut(0.f, 1.f, Lift, 2.4f);
	const FTransform From = Car->CameraPlace();
	Sky->SetActorLocationAndRotation(FMath::Lerp(From.GetLocation(), At, A) + FVector(0, 0, FMath::Sin(A * PI) * 500.f), FQuat::Slerp(From.GetRotation(), Down.Quaternion(), A));
	Sky->GetCameraComponent()->SetFieldOfView(FMath::Lerp(Car->CameraFov(), Fov, A));
	if (GetViewTarget() != Sky) SetViewTarget(Sky);
}
