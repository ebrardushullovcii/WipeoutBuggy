// The settings screen, for the title and the pause menu. See MenuScreens.h, and GameSettings.h for the rows.
#include "MenuScreens.h"
#include "PhoneHeat.h"
#include "PhoneScreen.h"
#include "TouchControls.h"
#include "Fingers.h"
#include "SettingsDiagram.h"
#include "ControlsPage.h"
#include "LegacyPad.h"
#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "RoundController.h"
#include "RoundGame.h"

using namespace Sign;

namespace
{
	const TCHAR* Names[] = { TEXT("Comfort"), TEXT("Driving"), TEXT("Buttons"), TEXT("Picture"), TEXT("Sound") };
	FName RowId(FName Key) { return FName(*(TEXT("Row_") + Key.ToString())); }
	FName OptionId(int32 i) { return FName(*FString::Printf(TEXT("Opt_%d"), i)); }

	void Arrow(const FPainter& P, FVector2f Middle, int32 Way, const FLinearColor& C)
	{
		// Three lines that get shorter: a small triangle.
		for (int32 i = 0; i < 9; ++i) P.Fill({ Middle.X + (Way > 0 ? -8.f + i * 2.f : 6.f - i * 2.f), Middle.Y - 13.f + i * 1.5f }, { 2.5f, 26.f - i * 3.f }, C);
	}
}

const TCHAR* SMenuScreens::PageName() const { return Tabs == 2 && Fingers::Used() ? TEXT("Touch") : Names[Tabs]; }

const FSettingRow* SMenuScreens::RowHere() const
{
	const FString Id = Spots.Current.ToString();
	return Id.StartsWith(TEXT("Row_")) ? FGameSettings::Get().Row(FName(*Id.RightChop(4))) : nullptr;
}

void SMenuScreens::OpenSettings(int32 Tab, FName By)
{
	Sound(TEXT("ui_click"), 3);
	FGameSettings::Get().ReadWindow();
	const EMenu Was = Page;
	Open(EMenu::Settings);
	From = Was;
	Tabs = Tab; SettingsBy = By; RowScroll = 0.f;
	SettingsWere.Reset();
	for (const FSettingPage& One : FGameSettings::Get().Pages()) for (const FSettingRow& R : One.Rows) SettingsWere.Add(R.Key, FGameSettings::Get().Num(R.Key));
	Spots.Focus(NAME_None);
}

void SMenuScreens::TurnSettings(int32 Tab)
{
	Tabs = Tab; RowScroll = 0.f;
	bDragging = false;
	FingerSlider = NAME_None;
	Sliders.Reset(); Arrows.Reset();
	Spots.ForgetButtons();
	Spots.Focus(NAME_None);
	Sound(TEXT("ui_click"), 3);
}

void SMenuScreens::LeaveSettings()
{
	Sound(TEXT("ui_back"), 2);
	Open(From);
	Spots.Focus(SettingsBy);
}

namespace
{
	/** A wrong one of these can leave somebody without a picture, so they wait for "Use this". */
	bool IsRisky(FName Key) { return Key == "res" || Key == "mode"; }
	constexpr int32 Borderless = 1, FullScreen = 0;
}

/** What the settings page says: the player's new choice, even while it isn't used yet. */
int32 SMenuScreens::Wanted(FName Key) const
{
	const int32* New = Draft.Find(Key);
	const int32 V = New ? *New : FGameSettings::Get().Num(Key);
	return Key == "res" ? FGameSettings::Get().DisplaySize(Wanted("mode"), V) : V;
}

void SMenuScreens::Put(const FSettingRow& Row, int32 To)
{
	FGameSettings& S = FGameSettings::Get();
	if (To == Wanted(Row.Key)) return;
	Hop();
	if (!IsRisky(Row.Key)) { S.Set(Row.Key, To, Round->GetWorld()); return; }
	const auto Want = [this, &S](FName Key, int32 V) { if (S.Num(Key) == V) Draft.Remove(Key); else Draft.Add(Key, V); };
	// Borderless is always as big as the screen, so another size only works in full screen.
	if (Row.Key == "res" && Wanted("mode") == Borderless) Want("mode", FullScreen);
	Want(Row.Key, To);
}

/** Everything new at once, and one question about all of it. */
void SMenuScreens::UseDraft()
{
	if (Draft.IsEmpty()) return;
	FGameSettings& S = FGameSettings::Get();
	const auto Word = [this, &S](FName Key) { const FSettingRow* R = S.Row(Key); const int32 V = Wanted(Key); const auto* O = R ? R->Options.FindByPredicate([V](const auto& X) { return X.Key == V; }) : nullptr; return O ? O->Value : FString(); };
	const FString What = Word("mode") + TEXT(", ") + Word("res");
	S.TryPicture(Draft);
	Draft.Reset();
	// Nobody should be stuck with a picture they can't see.
	FAsk Q;
	Q.Title = TEXT("Can you see this?");
	Q.Text = What + TEXT(". If you do nothing, the old picture comes back.");
	Q.Yes = TEXT("Yes, keep it"); Q.No = TEXT("Go back"); Q.YesKind = EPlate::Teal; Q.Seconds = 10;
	Q.OnYes = [this] { FGameSettings::Get().FinishPicture(true, Round->GetWorld()); };
	Q.OnNo = [] { FGameSettings::Get().FinishPicture(false, nullptr); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::OpenList(const FSettingRow& R)
{
	ListOf = R.Key; Before = Spots.Current;
	Spots.ForgetButtons();
	const int32 V = Wanted(R.Key);
	Spots.Focus(OptionId(FMath::Max(R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; }), 0)));
	Sound(TEXT("ui_click"), 3);
}

void SMenuScreens::CloseList() { ListOf = NAME_None; Spots.ForgetButtons(); Spots.Focus(Before); }

