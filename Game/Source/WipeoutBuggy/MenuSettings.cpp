// The settings screen, for the title and the pause menu. See MenuScreens.h, and GameSettings.h for the rows.
#include "MenuScreens.h"
#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "RoundController.h"
#include "RoundGame.h"

using namespace Sign;

namespace
{
	const FKeyName KeyBack{ TEXT("Esc"), TEXT("B") }, KeyLeft{ TEXT("Q"), TEXT("LB") }, KeyRight{ TEXT("E"), TEXT("RB") }, KeyReset{ TEXT("R"), TEXT("X") };
	const TCHAR* Names[] = { TEXT("Comfort"), TEXT("Driving"), TEXT("Buttons"), TEXT("Picture"), TEXT("Sound") };
	FName RowId(FName Key) { return FName(*(TEXT("Row_") + Key.ToString())); }
	FName OptionId(int32 i) { return FName(*FString::Printf(TEXT("Opt_%d"), i)); }
	FName KeyId(int32 Act, int32 Pad) { return FName(*FString::Printf(TEXT("Key_%d_%d"), Act, Pad)); }
	void Arrow(const FPainter& P, FVector2f Middle, int32 Way, const FLinearColor& C)
	{
		// Three lines that get shorter: a small triangle.
		for (int32 i = 0; i < 9; ++i) P.Fill({ Middle.X + (Way > 0 ? -8.f + i * 2.f : 6.f - i * 2.f), Middle.Y - 13.f + i * 1.5f }, { 2.5f, 26.f - i * 3.f }, C);
	}
}

const TCHAR* SMenuScreens::PageName() const { return Names[Tabs]; }

const FSettingRow* SMenuScreens::RowHere() const
{
	const FString Id = Spots.Current.ToString();
	return Id.StartsWith(TEXT("Row_")) ? FGameSettings::Get().Row(FName(*Id.RightChop(4))) : nullptr;
}

void SMenuScreens::OpenSettings(int32 Tab, FName By)
{
	Sound(TEXT("ui_click"), 3);
	const EMenu Was = Page;
	Open(EMenu::Settings);
	From = Was;
	Tabs = Tab; SettingsBy = By;
	Spots.Focus(NAME_None);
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
	int32 ScreenSize() { const UGameUserSettings* G = GEngine ? GEngine->GetGameUserSettings() : nullptr; const FIntPoint S = G ? G->GetDesktopResolution() : FIntPoint(1920, 1080); return S.X * 10000 + S.Y; }
}

/** What the settings page says: the player's new choice, even while it isn't used yet. */
int32 SMenuScreens::Wanted(FName Key) const
{
	const int32* New = Draft.Find(Key);
	const int32 V = New ? *New : FGameSettings::Get().Num(Key);
	if (Key != "res" || Wanted("mode") != Borderless) return V;
	const FSettingRow* R = FGameSettings::Get().Row(Key);
	const int32 Own = ScreenSize();
	return R && R->Options.ContainsByPredicate([Own](const auto& O) { return O.Key == Own; }) ? Own : V;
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
	TMap<FName, int32> Was;
	for (const auto& D : Draft) Was.Add(D.Key, S.Num(D.Key));
	const auto Word = [this, &S](FName Key) { const FSettingRow* R = S.Row(Key); const int32 V = Wanted(Key); const auto* O = R ? R->Options.FindByPredicate([V](const auto& X) { return X.Key == V; }) : nullptr; return O ? O->Value : FString(); };
	const FString What = Word("mode") + TEXT(", ") + Word("res");
	S.SetAll(Draft, Round->GetWorld(), false); // a picture nobody can see mustn't be there again after a restart
	Draft.Reset();
	// Nobody should be stuck with a picture they can't see.
	FAsk Q;
	Q.Title = TEXT("Can you see this?");
	Q.Text = What + TEXT(". If you do nothing, the old picture comes back.");
	Q.Yes = TEXT("Yes, keep it"); Q.No = TEXT("Go back"); Q.YesKind = EPlate::Teal; Q.Seconds = 10;
	Q.OnYes = [] { FGameSettings::Get().Keep(); };
	Q.OnNo = [this, Was] { FGameSettings::Get().SetAll(Was, Round->GetWorld(), true); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::OpenList(const FSettingRow& R)
{
	ListOf = R.Key; Before = Spots.Current;
	const int32 V = Wanted(R.Key);
	Spots.Focus(OptionId(FMath::Max(R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; }), 0)));
	Sound(TEXT("ui_click"), 3);
}

void SMenuScreens::CloseList() { ListOf = NAME_None; Spots.Focus(Before); }

