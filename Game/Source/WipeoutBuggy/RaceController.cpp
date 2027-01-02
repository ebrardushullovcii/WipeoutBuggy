#include "RaceController.h"
#include "BuggyPawn.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameSettings.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "MenuTogether.h"
#include "Profile.h"
#include "Misc/App.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "ShaderPrep.h"
#include "RaceGameMode.h"
#include "RaceScreens.h"
#include "RaceSound.h"
#include "TunePanel.h"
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
	if (FRaceNet::Now()) FTogether::OpensFor(this);
	if (FApp::IsUnattended()) return;
	// Nobody should lose a race to a doorbell: it waits when its window or the gamepad is gone.
	bWatchesWindow = true;
	Held.Woke(); // establish the sleep clock before play
	WindowFocus = FSlateApplication::Get().OnApplicationActivationStateChanged().AddWeakLambda(this, [this](const bool bActive) { if (!bActive) PauseForWindow(TEXT("lost the front")); });
	Pads = IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(this, [this](EInputDeviceConnectionState Now, FPlatformUserId, FInputDeviceId Device)
	{
		if (Now == EInputDeviceConnectionState::Disconnected && bPadNow && Held.UsingPad(Device)) PauseForPad();
	});
}

void ARaceController::PauseForPad()
{
	ReleaseControls();
	Stop(true);
	bPadGone = bStopped;
}

void ARaceController::ReleaseControls()
{
	Held.Interrupt();
	Looked = FVector2f::ZeroVector;
	if (Panel) Panel->SettingsInput(EKeys::LeftMouseButton, IE_Released);
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
}

void ARaceController::PauseForWindow(const TCHAR* Why)
{
	ReleaseControls();
	if (FRaceNet::Now()) return; // the others drive on, and so does the race
	const bool bWas = bStopped;
	Stop(true);
	// The PC's tests of Alt+Tab look for this line.
	if (bStopped && !bWas) UE_LOG(LogTemp, Display, TEXT("Race paused: the window %s"), Why);
}

