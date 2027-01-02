#include "MenuScreens.h"
#include "MenuRaceClub.h"
#include "PaceTest.h"
#include "Passport.h"
#include "PassportGifts.h"
#include "RoundOfWeek.h"
#include "PhoneApp.h"
#include "PhoneHeat.h"
#include "PhoneScreen.h"
#include "PhoneQuickStart.h"
#include "MenuWay.h"
#include "TideBoard.h"
#include "ControlsPage.h"
#include "Fingers.h"
#include "WorldOff.h"
#include "Dom/JsonObject.h"
#include "PlayLog.h"
#include "Engine/GameInstance.h"
#include "TunePanel.h"
#include "RaceData.h"
#include "FrameCost.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "MapActors.h"
#include "MapMusic.h"
#include "BuggyPawn.h"
#include "DamFinale.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/WorldSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/CoreDelegates.h"
#include "Misc/CommandLine.h"
#include "SafeFile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "Sound/SoundWave.h"
#include "Tutorial.h"

using namespace Sign;

namespace
{
	constexpr float WashStart = .3f, WashEnd = .72f, PlayTime = .76f;
}

void SMenuScreens::Construct(const FArguments&, ARoundController* InOwner)
{
	Owner = InOwner;
	Newest = Profile = UProfile::Get(InOwner);
	Pick = Me().Loadout();
	ShownPoints = Me().Points();
	Now = Sign::Clock(FSlateApplication::Get().GetCurrentTime());
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
	if (Fingers::Has())
	{
		FPhoneApp::Init();
		Deactivates = FCoreDelegates::ApplicationWillDeactivateDelegate.AddSPLambda(this, [this] { PhoneLeaves(false); });
		Leaves = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddSPLambda(this, [this] { PhoneLeaves(true); });
		TWeakObjectPtr<ARoundController> WeakOwner = InOwner;
		FPhoneApp::SetSaveHook([WeakOwner]
		{
			if (ARoundController* C = WeakOwner.Get(); C && C->Menu()) C->Menu()->PhoneSaves();
		});
	}
}

SMenuScreens::~SMenuScreens()
{
	FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(Deactivates);
	FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(Leaves);
	if (Fingers::Has()) FPhoneApp::SetSaveHook(nullptr);
	if (bAsking && Asked.Seconds > 0.f && Asked.OnNo) Asked.OnNo();
	if (Music) Music->Stop();
}

// ---------------------------------------------------------------- time

void SMenuScreens::Tick(const FGeometry& Geo, const double Time, const float InDt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SMenuScreens_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	Now = Sign::Clock(Time); Dt = Sign::FrameStep(InDt);
	Round = Owner.IsValid() ? Owner->GetRound() : nullptr;
	if (Round && Page == EMenu::Result && Round->LostByCar() && !Round->IsEndless() && Round->Car())
		TitleCar.Prepare(Round->GetWorld(), Round->Car()->Model().Name, Round->DriverName(), false);
	else if (Round && (Page == EMenu::Garage || Page == EMenu::Ride || (Page == EMenu::Title && TitleVehicle())))
		TitleCar.Prepare(Round->GetWorld(), Pick.Car, Pick.Driver, Page == EMenu::Garage);
	else TitleCar.Prepare(nullptr, NAME_None, NAME_None, false);
	// Narrower than 16:9: everything shrinks until it fits. Wider: the corners move outward.
	const FVector2f Size(Geo.GetLocalSize());
	// This comes before the level's first picture, which takes the longest. Watch only runs from the second one on.
	// When arriving on a new map to play, wait until Watch() runs BeginDefense()/Restart() so deferred crowd/assets and shaders are queued before settling.
	if (!bLevelOpened) { bLevelOpened = true; bWorldShown = !CoversWorld() && !bArriving; if (!bArriving) Settle.Begin(bWorldShown); }
	// The wait is over, so the water runs off right away. By this picture's time: Watch still has the last one's, and that one may have been long.
	if (bRunsOff) { bRunsOff = false; ArrivedAt = Now - (FPhoneQuickStart::FastSettle() ? FPhoneQuickStart::RevealHoldSec : .35); }
	// The first pictures take a moment to load. The logo waits for them.
	if (!bPainted || (Settle.IsUp() && Page == EMenu::Title && !bSeen)) PageAt = Now;
	Fit = FMath::Min(Size.X / 1920.f, 1.f);
	W = Size.X / FMath::Max(Fit, .01f); H = Size.Y / FMath::Max(Fit, .01f);
	if (Page == EMenu::Defense && Defense && !bAsking) Defense->Update(*this, Dt);
	Whole = Size;
	PhoneSheetFor(true);
	ShownPoints = FMath::Abs(ShownPoints - Me().Points()) < 1.f ? Me().Points() : FMath::FInterpTo(ShownPoints, (float)Me().Points(), Dt, 8.f);
	FrameTime = FMath::Lerp(FrameTime, (float)FApp::GetDeltaTime(), .05f);
	for (FBit& B : Paper) { B.Age += Dt; B.Speed.Y += 1500.f * Dt; B.At += B.Speed * Dt; B.Turn += Dt * 400.f; }
	Paper.RemoveAll([](const FBit& B) { return B.Age > 1.1f; });
	if (bAsking && Asked.Seconds > 0.f && Now - AskedAt > Asked.Seconds) Answer(false);
	WarnOfFlashes();
	if (bListening && Now - ListenAt > 5.0) { bListening = false; Spots.Focus(Before); }
	if (Page == EMenu::Title) FMenuWay::Tick(*this);
	if (Page == EMenu::Title && bGoing && !bTravels && Now - GoAt > PlayTime) { bGoing = false; Open(EMenu::Map); }
	// What moves by itself on a page: the title's car, a page that just opened, points that count up, confetti.
	if (FPhoneHeat::On() && IsOpen() && Moves()) FPhoneHeat::Busy(.5);
	if (FWorldOff::Enabled() && Moves()) FWorldOff::Busy(.3);
	Invalidate(EInvalidateWidgetReason::Paint);
}

FPay SMenuScreens::NoPay()
{
	FPay P;
	P.Before = Me().Points(); P.StarsBefore = P.Stars = Me().StarsOn(Round->MapName());
	return P;
}

/** The last fight can end after the controller tick, just before EndPlay. Both paths pay here. */
void SMenuScreens::PayResult()
{
	if (bPaidOut) return;
	bPaidOut = true;
	OverAt = Now;
	LastStar = 0;
	Last = UProfile::Read(*Round, Round->MapName());
	Pay = Round->FromMoment() ? NoPay() : Round->IsEndless() ? Me().FinishEndless(Round->MapName(), Round->DifficultyName(), Round->ExtraCleared()) : Me().FinishRound(Last, Round);
	if (!Round->FromMoment()) RoundOfWeek::Ended(*Round, Last);
}

