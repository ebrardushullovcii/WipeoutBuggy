#include "RaceSettings.h"
#include "SettingsDiagram.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceSound.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundWave.h"

using namespace Sign;

namespace
{
	const FKeyName KeyBack{ TEXT("Esc"), TEXT("B") }, KeyLeft{ TEXT("Q"), TEXT("LB") }, KeyRight{ TEXT("E"), TEXT("RB") }, KeyReset{ TEXT("R"), TEXT("X") };
	constexpr int32 PageCount = 5, ButtonPage = 2;
	const TCHAR* Names[PageCount] = { TEXT("Comfort"), TEXT("Driving"), TEXT("Buttons"), TEXT("Picture"), TEXT("Sound") };

	/** Rows that change nothing in a race. When the race learns one of them, take it out here and it shows up. */
	bool InRace(FName Key)
	{
		for (const FName Idle : { FName("danger"), FName("speed"), FName("vib"), FName("nonstop"), FName("goalwallet") }) if (Key == Idle) return false;
		return true;
	}
	// Races treat "Watch the surfers" as "Behind the car". Show the actual view
	// without changing a saved round preference just by opening the page.
	int32 RaceValue(const FSettingRow& R)
	{
		const int32 V = FGameSettings::Get().Num(R.Key);
		if (R.Key == "res") return FGameSettings::Get().DisplaySize(FGameSettings::Get().Num("mode"), V);
		return R.Key == "cam" && V == 2 ? 0 : V;
	}
	int32 ChoiceCount(const FSettingRow& R) { return R.Key == "cam" ? 2 : R.Options.Num(); }
	FName RowId(FName Key) { return FName(*(TEXT("Row_") + Key.ToString())); }
	FName KeyId(int32 Act, int32 Pad) { return FName(*FString::Printf(TEXT("Key_%d_%d"), Act, Pad)); }
	bool Inside(FVector2f P, FVector2f At, FVector2f Size) { return P.X >= At.X && P.Y >= At.Y && P.X <= At.X + Size.X && P.Y <= At.Y + Size.Y; }
	/** Three lines that get shorter: a small triangle. */
	void Arrow(const FPainter& P, FVector2f Middle, int32 Way, const FLinearColor& C)
	{
		for (int32 i = 0; i < 9; ++i) P.Fill({ Middle.X + (Way > 0 ? -8.f + i * 2.f : 6.f - i * 2.f), Middle.Y - 13.f + i * 1.5f }, { 2.5f, 26.f - i * 3.f }, C);
	}
}

FRaceSettings::FRaceSettings() { One = this; }

FRaceSettings::~FRaceSettings()
{
	if (One == this) One = nullptr;
	// Leaving with the question about a new picture still open means no.
	if (bAsking && Asked.OnNo) Asked.OnNo();
}

UWorld* FRaceSettings::World() const { return Owner.IsValid() ? Owner->GetWorld() : nullptr; }

void FRaceSettings::Say(const TCHAR* Name, int32 Versions) const
{
	// Not through the race's sound board, because that one only loads some of the menu sounds.
	const FString File = FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Versions));
	if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet))
		if (Owner.IsValid()) UGameplayStatics::PlaySound2D(Owner.Get(), S, FGameSettings::Live.Effects);
}

void FRaceSettings::Open(ARaceController* InOwner)
{
	FGameSettings::Get().ReadWindow();
	Owner = InOwner;
	bOpen = true;
	bAsking = bListening = bDragging = false;
	Turn(0);
}

void FRaceSettings::Close()
{
	if (bAsking) Answer(false);
	bOpen = bListening = bDragging = false;
	Say(TEXT("ui_back"), 2);
}

void FRaceSettings::OpenNow(ARaceController* C)
{
	if (!C || !One || One->bOpen) return;
	C->Stop(true);
	if (C->IsStopped()) One->Open(C);
}

const FSettingRow* FRaceSettings::RowHere() const
{
	const FString Id = Spots.Current.ToString();
	return Id.StartsWith(TEXT("Row_")) ? FGameSettings::Get().Row(FName(*Id.RightChop(4))) : nullptr;
}

TArray<const FSettingRow*> FRaceSettings::Shown() const
{
	TArray<const FSettingRow*> List;
	if (Page != ButtonPage) for (const FSettingRow& R : FGameSettings::Get().Pages()[Page > ButtonPage ? Page - 1 : Page].Rows) if (InRace(R.Key)) List.Add(&R);
	return List;
}

// ---------------------------------------------------------------- keys and mouse

bool FRaceSettings::Input(const FKey& K, EInputEvent Event)
{
	if (!bOpen) return false;
	if (Event == IE_Released) { if (K == EKeys::LeftMouseButton) bDragging = false; }
	// The second of two quick clicks arrives as a double click.
	else if (Event == IE_Pressed || Event == IE_Repeat || Event == IE_DoubleClick) Press(K, Event == IE_Repeat);
	return true;
}

