#include "TouchControls.h"
#include "BuggyPawn.h"
#include "Endless.h"
#include "EndlessScreen.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "InputKeyEventArgs.h"
#include "Items.h"
#include "MapGate.h"
#include "MenuScreens.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowTower.h"

using namespace Sign;

void STouchControls::Construct(const FArguments&, APlayerController* InOwner)
{
	Owner = InOwner;
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
}

ARoundController* STouchControls::InRound() const { return Cast<ARoundController>(Owner.Get()); }
ARaceController* STouchControls::InRace() const { return Cast<ARaceController>(Owner.Get()); }

void STouchControls::Tick(const FGeometry& Geo, const double, const float Dt)
{
	W = Geo.GetLocalSize().X; H = Geo.GetLocalSize().Y; Scale = FMath::Max(Geo.Scale, .01f);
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
	}
	Feel(Dt);
	if (Now == EMode::Drive)
	{
		// The words are for the first round and the first race. After that everybody knows the pictures.
		const ARoundController* C = InRound(); const ARaceController* D = InRace();
		const TCHAR* const Hint = D ? TEXT("TouchWordsRace") : TEXT("TouchWords");
		if (!bWordsKnown) { bWordsKnown = true; bWords = !FGameSettings::Get().WasTold(Hint); }
		if (bWords && !bWordsTold && ((D && D->GetRace() && D->GetRace()->GetClock() > 20.f) || (C && C->GetRound() && C->GetRound()->Wave() > 1))) { bWordsTold = true; FGameSettings::Get().Tell(Hint); }
	}
	Invalidate(EInvalidateWidgetReason::Paint);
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

TArray<STouchControls::FButton> STouchControls::Buttons() const
{
	TArray<FButton> All;
	if (!Owner.IsValid() || Now == EMode::Off) return All;
	const FMargin Safe = Fingers::Safe();
	const FGameSettings& Set = FGameSettings::Get();
	// All of it hangs in the lower right corner of the safe area. The places are for a sheet of 2346 x 1080, and agreed with the signs: see Covered().
	const float K = ButtonSize, Rx = W - FMath::Max(Safe.Right / Scale, 24.f), Low = H - FMath::Max(Safe.Bottom / Scale, 24.f), Up = Safe.Top / Scale;
	const auto Add = [&](EAct A, float Left, float Above, float R, const TCHAR* Text, const FLinearColor& Color) -> FButton&
	{
		FButton& B = All.AddDefaulted_GetRef();
		B.Act = A; B.At = FVector2f(Rx - Left * K, Low - Above * K); B.R = R * K; B.Text = Text; B.Color = Color; B.Key = Set.KeyOf(A, FGameSettings::Keyboard);
		return B;
	};
	const auto Top = [&](EAct A, float Left, float Down, float R, const TCHAR* Text, const FLinearColor& Color) -> FButton& { FButton& B = Add(A, Left, 0.f, R, Text, Color); B.At.Y = Up + Down * K; return B; };
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Owner->GetPawn());
	if (!Car) return All;
	// The boost lies where the thumb rests, the drift beside it, and the rest in an arc above both.
	Add(EAct::Boost, 134.f, 132.f, 130.f, TEXT("BOOST"), Red).Full = Car->GetState().Boost;
	Add(EAct::Drift, 388.f, 132.f, 104.f, TEXT("DRIFT"), Teal);
	Top(EAct::Menu, 54.f, 66.f, 52.f, TEXT(""), Navy).Key = EKeys::Escape;
	Top(EAct::Behind, 48.f, 400.f, 48.f, TEXT("BACK"), Navy);
	if (const ARaceController* C = InRace())
	{
		static const TCHAR* const Pictures[] = { TEXT(""), TEXT("water-balloon"), TEXT("banana-board"), TEXT("mini-wave"), TEXT("seagull-thief") };
		const FRacer* Me = C->GetRace() ? C->GetRace()->GetPlayer() : nullptr;
		FButton& B = Add(EAct::RaceItem, 286.f, 340.f, 108.f, TEXT("ITEM"), Mustard);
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
			FButton& B = i ? Add(EAct::Item2, 97.f, 388.f, 90.f, TEXT("GOAT"), Hex(0x2BC4BC)) : Add(EAct::Item1, 284.f, 319.f, 90.f, TEXT("GRANDPA"), Mustard);
			B.Picture = i ? TEXT("item-goat") : TEXT("item-grandpa");
			B.bReady = T->Left(i) > 0;
			if (T->Left(i) > 1) B.Count = T->Left(i);
			if (!B.bReady && AItemThrower::AgainOf(i) > 0.f) B.Full = T->Charge(i);
		}
	if (Round->Trick.Exists())
	{
		bool bTow = true;
		const FString Tow = FTow::Sign(*Round, bTow);
		FButton& B = Add(EAct::Trick, 470.f, 316.f, 78.f, TEXT(""), Purple);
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
	if (const UMapGate* Gate = UMapGate::Get(Owner->GetWorld()); Gate && Gate->Offers() && C->Menu() && C->Menu()->OfferRace().bOpen)
		Add(EAct::Gate, 654.f, 328.f, 84.f, TEXT("RACE!"), Orange).Key = SMenuScreens::RaceKey(false);
	Top(EAct::Build, 172.f, 66.f, 52.f, TEXT("BUILD"), Round->HasAffordable() ? Teal : Navy);
	if (const AEndless* E = AEndless::Of(Round); E && E->Screen() && E->CanSwap()) Top(EAct::SwapKit, 48.f, 290.f, 48.f, TEXT("SWAP"), Purple);
	// Only when it is time, and then nobody can miss it.
	if (Round->CanStartWave()) { FButton& B = Add(EAct::Wave, 394.f, 498.f, 100.f, TEXT("NEXT WAVE"), Orange); B.Picture = TEXT("mini-wave"); B.bWords = true; }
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
	if (F.Act == EAct::Item1 || F.Act == EAct::Item2) { if (ThrowKey.IsValid()) Send(ThrowKey, false); ThrowKey = K; ThrowWait = 0.f; }
	else Send(K, false);
}

