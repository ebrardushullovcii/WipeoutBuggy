// Both endings of the giant dam: the last ride on the king's golden board, and the wave that swallows everything. See DamFinale.h.
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "FinaleScreen.h"
#include "Fingers.h"
#include "FxField.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "MovingWater.h"
#include "Profile.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "Sea.h"
#include "SoundBoard.h"
#include "TankActor.h"
#include "UnrealClient.h"
#include "ViewCull.h"

namespace
{
	/** In the order of their numbers on the postcard. */
	const FName Surfers[6] = { "kip", "coco", "finn", "luna", "bo", "june" };
	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	int32 NumberOf(FName Surfer) { for (int32 i = 0; i < 6; ++i) if (Surfers[i] == Surfer) return i; return 0; }

	/** Where the Plughole and the wall are, and where the camera stands for the postcard. Map metres. */
	const FVector Drain(188, 238, 0), Wall(0, -200, 44), PhotoFrom(-9, -243, 57.6), PhotoTo(-1.7, -204, 49.7);
	constexpr float Empty = -50.f, PhotoFov = 76.f, RoundDrain = 12.f, PastDrain = 21.f;

	UTexture2D* ToTexture(int32 W, int32 H, const TArray<FColor>& Pixels)
	{
		UTexture2D* T = UTexture2D::CreateTransient(W, H, PF_B8G8R8A8);
		if (!T) return nullptr;
		T->SRGB = true; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = TA_Clamp; T->NeverStream = true;
		FTexture2DMipMap& Mip = T->GetPlatformData()->Mips[0];
		FMemory::Memcpy(Mip.BulkData.Lock(LOCK_READ_WRITE), Pixels.GetData(), (SIZE_T)W * H * sizeof(FColor));
		Mip.BulkData.Unlock();
		T->UpdateResource();
		return T;
	}
}

// ---------------------------------------------------------------- beginning and end

void ADamFinale::WinRound(bool bStay)
{
	ACrowd* Crowd = Round->Crowd();
	const ERoundPhase Phase = Round->GetPhase();
	if (Phase != ERoundPhase::Fighting && Phase != ERoundPhase::Won) return;
	// The round only ends when nobody is left. So everybody steps aside for a moment, and comes back to watch.
	TArray<FSurfer> Rest = MoveTemp(Crowd->Surfers);
	Round->SkipQueue();
	RoundClock::SendHome(*Crowd); // the clock goes on: the round may, as an endless one
	if (Phase == ERoundPhase::Fighting) Round->CheckEnd();
	if (!bStay) return;
	Rest.RemoveAll([](const FSurfer& S) { return S.bDead || S.Info->Name == "SurferKing"; });
	Crowd->RestoreSurfers(MoveTemp(Rest));
	const double Until = Crowd->Clock() + 30.0;
	for (FSurfer& S : Crowd->Surfers)
	{
		// They drop their arms and turn to the wave.
		if (S.bInBreaker) Crowd->WalkOn(S);
		if (!Crowd->Hold(S, 30.f, ESurferClip::Idle, true)) S.StopUntil = S.StaggerUntil = Until;
		S.Yaw = S.WasYaw = -90.f;
	}
}

void ADamFinale::Begin(EFinaleAct What)
{
	USoundBoard::bOwnEnd = true; USoundBoard::bBossEarly = false;
	Now = What;
	EndT = RealT = 0.f; Clock = Was = -1.f;
	CardAt = -1.f; SkipHeld = Slide = SlideSpeed = Flip = FlipSpeed = 0.f; Chosen = 0; PaidRound = -1;
	bThumb = bThumbSkips = bThumbHit = false; ThumbOn = INDEX_NONE;
	bSkipReleased = bCleared = bPaid = bLoneCard = false; bCut = true;
	FloodT = BurstT = WhirlT = -1.f;
	HushNow = 0.f;
	Picture = Soft = nullptr;
	const TArray<FFinaleThing>& Things = FFinalePlan::Get().Things;
	Got.Reset(); Got.SetNum(Things.Num());
	GotLift.Init(false, 6); GotRing.Init(false, Things.FilterByPredicate([](const FFinaleThing& T) { return !T.bLift; }).Num());
	if (What == EFinaleAct::Win) WinRound(true);
	// A menu, loot picker or the building view would stand in front of it.
	if (Round->Loot() && Round->Loot()->IsPicking()) Round->Loot()->Close();
	if (Round->IsBuilding()) Round->SetBuilding(false);
	if (What == EFinaleAct::Win) Speed(FFinalePlan::Get().Rule("SlowSpeed"));
}

void ADamFinale::Finish(bool bToStart)
{
	const bool bWasOn = Now != EFinaleAct::None;
	Speed(1.f);
	LeaveSeat();
	if (Round) LetGo();
	Now = EFinaleAct::None;
	bOver = true; bLoneCard = false; CardAt = -1.f;
	Picture = Soft = nullptr;
	HushNow = 1.f; USoundBoard::bOwnEnd = USoundBoard::bBossEarly = false;
	for (TPair<FName, float>& L : USoundBoard::Extra) L.Value = 0.f;
	if (ARoundController* PC = Player()) PC->Watch.Reset();
	if (Round) Round->bQuiet = false;
	if (!bWasOn || !Round) return;
	if (!bCleared && Round->GetPhase() == ERoundPhase::Won) RoundClock::SendHome(*Round->Crowd());
	bCleared = true;
	if (bToStart && Car) Car->BackToStart();
}

