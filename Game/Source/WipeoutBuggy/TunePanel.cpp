#include "TunePanel.h"
#include "Fingers.h"
#include "PhoneSleep.h"
#include "FrameCost.h"
#include "GameSettings.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "GameData.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "SafeFile.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PlayLog.h"
#include "Problems.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Styling/CoreStyle.h"
#include "TuneView.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

/** Sees keys before the game does. While the menu is open the arrows belong to it, and W A S D keep driving. While somebody types into the search, the whole keyboard is for the text. */
class FTuneKeys : public IInputProcessor
{
public:
	explicit FTuneKeys(UTunePanel* In) : Owner(In) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override
	{
		if (!Owner.IsValid()) return false;
		const FKey Raw = E.GetKey();
		if (Raw.IsGamepadKey())
		{
			// A press already held when F1 opened belongs to the game. Conversely, even B's
			// release and repeats belong here when that B closed F1 above a card.
			const FKey K = FGameSettings::Get().PageKey(Raw);
			if (E.IsRepeat() && Captured.Contains(Raw))
			{
				if (Owner->IsOpen()) Owner->Key(K, true);
				return true;
			}
			if (!Owner->IsOpen() || !UTunePanel::KeysOn()) return false;
			if (K != EKeys::Gamepad_DPad_Up && K != EKeys::Gamepad_DPad_Down &&
				K != EKeys::Gamepad_DPad_Left && K != EKeys::Gamepad_DPad_Right &&
				K != EKeys::Gamepad_LeftShoulder && K != EKeys::Gamepad_RightShoulder &&
				K != EKeys::Gamepad_FaceButton_Bottom && K != EKeys::Gamepad_FaceButton_Right) return false;
			if (!E.IsRepeat()) { Captured.AddUnique(Raw); Owner->Key(K, false); }
			return true;
		}
		const bool bPlain = !E.IsAltDown() && !E.IsControlDown();
		if (bPlain && FProblems::Key(Owner->World(), E)) return true;
		// Alt+F4 and the like still go to the system. Both together are AltGr, which only writes.
		if (!E.IsCommandDown() && (!E.IsAltDown() || E.IsControlDown()) && Owner->Type(E.GetKey(), E.GetCharacter(), E.IsControlDown() && !E.IsAltDown(), E.IsRepeat())) return true;
		return bPlain && Owner->Key(E.GetKey(), E.IsRepeat());
	}
	virtual bool HandleKeyUpEvent(FSlateApplication&, const FKeyEvent& E) override { return Captured.Remove(E.GetKey()) != 0; }
	virtual bool HandleMouseButtonDownEvent(FSlateApplication&, const FPointerEvent& E) override { if (IsFinger(E)) return Owner->Finger(ETouchType::Began, E.GetPointerIndex(), E.GetScreenSpacePosition()); return Owner.IsValid() && Owner->MouseDown(E.GetScreenSpacePosition(), E.GetEffectingButton()); }
	virtual bool HandleMouseButtonDoubleClickEvent(FSlateApplication&, const FPointerEvent& E) override { if (IsFinger(E)) return Owner->Finger(ETouchType::Began, E.GetPointerIndex(), E.GetScreenSpacePosition()); return Owner.IsValid() && Owner->MouseDown(E.GetScreenSpacePosition(), E.GetEffectingButton()); }
	virtual bool HandleMouseButtonUpEvent(FSlateApplication&, const FPointerEvent& E) override { if (IsFinger(E)) return Owner->Finger(ETouchType::Ended, E.GetPointerIndex(), E.GetScreenSpacePosition()); return Owner.IsValid() && Owner->MouseUp(E.GetEffectingButton()); }
	virtual bool HandleMouseMoveEvent(FSlateApplication&, const FPointerEvent& E) override { if (IsFinger(E)) return Owner->Finger(ETouchType::Moved, E.GetPointerIndex(), E.GetScreenSpacePosition()); return Owner.IsValid() && Owner->MouseMove(E.GetScreenSpacePosition()); }
	virtual bool HandleMouseWheelOrGestureEvent(FSlateApplication&, const FPointerEvent& E, const FPointerEvent*) override { return Owner.IsValid() && Owner->Wheel(E.GetScreenSpacePosition(), E.GetWheelDelta()); }

private:
	bool IsFinger(const FPointerEvent& E) const { return E.IsTouchEvent() && Fingers::Has() && UTunePanel::bGroups && Owner.IsValid(); }
	TWeakObjectPtr<UTunePanel> Owner;
	TArray<FKey> Captured;
};

namespace
{
	const TCHAR* CarNames[3] = { TEXT("New, no upgrades"), TEXT("Today's"), TEXT("Fully upgraded") };

	const FFloatProperty* FloatField(FName Name) { return CastField<FFloatProperty>(UBuggyTuning::StaticClass()->FindPropertyByName(Name)); }
	FString AsText(double V, int32 Digits, const FString& Unit) { return FString::Printf(TEXT("%.*f %s"), Digits, V, *Unit).TrimEnd(); }
}

// ---------------------------------------------------------------- lines

FTuneLine& FTunePage::Tuning(const TCHAR* LineName, const TCHAR* Unit, FName FieldName, double Step, double Least, double Most, int32 Digits, TFunction<double(double)> Show, TFunction<double(double)> Hide)
{
	UTunePanel* P = Panel;
	if (!FloatField(FieldName)) UE_LOG(LogTemp, Error, TEXT("F1 menu: BuggyTuning has no number called %s"), *FieldName.ToString());
	if (!Show) { Show = [](double V) { return V; }; Hide = Show; }
	const double A = Hide(Least), B = Hide(Most);
	if (P && FMath::IsFinite(A) && FMath::IsFinite(B))
	{
		// CamFov shifts with Settings' Field of View slider (70..110 around 90, i.e. -20..+20),
		// so a valid saved raw CamFov can sit up to 20 degrees outside the current Hide(Least..Most).
		if (FieldName == "CamFov") P->TuningBounds.Add(FieldName, { Least - 20.0, Most + 20.0 });
		else P->TuningBounds.Add(FieldName, { FMath::Min(A, B), FMath::Max(A, B) });
	}
	const int32 At = Lines.Num();
	FTuneLine& L = Number(LineName, Unit, FieldName, Step, Least, Most, Digits, [P, FieldName, Show] { return Show(P->Field(FieldName)); }, {});
	// The page keeps its lines in place once it is filled, so the line itself says whether every car shares it.
	L.Set = [this, P, FieldName, Hide, At](double V) { if (FMath::IsFinite(V)) P->SetField(FieldName, Hide(V), Lines[At].bAnyCar); };
	L.bSetup = true;
	return L;
}