void FRaceSettings::Press(const FKey& K, bool bRepeat)
{
	if (bListening) { if (!bRepeat) Heard(K); return; }
	const FVector2f Way = K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
		: K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
	if (!Way.IsZero()) { Step(Way); return; }
	if (bRepeat) return;
	if (K == EKeys::LeftMouseButton) { Click(); return; }
	const bool bBack = K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::RightMouseButton, bGo = K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom;
	if (bAsking) { if (bBack) Answer(false); else if (bGo) Spots.Act(); return; }
	if (K == EKeys::Q || K == EKeys::Gamepad_LeftShoulder) Turn(Page + PageCount - 1);
	else if (K == EKeys::E || K == EKeys::Gamepad_RightShoulder) Turn(Page + 1);
	else if (bBack || K == EKeys::Gamepad_Special_Right) Close();
	else if (K == EKeys::R || K == EKeys::Gamepad_FaceButton_Left) AskReset();
	else if (bGo) Spots.Act();
}

void FRaceSettings::Step(FVector2f D)
{
	if (!bOpen || bListening) return;
	if (!bAsking && D.X != 0.f) if (const FSettingRow* R = RowHere()) { Change(*R, D.X > 0 ? 1 : -1); return; }
	const FName Was = Spots.Current;
	Spots.Step(D);
	if (Was != Spots.Current) Say(TEXT("ui_hop"), 6);
}

void FRaceSettings::MouseMoved(FVector2f At)
{
	Mouse = At / Fit;
	if (!bOpen || bListening) return;
	if (bDragging && !bAsking)
	{
		const FSettingRow* R = RowHere();
		if (const FSlider* S = R ? Sliders.FindByPredicate([R](const FSlider& X) { return X.Row == R; }) : nullptr)
			Put(*R, FMath::Clamp(FMath::RoundToInt((R->Least + FMath::Clamp((Mouse.X - S->At.X) / S->Size.X, 0.f, 1.f) * (R->Most - R->Least)) / R->Step) * R->Step, R->Least, R->Most));
		return;
	}
	const FName Was = Spots.Current;
	if (Spots.Hover(Mouse) && Was != Spots.Current) Say(TEXT("ui_hop"), 6);
}

void FRaceSettings::Click()
{
	// Only what the mouse is really on. The duck may sit somewhere else.
	const bool bHit = Spots.Hover(Mouse);
	if (!bAsking)
	{
		for (const FArrow& A : Arrows) if (Inside(Mouse, A.At, A.Size)) { Change(*A.Row, A.Way); return; }
		for (const FSlider& S : Sliders) if (Inside(Mouse, S.At - FVector2f(8, 8), S.Size + FVector2f(16, 16))) { bDragging = true; MouseMoved(Mouse * Fit); return; }
	}
	if (bHit) Spots.Act();
}

void FRaceSettings::Tick(double Time)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_FRaceSettings_Tick);
	Now = Time;
	if (!bOpen) return;
	if (bAsking && Asked.Seconds > 0.f && Now - AskedAt > Asked.Seconds) Answer(false);
	if (bListening && Now - ListenAt > 5.0) bListening = false;
}

void FRaceSettings::Turn(int32 To)
{
	Page = To % PageCount;
	bDragging = false;
	Sliders.Reset(); Arrows.Reset();
	Spots.ForgetButtons();
	Spots.Focus(NAME_None);
	Say(TEXT("ui_click"), 3);
}

// ---------------------------------------------------------------- questions

void FRaceSettings::Ask(FAsk Q)
{
	Asked = MoveTemp(Q);
	bAsking = true;
	bDragging = false;
	AskedAt = Now;
	Before = Spots.Current;
	// A second click before paint must not replace the display rollback with another question.
	Spots.ForgetButtons();
	Spots.Focus("No");
	Say(TEXT("ui_click"), 3);
}

void FRaceSettings::Answer(bool bYes)
{
	if (!bAsking) return;
	bAsking = false;
	Spots.Focus(Before);
	const TFunction<void()> Do = bYes ? Asked.OnYes : Asked.OnNo;
	Say(bYes ? TEXT("ui_click") : TEXT("ui_back"), bYes ? 3 : 2);
	if (Do) Do();
}

void FRaceSettings::AskReset()
{
	FAsk Q;
	Q.Title = FString::Printf(TEXT("Reset “%s”?"), Names[Page]);
	Q.Text = Page == ButtonPage ? TEXT("Restore every keyboard and gamepad button, including the ones used only in rounds.")
		: TEXT("Everything on this page goes back to how it came. The other pages stay.");
	Q.Yes = TEXT("Reset"); Q.No = TEXT("Leave it");
	Q.OnYes = [this] { Reset(); };
	Ask(MoveTemp(Q));
}