void ARaceController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (WindowFocus.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(WindowFocus);
	if (Pads.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(Pads);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset(); Panel.Reset();
	Super::EndPlay(Reason);
}

ARaceDirector* ARaceController::GetRace() const
{
	const ARaceGameMode* M = GetWorld()->GetAuthGameMode<ARaceGameMode>();
	return M ? M->GetDirector() : nullptr;
}

void ARaceController::Stop(bool bOn, bool bAskAgain)
{
	if (bOn == bStopped && Resume <= 0.f) return;
	ARaceDirector* Race = GetRace();
	if (bOn && Race && Race->GetPhase() == ERacePhase::Done) return; // it is over and paid, there is nothing to pause
	if (Race && Race->GetSound()) Race->GetSound()->Say(bOn ? "ui_pause" : "ui_resume");
	bStopped = bOn;
	if (!bOn) bPadGone = false;
	const bool bOnline = FRaceNet::Now() != nullptr;
	Resume = !bOn && !bOnline && FGameSettings::Live.bCountdown && Race && Race->GetPhase() == ERacePhase::Race ? 1.8f : 0.f;
	if (bOn && Panel) Panel->Paused(bAskAgain);
	// Online nothing stops: the menu opens, and the car rolls on.
	if (!bOnline) SetPause(bOn || Resume > 0.f);
	if (!bOnline && Race && Race->GetSound()) Race->GetSound()->Hold(bOn || Resume > 0.f);
	// Keys that were down when the game paused must not stay stuck afterwards.
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
}

int32 ARaceController::AgainLeft() const
{
	const UProfile* Mine = UProfile::Get(this);
	const ARaceDirector* Race = GetRace();
	if (FRaceClub::Now.For != ERaceFor::Cup || !Mine || !Race || Race->IsTest()) return 99;
	const FRaceCupRun Cup = FRaceClub::Run(*Mine);
	return Cup.IsOn() && Cup.Again > 0 ? Cup.Again : -1;
}

void ARaceController::Again()
{
	if (FRaceNet::Now()) return;
	if (AgainLeft() < 99)
	{
		// Before GO nothing has happened yet, so that costs nothing.
		UProfile* Mine = UProfile::Get(this);
		const ARaceDirector* Race = GetRace();
		if (Race->GetPhase() != ERacePhase::Count && !FRaceClub::DriveAgain(*Mine, Race->HasSettled()))
		{
			if (Race->GetSound()) Race->GetSound()->Say("ui_denied");
			return;
		}
	}
	if (Panel) Panel->ForgetClub();
	bPadGone = bStopped = false; Resume = 0.f;
	SetPause(false);
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
	if (ARaceDirector* Race = GetRace()) { if (Race->GetSound()) Race->GetSound()->Hold(false); Race->Restart(); }
}

void ARaceController::GoOn()
{
	const FName To = GetRace() ? GetRace()->Course().OpensMap : NAME_None;
	SetPause(false);
	if (UProfile* Mine = UProfile::Get(this); Mine && Mine->CanUse("Map", To))
	{
		// Arrival picks this map. Only remember it once the player accepts replacing any waiting round.
		if (ADriveMap::Travel(GetWorld(), To, true)) return;
	}
	Leave();
}

void ARaceController::GoRace(FName Race)
{
	SetPause(false);
	FRaceClub::Next.Reset();
	UGameplayStatics::OpenLevel(this, FName(*FRaceData::Get().Track(Race).Level()));
}

void ARaceController::LeaveTogether(bool bToLobby)
{
	FRaceNet& Net = FRaceNet::Get();
	if (!bToLobby) { Net.Leave(); Leave(); return; }
	Net.Busy();
	Net.BackToLobby();
	SMenuScreens::FirstPage = EMenu::Together;
	UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
}

void ARaceController::AgainTogether()
{
	FRaceNet& Net = FRaceNet::Get();
	if (!Net.IsHost()) return;
	Net.BackToLobby();
	FRaceSetup Race = Net.GetSetup();
	++Race.Seed;
	Net.ChangeSetup(Race);
	Net.Start();
}

void ARaceController::GoClub(const FRaceStart& Race)
{
	SetPause(false);
	FRaceClub::Next = Race;
	UGameplayStatics::OpenLevel(this, FName(*Race.Setup.Level()));
}

void ARaceController::Leave(bool bGarage)
{
	FRaceNet::Get().Leave();
	if (GetRace()) SMenuScreens::LastRace = GetRace()->Course().Name;
	SMenuScreens::FirstPage = bGarage ? EMenu::Garage : FRaceClub::IsOn() ? EMenu::Races : EMenu::Map;
	if (FRaceClub::IsOn()) SMenuScreens::LastRace = NAME_None;
	SetPause(false);
	UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
}

bool ARaceController::MayLook() const
{
	const ARaceDirector* Race = GetRace();
	return Race && Race->GetPhase() != ERacePhase::Done && !bStopped;
}

void ARaceController::LookAround(bool bMayLook)
{
	const FVector2f By = Looked;
	Looked = FVector2f::ZeroVector;
	ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car) return;
	const FGameSettings& Set = FGameSettings::Get();
	Car->View.bBehindKey = bMayLook && (IsInputKeyDown(Set.KeyOf(EAct::Behind, false)) || IsInputKeyDown(Set.KeyOf(EAct::Behind, true)) || (Set.KeyOf(EAct::Behind, FGameSettings::Mouse).IsValid() && IsInputKeyDown(Set.KeyOf(EAct::Behind, FGameSettings::Mouse))));
	// The car may take a frame longer to look, so points add up until it does.
	Car->View.Mouse = bMayLook ? Car->View.Mouse + By : FVector2f::ZeroVector;
	Car->View.Stick = bMayLook ? FVector2f(GetInputAnalogKeyState(FGameSettings::Get().LookX()), GetInputAnalogKeyState(FGameSettings::Get().LookY())) : FVector2f::ZeroVector;
}

