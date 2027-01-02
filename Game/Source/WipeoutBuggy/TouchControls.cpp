#include "TouchControls.h"
#include "PhoneApp.h"
#include "BuggyPawn.h"
#include "Endless.h"
#include "EndlessScreen.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Framework/Application/SlateUser.h"
#include "Fingers.h"
#include "InputKeyEventArgs.h"
#include "Items.h"
#include "MapGate.h"
#include "Misc/App.h"
#include "MenuScreens.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceFlight.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowTower.h"

using namespace Sign;

void STouchControls::Construct(const FArguments&, APlayerController* InOwner)
{
	Owner = InOwner;
	SeenOrient = FPhoneApp::OrientationEpoch();
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
}

ARoundController* STouchControls::InRound() const { return Cast<ARoundController>(Owner.Get()); }
ARaceController* STouchControls::InRace() const { return Cast<ARaceController>(Owner.Get()); }

void STouchControls::SyncOrient()
{
	const int32 Orient = FPhoneApp::OrientationEpoch();
	if (Orient == SeenOrient) return;
	// Phone flipped 180 degrees between landscape-left and landscape-right: rebase every active finger on its next Moved without a camera/steering jump.
	SeenOrient = Orient;
	Turned = FVector2f::ZeroVector;
	Drags = INDEX_NONE; DragAct = EAct::Count;
	for (TPair<int32, FFinger>& P : Down)
	{
		FFinger& F = P.Value;
		F.bRebase = true;
		F.Soft = F.SoftWas = F.At;
		F.SoftSpeed = FVector2f::ZeroVector;
		if (F.What == FFinger::Stick) F.From = Stays() ? StickHome() : F.At;
	}
}

void STouchControls::Tick(const FGeometry& Geo, const double, const float Dt)
{
	W = Geo.GetLocalSize().X; H = Geo.GetLocalSize().Y; Scale = FMath::Max(Geo.Scale, .01f);
	SyncOrient();
	if (ThrowKey.IsValid())
	{
		ThrowWait += Dt;
		const ARoundController* C = InRound();
		const AItemThrower* T = C && C->GetRound() ? C->GetRound()->Items() : nullptr;
		if (!T || !T->IsHeld() || T->IsAiming() || ThrowWait > .8f) { const FKey K = ThrowKey; ThrowKey = FKey(); Send(K, false); }
	}
	Boxes.Reset();
	if (Now == EMode::Drive)
	{
		for (const FButton& B : Buttons()) Boxes.Add(FBox2f((B.At - FVector2f(B.R, B.R)) * Scale, (B.At + FVector2f(B.R, B.R)) * Scale));
		if (Stays()) { const FVector2f C = StickHome(), R(Reach() + 12.f, Reach() + 12.f); Boxes.Add(FBox2f((C - R) * Scale, (C + R) * Scale)); }
	}
	ForgetGone();
	Soften(Dt);
	Feel(Dt);
	StepHints(FMath::Min(Dt, .1f));
	HintBoxes.Reset();
	if (FHintPlace Place; PlaceHint(Place))
	{
		const FVector2f Gap(8.f, 16.f); // so the tail of a g doesn't touch it either
		HintBoxes.Add(FBox2f((Place.Sign.At - Gap) * Scale, (Place.Sign.At + Place.Sign.Size + Gap) * Scale));
		// Over a button the thumb needs no place of its own.
		if (Place.bStick || Hint == Look) HintBoxes.Add(FBox2f((Place.Thumb - FVector2f(170.f, 140.f)) * Scale, (Place.Thumb + FVector2f(170.f, 200.f)) * Scale));
	}
	if (Now == EMode::Drive)
	{
		// The words are for the first round and the first race. After that everybody knows the pictures.
		const ARoundController* C = InRound(); const ARaceController* D = InRace();
		const TCHAR* const Told = D ? TEXT("TouchWordsRace") : TEXT("TouchWords");
		if (!bWordsKnown) { bWordsKnown = true; bWordsTold = false; bWords = !FGameSettings::Get().WasTold(Told); }
		if (bWords && !bWordsTold && ((D && D->GetRace() && D->GetRace()->GetClock() > 20.f) || (C && C->GetRound() && C->GetRound()->Wave() > 1))) { bWordsTold = true; FGameSettings::Get().Tell(Told); }
	}
	Invalidate(EInvalidateWidgetReason::Paint);
}

/** The 1 euro filter (Casiez 2012): 1 Hz while the thumb lies still, and hardly any filter when it moves. */
void STouchControls::Soften(float Dt)
{
	if (Dt <= 0.f) return;
	const auto Share = [Dt](float Hz) { const float Tau = 1.f / (2.f * PI * FMath::Max(Hz, .01f)); return 1.f / (1.f + Tau / Dt); };
	for (TPair<int32, FFinger>& P : Down)
	{
		FFinger& F = P.Value;
		if (F.What != FFinger::Stick) continue;
		F.SoftSpeed += ((F.At - F.SoftWas) / Dt - F.SoftSpeed) * Share(1.f);
		F.SoftWas = F.At;
		F.Soft += (F.At - F.Soft) * Share(1.f + .05f * F.SoftSpeed.Size());
	}
}

bool STouchControls::SteersAt(FVector2f At) const
{
	// Around one that stays, a good bit larger than its ring, so nobody has to look down.
	if (Stays()) return FVector2f::Distance(At, StickHome()) < Reach() * StickCatch && At.X > 2.5f * Mm && At.X < W - 2.5f * Mm;
	return (LeftHanded() ? At.X > W * .55f && At.X < W - 2.5f * Mm : At.X < W * .45f && At.X > 2.5f * Mm) && At.Y > H * .32f;
}

void STouchControls::ForgetGone()
{
#if PLATFORM_IOS
	// The phone ends a touch by itself for a screenshot, a swipe from the edge or another app in front, and that end may never get here.
	TArray<int32> Gone;
	for (const TPair<int32, FFinger>& F : Down) if (!Fingers::IsTouchActive(F.Key)) Gone.Add(F.Key);
	for (const int32 i : Gone) { FFinger F = Down[i]; Down.Remove(i); Release(F); }
#endif
}

void STouchControls::Feel(float Dt)
{
	const ABuggyPawn* Car = Owner.IsValid() ? Cast<ABuggyPawn>(Owner->GetPawn()) : nullptr;
	if (!Car) return;
	using Fingers::EBuzz;
	if (Now == EMode::Drive)
	{
		const FBuggyState& S = Car->GetState();
		if (S.GroundedWheels == 0) { Flew += Dt; FellAt = -S.Velocity.Z; }
		else { if (Flew > .35f) Fingers::Buzz(FellAt > 1100.f ? EBuzz::Thump : EBuzz::Bump); Flew = 0.f; }
	}
	if (const ARoundController* C = InRound(); C && C->GetRound())
	{
		const ARoundGame& R = *C->GetRound();
		if (R.News.CarHit > SeenHit) Fingers::Buzz(EBuzz::Thump);
		else if (R.News.Rammed > SeenRammed) Fingers::Buzz(EBuzz::Bump);
		if (R.IsPicking() && !bWasPicking) Fingers::Buzz(EBuzz::Cheer);
		SeenHit = R.News.CarHit; SeenRammed = R.News.Rammed; bWasPicking = R.IsPicking();
	}
	if (const ARaceController* C = InRace(); C && C->GetRace())
	{
		const float Hurt = C->GetRace()->GetHurtAge();
		if (Hurt < SeenHurt) Fingers::Buzz(EBuzz::Thump);
		SeenHurt = Hurt;
	}
}