void SMenuScreens::Watch(float RealDt)
{
	if (!Round || !Owner.IsValid()) return;
	UWorld* World = Round->GetWorld();
	if (bArriving)
	{
		Pick = Me().Loadout();
		if (Pick.Map != Round->MapName()) PickMap(Round->MapName());
		ShowMap(Pick.Map);
		bArriving = false; ArrivedAt = 0.;
		StartOrAsk(); // what was started on the map before, so also the tutorial
	}
	const float LeaveDelay = FPhoneQuickStart::FastSettle() ? FPhoneQuickStart::LeaveWashSec : .75f;
	if (!LeaveTo.IsNone() && Now - LeftAt > LeaveDelay)
	{
		const FName To = LeaveTo;
		LeaveTo = NAME_None;
		if (ADriveMap::Travel(World, To, true)) { LeaveTo = To; LeftAt = Now - LeaveDelay * .8f; } // stays covered until the level is gone
		return;
	}
	Me().TryAgain(RealDt);
	Goals.Watch(*Round, Me(), World->IsPaused() || Round->bSettling ? 0.f : RealDt * World->GetWorldSettings()->GetEffectiveTimeDilation());
	TrophyEyes.Watch(*Round, World->IsPaused() || Round->bSettling ? 0.f : RealDt * World->GetWorldSettings()->GetEffectiveTimeDilation(), CoversWorld());
	WatchCloud();
	if (Round->IsOver())
	{
		if (!bPaidOut) PayResult();
		else if (!IsOpen() && Now - OverAt > 1.6 && !ADamFinale::HoldsResults(World)) Open(EMenu::Result);
	}
	else bPaidOut = false;
	WatchSave(RealDt);

	const uint8 Mood = CoversWorld() ? 2 : IsOpen() && !ShowsIsland() && Page != EMenu::Result ? 1 : 0;
	if (Mood || Round->Mood == 1) Round->Mood = Mood;
	// The round has its own way to stand still, with the countdown afterwards.
	ARoundGame::bCountDown = FGameSettings::Live.bCountdown;
	FNonstop::bOn = FGameSettings::Live.bNonstop;
	if (Round->IsPaused() != (Mood > 0)) Round->SetPaused(Mood > 0);
	Round->Mood = Mood;
	CoverWorld();

	const bool bWorld = !CoversWorld();
	if (bWorld && !bWorldShown) { bWorldShown = true; Settle.Begin(true); }
	else if (Settle.Step(Round->MapName().ToString()) && bWorld) bRunsOff = true;
	Round->bSettling = bWorld && Settle.IsUp();
	if (bWorld && !Round->bSettling && !bArriving && Page == EMenu::None) FPhoneQuickStart::NoteDrivingVisible();

	// Behind a lost round the world goes soft. When FWorldOff covers the world with a still, it handles the softness itself.
	Soft = FMath::FInterpConstantTo(Soft, Page == EMenu::Result && !Last.bWon ? .8f : 0.f, RealDt, Page == EMenu::Result ? 1.6f : 100.f);
	if (Round->Car() && !Round->IsPicking()) Round->Car()->SetBlur(FWorldOff::HasStill() ? 0.f : Soft);

	// The title tune plays in all menus with a full picture and fades under the rest.
	// Tower defense has the battle music while a game is on.
	const bool bTitleTune = Page == EMenu::Defense ? !(Defense && !Defense->bSetup) : CoversWorld();
	MusicLevel = FMath::FInterpConstantTo(MusicLevel, bTitleTune ? 1.f : 0.f, RealDt, bTitleTune ? 1.2f : 1.8f);
	const FName TitleTune = FMapMusic::Title();
	if (Music && Tune != TitleTune) { Music->Stop(); Music.Reset(); } // F1 has picked the other one
	const float TitleVolume = MusicLevel * FGameSettings::Live.Music * FPhoneApp::MusicScale();
	if (TitleVolume > 0.f && !Music)
		if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *TitleTune.ToString(), *TitleTune.ToString()), nullptr, LOAD_NoWarn | LOAD_Quiet))
			if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(World, S, TitleVolume, 1.f, 0.f, nullptr, true, false)) { C->bIsUISound = true; Music.Reset(C); if (Tune != TitleTune) UE_LOG(LogTemp, Display, TEXT("Menu music: %s"), *TitleTune.ToString()); Tune = TitleTune; }
	if (Music)
	{
		Music->SetVolumeMultiplier(TitleVolume);
		if (TitleVolume <= 0.f) { Music->Stop(); Music.Reset(); }
	}
}

void SMenuScreens::Open(EMenu To)
{
	// Several presses can arrive before the next paint. A click mustn't buy an upgrade on a page we just left.
	Spots.ForgetButtons();
	Sliders.Reset(); Arrows.Reset();
	const EMenu Was = Page;
	if (bAsking && Asked.Seconds > 0.f) Answer(false);
	// Somebody new goes first.
	if ((To == EMenu::Result || To == EMenu::Map || To == EMenu::Ride || To == EMenu::Garage || To == EMenu::Races) && Me().NewDrivers().Num()) { AfterMeet = To; To = EMenu::Meet; }
	if (To == EMenu::Garage && Was != EMenu::Ride && Was != EMenu::Meet && Was != EMenu::Garage)
		GarageFrom = Was == EMenu::Towers ? EMenu::Towers : Was == EMenu::Map ? EMenu::Map : EMenu::Title;
	if (To == EMenu::Defense && !Defense) { Defense = MakeShared<FTideBoard>(); if (FTideBoard::bOpensDay) { FTideBoard::bOpensDay = false; Defense->View = FTideBoard::EView::Today; Defense->EventCard = FTideBoard::bOpensBoss ? 1 : 0; } FTideBoard::bOpensBoss = false; }
	if (To != EMenu::Defense && Defense) Defense.Reset();
	Page = To; PageAt = Now; StepKey = FKey();
	// The pages around a round are about a car the player has. A round that goes on from its file may have driven another one, switched in from the F1 menu,
	// and the garage would sell upgrades for a car that isn't theirs.
	if ((IsPrep() || To == EMenu::Result) && !Me().CanUse("Car", Pick.Car)) Pick.Car = Me().CanUse("Car", Me().Loadout().Car) ? Me().Loadout().Car : FName("Buggy");
	if (To == EMenu::Defense) Spots.Focus(NAME_None);
	if (To == EMenu::Meet) { MeetStep = 0; MeetShown = NAME_None; Spots.Focus("Take"); }
	bAsking = bCredits = bListening = bDragging = bGoing = false;
	Thumb.Uncover(); Thumb.LetGo();
	ListOf = NAME_None; Draft.Reset();
	Me().Notice = To == EMenu::Title ? Me().Notice : FString();
	if (To == EMenu::Garage && Was != EMenu::Garage) FPhoneQuickStart::NoteGarageOpenBegin();
	else if (Was == EMenu::Garage && To != EMenu::Garage && To != EMenu::Ride) FPhoneQuickStart::NoteGarageBackBegin();
	if (To == EMenu::Map || To == EMenu::Title || To == EMenu::Races) ClubRace.Reset();
	if (To == EMenu::Races) { Racing = NAME_None; OpenRaceClub(); }
	if (To == EMenu::Map) { bPointing = false; Racing = NAME_None; Spots.Focus(FName(*FString::Printf(TEXT("Map%d"), ShownMap))); FPhoneQuickStart::PrewarmMap(Pick.Map, Pick.Car, Pick.Towers); }
	else if (To == EMenu::Hard) Spots.Focus(LastLevel());
	else if (To == EMenu::Ride) { bCarInfo = false; ShownDriver = FMath::Max(FChallenges::Everyone().Find(Pick.Driver), 0); Spots.Focus(FName(*FString::Printf(TEXT("Driver%d"), ShownDriver))); }
	else if (To == EMenu::Towers) Spots.Focus("Go");
	else if (To == EMenu::Garage) { const FGarageOffer O = Me().Cheapest(Pick.Car); Spots.Focus(O.Level ? O.Part : FName("Engine")); }
	else if (To == EMenu::Title) { Racing = NAME_None; Pick = Me().Loadout(); ShowMap(Pick.Map); Spots.Focus(!FMenuWay::LastTaken().IsNone() ? FMenuWay::LastTaken() : HasContinue() ? FName("Continue") : FName("Play")); if (!bSeen) { Sound(TEXT("title_logo")); BlinkAt = Now + 3.0; } }
	else if (To == EMenu::Pause) Spots.Focus("Resume");
	else if (To == EMenu::Result) Spots.Focus("First");
	if (Was == EMenu::Title && To != EMenu::Title) bSeen = true;
	if (Owner.IsValid()) Owner->FlushPressedKeys();
	CoverWorld();
}

// ---------------------------------------------------------------- keys and mouse

