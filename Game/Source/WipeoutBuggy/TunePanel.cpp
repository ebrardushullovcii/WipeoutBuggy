#include "TunePanel.h"
#include "BuggyTuning.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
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

/** Sees keys before the game does. While the panel is open the arrows belong to it, and W A S D keep driving. */
class FTuneKeys : public IInputProcessor
{
public:
	explicit FTuneKeys(UTunePanel* In) : Owner(In) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { return Owner.IsValid() && Owner->Key(E.GetKey()); }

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
}

void UTunePanel::PickCar(int32 Which)
{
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
		if (!P || !P->ImportText_InContainer(*Value, T, T, PPF_None)) UE_LOG(LogTemp, Error, TEXT("TunePanel: cannot set %s"), *One);
	}
}

bool UTunePanel::CheckCars()
{
	const auto All = [] { FString S; const UBuggyTuning* T = GetDefault<UBuggyTuning>(); for (TFieldIterator<FProperty> P(T->GetClass()); P; ++P) { FString V; P->ExportTextItem_InContainer(V, T, nullptr, nullptr, PPF_None); S += P->GetName() + TEXT("=") + V + TEXT("\n"); } return S; };
	const FLine& L = Lines[0];
	const FString Untouched = All();
	Set(L, L.Default + L.Step * 3.f); // as if the player had changed something
	const FString Before = All();
	PickCar(0); const FString New = All(); PickCar(2); const FString Full = All(); PickCar(1);
	const bool bBack = All() == Before && New != Before && Full != Before && New != Full && !New.Contains(FString::Printf(TEXT("%s=%f"), *L.Field.ToString(), L.Default + L.Step * 3.f));
	Set(L, L.Default);
	return bBack && All() == Untouched;
}

FString UTunePanel::File() { return FPaths::Combine(FPlatformProcess::UserSettingsDir(), TEXT("WipeoutBuggy"), TEXT("Saved"), TEXT("DrivingTune.json")); }

void UTunePanel::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FString Test;
	const TCHAR* Line = FCommandLine::Get();
	const bool bTest = FParse::Value(Line, TEXT("DriveTest="), Test) || FParse::Value(Line, TEXT("RoundTest="), Test);
	Plain = DuplicateObject(GetDefault<UBuggyTuning>(), this);
	Mine = DuplicateObject(GetDefault<UBuggyTuning>(), this);

	const auto Same = [](float V) { return V; };
	const auto Kmh = [](float V) { return V * 3.6f; };
	const auto Mps = [](float V) { return V / 3.6f; };
	const auto Flip = [](float V) { return 1.f / FMath::Max(V, 0.001f); };
	Lines = {
		{ TEXT("Switching drift sides"), TEXT("s"), "DriftSwitchSeconds", 0.1f, 0.2f, 5.f, 1, Same, Same },
		{ TEXT("Drift angle"), TEXT("°"), "DriftAngle", 2.f, 14.f, 70.f, 0, Same, Same },
		{ TEXT("A drift slows you down to"), TEXT("km/h"), "DriftHoldSpeed", 2.f, 20.f, 76.f, 0, Kmh, Mps },
		{ TEXT("Space as a brake"), TEXT("%"), "SpaceBrake", 10.f, 0.f, 300.f, 0, [](float V) { return V * 100.f; }, [](float V) { return V / 100.f; } },
		{ TEXT("Top speed with boost"), TEXT("km/h"), "BoostTopSpeed", 1.f, 76.f, 140.f, 0, Kmh, Mps },
		{ TEXT("Drifting for a full boost bar"), TEXT("s"), "DriftBoostPerSecond", 0.5f, 2.f, 40.f, 1, Flip, Flip },
		{ TEXT("Speed of flips"), TEXT("turns/s"), "FlipRate", 0.05f, 0.2f, 2.f, 2, [](float V) { return V / (2.f * PI); }, [](float V) { return V * 2.f * PI; } },
		{ TEXT("Shortest jump that flips"), TEXT("s"), "FlipMinAir", 0.05f, 0.7f, 4.f, 2, Same, Same },
		{ TEXT("Tips over sideways (0 never, 10 easily)"), TEXT(""), "TipEase", 0.5f, 0.f, 10.f, 1, Same, Same },
		{ TEXT("Camera distance"), TEXT("m"), "CamDistance", 0.2f, 3.f, 14.f, 1, Same, Same },
	};
	for (FLine& L : Lines) L.Default = Get(L);
	if (bTest || IsRunningCommandlet() || !FSlateApplication::IsInitialized()) return;
	Load();
	Keys = MakeShared<FTuneKeys>(this);
	FSlateApplication::Get().RegisterInputPreProcessor(Keys);
}

void UTunePanel::Deinitialize()
{
	if (Keys && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Keys);
	Keys.Reset();
	Panel.Reset();
	Super::Deinitialize();
}

float UTunePanel::Get(const FLine& L) const
{
	const UBuggyTuning* T = GetDefault<UBuggyTuning>();
	const FFloatProperty* P = CastField<FFloatProperty>(T->GetClass()->FindPropertyByName(L.Field));
	return P ? L.Show(P->GetPropertyValue_InContainer(T)) : 0.f;
}

void UTunePanel::Set(const FLine& L, float Shown)
{
	UBuggyTuning* T = GetMutableDefault<UBuggyTuning>();
	if (const FFloatProperty* P = CastField<FFloatProperty>(T->GetClass()->FindPropertyByName(L.Field))) P->SetPropertyValue_InContainer(T, L.Hide(FMath::Clamp(Shown, L.Least, L.Most)));
}