// ---------------------------------------------------------------- what is where

bool STouchControls::LeftHanded() const { return FGameSettings::Get().Num("tleft") != 0; }
// Pause and build stay in their corner for both hands: the other one belongs to the signs.
bool STouchControls::Mirrors(EAct A) const { return LeftHanded() && A != EAct::Menu && A != EAct::Build; }
float STouchControls::SizeNow() const { return ButtonSize * FMath::Max(FGameSettings::Get().Num("tsize"), 50) / 100.f; }

int32 STouchControls::PlaceOf(EAct A)
{
	switch (A)
	{
	case EAct::Boost: return 0; case EAct::Drift: return 1; case EAct::Item1: case EAct::RaceItem: return 2; case EAct::Item2: return 3;
	case EAct::Trick: return 4; case EAct::Behind: return 5; case EAct::Menu: return 6; case EAct::Build: return 7;
	case EAct::Left: return 8; // the stick
	default: return INDEX_NONE;
	}
}

TArray<STouchControls::FButton> STouchControls::Buttons() const
{
	TArray<FButton> All = UsualButtons();
	const FGameSettings& Set = FGameSettings::Get();
	const FMargin Safe = Fingers::Safe();
	const FVector2f Least(FMath::Max(Safe.Left / Scale, 8.f), 8.f), Most(W - FMath::Max(Safe.Right / Scale, 8.f), H - 12.f);
	for (FButton& B : All)
	{
		if (Mirrors(B.Act)) B.At.X = W - B.At.X;
		const int32 Place = PlaceOf(B.Act);
		if (Place == INDEX_NONE) continue;
		B.At += FVector2f(Set.Num(Fingers::PlaceKey(Place, 0)), Set.Num(Fingers::PlaceKey(Place, 1)));
		if (bArranges && DragAct == B.Act) B.At = DragAt;
		B.At.X = FMath::Clamp(B.At.X, Least.X + B.R, Most.X - B.R); B.At.Y = FMath::Clamp(B.At.Y, Least.Y + B.R, Most.Y - B.R);
	}
	return All;
}

TArray<STouchControls::FButton> STouchControls::UsualButtons() const
{
	TArray<FButton> All;
	if (!Owner.IsValid() || (Now == EMode::Off && !bArranges)) return All;
	const FMargin Safe = Fingers::Safe();
	const FGameSettings& Set = FGameSettings::Get();
	// All of it hangs in the lower right corner of the safe area. The places are for a sheet of 2346 x 1080, and agreed with the signs: see Covered().
	// Only while the buttons are being moved: the stick is one of them then.
	if (bArranges && Stays())
	{
		FButton& B = All.AddDefaulted_GetRef();
		B.Act = EAct::Left; B.R = Reach() + 12.f; B.Text = TEXT("STEER"); B.At = FVector2f(FMath::Max(Safe.Left / Scale, 24.f) + 200.f, H - FMath::Max(Safe.Bottom / Scale, 24.f) - 185.f);
	}
	const float K = SizeNow(), Rx = W - FMath::Max(Safe.Right / Scale, 24.f), Low = H - FMath::Max(Safe.Bottom / Scale, 24.f), Up = Safe.Top / Scale;
	const auto Add = [&](EAct A, float Left, float Above, float R, const TCHAR* Text, const FLinearColor& Color) -> FButton&
	{
		FButton& B = All.AddDefaulted_GetRef();
		B.Act = A; B.At = FVector2f(Rx - Left * K, Low - Above * K); B.R = R * K; B.Text = Text; B.Color = Color; B.Key = Set.KeyOf(A, FGameSettings::Keyboard);
		return B;
	};
	const auto Top = [&](EAct A, float Left, float Below, float R, const TCHAR* Text, const FLinearColor& Color) -> FButton& { FButton& B = Add(A, Left, 0.f, R, Text, Color); B.At.Y = Up + Below * K; return B; };
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Owner->GetPawn());
	if (!Car || (!bArranges && ARaceFlight::OverGrid(Owner->GetWorld()))) return All;
	// Boost and drift are 16 and 13 mm wide on the phone, the others 8 to 11, with 2 mm between them.
	// The boost lies where the thumb rests, the drift beside it, and the rest in an arc above both.
	Add(EAct::Boost, 122.f, 120.f, 118.f, TEXT("BOOST"), Red).Full = Car->GetState().Boost;
	Add(EAct::Drift, 368.f, 120.f, 98.f, TEXT("DRIFT"), Teal);
	Top(EAct::Menu, 70.f, 78.f, 66.f, TEXT(""), Navy).Key = EKeys::Escape;
	Top(EAct::Behind, 66.f, 385.f, 62.f, TEXT("BACK"), Navy);
	if (const ARaceController* C = InRace())
	{
		static const TCHAR* const Pictures[] = { TEXT(""), TEXT("water-balloon"), TEXT("banana-board"), TEXT("mini-wave"), TEXT("seagull-thief") };
		const FRacer* Me = C->GetRace() ? C->GetRace()->GetPlayer() : nullptr;
		FButton& B = Add(EAct::RaceItem, 264.f, 323.f, 100.f, TEXT("ITEM"), Mustard);
		B.bReady = Me && Me->Item != ERaceItem::None;
		if (B.bReady) B.Picture = Pictures[FMath::Clamp((int32)Me->Item, 0, 4)];
		return All;
	}
	const ARoundController* C = InRound();
	ARoundGame* Round = C ? C->GetRound() : nullptr;
	if (!Round) return All;
	if (const AItemThrower* T = Round->Items(); T && AItemThrower::bInGame)
		for (int32 i = 0; i < AItemThrower::Slots; ++i)
		{
			FButton& B = i ? Add(EAct::Item2, 90.f, 400.f, 84.f, TEXT("GOAT"), Hex(0x2BC4BC)) : Add(EAct::Item1, 263.f, 304.f, 84.f, TEXT("GRANDPA"), Mustard);
			B.Picture = i ? TEXT("item-goat") : TEXT("item-grandpa");
			B.bReady = T->Left(i) > 0;
			if (T->Left(i) > 1) B.Count = T->Left(i);
			if (!B.bReady && AItemThrower::AgainOf(i) > 0.f) B.Full = T->Charge(i);
		}
	if (Round->Trick.Exists() || bArranges)
	{
		bool bTow = true;
		const FString Tow = FTow::Sign(*Round, bTow);
		FButton& B = Add(EAct::Trick, 453.f, 307.f, 76.f, TEXT(""), Purple);
		B.Text = (Tow.IsEmpty() ? FString(Round->Trick.Title()) : Tow).ToUpper();
		B.Full = Tow.IsEmpty() ? Round->Trick.Charge() : float(bTow);
		B.bReady = B.Full >= 1.f || Round->Trick.IsOn();
		// The buggy surfs on its own board. Every other trick is known by its car, and what a tow truck can do right now is only in the words.
		if (Tow.IsEmpty())
		{
			FString Name;
			for (const TCHAR L : Car->Model().Name.ToString()) { if (FChar::IsUpper(L) && !Name.IsEmpty()) Name += TEXT("-"); Name += FChar::ToLower(L); }
			B.Picture = Name == TEXT("buggy") ? FString(TEXT("boomerang-surfboard")) : TEXT("car-") + Name;
			if (!HasPicture(B.Picture)) B.Picture.Reset();
		}
	}
	if (const UMapGate* Gate = UMapGate::Get(Owner->GetWorld()); Gate && !bArranges && Gate->Offers() && C->Menu() && C->Menu()->OfferRace().bOpen)
		Add(EAct::Gate, 645.f, 320.f, 84.f, TEXT("RACE!"), Orange).Key = SMenuScreens::RaceKey(false);
	Top(EAct::Build, 232.f, 78.f, 66.f, TEXT("BUILD"), Round->HasAffordable() ? Teal : Navy);
	if (const AEndless* E = AEndless::Of(Round); E && !bArranges && E->Screen() && E->CanSwap()) Top(EAct::SwapKit, 66.f, 236.f, 56.f, TEXT("SWAP"), Purple);
	// Only when it is time, and then nobody can miss it.
	if (!bArranges && Round->CanStartWave()) { FButton& B = Add(EAct::Wave, 360.f, 494.f, 100.f, TEXT("NEXT WAVE"), Orange); B.Picture = TEXT("mini-wave"); B.bWords = true; }
	return All;
}

