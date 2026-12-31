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
	Invalidate(EInvalidateWidgetReason::Paint);
}

// ---------------------------------------------------------------- what is where

TArray<STouchControls::FButton> STouchControls::Buttons() const
{
	TArray<FButton> All;
	if (!Owner.IsValid() || Now == EMode::Off) return All;
	const FMargin Safe = Fingers::Safe();
	const FGameSettings& Set = FGameSettings::Get();
	const float K = ButtonSize, Rx = W - FMath::Max(Safe.Right / Scale * .65f, 24.f), Low = H - FMath::Max(Safe.Bottom / Scale * .5f, 20.f), Up = FMath::Max(Safe.Top / Scale, 14.f);
	const auto Add = [&](EAct A, FVector2f At, float R, const FString& Text, const FLinearColor& Color) -> FButton&
	{
		FButton& B = All.AddDefaulted_GetRef();
		B.Act = A; B.At = At; B.R = R * K; B.Text = Text; B.Color = Color; B.Key = Set.KeyOf(A, FGameSettings::Keyboard);
		return B;
	};
	int32 Row = 0;
	const auto Top = [&](EAct A, const TCHAR* Text, const FLinearColor& Color) -> FButton& { return Add(A, { Rx - (58.f + 126.f * Row++) * K, Up + 56.f * K }, 54.f, Text, Color); };
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Owner->GetPawn());
	if (!Car) return All;
	// Everything lies in an arc around the boost, so the thumb never has to look for it.
	const FVector2f Mid(Rx - 116.f * K, Low - 122.f * K);
	const auto Arc = [&](float Degrees, float Far) { const float A = FMath::DegreesToRadians(Degrees); return Mid + FVector2f(-FMath::Cos(A), -FMath::Sin(A)) * Far * K; };
	Add(EAct::Boost, Mid, 106.f, TEXT("BOOST"), Red).Full = Car->GetState().Boost;
	Add(EAct::Drift, Arc(-4.f, 218.f), 84.f, TEXT("DRIFT"), Teal);
	Top(EAct::Menu, TEXT("II"), Navy).Key = EKeys::Escape;
	if (const ARaceController* C = InRace())
	{
		static const TCHAR* const Pictures[] = { TEXT(""), TEXT("water-balloon"), TEXT("banana-board"), TEXT("mini-wave"), TEXT("seagull-thief") };
		const FRacer* Me = C->GetRace() ? C->GetRace()->GetPlayer() : nullptr;
		FButton& B = Add(EAct::RaceItem, Arc(48.f, 232.f), 96.f, TEXT("ITEM"), Mustard);
		B.bReady = Me && Me->Item != ERaceItem::None;
		if (B.bReady) { B.Text.Reset(); B.Picture = Pictures[FMath::Clamp((int32)Me->Item, 0, 4)]; }
		Top(EAct::Behind, TEXT("LOOK BACK"), Navy);
		Top(EAct::Reset, TEXT("BACK ON TRACK"), Navy);
		return All;
	}
	const ARoundController* C = InRound();
	ARoundGame* Round = C ? C->GetRound() : nullptr;
	if (!Round) return All;
	if (const AItemThrower* T = Round->Items(); T && AItemThrower::bInGame)
		for (int32 i = 0; i < AItemThrower::Slots; ++i)
		{
			FButton& B = Add(i ? EAct::Item2 : EAct::Item1, Arc(i ? 93.f : 44.f, 222.f), 84.f, FString(), i ? Hex(0x2BC4BC) : Mustard);
			B.Picture = i ? TEXT("item-goat") : TEXT("item-grandpa");
			B.bReady = T->Left(i) > 0;
			if (T->Left(i) > 1) B.Text = FString::FromInt(T->Left(i));
			if (!B.bReady && AItemThrower::AgainOf(i) > 0.f) B.Full = T->Charge(i);
		}
	if (Round->Trick.Exists())
	{
		bool bTow = true;
		const FString Tow = FTow::Sign(*Round, bTow);
		FButton& B = Add(EAct::Trick, Arc(20.f, 402.f), 80.f, (Tow.IsEmpty() ? FString(Round->Trick.Title()) : Tow).ToUpper(), Purple);
		B.Full = Tow.IsEmpty() ? Round->Trick.Charge() : float(bTow);
		B.bReady = B.Full >= 1.f || Round->Trick.IsOn();
	}
	if (const UMapGate* Gate = UMapGate::Get(Owner->GetWorld()); Gate && Gate->Offers() && C->Menu() && C->Menu()->OfferRace().bOpen)
		Add(EAct::Gate, Arc(68.f, 418.f), 84.f, TEXT("RACE!"), Orange).Key = SMenuScreens::RaceKey(false);
	Top(EAct::Build, TEXT("BUILD"), Round->HasAffordable() ? Teal : Navy);
	Top(EAct::Behind, TEXT("LOOK BACK"), Navy);
	if (const AEndless* E = AEndless::Of(Round); E && E->Screen() && E->CanSwap()) Top(EAct::SwapKit, TEXT("SWAP"), Purple);
	if (Round->CanStartWave()) Top(EAct::Wave, TEXT("NEXT WAVE"), Orange);
	return All;
}

// ---------------------------------------------------------------- fingers