bool ADamFinale::HoldsResults(const UWorld* World)
{
	const ADamFinale* Me = Get(World);
	return Me && Me->Now != EFinaleAct::None;
}

void ADamFinale::Press(int32 Button)
{
	if (Now != EFinaleAct::Win || ResultSeconds() < .5f) return;
	SMenuScreens* Pages = Menu();
	Round->Noise2D("Click");
	Finish(Button == 0);
	if (!Pages) { if (Button == 0) Round->KeepGoing(); else Round->Restart(); return; }
	if (Button == 0) Pages->SkipToEndless();
	else Pages->Open(Button == 1 ? EMenu::Garage : EMenu::Title);
}

// ---------------------------------------------------------------- camera and keys

void ADamFinale::Look(const FVector& From, const FVector& At, float Fov)
{
	ARoundController* PC = Player();
	const bool bWasCut = bCut;
	if (bCut) { EyeAt = From; EyeTo = At; bCut = false; }
	else
	{
		const float Dt = GetWorld()->GetDeltaSeconds();
		EyeAt = FMath::VInterpTo(EyeAt, From, Dt, 7.f); EyeTo = FMath::VInterpTo(EyeTo, At, Dt, 9.f);
	}
	const FTransform T((EyeTo - EyeAt).Rotation(), EyeAt);
	// The controller has a camera that stands wherever it is told. It moved before the board did, so it gets the new place here as well.
	PC->Watch = T;
	if (ACameraActor* Eye = Cast<ACameraActor>(PC->GetViewTarget())) { Eye->SetActorTransform(T); Eye->GetCameraComponent()->SetFieldOfView(Fov); }
	if (bWasCut) FViewCull::NotifyCameraCut(GetWorld(), 2, true);
}

bool ADamFinale::CanSkip() const
{
	if (Now == EFinaleAct::Lose) return !ShowsCard() && EndT > .5f;
	return Now == EFinaleAct::Win && !ShowsCard() && EndT < FFinalePlan::Get().Rule("PhotoAt") - .2f && EndT > (bWonBefore ? .5f : FFinalePlan::Get().Rule("ClearAt"));
}

void ADamFinale::Hold()
{
	if (bHolds || Now == EFinaleAct::None || (Menu() && Menu()->IsOpen()) || ResultSeconds() >= 0.f) return;
	bHolds = true;
	UGameplayStatics::SetGamePaused(this, true);
	UE_LOG(LogTemp, Display, TEXT("Finale paused at second %.1f"), EndT);
}

void ADamFinale::LetGo()
{
	if (!bHolds) return;
	bHolds = bSkipReleased = false;
	SkipHeld = 0.f;
	Round->GoOn(); // stays paused if a page is open
	UE_LOG(LogTemp, Display, TEXT("Finale goes on at second %.1f"), EndT);
}

bool ADamFinale::Finger(ETouchType::Type Type, FVector2f Pixels, FVector2f Window)
{
	if (bHolds) { if (Type == ETouchType::Ended) LetGo(); return true; }
	if (Now != EFinaleAct::Win) return false;
	if (Type == ETouchType::Began)
	{
		bThumb = true; ThumbFrom = Pixels; ThumbReach = FMath::Max(Window.Y * .12f, 1.f);
		bThumbSkips = bThumbHit = CanSkip() && SFinaleScreen::SkipAt(Pixels, Window);
		ThumbOn = ResultSeconds() >= .5f ? SFinaleScreen::ButtonAt(Pixels, Window) : INDEX_NONE;
		if (ThumbOn != INDEX_NONE) Chosen = ThumbOn;
	}
	Thumb = Pixels;
	if (Type == ETouchType::Ended)
	{
		const int32 On = ThumbOn;
		bThumb = bThumbSkips = false; ThumbOn = INDEX_NONE;
		if (On != INDEX_NONE && SFinaleScreen::ButtonAt(Pixels, Window) == On) Press(On);
	}
	return true;
}

