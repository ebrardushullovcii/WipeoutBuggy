#include "RaceController.h"
#include "BuggyPawn.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "Misc/App.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceScreens.h"
#include "RaceSound.h"
#include "RoundGame.h"
#include "Widgets/SWeakWidget.h"

ARaceController::ARaceController()
{
	bShouldPerformFullTickWhenPaused = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ARaceController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController()) return;
	SAssignNew(Panel, SRaceScreens, this);
	SAssignNew(Holder, SWeakWidget).PossiblyNullContent(Panel);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(Holder.ToSharedRef(), 10);
	SetInputMode(FInputModeGameOnly());
}

void ARaceController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset(); Panel.Reset();
	Super::EndPlay(Reason);
}

ARaceDirector* ARaceController::GetRace() const
{
	const ARaceGameMode* M = GetWorld()->GetAuthGameMode<ARaceGameMode>();
	return M ? M->GetDirector() : nullptr;
}

void ARaceController::Stop(bool bOn)
{
	if (bOn == bStopped && Resume <= 0.f) return;
	ARaceDirector* Race = GetRace();
	if (Race && Race->GetSound()) Race->GetSound()->Say(bOn ? "ui_pause" : "ui_resume");
	bStopped = bOn;
	Resume = !bOn && ARoundGame::bCountDown && Race && Race->GetPhase() == ERacePhase::Race ? 1.8f : 0.f;
	if (bOn && Panel) Panel->Paused();
	SetPause(bOn || Resume > 0.f);
	// Keys that were down when the game paused must not stay stuck afterwards.
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
}

void ARaceController::Again()
{
	bStopped = false; Resume = 0.f;
	SetPause(false);
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
	if (ARaceDirector* Race = GetRace()) Race->Restart();
}

void ARaceController::GoOn()
{
	const FName To = GetRace() ? GetRace()->Course().OpensMap : NAME_None;
	SetPause(false);
	if (UProfile* Mine = UProfile::Get(this); Mine && ADriveMap::Exists(To))
	{
		// The map's sign is already on the right place the next time the menus open too.
		FMenuPick Pick = Mine->Loadout(); Pick.Map = To; Mine->Choose(Pick);
		if (ADriveMap::Travel(GetWorld(), To, true)) return;
	}
	Leave();
}

void ARaceController::Leave(bool bGarage)
{
	SMenuScreens::FirstPage = bGarage ? EMenu::Garage : EMenu::Map;
	SetPause(false);
	UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
}

bool ARaceController::InputKey(const FInputKeyEventArgs& Args)
{
	const bool bDown = Args.Event == IE_Pressed;
	if (bDown) bPadNow = Args.Key.IsGamepadKey();
	else if (Args.Key.IsGamepadKey() && FMath::Abs(Args.AmountDepressed) > 0.4f) bPadNow = true;
	if (bDown && Panel)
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
		else if ((K == EKeys::Escape || K == EKeys::Gamepad_Special_Right) && Resume <= 0.f) { Stop(true); return true; }
	}
	return Super::InputKey(Args);
}

void ARaceController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);
	if (!Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	if (Resume > 0.f) { Resume -= Real; if (Resume <= 0.f) { Resume = 0.f; SetPause(false); } }
	const bool bModal = Panel->IsModal();
	bShowMouseCursor = bModal && !bPadNow;
	CurrentMouseCursor = EMouseCursor::None; // the duck is the cursor
	if (!bModal) { StepWait = 0.f; return; }
	double X, Y;
	if (GetMousePosition(X, Y) && FVector2D::Distance(Mouse, FVector2D(X, Y)) > 1.5)
	{
		int32 Vx = 0, Vy = 0; GetViewportSize(Vx, Vy);
		Mouse = FVector2D(X, Y); bPadNow = false;
		Panel->MouseMoved(FVector2f(X, Y) * (1080.f / FMath::Max(Vy, 1)));
	}
	const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
	if (L.Size() < 0.45f) StepWait = 0.f;
	else if ((StepWait -= Real) <= 0.f) { Panel->Step(FMath::Abs(L.X) > FMath::Abs(L.Y) ? FVector2f(FMath::Sign(L.X), 0) : FVector2f(0, FMath::Sign(L.Y))); StepWait = 0.28f; }
}