void STouchControls::Show(EMode To)
{
	if (To == Now) return;
	LetGo();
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
	if (Type == ETouchType::Began)
	{
		if (Now == EMode::Off) return false;
		if (FFinger* Old = Down.Find(Index)) { FFinger F = *Old; Down.Remove(Index); Release(F); }
		FFinger F;
		F.From = F.At = At;
		const FButton* Hit = nullptr;
		float Best = 22.f; // a little beside a button still means it
		const TArray<FButton> All = Buttons();
		for (const FButton& B : All) if (const float Away = FVector2f::Distance(At, B.At) - B.R; Away < Best) { Best = Away; Hit = &B; }
		if (Hit) { F.What = FFinger::Press; F.Act = Hit->Act; F.Key = Hit->Key; }
		else
		{
			bool bStick = false;
			for (const TPair<int32, FFinger>& X : Down) bStick |= X.Value.What == FFinger::Stick;
			F.What = At.X < W * .45f && !bStick ? FFinger::Stick : FFinger::Look;
			if (F.What == FFinger::Stick) bAwake = true;
			// A tap skips the flight over the course.
			if (const ARaceController* C = InRace(); C && C->GetRace() && C->GetRace()->GetPhase() == ERacePhase::Count) { Send(EKeys::LeftMouseButton, true); Send(EKeys::LeftMouseButton, false); }
		}
		Down.Add(Index, F);
		// Boost and drift are held and go straight to the car. All others are presses. Last, because one may open a page and let go of everything.
		if (F.What == FFinger::Press)
		{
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
		Release(Was);
		return true;
	}
	if (F->What == FFinger::Look) { const FVector2f By = At - F->At; Turned += FVector2f(By.X, -By.Y) * LookTurns; }
	F->At = At;
	// The stick comes along when the thumb wanders off.
	if (F->What == FFinger::Stick)
		if (const FVector2f By = F->At - F->From; By.Size() > StickReach * 1.35f) F->From = F->At - By.GetSafeNormal() * StickReach * 1.35f;
	return true;
}

bool STouchControls::IsDown(EAct A) const
{
	for (const TPair<int32, FFinger>& F : Down) if (F.Value.What == FFinger::Press && F.Value.Act == A) return true;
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
	In.Steer = FMath::Abs(Pull.X) < .08f ? 0.f : FMath::Sign(Pull.X) * FMath::Pow(FMath::Abs(Pull.X), SteerCurve);
	const FBuggyState& S = Car->GetState();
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

int32 STouchControls::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	if (Now == EMode::Off || !Owner.IsValid()) return Layer;
	const FPainter P(Out, Geo, Layer, false);
	const float Px = Geo.Scale; // lines are as many real pixels wide as you say
	for (const FButton& B : Buttons())
	{
		const bool bOn = IsDown(B.Act);
		const float R = B.R * (bOn ? .93f : 1.f);
		const FPainter Q = P.Faded(B.bReady ? (bOn ? 1.f : .86f) : .5f);
		Q.Circle(B.At, R - 5.f, bOn ? Mustard : B.bReady ? B.Color : NavyLight, 5.f, Ink);
		if (!B.Picture.IsEmpty()) Q.Image(B.Picture, B.At - FVector2f(R, R) * .84f, FVector2f(R, R) * 1.68f);
		if (B.Full >= 0.f)
		{
			TArray<FVector2f> Rim;
			const int32 Dots = FMath::Max(FMath::CeilToInt(44.f * FMath::Min(B.Full, 1.f)), 1);
			for (int32 k = 0; k <= Dots; ++k) { const float A = -PI * .5f + 2.f * PI * FMath::Min(B.Full, 1.f) * k / Dots; Rim.Add(B.At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (R - 11.f)); }
			if (B.Full > .01f) Q.Line(Rim, B.Act == EAct::Boost ? Mustard : Cream, 11.f * Px);
		}
		if (!B.Text.IsEmpty() && !B.Picture.IsEmpty()) Q.Text(B.Text, B.At + FVector2f(R * .62f, -R), EFont::Black, 44, Cream, EAlign::Center, 5);
		else if (!B.Text.IsEmpty())
		{
			// One word under the other, as big as the circle allows.
			TArray<FString> Words;
			B.Text.ParseIntoArray(Words, TEXT(" "));
			float Wide = 1.f;
			for (const FString& S : Words) Wide = FMath::Max(Wide, Measure(S, Font(EFont::Black, 40)).X);
			const float Size = FMath::Min3(R * .56f, 40.f * R * 1.5f / Wide, R * 1.35f / Words.Num());
			for (int32 i = 0; i < Words.Num(); ++i) Q.Text(Words[i], B.At + FVector2f(0, (i - Words.Num() * .5f) * Size * .98f - Size * .1f), EFont::Black, Size, bOn ? Ink : Cream, EAlign::Center, bOn ? 0.f : 3.f);
		}
		P.Layer = FMath::Max(P.Layer, Q.Layer);
	}
	bool bHeld = false;
	for (const TPair<int32, FFinger>& F : Down)
	{
		if (F.Value.What != FFinger::Stick) continue;
		bHeld = true;
		const FVector2f By = (F.Value.At - F.Value.From).GetClampedToMaxSize(StickReach);
		P.Circle(F.Value.From, StickReach + 18.f, Ink.CopyWithNewOpacity(.3f), 5.f, Cream.CopyWithNewOpacity(.35f));
		P.Circle(F.Value.From + By, 62.f, Cream.CopyWithNewOpacity(.85f), 5.f, Ink);
	}
	if (!bHeld)
	{
		// Where a thumb would rest. It works anywhere on the left.
		const FVector2f Rest(FMath::Max(Fingers::Safe().Left / Scale, 40.f) + StickReach + 60.f, H - StickReach - 90.f);
		P.Circle(Rest, StickReach, Ink.CopyWithNewOpacity(.16f), 4.f, Cream.CopyWithNewOpacity(.22f));
		P.Circle(Rest, 54.f, Cream.CopyWithNewOpacity(.3f));
	}
	return P.Layer + 1;
}
