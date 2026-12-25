// -MenuTest=finishtip: after a lost round the page says once to finish one weapon first, and only when the car had several and none near its last level.
// Start it with an empty -ProfileDir=.
#include "Arsenal.h"
#include "FirstHour.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundGame.h"

void AMenuTest::FillFinishTip()
{
	// A round on Medium that is lost with these levels on three weapons.
	const auto Lose = [this](int32 A, int32 B, int32 C)
	{
		return TFunction<void()>([this, A, B, C]
		{
			Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Medium"; Menu->StartRound();
			Then([this, A, B, C]
			{
				FLoadout& Load = Round->Arms()->Load;
				Load.Weapons.Reset();
				Load.Give("SharkPack", A); Load.Give("BeachBall", B); Load.Give("PersonalWave", C);
				Round->StartWave();
				Round->HurtTank(1000000.f, FVector::ZeroVector);
			});
		});
	};
	const auto Ends = [this](bool bTip) { return TFunction<bool()>([this, bTip]
	{
		UE_LOG(LogTemp, Display, TEXT("MENU: spread thin %d, the tip is up %d, seen %d"), Round->Arms()->Load.IsSpreadThin(), Me().OffersFinishTip(), Me().HasSeenFinishTip());
		return Menu->Current() == EMenu::Result && Round->PlayedList() != FFirstHour::Waves() && Me().OffersFinishTip() == bTip;
	}); };
	const TFunction<void()> Greet = [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); };
	Stops = {
		// Not the short first round: the tip belongs to whole rounds.
		{ TEXT("whole_rounds"), 1.f, [] { FFirstHour::AskedOn = 0; }, [this] { return !Me().HasSeenFinishTip(); }, false },
		{ TEXT("one_is_strong"), 6.f, Lose(4, 2, 1), nullptr, false }, { TEXT("no_tip"), 1.5f, Greet, Ends(false) },
		{ TEXT("all_weak"), 6.f, Lose(3, 2, 2), nullptr, false }, { TEXT("tip"), 1.5f, Greet, Ends(true) },
		{ TEXT("again"), 6.f, Lose(3, 2, 2), nullptr, false }, { TEXT("only_once"), 1.5f, Greet, Ends(false) },
		{ TEXT("from_f1"), 6.f, [Run = Lose(3, 2, 2)] { FFirstHour::bFinishNext = true; Run(); }, nullptr, false }, { TEXT("tip_from_f1"), 1.5f, Greet, Ends(true) } };
}