void ADamFinale::Keys(float Dt)
{
	ARoundController* PC = Player();
	if (PC->Menu() && PC->Menu()->IsOpen()) return;
	const auto Down = [PC](std::initializer_list<FKey> All) { for (const FKey& K : All) if (PC->IsInputKeyDown(K)) return true; return false; };
	const auto Hit = [PC](std::initializer_list<FKey> All) { for (const FKey& K : All) if (PC->WasInputKeyJustPressed(K)) return true; return false; };
	const FGameSettings& Set = FGameSettings::Get();
	const bool bThumbNow = bThumbHit; bThumbHit = false;
	const bool bHit = bThumbNow || Hit({ Set.KeyOf(EAct::Accept,false), EKeys::SpaceBar, EKeys::Escape, Set.KeyOf(EAct::Accept,true), Set.KeyOf(EAct::Back,true) });
	const bool bHeld = bThumbSkips || Down({ Set.KeyOf(EAct::Accept,false), EKeys::SpaceBar, EKeys::Escape, Set.KeyOf(EAct::Accept,true), Set.KeyOf(EAct::Back,true) });
	const FFinalePlan& Plan = FFinalePlan::Get();

	// Boost and the handbrake also skip. A press carried over from the fight must end first.
	if (!bHeld) bSkipReleased = true;
	if (CanSkip())
	{
		// The first time it takes a second, so nobody who still brakes from the fight misses it.
		const bool bAtOnce = SkipsAtOnce();
		SkipHeld = bHeld && bSkipReleased ? FMath::Min(SkipHeld + Dt / FMath::Max(Plan.Rule("SkipHold"), .05f), 1.f) : 0.f;
		if (bAtOnce ? bHit : SkipHeld >= 1.f)
		{
			SkipHeld = 0.f; bCut = true; Speed(1.f);
			EndT = Clock = Was = Plan.Rule(Now == EFinaleAct::Lose ? "LoseSeconds" : "PhotoAt") - .02f;
			if (Now == EFinaleAct::Lose) Clock = Plan.Rule("LoseDam") - .02f; // his tune still begins
		}
		return;
	}
	SkipHeld = 0.f;
	if (Now == EFinaleAct::Lose && ShowsCard() && CardSeconds() > .6f && bHit) { Finish(false); return; }
	if (Now != EFinaleAct::Win || ResultSeconds() < .5f) return;
	if (Hit({ Set.KeyOf(EAct::NavLeft,false), Set.KeyOf(EAct::NavLeft,true), EKeys::Gamepad_LeftStick_Left, Set.KeyOf(EAct::Left, false) })) Chosen = FMath::Max(Chosen - 1, 0);
	if (Hit({ Set.KeyOf(EAct::NavRight,false), Set.KeyOf(EAct::NavRight,true), EKeys::Gamepad_LeftStick_Right, Set.KeyOf(EAct::Right, false) })) Chosen = FMath::Min(Chosen + 1, 2);
	if (!PC->UsingGamepad() && !Fingers::Used())
	{
		// The round's controller hides the pointer after a round, because its own page has a duck for that.
		PC->bShowMouseCursor = true; PC->CurrentMouseCursor = EMouseCursor::Default;
		double X, Y; int32 W = 0, H = 0;
		PC->GetViewportSize(W, H);
		if (PC->GetMousePosition(X, Y))
		{
			const int32 Over = SFinaleScreen::ButtonAt(FVector2f(X, Y), FVector2f(W, H));
			if (Over != INDEX_NONE) { Chosen = Over; if (Hit({ EKeys::LeftMouseButton })) { Press(Over); return; } }
		}
	}
	if (Hit({ Set.KeyOf(EAct::Accept,false), EKeys::SpaceBar, Set.KeyOf(EAct::Accept,true) })) Press(Chosen);
}

// ---------------------------------------------------------------- the postcard

float ADamFinale::ResultSeconds() const
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	return Now == EFinaleAct::Win && ShowsCard() ? CardSeconds() - (Plan.Rule("ResultsAt") - Plan.Rule("CardAt")) : -1.f;
}

int32 ADamFinale::PointsForRide() const
{
	if (!Round || !Round->HasSetup() || FRoundSave::Get().HasGuest()) return 0;
	int32 N = 0;
	for (bool b : GotRing) N += b;
	for (bool b : GotLift) N += b;
	return N * FMath::RoundToInt(FFinalePlan::Get().Rule("RidePoints"));
}

void ADamFinale::ForgetShot()
{
	if (Shot.IsValid()) UGameViewportClient::OnScreenshotCaptured().Remove(Shot);
	Shot.Reset(); bShotDone = false;
}

void ADamFinale::TakePhoto()
{
	CardAt = EndT;
	Picture = Soft = nullptr;
	Noise(TEXT("camera_click"));
	ForgetShot();
	// The next picture that is drawn comes back here, without the signs in front of it. Until then the frame shows the game itself.
	Shot = UGameViewportClient::OnScreenshotCaptured().AddWeakLambda(this, [this](int32 W, int32 H, const TArray<FColor>& All)
	{
		bShotDone = true;
		if (!ShowsCard() || W < 32 || H < 32 || All.Num() < W * H) return;
		TArray<FColor> Solid(All.GetData(), W * H);
		for (FColor& C : Solid) C.A = 255;
		Picture = ToTexture(W, H, Solid);
		// Stretched over the whole screen, a tiny copy looks as soft as a real blur.
		constexpr int32 Wide = 64, High = 36;
		TArray<FColor> Small; Small.SetNumUninitialized(Wide * High);
		for (int32 y = 0; y < High; ++y) for (int32 x = 0; x < Wide; ++x)
		{
			int32 R = 0, G = 0, B = 0, N = 0;
			for (int32 v = y * H / High; v < FMath::Max((y + 1) * H / High, y * H / High + 1); v += 4) for (int32 u = x * W / Wide; u < FMath::Max((x + 1) * W / Wide, x * W / Wide + 1); u += 4) { const FColor& C = Solid[v * W + u]; R += C.R; G += C.G; B += C.B; ++N; }
			Small[y * Wide + x] = FColor(R / FMath::Max(N, 1), G / FMath::Max(N, 1), B / FMath::Max(N, 1), 255);
		}
		Soft = ToTexture(Wide, High, Small);
	});
	FScreenshotRequest::RequestScreenshot(FString(), false, false);
}

bool ADamFinale::CanWaitOnTitle() const
{
	if (Now != EFinaleAct::Win || bPaid || !Round || Round->FromMoment()) return false;
	const UProfile* P = UProfile::Get(this);
	auto& Saved = FRoundSave::Get();
	return P && Saved.Has(*P) && Saved.IsFinish(*P);
}

void ADamFinale::WaitOnTitle()
{
	if (!CanWaitOnTitle() || !Menu()) return;
	Finish(false);
	Menu()->Open(EMenu::Title);
}

void ADamFinale::TryCard()
{
	if (!Round || Now != EFinaleAct::None) return;
	if (bLoneCard) { bLoneCard = false; CardAt = -1.f; Round->bQuiet = false; return; }
	bLoneCard = true; EndT = 0.f;
	Round->bQuiet = true;
	TakePhoto();
}