void SMenuScreens::Choices(FPainter& P)
{
	const FSettingRow* R = FGameSettings::Get().Row(ListOf);
	if (!R) { ListOf = NAME_None; return; }
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const int32 Many = R->Options.Num(), Columns = Many > 20 ? 3 : Many > 8 ? 2 : 1, Rows = FMath::DivideAndRoundUp(Many, Columns);
	const float Wide = Columns > 1 ? 340.f : 460.f, High = FMath::Min(78.f, (H - 300.f) / Rows);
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

void SMenuScreens::Listen(EAct A, bool bPad)
{
	bListening = true; bListenPad = bPad; ListenFor = A; ListenAt = Now; ListenNote.Reset();
	Before = Spots.Current;
	Sound(TEXT("ui_click"), 3);
}

void SMenuScreens::Heard(const FKey& K)
{
	FGameSettings& S = FGameSettings::Get();
	if (K == EKeys::Escape) { bListening = false; Sound(TEXT("ui_back"), 2); return; }
	// The other device, the mouse and the sticks don't count.
	if (K.IsGamepadKey() != bListenPad || K.IsMouseButton() || K.IsAxis1D() || K.IsAxis2D() || FGameSettings::IsStick(K) || K == EKeys::F1 || K == EKeys::F2 || K == EKeys::F3) return;
	const EAct Had = S.Holder(K, bListenPad);
	if (Had == ListenFor) { bListening = false; return; }
	if (Had != EAct::Count && FGameSettings::IsFixed(Had, bListenPad))
	{
		ListenNote = FString::Printf(TEXT("%s always does “%s”. Press something else."), *FGameSettings::Label(K), *FString(FGameSettings::NameOf(Had)).ToLower());
		ListenAt = Now;
		Shake("Listen");
		return;
	}
	// In a race some buttons have a job of their own. Nothing that works there may take one, and nothing may get one by swapping either.
	const FGameSettings::FRaceButton* Race = FGameSettings::InRace(ListenFor) ? FGameSettings::RaceButton(K) : nullptr;
	const FGameSettings::FRaceButton* Back = Had != EAct::Count && FGameSettings::InRace(Had) ? FGameSettings::RaceButton(S.KeyOf(ListenFor, bListenPad)) : nullptr;
	if (Race || Back)
	{
		ListenNote = Race ? FString::Printf(TEXT("In a race, %s is “%s”. Press something else."), *FGameSettings::Label(K), *FString(Race->Name).ToLower())
			: FString::Printf(TEXT("“%s” needs %s, also in a race. Press something else."), FGameSettings::NameOf(Had), *FGameSettings::Label(K));
		ListenAt = Now;
		Shake("Listen");
		return;
	}
	bListening = false;
	if (Had == EAct::Count) { S.Bind(ListenFor, bListenPad, K); Sound(TEXT("ui_click"), 3); return; }
	FAsk Q;
	const FString Mine = FGameSettings::Label(S.KeyOf(ListenFor, bListenPad)), Name = FGameSettings::NameOf(Had);
	Q.Title = FGameSettings::Label(K) + TEXT(" is taken");
	Q.Text = FString::Printf(TEXT("It's used for “%s”. Swap them? Then “%s” gets %s."), *Name, *Name, *Mine);
	Q.Yes = TEXT("Swap"); Q.No = TEXT("Leave it"); Q.YesKind = EPlate::Teal;
	Q.OnYes = [this, A = ListenFor, bPad = bListenPad, K] { FGameSettings::Get().Bind(A, bPad, K); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::Buttons(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	const FVector2f L(96, 132);
	P.Text(TEXT("KEYBOARD"), L + FVector2f(638, 28), EFont::ExtraBold, 26, Cream, EAlign::Center);
	P.Text(TEXT("GAMEPAD"), L + FVector2f(882, 28), EFont::ExtraBold, 26, Cream, EAlign::Center);
	const float Row = 750.f / (int32)EAct::Count;
	for (int32 a = 0; a < (int32)EAct::Count; ++a)
	{
		const FVector2f R = L + FVector2f(28, 68 + a * Row);
		if (a % 2 == 0) P.Fill(R, { 964, Row }, Hex(0x0E1B28, .34f), 12);
		P.Text(FGameSettings::NameOf((EAct)a), R + FVector2f(26, Row * .5f - 20), EFont::Bold, 30);
		for (int32 p = 0; p < 2; ++p)
		{
			const FVector2f C = R + FVector2f(495 + p * 244, 4), Size(230, Row - 8);
			const FString Text = FGameSettings::Label(S.KeyOf((EAct)a, p == 1));
			const FKeyName K{ *Text, *Text };
			const bool bFixed = FGameSettings::IsFixed((EAct)a, p == 1);
			const FName Id = KeyId(a, p);
			if (!bFixed)
			{
				if (On(Id)) P.FocusRing(C, Size, 12);
				P.Outlined(C, Size, On(Id) ? Mustard : NavyLight, 12);
				Add(Id, C, Size, [this, a, p] { Listen((EAct)a, p == 1); }, true);
			}
			FPainter Q = P; Q.bPad = p == 1;
			const float KW = FPainter::KeyWidth(K, Q.bPad);
			const float Low = FMath::Min(1.f, Size.Y / 42.f); // with many actions the rows are lower than a key cap
			Q.Key(K, C + FVector2f(115 - KW * Low * .5f - (bFixed ? 22 : 0), Size.Y * .5f - 21 * Low), Low);
			if (bFixed) Lock(Q, C + FVector2f(115 + KW * .5f + 6, Size.Y * .5f), 32);
			P.Layer = Q.Layer;
		}
	}
}

// ---------------------------------------------------------------- pictures of the devices

void SMenuScreens::PadPicture(const FPainter& P, FVector2f At, float Width, const TCHAR* Lit) const
{
	const FVector2f Size(Width, Width * 722.f / 1040.f);
	P.Image(TEXT("gamepad"), At, Size);
	if (Lit) P.Image(FString(TEXT("gamepad-lit-")) + Lit, At, Size, FLinearColor(1, 1, 1, FGameSettings::Live.bCalm ? 1.f : .7f + .3f * FMath::Cos(Now * 7.0)));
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
	int32 Act = 4, Pad = 0;
	if (Tabs == 2 && Id.StartsWith(TEXT("Key_"))) { Act = FCString::Atoi(*Id.Mid(4)); Pad = Id.EndsWith(TEXT("_1")) ? 1 : 0; }
	const FName Key = Row ? Row->Key : NAME_None;
	const FString Title = Tabs == 2 ? FString(FGameSettings::NameOf((EAct)Act)) : Row ? FString(Row->Label) : FString();
	const FString What = Tabs == 2 ? FString(P.bPad ? TEXT("Press A, then ") : TEXT("Press Enter, then ")) + (Pad ? TEXT("the button you want on your gamepad.") : P.bPad ? TEXT("the key you want on your keyboard.") : TEXT("the key you want.")) : Row ? FString(Row->What) : FString();
	const FString Note = Tabs == 2 ? TEXT("Hints in the game change with it. Menus always work with arrows, Enter and Esc, or the D-pad, A and B.") : Key == "dead" ? TEXT("Let go of the left stick to test it.") : TEXT("");
	// There is room for two lines. With more the sign gets longer, so its frame never runs through them.
	const float More = FMath::Max(LineCount(What, 684, Font(EFont::Bold, 31)) - 2, 0) * 31.f * 1.24f;
	P.Plate(EPlate::Navy, At, { 744, (Note.IsEmpty() ? 612.f : 742.f) + More });
	P.Outlined(Box, Size, NavyLight, 12);

	const bool bScene = Tabs == 0 || Tabs == 3;
	if (bScene)
	{
		const float V = S.Num(Key);
		float Zoom = 1.12f; FVector2f Move(0, 0);
		if (Key == "shake" && V > 0) { const float A = FMath::Max(1.f - FMath::Frac(Now / .9) * 1.8f, 0.f) * V * .22f; Move = FVector2f(FMath::Sin(Now * 61.0), FMath::Cos(Now * 47.0)) * A; }
		if (Key == "view") Zoom = 1.5f - (V - 70.f) * .0105f;
		if (Key == "level" && V == 0) Move.Y = 14.f * FMath::Sin(Now * 1.8);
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
		if (!Pad) Keyboard(P, Box + FVector2f(24, 66), FGameSettings::Label(S.KeyOf((EAct)Act, false)));
		else
		{
			const FString L = FGameSettings::Label(S.KeyOf((EAct)Act, true)).ToLower();
			const FString Lit = L == TEXT("left stick") ? TEXT("ls") : L.StartsWith(TEXT("d-pad")) ? TEXT("d") : L == TEXT("l3") ? TEXT("ls") : L == TEXT("r3") ? TEXT("rs") : L;
			PadPicture(P, Box + FVector2f(92, 20), 500, *Lit);
		}
	}
	else if (Tabs == 1)
	{
		if (Key == "dead")
		{
			const FVector2f C = Box + FVector2f(342, 193);
			P.Circle(C, 158, Navy, 5); P.Circle(C, 158.f * S.Num("dead") / 100.f, FLinearColor(Red.R, Red.G, Red.B, .8f));
			const FVector2f Stick(Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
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
			PadPicture(P, Box + FVector2f(92 + V * FMath::Sin(Now * 70.0), 20 + V * .5f * FMath::Cos(Now * 63.0)), 500, Key == "gas" ? TEXT("rt") : Key == "cam" ? TEXT("d") : Key.ToString().StartsWith(TEXT("cam")) ? TEXT("rs") : Key == "boost" ? TEXT("a") : nullptr);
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

// ---------------------------------------------------------------- the page

void SMenuScreens::Settings(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	if (From == EMenu::Title) Backdrop(P, TEXT("title"), true, .45f);
	else P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));

	const FVector2f L(96, 132), Size(1020, H - 166);
	P.Plate(EPlate::Navy, L, Size);
	Sliders.Reset(); Arrows.Reset();
	const FSettingRow* Here = ListOf.IsNone() ? RowHere() : S.Row(ListOf);
	if (Tabs == 2) Buttons(P);
	else
	{
		const FSettingPage& Rows = S.Pages()[Tabs > 2 ? Tabs - 1 : Tabs];
		if (!Here || !Rows.Rows.ContainsByPredicate([&](const FSettingRow& R) { return &R == Here; })) Here = &Rows.Rows[0];
		for (int32 i = 0; i < Rows.Rows.Num(); ++i)
		{
			const FSettingRow& R = Rows.Rows[i];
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
	Button(P, "Reset", EPlate::Cream, { L.X + 28, L.Y + Size.Y - 90 }, { 358, 64 }, TEXT("Reset this page"), 26, [this]
	{
		FAsk Q;
		Q.Title = FString::Printf(TEXT("Reset “%s”?"), PageName());
		Q.Text = TEXT("Everything on this page goes back to how it came. The other pages stay.");
		Q.Yes = TEXT("Reset"); Q.No = TEXT("Leave it");
		Q.OnYes = [this] { FGameSettings::Get().Reset(PageName(), Round->GetWorld()); };
		Ask(MoveTemp(Q));
	}, &KeyReset, true, true);
	if (Draft.IsEmpty()) P.Text(TEXT("Saved right away"), { L.X + Size.X - 34, L.Y + Size.Y - 78 }, EFont::ExtraBold, 27, Hex(0xE4D09B), EAlign::Right);
	else
	{
		P.Text(TEXT("Not used yet"), { L.X + Size.X - 334, L.Y + Size.Y - 78 }, EFont::ExtraBold, 27, Mustard, EAlign::Right);
		Button(P, "Use", EPlate::Teal, { L.X + Size.X - 312, L.Y + Size.Y - 94 }, { 284, 72 }, TEXT("Use this"), 32, [this] { UseDraft(); }, nullptr, true);
	}
	Preview(P, Here);

	float X = 30;
	X += P.Key(KeyLeft, { X, 42 }) + 14;
	for (int32 i = 0; i < 5; ++i)
	{
		const float Wide = Measure(Names[i], Font(EFont::Sign, 29)).X + 52;
		const FName Id(*FString::Printf(TEXT("Page%d"), i));
		if (On(Id)) P.FocusRing({ X, 26 }, { Wide, 74 });
		P.Plate(i == Tabs ? EPlate::Mustard : EPlate::Navy, { X, 26 }, { Wide, 74 });
		P.Text(Names[i], { X + 26, 43 }, EFont::Sign, 29, i == Tabs ? Ink : Cream);
		Add(Id, { X, 26 }, { Wide, 74 }, [this, i] { Tabs = i; Spots.Focus(NAME_None); Sound(TEXT("ui_click"), 3); }, true);
		X += Wide + 14;
	}
	P.Key(KeyRight, { X, 42 });
	Button(P, "Leave", EPlate::Cream, { W - 244, 28 }, { 214, 70 }, TEXT("Back"), 28, [this] { LeaveSettings(); }, &KeyBack, true, true);

	if (bListening)
	{
		P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
		const FVector2f A((W - 920) * .5f + ShakeOf("Listen"), (H - 620) * .5f);
		P.Plate(EPlate::Rivets, A, { 920, 620 });
		if (bListenPad) PadPicture(P, A + FVector2f(260, 30), 400, nullptr); else Keyboard(P, A + FVector2f(142, 60), FString());
		P.Text(FGameSettings::NameOf(ListenFor), A + FVector2f(460, 326), EFont::Sign, 60, Mustard, EAlign::Center);
		P.Wrapped(ListenNote.IsEmpty() ? FString(bListenPad ? TEXT("Press a button on your gamepad.") : TEXT("Press a key.")) : ListenNote, A + FVector2f(80, 410), 760, EFont::Bold, 32, Cream, 1.2f, EAlign::Center);
		P.Bar(A + FVector2f(52, 500), { 816, 22 }, 1.f - (Now - ListenAt) / 5.0, Mustard, 8);
		P.Text(TEXT("Esc or a click keeps ") + FGameSettings::Label(S.KeyOf(ListenFor, bListenPad)), A + FVector2f(460, 542), EFont::ExtraBold, 28, Cream, EAlign::Center);
	}
}
