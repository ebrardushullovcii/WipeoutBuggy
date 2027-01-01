// -MenuTest=auto with -faketouches: auto-upgrades on a phone, all of it with taps. One tower gets a goal on a path, then on both, then one that pushes the other back. Who pays is switched,
// many towers get one at once, a new one starts with it, and then they really buy while the car drives.
#include "Fingers.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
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
		{ TEXT("first_tower"), 1.6f, [this, UI]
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
