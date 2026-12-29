// -MenuTest=departure walks the same route with an empty garage and a full one.
// -MenuTest=departurefilm changes driver and car, buys a part, and starts a round.
// -MenuTest=departurecopy uses whatever was in the test folder without resetting it.
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"

void AMenuTest::FillDeparture()
{
	const auto Is = [this](EMenu P) { return TFunction<bool()>([this, P] { return Menu->Current() == P; }); };
	const auto Click = [this](FName Id)
	{
		return TFunction<void()>([this, Id]
		{
			Then([this, Id] { Menu->MouseMoved(Menu->Spots.MiddleOf(Id) * Player->ViewScale() * Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Ready = [this] { return !Menu->IsOpen() && Round->HasSetup() && Round->DifficultyName() == Me().Loadout().Difficulty; };
	const auto Full = [this]
	{
		Me().StartFresh();
		Me().UnlockEverything();
		Me().SetStars(12);
		Me().SetPoints(12345);
		Menu->Open(EMenu::Title);
	};
	if (FParse::Param(FCommandLine::Get(), TEXT("LargeStart"))) FGameSettings::Get().Set("hud", 120, GetWorld());
	if (Name == TEXT("garagepairs"))
	{
		const auto Pad = [this](FKey K) { return TFunction<void()>([this, K] { Press(K); }); };
		const FKey A = EKeys::Gamepad_FaceButton_Bottom, Back = EKeys::Gamepad_FaceButton_Right;
		Stops.Add({ TEXT("full"), 2.f, Full, Is(EMenu::Title), false });
		struct FPair { FName Car, Driver; };
		for (const FPair Pair : { FPair{ "Buggy", "BigTuna" }, FPair{ "Motorcycle", "Pinchy" }, FPair{ "IceCreamTruck", "TinaTorque" }, FPair{ "MonsterTruck", "Kevin" } })
		{
			const FString Prefix = Pair.Car.ToString();
			Stops.Append({
				{ Prefix + TEXT("_title"), 1.6f, [this, Pair]
				{
					Menu->Pick.Car = Pair.Car; Menu->Pick.Driver = Pair.Driver; Menu->Keep();
					Then([this] { Press(EKeys::Gamepad_DPad_Down); });
				}, [this, Pair] { return !Menu->TitleCar.PairSize({ 748, 522 }, false).IsZero() && Menu->Spots.Is("Garage") && Menu->Pick.Car == Pair.Car && Menu->Pick.Driver == Pair.Driver; } },
				{ Prefix + TEXT("_garage"), 1.4f, Pad(A), [this] { return Menu->Current() == EMenu::Garage && Menu->Spots.Get() && !Menu->TitleCar.PairSize({ 982, 542 }, true).IsZero(); } },
				{ Prefix + TEXT("_choose"), .8f, Pad(EKeys::Gamepad_LeftShoulder), [this] { return Menu->Current() == EMenu::Ride && Menu->Spots.Get(); } },
				{ Prefix + TEXT("_done"), .5f, Pad(Back), Is(EMenu::Garage), false },
				{ Prefix + TEXT("_back"), .5f, Pad(Back), Is(EMenu::Title), false }
			});
		}
		Stops.Append({
			{ TEXT("maps_pad"), 1.5f, Pad(A), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is("Map0"); } },
			{ TEXT("difficulty_pad"), .7f, Pad(A), [this] { return Menu->Spots.Is(Menu->LastLevel()); } },
			{ TEXT("compare_pad"), .7f, [this, A] { Press(EKeys::Gamepad_DPad_Up); Press(EKeys::Gamepad_DPad_Up); Press(A); }, Is(EMenu::Hard) },
			{ TEXT("back_pad"), .5f, Pad(Back), Is(EMenu::Map), false },
			{ TEXT("towers_pad"), 1.f, Pad(EKeys::Gamepad_Special_Right), [this] { return Menu->Current() == EMenu::Towers && Menu->Spots.Is("Go"); } },
			{ TEXT("round_pad"), 1.5f, Pad(A), [this, Ready] { return Ready() && Round->DriverName() == "Kevin"; } }
		});
		return;
	}
	if (Name == TEXT("departurecopy"))
	{
		const FMenuPick P = Me().Loadout();
		const int32 Bank = Me().Points(), Hud = FGameSettings::Get().Num("hud");
		const auto Kept = [this, P, Bank, Hud]
		{
			const FMenuPick& After = Me().Loadout();
			return P.Map == After.Map && P.Difficulty == After.Difficulty && P.Car == After.Car && P.Driver == After.Driver &&
				P.Towers == After.Towers && Me().Points() == Bank && FGameSettings::Get().Num("hud") == Hud;
		};
		Stops = {
			{ TEXT("saved"), 2.f, nullptr, Kept },
			{ TEXT("settings"), .8f, Click("Settings"), Is(EMenu::Settings) },
			{ TEXT("back"), .6f, [this] { Press(EKeys::Escape); }, Is(EMenu::Title) },
			{ TEXT("garage"), 1.f, Click("Garage"), Is(EMenu::Garage) },
			{ TEXT("car"), 1.f, Click("Crew"), Is(EMenu::Ride) },
			{ TEXT("done"), .8f, Click("Go"), Is(EMenu::Garage) },
			{ TEXT("title"), .8f, Click("Go"), [this, Kept] { return Menu->Current() == EMenu::Title && Kept(); } },
			{ TEXT("map"), 1.5f, Click("Play"), Is(EMenu::Map) },
			{ TEXT("towers"), 1.f, [this, Click] { Click(Menu->LastLevel())(); }, [this, Kept] { return Menu->Current() == EMenu::Towers && Kept(); } }
		};
		return;
	}
	if (Name == TEXT("departurefilm"))
	{
		Stops = {
			{ TEXT("title"), 2.8f, Full, Is(EMenu::Title) },
			{ TEXT("garage"), 2.2f, Click("Garage"), Is(EMenu::Garage) },
			{ TEXT("choose"), 2.f, Click("Crew"), Is(EMenu::Ride) },
			{ TEXT("driver"), 2.3f, Click("Driver2"), [this] { return Menu->Pick.Driver == "BigTuna"; } },
			{ TEXT("car"), 2.3f, Click("Car2"), [this] { return Menu->Pick.Car == "MonsterTruck"; } },
			{ TEXT("parts"), 2.f, Click("Go"), Is(EMenu::Garage) },
			{ TEXT("engine"), 2.f, Click("Engine"), [this] { return Me().Level("MonsterTruck", "Engine") == 1; } },
			{ TEXT("chosen"), 3.f, Click("Go"), [this] { return Menu->Current() == EMenu::Title && Menu->Pick.Driver == "BigTuna" && Menu->Pick.Car == "MonsterTruck"; } },
			{ TEXT("maps"), 2.6f, Click("Play"), Is(EMenu::Map) },
			{ TEXT("second"), 1.8f, Click("Map1"), [this] { return Menu->Pick.Map == "Redwater"; } },
			{ TEXT("coast"), 2.f, Click("Map0"), [this] { return Menu->Pick.Map == "Coast"; } },
			{ TEXT("towers"), 2.6f, Click("Hard1"), Is(EMenu::Towers) },
			{ TEXT("picked"), 1.4f, Click("Tower5"), [this] { return !Menu->Pick.Towers.IsEmpty(); } },
			{ TEXT("round"), 4.f, Click("Go"), Ready }
		};
		return;
	}

	for (const bool Rich : { false, true })
	{
		const FString Pre = Rich ? TEXT("full_") : TEXT("new_");
		Stops.Append({
			{ Pre + TEXT("title"), 1.7f, [this, Rich, Full]
			{
				if (Rich)
				{
					Full();
					Menu->Pick.Driver = "BigTuna"; Menu->Pick.Car = "MonsterTruck"; Menu->Pick.Difficulty = "Hard"; Menu->Keep();
				}
				else Me().StartFresh();
				Menu->Open(EMenu::Title);
			}, [this, Rich] { return Menu->Current() == EMenu::Title && (!Rich || !Menu->TitleCar.PairSize({ 748, 522 }, false).IsZero()); } },
			{ Pre + TEXT("garage"), 1.5f, Click("Garage"), [this] { return Menu->Current() == EMenu::Garage && !Menu->TitleCar.PairSize({ 982, 542 }, true).IsZero(); } },
			{ Pre + TEXT("ride"), 1.5f, Click("Crew"), [this] { return Menu->Current() == EMenu::Ride && !Menu->TitleCar.PairSize({ 740, 490 }, false).IsZero(); } },
			{ Pre + TEXT("parts"), .5f, Click("Go"), Is(EMenu::Garage), false },
			{ Pre + TEXT("home"), .7f, Click("Go"), Is(EMenu::Title), false },
			{ Pre + TEXT("map"), 1.5f, Click("Play"), Is(EMenu::Map) },
			{ Pre + TEXT("difficulty"), .8f, Click("Map0"), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is(Menu->LastLevel()); } },
			{ Pre + TEXT("locked"), .6f, [this] { Menu->MouseMoved(Menu->Spots.MiddleOf("Map1") * Player->ViewScale() * Menu->Fit); }, [this] { return Menu->ShownMap == 0; }, false },
			{ Pre + TEXT("compare"), .9f, Click("Compare"), Is(EMenu::Hard) },
			{ Pre + TEXT("cancel"), .6f, [this] { Press(EKeys::Left); Press(EKeys::Escape); }, [this, Rich] { return Menu->Current() == EMenu::Map && (!Rich || Menu->Pick.Difficulty == "Hard"); }, false },
			{ Pre + TEXT("towers"), 1.f, [this, Click] { Click(Menu->LastLevel())(); }, Is(EMenu::Towers) },
			{ Pre + TEXT("start"), 2.f, Click("Go"), Ready }
		});
	}
}
