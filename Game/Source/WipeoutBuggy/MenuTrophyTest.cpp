// -MenuTest=trophies: the button on the title, every tab and the leaderboards of the Achievements page, the sign in the menu and in a round, a round that is really lost, and news from the cloud.
// Start it with an empty -ProfileDir= and -Waves=Normal, because the short first round counts as no loss. With -faketouches it is the phone. It uses the pretend store, so nobody has to be signed in anywhere.
#include "CloudSaves.h"
#include "Fingers.h"
#include "Engine/GameInstance.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundGame.h"
#include "SaveSteps.h"
#include "Stores.h"
#include "Trophies.h"
#include "TrophyDesk.h"

void AMenuTest::FillTrophies()
{
	const auto Is = [this](EMenu Which) { return TFunction<bool()>([this, Which] { return Menu->Current() == Which; }); };
	const auto OnTab = [this](int32 Tab) { return TFunction<bool()>([this, Tab] { return Menu->Current() == EMenu::Trophies && Menu->TrophyTab == Tab; }); };
	const TFunction<void()> Next = [this] { Press(EKeys::E); };
	const auto Hangs = [this](const TCHAR* Title) { return TFunction<bool()>([this, Title] { const UTrophyDesk* Desk = GetGameInstance()->GetSubsystem<UTrophyDesk>(); return Desk && Desk->Sign.Age >= 0.f && Desk->Sign.Title == Title; }); };
	const TFunction<void()> Swipe = [this]
	{
		if (!Fingers::Used()) return;
		const FVector2f Whole = Menu->GetCachedGeometry().GetAbsoluteSize();
		Menu->Finger(ETouchType::Began, { Whole.X * .4f, Whole.Y * .7f });
		for (int32 i = 1; i <= 5; ++i) Menu->Finger(i < 5 ? ETouchType::Moved : ETouchType::Ended, { Whole.X * .4f, Whole.Y * (.7f - .1f * i) });
	};
	Stops = {
		{ TEXT("title"), 2.f, [] { FStores::Pretend(true); }, Is(EMenu::Title) },
		{ TEXT("nothing_yet"), 1.2f, [this] { Point("Trophies"); Press(EKeys::Enter); }, [this] { return Menu->Current() == EMenu::Trophies && Menu->TrophyTab == 0 && FTrophies::Get().HowMany() == 0; } },
		{ TEXT("maps"), .8f, Next, OnTab(1) }, { TEXT("skill"), .8f, Next, OnTab(2) }, { TEXT("collection"), .8f, Next, OnTab(3) },
		{ TEXT("long_haul"), .8f, Next, OnTab(4) }, { TEXT("secret"), .8f, Next, OnTab(5) },
		{ TEXT("survival"), .8f, Next, OnTab(6) }, { TEXT("tower_defense"), .8f, [this] { Menu->ShowTrophies(7); }, OnTab(7) }, { TEXT("races"), .8f, [this] { Menu->ShowTrophies(8); }, OnTab(8) }, { TEXT("everywhere"), .8f, [this] { Menu->ShowTrophies(9); }, OnTab(9) }, // longer lists have two pages on a computer, and the key goes through both
		{ TEXT("boards"), 4.f, [this] { FTrophies::Get().Score("Race_SaltRush", 93412); Menu->ShowTrophies(10); }, [this] { return Menu->TrophyTab == 10 && Menu->BoardState == 2; } },
		// On a phone the list goes along with the finger, and a tap on a board still picks it.
		{ TEXT("under_the_finger"), .8f, [this, Swipe] { Menu->ShowTrophies(2); Swipe(); }, [this] { return Menu->TrophyTab == 2 && (!Fingers::Used() || Menu->RowScroll > 50.f); } },
		{ TEXT("boards_further"), .8f, [this, Swipe] { Menu->ShowTrophies(99); Swipe(); }, [this] { return !Fingers::Used() || Menu->RowScroll > 50.f; } },
		{ TEXT("around"), .5f, Next, OnTab(0), false },
		{ TEXT("back"), .8f, [this] { Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.Is("Trophies"); } },
		// Earned on the title: its sign hangs there, and the pretend store has it a moment later.
		{ TEXT("honked"), 1.5f, [] { FTrophies::Get().Add("Honks", 50.); FTrophies::Get().Look(); }, Hangs(TEXT("They Can Hear You")) },
		{ TEXT("handed_over"), 5.f, [] {}, [] { const FTrophy* T = FTrophies::Find("HonkFifty"); return T && FStores::Get().Has(*T); }, false },
		// Another device has won a race and brings its points along.
		{ TEXT("from_cloud"), 2.f, [this]
		{
			FStores::Get().PutLetter(TEXT("other"), FString::Printf(TEXT("{\"version\":1,\"profile\":{\"version\":%d,\"points\":500,\"racesWon\":[\"SaltRush\"],\"cloud\":{\"era\":%d,\"me\":\"other\",\"shares\":{\"other\":{\"points\":500,\"totals.rounds\":1}}}}}"), FSaveSteps::Now(TEXT("Profile")), FCloudSaves::Get().Era()));
			Me().TakeInCloud();
		}, [this] { return Me().Points() == 500 && FTrophies::Get().Has("FirstRace"); } },
		{ TEXT("round"), 7.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->HasSetup(); }, false },
		{ TEXT("in_a_round"), 1.5f, [this] { UTrophyDesk* Desk = GetGameInstance()->GetSubsystem<UTrophyDesk>(); FTrophies::Get().News.Reset(); Desk->Sign = UTrophyDesk::FSign(); Desk->Show("FirstFlip"); }, Hangs(TEXT("Objects in Mirror Are Upside Down")) },
		{ TEXT("lost"), 6.f, [this] { Round->StartWave(); Round->HurtTank(1000000.f, FVector::ZeroVector); }, [] { return FTrophies::Get().Has("FirstLoss"); } },
		{ TEXT("end"), .2f, [] { FStores::Pretend(false); }, [] { return !FStores::IsPretend(); }, false } };
}