// ---------------------------------------------------------------- you win

void ADamFinale::TryWin(float From)
{
	if (!Round) return;
	TryKing(.2f);
	SeenWave = Round->Wave(); // so the wave doesn't begin once more
	bKingCame = true;
	Begin(EFinaleAct::Win);
	if (From <= 0.f) return;
	Speed(1.f);
	EndT = Clock = Was = From - .02f;
	RealT = 1.f;
}

void ADamFinale::Win(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const float ClearAt = Plan.Rule("ClearAt"), JumpAt = Plan.Rule("JumpAt"), PhotoAt = Plan.Rule("PhotoAt"), Curtain = Plan.Rule("CurtainFrom");
	// Without the hook in MenuScreens.cpp the results come after a moment, as they always did. Then this makes room for them.
	if (SMenuScreens* Pages = Menu(); Pages && Pages->IsOpen()) { Finish(false); return; }
	EndT += Dt * (EndT > ClearAt && EndT < JumpAt ? FMath::Max(Wish.RideSpeed, .1f) : 1.f);
	Keys(Dt);
	if (Now != EFinaleAct::Win) return;
	SetClock(EndT);
	const float T = EndT;
	if (RealT > Plan.Rule("SlowSeconds")) Speed(1.f);
	if (T > .3f) Round->bQuiet = true;
	const UProfile* Me = UProfile::Get(this);
	if (PaidRound < 0 && RealT > .4f && Me) PaidRound = Me->Points() - BankBefore;

	if (Passes(0.f)) Noise(TEXT("king_wipeout"));
	if (Passes(2.4f)) Noise(TEXT("ultimate_wave_breaks"));
	Lake = Plan.Water.Line(T).X;

	// ---- the wave tips over, comes closer, and sinks into the lake that comes with it
	const FVector F = Plan.Foot.Line(T);
	const bool bWave = T < Plan.Foot.End() && F.Y > 1.f;
	Leans = FMath::FInterpTo(Leans, .42f * Smooth((T - .8f) / 3.5f), Dt, 3.f);
	WaveH = bWave ? F.Y * Wish.WaveSize : 0.f;
	ShowWave(F.X, WaveH, Leans, T < 6.f ? 2.f : 0.f, .3f);
	if (bWave && T > 2.4f) ShowFoam(F.X, WaveH, T, true);

	if (T < ClearAt)
	{
		// The king goes round in his own drain. For the last part he wears almost nothing.
		if (T < 7.3f) Art.Put(T * 30.f < 92.f ? FName("King2") : FName("King3"), FTransform(FPropArt::Facing(KingYaw), KingAt), "Wipeout", T);
		const FVector Way = FRotator(0, KingYaw, 0).Vector();
		if (T < 7.3f) Look(KingAt + Way * Plan.Rule("KingCameraDistance") * 100. + FVector(0, 0, Plan.Rule("KingCameraHeight") * 100.f), KingAt + FVector(0, 0, FMath::Lerp(620.f, 260.f, Smooth((T - 2.6f) / 1.2f))), Plan.Rule("KingCameraFov"));
		if (T > Curtain) Art.Put("FoamCurtain", FTransform(FQuat(FRotator(0, 90, 0))) * FTransform((EyeTo - EyeAt).Rotation(), EyeAt), "Curtain_Splash", T - Curtain);
	}
	if (T >= 7.f && !bCleared) { bCleared = true; RoundClock::SendHome(*Round->Crowd()); }
	if (T >= 7.3f) { if (!bSeated) { TakeSeat(); bCut = true; } RideOn(Dt); }

	Plughole(T - Plan.Rule("WhirlFrom"), Plan.Rule("WhirlEmpty") - Plan.Rule("WhirlFrom"));
	DamBreaks(T - Plan.Rule("LeakAt"));
	if (Passes(PhotoAt)) bCut = true;
	if (!ShowsCard() && T >= Plan.Rule("CardAt")) TakePhoto();
	if (Passes(Plan.Rule("ResultsAt")))
	{
		Noise(TEXT("music_win"));
		if (UProfile* Bank = UProfile::Get(this); Bank && !bPaid && !Round->FromMoment())
			FRoundSave::Get().CompleteFinish(*Bank, PointsForRide());
		bPaid = true;
	}
	HushNow = 0.f;
}

// ---------------------------------------------------------------- the last ride

void ADamFinale::TakeSeat()
{
	if (bSeated || !Car) return;
	bSeated = true;
	const FFinalePlan& Plan = FFinalePlan::Get();
	// The car itself waits where it is, held in place. Only what you can see of it comes along, so the road and the water can't disturb the ride.
	Car->SetSize(1.f);
	Car->HoldAt(Car->GetActorLocation());
	UsualSound = Car->SoundScale; Car->SoundScale = 0.f;
	USceneComponent* Hull = Car->GetRootComponent();
	const TArray<TObjectPtr<USceneComponent>> Parts = Hull->GetAttachChildren();
	for (USceneComponent* P : Parts)
	{
		UStaticMeshComponent* M = Cast<UStaticMeshComponent>(P);
		if (!M || M->IsA<UInstancedStaticMeshComponent>()) continue; // dust and puffs stay
		M->AttachToComponent(Seat, FAttachmentTransformRules::KeepRelativeTransform);
		Borrowed.Add(M);
	}
	FreeSeats.Reset();
	for (int32 i = Plan.Car(Car->Model().Name).bFirstSeat ? 0 : 1; i < Plan.Seats.Num(); ++i) FreeSeats.Add(i);
	for (int32 i = 0, N = 0; i < Plan.Things.Num() && N < Wish.Passengers; ++i)
	{
		if (!Plan.Things[i].bLift) continue;
		++N;
		Got[i].bIs = true; Got[i].At = -100.f; GotLift[NumberOf(Plan.Things[i].Surfer)] = true;
		if (FreeSeats.Num()) { Got[i].Seat = FreeSeats[0]; FreeSeats.RemoveAt(0); }
	}
}