bool SMenuScreens::Press(const FKey& Raw, bool bRepeat)
{
	if (!LeaveTo.IsNone() || bArriving) return true;
	if (!IsOpen()) return false;
	if (bListening) { if (!bRepeat) Heard(Raw); return true; }
	if (Page == EMenu::Together && !bRepeat && TogetherKey(Raw)) return true;
	const FKey K = FGameSettings::Get().PageKey(Raw, Page == EMenu::Result ? EButtonGroup::Results : Page == EMenu::Defense && Defense && !Defense->bSetup ? EButtonGroup::Towers : EButtonGroup::Menus);
	// The reconnect prompt owns every fresh gamepad button, including directions that normally move the duck.
	if (bAsking && Asked.bPad && Raw.IsGamepadKey()) { if (!bRepeat) Answer(false); return true; }
	if (AtWheel() && !bAsking && Defense->WheelKey(*this,Raw)) return true;
	if (Page == EMenu::Defense && Defense && !bAsking && Defense->Makes(*this,Raw,bRepeat)) return true;
	const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
		: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
	// A key that is held repeats, and only walks the duck when it was pressed on this page. A steering key held since the round must not.
	if (!Way.IsZero()) { if (!bRepeat) StepKey = K; if (!bRepeat || K == StepKey) { bDPad = Raw.IsGamepadKey(); Step(Way); bDPad = false; } return true; }
	if (bRepeat || bGoing) return true;
	// The result opens by itself. For a moment a press still belongs to the round, and nobody should skip a result they haven't seen.
	if (Page == EMenu::Result && !bAsking && !ResultReady()) return true;
	if (K == EKeys::LeftMouseButton) { Click(); return true; }
	const bool bBack = K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::RightMouseButton, bGo = K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom;
	if (bAsking && bBack && Asked.bEscCloses) { bAsking = false; Spots.ForgetButtons(); Spots.Focus(Before); Sound(TEXT("ui_back"), 2); return true; }
	if (bAsking) { if (bBack) Answer(false); else if (bGo) Spots.Act(); return true; }
	if (bCredits) { if (bBack || bGo) { bCredits = false; Spots.ForgetButtons(); Spots.Focus("Credits"); Sound(TEXT("ui_back"), 2); } return true; }

	if (HasThumb() && Thumb.IsCovered()) { if (bBack) Thumb.Uncover(true); else if (bGo) Spots.Act(); return true; }
	if (!ListOf.IsNone()) { if (bBack) { CloseList(); Sound(TEXT("ui_back"), 2); } else if (bGo) Spots.Act(); return true; }

	const bool bLeft = K == EKeys::Q || K == EKeys::Gamepad_LeftShoulder, bRight = K == EKeys::E || K == EKeys::Gamepad_RightShoulder;
	switch (Page)
	{
	case EMenu::Defense:
		if (Defense && Defense->Press(*this, K)) return true;
		break;
	case EMenu::Title:
		if (FMenuWay::Leaving()) return true;
		if (K == EKeys::H || K == EKeys::Gamepad_FaceButton_Top) { Honk(); return true; }
		if (bBack) { Ask({ TEXT("Leaving already?"), TEXT("The surfers will think they won."), TEXT(""), TEXT(""), TEXT("Quit"), TEXT("Stay"), EPlate::Red, [this] { UKismetSystemLibrary::QuitGame(Round, Owner.Get(), EQuitPreference::Quit, false); } }); return true; }
		break;
	case EMenu::Map: case EMenu::Hard: case EMenu::Ride: case EMenu::Towers: case EMenu::Garage:
		if ((bLeft || bRight) && (Page == EMenu::Garage || Page == EMenu::Ride)) { GarageDoor(); return true; }
		if (bBack) { BackOne(); return true; }
		// The Menu button takes the main action, even when the duck is on a tile.
		if (K == EKeys::Gamepad_Special_Right)
		{
			if (Page == EMenu::Map && Spots.MiddleOf("Hard0").X >= 0.f) Spots.Focus(LastLevel());
			Next(); return true;
		}
		break;
	case EMenu::Races:
		if (ClubPage && ClubPage->Press(bBack, bLeft ? -1 : bRight ? 1 : 0)) return true;
		if (bBack) { Sound(TEXT("ui_back"), 2); Open(EMenu::Title); return true; }
		if (K == EKeys::Gamepad_Special_Right) { Spots.Focus("Go"); Spots.Act(); return true; }
		break;
	case EMenu::Settings:
		if (bLeft || bRight) { TurnSettings((Tabs + (bRight ? 1 : 4)) % 5); return true; }
		if (bBack || K == EKeys::Gamepad_Special_Right) { LeaveSettings(); return true; }
		if (K == EKeys::R || K == EKeys::Gamepad_FaceButton_Left) { Spots.Focus("Reset"); Spots.Act(); return true; }
		break;
	case EMenu::Book:
		if (bLeft || bRight) { TurnBook(bRight ? 1 : -1); return true; }
		if (bBack || K == EKeys::Gamepad_Special_Right) { LeaveBook(); return true; }
		break;
	case EMenu::Trophies:
		if (bLeft || bRight) { TurnTrophies(bRight ? 1 : -1); return true; }
		if (bBack || K == EKeys::Gamepad_Special_Right) { LeaveTrophies(); return true; }
		break;
	case EMenu::Passport:
		if (bLeft || bRight) { TurnGifts(bRight ? 1 : -1); return true; }
		if (bBack || K == EKeys::Gamepad_Special_Right) { LeavePassport("Passport"); return true; }
		break;
	case EMenu::Today:
		if (bBack || K == EKeys::Gamepad_Special_Right) { LeavePassport("Today"); return true; }
		break;
	case EMenu::Pause:
		if (bBack || K == EKeys::Gamepad_Special_Right) { Resume(); return true; }
		// Enter, Space and A choose here, whatever else the player gave them to do.
		if (!FGameSettings::IsPageKey(K) && FGameSettings::Get().Uses(EAct::Build, Raw) && !Round->IsPicking()) { Open(EMenu::None); Round->SetBuilding(true); return true; }
		break;
	case EMenu::Together:
		if (bBack) { LeaveTogether(); return true; }
		if (K == EKeys::Gamepad_Special_Right) { Spots.Focus("Ready"); if (Spots.Is("Ready")) Spots.Act(); return true; }
		break;
	case EMenu::Meet:
		if (bBack) { Spots.Focus("Later"); if (Spots.Is("Later")) Spots.Act(); return true; }
		break;
	case EMenu::Result:
		if (bBack) { Open(EMenu::Title); return true; }
		if (K == EKeys::One) { Spots.Focus("First"); Spots.Act(); return true; }
		if (K == EKeys::Two || K == EKeys::Gamepad_FaceButton_Left) { Spots.Focus("Second"); Spots.Act(); return true; }
		if (K == EKeys::Three || K == EKeys::Gamepad_FaceButton_Top) { Spots.Focus("Third"); if (Spots.Is("Third")) Spots.Act(); return true; }
		break;
	default: break;
	}
	if (bGo) Spots.Act();
	return true;
}

void SMenuScreens::Step(FVector2f D)
{
	if (bListening || bGoing) return;
	if (Page == EMenu::Defense && Defense && !bAsking && Defense->Makes(*this, D)) return;
	if (Page == EMenu::Defense && Defense && !Defense->bSetup && !Defense->Game.Finished() && !bAsking)
	{
		// Cards over the island are chosen like everywhere. Without any, the D-pad goes through the buttons around it, and the stick and the arrows over the island.
		const TCHAR* Cards = Defense->Asks() != FTideBoard::EAsk::Nothing ? TEXT("Prize") : Defense->bCourses ? TEXT("Course") : Defense->bBag ? TEXT("Helper") : nullptr;
		if (!Cards && !bDPad) { Defense->Step(D); return; }
		const FName Was = Spots.Current;
		Spots.Step(D);
		if (Cards && !Spots.Current.ToString().StartsWith(Cards) && !Spots.Is("NoRace")) Spots.Current = Was;
		Defense->bButtons = !Cards;
		if (Was != Spots.Current) Hop();
		return;
	}
	if (Page == EMenu::Hard && !bAsking) { if (D.X != 0.f) StepHard(D.X > 0.f ? 1 : -1); return; }
	if (Page == EMenu::Races && !bAsking && ClubPage && ClubPage->Step(D)) return;
	if (Page == EMenu::Map && !bAsking)
	{
		bPointing = false;
		if (D.X < 0.f && (On("Hard0") || On("Hard1") || On("Hard2") || On("Compare")))
		{
			Spots.Focus(FName(*FString::Printf(TEXT("Map%d"), ShownMap))); Hop(); return;
		}
	}
	if (Page == EMenu::Settings && !bAsking && D.X != 0.f) if (const FSettingRow* R = RowHere()) { Change(*R, D.X > 0 ? 1 : -1); return; }
	if (Page == EMenu::Settings && Tabs == 2 && !bAsking && D.Y > 0.f && Spots.Current.ToString().StartsWith(TEXT("Controls_")))
		if (const FName First = ControlsPage::FirstKey(ButtonGroup, false); !First.IsNone()) { Spots.Focus(First); Hop(); return; }
	const FName Was = Spots.Current;
	Spots.Step(D);
	if (Was != Spots.Current) Hop();
}

void SMenuScreens::MouseMoved(FVector2f Pixels)
{
	MouseAt = (Pixels / FMath::Max(Owner->ViewScale(), .01f) - FVector2f(Around.Left, Around.Top)) / FMath::Max(Fit, .01f);
	if (Page == EMenu::Defense && Defense) Defense->PointAt(*this);
	if (bListening || bGoing) return;
	if (bDragging)
	{
		const FSettingRow* R = RowHere();
		if (const FSlider* S = R ? Sliders.FindByPredicate([R](const FSlider& X) { return X.Row == R; }) : nullptr)
			Put(*R, FMath::Clamp(FMath::RoundToInt((R->Least + FMath::Clamp((MouseAt.X - S->At.X) / S->Size.X, 0.f, 1.f) * (R->Most - R->Least)) / R->Step) * R->Step, R->Least, R->Most));
		return;
	}
	const FName Was = Spots.Current;
	if (Spots.Hover(MouseAt) && Was != Spots.Current) { bPointing = true; Hop(); }
}