void SMenuScreens::Choices(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	const FSettingRow* R = FGameSettings::Get().Row(ListOf);
	if (!R) { ListOf = NAME_None; return; }
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const int32 Many = R->Options.Num(), Columns = Many > 20 ? 3 : Many > 8 ? 2 : 1, Rows = FMath::DivideAndRoundUp(Many, Columns);
	const float Wide = Columns > 1 ? 340.f : 460.f, High = FMath::Min(Fingers::Used() ? 112.f : 78.f, (H - (Fingers::Used() ? 260.f : 300.f)) / Rows);
	const FVector2f Size(FMath::Max(Columns * Wide + 80.f, 560.f), Rows * High + 240.f), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(R->Label, { At.X + Size.X * .5f, At.Y + 32 }, EFont::Sign, 48, Mustard, EAlign::Center);
	const float Left = At.X + (Size.X - Columns * Wide) * .5f;
	const int32 V = Wanted(R->Key);
	for (int32 i = 0; i < Many; ++i)
	{
		const FName Id = OptionId(i);
		const FVector2f C(Left + i / Rows * Wide + 7, At.Y + 112 + i % Rows * High + 5), Box(Wide - 14, High - 10);
		const bool bHere = R->Options[i].Key == V;
		if (On(Id)) P.FocusRing(C, Box, 12, Cream);
		P.Outlined(C, Box, bHere ? Mustard : NavyLight, 12);
		P.Text(R->Options[i].Value, C + FVector2f(Box.X * .5f, Box.Y * .5f - 21), EFont::Black, 32, bHere ? Ink : Cream, EAlign::Center);
		Add(Id, C, Box, [this, R, To = R->Options[i].Key] { CloseList(); Put(*R, To); }, true);
	}
	Button(P, "CloseList", EPlate::Cream, { At.X + Size.X * .5f - 115, At.Y + Size.Y - 100 }, { 230, 68 }, TEXT("Back"), 28, [this] { CloseList(); Sound(TEXT("ui_back"), 2); }, &KeyBack, true, true);
}

void SMenuScreens::Change(const FSettingRow& R, int32 Way)
{
	const int32 V = Wanted(R.Key);
	if (R.IsSlider()) { Put(R, FMath::Clamp(V + Way * R.Step, R.Least, R.Most)); return; }
	const int32 I = R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; });
	Put(R, R.Options[FMath::Clamp(I + Way, 0, R.Options.Num() - 1)].Key);
}

// ---------------------------------------------------------------- buttons

void SMenuScreens::Listen(EAct A, int32 Device)
{
	bListening = true; ListenDevice = Device; ListenFor = A; ListenAt = Now; ListenNote.Reset();
	Before = Spots.Current;
	Sound(TEXT("ui_click"), 3);
}

