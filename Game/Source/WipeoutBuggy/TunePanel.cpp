#include "TunePanel.h"
#include "GameData.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformProcess.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

/** Sees keys before the game does. While the menu is open the arrows belong to it, and W A S D keep driving. */
class FTuneKeys : public IInputProcessor
{
public:
	explicit FTuneKeys(UTunePanel* In) : Owner(In) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { return Owner.IsValid() && !E.IsAltDown() && !E.IsControlDown() && Owner->Key(E.GetKey(), E.IsRepeat()); }

private:
	TWeakObjectPtr<UTunePanel> Owner;
};

namespace
{
	const TCHAR* CarNames[3] = { TEXT("New, no upgrades"), TEXT("Today's"), TEXT("Fully upgraded") };
	const TCHAR* NewCar = TEXT("TopSpeed=17.2;EngineAccel=10;BoostTopSpeed=20.8;BoostAccel=14;BoostSeconds=2;SteerAngleFast=19.162;DriftHoldSpeed=13.105;DampingIn=0.224;DampingOut=0.182;LandingAbsorb=0.112;"
		"FlipReward=0.091;SpinReward=0.07;AirReward=0.021;DriftBoostPerSecond=0.056;Sand=(Grip=0.623,Accel=0.6,TopSpeed=0.675,Drag=3.4,Rumble=0.5);Mud=(Grip=0.41,Accel=0.5,TopSpeed=0.5,Drag=3.2,Rumble=1.1);Water=(Grip=0.574,Accel=0.55,TopSpeed=0.5,Drag=4.2,Rumble=0.3)");
	const TCHAR* FullCar = TEXT("TopSpeed=22;EngineAccel=16.5;BoostTopSpeed=27.5;BoostAccel=21;BoostSeconds=3.8;SteerAngleFast=13.905;DriftHoldSpeed=16.762;DampingIn=0.368;DampingOut=0.299;LandingAbsorb=0.184;"
		"FlipReward=0.149;SpinReward=0.115;AirReward=0.034;Gravity=8.53;DriftBoostPerSecond=0.1;BrakeAccel=27.6;HandbrakeAccel=17.25;SideGrip=31.9;Sand=(Grip=0.836,Accel=0.92,TopSpeed=0.935,Drag=3.4,Rumble=0.5);Mud=(Grip=0.55,Accel=0.88,TopSpeed=0.87,Drag=3.2,Rumble=1.1);Water=(Grip=0.77,Accel=0.91,TopSpeed=0.89,Drag=4.2,Rumble=0.3)");

	void Copy(const UBuggyTuning* From, UBuggyTuning* To)
	{
		for (TFieldIterator<FProperty> P(UBuggyTuning::StaticClass()); P; ++P) P->CopyCompleteValue_InContainer(To, From);
	}
	const FFloatProperty* FloatField(FName Name) { return CastField<FFloatProperty>(UBuggyTuning::StaticClass()->FindPropertyByName(Name)); }
	FString AsText(double V, int32 Digits, const FString& Unit) { return FString::Printf(TEXT("%.*f %s"), Digits, V, *Unit).TrimEnd(); }
}

// ---------------------------------------------------------------- lines

FTuneLine& FTunePage::Tuning(const TCHAR* LineName, const TCHAR* Unit, FName FieldName, double Step, double Least, double Most, int32 Digits, TFunction<double(double)> Show, TFunction<double(double)> Hide)
{
	UTunePanel* P = Panel;
	if (!FloatField(FieldName)) UE_LOG(LogTemp, Error, TEXT("F1 menu: BuggyTuning has no number called %s"), *FieldName.ToString());
	if (!Show) { Show = [](double V) { return V; }; Hide = Show; }
	const int32 At = Lines.Num();
	FTuneLine& L = Number(LineName, Unit, FieldName, Step, Least, Most, Digits, [P, FieldName, Show] { return Show(P->Field(FieldName)); }, {});
	// The page keeps its lines in place once it is filled, so the line itself says whether every car shares it.
	L.Set = [this, P, FieldName, Hide, At](double V) { P->SetField(FieldName, Hide(V), Lines[At].bAnyCar); };
	L.bSetup = true;
	return L;
}