void SMenuScreens::Click()
{
	if (bListening) { bListening = false; Sound(TEXT("ui_back"), 2); return; }
	if (bGoing) return;
	// Only what the mouse is really on. The duck may sit somewhere else.
	const bool bHit = Spots.Hover(MouseAt);
	if (Page == EMenu::Settings && !bAsking && ListOf.IsNone())
	{
		const auto Inside = [this](FVector2f At, FVector2f Size) { return MouseAt.X >= At.X && MouseAt.Y >= At.Y && MouseAt.X <= At.X + Size.X && MouseAt.Y <= At.Y + Size.Y; };
		for (const FArrow& A : Arrows) if (Inside(A.At, A.Size)) { Change(*A.Row, A.Way); return; }
		for (const FSlider& S : Sliders) if (Inside(S.At - FVector2f(8, 8), S.Size + FVector2f(16, 16))) { bDragging = true; MouseMoved((MouseAt * Fit + FVector2f(Around.Left, Around.Top)) * Owner->ViewScale()); return; }
	}
	if (bHit) Spots.Act();
	else if (!ListOf.IsNone() && !bAsking) { CloseList(); Sound(TEXT("ui_back"), 2); }
	else if (Page == EMenu::Title && !bAsking && !bCredits && MouseAt.X > W * .5f && MouseAt.Y > H * .5f) Honk();
}

// ---------------------------------------------------------------- pieces

void SMenuScreens::Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck, float Perch)
{
	if (!bUnder) Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck, {}, Perch });
}

void SMenuScreens::Button(FPainter& P, FName Id, EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const FKeyName* Key, bool bNoDuck, bool bKeyFirst)
{
	const bool bOn = On(Id);
	const FPainter B = P.Group(At + FVector2f(ShakeOf(Id), 0), Size, bOn ? 1.04f : 1.f);
	if (bOn) B.FocusRing({ 0, 0 }, Size);
	B.Plate(Kind, { 0, 0 }, Size);
	const float KW = Key && !Fingers::Used() ? FPainter::KeyWidth(*Key, P.bPad) + 16.f : 0.f;
	Px = FMath::Min(Px, Px * (Size.X - 44.f - KW) / FMath::Max(Measure(Text, Font(EFont::Sign, Px)).X, 1.f));
	const float TW = Measure(Text, Font(EFont::Sign, Px)).X, X = (Size.X - TW - KW) * .5f;
	const FLinearColor Ink2 = Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream;
	B.Text(Text, { X + (bKeyFirst ? KW : 0.f), Size.Y * .5f - Px * .70f }, EFont::Sign, Px, Ink2);
	if (Key) B.Key(*Key, { bKeyFirst ? X : X + TW + 16.f, Size.Y * .5f - 21.f });
	P.Layer = B.Layer;
	Add(Id, At, Size, MoveTemp(Act), bNoDuck);
}

float SMenuScreens::Plank(FPainter& P, FName Id, float X, float Y, float Width, const FString& Text, TFunction<void()> Act, bool bBig, EPlate Kind, const FString& Under, const FKeyName* Key, float RopeLength)
{
	if (Grid)
	{
		FGrid& G = *Grid;
		if (bBig) G.Cell += G.Cell % 2;
		const bool bLine = bBig && !Under.IsEmpty();
		const FVector2f At = G.At + FVector2f(G.Cell % 2 * (G.Wide * .5f + 7.f), G.Cell / 2 * (G.High + 14.f) + (bBig ? 0.f : G.Big));
		const FVector2f Box(bBig ? G.Wide : G.Wide * .5f - 7.f, bBig ? G.High + 30.f : G.High);
		if (bBig) G.Big += G.High + 44.f; else ++G.Cell;
		const bool bTwo = !bBig && !Under.IsEmpty(); // a small one with its choice below its name
		Button(P, Id, bBig ? EPlate::Mustard : Kind, At, Box, bLine || bTwo ? FString() : Text, bBig ? 54.f : 36.f, MoveTemp(Act), nullptr, !bBig);
		if (bTwo)
		{
			P.Text(Text, At + FVector2f(Box.X * .5f, 12), EFont::Sign, FMath::Min(32.f, 32.f * (Box.X - 40.f) / FMath::Max(Measure(Text, Font(EFont::Sign, 32)).X, 1.f)), Cream, EAlign::Center);
			P.Text(Under, At + FVector2f(Box.X * .5f, Box.Y - 48), EFont::ExtraBold, FMath::Min(29.f, 29.f * (Box.X - 40.f) / FMath::Max(Measure(Under, Font(EFont::ExtraBold, 29)).X, 1.f)), Cream, EAlign::Center);
		}
		if (bLine)
		{
			const float Small = FMath::Min(30.f, 30.f * (Box.X - 60.f) / FMath::Max(Measure(Under, Font(EFont::ExtraBold, 30)).X, 1.f));
			P.Text(Text, At + FVector2f(Box.X * .5f, 4), EFont::Sign, 54, Ink, EAlign::Center);
			P.Text(Under, At + FVector2f(Box.X * .5f, Box.Y - 50), EFont::ExtraBold, Small, Ink, EAlign::Center);
		}
		return Y;
	}
	const float High = bBig ? (Under.IsEmpty() ? 112.f : 130.f) : 82.f, Px = bBig ? 54.f : 34.f;
	const int32 Row = FMath::RoundToInt(Y / 40.f);
	const FVector2f Size(Width, High);
	const bool bOn = On(Id);
	const FPainter B = P.Group({ X, Y }, Size, bOn ? 1.04f : 1.f, Row % 2 ? .8f : -.9f);
	for (const float Rx : { 46.f, Width - 55.f }) { B.Fill({ Rx - 2.5f, -RopeLength - 2 }, { 14, RopeLength }, Ink); B.Fill({ Rx, -RopeLength }, { 9, RopeLength }, Hex(0xC99B55)); }
	if (bOn) B.FocusRing({ 0, 0 }, Size);
	B.Plate(bBig ? EPlate::Mustard : Kind, { 0, 0 }, Size);
	const FLinearColor C = bBig ? Ink : Cream;
	const float Fits = FMath::Min(Px, Px * (Width - 56.f) / FMath::Max(Measure(Text, Font(EFont::Sign, Px)).X, 1.f));
	B.Text(Text, { 28, Under.IsEmpty() ? High * .5f - Fits * .70f : 8.f }, EFont::Sign, Fits, C);
	if (!Under.IsEmpty())
	{
		// "Lost Luggage International" is a long name for a plank.
		const float Small = FMath::Min(26.f, 26.f * (Width - 60.f) / FMath::Max(Measure(Under, Font(EFont::ExtraBold, 26)).X, 1.f));
		B.Text(Under, { 28, 84 + (26.f - Small) * .6f }, EFont::ExtraBold, Small, C);
	}
	if (Key) B.Key(*Key, { Width - 28.f - FPainter::KeyWidth(*Key, P.bPad), High * .5f - 21.f });
	P.Layer = B.Layer;
	// Only the big one has room above it. Beside the others sits a small duck, because on top it would cover the words of the sign above. Where another sign is on the left, the ring has to do.
	FSpot Spot{ Id, { X, Y }, Size, MoveTemp(Act), !bBig && X > 100.f };
	if (!bBig) { Spot.DuckAt = FVector2f(-56.f, High * .5f - 19.f); Spot.DuckSize = .54f; }
	if (!bUnder) Spots.Add(MoveTemp(Spot));
	return Y + High + 20.f;
}