void FRaceSettings::Reset()
{
	FGameSettings& S = FGameSettings::Get();
	TArray<TPair<FName, int32>> Hidden;
	if (Page != ButtonPage) for (const FSettingRow& R : S.Pages()[Page > ButtonPage ? Page - 1 : Page].Rows) if (!InRace(R.Key)) Hidden.Add({ R.Key, S.Num(R.Key) });
	if (Page == 3)
	{
		TMap<FName, int32> Defaults;
		for (const FSettingRow* R : Shown()) if (S.Num(R->Key) != R->Default) Defaults.Add(R->Key, R->Default);
		if (Defaults.Contains("mode") || Defaults.Contains("res")) { TryPicture(Defaults); return; }
	}
	S.Reset(Names[Page], World());
	for (const TPair<FName, int32>& X : Hidden) S.Set(X.Key, X.Value, World());
}

// ---------------------------------------------------------------- changing something

void FRaceSettings::Change(const FSettingRow& R, int32 Way)
{
	const int32 V = RaceValue(R);
	if (R.IsSlider()) { Put(R, FMath::Clamp(V + Way * R.Step, R.Least, R.Most)); return; }
	const int32 I = R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; });
	const int32 To = FMath::Clamp(I + Way, 0, ChoiceCount(R) - 1);
	if (To != I) Put(R, R.Options[To].Key);
}

void FRaceSettings::Put(const FSettingRow& Row, int32 To)
{
	FGameSettings& S = FGameSettings::Get();
	if (To == RaceValue(Row)) return;
	if (Row.Key == "res" || Row.Key == "mode")
	{
		TMap<FName, int32> New{ { Row.Key, To } };
		if (Row.Key == "res" && S.Num("mode") == 1) New.Add("mode", 0);
		TryPicture(New);
		return;
	}
	S.Set(Row.Key, To, World());
	// The race's loops only hear about a new volume when the race runs, and now it stands still.
	if (ARaceDirector* Race = Owner.IsValid() ? Owner->GetRace() : nullptr) if (Race->GetSound() && (Row.Key == "music" || Row.Key == "sfx")) Race->GetSound()->FollowRace(0.f);
	Say(TEXT("ui_hop"), 6);
}

void FRaceSettings::TryPicture(const TMap<FName, int32>& New)
{
	FGameSettings& S = FGameSettings::Get();
	S.TryPicture(New);
	const int32 Size = RaceValue(*S.Row("res"));
	FAsk Q;
	Q.Title = TEXT("Can you see this?");
	Q.Text = FString::Printf(TEXT("%s, %d × %d. If you do nothing, the old picture comes back."), *S.Row("mode")->Options[S.Num("mode")].Value, Size / 10000, Size % 10000);
	Q.Yes = TEXT("Yes, keep it"); Q.No = TEXT("Go back"); Q.YesKind = EPlate::Teal; Q.Seconds = 10.f;
	Q.OnYes = [this] { FGameSettings::Get().FinishPicture(true, World()); };
	Q.OnNo = [] { FGameSettings::Get().FinishPicture(false, nullptr); };
	Ask(MoveTemp(Q));
}

void FRaceSettings::Listen(EAct A, bool bPad)
{
	bListening = true; bListenPad = bPad; ListenFor = A; ListenAt = Now;
	ListenNote.Reset();
	Say(TEXT("ui_click"), 3);
}