FTuneLine& FTunePage::Number(const TCHAR* LineName, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, TFunction<double()> Get, TFunction<void(double)> Set)
{
	const int32 At = Lines.AddDefaulted();
	FTuneLine& L = Lines[At];
	L.Name = LineName; L.Key = Key; L.Get = Get; L.Tiny = Step * 0.05;
	if (Set) { L.Set = [Apply = MoveTemp(Set)](double V) { if (FMath::IsFinite(V)) Apply(V); }; if (Panel && !Key.IsNone() && Least != Most) Panel->LineBounds.Add(Key, { FMath::Min(Least, Most), FMath::Max(Least, Most) }); }
	L.Text = [Get, Digits, U = FString(Unit)] { return AsText(Get(), Digits, U); };
	L.Change = [this, At, Step, Least, Most](int32 Way)
	{
		// Land on round steps counted from the default, however often it was changed.
		const FTuneLine& Me = Lines[At];
		const double From = Me.Default.Get(0.0);
		Me.Set(FMath::Clamp(From + (FMath::RoundToDouble((Me.Get() - From) / Step) + Way) * Step, Least, Most));
	};
	L.Where = [Get, Least, Most] { return (Get() - Least) / FMath::Max(Most - Least, 1e-9); };
	L.Slide = [this, At, Step, Least, Most](double To)
	{
		// The same round steps as the keys, so a dragged line can land exactly on its default.
		const FTuneLine& Me = Lines[At];
		const double From = Me.Default.Get(0.0), Want = FMath::Lerp(Least, Most, FMath::Clamp(To, 0.0, 1.0));
		Me.Set(To <= 0.0 ? Least : To >= 1.0 ? Most : FMath::Clamp(From + FMath::RoundToDouble((Want - From) / Step) * Step, Least, Most));
	};
	return L;
}

FTuneLine& FTunePage::Choice(const TCHAR* LineName, FName Key, TFunction<TArray<FString>()> Options, TFunction<int32()> Get, TFunction<void(int32)> Set)
{
	FTuneLine& L = Lines.AddDefaulted_GetRef();
	L.Name = LineName; L.Key = Key;
	L.Get = [Get] { return (double)Get(); };
	if (Set)
	{
		L.Set = [Set](double V) { if (FMath::IsFinite(V)) Set(FMath::RoundToInt(FMath::Clamp(V, -1e9, 1e9))); };
		if (Panel && !Key.IsNone()) Panel->ChoiceCounts.Add(Key, [Options] { return Options().Num(); });
	}
	L.Text = [Options, Get] { const TArray<FString> All = Options(); const int32 I = Get(); return All.IsValidIndex(I) ? All[I] : FString(TEXT("-")); };
	L.Change = [Options, Get, Set](int32 Way) { if (const int32 N = Options().Num()) Set((Get() + Way + N) % N); };
	return L;
}

FTuneLine& FTunePage::Switch(const TCHAR* LineName, FName Key, TFunction<bool()> Get, TFunction<void(bool)> Set)
{
	FTuneLine& L = Lines.AddDefaulted_GetRef();
	L.Name = LineName; L.Key = Key; L.bSwitch = true;
	L.Get = [Get] { return Get() ? 1.0 : 0.0; };
	if (Set) L.Set = [Set](double V) { if (FMath::IsFinite(V)) Set(V > 0.5); };
	L.Text = [Get] { return FString(Get() ? TEXT("On") : TEXT("Off")); };
	L.Change = [Get, Set](int32) { Set(!Get()); };
	return L;
}

FTuneLine& FTunePage::Action(const TCHAR* LineName, TFunction<void()> Do, TFunction<FString()> Text)
{
	FTuneLine& L = Lines.AddDefaulted_GetRef();
	L.Name = LineName; L.Press = MoveTemp(Do);
	L.Text = Text ? MoveTemp(Text) : TFunction<FString()>([] { return FString(TEXT("Enter")); });
	return L;
}

// ---------------------------------------------------------------- numbers, cars and setups

double UTunePanel::Field(FName Name) const { const FFloatProperty* P = FloatField(Name); return P ? P->GetPropertyValue_InContainer(GetDefault<UBuggyTuning>()) : 0.0; }

double UTunePanel::PlainField(FName Name) const { const FFloatProperty* P = FloatField(Name); return P ? P->GetPropertyValue_InContainer(&UBuggyTuning::Plain()) : 0.0; }

static void ApplyChange(UBuggyTuning& Into, const FFloatProperty& Property, double Was, double Now)
{
	Property.SetPropertyValue_InContainer(&Into, FMath::Abs(Was) > 1e-6 ? Property.GetPropertyValue_InContainer(&Into) * Now / Was : Now);
}

void UTunePanel::PreviewChanges(FName Which, UBuggyTuning& Into) const
{
	if (Which == Showing) { AddChanges(Into); return; }
	const FSetups* Other = Cars.Find(Which);
	if (!Other || Other->Of[Setup].IsEmpty()) return;
	static TStrongObjectPtr<UBuggyTuning> Usual;
	if (!Usual) Usual.Reset(NewObject<UBuggyTuning>());
	FCarModel::Numbers(Which, 1, *Usual);
	for (const FTunePage& Q : Pages) for (const FTuneLine& L : Q.Lines)
	{
		if (!L.bSetup || L.bAnyCar) continue;
		if (const double* Value = Other->Of[Setup].Find(L.Key))
			if (const FFloatProperty* P = FloatField(L.Key)) ApplyChange(Into, *P, P->GetPropertyValue_InContainer(Usual.Get()), *Value);
	}
}

void UTunePanel::AddChanges(UBuggyTuning& Into) const
{
	for (const FTunePage& Page1 : Pages) for (const FTuneLine& L : Page1.Lines)
	{
		// The camera and other shared lines go straight to every car.
		const FFloatProperty* P = L.bSetup && !L.bAnyCar ? FloatField(L.Key) : nullptr;
		const double* Was = P ? Untouched.Find(L.Key) : nullptr;
		if (!Was || !Changed(L)) continue;
		ApplyChange(Into, *P, *Was, Field(L.Key));
	}
}

void UTunePanel::SetField(FName Name, double Value, bool bAnyCar)
{
	++Version;
	const FFloatProperty* P = FloatField(Name);
	if (!P) return;
	P->SetPropertyValue_InContainer(GetMutableDefault<UBuggyTuning>(), Value);
}

void UTunePanel::KeepSetup()
{
	TMap<FName, double>& Kept = Mine();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines)
	{
		// A new or fully upgraded car has fixed numbers. Only the shared lines, like the camera, can have changed there.
		if (!L.bSetup || (Car != 1 && !L.bAnyCar)) continue;
		if (Changed(L)) { Kept.Add(L.Key, Field(L.Key)); continue; }
		// A new version may come with just the number somebody had picked for themselves. It stays theirs, or it would go along with the next version's default. Only resetting a line takes it away.
		if (const double* Had = Kept.Find(L.Key); Had && FMath::Abs(*Had - Field(L.Key)) > FMath::Max(L.Tiny, 1e-4)) Kept.Remove(L.Key);
	}
}

void UTunePanel::UseNumbers()
{
	UBuggyTuning* T = GetMutableDefault<UBuggyTuning>();
	++Version;
	// Today's version of this car is what "default" means in the menu.
	FCarModel::Numbers(Showing, 1, *T);
	Untouched.Reset();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup && !L.Key.IsNone()) Untouched.Add(L.Key, Field(L.Key));
	for (FTunePage& P : Pages) for (FTuneLine& L : P.Lines) if (L.bSetup && L.Get) L.Default = L.Get();
	if (Car != 1) FCarModel::Numbers(Showing, Car, *T);
	const TMap<FName, double>& Kept = Mine();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup && (Car == 1 || L.bAnyCar)) if (const double* V = Kept.Find(L.Key)) SetField(L.Key, *V, L.bAnyCar);
}

void UTunePanel::PickCar(int32 Which)
{
	KeepSetup();
	Car = FMath::Clamp(Which, 0, 2);
	UseNumbers();
}

void UTunePanel::ShowVehicle(FName Which)
{
	if (Which == Showing) return;
	KeepSetup();
	Showing = Which;
	UseNumbers();
}