// ---------------------------------------------------------------- fingers

void STouchControls::Show(EMode To)
{
	if (To == Now) return;
	// A thumb that still lies on the stick, the boost or the drift goes on afterwards. Everything that was a press ends here.
	for (TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Press && F.Value.Key.IsValid()) { Release(F.Value); F.Value.What = FFinger::Nothing; }
	if (ThrowKey.IsValid()) { const FKey K = ThrowKey; ThrowKey = FKey(); Send(K, false); }
	Turned = FVector2f::ZeroVector;
	BehindUntil = -1.;
	Now = To;
}

void STouchControls::Send(const FKey& Key, bool bDown)
{
	if (!Key.IsValid() || !Owner.IsValid()) return;
	Owner->InputKey(FInputKeyEventArgs::CreateSimulated(Key, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
}

void STouchControls::Release(FFinger& F)
{
	if (F.What != FFinger::Press || !F.Key.IsValid()) return;
	const FKey K = F.Key;
	F.Key = FKey();
	if ((F.Act == EAct::Item1 || F.Act == EAct::Item2) && F.bAway && FVector2f::Distance(F.At, F.From) < 2.2f * Mm)
	{
		// Dragged out and back to the middle: not now after all.
		const ARoundController* C = InRound();
		if (C && C->GetRound() && C->GetRound()->Items()) C->GetRound()->Items()->Cancel();
		Fingers::Tick(); Send(K, false);
		return;
	}
	if (F.Act == EAct::Item1 || F.Act == EAct::Item2) { if (ThrowKey.IsValid()) Send(ThrowKey, false); ThrowKey = K; ThrowWait = 0.f; }
	else Send(K, false);
}

void STouchControls::LetGo()
{
	TMap<int32, FFinger> Were = MoveTemp(Down);
	Down.Reset();
	Drags = INDEX_NONE; DragAct = EAct::Count;
	Turned = FVector2f::ZeroVector;
	BehindUntil = -1.;
	for (TPair<int32, FFinger>& F : Were) Release(F.Value);
	if (ThrowKey.IsValid()) { const FKey K = ThrowKey; ThrowKey = FKey(); Send(K, false); }
}

bool STouchControls::Finger(int32 Index, ETouchType::Type Type, FVector2f Pixels)
{
	SyncOrient();
	const FVector2f At = Pixels / Scale;
	// Somebody still has a finger down that got lost in between, after a pause for example. It steers again, but it never presses anything.
	const bool bFound = Type == ETouchType::Moved && !Down.Contains(Index);
	if (Type == ETouchType::Began || bFound)
	{
		if (Now == EMode::Off || (bFound && !SteersAt(At))) return false;
		if (FFinger* Old = Down.Find(Index)) { FFinger F = *Old; Down.Remove(Index); Release(F); }
		FFinger F;
		F.From = F.At = F.Soft = F.SoftWas = At; F.Began = FPlatformTime::Seconds();
		const bool bEdge = At.X < 2.5f * Mm || At.X > W - 2.5f * Mm || At.Y < 2.5f * Mm;
		const FButton* Hit = nullptr;
		float Best = 1.9f * Mm; // a little beside a button still means it
		const FVector2f Meant = At - FVector2f(0.f, 1.5f * Mm); // people touch a little below what they aim at
		const TArray<FButton> All = Buttons();
		if (!bFound) for (const FButton& B : All) if (const float Away = FVector2f::Distance(Meant, B.At) - B.R; Away < Best) { Best = Away; Hit = &B; }
		if (Hit) { F.What = FFinger::Press; F.Act = Hit->Act; F.Key = Hit->Key; }
		else
		{
			const bool bSide = LeftHanded() ? At.X > W * .55f : At.X < W * .45f;
			// The hand that holds the phone: at the edge, or above the place for the thumb. It does nothing at all.
			F.What = SteersAt(At) ? FFinger::Stick : bEdge || bSide ? FFinger::Nothing : FFinger::Look;
			if (F.What == FFinger::Stick)
			{
				bAwake = true;
				if (Stays()) F.From = StickHome(); // steers from its middle right away
				// The newest thumb steers. Whatever lay there before was no thumb, or was forgotten.
				for (TPair<int32, FFinger>& X : Down) if (X.Value.What == FFinger::Stick) X.Value.What = FFinger::Nothing;
			}
			// A tap skips the flight over the course.
			if (const ARaceController* C = InRace(); C && C->GetRace() && C->GetRace()->GetPhase() == ERacePhase::Count && !bFound) { Send(EKeys::LeftMouseButton, true); Send(EKeys::LeftMouseButton, false); }
		}
		Down.Add(Index, F);
		// Boost and drift are held and go straight to the car. All others are presses. Last, because one may open a page and let go of everything.
		if (F.What == FFinger::Press)
		{
			Fingers::Tick();
			bAwake |= F.Act == EAct::Boost;
			if (F.Act == EAct::Boost || F.Act == EAct::Drift || F.Act == EAct::Behind) Down[Index].Key = FKey();
			else if (F.Act == EAct::SwapKit)
			{
				// That screen hears keys before the game does, so it gets its own directly.
				Down[Index].Key = FKey();
				if (const AEndless* E = AEndless::Of(InRound()->GetRound()); E && E->Screen()) E->Screen()->Press(SEndlessScreen::OpenKey(false), false);
			}
			else Send(F.Key, true);
		}
		return true;
	}
	FFinger* F = Down.Find(Index);
	if (!F) return false;
	if (Type == ETouchType::Ended)
	{
		FFinger Was = *F;
		Down.Remove(Index);
		Was.At = At;
		if (Was.What == FFinger::Press && Was.Act == EAct::Behind && FPlatformTime::Seconds() - Was.Began < .3) BehindUntil = FPlatformTime::Seconds() + BackSeconds;
		if (Was.What == FFinger::Press && (Was.Act == EAct::Item1 || Was.Act == EAct::Item2)) bThrew = true;
		Release(Was);
		return true;
	}
	if (F->What == FFinger::Press && (F->Act == EAct::Boost || F->Act == EAct::Drift))
	{
		// The thumb slides across: both at once, and back to one when it returns.
		const EAct Other = F->Act == EAct::Boost ? EAct::Drift : EAct::Boost, Was = F->Also;
		F->Also = EAct::Count;
		for (const FButton& B : Buttons()) if (B.Act == Other && FVector2f::Distance(At, B.At) < B.R + 14.f) F->Also = Other;
		if (F->Also != Was && F->Also != EAct::Count) Fingers::Tick();
	}
	// Single-frame coordinate teleport or pending 180-degree phone flip: rebase instead of snapping look/steering/aim.
	const float JumpLimit = FMath::Max(W * 0.25f, 300.f);
	if (F->bRebase || FVector2f::Distance(At, F->At) > JumpLimit)
	{
		const bool bFlipped = F->bRebase;
		F->bRebase = false;
		F->At = F->Soft = F->SoftWas = At;
		F->SoftSpeed = FVector2f::ZeroVector;
		// The stick that stays is at the other end of the glass now. That thumb would steer at full until it is lifted, so it has to land again.
		if (F->What == FFinger::Stick && bFlipped && Stays() && !SteersAt(At)) F->What = FFinger::Nothing;
		else if (F->What == FFinger::Stick) F->From = Stays() ? StickHome() : At;
		else if (F->What == FFinger::Press && (F->Act == EAct::Item1 || F->Act == EAct::Item2)) { F->From = At; F->bAway = false; } // letting go right now must not count as taken back
		return true;
	}
	// Holding a throw and dragging aims it, because the ring goes where the player looks.
	const bool bAims = F->What == FFinger::Press && (F->Act == EAct::Item1 || F->Act == EAct::Item2) && FVector2f::Distance(At, F->From) > 18.f;
	if (F->What == FFinger::Look || bAims) { const FVector2f By = At - F->At; Turned += FVector2f(By.X, -By.Y) * LookTurns; if (!bAims) Looked += By.Size(); }
	F->bAway |= FVector2f::Distance(At, F->From) > 4.f * Mm;
	F->At = At;
	// One that appears under the thumb comes along when it wanders off.
	if (F->What == FFinger::Stick && !Stays())
		if (const FVector2f By = F->At - F->From; By.Size() > Reach() * 1.12f) F->From = F->At - By.GetSafeNormal() * Reach() * 1.12f;
	return true;
}

bool STouchControls::IsDown(EAct A) const
{
	for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Press && (F.Value.Act == A || F.Value.Also == A)) return true;
	return false;
}

FVector2f STouchControls::TakeLook() { const FVector2f By = Turned; Turned = FVector2f::ZeroVector; return By; }

FBuggyInput STouchControls::Drive() const
{
	FBuggyInput In;
	const ABuggyPawn* Car = Owner.IsValid() ? Cast<ABuggyPawn>(Owner->GetPawn()) : nullptr;
	if (Now != EMode::Drive || !Car) return In;
	FVector2f Pull = FVector2f::ZeroVector;
	for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Stick) Pull = (F.Value.Soft - F.Value.From) / FMath::Max(Reach(), 1.f);
	// However far out the thumb is: a wide slide to the side is no brake.
	Pull = Pull.GetClampedToMaxSize(1.12f);
	Pull.X = FMath::Clamp(Pull.X, -1.f, 1.f); Pull.Y = FMath::Clamp(-Pull.Y, -1.f, 1.f);
	const FBuggyState& S = Car->GetState();
	const float Fast = FMath::Clamp(FMath::Abs(S.ForwardSpeed) / FMath::Max(Car->Tuning().TopSpeed * 100.f, 1.f), 0.f, 1.f), Far = (FMath::Abs(Pull.X) - Dead) / (1.f - Dead);
	// Gentle around the middle, more so at speed, and always everything at the edge.
	if (Far > 0.f) In.Steer = FMath::Sign(Pull.X) * FMath::Pow(Far, SteerCurve + CalmFast * Fast);
	// Let go, the car stops turning by itself a little sooner.
	else if (S.GroundedWheels > 2 && !S.bDrifting && !S.bSpinning && Fast > .2f && FMath::Abs(S.AngularVelocity.Z) > .12f) In.Steer = FMath::Clamp(float(-S.AngularVelocity.Z) * Straightens, -.35f, .35f) * (S.ForwardSpeed < 0.f ? -1.f : 1.f); // backwards the wheels turn it the other way
	// In the air the gas turns the car over, so there only the stick decides.
	if (S.GroundedWheels == 0 && S.AirTime > .12f) In.Throttle = FMath::Abs(Pull.Y) < .35f ? 0.f : Pull.Y;
	else In.Throttle = Pull.Y < -BrakeFrom ? -1.f : bAutoGas ? (bAwake || InRace() ? 1.f : 0.f) : FMath::Max(Pull.Y, 0.f);
	// Gas just before the start gives a push, and gas all the time gives none. So there the boost button decides.
	if (const ARaceController* C = InRace(); C && C->GetRace() && C->GetRace()->GetPhase() == ERacePhase::Count) In.Throttle = IsDown(EAct::Boost) ? 1.f : 0.f;
	In.bBoost = IsDown(EAct::Boost);
	In.bDrift = IsDown(EAct::Drift);
	return In;
}

