// -MenuTest=auto with -faketouches: auto-upgrades on a phone, all of it with taps. One tower gets a goal on a path, then on both, then one that pushes the other back. Who pays is switched,
// many towers get one at once, a new one starts with it, and then they really buy while the car drives.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "FlyerFacts.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "MergedTowers.h"
#include "PhoneHeat.h"
#include "PhonePicture.h"
#include "PhoneSheet.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TouchControls.h"
#include "TowerActor.h"

void AMenuTest::FillAuto()
{
	const auto UI = [this] { return Player->Screens(); };
	const auto Tap = [this, UI](FName Id)
	{
		return TFunction<void()>([this, UI, Id]
		{
			const FVector2f At = UI()->PixelsOf(Id);
			UE_LOG(LogTemp, Display, TEXT("MENU: taps %s at %.0f, %.0f"), *Id.ToString(), At.X, At.Y);
			const auto Finger = [this, At](ETouchType::Type Type) { Player->InputTouch(FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), ETouchIndex::Touch1), Type, FVector2D(At), 1.f, FPlatformTime::Cycles64()); };
			Finger(ETouchType::Began);
			Then([Finger] { Finger(ETouchType::Ended); });
		});
	};
	const auto IdOf = [this](int32 N) { const ATowerActor* T = Round->Tower(N); return T ? FName(*FString::Printf(TEXT("Tower%d"), int32(T->Site - Round->Map().Sites.GetData()))) : NAME_None; };
	const auto Goals = [this](int32 N, int32 Left, int32 Right) { const ATowerActor* T = Round->Tower(N); return T && T->Goals[0] == Left && T->Goals[1] == Right; };
	const auto Every = [this](int32 Left, int32 Right) { for (const ATowerActor* T : Round->AllTowers()) if (T->Goals[0] != Left || T->Goals[1] != Right) return false; return Round->AllTowers().Num() > 0; };
	Stops = {
		{ TEXT("start"), 2.f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("first_tower"), 4.f, [this, UI]
			{
				FGameSettings::Get().Set("autonew", 0, GetWorld()); FGameSettings::Get().Set("autoseen", 0, GetWorld()); FGameSettings::Get().Set("goalwallet", 0, GetWorld());
				Round->Xp = 4000; Round->Build(0, "WaterCannon"); Round->SetBuilding(true); UI()->ResetBuildView();
			}, [this] { return Round->IsBuilding() && Round->AllTowers().Num() == 1; } },
		{ TEXT("card"), 1.3f, [this, Tap, IdOf] { Tap(IdOf(0))(); }, [UI] { return UI()->HasSomethingOpen() && FGameSettings::Get().Num("autoseen") == 1; } },
		{ TEXT("step_4"), .6f, Tap("Tier4"), [Goals] { return Goals(0, 0, 0); } },
		{ TEXT("goal"), .6f, Tap("Goal"), [Goals] { return Goals(0, 4, 0); } },
		{ TEXT("step_right_2"), .5f, Tap("Tier12"), nullptr, false },
		{ TEXT("both_paths"), .6f, Tap("Goal"), [Goals] { return Goals(0, 4, 2); } },
		{ TEXT("step_right_5"), .5f, Tap("Tier15"), nullptr, false },
		{ TEXT("pushes_back"), .6f, Tap("Goal"), [Goals] { return Goals(0, 2, 5); } },
		{ TEXT("stops"), .6f, Tap("Goal"), [Goals] { return Goals(0, 2, 0); } },
		{ TEXT("my_xp"), .6f, Tap("PayMine"), [] { return ARoundGame::bGoalsTakeXp; } },
		{ TEXT("step_1"), .5f, Tap("Tier1"), nullptr, false },
		{ TEXT("bought"), .8f, Tap("Buy"), [this] { const ATowerActor* T = Round->Tower(0); return T && T->Tier[0] == 1; } },
		{ TEXT("closed"), .8f, Tap("Close"), [this, UI] { return Round->IsBuilding() && !UI()->HasSomethingOpen(); }, false },
		{ TEXT("more_towers"), .8f, [this, UI] { const FName Kinds[] = { "WaterCannon", "GiantFan", "Freezer", "LightningTower" }; for (int32 i = 1; i < Round->Map().OwnSites && Round->AllTowers().Num() < 9; ++i) Round->Build(i, Kinds[i % 4]); UI()->ResetBuildView(); }, [this] { return Round->AllTowers().Num() >= 6; } },
		// The fullest card: a merge that grows, and whatever square is under it.
		{ TEXT("merge_card"), 1.3f, [this, Tap, IdOf]
			{
				FMerged::RoundChance = 100.f;
				int32 Best = INDEX_NONE;
				for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
				{
					FMergeInfo Into;
					const ATowerActor* T = Round->Tower(i);
					if (T && MergedTowers::PreviewPair(*Round, *T, Into) && (Best == INDEX_NONE || T->Squares)) Best = i;
				}
				UE_LOG(LogTemp, Display, TEXT("MENU: tower %d grows towards a merge"), Best);
				if (Best != INDEX_NONE) Tap(IdOf(Best))();
			}, [UI] { return UI()->HasSomethingOpen(); } },
		{ TEXT("merge_closed"), .8f, Tap("Close"), [UI] { return !UI()->HasSomethingOpen(); }, false },
		{ TEXT("many"), .8f, Tap("ManyAtOnce"), [UI] { return UI()->HasSomethingOpen(); } },
		{ TEXT("many_left"), .5f, Tap("All4"), nullptr, false },
		{ TEXT("many_steps"), .5f, Tap("All12"), [Every] { return !Every(4, 2); } },
		{ TEXT("many_go"), .6f, Tap("AllGo"), [Every] { return Every(4, 2); } },
		{ TEXT("new_too"), .6f, Tap("AllNew"), [] { return FGameSettings::Get().Num("autonew") == 42; } },
		{ TEXT("one_kind"), .6f, Tap("Kind1"), nullptr },
		{ TEXT("many_closed"), .6f, Tap("Close"), [this, UI] { return Round->IsBuilding() && !UI()->HasSomethingOpen(); } },
		{ TEXT("drives_and_buys"), 12.f, [this] { Round->Xp = 4000; Round->SetBuilding(false); }, [this] { int32 Steps = 0; for (const ATowerActor* T : Round->AllTowers()) Steps += T->Tier[0] + T->Tier[1]; return Steps >= 6 && Round->Xp < 4000; }, true, true },
		{ TEXT("back"), 1.2f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } },
		{ TEXT("many_again"), .6f, Tap("ManyAtOnce"), [UI] { return UI()->HasSomethingOpen(); }, false },
		{ TEXT("all_stop"), .6f, Tap("AllStop"), [Every] { return Every(0, 0); } } };
}