void UTunePanel::PickSetup(int32 Which)
{
	KeepSetup();
	Car = 1;
	Setup = (Which + 3) % 3;
	UseNumbers();
	Save();
	Say(FString::Printf(TEXT("Setup %d%s"), Setup + 1, Mine().Num() ? TEXT("") : TEXT(", all default")));
}

bool UTunePanel::CheckCars()
{
	const auto All = [] { FString S; const UBuggyTuning* T = GetDefault<UBuggyTuning>(); for (TFieldIterator<FProperty> P(T->GetClass()); P; ++P) { FString V; P->ExportTextItem_InContainer(V, T, nullptr, nullptr, PPF_None); S += P->GetName() + TEXT("=") + V + TEXT("\n"); } return S; };
	const FString Untouched1 = All();
	const double Was = Field("DriftAngle"), Cam = Field("CamDistance");
	SetField("DriftAngle", Was + 6, false); SetField("CamDistance", Cam + 1, true); // as if the player had changed something
	const FString Before = All();
	PickCar(0); const FString New = All(); const bool bView = FMath::IsNearlyEqual(Field("CamDistance"), Cam + 1, 0.001) && FMath::IsNearlyEqual(Field("DriftAngle"), Was, 0.001);
	PickCar(2); const FString Full = All(); PickCar(1);
	bool bGood = All() == Before && New != Before && Full != Before && New != Full && bView;
	PickSetup(1); bGood &= All() == Untouched1;
	PickSetup(0); bGood &= All() == Before;
	SetField("DriftAngle", Was, false); SetField("CamDistance", Cam, true);
	bGood &= All() == Untouched1;
	// Every other car has to leave the buggy's numbers exactly as they were, too.
	for (const FName Other : { FName("MonsterTruck"), FName("Motorcycle") }) { ShowVehicle(Other); bGood &= All() != Untouched1; PickCar(2); PickCar(1); ShowVehicle("Buggy"); bGood &= All() == Untouched1; }
	// A garage car keeps its level when setups change, and a change in F1 counts on top of the level.
	UBuggyTuning* Garage = NewObject<UBuggyTuning>();
	const auto Speed = [&] { FCarModel::Numbers("Buggy", 1, *Garage); FGameData::Get().Car("Buggy", { { "Engine", 3 } }).Drive(*Garage); AddChanges(*Garage); return Garage->TopSpeed; };
	const float Level3 = Speed(), Top = Field("TopSpeed");
	SetField("TopSpeed", Top * 1.1, false); bGood &= FMath::IsNearlyEqual(Speed(), Level3 * 1.1f, 0.01f);
	PickSetup(1); bGood &= FMath::IsNearlyEqual(Speed(), Level3, 0.001f);
	PickSetup(0); bGood &= FMath::IsNearlyEqual(Speed(), Level3 * 1.1f, 0.01f);
	SetField("TopSpeed", Top, false); bGood &= All() == Untouched1 && FMath::IsNearlyEqual(Speed(), Level3, 0.001f);
	UE_LOG(LogTemp, Display, TEXT("F1 menu: engine level 3 drives %.1f m/s, and still does after F2"), Level3);
	return bGood;
}

bool UTunePanel::Changed(const FTuneLine& L) const { return (!L.Key.IsNone() || (!L.bKeep && !L.Press && L.Set)) && L.Get && L.Default.IsSet() && FMath::Abs(L.Get() - L.Default.GetValue()) > L.Tiny; }

TArray<FTuneDifference> UTunePanel::Differences() const
{
	TArray<FTuneDifference> Out;
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (!L.bKeep && Changed(L)) Out.Add({ P.Name, L.Name, L.Text ? L.Text() : FString::SanitizeFloat(L.Get()), !L.bLive && ChangesRules(P, L) });
	return Out;
}

bool UTunePanel::ChangesRules(const FTunePage& P, const FTuneLine& L)
{
	if (!L.Change && !L.Slide && !L.Press) return false; // nobody can do anything with it
	if (L.bRules.IsSet()) return L.bRules.GetValue();
	// Race feel includes camera, sound and marks from several files. Only the actual driving and course settings affect play.
	if (P.Name == TEXT("Race feel")) return L.Key == "RaceFast" || L.Key == "RaceFeelBase" || L.Key == "RaceFeelReal" || L.Key == "RaceFeelLonger";
	// Pages for looks, sound, signs, menus and measuring. A new page changes the rules until it stands here, and single lines say it themselves with Looks() or Rules().
	static const TSet<FString> Harmless = { TEXT("Race extras"), TEXT("Race speed"), TEXT("Camera"), TEXT("Look around"), TEXT("Build view"), TEXT("Driver's view"), TEXT("World"), TEXT("Trees and plants"), TEXT("Desert"), TEXT("Snow"), TEXT("Maps"), TEXT("Strips"), TEXT("Every strip"), TEXT("Animals"), TEXT("Beside the road"),
		TEXT("Weapon sizes"), TEXT("Sound"), TEXT("Signs"), TEXT("Path lines"), TEXT("Title screen"), TEXT("Car pages"), TEXT("All upgrades"), TEXT("First hour"), TEXT("F1 menu"), TEXT("Engine & picture"), TEXT("Light & shadows"), TEXT("Fast mode"), TEXT("Loading & memory"), TEXT("Map speed"),
		TEXT("Speed test"), TEXT("What costs speed"), TEXT("Your rounds"), TEXT("Problems"), TEXT("Saved round"), TEXT("Achievements"), TEXT("Cloud saves"), TEXT("Airport look"), TEXT("Abandon Ship: what you see"), TEXT("Black Run: what you see"), TEXT("Moon: what you see"), TEXT("Final Boarding Call: the look"), TEXT("Down the Drain: the look") };
	return !Harmless.Contains(P.Name);
}

FString UTunePanel::PutBack(FName Key)
{
	for (FTunePage& P : Pages) for (FTuneLine& L : P.Lines) if (L.Key == Key && L.Set && Changed(L))
	{
		const FString Said = P.Name + TEXT(": ") + L.Name + TEXT(" = ") + (L.Text ? L.Text() : FString::SanitizeFloat(L.Get()));
		L.Set(L.Default.GetValue());
		return Said;
	}
	return FString();
}

// ---------------------------------------------------------------- start and end

FString UTunePanel::File() { FString Copy; if (FParse::Value(FCommandLine::Get(), TEXT("TuneFile="), Copy)) return Copy; return FSafeFile::Folder() / TEXT("DrivingTune.json"); }

UWorld* UTunePanel::World() const { return GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr; }
ABuggyPawn* UTunePanel::Buggy() const { const UWorld* W = World(); const APlayerController* C = W ? W->GetFirstPlayerController() : nullptr; return C ? Cast<ABuggyPawn>(C->GetPawn()) : nullptr; }

