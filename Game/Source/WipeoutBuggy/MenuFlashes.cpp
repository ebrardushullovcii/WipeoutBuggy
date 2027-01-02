// -MenuTest=flashes: the first start asks once whether the game may flash, before anything else on the title.
// Start it with an empty -ProfileDir=.
#include "GameSettings.h"
#include "MenuScreens.h"
#include "MenuTest.h"

void AMenuTest::FillFlashes()
{
	const auto Asks = [this] { return Menu->bAsking && Menu->Asked.Title == TEXT("Flashing lights"); };
	const auto Answered = [this](int32 Calm) { return TFunction<bool()>([this, Calm] { return !Menu->bAsking && FGameSettings::Get().WasTold(SMenuScreens::FlashHint) && FGameSettings::Get().Num("calm") == Calm; }); };
	const auto Again = [] { FGameSettings::Get().Tell(SMenuScreens::FlashHint, false); };
	SMenuScreens::bFlashesAnyway = true;
	Again();
	Stops = {
		{ TEXT("question"), 3.f, [] {}, Asks },
		{ TEXT("calm"), 1.5f, [this] { Menu->Answer(true); }, Answered(1) },
		{ TEXT("only_once"), 1.5f, [] {}, Answered(1), false },
		{ TEXT("again"), 1.5f, Again, Asks, false },
		{ TEXT("everything"), 1.5f, [this] { Press(EKeys::Escape); }, Answered(0), false },
		// The credits are legal text, so a picture shows that all of it fits on the plate.
		{ TEXT("credits"), 1.5f, [this] { Point("Credits"); Press(EKeys::Enter); }, [this] { return Menu->bCredits && !Menu->bAsking; } } };
}