FTuneLine& FTunePage::Number(const TCHAR* LineName, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, TFunction<double()> Get, TFunction<void(double)> Set)
{
	const int32 At = Lines.AddDefaulted();
	FTuneLine& L = Lines[At];
	L.Name = LineName; L.Key = Key; L.Get = Get; L.Set = MoveTemp(Set); L.Tiny = Step * 0.05;
	L.Text = [Get, Digits, U = FString(Unit)] { return AsText(Get(), Digits, U); };
	L.Change = [this, At, Step, Least, Most](int32 Way)
	{
		// Land on round steps counted from the default, however often it was changed.
		const FTuneLine& Me = Lines[At];
		const double From = Me.Default.Get(0.0);
		Me.Set(FMath::Clamp(From + (FMath::RoundToDouble((Me.Get() - From) / Step) + Way) * Step, Least, Most));
	};
	return L;
}

FTuneLine& FTunePage::Choice(const TCHAR* LineName, FName Key, TFunction<TArray<FString>()> Options, TFunction<int32()> Get, TFunction<void(int32)> Set)
{
	FTuneLine& L = Lines.AddDefaulted_GetRef();
	L.Name = LineName; L.Key = Key;
	L.Get = [Get] { return (double)Get(); }; L.Set = [Set](double V) { Set(FMath::RoundToInt(V)); };
	L.Text = [Options, Get] { const TArray<FString> All = Options(); const int32 I = Get(); return All.IsValidIndex(I) ? All[I] : FString(TEXT("-")); };
	L.Change = [Options, Get, Set](int32 Way) { if (const int32 N = Options().Num()) Set((Get() + Way + N) % N); };
	return L;
}

FTuneLine& FTunePage::Switch(const TCHAR* LineName, FName Key, TFunction<bool()> Get, TFunction<void(bool)> Set)
{
	FTuneLine& L = Lines.AddDefaulted_GetRef();
	L.Name = LineName; L.Key = Key;
	L.Get = [Get] { return Get() ? 1.0 : 0.0; }; L.Set = [Set](double V) { Set(V > 0.5); };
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

double UTunePanel::PlainField(FName Name) const { const FFloatProperty* P = FloatField(Name); return P && Plain ? P->GetPropertyValue_InContainer(Plain.Get()) : 0.0; }

void UTunePanel::SetField(FName Name, double Value, bool bAnyCar)
{
	++Version;
	const FFloatProperty* P = FloatField(Name);
	if (!P) return;
	P->SetPropertyValue_InContainer(GetMutableDefault<UBuggyTuning>(), Value);
	if (bAnyCar && Car != 1) P->SetPropertyValue_InContainer(Mine.Get(), Value);
}

void UTunePanel::PickCar(int32 Which)
{
	++Version;
	UBuggyTuning* T = GetMutableDefault<UBuggyTuning>();
	if (Car == 1) Copy(T, Mine);
	Car = FMath::Clamp(Which, 0, 2);
	if (Car == 1) { Copy(Mine, T); return; }
	Copy(Plain, T);
	TArray<FString> List;
	FString(Car == 0 ? NewCar : FullCar).ParseIntoArray(List, TEXT(";"));
	for (const FString& One : List)
	{
		FString Name, Value;
		One.Split(TEXT("="), &Name, &Value);
		const FProperty* P = T->GetClass()->FindPropertyByName(*Name);
		if (!P || !P->ImportText_InContainer(*Value, T, T, PPF_None)) UE_LOG(LogTemp, Error, TEXT("F1 menu: cannot set %s"), *One);
	}
	// The camera and the like stay as the player set them, whatever the car.
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup && L.bAnyCar) if (const FFloatProperty* F = FloatField(L.Key)) F->SetPropertyValue_InContainer(T, F->GetPropertyValue_InContainer(Mine.Get()));
}

void UTunePanel::KeepSetup()
{
	Setups[Setup].Reset();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup && Changed(L)) Setups[Setup].Add(L.Key, Field(L.Key));
}

void UTunePanel::UseSetup()
{
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines)
	{
		if (!L.bSetup) continue;
		if (const double* V = Setups[Setup].Find(L.Key)) SetField(L.Key, *V, L.bAnyCar); else L.Set(L.Default.Get(0.0));
	}
}

void UTunePanel::PickSetup(int32 Which)
{
	if (Car != 1) PickCar(1);
	KeepSetup();
	Setup = (Which + 3) % 3;
	UseSetup();
	Save();
	Say(FString::Printf(TEXT("Setup %d%s"), Setup + 1, Setups[Setup].Num() ? TEXT("") : TEXT(", all default")));
}