void FRaceSettings::Heard(const FKey& K)
{
	FGameSettings& S = FGameSettings::Get();
	if (K == EKeys::Escape || K == EKeys::LeftMouseButton) { bListening = false; Say(TEXT("ui_back"), 2); return; }
	// The other device, the mouse and the sticks don't count.
	if (K.IsGamepadKey() != bListenPad || K.IsMouseButton() || K.IsAxis1D() || K.IsAxis2D() || FGameSettings::IsStick(K)) return;
	if (FGameSettings::Reserved(K))
	{
		ListenNote = TEXT("That button is reserved. Try another one.");
		ListenAt = Now;
		return;
	}
	const EAct Had = S.Holder(K, bListenPad);
	if (Had == ListenFor) { bListening = false; return; }
	const FGameSettings::FRaceButton* Own = FGameSettings::RaceButton(K);
	const FGameSettings::FRaceButton* Back = FGameSettings::InRace(Had) ? FGameSettings::RaceButton(S.KeyOf(ListenFor, bListenPad)) : nullptr;
	if (Own || Back || (Had != EAct::Count && FGameSettings::IsFixed(Had, bListenPad)))
	{
		ListenNote = Back ? FString::Printf(TEXT("In a race, %s is reserved for “%s”."), *FGameSettings::Label(S.KeyOf(ListenFor, bListenPad)), Back->Name)
			: FString::Printf(TEXT("%s always does “%s”. Press something else."), *FGameSettings::Label(K), *FString(Own ? Own->Name : FGameSettings::NameOf(Had)).ToLower());
		ListenAt = ShakeAt = Now;
		Say(TEXT("ui_denied"), 2);
		return;
	}
	bListening = false;
	if (Had == EAct::Count) { S.Bind(ListenFor, bListenPad, K); Say(TEXT("ui_click"), 3); return; }
	FAsk Q;
	const FString Mine = FGameSettings::Label(S.KeyOf(ListenFor, bListenPad)), Name = FGameSettings::NameOf(Had);
	Q.Title = FGameSettings::Label(K) + TEXT(" is taken");
	Q.Text = FString::Printf(TEXT("It's used for “%s”. Swap them? Then “%s” gets %s."), *Name, *Name, *Mine);
	Q.Yes = TEXT("Swap"); Q.No = TEXT("Leave it"); Q.YesKind = EPlate::Teal;
	Q.OnYes = [A = ListenFor, bPad = bListenPad, K] { FGameSettings::Get().Bind(A, bPad, K); };
	Ask(MoveTemp(Q));
}

// ---------------------------------------------------------------- pieces

void FRaceSettings::Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck)
{
	if (!bUnder) Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck });
}

void FRaceSettings::Button(FPainter& P, FName Id, EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const FKeyName& Key, bool bKeyFirst, bool bNoDuck)
{
	const bool bOn = On(Id);
	const FPainter B = P.Group(At, Size, bOn ? 1.04f : 1.f);
	if (bOn) B.FocusRing({ 0, 0 }, Size);
	B.Plate(Kind, { 0, 0 }, Size);
	const float KW = Key.Key ? FPainter::KeyWidth(Key, P.bPad) + 16.f : 0.f;
	Px = FMath::Min(Px, Px * (Size.X - 44.f - KW) / FMath::Max(Measure(Text, Font(EFont::Sign, Px)).X, 1.f));
	const float TW = Measure(Text, Font(EFont::Sign, Px)).X, X = (Size.X - TW - KW) * .5f;
	B.Text(Text, { X + (bKeyFirst ? KW : 0.f), Size.Y * .5f - Px * .70f }, EFont::Sign, Px, Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream);
	if (Key.Key) B.Key(Key, { bKeyFirst ? X : X + TW + 16.f, Size.Y * .5f - 21.f });
	P.Layer = B.Layer;
	Add(Id, At, Size, MoveTemp(Act), bNoDuck);
}

void FRaceSettings::Pad(const FPainter& P, FVector2f At, float Width, const TCHAR* Lit) const
{
	const FVector2f Size(Width, Width * 722.f / 1040.f);
	P.Image(TEXT("gamepad"), At, Size);
	if (Lit) P.Image(FString(TEXT("gamepad-lit-")) + Lit, At, Size, FLinearColor(1, 1, 1, FGameSettings::Live.bCalm ? 1.f : .7f + .3f * FMath::Cos(Now * 7.0)));
}

void FRaceSettings::Keyboard(const FPainter& P, FVector2f At, const FString& Lit) const
{
	struct FCap { FString Name; float Wide; };
	static TArray<TArray<FCap>> Board;
	if (Board.IsEmpty())
	{
		const auto Letters = [](const TCHAR* S) { TArray<FCap> R; for (; *S; ++S) R.Add({ FString::Chr(*S), 50 }); return R; };
		TArray<FCap> R = { { TEXT("Esc"), 60 } }; R.Append(Letters(TEXT("1234567890"))); Board.Add(R);
		R = { { TEXT("Tab"), 74 } }; R.Append(Letters(TEXT("QWERTYUIOP"))); Board.Add(R);
		R = { { TEXT("Caps"), 88 } }; R.Append(Letters(TEXT("ASDFGHJKL"))); R.Add({ TEXT("Enter"), 86 }); Board.Add(R);
		R = { { TEXT("Shift"), 114 } }; R.Append(Letters(TEXT("ZXCVBNM"))); R.Add({ TEXT("Up"), 50 }); Board.Add(R);
		Board.Add({ { TEXT("Ctrl"), 70 }, { TEXT("Alt"), 64 }, { TEXT("Space"), 330 }, { TEXT("Left"), 58 }, { TEXT("Down"), 64 }, { TEXT("Right"), 62 } });
	}
	constexpr float K = .87f;
	for (int32 r = 0; r < Board.Num(); ++r)
	{
		float X = At.X;
		for (const FCap& C : Board[r])
		{
			const bool bLit = C.Name == Lit;
			P.Outlined({ X, At.Y + r * 58 * K }, { C.Wide * K, 50 * K }, bLit ? Mustard : Navy, 8, 3);
			P.Text(C.Name, { X + C.Wide * K * .5f, At.Y + r * 58 * K + 7 }, EFont::Black, 22, bLit ? Ink : Cream, EAlign::Center);
			X += (C.Wide + 8) * K;
		}
	}
}