void UTunePanel::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FString Test;
	const TCHAR* Line = FCommandLine::Get();
	const bool bTest = FParse::Value(Line, TEXT("TrapTest="), Test) || FParse::Value(Line, TEXT("DriveTest="), Test) || FParse::Value(Line, TEXT("RoundTest="), Test) || FParse::Value(Line, TEXT("SpeedTest="), Test) || FParse::Value(Line, TEXT("WeaponTest="), Test) || FParse::Value(Line, TEXT("TowerTest="), Test) || FParse::Value(Line, TEXT("RaceTest="), Test) || FParse::Value(Line, TEXT("ProofTest="), Test) || FParse::Param(Line, TEXT("HiddenTest")) || FParse::Value(Line, TEXT("SpeedOff="), Test) || FParse::Value(Line, TEXT("SpeedOn="), Test);
	UBuggyTuning::Plain(); // remembers the untouched numbers before anything changes them
	FTunePageMaker::All().Sort([](const FTunePageMaker& A, const FTunePageMaker& B) { return A.Order < B.Order; });
	// Makers with the same name share a page, so any file can add lines to one that exists.
	TArray<FString> Names;
	for (const FTunePageMaker* M : FTunePageMaker::All()) Names.AddUnique(M->Name);
	Pages.SetNum(Names.Num()); // all at once: lines remember which page they are on
	for (const FTunePageMaker* M : FTunePageMaker::All())
	{
		FTunePage& P = Pages[Names.Find(M->Name)];
		const bool bFirst = P.Name.IsEmpty();
		if (bFirst) { P.Name = M->Name; P.Order = M->Order; P.Shown = M->Shown; P.Panel = this; }
		else if (!M->Shown) P.Shown = {}; // it shows whenever one of its makers does
		M->Fill(P, *this);
	}
	for (FTunePage& P : Pages) for (FTuneLine& L : P.Lines) if (!L.Default.IsSet() && L.Get) L.Default = L.Get();
	for (FTunePage& P : Pages) P.Group = FTuneGroups::Of(P);
	if (IsRunningCommandlet() || !FSlateApplication::IsInitialized()) return;
	Last = FPlatformTime::Seconds();
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UTunePanel::Tick));
	// A test with a copy of somebody's file reads it and never writes.
	FString Copy;
	if (FParse::Value(Line, TEXT("TuneFile="), Copy)) Load();
	if (bTest) return;
	// Tests of the menus want the menu, but neither the player's numbers nor to change them.
	bGuest = FParse::Value(Line, TEXT("MenuTest="), Test);
	if (!bGuest) Load();
	Keys = MakeShared<FTuneKeys>(this);
	FSlateApplication::Get().RegisterInputPreProcessor(Keys);
	Deactivates = FCoreDelegates::ApplicationWillDeactivateDelegate.AddWeakLambda(this, [this]
	{
		Hand = {};
		if (Panel) { Panel->Held = Panel->Under = {}; Panel->Flow = Panel->FlowNext = 0.f; }
	});
}