FVector STouchControls::LooksAhead(const ABuggyPawn& Car, bool bCut, float Dt)
{
	static FVector Lead = FVector::ZeroVector;
	static TWeakObjectPtr<const ABuggyPawn> Whose;
	if (!Fingers::Used() || AheadSeconds <= 0.f || !Cast<APlayerController>(Car.GetController())) { Lead = FVector::ZeroVector; return Lead; }
	const FBuggyState& S = Car.GetState();
	const FVector Way = S.Velocity.GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.);
	const float Speed = S.Velocity.Size2D(), Fast = FMath::Clamp(Speed / FMath::Max(Car.Tuning().TopSpeed * 100.f, 1.f), 0.f, 1.f);
	FVector Want = Lead;
	// In the air it stays as it was: the car turns over there, and the road doesn't.
	if (S.GroundedWheels > 0)
	{
		const float Far = S.ForwardSpeed > 0.f && !S.bSpinning ? FMath::Min(Speed * AheadSeconds * Fast, AheadMost * 100.f) : 0.f;
		Want = Way * Far + Right * (Far * FMath::Clamp(float(S.AngularVelocity.Z) * AheadSeconds * AheadTurn, -.45f, .45f));
		// Whoever looks to the side wants to see what is there.
		Want *= FMath::Clamp(1.5f - FMath::Abs(Car.View.Turned()) / 40.f, 0.f, 1.f);
	}
	// Slowly, so it never moves with every little turn of the wheel.
	if (bCut || Whose.Get() != &Car) { Whose = &Car; Lead = Want; } else Lead = FMath::VInterpTo(Lead, Want, Dt, 2.4f);
	return Lead;
}