void SMenuScreens::Heard(const FKey& Raw)
{
	FGameSettings& S = FGameSettings::Get();
	if (Raw == EKeys::Escape || Raw == EKeys::Gamepad_Special_Right || (Raw == EKeys::LeftMouseButton && ListenDevice != FGameSettings::Mouse))
	{
		bListening = false;
		Sound(TEXT("ui_back"), 2);
		return;
	}
	const bool bClear = S.Optional(ListenFor, ListenDevice) && Raw == EKeys::Delete;
	const FKey K = bClear ? FKey() : ControlsPage::Capture(ListenFor, Raw);
	if (!bClear && (S.DeviceOf(K) != ListenDevice || S.IsStick(K))) return;
	EAct Had;
	if (!S.CanBind(ListenFor, ListenDevice, K, Had, ListenNote))
	{
		ListenAt = Now;
		Shake("Listen");
		return;
	}
	bListening = false;
	if (K == S.KeyOf(ListenFor, ListenDevice)) return;
	if (Had == EAct::Count) { S.Bind(ListenFor, ListenDevice, K); Sound(TEXT("ui_click"), 3); return; }
	FAsk Q;
	Q.Title = ControlsPage::Name(K) + TEXT(" is taken");
	Q.Text = ControlsPage::Swap(ListenFor, ListenDevice, Had);
	Q.Yes = S.KeyOf(ListenFor, ListenDevice).IsValid() ? TEXT("Swap") : TEXT("Move");
	Q.No = TEXT("Leave it"); Q.YesKind = EPlate::Teal;
	Q.OnYes = [A = ListenFor, D = ListenDevice, K] { FGameSettings::Get().Bind(A, D, K); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::Buttons(FPainter& P)
{
	ControlsPage::Draw(P, Spots, ButtonGroup, false,
		[this](FName Id, FVector2f At, FVector2f Size, TFunction<void()> Action) { Add(Id, At, Size, MoveTemp(Action), true); },
		[this](EAct A, int32 D) { Listen(A,D); });
}

// ---------------------------------------------------------------- pictures of the devices

void SMenuScreens::PadPicture(const FPainter& P, FVector2f At, float Width, const TCHAR* Lit) const
{
	const FVector2f Size(Width, Width * 722.f / 1040.f);
	P.Image(TEXT("gamepad"), At, Size);
	if (Lit) P.Image(FString(TEXT("gamepad-lit-")) + Lit, At, Size, FLinearColor(1, 1, 1, FGameSettings::Live.bCalm ? 1.f : .7f + .3f * FMath::Cos(Now * 7.0)));
	SettingsDiagram::Symbols(P,At,Width,Lit);
}

void SMenuScreens::Keyboard(const FPainter& P, FVector2f At, const FString& Lit) const
{
	struct FCap { FString Name; float Wide; };
	static TArray<TArray<FCap>> Rows;
	if (Rows.IsEmpty())
	{
		const auto Letters = [](const TCHAR* S) { TArray<FCap> R; for (; *S; ++S) R.Add({ FString::Chr(*S), 50 }); return R; };
		TArray<FCap> R = { { TEXT("Esc"), 60 } }; R.Append(Letters(TEXT("1234567890"))); Rows.Add(R);
		R = { { TEXT("Tab"), 74 } }; R.Append(Letters(TEXT("QWERTYUIOP"))); Rows.Add(R);
		R = { { TEXT("Caps"), 88 } }; R.Append(Letters(TEXT("ASDFGHJKL"))); R.Add({ TEXT("Enter"), 86 }); Rows.Add(R);
		R = { { TEXT("Shift"), 114 } }; R.Append(Letters(TEXT("ZXCVBNM"))); R.Add({ TEXT("Up"), 50 }); Rows.Add(R);
		Rows.Add({ { TEXT("Ctrl"), 70 }, { TEXT("Alt"), 64 }, { TEXT("Space"), 330 }, { TEXT("Left"), 58 }, { TEXT("Down"), 64 }, { TEXT("Right"), 62 } });
	}
	constexpr float K = .87f;
	for (int32 r = 0; r < Rows.Num(); ++r)
	{
		float X = At.X;
		for (const FCap& C : Rows[r])
		{
			const bool bLit = C.Name == Lit;
			P.Outlined({ X, At.Y + r * 58 * K }, { C.Wide * K, 50 * K }, bLit ? Mustard : Navy, 8, 3);
			P.Text(C.Name, { X + C.Wide * K * .5f, At.Y + r * 58 * K + 7 }, EFont::Black, 22, bLit ? Ink : Cream, EAlign::Center);
			X += (C.Wide + 8) * K;
		}
	}
}

/** A small live view of what the selected row does. */
void SMenuScreens::Preview(FPainter& P, const FSettingRow* Row)
{
	const FGameSettings& S = FGameSettings::Get();
	const FVector2f At(W - 774, 132), Box = At + FVector2f(30, 30), Size(684, 386);
	const FString Id = Spots.Current.ToString();
	int32 Act = (int32)EAct::Boost, Device = 0;
	if (Tabs == 2) ControlsPage::PreviewSelection(Id,ButtonGroup,P.bPad,Act,Device);
	const FName Key = Row ? Row->Key : NAME_None;
	const FString Title = Tabs == 2 ? FString(FGameSettings::NameOf((EAct)Act)) : Row ? FString(Row->Label) : FString();
	const FString What = Tabs == 2 ? FString(TEXT("Pick a button, then press the new one. Choose + to add a shortcut.")) : Row ? FString(Row->What) : FString();
	const FString Note = Tabs == 2 ? ControlsPage::Note((EAct)Act,Device) : Key == "dead" ? TEXT("Let go of the left stick to test it.") : Key == "vib" && LegacyPad::NeedsCableForRumble() ? TEXT("Rumble works with the cable.") : TEXT("");
	// There is room for two lines. With more the sign gets longer, so its frame never runs through them.
	const float More = FMath::Max(LineCount(What, 684, Font(EFont::Bold, 31)) - 2, 0) * 31.f * 1.24f;
	P.Plate(EPlate::Navy, At, { 744, (Note.IsEmpty() ? 612.f : 742.f) + More });
	P.Outlined(Box, Size, NavyLight, 12);

	const bool bScene = Tabs == 0 || Tabs == 3;
	if (bScene)
	{
		const float V = S.Num(Key);
		float Zoom = 1.12f; FVector2f Move(0, 0);
		if (Key == "shake" && V > 0 && !FGameSettings::Live.bCalm) { const float A = FMath::Max(1.f - FMath::Frac(Now / .9) * 1.8f, 0.f) * V * .22f; Move = FVector2f(FMath::Sin(Now * 61.0), FMath::Cos(Now * 47.0)) * A; }
		if (Key == "view") Zoom = 1.5f - (V - 70.f) * .0105f;
		if (Key == "level" && V == 0 && !FGameSettings::Live.bCalm) Move.Y = 14.f * FMath::Sin(Now * 1.8);
		// Only the part that fits the frame is drawn, so nothing sticks out.
		static TSharedPtr<FSlateBrush> View;
		if (!View) View = MakeShared<FSlateBrush>(PictureToKeep(TEXT("drive-open")));
		const FVector2f Part(1.f / Zoom, 1.f / Zoom * (386.f / 684.f) * 1.6f), Mid = FVector2f(.5f, .56f) - Move / (Size * Zoom);
		const FVector2f A(FMath::Clamp(Mid.X - Part.X * .5f, 0.f, 1.f - Part.X), FMath::Clamp(Mid.Y - Part.Y * .5f, 0.f, 1.f - FMath::Min(Part.Y, 1.f)));
		View->SetUVRegion(FBox2f(A, A + FVector2f(Part.X, FMath::Min(Part.Y, 1.f))));
		const float Light = Key == "bright" ? FMath::Clamp(V / 100.f, .3f, 1.f) : 1.f;
		FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(Box)), View.Get(), ESlateDrawEffect::None, FLinearColor(Light, Light, Light));
		if (Key == "bright" && V > 100) P.Fill(Box, Size, FLinearColor(1, 1, 1, (V - 100) / 180.f));
		const float K = Key == "hud" ? V / 100.f : 1.f;
		if (Key == "signs" && V == 0) P.Piece(TEXT("life-ring-6"), Box + FVector2f(12, 386 - 12 - 54), { 54, 54 });
		else if (Key != "ctr" && Key != "count")
		{
			P.Plate(EPlate::Red, Box + FVector2f(16, 16), FVector2f(118, 48) * K); P.Text(TEXT("WAVE 4"), Box + FVector2f(16 + 59 * K, 16 + 11 * K), EFont::Sign, 19 * K, Cream, EAlign::Center);
			P.Bar(Box + FVector2f(342 - 90 * K, 22), FVector2f(180, 26) * K, .84f, Water, 7);
			P.Piece(TEXT("minimap-base"), Box + FVector2f(684 - 16 - 118 * K, 16), FVector2f(118, 98) * K);
			P.Piece(TEXT("life-ring-6"), Box + FVector2f(16, 386 - 16 - 82 * K), FVector2f(82, 82) * K);
		}
		if (Key == "danger" || Key == "calm")
		{
			FLinearColor C = FGameSettings::Live.Danger;
			C.A = FGameSettings::Live.bCalm ? .8f : .55f + .4f * FMath::Sin(Now * 7.0);
			P.Fill(Box, { 684, 14 }, C); P.Fill(Box + FVector2f(0, 372), { 684, 14 }, C); P.Fill(Box, { 14, 386 }, C); P.Fill(Box + FVector2f(670, 0), { 14, 386 }, C);
		}
		if (Key == "count") P.Text(V ? TEXT("2") : TEXT("GO!"), Box + FVector2f(342, 90), EFont::Sign, V ? 130 : 90, Mustard, EAlign::Center, 8, 4);
		if (Key == "ctr" && V) P.Text(TEXT("60"), Box + FVector2f(342, 326), EFont::Black, 40, Cream, EAlign::Center, 4);
	}
	else if (Tabs == 2)
	{
		const FKey K = S.KeyOf((EAct)Act, Device);
		if (Device == FGameSettings::Mouse) ControlsPage::MousePicture(P, Box + FVector2f(342,193), K);
		else if (Device == FGameSettings::Keyboard) Keyboard(P, Box + FVector2f(24, 66), FGameSettings::Label(K));
		else
		{
			const FString Lit = SettingsDiagram::Button((EAct)Act);
			PadPicture(P, Box + FVector2f(92, 20), 500, K.IsValid() ? *Lit : nullptr);
		}
	}
	else if (Tabs == 1)
	{
		if (Key == "dead")
		{
			const FVector2f C = Box + FVector2f(342, 193);
			P.Circle(C, 158, Navy, 5); P.Circle(C, 158.f * S.Num("dead") / 100.f, FLinearColor(Red.R, Red.G, Red.B, .8f));
			const FVector2f Stick(Owner->GetInputAnalogKeyState(S.RightSteer() ? EKeys::Gamepad_RightX : EKeys::Gamepad_LeftX), -Owner->GetInputAnalogKeyState(S.RightSteer() ? EKeys::Gamepad_RightY : EKeys::Gamepad_LeftY));
			P.Circle(C + Stick * 158.f, 7, Mustard, 3, Ink);
		}
		else if (Key == "sym")
		{
			const FKeyName K[] = { { TEXT("A"), TEXT("A") }, { TEXT("B"), TEXT("B") }, { TEXT("X"), TEXT("X") }, { TEXT("Y"), TEXT("Y") } };
			FPainter Q = P; Q.bPad = true;
			for (int32 i = 0; i < 4; ++i) Q.Key(K[i], Box + FVector2f(92 + i * 134, 148), 2.1f);
			P.Layer = Q.Layer;
		}
		else
		{
			const float V = Key == "vib" && !FGameSettings::Live.bCalm ? S.Num("vib") * .07f : 0.f;
			const FString Lit = SettingsDiagram::Driving(Key);
			PadPicture(P, Box + FVector2f(92 + V * FMath::Sin(Now * 70.0), 20 + V * .5f * FMath::Cos(Now * 63.0)), 500, Lit.IsEmpty() ? nullptr : *Lit);
		}
	}
	else
	{
		const float Loud = Row && Row->IsSlider() ? S.Num("all") / 100.f * (Key == "all" ? 1.f : S.Num(Key) / 100.f) : 1.f;
		static const float Tall[] = { 60, 95, 75, 100, 55, 85, 70, 90, 50 };
		for (int32 i = 0; i < 9; ++i)
		{
			const float Hh = FMath::Max(Tall[i] * 2.6f * Loud * (FGameSettings::Live.bCalm ? .8f : .65f + .35f * FMath::Sin(Now * 5.0 + i * 1.7)), 8.f);
			P.Outlined(Box + FVector2f(86 + i * 58, 330 - Hh), { 44, Hh }, i % 2 ? Mustard : Water, 8);
		}
	}
	P.Text(Title, At + FVector2f(30, 438), EFont::Sign, 40, Mustard);
	P.Wrapped(What, At + FVector2f(30, 500), 684, EFont::Bold, 31, Cream, 1.24f);
	if (!Note.IsEmpty())
	{
		P.Fill(At + FVector2f(30, 604 + More), { 684, 108 }, Ink, 12);
		P.Image(TEXT("duck"), At + FVector2f(48, 628 + More), { 64, 60 });
		P.Wrapped(Note, At + FVector2f(130, 616 + More), 566, EFont::Bold, 27, Cream, 1.15f);
	}
}