void SMenuScreens::Backdrop(FPainter& P, const TCHAR* Name, bool bBlurred, float Dim) const
{
	// Covers the screen like a wallpaper, whatever its shape.
	if (bBlurred && FWorldOff::SoftBackdropsOn())
	{
		// Pre-blurred once on phone. A full-screen 31-tap Slate blur costs more than everything else on the page.
		if (const FSlateBrush* Small = FWorldOff::Soft(Owner.IsValid() ? Owner->GetWorld() : nullptr, Name))
		{
			const FVector2f Is = PictureSize(Name), Whole2(W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom), At(-SheetRim.Left, -SheetRim.Top);
			const float By = FMath::Max(Whole2.X / FMath::Max(Is.X, 1.f), Whole2.Y / FMath::Max(Is.Y, 1.f)) * 1.03f;
			P.Fill({ 0, 0 }, { W, H }, Navy);
			FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Is * By, FSlateLayoutTransform(At + (Whole2 - Is * By) * .5f)), Small, ESlateDrawEffect::IgnoreTextureAlpha, FLinearColor::White);
			if (Dim > 0.f) P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, Dim));
			return;
		}
	}
	const FVector2f S = PictureSize(Name);
	const FVector2f Room(W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom), Corner(-SheetRim.Left, -SheetRim.Top);
	const float K = FMath::Max(Room.X / S.X, Room.Y / S.Y) * (bBlurred ? 1.05f : 1.f);
	P.Fill({ 0, 0 }, { W, H }, Navy);
	P.Image(Name, Corner + (Room - S * K) * .5f, S * K);
	if (bBlurred)
	{
		const FPaintGeometry G = P.Geo.ToPaintGeometry(Room, FSlateLayoutTransform(Corner));
		const FVector2f Px(G.GetLocalSize() * G.DrawScale);
		FSlateDrawElement::MakePostProcessBlur(P.Out, ++P.Layer, G, FVector4f(31, 9, Px.X, Px.Y), 4);
		++P.Layer;
	}
	if (Dim > 0.f) P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, Dim));
}

void SMenuScreens::Lock(const FPainter& P, FVector2f Middle, float Size) const { P.Image(TEXT("lock"), Middle - FVector2f(Size, Size) * .85f, FVector2f(Size, Size) * 1.7f); }
void SMenuScreens::Bolt(const FPainter& P, FVector2f At, float Size) const { P.Piece(TEXT("garage-bolt"), At, { Size, Size }); }

float SMenuScreens::Dotted(const FPainter& P, FVector2f At, float Width, const FString& Left, const FString& Right, bool bBolt) const
{
	// Keep the gap when a result pairs a long enemy or weapon name with its share.
	const float End = Width - (bBolt ? 46.f : 0.f);
	const float LeftWidth = Measure(Left, Font(EFont::Bold, 30)).X;
	const float RightWidth = Measure(Right, Font(EFont::Black, 36)).X;
	const float Scale = FMath::Min(1.f, (End - 24.f) / FMath::Max(1.f, LeftWidth + RightWidth));
	P.Text(Left, At + FVector2f(0, 6 + 20*(1-Scale)), EFont::Bold, 30*Scale);
	P.Text(Right, At + FVector2f(End, 2 + 24*(1-Scale)), EFont::Black, 36*Scale, Cream, EAlign::Right);
	if (bBolt) Bolt(P, At + FVector2f(Width - 40, 4), 38);
	for (float x = 0; x < Width; x += 9) P.Fill(At + FVector2f(x, 56), { 4, 4 }, Hex(0xFBF0D0, .3f), 2);
	return 68;
}

void SMenuScreens::Shake(FName What) { ShakeWhat = What; ShakeAt = Now; Sound(TEXT("ui_denied"), 2); }
float SMenuScreens::ShakeOf(FName What) const { const float T = Now - ShakeAt; return What == ShakeWhat && T < .38f && !FGameSettings::Live.bCalm ? 12.f * FMath::Sin(T * 42.f) * (1.f - T / .38f) : 0.f; }

void SMenuScreens::Confetti(FVector2f At, int32 Count)
{
	const FLinearColor Colors[] = { Mustard, Cream, Orange, Teal, Red };
	for (int32 i = 0; i < Count; ++i) Paper.Add({ At, FVector2f(FMath::FRandRange(-620.f, 620.f), FMath::FRandRange(-900.f, -250.f)), FMath::FRand() * 360.f, FMath::FRandRange(12.f, 26.f), 0.f, Colors[FMath::RandRange(0, 4)] });
}

void SMenuScreens::Bits(const FPainter& P)
{
	for (const FBit& B : Paper)
	{
		const FPainter Q = P.Faded(FMath::Clamp((1.1f - B.Age) * 3.f, 0.f, 1.f)).Group(B.At, { B.Size, B.Size * .6f }, 1.f, B.Turn);
		Q.Fill({ 0, 0 }, { B.Size, B.Size * .6f }, B.Color, 3);
		P.Layer = Q.Layer;
	}
}

void SMenuScreens::Sound(const TCHAR* Name, int32 Versions, int32 Which)
{
	const FString File = Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, Which ? Which : FMath::RandRange(1, Versions)) : FString(Name);
	static TMap<FString, TStrongObjectPtr<USoundWave>> SoundCache;
	static bool bCacheReleaser = false;
	if (!bCacheReleaser)
	{
		bCacheReleaser = true;
		FPhoneQuickStart::RegisterMemoryReleaser([] { SoundCache.Reset(); });
	}
	USoundWave* S = nullptr;
	if (FPhoneQuickStart::FastGarage() || FPhoneQuickStart::KeepMemory())
	{
		if (const TStrongObjectPtr<USoundWave>* Hit = SoundCache.Find(File); Hit && Hit->IsValid()) S = Hit->Get();
	}
	if (!S)
	{
		S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (S && (FPhoneQuickStart::FastGarage() || FPhoneQuickStart::KeepMemory())) SoundCache.Emplace(File, S);
	}
	if (S && Owner.IsValid()) UGameplayStatics::PlaySound2D(Owner.Get(), S, FGameSettings::Live.Effects);
}

// ---------------------------------------------------------------- questions

void SMenuScreens::Answer(bool bYes)
{
	if (!bAsking) return;
	bAsking = false;
	Spots.ForgetButtons();
	Spots.Focus(Before);
	const TFunction<void()> Do = bYes ? Asked.OnYes : Asked.OnNo;
	Sound(bYes ? TEXT("ui_click") : TEXT("ui_back"), bYes ? 3 : 2);
	if (Do) Do();
}

void SMenuScreens::Question(FPainter& P)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const FAsk& Q = Asked;
	const bool bList = !Q.Lose.IsEmpty();
	// The garage puts each car on its own line. Count and paint those lines separately:
	// measuring the whole string as one paragraph left the last car behind the buttons.
	TArray<FString> Paragraphs;
	Q.Text.ParseIntoArrayLines(Paragraphs);
	constexpr float Leading = 1.22f;
	float TextH = Paragraphs.IsEmpty() ? 0.f : 16.f;
	for (const FString& Part : Paragraphs) TextH += LineCount(Part, 760, Font(EFont::Bold, 32)) * 32.f * Leading;
	const float ListH = bList ? 26.f + 74.f + FMath::Max(LineCount(Q.Lose, 350, Font(EFont::Bold, 29)), LineCount(Q.Keep, 350, Font(EFont::Bold, 29))) * 35.f : 0.f;
	const float BarH = Q.Seconds > 0.f ? 48.f : 0.f, PadH = Q.bPad ? 220.f : 0.f;
	const FVector2f Size(920, 42 + PadH + 64 + TextH + ListH + BarH + 70 + 92 + 46), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	float Y = At.Y + 42;
	if (Q.bPad) { PadPicture(P, { At.X + 310, Y - 10 }, 300, nullptr); Y += PadH; }
	const float Px = FMath::Min(60.f, 60.f * 816.f / FMath::Max(Measure(Q.Title, Font(EFont::Sign, 60)).X, 1.f));
	P.Text(Q.Title, { At.X + 460, Y - 6 }, EFont::Sign, Px, Mustard, EAlign::Center);
	Y += 64;
	if (!Paragraphs.IsEmpty()) Y += 16;
	for (const FString& Part : Paragraphs) Y += P.Wrapped(Part, { At.X + 80, Y }, 760, EFont::Bold, 32, Cream, Leading, EAlign::Center);
	if (bList)
	{
		for (int32 i = 0; i < 2; ++i)
		{
			const FVector2f B(At.X + 52 + i * 417, Y + 26);
			P.Fill(B, { 399, ListH - 26 }, Ink, 12);
			P.Piece(i ? TEXT("check") : TEXT("cross"), B + FVector2f(20, 16), { 32, 32 });
			P.Text(i ? TEXT("You keep") : TEXT("You lose"), B + FVector2f(62, 12), EFont::Sign, 27);
			P.Wrapped(i ? Q.Keep : Q.Lose, B + FVector2f(20, 60), 359, EFont::Bold, 29, Cream, 1.2f);
		}
		Y += ListH;
	}
	if (BarH > 0.f) { P.Bar({ At.X + 52, Y + 26 }, { 816, 22 }, 1.f - (Now - AskedAt) / Q.Seconds, Mustard, 8); Y += BarH; }
	Y += 70;
	const FKeyName No = Q.bPad ? FGameSettings::Get().Hint(EAct::Accept) : FGameSettings::Get().Hint(EAct::Back);
	if (Q.OnRetry)
	{
		Button(P, "No", EPlate::Mustard, { At.X + 52, Y }, { 204, 92 }, Q.No, 28, [this] { Answer(false); }, &No);
		Button(P, "Retry", EPlate::Teal, { At.X + 276, Y }, { 252, 92 }, TEXT("Try again"), 28, [this]
		{
			if (!bAsking) return;
			const TFunction<void()> Retry = Asked.OnRetry;
			Answer(false);
			if (Retry) Retry();
		});
		Button(P, "Yes", Q.YesKind, { At.X + 548, Y }, { 320, 92 }, Q.Yes, 28, [this] { Answer(true); });
		return;
	}
	const float Wide = Q.Yes.IsEmpty() ? 816.f : 396.f;
	// Without a no, the key stands on whichever button the duck sits on.
	const FKeyName Take = FGameSettings::Get().Hint(EAct::Accept);
	Button(P, "No", EPlate::Mustard, { At.X + 52, Y }, { Wide, 92 }, Q.No, 32, [this] { Answer(false); }, !Q.bEscCloses ? &No : On("No") ? &Take : nullptr);
	if (!Q.Yes.IsEmpty()) Button(P, "Yes", Q.YesKind, { At.X + 472, Y }, { 396, 92 }, Q.Yes, 32, [this] { Answer(true); }, Q.bEscCloses && On("Yes") ? &Take : nullptr);
}

