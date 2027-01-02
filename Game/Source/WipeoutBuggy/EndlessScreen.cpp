#include "EndlessScreen.h"
#include "TowerSquares.h"
#include "TowerAct.h"
#include "DamFinale.h"
#include "SpeedSwitches.h"
#include "CalmScreen.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FrameCost.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"

using namespace Sign;

/** Hears keys, mouse and gamepad before the game does. The F1 menu came first, so it still goes before this one. */
class FEndlessKeys : public IInputProcessor
{
public:
	explicit FEndlessKeys(const TSharedRef<SEndlessScreen>& In) : Owner(In) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { const TSharedPtr<SEndlessScreen> S = Owner.Pin(); return S && !E.IsAltDown() && !E.IsControlDown() && S->Press(E.GetKey(), E.IsRepeat()); }
	virtual bool HandleAnalogInputEvent(FSlateApplication&, const FAnalogInputEvent& E) override { const TSharedPtr<SEndlessScreen> S = Owner.Pin(); return S && S->Stick(E.GetKey(), E.GetAnalogValue()); }
	virtual bool HandleMouseButtonDownEvent(FSlateApplication&, const FPointerEvent& E) override { const TSharedPtr<SEndlessScreen> S = Owner.Pin(); return S && S->Click(E.GetScreenSpacePosition(), E.GetEffectingButton()); }
	virtual bool HandleMouseButtonDoubleClickEvent(FSlateApplication&, const FPointerEvent& E) override { const TSharedPtr<SEndlessScreen> S = Owner.Pin(); return S && S->Click(E.GetScreenSpacePosition(), E.GetEffectingButton()); }
	virtual bool HandleMouseMoveEvent(FSlateApplication&, const FPointerEvent& E) override { if (const TSharedPtr<SEndlessScreen> S = Owner.Pin()) S->Point(E.GetScreenSpacePosition()); return false; }

private:
	TWeakPtr<SEndlessScreen> Owner;
};

namespace
{
	FName Spot(const TCHAR* Kind, FName Name) { return FName(*(FString(Kind) + Name.ToString())); }
	FName Spot(const TCHAR* Kind, int32 N) { return FName(*FString::Printf(TEXT("%s%d"), Kind, N)); }
	/** One line that shrinks until it fits. */
	void Fitted(const FPainter& P, const FString& S, FVector2f At, float Wide, EFont Face, float Px, const FLinearColor& Color, EAlign Align = EAlign::Left)
	{
		P.Text(S, At, Face, FMath::Min(Px, Px * Wide / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f)), Color, Align);
	}
	FString PathName(FName Path) { return Path == "IceBeam" ? FString(TEXT("Ice beam")) : FName::NameToDisplayString(FSpelled::Of(Path), false); }
}

FLinearColor SEndlessScreen::StateColor(ESurferState S)
{
	// The grounds of the stickers in art/reaction-stickers.
	static const uint32 Colors[] = { 0x2B86DC, 0xCFEFFF, 0xF24A22, 0xFFC21C, 0x5FD8B4, 0xFF7FA8 };
	return S == ESurferState::Num ? Hex(0x33424F) : Hex(Colors[(int32)S]);
}

const TCHAR* SEndlessScreen::StateName(ESurferState S)
{
	static const TCHAR* Names[] = { TEXT("Wet"), TEXT("Cold"), TEXT("Hot"), TEXT("Zappy"), TEXT("Floaty"), TEXT("Bonked"), TEXT("Nothing") };
	return Names[(int32)S];
}

void SEndlessScreen::Construct(const FArguments&, ARoundController* InOwner)
{
	Owner = InOwner;
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
}

void SEndlessScreen::Listen(bool bOn)
{
	if (!FSlateApplication::IsInitialized()) return;
	if (bOn && !Keys) { Keys = MakeShared<FEndlessKeys>(SharedThis(this)); FSlateApplication::Get().RegisterInputPreProcessor(Keys); }
	if (!bOn && Keys) { FSlateApplication::Get().UnregisterInputPreProcessor(Keys); Keys.Reset(); }
}

AEndless* SEndlessScreen::Mine() const { return Owner.IsValid() ? AEndless::Of(Owner->GetRound()) : nullptr; }

FKey SEndlessScreen::OpenKey(bool bGamepad)
{
	if (const FKey Assigned = FGameSettings::Get().KeyOf(EAct::SwapKit,bGamepad); Assigned.IsValid()) return Assigned;
	const TArray<FKey> Tries = bGamepad ? TArray<FKey>{ EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Down } : TArray<FKey>{ EKeys::T, EKeys::X, EKeys::C, EKeys::V, EKeys::Y, EKeys::U, EKeys::I, EKeys::O, EKeys::P, EKeys::J, EKeys::K, EKeys::L, EKeys::N, EKeys::M }; // more than there are actions, so one is always free
	for (const FKey& K : Tries) if (FGameSettings::Get().Holder(K, bGamepad) == EAct::Count) return K;
	return Tries.Last();
}

bool SEndlessScreen::Listens() const { return bOpen && Owner.IsValid() && !(Owner->Menu() && Owner->Menu()->IsOpen()); }

// ---------------------------------------------------------------- opening, closing, keys

void SEndlessScreen::Open(bool bOn)
{
	const AEndless* E = Mine();
	if (bOn == bOpen || (bOn && (!E || !E->CanSwap()))) return;
	Spots.ForgetButtons();
	bOpen = bOn;
	Tapped = NAME_None;
	bMoving = bSure = bStickFree = false; StepWait = 0.f; Lean = FVector2f::ZeroVector; Chosen = nullptr;
	if (!Owner.IsValid() || !Owner->GetRound()) return;
	ARoundGame* G = Owner->GetRound();
	if (bOn)
	{
		OpenedAt = Now; bTowers = false; Picked = NAME_None;
		if (G->Arms()->Load.Weapons.Num()) Picked = G->Arms()->Load.Weapons[0].Name;
		Spots.Focus(Spot(TEXT("Slot"), Picked));
	}
	// Building, a chest and the pause menu stop the world by themselves, so they keep it when this one closes.
	if (bOn) UGameplayStatics::SetGamePaused(G, true); else G->GoOn();
	// Keys that were down must not stay stuck.
	if (ABuggyPawn* Car = Cast<ABuggyPawn>(Owner->GetPawn())) Car->ForgetKeys();
	Owner->FlushPressedKeys();
	G->Noise2D(bOn ? "BuildOpen" : "BuildClose");
}