/** -MenuTest=picture with -faketouches -PhoneHeat: the picture page from the pause. Every step of every line is tapped while the round stands still behind it, and has to arrive. */
void AMenuTest::FillPicture()
{
	const auto Tap = [this](FName Id)
	{
		const FVector2f At = (Menu->Spots.MiddleOf(Id) * Menu->Fit + FVector2f(Menu->Around.Left, Menu->Around.Top)) * Player->ViewScale();
		const auto Finger = [this, At](ETouchType::Type Type) { Player->InputTouch(FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), ETouchIndex::Touch1), Type, FVector2D(At), 1.f, FPlatformTime::Cycles64()); };
		Finger(ETouchType::Began);
		Then([Finger] { Finger(ETouchType::Ended); });
	};
	const auto Seg = [](FName Key, int32 Step) { return FName(*FString::Printf(TEXT("Seg_%s_%d"), *Key.ToString(), Step)); };
	Stops = {
		{ TEXT("start"), 3.f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("pause"), 1.2f, [this] { Menu->PauseGame(); }, [this] { return Menu->Current() == EMenu::Pause; } },
		{ TEXT("page"), 1.2f, [Tap] { Tap("Picture"); }, [this] { const UGameViewportClient* V = GetWorld()->GetGameViewport(); return Menu->Current() == EMenu::Settings && V && !V->bDisableWorldRendering; } } }; // the round has to show beside it
	// Everything as poor as it gets and as rich as it gets, next to each other.
	const auto All = [this](bool bRich) { for (const FName Key : { FName("pic_sharp"), FName("pic_far"), FName("pic_plants"), FName("pic_shadows"), FName("pic_effects"), FName("pic_crowd"), FName("pic_blur"), FName("pic_boost") }) FGameSettings::Get().Set(Key, bRich ? FPhonePicture::Steps(Key) - 1 : 0, GetWorld()); };
	Stops.Add({ TEXT("poorest"), 2.f, [All] { All(false); }, [] { return FGameSettings::Get().Num("heat") == 3; } });
	Stops.Add({ TEXT("richest"), 2.f, [All] { All(true); }, [] { return FGameSettings::Get().Num("heat") == 3; } });
	int32 Line = 0;
	for (const FName Key : { FName("pace"), FName("pic_sharp"), FName("pic_far"), FName("pic_plants"), FName("pic_shadows"), FName("pic_effects"), FName("pic_crowd"), FName("pic_blur"), FName("pic_boost") })
	{
		const int32 Count = Key == "pace" ? 4 : FPhonePicture::Steps(Key), Row = Line++;
		for (int32 Step = 0; Step < Count; ++Step)
		{
			Stops.Add({ FString::Printf(TEXT("%s_%d_there"), *Key.ToString(), Step), .15f, [this, Row] { Menu->Thumb.Scroll = FMath::Max(206.f + Row * 126.f - 200.f, 0.f); }, nullptr, false });
			Stops.Add({ FString::Printf(TEXT("%s_%d"), *Key.ToString(), Step), .35f, [Tap, Seg, Key, Step] { Tap(Seg(Key, Step)); },
				[Key, Step] { UE_LOG(LogTemp, Display, TEXT("MENU: %s is %d, the picture has %d, %s"), *Key.ToString(), FGameSettings::Get().Num(Key), FPhonePicture::Get(Key), *FPhoneHeat::Why()); return FGameSettings::Get().Num(Key) == Step && (Key == "pace" || FPhonePicture::Get(Key) == Step); }, Key == "pace" && Step == 3 });
		}
	}
	for (int32 Which = 0; Which < 3; ++Which)
	{
		Stops.Add({ FString::Printf(TEXT("preset_%d_there"), Which), .15f, [this] { Menu->Thumb.Scroll = 0.f; }, nullptr, false });
		Stops.Add({ FString::Printf(TEXT("preset_%d"), Which), 1.f, [Tap, Seg, Which] { Tap(Seg("heat", Which)); }, [Which]
		{
			bool bAll = FGameSettings::Get().Num("heat") == Which;
			for (const TPair<FName, int32>& One : FPhonePicture::Preset(Which)) bAll &= FGameSettings::Get().Num(One.Key) == One.Value && FPhonePicture::Get(One.Key) == One.Value;
			return bAll;
		} });
	}
	Stops.Add({ TEXT("down"), .4f, [this] { Menu->Thumb.Scroll = 9999.f; }, nullptr });
	Stops.Add({ TEXT("undo"), .6f, [Tap] { Tap("Undo"); }, [this] { for (const TPair<FName, int32>& One : Menu->Thumb.Were) if (FGameSettings::Get().Num(One.Key) != One.Value) return false; return true; } });
	Stops.Add({ TEXT("leave"), .8f, [Tap] { Tap("Leave"); }, [this] { return Menu->Current() == EMenu::Pause; }, false });
}