// ---------------------------------------------------------------- the page on a phone

/** One wide list with everything a finger needs: the words on the left, a long slider or one big button on the right. */
void SMenuScreens::PhoneSettings(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	const int32 PageAtTab = Tabs == 2 ? 4 : Tabs > 2 ? Tabs - 1 : Tabs; // where the PC has its keys and buttons, a phone has the page for fingers
	const bool bPicture = Tabs == 3 && FPhoneHeat::On();
	if (From == EMenu::Title) Backdrop(P, TEXT("title"), true, .45f);
	else if (!bPicture) P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .72f));
	Sliders.Reset(); Arrows.Reset(); SliderBottom = 1e9f;
	constexpr float Top = 124.f, Step = 118.f;
	if (bPicture) PhonePicturePage(P);
	else
	{
	TArray<const FSettingRow*> Rows;
	for (const FSettingRow& R : S.Pages()[PageAtTab].Rows) if (!FGameSettings::HiddenOnPhone(R.Key)) Rows.Add(&R);
	const bool bMoves = Tabs == 2 && Owner.IsValid() && Owner->Thumbs();
	RowScroll = FMath::Clamp(RowScroll, 0.f, FMath::Max((Rows.Num() + (Tabs == 2 ? 2 : 1)) * Step - (H - Top), 0.f));
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		const FSettingRow& R = *Rows[i];
		const FVector2f A(14, Top + i * Step - RowScroll), Row(W - 28, Step - 10);
		if (A.Y + Row.Y < Top || A.Y > H + 40.f) continue;
		const FName Id = RowId(R.Key);
		P.Fill(A, Row, Navy, 14);
		if (On(Id)) P.FocusRing(A, Row, 14);
		const FString Heat = R.Key == "heat" ? FPhoneHeat::Words() : FString();
		const TCHAR* What = R.Key == "heat" ? *Heat : R.Key == "signs" ? TEXT("Few: your health, and the rest only when it changes.") : R.Key == "cam" ? TEXT("Free look: a finger turns the view. Steering never changes.") : R.Key == "camflip" ? TEXT("Flipped: moving the finger up looks down.") : R.What;
		const float Right = 640.f, X = A.X + Row.X - Right - 20.f;
		P.Text(R.Label, A + FVector2f(26, 10), EFont::ExtraBold, 36, Cream);
		{
			const float Room = X - A.X - 56.f;
			float Px = 27.f;
			if (LineCount(What, Room, Font(EFont::Bold, Px)) > 1) Px = 23.f;
			while (Px > 18.f && LineCount(What, Room, Font(EFont::Bold, Px)) > 2) Px -= 1.f;
			P.Wrapped(What, A + FVector2f(26, LineCount(What, Room, Font(EFont::Bold, Px)) > 1 ? 51 : 58), Room, EFont::Bold, Px, Hex(0xC9D2D6), 1.02f);
		}
		const int32 V = Wanted(R.Key);
		if (R.IsSlider())
		{
			const FVector2f B(X, A.Y + 32), BS(Right - 130, 44);
			P.Bar(B, BS, float(V - R.Least) / (R.Most - R.Least), Water, 12, true);
			P.Circle({ B.X + BS.X * float(V - R.Least) / (R.Most - R.Least), B.Y + 22 }, 32, Mustard, 5, Ink);
			P.Text(FString::FromInt(V) + R.Unit, { X + Right, A.Y + 32 }, EFont::Black, 38, Cream, EAlign::Right);
			if (!bUnder) Sliders.Add({ &R, B, BS });
			Add(Id, A, Row, [] {}, true);
			continue;
		}
		const int32 I = R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; });
		P.Outlined({ X, A.Y + 12 }, { Right, Row.Y - 24 }, R.Options.Num() == 2 && I == 1 ? Teal : NavyLight, 14);
		P.Text(R.Options.IsValidIndex(I) ? R.Options[I].Value : FString(), { X + Right * .5f, A.Y + 29 }, EFont::Black, 38, Cream, EAlign::Center);
		Add(Id, A, Row, [this, &R]
		{
			if (R.Options.Num() > 2) { OpenList(R); return; }
			const int32 Now2 = Wanted(R.Key), At = R.Options.IndexOfByPredicate([Now2](const auto& O) { return O.Key == Now2; });
			Put(R, R.Options[(At + 1) % R.Options.Num()].Key);
		}, true);
	}
	const float ResetY = Top + Rows.Num() * Step - RowScroll;
	if (ResetY < H + 40.f) Button(P, "Reset", EPlate::Cream, { 14, ResetY }, { 420, Step - 16 }, TEXT("Reset this page"), 32, [this]
	{
		FAsk Q;
		Q.Title = FString::Printf(TEXT("Reset “%s”?"), PageName());
		Q.Text = TEXT("Everything on this page goes back to how it came. The other pages stay.");
		Q.Yes = TEXT("Reset"); Q.No = TEXT("Leave it");
		Q.OnYes = [this]
		{
			FGameSettings& Options = FGameSettings::Get();
			for (const FSettingRow& R : Options.Pages()[Tabs == 2 ? 4 : Tabs > 2 ? Tabs - 1 : Tabs].Rows) if (Tabs == 2 || !FGameSettings::HiddenOnPhone(R.Key)) Options.Set(R.Key, R.Default, Round->GetWorld());
		};
		Ask(MoveTemp(Q));
	}, nullptr, true);

	if (bMoves && ResetY < H + 40.f) Button(P, "MoveButtons", EPlate::Mustard, { 454, ResetY }, { W - 468, Step - 16 }, TEXT("Move the buttons"), 36, [this] { Owner->Thumbs()->Arrange(true); }, nullptr, true);
	if (Tabs == 2 && ResetY + Step < H + 40.f)
	{
		static double AgainAt = -100.;
		Button(P, "HintsAgain", EPlate::Navy, { 14, ResetY + Step }, { W - 28, Step - 16 }, Now - AgainAt < 4. ? TEXT("They're coming back!") : TEXT("Show the hints again"), 34, [this] { STouchControls::TellAgain(); AgainAt = Now; Sound(TEXT("ui_click"), 3); }, nullptr, true);
	}
	if (const float Most = FMath::Max((Rows.Num() + (Tabs == 2 ? 2 : 1)) * Step - (H - Top), 0.f); RowScroll < Most - 20.f) PhoneMore(P, "MoreDown", { W * .5f - 110, H - 82 }, { 220, 74 }, 1, RowScroll, Step * 4.f, { -SheetRim.Left, W + SheetRim.Left + SheetRim.Right });
	}
	// The strip with the pages lies over the rows, also for the finger.
	P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, Top - 8 + SheetRim.Top }, Ink);
	Add("Strip", { -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, Top - 8 + SheetRim.Top }, [] {}, true);
	Button(P, "Leave", EPlate::Cream, { 14, 10 }, { 220, 96 }, TEXT("Back"), 34, [this] { LeaveSettings(); }, nullptr, true);
	const float Wide = (W - 262.f) / 5.f;
	for (int32 i = 0, n = 0; i < 5; ++i)
	{
		Button(P, FName(*FString::Printf(TEXT("Page%d"), i)), i == Tabs ? EPlate::Mustard : EPlate::Navy, { 248 + n++ * Wide, 10 }, { Wide - 14, 96 }, i == 2 ? TEXT("Touch") : Names[i], 34, [this, i] { TurnSettings(i); }, nullptr, true);
	}
}