// ---------------------------------------------------------------- painting

int32 SMenuScreens::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SMenuScreens_OnPaint);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud && !IsOpen()) return Layer;
	SMenuScreens* My = const_cast<SMenuScreens*>(this);
	if (!Owner.IsValid()) return Layer;
	My->PhoneSheetFor(false);
	const FPainter All(Out, Geo, Layer, Owner->UsingGamepad());
	FPainter P = Fingers::Has() ? PhonePainter(All) : All.Group({ 0, 0 }, { W, H }, Fit, 0.f, { 0, 0 });
	ON_SCOPE_EXIT { Sign::SheetSize = FVector2f::ZeroVector; Sign::SheetRim = FMargin(0.f); };
	if (bArriving) { My->bPainted = true; Wash(P, 1.f, ADriveMap::NameOf(Owner->GetWorld())); return P.Layer + 1; }
	if (!Round || Round->bQuiet) return Layer;
	// Time only starts once the new level is on the screen.
	if (ArrivedAt == 0.) My->ArrivedAt = Now;
	if (FGameSettings::Live.bFrames) Frames(P);
	if (!IsOpen()) { if (Round->HasSetup() && !Round->IsBuilding() && !Round->IsPicking()) { My->Notes(P); My->Bits(P); } Wash(P, Washed(), Round->MapName()); return P.Layer + 1; }
	My->bPainted = true;
	Spots.Begin();
	if (!HasThumb()) My->Thumb.Uncover();
	else if (!ListOf.IsNone() || bListening) { My->ListOf = NAME_None; My->bListening = false; } // opened with a gamepad, and now there is a finger
	const bool bThumbTop = HasThumb() && Thumb.IsCovered();
	My->bUnder = bAsking || bCredits || bListening || !ListOf.IsNone() || bThumbTop;
	switch (Page)
	{
	case EMenu::Title: My->Title(P); FPhoneQuickStart::NoteTitlePainted(); FPhoneQuickStart::NoteGarageBackPainted(); break;
	case EMenu::Defense: if (Defense) Defense->Paint(*My, P); break;
	case EMenu::Map: if (Fingers::Used()) My->PhoneMap(P); else My->Map(P); FPhoneQuickStart::NoteGarageBackPainted(); break;
	case EMenu::Hard: My->HowHard(P); break;
	case EMenu::Ride: if (Fingers::Used()) My->PhoneRide(P); else My->Ride(P); break;
	case EMenu::Towers: if (Fingers::Used()) My->PhoneTowers(P); else My->Towers(P); FPhoneQuickStart::NoteGarageBackPainted(); break;
	case EMenu::Garage: if (Fingers::Used()) My->PhoneGarage(P); else My->GaragePage(P); FPhoneQuickStart::NoteGaragePainted(); break;
	case EMenu::Settings: if (Fingers::Used()) My->Thumb.Page(P, W, H, Now); else My->Settings(P); break;
	case EMenu::Pause: My->Pause(P); break;
	case EMenu::Result: if (Fingers::Used()) My->PhoneResult(P); else My->Result(P); break;
	case EMenu::Meet: My->Meet(P); break;
	case EMenu::Book: My->Book(P); break;
	case EMenu::Together: My->Together(P); break;
	case EMenu::Races: My->RaceClub(P); break;
	case EMenu::Trophies: My->Trophies(P); break;
	case EMenu::Passport: My->Passport(P); break;
	case EMenu::Today: My->Today(P); break;
	default: break;
	}
	if (bUnder && Fingers::Has()) { My->PhoneSheetFor(true); P.Geo = PhonePainter(All).Geo; ++P.Layer; }
	My->bUnder = false;
	if (bAsking) My->Question(P);
	else if (bCredits) My->Credits(P);
	else if (bThumbTop) My->Thumb.Top(P, W, H);
	else if (!ListOf.IsNone()) My->Choices(P);
	Spots.End();
	if (Me().HasUnwrittenProgress() || FGameSettings::Get().bUnsaved || FRoundSave::Get().bUnsaved)
	{
		const FString S = TEXT("Can't save. Check free space and folder permissions. The game will retry.");
		const float SW = Measure(S, Font(EFont::Bold, 28)).X;
		const float Y = IsPrep() ? 112.f : H - 92.f; // there the big buttons are at the bottom
		P.Plate(EPlate::Red, { (W - SW) * .5f - 40, Y }, { SW + 80, 72 });
		P.Text(S, { W * .5f, Y + 17 }, EFont::Bold, 28, Cream, EAlign::Center);
	}
	My->Bits(P);
	// Tower Defense opens behind the postcard that led there, or under water with its own name on it.
	if (!ShowsIsland() || !LeaveTo.IsNone()) Wash(P, Washed(), LeaveTo);
	else if (!FMenuWay::Arrives(P, "TowerDefense", W, H, Washed())) Wash(P, Washed(), ADriveMap::NameOf(Owner->GetWorld()));
	if (!bGoing && LeaveTo.IsNone()) Spots.DrawDuck(P, Dt, FGameSettings::Live.bCalm || FWorldOff::Enabled() ? 0.0 : Now);
	return P.Layer + 1;
}

/** In the strip along the bottom edge that every page and sign leaves free: its outline starts 24 pixels above the edge. Cards end 28 above it, the race's sign 33 at its smallest. */
void SMenuScreens::Frames(const FPainter& P) const { P.Text(FPhoneScreen::Counter(FrameTime), { W * .5f, H - 27 }, EFont::Black, 22, Cream, EAlign::Center, 3.f); }

// ---------------------------------------------------------------- title

UWorld* SMenuScreens::World() const { return Owner.IsValid() ? Owner->GetWorld() : nullptr; }

bool SMenuScreens::IsNew() const { return Me().Rounds() == 0 && Me().Points() == 0; }

/** The map that the last one has opened, while nobody has won there yet. */
FName SMenuScreens::NextMap(FName Map) const
{
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows)
		if (const FName To = R.Name("Unlocks"); R.Name("Kind") == "Map" && R.Name("OpensWith") == Map && Me().CanUse("Map", To) && !Me().HasWon(To)) return To;
	return NAME_None;
}

/** Play opens on the last map. Once that is won, the sign names the new one. */
FString SMenuScreens::UpNext() const
{
	if (const FName To = NextMap(Pick.Map); !To.IsNone()) return TEXT("New: ") + MapTitle(To);
	const FDifficultyInfo* D = FGameData::Get().Difficulties.Find(Pick.Difficulty);
	return TEXT("Last: ") + MapTitle(Pick.Map) + (D ? TEXT(", ") + D->DisplayName : FString());
}