void SEndlessScreen::Turn(bool bToTowers)
{
	Spots.ForgetButtons();
	bTowers = bToTowers; bMoving = bSure = false; Tapped = NAME_None;
	Round->Noise2D("Click");
	if (!bTowers) { Spots.Focus(Spot(TEXT("Slot"), Picked)); return; }
	if (!Chosen.IsValid()) for (ATowerActor* Item : Round->AllTowers()) if (Item && !MergedTowers::IsMerged(*Item)) { Chosen = Item; break; }
	Spots.Focus(Chosen.IsValid() ? Spot(TEXT("Tower"), Chosen->Index) : FName("TabTowers"));
}

void SEndlessScreen::Back()
{
	Tapped = NAME_None;
	if (bMoving) { bMoving = false; Spots.ForgetButtons(); Round->Noise2D("Click"); return; }
	Open(false);
}

bool SEndlessScreen::Press(const FKey& Raw, bool bRepeat)
{
	const FKey K = bOpen ? FGameSettings::Get().PageKey(Raw) : Raw;
	AEndless* E = Mine();
	if (!E) return false;
	if (!bOpen)
	{
		const ARoundGame* G = E->Game();
		if (bRepeat || (K != OpenKey(false) && K != OpenKey(true) && !FGameSettings::Get().Uses(EAct::SwapKit,K)) || !E->CanSwap() || G->IsBuilding() || G->IsPaused() || G->bQuiet || (Owner->Menu() && Owner->Menu()->IsOpen())) return false;
		bPad = K.IsGamepadKey();
		Open(true);
		return true;
	}
	if (!Listens() || !Round) return false;
	bPad = K.IsGamepadKey();
	const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
		: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
	if (!Way.IsZero()) { Spots.Step(Way); return true; }
	if (bRepeat) return true;
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) Spots.Act();
	else if (K == EKeys::Q || K == EKeys::Gamepad_LeftShoulder) Turn(false);
	else if (K == EKeys::E || K == EKeys::Gamepad_RightShoulder) Turn(true);
	else if (K == EKeys::Z || K == EKeys::Gamepad_FaceButton_Left) { if (!bTowers && !E->Undo()) Round->Noise2D("Denied"); }
	else if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || (K == OpenKey(false) && !bPad)) Back();
	// Everything else is swallowed as well, so nobody starts a wave or honks behind the screen.
	return true;
}

bool SEndlessScreen::Click(const FVector2D& Screen, const FKey& Which)
{
	if (!bOpen && Fingers::Used() && Which == EKeys::LeftMouseButton && Now - SignSeen < .2 && SignBox.ExpandBy(20.f).IsInside(FVector2f(SignGeo.AbsoluteToLocal(Screen)))) { Open(true); return true; }
	if (!bOpen && FGameSettings::Get().Uses(EAct::SwapKit,Which)) return Press(Which,false);
	if (!Listens()) return false;
	if (Which != EKeys::LeftMouseButton && Which != EKeys::RightMouseButton) return Press(Which, false);
	Point(Screen);
	if (Which == EKeys::RightMouseButton) Back();
	else if (Which == EKeys::LeftMouseButton && Spots.Hover(Sheet.Point(FVector2f(GetTickSpaceGeometry().AbsoluteToLocal(Screen))))) Tap(Fingers::Used());
	return true;
}

void SEndlessScreen::Tap(bool bFinger)
{
	const FString Id = Spots.Current.ToString();
	const bool bShowsFirst = bFinger && (Id.StartsWith(TEXT("Put")) || Id.StartsWith(TEXT("Free")));
	if (bShowsFirst && Tapped != Spots.Current) { Tapped = Spots.Current; if (Round) Round->Noise2D("Click"); return; }
	Tapped = NAME_None;
	Spots.Act();
}

void SEndlessScreen::Point(const FVector2D& Screen)
{
	if (!Listens()) return;
	bPad = false;
	Spots.Hover(Sheet.Point(FVector2f(GetTickSpaceGeometry().AbsoluteToLocal(Screen))));
}

bool SEndlessScreen::Stick(const FKey& K, float Value)
{
	if (!Listens()) return false;
	if (K != EKeys::Gamepad_LeftX && K != EKeys::Gamepad_LeftY) return false;
	if (K == EKeys::Gamepad_LeftX) Lean.X = Value; else Lean.Y = -Value;
	if (FMath::Abs(Value) > .5f) bPad = true;
	return true;
}