// ---------------------------------------------------------------- the page

void FRaceSettings::Paint(FPainter& Whole, float InW, float InH, float Dt)
{
	if (!bOpen) return;
	// Match the title menu on 16:10 laptops. Otherwise the preview covers the right-hand arrows.
	Fit = FMath::Clamp(InW / 1920.f, .01f, 1.f);
	W = InW / Fit; H = InH / Fit;
	FPainter P = Whole.Group({ 0, 0 }, { W, H }, Fit, 0.f, { 0, 0 });
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	Spots.Begin();
	bUnder = bAsking || bListening;
	Sliders.Reset(); Arrows.Reset();
	const FVector2f L(96, 132), Size(1020, H - 166);
	P.Plate(EPlate::Navy, L, Size);
	const FSettingRow* Here = RowHere();
	if (Page == ButtonPage) Buttons(P); else Rows(P, Here);
	Button(P, "Reset", EPlate::Cream, { L.X + 28, L.Y + Size.Y - 90 }, { 358, 64 }, TEXT("Reset this page"), 26, [this] { AskReset(); }, KeyReset, true, true);
	const bool bUnsaved = FGameSettings::Get().bUnsaved;
	P.Text(bUnsaved ? TEXT("Can't save. Check space and permissions.") : TEXT("Saved right away"), { L.X + Size.X - 34, L.Y + Size.Y - 78 }, EFont::ExtraBold, 27, bUnsaved ? Mustard : Hex(0xE4D09B), EAlign::Right);
	Preview(P, Here);

	float X = 30;
	X += P.Key(KeyLeft, { X, 42 }) + 14;
	for (int32 i = 0; i < PageCount; ++i)
	{
		const float Wide = Measure(Names[i], Font(EFont::Sign, 29)).X + 52;
		const FName Id(*FString::Printf(TEXT("Page%d"), i));
		if (On(Id)) P.FocusRing({ X, 26 }, { Wide, 74 });
		P.Plate(i == Page ? EPlate::Mustard : EPlate::Navy, { X, 26 }, { Wide, 74 });
		P.Text(Names[i], { X + 26, 43 }, EFont::Sign, 29, i == Page ? Ink : Cream);
		Add(Id, { X, 26 }, { Wide, 74 }, [this, i] { Turn(i); });
		X += Wide + 14;
	}
	P.Key(KeyRight, { X, 42 });
	Button(P, "Leave", EPlate::Cream, { W - 244, 28 }, { 214, 70 }, TEXT("Back"), 28, [this] { Close(); }, KeyBack, true, true);

	if (bListening) Listening(P);
	bUnder = false;
	if (bAsking) Question(P);
	Spots.End();
	if (bAsking) Spots.DrawDuck(P, Dt, FGameSettings::Live.bCalm ? 0.0 : Now); // on the page itself the duck sits beside the row
	Whole.Layer = P.Layer;
}

void FRaceSettings::Rows(FPainter& P, const FSettingRow*& Here)
{
	const TArray<const FSettingRow*> List = Shown();
	if (!Here || !List.Contains(Here)) Here = List[0];
	for (int32 i = 0; i < List.Num(); ++i)
	{
		const FSettingRow* Row = List[i];
		const FName Id = RowId(Row->Key);
		const FVector2f A(124, 164 + i * 78), Size(964, 72);
		const bool bOn = On(Id);
		if (bOn) { P.Outlined(A, Size, Mustard, 12); P.Image(TEXT("duck"), A + FVector2f(-94, -1), { 74, 69 }); }
		else if (i % 2 == 0) P.Fill(A, Size, Hex(0x0E1B28, .34f), 12);
		const FLinearColor C = bOn ? Ink : Cream;
		P.Text(Row->Label, A + FVector2f(26, 17), EFont::Bold, 31, C);
		const float X = A.X + 480;
		const int32 V = RaceValue(*Row), At = Row->IsSlider() ? 0 : Row->Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; });
		const bool bLeast = Row->IsSlider() ? V <= Row->Least : At <= 0, bMost = Row->IsSlider() ? V >= Row->Most : At >= ChoiceCount(*Row) - 1;
		for (const int32 Way : { -1, 1 })
		{
			if (Way < 0 ? bLeast : bMost) continue;
			const FVector2f B(Way < 0 ? X : X + 424, A.Y + 10);
			if (bOn) P.Fill(B, { 46, 52 }, Ink, 9);
			Arrow(P, B + FVector2f(23, 26), Way, Cream);
			if (!bUnder) Arrows.Add({ Row, Way, B, { 46, 52 } });
		}
		if (Row->IsSlider())
		{
			const FVector2f B(X + 58, A.Y + 19), BS(250, 34);
			P.Bar(B, BS, float(V - Row->Least) / (Row->Most - Row->Least), Water, 9, true);
			P.Text(FString::FromInt(V) + Row->Unit, { X + 412, A.Y + 15 }, EFont::Black, 32, C, EAlign::Right);
			if (!bUnder) Sliders.Add({ Row, B, BS });
		}
		else P.Text(Row->Options.IsValidIndex(At) ? Row->Options[At].Value : FString(), { X + 235, A.Y + 15 }, EFont::Black, 32, C, EAlign::Center);
		Add(Id, A, Size, [this, Row]
		{
			// A or Enter steps through the choices and starts again at the end.
			if (Row->IsSlider()) return;
			const int32 Is = RaceValue(*Row), I = Row->Options.IndexOfByPredicate([Is](const auto& O) { return O.Key == Is; });
			Put(*Row, Row->Options[(I + 1) % ChoiceCount(*Row)].Key);
		});
	}
}