void ADamFinale::LeaveSeat()
{
	if (!bSeated) return;
	bSeated = false;
	if (Car)
	{
		for (UStaticMeshComponent* M : Borrowed) if (M) M->AttachToComponent(Car->GetRootComponent(), FAttachmentTransformRules::KeepRelativeTransform);
		Car->SoundScale = UsualSound;
		Car->LetGo();
	}
	Borrowed.Reset();
}

void ADamFinale::RideOn(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	ARoundController* PC = Player();
	const float ClearAt = Plan.Rule("ClearAt"), JumpAt = Plan.Rule("JumpAt"), PhotoAt = Plan.Rule("PhotoAt");
	const float T = FMath::Clamp(EndT, ClearAt, Plan.Ride.End());
	const bool bAir = T > JumpAt;

	// ---- your keys still work
	const FGameSettings& Set = FGameSettings::Get();
	const auto Down = [PC](const FKey& K) { return PC->IsInputKeyDown(K) ? 1.f : 0.f; };
	const float Stick = PC->GetInputAnalogKeyState(Set.RightSteer() ? EKeys::Gamepad_RightX : EKeys::Gamepad_LeftX), StickUp = PC->GetInputAnalogKeyState(Set.RightSteer() ? EKeys::Gamepad_RightY : EKeys::Gamepad_LeftY);
	// A thumb anywhere: how far it has gone since it landed.
	const FVector2f Pull = bThumb && !bThumbSkips ? (Thumb - ThumbFrom) / ThumbReach : FVector2f::ZeroVector;
	const float Side = FMath::Clamp((FMath::Abs(Pull.X) > .15f ? Pull.X : 0.f) + Down(Set.KeyOf(EAct::Right, false)) - Down(Set.KeyOf(EAct::Left, false)) + Down(EKeys::Right) - Down(EKeys::Left) + (FMath::Abs(Stick) > .15f ? Stick : 0.f), -1.f, 1.f);
	const float Spin = FMath::Clamp((FMath::Abs(Pull.Y) > .3f ? -Pull.Y : 0.f) + Down(Set.KeyOf(EAct::Go, false)) - Down(Set.KeyOf(EAct::Brake, false)) + Down(EKeys::Up) - Down(EKeys::Down) + (FMath::Abs(StickUp) > .3f ? StickUp : 0.f), -1.f, 1.f);
	const float Reach = Plan.Rule("RideReach");
	SlideSpeed = FMath::FInterpTo(SlideSpeed, bAir ? 0.f : Side * Plan.Rule("RideSlide"), Dt, 5.f);
	Slide += SlideSpeed * Dt;
	if (FMath::Abs(Slide) > Reach) { Slide = FMath::Clamp(Slide, -Reach, Reach); SlideSpeed = 0.f; }
	if (bAir && FMath::Abs(Spin) > .1f) Flip += Spin * 420.f * Dt;
	else if (bAir) Flip = FMath::FInterpConstantTo(Flip, FMath::RoundToFloat(Flip / 360.f) * 360.f, Dt, 300.f); // the right way up for the picture

	// ---- the board
	const FVector P = Plan.Ride.Curve(T), Q = Plan.Ride.Curve(T + .12f), O = Plan.Ride.Curve(T - .12f);
	const FVector At0 = Spot(P.X, P.Y, P.Z), Way = Spot(Q.X, Q.Y, Q.Z) - Spot(O.X, O.Y, O.Z);
	const FRotator Head = Way.IsNearlyZero() ? FRotator(0, 90, 0) : Way.Rotation();
	const FVector Right = FRotationMatrix(FRotator(0, Head.Yaw, 0)).GetUnitAxis(EAxis::Y);
	// It leans into its curves, and a little more when you slide.
	const FVector Next = Plan.Ride.Curve(T + .5f), Far = Spot(Next.X, Next.Y, Next.Z) - At0;
	const float Curve = bAir || Far.IsNearlyZero() ? 0.f : FMath::FindDeltaAngleDegrees(Head.Yaw, Far.Rotation().Yaw);
	const FVector At = At0 + Right * Slide * 100.f + FVector(0, 0, bAir ? 0.f : 6.f * FMath::Sin(EndT * 5.f));
	const FQuat Turn = FQuat(FRotator(Head.Pitch + Flip, Head.Yaw, FMath::Clamp(Curve * .8f + SlideSpeed * 1.6f, -24.f, 24.f)));
	const FTransform Board(Turn * FPropArt::Facing(0.f), At);
	Art.Put("KingsBoard", Board, "Still", EndT);
	const FFinaleCar Rest = Plan.Car(Car->Model().Name);
	Seat->SetWorldTransform(FTransform(Turn, At + Turn.GetUpVector() * (Rest.OnGoldBoard * 100.f + Car->Model().HullHeight)));

	// His own low wave carries it, wherever the lake is flat.
	const float Break = EndT - JumpAt, Rise = EndT - ClearAt;
	const FTransform Low(FPropArt::Facing(Head.Yaw), FVector(At.X, At.Y, Break < 0.f ? At.Z - 90.f : Lake * 100.f));
	if (Break < 0.f) Art.Put("KingsRideWave", Low, Rise < .5f ? FName("Rise") : FName("Roll"), Rise);
	else if (Break < 1.f) { const FVector J = Plan.Ride.Curve(JumpAt); Art.Put("KingsRideWave", FTransform(Low.GetRotation(), Spot(J.X, J.Y, J.Z - .9f)), "Break", Break); }
	if (Passes(ClearAt + .02f) && Sea) Sea->Splash(At, FVector::ZeroVector, 2.f, 60);
	if (!bAir && Sea && EndT > ClearAt) { Sea->Disturb(At, Way * 4.f, 160.f, 1.f, Dt * 60.f); Sea->Spray(At - Right * 150.f, Way * 4.f, .7f, Dt); Sea->Spray(At + Right * 150.f, Way * 4.f, .7f, Dt); }
	Hum("ride_board_loop", EndT > ClearAt && !bAir ? 1.f : 0.f);
	// It lasts exactly from the moment the foam clears until the picture freezes.
	Hum("music_ride", EndT >= ClearAt && !ShowsCard() ? 1.f : 0.f);

	ThingsOnTheWay(Board, At);

	// ---- everybody comes along for the lap around the Plughole
	if (EndT > RoundDrain - 2.f && EndT < PastDrain + 2.f)
	{
		const float Fade = Smooth((EndT - RoundDrain + 2.f) / 1.5f) * Smooth((PastDrain + 2.f - EndT) / 1.5f);
		for (int32 i = 0; i < 8; ++i)
		{
			const float When = EndT + (i % 4 - 1.2f) * .45f + .1f * FMath::Sin(EndT * .9f + i), Beside = (i < 4 ? -1.f : 1.f) * (13.f + 2.5f * (i % 3));
			const FVector A = Plan.Ride.Curve(When), B = Plan.Ride.Curve(When + .1f);
			const FVector D = Spot(B.X, B.Y, B.Z) - Spot(A.X, A.Y, A.Z);
			const float Yaw = D.Rotation().Yaw;
			const FVector Here = Spot(A.X, A.Y, Lake) + FRotationMatrix(FRotator(0, Yaw, 0)).GetUnitAxis(EAxis::Y) * Beside * 100.f;
			Art.Put("SoapSurfer", FTransform(FPropArt::Facing(Yaw), Here), "Soap_Surf", EndT + i * .31f, nullptr, Fade);
		}
		for (float S = RoundDrain; S < PastDrain; S += 1.5f) if (Passes(S)) { if (FMath::RoundToInt(S / 1.5f) % 3) Noise(TEXT("ride_cheer")); else Round->Noise2D("TsunamiRide"); }
	}
	for (float S = 27.2f; S < 29.f; S += .42f) if (Passes(S)) Noise(TEXT("ride_awning"));
	if (Passes(31.f)) Noise(TEXT("tank_happy"));
	if (EndT > 28.f && EndT < 36.f)
	{
		// He floats past in his seahorse ring and pretends that was the plan.
		const FVector A = Plan.Ride.Curve(32.6f), B = Plan.Ride.Curve(32.8f);
		const FVector D = Spot(B.X, B.Y, 0) - Spot(A.X, A.Y, 0), Beside = FRotationMatrix(FRotator(0, D.Rotation().Yaw, 0)).GetUnitAxis(EAxis::Y);
		const FVector Tank(Round->Map().Tank.X, Round->Map().Tank.Y, 0), Middle = Spot(A.X, A.Y, Lake);
		const float Away = FVector::DotProduct(Tank - Middle, Beside) > 0.f ? -1.f : 1.f;
		const FVector Here = Middle + Beside * Away * 1700.f - D.GetSafeNormal2D() * (EndT - 32.6f) * 160.f;
		const FVector To = At - Here;
		Art.Put("King3", FTransform(FPropArt::Facing(To.Rotation().Yaw), Here), "Float", EndT);
		Hum("king_float_loop", 1.f - To.Size() / 9000.f);
	}

	// ---- the camera
	if (EndT >= PhotoAt) { bCut |= EndT - Dt < PhotoAt; Look(Spot(PhotoFrom.X, PhotoFrom.Y, PhotoFrom.Z), Spot(PhotoTo.X, PhotoTo.Y, PhotoTo.Z), PhotoFov); return; }
	const FVector Flat = FRotator(0, Head.Yaw, 0).Vector(), Hole = Spot(Drain.X, Drain.Y, Lake - 6.f);
	const float Whirl = Smooth((EndT - RoundDrain + 1.f) / 2.f) * Smooth((PastDrain - EndT) / 2.f);
	const FVector Out = (At - Hole).GetSafeNormal2D();
	const FVector Low1 = At - Flat * Plan.Rule("RideBack") * 100.f + FVector(0, 0, Plan.Rule("RideUp") * 100.f), High1 = At - Flat * 2000.f + Out * 500.f + FVector(0, 0, 1300);
	Look(FMath::Lerp(Low1, High1, Whirl), FMath::Lerp(At + Flat * 900.f + FVector(0, 0, 120), FMath::Lerp(At, Hole, .4f), Whirl), Plan.Rule("RideFov"));
}