void SMenuScreens::Honk()
{
	if (Now - HonkAt < .5 || bGoing) return;
	HonkAt = Now;
	TitleCar.Honk();
	HonkSays = PassportGifts::Honk(World());
}

void SMenuScreens::Play()
{
	if (bGoing) return;
	FMenuWay::Forget();
	// Never in front of a round that waits: whoever has one knows the game, and there is room for one.
	if (Me().OffersTutorial() && !HasContinue()) { OfferTutorial(); return; }
	DriveOff();
}

void SMenuScreens::DriveOff()
{
	Sound(TEXT("ui_click"), 3);
	if (Fingers::Used()) { Open(EMenu::Map); return; } // on a phone nobody waits for a page
	bGoing = true; GoAt = Now;
}

void SMenuScreens::OfferTutorial()
{
	FAsk Q;
	Q.Title = FTutorial::OfferTitle();
	Q.Text = FTutorial::OfferText(Me().StartPoints(), TutorialGift());
	Q.No = TEXT("Play tutorial"); Q.Yes = TEXT("Skip to maps"); Q.YesKind = EPlate::Teal;
	Q.bEscCloses = true;
	Q.OnNo = [this] { StartTutorial(); };
	Q.OnYes = [this] { Me().SkipTutorial(); DriveOff(); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::Title(FPainter& P)
{
	const FKeyName KeyHonk = FGameSettings::Get().Hint(EAct::Honk);
	const float Z = FMath::Max((W + SheetRim.Left + SheetRim.Right) / 1920.f, (H + SheetRim.Top + SheetRim.Bottom) / 1080.f), Go = bGoing && !bTravels ? Now - GoAt : 0.f;
	const FVector2f Pic((W - 1920 * Z) * .5f, H + SheetRim.Bottom - 1080 * Z);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x8FC3E8));
	P.Image(TEXT("title"), Pic, FVector2f(1920, 1080) * Z);

	if (FTitleCar::bTryHonk) { FTitleCar::bTryHonk = false; Honk(); }
	TitleCar.Step(Now, FGameSettings::Live.bCalm);
	const TCHAR* Vehicle = TitleVehicle();
	if (FTitleCar::Ready()) TitleCar.Paint(P, Pic, Z, bGoing ? FMath::Clamp(Go / .62f, 0.f, 1.f) : -1.f, Vehicle);
	else
	{
		// The old picture. Its water is painted into the same picture as the car, so it stands still, also when it honks, and only Play moves it.
		FVector2f Move(0, 0); float Grow = 1, Turn = 0;
		if (bGoing)
		{
			const float T = FMath::Clamp(Go / .62f, 0.f, 1.f);
			if (T < .25f) { const float A = T / .25f; Move = FVector2f(30, 14) * A; Grow = 1.f - .04f * A; }
			else { const float A = FMath::Pow((T - .25f) / .75f, 2.2f); Move = FMath::Lerp(FVector2f(30, 14), FVector2f(-620, 240), A); Grow = FMath::Lerp(.96f, 3.1f, A); Turn = -4.f * A; }
		}
		const FVector2f CarSize(1130.25f, 511.5f);
		const FPainter Car = P.Group(Pic + (FVector2f(789.75f, 568.5f) + Move) * Z, CarSize * Z, Grow, Turn, { .45f, .7f });
		if (Vehicle)
		{
			if (!TitleCar.DrawPair(Car, FVector2f(648, 477) * Z, FVector2f(748, 522) * Z)) Car.Image(Vehicle, FVector2f(375, -35) * Z, FVector2f(540, 540) * Z);
		}
		else Car.Image(TEXT("title-car"), { 0, 0 }, CarSize * Z);
		P.Layer = Car.Layer;
	}
	TitleGuest(P, Pic, Z);
	if (const float T = Now - HonkAt; T < .8f)
	{
		float Angle; const float S = Slam(T / .3f, Angle);
		const FPainter Q = P.Group({ W - 1000, H - 570 }, { 440, 100 }, S, Angle - 8.f);
		Q.Text(HonkSays, { 220, 0 }, EFont::Sign, 84, Mustard, EAlign::Center, 7, 6);
		P.Layer = Q.Layer;
	}

	// The logo falls in on its ropes, and its eyes watch the duck.
	const float In = bSeen ? 1.f : FMath::Clamp((Now - PageAt) / .8f, 0.f, 1.f);
	const float Fall = In < .6f ? FMath::Lerp(-480.f, 22.f, EaseOut(In / .6f)) : In < .8f ? FMath::Lerp(22.f, -8.f, (In - .6f) / .2f) : FMath::Lerp(-8.f, 0.f, (In - .8f) / .2f);
	const FVector2f LogoSize = FVector2f(806, 397.4f) * (Fingers::Used() ? .68f : 1.f);
	const FPainter Logo = P.Group({ 40, 20 + Fall }, LogoSize, 1, In < .6f ? -3.f * (1.f - In / .6f) : 0.f, { .5f, 0 });
	Logo.Image(TEXT("logo-noeyes"), { 0, 0 }, LogoSize);
	if (Now > BlinkAt + .13) BlinkAt = Now + FMath::FRandRange(2.6f, 5.8f);
	const bool bBlink = Now > BlinkAt;
	for (const float X : { .486f, .675f })
	{
		const FVector2f Eye(LogoSize.X * X, LogoSize.Y * .705f);
		FVector2f Look(0, 0);
		if (const FSpot* S = Spots.Get()) { Look = S->At + FVector2f(S->Size.X * .5f, -40) - Eye - FVector2f(40, 20); Look = Look.GetSafeNormal() * 17.f; }
		Logo.Image(TEXT("logo-pupil"), Eye + Look * LogoSize.X / 806.f - FVector2f(24, bBlink ? 3 : 24.5f) * LogoSize.X / 806.f, FVector2f(48, bBlink ? 6.f : 49.f) * LogoSize.X / 806.f);
	}
	P.Layer = Logo.Layer;

	const float Rise = bSeen ? 1.f : EaseOut((Now - PageAt - .45f) / .4f);
	if (Rise > 0.f && !bGoing && Fingers::Used()) { FPainter Q = P.Faded(Rise); PhoneTitle(Q); P.Layer = Q.Layer; }
	else if (Rise > 0.f && !bGoing)
	{
		FPainter Q = P.Faded(Rise);
		const bool bWaits = HasContinue();
		const bool bFirst = !bWaits && (IsNew() || Me().OffersTutorial());
		// The four ways to play hang below each other, with the usual game on the big sign. Everything else is smaller and below them.
		const float Wide = WaitingWide;
		float Y = 436.f + (1.f - Rise) * 60.f;
		const FString Usual = FMenuWay::NameOf("Maps"), Under = Me().OffersTutorial() ? FString(TEXT("Tutorial or maps")) : bFirst ? FString(TEXT("Choose a map")) : UpNext();
		if (bWaits)
		{
			constexpr float New = 196.f;
			Plank(Q, "Play", 58 + Wide - New, Y, New, TEXT("Maps"), [this] { Play(); }, true, EPlate::Mustard, TEXT("A new round"));
			ContinuePlank(Q, Y, Wide - New - 20.f);
		}
		else Plank(Q, "Play", 58, Y, Wide, Usual, [this] { Play(); }, true, EPlate::Mustard, Under);
		Y = FMenuWay::Signs(*this, Q, 58, Y + 144.f, Wide, 98.f);
		const auto Small = [&](FName Id, float X, float Size, const TCHAR* Text, TFunction<void()> Act, EPlate Kind = EPlate::Navy) { Button(Q, Id, Kind, { 58 + X, Y }, { Size, 58 }, Text, 25, MoveTemp(Act), nullptr, true); };
		const FString N = Number(Me().Points());
		const float NW = Measure(N, Font(EFont::Black, 27)).X, Garage = FMath::Clamp(206.f + NW, 250.f, 316.f);
		Small("Garage", 0, Garage, TEXT(""), [this] { GarageDoor(); });
		Q.Text(TEXT("Garage"), { 58 + 22, Y + 13 }, EFont::Sign, 25, Cream);
		Q.Text(N, { 58 + Garage - 20, Y + 12 }, EFont::Black, 27, Cream, EAlign::Right);
		Bolt(Q, { 58 + Garage - 20 - NW - 36, Y + 14 }, 30);
		Small("Book", Garage + 12, Wide - Garage - 12, TEXT("All upgrades"), [this] { OpenBook(); });
		Y += 68.f;
		Small("Tutorial", 0, 184, TEXT("Tutorial"), [this] { StartTutorial(); }, bFirst ? EPlate::Teal : EPlate::Navy);
		Small("Settings", 196, 196, TEXT("Settings"), [this] { OpenSettings(); });
		Small("Quit", 404, Wide - 404, TEXT("Quit"), [this] { Press(EKeys::Escape); });
		if (!FMenuWay::Card(*this, Q) && !FMenuWay::Leaving()) DriverBadge(Q); // the postcard takes its place
		if (On("Tutorial"))
		{
			const FString Words = FTutorial::OfferText(Me().StartPoints(), TutorialGift());
			const float Tall = Q.Faded(0.f).Wrapped(Words, { 0, 0 }, 594, EFont::Bold, 27, Cream, 1.15f);
			Q.Plate(EPlate::Navy, { W - 706, 262 }, { 648, Tall + 44 });
			Q.Wrapped(Words, { W - 679, 284 }, 594, EFont::Bold, 27, Cream, 1.15f);
		}
		P.Layer = Q.Layer;
	}
	const float KW = P.Key(KeyHonk, { 58, H - 68 });
	const float HonkW = Fingers::Used() ? 0.f : P.Text(TEXT("Honk"), { 72 + KW, H - 66 }, EFont::ExtraBold, 26, Cream, EAlign::Left, 4);
	if (Rise > 0.f && !bGoing && !Fingers::Used()) Button(P, "Credits", EPlate::Navy, { 72 + KW + HonkW + 30, H - 72 }, { 150, 50 }, TEXT("Credits"), 21, [this] { bCredits = true; Spots.ForgetButtons(); Spots.Focus("CloseCredits"); Sound(TEXT("ui_click"), 3); }, nullptr, true);
	if (Rise > 0.f && !bGoing && !Fingers::Used())
	{
		const FTrophies& Mine = FTrophies::Get();
		Button(P, "Trophies", EPlate::Teal, { 72 + KW + HonkW + 196, H - 72 }, { 290, 50 }, FString::Printf(TEXT("Achievements %d/%d"), Mine.HowMany(), FTrophies::All().Num()), 21, [this] { OpenTrophies(); }, nullptr, true);
		const float Next = 72 + KW + HonkW + 196 + 290 + 14;
		const int32 Gifts = PassportGifts::Waiting();
		const FPassportCount Has = ::Passport::Count();
		Button(P, "Passport", Gifts ? EPlate::Mustard : EPlate::Teal, { Next, H - 72 }, { 232, 50 }, Gifts ? FString(TEXT("Pick a gift!")) : FString::Printf(TEXT("Passport %d/%d"), Has.OnPage(), Has.PerPage), 21, [this] { OpenPassport(); }, nullptr, true);
		Button(P, "Today", ::Passport::DidToday() ? EPlate::Navy : EPlate::Teal, { Next + 246, H - 72 }, { 148, 50 }, TEXT("Today"), 21, [this] { OpenToday(); }, nullptr, true);
	}
#if !defined(WB_HARNESS)
	// The title uses the local build date, without the diagnostic time or commit.
	static const FString Release = []
	{
		const TSharedPtr<FJsonObject> Stamp = UPlayLog::Stamp();
		FString NumberText, Version;
		if (!Stamp || !Stamp->TryGetStringField(TEXT("displayVersion"), NumberText) || NumberText.IsEmpty()) return FString();
		FString Label = TEXT("Version ") + NumberText;
		FDateTime Date;
		if (Stamp->TryGetStringField(TEXT("version"), Version) && FDateTime::ParseIso8601(*Version.Left(10), Date))
			Label += TEXT(" · ") + Date.ToFormattedString(TEXT("%e %B %Y")).TrimStart();
		return Label;
	}();
	if (!Release.IsEmpty())
	{
		const UGameInstance* Game = Owner.IsValid() ? Owner->GetGameInstance() : nullptr;
		const UTunePanel* Tuning = Game ? Game->GetSubsystem<UTunePanel>() : nullptr;
		if (!Tuning || !Tuning->IsOpen()) P.Text(Release, { W - 30, H - 58 }, EFont::ExtraBold, 26, Cream, EAlign::Right, 4);
	}
#endif
	if (!Me().Notice.IsEmpty())
	{
		const float TW = FMath::Min(Measure(Me().Notice, Font(EFont::Bold, 28)).X, 1000.f);
		P.Plate(EPlate::Cream, { W - 60 - TW - 60, 34 }, { TW + 60, Measure(Me().Notice, Font(EFont::Bold, 28)).X > 1000 ? 106.f : 72.f });
		P.Wrapped(Me().Notice, { W - 90 - TW, 52 }, 1004, EFont::Bold, 28, Ink);
	}
	if (FMenuWay::Leaving()) { Spots.Begin(); FMenuWay::OnTheWay(*this, P); return; }
	if (bGoing)
	{
		// Water washes over the screen, and the map is behind it.
		Wash(P, FMath::Clamp((Go - WashStart) / (WashEnd - WashStart), 0.f, 1.f));
	}
}