void SMenuScreens::PhonePicturePage(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	constexpr float Top = 124.f, Step = 126.f, Presets = 206.f;
	const bool bBeside = ShowsPicture(); // the game stands still behind it, and every change shows there at once
	const float PW = bBeside ? FMath::Min(W * .62f, 1000.f) : W - 28.f, X0 = bBeside ? 8.f : 14.f;
	TArray<const FSettingRow*> Rows;
	for (const FSettingRow& R : S.Pages()[2].Rows) if (R.Key != "heat" && !FGameSettings::HiddenOnPhone(R.Key)) Rows.Add(&R);
	constexpr float PaceMore = 40.f; // the line about frames per second has the most to say
	const float All = Presets + Rows.Num() * Step + PaceMore + 112.f, Most = FMath::Max(All - (H - Top), 0.f);
	RowScroll = FMath::Clamp(RowScroll, 0.f, Most);
	if (bBeside)
	{
		P.Fill({ -SheetRim.Left, Top - 8.f }, { SheetRim.Left + X0 + PW + 12.f, H - Top + 8.f + SheetRim.Bottom }, Hex(0x0E1B28, .9f));
		P.Text(TEXT("This is your picture now"), { (X0 + PW + 12.f + W) * .5f, H - 54.f }, EFont::ExtraBold, 29, Cream, EAlign::Center, 5);
	}
	const auto Small = [&P](const FString& Words, FVector2f At, float Room, float Px, int32 Lines, const FLinearColor& C)
	{
		while (Px > 18.f && LineCount(Words, Room, Font(EFont::Bold, Px)) > Lines) Px -= 1.f;
		P.Wrapped(Words, At, Room, EFont::Bold, Px, C, 1.06f);
	};
	// All choices of one line, side by side. One tap picks.
	const auto Choices = [&](const FSettingRow& R, FVector2f At, FVector2f Size, float Px)
	{
		TArray<const TPair<int32, FString>*> Can;
		for (const auto& O : R.Options) if (R.Key != "pace" || O.Key != 3 || FPhoneHeat::MostFrames() >= 120) Can.Add(&O);
		const int32 Is = Wanted(R.Key);
		const float Cell = Size.X / FMath::Max(Can.Num(), 1);
		for (int32 i = 0; i < Can.Num(); ++i)
		{
			const FVector2f A = At + FVector2f(i * Cell, 0), Box(Cell - 8.f, Size.Y);
			const bool bIs = Can[i]->Key == Is;
			const FName Id(*FString::Printf(TEXT("Seg_%s_%d"), *R.Key.ToString(), Can[i]->Key));
			if (On(Id)) P.FocusRing(A, Box, 12);
			P.Outlined(A, Box, bIs ? Mustard : NavyLight, 12, 3);
			const float K = FMath::Min(1.f, (Box.X - 14.f) / FMath::Max(Measure(Can[i]->Value, Font(EFont::Black, Px)).X, 1.f));
			P.Text(Can[i]->Value, A + FVector2f(Box.X * .5f, Box.Y * .5f - Px * K * .68f), EFont::Black, Px * K, bIs ? Ink : Cream, EAlign::Center);
			Add(Id, A, Box, [this, &R, To = Can[i]->Key] { Put(R, To); }, true);
		}
	};

	// ---- the presets
	float Y = Top - RowScroll;
	if (const FSettingRow* Heat = S.Row("heat"); Heat && Y + Presets > Top)
	{
		static const TCHAR* const Means[] = { TEXT("The simplest picture. The phone stays cool and the battery lasts longest."), TEXT("A good picture that a phone can keep up for a long time."), TEXT("As rich as your phone can show it. How smooth it moves is the line below."), TEXT("Your own mix from the lines below.") };
		Choices(*Heat, { X0, Y + 4.f }, { PW + 8.f, 92.f }, 34);
		Small(Means[FMath::Clamp(Wanted("heat"), 0, 3)], { X0 + 10.f, Y + 106.f }, PW - 20.f, 27, 1, Cream);
		Small(FPhoneHeat::Words(), { X0 + 10.f, Y + 142.f }, PW - 20.f, 25, 2, Mustard);
	}
	Y += Presets;

	for (const FSettingRow* One : Rows)
	{
		const FSettingRow& R = *One;
		const float Extra = R.Key == "pace" ? PaceMore : 0.f;
		const FVector2f A(X0, Y), Row(PW, Step - 10.f + Extra);
		Y += Step + Extra;
		if (A.Y + Row.Y < Top || A.Y > H + 40.f) continue;
		P.Fill(A, Row, Navy, 14);
		const float Words = Row.X * .40f - 30.f, X = A.X + Row.X * .40f, Right = Row.X * .60f - 12.f;
		const float K = FMath::Min(1.f, Words / FMath::Max(Measure(R.Label, Font(EFont::ExtraBold, 33)).X, 1.f));
		P.Text(R.Label, A + FVector2f(20, 8), EFont::ExtraBold, 33 * K, Cream);
		FString What = R.What;
		if (R.Key == "pace")
		{
			const int32 Is = Wanted("pace");
			if (Is == 3 && FPhoneScreen::Failed()) What = FString::Printf(TEXT("No 120: %s. So you get 60, and it tries again by itself."), FPhoneScreen::Why());
			else What = (Is == 3 ? (FPhoneHeat::bBetween120 ? TEXT("Extra smooth. Needs a bit more battery than 60. ") : TEXT("Smoothest in races. In big waves it can drop, and your phone gets warm faster. ")) : Is == 1 ? TEXT("Always smooth, even when warm. ") : Is == 2 ? TEXT("Saves the most battery. ") : TEXT("Less when the phone gets warm. ")) + FString(TEXT("Now: ")) + FPhoneHeat::Why() + TEXT(".");
		}
		// What the chosen step costs, measured on the Mac on 1 January 2027: of about 3.8 W for the whole phone, Full sharpness takes up to 1 W more than Medium, High 0.3 W, and the farthest two things 0.1 W.
		if (FGameSettings::IsPhonePicture(R.Key) && R.Key != "pic_crowd")
		{
			const int32 Step2 = Wanted(R.Key);
			const TCHAR* Costs = R.Key == "pic_sharp" ? (Step2 >= 3 ? TEXT(" Costs a lot of battery.") : Step2 == 2 ? TEXT(" Costs some battery.") : Step2 == 1 ? TEXT("") : TEXT(" Saves battery."))
				: (R.Key == "pic_far" && Step2 >= 3) || (R.Key == "pic_shadows" && Step2 >= 2) ? TEXT(" Costs a little battery.")
				: R.Key == "pic_far" || R.Key == "pic_shadows" ? TEXT("") : TEXT(" Costs no battery.");
			What += Costs;
		}
		Small(What, A + FVector2f(20, 51), Words, 24, Extra > 0.f ? 4 : 2, Hex(0xC9D2D6));
		const int32 V = Wanted(R.Key);
		if (!R.IsSlider()) { Choices(R, { X, A.Y + 14.f }, { Right + 8.f, Row.Y - 28.f }, 31); continue; }
		const FVector2f B(X + 20.f, A.Y + 36), BS(Right - 150, 44);
		const float Share = float(V - R.Least) / (R.Most - R.Least);
		P.Bar(B, BS, Share, Water, 12, true);
		P.Circle({ B.X + BS.X * Share, B.Y + 22 }, 32, Mustard, 5, Ink);
		P.Text(FString::FromInt(V) + R.Unit, { X + Right, A.Y + 36 }, EFont::Black, 34, Cream, EAlign::Right);
		if (!bUnder) Sliders.Add({ &R, B, BS });
		Add(RowId(R.Key), A, Row, [] {}, true);
	}

	// ---- back
	if (Y < H + 40.f)
	{
		bool bNew = false;
		for (const FSettingRow& R : S.Pages()[2].Rows) if (!FGameSettings::HiddenOnPhone(R.Key)) if (const int32* Was = SettingsWere.Find(R.Key)) bNew |= *Was != S.Num(R.Key);
		const float Half = (PW - 12.f) * .5f;
		Button(P, "Undo", bNew ? EPlate::Mustard : EPlate::Off, { X0, Y }, { Half, 96 }, TEXT("Back to how it was"), 31, [this, bNew]
		{
			if (!bNew) return;
			FGameSettings& Options = FGameSettings::Get();
			// The preset comes last: every single line before it makes the picture the player's own.
			for (const FSettingRow& R : Options.Pages()[2].Rows) if (const int32* Was = SettingsWere.Find(R.Key); Was && R.Key != "heat" && !FGameSettings::HiddenOnPhone(R.Key)) Options.Set(R.Key, *Was, Round->GetWorld(), false);
			if (const int32* Was = SettingsWere.Find("heat")) Options.Set("heat", *Was, Round->GetWorld(), false);
			Options.Keep();
			Sound(TEXT("ui_back"), 2);
		}, nullptr, true);
		Button(P, "Reset", EPlate::Cream, { X0 + Half + 12.f, Y }, { Half, 96 }, TEXT("As the game came"), 31, [this]
		{
			FGameSettings& Options = FGameSettings::Get();
			for (const FSettingRow& R : Options.Pages()[2].Rows) if (R.Key != "heat" && !FGameSettings::HiddenOnPhone(R.Key)) Options.Set(R.Key, R.Default, Round->GetWorld(), false);
			if (const FSettingRow* Heat = Options.Row("heat")) Options.Set("heat", Heat->Default, Round->GetWorld(), false);
			Options.Keep();
			Sound(TEXT("ui_back"), 2);
		}, nullptr, true);
	}
	if (RowScroll < Most - 20.f) PhoneMore(P, "MoreDown", { X0 + PW * .5f - 110, H - 82 }, { 220, 74 }, 1, RowScroll, Step * 4.f, bBeside ? FVector2f(-SheetRim.Left, SheetRim.Left + X0 + PW + 12.f) : FVector2f(-SheetRim.Left, W + SheetRim.Left + SheetRim.Right));
}