bool UTunePanel::CheckCars()
{
	const auto All = [] { FString S; const UBuggyTuning* T = GetDefault<UBuggyTuning>(); for (TFieldIterator<FProperty> P(T->GetClass()); P; ++P) { FString V; P->ExportTextItem_InContainer(V, T, nullptr, nullptr, PPF_None); S += P->GetName() + TEXT("=") + V + TEXT("\n"); } return S; };
	const FString Untouched = All();
	const double Was = Field("DriftAngle"), Cam = Field("CamDistance");
	SetField("DriftAngle", Was + 6, false); SetField("CamDistance", Cam + 1, true); // as if the player had changed something
	const FString Before = All();
	PickCar(0); const FString New = All(); const bool bView = FMath::IsNearlyEqual(Field("CamDistance"), Cam + 1, 0.001) && FMath::IsNearlyEqual(Field("DriftAngle"), Was, 0.001);
	PickCar(2); const FString Full = All(); PickCar(1);
	bool bGood = All() == Before && New != Before && Full != Before && New != Full && bView;
	PickSetup(1); bGood &= All() == Untouched;
	PickSetup(0); bGood &= All() == Before;
	SetField("DriftAngle", Was, false); SetField("CamDistance", Cam, true);
	return bGood && All() == Untouched;
}

bool UTunePanel::Changed(const FTuneLine& L) const { return !L.Key.IsNone() && L.Get && L.Default.IsSet() && FMath::Abs(L.Get() - L.Default.GetValue()) > L.Tiny; }

// ---------------------------------------------------------------- start and end

FString UTunePanel::File() { return FPaths::Combine(FPlatformProcess::UserSettingsDir(), TEXT("WipeoutBuggy"), TEXT("Saved"), TEXT("DrivingTune.json")); }

UWorld* UTunePanel::World() const { return GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr; }
ABuggyPawn* UTunePanel::Buggy() const { const UWorld* W = World(); const APlayerController* C = W ? W->GetFirstPlayerController() : nullptr; return C ? Cast<ABuggyPawn>(C->GetPawn()) : nullptr; }

void UTunePanel::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FString Test;
	const TCHAR* Line = FCommandLine::Get();
	const bool bTest = FParse::Value(Line, TEXT("DriveTest="), Test) || FParse::Value(Line, TEXT("RoundTest="), Test) || FParse::Value(Line, TEXT("WeaponTest="), Test) || FParse::Value(Line, TEXT("RaceTest="), Test);
	Plain = DuplicateObject(GetDefault<UBuggyTuning>(), this);
	Mine = DuplicateObject(GetDefault<UBuggyTuning>(), this);
	FTunePageMaker::All().Sort([](const FTunePageMaker& A, const FTunePageMaker& B) { return A.Order < B.Order; });
	Pages.SetNum(FTunePageMaker::All().Num()); // all at once: lines remember which page they are on
	for (int32 i = 0; i < Pages.Num(); ++i)
	{
		const FTunePageMaker& M = *FTunePageMaker::All()[i];
		Pages[i].Name = M.Name; Pages[i].Order = M.Order; Pages[i].Shown = M.Shown; Pages[i].Panel = this;
		M.Fill(Pages[i], *this);
		for (FTuneLine& L : Pages[i].Lines) if (!L.Default.IsSet() && L.Get) L.Default = L.Get();
	}
	if (IsRunningCommandlet() || !FSlateApplication::IsInitialized()) return;
	Last = FPlatformTime::Seconds();
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UTunePanel::Tick));
	if (bTest) return;
	Load();
	Keys = MakeShared<FTuneKeys>(this);
	FSlateApplication::Get().RegisterInputPreProcessor(Keys);
}