void UTunePanel::Deinitialize()
{
	if (Deactivates.IsValid()) { FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(Deactivates); Deactivates.Reset(); }
	if (Keys && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Keys);
	if (Ticker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	Keys.Reset(); Panel.Reset(); Note.Reset(); Frames.Reset(); Pages.Reset();
	TuningBounds.Reset(); LineBounds.Reset(); ChoiceCounts.Reset();
	Super::Deinitialize();
}

bool UTunePanel::Tick(float)
{
	const double Now = FPlatformTime::Seconds();
	if (FPhoneSleep::SleepIdle() && !bOpen && !Note && Frames.IsEmpty())
	{
		if (Now < NextIdleTick) return true;
		NextIdleTick = Now + 0.25;
		Last = Now;
		return true;
	}
	const FFrameCost::FScope Cost(FFrameCost::Telemetry);
	const float Dt = FMath::Min(float(Now - Last), 0.1f);
	Last = Now;
	for (const TFunction<void(float)>& F : Frames) F(Dt);
	if (bOpen) RollOn(Dt);
	if (Note && Now > NoteUntil)
	{
		if (UGameViewportClient* View = GetGameInstance()->GetGameViewportClient()) View->RemoveViewportWidgetContent(Note.ToSharedRef());
		Note.Reset();
	}
	if (bOpen && Panel && Panel->SaveAfter > 0. && Now >= Panel->SaveAfter && Panel->Held.Part == ETunePart::None)
	{
		Panel->SaveAfter = 0.;
		if (bUnsaved) { bUnsaved = false; Save(); }
	}
	if (bOpen && Panel && Now >= NextStep && (Panel->Held.Part == ETunePart::Less || Panel->Held.Part == ETunePart::More))
	{
		NextStep = Now + 0.06;
		ChangeLine(Panel->Held.Index, Panel->Held.Part == ETunePart::More ? 1 : -1);
	}
	return true;
}

// ---------------------------------------------------------------- keys

TArray<int32> UTunePanel::ShownPages() const
{
	TArray<int32> List;
	for (int32 i = 0; i < Pages.Num(); ++i) if (!Pages[i].Shown || Pages[i].Shown(World())) List.Add(i);
	return List;
}

TArray<int32> UTunePanel::ShownLines(int32 Which) const
{
	TArray<int32> List;
	if (Pages.IsValidIndex(Which)) for (int32 i = 0; i < Pages[Which].Lines.Num(); ++i) if (Shows(Pages[Which].Lines[i])) List.Add(i);
	return List;
}

TArray<int32> UTunePanel::Walk() const
{
	const TArray<int32> Shown = ShownPages();
	if (!bGroups) return Shown;
	TArray<int32> List;
	for (uint8 G = 0; G <= (uint8)ETuneGroup::More; ++G) for (const int32 i : Shown) if (Pages[i].Group == (ETuneGroup)G) List.Add(i);
	return List;
}

void UTunePanel::Turn(int32 Way)
{
	const TArray<int32> List = Walk();
	if (List.IsEmpty()) return;
	const int32 At = FMath::Max(List.Find(Page), 0);
	Page = List[(At + Way + List.Num()) % List.Num()];
	Picked = 0;
	if (Panel) Panel->Home();
}

void UTunePanel::PickGroup(ETuneGroup Group)
{
	StopSearch();
	if (Pages.IsValidIndex(Page) && Pages[Page].Group == Group) return;
	int32 To = INDEX_NONE, Newest = MAX_int32;
	for (const int32 i : ShownPages())
	{
		if (Pages[i].Group != Group) continue;
		const int32 Ago = Recent.Find(Pages[i].Name);
		if (To == INDEX_NONE) To = i;
		if (Ago != INDEX_NONE && Ago < Newest) { Newest = Ago; To = i; }
	}
	if (To == INDEX_NONE) return;
	Page = To; Picked = 0;
	if (Panel) Panel->Home();
}

void UTunePanel::Reset(FTuneLine& L) { if (!L.Key.IsNone() && L.Set && L.Default.IsSet()) L.Set(L.Default.GetValue()); }

bool& UTunePanel::KeysOn()
{
	static bool bOn = !UPlayLog::ForFriends() || FParse::Param(FCommandLine::Get(), TEXT("F1"));
	return bOn;
}

bool UTunePanel::Key(const FKey& K, bool bRepeat)
{
	if (!KeysOn() && (K == EKeys::F1 || K == EKeys::F2)) return true; // taken anyway, or Unreal's own F1 and F2 would answer
	if (K == EKeys::F1) { if (!bRepeat) Open(!bOpen); return true; }
	if (K == EKeys::F2) { if (!bRepeat) PickSetup(Setup + 1); return true; }
	if (!bOpen || !Pages.IsValidIndex(Page)) return false;
	const bool bPad = K.IsGamepadKey();
	if (bPad && !KeysOn()) return false;
	if (Panel) { Panel->bPadHints = bPad; if (!bPad) Panel->PadDirection = FKey(); }
	if (K == EKeys::Gamepad_FaceButton_Right) { if (!bRepeat) Open(false); return true; }
	const FKey Nav = K == EKeys::Gamepad_DPad_Up ? EKeys::Up : K == EKeys::Gamepad_DPad_Down ? EKeys::Down :
		K == EKeys::Gamepad_DPad_Left ? EKeys::Left : K == EKeys::Gamepad_DPad_Right ? EKeys::Right :
		K == EKeys::Gamepad_LeftShoulder ? EKeys::PageUp : K == EKeys::Gamepad_RightShoulder ? EKeys::PageDown :
		K == EKeys::Gamepad_FaceButton_Bottom ? EKeys::Enter : K;
	if (bPad && Nav == K) return false;
	if (bPad && Panel)
	{
		if (!bRepeat)
		{
			Panel->PadDirection = Nav; Panel->PadSince = FPlatformTime::Seconds();
			Panel->PadPage = Page; Panel->PadLine = bSearching ? PickedFound : Picked;
		}
		else if (Panel->PadDirection != Nav || Panel->PadPage != Page ||
			((Nav == EKeys::Left || Nav == EKeys::Right) && Panel->PadLine != (bSearching ? PickedFound : Picked))) return true;
		if (bSearching)
		{
			if (Nav == EKeys::Up || Nav == EKeys::Down || Nav == EKeys::Left || Nav == EKeys::Right || Nav == EKeys::Enter)
			{
				const auto View = Panel;
				TGuardValue<bool> Navigating(View->bPadSearch, true);
				Type(Nav, 0, false, bRepeat);
				return true;
			}
			StopSearch();
		}
	}
	if (bFromSearch)
	{
		bFromSearch = false;
		if (Nav == EKeys::BackSpace && bGroups) { StartSearch(Typed); return true; }
	}
	TArray<FTuneLine>& Lines = Pages[Page].Lines;
	if (Nav == EKeys::Tab || Nav == EKeys::PageDown || Nav == EKeys::PageUp) { if (!bRepeat) Turn(Nav == EKeys::PageUp ? -1 : 1); return true; }
	const TArray<int32> Seen = ShownLines(Page);
	if (Seen.IsEmpty()) return bPad;
	int32 At = Seen.Find(Picked);
	if (At == INDEX_NONE) { At = 0; Picked = Seen[0]; } // the picked one went with its race
	FTuneLine& L = Lines[Picked];
	if (Nav == EKeys::Up || Nav == EKeys::Down) { At = (At + (Nav == EKeys::Up ? Seen.Num() - 1 : 1)) % Seen.Num(); Picked = Seen[At]; if (Panel) Panel->Follow(At); return true; }
	if (Nav == EKeys::Left || Nav == EKeys::Right)
	{
		if (!(bPad && bRepeat && L.bSwitch)) ChangeLine(Picked, Nav == EKeys::Right ? 1 : -1);
		return true;
	}
	// Never let Enter through while the menu is open: in a round it would start the wave.
	if (Nav == EKeys::Enter)
	{
		if (!bRepeat && L.Press) { Tell(L); const TFunction<void()> Do = L.Press; Do(); }
		else if (bPad && !bRepeat && L.Change && !L.Slide) ChangeLine(Picked, 1);
		return true;
	}
	if (Nav == EKeys::Delete) { ResetLine(Picked); return true; }
	if (Nav == EKeys::BackSpace)
	{
		PickCar(1);
		for (FTunePage& P : Pages) for (FTuneLine& One : P.Lines) if (!One.bKeep) Reset(One);
		Save();
		Say(FString::Printf(TEXT("Setup %d is back to default"), Setup + 1));
		return true;
	}
	return false;
}

// ---------------------------------------------------------------- the search

void UTunePanel::Use(int32 Which)
{
	if (!Pages.IsValidIndex(Which)) return;
	const FString Its = Pages[Which].Name;
	if (Recent.Num() && Recent[0] == Its) return;
	Recent.Remove(Its);
	Recent.Insert(Its, 0);
	if (Recent.Num() > 12) Recent.SetNum(12);
}

void UTunePanel::ForgetRecent() { Recent.Reset(); Save(); }

void UTunePanel::StartSearch(const FString& With)
{
	bSearching = true; bFromSearch = false;
	Typed = With;
	Search();
}

void UTunePanel::StopSearch()
{
	if (bSearching && Panel) Panel->Home();
	bSearching = bFromSearch = false;
	Typed.Reset(); Found.Reset(); Elsewhere.Reset();
	PickedFound = 0;
}

void UTunePanel::Search()
{
	Found.Reset(); Elsewhere.Reset();
	PickedFound = 0;
	if (Panel) Panel->Home();
	// Names never change while the game runs, so they are made plain once.
	if (PlainPages.Num() != Pages.Num())
	{
		PlainPages.Reset(); PlainLines.Reset();
		for (const FTunePage& P : Pages)
		{
			PlainPages.Add(FTuneGroups::Plain(P.Name));
			TArray<FString>& All = PlainLines.AddDefaulted_GetRef();
			for (const FTuneLine& L : P.Lines) All.Add(FTuneGroups::Plain(L.Name));
		}
	}
	const TArray<int32> Shown = Walk();
	// The pages used last come first, then the others as they stand in the menu.
	TArray<int32> Sorted;
	for (const FString& Its : Recent) if (const int32 i = Pages.IndexOfByPredicate([&Its](const FTunePage& P) { return P.Name == Its; }); Shown.Contains(i)) Sorted.Add(i);
	const int32 Used = Sorted.Num();
	TArray<FString> Words;
	FTuneGroups::Plain(Typed).ParseIntoArray(Words, TEXT(" "));
	if (Words.IsEmpty()) { for (int32 i = 0; i < Used; ++i) Found.Add({ Sorted[i], INDEX_NONE }); return; }
	for (const int32 i : Shown) Sorted.AddUnique(i);
	const auto PageFits = [&](int32 i) { for (const FString& W : Words) if (!PlainPages[i].Contains(W, ESearchCase::CaseSensitive)) return false; return true; };
	// Some of the words may be the page's: "camera height" finds the height on the page Camera.
	const auto LineFits = [&](int32 i, int32 n)
	{
		bool bOwn = false;
		if (!Shows(Pages[i].Lines[n])) return false;
		for (const FString& W : Words)
		{
			const bool bHere = PlainLines[i][n].Contains(W, ESearchCase::CaseSensitive);
			if (!bHere && !PlainPages[i].Contains(W, ESearchCase::CaseSensitive)) return false;
			bOwn |= bHere;
		}
		return bOwn;
	};
	for (const int32 i : Sorted) if (PageFits(i)) Found.Add({ i, INDEX_NONE });
	// On each page, lines that begin with what is typed stand first: "height" is rather "Height" than "this much of your distance and height".
	const auto Begins = [&](int32 i, int32 n) { return Words.ContainsByPredicate([&](const FString& W) { return PlainLines[i][n].StartsWith(W, ESearchCase::CaseSensitive); }); };
	for (const int32 i : Sorted) for (const bool bFirst : { true, false }) for (int32 n = 0; n < Pages[i].Lines.Num(); ++n) if (LineFits(i, n) && Begins(i, n) == bFirst) Found.Add({ i, n });
	for (int32 i = 0; i < Pages.Num(); ++i)
	{
		if (Shown.Contains(i)) continue;
		bool bFits = PageFits(i);
		for (int32 n = 0; n < Pages[i].Lines.Num() && !bFits; ++n) bFits = LineFits(i, n);
		if (bFits) Elsewhere.Add(Pages[i].Name);
	}
}

void UTunePanel::OpenFound(int32 Which)
{
	if (!Found.IsValidIndex(Which)) return;
	const FTuneFound To = Found[Which];
	// Its page may have gone in the meantime, with the round or the race.
	if (!ShownPages().Contains(To.Page) || (To.Line != INDEX_NONE && !Shows(Pages[To.Page].Lines[To.Line]))) { Search(); return; }
	const FString Was = Typed;
	StopSearch();
	Page = To.Page; Picked = FMath::Max(To.Line, 0);
	Use(Page);
	if (Panel) Panel->Follow(FMath::Max(ShownLines(Page).Find(Picked), 0));
	Typed = Was; bFromSearch = true;
}

bool UTunePanel::Type(const FKey& K, uint32 Letter, bool bControl, bool bRepeat)
{
	if (!bOpen || !bGroups) return false;
	if (Panel && !Panel->bPadSearch && !K.IsGamepadKey()) Panel->bPadHints = false;
	if (!bSearching)
	{
		if (K != EKeys::F || !bControl) return false;
		if (!bRepeat) StartSearch(FString());
		return true;
	}
	// Pad navigation is translated in Key. Sticks and triggers keep driving.
	if (K.IsGamepadKey()) return false;
	for (const FKey& F : { EKeys::F1, EKeys::F2, EKeys::F3, EKeys::F4, EKeys::F5, EKeys::F6, EKeys::F7, EKeys::F8, EKeys::F9, EKeys::F10, EKeys::F11, EKeys::F12 }) if (K == F) return false;
	if (K == EKeys::Escape) { StopSearch(); return true; }
	// On to the next page, as without the search.
	if (K == EKeys::Tab || K == EKeys::PageDown || K == EKeys::PageUp) { StopSearch(); return false; }
	if (K == EKeys::BackSpace) { if (Typed.Len()) { if (bControl) Typed.Reset(); else Typed = Typed.LeftChop(1); Search(); } return true; }
	if (K == EKeys::Enter) { if (!bRepeat) OpenFound(PickedFound); return true; }
	if (K == EKeys::Up || K == EKeys::Down)
	{
		if (Found.Num()) { PickedFound = (PickedFound + (K == EKeys::Up ? Found.Num() - 1 : 1)) % Found.Num(); if (Panel) Panel->Follow(PickedFound); }
		return true;
	}
	if (K == EKeys::Left || K == EKeys::Right || K == EKeys::Delete)
	{
		// A line that was found can be changed and reset right here.
		if (!Found.IsValidIndex(PickedFound) || Found[PickedFound].Line == INDEX_NONE) return true;
		const FTuneFound On = Found[PickedFound];
		if (!ShownPages().Contains(On.Page) || !Shows(Pages[On.Page].Lines[On.Line])) { Search(); return true; }
		const TGuardValue<int32> Its(Page, On.Page);
		if (K == EKeys::Delete) ResetLine(On.Line);
		else if (!(Panel && Panel->bPadHints && bRepeat && Pages[Page].Lines[On.Line].bSwitch)) ChangeLine(On.Line, K == EKeys::Right ? 1 : -1);
		return true;
	}
	const TCHAR C = (TCHAR)Letter;
	if (bControl || C < 32 || !FChar::IsPrint(C) || Typed.Len() >= 40 || (C == TEXT(' ') && Typed.IsEmpty())) return true;
	Typed.AppendChar(FChar::ToLower(C));
	Search();
	return true;
}

void UTunePanel::ChangeLine(int32 Line, int32 Way)
{
	if (!Pages.IsValidIndex(Page) || !Pages[Page].Lines.IsValidIndex(Line)) return;
	FTuneLine& L = Pages[Page].Lines[Line];
	if (Locked(L)) { Say(TEXT("Only today's version of a car can be changed")); return; }
	if (!L.Change) return;
	Tell(L);
	// Accelerate sliders only. A switch still changes once and a choice moves by one.
	if (Panel && Panel->bPadHints && L.Slide && (Panel->PadDirection == EKeys::Left || Panel->PadDirection == EKeys::Right))
		Way *= FMath::Clamp(1 + int32((FPlatformTime::Seconds() - Panel->PadSince) / .6), 1, 8);
	L.Change(Way);
	if (L.Key.IsNone()) return;
	// Holding a button changes a line many times a second. The file only needs the last one.
	if (Panel && Panel->bPadHints) { bUnsaved = true; Panel->SaveAfter = FPlatformTime::Seconds() + .28; }
	else if (Panel && Panel->Held.Part != ETunePart::None) bUnsaved = true;
	else Save();
}

void UTunePanel::ResetLine(int32 Line)
{
	if (!Pages.IsValidIndex(Page) || !Pages[Page].Lines.IsValidIndex(Line) || Locked(Pages[Page].Lines[Line])) return;
	const FTuneLine& L = Pages[Page].Lines[Line]; if (L.Set && L.Default.IsSet() && !L.bCareful) L.Set(L.Default.GetValue()); // also for lines that aren't saved
	Save();
}

// ---------------------------------------------------------------- mouse

bool UTunePanel::HasMouse() const { return bOpen && Panel && (Panel->Under.Part != ETunePart::None || Panel->Held.Part != ETunePart::None); }

void UTunePanel::SlideTo(const FVector2D& At)
{
	const FTuneSpot Held = Panel->Held;
	const FVector2f To = Panel->Share(Held, At);
	if (Held.Part == ETunePart::Scroll) Panel->ScrollTo(To.Y);
	if (Held.Part != ETunePart::Slider || !Pages[Page].Lines.IsValidIndex(Held.Index)) return;
	Tell(Pages[Page].Lines[Held.Index]);
	Pages[Page].Lines[Held.Index].Slide(To.X);
	bUnsaved = true;
}

bool UTunePanel::MouseDown(const FVector2D& At, const FKey& Button)
{
	if (!bOpen || !Panel || !Pages.IsValidIndex(Page)) return false;
	const FTuneSpot S = Panel->Find(At);
	if (S.Part == ETunePart::None)
	{
		// Beside the menu, that's the game's. Whoever clicks there wants to play and not to type.
		if (Panel->Held.Part == ETunePart::None) StopSearch();
		return Panel->Held.Part != ETunePart::None;
	}
	bFromSearch = false;
	if (Button != EKeys::LeftMouseButton) return true;
	Panel->bPadHints = false;
	Panel->Under = Panel->Held = S;
	TArray<FTuneLine>& Lines = Pages[Page].Lines;
	if (S.Part >= ETunePart::Row && S.Part <= ETunePart::Reset) Picked = S.Index;
	switch (S.Part)
	{
	case ETunePart::Tab: Use(S.Index); if (Page != S.Index) { Page = S.Index; Picked = 0; Panel->Home(); } break;
	case ETunePart::Group: PickGroup((ETuneGroup)S.Index); break;
	case ETunePart::Search: if (!bSearching) StartSearch(FString()); break;
	case ETunePart::Found: OpenFound(S.Index); break;
	case ETunePart::Slider:
		if (Locked(Lines[S.Index])) { Say(TEXT("Only today's version of a car can be changed")); Panel->Held = { ETunePart::Panel }; break; }
		SlideTo(At);
		break;
	case ETunePart::Scroll: SlideTo(At); break;
	case ETunePart::Less: case ETunePart::More: ChangeLine(S.Index, S.Part == ETunePart::More ? 1 : -1); NextStep = FPlatformTime::Seconds() + 0.4; break;
	case ETunePart::Value: if (Lines[S.Index].Press) { Tell(Lines[S.Index]); const TFunction<void()> Do = Lines[S.Index].Press; Do(); } else ChangeLine(S.Index, 1); break;
	case ETunePart::Reset: ResetLine(S.Index); break;
	case ETunePart::ResetPage:
		for (FTuneLine& L : Lines) if (!L.bKeep && !Locked(L) && Shows(L)) Reset(L);
		Save();
		Say(FString::Printf(TEXT("%s is back to default"), *Pages[Page].Name));
		break;
	case ETunePart::Close: Open(false); break;
	default: break;
	}
	return true;
}

bool UTunePanel::MouseUp(const FKey& Button)
{
	if (!Panel || Button != EKeys::LeftMouseButton || Panel->Held.Part == ETunePart::None) return false;
	Panel->Held = {};
	if (bUnsaved) { bUnsaved = false; Save(); }
	return true;
}

bool UTunePanel::MouseMove(const FVector2D& At)
{
	if (!bOpen || !Panel) return false;
	Panel->Under = Panel->Find(At);
	if (Panel->Held.Part == ETunePart::Slider || Panel->Held.Part == ETunePart::Scroll) SlideTo(At);
	return false; // the cursor itself still has to move
}

bool UTunePanel::Wheel(const FVector2D& At, float Clicks)
{
	if (!bOpen || !Panel) return false;
	Panel->bPadHints = false;
	const FTuneSpot S = Panel->Find(At);
	if (S.Part == ETunePart::None) return false;
	const int32 Way = Clicks > 0.f ? 1 : -1;
	const bool bLine = S.Part >= ETunePart::Slider && S.Part <= ETunePart::Value && Pages[Page].Lines.IsValidIndex(S.Index);
	if (bLine && Pages[Page].Lines[S.Index].Change && !Pages[Page].Lines[S.Index].bCareful) { Picked = S.Index; ChangeLine(S.Index, Way); }
	else if (S.Part != ETunePart::Tab || !Panel->ScrollTabs(-Way)) Panel->ScrollBy(-3.f * Way);
	return true;
}

FString UTunePanel::ShowPage(int32 Which)
{
	const TArray<int32> List = ShownPages();
	if (!List.IsValidIndex(Which)) { if (bOpen) Open(false); return FString(); }
	if (!bOpen) Open(true);
	Page = List[Which]; Picked = 0;
	if (Panel) Panel->Home();
	return Pages[Page].Name;
}

bool UTunePanel::CheckMouse(FString& Said)
{
	// Only what's on screen right now, on the page that's open. Buttons that do something in the game are left out.
	if (!bOpen || !Panel) { Said = TEXT("the menu isn't open"); return false; }
	int32 Good = 0;
	TArray<FString> Bad;
	const auto Click = [this](ETunePart Part, int32 i) { FVector2D At; if (!Panel->Middle(Part, i, At)) return false; const bool bMine = MouseDown(At, EKeys::LeftMouseButton); return MouseUp(EKeys::LeftMouseButton) && bMine; };
	for (int32 i = 0; i < Pages[Page].Lines.Num(); ++i)
	{
		const FTuneLine& L = Pages[Page].Lines[i];
		FVector2D At;
		if (L.Press || !L.Change || !L.Get || L.Key.IsNone() || Locked(L) || L.bKeep || !Panel->Middle(L.Slide ? ETunePart::Slider : ETunePart::Value, i, At)) continue;
		const double Was = L.Get();
		bool bOk = true;
		if (L.Slide)
		{
			bOk &= Click(ETunePart::Slider, i) && FMath::Abs(L.Where() - 0.5) < 0.2;
			const double Half = L.Get();
			bOk &= Click(ETunePart::More, i) && L.Get() > Half;
			bOk &= Click(ETunePart::Less, i) && Click(ETunePart::Less, i) && L.Get() < Half;
			const double Low = L.Get();
			bOk &= Wheel(At, 1.f) && L.Get() > Low;
		}
		else bOk &= Click(ETunePart::Value, i) && L.Get() != Was;
		L.Set(Was);
		bOk &= FMath::Abs(L.Get() - Was) <= L.Tiny + 0.01 * FMath::Abs(Was) && Picked == i;
		if (bOk) ++Good; else Bad.Add(L.Name);
	}
	FVector2D Beside;
	Panel->Middle(ETunePart::Panel, 0, Beside);
	if (MouseDown(Beside - FVector2D(3000, 0), EKeys::LeftMouseButton)) Bad.Add(TEXT("a click beside the menu")); // that one belongs to the game
	Said = FString::Printf(TEXT("%s: %d lines work with the mouse%s%s"), *Pages[Page].Name, Good, Bad.Num() ? TEXT(", but not: ") : TEXT(""), *FString::Join(Bad, TEXT(", ")));
	return Bad.IsEmpty();
}

// ---------------------------------------------------------------- the file

void UTunePanel::Load()
{
	const FString Main = File();
	const auto HasTuneData = [](const TSharedPtr<FJsonObject>& O)
	{
		return O && (O->HasField(TEXT("setups")) || O->HasField(TEXT("changed")) || O->HasField(TEXT("setup")) || O->HasField(TEXT("cars")) || O->HasField(TEXT("other")));
	};
	TSharedPtr<FJsonObject> Root;
	const FString New = Main + TEXT(".new");
	for (const FString& Candidate : { Main, New, Main + TEXT(".copy") })
	{
		FString Text;
		TSharedPtr<FJsonObject> Parsed;
		if (FFileHelper::LoadFileToString(Text, *Candidate) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Parsed) && HasTuneData(Parsed))
		{
			Root = Parsed;
			if (Candidate == Main && IFileManager::Get().FileExists(*New)) IFileManager::Get().Delete(*New);
			break;
		}
	}
	if (!Root) return;
	const auto Read = [this](const TSharedPtr<FJsonObject>& From, TMap<FName, double>& To, bool bClampTuning)
	{
		for (const auto& V : From->Values)
		{
			if (V.Key.IsEmpty() || V.Key.Len() >= NAME_SIZE || !V.Value) continue;
			const TSharedPtr<FJsonObject>* Entry = nullptr;
			double N = 0.0;
			if (!V.Value->TryGetObject(Entry) || !Entry || !(*Entry) || !(*Entry)->TryGetNumberField(TEXT("value"), N) || !FMath::IsFinite(N)) continue;
			const FName Key(*FString(V.Key));
			if (bClampTuning)
			{
				if (const TPair<double, double>* Bounds = TuningBounds.Find(Key)) N = FMath::Clamp(N, Bounds->Key, Bounds->Value);
				else N = FMath::Clamp(N, -1e12, 1e12);
			}
			To.Add(Key, N);
		}
	};
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	const TSharedPtr<FJsonObject>* One = nullptr;
	// The first version of this file only knew one setup, called "changed".
	if (Root->TryGetArrayField(TEXT("setups"), List)) { for (int32 i = 0; i < FMath::Min(List->Num(), 3); ++i) if ((*List)[i] && (*List)[i]->TryGetObject(One) && One && *One) Read(*One, Cars.FindOrAdd("Buggy").Of[i], true); }
	else if (Root->TryGetObjectField(TEXT("changed"), One) && One && *One) Read(*One, Cars.FindOrAdd("Buggy").Of[0], true);
	double Which = 1.0;
	if (!Root->TryGetNumberField(TEXT("setup"), Which) || !FMath::IsFinite(Which)) Which = 1.0;
	Setup = FMath::Clamp(FMath::RoundToInt(FMath::Clamp(Which, 1.0, 3.0)) - 1, 0, 2);
	if (Root->TryGetObjectField(TEXT("cars"), One) && One && *One)
		for (const auto& Pair : (*One)->Values)
		{
			if (Pair.Key.IsEmpty() || Pair.Key.Len() >= NAME_SIZE || !Pair.Value) continue;
			if (const TArray<TSharedPtr<FJsonValue>>* Three = nullptr; Pair.Value->TryGetArray(Three))
				for (int32 i = 0; i < FMath::Min(Three->Num(), 3); ++i) if (const TSharedPtr<FJsonObject>* Values = nullptr; (*Three)[i] && (*Three)[i]->TryGetObject(Values) && Values && *Values) Read(*Values, Cars.FindOrAdd(FName(*FString(Pair.Key))).Of[i], true);
		}
	if (Root->TryGetArrayField(TEXT("recent"), List))
	{
		Recent.Reset();
		for (const TSharedPtr<FJsonValue>& V : *List) if (FString Its; V && V->TryGetString(Its) && Recent.Num() < 12 && Pages.ContainsByPredicate([&Its](const FTunePage& P) { return P.Name == Its; })) Recent.AddUnique(Its);
	}
	UseNumbers();
	TMap<FName, double> Others;
	if (Root->TryGetObjectField(TEXT("other"), One) && One && *One) Read(*One, Others, false);
	for (FTunePage& P : Pages) for (FTuneLine& L : P.Lines) if (!L.bSetup && !L.Key.IsNone() && L.Set) if (const double* V = Others.Find(L.Key))
	{
		// Only what comes from the file is held to what the line allows. A choice list that is empty right now is skipped rather than unclamped.
		if (const TPair<double, double>* Bounds = LineBounds.Find(L.Key)) L.Set(FMath::Clamp(*V, Bounds->Key, Bounds->Value));
		else if (const TFunction<int32()>* Options = ChoiceCounts.Find(L.Key)) { if (const int32 Count = (*Options)(); Count > 0) L.Set(FMath::Clamp(*V, 0.0, double(Count - 1))); }
		else if (L.bSwitch) L.Set(FMath::Clamp(*V, 0.0, 1.0));
		else L.Set(FMath::Clamp(*V, -1e12, 1e12));
	}
}