bool ARaceController::InputKey(const FInputKeyEventArgs& Args)
{
	if (bWatchesWindow && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive()) return true;
	if (Args.Key == EKeys::MouseX) Looked.X += Args.AmountDepressed; else if (Args.Key == EKeys::MouseY) Looked.Y += Args.AmountDepressed;
	const bool bDown = Args.Event == IE_Pressed || Args.Event == IE_DoubleClick;
	Held.NoteInput(Args, bPadNow);
	if (Held.Eats(Args, Panel && Panel->IsModal(), true)) return true;
	// Sticks still have to reach the engine, or the page could not ask where they are.
	if (Panel && Panel->SettingsInput(Args.Key, Args.Event)) return Args.Key.IsAxis1D() || Args.Key.IsAxis2D() ? Super::InputKey(Args) : true;
	if (bDown && Panel)
	{
		const FKey K = Panel->IsModal() ? FGameSettings::Get().PageKey(Args.Key) : Args.Key;
		if (Panel->IsModal())
		{
			if (K == EKeys::LeftMouseButton) { Panel->Click(); return true; }
			const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
				: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
			if (!Way.IsZero()) { Panel->Step(Way); return true; }
			if (Panel->Press(K)) return true;
		}
		else if ((K == EKeys::Escape || K == EKeys::Gamepad_Special_Right) && Resume <= 0.f) { Stop(true); return true; }
		else if (const FGameSettings& Set = FGameSettings::Get(); Resume <= 0.f && (Set.Uses(EAct::Camera, K)))
		{
			if (const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) FDriveCamera::Next(*Car);
			return true;
		}
	}
	return Super::InputKey(Args);
}

void ARaceController::PlayerTick(float Dt)
{
	if (bWatchesWindow && Held.Woke()) PauseForWindow(TEXT("returned from sleep"));
	Super::PlayerTick(Dt);
	// A player can spend the rest of the session racing without visiting a defense menu.
	if (UProfile* Mine = UProfile::Get(this)) Mine->TryAgain(FMath::Min(FApp::GetDeltaTime(), .05));
	if (GetRace()) FShaderPrep::StepRace(GetWorld()); // before anybody else in this picture asks
	if (!Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	// The window only tells when it goes away. Somebody who looked at something else while the race loaded was gone before that, so the race waits for them too.
	if (bWatchesWindow && !bStopped && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive()) PauseForWindow(TEXT("was away while loading"));
	if (Resume > 0.f) { Resume -= Real; if (Resume <= 0.f) { Resume = 0.f; SetPause(false); if (GetRace() && GetRace()->GetSound()) GetRace()->GetSound()->Hold(false); } }
	const bool bModal = Panel->IsModal();
	// The duck marks the choice, and the mouse keeps its normal pointer wherever it can do something. Only driving and gamepads go without.
	const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	const bool bTune = Tune && Tune->IsOpen(), bMouse = bTune || bModal;
	bShowMouseCursor = bTune || (bModal && !bPadNow);
	CurrentMouseCursor = EMouseCursor::Default;
	if (bMouse != bMouseInMenus)
	{
		// While driving, the engine holds on to the mouse and hides it. In menus it has to let go completely.
		bMouseInMenus = bMouse;
		if (bMouse) Pointer.Open(bPadNow);
		if (bMouse) { FInputModeGameAndUI Free; Free.SetHideCursorDuringCapture(false); Free.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); SetInputMode(Free); }
		else SetInputMode(FInputModeGameOnly());
	}
	{
		const FBuggyInput Still = Held.Step(*this, bModal, true);
		// Not before the player may really drive.
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->KeepHolding(Resume > 0.f ? FBuggyInput() : Still);
	}
	LookAround(!bMouse && MayLook() && Resume <= 0.f);
	if (!bModal) { StepWait = 0.f; bStickFree = false; return; }
	double X, Y;
	if (!(bTune && Tune->HasMouse()) && GetMousePosition(X, Y) && Pointer.Moved(FVector2D(X, Y)))
	{
		int32 Vx = 0, Vy = 0; GetViewportSize(Vx, Vy);
		bPadNow = false;
		Panel->MouseMoved(FVector2f(X, Y) * (1080.f / FMath::Max(Vy, 1)));
	}
	const FVector2f L(GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
	// What the stick still holds from driving must not walk the duck: it steps once it was let go.
	if (L.Size() < 0.45f) { StepWait = 0.f; bStickFree = true; }
	else if (bStickFree && (StepWait -= Real) <= 0.f) { Panel->Step(FMath::Abs(L.X) > FMath::Abs(L.Y) ? FVector2f(FMath::Sign(L.X), 0) : FVector2f(0, FMath::Sign(L.Y))); StepWait = 0.28f; }
}