/** Rings to ride through, and surfers on whatever they could find who want a lift. Missing them costs nothing. */
void ADamFinale::ThingsOnTheWay(const FTransform& Board, const FVector& At)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	if (!Wish.bThings) return;
	const bool bWater = EndT < Plan.Rule("JumpAt");
	int32 Ring = 0;
	for (int32 i = 0; i < Plan.Things.Num() && i < Got.Num(); ++i)
	{
		const FFinaleThing& G = Plan.Things[i];
		FGot& Mine = Got[i];
		const int32 Nr = G.bLift ? NumberOf(G.Surfer) : Ring++;
		const FTransform Here = Place(G.X, G.Y, Lake, G.Yaw);
		const float Since = EndT - Mine.At, Shows = G.Second - 4.f, Age = EndT - Shows;
		const bool bGot = Mine.bIs;
		if (!bGot && bWater && Age > 0.f && FVector::Dist2D(At, Here.GetLocation()) < Plan.Rule(G.bLift ? "LiftReach" : "RingReach") * 100.f)
		{
			Mine.bIs = true; Mine.At = EndT;
			if (G.bLift)
			{
				GotLift[Nr] = true;
				Mine.From = (Art.Spot(G.Piece, "seat", "Lift_Bob", EndT) * Here).GetLocation();
				if (FreeSeats.Num()) { Mine.Seat = FreeSeats[0]; FreeSeats.RemoveAt(0); }
				Noise(*FString::Printf(TEXT("ride_lift_jump#%d"), Nr + 1));
			}
			else
			{
				GotRing[Nr] = true;
				int32 So = 0; for (bool b : GotRing) So += b;
				Noise(*FString::Printf(TEXT("ride_ring#%d"), So));
			}
			continue;
		}
		if (!G.bLift)
		{
			if (bGot) { if (Since < Art.Seconds(G.Piece, "Ring_Collect")) Art.Put(G.Piece, Here, "Ring_Collect", Since); continue; }
			if (Passes(Shows)) Noise(TEXT("ride_ring_appears"));
			const float Up = Art.Seconds(G.Piece, "Ring_Appear");
			if (Age > 0.f && Age < 9.f) Art.Put(G.Piece, Here, Age < Up ? FName("Ring_Appear") : FName("Ring_Bob"), Age < Up ? Age : Age - Up);
			continue;
		}
		const FName Rider(*(TEXT("Rider_") + G.Surfer.ToString()));
		if (!bGot && Passes(G.Second - 2.f)) Noise(*FString::Printf(TEXT("ride_lift_call#%d"), Nr + 1));
		if (Age > 0.f && Age < 10.f && Mine.At > -50.f) Art.Put(G.Piece, Here, bGot ? FName("Lift_Left") : FName("Lift_Bob"), bGot ? Since : EndT);
		if (!bGot) { if (Age > 0.f && Age < 10.f) Art.Put(Rider, Art.Spot(G.Piece, "seat", "Lift_Bob", EndT) * Here, "Lift_Wait", EndT); continue; }
		if (!Plan.Seats.IsValidIndex(Mine.Seat)) continue; // the board is full. They still count
		const FTransform Sits = Plan.Seats[Mine.Seat] * Board;
		// They let go on frame 9 and land on frame 24.
		const float Hop = FMath::Clamp((Since * 30.f - 9.f) / 15.f, 0.f, 1.f);
		FTransform Now2 = Sits;
		if (Hop < 1.f)
		{
			Now2.SetLocation(FMath::Lerp(Mine.From, Sits.GetLocation(), Hop) + FVector(0, 0, 230.f * FMath::Sin(Hop * PI)));
			Now2.SetRotation(FQuat::Slerp(Here.GetRotation(), Sits.GetRotation(), Hop));
		}
		const bool bJumps = Since < Art.Seconds(Rider, "Lift_Jump");
		Art.Put(Rider, Now2, bJumps ? FName("Lift_Jump") : bWater ? FName("Lift_Party") : FName("Wave_Cheer"), bJumps ? Since : EndT + Nr * .2f);
	}
}