void FRaceSettings::Buttons(FPainter& P)
{
	const FGameSettings& S = FGameSettings::Get();
	P.Text(TEXT("KEYBOARD"), { 734, 160 }, EFont::ExtraBold, 26, Cream, EAlign::Center);
	P.Text(TEXT("GAMEPAD"), { 978, 160 }, EFont::ExtraBold, 26, Cream, EAlign::Center);
	int32 Line = 0, Lines = FGameSettings::RaceButtons().Num();
	for (int32 a = 0; a < (int32)EAct::Count; ++a) Lines += FGameSettings::InRace((EAct)a);
	const float Row = FMath::Min(69.f, 748.f / Lines); // above "Reset this page"
	/** Act is -1 for the race's own buttons. */
	const auto Entry = [&](const TCHAR* Name, int32 Act, const FKeyName& Shown)
	{
		const FVector2f R(124, 200 + Line * Row);
		if (Line++ % 2 == 0) P.Fill(R, { 964, Row }, Hex(0x0E1B28, .34f), 12);
		P.Text(Name, R + FVector2f(26, 16), EFont::Bold, 31);
		for (int32 p = 0; p < 2; ++p)
		{
			const FVector2f C = R + FVector2f(495 + p * 244, 5), Size(230, Row - 10);
			const bool bFixed = Act < 0 || FGameSettings::IsFixed((EAct)Act, p == 1);
			const FName Id = KeyId(Act, p);
			if (!bFixed)
			{
				if (On(Id)) P.FocusRing(C, Size, 12);
				P.Outlined(C, Size, On(Id) ? Mustard : NavyLight, 12);
				Add(Id, C, Size, [this, Act, p] { Listen((EAct)Act, p == 1); });
			}
			FPainter Q = P; Q.bPad = p == 1;
			const float KW = FPainter::KeyWidth(Shown, Q.bPad);
			Q.Key(Shown, C + FVector2f(115 - KW * .5f - (bFixed ? 22 : 0), 8));
			if (bFixed) Q.Image(TEXT("lock"), C + FVector2f(115 + KW * .5f + 6 - 27, 1), { 54, 54 });
			P.Layer = Q.Layer;
		}
	};
	for (int32 a = 0; a < (int32)EAct::Count; ++a)
	{
		if (!FGameSettings::InRace((EAct)a)) continue;
		const FString Key = FGameSettings::Label(S.KeyOf((EAct)a, false)), PadKey = FGameSettings::Label(S.KeyOf((EAct)a, true));
		Entry(FGameSettings::NameOf((EAct)a), a, { *Key, *PadKey });
	}
	for (const FGameSettings::FRaceButton& B : FGameSettings::RaceButtons()) Entry(B.Name, -1, B.Shown);
}

