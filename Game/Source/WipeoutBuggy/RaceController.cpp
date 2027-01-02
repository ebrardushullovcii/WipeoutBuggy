#include "RaceController.h"
#include "Phone.h"
#include "PhoneApp.h"
#include "BuggyPawn.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "PhoneHeat.h"
#include "Fingers.h"
#include "WorldOff.h"
#include "TouchControls.h"
#include "GameSettings.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "MenuTogether.h"
#include "PadRumble.h"
#include "Profile.h"
#include "Misc/App.h"
#include "Misc/CoreDelegates.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "ShaderPrep.h"
#include "RaceGameMode.h"
#include "RaceScreens.h"
#include "RaceSound.h"
#include "Trophies.h"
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
	if (Fingers::Has())
	{
		SAssignNew(Touch, STouchControls, this);
		SAssignNew(TouchHolder, SWeakWidget).PossiblyNullContent(Touch);
		if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(TouchHolder.ToSharedRef(), 12);
	}
	BindCarRumble();
	if (FApp::IsUnattended()) return;
	// Nobody should lose a race to a doorbell: it waits when its window or the gamepad is gone.
	bWatchesWindow = true;
	Held.Woke(); // establish the sleep clock before play
	if (Fingers::Has())
	{
		FPhoneApp::Init();
		FPhoneApp::SyncPadStyle();
		if (FPhoneApp::HasPad()) { bPadNow = true; Fingers::Note(true); }
		Deactivates = FCoreDelegates::ApplicationWillDeactivateDelegate.AddWeakLambda(this, [this] { PhoneLeaves(false); });
		Leaves = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddWeakLambda(this, [this] { PhoneLeaves(true); });
		TWeakObjectPtr<ARaceController> WeakThis = this;
		FPhoneApp::SetSaveHook([WeakThis] { if (ARaceController* C = WeakThis.Get()) C->PhoneSaves(); });
	}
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
				if (Touch) Touch->LetGo();
			}
			return;
		}
		if (Now == EInputDeviceConnectionState::Disconnected)
		{
			const ARaceDirector* Race = GetRace();
			const bool bLostAllPhonePads = Fingers::Has() && !FPhoneApp::HasPad();
			const bool bPhoneLostPad = bLostAllPhonePads && !bStopped && (!Race || Race->GetPhase() != ERacePhase::Done);
			if (bPhoneLostPad || (bPadNow && Held.UsingPad(Device))) PauseForPad();
			else if (bLostAllPhonePads) { bPadNow = false; Fingers::Note(false); }
		}
	});
}

void ARaceController::PhoneSaves()
{
	if (UProfile* Mine = UProfile::Get(this)) Mine->Keep();
	FTrophies::Get().Keep(false); // the phone may end the game without another word
	if (const ARaceDirector* Race = GetRace(); Race && !Race->FromMoment() && !Race->Course().Name.IsNone())
	{
		if (!FRaceNet::Now() && Race->GetPhase() != ERacePhase::Done) FRaceResume::Get().Keep(Race->Course().Name);
		else FRaceResume::Get().Clear();
	}
}

void ARaceController::PhoneLeaves(bool bGone)
{
	Fingers::Reset();
	Phone::Shake(0.f, 0.f, 0.f);
	if (!bStopped) PauseForWindow(TEXT("belongs to another app"));
	PhoneSaves();
	if (bGone) UE_LOG(LogTemp, Display, TEXT("The app went away during a race. Resume race: %s"), *FRaceResume::Get().Pending().ToString());
}

void ARaceController::PauseForPad()
{
	ReleaseControls();
	if (Fingers::Has() && !FPhoneApp::HasPad()) { bPadNow = false; Fingers::Note(false); }
	Stop(true);
	bPadGone = bStopped;
}

void ARaceController::BindCarRumble()
{
	ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car || BoundCar.Get() == Car) return;
	BoundCar = Car;
	Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float)
	{
		if (L.Impact > 3.f) PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Landing, FMath::Clamp(L.Impact / 16.f, .15f, 1.f));
	});
}