bool UTunePanel::Key(const FKey& K)
{
	if (K == EKeys::F1) { Open(!bOpen); return true; }
	if (!bOpen) return false;
	if (K == EKeys::Up || K == EKeys::Down) { const int32 N = Lines.Num() + 1; Picked = (Picked + 1 + (K == EKeys::Up ? N - 1 : 1)) % N - 1; return true; }
	if (K == EKeys::Left || K == EKeys::Right)
	{
		if (Picked < 0) { PickCar((Car + (K == EKeys::Right ? 1 : 2)) % 3); return true; }
		if (Car != 1) return true; // the player's changes belong to today's buggy
		const FLine& L = Lines[Picked];
		// Land on round steps counted from the default, however often it was changed.
		const float Steps = FMath::RoundToFloat((Get(L) - L.Default) / L.Step) + (K == EKeys::Right ? 1.f : -1.f);
		Set(L, L.Default + Steps * L.Step);
		Save();
		return true;
	}
	if (K == EKeys::BackSpace) { PickCar(1); for (const FLine& L : Lines) Set(L, L.Default); Save(); return true; }
	return false;
}

void UTunePanel::Load()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Values = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *File()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("changed"), Values)) return;
	for (const FLine& L : Lines)
	{
		const TSharedPtr<FJsonObject>* One; double V;
		if ((*Values)->TryGetObjectField(L.Field.ToString(), One) && (*One)->TryGetNumberField(TEXT("value"), V)) Set(L, L.Show(V));
	}
}

void UTunePanel::Save() const
{
	if (!Keys) return; // test drives never write the player's file
	// Only lines that differ from the default are kept, so everything else follows a new version's defaults.
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>(), Values = MakeShared<FJsonObject>();
	for (const FLine& L : Lines)
	{
		if (!Changed(L)) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		One->SetStringField(TEXT("name"), L.Name);
		One->SetStringField(TEXT("shown"), FString::Printf(TEXT("%.*f %s"), L.Digits, Get(L), L.Unit).TrimEnd());
		One->SetStringField(TEXT("default_shown"), FString::Printf(TEXT("%.*f %s"), L.Digits, L.Default, L.Unit).TrimEnd());
		One->SetNumberField(TEXT("value"), L.Hide(Get(L)));
		Values->SetObjectField(L.Field.ToString(), One);
	}
	Root->SetStringField(TEXT("note"), TEXT("Written by the F1 panel. 'value' is the number for BuggyTuning.h, 'shown' is what the panel says."));
	Root->SetObjectField(TEXT("changed"), Values);
	FString Json;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	if (!FFileHelper::SaveStringToFile(Json, *File(), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) UE_LOG(LogTemp, Error, TEXT("Cannot save %s"), *File());
}

void UTunePanel::Open(bool bOn)
{
	UGameViewportClient* View = GetGameInstance()->GetGameViewportClient();
	if (!View) return;
	bOpen = bOn;
	if (!bOn) { if (Panel) View->RemoveViewportWidgetContent(Panel.ToSharedRef()); Panel.Reset(); return; }

	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 15), Small = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	const TWeakObjectPtr<UTunePanel> Me(this);
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const auto CarColor = [Me] { return FSlateColor(Me.IsValid() && Me->Picked < 0 ? FLinearColor(1.f, 0.72f, 0.1f) : FLinearColor::White); };
	Rows->AddSlot().AutoHeight().Padding(0, 4, 0, 14)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f) [ SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(CarColor).Text(FText::FromString(TEXT("Buggy"))) ]
		+ SHorizontalBox::Slot().AutoWidth()
		[ SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(CarColor).Text_Lambda([Me] { return FText::FromString(!Me.IsValid() ? FString() : Me->Picked < 0 ? FString::Printf(TEXT("<  %s  >"), CarNames[Me->Car]) : FString(CarNames[Me->Car])); }) ]
	];
	for (int32 i = 0; i < Lines.Num(); ++i)
	{
		const auto Color = [Me, i] { return FSlateColor(!Me.IsValid() ? FLinearColor::White : Me->Picked == i ? FLinearColor(1.f, 0.72f, 0.1f) : Me->Car != 1 ? FLinearColor(0.55f, 0.6f, 0.65f) : Me->Changed(Me->Lines[i]) ? FLinearColor(0.45f, 0.9f, 1.f) : FLinearColor::White); };
		Rows->AddSlot().AutoHeight().Padding(0, 4)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f) [ SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(Color).Text(FText::FromString(Lines[i].Name)) ]
			+ SHorizontalBox::Slot().AutoWidth().Padding(24, 0, 0, 0)
			[
				SNew(STextBlock).Font(Font).ColorAndOpacity_Lambda(Color).Text_Lambda([Me, i]
				{
					if (!Me.IsValid()) return FText::GetEmpty();
					const FLine& L = Me->Lines[i];
					const FString Now = FString::Printf(TEXT("%.*f %s"), L.Digits, Me->Get(L), L.Unit).TrimEnd();
					return FText::FromString(Me->Picked == i ? TEXT("<  ") + Now + TEXT("  >") : Now);
				})
			]
		];
	}
	Rows->AddSlot().AutoHeight().Padding(0, 14, 0, 0)
	[
		SNew(STextBlock).Font(Small).ColorAndOpacity(FLinearColor(1, 1, 1, 0.75f)).Text(FText::FromString(TEXT("Up / Down: pick     Left / Right: change     Backspace: reset all     F1: close\nDrive with W A S D. Saved by itself. Blue lines differ from the default.\nThe other two buggies have fixed numbers. Your changes only count for today's.")))
	];
	Panel = SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(FMargin(0, 40, 40, 0)).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SBox).WidthOverride(620.f)
		[
			SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.03f, 0.055f, 0.86f)).Padding(FMargin(24, 18)) [ Rows ]
		]
	];
	View->AddViewportWidgetContent(Panel.ToSharedRef(), 100);
}