// ---------------------------------------------------------------- painting

bool STouchControls::HasSymbol(EAct A) { return A == EAct::Boost || A == EAct::Drift || A == EAct::Build || A == EAct::Behind || A == EAct::Menu || A == EAct::SwapKit; }

void STouchControls::Symbol(const FPainter& P, EAct A, FVector2f At, float R, const FLinearColor& Color, float Px)
{
	const auto Draw = [&](std::initializer_list<FVector2f> Points, float Wide)
	{
		TArray<FVector2f> L;
		for (const FVector2f& X : Points) L.Add(At + X * R);
		if (Color != Ink) P.Line(L, Ink, (Wide * R + 10.f) * Px); // a pressed one is dark itself
		P.Line(L, Color, Wide * R * Px);
	};
	const auto Tip = [&](FVector2f Where, FVector2f Way, float Big)
	{
		const FVector2f Side(-Way.Y, Way.X);
		P.Shape({ At + (Where + Way * Big * 1.25f) * R, At + (Where + Side * Big * 1.1f - Way * Big * .15f) * R, At + (Where - Side * Big * 1.1f - Way * Big * .15f) * R }, Color);
	};
	switch (A)
	{
	case EAct::Boost: // two arrowheads, upwards
		Draw({ { -.62f, .12f }, { 0.f, -.5f }, { .62f, .12f } }, .26f);
		Draw({ { -.62f, .72f }, { 0.f, .1f }, { .62f, .72f } }, .26f);
		break;
	case EAct::Drift: // the marks of two wheels in a bend
		Draw({ { -.62f, .8f }, { -.6f, .3f }, { -.42f, -.14f }, { -.08f, -.48f }, { .36f, -.66f } }, .2f);
		Draw({ { -.06f, .8f }, { -.02f, .46f }, { .14f, .18f }, { .4f, -.02f }, { .72f, -.12f } }, .2f);
		break;
	case EAct::Build: // a hammer
		Draw({ { -.5f, .72f }, { .22f, -.2f } }, .22f);
		Draw({ { -.18f, -.56f }, { .62f, .08f } }, .44f);
		break;
	case EAct::Behind: // back round
		Draw({ { .5f, .62f }, { .5f, -.1f }, { .36f, -.44f }, { .04f, -.58f }, { -.28f, -.44f }, { -.42f, -.1f }, { -.42f, .16f } }, .22f);
		Tip({ -.42f, .3f }, { 0.f, 1.f }, .4f);
		break;
	case EAct::SwapKit:
		Draw({ { -.6f, -.3f }, { .3f, -.3f } }, .2f); Tip({ .36f, -.3f }, { 1.f, 0.f }, .3f);
		Draw({ { .6f, .34f }, { -.3f, .34f } }, .2f); Tip({ -.36f, .34f }, { -1.f, 0.f }, .3f);
		break;
	case EAct::Menu:
		Draw({ { -.3f, -.5f }, { -.3f, .5f } }, .28f); Draw({ { .3f, -.5f }, { .3f, .5f } }, .28f);
		break;
	default: break;
	}
}

void STouchControls::PaintButton(const FPainter& P, const FButton& B, bool bOn, float Px) const
{
	const bool bSays = bWords || B.bWords || (B.Picture.IsEmpty() && !HasSymbol(B.Act));
	const float R = B.R * (bOn ? .93f : 1.f);
	const FPainter Q = P.Faded(See * FMath::Clamp(FGameSettings::Get().Num("tsee") / 100.f, .2f, 1.f) * (B.bReady ? (bOn ? 1.f : .88f) : .45f));
	Q.Circle(B.At, R - 5.f, bOn ? Mustard : B.bReady ? B.Color : NavyLight, 5.f, Ink);
	// With words under it, the picture moves up and gets a little smaller.
	const bool bBoth = bSays && !B.Text.IsEmpty() && (!B.Picture.IsEmpty() || HasSymbol(B.Act));
	const FVector2f Mid = B.At - FVector2f(0.f, bBoth ? R * .2f : 0.f);
	const float Half = R * (bBoth ? .6f : .8f);
	if (!B.Picture.IsEmpty()) Q.Image(B.Picture, Mid - FVector2f(Half, Half), FVector2f(Half, Half) * 2.f);
	else if (HasSymbol(B.Act)) Symbol(Q, B.Act, Mid, Half * .74f, bOn ? Ink : Cream, Px);
	if (B.Full >= 0.f)
	{
		const auto Ring = [&](float Share, const FLinearColor& Color, float Wide)
		{
			TArray<FVector2f> Rim;
			const int32 Dots = FMath::Max(FMath::CeilToInt(48.f * Share), 1);
			for (int32 k = 0; k <= Dots; ++k) { const float A = -PI * .5f + 2.f * PI * Share * k / Dots; Rim.Add(B.At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (R - 12.f)); }
			Q.Line(Rim, Color, Wide * Px);
		};
		Ring(1.f, Ink.CopyWithNewOpacity(.55f), 15.f);
		if (B.Full > .01f) Ring(FMath::Min(B.Full, 1.f), B.Act == EAct::Boost ? Mustard : Cream, 11.f);
	}
	if (B.Count > 1) Q.Text(FString::FromInt(B.Count), B.At + FVector2f(R * .66f, -R), EFont::Black, 44, Cream, EAlign::Center, 5);
	if (bSays && !B.Text.IsEmpty())
	{
		// One word under the other, as big as the circle allows.
		TArray<FString> Words;
		if (bBoth) Words.Add(B.Text); else B.Text.ParseIntoArray(Words, TEXT(" "));
		float Wide = 1.f;
		for (const FString& S : Words) Wide = FMath::Max(Wide, Measure(S, Font(EFont::Black, 40)).X);
		const float Size = bBoth ? FMath::Min(R * .34f, 40.f * R * 1.5f / Wide) : FMath::Min3(R * .56f, 40.f * R * 1.5f / Wide, R * 1.35f / Words.Num());
		const float Y = bBoth ? R * .56f : 0.f;
		for (int32 i = 0; i < Words.Num(); ++i) Q.Text(Words[i], B.At + FVector2f(0, Y + (i - Words.Num() * .5f) * Size * .98f - Size * .1f), EFont::Black, Size, bOn && !bBoth ? Ink : Cream, EAlign::Center, bOn && !bBoth ? 0.f : 4.f);
	}
	P.Layer = FMath::Max(P.Layer, Q.Layer);
}

