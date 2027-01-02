// -MenuTest=passport: the passport with a gift to pick, every shelf, a horn, the page for today, somebody beside the car on the title, and then figures on the roof and shows in a round.
// Start it with an empty -ProfileDir= and -Waves=Normal. With -faketouches it is the phone.
#include "GiftShow.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Passport.h"
#include "PassportGifts.h"
#include "RoundGame.h"
#include "RoundOfWeek.h"
#include "Today.h"
#include "Trophies.h"

void AMenuTest::FillPassport()
{
	const auto Shelf = [this](int32 Tab) { return TFunction<bool()>([this, Tab] { return Menu->Current() == EMenu::Passport && Menu->GiftTab == Tab; }); };
	const TFunction<void()> Next = [this] { Press(EKeys::E); };
	Stops = {
		{ TEXT("title"), 2.f, [] {}, [this] { return Menu->Current() == EMenu::Title && PassportGifts::HowMany() == 0; } },
		{ TEXT("pick"), 1.5f, [this] { FTrophies::Get().Add("PlaySeconds", 9000.); Point("Passport"); Press(EKeys::Enter); }, [this, Shelf] { return Shelf(-1)() && PassportGifts::Offers().Num() == 3; } },
		{ TEXT("picked"), 1.5f, [this] { Press(EKeys::Enter); }, [] { return PassportGifts::HowMany() == 1 && !PassportGifts::Waiting(); } },
		{ TEXT("roofs"), 1.f, [this] { Menu->ShowGifts(0); }, Shelf(0) }, { TEXT("roofs_more"), 1.f, [this] { Menu->TurnGifts(1); }, [this, Shelf] { return Shelf(0)() && Menu->GiftPart == 1; } },
		{ TEXT("horns"), 1.f, [this] { Menu->ShowGifts(0); while (Menu->GiftTab == 0) Menu->TurnGifts(1); }, Shelf(1) }, { TEXT("shows"), 1.f, [this] { Menu->ShowGifts(2); }, Shelf(2) }, { TEXT("guests"), 1.f, [this] { Menu->ShowGifts(3); }, Shelf(3) },
		{ TEXT("back"), .8f, [this] { Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.Is("Passport"); }, false },
		{ TEXT("guest"), 1.2f, [] { PassportGifts::Try[int32(EGift::Title)] = "TitleKing"; PassportGifts::Try[int32(EGift::Horn)] = "HornGoose"; }, [] { return true; } },
		{ TEXT("honk"), .25f, [this] { Menu->Honk(); }, [] { return FTrophies::Get().Counted("Honks") > 0.; } },
		{ TEXT("today"), 1.2f, [this] { Point("Today"); Press(EKeys::Enter); }, [this] { return Menu->Current() == EMenu::Today && Today::List().Num() >= 5; } },
		{ TEXT("week"), 7.f, [this] { RoundOfWeek::Later = 0; while (RoundOfWeek::Pick().Map != Round->MapName() && RoundOfWeek::Later < 200) ++RoundOfWeek::Later; Menu->StartWeek(); }, [this] { return !Menu->IsOpen() && Round->HasSetup() && RoundOfWeek::Is(*Round); } },
		{ TEXT("duck"), 2.f, [] { PassportGifts::Try[int32(EGift::Roof)] = "Duck"; }, [this] { return AGiftShow::Get(GetWorld()) != nullptr; } },
		{ TEXT("duck_honks"), .4f, [this] { AGiftShow::Honk(GetWorld()); }, [] { return AGiftShow::Honks > 0; } },
		{ TEXT("gnome"), 1.5f, [] { PassportGifts::Try[int32(EGift::Roof)] = "Gnome"; }, [] { return true; } },
		{ TEXT("flamingo"), 1.5f, [] { PassportGifts::Try[int32(EGift::Roof)] = "Flamingo"; }, [] { return true; } } };
	for (const FPassportGift& G : PassportGifts::All())
		if (G.Kind == EGift::Show) Stops.Add({ G.Name.ToString(), 240.f, [this, Which = G.Name] { PassportGifts::Try[int32(EGift::Show)] = Which; if (AGiftShow* S = AGiftShow::Make(GetWorld())) S->Celebrate(); }, [this] { const AGiftShow* S = AGiftShow::Get(GetWorld()); return S && S->SecondsIn() > 3.f; }, true, true });
	Stops.Add({ TEXT("end"), .2f, [] { RoundOfWeek::Later = 0; for (FName& N : PassportGifts::Try) N = NAME_None; }, [] { return true; }, false });
}