void SEndlessScreen::Tick(const FGeometry& Geo, const double Time, const float InDt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SEndlessScreen_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud || FSpeedLab::bHideHudEndless) return;
	Now = Clock(Time); Dt = FrameStep(InDt);
	W = Geo.GetLocalSize().X; H = Geo.GetLocalSize().Y;
	Round = Owner.IsValid() ? Owner->GetRound() : nullptr;
	const AEndless* E = Mine();
	if (bOpen && (!E || !Round || !E->CanSwap())) { Open(false); if (Round) Invalidate(EInvalidateWidgetReason::Paint); return; }
	if (Listens())
	{
		// The pause menu lets the world go when it closes, but this one is still open.
		if (!Round->GetWorld()->IsPaused()) UGameplayStatics::SetGamePaused(Round, true);
		// The stick steps from choice to choice, faster while it is held.
		// What the stick still holds from driving must not walk the duck: it steps once it was let go.
		if (Lean.Size() < .45f) { StepWait = 0.f; bStickFree = true; }
		else if (bStickFree)
		{
			if (StepWait <= 0.f)
			{
				Spots.Step(FMath::Abs(Lean.X) > FMath::Abs(Lean.Y) ? FVector2f(FMath::Sign(Lean.X), 0) : FVector2f(0, FMath::Sign(Lean.Y)));
				StepWait = StepWait == 0.f ? .32f : .13f;
			}
			StepWait -= Dt;
			if (StepWait == 0.f) StepWait = -.001f;
		}
	}
	else if (!bOpen && Owner.IsValid()) bPad = Owner->UsingGamepad();
	Invalidate(EInvalidateWidgetReason::Paint);
}

// ---------------------------------------------------------------- painting

int32 SEndlessScreen::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SEndlessScreen_OnPaint);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud || FSpeedLab::bHideHudEndless) return Layer;
	SEndlessScreen* Me = const_cast<SEndlessScreen*>(this);
	const AEndless* E = Mine();
	if (!E || !Round || !Round->Car() || Round->bQuiet || (Owner->Menu() && Owner->Menu()->IsOpen())) return Layer;
	FPainter P(Out, Geo, Layer, bPad);
	Sheet = FPhoneSheet();
	if (bOpen && Fingers::Used())
	{
		const FVector2f Full(W, H);
		Sheet = FPhoneSheet(Full, Owner->ViewScale(), 1080.f, 1920.f);
		FPainter Q = Sheet.Painter(P);
		Me->W = Sheet.Size.X; Me->H = Sheet.Size.Y;
		Me->Spots.Begin();
		Me->PaintSwap(Q);
		Me->Spots.End();
		Me->W = Full.X; Me->H = Full.Y;
		FPhoneSheet::Done();
		return Q.Layer + 1;
	}
	if (bOpen)
	{
		Me->Spots.Begin();
		Me->PaintSwap(P);
		Me->Spots.End();
		Me->Spots.DrawDuck(P, Dt, Now);
		return P.Layer + 1;
	}
	if (Round->IsBuilding() || Round->IsPicking() || Round->IsPaused() || Round->IsOver()) return Layer;
	// The player's own HUD size, as in RoundScreens.
	const float Full = W, FullH = H, K = Owner->Menu() ? FMath::Min(FGameSettings::Live.Hud, FMath::Max(1.f, W * .5f / 779.f)) : 1.f;
	Me->W = Full / K; Me->H = FullH / K;
	const FPainter Q = P.Group({ 0, 0 }, { W, H }, K, 0.f, { 0, 0 });
	if (E->CanSwap() && !Fingers::Used() && Round->GetPhase() == ERoundPhase::Ready)
	{
		// As small as the sign it hangs beside
		const FPainter Small = Q.Group({ 0, 0 }, { W, H }, FCalmScreen::IsOn() ? FCalmScreen::Size : 1.f, 0.f, { .5f, 0.f });
		Me->PaintButton(Small);
		Q.Layer = Small.Layer;
	}
	if (!FSpeedLab::bNoNumbers && !Fingers::Used()) Me->PaintShout(Q);
	Me->W = Full; Me->H = FullH;
	return Q.Layer + 1;
}

void SEndlessScreen::PaintButton(const FPainter& P)
{
	// Right beside the sign of the next wave, and left of the record.
	const FString Pc = FGameSettings::Label(OpenKey(false)), Con = FGameSettings::Label(OpenKey(true));
	const FKeyName K{ *Pc, *Con };
	const float KW = FPainter::KeyWidth(K, P.bPad), Wide = FMath::Max(KW + 52.f, 236.f);
	const bool bRoom = W * .5f + 300.f + Wide < W - 400.f;
	const FVector2f At = bRoom ? FVector2f(W * .5f + 300.f, 172.f) : FVector2f(W * .5f - Wide * .5f, 172.f + 304.f); // under it on a narrow screen
	P.Plate(EPlate::Teal, At, { Wide, 118 });
	SignGeo = P.Geo; SignBox = FBox2f(At, At + FVector2f(Wide, 118)); SignSeen = Now;
	P.Key(K, At + FVector2f(Wide * .5f - KW * .5f, 16));
	Fitted(P, TEXT("Swap things"), At + FVector2f(Wide * .5f, Fingers::Used() ? 40.f : 68.f), Wide - 32.f, EFont::ExtraBold, 30, Cream, EAlign::Center);
}

void SEndlessScreen::PaintShout(const FPainter& P)
{
	const FReactionShout& S = Mine()->Shout;
	const float Lasts = AEndless::Num("NameSeconds"), T = float(Round->Crowd()->Clock() - S.At);
	if (S.Kind == EReaction::Num || T < 0.f || T > Lasts || AEndless::NameSize < .05f) return;
	const FReactionInfo& I = AEndless::InfoOf(S.Kind);
	float Angle; const float Sc = Slam(T / .32f, Angle) * AEndless::NameSize * (FCalmScreen::IsOn() ? FCalmScreen::Size : 1.f);
	// Where the trick calls are, a line above them, so both can be read.
	const FPainter C = P.Group({ 34, FCalmScreen::IsOn() ? H - 570 * FCalmScreen::Size - 200 : H - 360 - 110 - 214 }, { 1100, 200 }, Sc, Angle - 4.f, { 0, 1 }).Faded(FMath::Clamp((Lasts - T) * 5.f, 0.f, 1.f));
	C.Image(FLootScreen::Icon(I.Name), { 0, 5 }, { 190, 190 });
	C.Text(I.DisplayName.ToUpper() + TEXT("!"), { 206, 28 }, EFont::Sign, 80, Mustard, EAlign::Left, 8, 6);
	if (S.Chain > 1)
	{
		const float Hit = 1.f + .25f * FMath::Exp(-T * 8.f);
		C.Text(FString::Printf(TEXT("%d in a row"), S.Chain), { 214, 126 }, EFont::Black, 46.f * Hit, Cream, EAlign::Left, 6);
	}
	P.Layer = C.Layer;
}