void UTunePanel::Save()
{
	KeepSetup();
	if (!Keys || bGuest) return; // tests never write the player's file
	// Only what differs from the default is kept, so everything else follows a new version's defaults.
	const auto Entry = [this](const FTuneLine& L, double Raw, const FString& Now)
	{
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		One->SetStringField(TEXT("name"), L.Name);
		if (!Now.IsEmpty()) One->SetStringField(TEXT("shown"), Now);
		One->SetNumberField(TEXT("value"), Raw);
		return One;
	};
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("note"), TEXT("Written by the F1 menu. In the setups, 'value' is the number for BuggyTuning.h. 'shown' is what the menu says."));
	Root->SetNumberField(TEXT("setup"), Setup + 1);
	const auto Three = [&](FName Which)
	{
		TArray<TSharedPtr<FJsonValue>> List;
		for (int32 i = 0; i < 3; ++i)
		{
			const TSharedRef<FJsonObject> Values = MakeShared<FJsonObject>();
			for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup) if (const double* V = Cars.FindOrAdd(Which).Of[i].Find(L.Key)) Values->SetObjectField(L.Key.ToString(), Entry(L, *V, i == Setup && Car == 1 && Which == Showing ? L.Text() : FString()));
			List.Add(MakeShared<FJsonValueObject>(Values));
		}
		return List;
	};
	// The buggy keeps its old place in the file, so an older version still finds it.
	Root->SetArrayField(TEXT("setups"), Three("Buggy"));
	const TSharedRef<FJsonObject> Rest = MakeShared<FJsonObject>();
	TArray<FName> Known; Cars.GetKeys(Known);
	for (const FName K : Known) if (K != "Buggy" && (Cars[K].Of[0].Num() || Cars[K].Of[1].Num() || Cars[K].Of[2].Num())) Rest->SetArrayField(K.ToString(), Three(K));
	Root->SetObjectField(TEXT("cars"), Rest);
	const TSharedRef<FJsonObject> Others = MakeShared<FJsonObject>();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (!L.bSetup && !L.Key.IsNone() && Changed(L)) Others->SetObjectField(L.Key.ToString(), Entry(L, L.Get(), L.Text()));
	Root->SetObjectField(TEXT("other"), Others);
	// Older versions of the game skip this one.
	TArray<TSharedPtr<FJsonValue>> Last12;
	for (const FString& Its : Recent) Last12.Add(MakeShared<FJsonValueString>(Its));
	if (Last12.Num()) Root->SetArrayField(TEXT("recent"), Last12);
	FString Json, Back;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	// Written beside it first and read back, so a crash in the middle never leaves half a file, which would lose every value.
	IFileManager& Files = IFileManager::Get();
	const FString Main = File(), New = Main + TEXT(".new");
	if (!FFileHelper::SaveStringToFile(Json, *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !FFileHelper::LoadFileToString(Back, *New) || Back != Json)
	{
		Files.Delete(*New);
		UE_LOG(LogTemp, Error, TEXT("Cannot save %s"), *Main);
		return;
	}
	// Unreal takes the old file away before it moves the new one there. If that fails halfway, .new is the only one with these values, so it stays for the next start.
	if (!Files.Move(*Main, *New)) { UE_LOG(LogTemp, Error, TEXT("Cannot save %s"), *Main); return; }
	Files.Copy(*(Main + TEXT(".copy")), *Main);
}