int32 STouchControls::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	if (!Owner.IsValid() || (Now == EMode::Off && !bArranges)) return Layer;
	const FPainter P(Out, Geo, Layer, false);
	const float Px = Geo.Scale; // lines are as many real pixels wide as you say
	if (bArranges) { PaintArrange(P, Px); return P.Layer + 1; }
	// The moment for a flying start: boost pressed this shortly before GO. Nobody is that quick, so a ring closes in on the button and arrives with it.
	const ARaceController* Racer = InRace();
	const ARaceDirector* Race = Racer ? Racer->GetRace() : nullptr;
	const float Opens = Race && Race->GetPhase() == ERacePhase::Count && !ARaceFlight::OverGrid(Owner->GetWorld()) ? -FRaceData::Get().Rule("StartWindow") - Race->GetClock() : 9.f;
	for (const FButton& B : Buttons())
	{
		if (Opens <= 0.f && B.Act == EAct::Boost) P.Circle(B.At, B.R + 24.f, Mustard, 6.f, Ink);
		PaintButton(P, B, IsDown(B.Act), Px);
	}
	if (Opens < 1.2f)
		for (const FButton& B : Buttons())
		{
			if (B.Act != EAct::Boost) continue;
			if (Opens > 0.f)
			{
				TArray<FVector2f> Rim;
				for (int32 k = 0; k <= 64; ++k) Rim.Add(B.At + FVector2f(FMath::Cos(k * PI / 32.f), FMath::Sin(k * PI / 32.f)) * (B.R + 6.f + 190.f * Opens));
				P.Line(Rim, Ink.CopyWithNewOpacity(.8f - .5f * Opens), 20.f * Px);
				P.Line(Rim, Mustard.CopyWithNewOpacity(1.f - .5f * Opens), 12.f * Px);
			}
			else P.Text(TEXT("NOW!"), B.At - FVector2f(0.f, B.R + 104.f), EFont::Sign, 58, Mustard, EAlign::Center, 7.f);
		}
	// Down is the brake.
	const auto Arrow = [](const FPainter& On, FVector2f C, float Big, const FLinearColor& Color) { On.Shape({ C + FVector2f(-22.f, -14.f) * Big, C + FVector2f(22.f, -14.f) * Big, C + FVector2f(0.f, 14.f) * Big }, Color); };
	const FVector2f Low(0.f, Reach() - 14.f);
	const bool bBrakes = Drive().Throttle < 0.f; // then the thumb covers that arrow, so the knob itself turns red and carries it
	if (Stays() && Now == EMode::Drive && !ARaceFlight::OverGrid(Owner->GetWorld()))
	{
		// Always there. Calm while nobody touches it.
		const FFinger* Thumb = nullptr;
		for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Stick) Thumb = &F.Value;
		const FVector2f Mid = StickHome();
		const FPainter Q = P.Faded(See * FMath::Clamp(FGameSettings::Get().Num("tsee") / 100.f, .3f, 1.f));
		Q.Circle(Mid, Reach() + 12.f, Ink.CopyWithNewOpacity(Thumb ? .38f : .24f), 5.f, Cream.CopyWithNewOpacity(Thumb ? .7f : .45f));
		Arrow(Q, Mid + Low, 1.f, Cream.CopyWithNewOpacity(.75f));
		const FVector2f Knob = Mid + (Thumb ? (Thumb->At - Mid).GetClampedToMaxSize(Reach()) : FVector2f::ZeroVector);
		Q.Circle(Knob, 58.f * FMath::Min(SizeNow(), 1.15f), (bBrakes ? Red : Cream).CopyWithNewOpacity(Thumb ? .9f : .5f), 5.f, Ink.CopyWithNewOpacity(Thumb ? 1.f : .6f));
		if (bBrakes) Arrow(Q, Knob, 1.3f, Cream);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
	}
	for (const TPair<int32, FFinger>& F : Down)
	{
		if (F.Value.What != FFinger::Stick || Stays()) continue;
		const FVector2f By = (F.Value.At - F.Value.From).GetClampedToMaxSize(Reach());
		// Painted whole even when the thumb landed close to the edge. Steering still counts from where it landed.
		const float Ring = Reach() + 24.f;
		const FVector2f Mid(FMath::Clamp(F.Value.From.X, Ring, W - Ring), FMath::Clamp(F.Value.From.Y, 215.f + Ring, H - Ring));
		P.Circle(Mid, Reach() + 18.f, Ink.CopyWithNewOpacity(.3f), 5.f, Cream.CopyWithNewOpacity(.35f));
		Arrow(P, Mid + Low, 1.f, Cream.CopyWithNewOpacity(.75f));
		P.Circle(Mid + By, 62.f, (bBrakes ? Red : Cream).CopyWithNewOpacity(.85f), 5.f, Ink);
		if (bBrakes) Arrow(P, Mid + By, 1.3f, Cream);
	}
	for (const TPair<int32, FFinger>& F : Down)
	{
		if (F.Value.What != FFinger::Press || !F.Value.bAway || (F.Value.Act != EAct::Item1 && F.Value.Act != EAct::Item2)) continue;
		// Dragged out to aim: back here takes it back.
		const bool bBack = FVector2f::Distance(F.Value.At, F.Value.From) < 2.2f * Mm;
		FVector2f C = F.Value.From;
		for (const FButton& B : Buttons()) if (B.Act == F.Value.Act) C = B.At;
		P.Circle(C, bBack ? 62.f : 50.f, Red, 6.f, Ink);
		P.Piece(TEXT("cross"), C - FVector2f(28, 28), { 56, 56 });
	}
	PaintHint(P, Px);
	return P.Layer + 1;
}

// ---------------------------------------------------------------- moving the buttons

bool STouchControls::Stays() { return FGameSettings::Get().Num("tstick") == 0; }

FVector2f STouchControls::StickHome() const
{
	// A resting thumb: 24 mm in from the edge of the glass and 16 up, so the whole ring is clear of the bar at the bottom.
	const FMargin Safe = Fingers::Safe();
	const FGameSettings& Set = FGameSettings::Get();
	const float R = Reach() + 12.f;
	FVector2f At(FMath::Max(Safe.Left / Scale, 24.f) + 200.f, H - FMath::Max(Safe.Bottom / Scale, 24.f) - 185.f);
	if (LeftHanded()) At.X = W - At.X;
	At += FVector2f(Set.Num(Fingers::PlaceKey(8, 0)), Set.Num(Fingers::PlaceKey(8, 1)));
	return FVector2f(FMath::Clamp(At.X, FMath::Max(Safe.Left / Scale, 8.f) + R, W - FMath::Max(Safe.Right / Scale, 8.f) - R), FMath::Clamp(At.Y, 8.f + R, H - 12.f - R));
}