void SEndlessScreen::Chip(const FPainter& P, ESurferState S, FVector2f At) const
{
	const FString Text = StateName(S);
	const bool bDark = S == ESurferState::Wet || S == ESurferState::Hot || S == ESurferState::Num;
	P.Outlined(At, { Measure(Text, Font(EFont::ExtraBold, 25)).X + 30.f, 38 }, StateColor(S), 19, 3);
	P.Text(Text, At + FVector2f(15, 3), EFont::ExtraBold, 25, bDark ? Cream : Ink);
}

float SEndlessScreen::Button(const FPainter& P, FName Id, const FString& Text, const FKey& Key, const FKey& Pad, FVector2f At, EPlate Kind, TFunction<void()> Do)
{
	const FString Pc = FGameSettings::Label(Key), Con = FGameSettings::Label(Pad);
	const FKeyName K{ *Pc, *Con };
	const bool bKey = Key.IsValid();
	const float KW = bKey ? FPainter::KeyWidth(K, P.bPad) + 14.f : 0.f, Wide = KW + Measure(Text, Font(EFont::ExtraBold, 30)).X + 48.f;
	if (Spots.Is(Id)) P.FocusRing(At, { Wide, 72 });
	P.Plate(Kind, At, { Wide, 72 });
	if (bKey) P.Key(K, At + FVector2f(24, 14));
	P.Text(Text, At + FVector2f(24 + KW, 17), EFont::ExtraBold, 30, Kind == EPlate::Mustard ? Ink : Cream);
	Spots.Add({ Id, At, { Wide, 72 }, MoveTemp(Do) });
	return Wide;
}

FString SEndlessScreen::NameOf(FName Piece) const
{
	const FLoadout& Load = Round->Arms()->Load;
	if (const FWeaponInfo* I = Load.Weapon(Piece)) return I->DisplayName;
	if (const FEffectInfo* I = Load.Effect(Piece)) return I->DisplayName;
	return FSpelled::Of(Piece);
}

void SEndlessScreen::PaintSwap(FPainter& P)
{
	const AEndless* E = Mine();
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .93f * EaseOut(float(Now - OpenedAt) / .2f)));
	P.Text(TEXT("SWAP ANYTHING"), { 60, 28 }, EFont::Sign, 74, Mustard, EAlign::Left, 7, 5);
	const int32 At = FMath::RoundToInt(AEndless::Num("ReplacedLevel"));
	P.Text(bTowers ? FString(TEXT("Selling gives all your XP back. Moving is free.")) : FString::Printf(TEXT("Free until the next wave starts. Something new begins at level %d."), At), { 64, 120 }, EFont::Bold, 29);
	// Two pages
	float X = W - 60.f;
	for (int32 i = 1; i >= 0; --i)
	{
		const FName Id = i ? FName("TabTowers") : FName("TabCar");
		const FString Text = i ? TEXT("Towers") : TEXT("Your car");
		const FKeyName K = FGameSettings::Get().Hint(i ? EAct::Next : EAct::Previous);
		const float KW = FPainter::KeyWidth(K, P.bPad), Wide = KW + Measure(Text, Font(EFont::Sign, 32)).X + 60.f;
		X -= Wide;
		if (Spots.Is(Id)) P.FocusRing({ X, 40 }, { Wide, 74 });
		P.Plate(bTowers == (i == 1) ? EPlate::Mustard : EPlate::Navy, { X, 40 }, { Wide, 74 });
		P.Key(K, { X + 22, 56 });
		P.Text(Text, { X + 36 + KW, 57 }, EFont::Sign, 32, bTowers == (i == 1) ? Ink : Cream);
		Spots.Add({ Id, { X, 40 }, { Wide, 74 }, [this, i] { Turn(i == 1); } });
		X -= 18.f;
	}
	const float Tall = H - 180.f - 116.f;
	if (bTowers) PaintTowers(P);
	else
	{
		PaintCar(P, { 60, 180 }, { 612, Tall });
		PaintChoices(P, { 696, 180 }, { W - 756, Tall });
	}
	// Bottom line
	const FVector2f Low(60, H - 94);
	const float Done = Button(P, "Done", bMoving ? TEXT("Leave it there") : TEXT("Done"), EKeys::Escape, FGameSettings::Get().KeyOf(EAct::Back,true), Low, EPlate::Teal, [this] { Back(); });
	if (!bTowers && E->CanUndo()) Button(P, "Undo", TEXT("Undo the last swap"), EKeys::Z, FGameSettings::Get().KeyOf(EAct::ResetPage,true), Low + FVector2f(Done + 24, 0), EPlate::Navy, [this] { if (AEndless* M = Mine(); M && !M->Undo()) Round->Noise2D("Denied"); });
	int32 Count = 0;
	for (int32 i = 0; i < (int32)EReaction::Num; ++i) Count += (E->Seen >> i) & 1;
	P.Text(FString::Printf(TEXT("Reactions seen this round: %d of %d"), Count, (int32)EReaction::Num), { W - 60, H - 78 }, EFont::ExtraBold, 29, Cream, EAlign::Right);
}