/** Seconds since it began to turn, and when it starts to run empty. */
void ADamFinale::Plughole(float T, float EmptyFrom)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	if (T < 0.f || T > EmptyFrom + Plan.Rule("WhirlGone") - Plan.Rule("WhirlEmpty")) return;
	const bool bEmpty = T >= EmptyFrom;
	const float Level = Now == EFinaleAct::Win ? Plan.Water.Line(20.f).X : FMath::Max(Lake, 2.f), When = bEmpty ? T - EmptyFrom : T;
	const FTransform At = Place(Drain.X, Drain.Y, Level);
	AMovingWater::Hole(GetWorld(), At.GetLocation());
	Art.Put("PlugholeWhirl", At, bEmpty ? FName("Whirl_Empty") : FName("Whirl_Loop"), When);
	if (Wish.bToys) Art.Put("PlugholeToys", At, bEmpty ? FName("Toys_Empty") : FName("Toys_Loop"), When);
	FVector Ear = At.GetLocation();
	if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0)) Ear = Cam->GetCameraLocation();
	Hum("plughole_loop", FMath::Max(1.f - FVector::Dist(Ear, At.GetLocation()) / 16000.f, ShowsCard() ? .35f : 0.f));
	if (Now == EFinaleAct::Win && Passes(Plan.Rule("WhirlBurp"))) Noise(TEXT("king_burp#4"));
}