// ---------------------------------------------------------------- the page

void SMenuScreens::Settings(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	const FKeyName KeyLeft = FGameSettings::Get().Hint(EAct::Previous);
	const FKeyName KeyRight = FGameSettings::Get().Hint(EAct::Next);
	const FKeyName KeyReset = FGameSettings::Get().Hint(EAct::ResetPage);
	FGameSettings& S = FGameSettings::Get();
	if (From == EMenu::Title) Backdrop(P, TEXT("title"), true, .45f);
	else P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));

	const FVector2f L(96, 132), Size(1020, H - 166);
	P.Plate(EPlate::Navy, L, Size);
	Sliders.Reset(); Arrows.Reset(); SliderBottom = 1e9f;
	const FSettingRow* Here = ListOf.IsNone() ? RowHere() : S.Row(ListOf);
	if (Tabs == 2) Buttons(P);
	else
	{
		const FSettingPage& Rows = S.Pages()[Tabs > 2 ? Tabs - 1 : Tabs];
		if (!Here || !Rows.Rows.ContainsByPredicate([&](const FSettingRow& R) { return &R == Here; })) Here = &Rows.Rows[0];
		for (int32 k = 0, i = -1; k < Rows.Rows.Num(); ++k)
		{
			const FSettingRow& R = Rows.Rows[k];
			if (FGameSettings::IsPhonePicture(R.Key)) continue; // with a gamepad on a phone: the presets are here, the single things on the page for fingers
			++i;
			const FName Id = RowId(R.Key);
			const FVector2f A = L + FVector2f(28, 32 + i * 78), Row(964, 72);
			const bool bOn = On(Id);
			if (bOn) { P.Outlined(A, Row, Mustard, 12); P.Image(TEXT("duck"), A + FVector2f(-94, -1), { 74, 69 }); }
			else if (i % 2 == 0) P.Fill(A, Row, Hex(0x0E1B28, .34f), 12);
			// Mustard: chosen, but not used yet
			const FLinearColor C = bOn ? Ink : Draft.Contains(R.Key) ? Mustard : Cream;
			P.Text(R.Label, A + FVector2f(26, 17), EFont::Bold, 31, C);
			const float X = A.X + 480;
			const int32 V = Wanted(R.Key), I = R.IsSlider() ? 0 : R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; });
			const bool bLeast = R.IsSlider() ? V <= R.Least : I <= 0, bMost = R.IsSlider() ? V >= R.Most : I >= R.Options.Num() - 1;
			for (const int32 Way : { -1, 1 })
			{
				if (Way < 0 ? bLeast : bMost) continue;
				const FVector2f B(Way < 0 ? X : X + 424, A.Y + 10);
				if (bOn) P.Fill(B, { 46, 52 }, Ink, 9);
				Arrow(P, B + FVector2f(23, 26), Way, Cream);
				if (!bUnder) Arrows.Add({ &R, Way, B, { 46, 52 } });
			}
			if (R.IsSlider())
			{
				const FVector2f B(X + 58, A.Y + 19), BS(250, 34);
				P.Bar(B, BS, float(V - R.Least) / (R.Most - R.Least), Water, 9, true);
				P.Text(FString::FromInt(V) + R.Unit, { X + 412, A.Y + 15 }, EFont::Black, 32, C, EAlign::Right);
				if (!bUnder) Sliders.Add({ &R, B, BS });
			}
			else P.Text(R.Options.IsValidIndex(I) ? R.Options[I].Value : FString(), { X + 235, A.Y + 15 }, EFont::Black, 32, C, EAlign::Center);
			Add(Id, A, Row, [this, &R]
			{
				// More than two choices come as a list, so everything is one click away. Two just swap.
				if (R.IsSlider()) return;
				if (R.Options.Num() > 2) { OpenList(R); return; }
				const int32 Now2 = Wanted(R.Key), At = R.Options.IndexOfByPredicate([Now2](const auto& O) { return O.Key == Now2; });
				Put(R, R.Options[(At + 1) % R.Options.Num()].Key);
			}, true);
		}
	}
	Button(P, "Reset", EPlate::Cream, { L.X + 28, L.Y + Size.Y - 90 }, { 358, 64 }, Tabs == 2 ? TEXT("Reset all buttons") : TEXT("Reset this page"), 26, [this]
	{
		if (Tabs == 2) { FGameSettings::Get().Reset(PageName(), Round->GetWorld()); return; }
		FAsk Q;
		Q.Title = FString::Printf(TEXT("Reset “%s”?"), PageName());
		Q.Text = TEXT("Everything on this page goes back to how it came. The other pages stay.");
		Q.Yes = TEXT("Reset"); Q.No = TEXT("Leave it");
		Q.OnYes = [this]
		{
			FGameSettings& Options = FGameSettings::Get();
			if (Tabs == 3)
			{
				Draft.Reset();
				for (const FSettingRow& R : Options.Pages()[2].Rows) if (Options.Num(R.Key) != R.Default) Draft.Add(R.Key, R.Default);
				if (Draft.Contains("mode") || Draft.Contains("res")) { UseDraft(); return; }
				Draft.Reset();
			}
			Options.Reset(PageName(), Round->GetWorld());
		};
		Ask(MoveTemp(Q));
	}, &KeyReset, true, true);
	if (Draft.IsEmpty()) P.Text(S.bUnsaved ? TEXT("Not saved yet") : TEXT("Saved right away"), { L.X + Size.X - 34, L.Y + Size.Y - 78 }, EFont::ExtraBold, 27, Hex(0xE4D09B), EAlign::Right);
	else
	{
		P.Text(TEXT("Not used yet"), { L.X + Size.X - 334, L.Y + Size.Y - 78 }, EFont::ExtraBold, 27, Mustard, EAlign::Right);
		Button(P, "Use", EPlate::Teal, { L.X + Size.X - 312, L.Y + Size.Y - 94 }, { 284, 72 }, TEXT("Use this"), 32, [this] { UseDraft(); }, nullptr, true);
	}
	Preview(P, Here);
	if (Tabs == 2) ControlsPage::StyleButton(P, Spots, W,
		[this](FName Id, FVector2f At, FVector2f Box, TFunction<void()> Action) { Add(Id, At, Box, MoveTemp(Action), true); },
		[this] { FGameSettings& Options = FGameSettings::Get(); Options.Set("sym", (Options.Num("sym") + 1) % Options.Row("sym")->Options.Num(), Round->GetWorld()); });

	float X = 30;
	X += P.Key(KeyLeft, { X, 42 }) + 14;
	for (int32 i = 0; i < 5; ++i)
	{
		const float Wide = Measure(Names[i], Font(EFont::Sign, 29)).X + 52;
		const FName Id(*FString::Printf(TEXT("Page%d"), i));
		if (On(Id)) P.FocusRing({ X, 26 }, { Wide, 74 });
		P.Plate(i == Tabs ? EPlate::Mustard : EPlate::Navy, { X, 26 }, { Wide, 74 });
		P.Text(Names[i], { X + 26, 43 }, EFont::Sign, 29, i == Tabs ? Ink : Cream);
		Add(Id, { X, 26 }, { Wide, 74 }, [this, i] { TurnSettings(i); }, true);
		X += Wide + 14;
	}
	P.Key(KeyRight, { X, 42 });
	Button(P, "Leave", EPlate::Cream, { W - 244, 28 }, { 214, 70 }, TEXT("Back"), 28, [this] { LeaveSettings(); }, &KeyBack, true, true);

	if (bListening)
	{
		P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
		const FVector2f A((W - 920) * .5f + ShakeOf("Listen"), (H - 620) * .5f);
		P.Plate(EPlate::Rivets, A, { 920, 620 });
		if (ListenDevice == FGameSettings::Mouse) ControlsPage::MousePicture(P, A + FVector2f(460,168), FKey());
		else if (ListenDevice == FGameSettings::Pad) PadPicture(P, A + FVector2f(260, 30), 400, nullptr);
		else Keyboard(P, A + FVector2f(142, 60), FString());
		ControlsPage::Listening(P, A, ListenFor, ListenDevice, ListenNote, Now - ListenAt);
	}
}
