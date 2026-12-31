// -MenuTest=screenwalk captures matching mouse and pad views of the same game state.
// Use a disposable profile. The test sets up unlocks, high prices, a merge and a win with several rewards.
#include "MenuTest.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "Engine/GameInstance.h"
#include "GameSettings.h"
#include "Framework/Application/SlateApplication.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TunePanel.h"

void AMenuTest::FillScreenWalk()
{
	using FDo = TFunction<void()>;
	using FCheck = TFunction<bool()>;
	const auto At = [this](EMenu Where) { return FCheck([this,Where] { return Menu->Current()==Where; }); };
	const auto Click = [this](FName Id) { return FDo([this,Id]
	{
		Then([this,Id] { Menu->MouseMoved(Menu->Spots.MiddleOf(Id) * Player->ViewScale() * Menu->Fit); });
		Press(EKeys::LeftMouseButton);
	}); };
	// Walk the currently painted targets without running their actions or disturbing the next shot.
	const auto Focus = [this](const FString& Label)
	{
		if (!Menu->IsOpen() || Menu->bAsking) return;
		Sign::FSpots Copy = Menu->Spots;
		TArray<FName> Found{ Copy.Current };
		for (int32 I = 0; I < Found.Num(); ++I)
			for (FVector2f Dir : { FVector2f(1,0), FVector2f(-1,0), FVector2f(0,1), FVector2f(0,-1) })
			{
				Copy.Focus(Found[I]);
				Copy.Step(Dir);
				Found.AddUnique(Copy.Current);
			}
		FString Missing;
		for (const FName Id : { FName("Garage"), FName("Book"), FName("Tutorial"), FName("Settings"), FName("Quit"), FName("Credits"), FName("Play"),
			FName("Continue"), FName("Crew"), FName("TankHat"), FName("Go"), FName("Compare"), FName("Hard0"), FName("Hard1"), FName("Hard2"),
			FName("First"), FName("Second"), FName("Third"), FName("Easy"), FName("Engine"), FName("Tires"), FName("Armor"), FName("Suspension"),
			FName("Tower0"), FName("Tower14"), FName("Reset"), FName("Use"), FName("Driver0"), FName("Driver14"), FName("Car0"), FName("Car15") })
			if (!Found.Contains(Id) && Copy.MiddleOf(Id).X >= 0.f) Missing += TEXT(" ") + Id.ToString();
		if (!Missing.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("MENU: %s needs a shortcut or another focus route to%s"), *Label, *Missing);
	};
	const auto Both = [this,Focus](FString Label, FDo Visit, FCheck Test, float Wait = .65f)
	{
		Stops.Add({ Label + TEXT("_mouse"), Wait, [this,Visit] { Visit(); Press(EKeys::LeftControl); }, Test });
		Stops.Add({ Label + TEXT("_pad"), .32f, [this,Label]
		{
			// Set the device without triggering the car trick or a menu action.
			for (float Axis : { .5f, 0.f }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX, IE_Axis, Axis));
			if (Label == TEXT("f1"))
			{
				const FModifierKeysState Mods(false, false, false, false, false, false, false, false, false);
				const FKeyEvent Move(EKeys::Gamepad_DPad_Down, Mods, 0, false, 0, 0);
				FSlateApplication::Get().ProcessKeyDownEvent(Move);
				FSlateApplication::Get().ProcessKeyUpEvent(Move);
			}
		}, [this,Test,Focus,Label] { Focus(Label); return Player->UsingGamepad() && Test(); } });
	};

	Both(TEXT("title"),[this] { Me().StartFresh(); Menu->Open(EMenu::Title); },At(EMenu::Title),2.f);
	Both(TEXT("garage"), Click("Garage"), At(EMenu::Garage),1.4f);
	Both(TEXT("driver"), Click("Crew"), At(EMenu::Ride),1.4f);
	Both(TEXT("locked"), [this] { Point("Driver12"); }, At(EMenu::Ride));
	Both(TEXT("shop"), [this] { Me().SetPoints(99999); Point("Car9"); }, At(EMenu::Ride));
	Both(TEXT("buy"), Click("Car9"), [this] { return Menu->bAsking; });
	Both(TEXT("map"), [this] { Menu->Answer(false); Menu->Open(EMenu::Title); Press(EKeys::Gamepad_FaceButton_Bottom); }, At(EMenu::Map),1.5f);
	Both(TEXT("locked_map"), Click("Map1"), [this] { return Menu->ShownMap == 1; });
	Both(TEXT("coast"), Click("Map0"), [this] { return Menu->ShownMap == 0; });
	Both(TEXT("compare"), Click("Compare"), At(EMenu::Hard));
	Both(TEXT("towers"), Click("Hard2"), At(EMenu::Towers));
	Both(TEXT("full_board"), [this] { Me().UnlockEverything(); Me().SetStars(18); Menu->Open(EMenu::Towers); },At(EMenu::Towers));
	Both(TEXT("airport"), [this] { Menu->ShowMap("Airport"); Menu->Open(EMenu::Map); },At(EMenu::Map));
	Both(TEXT("race"), [this] { Menu->ShowMap("Coast"); Menu->Open(EMenu::Map); Press(EKeys::Gamepad_DPad_Down); },[this] { return !Menu->ShownRace.IsNone(); });
	Both(TEXT("race_car"), [this] { Press(EKeys::Gamepad_FaceButton_Bottom); },At(EMenu::Ride));
	Both(TEXT("race_parts"), [this] { Press(EKeys::Gamepad_RightShoulder); },At(EMenu::Garage));
	Both(TEXT("book"), [this] { Menu->Open(EMenu::Title); Menu->OpenBook(0); },At(EMenu::Book));
	for (int I=0; I<5; ++I)
		Both(FString::Printf(TEXT("settings_%d"),I), [this,I] { Menu->Open(EMenu::Title); Menu->OpenSettings(I); },[this,I] { return Menu->Current()==EMenu::Settings && Menu->Tabs==I; });
	Both(TEXT("rebound"), [this]
	{
		FGameSettings::Get().Bind(EAct::Boost, true, EKeys::Gamepad_FaceButton_Left);
		Menu->Open(EMenu::Title); Menu->OpenSettings(1); Point("Row_boost");
	}, [this] { return Menu->Spots.Is("Row_boost") && FGameSettings::Get().KeyOf(EAct::Boost, true) == EKeys::Gamepad_FaceButton_Left; });
	Both(TEXT("drive"),[this]
	{
		FGameSettings::Get().Bind(EAct::Boost, true, EKeys::Gamepad_FaceButton_Bottom);
		Menu->Open(EMenu::Title);
		Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Hard";
		Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "Whirlpool", "RampTower", "MaxVolume", "Lighthouse" };
		Menu->StartRound();
	},[this] { return !Menu->IsOpen() && Round->HasSetup(); },2.6f);
	Both(TEXT("pause"), [this] { Press(EKeys::Gamepad_Special_Right); },At(EMenu::Pause));
	Both(TEXT("build"), [this]
	{
		Press(EKeys::Gamepad_FaceButton_Right);
		Then([this] { Round->Xp = 12500; Round->SetBuilding(true); });
	},[this] { return Round->IsBuilding(); },1.8f);
	const auto Half = [this]() -> ATowerActor* { for (ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::IsMerged(*T)) return T; return nullptr; };
	Both(TEXT("tower"),[this, Half]
	{
		FMerged::bAnyRound = true;
		const TOptional<FMergeInfo> Parts = MergedTowers::Info("CarWash");
		if (!Parts) return;
		const TArray<FTowerSite>& Sites = Round->Map().Sites;
		for (int32 A = 0; A < Sites.Num() && !Half(); ++A) for (int32 B = 0; B < Sites.Num(); ++B)
		{
			if (A==B || !Sites[A].Group || Sites[A].Group != Sites[B].Group || FVector::Dist2D(Sites[A].Where,Sites[B].Where)>2200. || !Round->Fits(A, Parts->From[0]) || !Round->Fits(B, Parts->From[1])) continue;
			Round->Build(A, Parts->From[0]); Round->Build(B, Parts->From[1]); break;
		}
		if (ATowerActor* T=Half()) Player->Screens()->Select(T,0);
	},[this] { return Player->Screens()->IsBoardOpen(); },1.f);
	Both(TEXT("merge"),[this,Half]
	{
		for (ATowerActor* T : Round->AllTowers()) if (T) while (T->Tier[0]<6 && Round->PayUpgrade(*T,0)) {}
		if (ATowerActor* T=Half()) { Player->Screens()->Select(T,0); Player->Screens()->TestFocus("Merge"); }
	},[this] { return Player->Screens()->TestSpot("Merge").X > 0; });
	Both(TEXT("merged"),[this] { Press(EKeys::Gamepad_FaceButton_Bottom); },[this,Half] { const ATowerActor* T=Half(); return T && MergedTowers::Whole(*Round,*T); },1.2f);
	Both(TEXT("chest"),[this] { FMerged::bAnyRound = false; Round->SetBuilding(false); Round->StartWave(); Round->Loot()->Open(true); },[this] { return Round->IsPicking(); },2.3f);
	Both(TEXT("throw"),[this] { Press(EKeys::Gamepad_FaceButton_Top); },[this] { return Round->IsPicking(); });
	Both(TEXT("pause_loot"),[this] { Press(EKeys::Gamepad_FaceButton_Right); Press(EKeys::Gamepad_Special_Right); }, At(EMenu::Pause));
	Stops.Add({ TEXT("keep"), 2.5f, [this] { Press(EKeys::Escape); Press(EKeys::Enter); }, [this] { return !Round->IsPicking(); }, false });
	Both(TEXT("levels"), [this]
	{
		FLoadout& L = Round->Arms()->Load;
		L.Clear();
		for (const TCHAR* W : { TEXT("InflatableFlamingo"), TEXT("LightningLink"), TEXT("CoconutMortar"), TEXT("MeteorLanding"), TEXT("SunscreenSlick"), TEXT("FrostExhaust") }) L.Give(W,4);
		for (const TCHAR* E : { TEXT("ShowOff"), TEXT("AirTime"), TEXT("GiantMode"), TEXT("BigTank"), TEXT("ChainReaction"), TEXT("SpeedIsPower") }) L.Give(E,2);
		Round->Arms()->Refresh(); Round->Loot()->GiveBack(); Round->Loot()->Open();
	},[this] { return Round->IsPicking(); },2.3f);
	Stops.Add({ TEXT("take"), 2.5f, [this] { Press(EKeys::One); }, [this] { return !Round->IsPicking(); }, false });
	Both(TEXT("maxed"),[this]
	{
		FLoadout& L = Round->Arms()->Load;
		for (const FCarried& C : TArray<FCarried>(L.Weapons)) L.Give(C.Name,5);
		for (const FCarried& C : TArray<FCarried>(L.Effects)) L.Give(C.Name,3);
		Round->Arms()->Refresh(); Round->Loot()->Open();
		if (Round->Loot()->Asks().Num()) Round->Loot()->Answer(NAME_None);
	},[this] { return Round->Loot()->IsFullChest(); },2.3f);
	Stops.Add({ TEXT("take_full"), 1.6f, [this] { Press(EKeys::Two); }, [this] { return !Round->IsPicking(); }, false });
	Both(TEXT("loss"), [this] { Round->HurtTank(1000000.f,FVector::ZeroVector); },At(EMenu::Result),4.5f);
	Both(TEXT("truck_loss"), [this]
	{
		Menu->Pick.Car = "MonsterTruck"; Menu->Pick.Driver = "BigTuna"; Menu->StartRound();
		Then([this] { Round->StartWave(); Round->HurtCar(100000.f); });
	}, [this] { return Menu->Current() == EMenu::Result && Round->LostByCar(); },4.5f);
	Both(TEXT("win"), [this]
	{
		Me().StartFresh(); Menu->Open(EMenu::Title); Menu->Pick.Difficulty = "Hard"; Menu->StartRound();
		Then([this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); });
	},At(EMenu::Result),5.5f);
	UTunePanel* Panel = GetGameInstance()->GetSubsystem<UTunePanel>();
	Both(TEXT("f1"), [this,Panel]
	{
		Menu->Open(EMenu::Title);
		for (int I=0; I<300; ++I) { const FString Shown = Panel->ShowPage(I); if (Shown.IsEmpty() || Shown==TEXT("Driving")) break; }
	},[Panel] { return Panel->IsOpen(); });
}