void STouchControls::LetGo()
{
	TMap<int32, FFinger> Were = MoveTemp(Down);
	Down.Reset();
	Turned = FVector2f::ZeroVector;
	for (TPair<int32, FFinger>& F : Were) Release(F.Value);
	if (ThrowKey.IsValid()) { const FKey K = ThrowKey; ThrowKey = FKey(); Send(K, false); }
}

bool STouchControls::Finger(int32 Index, ETouchType::Type Type, FVector2f Pixels)
{
	const FVector2f At = Pixels / Scale;
	// Somebody still has a finger down that got lost in between, after a pause for example. It steers again, but it never presses anything.
	const bool bFound = Type != ETouchType::Began && Type != ETouchType::Ended && !Down.Contains(Index);
	if (Type == ETouchType::Began || bFound)
	{
		if (Now == EMode::Off) return false;
		if (FFinger* Old = Down.Find(Index)) { FFinger F = *Old; Down.Remove(Index); Release(F); }
		FFinger F;
		F.From = F.At = At; F.Began = FPlatformTime::Seconds();
		const FButton* Hit = nullptr;
		float Best = 36.f; // a little beside a button still means it
		const TArray<FButton> All = Buttons();
		if (!bFound) for (const FButton& B : All) if (const float Away = FVector2f::Distance(At, B.At) - B.R; Away < Best) { Best = Away; Hit = &B; }
		if (Hit) { F.What = FFinger::Press; F.Act = Hit->Act; F.Key = Hit->Key; }
		else
		{
			bool bStick = false;
			for (const TPair<int32, FFinger>& X : Down) bStick |= X.Value.What == FFinger::Stick;
			F.What = At.X < W * .45f && !bStick ? FFinger::Stick : FFinger::Look;
			if (F.What == FFinger::Stick) bAwake = true;
			else if (!bFound && bDoubleTap && InRound() && F.Began - TapAt < .32 && FVector2f::Distance(At, TapSpot) < 170.f)
			{
				// Twice on the free side: the car's trick.
				TapAt = -10.;
				const FKey K = FGameSettings::Get().KeyOf(EAct::Trick, FGameSettings::Keyboard);
				Fingers::Tick(); Send(K, true); Send(K, false);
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
		if (Was.What == FFinger::Look && FPlatformTime::Seconds() - Was.Began < .24 && FVector2f::Distance(Was.From, At) < 30.f) { TapAt = FPlatformTime::Seconds(); TapSpot = At; }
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
	// Holding a throw and dragging aims it, because the ring goes where the player looks.
	const bool bAims = F->What == FFinger::Press && (F->Act == EAct::Item1 || F->Act == EAct::Item2) && FVector2f::Distance(At, F->From) > 18.f;
	if (F->What == FFinger::Look || bAims) { const FVector2f By = At - F->At; Turned += FVector2f(By.X, -By.Y) * LookTurns; }
	F->At = At;
	// The stick comes along when the thumb wanders off.
	if (F->What == FFinger::Stick)
		if (const FVector2f By = F->At - F->From; By.Size() > StickReach * 1.12f) F->From = F->At - By.GetSafeNormal() * StickReach * 1.12f;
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
	for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Stick) Pull = (F.Value.At - F.Value.From) / FMath::Max(StickReach, 1.f);
	Pull.X = FMath::Clamp(Pull.X, -1.f, 1.f); Pull.Y = FMath::Clamp(-Pull.Y, -1.f, 1.f);
	const FBuggyState& S = Car->GetState();
	const float Fast = FMath::Clamp(FMath::Abs(S.ForwardSpeed) / FMath::Max(Car->Tuning().TopSpeed * 100.f, 1.f), 0.f, 1.f), Far = (FMath::Abs(Pull.X) - Dead) / (1.f - Dead);
	// Gentle around the middle, more so at speed, and always everything at the edge.
	if (Far > 0.f) In.Steer = FMath::Sign(Pull.X) * FMath::Pow(Far, SteerCurve + CalmFast * Fast);
	// Let go, the car stops turning by itself a little sooner.
	else if (S.GroundedWheels > 2 && !S.bDrifting && Fast > .2f && FMath::Abs(S.AngularVelocity.Z) > .12f) In.Steer = FMath::Clamp(float(-S.AngularVelocity.Z) * Straightens, -.35f, .35f);
	// In the air the gas turns the car over, so there only the stick decides.
	if (S.GroundedWheels == 0 && S.AirTime > .12f) In.Throttle = FMath::Abs(Pull.Y) < .35f ? 0.f : Pull.Y;
	else In.Throttle = Pull.Y < -BrakeFrom ? -1.f : bAutoGas ? (bAwake || InRace() ? 1.f : 0.f) : FMath::Max(Pull.Y, 0.f);
	// Gas just before the start gives a push, and gas all the time gives none. So there the boost button decides.
	if (const ARaceController* C = InRace(); C && C->GetRace() && C->GetRace()->GetPhase() == ERacePhase::Count) In.Throttle = IsDown(EAct::Boost) ? 1.f : 0.f;
	In.bBoost = IsDown(EAct::Boost);
	In.bDrift = IsDown(EAct::Drift);
	return In;
}

// ---------------------------------------------------------------- painting

bool STouchControls::HasSymbol(EAct A) { return A == EAct::Boost || A == EAct::Drift || A == EAct::Build || A == EAct::Behind || A == EAct::Menu || A == EAct::SwapKit; }

void STouchControls::Symbol(const FPainter& P, EAct A, FVector2f At, float R, const FLinearColor& Color, float Px)
{
	const auto Draw = [&](std::initializer_list<FVector2f> Points, float Wide)
	{
		TArray<FVector2f> L;
		for (const FVector2f& X : Points) L.Add(At + X * R);
		P.Line(L, Ink, (Wide * R + 10.f) * Px); P.Line(L, Color, Wide * R * Px);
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

int32 STouchControls::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	if (Now == EMode::Off || !Owner.IsValid()) return Layer;
	const FPainter P(Out, Geo, Layer, false);
	const float Px = Geo.Scale; // lines are as many real pixels wide as you say
	for (const FButton& B : Buttons())
	{
		const bool bOn = IsDown(B.Act), bSays = bWords || B.bWords || (B.Picture.IsEmpty() && !HasSymbol(B.Act));
		const float R = B.R * (bOn ? .93f : 1.f);
		const FPainter Q = P.Faded(See * (B.bReady ? (bOn ? 1.f : .88f) : .45f));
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
	for (const TPair<int32, FFinger>& F : Down)
	{
		if (F.Value.What != FFinger::Stick) continue;
		const FVector2f By = (F.Value.At - F.Value.From).GetClampedToMaxSize(StickReach);
		P.Circle(F.Value.From, StickReach + 18.f, Ink.CopyWithNewOpacity(.3f), 5.f, Cream.CopyWithNewOpacity(.35f));
		P.Circle(F.Value.From + By, 62.f, Cream.CopyWithNewOpacity(.85f), 5.f, Ink);
	}
	return P.Layer + 1;
}