void UTunePanel::Deinitialize()
{
	if (Keys && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Keys);
	if (Ticker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	Keys.Reset(); Panel.Reset(); Note.Reset(); Frames.Reset(); Pages.Reset();
	Super::Deinitialize();
}

bool UTunePanel::Tick(float)
{
	const double Now = FPlatformTime::Seconds();
	const float Dt = FMath::Min(float(Now - Last), 0.1f);
	Last = Now;
	for (const TFunction<void(float)>& F : Frames) F(Dt);
	if (Note && Now > NoteUntil)
	{
		if (UGameViewportClient* View = GetGameInstance()->GetGameViewportClient()) View->RemoveViewportWidgetContent(Note.ToSharedRef());
		Note.Reset();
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

void UTunePanel::Turn(int32 Way)
{
	const TArray<int32> List = ShownPages();
	if (List.IsEmpty()) return;
	const int32 At = FMath::Max(List.Find(Page), 0);
	Page = List[(At + Way + List.Num()) % List.Num()];
	Picked = 0;
	Draw();
}

void UTunePanel::Reset(FTuneLine& L) { if (!L.Key.IsNone() && L.Set && L.Default.IsSet()) L.Set(L.Default.GetValue()); }

bool UTunePanel::Key(const FKey& K, bool bRepeat)
{
	if (K == EKeys::F1) { if (!bRepeat) Open(!bOpen); return true; }
	if (K == EKeys::F2) { if (!bRepeat) PickSetup(Setup + 1); return true; }
	if (!bOpen || !Pages.IsValidIndex(Page)) return false;
	TArray<FTuneLine>& Lines = Pages[Page].Lines;
	if (K == EKeys::Tab || K == EKeys::PageDown || K == EKeys::PageUp) { if (!bRepeat) Turn(K == EKeys::PageUp ? -1 : 1); return true; }
	if (Lines.IsEmpty()) return false;
	Picked = FMath::Clamp(Picked, 0, Lines.Num() - 1);
	FTuneLine& L = Lines[Picked];
	if (K == EKeys::Up || K == EKeys::Down) { Picked = (Picked + (K == EKeys::Up ? Lines.Num() - 1 : 1)) % Lines.Num(); return true; }
	if (K == EKeys::Left || K == EKeys::Right)
	{
		if (Locked(L)) { Say(TEXT("Only today's buggy can be changed")); return true; }
		if (L.Change) { L.Change(K == EKeys::Right ? 1 : -1); if (!L.Key.IsNone()) Save(); }
		return true;
	}
	if (K == EKeys::Enter && L.Press) { if (!bRepeat) L.Press(); return true; }
	if (K == EKeys::Delete) { if (!Locked(L)) { Reset(L); Save(); } return true; }
	if (K == EKeys::BackSpace)
	{
		PickCar(1);
		for (FTunePage& P : Pages) for (FTuneLine& One : P.Lines) if (!One.bKeep) Reset(One);
		Save();
		Say(FString::Printf(TEXT("Setup %d is back to default"), Setup + 1));
		return true;
	}
	return false;
}

// ---------------------------------------------------------------- the file

void UTunePanel::Load()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *File()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	const auto Read = [](const TSharedPtr<FJsonObject>& From, TMap<FName, double>& To)
	{
		for (const auto& V : From->Values) { const TSharedPtr<FJsonObject>* One; double N; if (V.Value->TryGetObject(One) && (*One)->TryGetNumberField(TEXT("value"), N)) To.Add(FName(*FString(V.Key)), N); }
	};
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	const TSharedPtr<FJsonObject>* One = nullptr;
	// The first version of this file only knew one setup, called "changed".
	if (Root->TryGetArrayField(TEXT("setups"), List)) { for (int32 i = 0; i < FMath::Min(List->Num(), 3); ++i) if ((*List)[i]->TryGetObject(One)) Read(*One, Setups[i]); }
	else if (Root->TryGetObjectField(TEXT("changed"), One)) Read(*One, Setups[0]);
	double Which = 1;
	Root->TryGetNumberField(TEXT("setup"), Which);
	Setup = FMath::Clamp(FMath::RoundToInt(Which) - 1, 0, 2);
	UseSetup();
	TMap<FName, double> Others;
	if (Root->TryGetObjectField(TEXT("other"), One)) Read(*One, Others);
	for (FTunePage& P : Pages) for (FTuneLine& L : P.Lines) if (!L.bSetup && !L.Key.IsNone() && L.Set) if (const double* V = Others.Find(L.Key)) L.Set(*V);
}

void UTunePanel::Save()
{
	if (Car == 1) KeepSetup();
	else
	{
		// On another buggy only the shared lines can change, and those already went into today's numbers too.
		for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup && L.bAnyCar) { if (Changed(L)) Setups[Setup].Add(L.Key, Field(L.Key)); else Setups[Setup].Remove(L.Key); }
	}
	if (!Keys) return; // test drives never write the player's file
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
	TArray<TSharedPtr<FJsonValue>> List;
	for (int32 i = 0; i < 3; ++i)
	{
		const TSharedRef<FJsonObject> Values = MakeShared<FJsonObject>();
		for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (L.bSetup) if (const double* V = Setups[i].Find(L.Key)) Values->SetObjectField(L.Key.ToString(), Entry(L, *V, i == Setup && Car == 1 ? L.Text() : FString()));
		List.Add(MakeShared<FJsonValueObject>(Values));
	}
	Root->SetArrayField(TEXT("setups"), List);
	const TSharedRef<FJsonObject> Others = MakeShared<FJsonObject>();
	for (const FTunePage& P : Pages) for (const FTuneLine& L : P.Lines) if (!L.bSetup && Changed(L)) Others->SetObjectField(L.Key.ToString(), Entry(L, L.Get(), L.Text()));
	Root->SetObjectField(TEXT("other"), Others);
	FString Json;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	if (!FFileHelper::SaveStringToFile(Json, *File(), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) UE_LOG(LogTemp, Error, TEXT("Cannot save %s"), *File());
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
	bOpen = bOn;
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

	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 14), Small = FCoreStyle::GetDefaultFontStyle("Regular", 11);
	const TWeakObjectPtr<UTunePanel> Me(this);
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const TSharedRef<SHorizontalBox> Tabs = SNew(SHorizontalBox);
	for (const int32 i : ShownPages())
		Tabs->AddSlot().AutoWidth().Padding(0, 0, 20, 0)[ SNew(STextBlock).Font(Font).ColorAndOpacity(i == Page ? FLinearColor(1.f, 0.72f, 0.1f) : FLinearColor(1, 1, 1, 0.5f)).Text(FText::FromString(Pages[i].Name)) ];
	Rows->AddSlot().AutoHeight().Padding(0, 0, 0, 12)[ Tabs ];
	for (int32 i = 0; i < Pages[Page].Lines.Num(); ++i)
	{
		const auto Color = [Me, i]
		{
			if (!Me.IsValid() || !Me->Pages.IsValidIndex(Me->Page) || !Me->Pages[Me->Page].Lines.IsValidIndex(i)) return FSlateColor(FLinearColor::White);
			const FTuneLine& L = Me->Pages[Me->Page].Lines[i];
			return FSlateColor(Me->Picked == i ? FLinearColor(1.f, 0.72f, 0.1f) : Me->Locked(L) ? FLinearColor(0.55f, 0.6f, 0.65f) : Me->Changed(L) ? FLinearColor(0.45f, 0.9f, 1.f) : FLinearColor::White);
		};
		Rows->AddSlot().AutoHeight().Padding(0, 3)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f) [ SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(Color).Text(FText::FromString(Pages[Page].Lines[i].Name)) ]
			+ SHorizontalBox::Slot().AutoWidth().Padding(24, 0, 0, 0)
			[
				SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(Color).Text_Lambda([Me, i]
				{
					if (!Me.IsValid() || !Me->Pages.IsValidIndex(Me->Page) || !Me->Pages[Me->Page].Lines.IsValidIndex(i)) return FText::GetEmpty();
					const FTuneLine& L = Me->Pages[Me->Page].Lines[i];
					const FString Now = L.Text ? L.Text() : FString();
					return FText::FromString(Me->Picked == i && L.Change ? TEXT("<  ") + Now + TEXT("  >") : Now);
				})
			]
		];
	}
	Rows->AddSlot().AutoHeight().Padding(0, 12, 0, 0)
	[
		SNew(STextBlock).Font(Small).ColorAndOpacity(FLinearColor(1, 1, 1, 0.75f)).Text(FText::FromString(TEXT("Tab: next page     Up / Down: pick     Left / Right: change     Enter: do it\nDelete: reset this line     Backspace: reset all     F2: next setup     F1: close\nKeep driving with W A S D. Changes are saved by themselves and shown in blue.")))
	];
	Panel = SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(FMargin(0, 40, 40, 0)).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SBox).WidthOverride(640.f)
		[
			SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.03f, 0.055f, 0.86f)).Padding(FMargin(24, 18)) [ Rows ]
		]
	];
	View->AddViewportWidgetContent(Panel.ToSharedRef(), 100);
}

void UTunePanel::OnTop(const UTunePanel* Panel, const FCarInfo& Info, UBuggyTuning& T)
{
	// The garage sets these five outright. What F1 changed counts on top of them, as a share.
	float* const Direct[] = { &T.TopSpeed, &T.EngineAccel, &T.BoostTopSpeed, &T.BoostAccel, &T.BoostSeconds };
	const FName Names[] = { "TopSpeed", "EngineAccel", "BoostTopSpeed", "BoostAccel", "BoostSeconds" };
	float Share[5];
	for (int32 i = 0; i < 5; ++i) { const double Plain = Panel ? Panel->PlainField(Names[i]) : *Direct[i]; Share[i] = Plain > 0.0 ? *Direct[i] / Plain : 1.f; *Direct[i] = Plain; }
	Info.Drive(T);
	for (int32 i = 0; i < 5; ++i) *Direct[i] *= Share[i];
}