/** Seconds since the first crack. It bursts when the board leaves it. */
void ADamFinale::DamBreaks(float T)
{
	if (T < 0.f) return;
	const FFinalePlan& Plan = FFinalePlan::Get();
	const float Burst = Plan.Rule("JumpAt") - Plan.Rule("LeakAt"), Since = T - Burst;
	const FTransform At = Place(Wall.X, Wall.Y, Wall.Z);
	const bool bMine = Now != EFinaleAct::Win; // from the F1 menu, where no other clock runs
	const float Dt = GetWorld()->GetDeltaSeconds();
	const auto Passed = [&](float Second) { return T >= Second && T - Dt < Second; };
	if (bMine ? Passed(0.f) || T <= Dt : Passes(Plan.Rule("LeakAt"))) Noise(TEXT("dam_cracks"));
	if (bMine ? Passed(Burst) : Passes(Plan.Rule("JumpAt"))) Noise(TEXT("dam_bursts"));
	const float Runs = Art.Seconds("DamLeak", "DamLeak_Run"), Breaks = Art.Seconds("DamBurst", "DamBurst_Break");
	if (Since < 1.4f) Art.Put("DamLeak", At, T < Runs ? FName("DamLeak_Run") : FName("DamLeak_Loop"), T < Runs ? T : T - Runs);
	if (Since >= 0.f) Art.Put("DamBurst", At, Since < Breaks ? FName("DamBurst_Break") : FName("DamBurst_Pour"), Since < Breaks ? Since : Since - Breaks);
	if (bMine && Since > 1.f) Hum("dam_pours_loop", 1.f);
}

// ---------------------------------------------------------------- he wins

void ADamFinale::TryLose(float From)
{
	if (!Round) return;
	TryKing(.8f);
	SeenWave = Round->Wave(); bKingCame = true;
	USoundBoard::bOwnEnd = true;
	const bool bWas = Round->bEndlessHealth;
	Round->bEndlessHealth = false;
	Round->HurtTank(1e9f, KingAt, TEXT("Other"));
	Round->bEndlessHealth = bWas;
	Begin(EFinaleAct::Lose);
	if (From > 0.f) EndT = Clock = Was = From - .02f;
}

void ADamFinale::Lose(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	if (SMenuScreens* Pages = Menu(); Pages && Pages->IsOpen()) { Finish(false); return; }
	EndT += Dt;
	Keys(Dt);
	if (Now != EFinaleAct::Lose) return;
	SetClock(EndT);
	const float T = EndT, Drink = Plan.Rule("LoseDrink"), Cheer = Plan.Rule("LoseCheer"), Curtain = Plan.Rule("LoseCurtain"), Dam = Plan.Rule("LoseDam"), End = Plan.Rule("LoseSeconds");
	if (T > .3f) Round->bQuiet = true;
	HushNow = 0.f;
	const FVector F = Plan.LoseFoot.Line(T);
	WaveH = F.Y * Wish.WaveSize;
	const float Lean = .42f * Smooth((T - Cheer) / 1.6f);
	ShowWave(F.X, WaveH, Lean, T > Cheer ? 2.f : .6f, 0.f);
	if (T > Drink) ShowFoam(F.X, WaveH, T, true);
	Lake = T < Curtain ? Empty : FMath::Lerp(2.f, 34.f, Smooth((T - Curtain) / 1.8f));

	const FVector Tank = Round->Tank() ? Round->Tank()->GetActorLocation() : FVector(Round->Map().Tank.X, Round->Map().Tank.Y, 0.);
	const FVector Crest = Spot(24.f, F.X + 1.2f * WaveH - Lean * WaveH, FMath::Max(Lake, 0.f) - 1.f + 1.04f * WaveH);
	if (T < Drink + .6f)
	{
		// All that water runs to him, in one long stream.
		const FVector To = Spot(10.f, F.X, 6.f);
		for (int32 i = 0; i < 3; ++i) { const float K = FMath::Clamp(T / Drink - i * .12f, 0.f, 1.f); Round->Fx()->Foam(FMath::Lerp(Tank, To, K) + FVector(FMath::FRandRange(-500.f, 500.f), 0, 200.f), 2.4f); }
	}
	if (Passes(Drink)) Noise(TEXT("king_sip"));
	if (Passes(Cheer)) Noise(TEXT("king_fanfare"));
	if (Passes(4.7f)) Noise(TEXT("ultimate_wave_swallows"));
	if (Passes(Dam)) { bCut = true; Noise(TEXT("music_lose")); }
	if (T >= Cheer && T < Dam) { Art.Put("King0", FTransform(FPropArt::Facing(90.f), Crest), "Cheer", T); Hum("king_cheer_loop", 1.f); }
	if (T > Curtain + .5f && !bCleared) { bCleared = true; RoundClock::SendHome(*Round->Crowd()); }

	if (T < Dam)
	{
		// From behind the tank over the whole lake, and then up to him.
		const float K = Smooth((T - Drink) / 2.f);
		Look(FMath::Lerp(Tank + FVector(0, 6500, 5200), Tank + FVector(0, 2500, 3400), K), FMath::Lerp(Spot(0.f, 180.f, 10.f), Crest, K), FMath::Lerp(70.f, 48.f, K));
		if (T > Curtain + .3f) Art.Put("FoamCurtain", FTransform(FQuat(FRotator(0, 90, 0))) * FTransform((EyeTo - EyeAt).Rotation(), EyeAt), "Curtain_Splash", T - Curtain - .3f);
	}
	else Look(Spot(-16.f, -320.f, 30.f), Spot(0.f, -200.f, 52.f), 70.f); // between the trees. Below the water of the full lake, which would cover the valley from above
	if (!ShowsCard() && T >= End) { CardAt = EndT; Noise(TEXT("camera_click")); }
	// His card stays until somebody has read it. After that come the usual results.
	if (ShowsCard() && CardSeconds() > 6.f) Finish(false);
}
