#include "RoundController.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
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
	Round = GetWorld()->SpawnActor<ARoundGame>();
	Sky = GetWorld()->SpawnActor<ACameraActor>();
	Sky->SetTickableWhenPaused(true);
	Sky->GetCameraComponent()->bConstrainAspectRatio = false;
	SAssignNew(Panel, SRoundScreens, this);
	SAssignNew(Holder, SWeakWidget).PossiblyNullContent(Panel);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(Holder.ToSharedRef(), 10);
	SetInputMode(FInputModeGameOnly());
}

void ARoundController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset(); Panel.Reset();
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
	if (bDown && Round && Panel)
	{
		const FKey& K = Args.Key;
		if (Panel->IsModal())
		{
			if (Panel->IsMapOpen())
			{
				if (K == EKeys::MouseScrollUp || K == EKeys::MouseScrollDown) { Panel->ZoomBy(K == EKeys::MouseScrollUp ? 0.86f : 1.16f); return true; }
				// Pressing may be the start of a drag, so on the map a click counts when the button comes up again.
				if (K == EKeys::LeftMouseButton || K == EKeys::MiddleMouseButton) { bDrag = true; Dragged = 0.f; return true; }
				if (K == EKeys::W || K == EKeys::A || K == EKeys::S || K == EKeys::D) return Super::InputKey(Args); // these move the view, see PlayerTick
			}
			if (K == EKeys::LeftMouseButton) { Panel->Click(); return true; }
			const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
				: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
			if (!Way.IsZero()) { Panel->Step(Way); return true; }
			if (Panel->Press(K)) return true;
		}
		else if (!Round->IsOver())
		{
			if (K == EKeys::B || K == EKeys::Gamepad_FaceButton_Top) { Round->SetBuilding(true); return true; }
			if (K == EKeys::Enter || K == EKeys::Gamepad_Special_Left) { if (Round->CanStartWave()) Round->StartWave(); return true; }
			if (Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == 0)
			{
				// Before the first wave: how hard, and which buggy. Both start the round over, which costs nothing yet.
				if (K == EKeys::One || K == EKeys::Gamepad_DPad_Left) { Round->NextDifficulty(); Round->Restart(); Round->Noise2D("Click"); return true; }
				if (K == EKeys::Two || K == EKeys::Gamepad_DPad_Right) { Round->SetStage(Round->Stage() + 1); Round->Restart(); Round->Noise2D("Click"); return true; }
			}
			if (K == EKeys::Escape || K == EKeys::Gamepad_Special_Right) { Round->SetPaused(true); return true; }
			if (K == EKeys::H) { Panel->ToggleHelp(); return true; }
		}
	}
	if (Args.Event == IE_Released && bDrag && (Args.Key == EKeys::LeftMouseButton || Args.Key == EKeys::MiddleMouseButton))
	{
		bDrag = false;
		if (Dragged < 9.f && Args.Key == EKeys::LeftMouseButton && Panel && Panel->IsModal()) Panel->Click();
	}
	return Super::InputKey(Args);
}

void ARoundController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);
	if (!Round || !Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	const bool bBuild = Round->IsBuilding(), bStop = bBuild || Round->IsPaused();
	if (bBuild && !bWasBuilding) Panel->Opened();
	bWasBuilding = bBuild;
	if (bStop != bWasStopped)
	{
		bWasStopped = bStop;
		// Keys that were down when the game paused must not stay stuck afterwards.
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
		FlushPressedKeys();
	}
	if (Round->IsPicking() != bWasPicking)
	{
		// Unlike a pause this happens while driving, so whatever the player still holds down afterwards counts right away.
		bWasPicking = Round->IsPicking();
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	}
	const bool bModal = Panel->IsModal();
	// The duck is the cursor.
	bShowMouseCursor = bModal && !bPadNow;
	CurrentMouseCursor = EMouseCursor::None;
	double X, Y;
	if (bModal && GetMousePosition(X, Y))
	{
		if (FVector2D::Distance(Mouse, FVector2D(X, Y)) > 1.5) {
			const FVector2D By = FVector2D(X, Y) - Mouse;
			Mouse = FVector2D(X, Y); bPadNow = false;
			if (bDrag) { Dragged += By.Size(); if (Dragged >= 9.f && Panel->IsMapOpen()) Panel->Drag(FVector2f(By)); }
			else Panel->MouseMoved(FVector2f(X, Y));
		}
	}
	if (bModal)
	{
		// The stick steps from choice to choice, faster while it is held.
		const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
		if (L.Size() < 0.45f) StepWait = 0.f;
		else { if (StepWait <= 0.f) { Panel->Step(FMath::Abs(L.X) > FMath::Abs(L.Y) ? FVector2f(FMath::Sign(L.X), 0) : FVector2f(0, FMath::Sign(L.Y))); StepWait = StepWait == 0.f ? 0.32f : 0.13f; } StepWait -= Real; if (StepWait == 0.f) StepWait = -0.001f; }
		FVector2f Pan(GetInputAnalogKeyState(EKeys::Gamepad_RightX), -GetInputAnalogKeyState(EKeys::Gamepad_RightY));
		if (Pan.Size() < 0.2f) Pan = FVector2f::ZeroVector;
		if (Panel->IsMapOpen())
		{
			const auto Down = [this](const FKey& K) { return IsInputKeyDown(K) ? 1.f : 0.f; };
			Pan += FVector2f(Down(EKeys::D) - Down(EKeys::A), Down(EKeys::S) - Down(EKeys::W));
			const float Pull = GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis) - GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis);
			if (FMath::Abs(Pull) > 0.1f) Panel->ZoomBy(1.f + Pull * Real * 1.4f);
		}
		if (bBuild && !bPadNow && !bDrag && !Panel->IsBoardOpen())
		{
			// Mouse at the edge of the screen moves the map.
			int32 W = 0, H = 0; GetViewportSize(W, H);
			if (W > 0 && Mouse.X > 0) { Pan.X += Mouse.X < 14 ? -1.f : Mouse.X > W - 14 ? 1.f : 0.f; Pan.Y += Mouse.Y < 14 ? -1.f : Mouse.Y > H - 14 ? 1.f : 0.f; }
		}
		Panel->Pan(Pan);
	}
	else { StepWait = 0.f; bDrag = false; }
	if (!bOwnView) MoveView(Real);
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
	const FRotator Down(FMath::Lerp(FMath::GetMappedRangeValueClamped(FVector2f(11500.f, 30000.f), FVector2f(-58.f, -64.f), SkyDistance), -24.f, Close), Yaw, 0.f);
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