void SEndlessScreen::PaintCar(FPainter& P, FVector2f At, FVector2f Size)
{
	const FLoadout& Load = Round->Arms()->Load;
	if (!Load.WeaponLevel(Picked) && !Load.EffectLevel(Picked)) Picked = Load.Weapons.Num() ? Load.Weapons[0].Name : Load.Effects.Num() ? Load.Effects[0].Name : NAME_None;
	P.Plate(EPlate::Navy, At, Size);
	// The picked one follows the duck, so the list beside it is always the right one.
	const float Cell = (Size.Y - 116.f) / 4.f;
	for (int32 Row = 0; Row < 2; ++Row)
	{
		const TArray<FCarried>& In = Row ? Load.Effects : Load.Weapons;
		const FVector2f Top = At + FVector2f(24, 16 + Row * (Cell * 2.f + 46.f));
		P.Text(Row ? TEXT("EFFECTS") : TEXT("WEAPONS"), Top, EFont::ExtraBold, 27);
		const int32 Most = FMath::RoundToInt(Round->Rule(Row ? "EffectSlots" : "WeaponSlots"));
		for (int32 i = 0; i < FMath::Min(Most, 6); ++i)
		{
			const FVector2f A = Top + FVector2f((i % 3) * 190.f, 40.f + (i / 3) * Cell), S(182, Cell - 10.f);
			if (!In.IsValidIndex(i))
			{
				P.Outlined(A, S, Hex(0x14222F), 14, 3, Hex(0x33424F));
				P.Wrapped(TEXT("Empty. A chest fills it"), A + FVector2f(14, S.Y * .5f - 28), S.X - 28, EFont::Bold, 24, Hex(0xA9B6BF), 1.1f, EAlign::Center);
				continue;
			}
			const FName N = In[i].Name, Id = Spot(TEXT("Slot"), N);
			if (Spots.Is(Id)) Picked = N;
			const bool bOn = Picked == N;
			if (Spots.Is(Id)) P.FocusRing(A, S, 14);
			P.Outlined(A, S, bOn ? Hex(0x3B6388) : NavyLight, 14, 4, bOn ? Mustard : Ink);
			const float Pic = FMath::Min(S.Y - 46.f, 118.f);
			if (!Row && Load.IsEvolved(N)) FLootScreen::TrickRing(P, A + FVector2f(S.X * .5f, 8 + Pic * .5f), Pic * .5f);
			P.Image(FLootScreen::Icon(N), A + FVector2f(S.X * .5f - Pic * .5f, 8), { Pic, Pic });
			Fitted(P, NameOf(N), A + FVector2f(S.X * .5f, S.Y - 36.f), S.X - 16.f, EFont::ExtraBold, 25, Cream, EAlign::Center);
			const FWeaponInfo* Info = Row ? nullptr : Load.Weapon(N);
			const FString Level = Info && Info->bSuper ? FString(TEXT("Super")) : FString::FromInt(In[i].Level);
			const float LW = FMath::Max(Measure(Level, Font(EFont::Black, 23)).X + 16.f, 34.f);
			P.Outlined(A + FVector2f(S.X - LW - 8, 8), { LW, 32 }, Info && Info->bSuper ? Mustard : Ink, 16, 3, Info && Info->bSuper ? Ink : Cream);
			P.Text(Level, A + FVector2f(S.X - LW * .5f - 8, 9), EFont::Black, 23, Info && Info->bSuper ? Ink : Cream, EAlign::Center);
			if (const ESurferState L = AEndless::LeftBy(N); L != ESurferState::Num) P.Circle(A + FVector2f(24, 24), 11, StateColor(L), 3, Ink);
			Spots.Add({ Id, A, S, [this, N]
			{
				// On to the list, at its first line.
				const AEndless* E = Mine();
				const TArray<FName> List = E ? E->Choices(Round->Arms()->Load.Effect(N) != nullptr) : TArray<FName>();
				if (List.Num()) { Spots.Focus(Spot(TEXT("Put"), List[0])); Round->Noise2D("Click"); } else Round->Noise2D("Denied");
			} });
		}
	}
}

void SEndlessScreen::PaintChoices(FPainter& P, FVector2f At, FVector2f Size)
{
	const AEndless* E = Mine();
	if (!E) return;
	P.Plate(EPlate::Navy, At, Size);
	if (Picked.IsNone()) { P.Text(TEXT("Nothing on the car yet"), At + FVector2f(30, 20), EFont::ExtraBold, 30); return; }
	const TArray<FName> List = E->Choices(Round->Arms()->Load.Effect(Picked) != nullptr);
	// Without its effect, a weapon forgets its trick.
	const TArray<FName> Lose = Round->Arms()->Load.NeedsFor(Picked);
	FString Head = FString::Printf(TEXT("Put this in instead of %s"), *NameOf(Picked));
	for (int32 i = 0; i < Lose.Num(); ++i) Head += (i ? TEXT(" and ") : TEXT(". That ends ")) + FLoadout::Evolution(Lose[i])->DisplayName;
	for (const FName N : List) if (!Tapped.IsNone() && Tapped == Spot(TEXT("Put"), N)) Head = FString::Printf(TEXT("Tap %s again to swap it for %s"), *NameOf(N), *NameOf(Picked)) + (Lose.Num() ? Head.Mid(Head.Find(TEXT(". That ends "))) : FString());
	Fitted(P, Head, At + FVector2f(30, 16), Size.X - 60.f, EFont::ExtraBold, 30, Lose.Num() ? Mustard : Cream);
	const float About = 236.f, Room = Size.Y - 66.f - About - 12.f, Wide = Size.X - 48.f;
	// As big as they can be with all of them on the screen.
	float Cell = 170.f;
	int32 Columns = 1;
	for (; Cell > 76.f; Cell -= 4.f) { Columns = FMath::Max(FMath::FloorToInt(Wide / Cell), 1); if (FMath::DivideAndRoundUp(FMath::Max(List.Num(), 1), Columns) * Cell <= Room) break; }
	FName Shown = Picked;
	for (int32 i = 0; i < List.Num(); ++i)
	{
		const FName N = List[i], Id = Spot(TEXT("Put"), N);
		const FVector2f A = At + FVector2f(24.f + (i % Columns) * Cell, 66.f + (i / Columns) * Cell), S(Cell - 10.f, Cell - 10.f);
		if (Spots.Is(Id)) { Shown = N; P.FocusRing(A, S, 12); }
		P.Outlined(A, S, NavyLight, 12, 3);
		const float Pic = S.Y - (Cell > 110.f ? 40.f : 12.f);
		P.Image(FLootScreen::Icon(N), A + FVector2f(S.X * .5f - Pic * .5f, 6), { Pic, Pic });
		if (Cell > 110.f) Fitted(P, NameOf(N), A + FVector2f(S.X * .5f, S.Y - 32.f), S.X - 12.f, EFont::ExtraBold, 23, Cream, EAlign::Center);
		if (const ESurferState L = AEndless::LeftBy(N); L != ESurferState::Num) P.Circle(A + FVector2f(18, 18), 9, StateColor(L), 3, Ink);
		Spots.Add({ Id, A, S, [this, N]
		{
			AEndless* M = Mine();
			if (!M || !M->Replace(Picked, N)) { Round->Noise2D("Denied"); return; }
			Picked = N;
			Spots.Focus(Spot(TEXT("Slot"), N));
		} });
	}
	if (List.IsEmpty()) P.Text(TEXT("You already carry every one there is"), At + FVector2f(30, 80), EFont::Bold, 28);
	PaintAbout(P, Shown, At + FVector2f(24, Size.Y - About), { Wide, About - 22.f }, Shown != Picked);
}

