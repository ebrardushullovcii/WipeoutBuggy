// -MenuTest=sell on Coast. Only simulated input affects the sign.
#include "MenuTest.h"
#include "BuildRules.h"
#include "Endless.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TowerSale.h"

void AMenuTest::FillSale()
{
	// The optional original sign still has its own full overview and an independent sell button.
	SRoundScreens::bCompare = false;
	FBuildRules::bAnywhere = false; // the fixed-site menu keeps the original ordinary pads
	const auto UI = [this] { return Player->Screens(); };
	const auto Click = [this, UI](FName Id, bool Right = false)
	{
		UI()->MouseMoved(UI()->TestSpot(Id) * Player->ViewScale());
		if (Right) UI()->Press(EKeys::RightMouseButton); else UI()->Click();
	};
	const auto Hover = [this, UI](FName Id) { UI()->MouseMoved(UI()->TestSpot(Id) * Player->ViewScale()); };
	const auto Goals = [this]
	{
		const ATowerActor* T = Round->TowerAt(0);
		return T && T->Goals[0] == 6 && T->Goals[1] == 2;
	};
	Stops = {
		{ TEXT("start"), 2.f, [this]
		{
			Me().UnlockEverything(); Menu->Pick.Map = Round->MapName();
			Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; Menu->StartRound();
		}, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("map"), 10.f, [this]
		{
			Round->Xp = 5600; Round->SkipTo(18);
			const FName Kinds[] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			for (int32 I = 0; I < 24; ++I) Round->Build(I, I == 2 ? FName("LifeguardPost") : Kinds[I % 4]);
			for (int32 I : { 2, 3 }) if (ATowerActor* T = Round->TowerAt(I))
			{
				Round->PayUpgrade(*T, 0);
				for (int32 N = 0; N < 5; ++N) Round->PayUpgrade(*T, 1);
				T->Bar = 23; Round->ToggleGoal(*T, 0, 2); Round->ToggleGoal(*T, 1, 6);
			}
			if (ATowerActor* T = Round->TowerAt(0)) { T->Bar = 17; Round->PayUpgrade(*T, 0); T->Bar = 23; }
			Round->SetBuilding(true);
		}, [this, UI] { return Round->AllTowers().Num() == 24 && UI()->TestFraming() && !ARoundGame::bGoalsTakeXp; }, true, true },
		{ TEXT("lifeguard"), 1.f, [this, Click, Hover] { KillsWas = Round->Xp; Click("Tower2"); Then([Hover] { Hover("QuickB"); }); },
			[this, UI] { return UI()->TestPreview(1, 6) && Round->Xp == KillsWas; } },
		{ TEXT("other_path"), .6f, [Hover] { Hover("QuickA"); },
			[this, UI] { return UI()->TestPreview(0, 2) && Round->Xp == KillsWas; } },
		{ TEXT("lightning"), .8f, [this, Click, Hover] { Click("Tower3"); Then([Hover] { Hover("Tier16"); }); },
			[this, UI] { return UI()->TestPreview(1, 6) && Round->Xp == KillsWas; } },
		{ TEXT("two_goals"), .8f, [this, Click]
		{
			Click("Tower0"); Then([Click] { Click("Tier6", true); }); Then([Click] { Click("Tier12", true); });
		}, [this, Goals] { return Goals() && FTowerSale::Quote(*Round, *Round->TowerAt(0)).Refund == 19; } },
		{ TEXT("also_yours"), .7f, [Click] { Click("GoalWallet"); }, [Goals] { return Goals() && ARoundGame::bGoalsTakeXp; } },
		{ TEXT("full_panel"), 1.4f, [this, Click] { Click("Details"); Press(EKeys::P); },
			[UI, Goals] { return UI()->FullBoard() && Goals() && !ARoundGame::bGoalsTakeXp; } },
		{ TEXT("full_cancel"), .6f, [this, Click] { Click("Sell"); Press(EKeys::Escape); },
			[UI, Goals] { return UI()->FullBoard() && !UI()->Selling() && Goals(); }, false },
		{ TEXT("group"), 1.f, [this, Click]
		{
			Click("Close"); Then([Click] { Click("Group"); });
			Then([Click] { Click("Tier6"); }); Then([Click] { Click("Tier12"); });
		}, [UI] { return UI()->GroupOpen() && UI()->GroupCost() == 0 && UI()->TestSpot("Sell").X < 0; } },
		{ TEXT("gamepad"), 1.f, [this] { Press(EKeys::Gamepad_FaceButton_Bottom); Press(EKeys::Gamepad_LeftThumbstick); },
			[this, Goals] { const auto* T = Round->TowerAt(4); return Goals() && T && T->Goals[0] == 6 && T->Goals[1] == 2 && ARoundGame::bGoalsTakeXp; } },
		{ TEXT("offer"), .7f, [this, Click] { KillsWas = Round->Xp; Click("GoalWallet"); Click("Sell"); },
			[UI, Goals] { return UI()->Selling() && Goals() && !ARoundGame::bGoalsTakeXp; } },
		{ TEXT("cancel"), .6f, [this, Click] { Click("CancelSale"); },
			[this, UI, Goals] { return !UI()->Selling() && Goals() && KillsWas == Round->Xp; }, false },
		{ TEXT("sold"), .8f, [this, Click] { Click("Sell"); Then([Click] { Click("ConfirmSale"); }); },
			[this, UI] { return !UI()->IsBoardOpen() && !Round->TowerAt(0) && Round->Xp == KillsWas + 19 && FBuildRules::Count(*Round) == 23; } },
		{ TEXT("rebuild"), 1.f, [this, Click] { Click("CardWaterCannon"); Then([Click] { Click("Pad0"); }); },
			[this] { const auto* T = Round->TowerAt(0); return T && !T->HasGoal() && T->Bar == 0 && Round->Xp == KillsWas - 31; } },
		{ TEXT("keyboard"), .8f, [this, Click] { Click("Tower0"); Press(EKeys::I); Press(EKeys::Delete); },
			[UI] { return UI()->FullBoard() && UI()->Selling(); } },
		{ TEXT("key_sold"), .8f, [this] { Press(EKeys::Delete); },
			[this] { return !Round->TowerAt(0) && Round->Xp == KillsWas - 16; }, false },
		{ TEXT("pad_offer"), .7f, [this, Click] { Click("Tower1"); Press(EKeys::Gamepad_RightThumbstick); },
			[UI] { return UI()->Selling(); } },
		{ TEXT("pad_sold"), .8f, [this] { Press(EKeys::Gamepad_RightThumbstick); },
			[this, UI] { return !UI()->Selling() && !Round->TowerAt(1) && Round->Xp == KillsWas - 2; } }
	};
}