float STouchControls::Reach() const { return (Stays() ? SizeNow() : 1.f) * StickReach * 100.f / FMath::Clamp(FGameSettings::Get().Num("tsteer"), 40, 250); }

void STouchControls::Arrange(bool bOn)
{
	LetGo();
	bArranges = bOn; Drags = INDEX_NONE; DragAct = EAct::Count;
}

void STouchControls::ArrangeFinger(int32 Index, ETouchType::Type Type, FVector2f Pixels)
{
	SyncOrient();
	const FVector2f At = Pixels / Scale;
	const auto On = [&At](const FSign& S) { return At.X >= S.At.X && At.Y >= S.At.Y && At.X <= S.At.X + S.Size.X && At.Y <= S.At.Y + S.Size.Y; };
	FGameSettings& Set = FGameSettings::Get();
	UWorld* World = Owner.IsValid() ? Owner->GetWorld() : nullptr;
	if (Type == ETouchType::Began)
	{
		if (Drags != INDEX_NONE && !Fingers::IsTouchActive(Drags)) { Drags = INDEX_NONE; DragAct = EAct::Count; }
		if (Drags != INDEX_NONE) return;
		if (On(DoneSign())) { Fingers::Tick(); Arrange(false); return; }
		if (On(ResetSign()))
		{
			for (int32 i = 0; i < Fingers::Movable; ++i) for (int32 Axis = 0; Axis < 2; ++Axis) Set.Set(Fingers::PlaceKey(i, Axis), 0, World, false);
			Set.Keep(); Fingers::Tick();
			return;
		}
		float Best = 24.f;
		for (const FButton& B : Buttons())
			if (const float Away = FVector2f::Distance(At, B.At) - B.R; Away < Best && PlaceOf(B.Act) != INDEX_NONE) { Best = Away; Drags = Index; DragAct = B.Act; DragBy = B.At - At; DragAt = B.At; }
		if (Drags != INDEX_NONE) Fingers::Tick();
		return;
	}
	if (Index != Drags) return;
	DragAt = At + DragBy;
	if (Type != ETouchType::Ended) return;
	// Where it really is by now, inside the screen, against where it usually is.
	FVector2f Is = DragAt;
	for (const FButton& B : Buttons()) if (B.Act == DragAct) Is = B.At;
	for (const FButton& B : UsualButtons()) if (B.Act == DragAct)
	{
		const FVector2f By = Is - FVector2f(Mirrors(B.Act) ? W - B.At.X : B.At.X, B.At.Y);
		Set.Set(Fingers::PlaceKey(PlaceOf(DragAct), 0), FMath::RoundToInt(By.X), World, false);
		Set.Set(Fingers::PlaceKey(PlaceOf(DragAct), 1), FMath::RoundToInt(By.Y), World, false);
	}
	Set.Keep();
	Drags = INDEX_NONE; DragAct = EAct::Count;
}

void STouchControls::PaintArrange(const FPainter& P, float Px) const
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .9f));
	P.Text(TEXT("Drag everything where your thumb wants it"), { W * .5f, H * .5f - 150.f }, EFont::Sign, 46, Mustard, EAlign::Center);
	const auto Sign1 = [&P](const FSign& S, EPlate Kind, const TCHAR* Text, const FLinearColor& Color) { P.Plate(Kind, S.At, S.Size); P.Text(Text, S.At + FVector2f(S.Size.X * .5f, 24.f), EFont::Sign, 38, Color, EAlign::Center); };
	Sign1(ResetSign(), EPlate::Cream, TEXT("As it was"), Ink);
	Sign1(DoneSign(), EPlate::Mustard, TEXT("Done"), Ink);
	for (FButton B : Buttons()) { B.bReady = true; B.bWords = PlaceOf(B.Act) != INDEX_NONE && B.Act != EAct::Menu; PaintButton(P, B, B.Act == DragAct, Px); }
}

// ---------------------------------------------------------------- the first minute

const TCHAR* const STouchControls::HintNames[Hints] = { TEXT("TouchSteer"), TEXT("TouchBrake"), TEXT("TouchBoost"), TEXT("TouchDrift"), TEXT("TouchLook"), TEXT("TouchAim"), TEXT("TouchFlip") };

void STouchControls::TellAgain(bool bAgain)
{
	for (const TCHAR* Name : HintNames) FGameSettings::Get().Tell(Name, !bAgain);
	for (const TCHAR* Name : { TEXT("TouchWords"), TEXT("TouchWordsRace") }) FGameSettings::Get().Tell(Name, !bAgain);
	++TellNo;
}

/** Whether this is the moment for it. */
bool STouchControls::MayHint(int32 Which) const
{
	const ABuggyPawn* Car = Owner.IsValid() ? Cast<ABuggyPawn>(Owner->GetPawn()) : nullptr;
	if (!Car) return false;
	const FBuggyState& S = Car->GetState();
	switch (Which)
	{
	case Brake: return S.ForwardSpeed > 600.f && S.GroundedWheels > 2;
	case Drift: return S.ForwardSpeed > 600.f;
	case Look: return S.GroundedWheels > 2;
	case Aim: { if (!bThrew) return false; for (const FButton& B : Buttons()) if (B.bReady && (B.Act == EAct::Item1 || B.Act == EAct::Item2)) return true; return false; }
	case Flip: return S.GroundedWheels == 0 && S.AirTime > .08f && S.AirTime < .4f && Car->FlipTimeLeft() > .6f; // enough to read it, push, and still get round
	default: return true;
	}
}