void SEndlessScreen::PaintAbout(FPainter& P, FName Piece, FVector2f At, FVector2f Size, bool bNew)
{
	const AEndless* E = Mine();
	const FLoadout& Load = Round->Arms()->Load;
	const FWeaponInfo* Wp = Load.Weapon(Piece);
	const FEffectInfo* Ef = Load.Effect(Piece);
	if (!Wp && !Ef) return;
	P.Fill(At, Size, Ink, 14);
	P.Image(FLootScreen::Icon(Piece), At + FVector2f(16, 16), { 130, 130 });
	const ESurferState Leaves = AEndless::LeftBy(Piece);
	const TArray<EReaction> List = E->Opens(Piece, bNew ? Picked : NAME_None);
	const float Half = List.Num() ? Size.X * .56f : Size.X;
	Fitted(P, NameOf(Piece), At + FVector2f(166, 12), Half - 190.f, EFont::Sign, 38, Mustard);
	P.Wrapped(Wp ? Wp->What : Ef->What, At + FVector2f(166, 62), Half - 190.f, EFont::Bold, 27);
	if (Leaves != ESurferState::Num) { P.Text(TEXT("Leaves them"), At + FVector2f(20, Size.Y - 48), EFont::ExtraBold, 25); Chip(P, Leaves, At + FVector2f(172, Size.Y - 52)); }
	if (List.IsEmpty()) return;
	// What it can set off with everything else you have
	P.Text(TEXT("SETS OFF"), At + FVector2f(Half, 12), EFont::ExtraBold, 25);
	const float Each = FMath::Min((Size.X - Half - 10.f) / List.Num(), 130.f), Pic = FMath::Max(FMath::Min(Each - 8.f, 104.f), 58.f);
	for (int32 i = 0; i < List.Num(); ++i)
	{
		const FReactionInfo& R = AEndless::InfoOf(List[i]);
		const FVector2f A = At + FVector2f(Half + i * Each, 48);
		P.Image(FLootScreen::Icon(R.Name), A, { Pic, Pic });
		P.Wrapped(R.DisplayName, A + FVector2f(-4, Pic + 6), Each, EFont::ExtraBold, 21, Cream, 1.05f, EAlign::Center);
	}
}

FString SEndlessScreen::TowerPicture(const ATowerActor& T)
{
	if (MergedTowers::IsMerged(T))
	{
		const FString Icon = TEXT("tower-") + FLootScreen::Icon(T.Info->Name);
		return HasPicture(Icon) ? Icon : FString();
	}
	// The same names as in TowerLooks.inl: every tower has a picture for every look.
	static const TMap<FName, const TCHAR*> First = { { "WaterCannon", TEXT("cannon") }, { "Freezer", TEXT("freezer") }, { "GiantFan", TEXT("gusto") }, { "LightningTower", TEXT("livewire") }, { "Decoy", TEXT("decoy") }, { "RampTower", TEXT("ramp") }, { "Whirlpool", TEXT("whirlpool") }, { "Lighthouse", TEXT("lighthouse") }, { "LifeguardPost", TEXT("lifeguard") }, { "MaxVolume", TEXT("max") }, { "UrchinNursery", TEXT("ouch") }, { "HermitCrab", TEXT("sublet") }, { "ShirtCannon", TEXT("topps") }, { "Signpost", TEXT("norbert") }, { "Bank", TEXT("clamantha") } };
	if (const TCHAR* const* K = First.Find(T.Info->Name))
	{
		const int32 p = T.Tier[1] > T.Tier[0] ? 1 : 0;
		const FString Pic = T.Tier[p] ? FString::Printf(TEXT("%s-%s%d"), *K, p ? TEXT("b") : TEXT("a"), T.Tier[p]) : FString::Printf(TEXT("%s-0"), *K);
		if (HasPicture(Pic)) return Pic;
	}
	const FString Icon = TEXT("tower-") + FLootScreen::Icon(T.Info->Name);
	return HasPicture(Icon) ? Icon : FString();
}

