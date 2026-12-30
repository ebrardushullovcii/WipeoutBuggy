#include "MenuTest.h"
#include "BuildRules.h"
#include "ClamAct.h"
#include "Arsenal.h"
#include "LootField.h"
#include "TowerSale.h"
#include "GameData.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Crowd.h"
#include "Items.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TowerSquares.h"

// -MenuTest=island on any round map. Use the same coordinates and press/release route as the player.
void AMenuTest::FillIsland()
{
	const auto UI = [this] { return Player->Screens(); };
	const auto Aim = [this, UI](FName Id) { UI()->MouseMoved(UI()->TestSpot(Id) * Player->ViewScale()); };
	const auto Click = [Aim, UI](FName Id) { Aim(Id); UI()->Click(); };
	const auto Input = [this](FKey K, bool bDown)
	{
		Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
	};
	const auto NextPad = [this]() -> FName
	{
		for (int32 I = 0; I < Round->Map().OwnSites; ++I)
			if (!TowerSquares::IsQuiet(Round->Map().Sites[I]) && Round->CanBuild(I, "WaterCannon")) return FName(*FString::Printf(TEXT("Pad%d"), I));
		return NAME_None;
	};
	const auto IdOf = [this](int32 N)
	{
		const ATowerActor* T = Round->Tower(N);
		return T ? FName(*FString::Printf(TEXT("Tower%d"), int32(T->Site - Round->Map().Sites.GetData()))) : NAME_None;
	};
	const auto FillTo = [this, UI](int32 Goal)
	{
		const auto Next = [this]() -> FName
		{
			const int32 Count = Round->AllTowers().Num();
			const FName Others[] = { "GiantFan", "Freezer", "LightningTower" };
			return Count < 10 ? FName("WaterCannon") : Others[Count % 3];
		};
		for (int32 I = 0; I < Round->Map().OwnSites && Round->AllTowers().Num() < Goal; ++I) Round->Build(I, Next());
		// Even maps with few squares can hold forty with free placement. Grow around the roads first.
		for (const FRoad& Road : Round->Map().Roads)
			for (int32 I = 15; I < Road.Points.Num() && Round->AllTowers().Num() < Goal; I += 17)
				for (float Side : { 2000.f, -2000.f, 3700.f, -3700.f })
				{
					if (Round->AllTowers().Num() >= Goal) break;
					const FBuildSpot Place = FBuildRules::Check(*Round, Road.At(float(I), Side), Next());
					if (Place.bOk) Round->BuildAt(Place, Next());
				}
		UI()->ResetBuildView();
	};
	if (Name == TEXT("buildrange"))
	{
		const auto Before = MakeShared<TPair<FVector, float>>();
		const auto OtherPath = [UI, Aim, Before]
		{
			UI()->BuildView(Before->Key, Before->Value);
			Aim("QuickA");
		};
		const auto Fits = [UI, Before](int32 Path)
		{
			FVector Focus; float Distance;
			UI()->BuildView(Focus, Distance);
			return UI()->IsBoardOpen() && !UI()->FullBoard() && UI()->TestPreview(Path, 1)
				&& Focus == Before->Key && Distance == Before->Value && UI()->TestFraming(Path ? 52.f : 38.f);
		};
		Stops = {
			{ TEXT("start"), 2.f, [this]
			{
				Me().UnlockEverything();
				Menu->Pick.Map = Round->MapName();
				Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
				Menu->StartRound();
			}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("overview"), 10.f, [this]
			{
				Round->Xp = 5000;
				const auto& Sites = Round->Map().Sites;
				FBox Bounds(ForceInit);
				for (const auto& Site : Sites) Bounds += Site.Where;
				for (bool Edge : { false, true })
				{
					int32 Best = INDEX_NONE;
					double Score = -MAX_dbl;
					for (int32 I = 0; I < Sites.Num(); ++I)
					{
						if (!Round->CanBuild(I, "WaterCannon")) continue;
						const double Value = Edge ? Sites[I].Where.Y : -FVector::DistSquared2D(Sites[I].Where, Bounds.GetCenter());
						if (Value > Score) { Best = I; Score = Value; }
					}
					if (Best != INDEX_NONE) Round->Build(Best, "WaterCannon");
				}
				Round->SetBuilding(true);
			}, [this, UI] { return Round->AllTowers().Num() == 2 && UI()->TestFraming(); }, false, true },
			{ TEXT("middle"), 1.5f, [Click, IdOf] { Click(IdOf(0)); }, [UI] { return UI()->IsBoardOpen(); }, false },
			{ TEXT("middle_left"), .4f, OtherPath, [Fits] { return Fits(0); }, false },
			{ TEXT("middle_gain"), .6f, [Aim] { Aim("QuickB"); }, [Fits] { return Fits(1); } },
			{ TEXT("back"), 1.5f, [UI] { UI()->Press(EKeys::Escape); }, [UI] { return UI()->TestFraming(); }, false },
			{ TEXT("edge"), 1.5f, [Click, IdOf] { Click(IdOf(1)); }, [UI] { return UI()->IsBoardOpen(); }, false },
			{ TEXT("edge_left"), .4f, OtherPath, [Fits] { return Fits(0); }, false },
			{ TEXT("edge_gain"), .6f, [Aim] { Aim("QuickB"); }, [Fits] { return Fits(1); } }
		};
		return;
	}
	if (Name == TEXT("prices"))
	{
		const auto Set = [this, UI, FillTo](int32 Wave, int32 Count, int32 Cash)
		{
			Round->Xp = 90000; Round->SkipTo(Wave);
			if (!Round->TowerAt(0)) Round->Build(0, "WaterCannon");
			if (!Round->TowerAt(1)) Round->Build(1, "Freezer");
			FillTo(Count);
			for (int32 I = 0; I < Count; ++I) if (ATowerActor* T = Round->Tower(I))
			{
				const int32 Level = Wave == 1 ? 0 : I < 2 ? (Wave == 10 ? 2 : 6) : I % (Wave == 10 ? 3 : 6);
				const int32 Path = I < 2 ? 0 : I % 2;
				while (T->Tier[Path] < Level && Round->PayUpgrade(*T, Path)) {}
				if (I > 1 && I % 4 == 0) T->Bar = 19;
			}
			Round->Xp = Cash;
			Round->SetBuilding(true);
			UI()->MouseMoved({ 1, 1 });
		};
		Stops = {
			{ TEXT("start"), 1.5f, [this]
			{
				Me().UnlockEverything(); Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Medium";
				Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; Menu->StartRound();
			}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("first_place"), 12.f, [this] { Round->Xp = 200; Round->SetBuilding(true); }, [UI] { return UI()->IsMapOpen() && UI()->TestFraming(); }, true, true },
			{ TEXT("first_tower"), 1.f, [this, Click, NextPad] { Click("CardWaterCannon"); Then([Click, NextPad] { Click(NextPad()); }); },
				[this] { return Round->AllTowers().Num() == 1 && Me().KnowsBuild(UProfile::EBuildLesson::Place); } },
			{ TEXT("wave1"), 12.f, [Set, UI] { UI()->Press(EKeys::Z); Set(1, 2, 50); }, [this, UI] { return Round->AllTowers().Num() == 2 && Round->Xp == 50 && UI()->TestFraming(); }, true, true },
			{ TEXT("first_card"), .7f, [Click] { Click("Tower0"); }, [UI] { return UI()->IsBoardOpen(); } },
			{ TEXT("goal_tip"), .7f, [Aim] { Aim("Tier4"); }, [this, UI] { return UI()->TestPreview(0, 4) && Me().KnowsBuild(UProfile::EBuildLesson::Select); } },
			{ TEXT("wave10"), 1.f, [this, Set, UI]
			{
				UI()->Press(EKeys::Escape); Set(10, 10, 45);
				// The cannon earned XP earlier but none in wave 9. The freezer is still waiting for its first XP.
				if (ATowerActor* T = Round->TowerAt(0)) T->Earned = T->EarnedAtWaveStart = 12.f;
			}, [this, UI]
			{
				const ATowerActor* Cannon = Round->TowerAt(0);
				const ATowerActor* Freezer = Round->TowerAt(1);
				return Round->AllTowers().Num() == 10 && UI()->TestFraming() && Cannon && Freezer &&
					SRoundScreens::IdleAfterWave(*Round, *Cannon) && !SRoundScreens::IdleAfterWave(*Round, *Freezer);
			} },
			{ TEXT("idle_tip"), .7f, [Aim] { Aim("Tower0"); }, [this] { return Me().KnowsBuild(UProfile::EBuildLesson::Idle); } },
			{ TEXT("almost"), .7f, [Click, this] { Round->Xp = 95; Click("Tower0"); }, [this, UI] { return UI()->IsBoardOpen() && Round->TowerAt(0)->Missing(0) == 100; } },
			{ TEXT("rich"), .7f, [this] { Round->Xp = 1900; }, [UI] { return UI()->IsBoardOpen(); } },
			{ TEXT("poor"), .7f, [this] { Round->Xp = -95; Press(EKeys::Q); }, [this] { return Round->Xp == -95 && Round->TowerAt(0)->Tier[0] == 2; } },
			{ TEXT("free"), .6f, [this] { Round->TowerAt(0)->bFree = true; }, [this] { return Round->Xp == -95; } },
			{ TEXT("group"), .7f, [this, Click]
			{
				Round->TowerAt(0)->bFree = false; Round->Xp = 95;
				Click("Group"); Then([Click] { Click("Tier4"); });
			}, [UI] { return UI()->GroupOpen() && UI()->GroupCost(true) > 95; } },
			{ TEXT("top_up"), .7f, [this] { Press(EKeys::P); }, [UI] { return UI()->GroupCost() > 95; } },
			{ TEXT("wave28"), 1.f, [this, UI, Set]
			{
				UI()->Press(EKeys::P); UI()->Press(EKeys::Escape); UI()->Press(EKeys::Escape);
				FMerged::bAnyRound = true; Set(28, 28, 1450);
			}, [this, UI] { return Round->AllTowers().Num() == 28 && UI()->TestFraming() && UI()->TestSpot("MergeNow").X >= 0; } },
			{ TEXT("merge_card"), .7f, [Click] { Click("Tower0"); }, [UI] { return UI()->TestSpot("Merge").X >= 0; } },
			{ TEXT("merge_rich"), .7f, [this, UI] { UI()->Press(EKeys::Escape); Round->Xp = 1500; }, [UI] { return UI()->TestSpot("MergeNow").X >= 0; } },
			{ TEXT("credit"), .9f, [this, Click]
			{
				FMerged::bAnyRound = false;
				for (int32 Site = 0; Site < Round->Map().OwnSites; ++Site) if (ATowerActor* Bank = Round->Build(Site, "Bank"))
				{
					Round->PayUpgrade(*Bank, 1); Round->PayUpgrade(*Bank, 1); break;
				}
				Round->Xp = 5; Then([Click] { Click("Tower2"); });
			}, [this, UI] { return FClam::Purse(*Round) == 155 && UI()->IsBoardOpen(); } }
		};
		return;
	}
	if (Name == TEXT("guides"))
	{
		const auto Wallet = [this](const TCHAR* Step, int32 Expected)
		{
			UE_LOG(LogTemp, Display, TEXT("MENU: wallet %s %d XP (expected %d)"), Step, Round->Xp, Expected);
			return Round->Xp == Expected;
		};
		const auto PairRefund = MakeShared<int32>(0);
		Stops = {
			{ TEXT("start"), 1.5f, [this]
			{
				Me().UnlockEverything(); Menu->Pick.Map = Round->MapName();
				Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
				Menu->StartRound();
			}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("early"), 12.f, [this, FillTo]
			{
				FMerged::bAnyRound = true; Round->Xp = 30000; Round->SkipTo(21);
				Round->Build(0, "WaterCannon"); Round->Build(1, "Freezer"); FillTo(25);
				for (int32 I = 0; I < 25; ++I) if (ATowerActor* T = Round->Tower(I))
				{
					for (int32 N = 0; N < (I < 2 ? 4 : I % 5); ++N) Round->PayUpgrade(*T, I < 2 ? 0 : I % 2);
					if (I == 3 || I == 9) T->PlacedIn = 2;
				}
				if (auto* T = Round->Tower(0)) T->Bar = 12.75f;
				Round->SetBuilding(true); KillsWas = Round->Xp;
			}, [this, UI] { return Round->TowerAt(0) && Round->TowerAt(1) && MergedTowers::GrowingPair(*Round, *Round->TowerAt(0), *Round->TowerAt(1)) && UI()->TestFraming(); }, true, true },
			{ TEXT("how"), .6f, [Aim] { Aim("MergeIntro"); }, [UI] { return UI()->TestSpot("MergeIntro").X >= 0; } },
			{ TEXT("traffic"), 1.f, [this, NextPad, Click, Aim] { Click("CardFreezer"); Then([NextPad, Aim] { Aim(NextPad()); }); },
				[UI] { return UI()->InHand() == "Freezer" && UI()->TestNearby() >= 0 && UI()->TestNearby() <= 100; } },
			{ TEXT("placed"), .7f, [NextPad, Click] { Click(NextPad()); }, [this, Wallet] { return Wallet(TEXT("placed"), KillsWas - 45) && Round->AllTowers().Num() == 26; } },
			{ TEXT("undo_place"), .5f, [this] { Press(EKeys::Z); }, [this, Wallet] { return Wallet(TEXT("undo placement"), KillsWas) && Round->AllTowers().Num() == 25; } },
			{ TEXT("idle"), .8f, [this] { Press(EKeys::Tab); }, [UI] { return UI()->IsBoardOpen(); } },
			{ TEXT("buy"), .23f, [this, Click, UI] { UI()->Press(EKeys::Escape); Then([Click] { Click("Tower0"); }); Press(EKeys::Q); },
				[this, Wallet] { return Wallet(TEXT("buy"), KillsWas - 418) && Round->TowerAt(0) && Round->TowerAt(0)->Tier[0] == 5; } },
			{ TEXT("undo_buy"), .6f, [this] { Press(EKeys::Z); }, [this, Wallet] { return Wallet(TEXT("undo purchase"), KillsWas) && Round->TowerAt(0) && Round->TowerAt(0)->Bar == 12.75f && Round->TowerAt(0)->Tier[0] == 4; } },
			{ TEXT("sale"), .7f, [this] { Press(EKeys::Delete); Press(EKeys::Delete); }, [this, Wallet] { return Wallet(TEXT("sold"), KillsWas + 141) && !Round->TowerAt(0); } },
			{ TEXT("undo_sale"), .8f, [this, Input]
			{
				Input(EKeys::Gamepad_Special_Left, true); Press(EKeys::Gamepad_FaceButton_Left);
				Then([Input] { Input(EKeys::Gamepad_Special_Left, false); });
			}, [this, Wallet] { return Wallet(TEXT("undo sale"), KillsWas) && Round->TowerAt(0) && Round->TowerAt(0)->Bar == 12.75f; } },
			{ TEXT("pair"), 1.f, [this, UI]
			{
				UI()->Press(EKeys::Escape);
				for (int32 I : { 0, 1 }) if (ATowerActor* T = Round->TowerAt(I)) { Round->PayUpgrade(*T, 0); Round->PayUpgrade(*T, 0); }
				KillsWas = Round->Xp;
			}, [UI] { return UI()->TestSpot("MergeNow").X >= 0; } },
			{ TEXT("merged"), 1.f, [this] { Press(EKeys::M); }, [this, Wallet] { return Wallet(TEXT("merge"), KillsWas - MergedTowers::Price(*Round)) && Round->TowerAt(0) && MergedTowers::Whole(*Round, *Round->TowerAt(0)); } },
			{ TEXT("back_to_map"), 2.8f, [] {}, [UI] { return UI()->IsMapOpen(); }, true, true },
			{ TEXT("sell_pair"), .7f, [this, Click, UI, PairRefund]
			{
				if (ATowerActor* First = Round->TowerAt(0)) *PairRefund = FTowerSale::Quote(*Round, *First).Refund;
				Click(UI()->TestSpot("Tower1").X > 0 ? "Tower1" : "Tower0");
				Press(EKeys::Delete); Press(EKeys::Delete);
			}, [this, PairRefund, Wallet] { return Wallet(TEXT("sold pair"), KillsWas - MergedTowers::Price(*Round) + *PairRefund) && !Round->TowerAt(0) && !Round->TowerAt(1); } },
			{ TEXT("undo_pair_sale"), .8f, [this] { Press(EKeys::Z); },
				[this, Wallet] { return Wallet(TEXT("undo pair sale"), KillsWas - MergedTowers::Price(*Round)) && Round->TowerAt(0) && Round->TowerAt(1) && MergedTowers::Whole(*Round, *Round->TowerAt(0)); } },
			{ TEXT("undo_merge"), 1.f, [this] { Press(EKeys::Z); }, [this, Wallet] { return Wallet(TEXT("undo merge"), KillsWas) && Round->TowerAt(0) && !MergedTowers::Whole(*Round, *Round->TowerAt(0)); } },
			{ TEXT("credit_ready"), .9f, [this, UI, Click]
			{
				UI()->Press(EKeys::Escape);
				for (int32 Site = 0; Site < Round->Map().OwnSites; ++Site) if (ATowerActor* Bank = Round->Build(Site, "Bank"))
				{
					Round->PayUpgrade(*Bank, 1); Round->PayUpgrade(*Bank, 1); break;
				}
				Round->Xp = 5;
				Then([Click] { Click("Tower2"); });
			}, [this, UI, Wallet]
			{
				UE_LOG(LogTemp, Display, TEXT("MENU: after opening credit tower, available %d XP, card %d"), FClam::Purse(*Round), int32(UI()->IsBoardOpen()));
				return Wallet(TEXT("credit start"), 5) && FClam::Purse(*Round) == 155 && UI()->IsBoardOpen();
			} },
			{ TEXT("credit"), .7f, [this] { Press(EKeys::Q); },
				[this, Wallet] { return Wallet(TEXT("on credit"), -95) && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 3; } },
			{ TEXT("undo_credit"), .8f, [Click] { Click("Undo"); },
				[this, Wallet] { return Wallet(TEXT("undo credit"), 5) && FClam::Purse(*Round) == 155 && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 2; } },
			{ TEXT("free"), .7f, [this] { if (ATowerActor* T = Round->TowerAt(2)) T->bFree = true; Press(EKeys::Q); },
				[this, Wallet] { return Wallet(TEXT("free tier"), 5) && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 3 && !Round->TowerAt(2)->bFree; } },
			{ TEXT("undo_free"), .7f, [this] { Press(EKeys::Z); },
				[this, Wallet] { return Wallet(TEXT("undo free tier"), 5) && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 2 && Round->TowerAt(2)->bFree; } },
			{ TEXT("chest"), 1.3f, [this]
			{
				Round->SetBuilding(false);
				if (auto* T = Round->TowerAt(2)) T->bFree = false;
				FLoadout& Load = Round->Arms()->Load;
				Load.Clear();
				for (const TCHAR* Weapon : { TEXT("InflatableFlamingo"), TEXT("LightningLink"), TEXT("CoconutMortar"), TEXT("MeteorLanding"), TEXT("SunscreenSlick"), TEXT("FrostExhaust") }) Load.Give(Weapon, 5);
				for (const TCHAR* Effect : { TEXT("ShowOff"), TEXT("AirTime"), TEXT("GiantMode"), TEXT("BigTank"), TEXT("ChainReaction"), TEXT("SpeedIsPower") }) Load.Give(Effect, 3);
				Round->Arms()->Refresh();
				Round->Loot()->Open();
				if (Round->Loot()->Asks().Num()) Round->Loot()->Answer(NAME_None);
				KillsWas = Round->Xp + Round->Loot()->XpNow();
			}, [this] { return Round->Loot()->IsFullChest(); } },
			{ TEXT("chest_paid"), 2.f, [this] { Press(EKeys::One); },
				[this, Wallet] { return !Round->IsPicking() && Wallet(TEXT("chest payout"), KillsWas); }, false, true },
			{ TEXT("spend_chest"), 1.f, [this, Click]
			{
				Round->SetBuilding(true);
				Then([Click] { Click("Tower2"); }); Press(EKeys::Q);
			}, [this, Wallet] { return Wallet(TEXT("spent chest"), KillsWas - 100) && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 3; } },
			{ TEXT("undo_chest"), .7f, [this] { Press(EKeys::Z); },
				[this, UI, Wallet] { return Wallet(TEXT("undo after chest"), KillsWas) && Round->TowerAt(2) && Round->TowerAt(2)->Tier[0] == 2 && UI()->TestSpot("Undo").X < 0; } },
			{ TEXT("leave"), .5f, [this] { FMerged::bAnyRound = false; Round->SetBuilding(false); }, [this] { return !Round->IsBuilding(); }, false }
		};
		return;
	}
	if (Name == TEXT("board"))
	{
		// Optional local replay of a played layout. Coordinates are map metres, one row per tower.
		FString File, Contents;
		if (FParse::Value(FCommandLine::Get(), TEXT("BuildLayout="), File)) FFileHelper::LoadFileToString(Contents, *File);
		TArray<FString> Lines;
		Contents.ParseIntoArrayLines(Lines);
		const bool bReplay = Lines.Num() > 0;
		const auto ArrivalsMatch = MakeShared<bool>(false);
		Stops = {
			{ TEXT("start"), 2.f, [this]
			{
				Me().UnlockEverything(); Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Medium";
				Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; Menu->StartRound();
			}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("overview"), 12.f, [this, UI, Lines, FillTo]
			{
				Round->Xp = 100000; Round->SkipTo(21);
				for (const FString& Row : Lines)
				{
					TArray<FString> W; Row.ParseIntoArray(W, TEXT(" "));
					if (W.Num() != 5) continue;
					const FName Type(*W[0]);
					const FVector2f Place = ToGame(FCString::Atof(*W[1]), FCString::Atof(*W[2]));
					const int32 Site = Round->Map().Sites.IndexOfByPredicate([Place](const FTowerSite& S) { return FVector2f::Distance(FVector2f(S.Where.X, S.Where.Y), Place) < 20.f; });
					ATowerActor* T = Site != INDEX_NONE ? Round->Build(Site, Type) : Round->BuildAt(FBuildRules::Check(*Round, Place, Type), Type);
					if (!T) { UE_LOG(LogTemp, Display, TEXT("MENU: replay could not place row %d"), Round->AllTowers().Num() + 1); continue; }
					const int32 A = FCString::Atoi(*W[3]), B = FCString::Atoi(*W[4]);
					for (int32 Path : { 0, 1 }) for (int32 N = 0; N < (Path ? B : A); ++N) Round->PayUpgrade(*T, Path);
				}
				if (Lines.IsEmpty())
				{
					for (int32 I = 0; I < Round->Map().OwnSites && !Round->AllTowers().Num(); ++I) Round->Build(I, "LifeguardPost");
					FillTo(28);
					for (int32 I = 0; I < Round->AllTowers().Num(); ++I)
					{
						ATowerActor* T = Round->Tower(I);
						for (int32 N = 0; N < (I == 0 ? 5 : I % 6); ++N) Round->PayUpgrade(*T, I ? I % 2 : 1);
					}
				}
				Round->Xp = 1840; Round->SetBuilding(true);
				UI()->MouseMoved({ 1, 1 });
			}, [this, UI, Lines, bReplay] { return Round->AllTowers().Num() == (bReplay ? Lines.Num() : 28) && UI()->TestFraming(); }, true, true },
			{ TEXT("compare"), 1.f, [this, Click, IdOf, bReplay] { Click(IdOf(bReplay ? Round->AllTowers().Num()-1 : 0)); },
				[UI] { return UI()->IsBoardOpen() && UI()->TestFraming(); } },
			{ TEXT("tiers"), .6f, [Aim] { Aim("Tier15"); }, [UI] { return UI()->TestPreview(1, 5); } },
			{ TEXT("roles"), .8f, [this, UI, Aim] { UI()->Press(EKeys::Escape); Then([Aim] { Aim("Role0"); }); },
				[UI] { return UI()->TestSpot("Role0").X >= 0 && !UI()->IsBoardOpen(); } },
			{ TEXT("forty"), 2.f, [this, FillTo, UI] { Round->Xp = 5000; FillTo(40); UI()->MouseMoved({ 1, 1 }); },
				[this, UI] { return Round->AllTowers().Num() == 40 && UI()->TestFraming(); } },
			{ TEXT("subset"), 1.f, [this, Click, IdOf, Input]
			{
				Input(EKeys::LeftShift, true);
				Then([Click, IdOf] { Click(IdOf(0)); });
				Then([Click, IdOf] { Click(IdOf(11)); });
				Then([Input] { Input(EKeys::LeftShift, false); });
			}, [UI] { return UI()->GroupOpen() && UI()->GroupSize() == 2; } },
			{ TEXT("place"), 1.f, [this, Click, Aim, NextPad] { Click("CardFreezer"); Then([Aim, NextPad] { Aim(NextPad()); }); },
				[UI] { return UI()->InHand() == "Freezer"; } },
			{ TEXT("arrivals"), .4f, [this, ArrivalsMatch]
			{
				TowerSigns::FBoard Preview; Preview.Read(*Round);
				int32 Scheduled = 0;
				for (const auto& Row : Preview.Coming)
				{
					Scheduled += Row.Many;
					UE_LOG(LogTemp, Display, TEXT("MENU: incoming %s x%d"), *Row.Name.ToString(), Row.Many);
				}
				Round->SetBuilding(false);
				Round->StartWave();
				// Sample before the first group lands. Extra riders join the wave only as space opens up.
				int32 Possible = 0;
				Round->SurfersLeft(&Possible);
				*ArrivalsMatch = Preview.Wave == Round->Wave() && Scheduled > 0 && Scheduled == Round->SurfersInWave() && Preview.ExtraRiders == Possible;
				UE_LOG(LogTemp, Display, TEXT("MENU: wave %d forecast %d, scheduled %d, possible riders %d of %d, landing %d"), Round->Wave(), Scheduled, Round->SurfersInWave(), Preview.ExtraRiders, Possible, Preview.LandingCount);
			}, [ArrivalsMatch] { return *ArrivalsMatch; }, false }
		};
		return;
	}
	if (Name == TEXT("anchors"))
	{
		const auto Sweep = [this, UI, FillTo](int32 Count)
		{
			FillTo(Count);
			UI()->TestFootSamples = 0; UI()->TestFootError = 0; UI()->bTestFeet = true;
			Always = [this, UI, Phase = 0.f, Previous = FVector2f::ZeroVector, Magnification = 1.f]() mutable
			{
				const float Dt = FMath::Min(.08f, float(FApp::GetDeltaTime()));
				Phase = FMath::Min(1.f, Phase + Dt / 5.5f);
				const float A = Phase * 2.f * PI;
				const float Amount = .5f - .5f * FMath::Cos(A);
				const float Zoom = 1.f - Amount * .52f;
				UI()->ZoomBy(Zoom / Magnification);
				Magnification = Zoom;
				const FVector2f Pan(235.f * FMath::Sin(A), 120.f * FMath::Sin(2.f * A));
				UI()->Drag((Pan - Previous) * Player->ViewScale());
				Previous = Pan;
			};
		};
		const auto Check = [this, UI](int32 Count)
		{
			Always = nullptr; UI()->bTestFeet = false;
			UE_LOG(LogTemp, Display, TEXT("MENU: %d towers, %d base projections, max error %.5f px"), Count, UI()->TestFootSamples, UI()->TestFootError);
			UI()->ZoomBy(10.f);
			return Round->AllTowers().Num() == Count && UI()->TestFootSamples > Count * 10 && UI()->TestFootError < .01f;
		};
		Stops = {
			{ TEXT("start"), 1.f, [this] { Me().UnlockEverything(); Menu->Pick.Map = Round->MapName(); Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("overview"), 1.1f, [this, FillTo] { Round->Xp = 10000; Round->SkipTo(20); Round->SetBuilding(true); FillTo(27); }, [UI] { return UI()->TestFraming(); } },
			{ TEXT("pan27"), 5.7f, [Sweep] { Sweep(27); }, [Check] { return Check(27); } },
			{ TEXT("pan40"), 5.7f, [Sweep] { Sweep(40); }, [Check] { return Check(40); } },
			{ TEXT("back"), 1.f, [] {}, [UI] { return UI()->TestFraming(); } }
		};
		return;
	}
	Stops = {
		{ TEXT("start"), 2.f, [this]
		{
			Me().UnlockEverything();
			Menu->Pick.Map = Round->MapName();
			Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			Menu->StartRound();
		}, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("ready"), 1.f, [this] { Round->Xp = 5000; Round->SetBuilding(true); }, [UI] { return UI()->IsMapOpen(); }, false },
		{ TEXT("drag"), .6f, [this, UI, Aim, NextPad]
		{
			Aim("CardWaterCannon");
			UI()->DragCard(UI()->CardUnderMouse(), UI()->TestSpot(NextPad()) * Player->ViewScale());
		}, [UI] { return UI()->InHand() == "WaterCannon"; } },
		{ TEXT("one"), 2.f, [this, UI, NextPad]
		{
			UI()->DropCard(UI()->TestSpot(NextPad()) * Player->ViewScale());
		}, [this, UI] { return Round->AllTowers().Num() == 1 && UI()->InHand().IsNone() && UI()->TestFraming(); }, true, true },
		{ TEXT("five"), 2.f, [this, Input, Click, NextPad]
		{
			Input(EKeys::One, true);
			for (int32 J = 0; J < 4; ++J) Then([Click, NextPad] { Click(NextPad()); });
			Then([Input] { Input(EKeys::One, false); });
		}, [this, UI] { return Round->AllTowers().Num() == 5 && UI()->InHand().IsNone(); } },
		{ TEXT("island"), 8.f, [this, UI, FillTo]
		{
			if (!UI()->InHand().IsNone()) UI()->Press(EKeys::Escape);
			Round->SkipTo(20); // show all the approaches, with no enemies moving under the pointer
			FillTo(25);
			for (int32 J = 10; J < 25; ++J) if (ATowerActor* T = Round->Tower(J))
			{
				for (int32 K = 0; K < J % 5; ++K) Round->PayUpgrade(*T, J % 2);
				if (J % 5 == 0) Round->ToggleGoal(*T, 0, 5);
			}
			if (ATowerActor* T = Round->Tower(0)) T->Bar = 17;
			if (ATowerActor* T = Round->Tower(7)) T->bFree = true;
			if (ATowerActor* T = Round->Tower(8)) T->HurtTower(1.e6f);
			if (ATowerActor* T = Round->Tower(9)) Round->ToggleGoal(*T, 1, 3);
			Round->Xp = 1840;
			UI()->MouseMoved({ 1, 1 });
		}, [this, UI] { return Round->AllTowers().Num() == 25 && UI()->TestFraming(); }, true, true },
		{ TEXT("pressure"), 1.4f, [this, Click, IdOf, Aim]
		{
			Click(IdOf(0)); Then([Aim] { Aim("QuickB"); });
		}, [UI] { return UI()->IsBoardOpen() && !UI()->FullBoard() && UI()->TestFraming(52.f); } },
		{ TEXT("road"), 1.3f, [UI] { UI()->ZoomBy(.52f); }, [UI] { return UI()->TestFraming(52.f); } },
		{ TEXT("wide"), 1.3f, [UI] { UI()->ZoomBy(3.f); }, [UI] { return UI()->TestFraming(52.f); }, false },
		{ TEXT("keys"), .8f, [this] { Press(EKeys::E); Press(EKeys::Q); },
			[this] { const ATowerActor* T = Round->Tower(0); return T && T->Tier[0] == 1 && T->Tier[1] == 1 && Round->Xp == 1797 && !Round->Items()->IsHeld() && !Round->Items()->Thrown; } },
		{ TEXT("pad"), 1.f, [this, Click, IdOf]
		{
			Click(IdOf(1)); Press(EKeys::Gamepad_LeftShoulder); Press(EKeys::Gamepad_RightShoulder);
		}, [this] { const ATowerActor* T = Round->Tower(1); return T && T->Tier[0] == 1 && T->Tier[1] == 1 && !Round->Items()->Thrown; } },
		{ TEXT("compare_two"), .8f, [Aim] { Aim("QuickA"); }, [UI] { return UI()->TestPreview(0, 2); } },
		{ TEXT("group"), 1.f, [this, Click]
		{
			Click("Group"); Then([Click] { Click("Tier13"); });
		}, [UI, this] { return UI()->GroupOpen() && UI()->GroupCost() == (ARoundGame::bGoalsTakeXp ? 1740 : 0) && Round->Xp == 1737 && Round->Tower(0) && !Round->Tower(0)->HasGoal(); } },
		{ TEXT("cancel"), .5f, [Click] { Click("CancelGroup"); }, [this, UI] { return !UI()->GroupOpen() && Round->Tower(0) && !Round->Tower(0)->HasGoal(); }, false },
		{ TEXT("confirm"), 1.2f, [this, Click, UI, Aim]
		{
			Aim("CardWaterCannon"); UI()->Press(EKeys::RightMouseButton);
			Then([Click] { Click("Tier13"); });
			Press(EKeys::Gamepad_FaceButton_Bottom);
		}, [this, UI]
		{
			if (UI()->GroupOpen() || Round->Xp != 1737 || !Round->Tower(7) || !Round->Tower(7)->bFree) return false;
			for (int32 J = 0; J < 10; ++J)
			{
				const ATowerActor* T = Round->Tower(J);
				if (!T || T->Goals[1] != 3) return false;
			}
			return true;
		} },
		{ TEXT("forty"), 8.f, [this, UI, FillTo]
		{
			UI()->Press(EKeys::Escape); Round->Xp = 3000; FillTo(40);
		}, [this, UI] { return Round->AllTowers().Num() == 40 && UI()->TestFraming(); }, true, true },
		{ TEXT("drive"), .8f, [this, Click, IdOf, Input]
		{
			Click(IdOf(0)); Then([Input] { Input(EKeys::Q, true); }); Press(EKeys::B); Then([Input] { Input(EKeys::Q, false); });
		}, [this, UI] { return !Round->IsBuilding() && !UI()->IslandFigures() && !Round->Items()->IsHeld() && Round->Items()->Thrown == 0; } }
	};
}