/** A small live view of what the selected row does. */
void FRaceSettings::Preview(FPainter& P, const FSettingRow* Row) const
{
	const FGameSettings& S = FGameSettings::Get();
	const FVector2f At(W - 774, 132), Box = At + FVector2f(30, 30), Size(684, 386);
	const FString Id = Spots.Current.ToString();
	const bool bButtons = Page == ButtonPage;
	int32 Act = (int32)EAct::Boost;
	bool bOnPad = false;
	if (bButtons && Id.StartsWith(TEXT("Key_"))) { Act = FMath::Clamp(FCString::Atoi(*Id.Mid(4)), 0, (int32)EAct::Count - 1); bOnPad = Id.EndsWith(TEXT("_1")); }
	const FName Key = Row ? Row->Key : NAME_None;
	const FString Title = bButtons ? FString(FGameSettings::NameOf((EAct)Act)) : Row ? FString(Row->Label) : FString();
	const FString What = bButtons ? FString(P.bPad ? TEXT("Press A, then ") : TEXT("Press Enter, then ")) + (bOnPad ? TEXT("the button you want on your gamepad.") : P.bPad ? TEXT("the key you want on your keyboard.") : TEXT("the key you want.")) : Key == "cam" ? FString(TEXT("In a race, choose behind the car or free look. Turn the view with the mouse or right stick.")) : Row ? FString(Row->What) : FString();
	const FString Note = bButtons ? TEXT("Rounds use these bindings too. In a race, LB also uses your item.") : Key == "dead" ? TEXT("Let go of the left stick to test it.") : TEXT("");
	// There is room for two lines. With more the sign gets longer, so its frame never runs through them.
	const float More = FMath::Max(LineCount(What, 684, Font(EFont::Bold, 31)) - 2, 0) * 31.f * 1.24f;
	P.Plate(EPlate::Navy, At, { 744, (Note.IsEmpty() ? 612.f : 742.f) + More });
	P.Outlined(Box, Size, NavyLight, 12);

	if (Page == 0 || Page == 3)
	{
		const float V = S.Num(Key);
		float Zoom = 1.12f; FVector2f Move(0, 0);
		if (Key == "shake" && V > 0 && !FGameSettings::Live.bCalm) { const float A = FMath::Max(1.f - FMath::Frac(Now / .9) * 1.8f, 0.f) * V * .22f; Move = FVector2f(FMath::Sin(Now * 61.0), FMath::Cos(Now * 47.0)) * A; }
		if (Key == "view") Zoom = 1.5f - (V - 70.f) * .0105f;
		if (Key == "level" && V == 0 && !FGameSettings::Live.bCalm) Move.Y = 14.f * FMath::Sin(Now * 1.8);
		// Only the part that fits the frame is drawn, so nothing sticks out.
		static TSharedPtr<FSlateBrush> View;
		if (!View) View = MakeShared<FSlateBrush>(PictureToKeep(TEXT("race-start")));
		const FVector2f Part(1.f / Zoom, FMath::Min(1.f / Zoom * (386.f / 684.f) * 1.6f, 1.f)), Mid = FVector2f(.5f, .56f) - Move / (Size * Zoom);
		const FVector2f A(FMath::Clamp(Mid.X - Part.X * .5f, 0.f, 1.f - Part.X), FMath::Clamp(Mid.Y - Part.Y * .5f, 0.f, 1.f - Part.Y));
		View->SetUVRegion(FBox2f(A, A + Part));
		const float Light = Key == "bright" ? FMath::Clamp(V / 100.f, .3f, 1.f) : 1.f;
		FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(Box)), View.Get(), ESlateDrawEffect::None, FLinearColor(Light, Light, Light));
		if (Key == "bright" && V > 100) P.Fill(Box, Size, FLinearColor(1, 1, 1, (V - 100) / 180.f));
		if (Key == "hud" || Key == "signs")
		{
			const float K = Key == "hud" ? V / 100.f : 1.f;
			const bool bAll = Key == "hud" || V != 0;
			P.Plate(EPlate::Red, Box + FVector2f(16, 16), (bAll ? FVector2f(100, 66) : FVector2f(54, 32)) * K);
			P.Text(TEXT("3rd"), Box + FVector2f(16, 16) + (bAll ? FVector2f(50, 16) : FVector2f(27, 6)) * K, EFont::Sign, (bAll ? 28 : 16) * K, Cream, EAlign::Center);
			P.Piece(TEXT("life-ring-6"), Box + FVector2f(16, 386 - 16) - FVector2f(0, bAll ? 82 : 54) * K, FVector2f(bAll ? 82 : 54, bAll ? 82 : 54) * K);
			if (bAll) { P.Plate(EPlate::Navy, Box + FVector2f(684 - 16 - 150 * K, 16), FVector2f(150, 100) * K); P.Plate(EPlate::Navy, Box + FVector2f(684 - 16 - 90 * K, 386 - 16 - 90 * K), FVector2f(90, 90) * K); }
		}
		if (Key == "ctr" && V) P.Text(TEXT("60"), Box + FVector2f(342, 326), EFont::Black, 40, Cream, EAlign::Center, 4);
		if (Key == "count") P.Text(V ? TEXT("2") : TEXT("GO!"), Box + FVector2f(342, 90), EFont::Sign, V ? 130 : 90, Mustard, EAlign::Center, 8, 4);
	}
	else if (bButtons)
	{
		const FString Label = FGameSettings::Label(S.KeyOf((EAct)Act, bOnPad));
		if (!bOnPad) Keyboard(P, Box + FVector2f(24, 66), Label);
		else
		{
			const FString Lit = SettingsDiagram::Button((EAct)Act);
			Pad(P, Box + FVector2f(92, 20), 500, *Lit);
		}
	}
	else if (Page == 1)
	{
		if (Key == "dead" && Owner.IsValid())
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
			const FString Lit = SettingsDiagram::Driving(Key);
			Pad(P, Box + FVector2f(92, 20), 500, Lit.IsEmpty() ? nullptr : *Lit);
		}
	}
	else
	{
		const float Loud = Row && Row->IsSlider() ? S.Num("all") / 100.f * (Key == "all" ? 1.f : S.Num(Key) / 100.f) : 1.f;
		static const float Tall[] = { 60, 95, 75, 100, 55, 85, 70, 90, 50 };
		for (int32 i = 0; i < 9; ++i)
		{
			const float High = FMath::Max(Tall[i] * 2.6f * Loud * (FGameSettings::Live.bCalm ? .8f : .65f + .35f * FMath::Sin(Now * 5.0 + i * 1.7)), 8.f);
			P.Outlined(Box + FVector2f(86 + i * 58, 330 - High), { 44, High }, i % 2 ? Mustard : Water, 8);
		}
	}
	P.Text(Title, At + FVector2f(30, 438), EFont::Sign, 40, Mustard);
	P.Wrapped(What, At + FVector2f(30, 500), 684, EFont::Bold, 31, Cream, 1.24f);
	if (Note.IsEmpty()) return;
	P.Fill(At + FVector2f(30, 604 + More), { 684, 108 }, Ink, 12);
	P.Image(TEXT("duck"), At + FVector2f(48, 628 + More), { 64, 60 });
	P.Wrapped(Note, At + FVector2f(130, 616 + More), 566, EFont::Bold, 27, Cream, 1.15f);
}