void STouchControls::StepHints(float Dt)
{
	FGameSettings& Set = FGameSettings::Get();
	if (SeenTellNo != TellNo) { SeenTellNo = TellNo; bWordsKnown = false; Hint = Hints; HintRest = .5f; FlipHints = 0; }
	if (Now != EMode::Drive) return;
	if (const ARaceController* C = InRace(); C && (!C->GetRace() || C->GetRace()->GetPhase() == ERacePhase::Count)) return;
	// A jump is short, so that one pushes in front of whatever is said right now.
	if (Hint != Flip && !Set.WasTold(HintNames[Flip]) && Set.WasTold(HintNames[Steer]) && MayHint(Flip)) { Hint = Flip; HintFor = .3f; HintDone = 0.f; }
	if (Hint == Hints)
	{
		if ((HintRest -= Dt) > 0.f) return;
		for (int32 i = 0; i < Flip; ++i)
		{
			if (Set.WasTold(HintNames[i])) continue;
			if (MayHint(i)) { Hint = i; HintFor = HintDone = 0.f; Looked = 0.f; break; }
			if (i < Look) break; // the first four come in this order
		}
		return;
	}
	HintFor += Dt;
	// Done once the thumb has done it for a moment. Whoever doesn't care is not asked for long.
	const FBuggyInput In = Drive();
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Owner->GetPawn());
	const bool bAir = Car && Car->GetState().GroundedWheels == 0;
	bool bAims = false;
	for (const TPair<int32, FFinger>& F : Down) bAims |= F.Value.What == FFinger::Press && F.Value.bAway && (F.Value.Act == EAct::Item1 || F.Value.Act == EAct::Item2);
	if (Hint == Aim && !bAims && !MayHint(Aim))
	{
		if (HintFor >= 1.5f) Set.Tell(HintNames[Hint]);
		Hint = Hints; HintFor = HintDone = 0.f; HintRest = 1.f;
		return;
	}
	if (Hint == Flip && !bAir)
	{
		if (HintDone > .15f || ++FlipHints >= 3) Set.Tell(HintNames[Hint]);
		Hint = Hints; HintFor = HintDone = 0.f; HintRest = 1.f;
		return;
	}
	const bool bDoes = Hint == Steer ? FMath::Abs(In.Steer) > .3f : Hint == Brake ? In.Throttle < 0.f && !bAir : Hint == Boost ? In.bBoost : Hint == Drift ? In.bDrift : Hint == Look ? Looked > 150.f : Hint == Aim ? bAims : bAir && FMath::Abs(Car->GetState().AirFlips) > .25f;
	if (bDoes) HintDone += Dt;
	const float Enough = Hint == Steer ? 1.f : Hint == Look ? 0.f : .4f, Most = Hint == Steer ? 14.f : Hint == Flip ? 3.f : 9.f;
	if ((HintDone <= Enough || !bDoes) && HintFor < Most) return;
	// Flipping takes a big jump, and the first one is often over before anybody has read it. So that one may come three times.
	if (Hint != Flip || HintDone > Enough || ++FlipHints >= 3) Set.Tell(HintNames[Hint]);
	HintRest = Hint >= Drift ? 5.f : 1.f;
	Hint = Hints; HintFor = HintDone = 0.f;
}

/** What each hint says, in the order of EHint. */
static const TCHAR* const HintSays[] = { TEXT("Slide your thumb to steer"), TEXT("Pull down to brake"), TEXT("Hold to boost"), TEXT("Slide over to drift"), TEXT("Drag here to look around"), TEXT("Hold and drag to aim"), TEXT("Push up or down to flip") };

bool STouchControls::PlaceHint(FHintPlace& Out) const
{
	static_assert(UE_ARRAY_COUNT(HintSays) == Hints);
	if (Now != EMode::Drive || Hint < 0 || Hint >= Hints || HintFor < .3f) return false;
	const bool bLeft = LeftHanded();
	for (const FButton& B : Buttons()) { if (B.Act == EAct::Boost) Out.Boost = B.At; if (B.Act == EAct::Drift) Out.Drift = B.At; if (B.bReady && (B.Act == EAct::Item1 || (B.Act == EAct::Item2 && Out.Item.IsZero()))) Out.Item = B.At; }
	if (Hint == Aim && Out.Item.IsZero()) return false; // none of them is ready
	// On the side of the stick, or on the other one.
	Out.bStick = Hint == Steer || Hint == Brake || Hint == Flip;
	FVector2f Home = Stays() ? StickHome() : FVector2f(bLeft ? W - 470.f : 470.f, H - 330.f);
	// With a thumb on the stick it is shown right there, in its own ring
	for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Stick) { Home = F.Value.From; Out.bHeld = true; }
	const FVector2f Free(bLeft ? W * .36f : W * .64f, H * .55f);
	Out.Thumb = Out.bStick ? Home : Hint == Look ? Free : Hint == Aim ? Out.Item : Out.Boost;
	const float Wide = Measure(HintSays[Hint], Font(EFont::Sign, 36)).X + 60.f;
	const float X = Out.bStick ? Home.X : Hint == Look ? Free.X : (Out.Boost.X + Out.Drift.X) * .5f, Y = Out.bStick ? Home.Y - 260.f : Hint == Look ? Free.Y - 190.f : FMath::Max(Out.Boost.Y - 660.f, 160.f);
	float From = Fingers::Safe().Left / Scale + 8.f, To = W - Fingers::Safe().Right / Scale - 8.f;
	// Never over the button for looking back, which hangs at that edge.
	for (const FButton& B : Buttons())
	{
		if (B.Act != EAct::Behind || Y > B.At.Y + B.R + 16.f || Y + 80.f < B.At.Y - B.R - 16.f) continue;
		if (B.At.X > W * .5f) To = FMath::Min(To, B.At.X - B.R - 16.f); else From = FMath::Max(From, B.At.X + B.R + 16.f);
	}
	Out.Sign = { FVector2f(FMath::Clamp(X - Wide * .5f, From, FMath::Max(To - Wide, From)), Y), FVector2f(Wide, 80.f) };
	return true;
}

void STouchControls::PaintHint(const FPainter& P, float Px) const
{
	FHintPlace Place;
	if (!PlaceHint(Place)) return;
	const float Beat = HintFor * 2.2f, Swing = FMath::Sin(Beat), Half = FMath::SmoothStep(-.5f, .5f, Swing);
	const bool bLeft = LeftHanded(), bStick = Place.bStick;
	const FVector2f Home = Place.Thumb;
	const FVector2f At = Hint == Steer || Hint == Look ? Home + FVector2f(110.f * Swing, 0.f) : Hint == Brake ? Home + FVector2f(0.f, 120.f * Half) : Hint == Flip ? Home + FVector2f(0.f, 110.f * Swing)
		: Hint == Boost ? Home : Hint == Drift ? FMath::Lerp(Home, Place.Drift, Half) : Home + FVector2f(bLeft ? 150.f : -150.f, -110.f) * Half;
	const FPainter Q = P.Faded(FMath::Clamp((HintFor - .3f) * 4.f, 0.f, 1.f));
	if (bStick && !Place.bHeld && !Stays()) Q.Circle(Home, 138.f, Ink.CopyWithNewOpacity(.3f), 5.f, Cream.CopyWithNewOpacity(.45f));
	// A thumb from below: a round tip with its nail.
	const float Lean = bLeft == bStick ? -24.f : 24.f, Press = Hint == Boost ? 1.f - .06f * FMath::Max(FMath::Sin(Beat * 1.6f), 0.f) : 1.f;
	const FPainter T = Q.Group(At - FVector2f(52, 46), { 104, 240 }, Press, Lean, { .5f, .2f });
	T.Outlined({ 0, 0 }, { 104, 240 }, Hex(0xF2B48C), 52, 6);
	T.Outlined({ 24, 14 }, { 56, 62 }, Hex(0xFCE3D3), 26, 3, Hex(0xC98762));
	Q.Layer = T.Layer;
	Q.Plate(EPlate::Mustard, Place.Sign.At, Place.Sign.Size);
	Q.Text(HintSays[Hint], Place.Sign.At + FVector2f(Place.Sign.Size.X * .5f, 16), EFont::Sign, 36, Ink, EAlign::Center);
	P.Layer = FMath::Max(P.Layer, Q.Layer);
}