void SEndlessScreen::PaintTowers(FPainter& P)
{
	AEndless* E = Mine();
	const FRoadMap& M = Round->Map();
	const FVector2f At(60, 180), Size(W - 120.f - 560.f, H - 180.f - 116.f), Right(W - 60.f - 536.f, 180);
	P.Plate(EPlate::Navy, At, Size);
	P.Plate(EPlate::Navy, Right, { 536, Size.Y });
	// Everything that matters, as big as it fits
	FBox2f All(ForceInit);
	for (const FRoad& R : M.Roads) for (int32 i = 0; i < R.Points.Num(); i += 10) All += R.Points[i];
	for (const FTowerSite& S : M.Sites) All += FVector2f(S.Where.X, S.Where.Y);
	All += M.Tank;
	const FVector2f Span = All.GetSize();
	const float Scale = FMath::Min((Size.X - 130.f) / FMath::Max(Span.X, 1.f), (Size.Y - 150.f) / FMath::Max(Span.Y, 1.f));
	const FVector2f Mid = All.GetCenter();
	const auto Dot = [&](const FVector2f& World) { return At + Size * .5f + FVector2f(0, 14) + (World - Mid) * Scale; };
	for (int32 r = 0; r < M.Roads.Num(); ++r)
	{
		TArray<FVector2f> Line;
		for (int32 i = 0; i < M.Roads[r].Points.Num(); i += 5) Line.Add(Dot(M.Roads[r].Points[i]));
		if (M.Roads[r].Points.Num()) Line.Add(Dot(M.Roads[r].Points.Last()));
		P.Line(Line, Ink, 17); P.Line(Line, Hex(0xEBD9AE), 11);
	}
	P.Circle(Dot(M.Tank), 26, Water, 5, Cream);
	P.Text(TEXT("Tank"), Dot(M.Tank) + FVector2f(0, 32), EFont::ExtraBold, 25, Cream, EAlign::Center, 4);

	ATowerActor* T = Chosen.Get();
	if (T && (Round->Tower(T->Index) != T || MergedTowers::IsMerged(*T))) { Chosen = nullptr; T = nullptr; }
	// Link bars connecting the two squares of each merged tower.
	for (const ATowerActor* Whole : Round->AllTowers())
	{
		if (!Whole || !MergedTowers::IsMerged(*Whole) || !Whole->Character()) continue;
		const FMergedAct* Act = static_cast<const FMergedAct*>(Whole->Character());
		const ATowerActor* PartA = Act->Part(0);
		const ATowerActor* PartB = Act->Part(1);
		if (!PartA || !PartB || !PartA->Site || !PartB->Site) continue;
		const TArray<FVector2f> BarPts = { Dot(FVector2f(PartA->Site->Where.X, PartA->Site->Where.Y)), Dot(FVector2f(PartB->Site->Where.X, PartB->Site->Where.Y)) };
		P.Line(BarPts, Ink, 16); P.Line(BarPts, Mustard, 9);
	}
	// Close neighbours share the room between them, so the middle of a sign always belongs to that place.
	const auto RoomOf = [&](int32 s)
	{
		const FVector2f C = Dot(FVector2f(M.Sites[s].Where.X, M.Sites[s].Where.Y));
		float Half = 30.f;
		for (int32 k = 0; k < M.Sites.Num(); ++k) if (k != s && !Round->TowerAt(k))
		{
			const FVector2f D = (Dot(FVector2f(M.Sites[k].Where.X, M.Sites[k].Where.Y)) - C).GetAbs();
			Half = FMath::Min(Half, FMath::Max(D.X, D.Y) * .5f - .5f);
		}
		return FMath::Max(Half, 5.f);
	};
	for (int32 s = 0; s < M.Sites.Num(); ++s)
	{
		const FVector2f C = Dot(FVector2f(M.Sites[s].Where.X, M.Sites[s].Where.Y));
		if (ATowerActor* On = Round->TowerAt(s))
		{
			const FName Id = Spot(TEXT("Tower"), On->Index);
			if (Spots.Is(Id) && !bMoving && Chosen.Get() != On) { Chosen = On; T = On; bSure = false; }
			const bool bOn = T == On;
			const ATowerActor* OnWhole = MergedTowers::Whole(*Round, *On);
			const bool bPartOn = bOn || (T && OnWhole && MergedTowers::Whole(*Round, *T) == OnWhole);
			P.Circle(C, 37, bOn ? Mustard : Teal, 4, bPartOn ? Cream : Ink);
			P.Standing(TowerPicture(*On), C - FVector2f(33, 62), { 66, 92 });
			if (!bMoving) Spots.Add({ Id, C - FVector2f(38, 60), { 76, 98 }, [this] { Spots.Focus("Move"); } });
			continue;
		}
		const float Beat = bMoving && !FGameSettings::Live.bCalm ? 3.f * FMath::Sin(Now * 6.0) : 0.f;
		const int32 Gives = TowerSquares::Of(M.Sites[s]);
		// Quiet ground only shows while it's a place to go.
		const bool bGoes = bMoving && T && !Round->IsCrowded(s, T->Info->Name, T) && TowerFit::Fits(*Round, M.Sites[s], T->Info->Name) && ADamFinale::IsDry(*Round, s);
		const float Half = RoomOf(s);
		if (Gives != TowerSquares::None) TowerSquares::Draw(P, Gives, C, FMath::Clamp(Half, 13.f, bGoes ? 25.f : 17.f) + Beat);
		else if (!bGoes) continue;
		else P.Circle(C, FMath::Clamp(Half * .7f, 8.f, 20.f) + Beat, bMoving ? Mustard : NavyLight, 4, Ink);
		if (!bGoes) continue;
		const FName Id = Spot(TEXT("Free"), s);
		if (Spots.Is(Id)) P.Circle(C, FMath::Clamp(Half + 7.f, 16.f, 36.f), Hex(0xFDB92A, .45f));
		Spots.Add({ Id, C - FVector2f(Half, Half), FVector2f(Half, Half) * 2.f, [this, s]
		{
			AEndless* Me = Mine();
			if (!Me || !Chosen.IsValid() || !Me->Move(*Chosen, s)) { Round->Noise2D("Denied"); return; }
			bMoving = false;
			Chosen = Round->TowerAt(s); // it was built anew there
			Spots.ForgetButtons();
			Spots.Focus(Spot(TEXT("Tower"), Chosen->Index));
		} });
	}
	// Draw each merged tower's own icon once, floating between its two squares.
	for (const ATowerActor* Whole : Round->AllTowers())
	{
		if (!Whole || !MergedTowers::IsMerged(*Whole) || !Whole->Character()) continue;
		const FString MergedPic = TowerPicture(*Whole);
		if (MergedPic.IsEmpty()) continue;
		const FMergedAct* Act = static_cast<const FMergedAct*>(Whole->Character());
		const ATowerActor* PartA = Act->Part(0);
		const ATowerActor* PartB = Act->Part(1);
		if (!PartA || !PartB || !PartA->Site || !PartB->Site) continue;
		const FVector2f LinkMid = (Dot(FVector2f(PartA->Site->Where.X, PartA->Site->Where.Y)) + Dot(FVector2f(PartB->Site->Where.X, PartB->Site->Where.Y))) * .5f;
		const bool bMergeOn = T && MergedTowers::Whole(*Round, *T) == Whole;
		P.Circle(LinkMid - FVector2f(0, 26), 36, bMergeOn ? Mustard : Navy, 4, bMergeOn ? Cream : Mustard);
		P.Standing(MergedPic, LinkMid - FVector2f(35, 62), { 70, 70 });
	}
	P.Text(bMoving ? (Tapped.ToString().StartsWith(TEXT("Free")) ? TEXT("Tap it again to move it there") : TEXT("Where should it go?")) : TEXT("Pick a tower"), At + FVector2f(28, 16), EFont::ExtraBold, 30, bMoving ? Mustard : Cream);

	if (!T)
	{
		P.Wrapped(Round->AllTowers().Num() ? TEXT("Pick one on the map to sell it or to move it.") : TEXT("You haven't built any towers. Close this and press the build button."), Right + FVector2f(28, 22), 480, EFont::Bold, 29);
		return;
	}
	P.Standing(TowerPicture(*T), Right + FVector2f(24, 20), { 150, 220 });
	Fitted(P, T->Info->DisplayName, Right + FVector2f(190, 24), 320, EFont::Sign, 38, Mustard);
	P.Wrapped(T->Info->What, Right + FVector2f(190, 74), 320, EFont::Bold, 26);
	for (int32 p = 0; p < 2; ++p)
	{
		const FVector2f A = Right + FVector2f(28, 262 + p * 78.f);
		Fitted(P, PathName(T->Info->Paths[p]), A, 380, EFont::ExtraBold, 28, Cream);
		P.Text(FString::Printf(TEXT("%d of 6"), T->Tier[p]), A + FVector2f(480, 0), EFont::Black, 28, T->Tier[p] >= 6 ? Mustard : Cream, EAlign::Right);
		for (int32 i = 0; i < 6; ++i) P.Fill(A + FVector2f(i * 81.f, 40), { 75, 16 }, i < T->Tier[p] ? Mustard : Empty, 5);
	}
	const ESurferState Leaves = AEndless::LeftBy(T->Info->Name);
	if (Leaves != ESurferState::Num) { P.Text(TEXT("Leaves them"), Right + FVector2f(28, 432), EFont::ExtraBold, 26); Chip(P, Leaves, Right + FVector2f(186, 428)); }
	if (const ATowerActor* Whole = MergedTowers::Whole(*Round, *T))
	{
		const FVector2f CardAt = Right + FVector2f(24, 476);
		P.Outlined(CardAt, { 488, 100 }, Teal, 14, 3, Mustard);
		const FString MergedPic = TowerPicture(*Whole);
		float CardTextX = 18.f;
		if (!MergedPic.IsEmpty()) { P.Standing(MergedPic, CardAt + FVector2f(10, 4), { 92, 92 }); CardTextX = 112.f; }
		Fitted(P, Whole->Info->DisplayName, CardAt + FVector2f(CardTextX, 10), 472.f - CardTextX, EFont::Sign, 28, Mustard);
		P.Wrapped(TEXT("Merged tower. Moving or selling splits it into two."), CardAt + FVector2f(CardTextX, 46), 472.f - CardTextX, EFont::Bold, 21, Cream, 1.1f);
	}
	const FVector2f Low = Right + FVector2f(28, Size.Y - 196.f);
	if (bMoving) { P.Wrapped(TEXT("Pick a free place on the map. Its upgrades, its XP bar and its health go with it."), Low + FVector2f(0, 20), 480, EFont::Bold, 28); return; }
	Button(P, "Move", TEXT("Move it, for free"), FKey(), FKey(), Low, EPlate::Teal, [this]
	{
		if (FBuildRules::Count(*Round) >= Round->Map().Sites.Num()) { Round->Noise2D("Denied"); return; } // no empty square
		bMoving = true; bSure = false; Spots.ForgetButtons(); Round->Noise2D("Click");
	});
	const int32 Back2 = E->Refund(*T);
	if (bSure && !Spots.Is("Sell")) bSure = false;
	Button(P, "Sell", bSure ? FString(TEXT("Really sell it? Press again")) : FString::Printf(TEXT("Sell it for %s XP"), *Number(Back2)), FKey(), FKey(), Low + FVector2f(0, 92), EPlate::Red, [this]
	{
		// The one thing here that can't be undone, so it asks once.
		if (!bSure) { bSure = true; Round->Noise2D("Click"); return; }
		bSure = false;
		AEndless* Me = Mine();
		if (!Me || !Chosen.IsValid() || !Me->Sell(*Chosen)) { Round->Noise2D("Denied"); return; }
		Chosen = nullptr;
		Spots.ForgetButtons();
		for (ATowerActor* Item : Round->AllTowers()) if (Item && !MergedTowers::IsMerged(*Item)) { Chosen = Item; break; }
		Spots.Focus(Chosen.IsValid() ? Spot(TEXT("Tower"), Chosen->Index) : FName("TabTowers"));
	});
}