void ARaceController::ReleaseControls()
{
	PadRumble::Stop(this);
	Held.Interrupt();
	Fingers::Reset();
	PageFinger = INDEX_NONE;
	if (Touch) Touch->LetGo();
	Looked = FVector2f::ZeroVector;
	if (Panel) { Panel->SettingsInput(EKeys::LeftMouseButton, IE_Released); Panel->LetGo(); }
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
	FWorldOff::Update(GetWorld());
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
	PadRumble::Stop(this);
	FPhoneApp::SetPlaying(false);
	if (Deactivates.IsValid()) FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(Deactivates);
	if (Leaves.IsValid()) FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(Leaves);
	if (Fingers::Has()) FPhoneApp::SetSaveHook(nullptr);
	if (WindowFocus.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(WindowFocus);
	if (Pads.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(Pads);
	if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && TouchHolder) V->RemoveViewportWidgetContent(TouchHolder.ToSharedRef());
	FWorldOff::Reset();
	TouchHolder.Reset(); Touch.Reset(); Holder.Reset(); Panel.Reset();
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
	if (bOn) PadRumble::Stop(this);
	// Online nothing stops: the menu opens, and the car rolls on.
	if (!bOnline) SetPause(bOn || Resume > 0.f);
	if (!bOnline && Race && Race->GetSound()) Race->GetSound()->Hold(bOn || Resume > 0.f);
	// Keys that were down when the game paused must not stay stuck afterwards.
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
	FlushPressedKeys();
	FWorldOff::Update(GetWorld());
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
	PadRumble::Stop(this);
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
	FWorldOff::Update(GetWorld());
}

void ARaceController::ForgetResume()
{
	if (const ARaceDirector* Race = GetRace(); Race && Race->FromMoment()) return;
	FRaceResume::Get().Clear();
}

void ARaceController::LeaveTogether(bool bToLobby)
{
	FRaceNet& Net = FRaceNet::Get();
	if (!bToLobby) { Net.Leave(); Leave(); return; }
	// The host's game drives the Tank Chasers and ends the race for everybody, so it stays until they are home.
	if (const ARaceDirector* Race = GetRace(); Race && Net.IsHost() && Net.AnyoneDriving(*Race)) { if (Race->GetSound()) Race->GetSound()->Say("ui_denied"); return; }
	Net.BackToLobby();
	Net.Busy();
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
	PadRumble::Stop(this);
	ForgetResume();
	SetPause(false);
	FRaceClub::Next = Race;
	UGameplayStatics::OpenLevel(this, FName(*Race.Setup.Level()));
}

void ARaceController::Leave(bool bGarage)
{
	// Before GO nothing has happened yet, and after the finish the race is in the cup already. A crash or a closed game never comes by here, so it costs nothing.
	if (const ARaceDirector* Race = GetRace(); Race && Race->GetPhase() == ERacePhase::Race && AgainLeft() < 99)
	{
		TArray<FName> Names;
		for (const int32 Id : Race->GetOrder()) { const FRacer& X = Race->GetRacers()[Id]; Names.Add(X.bPlayer ? FName("You") : X.Row.Name); }
		FRaceClub::LeaveRace(*UProfile::Get(this), Names);
	}
	FRaceNet::Get().Leave();
	PadRumble::Stop(this);
	ForgetResume();
	SMenuScreens::FirstPage = bGarage ? EMenu::Garage : EMenu::Races;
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
	const FVector2f By = Fingers::Has() ? Touch ? Touch->TakeLook() : FVector2f::ZeroVector : Looked;
	Looked = FVector2f::ZeroVector;
	ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
	if (!Car) return;
	const FGameSettings& Set = FGameSettings::Get();
	Car->View.bBehindKey = bMayLook && (IsInputKeyDown(Set.KeyOf(EAct::Behind, false)) || IsInputKeyDown(Set.KeyOf(EAct::Behind, true)) || (Set.KeyOf(EAct::Behind, FGameSettings::Mouse).IsValid() && IsInputKeyDown(Set.KeyOf(EAct::Behind, FGameSettings::Mouse))));
	if (Touch && bMayLook) Car->View.bBehindKey |= Touch->Behind();
	// The car may take a frame longer to look, so points add up until it does.
	Car->View.Mouse = bMayLook ? Car->View.Mouse + By : FVector2f::ZeroVector;
	Car->View.Stick = bMayLook ? FVector2f(GetInputAnalogKeyState(FGameSettings::Get().LookX()), GetInputAnalogKeyState(FGameSettings::Get().LookY())) : FVector2f::ZeroVector;
}

bool ARaceController::InputTouch(const FTouchId TouchId, const ETouchType::Type Type, const FVector2D& At, const float Force, const uint64 Timestamp)
{
	FPhoneHeat::Busy();
	if (!Fingers::Has() || !Touch || !Panel) return Super::InputTouch(TouchId, Type, At, Force, Timestamp);
	const int32 Index = TouchId.GetIndex();
	const FVector2f Pixels(At);
	bPadNow = false;
	if (Fingers::Three(*this, Index, Type)) { Touch->LetGo(); Panel->LetGo(); PageFinger = INDEX_NONE; return true; }
	if (const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr; Tune && Tune->IsOpen())
	{
		if (bStopped || Panel->IsModal() || Touch->IsArranging()) return true;
	}
	if (Touch->IsArranging()) { PageFinger = INDEX_NONE; Touch->ArrangeFinger(Index, Type, Pixels); return true; }
	if (Touch->Finger(Index, Type, Pixels)) return true;
	if (Type == ETouchType::Began && PageFinger == INDEX_NONE && Panel->IsModal()) PageFinger = Index;
	if (PageFinger != Index) return true;
	if (Type == ETouchType::Ended) PageFinger = INDEX_NONE;
	if (Panel->IsModal()) Panel->Finger(Type, Pixels);
	return true;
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
	if (Panel && Panel->IsModal())
	{
		if (bDown)
		{
			const FKey K = FGameSettings::Get().PageKey(Args.Key);
			if (K == EKeys::LeftMouseButton) { Panel->Click(); return true; }
			const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
				: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
			if (!Way.IsZero()) { Panel->Step(Way); return true; }
			Panel->Press(K);
		}
		// Sticks still have to reach the engine, or the menu could not ask where they are.
		return Args.Key.IsAxis1D() || Args.Key.IsAxis2D() ? Super::InputKey(Args) : true;
	}
	if (bDown && Panel)
	{
		const FKey K = Args.Key;
		if ((K == EKeys::Escape || K == EKeys::Gamepad_Special_Right) && Resume <= 0.f) { Stop(true); return true; }
		if (const FGameSettings& Set = FGameSettings::Get(); Resume <= 0.f && (!GetRace() || GetRace()->GetPhase() != ERacePhase::Done) && Set.Uses(EAct::Camera, K))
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
	if (FRaceNet::Get().IsStranded())
	{
		// The race with friends is over for us. The page for it says why.
		PadRumble::Stop(this);
		SetPause(false);
		SMenuScreens::FirstPage = EMenu::Together;
		UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
	}
	if (GetRace()) FShaderPrep::StepRace(GetWorld()); // before anybody else in this picture asks
	if (const ARaceDirector* Race = GetRace())
	{
		// Practice from a report never touches what Continue leads to. Once it's started over as a real race, it counts.
		// A race with friends goes on without you, so there is nothing to come back to.
		if (bWatchesWindow && !FRaceNet::Now() && !Race->FromMoment() && !Race->Course().Name.IsNone())
		{
			if (Race->GetPhase() != ERacePhase::Done && !bRecordedRaceResume)
			{
				bRecordedRaceResume = true;
				FRaceResume::Get().Keep(Race->Course().Name);
			}
			else if (Race->GetPhase() == ERacePhase::Done && bRecordedRaceResume)
			{
				bRecordedRaceResume = false;
				FRaceResume::Get().Clear();
			}
		}
		FPhoneApp::SetPlaying(Race->GetPhase() != ERacePhase::Done && !bStopped);
	}
	else
	{
		FPhoneApp::SetPlaying(false);
	}
	if (!Panel) return;
	const float Real = FMath::Min(FApp::GetDeltaTime(), 0.05f);
	// The window only tells when it goes away. Somebody who looked at something else while the race loaded was gone before that, so the race waits for them too.
	if (bWatchesWindow && !bStopped && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive()) PauseForWindow(TEXT("was away while loading"));
	if (Resume > 0.f) { Resume -= Real; if (Resume <= 0.f) { Resume = 0.f; SetPause(false); if (GetRace() && GetRace()->GetSound()) GetRace()->GetSound()->Hold(false); } }
	BindCarRumble();
	PadRumble::Tick(Real);
	const ARaceDirector* Race = GetRace();
	const bool bDone = Race && Race->GetPhase() == ERacePhase::Done;
	if (bDone && !bWasDone) PadRumble::Stop(this);
	bWasDone = bDone;
	const bool bModal = Panel->IsModal();
	if (!bStopped && !bModal && !bDone && Resume <= 0.f)
	{
		BoostRumbleRest = FMath::Max(BoostRumbleRest - Real, 0.f);
		const ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn());
		const bool bBoost = Car && Car->GetState().bBoosting;
		if (bBoost && !bBoostWas && BoostRumbleRest <= 0.f) { PadRumble::Pulse(this, bPadNow, PadRumble::EKind::Boost); BoostRumbleRest = 0.4f; }
		bBoostWas = bBoost;
	}
	else bBoostWas = false;
	// The duck marks the choice, and the mouse keeps its normal pointer wherever it can do something. Only driving and gamepads go without.
	const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	const bool bTune = Tune && Tune->IsOpen(), bMouse = bTune || bModal;
	bShowMouseCursor = bTune || (bModal && !bPadNow) || Fingers::Has();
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
		FBuggyInput Still = Held.Step(*this, bModal, true);
		Fingers::Note(bPadNow);
		if (Touch)
		{
			Touch->Show(bModal || bTune || !Fingers::Drive() || !MayLook() ? STouchControls::EMode::Off : STouchControls::EMode::Drive);
			if (Touch->Mode() == STouchControls::EMode::Drive) Still = Touch->Drive();
		}
		// Not before the player may really drive.
		if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->KeepHolding(Resume > 0.f ? FBuggyInput() : Still);
	}
	LookAround(!bMouse && MayLook() && Resume <= 0.f);
	if (!bModal) { StepWait = 0.f; bStickFree = false; return; }
	double X, Y;
	if (!Fingers::Used() && !(bTune && Tune->HasMouse()) && GetMousePosition(X, Y) && Pointer.Moved(FVector2D(X, Y)))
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