/** -MenuTest=phonedrive with -faketouches -PhoneHeat: what a phone says while driving, between the waves and at the end. And a tower that is placed by hand with the auto-upgrade for new ones on. */
void AMenuTest::FillPhoneDrive()
{
	const auto UI = [this] { return Player->Screens(); };
	const auto At = [this](FVector2f Pixels)
	{
		const auto Finger = [this, Pixels](ETouchType::Type Type) { Player->InputTouch(FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), ETouchIndex::Touch1), Type, FVector2D(Pixels), 1.f, FPlatformTime::Cycles64()); };
		Finger(ETouchType::Began);
		Then([Finger] { Finger(ETouchType::Ended); });
	};
	const auto Tap = [UI, At](FName Id) { return TFunction<void()>([UI, At, Id] { At(UI()->PixelsOf(Id)); }); };
	const auto Rolls = [this] { if (Round->Car()) Round->Car()->PlaceAt(Round->Car()->GetActorLocation(), Round->Car()->GetActorForwardVector(), 12.f); };
	const auto Call = [this](const TCHAR* Text, const TCHAR* Worth) { return TFunction<void()>([this, Text, Worth] { Round->News.Trick = Round->Crowd()->Clock(); Round->News.TrickText = Text; Round->News.TrickWorth = Worth; }); };
	const auto Fights = [this] { return Round->GetPhase() == ERoundPhase::Fighting; };
	const auto Pace = [this](int32 To, const TCHAR* Says)
	{
		return FStop{ FString::Printf(TEXT("pace_%s"), Says), .5f, [this, To] { FGameSettings::Get().Set("pace", To, GetWorld()); }, [Want = FString(Says)] { UE_LOG(LogTemp, Display, TEXT("MENU: while driving: %s"), *FPhoneHeat::Why()); return FPhoneHeat::Why().StartsWith(Want + TEXT(",")); }, false };
	};
	Stops = {
		{ TEXT("start"), 1.6f, [this] { Menu->Pick.Difficulty = "Medium"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); } },
		// A new tower by hand: the card, a place, the tick.
		{ TEXT("builds"), 4.f, [this, UI] { FGameSettings::Get().Set("autonew", 42, GetWorld()); Round->Xp = 4000; Round->SetBuilding(true); UI()->ResetBuildView(); }, [this] { return Round->IsBuilding(); }, false },
		{ TEXT("card_in_hand"), .8f, Tap("CardWaterCannon"), nullptr },
		{ TEXT("place"), .8f, [this, UI, At] { At(UI()->PixelsOf("Pad0")); }, nullptr },
		{ TEXT("new_tower"), .9f, [Tap] { Tap("PlaceYes")(); }, [this] { const ATowerActor* T = Round->Tower(0); return T && T->Goals[0] == 4 && T->Goals[1] == 2; } },
		{ TEXT("drives"), 1.f, [this, Rolls] { Round->SetBuilding(false); Rolls(); }, [this] { return !Round->IsBuilding(); }, false },
		Pace(3, TEXT("120")), Pace(2, TEXT("30")), Pace(1, TEXT("60")),
		// A real fight of three waves: many good towers, and five times as fast.
		{ TEXT("fort"), 1.f, [this]
			{
				Round->Xp = 99999; Round->bEndlessHealth = true;
				const FName Kinds[] = { "WaterCannon", "GiantFan", "Freezer", "LightningTower" };
				for (int32 i = 1; i < Round->Map().OwnSites && Round->AllTowers().Num() < 24; ++i) Round->Build(i, Kinds[i % 4]);
				for (ATowerActor* T : Round->AllTowers()) { T->DropGoal(); for (int32 k = 0; k < 5; ++k) Round->PayUpgrade(*T, 0); }
				Round->SkipTo(2);
			}, nullptr, false },
		{ TEXT("fight_1"), 75.f, [this, Rolls] { Round->StartWave(); Rolls(); UGameplayStatics::SetGlobalTimeDilation(this, 5.f); }, [this] { return Round->GetPhase() != ERoundPhase::Fighting; }, false, true },
		{ TEXT("went_1"), 2.4f, [this, Rolls] { UGameplayStatics::SetGlobalTimeDilation(this, 1.f); Rolls(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready && !Round->LastWave().Best.IsNone(); } },
		{ TEXT("fight_2"), 75.f, [this, Rolls] { Round->StartWave(); Rolls(); UGameplayStatics::SetGlobalTimeDilation(this, 5.f); }, [this] { return Round->GetPhase() != ERoundPhase::Fighting; }, false, true },
		{ TEXT("went_2"), 2.4f, [this, Rolls] { UGameplayStatics::SetGlobalTimeDilation(this, 1.f); Rolls(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready && !Round->LastWave().Best.IsNone(); } },
		{ TEXT("fight_3"), 75.f, [this, Rolls] { Round->StartWave(); Rolls(); UGameplayStatics::SetGlobalTimeDilation(this, 5.f); }, [this] { return Round->GetPhase() != ERoundPhase::Fighting; }, false, true },
		{ TEXT("went_3"), 2.4f, [this, Rolls] { UGameplayStatics::SetGlobalTimeDilation(this, 1.f); Rolls(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready && !Round->LastWave().Best.IsNone(); } },
		{ TEXT("flyer_tip"), 1.6f, [this] { Round->bEndlessHealth = false; FFlyerFacts::bShowNow = true; }, nullptr },
		{ TEXT("wave"), 1.4f, [this, Rolls] { Round->SkipTo(4); Round->StartWave(); Rolls(); }, Fights },
		{ TEXT("combo"), .6f, Call(TEXT("Double flip"), TEXT("+35 % boost")), Fights },
		{ TEXT("long_call"), .6f, Call(TEXT("Over the chain"), TEXT("Nobody let go. Nobody caught you either")), Fights },
		{ TEXT("challenge"), .9f, [this] { Round->Xp = 78942; Round->News.Trick = -100.; Menu->Goals.Say("ProfessorPuddle", TEXT("For science! Dip 12 of 50")); }, Fights },
		{ TEXT("new_driver"), 1.2f, [this] { Menu->Goals.Say("ProfessorPuddle", TEXT("Professor Puddle"), true); }, Fights },
		{ TEXT("learned"), .8f, [this] { FLoadout& L = Round->Arms()->Load; L.Give("SharkPack", 5); L.Give("TornadoDrift", 3); L.Give("MoreAtOnce", 2); Round->News.Trick = -100.; Round->News.Evolved = Round->Crowd()->Clock(); Round->News.EvolvedWhat = "SharkPack"; }, Fights },
		{ TEXT("newcomer"), 3.5f, [this, Rolls] { Round->News.Evolved = -100.; Rolls(); }, Fights },
		{ TEXT("story"), 2.6f, [this, Rolls] { Round->SkipQueue(); Round->Crowd()->Clear(); Rolls(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready; } },
		{ TEXT("who_comes"), 4.2f, Rolls, [this] { return Round->GetPhase() == ERoundPhase::Ready; } },
		{ TEXT("next_boss"), 7.f, [this, Rolls] { Round->SkipTo(9); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); Rolls(); }, nullptr },
		{ TEXT("boss"), 4.5f, [this, Rolls] { Round->SkipTo(10); Round->StartWave(); Rolls(); }, Fights },
		{ TEXT("note_1"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_2"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_3"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_4"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_5"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_6"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_7"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("note_8"), 1.1f, [] { SRoundScreens::ShowNextNote(); }, nullptr },
		{ TEXT("won"), 25.f, [this] { Round->Arms()->Dealt.FindOrAdd("SharkPack") = 900.f; Round->Arms()->Dealt.FindOrAdd("SquirtGun") = 500.f; Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; }, false, true },
		{ TEXT("result_won"), 3.5f, [this] { while (Me().NewDrivers().Num()) Me().Met(Me().NewDrivers()[0]); if (Menu->Current() == EMenu::Meet) Menu->Open(EMenu::Result); }, [this] { return Menu->Current() == EMenu::Result; } },
		{ TEXT("endless"), 2.5f, [this] { Menu->Stay(); }, [this] { return !Menu->IsOpen() && Round->IsEndless(); }, false },
		{ TEXT("record"), 11.f, [this, Rolls] { Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); Rolls(); }, nullptr },
		{ TEXT("result_endless"), 9.f, [this] { Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Menu->Current() == EMenu::Result; }, true, true },
		{ TEXT("result_endless_later"), 3.f, nullptr, [this] { return Menu->Current() == EMenu::Result && Menu->Spots.MiddleOf("First").X > 0.f; } },
		{ TEXT("map"), 1.2f, [this] { Menu->Open(EMenu::Map); }, [this] { return Menu->Current() == EMenu::Map; } },
		{ TEXT("compare"), 1.2f, [this, At] { At((Menu->Spots.MiddleOf("Compare") * Menu->Fit + FVector2f(Menu->Around.Left, Menu->Around.Top)) * Player->ViewScale()); }, [this] { return Menu->Current() == EMenu::Hard; } },
		{ TEXT("lost_start"), 2.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("result_lost"), 12.f, [this] { FLoadout& L = Round->Arms()->Load; L.Give("SharkPack", 3); L.Give("MoreAtOnce", 1); Round->Arms()->Dealt.FindOrAdd("SharkPack") = 900.f; Round->Arms()->Dealt.FindOrAdd("SquirtGun") = 500.f; Round->SkipTo(3); Round->StartWave(); Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Menu->Current() == EMenu::Result && Menu->ResultReady(); }, true, true } };
}

/** -MenuTest=phonetexts with -faketouches: every driver, car and map with its words on the phone's pages, first as somebody new and then with everything open. Nothing may be cut off. */
void AMenuTest::FillPhoneTexts()
{
	// Every page is turned for real and has to show who was asked for. What each page said is counted, so a test that never turns a page can't be green again.
	const TSharedRef<TSet<FString>> Seen = MakeShared<TSet<FString>>();
	const auto Tile = [](const TCHAR* Kind, int32 i) { return FName(*FString::Printf(TEXT("%s%d"), Kind, i)); };
	for (const bool bAll : { false, true })
	{
		const TCHAR* Who = bAll ? TEXT("open") : TEXT("new");
		Stops.Add({ FString::Printf(TEXT("%s_ride"), Who), 1.2f, [this, bAll, Seen] { PhoneTooLong().Reset(); PhoneSaid().Reset(); Seen->Reset(); if (bAll) Me().UnlockEverything(); Menu->Open(EMenu::Ride); }, [this] { return Menu->Current() == EMenu::Ride; }, false });
		for (int32 i = 0; i < SMenuScreens::DriverCount(); ++i) Stops.Add({ FString::Printf(TEXT("%s_driver_%d"), Who, i), .2f, [this, Tile, i] { Menu->Spots.Focus(Tile(TEXT("Driver"), i)); },
			[this, Seen, i] { const bool bThere = !Menu->bCarInfo && Menu->ShownDriver == i; if (bThere) Seen->Add(FString::Printf(TEXT("driver %d"), i)); return bThere; }, i % 5 == 0 });
		for (int32 i = 0; i < SMenuScreens::CarCount(); ++i) Stops.Add({ FString::Printf(TEXT("%s_car_%d"), Who, i), .2f, [this, Tile, i] { Menu->Spots.Focus(Tile(TEXT("Car"), i)); },
			[this, Seen, Tile, i]
			{
				// A secret car has no tile until it's earned.
				if (Menu->Spots.MiddleOf(Tile(TEXT("Car"), i)).X < 0.f) { UE_LOG(LogTemp, Display, TEXT("MENU: car %d has no tile here"), i); return true; }
				const bool bThere = Menu->bCarInfo && Menu->ShownCar == i; if (bThere) Seen->Add(FString::Printf(TEXT("car %d"), i)); return bThere;
			}, i % 5 == 0 });
		Stops.Add({ FString::Printf(TEXT("%s_map"), Who), 1.2f, [this] { Menu->Open(EMenu::Map); }, [this] { return Menu->Current() == EMenu::Map; }, false });
		// As a finger does it: then no ring decides which map is shown.
		for (int32 i = 0; i < SMenuScreens::MapCount(); ++i) Stops.Add({ FString::Printf(TEXT("%s_map_%d"), Who, i), .25f, [this, i] { Menu->bPointing = true; Menu->ShownRace = NAME_None; Menu->ShownMap = i; },
			[this, Seen, i] { const bool bThere = Menu->ShownMap == i && Menu->ShownRace.IsNone(); if (bThere) Seen->Add(FString::Printf(TEXT("map %d"), i)); return bThere; } });
		Stops.Add({ FString::Printf(TEXT("%s_garage"), Who), 1.f, [this] { Menu->Open(EMenu::Garage); }, nullptr });
		Stops.Add({ FString::Printf(TEXT("%s_all_fit"), Who), .1f, nullptr, [Seen]
		{
			int32 Drivers = 0, Cars = 0, Maps = 0;
			for (const FString& S : *Seen) { Drivers += S.StartsWith(TEXT("driver")); Cars += S.StartsWith(TEXT("car")); Maps += S.StartsWith(TEXT("map")); }
			UE_LOG(LogTemp, Display, TEXT("MENU: saw %d of %d drivers, %d of %d cars, %d of %d maps, and %d different texts"), Drivers, SMenuScreens::DriverCount(), Cars, SMenuScreens::CarCount(), Maps, SMenuScreens::MapCount(), PhoneSaid().Num());
			for (const FString& S : PhoneTooLong()) UE_LOG(LogTemp, Display, TEXT("MENU: cut off: %s"), *S);
			// One secret car may be missing. Every driver and every map says something of its own.
			return PhoneTooLong().IsEmpty() && Drivers == SMenuScreens::DriverCount() && Cars >= SMenuScreens::CarCount() - 1 && Maps == SMenuScreens::MapCount() && PhoneSaid().Num() >= Drivers + Maps;
		}, false });
	}
}

/** -MenuTest=phoneedges with -faketouches: a tower is hit, once in every direction around the car. The words at the edge may never lie on a button, the stick, a sign or the small map. */
void AMenuTest::FillPhoneEdges()
{
	const TSharedRef<FIntPoint> Seen = MakeShared<FIntPoint>(0, 0); // words, and arrows without them
	Stops = {
		{ TEXT("start"), 2.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("towers"), 1.5f, [this] { for (int32 i = 0; i < Round->Map().OwnSites && Round->AllTowers().Num() < 6; ++i) Round->Build(i, "WaterCannon"); Round->SkipTo(2); Round->StartWave(); }, [this] { return Round->AllTowers().Num() >= 3; }, false } };
	for (int32 i = 0; i < 48; ++i)
		Stops.Add({ FString::Printf(TEXT("hit_%02d"), i), .8f, [this, i]
			{
				if (i % 12 == 0) STouchControls::TellAgain(); // a new player's hints stand there too
				const float Turn = i * 15.f; // all around, twice, for another tower each time
				if (ABuggyPawn* Car = Round->Car()) Car->PlaceAt(Car->GetActorLocation(), FVector::ForwardVector.RotateAngleAxis(Turn, FVector::UpVector), 0.f);
				Round->News.TowerHit = Round->Crowd()->Clock(); Round->News.TowerHitIndex = i / 24;
			}, [Seen, i]
			{
				if (SRoundScreens::WordsDrawn) ++Seen->X; else if (SRoundScreens::ArrowsDrawn) ++Seen->Y;
				if (SRoundScreens::WordsOnSigns) UE_LOG(LogTemp, Display, TEXT("MENU: %d words lie on something at %d degrees"), SRoundScreens::WordsOnSigns, i * 15);
				return SRoundScreens::WordsOnSigns == 0;
			}, i % 3 == 0 });
	// The longest thing anybody is ever told. It has to stay as big as every other call.
	Stops.Add({ TEXT("long_call"), 1.f, [this] { Round->News.Trick = Round->Crowd()->Clock(); Round->News.TrickText = TEXT("The Big Cheese gives you 3 points"); Round->News.TrickWorth = TEXT("You swept 12 surfers off their waves"); }, nullptr, true });
	Stops.Add({ TEXT("saw_some"), .1f, nullptr, [Seen] { UE_LOG(LogTemp, Display, TEXT("MENU: saw %d times words, and %d times only an arrow"), Seen->X, Seen->Y); return Seen->X >= 10; }, false });
}

/** -MenuTest=licenses with -faketouches -PhoneHeat: every license text, from Credits. A finger throws the long list, pulls its handle and reads the longest text, and no word may be missing. */
void AMenuTest::FillLicenses()
{
	const auto Pixels = [this](FVector2f At) { return (At * Menu->Fit + FVector2f(Menu->Around.Left, Menu->Around.Top)) * Player->ViewScale(); };
	const auto Finger = [this](ETouchType::Type Type, FVector2f At) { Player->InputTouch(FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), ETouchIndex::Touch1), Type, FVector2D(At), 1.f, FPlatformTime::Cycles64()); };
	const auto Tap = [this, Pixels, Finger](FName Id) { const FVector2f At = Pixels(Menu->Spots.MiddleOf(Id)); Finger(ETouchType::Began, At); Then([Finger, At] { Finger(ETouchType::Ended, At); }); };
	const auto Drag = [this, Pixels, Finger](FVector2f A, FVector2f B)
	{
		Finger(ETouchType::Began, Pixels(A));
		for (int32 i = 1; i <= 6; ++i) Then([Finger, At = Pixels(FMath::Lerp(A, B, i / 6.f))] { Finger(ETouchType::Moved, At); });
		Then([Finger, At = Pixels(B)] { Finger(ETouchType::Ended, At); });
	};
	typedef FLicensePage::EWhere E;
	const auto Is = [this](E To) { return [this, To] { return Menu->Licenses.Where == To; }; };
	const TSharedRef<float> Slowest = MakeShared<float>(0.f);
	const TSharedRef<int32> Longest = MakeShared<int32>(0);
	Always = [Slowest] { *Slowest = FMath::Max(*Slowest, float(FApp::GetDeltaTime())); };
	// What is on the screen has to be all that is in the file, in the same order. Only spaces at the ends of lines may go.
	const auto Whole = [this](int32 Row)
	{
		FString Text;
		FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/Licenses/texts.txt")));
		if (!Menu->Licenses.Lines.IsValid() || !Menu->Licenses.Rows.IsValidIndex(Row)) return false;
		FString Shown = FString::Join(*Menu->Licenses.Lines, TEXT(""));
		Shown.ReplaceInline(TEXT(" "), TEXT("")); Text.ReplaceInline(TEXT(" "), TEXT("")); Text.ReplaceInline(TEXT("\n"), TEXT("")); Text.ReplaceInline(TEXT("\r"), TEXT(""));
		float Widest = 0.f;
		for (int32 i = 0; i < Menu->Licenses.Lines->Num(); i += 7) Widest = FMath::Max(Widest, Sign::Measure((*Menu->Licenses.Lines)[i], Sign::Font(Sign::EFont::Bold, 24.f)).X);
		UE_LOG(LogTemp, Display, TEXT("MENU: %s: %d letters in %d lines, the widest %.0f of %.0f"), *Menu->Licenses.Title, Shown.Len(), Menu->Licenses.Lines->Num(), Widest, Menu->W);
		return Shown.Len() > 200 && Text.Contains(Shown, ESearchCase::CaseSensitive) && Widest < Menu->W - 100.f;
	};
	Stops = {
		{ TEXT("title_there"), 20.f, nullptr, [this] { return Menu->Spots.MiddleOf("Credits").X > 0.f && Menu->Now - Menu->PageAt > 2.; }, false, true },
		{ TEXT("credits"), 1.f, [Tap] { Tap("Credits"); }, [this] { return Menu->bCredits; } },
		{ TEXT("licenses"), 1.f, [Tap] { Tap("Licenses"); }, [this, Is] { return Is(E::First)() && Menu->Licenses.Listed.Num() == 3 && Menu->Licenses.Rows.Num() > 1000; } },
		{ TEXT("barlow"), 1.f, [Tap] { Tap("License_1"); }, [Is, Whole] { return Is(E::Text)() && Whole(1); } },
		{ TEXT("text_scrolls"), .2f, [Drag] { Drag({ 500.f, 700.f }, { 540.f, 300.f }); }, [this, Is] { return Is(E::Text)() && Menu->Licenses.Scroll > 300.f; } },
		{ TEXT("barlow_back"), .6f, [Tap] { Tap("LicenseBack"); }, Is(E::First), false },
		{ TEXT("unreal"), 1.f, [Tap] { Tap("License_3"); }, [this, Is] { return Is(E::Unreal)() && Menu->Licenses.Listed.Num() > 1000; } },
		{ TEXT("about"), 1.f, [Tap] { Tap("License_0"); }, [Is, Whole] { return Is(E::Text)() && Whole(3); } },
		{ TEXT("about_back"), .6f, [Tap] { Tap("LicenseBack"); }, Is(E::Unreal), false },
		// A throw: it goes on after the finger is gone, and no text opens.
		{ TEXT("list_glides"), 2.f, [Drag] { Drag({ 500.f, 700.f }, { 530.f, 250.f }); }, [this, Is] { UE_LOG(LogTemp, Display, TEXT("MENU: thrown to %.0f"), Menu->Licenses.Scroll); return Is(E::Unreal)() && Menu->Licenses.Scroll > 700.f; } },
		{ TEXT("handle"), .8f, [this, Drag] { Drag({ Menu->W - 36.f, 160.f }, { Menu->W - 36.f, Menu->H - 20.f }); }, [this, Is] { return Is(E::Unreal)() && Menu->Licenses.Scroll > Menu->Licenses.Most() - 5.f; } },
		{ TEXT("to_the_longest"), .4f, [this, Longest]
		{
			FLicensePage& L = Menu->Licenses;
			int32 At = 0;
			for (int32 i = 0; i < L.Listed.Num(); ++i) if (L.Rows[L.Listed[i]].Bytes > L.Rows[L.Listed[At]].Bytes) At = i;
			*Longest = At; L.Scroll = FMath::Clamp(At * 94.f - 200.f, 0.f, L.Most()); L.Glide = 0.f;
		}, nullptr, false },
		{ TEXT("longest"), 1.5f, [Tap, Longest, Slowest] { *Slowest = 0.f; Tap(FName(*FString::Printf(TEXT("License_%d"), *Longest))); }, [this, Is, Longest, Slowest, Whole]
		{
			const float Was = *Slowest;
			UE_LOG(LogTemp, Display, TEXT("MENU: the longest text was there after %.0f ms, the slowest picture meanwhile took %.0f ms"), Menu->Licenses.LastRead * 1000., Was * 1000.f);
			return Is(E::Text)() && Menu->Licenses.Lines.IsValid() && Menu->Licenses.Lines->Num() > 5000 && Menu->Licenses.LastRead < 1. && Was < .1f && Whole(Menu->Licenses.Listed[*Longest]);
		} },
		{ TEXT("longest_end"), .8f, [this, Drag] { Drag({ Menu->W - 36.f, 160.f }, { Menu->W - 36.f, Menu->H - 20.f }); }, [this] { return Menu->Licenses.Scroll > Menu->Licenses.Most() - 5.f; } },
		{ TEXT("longest_back"), .6f, [Tap] { Tap("LicenseBack"); }, [this, Is, Longest] { return Is(E::Unreal)() && Menu->Licenses.Scroll > FMath::Min(*Longest * 94.f - 250.f, Menu->Licenses.Most() - 5.f); } },
		{ TEXT("unreal_back"), .6f, [Tap] { Tap("LicenseBack"); }, Is(E::First), false },
		{ TEXT("credits_again"), .6f, [Tap] { Tap("LicenseBack"); }, [this, Is] { return Is(E::Closed)() && Menu->bCredits; } },
		{ TEXT("title"), .6f, [Tap] { Tap("CloseCredits"); }, [this] { return !Menu->bCredits && Menu->Current() == EMenu::Title; } } };
}