void FRaceSettings::Listening(FPainter& P) const
{
	const float T = Now - ShakeAt, Shake = T < .38f && !FGameSettings::Live.bCalm ? 12.f * FMath::Sin(T * 42.f) * (1.f - T / .38f) : 0.f;
	const FVector2f A((W - 920) * .5f + Shake, (H - 620) * .5f);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	P.Plate(EPlate::Rivets, A, { 920, 620 });
	if (bListenPad) Pad(P, A + FVector2f(260, 30), 400, nullptr); else Keyboard(P, A + FVector2f(142, 60), FString());
	P.Text(FGameSettings::NameOf(ListenFor), A + FVector2f(460, 326), EFont::Sign, 60, Mustard, EAlign::Center);
	P.Wrapped(ListenNote.IsEmpty() ? FString(bListenPad ? TEXT("Press a button on your gamepad.") : TEXT("Press a key.")) : ListenNote, A + FVector2f(80, 410), 760, EFont::Bold, 32, Cream, 1.2f, EAlign::Center);
	P.Bar(A + FVector2f(52, 500), { 816, 22 }, FMath::Clamp(1.f - (Now - ListenAt) / 5.0, 0.0, 1.0), Mustard, 8);
	P.Text(TEXT("Esc or a click keeps ") + FGameSettings::Label(FGameSettings::Get().KeyOf(ListenFor, bListenPad)), A + FVector2f(460, 542), EFont::ExtraBold, 28, Cream, EAlign::Center);
}

void FRaceSettings::Question(FPainter& P)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const float BarH = Asked.Seconds > 0.f ? 48.f : 0.f;
	const FVector2f Size(920, 372 + BarH), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	const float Px = FMath::Min(60.f, 60.f * 816.f / FMath::Max(Measure(Asked.Title, Font(EFont::Sign, 60)).X, 1.f));
	P.Text(Asked.Title, At + FVector2f(460, 36), EFont::Sign, Px, Mustard, EAlign::Center);
	P.Wrapped(Asked.Text, At + FVector2f(80, 122), 760, EFont::Bold, 32, Cream, 1.22f, EAlign::Center);
	if (BarH > 0.f) P.Bar(At + FVector2f(52, 226), { 816, 22 }, FMath::Clamp(1.f - (Now - AskedAt) / Asked.Seconds, 0.0, 1.0), Mustard, 8);
	const float Y = 234 + BarH;
	Button(P, "No", EPlate::Mustard, At + FVector2f(52, Y), { 396, 92 }, Asked.No, 32, [this] { Answer(false); }, KeyBack, false, false);
	Button(P, "Yes", Asked.YesKind, At + FVector2f(472, Y), { 396, 92 }, Asked.Yes, 32, [this] { Answer(true); }, FKeyName{ nullptr, nullptr }, false, false);
}