void SMenuScreens::WarnOfFlashes()
{
	if (Page != EMenu::Title || bAsking || bCredits || bGoing || bArriving || !LeaveTo.IsNone() || !bPainted || Settle.IsUp() || Now - PageAt < .6) return;
	FGameSettings& Mine = FGameSettings::Get();
	if (Mine.WasTold(FlashHint)) return;
	// The robots that walk the menus expect the plain title. Their own test, and F1 on PC comfort, ask for the question.
	static const bool bRobot = FCString::Stristr(FCommandLine::Get(), TEXT("Test=")) != nullptr || FSafeFile::IsTest();
	if (bRobot && !bFlashesAnyway) return;
	const auto Say = [this](int32 Calm)
	{
		FGameSettings::Get().Set("calm", Calm, Owner.IsValid() ? Owner->GetWorld() : nullptr);
		FGameSettings::Get().Tell(FlashHint);
	};
	FAsk Q;
	Q.Title = TEXT("Flashing lights");
	Q.Text = TEXT("This game has bright flashes, lightning and fast pictures. They can cause seizures in people with photosensitive epilepsy.\nCalm shows fewer of them, but not none. You can change it any time under Settings, Comfort.");
	Q.Yes = TEXT("Play it calm"); Q.No = TEXT("Show everything"); Q.YesKind = EPlate::Teal;
	Q.OnYes = [Say] { Say(1); };
	Q.OnNo = [Say] { Say(0); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::Credits(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const FVector2f Size(1180, 760), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(TEXT("Credits"), At + FVector2f(56, 34), EFont::Sign, 66, Mustard);
	const TPair<const TCHAR*, const TCHAR*> Rows[] = { { TEXT("Game"), TEXT("Ebrar, with the help of AI tools. Some of the songs were generated with Google Flow Music.") }, { TEXT("Lettering"), TEXT("Bowlby One by Vernon Adams, SIL Open Font License") }, { TEXT("Text"), TEXT("Barlow by Jeremy Tribby, SIL Open Font License") },
		{ TEXT("Instruments"), TEXT("MuseScore_General by S. Christian Collins, Frank Wen, Michael Cowgill and others, MIT License") },
		// Epic asks for these two sentences word for word. The licenses themselves lie in the folder that Game/Tools/make_zip.py makes.
		{ TEXT("Engine"), TEXT("Wipeout Buggy uses Unreal\u00AE Engine. Unreal\u00AE is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal\u00AE Engine, Copyright 1998 \u2013 2027, Epic Games, Inc. All rights reserved.") },
		{ TEXT("All licenses"), TEXT("In the folder \"Licenses\", next to the game.") }, { TEXT("Special thanks"), TEXT("A rubber duck, for holding on.") } };
	float Y = At.Y + 132;
	const bool bPhone = FPhoneHeat::On() || Fingers::Has();
	for (const auto& R : Rows)
	{
		if (bPhone && FCString::Strcmp(R.Key, TEXT("All licenses")) == 0) continue; // no loose Licenses folder on iPhone yet
		P.Text(R.Key, { At.X + 56, Y }, EFont::ExtraBold, 29, Mustard);
		Y += P.Wrapped(R.Value, { At.X + 382, Y }, 742, EFont::Bold, 29, Cream, 1.2f) + 12;
	}
	Button(P, "CloseCredits", EPlate::Cream, { At.X + 56, At.Y + Size.Y - 118 }, { 230, 76 }, TEXT("Back"), 32, [this] { bCredits = false; Spots.ForgetButtons(); Spots.Focus("Credits"); Sound(TEXT("ui_back"), 2); }, &KeyBack, false, true);
}