// ---------------------------------------------------------------- looks

void UTunePanel::Say(const FString& What, float Seconds)
{
	UGameViewportClient* View = GetGameInstance()->GetGameViewportClient();
	NoteText = What; NoteUntil = FPlatformTime::Seconds() + Seconds;
	if (Note || !View) return;
	const TWeakObjectPtr<UTunePanel> Me(this);
	Note = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(FMargin(0, 150, 0, 0)).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.03f, 0.055f, 0.86f)).Padding(FMargin(28, 12))
		[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 22)).ColorAndOpacity(FLinearColor(1.f, 0.72f, 0.1f)).Text_Lambda([Me] { return FText::FromString(Me.IsValid() ? Me->NoteText : FString()); }) ]
	];
	View->AddViewportWidgetContent(Note.ToSharedRef(), 101);
}

void UTunePanel::Open(bool bOn)
{
	if (!bOn && bUnsaved) { bUnsaved = false; Save(); }
	Hand = {};
	if (Panel) { Panel->Held = Panel->Under = {}; Panel->Flow = Panel->FlowNext = 0.f; }
	bOpen = bOn;
	StopSearch();
	if (bOn && !ShownPages().Contains(Page)) { Page = ShownPages().Num() ? ShownPages()[0] : 0; Picked = 0; }
	Draw();
}

void UTunePanel::Draw()
{
	UGameViewportClient* View = GetGameInstance()->GetGameViewportClient();
	if (!View) return;
	if (Panel) View->RemoveViewportWidgetContent(Panel.ToSharedRef());
	Panel.Reset();
	if (!bOpen || !Pages.IsValidIndex(Page)) return;

	SAssignNew(Panel, STuneView, this);
	View->AddViewportWidgetContent(Panel.ToSharedRef(), 100);
}
